import io
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from lisfy_sql.__main__ import main


class CliTests(unittest.TestCase):
    def run_module(
        self, *args: str, stdin: str = ""
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", "lisfy_sql", *args],
            input=stdin,
            capture_output=True,
            text=True,
            timeout=10,
        )

    def test_repl_skips_empty_input_and_recovers_after_a_read_error(self) -> None:
        result = self.run_module(stdin="\n-- note\n/* open\nselect(1)\n")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout,
            "lisfy-sql> lisfy-sql> lisfy-sql> lisfy-sql> "
            "type_=<StatementEnum.SELECT: 1>\nlisfy-sql> ",
        )
        self.assertEqual(result.stderr, "lisfy-sql: unterminated block comment\n")

    def test_one_shot_classification_has_no_prompt(self) -> None:
        result = self.run_module("--statement=-- note\nCREATE TABLE examples (id INT)")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "type_=<StatementEnum.CREATE: 6>\n")
        self.assertEqual(result.stderr, "")

    def test_one_shot_empty_read_has_no_output(self) -> None:
        result = self.run_module("--statement", "/* note */")
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))

    def test_one_shot_bad_input_reports_an_error_without_traceback(self) -> None:
        result = self.run_module("--statement", "/* open")
        self.assertEqual((result.returncode, result.stdout), (2, ""))
        self.assertIn("unterminated block comment", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_help_and_unknown_option(self) -> None:
        help_result = self.run_module("--help")
        self.assertEqual(help_result.returncode, 0)
        self.assertIn("--statement SQL", help_result.stdout)
        invalid_result = self.run_module("--not-an-option")
        self.assertEqual(invalid_result.returncode, 2)
        self.assertIn("unrecognized arguments", invalid_result.stderr)

    def test_ctrl_c_exits_cleanly(self) -> None:
        output = io.StringIO()
        with (
            patch("builtins.input", side_effect=KeyboardInterrupt),
            redirect_stdout(output),
        ):
            main([])
        self.assertEqual(output.getvalue(), "\n")
