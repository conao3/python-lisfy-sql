import argparse
import sys
from collections.abc import Sequence

from . import rep


def main(argv: Sequence[str] | None = None) -> None:
    cli = argparse.ArgumentParser(
        prog="lisfy-sql", description="Inspect the opening keyword of SQL text."
    )
    cli.add_argument("--statement", metavar="SQL", help="inspect SQL once and exit")
    args = cli.parse_args(argv)

    if args.statement is not None:
        try:
            result = rep.rep(args.statement)
        except ValueError as error:
            cli.error(str(error))
        if result:
            print(result)
        return

    while True:
        try:
            text = input("lisfy-sql> ")
        except EOFError:
            break
        except KeyboardInterrupt:
            print()
            break

        try:
            result = rep.rep(text)
        except ValueError as error:
            print(f"lisfy-sql: {error}", file=sys.stderr)
            continue

        if result:
            print(result)


if __name__ == "__main__":
    main()
