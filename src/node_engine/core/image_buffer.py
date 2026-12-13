"32-bit float linear RGBA image buffer with auxiliary channels and metadata."

from __future__ import annotations
from _fallback import bind

_original = bind(__file__)
from dataclasses import dataclass
from dataclasses import field
from typing import Dict
from typing import Optional
from typing import Tuple
import numpy as np


@dataclass
class ImageFormat:
    "Represents a Nuke-style format specification."

    name: str
    width: int
    height: int
    pixel_aspect: float = 1.0

    def __str__(self) -> str:
        return f"{self.name} ({self.width}x{self.height})"


STANDARD_FORMATS: Dict[str, ImageFormat] = {
    "HD_1080": ImageFormat("HD_1080", 1920, 1080),
    "HD_720": ImageFormat("HD_720", 1280, 720),
    "UHD_4K": ImageFormat("UHD_4K", 3840, 2160),
    "2K_DCP": ImageFormat("2K_DCP", 2048, 1080),
    "Square_1080": ImageFormat("Square_1080", 1080, 1080),
    "Vertical_1080": ImageFormat("Vertical_1080", 1080, 1920),
    "NTSC": ImageFormat("NTSC", 720, 486, 0.91),
    "PAL": ImageFormat("PAL", 720, 576, 1.09),
}


@dataclass
class ImageBuffer:
    "\n    32-bit float linear RGBA buffer (`H x W x 4`, float32), matching Nuke's\n    internal linear-light compositing pipeline.\n"

    data: np.ndarray
    channels: Dict[str, np.ndarray] = field(default_factory=dict)
    metadata: Dict[str, str] = field(default_factory=dict)
    bbox: Optional[Tuple[int, int, int, int]] = None

    @_original(47)
    def __post_init__(self) -> None:
        raise NotImplementedError

    @property
    def height(self) -> int:
        return int(self.data.shape[0])

    @property
    def width(self) -> int:
        return int(self.data.shape[1])

    @property
    def shape(self) -> Tuple[int, int, int]:
        return self.data.shape

    @classmethod
    def zeros(cls, width: int, height: int) -> "ImageBuffer":
        return cls(np.zeros((height, width, 4), dtype=np.float32))

    @classmethod
    def solid(
        cls,
        width: int,
        height: int,
        r: float = 0.0,
        g: float = 0.0,
        b: float = 0.0,
        a: float = 1.0,
    ) -> "ImageBuffer":
        arr = np.empty((height, width, 4), dtype=np.float32)
        arr[..., 0] = r
        arr[..., 1] = g
        arr[..., 2] = b
        arr[..., 3] = a
        return cls(arr)

    @_original(102)
    def copy(self) -> "ImageBuffer":
        raise NotImplementedError

    @_original(111)
    def resized(self, width: int, height: int) -> "ImageBuffer":
        raise NotImplementedError

    @_original(123)
    def sample_pixel(
        self, x: int, y: int
    ) -> Optional[Tuple[float, float, float, float]]:
        raise NotImplementedError

    def get_channel_view(self, mode: str = "rgba") -> np.ndarray:
        "\n        Return HxWx4 float32 view for the requested channel display mode:\n        'rgba', 'rgb', 'r', 'g', 'b', 'a', 'luminance', 'depth'.\n        "
        mode = mode.lower()
        if mode == "rgba":
            return self.data
        if mode == "rgb":
            out = self.data.copy()
            out[..., 3] = 1.0
            return out
        if mode == "r":
            c = self.data[..., 0]
            return np.stack([c, c, c, np.ones_like(c)], axis=-1)
        if mode == "g":
            c = self.data[..., 1]
            return np.stack([c, c, c, np.ones_like(c)], axis=-1)
        if mode == "b":
            c = self.data[..., 2]
            return np.stack([c, c, c, np.ones_like(c)], axis=-1)
        if mode == "a":
            c = self.data[..., 3]
            return np.stack([c, c, c, np.ones_like(c)], axis=-1)
        if mode == "luminance":
            lum = (
                0.2126 * self.data[..., 0]
                + 0.7152 * self.data[..., 1]
                + 0.0722 * self.data[..., 2]
            )
            return np.stack([lum, lum, lum, np.ones_like(lum)], axis=-1)
        if mode == "depth":
            if "depth.Z" in self.channels:
                d = self.channels["depth.Z"]
            elif "depth" in self.channels:
                d = self.channels["depth"]
            else:
                d = np.zeros((self.height, self.width), dtype=np.float32)
            return np.stack([d, d, d, np.ones_like(d)], axis=-1)
        return self.data

    @_original(170)
    def to_display_uint8(
        self,
        channel_mode: str = "rgba",
        gain: float = 1.0,
        gamma: float = 1.0,
        apply_srgb: bool = True,
    ) -> np.ndarray:
        "\n        Convert linear float32 RGBA to 8-bit display RGBA with gain, gamma,\n        and linear->sRGB OETF (plus checkerboard compositing for alpha in viewer if needed).\n"
        raise NotImplementedError


def linear_to_srgb(arr: np.ndarray) -> np.ndarray:
    "Piecewise IEC 61966-2-1 linear -> sRGB transfer."
    clipped = np.maximum(arr, 0.0)
    return np.where(
        clipped <= 0.0031308,
        clipped * 12.92,
        1.055 * np.power(clipped, 0.4166666666666667) - 0.055,
    )


def srgb_to_linear(arr: np.ndarray) -> np.ndarray:
    "Piecewise IEC 61966-2-1 sRGB -> linear transfer."
    clipped = np.maximum(arr, 0.0)
    return np.where(
        clipped <= 0.04045, clipped / 12.92, np.power((clipped + 0.055) / 1.055, 2.4)
    )
