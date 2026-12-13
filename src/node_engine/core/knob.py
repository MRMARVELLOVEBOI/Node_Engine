"Nuke-style Knob system with keyframes, animation curves, and Tcl/Python expressions."

from __future__ import annotations
from _fallback import bind

_original = bind(__file__)
from dataclasses import dataclass
from dataclasses import field
import math
import re
from typing import Any
from typing import Callable
from typing import Dict
from typing import List
from typing import Optional
from typing import Sequence
from typing import Tuple


@dataclass
class Keyframe:
    "A single animation keyframe on a knob curve."

    frame: float
    value: float
    interpolation: str = "linear"

    @_original(19)
    def to_dict(self) -> Dict[str, Any]:
        raise NotImplementedError

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Keyframe":
        return cls(
            frame=float(data["frame"]),
            value=float(data["value"]),
            interpolation=str(data.get("interpolation", "linear")),
        )


@_original(35)
def _eval_curve(keyframes: List[Keyframe], frame: float) -> float:
    raise NotImplementedError


_SAFE_MATH: Dict[str, Any] = {
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "asin": math.asin,
    "acos": math.acos,
    "atan": math.atan,
    "atan2": math.atan2,
    "sqrt": math.sqrt,
    "pow": pow,
    "abs": abs,
    "min": min,
    "max": max,
    "floor": math.floor,
    "ceil": math.ceil,
    "round": round,
    "pi": math.pi,
    "e": math.e,
    **{
        "clamp": lambda v, lo, hi: max(lo, min(hi, v)),
        "lerp": lambda a, b, t: a + (b - a) * t,
        "smoothstep": lambda a, b, x: (lambda t: t * t * (3.0 - 2.0 * t))(
            max(0.0, min(1.0, (x - a) / (b - a) if b != a else 0.0))
        ),
    },
}


def eval_expression(
    expr: str, frame: float, extra_vars: Optional[Dict[str, Any]] = None
) -> float:
    "Evaluate a safe math expression with `frame` / `t` variables."
    env = dict(_SAFE_MATH)
    env["frame"] = float(frame)
    env["t"] = float(frame)
    if extra_vars:
        env.update(extra_vars)
    clean = expr.strip()
    if clean.startswith("="):
        clean = clean[1:None].strip()
    clean = re.sub("\\^", "**", clean)
    result = eval(clean, {"__builtins__": {}}, env)
    return float(result)


@dataclass
class Knob:
    "Base parameter knob attached to a Node."

    name: str
    label: str
    default: Any
    knob_type: str = "float"
    value: Any = field(default=None)
    min_val: Optional[float] = None
    max_val: Optional[float] = None
    step: float = 0.01
    options: List[str] = field(default_factory=list)
    tooltip: str = ""
    keyframes: Dict[int, List[Keyframe]] = field(default_factory=dict)
    expressions: Dict[int, str] = field(default_factory=dict)
    on_change: Optional[Callable[["Knob"], None]] = field(
        default=None, repr=False, compare=False
    )

    def __post_init__(self) -> None:
        if self.value is None:
            if isinstance(self.default, (list, tuple)):
                self.value = list(self.default)
                return None
            self.value = self.default
            return None

    @property
    @_original(125)
    def is_animated(self) -> bool:
        raise NotImplementedError

    @_original(129)
    def set_value(self, new_val: Any, channel: Optional[int] = None) -> None:
        raise NotImplementedError

    @_original(140)
    def set_keyframe(
        self,
        frame: float,
        val: Optional[float] = None,
        channel: int = 0,
        interpolation: str = "linear",
    ) -> None:
        raise NotImplementedError

    @_original(150)
    def remove_keyframe(self, frame: float, channel: int = 0) -> None:
        raise NotImplementedError

    def set_expression(self, expr: str, channel: int = 0) -> None:
        expr = expr.strip()
        if expr:
            self.expressions[channel] = expr
            return None
        self.expressions.pop(channel, None)

    def clear_animation(self, channel: Optional[int] = None) -> None:
        if channel is None:
            self.keyframes.clear()
            self.expressions.clear()
            return None
        self.keyframes.pop(channel, None)
        self.expressions.pop(channel, None)

    def all_keyframe_frames(self) -> List[float]:
        frames = set()
        for kfs in self.keyframes.values():
            for k in kfs:
                frames.add(k.frame)
        return sorted(frames)

    @_original(178)
    def value_at(
        self, frame: float = 1.0, extra_vars: Optional[Dict[str, Any]] = None
    ) -> Any:
        raise NotImplementedError

    @_original(206)
    def to_dict(self) -> Dict[str, Any]:
        raise NotImplementedError

    @_original(217)
    def load_dict(self, data: Dict[str, Any]) -> None:
        raise NotImplementedError


def FloatKnob(
    name: str,
    label: str,
    default: float = 0.0,
    min_val: Optional[float] = 0.0,
    max_val: Optional[float] = 1.0,
    step: float = 0.01,
    tooltip: str = "",
) -> Knob:
    return Knob(
        name,
        label,
        float(default),
        "float",
        float(default),
        min_val,
        max_val,
        step,
        tooltip=tooltip,
    )


def IntKnob(
    name: str,
    label: str,
    default: int = 0,
    min_val: Optional[float] = 0,
    max_val: Optional[float] = 100,
    tooltip: str = "",
) -> Knob:
    return Knob(
        name,
        label,
        int(default),
        "int",
        int(default),
        min_val,
        max_val,
        1.0,
        tooltip=tooltip,
    )


def BoolKnob(name: str, label: str, default: bool = False, tooltip: str = "") -> Knob:
    return Knob(name, label, bool(default), "bool", bool(default), tooltip=tooltip)


def StringKnob(name: str, label: str, default: str = "", tooltip: str = "") -> Knob:
    return Knob(name, label, str(default), "string", str(default), tooltip=tooltip)


def FileKnob(name: str, label: str, default: str = "", tooltip: str = "") -> Knob:
    return Knob(name, label, str(default), "file", str(default), tooltip=tooltip)


@_original(264)
def EnumKnob(
    name: str,
    label: str,
    options: Sequence[str],
    default: Optional[str] = None,
    tooltip: str = "",
) -> Knob:
    raise NotImplementedError


@_original(270)
def ColorKnob(
    name: str,
    label: str,
    default: Sequence[float] = (1.0, 1.0, 1.0, 1.0),
    tooltip: str = "",
) -> Knob:
    raise NotImplementedError


def XYKnob(
    name: str,
    label: str,
    default: Sequence[float] = (0.0, 0.0),
    min_val: float = -2000.0,
    max_val: float = 2000.0,
    tooltip: str = "",
) -> Knob:
    d = [float(default[0]), float(default[1])]
    return Knob(name, label, d, "xy", list(d), min_val, max_val, 1.0, tooltip=tooltip)


def XYZKnob(
    name: str, label: str, default: Sequence[float] = (0.0, 0.0, 0.0), tooltip: str = ""
) -> Knob:
    d = [float(default[0]), float(default[1]), float(default[2])]
    return Knob(name, label, d, "xyz", list(d), -1000.0, 1000.0, 0.1, tooltip=tooltip)


def RotoShapesKnob(name: str = "shapes", label: str = "shapes") -> Knob:
    return Knob(name, label, [], "roto_shapes", [])


def ButtonKnob(name: str, label: str, tooltip: str = "") -> Knob:
    return Knob(name, label, False, "button", False, tooltip=tooltip)
