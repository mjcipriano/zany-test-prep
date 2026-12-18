#!/usr/bin/env python3
"""The map families of AP Human Geography (content_gen/map_figures.py).

    python3 tools/audit/map_figures.py stress [--draws 300] [--family NAME]
    python3 tools/audit/map_figures.py fixture      # writes test/fixtures/map_figures.json
    python3 tools/audit/map_figures.py show NAME [tier] [seed]

The commands are those of ``tools/audit/physics_figures.py``, which this
script calls with its own families and its own second computation.

The second computation (``Check``) works each answer out again **from the
map as drawn**: a province's class from the way its outline is filled and
the key beside the map; the dots of a dot map counted by testing which
outline each lies in; towns and distances from where the circles stand and
how long the scale bar is. Each statement offered about a choropleth map is
tested against the least and greatest values its classes allow. It calls
nothing in ``map_figures`` except the list of families.
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from audit import physics_figures as P  # noqa: E402
from content_gen import map_figures, registry  # noqa: E402

FIXTURE = ROOT / "test" / "fixtures" / "map_figures.json"
NUM = P._NUM
expect, same, only, grab, right_of, fig_of, Mismatch = P.expect, P.same, P.only, P.grab, P.right_of, P.fig_of, P.Mismatch

# What this file takes each kind of map to be good for, and its weakness, by a phrase of the statement.
KIND_NAME = {"choropleth": "Choropleth map", "dot": "Dot distribution map", "graduated": "Graduated symbol map", "isoline": "Isoline map"}
KIND_USE = {"choropleth": "rate or share", "dot": "clustered", "graduated": "total amount", "isoline": "changes continuously"}
KIND_FLAW = {"choropleth": "single class", "dot": "merge", "graduated": "overlap", "isoline": "estimated"}
COMPASS = {(0, -1): "North", (1, -1): "Northeast", (1, 0): "East", (1, 1): "Southeast", (0, 1): "South", (-1, 1): "Southwest",
           (-1, 0): "West", (-1, -1): "Northwest"}


def families():
    return {registry.family_name(fn): fn for fn in map_figures.FIGURE_FAMILIES}


def within(p, corners):
    """Ray casting: whether p is inside the outline."""
    inside = False
    for (x0, y0), (x1, y1) in zip(corners, corners[1:] + corners[:1]):
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < x0 + (p[1] - y0) * (x1 - x0) / (y1 - y0):
            inside = not inside
    return inside


def kind_of(fig):
    types = [e["type"] for e in fig["elements"]]
    if "ellipse" in types:
        return "isoline"
    if any(e["type"] == "dots" and len(e["points"]) > 1 for e in fig["elements"]):
        return "dot"
    if sum(t == "circle" for t in types) >= 6:
        return "graduated"
    return "choropleth"


def shade(e):
    return 0 if e.get("fill") == "surface" else 2 if e.get("solid") else 1


def bounds(fig):
    """[(least value, value it stays below)] for the three shades, from the key."""
    els = fig["elements"]
    out = {}
    for i, e in enumerate(els):
        if e["type"] == "rect" and e["w"] < 20:
            label = els[i + 1]["text"]
            nums = [float(v) for v in re.findall(r"\d+", label)]
            out[shade(e)] = (0, nums[0]) if label.startswith("Under") else (nums[0], math.inf) if "or more" in label else (nums[0], nums[1] + 1)
    return out


class Check:
    def mf_choropleth(self, body, tier):
        fig, p = fig_of(body), body["prompt"]
        level = {e["label"]: shade(e) for e in fig["elements"] if e["type"] == "polygon"}
        span = bounds(fig)
        expect(len(level) == 6 and sorted(span) == [0, 1, 2], body, "six provinces and three classes")
        expect(span[0][1] == span[1][0] and span[1][1] == span[2][0], body, f"the classes do not meet: {span}")
        if "highest class" in p or "lowest class" in p:
            want = 2 if "highest" in p else 0
            expect(list(level.values()).count(want) == 1, body, "more than one province in that class")
            return only(body, lambda t: level.get(t) == want, f"class {want}")
        m = re.search(rf"value ({NUM}) or more\?", p)
        if m:
            return same(body, sum(span[v][0] >= float(m.group(1)) for v in level.values()), what="provinces at or above the value")

        def supported(text):
            if "More people" in text or "Every town" in text or "the same value" in text:
                return False
            a, b = [n for n in sorted(level, key=lambda n: text.find(n)) if n in text]
            times = 3 if "three times" in text else 2 if "twice" in text else 1
            lo_a, hi_b = span[level[a]][0], span[level[b]][1]
            expect("higher" in text or "times the value of" in text or "twice the value of" in text, body, f"cannot read {text!r}")
            return hi_b < math.inf and lo_a >= times * hi_b
        only(body, supported, "the statement the classes guarantee")

    def _dots(self, fig):
        outlines = {e["label"]: [tuple(q) for q in e["points"]] for e in fig["elements"] if e["type"] == "polygon"}
        counts = dict.fromkeys(outlines, 0)
        for e in fig["elements"]:
            if e["type"] == "dots":
                for q in e["points"]:
                    home = [n for n, c in outlines.items() if within(q, c)]
                    if len(home) == 1:
                        counts[home[0]] += 1
        each = next(P._f(re.search(rf"1 dot = ({NUM})", e["text"]).group(1)) for e in fig["elements"] if e["type"] == "text" and "1 dot" in e["text"])
        return counts, each

    def mf_dot_map(self, body, tier):
        counts, each = self._dots(fig_of(body))
        p = body["prompt"]
        expect(grab(rf"Each dot stands for ({NUM})", p) == each, body, "the prompt and the key disagree about a dot")
        named = [n for n in sorted(counts, key=lambda n: p.rfind(n)) if n in p]
        if tier == "easy":
            return same(body, counts[named[-1]] * each, what="number in the province")
        if tier == "medium":
            m = re.search(r"are there in (\w+) than in (\w+)\?", p)
            expect(counts[m.group(1)] > counts[m.group(2)], body, "the first province does not have more")
            return same(body, (counts[m.group(1)] - counts[m.group(2)]) * each, what="difference")
        total = sum(counts.values())
        expect(grab(rf"The map has ({NUM}) dots", p) == total, body, f"the map has {total} dots")
        same(body, 100 * counts[re.search(r"are in (\w+)\?", p).group(1)] / total, what="share")

    def mf_scale(self, body, tier):
        fig, p = fig_of(body), body["prompt"]
        els = fig["elements"]
        towns = {}
        for i, e in enumerate(els):
            if e["type"] == "circle":
                towns[els[i + 1]["text"]] = (e["cx"], e["cy"])
        grid = sorted({e["from"][0] for e in els if e["type"] == "line" and e.get("stroke") == "muted" and e["from"][0] == e["to"][0]})
        step = grid[1] - grid[0]
        bar = next(e for e in els if e["type"] == "line" and e.get("line_width") == 2)
        expect(any(e["type"] == "text" and e["text"] == "km" for e in els), body, "the scale bar names no unit")
        bar_km = next(P._f(e["text"]) for e in els if e["type"] == "text" and e["x"] == bar["to"][0] and e["y"] > bar["to"][1])
        unit = bar_km / ((bar["to"][0] - bar["from"][0]) / step)
        if "written as a ratio" in p:
            wide = grab(rf"each grid square is ({NUM}) cm wide", p)
            return only(body, lambda t: t.startswith("1 : ") and P._f(t[4:]) == unit * 100000 / wide, "centimetres on the ground to one on the map")
        m = re.search(r"from (\w+)\s+to (\w+)", p)
        (ax, ay), (bx, by) = towns[m.group(1)], towns[m.group(2)]
        dx, dy = (bx - ax) / step, (by - ay) / step
        if tier == "easy":
            expect(dx == 0 or dy == 0 or abs(dx) == abs(dy), body, "the towns are not on a compass line")
            sign = lambda v: (v > 0) - (v < 0)
            return only(body, lambda t: t == COMPASS[(sign(dx), sign(dy))], "direction")
        expect(grab(rf"is ({NUM}) km on a side", p) == unit, body, f"a grid square is {unit} km by the scale bar")
        same(body, math.hypot(dx, dy) * unit, what="distance")

    def mf_map_type(self, body, tier):
        kind = kind_of(fig_of(body))
        table = {"easy": KIND_NAME, "medium": KIND_USE, "hard": KIND_FLAW}[tier]
        only(body, lambda t: table[kind] in t, f"{kind}: {table[kind]}")
        for c in body["choices"]:
            expect(sum(words in c["text"] for words in table.values()) == 1, body, f"cannot place {c['text']!r}")


def recompute(name, body, tier):
    getattr(Check(), name)(body, tier)


PREVIEW_TIER = {"mf_choropleth": "hard", "mf_scale": "hard", "mf_dot_map": "medium", "mf_map_type": "easy"}
PREVIEW_SEED = {}
PREVIEW_MORE = [("mf_scale", "easy", 3, "mf_scale_direction"), ("mf_scale", "medium", 5, "mf_scale_along"), ("mf_dot_map", "hard", 4, "mf_dot_map_share"),
                ("mf_dot_map", "easy", 6, "mf_dot_map_easy"), ("mf_choropleth", "easy", 2, "mf_choropleth_easy"), ("mf_choropleth", "medium", 7, "mf_choropleth_count")]


def fixture():
    out = P.fixture(families(), PREVIEW_TIER, PREVIEW_SEED)
    for name, tier, seed, shown_as in PREVIEW_MORE:
        body = P.typical(families()[name], tier, seed)
        out.append({"name": shown_as, "tier": tier, "prompt": body["prompt"], "answer": right_of(body), "figure": fig_of(body)})
    # one map of each kind for the question about kinds, the first seed that draws it; two tiers between them
    for i, kind in enumerate(KIND_NAME):
        tier = ("medium", "hard")[i % 2]
        body = next(b for b in (P.typical(families()["mf_map_type"], tier, seed) for seed in range(1, 80)) if kind_of(fig_of(b)) == kind)
        out.append({"name": f"mf_map_type_{kind}", "tier": tier, "prompt": body["prompt"], "answer": right_of(body), "figure": fig_of(body)})
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["fixture"]:
        made = fixture()
        FIXTURE.write_text(json.dumps(made, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {FIXTURE.relative_to(ROOT)}: {len(made)} figures")
        return 0
    return P.main(argv, fams=families(), check=recompute, path=FIXTURE, tiers=PREVIEW_TIER, seeds=PREVIEW_SEED)


if __name__ == "__main__":
    sys.exit(main())
