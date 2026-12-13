"User preferences for Node Graph (Node Angle, Node Style, Node Color) with JSON persistence."

from __future__ import annotations
from _fallback import bind

_original = bind(__file__)
from dataclasses import asdict
from dataclasses import dataclass
from dataclasses import field
import json
import os
from typing import Any
from typing import Dict
from typing import List

WIRE_ANGLE_STYLES: List[str] = [
    *("Subway (45°)", "Subway + Ribbon (90°)", "Bezier (Curved)", "Straight")
]
WIRE_PRIORITY_MODES: List[str] = [
    *("Standard", "Exec Overwrite (Node Priority)", "Exec Overwrite (Pin Priority)")
]
NODE_VISUAL_STYLES: List[str] = [
    *("Blueprint (Glossy)", "Darker Nodes (Flat)", "Nuke Classic", "Minimal Glass")
]
DEFAULT_CATEGORY_COLORS: Dict[str, str] = {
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


@dataclass
class GraphPreferences:
    "All customizable Node Graph preferences."

    wire_angle: str = "Subway (45°)"
    wire_priority: str = "Standard"
    wire_stub: float = 20.0
    wire_radius: float = 9.0
    wire_thickness: float = 2.0
    draw_bubbles: bool = False
    node_style: str = "Blueprint (Glossy)"
    node_corner_radius: float = 6.0
    show_inline_values: bool = True
    show_grid: bool = True
    show_watermark: bool = True
    wire_rgba_color: str = "#EEF2F7"
    wire_mask_color: str = "#7CE043"
    wire_3d_color: str = "#3FA9FF"
    selection_color: str = "#F7931E"
    graph_bg_color: str = "#222428"
    grid_minor_color: str = "#2B2E34"
    grid_major_color: str = "#15171B"
    category_colors: Dict[str, str] = field(
        default_factory=lambda: dict(DEFAULT_CATEGORY_COLORS)
    )

    def color_for_category(self, category: str, fallback: str = "#585858") -> str:
        return self.category_colors.get(category, fallback)

    @_original(79)
    def reset_defaults(self) -> None:
        raise NotImplementedError

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @_original(87)
    def load_dict(self, data: Dict[str, Any]) -> None:
        raise NotImplementedError

    @staticmethod
    def default_config_path() -> str:
        return os.path.join(os.path.expanduser("~"), ".node_engine", "preferences.json")

    @_original(100)
    def save(self, path: str | None = None) -> None:
        raise NotImplementedError

    @classmethod
    @_original(106)
    def load(cls, path: str | None = None) -> "GraphPreferences":
        raise NotImplementedError
