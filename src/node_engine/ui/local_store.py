"""Local project recovery and disposable, versioned Roto Engine preview frames."""

import hashlib
import json
import os
from pathlib import Path
import re
import struct
import time
import uuid
import numpy as np
from PySide6.QtCore import QLockFile, QTimer, QCoreApplication
from PySide6.QtWidgets import QInputDialog
from ..core.graph import NodeGraph

ROOT = Path(
    os.getenv(
        "NODE_ENGINE_DATA",
        Path(os.getenv("LOCALAPPDATA", Path.home())) / "NodeEngine" / "1.0.3",
    )
)
CACHE = ROOT / "preview-v1"
LIMIT = 2 * 1024**3
FRAME_NAME = re.compile(r"[0-9a-f]{64}\.rgba")
HEADER = struct.Struct("<II16s")


def atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix("." + uuid.uuid4().hex + ".tmp")
    try:
        temp.write_bytes(data)
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def prune(clear=False):
    if not CACHE.is_dir():
        return
    files = []
    for path in CACHE.iterdir():
        if FRAME_NAME.fullmatch(path.name) and path.is_file() and not path.is_symlink():
            stat = path.stat()
            files.append((stat.st_mtime_ns, path, stat.st_size))
    size = 0
    for _, path, length in sorted(files, reverse=True):
        size += length
        if clear or size > LIMIT:
            path.unlink(missing_ok=True)


class DiskFrames:
    def __init__(self, snapshot, scale, fmt):
        self.base = hashlib.sha256(
            repr((snapshot, scale, fmt.width, fmt.height)).encode()
        )
        self.hits = 0
        self.writes = 0
        self.error = None

    def path(self, f):
        h = self.base.copy()
        h.update(str(f).encode())
        return CACHE / (h.hexdigest() + ".rgba")

    def get(self, f):
        path = self.path(f)
        try:
            with path.open("rb") as stream:
                w, h, digest = HEADER.unpack(stream.read(HEADER.size))
                if not 0 < w * h <= 16777216:
                    return
                data = stream.read(w * h * 4 + 1)
            if (
                len(data) != w * h * 4
                or hashlib.blake2b(data, digest_size=16).digest() != digest
            ):
                return
            result = np.frombuffer(data, np.uint8).reshape(h, w, 4)
            os.utime(path, None)
            self.hits += 1
            return result
        except (OSError, struct.error):
            return

    def put(self, f, packed):
        if self.error:
            return
        try:
            h, w, _ = packed.shape
            data = packed.tobytes()
            atomic(
                self.path(f),
                HEADER.pack(w, h, hashlib.blake2b(data, digest_size=16).digest())
                + data,
            )
            self.writes += 1
            if self.writes % 64 == 0:
                prune()
        except OSError as error:
            self.error = str(error)


class Recovery:
    def __init__(self, w):
        self.w = w
        self.folder = ROOT / "recovery"
        self.file = self.folder / (uuid.uuid4().hex + ".json")
        self.lock = QLockFile(str(self.file) + ".lock")
        self.last = self.snapshot()
        self.timer = QTimer(w)
        self.timer.timeout.connect(self.save)
        self.timer.start(30000)
        QCoreApplication.instance().aboutToQuit.connect(self.finish)
        self.action = w.studio.menu.addAction("Recover autosave…")
        self.action.triggered.connect(lambda: w.studio.safe(self.choose))
        if self.available():
            w.statusBar().showMessage(
                "Previous session available under Studio > Recover autosave", 12000
            )

    def snapshot(self):
        data = self.w.graph.to_dict()
        data["root"].pop("current_frame", None)
        return json.dumps(data, sort_keys=True)

    def save(self):
        try:
            current = self.snapshot()
            if current == self.last:
                return
            self.folder.mkdir(parents=True, exist_ok=True)
            if not self.lock.isLocked() and not self.lock.tryLock(0):
                raise OSError("Recovery file locked")
            data = self.w.graph.to_dict()
            data["original"] = str(self.w.current_file or "Untitled")
            atomic(self.file, json.dumps(data).encode())
            self.last = current
        except (OSError, ValueError, TypeError) as exc:
            self.w.statusBar().showMessage(f"Autosave failed — {exc}", 8000)

    def finish(self):
        self.timer.stop()
        if self.lock.isLocked():
            try:
                self.file.unlink(missing_ok=True)
            finally:
                self.lock.unlock()

    def available(self):
        sessions = {}
        for path in self.folder.glob("*.json"):
            if path == self.file:
                continue
            check = QLockFile(str(path) + ".lock")
            if not check.tryLock(0):
                continue
            try:
                stamp = time.strftime(
                    "%Y-%m-%d %H:%M:%S", time.localtime(path.stat().st_mtime)
                )
                name = json.loads(path.read_text(encoding="utf8")).get(
                    "original", "Untitled"
                )
                sessions[f"{stamp}   {name}   ({path.stem[:6]})"] = path
            except (ValueError, OSError, AttributeError):
                continue
            finally:
                check.unlock()
        return sessions

    def choose(self):
        sessions = self.available()
        if self.file.exists():
            sessions["Current session • latest autosave"] = self.file
        if not sessions:
            self.w.statusBar().showMessage("No recovery snapshots available", 6000)
            return
        label, ok = QInputDialog.getItem(
            self.w,
            "Recover as an unsaved project",
            "Choose a snapshot",
            sorted(sessions, reverse=True),
            0,
            False,
        )
        if ok:
            self.restore(sessions[label])

    def restore(self, path):
        data = json.loads(path.read_text(encoding="utf8"))
        test = NodeGraph()
        test.load_dict(data, False)
        self.w.timeline.stop_playback()
        self.w.graph.load_dict(data)
        self.w.current_file = None
        self.w.properties.clear_all()
        self.w.timeline.sync_from_graph()
        self.w.refresh_all()
        self.w.dag_view.frame_all()
        self.w.statusBar().showMessage(
            "Recovered " + data.get("original", "project") + " — use Save As", 10000
        )
