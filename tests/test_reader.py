import unittest
from collections.abc import Iterator

from more_itertools import peekable

from lisfy_sql import parser, reader, rep
from lisfy_sql.main import fn0, fn1
from lisfy_sql.types import Statement
from lisfy_sql.types import StatementEnum as Kind


class TokenTests(unittest.TestCase):
    def test_char_and_token_preserve_whitespace_boundary(self) -> None:
        stream = peekable(" \tSELECT(1);\u2003next")
        reader.consume_whitespace(stream)
        self.assertEqual(reader.read_char(stream), "S")
        self.assertEqual(reader.read_token(stream), "ELECT(1);")
        self.assertEqual(stream.peek(), "\u2003")
        self.assertEqual(reader.read_token(stream), "next")

    def test_eof_errors_and_fallbacks(self) -> None:
        with self.assertRaisesRegex(EOFError, "while reading character"):
            reader.read_char(peekable(""))
        with self.assertRaisesRegex(EOFError, "while reading token"):
            reader.read_token(peekable("  "))
        with self.assertRaisesRegex(EOFError, "while reading token"):
            reader.read(peekable("-- note"))
        self.assertEqual(reader.read_char(peekable(""), False, "end"), "end")
        self.assertIsNone(reader.read_token(peekable("  "), False))
        self.assertEqual(reader.read_token(peekable("  "), False, "end"), "end")
        self.assertEqual(reader.read(peekable(" \r\n"), False), "")
        self.assertEqual(reader.read(peekable("/* note */"), False, "end"), "end")


class StatementTests(unittest.TestCase):
    def test_recognized_kinds(self) -> None:
        cases = {
            "sElEcT(1)": Kind.SELECT,
            "INSERT INTO examples VALUES (1)": Kind.INSERT,
            "\tUPDATE examples SET value = 1": Kind.UPDATE,
            "\u2003DELETE FROM examples": Kind.DELETE,
            "CREATE TABLE examples (value INT)": Kind.CREATE,
            "/* outer text */ -- line comment\r-- another\nselect 1": Kind.SELECT,
            "-- comment\r\n/* comment * with stars **/create;": Kind.CREATE,
        }
        for sql, kind in cases.items():
            with self.subTest(sql=sql):
                self.assertEqual(rep.read(sql), Statement(type_=kind))
                self.assertEqual(parser.read(peekable(sql)).type_, kind)

    def test_keyword_prefixes_and_punctuation_are_not_keywords(self) -> None:
        for sql in (
            "SELECTED",
            "SELECT_1",
            "SELECT$1",
            "SELECT2",
            "SELECTé",
            "SELECT\u0301",
            "ſelect",
            "'SELECT'",
            '"SELECT"',
            "(SELECT 1)",
            "WITH x AS (SELECT 1)",
            "-",
            "/",
            ";",
        ):
            with self.subTest(sql=sql):
                self.assertEqual(reader.read(peekable(sql)).type_, Kind.UNKNOWN)

    def test_reader_does_not_consume_the_statement_body(self) -> None:
        def source() -> Iterator[str]:
            yield from "select("
            raise AssertionError("read into the statement body")

        stream = peekable(source())
        self.assertEqual(reader.read(stream).type_, Kind.SELECT)
        self.assertEqual(next(stream), "(")

    def test_unknown_and_empty_replies(self) -> None:
        for sql in ("", "  \n", "-- note", " /* note */ \t-- more"):
            with self.subTest(sql=sql):
                self.assertIsNone(rep.read(sql))
                self.assertEqual(rep.rep(sql), "")
        self.assertEqual(
            rep.rep("EXPLAIN SELECT 1"), "type_=<StatementEnum.UNKNOWN: 5>"
        )
        self.assertEqual(rep.print(None), "None")
        with self.assertRaisesRegex(ValueError, "unknown token: EXPLAIN"):
            parser.read(peekable("EXPLAIN SELECT 1"))

    def test_unterminated_comment_is_not_eof(self) -> None:
        for sql in ("/*", "/*/", "-- note\n/* open"):
            with self.subTest(sql=sql):
                with self.assertRaisesRegex(ValueError, "unterminated block comment"):
                    reader.read(peekable(sql), False, "end")
                with self.assertRaisesRegex(ValueError, "unterminated block comment"):
                    rep.rep(sql)

    def test_parser_eof_uses_independent_default_and_respects_override(self) -> None:
        with self.assertRaises(EOFError):
            parser.read(peekable("/* comment */"))
        fallback = Statement(type_=Kind.INSERT)
        self.assertIs(parser.read(peekable(""), False, fallback), fallback)
        first = parser.read(peekable(""), False)
        first.type_ = Kind.SELECT
        self.assertEqual(parser.read(peekable(""), False).type_, Kind.UNKNOWN)

    def test_legacy_typing_examples_are_importable(self) -> None:
        self.assertEqual(fn0("example"), "example")
        self.assertEqual(fn1(" ", False, "end"), "end")
        self.assertEqual(Kind.UNKNOWN.value, 5)
