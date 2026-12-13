"Keying and Roto masking nodes: Keyer, ScreenKeyer (chroma + spill suppress), and Roto."

from __future__ import annotations
from _fallback import bind

_original = bind(__file__)
from typing import Dict
from typing import List
from typing import Optional
import cv2
import numpy as np
from node_engine.core.image_buffer import ImageBuffer
from node_engine.core.knob import BoolKnob
from node_engine.core.knob import ColorKnob
from node_engine.core.knob import EnumKnob
from node_engine.core.knob import FloatKnob
from node_engine.core.knob import RotoShapesKnob
from node_engine.core.node import EvalContext
from node_engine.core.node import Node


class KeyerNode(Node):
    NODE_CLASS = "Keyer"
    CATEGORY = "Keyer"
    TILE_COLOR = "#3A804D"
    INPUT_NAMES = ["input", "mask"]
    OPTIONAL_INPUTS = {"mask"}

    @_original(20)
    def _setup_knobs(self) -> None:
        raise NotImplementedError

    @_original(34)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError


class ScreenKeyerNode(Node):
    "\n    Chroma screen keyer (Green / Blue) with normalized screen-color extraction,\n    clip black/white, matte erode/soften, spill suppression, and premult output.\n"

    NODE_CLASS = "ScreenKeyer"
    CATEGORY = "Keyer"
    TILE_COLOR = "#3A804D"
    INPUT_NAMES = ["input", "mask"]
    OPTIONAL_INPUTS = {"mask"}

    @_original(89)
    def _setup_knobs(self) -> None:
        raise NotImplementedError

    @_original(102)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError


class RotoNode(Node):
    NODE_CLASS = "Roto"
    CATEGORY = "Draw"
    TILE_COLOR = "#4A7D66"
    INPUT_NAMES = ["bg"]
    OPTIONAL_INPUTS = {"bg"}

    @_original(188)
    def _setup_knobs(self) -> None:
        raise NotImplementedError

    @_original(196)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError

    _base_process = process

    def is_time_dependent(self):
        return super().is_time_dependent() or any(
            "frame_points" in s or len(s.get("shape_keys", {})) > 1
            for s in self.val("shapes") or []
        )

    def process(self, inputs, ctx):
        raw = self.val("shapes", ctx.frame) or []
        stack = next((s.get("_roto_layers") for s in raw if s.get("_roto_layers")), [])
        visible = {x.get("name"): x.get("visible", True) for x in stack}
        shapes = [s for s in raw if visible.get(s.get("layer", "Layer 1"), True)]
        advanced = any(
            "shape_keys" in s or "frame_points" in s or "tool" in s for s in shapes
        )
        if shapes == raw and not advanced:
            return self._base_process(inputs, ctx)
        import copy

        local = copy.copy(self)
        local.knobs = self.knobs.copy()
        local.knobs["shapes"] = RotoShapesKnob()
        from .curves import path, at_frame

        local.set_val(
            "shapes",
            [
                dict(s, points=path(at_frame(s, ctx.frame), ctx.frame).tolist())
                if advanced
                else s
                for s in shapes
            ],
        )
        return local._base_process(inputs, ctx)
