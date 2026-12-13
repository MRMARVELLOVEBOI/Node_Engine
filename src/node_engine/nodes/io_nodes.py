"I/O, generator, utility, and organization nodes (Read, Write, Constant, CheckerBoard, ColorBars, Dot, BackdropNode)."

from __future__ import annotations
from _fallback import bind

_original = bind(__file__)
import os
from typing import Dict
from typing import Optional
import numpy as np
from node_engine.core.image_buffer import ImageBuffer
from node_engine.core.knob import BoolKnob
from node_engine.core.knob import ButtonKnob
from node_engine.core.knob import ColorKnob
from node_engine.core.knob import EnumKnob
from node_engine.core.knob import FileKnob
from node_engine.core.knob import FloatKnob
from node_engine.core.knob import IntKnob
from node_engine.core.knob import StringKnob
from node_engine.core.media_io import read_image_file
from node_engine.core.media_io import write_image_file
from node_engine.core.node import EvalContext
from node_engine.core.node import Node
from node_engine.core.ocio_manager import COLORSPACES


def _target_dims(ctx: EvalContext) -> tuple[int, int]:
    w = max(16, int(round(ctx.format.width * ctx.proxy_scale)))
    h = max(16, int(round(ctx.format.height * ctx.proxy_scale)))
    return (w, h)


class ReadNode(Node):
    NODE_CLASS = "Read"
    CATEGORY = "Image"
    TILE_COLOR = "#8C6D3B"
    INPUT_NAMES = []

    @_original(27)
    def _setup_knobs(self) -> None:
        raise NotImplementedError

    def is_time_dependent(self) -> bool:
        return True

    @_original(40)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError

    _read_original = process

    def process(self, inputs, ctx):
        from ..core.video_preview import preview
        from ..core.media_io import VIDEO_EXTS
        from dataclasses import replace

        if (
            preview()
            and os.path.splitext(str(self.val("file", ctx.frame)))[1].lower()
            in VIDEO_EXTS
        ):
            return self._read_original(inputs, replace(ctx, proxy_scale=1.0))
        return self._read_original(inputs, ctx)


class WriteNode(Node):
    NODE_CLASS = "Write"
    CATEGORY = "Image"
    TILE_COLOR = "#9E6A2A"
    INPUT_NAMES = ["input"]

    @_original(91)
    def _setup_knobs(self) -> None:
        raise NotImplementedError

    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        return inputs.get(0)

    @_original(101)
    def execute_frame(self, buf: ImageBuffer, frame: int) -> Optional[str]:
        raise NotImplementedError


class ConstantNode(Node):
    NODE_CLASS = "Constant"
    CATEGORY = "Image"
    TILE_COLOR = "#6A5D4D"
    INPUT_NAMES = []

    @_original(116)
    def _setup_knobs(self) -> None:
        raise NotImplementedError

    @_original(121)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError


class CheckerBoardNode(Node):
    NODE_CLASS = "CheckerBoard"
    CATEGORY = "Image"
    TILE_COLOR = "#6A5D4D"
    INPUT_NAMES = []

    @_original(137)
    def _setup_knobs(self) -> None:
        raise NotImplementedError

    @_original(145)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError


class ColorBarsNode(Node):
    NODE_CLASS = "ColorBars"
    CATEGORY = "Image"
    TILE_COLOR = "#6A5D4D"
    INPUT_NAMES = []

    def _setup_knobs(self) -> None:
        self.add_knob(FloatKnob("barintensity", "bar intensity", 0.75, 0.0, 1.0, 0.01))

    @_original(173)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError


class DotNode(Node):
    NODE_CLASS = "Dot"
    CATEGORY = "Other"
    TILE_COLOR = "#444444"
    INPUT_NAMES = ["input"]

    @_original(209)
    def __init__(
        self, name: Optional[str] = None, x: float = 0.0, y: float = 0.0
    ) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        return inputs.get(0)


class BackdropNode(Node):
    NODE_CLASS = "BackdropNode"
    CATEGORY = "Other"
    TILE_COLOR = "#3A4B5C"
    INPUT_NAMES = []
    IS_BACKDROP = True

    @_original(225)
    def __init__(
        self, name: Optional[str] = None, x: float = 0.0, y: float = 0.0
    ) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    @_original(230)
    def _setup_knobs(self) -> None:
        raise NotImplementedError

    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        return None
