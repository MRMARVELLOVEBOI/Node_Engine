"""Bounded display-only RAM previews for expensive AI graphs."""

import json
import math
import os
import cv2 as cv
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from PySide6.QtCore import QTimer, QCoreApplication
from ..core.graph import NodeGraph
from ..core.nvdecode import Decoder
from .preview_edits import changed_frames
from .local_store import DiskFrames, prune
from ..core.image_buffer import ImageBuffer
from ..core.video_preview import preview_scale, close_clips

LINEAR = (np.arange(256, dtype=np.float32) / 255) ** 2


class PreviewJob:
    """Only the worker accesses this private graph and its decoder."""

    def __init__(self, snapshot, fmt, scale):
        self.snapshot = snapshot
        self.fmt = fmt
        self.scale = scale
        self.graph = None
        self.threads = None
        self.decoder = Decoder()
        self.disk = DiskFrames(snapshot, scale, fmt)

    def close(self):
        self.decoder.close()
        if self.disk.writes:
            try:
                prune()
            except OSError:
                pass
        close_clips()
        if self.threads is not None:
            cv.setNumThreads(self.threads)

    def render(self, frame):
        hit = self.disk.get(frame)
        if hit is not None:
            return hit
        if self.graph is None:
            # Reserve CPU time for the foreground 4K decoder and display.
            self.threads = cv.getNumThreads()
            cv.setNumThreads(min(3, self.threads))
            self.graph = NodeGraph()
            self.graph.load_dict(json.loads(self.snapshot), False)
            self.graph.format = self.fmt
            self.graph.max_cache_items = 0
        with preview_scale(self.scale, decoder=self.decoder):
            buf = self.graph.evaluate_node(self.graph.get_viewer(), frame)
        if buf is None:
            raise ValueError("Empty viewer")
        packed = cv.convertScaleAbs(cv.sqrt(np.clip(buf.data, 0, 1)), alpha=255)
        self.disk.put(frame, packed)
        return packed


class RamPreview:
    def __init__(self, win):
        self.win = win
        self.g = win.graph
        self.timeline = win.timeline
        self.frames = {}
        self.size = 0
        self.key = None
        self.timer = QTimer(win)
        self.timer.timeout.connect(self.fill)
        self.pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="RotoPreview")
        self.pending = None
        self.job = None
        self.idle_state = None
        self.blocked = None
        self.decoded = 0
        self.disk_hits = 0
        self.priority = None
        self.block = []
        self.direction = 1
        QCoreApplication.instance().aboutToQuit.connect(self.shutdown)

    def shutdown(self):
        self.cancel()
        self.pool.shutdown(wait=True)

    def signature(self):
        data = self.g.to_dict()
        data["root"].pop("current_frame")
        for node in data["nodes"]:
            for field in ("x", "y", "width", "height", "tile_color"):
                node.pop(field, None)
            if node["class"] == "Read":
                path = node["knobs"]["file"]["value"]
                try:
                    node["modified"] = os.stat(path).st_mtime_ns
                except (OSError, TypeError, ValueError):
                    node["modified"] = None
        return json.dumps(data, sort_keys=True), self.g.cache_mb

    def cancel(self):
        self.timer.stop()
        if self.pending is not None:
            self.pending.cancel()
            self.pending = None
            self.decoded += self.job.decoder.count
            self.disk_hits += self.job.disk.hits
            if self.job.disk.error:
                self.win.statusBar().showMessage(
                    "Disk cache unavailable — " + self.job.disk.error, 8000
                )
            self.pool.submit(self.job.close)
            self.job = None

    def clear(self):
        if self.key is not None:
            self.blocked = self.key
        self.cancel()
        self.frames.clear()
        self.key = None
        self.size = 0
        self.timeline.scrubber.update()

    def eligible(self):
        v = self.win.viewer
        if (
            v.region is not None
            or v.canvas_2d.channel_mode.lower() == "depth"
            or v.btn_3d.isChecked()
            or v.btn_wipe.isChecked()
        ):
            return False
        viewer = self.g.get_viewer()
        if not viewer:
            return False
        slot = int(viewer.val("active_input", self.g.current_frame) or 1) - 1
        todo = [viewer.get_input(slot) or viewer.first_connected_input()]
        seen = set()
        while todo:
            node = todo.pop()
            if node is None or node.name in seen:
                continue
            seen.add(node.name)
            if node.NODE_CLASS == "RotoEngine" and not node.is_disabled:
                return True
            todo.extend(node.inputs.values())
        return False

    def invalidate(self, key):
        self.cancel()
        for f in changed_frames(self.key, key, self.frames, self.g):
            self.size -= self.frames.pop(f).nbytes
        self.key = key
        self.timeline.scrubber.update()

    def idle(self):
        if self.timeline.playing_dir:
            return
        if not self.eligible():
            self.cancel()
            self.idle_state = None
            return
        key = self.signature()
        state = (key, self.g.current_frame)
        if self.key and self.key != key:
            self.invalidate(key)
        if self.idle_state != state:
            self.idle_state = state
            self.priority = self.g.current_frame
            return
        if (
            not self.timer.isActive()
            and key != self.blocked
            and len(self.frames) < self.g.last_frame - self.g.first_frame + 1
        ):
            self.prepare()

    def schedule(self):
        # Read forward in short blocks even in reverse to avoid a seek per frame.
        g = self.g
        first, last = g.first_frame, g.last_frame
        count = last - first + 1
        if self.priority is not None:
            self.block.clear()
            self.next_frame = self.priority
            self.priority = None
            self.steps = 0
        elif self.timeline.playing_dir and self.steps >= max(48, int(g.fps * 4)):
            # Revisit the playhead once per block, keeping sequential decoding
            # within blocks. Fill earlier holes when the upcoming range is ready.
            ahead = (
                first
                + (
                    g.current_frame
                    - first
                    + self.direction * max(1, round(g.fps * 1.5))
                )
                % count
            )
            if ahead not in self.frames:
                self.next_frame = ahead
                self.block.clear()
            self.steps = 0
        if not self.block:
            for offset in range(count):
                f = first + (self.next_frame - first + offset * self.direction) % count
                if f in self.frames:
                    continue
                self.block = [f]
                if self.direction < 0:
                    while (
                        f > first and len(self.block) < 12 and f - 1 not in self.frames
                    ):
                        f -= 1
                        self.block.append(f)
                self.next_frame = f + self.direction
                break
        if not self.block:
            self.cancel()
            return
        self.rendering = self.block.pop()
        self.steps += 1
        self.pending = self.pool.submit(self.job.render, self.rendering)

    def prepare(self, direction=1):
        if not self.eligible():
            return False
        g = self.g
        key = self.signature()
        count = g.last_frame - g.first_frame + 1
        self.blocked = None
        self.direction = direction
        self.priority = g.current_frame
        if key != self.key:
            self.invalidate(key)
        if not self.frames and not self.timer.isActive():
            self.limit = int(g.cache_mb * 1048576 * 0.80)
            w, h = g.format.width, g.format.height
            canvas = self.win.viewer.canvas_2d
            if canvas.buf_a is not None:
                factor = getattr(canvas, "play_ratio", 1.0) / g.proxy_scale
                w, h = canvas.buf_a.width * factor, canvas.buf_a.height * factor
            self.scale = min(
                g.proxy_scale,
                960 / w,
                math.sqrt(0.98 * self.limit / (4 * w * h * count)),
            )
        if len(self.frames) == count:
            return False
        if not self.timer.isActive():
            self.job = PreviewJob(key[0], g.format, self.scale)
            self.schedule()
            self.timer.start(4)
        return True

    def fill(self):
        if self.pending is None or not self.pending.done():
            return
        g = self.g
        try:
            if not self.eligible():
                self.cancel()
                return
            key = self.signature()
            if key != self.key:
                self.invalidate(key)
                if self.timeline.playing_dir:
                    self.prepare(self.timeline.playing_dir)
                return
            packed = self.pending.result()
            if self.size + packed.nbytes > self.limit:
                raise ValueError("Increase RAM cache or shorten the playback range")
            f = self.rendering
            self.frames[f] = packed
            self.size += packed.nbytes
            g.trim_cache()
            self.timeline.scrubber.update()
            if len(self.frames) == g.last_frame - g.first_frame + 1:
                self.cancel()
            else:
                self.schedule()
        except Exception as exc:
            self.clear()
            self.win.statusBar().showMessage(f"RAM preview failed: {exc}", 10000)

    def read(self, frame):
        if frame not in self.frames or not self.eligible():
            return None
        key = self.signature()
        if key != self.key:
            self.invalidate(key)
            if self.timeline.playing_dir:
                self.prepare(self.timeline.playing_dir)
            if frame not in self.frames:
                return None
        self.g.cache_hits += 1
        return ImageBuffer(
            cv.LUT(self.frames[frame], LINEAR), metadata={"frame": str(frame)}
        )
