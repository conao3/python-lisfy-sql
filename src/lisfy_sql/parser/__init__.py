from more_itertools import peekable

from .. import reader, types
from . import create

mapping = {
    "create": create.read,
}


def read(
    input_stream: peekable[str],
    eof_error_p: bool = True,
    eof_value: types.Statement | None = None,
    recursive_p: bool = False,
) -> types.Statement:
    """Read a known statement type, raising ValueError for unknown tokens."""
    token = reader._read_statement_token(input_stream)
    if token is None:
        if eof_error_p:
            raise EOFError("unexpected EOF while reading token")
        return types.Statement() if eof_value is None else eof_value

    if token.isascii() and (handler := mapping.get(token.lower())) is not None:
        return handler(input_stream, eof_error_p=eof_error_p, recursive_p=recursive_p)

    kind = reader._statement_type(token)
    if kind is types.StatementEnum.UNKNOWN:
        raise ValueError(f"unknown token: {token}")
    return types.Statement(type_=kind)
