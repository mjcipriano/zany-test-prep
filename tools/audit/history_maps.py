#!/usr/bin/env python3
"""The maps of the past (content_gen/history_maps.py) as preview fixtures.

    python3 tools/audit/history_maps.py              # writes test/fixtures/history_maps.json

One entry for each map with its usual names, and one with shading, a key and letters: the preview test
(test/screenshots/history_maps_preview_test.dart) draws them with the app's own code in both themes.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from content_gen import history_maps as M  # noqa: E402

FIXTURE = ROOT / "test" / "fixtures" / "history_maps.json"
SHADED = {
    "europe_1815": dict(shade={"Prussia": 2, "Netherlands": 1}, key={2: "State X", 1: "State Y"}, letters={"A": "Russia", "B": "Austria"}),
    "africa_1914": dict(shade={"Britain": 2, "France": 1}, key={2: "British", 1: "French"}, letters={"A": "Cameroon", "B": "Angola", "C": "Belgian Congo"}, names=["Ethiopia", "Liberia"]),
    "khanates_1300": dict(shade=["Golden Horde"], key={2: "Realm X"}, letters={"A": "Ilkhanate", "B": "Yuan dynasty"}, names=False),
}


def entries():
    for name in M.MAPS:
        yield {"name": name, "figure": getattr(M, name)()}
        yield {"name": name + "_shaded", "figure": getattr(M, name)(**SHADED[name])}


if __name__ == "__main__":
    made = list(entries())
    FIXTURE.write_text(json.dumps(made, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    for e in made:
        print(f"{e['name']}: {len(json.dumps(e['figure'], ensure_ascii=False, separators=(',', ':'))) / 1024:.0f} KB")
