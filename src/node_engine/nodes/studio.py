"""Stateful compositing nodes for the 1.0.3 branch."""

import copy, hashlib, json
import numpy as np
import cv2 as cv
from ..core.node import Node
from ..core.knob import FloatKnob, IntKnob, EnumKnob, ColorKnob, XYKnob
from ..core.image_buffer import ImageBuffer


class Stateful(Node):
    INPUT_NAMES = ["input"]

    def _setup_knobs(self):
        self.state = {}

    def to_dict(self):
        doc = super().to_dict()
        doc["studio"] = copy.deepcopy(self.state)
        return doc

    def load_knobs_from_dict(self, data):
        super().load_knobs_from_dict(data)
        self.state = copy.deepcopy(data.get("studio", {}))

    def compute_hash(self, ctx, upstream_hashes):
        return hashlib.sha256(
            (
                super().compute_hash(ctx, upstream_hashes)
                + json.dumps(self.state, sort_keys=True)
            ).encode()
        ).hexdigest()


def stamp(dest, source, s):
    h, w = dest.shape[:2]
    pts = np.rint(np.array(s["points"]) * [w - 1, h - 1]).astype(np.int32)
    r = max(1, round(s["radius"] * min(w, h)))
    x, y = pts.min(0)
    u, v = pts.max(0)
    pad = r * 3 + 2
    x = max(0, x - pad)
    y = max(0, y - pad)
    u = min(w, u + pad)
    v = min(h, v + pad)
    if x >= u or y >= v:
        return
    mask = np.zeros((v - y, u - x), np.float32)
    pts -= np.array([x, y], np.int32)
    cv.polylines(mask, [pts], False, 1.0, 2 * r)
    cv.circle(mask, tuple(pts[0]), r, 1.0, -1)
    if s["feather"] > 0:
        mask = cv.GaussianBlur(mask, (0, 0), max(0.25, r * s["feather"] * 0.6))
    m = (mask * s["opacity"])[..., None]
    patch = dest[y:v, x:u]
    if s["tool"] == "Clone":
        dx, dy = np.rint(np.array(s["offset"]) * [w, h]).astype(int)
        ink = source[
            np.clip(np.arange(y, v) + dy, 0, h - 1)[:, None],
            np.clip(np.arange(x, u) + dx, 0, w - 1),
        ]
    elif s["tool"] == "Eraser":
        ink = source[y:v, x:u]
    else:
        ink = np.float32(s["color"])
        m *= ink[3]
        ink[3] = 1
    patch += (ink - patch) * m


class RotoPaint(Stateful):
    NODE_CLASS = "RotoPaint"
    CATEGORY = "Draw"
    TILE_COLOR = "#388270"

    def _setup_knobs(self):
        super()._setup_knobs()
        for k in (
            EnumKnob("tool", "tool", ["Brush", "Clone", "Eraser"]),
            ColorKnob("color", "color", (1.0, 0.4, 0.08, 1.0)),
            FloatKnob("radius", "radius px", 24.0, 1.0, 300.0),
            FloatKnob("opacity", "opacity", 1.0, 0.0, 1.0),
            FloatKnob("feather", "feather", 0.25, 0.0, 1.0),
            EnumKnob("duration", "duration", ["All frames", "This frame"]),
        ):
            self.add_knob(k)

    def is_time_dependent(self):
        return True

    def process(self, inputs, ctx):
        src = inputs.get(0)
        if src is None:
            src = ImageBuffer.zeros(
                max(1, int(ctx.format.width * ctx.proxy_scale)),
                max(1, int(ctx.format.height * ctx.proxy_scale)),
            )
        out = src.copy()
        for stroke in self.state.get("strokes", []):
            if stroke["frame"] in (None, ctx.frame):
                stamp(out.data, src.data, stroke)
        return out


class Wheels(Stateful):
    NODE_CLASS = "ColorWheels"
    CATEGORY = "Color"
    TILE_COLOR = "#576cb3"

    def _setup_knobs(self):
        super()._setup_knobs()
        for k in ["lift", "gamma", "gain"]:
            self.add_knob(FloatKnob(k, k, 0.0, -1.0, 1.0))
        self.add_knob(FloatKnob("mix", "mix", 1.0, 0.0, 1.0))

    def process(self, inputs, ctx):
        src = inputs.get(0)
        if src is None:
            return
        out = src.copy()
        a = out.data[..., :3]

        def get(k):
            return np.float32(self.state.get(k, [0, 0, 0])) + self.val(k, ctx.frame)

        b = a + get("lift") * (1 - a)
        b = np.sign(b) * np.abs(b) ** np.exp2(-get("gamma")) * np.exp2(get("gain"))
        a += (b - a) * self.val("mix", ctx.frame)
        return out


class Curves(Stateful):
    NODE_CLASS = "RGBCurves"
    CATEGORY = "Color"
    TILE_COLOR = "#576cb3"

    def _setup_knobs(self):
        super()._setup_knobs()
        self.add_knob(FloatKnob("mix", "mix", 1.0, 0.0, 1.0))

    def process(self, inputs, ctx):
        src = inputs.get(0)
        if src is None:
            return
        out = src.copy()
        for i, c in enumerate("RGB"):
            a = out.data[..., i]
            for key in ("Master", c):
                if key in self.state:
                    x, y = np.array(self.state[key]).T
                    a[:] = np.where((a < 0) | (a > 1), a, np.interp(a, x, y))
        out.data[:] = src.data + (out.data - src.data) * self.val("mix", ctx.frame)
        return out


def mono(buf):
    a = buf.data[..., :3]
    return np.ascontiguousarray(
        np.clip(cv.cvtColor(a, cv.COLOR_RGB2GRAY) * 255, 0, 255), np.uint8
    )


def follow(a, b, p):
    p = np.float32(p).reshape(-1, 2)
    kw = dict(winSize=(25, 25), maxLevel=4)
    q, s, _ = cv.calcOpticalFlowPyrLK(a, b, p, None, **kw)
    rev, t, _ = cv.calcOpticalFlowPyrLK(b, a, q, None, **kw)
    valid = (
        (s.ravel() == 1)
        & (t.ravel() == 1)
        & (np.linalg.norm(p - rev, axis=1) < 1.5)
        & (q[:, 0] >= 0)
        & (q[:, 1] >= 0)
        & (q[:, 0] < a.shape[1])
        & (q[:, 1] < a.shape[0])
    )
    return q, valid


class Tracker(Stateful):
    NODE_CLASS = "Tracker"
    CATEGORY = "Transform"
    TILE_COLOR = "#886097"

    def _setup_knobs(self):
        super()._setup_knobs()
        self.add_knob(XYKnob("point", "point (normalized)", (0.5, 0.5), 0.0, 1.0))
        self.add_knob(EnumKnob("mode", "mode", ["Track", "Stabilize", "Match move"]))

    def is_time_dependent(self):
        return True

    def process(self, inputs, ctx):
        src = inputs.get(0)
        if src is None:
            return
        pos = self.state.get("points", {}).get(str(ctx.frame))
        mode = self.val("mode")
        if not pos or mode == "Track":
            return src
        delta = (
            (np.array(pos) - self.state["origin"])
            * [src.width, src.height]
            * (1 if mode == "Match move" else -1)
        )
        out = src.copy()
        out.data = cv.warpAffine(
            src.data,
            np.float32([[1, 0, delta[0]], [0, 1, delta[1]]]),
            (src.width, src.height),
        )
        return out


class CameraTracker(Stateful):
    NODE_CLASS = "CameraTracker"
    CATEGORY = "Transform"
    TILE_COLOR = "#805499"

    def _setup_knobs(self):
        super()._setup_knobs()
        self.add_knob(FloatKnob("focal", "focal mm", 35.0, 5.0, 200.0))
        self.add_knob(FloatKnob("sensor", "sensor width mm", 36.0, 5.0, 80.0))
        self.add_knob(IntKnob("features", "features", 900, 50, 3000))


def solve_camera(tracks, K):
    # Static scene. Triangulate first/last frame correspondences, then solve intermediate poses.
    p, q = tracks[0], tracks[-1]
    if len(p) < 12:
        raise ValueError(
            "Need 12 or more persistent features. Shorten the frame range."
        )
    E, mask = cv.findEssentialMat(
        p, q, K, method=cv.USAC_MAGSAC, prob=0.9999, threshold=0.8
    )
    if E is None:
        raise ValueError("No consistent camera motion.")
    count, R, t, mask, _ = cv.recoverPose(
        E[:3], p, q, K, distanceThresh=200.0, mask=mask
    )
    if count < max(10, len(p) * 0.3):
        raise ValueError("Insufficient parallax. Include sideways camera movement.")
    good = mask.ravel() != 0
    pts = cv.triangulatePoints(K @ np.eye(3, 4), K @ np.c_[R, t], p[good].T, q[good].T)
    xyz = np.ascontiguousarray((pts[:3] / pts[3]).T, np.float64)
    poses = []
    for f, uv in enumerate(tracks):
        if f == 0:
            r, d = np.eye(3), np.zeros((3, 1))
        elif f == len(tracks) - 1:
            r, d = R, t
        else:
            ok, rv, d, idx = cv.solvePnPRansac(
                xyz, uv[good], K, None, reprojectionError=3.0
            )
            if not ok or idx is None or len(idx) < 6:
                raise ValueError(f"Lost camera solution at offset {f}.")
            r = cv.Rodrigues(rv)[0]
        pred = cv.projectPoints(xyz, cv.Rodrigues(r)[0], d, K, None)[0].reshape(-1, 2)
        err = float(np.median(np.linalg.norm(pred - uv[good], axis=1)))
        if not np.isfinite(err) or err > 4:
            raise ValueError("High reprojection error. Try a shorter range.")
        axes = np.diag([1.0, -1.0, -1.0])
        poses.append(
            dict(
                position=(axes @ (-r.T @ d)).ravel().tolist(),
                rotation=list(cv.RQDecomp3x3(axes @ r.T @ axes)[0]),
                error=err,
            )
        )
    return dict(poses=poses, cloud=(xyz @ axes).tolist())


def analyze(node, frames, read):
    first = mono(read(frames[0]))
    h, w = first.shape
    if isinstance(node, Tracker):
        p = np.float32([node.val("point")]) * [w, h]
    else:
        p = cv.goodFeaturesToTrack(first, int(node.val("features")), 0.008, 7)
        if p is None:
            raise ValueError("No trackable features in the reference frame.")
        p = p.reshape(-1, 2)
    tracks = [p]
    prev = first
    for f in frames[1:]:
        cur = mono(read(f))
        if cur.shape != prev.shape:
            raise ValueError("Input dimensions changed.")
        p, valid = follow(prev, cur, p)
        if not valid.any():
            raise ValueError(
                f"Tracking lost at frame {f}. Choose a textured point or shorten the range."
            )
        p = p[valid]
        tracks = [v[valid] for v in tracks] + [p]
        prev = cur
    if isinstance(node, Tracker):
        points = {str(f): (v[0] / [w, h]).tolist() for f, v in zip(frames, tracks)}
        return dict(points=points, origin=points[str(frames[0])])
    focal = w * node.val("focal") / node.val("sensor")
    ans = solve_camera(
        tracks, np.float64([[focal, 0, w / 2], [0, focal, h / 2], [0, 0, 1]])
    )
    return dict(
        ans, start=frames[0], focal=node.val("focal"), sensor=node.val("sensor")
    )


class Group(Stateful):
    NODE_CLASS = "Group"
    CATEGORY = "Other"
    TILE_COLOR = "#336780"
    INPUT_NAMES = ["input"]

    def is_time_dependent(self):
        return True

    def load_knobs_from_dict(self, d):
        super().load_knobs_from_dict(d)
        self.INPUT_NAMES = self.state.get("ports", ["input"])

    def process(self, inputs, ctx):
        if not self.state:
            return inputs.get(0)
        from ..core.graph import NodeGraph
        from dataclasses import replace

        graph = NodeGraph()
        graph.load_dict({"nodes": self.state["nodes"]}, False)
        graph.format = ctx.format
        graph.proxy_scale = ctx.proxy_scale
        graph.first_frame = ctx.first_frame
        graph.last_frame = ctx.last_frame
        graph.fps = ctx.fps
        for name, slot, port in self.state["links"]:
            src = self.get_input(port)
            if src is None:
                continue
            bridge = Node(name=graph.unique_name("_input"))
            bridge.is_time_dependent = lambda: True
            bridge.process = lambda values, c, k=port, s=src: (
                inputs.get(k) if c.frame == ctx.frame else ctx.eval_fn(s, c.frame)
            )
            graph.nodes[bridge.name] = bridge
            graph.nodes[name].set_input(slot, bridge)
        return graph.evaluate_node(graph.nodes[self.state["output"]], ctx.frame)


STUDIO = [RotoPaint, Wheels, Curves, Tracker, CameraTracker, Group]
