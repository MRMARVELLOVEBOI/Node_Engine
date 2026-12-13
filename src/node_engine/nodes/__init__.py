"Node registry, categories, colors, and Nuke keyboard shortcuts."

from __future__ import annotations
from typing import Dict
from typing import List
from typing import Tuple
from typing import Type
from node_engine.core.node import Node
from node_engine.nodes.color_nodes import ClampNode
from node_engine.nodes.color_nodes import ColorCorrectNode
from node_engine.nodes.color_nodes import ExposureNode
from node_engine.nodes.color_nodes import GradeNode
from node_engine.nodes.color_nodes import HueShiftNode
from node_engine.nodes.color_nodes import InvertNode
from node_engine.nodes.color_nodes import OCIOColorSpaceNode
from node_engine.nodes.color_nodes import PremultNode
from node_engine.nodes.color_nodes import SaturationNode
from node_engine.nodes.color_nodes import UnpremultNode
from node_engine.nodes.filter_nodes import BlurNode
from node_engine.nodes.filter_nodes import DefocusNode
from node_engine.nodes.filter_nodes import EdgeDetectNode
from node_engine.nodes.filter_nodes import ErodeNode
from node_engine.nodes.filter_nodes import GlowNode
from node_engine.nodes.filter_nodes import NoiseNode
from node_engine.nodes.filter_nodes import SharpenNode
from node_engine.nodes.io_nodes import BackdropNode
from node_engine.nodes.io_nodes import CheckerBoardNode
from node_engine.nodes.io_nodes import ColorBarsNode
from node_engine.nodes.io_nodes import ConstantNode
from node_engine.nodes.io_nodes import DotNode
from node_engine.nodes.io_nodes import ReadNode
from node_engine.nodes.io_nodes import WriteNode
from node_engine.nodes.keyer_nodes import KeyerNode
from node_engine.nodes.keyer_nodes import RotoNode
from node_engine.nodes.keyer_nodes import ScreenKeyerNode
from node_engine.nodes.merge_nodes import CopyNode
from node_engine.nodes.merge_nodes import DissolveNode
from node_engine.nodes.merge_nodes import Merge2Node
from node_engine.nodes.merge_nodes import SwitchNode
from node_engine.nodes.nodes_3d import Camera3DNode
from node_engine.nodes.nodes_3d import Card3DNode
from node_engine.nodes.nodes_3d import Cube3DNode
from node_engine.nodes.nodes_3d import Light3DNode
from node_engine.nodes.nodes_3d import ScanlineRenderNode
from node_engine.nodes.nodes_3d import Scene3DNode
from node_engine.nodes.nodes_3d import Sphere3DNode
from node_engine.nodes.nodes_3d import TransformGeoNode
from node_engine.nodes.time_nodes import FrameHoldNode
from node_engine.nodes.time_nodes import TimeOffsetNode
from node_engine.nodes.transform_nodes import CornerPin2DNode
from node_engine.nodes.transform_nodes import CropNode
from node_engine.nodes.transform_nodes import MirrorNode
from node_engine.nodes.transform_nodes import ReformatNode
from node_engine.nodes.transform_nodes import TransformNode
from node_engine.nodes.viewer_node import ViewerNode

ALL_NODE_CLASSES: List[Type[Node]] = [
    ReadNode,
    WriteNode,
    ConstantNode,
    CheckerBoardNode,
    ColorBarsNode,
    RotoNode,
    NoiseNode,
    FrameHoldNode,
    TimeOffsetNode,
    CopyNode,
    GradeNode,
    ColorCorrectNode,
    SaturationNode,
    HueShiftNode,
    ExposureNode,
    InvertNode,
    ClampNode,
    OCIOColorSpaceNode,
    BlurNode,
    SharpenNode,
    GlowNode,
    DefocusNode,
    ErodeNode,
    EdgeDetectNode,
    KeyerNode,
    ScreenKeyerNode,
    Merge2Node,
    SwitchNode,
    DissolveNode,
    PremultNode,
    UnpremultNode,
    TransformNode,
    ReformatNode,
    CropNode,
    MirrorNode,
    CornerPin2DNode,
    Camera3DNode,
    Card3DNode,
    Sphere3DNode,
    Cube3DNode,
    Light3DNode,
    TransformGeoNode,
    Scene3DNode,
    ScanlineRenderNode,
    ViewerNode,
    DotNode,
    BackdropNode,
]
from .extra_nodes import EXTRA
from . import expression_node, motion_nodes

from .studio import STUDIO
from .roto_engine import RotoEngine

STUDIO.insert(-1, RotoEngine)
ALL_NODE_CLASSES.extend(EXTRA + STUDIO)
NODE_REGISTRY: Dict[str, Type[Node]] = {cls.NODE_CLASS: cls for cls in ALL_NODE_CLASSES}
CATEGORY_ORDER: List[str] = [
    *(
        "Image",
        "Draw",
        "Time",
        "Channel",
        "Color",
        "Filter",
        "Keyer",
        "Merge",
        "Transform",
        "3D",
        "Views",
        "Other",
    )
]
CATEGORY_NODES: Dict[str, List[Type[Node]]] = {cat: [] for cat in CATEGORY_ORDER}
for _cls in ALL_NODE_CLASSES:
    CATEGORY_NODES.setdefault(_cls.CATEGORY, []).append(_cls)
NODE_SHORTCUTS: Dict[str, str] = {
    "R": "Read",
    "W": "Write",
    "M": "Merge2",
    "G": "Grade",
    "C": "ColorCorrect",
    "B": "Blur",
    "T": "Transform",
    "K": "ScreenKeyer",
    "O": "Roto",
    ".": "Dot",
}
CATEGORY_COLORS: Dict[str, str] = {
    "Image": "#8C6D3B",
    "Draw": "#4A7D66",
    "Time": "#6A7C58",
    "Channel": "#9E4F55",
    "Color": "#4B6993",
    "Filter": "#8C5A3C",
    "Keyer": "#3A804D",
    "Merge": "#4B5D93",
    "Transform": "#78588E",
    "3D": "#8E3B46",
    "Views": "#3A3A3A",
    "Other": "#525252",
}
