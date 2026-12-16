from more_itertools import peekable

from . import reader, types


def read(x: str) -> types.Statement | None:
    try:
        return reader.read(peekable(x))
    except EOFError:
        return None


def eval(x: types.Statement | None) -> types.Statement | None:
    return x


def print(x: types.Statement | None) -> str:
    return str(x)


def rep(x: str) -> str:
    result = eval(read(x))
    return "" if result is None else print(result)
