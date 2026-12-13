"""Sequential video reads and a display-only proxy path."""

from collections import OrderedDict
from functools import lru_cache
from threading import local
from contextlib import contextmanager
import os
import cv2 as cv
import numpy as np
from .image_buffer import ImageBuffer
from .ocio_manager import GLOBAL_OCIO

_tls = local()


def preview():
    return getattr(_tls, "scale", None)


def live_playback():
    return getattr(_tls, "live", False)


@contextmanager
def preview_scale(scale, *, live=False, decoder=None):
    prior_decoder = getattr(_tls, "decoder", None)
    _tls.decoder = decoder
    previous_live = live_playback()
    _tls.live = live
    previous = preview()
    _tls.scale = scale
    try:
        yield
    finally:
        _tls.scale = previous
        _tls.live = previous_live
        _tls.decoder = prior_decoder


def close_clips():
    for cap in getattr(_tls, "clips", {}).values():
        cap.release()
    _tls.clips = OrderedDict()


def capture(path):
    if not hasattr(_tls, "clips"):
        close_clips()
    clips = _tls.clips
    key = (path, os.stat(path).st_mtime_ns)
    cap = clips.pop(key, None)
    if cap is None:
        cap = cv.VideoCapture(path)
        if not cap.isOpened():
            return None
    clips[key] = cap
    if len(clips) > 3:
        clips.popitem(last=False)[1].release()
    return cap


@lru_cache(8)
def linear_lut(space):
    table = np.ones((1, 256, 4), np.float32)
    table[0, :, :3] = np.arange(256, dtype=np.float32)[:, None] / 255.0
    if space != "linear":
        table = GLOBAL_OCIO.convert(table, space, "linear")
    return np.ascontiguousarray(table[0, :, 0])


def read(path, frame, colorspace, raw):
    scale = preview()
    decoder = getattr(_tls, "decoder", None)
    decoded = (
        decoder.read(path, frame, scale) if decoder and scale and scale <= 1 else None
    )
    if decoded is not None:
        bgr, total = decoded
    else:
        cap = capture(path)
        if cap is None:
            return None
        total = int(cap.get(cv.CAP_PROP_FRAME_COUNT)) or 1
        target = max(0, min(total - 1, int(frame) - 1))
        gap = target - int(cap.get(cv.CAP_PROP_POS_FRAMES))
        if 0 < gap <= 8:
            for _ in range(gap):
                if not cap.grab():
                    return None
        elif gap:
            cap.set(cv.CAP_PROP_POS_FRAMES, target)
        ok, bgr = cap.read()
        if not ok:
            return None
        if scale and scale < 1:
            h, w = bgr.shape[:2]
            bgr = cv.resize(
                bgr,
                (max(16, round(w * scale)), max(16, round(h * scale))),
                interpolation=cv.INTER_LINEAR,
            )
    rgba = cv.cvtColor(bgr, cv.COLOR_BGR2RGBA)
    if scale and (raw or colorspace in ("sRGB", "Rec709", "linear")):
        data = cv.LUT(rgba, linear_lut("linear" if raw else colorspace))
        data[..., 3] = 1.0
    else:
        data = rgba.astype(np.float32) / 255.0
        if not raw and colorspace != "linear":
            data = GLOBAL_OCIO.convert(data, colorspace, "linear")
    return ImageBuffer(
        data, metadata=dict(file=path, frame=str(frame), total_frames=str(total))
    )
