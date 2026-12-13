"Base Node class and EvalContext for the Node Engine DAG."

from __future__ import annotations
from _fallback import bind

_original = bind(__file__)
from dataclasses import dataclass
from dataclasses import field
import hashlib
import json
from typing import Any
from typing import Callable
from typing import Dict
from typing import List
from typing import Optional
from typing import Tuple
from .image_buffer import ImageBuffer
from .image_buffer import ImageFormat
from .image_buffer import STANDARD_FORMATS
from .knob import BoolKnob
from .knob import Knob
from .knob import StringKnob


@dataclass
class EvalContext:
    "Frame & pipeline settings passed during node graph evaluation."

    frame: int = 1
    proxy_scale: float = 1.0
    format: ImageFormat = field(default_factory=lambda: STANDARD_FORMATS["HD_1080"])
    fps: float = 24.0
    first_frame: int = 1
    last_frame: int = 100
    eval_fn: Optional[Callable[[Any, int], Optional[ImageBuffer]]] = field(
        default=None, repr=False, compare=False
    )


class Node:
    '\n    Base class for all Node Engine nodes.\n    Subclasses declare:\n      NODE_CLASS: str (e.g. "Grade", "Merge2")\n      CATEGORY: str (e.g. "Color", "Merge")\n      TILE_COLOR: str (hex color in DAG)\n      INPUT_NAMES: List[str] (e.g. ["B", "A", "mask"] or ["input"])\n      OPTIONAL_INPUTS: set[str]\n'

    NODE_CLASS: str = "Node"
    CATEGORY: str = "Other"
    TILE_COLOR: str = "#585858"
    INPUT_NAMES: List[str] = ["input"]
    OPTIONAL_INPUTS: set[str] = set()
    IS_3D: bool = False
    IS_BACKDROP: bool = False

    @_original(45)
    def __init__(
        self, name: Optional[str] = None, x: float = 0.0, y: float = 0.0
    ) -> None:
        raise NotImplementedError

    def _setup_knobs(self) -> None:
        "Override in subclasses to register node-specific knobs."
        return None

    def add_knob(self, knob: Knob) -> Knob:
        self.knobs[knob.name] = knob
        return knob

    def knob(self, name: str) -> Optional[Knob]:
        return self.knobs.get(name)

    def val(self, name: str, frame: float = 1.0) -> Any:
        k = self.knobs.get(name)
        if k is None:
            return None
        return k.value_at(frame)

    def set_val(self, name: str, value: Any) -> None:
        k = self.knobs.get(name)
        if k is not None:
            k.set_value(value)
            return None

    @property
    @_original(85)
    def is_disabled(self) -> bool:
        raise NotImplementedError

    @_original(90)
    def input_name(self, idx: int) -> str:
        raise NotImplementedError

    def input_index(self, name: str) -> int:
        if name in self.INPUT_NAMES:
            return self.INPUT_NAMES.index(name)
        return 0

    def set_input(self, idx: int, upstream: Optional["Node"]) -> None:
        if idx < 0:
            return None
        self.inputs[idx] = upstream

    def get_input(self, idx: int = 0) -> Optional["Node"]:
        return self.inputs.get(idx)

    def max_inputs(self) -> int:
        return len(self.INPUT_NAMES)

    @_original(111)
    def first_connected_input(self) -> Optional["Node"]:
        raise NotImplementedError

    @_original(117)
    def compute_hash(self, ctx: EvalContext, upstream_hashes: Dict[int, str]) -> str:
        "Deterministic hash of node state at ctx.frame + upstream hashes."
        raise NotImplementedError

    @_original(130)
    def is_time_dependent(self) -> bool:
        "True if any knob has animation/expressions or subclass overrides."
        raise NotImplementedError

    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        "Override in 2D image nodes to return an ImageBuffer."
        return inputs.get(0)

    def process_3d(self, inputs: Dict[int, Any], ctx: EvalContext) -> Any:
        "Override in 3D nodes to return 3D scene items/camera/lights."
        return None

    @_original(142)
    def to_dict(self) -> Dict[str, Any]:
        raise NotImplementedError

    @_original(155)
    def load_knobs_from_dict(self, data: Dict[str, Any]) -> None:
        raise NotImplementedError
