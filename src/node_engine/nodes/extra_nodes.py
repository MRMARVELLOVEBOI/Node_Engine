"""CPU image operations. All pixel math operates on linear float32 RGBA arrays."""

import cv2 as cv
import numpy as np
from ..core.node import Node
from ..core.image_buffer import ImageBuffer, linear_to_srgb, srgb_to_linear
from ..core.knob import FloatKnob, IntKnob, EnumKnob, ColorKnob, StringKnob
from .color_nodes import _apply_mix_and_mask

EXTRA = []
colors = dict(
    Color="#4B6993",
    Filter="#8C5A3C",
    Channel="#4A7D66",
    Transform="#78588E",
    Draw="#4A7D66",
    Keyer="#3A804D",
    Merge="#4B5D93",
    Time="#6A7C58",
    Image="#8C6D3B",
)


def knob(name, spec):
    label = name.replace("_", " ")
    if isinstance(spec, list):
        return EnumKnob(name, label, spec, spec[0])
    if isinstance(spec, str):
        return StringKnob(name, label, spec)
    if len(spec) == 4:
        return ColorKnob(name, label, spec)
    if type(spec[0]) == int:
        return IntKnob(name, label, *spec)
    return FloatKnob(name, label, *spec)


def register(name, category, base, params, **attrs):
    cls = type(
        name + "Node",
        (base,),
        dict(
            NODE_CLASS=name,
            CATEGORY=category,
            TILE_COLOR=colors[category],
            params=params,
            __module__=__name__,
            **attrs,
        ),
    )
    globals()[cls.__name__] = cls
    EXTRA.append(cls)


class Effect(Node):
    INPUT_NAMES = ["input", "mask"]
    OPTIONAL_INPUTS = {"mask"}

    def _setup_knobs(self):
        for k, s in self.params.items():
            self.add_knob(knob(k, s))
        self.add_knob(FloatKnob("mix", "mix", 1.0, 0.0, 1.0))

    def process(self, inputs, ctx):
        src = inputs.get(0)
        if src is None:
            return None
        mix = float(self.val("mix", ctx.frame))
        if mix <= 0:
            return src
        args = {k: self.val(k, ctx.frame) for k in self.params}
        a = src.data
        if self.rgb:
            out = a.copy()
            out[:, :, :3] = self.operation(a[:, :, :3], **args)
        else:
            out = self.operation(a, **args)
        return _apply_mix_and_mask(
            src, np.ascontiguousarray(out, dtype=np.float32), inputs.get(1), mix
        )


def fx(name, category, fn, rgb=False, **params):
    register(name, category, Effect, params, operation=staticmethod(fn), rgb=rgb)


def color(name, fn, **params):
    fx(name, "Color", fn, True, **params)


def luma(x):
    return x[..., :3] @ np.array([0.2126, 0.7152, 0.0722], np.float32)


def rgba(x, a):
    return np.concatenate([x, a[..., None]], axis=-1)


def hsv(x):
    return cv.cvtColor(x, cv.COLOR_RGB2HSV)


def rgb(x):
    return cv.cvtColor(x, cv.COLOR_HSV2RGB)


def hsv_adjust(x, hue, saturation, value):
    h = hsv(x)
    h[..., 0] = (h[..., 0] + hue) % 360
    h[..., 1] *= saturation
    h[..., 2] *= value
    return rgb(h)


unit = (1.0, 0.0, 1.0)
gain = (1.0, 0.0, 5.0)
degrees = (0.0, -180.0, 180.0)
color("Add", lambda x, value: x + value, value=(0.0, -2.0, 2.0))
color("Multiply", lambda x, value: x * value, value=gain)
color(
    "Gamma",
    lambda x, value: np.sign(x) * np.abs(x) ** (1 / value),
    value=(1.0, 0.1, 5.0),
)
color(
    "Contrast",
    lambda x, contrast, pivot: (x - pivot) * contrast + pivot,
    contrast=gain,
    pivot=(0.18, 0.0, 1.0),
)
color(
    "Posterize",
    lambda x, levels: np.round(x * (levels - 1)) / (levels - 1),
    levels=(8, 2, 256),
)
color("Monochrome", lambda x: luma(x)[..., None])
color("HSVTool", hsv_adjust, hue=degrees, saturation=gain, value=gain)
color(
    "Colorspace",
    lambda x, conversion: (
        linear_to_srgb if conversion == "linear to sRGB" else srgb_to_linear
    )(x),
    conversion=["linear to sRGB", "sRGB to linear"],
)
color(
    "Log2Lin",
    lambda x, direction, black, white: (
        10 ** np.clip((x - white) / max(0.01, white - black) * 2, -20, 20)
        if direction == "log to linear"
        else white + np.log10(np.maximum(x, 1e-10)) * (white - black) / 2
    ),
    direction=["log to linear", "linear to log"],
    black=(0.1, 0.0, 1.0),
    white=(0.7, 0.0, 1.0),
)
color(
    "ColorMatrix",
    lambda x, red, green, blue: (
        x @ np.array([red[:3], green[:3], blue[:3]], np.float32).T
    ),
    red=(1.0, 0.0, 0.0, 1.0),
    green=(0.0, 1.0, 0.0, 1.0),
    blue=(0.0, 0.0, 1.0, 1.0),
)
color(
    "ColorLookup",
    lambda x, shadows, highlights: (
        np.array(shadows[:3]) + x * (np.array(highlights[:3]) - np.array(shadows[:3]))
    ),
    shadows=(0.0, 0.0, 0.0, 1.0),
    highlights=(1.0, 1.0, 1.0, 1.0),
)
color(
    "SoftClip",
    lambda x, threshold, knee: (
        np.minimum(x, threshold)
        + knee * (-np.expm1(-np.maximum(x - threshold, 0) / knee))
    ),
    threshold=(0.8, 0.0, 2.0),
    knee=(0.2, 0.01, 2.0),
)
color(
    "Solarize",
    lambda x, threshold: np.where(x > threshold, 1 - x, x),
    threshold=(0.5, 0.0, 1.0),
)
color(
    "Vibrance",
    lambda x, amount: (
        x
        + (x - luma(x)[..., None])
        * amount
        * (1 - np.clip(hsv(x)[..., 1:], 0, 1)[..., :1])
    ),
    amount=(0.5, -1.0, 2.0),
)
color(
    "WhiteBalance",
    lambda x, temperature, tint: (
        x * np.array([1 + temperature, 1 + tint, 1 - temperature])
    ),
    temperature=(0.0, -1.0, 1.0),
    tint=(0.0, -1.0, 1.0),
)
color(
    "Grain",
    lambda x, amount, seed: (
        x
        + np.random.default_rng(seed).standard_normal(x.shape, dtype=np.float32)
        * amount
    ),
    amount=(0.03, 0.0, 0.5),
    seed=(1, 0, 9999),
)


def channel(x, name):
    if name == "luma":
        return luma(x)
    if name in ("white", "black"):
        return np.full(x.shape[:2], float(name == "white"), np.float32)
    return x[..., ["red", "green", "blue", "alpha"].index(name)]


channels = ["red", "green", "blue", "alpha", "luma", "white", "black"]
fx(
    "Shuffle",
    "Channel",
    lambda x, **kw: np.stack([channel(x, k) for k in kw.values()], axis=-1),
    **{c: [c] + [v for v in channels if v != c] for c in channels[:4]},
)
fx(
    "Remove",
    "Channel",
    lambda x, channel: x * np.array([float(channel != k) for k in channels[:4]]),
    channel=["alpha", "red", "green", "blue"],
)
fx(
    "CopyAlpha",
    "Channel",
    lambda x, source: rgba(x[..., :3], channel(x, source)),
    source=["luma"] + channels[:4],
)
fx(
    "ChannelMerge",
    "Channel",
    lambda x, first, second, operation: rgba(
        x[..., :3],
        {
            "plus": np.add,
            "minus": np.subtract,
            "multiply": np.multiply,
            "max": np.maximum,
            "min": np.minimum,
        }[operation](channel(x, first), channel(x, second)),
    ),
    first=["alpha", "red", "green", "blue"],
    second=["luma", "red", "green", "blue"],
    operation=["multiply", "plus", "minus", "max", "min"],
)


def key(x, low, high, invert):
    a = np.clip((luma(x) - low) / max(1e-6, high - low), 0, 1)
    return rgba(x[..., :3], 1 - a if invert == "yes" else a)


fx(
    "LumaKey",
    "Keyer",
    key,
    low=(0.2, 0.0, 1.0),
    high=(0.8, 0.0, 1.0),
    invert=["no", "yes"],
)
fx(
    "ChromaKeyer",
    "Keyer",
    lambda x, screen, tolerance, softness: rgba(
        x[..., :3],
        np.clip(
            (np.linalg.norm(x[..., :3] - np.array(screen[:3]), axis=2) - tolerance)
            / softness,
            0,
            1,
        ),
    ),
    screen=(0.0, 1.0, 0.0, 1.0),
    tolerance=(0.2, 0.0, 1.0),
    softness=(0.15, 0.001, 1.0),
)


def despill(x, screen, amount):
    y = x.copy()
    idx = 1 if screen == "green" else 2
    y[..., idx] -= amount * np.maximum(
        0, x[..., idx] - (x[..., 0] + x[..., 3 - idx]) * 0.5
    )
    return y


fx("Despill", "Keyer", despill, screen=["green", "blue"], amount=unit)


def filt(name, fn, **params):
    fx(name, "Filter", fn, **params)


radius = (3, 1, 60)


def blur(x, r):
    return cv.GaussianBlur(x, (0, 0), max(0.01, r))


def kernel(r):
    return cv.getStructuringElement(cv.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


filt("Median", lambda x, radius: cv.medianBlur(x, 2 * radius + 1), radius=(1, 1, 2))
filt("Dilate", lambda x, radius: cv.dilate(x, kernel(radius)), radius=radius)
filt("BoxBlur", lambda x, radius: cv.blur(x, (radius * 2 + 1,) * 2), radius=radius)
filt(
    "Laplacian",
    lambda x, scale: rgba(np.abs(cv.Laplacian(x[..., :3], -1)) * scale, x[..., 3]),
    scale=gain,
)
filt(
    "Emboss",
    lambda x, strength: rgba(
        0.5
        + strength
        * cv.filter2D(
            x[..., :3], -1, np.array([[-1, -1, 0], [-1, 0, 1], [0, 1, 1]], np.float32)
        ),
        x[..., 3],
    ),
    strength=gain,
)
filt(
    "HighPass",
    lambda x, radius: rgba(0.5 + x[..., :3] - blur(x[..., :3], radius), x[..., 3]),
    radius=radius,
)
filt(
    "UnsharpMask",
    lambda x, radius, amount: x + (x - blur(x, radius)) * amount,
    radius=radius,
    amount=gain,
)
filt(
    "Denoise",
    lambda x, radius, threshold: rgba(
        cv.bilateralFilter(x[..., :3], radius * 2 + 1, threshold, radius), x[..., 3]
    ),
    radius=(3, 1, 10),
    threshold=(0.1, 0.001, 1.0),
)
filt(
    "EdgeBlur",
    lambda x, radius: rgba(x[..., :3], blur(x[..., 3], radius)),
    radius=radius,
)
filt(
    "Bokeh",
    lambda x, radius: cv.filter2D(
        x, -1, kernel(radius).astype(np.float32) / kernel(radius).sum()
    ),
    radius=radius,
)


def directional(x, radius, angle):
    k = np.zeros((2 * radius + 1,) * 2, np.float32)
    dx, dy = np.rint(
        radius * np.array([np.cos(np.deg2rad(angle)), np.sin(np.deg2rad(angle))])
    ).astype(int)
    cv.line(k, (radius - dx, radius - dy), (radius + dx, radius + dy), 1.0)
    return cv.filter2D(x, -1, k / k.sum())


filt("DirBlur", directional, radius=radius, angle=degrees)


def pixelate(x, size):
    h, w = x.shape[:2]
    return cv.resize(
        cv.resize(
            x, (max(1, w // size), max(1, h // size)), interpolation=cv.INTER_AREA
        ),
        (w, h),
        interpolation=cv.INTER_NEAREST,
    )


filt("Pixelate", pixelate, size=(10, 1, 128))


def shadow(x, offset_x, offset_y, radius, opacity):
    a = x[..., 3]
    shade = cv.warpAffine(
        blur(a, radius),
        np.float32([[1, 0, offset_x], [0, 1, offset_y]]),
        (x.shape[1], x.shape[0]),
    )
    return rgba(x[..., :3], a + (1 - a) * opacity * shade)


filt(
    "DropShadow",
    shadow,
    offset_x=(12, -500, 500),
    offset_y=(12, -500, 500),
    radius=radius,
    opacity=(0.65, 0.0, 1.0),
)


def vignette(x, amount, falloff):
    h, w = x.shape[:2]
    yy, xx = np.ogrid[-1 : 1 : complex(h), -1 : 1 : complex(w)]
    return rgba(
        x[..., :3]
        * (1 - amount * np.clip((xx * xx + yy * yy) * falloff, 0, 1))[..., None],
        x[..., 3],
    )


filt("Vignette", vignette, amount=(0.6, 0.0, 1.0), falloff=gain)


def warp(x, rotation=0, scale=1, tx=0, ty=0):
    h, w = x.shape[:2]
    m = cv.getRotationMatrix2D(((w - 1) / 2, (h - 1) / 2), rotation, scale)
    m[:, 2] += [tx, ty]
    return cv.warpAffine(x, m, (w, h))


def transform(name, fn, **params):
    fx(name, "Transform", fn, **params)


transform("Rotate", warp, rotation=degrees)
transform("Scale", warp, scale=(1.0, 0.01, 5.0))
transform("Translate", warp, tx=(0.0, -2000.0, 2000.0), ty=(0.0, -2000.0, 2000.0))
transform("Flip", lambda x: cv.flip(x, 0))
transform("Flop", lambda x: cv.flip(x, 1))
transform(
    "Tile",
    lambda x, columns, rows: np.tile(
        cv.resize(
            x, ((x.shape[1] + columns - 1) // columns, (x.shape[0] + rows - 1) // rows)
        ),
        (rows, columns, 1),
    )[: x.shape[0], : x.shape[1]],
    columns=(2, 1, 16),
    rows=(2, 1, 16),
)


def distort(x, strength, twist=False):
    h, w = x.shape[:2]
    v, u = np.indices((h, w), dtype=np.float32)
    u = (u - (w - 1) / 2) * 2 / w
    v = (v - (h - 1) / 2) * 2 / h
    r = (u * u + v * v) * strength
    if twist:
        u, v = u * np.cos(r) - v * np.sin(r), v * np.cos(r) + u * np.sin(r)
    else:
        u, v = u * (1 + r), v * (1 + r)
    return cv.remap(x, (u + 1) * w / 2 - 0.5, (v + 1) * h / 2 - 0.5, cv.INTER_LINEAR)


transform("LensDistortion", distort, strength=(0.1, -1.0, 1.0))
transform(
    "Twirl", lambda x, strength: distort(x, strength, True), strength=(0.5, -5.0, 5.0)
)


class Draw(Node):
    INPUT_NAMES = []

    def _setup_knobs(self):
        for k, s in self.params.items():
            self.add_knob(knob(k, s))

    def process(self, inputs, ctx):
        w = max(1, round(ctx.format.width * ctx.proxy_scale))
        h = max(1, round(ctx.format.height * ctx.proxy_scale))
        get = lambda k: self.val(k, ctx.frame)
        a = np.zeros((h, w, 4), np.float32)
        col = tuple(float(v) for v in get("color"))
        name = self.NODE_CLASS
        if name == "Ramp":
            t = (
                np.linspace(0, 1, w, dtype=np.float32)[None, :, None]
                if get("direction") == "horizontal"
                else np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
            )
            a[:] = np.array(get("start")) * (1 - t) + np.array(col) * t
        elif name == "Radial":
            y, x = np.ogrid[:h, :w]
            d = np.hypot(x - get("center_x") * w, y - get("center_y") * h) / max(
                1, get("radius") * min(w, h)
            )
            a[:] = np.clip((1 - d) / get("softness"), 0, 1)[..., None] * col
        elif name == "Grid":
            step = max(1, round(get("spacing") * ctx.proxy_scale))
            for i in range(min(step, get("thickness"))):
                a[i::step, :] = col
                a[:, i::step] = col
        else:
            x, y = round(w * get("center_x")), round(h * get("center_y"))
            if name == "Text2":
                scale = max(0.05, get("size") * ctx.proxy_scale / 30)
                matte = np.zeros((h, w), np.uint8)
                for i, line in enumerate(get("message").splitlines()):
                    size = cv.getTextSize(
                        line, cv.FONT_HERSHEY_SIMPLEX, scale, get("thickness")
                    )[0]
                    cv.putText(
                        matte,
                        line,
                        (x - size[0] // 2, y + size[1] // 2 + i * round(40 * scale)),
                        cv.FONT_HERSHEY_SIMPLEX,
                        scale,
                        255,
                        get("thickness"),
                        cv.LINE_AA,
                    )
                a[:] = (matte[..., None] / 255.0) * np.array(col)
            else:
                rx, ry = round(w * get("width") / 2), round(h * get("height") / 2)
                if name == "Rectangle":
                    cv.rectangle(a, (x - rx, y - ry), (x + rx, y + ry), col, -1)
                else:
                    cv.ellipse(a, (x, y), (rx, ry), 0, 0, 360, col, -1)
        return ImageBuffer(a)


center = dict(center_x=(0.5, 0.0, 1.0), center_y=(0.5, 0.0, 1.0))
for name, p in {
    "Ramp": dict(start=(0.0, 0.0, 0.0, 1.0), direction=["horizontal", "vertical"]),
    "Radial": dict(**center, radius=(0.5, 0.01, 2.0), softness=(0.8, 0.001, 1.0)),
    "Grid": dict(spacing=(32, 1, 512), thickness=(1, 1, 20)),
    "Text2": dict(
        **center, message="Node Engine", size=(42, 1, 500), thickness=(2, 1, 30)
    ),
    "Rectangle": dict(**center, width=(0.5, 0.0, 2.0), height=(0.5, 0.0, 2.0)),
    "Ellipse": dict(**center, width=(0.5, 0.0, 2.0), height=(0.5, 0.0, 2.0)),
}.items():
    register(name, "Draw", Draw, dict(**p, color=(1.0, 1.0, 1.0, 1.0)))


class Pair(Effect):
    def is_time_dependent(self):
        return self.NODE_CLASS == "MergeExpression" or super().is_time_dependent()

    INPUT_NAMES = ["B", "A", "mask"]

    def process(self, inputs, ctx):
        b, a = inputs.get(0), inputs.get(1)
        if b is None:
            return a
        if a is None:
            return b
        if a.shape != b.shape:
            a = a.resized(b.width, b.height)
        get = lambda k: self.val(k, ctx.frame)
        x, y = b.data, a.data
        op = self.NODE_CLASS
        if op == "Keymix":
            weight = channel(y, get("channel"))[..., None]
            z = x + (y - x) * weight
        elif op == "Difference":
            z = np.abs(y - x)
        elif op == "DifferenceKeyer":
            matte = np.clip(
                (np.linalg.norm(y[..., :3] - x[..., :3], axis=-1) - get("threshold"))
                / get("softness"),
                0,
                1,
            )
            z = rgba(y[..., :3], matte)
        elif op == "STMap":
            z = cv.remap(
                x,
                y[..., 0] * (b.width - 1),
                (1 - y[..., 1]) * (b.height - 1),
                cv.INTER_LINEAR,
            )
        elif op == "IDistort":
            v, u = np.indices(x.shape[:2], np.float32)
            z = cv.remap(
                x,
                u + (y[..., 0] - get("offset")) * get("scale"),
                v + (y[..., 1] - get("offset")) * get("scale"),
                cv.INTER_LINEAR,
            )
        elif op == "Displace":
            v, u = np.indices(x.shape[:2], np.float32)
            d = luma(y) - 0.5
            z = cv.remap(
                x, u + d * get("horizontal"), v + d * get("vertical"), cv.INTER_LINEAR
            )
        elif op == "ZMerge":
            front = channel(y, get("depth")) < channel(x, get("depth"))
            z = np.where(front[..., None], y, x)
        elif op == "Inpaint":
            m = (y[..., 3] > get("threshold")).astype("uint8")
            z = x.copy()
            for i in range(3):
                z[..., i] = cv.inpaint(x[..., i], m, get("radius"), cv.INPAINT_TELEA)
        elif op == "ShuffleCopy":
            z = x.copy()
            z[..., channels.index(get("destination"))] = channel(y, get("source"))
        elif op == "MergeExpression":
            z = {
                "divide": lambda: np.divide(
                    x, y, out=np.zeros_like(x), where=abs(y) > 1e-6
                ),
                "average": lambda: (x + y) * 0.5,
                "hypot": lambda: np.hypot(x, y),
                "geometric mean": lambda: np.sqrt(np.maximum(x * y, 0)),
            }[get("operation")]()
            if get("formula").strip():
                from .expression_node import calc, parse

                try:
                    with np.errstate(all="ignore"):
                        value = calc(
                            parse(get("formula")),
                            dict(A=y, B=x, frame=ctx.frame, pi=np.pi),
                        )
                        z = np.nan_to_num(
                            np.broadcast_to(value, x.shape), nan=0, posinf=0, neginf=0
                        )
                except (
                    KeyError,
                    ValueError,
                    TypeError,
                    SyntaxError,
                    OverflowError,
                    RecursionError,
                ):
                    pass
        else:
            raise ValueError(op)
        return _apply_mix_and_mask(b, z.astype(np.float32), inputs.get(2), get("mix"))


for name, cat, p in [
    ("Keymix", "Merge", dict(channel=["alpha", "luma", "red", "green", "blue"])),
    ("Difference", "Merge", {}),
    (
        "DifferenceKeyer",
        "Keyer",
        dict(threshold=(0.1, 0.0, 1.0), softness=(0.15, 0.001, 1.0)),
    ),
    ("STMap", "Transform", {}),
    (
        "IDistort",
        "Transform",
        dict(offset=(0.5, 0.0, 1.0), scale=(20.0, -500.0, 500.0)),
    ),
    (
        "Displace",
        "Transform",
        dict(horizontal=(20.0, -500.0, 500.0), vertical=(20.0, -500.0, 500.0)),
    ),
    ("ZMerge", "Merge", dict(depth=["red", "green", "blue", "alpha", "luma"])),
    ("Inpaint", "Filter", dict(radius=(3, 1, 20), threshold=(0.5, 0.0, 1.0))),
    (
        "ShuffleCopy",
        "Channel",
        dict(source=channels, destination=["alpha", "red", "green", "blue"]),
    ),
    (
        "MergeExpression",
        "Merge",
        dict(operation=["average", "divide", "hypot", "geometric mean"], formula=""),
    ),
]:
    register(name, cat, Pair, p)


class Temporal(Node):
    INPUT_NAMES = ["input"]

    def _setup_knobs(self):
        for k, s in self.params.items():
            self.add_knob(knob(k, s))

    def is_time_dependent(self):
        return True

    def source_frames(self, ctx):
        f = ctx.frame
        get = lambda k: self.val(k, f)
        if self.NODE_CLASS == "TimeBlur":
            return range(f - get("samples") + 1, f + 1)
        if self.NODE_CLASS == "Retime":
            return [round((f - get("origin")) * get("speed")) + get("origin")]
        if self.NODE_CLASS == "TimeWarp":
            return [round(get("lookup"))]
        if self.NODE_CLASS == "Reverse":
            return [ctx.first_frame + ctx.last_frame - f]
        if self.NODE_CLASS == "FrameRange":
            return [min(max(f, get("first")), max(get("first"), get("last")))]
        if self.NODE_CLASS == "Loop":
            start = get("first")
            return [start + (f - start) % max(1, get("last") - start + 1)]
        if self.NODE_CLASS == "Strobe":
            return [
                ctx.first_frame + (f - ctx.first_frame) // get("step") * get("step")
            ]
        raise ValueError(self.NODE_CLASS)


for name, p in {
    "TimeBlur": dict(samples=(3, 1, 16)),
    "Retime": dict(speed=(1.0, -8.0, 8.0), origin=(1, -10000, 10000)),
    "TimeWarp": dict(lookup=(1.0, -10000.0, 10000.0)),
    "Reverse": {},
    "FrameRange": dict(first=(1, -10000, 10000), last=(100, -10000, 10000)),
    "Loop": dict(first=(1, -10000, 10000), last=(100, -10000, 10000)),
    "Strobe": dict(step=(2, 1, 100)),
}.items():
    register(name, "Time", Temporal, p)
