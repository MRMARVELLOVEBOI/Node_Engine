"OpenColorIO (OCIO) color space conversion manager with built-in Nuke LUT fallbacks."

from __future__ import annotations
from _fallback import bind

_original = bind(__file__)
import os
from typing import List
from typing import Optional
import numpy as np
from .image_buffer import linear_to_srgb
from .image_buffer import srgb_to_linear

COLORSPACES: List[str] = [
    *(
        "linear",
        "sRGB",
        "Rec709",
        "ACEScg",
        "ACES2065-1",
        "AlexaV3LogC",
        "Cineon",
        "Gamma2.2",
    )
]


class OCIOManager:
    "\n    Wraps PyOpenColorIO when available (including Nuke's OCIO configs if present),\n    with deterministic analytic fallback transforms for linear/sRGB/Rec709/ACEScg/LogC/Cineon.\n"

    def __init__(self, config_path: Optional[str] = None) -> None:
        self.ocio_config = None
        self.config_name = "Nuke Built-in (Linear / sRGB / ACEScg)"
        self._init_ocio(config_path)

    @_original(34)
    def _init_ocio(self, config_path: Optional[str]) -> None:
        raise NotImplementedError

    @_original(70)
    def available_colorspaces(self) -> List[str]:
        raise NotImplementedError

    @_original(84)
    def convert(self, rgba: np.ndarray, src: str, dst: str) -> np.ndarray:
        raise NotImplementedError

    @staticmethod
    @_original(109)
    def _to_linear(rgb: np.ndarray, space: str) -> np.ndarray:
        raise NotImplementedError

    @staticmethod
    @_original(139)
    def _from_linear(rgb: np.ndarray, space: str) -> np.ndarray:
        raise NotImplementedError


GLOBAL_OCIO = OCIOManager()
