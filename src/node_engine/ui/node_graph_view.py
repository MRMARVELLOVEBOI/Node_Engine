"Nuke-faithful Node Graph (DAG) QGraphicsView with Tab search, pipes, backdrops, and shortcuts."

from __future__ import annotations
from _fallback import bind

_original = bind(__file__)
import math
import time
from typing import Dict
from typing import List
from typing import Optional
from typing import Tuple
from PySide6.QtCore import QLineF
from PySide6.QtCore import QPointF
from PySide6.QtCore import QRectF
from PySide6.QtCore import Qt
from PySide6.QtCore import QTimer
from PySide6.QtCore import Signal
from PySide6.QtGui import QBrush
from PySide6.QtGui import QColor
from PySide6.QtGui import QFont
from PySide6.QtGui import QKeyEvent
from PySide6.QtGui import QLinearGradient
from PySide6.QtGui import QMouseEvent
from PySide6.QtGui import QPainter
from PySide6.QtGui import QPainterPath
from PySide6.QtGui import QPen
from PySide6.QtGui import QPolygonF
from PySide6.QtGui import QWheelEvent
from PySide6.QtWidgets import QGraphicsItem
from PySide6.QtWidgets import QGraphicsObject
from PySide6.QtWidgets import QGraphicsPathItem
from PySide6.QtWidgets import QGraphicsScene
from PySide6.QtWidgets import QGraphicsView
from PySide6.QtWidgets import QLineEdit
from PySide6.QtWidgets import QListWidget
from PySide6.QtWidgets import QListWidgetItem
from PySide6.QtWidgets import QMenu
from PySide6.QtWidgets import QVBoxLayout
from PySide6.QtWidgets import QWidget
from node_engine.core.graph import NodeGraph
from node_engine.core.node import Node
from node_engine.core.preferences import GraphPreferences
from node_engine.nodes import CATEGORY_COLORS
from node_engine.nodes import CATEGORY_NODES
from node_engine.nodes import CATEGORY_ORDER
from node_engine.nodes import NODE_REGISTRY
from node_engine.nodes import NODE_SHORTCUTS
from node_engine.ui.theme import make_tool_icon


class TabSearchPopup(QWidget):
    "Floating Nuke-style Tab node search menu."

    node_chosen = Signal(str)

    @_original(47)
    def __init__(self, parent: QWidget) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    def open_at(self, global_pos) -> None:
        self.search_edit.clear()
        self._filter("")
        self.move(global_pos)
        self.show()
        self.search_edit.setFocus()

    @_original(75)
    def _filter(self, text: str) -> None:
        raise NotImplementedError

    def _accept_current(self) -> None:
        item = self.list_widget.currentItem()
        if item:
            self._accept_item(item)
            return None

    def _accept_item(self, item: QListWidgetItem) -> None:
        node_cls = item.data(Qt.ItemDataRole.UserRole)
        self.hide()
        if node_cls:
            self.node_chosen.emit(node_cls)
            return None

    @_original(101)
    def keyPressEvent(self, event: QKeyEvent) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError


@_original(111)
def _round_polyline_points(pts: List[QPointF], radius: float) -> QPainterPath:
    raise NotImplementedError


@_original(150)
def _build_wire_path(
    p0: QPointF, p1: QPointF, prefs: Optional[GraphPreferences] = None
) -> QPainterPath:
    "\n    Build wire path using GraphPreferences:\n      - Subway (45°)\n      - Subway + Ribbon (90°)\n      - Bezier (Curved)\n      - Straight\n    plus priority routing (Standard / Node Priority / Pin Priority).\n"
    raise NotImplementedError


class PipeItem(QGraphicsPathItem):
    "Directional connection pipe between an upstream node and downstream input slot."

    @_original(251)
    def __init__(
        self, upstream: "NodeItem", downstream: "NodeItem", input_idx: int
    ) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    def _prefs(self) -> GraphPreferences:
        return self.upstream.graph_view.prefs

    def update_path(self) -> None:
        p0 = self.upstream.output_anchor_scene()
        p1 = self.downstream.input_anchor_scene(self.input_idx)
        self.setPath(_build_wire_path(p0, p1, self._prefs()))

    def hoverEnterEvent(self, event) -> None:
        self._hovered = True
        self.update()

    def hoverLeaveEvent(self, event) -> None:
        self._hovered = False
        self.update()

    @_original(279)
    def _wire_base_color(self) -> QColor:
        raise NotImplementedError

    @_original(288)
    def paint(self, painter: QPainter, option, widget=None) -> None:
        raise NotImplementedError


class NodeItem(QGraphicsObject):
    "Visual DAG tile for a Node (supports regular nodes, Dots, and BackdropNodes)."

    moved = Signal(object)
    double_clicked = Signal(object)
    start_connect = Signal(object, int)

    @_original(341)
    def __init__(self, node: Node, view: "NodeGraphView") -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    @_original(356)
    def _sync_node_dimensions(self) -> None:
        raise NotImplementedError

    def boundingRect(self) -> QRectF:
        return QRectF(-10, -8, self.node.width + 20, self.node.height + 16)

    def output_anchor_local(self) -> QPointF:
        if self.node.NODE_CLASS == "Dot":
            return QPointF(self.node.width - 2.0, self.node.height * 0.5)
        return QPointF(self.node.width - 11.0, 40.0)

    def input_anchor_local(self, idx: int) -> QPointF:
        if self.node.NODE_CLASS == "Dot":
            return QPointF(2.0, self.node.height * 0.5)
        return QPointF(11.0, 40.0 + idx * 20.0)

    def output_anchor_scene(self) -> QPointF:
        return self.mapToScene(self.output_anchor_local())

    def input_anchor_scene(self, idx: int) -> QPointF:
        return self.mapToScene(self.input_anchor_local(idx))

    @_original(382)
    def itemChange(self, change, value):
        super()  # Preserve the class closure.
        raise NotImplementedError

    def mouseDoubleClickEvent(self, event) -> None:
        self.double_clicked.emit(self.node)
        event.accept()

    @_original(396)
    def mousePressEvent(self, event) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    @_original(413)
    def mouseMoveEvent(self, event) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    @_original(426)
    def mouseReleaseEvent(self, event) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    @_original(434)
    def paint(self, painter: QPainter, option, widget=None) -> None:
        raise NotImplementedError

    _paint_without_disable_button = paint

    def _disable_button_rect(self) -> QRectF:
        return QRectF(self.node.width - 25, 5, 19, 19)

    def paint(self, painter: QPainter, option, widget=None) -> None:
        self._paint_without_disable_button(painter, option, widget)
        if self.node.IS_BACKDROP or self.node.NODE_CLASS == "Dot":
            return
        rect = self._disable_button_rect()
        color = QColor("#FF9D43" if self.node.is_disabled else "#D7E1EF")
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(QColor("#141922"), 1))
        painter.setBrush(QColor(20, 25, 34, 220))
        painter.drawEllipse(rect)
        painter.setPen(QPen(color, 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        arc = rect.adjusted(3.5, 3.5, -3.5, -3.5)
        painter.drawArc(arc, 45 * 16, 270 * 16)
        painter.drawLine(
            QPointF(rect.center().x(), rect.top() + 3),
            QPointF(rect.center().x(), rect.center().y()),
        )
        painter.restore()

    _mouse_press_without_disable_button = mousePressEvent

    def mousePressEvent(self, event) -> None:
        if (
            event.button() == Qt.MouseButton.LeftButton
            and not self.node.IS_BACKDROP
            and self.node.NODE_CLASS != "Dot"
            and self._disable_button_rect().contains(event.pos())
        ):
            self.graph_view.graph.push_undo()
            self.node.set_val("disable", not self.node.is_disabled)
            event.accept()
            self.graph_view.graph_modified.emit()
            return
        self._mouse_press_without_disable_button(event)

    @_original(681)
    def _inline_summary_text(self) -> str:
        raise NotImplementedError


class NodeGraphView(QGraphicsView):
    "Interactive Nuke DAG canvas."

    node_double_clicked = Signal(object)
    selection_changed = Signal(list)
    graph_modified = Signal()
    pipes_rewired = Signal()

    @_original(705)
    def __init__(
        self,
        graph: NodeGraph,
        prefs: Optional[GraphPreferences] = None,
        parent: Optional[QWidget] = None,
    ) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    def _tick_bubbles(self) -> None:
        self._bubble_phase = (self._bubble_phase + 0.025) % 1.0
        for p in self.pipe_items:
            p.update()

    def apply_preferences(self, prefs: Optional[GraphPreferences] = None) -> None:
        "Apply updated GraphPreferences (Node Angle, Node Style, Node Color) immediately."
        if prefs is not None:
            self.prefs = prefs
        self.setBackgroundBrush(QBrush(QColor(self.prefs.graph_bg_color)))
        if self.prefs.draw_bubbles:
            if not self._bubble_timer.isActive():
                self._bubble_timer.start()
        else:
            self._bubble_timer.stop()
        for pipe in self.pipe_items:
            pipe.update_path()
            pipe.update()
        for item in self.node_items.values():
            item.update()
        self.viewport().update()
        self.tab_popup = TabSearchPopup(self)
        self.tab_popup.node_chosen.connect(self._create_node_from_tab)
        self.dag_scene.selectionChanged.connect(self._emit_selection)
        self.rebuild()

    @_original(771)
    def _emit_selection(self) -> None:
        raise NotImplementedError

    @_original(775)
    def selected_nodes(self) -> List[Node]:
        raise NotImplementedError

    @_original(778)
    def rebuild(self) -> None:
        "Synchronize QGraphicsItems with `self.graph`."
        raise NotImplementedError

    @_original(806)
    def _on_node_moved(self, _item: NodeItem) -> None:
        raise NotImplementedError

    @_original(811)
    def _is_node_free_for_splice(self, node: Node) -> bool:
        "True if node has >= 1 input and is not currently connected upstream or downstream."
        raise NotImplementedError

    @_original(819)
    def _find_pipe_for_item(self, item: NodeItem) -> Optional[PipeItem]:
        "Return the closest pipe intersecting `item`'s scene rect (excluding its own pipes)."
        raise NotImplementedError

    @_original(841)
    def _find_proximity_connect(
        self, item: NodeItem
    ) -> Optional[Tuple[Node, Node, int, QPointF, QPointF]]:
        "\n        Check if a dragged node's input or output is close enough (<= 55px) to snap-connect\n        to a neighboring node. Returns (upstream, downstream, input_idx, p0, p1).\n"
        raise NotImplementedError

    def _clear_drag_preview(self) -> None:
        if self._highlighted_pipe is not None:
            self._highlighted_pipe._drop_target = False
            self._highlighted_pipe.update()
            self._highlighted_pipe = None
        if self._snap_preview_pipe is not None:
            if self._snap_preview_pipe.scene() is self.dag_scene:
                self.dag_scene.removeItem(self._snap_preview_pipe)
            self._snap_preview_pipe = None
            return None

    @_original(902)
    def preview_drag_auto_connect(self, item: NodeItem) -> None:
        "Highlight target pipe or draw snap preview line while dragging a node."
        raise NotImplementedError

    def begin_node_drag(self, item: NodeItem) -> None:
        self._shake_samples = [(time.monotonic(), item.node.x, item.node.y)]
        self._shaken_this_drag = False

    @_original(925)
    def record_drag_motion(
        self, item: NodeItem, x: float, y: float, now: Optional[float] = None
    ) -> bool:
        "\n        Track drag motion for Nuke-style shake-to-disconnect.\n        Returns True if a shake gesture just disconnected the node.\n"
        raise NotImplementedError

    @_original(974)
    def _is_node_connected(self, node: Node) -> bool:
        raise NotImplementedError

    @_original(979)
    def disconnect_item_in_place(self, item: NodeItem) -> None:
        "\n        Disconnect `item.node` from the graph without destroying NodeItems mid-drag.\n        Splices upstream -> downstream if inline in a pipe.\n"
        raise NotImplementedError

    def commit_drag_auto_connect_by_name(self, node_name: str) -> bool:
        if self._shaken_this_drag:
            self._shaken_this_drag = False
            self._clear_drag_preview()
            return False
        item = self.node_items.get(node_name)
        if item is None:
            self._clear_drag_preview()
            return False
        return self.commit_drag_auto_connect(item)

    @_original(1035)
    def commit_drag_auto_connect(self, item: NodeItem) -> bool:
        "Auto-splice onto a pipe or auto-connect to a nearby node on drop. Returns True if connected."
        raise NotImplementedError

    @_original(1063)
    def extract_selected_nodes(self) -> None:
        "Nuke Ctrl+Shift+X: extract selected node(s) while keeping upstream->downstream pipe intact."
        raise NotImplementedError

    def _on_start_connect(self, item: NodeItem, _slot: int) -> None:
        self._dragging_pipe_from = item
        self._temp_pipe = QGraphicsPathItem()
        self._temp_pipe.setPen(QPen(QColor("#F7931E"), 2.0, Qt.PenStyle.DashLine))
        self._temp_pipe.setZValue(20)
        self.dag_scene.addItem(self._temp_pipe)

    @_original(1090)
    def drawBackground(self, painter: QPainter, rect: QRectF) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    @_original(1123)
    def drawForeground(self, painter: QPainter, rect: QRectF) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    def _create_node_from_tab(self, cls_name: str) -> None:
        self.create_node_at(cls_name, self._last_scene_pos)

    @_original(1141)
    def create_node_at(
        self, cls_name: str, scene_pos: Optional[QPointF] = None
    ) -> Node:
        raise NotImplementedError

    MIN_ZOOM = 0.10
    MAX_ZOOM = 1.5

    def _zoom_by(self, factor):
        current = self.transform().m11()
        if current <= 0:
            self.resetTransform()
            current = 1.0
        target = min(self.MAX_ZOOM, max(self.MIN_ZOOM, current * factor))
        if target != current:
            self.scale(target / current, target / current)

    def frame_all(self) -> None:
        if not self.node_items:
            self.centerOn(0, 0)
            return None
        rect = self.dag_scene.itemsBoundingRect().adjusted(-80, -80, 80, 80)
        self.fitInView(rect, Qt.AspectRatioMode.KeepAspectRatio)
        self._zoom_by(1.0)
        self.centerOn(rect.center())

    def wheelEvent(self, event: QWheelEvent) -> None:
        delta = event.angleDelta().y() or event.pixelDelta().y()
        if delta:
            self._zoom_by(1.15 if delta > 0 else 1 / 1.15)
        event.accept()

    def _set_ctrl_pins_visible(self, visible: bool) -> None:
        if self._ctrl_held == visible:
            return None
        self._ctrl_held = visible
        for pipe in self.pipe_items:
            pipe._show_pin = visible
            pipe.update()

    def find_pipe_near_point(
        self, scene_pt: QPointF, tolerance: float = 16.0
    ) -> Optional[PipeItem]:
        "Find the nearest pipe within `tolerance` scene pixels of `scene_pt`."
        best_pipe = None
        best_dist = tolerance
        for pipe in self.pipe_items:
            path = pipe.path()
            for step in range(21):
                pt = path.pointAtPercent(step / 20.0)
                d = math.hypot(pt.x() - scene_pt.x(), pt.y() - scene_pt.y())
                if not d < best_dist:
                    continue
                best_dist = d
                best_pipe = pipe
        return best_pipe

    @_original(1201)
    def insert_reroute_pin_on_pipe(
        self, pipe: PipeItem, scene_pt: Optional[QPointF] = None
    ) -> Node:
        "Insert a Dot reroute pin node onto `pipe` at `scene_pt` (or midpoint)."
        raise NotImplementedError

    @_original(1220)
    def mousePressEvent(self, event: QMouseEvent) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    @_original(1238)
    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    @_original(1255)
    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    @_original(1293)
    def _connect_with_slot_choice(self, up: Node, down: Node, global_pt) -> None:
        raise NotImplementedError

    @_original(1319)
    def contextMenuEvent(self, event) -> None:
        raise NotImplementedError

    @_original(1350)
    def align_selected_horizontal(self) -> bool:
        "Align selected nodes in a straight horizontal line (pin-0 Y aligned so wires run flat)."
        raise NotImplementedError

    @_original(1368)
    def align_selected_vertical(self) -> bool:
        "Align selected nodes in a straight vertical line along their horizontal center."
        raise NotImplementedError

    def _toggle_disable_selected(self) -> None:
        sel = self.selected_nodes()
        if not sel:
            return None
        self.graph.push_undo()
        for n in sel:
            n.set_val("disable", not n.is_disabled)
        self.rebuild()
        self.graph_modified.emit()

    @_original(1391)
    def _delete_selected(self) -> None:
        raise NotImplementedError

    @_original(1400)
    def keyPressEvent(self, event: QKeyEvent) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    @_original(1479)
    def keyReleaseEvent(self, event: QKeyEvent) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError


_node_graph_context_menu = NodeGraphView.contextMenuEvent


def _context_menu_with_wire_reroute(self, event):
    scene_pos = self.mapToScene(event.pos())
    zoom = max(0.1, self.transform().m11())
    pipe = self.find_pipe_near_point(scene_pos, 12.0 / zoom)
    if pipe is None:
        return _node_graph_context_menu(self, event)

    menu = QMenu(self)
    insert = menu.addAction("Insert Dot reroute")
    chosen = menu.exec(event.globalPos())
    if chosen is insert:
        self.insert_reroute_pin_on_pipe(pipe, scene_pos)
        self.graph_modified.emit()
        event.accept()
    else:
        event.ignore()


NodeGraphView.contextMenuEvent = _context_menu_with_wire_reroute


_node_item_mouse_press = NodeItem.mousePressEvent
_node_item_mouse_release = NodeItem.mouseReleaseEvent
_graph_node_moved = NodeGraphView._on_node_moved


def _mouse_press_with_backdrop_members(self, event):
    if self.node.IS_BACKDROP and event.button() == Qt.MouseButton.LeftButton:
        x0, y0 = self.node.x, self.node.y
        x1, y1 = x0 + self.node.width, y0 + self.node.height
        self._backdrop_drag_members = [
            node_item
            for node_item in self.graph_view.node_items.values()
            if node_item is not self
            and x0 <= node_item.node.x + node_item.node.width / 2 <= x1
            and y0 <= node_item.node.y + node_item.node.height / 2 <= y1
        ]
        self._backdrop_drag_last_pos = self.pos()
    _node_item_mouse_press(self, event)


def _mouse_release_with_backdrop_members(self, event):
    _node_item_mouse_release(self, event)
    if self.node.IS_BACKDROP and event.button() == Qt.MouseButton.LeftButton:
        self._backdrop_drag_members = []
        self._backdrop_drag_last_pos = None


def _move_backdrop_members(self, item):
    _graph_node_moved(self, item)
    if not item.node.IS_BACKDROP:
        return
    previous = getattr(item, "_backdrop_drag_last_pos", None)
    if previous is None:
        return
    current = item.pos()
    delta = current - previous
    if delta.isNull():
        return
    for member in getattr(item, "_backdrop_drag_members", ()):
        if member.scene() is self.dag_scene:
            member.setPos(member.pos() + delta)
    item._backdrop_drag_last_pos = current


NodeItem.mousePressEvent = _mouse_press_with_backdrop_members
NodeItem.mouseReleaseEvent = _mouse_release_with_backdrop_members
NodeGraphView._on_node_moved = _move_backdrop_members
