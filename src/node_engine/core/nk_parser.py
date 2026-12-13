"Foundry Nuke (.nk) Tcl-like script parser & exporter."

from __future__ import annotations
from _fallback import bind

_original = bind(__file__)
import re
from typing import TYPE_CHECKING
from typing import Any
from typing import Dict
from typing import List
from typing import Optional
from typing import Tuple

if TYPE_CHECKING:
    from .graph import NodeGraph
    from .node import Node
_TOKEN_RE = re.compile('\\{(?:[^{}]|\\{[^{}]*\\})*\\}|"(?:\\\\.|[^"\\\\])*"|\\S+')


@_original(18)
def _strip_quotes(val: str) -> str:
    raise NotImplementedError


@_original(25)
def _parse_nk_value(raw: str) -> Any:
    raise NotImplementedError


@_original(52)
def parse_nk_script(text: str, graph: "NodeGraph") -> None:
    "\n    Parse a Nuke .nk Tcl-style script into `graph` using Nuke's stack-based\n    connection model (`push $N...`, `set N... [stack 0]`, `inputs N`).\n"
    raise NotImplementedError


@_original(183)
def _parse_block_kv(block_text: str) -> Dict[str, str]:
    raise NotImplementedError


@_original(198)
def export_nk_script(graph: "NodeGraph") -> str:
    "Export `graph` to a Foundry Nuke-compatible .nk Tcl-style script."
    raise NotImplementedError


@_original(258)
def _format_nk_val(val: Any) -> str:
    raise NotImplementedError
