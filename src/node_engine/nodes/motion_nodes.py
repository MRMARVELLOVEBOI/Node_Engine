"""Motion, depth and matte tools for two-dimensional RGBA buffers."""

import cv2 as cv
import numpy as np
from .extra_nodes import Effect, register, luma, rgba, blur, fx, filt
from .color_nodes import _apply_mix_and_mask
from ..core.image_buffer import ImageBuffer


def gray(x):
    return np.ascontiguousarray(np.clip(luma(x) * 255, 0, 255), np.float32)


def flow(first, second, window):
    h, w = first.shape[:2]
    if min(h, w) < 4:
        return np.zeros((h, w, 2), np.float32)
    return cv.calcOpticalFlowFarneback(
        gray(first), gray(second), None, 0.5, 4, window | 1, 3, 5, 1.2, 0
    )


def remap(x, uv, scale):
    y, u = np.indices(x.shape[:2], np.float32)
    return cv.remap(
        x,
        u + uv[..., 0] * scale,
        y + uv[..., 1] * scale,
        cv.INTER_LINEAR,
        borderMode=cv.BORDER_REPLICATE,
    )


class Motion(Effect):
    def is_time_dependent(self):
        return True

    def process(self, inputs, ctx):
        src = inputs.get(0)
        if src is None or ctx.eval_fn is None:
            return src
        get = lambda k: self.val(k, ctx.frame)
        op = self.NODE_CLASS
        target = get("reference") if op == "Stabilize" else ctx.frame + get("offset")
        other = ctx.eval_fn(self.get_input(0), int(target))
        if other is None:
            return src
        if other.shape != src.shape:
            other = other.resized(src.width, src.height)
        x, y = src.data, other.data
        if op == "Stabilize":
            shift, score = cv.phaseCorrelate(gray(x), gray(y))
            if score < 0.01 or not np.isfinite(shift).all():
                return src
            z = cv.warpAffine(
                x,
                np.float32([[1, 0, shift[0]], [0, 1, shift[1]]]),
                (src.width, src.height),
            )
        else:
            uv = flow(x, y, get("window"))
            if op == "VectorGenerator":
                z = np.zeros_like(x)
                z[..., :2] = uv
                z[..., 3] = 1
            elif op == "VectorBlur":
                samples = int(get("samples"))
                z = np.zeros_like(x)
                for t in np.linspace(-0.5, 0.5, samples):
                    z += remap(x, uv, float(t) * get("shutter"))
                z /= samples
            else:
                t = get("fraction")
                z = (1 - t) * remap(x, uv, -t) + t * remap(
                    y, flow(y, x, get("window")), t - 1
                )
        result = _apply_mix_and_mask(src, z, inputs.get(1), get("mix"))
        if op == "VectorGenerator":
            result.channels["motion.u"] = result.data[..., 0].copy()
            result.channels["motion.v"] = result.data[..., 1].copy()
        return result


motion = dict(offset=(1, -10, 10), window=(15, 5, 51))
register("VectorGenerator", "Time", Motion, motion)
register(
    "VectorBlur",
    "Filter",
    Motion,
    dict(**motion, shutter=(0.5, 0.0, 3.0), samples=(8, 2, 32)),
)
register("OpticalFlowBlend", "Time", Motion, dict(**motion, fraction=(0.5, 0.0, 1.0)))
register("Stabilize", "Transform", Motion, dict(reference=(1, -10000, 10000)))


class DepthBlur(Effect):
    INPUT_NAMES = ["input", "depth", "mask"]
    OPTIONAL_INPUTS = {"depth", "mask"}

    def process(self, inputs, ctx):
        src = inputs.get(0)
        if src is None:
            return None
        depth = inputs.get(1)
        if depth is not None:
            if depth.shape != src.shape:
                depth = depth.resized(src.width, src.height)
            d = depth.data[..., 0]
        else:
            d = next(
                (
                    src.channels[k]
                    for k in ("depth.Z", "Z", "depth")
                    if k in src.channels
                ),
                src.data[..., 3],
            )
        get = lambda k: self.val(k, ctx.frame)
        amount = np.clip(
            abs(d.squeeze().reshape(src.height, src.width) - get("focus"))
            / get("range"),
            0,
            1,
        )[..., None]
        z = src.data.copy()
        for step in range(1, 5):
            factor = np.clip(amount * 4 - (step - 1), 0, 1)
            if not factor.any():
                break
            level = blur(src.data, get("size") * step / 4 * ctx.proxy_scale)
            z += (level - z) * factor
        return _apply_mix_and_mask(src, z, inputs.get(2), get("mix"))


register(
    "ZDefocus",
    "Filter",
    DepthBlur,
    dict(focus=(0.5, 0.0, 10.0), range=(0.5, 0.001, 10.0), size=(6.0, 0.1, 40.0)),
)


def extend(x, radius):
    a = x[..., 3:4]
    avg = blur(x[..., :3] * a, radius)
    weight = blur(a[..., 0], radius)[..., None]
    fill = avg / np.maximum(weight, 1e-6)
    return rgba(x[..., :3] * a + fill * (1 - a), a[..., 0])


filt("EdgeExtend", extend, radius=(4.0, 0.1, 30.0))


def rays(x, center_x, center_y, length, samples):
    h, w = x.shape[:2]
    out = np.zeros_like(x)
    for s in np.linspace(1, 1 + length, samples):
        mat = cv.getRotationMatrix2D((w * center_x, h * center_y), 0, float(s))
        out += cv.warpAffine(x, mat, (w, h))
    return out / samples


filt(
    "GodRays",
    rays,
    center_x=(0.5, 0.0, 1.0),
    center_y=(0.5, 0.0, 1.0),
    length=(0.3, 0.0, 2.0),
    samples=(12, 2, 48),
)


def matte(x, black, white, soften, expand):
    a = np.clip((x[..., 3] - black) / max(0.0001, white - black), 0, 1)
    if expand:
        k = cv.getStructuringElement(cv.MORPH_ELLIPSE, (abs(expand) * 2 + 1,) * 2)
        a = (cv.dilate if expand > 0 else cv.erode)(a, k)
    if soften:
        a = blur(a, soften)
    return rgba(x[..., :3], a)


fx(
    "MatteControl",
    "Keyer",
    matte,
    black=(0.05, 0.0, 1.0),
    white=(0.95, 0.0, 1.0),
    soften=(0.0, 0.0, 20.0),
    expand=(0, -30, 30),
)


def chromatic(x, shift):
    h, w = x.shape[:2]
    z = x.copy()
    for i, s in [(0, shift), (2, -shift)]:
        z[..., i] = cv.warpAffine(
            x[..., i],
            np.float32([[1, 0, s], [0, 1, 0]]),
            (w, h),
            borderMode=cv.BORDER_REPLICATE,
        )
    return z


filt("ChromaticAberration", chromatic, shift=(2.0, -50.0, 50.0))


def normalize(x, low, high):
    a = x[..., :3]
    lower, upper = np.percentile(a, [low, high])
    return rgba(np.clip((a - lower) / max(1e-6, upper - lower), 0, 1), x[..., 3])


fx("Normalize", "Color", normalize, low=(1.0, 0.0, 49.0), high=(99.0, 51.0, 100.0))


def quantile(x, radius, amount):
    kernel = cv.getStructuringElement(cv.MORPH_ELLIPSE, (radius * 2 + 1,) * 2)
    lo = cv.erode(x, kernel)
    hi = cv.dilate(x, kernel)
    return lo + (hi - lo) * amount


filt("MinMax", quantile, radius=(2, 1, 20), amount=(0.5, 0.0, 1.0))
