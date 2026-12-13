"""Sequential NVDEC preview reader, confined to the RAM preview worker."""

import json
import os
import shutil
import subprocess
from fractions import Fraction
from functools import lru_cache

import cv2 as cv
import numpy as np

HIDDEN = getattr(subprocess, "CREATE_NO_WINDOW", 0)


@lru_cache(16)
def probe(path, modified):
    ffmpeg = shutil.which("ffmpeg")
    probe_exe = shutil.which("ffprobe")
    if not ffmpeg or not probe_exe:
        return None
    info = subprocess.check_output(
        [
            probe_exe,
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_streams",
            "-of",
            "json",
            path,
        ],
        creationflags=HIDDEN,
        stderr=subprocess.DEVNULL,
        timeout=5,
    )
    stream = json.loads(info)["streams"][0]
    codec = stream["codec_name"]
    if (
        codec not in ("h264", "hevc", "av1", "vp9")
        or stream.get("pix_fmt") != "yuv420p"
        or stream["avg_frame_rate"] != stream["r_frame_rate"]
        or float(stream.get("start_time", 0)) != 0
        or any(item.get("rotation") for item in stream.get("side_data_list", []))
    ):
        return None
    return (
        ffmpeg,
        codec,
        Fraction(stream["avg_frame_rate"]),
        int(stream["nb_frames"]),
        stream["width"],
        stream["height"],
    )


class Decoder:
    def __init__(self):
        self.proc = None
        self.failed = set()
        self.count = 0

    def close(self):
        if self.proc is not None:
            self.proc.stdout.close()
            if self.proc.poll() is None:
                self.proc.kill()
            self.proc.wait()
            self.proc = None

    def read(self, path, frame, scale):
        key = path, os.stat(path).st_mtime_ns
        if key in self.failed:
            return None
        try:
            spec = probe(*key)
            if not spec:
                return None
            exe, codec, fps, total, w, h = spec
            index = min(total - 1, max(0, int(frame) - 1))
            width, height = max(16, round(w * scale)), max(16, round(h * scale))
            dw, dh = width + width % 2, height + height % 2
            identity = key, dw, dh
            if (
                self.proc is None
                or self.identity != identity
                or not 0 <= index - self.position <= 8
            ):
                self.close()
                args = [
                    exe,
                    "-nostdin",
                    "-v",
                    "error",
                    "-hwaccel",
                    "cuda",
                    "-c:v",
                    codec + "_cuvid",
                    "-resize",
                    f"{dw}x{dh}",
                    "-ss",
                    f"{float(index / fps):.8f}",
                    "-i",
                    path,
                    "-map",
                    "0:v:0",
                    "-an",
                    "-sn",
                    "-fps_mode",
                    "passthrough",
                    "-threads",
                    "1",
                    "-pix_fmt",
                    "bgr24",
                    "-f",
                    "rawvideo",
                    "pipe:1",
                ]
                self.proc = subprocess.Popen(
                    args,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.DEVNULL,
                    stdin=subprocess.DEVNULL,
                    creationflags=HIDDEN,
                )
                self.identity = identity
                self.position = index
            while self.position <= index:
                data = self.proc.stdout.read(dw * dh * 3)
                if len(data) != dw * dh * 3:
                    raise EOFError()
                self.position += 1
            image = np.frombuffer(data, np.uint8).reshape(dh, dw, 3)
            if (width, height) != (dw, dh):
                image = cv.resize(image, (width, height))
            self.count += 1
            return image, total
        except (
            OSError,
            ValueError,
            KeyError,
            IndexError,
            EOFError,
            ZeroDivisionError,
            subprocess.SubprocessError,
        ):
            self.close()
            self.failed.add(key)
            return None
