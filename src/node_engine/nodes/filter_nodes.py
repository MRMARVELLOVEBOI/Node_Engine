"Filter nodes: Blur, Sharpen, Glow, Defocus, Erode, EdgeDetect, Noise."

from __future__ import annotations
from _fallback import bind

_original = bind(__file__)
from typing import Dict
from typing import Optional
import cv2
import numpy as np
from node_engine.core.image_buffer import ImageBuffer
from node_engine.core.knob import EnumKnob
from node_engine.core.knob import FloatKnob
from node_engine.core.knob import IntKnob
from node_engine.core.node import EvalContext
from node_engine.core.node import Node
from node_engine.nodes.color_nodes import _apply_mix_and_mask


GPU_ENABLED = True
GPU_USED = False


def accelerated(data, kind, k, sigma):
    global GPU_USED

    def run(image):
        if kind == "box":
            return cv2.blur(image, (k, k))
        return cv2.GaussianBlur(image, (k, k), sigmaX=sigma, sigmaY=sigma)

    GPU_USED = False
    if GPU_ENABLED and cv2.ocl.useOpenCL():
        try:
            out = run(cv2.UMat(data)).get()
            GPU_USED = True
            return out
        except cv2.error:
            pass
    return run(data)


class BlurNode(Node):
    NODE_CLASS = "Blur"
    CATEGORY = "Filter"
    TILE_COLOR = "#8C5A3C"
    INPUT_NAMES = ["input", "mask"]
    OPTIONAL_INPUTS = {"mask"}

    def _setup_knobs(self) -> None:
        self.add_knob(FloatKnob("size", "size", 8.0, 0.0, 200.0, 0.5))
        self.add_knob(EnumKnob("filter", "filter", ["gaussian", "box"], "gaussian"))
        self.add_knob(FloatKnob("mix", "mix", 1.0, 0.0, 1.0, 0.01))

    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        src = inputs.get(0)
        if src is None:
            return None
        size = max(0.0, float(self.val("size", ctx.frame)) * ctx.proxy_scale)
        if size <= 0.05:
            return src
        k = int(round(size * 2.0)) | 1
        k = max(3, min(255, k))
        flt = str(self.val("filter", ctx.frame))
        blurred = accelerated(src.data, flt, k, max(0.1, size * 0.5))
        return _apply_mix_and_mask(
            src, blurred, inputs.get(1), float(self.val("mix", ctx.frame))
        )


class SharpenNode(Node):
    NODE_CLASS = "Sharpen"
    CATEGORY = "Filter"
    TILE_COLOR = "#8C5A3C"
    INPUT_NAMES = ["input", "mask"]
    OPTIONAL_INPUTS = {"mask"}

    def _setup_knobs(self) -> None:
        self.add_knob(FloatKnob("amount", "amount", 1.0, 0.0, 5.0, 0.05))
        self.add_knob(FloatKnob("size", "size", 3.0, 0.5, 50.0, 0.5))
        self.add_knob(FloatKnob("mix", "mix", 1.0, 0.0, 1.0, 0.01))

    @_original(56)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError


class GlowNode(Node):
    NODE_CLASS = "Glow"
    CATEGORY = "Filter"
    TILE_COLOR = "#8C5A3C"
    INPUT_NAMES = ["input", "mask"]
    OPTIONAL_INPUTS = {"mask"}

    def _setup_knobs(self) -> None:
        self.add_knob(FloatKnob("tolerance", "tolerance", 0.5, 0.0, 4.0, 0.02))
        self.add_knob(FloatKnob("brightness", "brightness", 1.2, 0.0, 5.0, 0.05))
        self.add_knob(FloatKnob("size", "size", 24.0, 1.0, 200.0, 1.0))
        self.add_knob(FloatKnob("mix", "mix", 1.0, 0.0, 1.0, 0.01))

    @_original(82)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError


class DefocusNode(Node):
    NODE_CLASS = "Defocus"
    CATEGORY = "Filter"
    TILE_COLOR = "#8C5A3C"
    INPUT_NAMES = ["input", "mask"]
    OPTIONAL_INPUTS = {"mask"}

    def _setup_knobs(self) -> None:
        self.add_knob(FloatKnob("defocus", "defocus", 6.0, 0.0, 100.0, 0.5))
        self.add_knob(FloatKnob("mix", "mix", 1.0, 0.0, 1.0, 0.01))

    @_original(112)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError


class ErodeNode(Node):
    NODE_CLASS = "Erode"
    CATEGORY = "Filter"
    TILE_COLOR = "#8C5A3C"
    INPUT_NAMES = ["input"]

    def _setup_knobs(self) -> None:
        self.add_knob(FloatKnob("size", "size", 0.0, -30.0, 30.0, 0.5))
        self.add_knob(EnumKnob("channels", "channels", ["alpha", "rgba"], "alpha"))

    @_original(137)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError


class EdgeDetectNode(Node):
    NODE_CLASS = "EdgeDetect"
    CATEGORY = "Filter"
    TILE_COLOR = "#8C5A3C"
    INPUT_NAMES = ["input"]

    def _setup_knobs(self) -> None:
        self.add_knob(FloatKnob("erodesize", "blur size", 1.0, 0.0, 20.0, 0.2))
        self.add_knob(FloatKnob("gain", "gain", 1.0, 0.0, 10.0, 0.1))

    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        src = inputs.get(0)
        if src is None:
            return None
        gray = (
            0.2126 * src.data[..., 0]
            + 0.7152 * src.data[..., 1]
            + 0.0722 * src.data[..., 2]
        )
        gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
        gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
        mag = np.sqrt(gx * gx + gy * gy) * float(self.val("gain", ctx.frame))
        out = np.stack([mag, mag, mag, np.clip(mag, 0.0, 1.0)], axis=-1).astype(
            np.float32
        )
        return ImageBuffer(out)


class NoiseNode(Node):
    NODE_CLASS = "Noise"
    CATEGORY = "Draw"
    TILE_COLOR = "#4A7D66"
    INPUT_NAMES = ["input"]
    OPTIONAL_INPUTS = {"input"}

    def _setup_knobs(self) -> None:
        self.add_knob(FloatKnob("size", "size", 64.0, 2.0, 512.0, 1.0))
        self.add_knob(FloatKnob("zoffset", "z", 0.0, 0.0, 1000.0, 0.05))
        self.add_knob(IntKnob("octaves", "octaves", 4, 1, 8))
        self.add_knob(FloatKnob("gain", "gain", 0.5, 0.0, 1.0, 0.02))
        self.add_knob(FloatKnob("gamma", "gamma", 0.5, 0.05, 2.0, 0.02))

    @_original(193)
    def process(
        self, inputs: Dict[int, Optional[ImageBuffer]], ctx: EvalContext
    ) -> Optional[ImageBuffer]:
        raise NotImplementedError
