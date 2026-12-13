"Viewer node supporting 9 numbered inputs (1..9)."

from __future__ import annotations
from _fallback import bind

_original = bind(__file__)
from typing import Dict
from typing import Optional
from node_engine.core.image_buffer import ImageBuffer
from node_engine.core.knob import IntKnob
from node_engine.core.node import EvalContext
from node_engine.core.node import Node


class ViewerNode(Node):
    NODE_CLASS = "Viewer"
    CATEGORY = "Views"
    TILE_COLOR = "#3A3A3A"
    INPUT_NAMES = [*("1", "2", "3", "4", "5", "6", "7", "8", "9")]
    OPTIONAL_INPUTS = set(INPUT_NAMES)

    def _setup_knobs(self) -> None:
        self.add_knob(IntKnob("active_input", "active input", 1, 1, 9))

    @_original(21)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError
