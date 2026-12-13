"Time manipulation nodes: FrameHold and TimeOffset."

from __future__ import annotations
from typing import Dict
from typing import Optional
from node_engine.core.image_buffer import ImageBuffer
from node_engine.core.knob import IntKnob
from node_engine.core.node import EvalContext
from node_engine.core.node import Node


class FrameHoldNode(Node):
    NODE_CLASS = "FrameHold"
    CATEGORY = "Time"
    TILE_COLOR = "#6A7C58"
    INPUT_NAMES = ["input"]

    def _setup_knobs(self) -> None:
        self.add_knob(IntKnob("first_frame", "frame", 1, -10000, 100000))

    def is_time_dependent(self) -> bool:
        return True

    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        return inputs.get(0)


class TimeOffsetNode(Node):
    NODE_CLASS = "TimeOffset"
    CATEGORY = "Time"
    TILE_COLOR = "#6A7C58"
    INPUT_NAMES = ["input"]

    def _setup_knobs(self) -> None:
        self.add_knob(IntKnob("time_offset", "time offset (frames)", 0, -10000, 10000))

    def is_time_dependent(self) -> bool:
        return True

    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        return inputs.get(0)
