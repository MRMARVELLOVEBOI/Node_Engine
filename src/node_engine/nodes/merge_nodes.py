"Merge, Switch, Dissolve, and Copy channel nodes."

from __future__ import annotations
from _fallback import bind

_original = bind(__file__)
from typing import Dict
from typing import Optional
import numpy as np
from node_engine.core.image_buffer import ImageBuffer
from node_engine.core.knob import EnumKnob
from node_engine.core.knob import FloatKnob
from node_engine.core.knob import IntKnob
from node_engine.core.node import EvalContext
from node_engine.core.node import Node

MERGE_OPS = [
    *(
        "over",
        "under",
        "plus",
        "minus",
        "multiply",
        "screen",
        "overlay",
        "max",
        "min",
        "difference",
        "atop",
        "stencil",
        "mask",
        "copy",
    )
]


def divide(a, b):
    return np.divide(a, b, out=np.zeros_like(a), where=np.abs(b) > 1e-7)


BLENDS = {
    "average": lambda a, b: (a + b) * 0.5,
    "divide": divide,
    "from": lambda a, b: b - a,
    "geometric": lambda a, b: np.sqrt(np.maximum(a * b, 0)),
    "hypot": np.hypot,
    "exclusion": lambda a, b: a + b - 2 * a * b,
    "hard-light": lambda a, b: np.where(a < 0.5, 2 * a * b, 1 - 2 * (1 - a) * (1 - b)),
    "soft-light": lambda a, b: np.where(
        a < 0.5,
        b - (1 - 2 * a) * b * (1 - b),
        b
        + (2 * a - 1)
        * (
            np.where(b <= 0.25, ((16 * b - 12) * b + 4) * b, np.sqrt(np.maximum(b, 0)))
            - b
        ),
    ),
    "color-burn": lambda a, b: np.where(a <= 0, 0, 1 - np.minimum(1, divide(1 - b, a))),
    "color-dodge": lambda a, b: np.where(a >= 1, 1, np.minimum(1, divide(b, 1 - a))),
    "linear-light": lambda a, b: b + 2 * a - 1,
    "pin-light": lambda a, b: np.where(
        a < 0.5, np.minimum(b, 2 * a), np.maximum(b, 2 * a - 1)
    ),
    "in": lambda a, b: a * b[..., 3:4],
    "out": lambda a, b: a * (1 - b[..., 3:4]),
    "xor": lambda a, b: a * (1 - b[..., 3:4]) + b * (1 - a[..., 3:4]),
    "matte": lambda a, b: a * a[..., 3:4] + b * (1 - a[..., 3:4]),
}
MERGE_OPS.extend(BLENDS)


class Merge2Node(Node):
    NODE_CLASS = "Merge2"
    CATEGORY = "Merge"
    TILE_COLOR = "#4B5D93"
    INPUT_NAMES = [*("B", "A", "mask")]
    OPTIONAL_INPUTS = {"mask"}

    def _setup_knobs(self) -> None:
        self.add_knob(EnumKnob("operation", "operation", MERGE_OPS, "over"))
        self.add_knob(FloatKnob("mix", "mix", 1.0, 0.0, 1.0, 0.01))

    @_original(41)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError

    _original_process = process

    def process(self, inputs, ctx):
        op = self.val("operation", ctx.frame)
        if op not in BLENDS:
            return self._original_process(inputs, ctx)
        from .color_nodes import _apply_mix_and_mask

        b, a = inputs.get(0), inputs.get(1)
        if b is None and a is None:
            return None
        if b is None:
            b = ImageBuffer.zeros(a.width, a.height)
        if a is None:
            a = ImageBuffer.zeros(b.width, b.height)
        if a.shape != b.shape:
            a = a.resized(b.width, b.height)
        result = BLENDS[op](a.data, b.data)
        if op not in ("in", "out", "xor", "matte"):
            result[..., 3] = a.data[..., 3] + b.data[..., 3] * (1 - a.data[..., 3])
        return _apply_mix_and_mask(b, result, inputs.get(2), self.val("mix", ctx.frame))


class SwitchNode(Node):
    NODE_CLASS = "Switch"
    CATEGORY = "Merge"
    TILE_COLOR = "#4B5D93"
    INPUT_NAMES = [*("0", "1", "2", "3")]
    OPTIONAL_INPUTS = {*frozenset({"3", "1", "2"})}

    def _setup_knobs(self) -> None:
        self.add_knob(IntKnob("which", "which", 0, 0, 3))

    @_original(135)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError


class DissolveNode(Node):
    NODE_CLASS = "Dissolve"
    CATEGORY = "Merge"
    TILE_COLOR = "#4B5D93"
    INPUT_NAMES = ["0", "1"]

    def _setup_knobs(self) -> None:
        self.add_knob(FloatKnob("which", "which", 0.5, 0.0, 1.0, 0.01))

    @_original(149)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError


class CopyNode(Node):
    NODE_CLASS = "Copy"
    CATEGORY = "Channel"
    TILE_COLOR = "#9E4F55"
    INPUT_NAMES = ["B", "A"]

    @_original(170)
    def _setup_knobs(self) -> None:
        raise NotImplementedError

    @_original(174)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError
