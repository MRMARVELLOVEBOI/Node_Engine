"NodeGraph engine: DAG topology, cycle detection, LRU frame cache, undo/redo, and evaluation."

from __future__ import annotations
from collections import OrderedDict
import hashlib
import json
import os
from pathlib import Path
import struct
import tempfile
import time
from typing import Any
from typing import Callable
from typing import Dict
from typing import List
from typing import Optional
from typing import Set
from typing import Tuple
import zlib
from node_engine import __version__
from .image_buffer import ImageBuffer
from .image_buffer import ImageFormat
from .image_buffer import STANDARD_FORMATS
from .nk_parser import export_nk_script
from .nk_parser import parse_nk_script
from .node import EvalContext
from .node import Node

NE_MAGIC = b"NODEENGINE_NE\x00"
NE_VERSION = 1
NE_HEADER = struct.Struct(">IQ32s")
NE_MAX_UNCOMPRESSED = 512 * 1024 * 1024
NE_MAX_COMPRESSED = NE_MAX_UNCOMPRESSED + 1024 * 1024


class NodeGraph:
    "Directed Acyclic Graph (DAG) of Node Engine compositing nodes."

    def __init__(self) -> None:
        self.nodes = {}
        self.first_frame = 1
        self.last_frame = 100
        self.current_frame = 1
        self.fps = 24.0
        self.format = STANDARD_FORMATS["HD_1080"]
        self.proxy_scale = 1.0
        self.active_viewer_name = None
        self.active_viewer_input = 0
        self._cache = OrderedDict()
        self.max_cache_items = 128
        self.cache_mb = 512
        self.cache_hits = 0
        self.last_eval_ms = 0.0
        self.cached_frames = set()
        self._undo_stack = []
        self._redo_stack = []
        self.on_graph_changed = []

    def notify_changed(self) -> None:
        for cb in self.on_graph_changed:
            cb()

    def push_undo(self) -> None:
        snap = json.dumps(self.to_dict())
        if self._undo_stack:
            if self._undo_stack[-1] == snap:
                return None
        self._undo_stack.append(snap)
        if len(self._undo_stack) > 50:
            self._undo_stack.pop(0)
        self._redo_stack.clear()

    def undo(self) -> bool:
        if not self._undo_stack:
            return False
        cur = json.dumps(self.to_dict())
        self._redo_stack.append(cur)
        prev = self._undo_stack.pop()
        self.load_dict(json.loads(prev), record_undo=False)
        self.notify_changed()
        return True

    def redo(self) -> bool:
        if not self._redo_stack:
            return False
        cur = json.dumps(self.to_dict())
        self._undo_stack.append(cur)
        nxt = self._redo_stack.pop()
        self.load_dict(json.loads(nxt), record_undo=False)
        self.notify_changed()
        return True

    def unique_name(self, base: str) -> str:
        if base not in self.nodes:
            return base
        idx = 1
        while f"{base}{idx}" in self.nodes:
            idx += 1
        return f"{base}{idx}"

    def create_node(
        self,
        node_class: str,
        name: Optional[str] = None,
        x: float = 0.0,
        y: float = 0.0,
        auto_connect: bool = True,
        selected_node: Optional[Node] = None,
    ) -> Node:
        from node_engine.nodes import NODE_REGISTRY

        if node_class not in NODE_REGISTRY:
            raise KeyError(f"Unknown node class: {node_class}")
        cls = NODE_REGISTRY[node_class]
        unique = self.unique_name(name or cls.NODE_CLASS)
        node = cls(name=unique, x=x, y=y)
        self.nodes[unique] = node
        if node.NODE_CLASS == "Viewer":
            self.active_viewer_name = node.name
        if auto_connect:
            if selected_node is not None:
                if not node.IS_BACKDROP:
                    if node.max_inputs() > 0:
                        node.set_input(0, selected_node)
        self.notify_changed()
        return node

    def add_node(self, node: Node) -> Node:
        node.name = self.unique_name(node.name)
        self.nodes[node.name] = node
        if node.NODE_CLASS == "Viewer":
            self.active_viewer_name = node.name
        self.notify_changed()
        return node

    def rename_node(self, old_name: str, new_name: str) -> str:
        node = self.nodes.get(old_name)
        if node is None or not new_name or old_name == new_name:
            return old_name
        unique = self.unique_name(new_name)
        del self.nodes[old_name]
        node.name = unique
        self.nodes[unique] = node
        if self.active_viewer_name == old_name:
            self.active_viewer_name = unique
        self.notify_changed()
        return unique

    def delete_nodes(self, names: List[str]) -> None:
        name_set = set(names)
        for node in self.nodes.values():
            for i, up in list(node.inputs.items()):
                if up is not None and up.name in name_set:
                    node.inputs[i] = None
        for n in names:
            self.nodes.pop(n, None)
            if self.active_viewer_name == n:
                self.active_viewer_name = None
        if self.active_viewer_name is None:
            for node in self.nodes.values():
                if node.NODE_CLASS == "Viewer":
                    self.active_viewer_name = node.name
                    break
        self.notify_changed()

    def would_create_cycle(
        self, upstream: Node, downstream: Node, input_idx: int
    ) -> bool:
        if upstream is downstream:
            return True
        visited = set()
        stack = [upstream]
        while stack:
            cur = stack.pop()
            if cur is downstream:
                return True
            if cur.name in visited:
                continue
            visited.add(cur.name)
            for inp in cur.inputs.values():
                if inp is not None:
                    stack.append(inp)
        return False

    def connect(
        self, upstream: Optional[Node], downstream: Node, input_idx: int = 0
    ) -> bool:
        if upstream is not None:
            if self.would_create_cycle(upstream, downstream, input_idx):
                return False
        downstream.set_input(input_idx, upstream)
        self.notify_changed()
        return True

    def get_viewer(self) -> Optional[Node]:
        if self.active_viewer_name and self.active_viewer_name in self.nodes:
            return self.nodes[self.active_viewer_name]
        for node in self.nodes.values():
            if node.NODE_CLASS == "Viewer":
                self.active_viewer_name = node.name
                return node

    def connect_to_viewer(self, node: Node, slot: int = 0) -> None:
        viewer = self.get_viewer()
        if viewer is None:
            viewer = self.create_node(
                "Viewer", x=node.x, y=node.y + 140, auto_connect=False
            )
        slot = max(0, min(viewer.max_inputs() - 1, slot))
        viewer.set_input(slot, node)
        self.active_viewer_input = slot
        viewer.set_val("active_input", slot + 1)
        self.notify_changed()

    def trim_cache(self):
        while self._cache and (
            len(self._cache) > self.max_cache_items
            or self.memory() > self.cache_mb * 1048576
        ):
            self._cache.popitem(last=False)

    def memory(self):
        return getattr(getattr(self, "ram", None), "size", 0) + sum(
            b.data.nbytes + sum(getattr(c, "nbytes", 0) for c in b.channels.values())
            for b in self._cache.values()
        )

    def clear_cache(self) -> None:
        if hasattr(self, "ram"):
            self.ram.clear()
        self._cache.clear()
        self.cached_frames.clear()

    def clear(self) -> None:
        self.nodes.clear()
        self.active_viewer_name = None
        self.clear_cache()

    def make_context(self, frame: Optional[int] = None) -> EvalContext:
        return EvalContext(
            frame=self.current_frame if frame is None else frame,
            proxy_scale=self.proxy_scale,
            format=self.format,
            fps=self.fps,
            first_frame=self.first_frame,
            last_frame=self.last_frame,
            eval_fn=lambda n, f: self.evaluate_node(n, f),
        )

    def evaluate_node(
        self, node: Optional[Node], frame: Optional[int] = None
    ) -> Optional[ImageBuffer]:
        if node is None:
            return None
        t0 = time.perf_counter()
        ctx = self.make_context(frame)
        from .video_preview import preview

        if preview():
            ctx.proxy_scale = preview()
        memo = {}
        region = getattr(self, "viewer_region", None)
        if region is not None:
            from ..ui.region import evaluate_region

            self.viewer_region = None
            try:
                buf = evaluate_region(self, node, ctx, region)
            finally:
                self.viewer_region = region
        else:
            buf, _ = self._eval_recursive(node, ctx, memo)
        self.last_eval_ms = (time.perf_counter() - t0) * 1000.0
        if buf is not None:
            self.cached_frames.add(ctx.frame)
        return buf

    def _eval_recursive(
        self,
        node: Node,
        ctx: EvalContext,
        memo: Dict[str, Tuple[Optional[ImageBuffer], str]],
    ) -> Tuple[Optional[ImageBuffer], str]:
        if node.name in memo:
            return memo[node.name]
        if node.is_disabled:
            primary = node.first_connected_input()
            if primary is None:
                memo[node.name] = (None, "disabled-none")
                return memo[node.name]
            res = self._eval_recursive(primary, ctx, memo)
            memo[node.name] = res
            return res
        if hasattr(node, "source_frames") or node.NODE_CLASS in (
            "TimeOffset",
            "FrameHold",
        ):
            from dataclasses import replace
            import hashlib

            upstream = node.get_input(0)
            if upstream is None:
                return None, "empty-time"
            if node.NODE_CLASS == "TimeOffset":
                frames = [ctx.frame - int(node.val("time_offset", ctx.frame))]
            elif node.NODE_CLASS == "FrameHold":
                frames = [int(node.val("first_frame", ctx.frame))]
            else:
                frames = node.source_frames(ctx)
            values = []
            keys = []
            for frame in frames:
                value, key = self._eval_recursive(
                    upstream,
                    replace(ctx, frame=frame),
                    memo if frame == ctx.frame else {},
                )
                keys.append((frame, key))
                if value is not None:
                    values.append(value)
            result = values[0] if values else None
            if len(values) > 1:
                result = result.copy()
                for other in values[1:]:
                    if other.shape != result.shape:
                        other = other.resized(result.width, result.height)
                    result.data += other.data
                result.data /= len(values)
            memo[node.name] = result, hashlib.sha256(repr(keys).encode()).hexdigest()
            return memo[node.name]
        if node.NODE_CLASS == "Viewer":
            slot = int(node.val("active_input", ctx.frame) or 1) - 1
            up = node.get_input(slot) or node.first_connected_input()
            if up is None:
                memo[node.name] = (None, "viewer-empty")
                return memo[node.name]
            res = self._eval_recursive(up, ctx, memo)
            memo[node.name] = res
            return res
        in_buffers = {}
        in_hashes = {}
        for idx in sorted(node.inputs.keys()):
            up = node.inputs[idx]
            if up is not None:
                b, h = self._eval_recursive(up, ctx, memo)
                in_buffers[idx] = b
                in_hashes[idx] = h
            else:
                in_buffers[idx] = None
                in_hashes[idx] = ""
        node_hash = str(
            (
                ctx.format.width,
                ctx.format.height,
                ctx.proxy_scale,
                ctx.fps,
                ctx.first_frame,
                ctx.last_frame,
            )
        ) + node.compute_hash(ctx, in_hashes)
        from .video_preview import preview

        if preview():
            from .video_preview import live_playback

            node_hash = ("live:" if live_playback() else "play:") + node_hash
        if node_hash in self._cache:
            self.cache_hits += 1
            cached = self._cache.pop(node_hash)
            self._cache[node_hash] = cached
            memo[node.name] = (cached, node_hash)
            return (cached, node_hash)
        out = node.process(in_buffers, ctx)
        if out is not None:
            self._cache[node_hash] = out
            self.trim_cache()
        memo[node.name] = (out, node_hash)
        return (out, node_hash)

    def topological_order(self) -> List[Node]:
        visited = set()
        order = []

        def dfs(n: Node) -> None:
            if n.name in visited:
                return
            visited.add(n.name)
            for idx in sorted(n.inputs.keys()):
                up = n.inputs[idx]
                if up is not None:
                    dfs(up)
            order.append(n)

        for node in self.nodes.values():
            dfs(node)
        return order

    def to_dict(self) -> Dict[str, Any]:
        return {
            "version": "1.0",
            "root": {
                "first_frame": self.first_frame,
                "last_frame": self.last_frame,
                "current_frame": self.current_frame,
                "fps": self.fps,
                "format": self.format.name,
                "proxy_scale": self.proxy_scale,
                "active_viewer": self.active_viewer_name,
                "active_viewer_input": self.active_viewer_input,
            },
            "nodes": [n.to_dict() for n in self.nodes.values()],
        }

    def load_dict(self, data: Dict[str, Any], record_undo: bool = True) -> None:
        if record_undo:
            self.push_undo()
        self.clear()
        root = data.get("root", {})
        self.first_frame = int(root.get("first_frame", 1))
        self.last_frame = int(root.get("last_frame", 100))
        self.current_frame = int(root.get("current_frame", 1))
        self.fps = float(root.get("fps", 24.0))
        fmt_name = root.get("format", "HD_1080")
        self.format = STANDARD_FORMATS.get(fmt_name, STANDARD_FORMATS["HD_1080"])
        self.proxy_scale = float(root.get("proxy_scale", 1.0))
        raw_nodes = data.get("nodes", [])
        for nd in raw_nodes:
            node = self.create_node(
                nd["class"],
                name=nd["name"],
                x=float(nd.get("x", 0.0)),
                y=float(nd.get("y", 0.0)),
                auto_connect=False,
            )
            node.load_knobs_from_dict(nd)
        for nd in raw_nodes:
            node = self.nodes.get(nd["name"])
            if node is None:
                continue
            for idx_s, up_name in nd.get("inputs", {}).items():
                if up_name and up_name in self.nodes:
                    node.set_input(int(idx_s), self.nodes[up_name])
        if root.get("active_viewer") in self.nodes:
            self.active_viewer_name = root["active_viewer"]
        self.active_viewer_input = int(root.get("active_viewer_input", 0))
        self.notify_changed()

    def save_json(self, filepath: str) -> None:
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2)

    def load_json(self, filepath: str) -> None:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.load_dict(data)

    def save_ne(self, filepath: str) -> None:
        """Write a versioned, checksummed native Node Engine project file."""
        envelope = {
            "format": "Node Engine",
            "format_version": NE_VERSION,
            "application_version": __version__,
            "project": self.to_dict(),
        }
        raw = json.dumps(
            envelope, ensure_ascii=False, separators=(",", ":"), allow_nan=False
        ).encode("utf-8")
        if len(raw) > NE_MAX_UNCOMPRESSED:
            raise ValueError("Project is larger than the .ne format limit.")
        header = NE_MAGIC + NE_HEADER.pack(
            NE_VERSION, len(raw), hashlib.sha256(raw).digest()
        )
        compressed = zlib.compress(raw, level=6)
        destination = Path(filepath)
        destination.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="wb",
                dir=destination.parent,
                prefix=destination.name + ".",
                suffix=".tmp",
                delete=False,
            ) as stream:
                temporary = Path(stream.name)
                stream.write(header)
                stream.write(compressed)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, destination)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    def load_ne(self, filepath: str) -> None:
        """Read and validate a native .ne project before changing the graph."""
        path = Path(filepath)
        if path.stat().st_size > NE_MAX_COMPRESSED + len(NE_MAGIC) + NE_HEADER.size:
            raise ValueError(".ne file is larger than the supported size limit.")
        with path.open("rb") as stream:
            if stream.read(len(NE_MAGIC)) != NE_MAGIC:
                raise ValueError("This is not a Node Engine .ne project.")
            packed_header = stream.read(NE_HEADER.size)
            if len(packed_header) != NE_HEADER.size:
                raise ValueError("The .ne project header is incomplete.")
            version, raw_size, checksum = NE_HEADER.unpack(packed_header)
            if version != NE_VERSION:
                raise ValueError(f"Unsupported .ne format version: {version}.")
            if raw_size > NE_MAX_UNCOMPRESSED:
                raise ValueError(".ne project exceeds the supported size limit.")
            compressed = stream.read(NE_MAX_COMPRESSED + 1)
            if len(compressed) > NE_MAX_COMPRESSED:
                raise ValueError(
                    "Compressed .ne data exceeds the supported size limit."
                )

        decoder = zlib.decompressobj()
        raw = decoder.decompress(compressed, NE_MAX_UNCOMPRESSED + 1)
        if len(raw) > NE_MAX_UNCOMPRESSED or decoder.unconsumed_tail:
            raise ValueError(".ne project expands beyond the supported size limit.")
        raw += decoder.flush()
        if len(raw) > NE_MAX_UNCOMPRESSED:
            raise ValueError(".ne project expands beyond the supported size limit.")
        if not decoder.eof or decoder.unused_data:
            raise ValueError(
                "The .ne project data is incomplete or has trailing bytes."
            )
        if len(raw) != raw_size or hashlib.sha256(raw).digest() != checksum:
            raise ValueError(".ne project checksum or size verification failed.")
        envelope = json.loads(raw)
        if not isinstance(envelope, dict) or (
            envelope.get("format") != "Node Engine"
            or envelope.get("format_version") != NE_VERSION
            or not isinstance(envelope.get("project"), dict)
        ):
            raise ValueError("The .ne project manifest is invalid.")
        self.load_dict(envelope["project"])

    def save_project(self, filepath: str) -> None:
        extension = Path(filepath).suffix.lower()
        if extension == ".ne":
            self.save_ne(filepath)
        elif extension == ".nk":
            self.save_nk(filepath)
        elif extension in (".json", ".nrea"):
            self.save_json(filepath)
        else:
            raise ValueError(f"Unsupported project extension: {extension or '(none)'}")

    def load_project(self, filepath: str) -> None:
        extension = Path(filepath).suffix.lower()
        if extension == ".ne":
            self.load_ne(filepath)
        elif extension == ".nk":
            self.load_nk(filepath)
        elif extension in (".json", ".nrea"):
            self.load_json(filepath)
        else:
            raise ValueError(f"Unsupported project extension: {extension or '(none)'}")

    def save_nk(self, filepath: str) -> None:
        script = export_nk_script(self)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(script)

    def load_nk(self, filepath: str) -> None:
        self.push_undo()
        with open(filepath, "r", encoding="utf-8") as f:
            text = f.read()
        parse_nk_script(text, self)
        self.notify_changed()
