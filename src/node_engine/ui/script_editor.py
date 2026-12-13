"Nuke Script Editor with live `nuke` Python API (`nuke.createNode`, `nuke.toNode`, `nuke.allNodes`)."

from __future__ import annotations
from _fallback import bind

_original = bind(__file__)
import contextlib
import io
import traceback
from typing import Any
from typing import List
from typing import Optional
from PySide6.QtCore import Qt
from PySide6.QtCore import Signal
from PySide6.QtGui import QFont
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import QHBoxLayout
from PySide6.QtWidgets import QPlainTextEdit
from PySide6.QtWidgets import QPushButton
from PySide6.QtWidgets import QSplitter
from PySide6.QtWidgets import QVBoxLayout
from PySide6.QtWidgets import QWidget
from node_engine.core.graph import NodeGraph
from node_engine.core.node import Node


class NukePythonBridge:
    "Provides familiar `nuke.*` Python scripting API bound to the active NodeGraph."

    def __init__(self, graph: NodeGraph) -> None:
        self._graph = graph

    @_original(29)
    def createNode(self, node_class: str, inpanel: bool = True) -> Node:
        raise NotImplementedError

    def toNode(self, name: str) -> Optional[Node]:
        return self._graph.nodes.get(name)

    @_original(43)
    def allNodes(self, filter_class: Optional[str] = None) -> List[Node]:
        raise NotImplementedError

    @_original(49)
    def selectedNodes(self) -> List[Node]:
        raise NotImplementedError

    @_original(52)
    def selectedNode(self) -> Optional[Node]:
        raise NotImplementedError

    def frame(self, f: Optional[int] = None) -> int:
        if f is not None:
            self._graph.current_frame = int(f)
        return self._graph.current_frame

    def delete(self, node: Node) -> None:
        self._graph.push_undo()
        self._graph.delete_nodes([node.name])

    def connectViewer(self, input_idx: int, node: Node) -> None:
        self._graph.connect_to_viewer(node, input_idx)


class ScriptEditorWidget(QWidget):
    "Upper output log + lower Python code editor (`Ctrl+Enter` to execute)."

    executed = Signal()

    @_original(74)
    def __init__(self, graph: NodeGraph, parent: Optional[QWidget] = None) -> None:
        super()  # Preserve the class closure.
        raise NotImplementedError

    @_original(117)
    def eventFilter(self, obj, event) -> bool:
        super()  # Preserve the class closure.
        raise NotImplementedError

    @_original(124)
    def run_script(self) -> None:
        raise NotImplementedError
