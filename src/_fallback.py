from pathlib import Path
from types import FunctionType, CodeType
import marshal


def bind(filename):
    root = Path(__file__).resolve().parent
    rel = Path(filename).resolve().relative_to(root).with_suffix(".pyc")
    base = root.parent / "Recovery" / "unpacked"
    file = base / rel if rel.name == "main.pyc" else base / "modules" / rel
    module = marshal.loads(file.read_bytes()[16:])

    def collect(code):
        for child in code.co_consts:
            if isinstance(child, CodeType):
                yield child
                yield from collect(child)

    lookup = {(c.co_qualname, c.co_firstlineno): c for c in collect(module)}

    def original(line):
        def load(fn):
            code = lookup[fn.__qualname__, line]
            restored = FunctionType(
                code, fn.__globals__, fn.__name__, fn.__defaults__, fn.__closure__
            )
            restored.__kwdefaults__ = fn.__kwdefaults__
            restored.__annotations__ = fn.__annotations__
            return restored

        return load

    return original
