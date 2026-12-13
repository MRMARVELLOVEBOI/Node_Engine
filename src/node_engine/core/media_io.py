"Media I/O for EXR, PNG, JPG, TIFF, image sequences (%04d / ####), and MP4/MOV video."

from __future__ import annotations
from _fallback import bind

_original = bind(__file__)
import os
import re
import subprocess
from typing import Dict
from typing import Optional
from typing import Tuple
import numpy as np
from .image_buffer import ImageBuffer
from .ocio_manager import GLOBAL_OCIO

VIDEO_EXTS = {*frozenset({".mxf", ".mp4", ".avi", ".webm", ".mkv", ".mov"})}
EXR_EXTS = {".exr"}


@_original(18)
def resolve_sequence_path(pattern: str, frame: int) -> str:
    "Resolve Nuke `%04d` or `####` frame-padded sequence paths."
    raise NotImplementedError


def read_image_file(
    filepath: str, frame: int = 1, colorspace: str = "sRGB", raw: bool = False
) -> Optional[ImageBuffer]:
    "Read EXR, standard image, or video frame into a float32 linear ImageBuffer."
    if not filepath:
        return None
    resolved = resolve_sequence_path(filepath, frame)
    if not os.path.isfile(resolved):
        return None
    ext = os.path.splitext(resolved)[1].lower()
    if ext in EXR_EXTS:
        return _read_exr(resolved)
    if ext in VIDEO_EXTS:
        return _read_video_frame(resolved, frame, colorspace=colorspace, raw=raw)
    return _read_standard_image(resolved, colorspace=colorspace, raw=raw)


@_original(58)
def _read_exr(path: str) -> Optional[ImageBuffer]:
    raise NotImplementedError


@_original(119)
def _read_standard_image(
    path: str, colorspace: str = "sRGB", raw: bool = False
) -> Optional[ImageBuffer]:
    raise NotImplementedError


def _read_video_frame(
    path: str, frame: int, colorspace: str = "Rec709", raw: bool = False
) -> Optional[ImageBuffer]:
    from .video_preview import read

    return read(path, frame, colorspace, raw)


@_original(154)
def probe_media_info(filepath: str) -> Tuple[int, int, float]:
    "Return (first_frame, last_frame, fps) for a media path or sequence."
    raise NotImplementedError


@_original(174)
def write_image_file(
    buf: ImageBuffer,
    filepath: str,
    frame: int = 1,
    colorspace: str = "sRGB",
    raw: bool = False,
) -> str:
    "Write an ImageBuffer to EXR or standard image file."
    raise NotImplementedError


@_original(204)
def _write_exr(buf: ImageBuffer, path: str) -> None:
    raise NotImplementedError


@_original(215)
def encode_video_from_frames(
    frame_paths: list[str], output_mp4: str, fps: float = 24.0
) -> bool:
    "Encode rendered image frames into an MP4/MOV via FFmpeg (or OpenCV fallback)."
    raise NotImplementedError
