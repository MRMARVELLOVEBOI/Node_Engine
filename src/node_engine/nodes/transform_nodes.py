"2D Transform, Reformat, Crop, Mirror, and CornerPin2D nodes."

from __future__ import annotations
from _fallback import bind

_original = bind(__file__)
from typing import Dict
from typing import Optional
import cv2
import numpy as np
from node_engine.core.image_buffer import ImageBuffer
from node_engine.core.image_buffer import STANDARD_FORMATS
from node_engine.core.knob import BoolKnob
from node_engine.core.knob import EnumKnob
from node_engine.core.knob import FloatKnob
from node_engine.core.knob import IntKnob
from node_engine.core.knob import XYKnob
from node_engine.core.node import EvalContext
from node_engine.core.node import Node


class TransformNode(Node):
    NODE_CLASS = "Transform"
    CATEGORY = "Transform"
    TILE_COLOR = "#78588E"
    INPUT_NAMES = ["input"]

    @_original(19)
    def _setup_knobs(self) -> None:
        raise NotImplementedError

    @_original(28)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError


class ReformatNode(Node):
    NODE_CLASS = "Reformat"
    CATEGORY = "Transform"
    TILE_COLOR = "#78588E"
    INPUT_NAMES = ["input"]

    @_original(71)
    def _setup_knobs(self) -> None:
        raise NotImplementedError

    @_original(76)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError


class CropNode(Node):
    NODE_CLASS = "Crop"
    CATEGORY = "Transform"
    TILE_COLOR = "#78588E"
    INPUT_NAMES = ["input"]

    def _setup_knobs(self) -> None:
        self.add_knob(IntKnob("box_x", "x", 0, 0, 8192))
        self.add_knob(IntKnob("box_y", "y", 0, 0, 8192))
        self.add_knob(IntKnob("box_r", "r", 1920, 1, 8192))
        self.add_knob(IntKnob("box_t", "t", 1080, 1, 8192))
        self.add_knob(BoolKnob("reformat", "reformat", False))
        self.add_knob(FloatKnob("softness", "softness", 0.0, 0.0, 100.0, 1.0))

    @_original(134)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError


class MirrorNode(Node):
    NODE_CLASS = "Mirror"
    CATEGORY = "Transform"
    TILE_COLOR = "#78588E"
    INPUT_NAMES = ["input"]

    def _setup_knobs(self) -> None:
        self.add_knob(BoolKnob("horizontal", "Horizontal", False))
        self.add_knob(BoolKnob("vertical", "Vertical", False))

    @_original(162)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError


class CornerPin2DNode(Node):
    NODE_CLASS = "CornerPin2D"
    CATEGORY = "Transform"
    TILE_COLOR = "#78588E"
    INPUT_NAMES = ["input"]

    def _setup_knobs(self) -> None:
        self.add_knob(XYKnob("to1", "to1 (bottom-left)", [0.0, 0.0], -4000.0, 4000.0))
        self.add_knob(
            XYKnob("to2", "to2 (bottom-right)", [1920.0, 0.0], -4000.0, 4000.0)
        )
        self.add_knob(
            XYKnob("to3", "to3 (top-right)", [1920.0, 1080.0], -4000.0, 4000.0)
        )
        self.add_knob(XYKnob("to4", "to4 (top-left)", [0.0, 1080.0], -4000.0, 4000.0))

    @_original(186)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError
