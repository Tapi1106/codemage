#!/usr/bin/env python3
"""Zkopíruje dokumentaci z docs/ do Obsidian vaultu (Projects/CodeMage/)."""
import os
import pathlib
import sys

DOCS = ["Overview", "CurrentState", "WorkLog", "Decisions", "Troubleshooting", "SETUP_WINDOWS"]
ROOT = pathlib.Path(__file__).resolve().parent.parent


def main() -> int:
    target = os.environ.get("CODEMAGE_OBSIDIAN_DIR")
    target = pathlib.Path(target) if target else pathlib.Path.home() / "Obsidian Vault" / "Projects" / "CodeMage"
    if not target.parent.exists():
        print(f"Obsidian vault nenalezen ({target.parent}), přeskakuji.")
        return 0
    target.mkdir(exist_ok=True)
    for name in DOCS:
        body = (ROOT / "docs" / f"{name}.md").read_text(encoding="utf-8")
        front = f"---\nstatus: active\nproject: codemage\ntype: {name.lower()}\nsource: ~/Projekty/codemage/docs/{name}.md\n---\n"
        (target / f"{name}.md").write_text(front + body, encoding="utf-8", newline="\n")
    print(f"Synchronizováno {len(DOCS)} dokumentů do {target}")
    return 0


if __name__ == "__main__":
    import sys as _sys
    _sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # čeština i v konzoli Windows
    sys.exit(main())
