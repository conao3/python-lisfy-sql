from typing import Literal, overload

from more_itertools import peekable

from . import types


def consume_whitespace(input_stream: peekable[str]) -> None:
    while (char := input_stream.peek(None)) is not None and char.isspace():
        next(input_stream)


def read_token(
    input_stream: peekable[str],
    eof_error_p: bool = True,
    eof_value: str | None = None,
    recursive_p: bool = False,
) -> str | None:
    """Read a whitespace-delimited token, leaving its delimiter unread."""
    consume_whitespace(input_stream)

    if input_stream.peek(None) is None:
        if eof_error_p:
            raise EOFError("unexpected EOF while reading token")
        return eof_value

    chars = []
    while (char := input_stream.peek(None)) is not None and not char.isspace():
        chars.append(next(input_stream))
    return "".join(chars)


def read_char(
    input_stream: peekable[str],
    eof_error_p: bool = True,
    eof_value: str | None = None,
    recursive_p: bool = False,
) -> str | None:
    if input_stream.peek(None) is None:
        if eof_error_p:
            raise EOFError("unexpected EOF while reading character")
        return eof_value

    return next(input_stream)


def _read_statement_token(input_stream: peekable[str]) -> str | None:
    """Skip leading comments and read one word (or one punctuation mark)."""
    while True:
        consume_whitespace(input_stream)
        char = input_stream.peek(None)
        if char is None:
            return None

        if char == "-" and input_stream[:2] == ["-", "-"]:
            next(input_stream)
            next(input_stream)
            for char in input_stream:
                if char in "\r\n":
                    break
        elif char == "/" and input_stream[:2] == ["/", "*"]:
            next(input_stream)
            next(input_stream)
            previous = ""
            for char in input_stream:
                if previous == "*" and char == "/":
                    break
                previous = char
            else:
                raise ValueError("unterminated block comment")
        else:
            break

    token = [next(input_stream)]
    if _is_word_char(token[0]):
        while (char := input_stream.peek(None)) is not None and _is_word_char(char):
            token.append(next(input_stream))

    return "".join(token)


def _is_word_char(char: str) -> bool:
    return char.isalnum() or char in "_$" or ("a" + char).isidentifier()


_STATEMENT_TYPES = {
    kind.name: kind
    for kind in types.StatementEnum
    if kind is not types.StatementEnum.UNKNOWN
}


def _statement_type(token: str) -> types.StatementEnum:
    if not token.isascii():
        return types.StatementEnum.UNKNOWN
    return _STATEMENT_TYPES.get(token.upper(), types.StatementEnum.UNKNOWN)


@overload
def read(
    input_stream: peekable[str],
    eof_error_p: Literal[True] = True,
    eof_value: str = "",
    recursive_p: bool = False,
) -> types.Statement: ...


@overload
def read(
    input_stream: peekable[str],
    eof_error_p: bool,
    eof_value: str = "",
    recursive_p: bool = False,
) -> types.Statement | str: ...


def read(
    input_stream: peekable[str],
    eof_error_p: bool = True,
    eof_value: str = "",
    recursive_p: bool = False,
) -> types.Statement | str:
    """Classify the first significant token without reading the statement body."""
    token = _read_statement_token(input_stream)
    if token is None:
        if eof_error_p:
            raise EOFError("unexpected EOF while reading token")
        return eof_value

    return types.Statement(type_=_statement_type(token))
