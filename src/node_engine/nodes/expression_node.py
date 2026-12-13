"""Restricted per-pixel math language for expressions. Never executes Python code."""

import ast
from functools import lru_cache
import numpy as np
from .extra_nodes import Effect, register
from .color_nodes import _apply_mix_and_mask

OPS = {
    ast.Add: np.add,
    ast.Sub: np.subtract,
    ast.Mult: np.multiply,
    ast.Div: np.divide,
    ast.Pow: np.power,
    ast.Mod: np.mod,
    ast.Gt: np.greater,
    ast.Lt: np.less,
    ast.Eq: np.equal,
    ast.NotEq: np.not_equal,
    ast.GtE: np.greater_equal,
    ast.LtE: np.less_equal,
}
FUNCS = dict(
    abs=np.abs,
    sin=np.sin,
    cos=np.cos,
    tan=np.tan,
    sqrt=np.sqrt,
    log=np.log,
    exp=np.exp,
    min=np.minimum,
    max=np.maximum,
    pow=np.power,
    floor=np.floor,
    ceil=np.ceil,
    clamp=lambda x, lo=0, hi=1: np.clip(x, lo, hi),
    where=np.where,
    mix=lambda a, b, t: a + (b - a) * t,
)


@lru_cache(maxsize=256)
def parse(text):
    if len(text) > 512:
        raise ValueError("Expression too long")
    tree = ast.parse(text.replace("^", "**"), mode="eval")
    if sum(1 for _ in ast.walk(tree)) > 120:
        raise ValueError("Too many terms")
    return tree.body


def calc(n, env):
    def visit(t):
        return calc(t, env)

    if isinstance(n, ast.Constant) and type(n.value) in (float, int):
        return np.float32(n.value)
    if isinstance(n, ast.Name):
        return env[n.id]
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
        return -visit(n.operand) if isinstance(n.op, ast.USub) else visit(n.operand)
    if isinstance(n, ast.BinOp):
        return OPS[type(n.op)](visit(n.left), visit(n.right))
    if isinstance(n, ast.Compare) and len(n.ops) == 1:
        return OPS[type(n.ops[0])](visit(n.left), visit(n.comparators[0]))
    if isinstance(n, ast.IfExp):
        return np.where(visit(n.test), visit(n.body), visit(n.orelse))
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and not n.keywords:
        args = [visit(a) for a in n.args]
        fn = FUNCS[n.func.id]
        if isinstance(fn, np.ufunc) and len(args) != fn.nin:
            raise ValueError("Wrong argument count")
        return fn(*args)
    raise ValueError("Unsupported expression")


class Formula(Effect):
    def is_time_dependent(self):
        return True

    def process(self, inputs, ctx):
        src = inputs.get(0)
        if src is None:
            return None
        data = src.data
        h, w = data.shape[:2]
        y, x = np.ogrid[:h, :w]
        env = dict(
            x=x.astype(np.float32),
            y=y.astype(np.float32),
            width=w,
            height=h,
            frame=ctx.frame,
            pi=np.pi,
        )
        env.update({k: data[..., i] for i, k in enumerate("rgba")})
        out = data.copy()
        with np.errstate(all="ignore"):
            for i, k in enumerate(self.params):
                text = str(self.val(k, ctx.frame)).strip()
                if not text:
                    continue
                try:
                    out[..., i] = calc(parse(text), env)
                except (
                    KeyError,
                    ValueError,
                    TypeError,
                    SyntaxError,
                    OverflowError,
                    RecursionError,
                ):
                    continue
        np.nan_to_num(out, copy=False, nan=0, posinf=0, neginf=0)
        return _apply_mix_and_mask(src, out, inputs.get(1), self.val("mix", ctx.frame))


register(
    "Expression", "Color", Formula, dict(expr0="r", expr1="g", expr2="b", expr3="a")
)
