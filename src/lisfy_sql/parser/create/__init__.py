from more_itertools import peekable

from ... import types


def read(
    input_stream: peekable[str],
    eof_error_p: bool = True,
    eof_value: str | None = None,
    recursive_p: bool = False,
) -> types.Statement:
    """Return the CREATE kind after the caller consumes the opening keyword."""
    return types.Statement(type_=types.StatementEnum.CREATE)
