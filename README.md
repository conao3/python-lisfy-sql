<p align="center"><img src="docs/assets/banner.png" alt="lisfy-sql: A work-in-progress SQL reader with a REPL, not yet a real parser" width="880"></p>
<p align="center"><strong>A work-in-progress SQL reader with a REPL, not yet a real parser</strong></p>
<p align="center"><a href="https://github.com/conao3/python-lisfy-sql/stargazers"><img src="https://img.shields.io/github/stars/conao3/python-lisfy-sql?style=flat" alt="GitHub stars"></a></p>
<p align="center"><a href="#installation">Installation</a> | <a href="#usage">Usage</a> | <a href="#development">Development</a> | <a href="#license">License</a></p>
<h1>lisfy-sql</h1>

lisfy-sql inspects the first significant token of SQL text. It recognizes
`SELECT`, `INSERT`, `UPDATE`, `DELETE`, and `CREATE` case-insensitively and
reports other opening tokens as `UNKNOWN`. It skips leading whitespace,
`--` line comments, and non-nested `/* … */` block comments.

It does not check the rest of the statement for validity, split multiple
statements, build a syntax tree, or connect to a database. For example, both
`SELECT` by itself and `SELECT(1)` are classified as `SELECT`.

## Installation

Requires Python 3.11 or later.

```bash
pip install lisfy-sql
```

To install from a checkout with Poetry:

```bash
poetry install
```

## Usage

### Interactive REPL

Run `lisfy-sql` (or `python -m lisfy_sql`) to inspect one line at a time:

```text
lisfy-sql> SELECT 1
type_=<StatementEnum.SELECT: 1>
lisfy-sql> EXPLAIN SELECT 1
type_=<StatementEnum.UNKNOWN: 5>
```

Blank and comment-only lines produce no result. An unterminated leading
block comment prints an error and leaves the prompt running. Press Ctrl-D
(EOF) or Ctrl-C to exit.

### One-shot inspection

```bash
lisfy-sql --statement '/* note */ SELECT(1)'
```

This prints the same result as the REPL, without a prompt. Quote the SQL as
one argument. If it begins with a hyphen, use `--statement='…'`.

### Python API

```python
from lisfy_sql import rep
from lisfy_sql.types import StatementEnum

statement = rep.read("  select(1)")
assert statement is not None
assert statement.type_ is StatementEnum.SELECT

print(rep.rep("CREATE TABLE examples (value INT)"))
```

`rep.read()` returns a `Statement` or `None` for blank or comment-only input.
`rep.rep()` returns its display string, or an empty string if there is no
result. An unterminated leading block comment raises `ValueError`.

## Development

After `poetry install`, run the offline test suite and type checker:

```bash
poetry run python -m unittest discover -s tests
poetry run mypy src tests
```

## License

Apache-2.0
