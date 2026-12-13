"Color grading, color correction, and OCIO nodes."

from __future__ import annotations
from _fallback import bind

_original = bind(__file__)
from typing import Dict
from typing import Optional
import numpy as np
from node_engine.core.image_buffer import ImageBuffer
from node_engine.core.knob import BoolKnob
from node_engine.core.knob import ColorKnob
from node_engine.core.knob import EnumKnob
from node_engine.core.knob import FloatKnob
from node_engine.core.node import EvalContext
from node_engine.core.node import Node
from node_engine.core.ocio_manager import COLORSPACES
from node_engine.core.ocio_manager import GLOBAL_OCIO


@_original(13)
def _apply_mix_and_mask(
    orig: ImageBuffer,
    modified_data: np.ndarray,
    mask_buf: Optional[ImageBuffer],
    mix: float,
) -> ImageBuffer:
    raise NotImplementedError


class GradeNode(Node):
    NODE_CLASS = "Grade"
    CATEGORY = "Color"
    TILE_COLOR = "#4B6993"
    INPUT_NAMES = ["input", "mask"]
    OPTIONAL_INPUTS = {"mask"}

    @_original(38)
    def _setup_knobs(self) -> None:
        raise NotImplementedError

    @_original(50)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError


class ColorCorrectNode(Node):
    NODE_CLASS = "ColorCorrect"
    CATEGORY = "Color"
    TILE_COLOR = "#4B6993"
    INPUT_NAMES = ["input", "mask"]
    OPTIONAL_INPUTS = {"mask"}

    @_original(87)
    def _setup_knobs(self) -> None:
        raise NotImplementedError

    @_original(98)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError


class SaturationNode(Node):
    NODE_CLASS = "Saturation"
    CATEGORY = "Color"
    TILE_COLOR = "#4B6993"
    INPUT_NAMES = ["input", "mask"]
    OPTIONAL_INPUTS = {"mask"}

    def _setup_knobs(self) -> None:
        self.add_knob(FloatKnob("saturation", "saturation", 1.0, 0.0, 4.0, 0.01))
        self.add_knob(FloatKnob("mix", "mix", 1.0, 0.0, 1.0, 0.01))

    @_original(153)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError


class HueShiftNode(Node):
    NODE_CLASS = "HueShift"
    CATEGORY = "Color"
    TILE_COLOR = "#4B6993"
    INPUT_NAMES = ["input", "mask"]
    OPTIONAL_INPUTS = {"mask"}

    def _setup_knobs(self) -> None:
        self.add_knob(
            FloatKnob("hue_rotation", "hue rotation", 0.0, -180.0, 180.0, 1.0)
        )
        self.add_knob(FloatKnob("saturation", "saturation", 1.0, 0.0, 3.0, 0.01))
        self.add_knob(FloatKnob("mix", "mix", 1.0, 0.0, 1.0, 0.01))

    @_original(177)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError


class InvertNode(Node):
    NODE_CLASS = "Invert"
    CATEGORY = "Color"
    TILE_COLOR = "#4B6993"
    INPUT_NAMES = ["input", "mask"]
    OPTIONAL_INPUTS = {"mask"}

    @_original(213)
    def _setup_knobs(self) -> None:
        raise NotImplementedError

    @_original(218)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError


class ClampNode(Node):
    NODE_CLASS = "Clamp"
    CATEGORY = "Color"
    TILE_COLOR = "#4B6993"
    INPUT_NAMES = ["input"]

    def _setup_knobs(self) -> None:
        self.add_knob(FloatKnob("minimum", "minimum", 0.0, -10.0, 10.0, 0.01))
        self.add_knob(FloatKnob("maximum", "maximum", 1.0, -10.0, 100.0, 0.01))

    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        src = inputs.get(0)
        if src is None:
            return None
        lo = float(self.val("minimum", ctx.frame))
        hi = float(self.val("maximum", ctx.frame))
        out = src.copy()
        out.data = np.clip(out.data, lo, hi).astype(np.float32)
        return out


class ExposureNode(Node):
    NODE_CLASS = "Exposure"
    CATEGORY = "Color"
    TILE_COLOR = "#4B6993"
    INPUT_NAMES = ["input", "mask"]
    OPTIONAL_INPUTS = {"mask"}

    def _setup_knobs(self) -> None:
        self.add_knob(FloatKnob("stops", "stops", 0.0, -8.0, 8.0, 0.05))
        self.add_knob(FloatKnob("mix", "mix", 1.0, 0.0, 1.0, 0.01))

    @_original(265)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError


class PremultNode(Node):
    NODE_CLASS = "Premult"
    CATEGORY = "Merge"
    TILE_COLOR = "#4B5D93"
    INPUT_NAMES = ["input"]

    @_original(281)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError


class UnpremultNode(Node):
    NODE_CLASS = "Unpremult"
    CATEGORY = "Merge"
    TILE_COLOR = "#4B5D93"
    INPUT_NAMES = ["input"]

    @_original(296)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError


class OCIOColorSpaceNode(Node):
    NODE_CLASS = "OCIOColorSpace"
    CATEGORY = "Color"
    TILE_COLOR = "#4B6993"
    INPUT_NAMES = ["input"]

    def _setup_knobs(self) -> None:
        spaces = GLOBAL_OCIO.available_colorspaces()
        self.add_knob(EnumKnob("in_colorspace", "in colorspace", spaces, "linear"))
        self.add_knob(EnumKnob("out_colorspace", "out colorspace", spaces, "sRGB"))

    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        src = inputs.get(0)
        if src is None:
            return None
        in_cs = str(self.val("in_colorspace", ctx.frame))
        out_cs = str(self.val("out_colorspace", ctx.frame))
        out = src.copy()
        out.data = GLOBAL_OCIO.convert(out.data, in_cs, out_cs)
        return out
