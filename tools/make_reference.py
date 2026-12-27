#!/usr/bin/env python3
"""Write the reference sheets to content/reference/.

    python3 tools/make_reference.py          # write the files
    python3 tools/make_reference.py --check  # fail if they differ from the source

The sheets are defined in tools/content_gen/reference_sheets.py. The app reads the files
straight from content/reference/ (listed in pubspec.yaml), so nothing is copied to
assets/. docs/content.md describes the format.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from content_gen import reference_sheets  # noqa: E402

OUT = ROOT / "content" / "reference"


def text(value, indent: int = 0) -> str:
    """JSON with one table row or formula per line, so that a diff can be read."""
    flat = json.dumps(value, ensure_ascii=False)
    if not isinstance(value, (dict, list)) or len(flat) + indent <= 118 or not value:
        return flat
    pad = " " * (indent + 1)
    if isinstance(value, list):
        return "[\n" + ",\n".join(pad + text(v, indent + 1) for v in value) + "\n" + " " * indent + "]"
    rows = (f"{pad}{json.dumps(k, ensure_ascii=False)}: {text(v, indent + 1)}" for k, v in value.items())
    return "{\n" + ",\n".join(rows) + "\n" + " " * indent + "}"


def files() -> dict[str, str]:
    return {f"{name}.json": text(doc) + "\n" for name, doc in reference_sheets.documents().items()}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="compare only; write nothing")
    args = ap.parse_args(argv)
    wanted = files()
    old = {p.name: p.read_text() for p in OUT.glob("*.json")} if OUT.exists() else {}
    changed = sorted(n for n in wanted.keys() | old.keys() if wanted.get(n) != old.get(n))
    if args.check:
        print("out of date: " + ", ".join(changed) if changed else "content/reference is up to date")
        return 1 if changed else 0
    OUT.mkdir(parents=True, exist_ok=True)
    for name in old.keys() - wanted.keys():
        (OUT / name).unlink()
    for name, body in wanted.items():
        (OUT / name).write_text(body)
        print(f"wrote content/reference/{name}  ({len(body.encode()) // 1024} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
