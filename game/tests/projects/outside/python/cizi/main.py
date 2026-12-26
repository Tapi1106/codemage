"""Clubroom terminal. Also accepts a batch of commands on standard input."""

import sys
from argparse import ArgumentParser
from pathlib import Path

from commands import Commands


def run(source, destination):
    commands = Commands()
    for line in source:
        if line.strip() == "konec":
            break
        reply = commands.execute(line)
        if reply:
            print(reply, file=destination)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "commands",
        nargs="?",
        type=Path,
        help="UTF-8 command file (default: standard input)",
    )
    args = parser.parse_args()
    if args.commands is None:
        run(sys.stdin, sys.stdout)
        return
    try:
        with args.commands.open(encoding="utf-8") as source:
            run(source, sys.stdout)
    except OSError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
