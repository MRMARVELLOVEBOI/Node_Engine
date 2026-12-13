"3D / USD scene nodes and ScanlineRender software/OpenGL projection."

from __future__ import annotations
from _fallback import bind

_original = bind(__file__)
from dataclasses import dataclass
from dataclasses import field
import math
from typing import Any
from typing import Dict
from typing import List
from typing import Optional
from typing import Tuple
import cv2
import numpy as np
from node_engine.core.image_buffer import ImageBuffer
from node_engine.core.knob import ColorKnob
from node_engine.core.knob import FloatKnob
from node_engine.core.knob import IntKnob
from node_engine.core.knob import XYZKnob
from node_engine.core.node import EvalContext
from node_engine.core.node import Node


@dataclass
class Mesh3DObject:
    kind: str
    name: str
    translate: Tuple[float, float, float] = (0.0, 0.0, 0.0)
    rotate: Tuple[float, float, float] = (0.0, 0.0, 0.0)
    scale: Tuple[float, float, float] = (1.0, 1.0, 1.0)
    color: Tuple[float, float, float, float] = (0.8, 0.8, 0.8, 1.0)
    texture: Optional[ImageBuffer] = None


@dataclass
class CameraData:
    translate: Tuple[float, float, float] = (0.0, 0.0, 5.0)
    rotate: Tuple[float, float, float] = (0.0, 0.0, 0.0)
    focal: float = 50.0
    haperture: float = 24.576
    near: float = 0.1
    far: float = 1000.0


@dataclass
class LightData:
    kind: str = "point"
    translate: Tuple[float, float, float] = (3.0, 4.0, 5.0)
    color: Tuple[float, float, float] = (1.0, 1.0, 1.0)
    intensity: float = 1.0


@dataclass
class Scene3DData:
    objects: List[Mesh3DObject] = field(default_factory=list)
    lights: List[LightData] = field(default_factory=list)


@_original(50)
def _euler_matrix(rx: float, ry: float, rz: float) -> np.ndarray:
    raise NotImplementedError


@_original(61)
def _build_transform_4x4(
    t: Tuple[float, float, float],
    r: Tuple[float, float, float],
    s: Tuple[float, float, float],
) -> np.ndarray:
    raise NotImplementedError


class Camera3DNode(Node):
    NODE_CLASS = "Camera3D"
    CATEGORY = "3D"
    TILE_COLOR = "#8E3B46"
    INPUT_NAMES = []
    IS_3D = True

    @_original(77)
    def _setup_knobs(self) -> None:
        raise NotImplementedError

    def get_camera(self, frame: float) -> CameraData:
        t = self.val("translate", frame)
        r = self.val("rotate", frame)
        return CameraData(
            translate=(float(t[0]), float(t[1]), float(t[2])),
            rotate=(float(r[0]), float(r[1]), float(r[2])),
            focal=float(self.val("focal", frame)),
            haperture=float(self.val("haperture", frame)),
        )


class Card3DNode(Node):
    NODE_CLASS = "Card3D"
    CATEGORY = "3D"
    TILE_COLOR = "#8E3B46"
    INPUT_NAMES = ["img"]
    OPTIONAL_INPUTS = {"img"}
    IS_3D = True

    @_original(102)
    def _setup_knobs(self) -> None:
        raise NotImplementedError

    def get_mesh(self, tex: Optional[ImageBuffer], frame: float) -> Mesh3DObject:
        t = self.val("translate", frame)
        r = self.val("rotate", frame)
        s = self.val("scaling", frame)
        c = self.val("color", frame)
        return Mesh3DObject(
            kind="card",
            name=self.name,
            translate=(float(t[0]), float(t[1]), float(t[2])),
            rotate=(float(r[0]), float(r[1]), float(r[2])),
            scale=(float(s[0]), float(s[1]), float(s[2])),
            color=(float(c[0]), float(c[1]), float(c[2]), float(c[3])),
            texture=tex,
        )


class Sphere3DNode(Node):
    NODE_CLASS = "Sphere3D"
    CATEGORY = "3D"
    TILE_COLOR = "#8E3B46"
    INPUT_NAMES = ["img"]
    OPTIONAL_INPUTS = {"img"}
    IS_3D = True

    @_original(132)
    def _setup_knobs(self) -> None:
        raise NotImplementedError

    def get_mesh(self, tex: Optional[ImageBuffer], frame: float) -> Mesh3DObject:
        t = self.val("translate", frame)
        r = self.val("rotate", frame)
        s = self.val("scaling", frame)
        c = self.val("color", frame)
        return Mesh3DObject(
            kind="sphere",
            name=self.name,
            translate=(float(t[0]), float(t[1]), float(t[2])),
            rotate=(float(r[0]), float(r[1]), float(r[2])),
            scale=(float(s[0]), float(s[1]), float(s[2])),
            color=(float(c[0]), float(c[1]), float(c[2]), float(c[3])),
            texture=tex,
        )


class Cube3DNode(Node):
    NODE_CLASS = "Cube3D"
    CATEGORY = "3D"
    TILE_COLOR = "#8E3B46"
    INPUT_NAMES = ["img"]
    OPTIONAL_INPUTS = {"img"}
    IS_3D = True

    @_original(162)
    def _setup_knobs(self) -> None:
        raise NotImplementedError

    def get_mesh(self, tex: Optional[ImageBuffer], frame: float) -> Mesh3DObject:
        t = self.val("translate", frame)
        r = self.val("rotate", frame)
        s = self.val("scaling", frame)
        c = self.val("color", frame)
        return Mesh3DObject(
            kind="cube",
            name=self.name,
            translate=(float(t[0]), float(t[1]), float(t[2])),
            rotate=(float(r[0]), float(r[1]), float(r[2])),
            scale=(float(s[0]), float(s[1]), float(s[2])),
            color=(float(c[0]), float(c[1]), float(c[2]), float(c[3])),
            texture=tex,
        )


class Light3DNode(Node):
    NODE_CLASS = "Light3D"
    CATEGORY = "3D"
    TILE_COLOR = "#8E3B46"
    INPUT_NAMES = []
    IS_3D = True

    @_original(191)
    def _setup_knobs(self) -> None:
        raise NotImplementedError


class Scene3DNode(Node):
    NODE_CLASS = "Scene3D"
    CATEGORY = "3D"
    TILE_COLOR = "#8E3B46"
    INPUT_NAMES = [*("0", "1", "2", "3")]
    OPTIONAL_INPUTS = {*frozenset({"3", "2", "1", "0"})}
    IS_3D = True


class TransformGeoNode(Node):
    NODE_CLASS = "TransformGeo"
    CATEGORY = "3D"
    TILE_COLOR = "#8E3B46"
    INPUT_NAMES = ["geo"]
    IS_3D = True

    @_original(213)
    def _setup_knobs(self) -> None:
        raise NotImplementedError


@_original(219)
def collect_scene_objects(
    node: Optional[Node], ctx: EvalContext, graph_eval_fn=None
) -> Scene3DData:
    "Recursively collect 3D geometry & lights from Scene3D / Card3D / Sphere3D / Cube3D / TransformGeo."
    raise NotImplementedError


class ScanlineRenderNode(Node):
    NODE_CLASS = "ScanlineRender"
    CATEGORY = "3D"
    TILE_COLOR = "#8E3B46"
    INPUT_NAMES = [*("bg", "obj/scn", "cam")]
    OPTIONAL_INPUTS = {"bg", "cam"}

    def _setup_knobs(self) -> None:
        self.add_knob(IntKnob("samples", "antialiasing", 1, 1, 4))
        self.add_knob(FloatKnob("ambient", "ambient light", 0.25, 0.0, 1.0, 0.05))

    def is_time_dependent(self) -> bool:
        return True

    @_original(275)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError
