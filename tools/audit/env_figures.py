#!/usr/bin/env python3
"""The diagram and graph families of AP Environmental Science (content_gen/env_figures.py).

    python3 tools/audit/env_figures.py stress [--draws 300] [--family NAME]
    python3 tools/audit/env_figures.py fixture      # writes test/fixtures/env_figures.json
    python3 tools/audit/env_figures.py show NAME [tier] [seed]

The commands and the table that ``stress`` prints are those of
``tools/audit/physics_figures.py``, which this script calls with its own
families and its own second computation.

The second computation (``Check``) works each answer out again **from the
figure and the prompt**, by another route than the family's code. A food web
is rebuilt from where its arrows start and end on the canvas, and every chain
from a producer is walked; pyramids are read from the text drawn beside each
level; graphs from their plotted points. Where the answer is a fact, this
file holds its own copy of the fact (which pair of boxes each process joins,
which layer each description belongs to), written separately from the
generator's tables, so a slip in either shows up as a disagreement. It calls
nothing in ``env_figures`` except the list of families.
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
from content_gen import env_figures, registry  # noqa: E402

FIXTURE = ROOT / "test" / "fixtures" / "env_figures.json"
NUM = P._NUM
expect, same, only, grab, right_of, fig_of, Mismatch = P.expect, P.same, P.only, P.grab, P.right_of, P.fig_of, P.Mismatch


def families():
    return {registry.family_name(fn): fn for fn in env_figures.FIGURE_FAMILIES}


def quoted(text):
    return re.findall(r"“([^”]*)”", text)


# The facts, as this file states them.
FLOWS = {
    ("ocean", "atmosphere"): "evaporation", ("atmosphere", "land and plants"): "precipitation",
    ("land and plants", "atmosphere"): "transpiration", ("land and plants", "ocean"): "runoff",
    ("land and plants", "groundwater"): "infiltration", ("groundwater", "ocean"): "groundwater discharge",
    ("carbon dioxide in air", "plants"): "photosynthesis", ("plants", "animals"): "feeding",
    ("animals", "carbon dioxide in air"): "cellular respiration", ("dead matter", "carbon dioxide in air"): "decomposition",
    ("dead matter", "fossil fuels"): "burial", ("fossil fuels", "carbon dioxide in air"): "combustion",
    ("animals", "dead matter"): "death and waste",
    ("nitrogen gas in air", "ammonium in soil"): "nitrogen fixation", ("ammonium in soil", "nitrate in soil"): "nitrification",
    ("nitrate in soil", "plants and animals"): "assimilation", ("dead matter and waste", "ammonium in soil"): "ammonification",
    ("nitrate in soil", "nitrogen gas in air"): "denitrification", ("plants and animals", "dead matter and waste"): "death and waste",
}
CASES = {"sea surface": "evaporation", "Snow falls": "precipitation", "pores in their leaves": "transpiration",
         "parking lot": "runoff", "into an aquifer": "infiltration", "through the sea bed": "groundwater discharge",
         "builds it into wood": "photosynthesis", "Deer browse": "feeding", "breathe out": "cellular respiration",
         "rotting log": "decomposition", "pressed into coal": "burial", "burns coal": "combustion",
         "root nodules": "nitrogen fixation", "into nitrite": "nitrification", "Corn roots": "assimilation",
         "manure": "ammonification", "waterlogged": "denitrification"}
LAYER_WORDS = {"leaf litter": "O horizon", "opsoil": "A horizon", "leaching": "E horizon", "ubsoil": "B horizon",
               "parent material": "C horizon", "bedrock": "R horizon", "auroras": "Thermosphere", "meteors": "Mesosphere",
               "ozone": "Stratosphere", "all weather": "Troposphere"}
SOIL_ORDER = ["O horizon", "A horizon", "E horizon", "B horizon", "C horizon", "R horizon"]
AIR_SPANS = {"Troposphere": (0, 12), "Stratosphere": (12, 50), "Mesosphere": (50, 85), "Thermosphere": (85, 1000)}
LIFE_TYPES = {"Elephants": "I", "Humans": "I", "Whales": "I", "Songbirds": "II", "Lizards": "II", "Squirrels": "II",
              "Oysters": "III", "Oak": "III", "Sea": "III"}
DEATH_TYPES = {"Low through most": "I", "About the same fraction": "II", "Very high among the youngest": "III"}
ROLES = {1: "Producer", 2: "Primary consumer", 3: "Secondary consumer", 4: "Tertiary consumer"}


def layer_of(text):
    hits = {layer for word, layer in LAYER_WORDS.items() if word in text}
    if len(hits) != 1:
        raise Mismatch(f"cannot tell which layer this describes: {text!r} -> {hits}")
    return hits.pop()


def web_of(fig):
    """(organisms, {eater: set of what it eats}) from the boxes and arrows as drawn."""
    boxes = [(e["label"].replace("\n", " "), e["x"], e["y"], e["w"], e["h"]) for e in fig["elements"] if e["type"] == "rect"]

    def nearest(p):
        def gap(b):
            _, x, y, w, h = b
            dx = max(x - p[0], 0, p[0] - (x + w))
            dy = max(y - p[1], 0, p[1] - (y + h))
            return math.hypot(dx, dy)
        return min(boxes, key=gap)[0]
    eats = {b[0]: set() for b in boxes}
    for e in fig["elements"]:
        if e["type"] == "arrow":
            eats[nearest(e["to"])].add(nearest(e["from"]))
    return [b[0] for b in boxes], eats


def chain_lengths(o, eats):
    """The trophic levels an organism occupies: one more than the length of each chain down to a producer."""
    if not eats[o]:
        return {1}
    return {k + 1 for p in eats[o] for k in chain_lengths(p, eats)}


def depends_on(o, eats):
    out = set(eats[o])
    for p in eats[o]:
        out |= depends_on(p, eats)
    return out


def pyramid_rows(fig):
    """[(level name, the note beside it)] from the top down."""
    texts = [e for e in fig["elements"] if e["type"] == "text"]
    rows = []
    for e in texts:
        if e.get("size") == "s" and rows:
            rows[-1][1] = e["text"]
        else:
            rows.append([e["text"], ""])
    return [(a, b) for a, b in rows]


def amount(note):
    return None if note.strip() == "?" else P._f(re.match(NUM, note).group(0))


class Check:
    def ef_food_web(self, body, tier):
        orgs, eats = web_of(fig_of(body))
        prompt, key = body["prompt"], right_of(body).lower()
        named = quoted(prompt)
        levels = {o: chain_lengths(o, eats) for o in orgs}
        expect(key.lower() in [o.lower() for o in orgs] or key.capitalize() in ROLES.values() or "kj" in key, body, "the key names nothing in the web")
        low = lambda t: t.lower()
        if "is a producer" in prompt:
            only(body, lambda t: not eats[low(t)], "producer")
        elif "which of these eats" in prompt:
            only(body, lambda t: named[0] in eats[low(t)], f"eats {named[0]}")
        elif "is eaten by" in prompt:
            only(body, lambda t: low(t) in eats[named[0]], f"eaten by {named[0]}")
        elif "more than one trophic level" in prompt:
            only(body, lambda t: len(levels[low(t)]) > 1, "two levels")
        elif "role of" in prompt:
            lv = levels[named[0]]
            expect(len(lv) == 1, body, f"{named[0]} feeds at {lv}")
            only(body, lambda t: t == ROLES[max(lv)], f"role {ROLES[max(lv)]}")
        elif "die off" in prompt:
            x = named[0]
            only(body, lambda t: x in depends_on(low(t), eats), f"depends on {x}")
            expect(eats[key] == {x}, body, f"{key} also eats {eats[key] - {x}}")
        elif "10% rule" in prompt:
            lv = levels[named[0]]
            expect(len(lv) == 1, body, f"{named[0]} feeds at {lv}")
            same(body, grab(rf"total of ({NUM}) kJ", prompt) / 10 ** (max(lv) - 1), what="energy")
        else:
            m = re.search(r"is a (primary|secondary|tertiary) consumer in this food web", prompt)
            k = {"primary": 2, "secondary": 3, "tertiary": 4}[m.group(1)]
            only(body, lambda t: k in levels[low(t)], f"level {k}")

    def ef_energy_pyramid(self, body, tier):
        rows = pyramid_rows(fig_of(body))
        prompt = body["prompt"]
        vals = {name.lower(): amount(note) for name, note in rows}
        order = [name.lower() for name, _ in rows][::-1]                      # producers first
        expect(order == ["producers", "primary consumers", "secondary consumers", "tertiary consumers"], body, "levels out of order")
        if "marked “?”" in prompt:
            i = next(i for i, n in enumerate(order) if vals[n] is None)
            j = i - 1 if i > 0 else i + 1
            same(body, vals[order[j]] * 10.0 ** (j - i), what="missing level")
            for a, b in zip(order, order[1:]):
                if vals[a] is not None and vals[b] is not None:
                    expect(abs(vals[b] * 10 - vals[a]) < 1e-9, body, "the levels shown do not follow the 10% rule")
            return
        m = re.search(r"stored by the (.+?) is passed on to the (.+?)\?", prompt)
        if m:
            expect(order.index(m.group(2)) == order.index(m.group(1)) + 1, body, "not one step up")
            same(body, 100 * vals[m.group(2)] / vals[m.group(1)], what="share passed on")
        else:
            top = re.search(r"reaches the (.+?)\?", prompt).group(1)
            same(body, 100 * vals[top] / vals["producers"], what="share reaching the level")

    def ef_cycle(self, body, tier):
        fig, prompt = fig_of(body), body["prompt"]
        arrows = re.findall(r"([^;:]+?) to ([^;(]+?)(?: \(([^)]*)\))?[;.]", fig["alt"].split("Arrows: ", 1)[1].split("The boxes")[0])
        label = {}
        for a, b, text in arrows:
            process = FLOWS.get((a.strip().lower(), b.strip().lower()))
            expect(process is not None, body, f"no process joins {a!r} to {b!r}")
            label[process] = text
            if len(text) > 1:
                expect(text == process, body, f"the arrow from {a} to {b} is named {text!r}, not {process!r}")
        letters = [t for t in label.values() if len(t) == 1 and t != "X"]
        expect(len(letters) == len(set(letters)), body, "a letter is used twice")
        if "marked X" in prompt:
            process = next(p for p, t in label.items() if t == "X")
            only(body, lambda t: t.lower() == process, f"process {process}")
            for c in body["choices"]:
                expect(label.get(c["text"].lower(), "") in ("", "X"), body, f"{c['text']!r} is named on another arrow")
            return
        m = re.search(r"Which arrow represents (.+?)\?", prompt)
        if m:
            process = m.group(1)
        else:
            hits = {p for words, p in CASES.items() if words in prompt}
            expect(len(hits) == 1, body, f"the case matches {hits}")
            process = hits.pop()
        only(body, lambda t: t == f"Arrow {label[process]}", f"arrow {label.get(process)} ({process})")

    def ef_layers(self, body, tier):
        fig, prompt = fig_of(body), body["prompt"]
        bands = [(e["label"], e.get("note", "")) for e in fig["elements"] if e["type"] == "band"]
        names = [b[0] for b in bands]
        soil = "soil" in prompt
        if soil:
            shown = [n for n in names if n != "X"]
            expect(shown == [n for n in SOIL_ORDER if n in shown], body, "the horizons are out of order")
        else:
            expect([n for n in names if n != "X"] == [n for n in ("Thermosphere", "Mesosphere", "Stratosphere", "Troposphere") if n in names],
                   body, "the layers are out of order")
            for n, note in bands:
                if n != "X":
                    lo, hi = AIR_SPANS[n]
                    expect(str(lo) in note and (hi == 1000 or str(hi) in note), body, f"{n} is not at {note}")
        if "marked X" in prompt:
            i = names.index("X")
            if soil:
                expect(len(names) == 6, body, "an unnamed horizon needs the whole profile, or it could be one of two")
                layer = SOIL_ORDER[i]
            else:
                layer = ("Thermosphere", "Mesosphere", "Stratosphere", "Troposphere")[i]
            only(body, lambda t: layer_of(t) == layer, f"layer {layer}")
            return
        at = re.search(rf"(?:depth|height) of ({NUM}) (cm|km)", prompt)
        if at:
            v = float(at.group(1))
            hit = []
            for n, note in bands:
                nums = [float(x) for x in re.findall(r"\d+", note)]
                lo, hi = (nums[0], nums[1]) if len(nums) == 2 else (nums[0], math.inf)
                if lo < v < hi:
                    hit.append(n)
            expect(len(hit) == 1, body, f"{v} lies in {hit}")
            only(body, lambda t: layer_of(t) == hit[0], f"layer {hit[0]}")
            return
        layer = layer_of(prompt.split("Which layer is")[1])
        expect(layer in names, body, f"{layer} is not in the figure")
        only(body, lambda t: t == layer, f"layer {layer}")

    @staticmethod
    def _curves(fig):
        out = {}
        for ln in fig["lines"]:
            at50 = dict((p[0], p[1]) for p in ln["points"])[50]
            out[ln["label"]] = ("I" if at50 > 3 else "II" if at50 > 1.7 else "III", dict((p[0], p[1]) for p in ln["points"]))
        return out

    def ef_survivorship(self, body, tier):
        curves = self._curves(fig_of(body))
        prompt = body["prompt"]
        expect(sorted(k for k, _ in curves.values()) == ["I", "II", "III"], body, "the three curves are not of three types")
        letter = re.search(r"curve ([ABC])", prompt).group(1)
        kind, pts = curves[letter]
        if "most likely to describe" in prompt:
            only(body, lambda t: LIFE_TYPES[t.split()[0].rstrip(",")] == kind, f"type {kind}")
        elif "still alive at" in prompt:
            at = grab(rf"alive at ({NUM})%", prompt)
            same(body, 10 ** pts[at], tol=0.5, what="number alive")
        else:
            only(body, lambda t: next((k for w, k in DEATH_TYPES.items() if t.startswith(w)), None) == kind, f"type {kind}")

    def ef_transition(self, body, tier):
        fig, prompt = fig_of(body), body["prompt"]
        rate = {ln["label"]: [p[1] for p in ln["points"]] for ln in fig["lines"]}
        b, dth = rate["Birth rate"], rate["Death rate"]
        when = re.search(r"at the (start|end) of Stage (\d)", prompt)
        if "In which stage" in prompt:
            fits = []
            for k in (1, 2, 3, 4):
                b0, b1, d0, d1 = b[k - 1], b[k], dth[k - 1], dth[k]
                if "are high" in prompt:
                    ok = min(b0, b1, d0, d1) >= 30
                elif "are low" in prompt:
                    ok = max(b0, b1, d0, d1) <= 20
                elif "death rate falls quickly" in prompt:
                    ok = d0 - d1 >= 15 and b0 - b1 <= 10 and b1 >= 30
                else:
                    ok = b0 - b1 >= 15 and b1 - d1 < b0 - d0
                if ok:
                    fits.append(k)
            expect(len(fits) == 1, body, f"the description fits stages {fits}")
            only(body, lambda t: t == f"Stage {fits[0]}", f"stage {fits[0]}")
            return
        i = int(when.group(2)) if when.group(1) == "end" else 0
        gap = b[i] - dth[i]
        same(body, 700 / gap if "double" in prompt else gap / 10, what="rate or doubling time")

    def ef_inversion(self, body, tier):
        fig, prompt = fig_of(body), body["prompt"]
        pts = sorted(((p[1], p[0]) for p in fig["lines"][0]["points"]))           # (altitude, temperature)
        warm = [(a, c) for (a, ta), (c, tc) in zip(pts, pts[1:]) if tc > ta]
        expect(len(warm) == 1, body, "there should be one layer that warms with height")
        base, top = warm[0]
        temp = dict(pts)
        for (a, ta), (c, tc) in zip(pts, pts[1:]):
            if a != base:
                expect(abs((ta - tc) / (c - a) - 0.01) < 1e-9, body, "outside the inversion the air should cool 1 degree per 100 m")
        if "temperature at an altitude" in prompt:
            z = grab(rf"altitude of ({NUM}) m", prompt)
            (a, ta), (c, tc) = next(((a, ta), (c, tc)) for (a, ta), (c, tc) in zip(pts, pts[1:]) if a <= z <= c)
            same(body, ta + (tc - ta) * (z - a) / (c - a), what="temperature")
        elif "Between which altitudes" in prompt:
            only(body, lambda t: P.nums(t) == [base, top], f"inversion from {base} to {top}")
        elif "average rate" in prompt:
            same(body, (temp[top] - temp[base]) / (top - base) * 100, what="rate")
        else:
            same(body, temp[top] - temp[base], what="rise")

    def ef_biomagnification(self, body, tier):
        rows = pyramid_rows(fig_of(body))
        prompt = body["prompt"]
        vals = {name.lower(): amount(note) for name, note in rows}
        order = [name.lower() for name, _ in rows][::-1]
        if "marked “?”" in prompt:
            expect(len(order) == 3 and vals[order[1]] is None, body, "the missing level should be the middle of three")
            same(body, math.sqrt(vals[order[0]] * vals[order[2]]), tol=1e-9, what="missing level")
            return
        known = [vals[n] for n in order]
        expect(all(a < b for a, b in zip(known, known[1:])), body, "the concentration should rise up the chain")
        m = re.search(r"in (.+?) as in (.+?)\?", prompt.split("How many times")[1])
        same(body, vals[m.group(1)] / vals[m.group(2)], tol=1e-9, what="factor")


def recompute(name, body, tier):
    getattr(Check(), name)(body, tier)


# The tier whose figure shows most of what a family can draw, and a second picture where one family draws several things.
PREVIEW_TIER = {"ef_food_web": "hard", "ef_cycle": "hard", "ef_layers": "medium", "ef_biomagnification": "medium"}
PREVIEW_SEED = {}
PREVIEW_MORE = [("ef_food_web", "medium", s, f"ef_food_web_{s}") for s in (1, 2, 3, 4, 5, 6, 8, 9)] + \
               [("ef_cycle", t, s, f"ef_cycle_{t}_{s}") for t, s in (("easy", 1), ("easy", 2), ("medium", 1), ("medium", 4), ("hard", 2), ("hard", 5))] + \
               [("ef_layers", t, s, f"ef_layers_{t}_{s}") for t, s in (("easy", 1), ("easy", 3), ("hard", 2), ("hard", 5))] + \
               [("ef_biomagnification", "hard", 3, "ef_biomagnification_missing"), ("ef_energy_pyramid", "easy", 2, "ef_energy_pyramid_missing")]


def fixture():
    out = P.fixture(families(), PREVIEW_TIER, PREVIEW_SEED)
    for name, tier, seed, shown_as in PREVIEW_MORE:
        body = P.typical(families()[name], tier, seed)
        out.append({"name": shown_as, "tier": tier, "prompt": body["prompt"], "answer": right_of(body), "figure": fig_of(body)})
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
