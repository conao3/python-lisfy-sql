"""Legacy examples of typing an EOF policy."""

from typing import Literal, overload


def fn0(
    text: str, eof_error_p: bool = True, eof_value: str | None = None
) -> str | None:
    if text.isspace():
        if eof_error_p:
            raise Exception()
        return eof_value
    return text


@overload
def fn1(
    text: str, eof_error_p: Literal[True] = True, eof_value: str | None = None
) -> str: ...


@overload
def fn1(text: str, eof_error_p: bool, eof_value: str | None = None) -> str | None: ...


def fn1(
    text: str, eof_error_p: bool = True, eof_value: str | None = None
) -> str | None:
    return fn0(text, eof_error_p, eof_value)
