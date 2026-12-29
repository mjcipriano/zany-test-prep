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
KIND_NAME = {"choropleth": "Choropleth map", "dot": "Dot distribution map", "graduated": "Graduated symbol map", "isoline": "Isoline map",
             "cartogram": "Cartogram"}
KIND_USE = {"choropleth": "rate or share", "dot": "clustered", "graduated": "total amount", "isoline": "changes continuously",
            "cartogram": "in proportion"}
KIND_FLAW = {"choropleth": "single class", "dot": "merge", "graduated": "overlap", "isoline": "estimated", "cartogram": "distorted"}

# Members of four organizations: this file's own copy, typed from the organizations' own lists (european-union.europa.eu,
# nato.int, asean.org, au.int; December 2026), under the names the outline data uses.
MEMBERS = {
    "EU": "Austria Belgium Bulgaria Croatia Cyprus Czechia Denmark Estonia Finland France Germany Greece Hungary Ireland Italy Latvia "
          "Lithuania Luxembourg Malta Netherlands Poland Portugal Romania Slovakia Slovenia Spain Sweden".split(),
    "NATO": "Albania Belgium Bulgaria Canada Croatia Czechia Denmark Estonia Finland France Germany Greece Hungary Iceland Italy Latvia "
            "Lithuania Luxembourg Montenegro Netherlands North_Macedonia Norway Poland Portugal Romania Slovakia Slovenia Spain Sweden "
            "Türkiye United_Kingdom United_States".split(),
    "ASEAN": "Brunei Cambodia Indonesia Laos Malaysia Myanmar Philippines Singapore Thailand Timor-Leste Vietnam".split(),
    "AU": "Algeria Angola Benin Botswana Burkina_Faso Burundi Cabo_Verde Cameroon Central_African_Republic Chad Comoros "
          "Republic_of_the_Congo Côte_d'Ivoire DR_Congo Djibouti Egypt Equatorial_Guinea Eritrea Eswatini Ethiopia Gabon Gambia Ghana "
          "Guinea Guinea-Bissau Kenya Lesotho Liberia Libya Madagascar Malawi Mali Mauritania Mauritius Morocco Mozambique Namibia Niger "
          "Nigeria Rwanda Western_Sahara São_Tomé_and_Príncipe Senegal Seychelles Sierra_Leone Somalia South_Africa South_Sudan Sudan "
          "Tanzania Togo Tunisia Uganda Zambia Zimbabwe".split(),
}
MEMBERS["ARCTIC"] = "Canada Denmark Finland Iceland Norway Russia Sweden United_States".split()      # arctic-council.org
MEMBERS = {k: {n.replace("_", " ") for n in v} for k, v in MEMBERS.items()}
ORG_NAME = {"EU": "European Union", "NATO": "North Atlantic Treaty Organization", "ASEAN": "Association of Southeast Asian Nations",
            "AU": "African Union", "ARCTIC": "Arctic Council"}
ORG_KIND = {"EU": "single market", "NATO": "military alliance", "ASEAN": "Southeast Asia", "AU": "states of Africa",
            "ARCTIC": "land in the Arctic"}

# The United States in 1861 (National Park Service, Library of Congress): the eleven states that seceded, with the
# month, and the four slave states that did not. This file's own copy.
SECEDED = {"South Carolina": (1860, 12), "Mississippi": (1861, 1), "Florida": (1861, 1), "Alabama": (1861, 1), "Georgia": (1861, 1),
           "Louisiana": (1861, 1), "Texas": (1861, 2), "Virginia": (1861, 4), "Arkansas": (1861, 5), "North Carolina": (1861, 5),
           "Tennessee": (1861, 6)}
STAYED_WITH_SLAVERY = {"Delaware", "Kentucky", "Maryland", "Missouri"}
SUMTER, INAUGURATION = (1861, 4), (1861, 3)               # the attack of April 12; Lincoln took office on March 4
# Year each present member joined the European Union or its forerunners (Council of the EU's timeline). Own copy.
JOINED = {1958: "Belgium France Germany Italy Luxembourg Netherlands", 1973: "Denmark Ireland", 1981: "Greece", 1986: "Portugal Spain",
          1995: "Austria Finland Sweden", 2004: "Cyprus Czechia Estonia Hungary Latvia Lithuania Malta Poland Slovakia Slovenia",
          2007: "Bulgaria Romania", 2013: "Croatia"}
JOINED = {name: year for year, names in JOINED.items() for name in names.split()}
OUTLINES = json.loads((ROOT / "tools" / "content_gen" / "data" / "map_outlines.json").read_text(encoding="utf-8"))["regions"]
COMPASS = {(0, -1): "North", (1, -1): "Northeast", (1, 0): "East", (1, 1): "Southeast", (0, 1): "South", (-1, 1): "Southwest",
           (-1, 0): "West", (-1, -1): "Northwest"}


def families():
    return {registry.family_name(fn): fn for fn in map_figures.FIGURE_FAMILIES + map_figures.REAL_FAMILIES + map_figures.HISTORY_FAMILIES}


def within(p, corners):
    """Ray casting: whether p is inside the outline."""
    inside = False
    for (x0, y0), (x1, y1) in zip(corners, corners[1:] + corners[:1]):
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < x0 + (p[1] - y0) * (x1 - x0) / (y1 - y0):
            inside = not inside
    return inside


def kind_of(fig):
    types = [e["type"] for e in fig["elements"]]
    if "polygon" not in types and sum(t == "rect" for t in types) == 6:
        return "cartogram"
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
        if "scale of the copy" in p:
            wide = grab(rf"copy of the map each square is ({NUM}) cm wide", p)
            return only(body, lambda t: t.startswith("1 : ") and P._f(t[4:]) == unit * 100000 / wide, "centimetres on the ground to one on the copy")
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


LEVELS = {}        # id(body) -> {state: 0 unshaded, 1 lightly shaded, 2 strongly shaded}, filled by read_real_map


def read_real_map(body):
    """(region, {state: shaded?}, {letter: state}) from the drawing.

    The outlines are in the data file's order, so the n-th outline drawn is the n-th in the file: the region is the
    one whose outlines match in number and in corners, a state's shading is its outlines' fill, and a letter belongs
    to the state whose outline its point falls in."""
    fig = fig_of(body)
    polys = [e for e in fig["elements"] if e["type"] == "polygon"]
    for region, data in OUTLINES.items():
        order = [(name, pts) for name, outlines in data["countries"].items() for pts in outlines]
        if len(order) == len(polys) and all(len(e["points"]) == len(pts) for e, (_, pts) in zip(polys, order)):
            break
    else:
        raise Mismatch("the outlines drawn are not those of any region in the data")
    shaded, LEVELS[id(body)] = {}, {}
    for e, (name, _) in zip(polys, order):
        dark = e.get("fill") != "surface"
        expect(shaded.setdefault(name, dark) == dark, body, f"{name} is shaded in one outline and not in another")
        LEVELS[id(body)][name] = 0 if not dark else 2 if e.get("solid") else 1
    letters = {}
    for e in fig["elements"]:
        if e["type"] == "text" and e["text"] in "ABCDE" and len(e["text"]) == 1:
            home = {name for q, (name, _) in zip(polys, order) if within((e["x"], e["y"]), [tuple(p) for p in q["points"]])}
            expect(len(home) == 1, body, f"letter {e['text']} is on {sorted(home) or 'no state'}")
            letters[e["text"]] = home.pop()
            expect(re.search(rf"\b{e['text']} marks {re.escape(letters[e['text']])}\b", fig["alt"]), body, f"the description misplaces letter {e['text']}")
    drawn = sorted(n for n, dark in shaded.items() if dark)
    if "Shaded: " in fig["alt"]:
        expect("Shaded: " + ", ".join(drawn) + "." in fig["alt"], body, "the description lists other shaded states than the drawing")
    return region, shaded, letters


def org_of(body, shaded):
    """The organization whose members, among the states drawn, are exactly the shaded ones."""
    found = [k for k, members in MEMBERS.items() if {n for n, dark in shaded.items() if dark} == members & set(shaded)]
    expect(len(found) == 1, body, f"the shaded states are the members of {found or 'no organization'}")
    return found[0]


def mf_org_map(self, body, tier):
    region, shaded, letters = read_real_map(body)
    org = org_of(body, shaded)
    p = body["prompt"]
    for key, name in (("EU", "European Union"), ("NATO", "NATO"), ("ASEAN", "ASEAN"), ("ARCTIC", "Arctic Council")):
        if f"shades the members of the {name}" in p or f"shades the members of {name}" in p or f"European members of {name}" in p:
            expect(org == key, body, f"the prompt says {name}; the shading is {org}'s")
    if "members of which organization" in p or "Which organization is it" in p:
        return only(body, lambda t: ORG_NAME[org] in t, ORG_NAME[org])
    if "Which description fits" in p:
        return only(body, lambda t: ORG_KIND[org] in t, ORG_KIND[org])
    expect(len(letters) == len(body["choices"]) >= 4, body, "a lettered state for every choice")
    if "is a member?" in p or "is not a member?" in p:
        want = "is a member?" in p
        return only(body, lambda t: shaded[letters[t]] == want, "the lettered state that is shaded" if want else "the one that is not")
    if "was a member until 2020" in p:
        expect(org == "EU", body, "the state that left in 2020 left the European Union")
        return only(body, lambda t: letters[t] == "United Kingdom", "the United Kingdom")
    other = "NATO" if "is a member of NATO?" in p else "EU"
    expect(other != org and "though not shaded" in p, body, "cannot read the question")
    only(body, lambda t: not shaded[letters[t]] and letters[t] in MEMBERS[other], f"unshaded and in {other}")


Check.mf_org_map = mf_org_map


def key_of(body):
    """{level: words} from the key under a map of three shadings."""
    els = fig_of(body)["elements"]
    out = {}
    for i, e in enumerate(els):
        if e["type"] == "rect" and e["w"] == 16:
            out[0 if e.get("fill") == "surface" else 2 if e.get("solid") else 1] = els[i + 1]["text"]
    return out


def mf_union_1861(self, body, tier):
    region, shaded, letters = read_real_map(body)
    level, p = LEVELS[id(body)], body["prompt"]
    expect(region == "usa_1861" and len(level) == 35, body, "the 34 states of 1861 and the territories")
    kind = lambda n: "seceded" if n in SECEDED else "stayed" if n in STAYED_WITH_SLAVERY else "free"
    if any(level.values()):                                  # a shaded map: its shading must be the history
        key = key_of(body)
        expect("Seceded" in key[2] and "did not" in key[1] and "Free" in key[0], body, f"cannot read the key {key}")
        for name, lv in level.items():
            want = 0 if name == "Territories" else {"seceded": 2, "stayed": 1, "free": 0}[kind(name)]
            expect(lv == want, body, f"{name} is drawn at shading {lv}")
    else:
        expect("without shading" in p, body, "an unshaded map must say so")
    expect(len(letters) == 4 and "Territories" not in letters.values(), body, "four lettered states")
    if "which lettered state seceded?" in p:
        return only(body, lambda t: kind(letters[t]) == "seceded", "the state that seceded")
    if "was a slave state that did not secede?" in p:
        return only(body, lambda t: kind(letters[t]) == "stayed", "the slave state that stayed")
    if "was a free state?" in p:
        return only(body, lambda t: kind(letters[t]) == "free", "the free state")
    if "allowed slavery but stayed" in p:
        return only(body, lambda t: kind(letters[t]) == "stayed", "the slave state that stayed")
    expect(all(n in SECEDED for n in letters.values()), body, "the prompt says all four joined the Confederacy")
    if "only after the attack on Fort Sumter" in p:
        return only(body, lambda t: SECEDED[letters[t]] >= SUMTER, "seceded in or after April 1861")
    expect("before Abraham Lincoln took office" in p, body, "cannot read the question")
    only(body, lambda t: SECEDED[letters[t]] < INAUGURATION, "seceded before March 1861")


def mf_eu_growth(self, body, tier):
    region, shaded, letters = read_real_map(body)
    level, p = LEVELS[id(body)], body["prompt"]
    expect(region == "europe", body, "a map of Europe")
    key = key_of(body)
    two = 2 in key
    for name, lv in level.items():
        want = 0 if name not in JOINED else (2 if JOINED[name] >= 2004 else 1) if two else 1
        expect(lv == want, body, f"{name} is drawn at shading {lv}; it joined in {JOINED.get(name)}")
    expect(set(JOINED) - set(level) == {"Malta"}, body, "every member but Malta is drawn")
    if two:
        expect("before 2004" in key[1] and "2004" in key[2] and "Not" in key[0], body, f"cannot read the key {key}")
    if "best explains why the states that its key marks" in p:
        east = "Bulgaria Croatia Czechia Estonia Hungary Latvia Lithuania Poland Romania Slovakia Slovenia".split()     # communist-ruled until 1989-91
        late = [n for n, y in JOINED.items() if y >= 2004]
        expect(two and all(n in late for n in east) and len(east) > len(late) / 2, body, "most of the later members")
        return only(body, lambda t: "communist states until" in t, "they had been communist states")
    expect(len(letters) == 4, body, "four lettered states")
    name = lambda t: letters[t]
    if "joined between 2004 and 2013?" in p:
        return only(body, lambda t: JOINED.get(name(t), 0) >= 2004, "joined from 2004")
    if "was a member before 2004?" in p:
        return only(body, lambda t: 0 < JOINED.get(name(t), 0) < 2004, "a member before 2004")
    if "joined in 1973 and left in 2020" in p:
        expect(not any(n in JOINED for n in letters.values()), body, "none of the four is a member now")
        return only(body, lambda t: name(t) == "United Kingdom", "the United Kingdom")
    expect(all(n in JOINED for n in letters.values()), body, "the prompt says all four are members")
    if "founded the European Economic Community" in p:
        return only(body, lambda t: JOINED[name(t)] == 1958, "a founder")
    if "joined in 1995" in p:
        return only(body, lambda t: JOINED[name(t)] == 1995, "joined in 1995")
    if "communist government until 1989" in p:
        return only(body, lambda t: JOINED[name(t)] in (2004, 2007), "joined in 2004 or 2007")
    years = sorted(JOINED[n] for n in letters.values())
    expect(len(set(years)) == 4, body, "four different years")
    if "joined most recently" in p:
        return only(body, lambda t: JOINED[name(t)] == years[-1], "the latest")
    expect("joined first" in p, body, "cannot read the question")
    only(body, lambda t: JOINED[name(t)] == years[0], "the earliest")


Check.mf_union_1861 = mf_union_1861
Check.mf_eu_growth = mf_eu_growth


def recompute(name, body, tier):
    getattr(Check(), name)(body, tier)


PREVIEW_TIER = {"mf_choropleth": "hard", "mf_scale": "hard", "mf_dot_map": "medium", "mf_map_type": "easy", "mf_org_map": "hard",
                "mf_union_1861": "medium", "mf_eu_growth": "hard"}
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
    # the maps of real places: each region with each organization, and each kind of lettered question
    wanted = {"easy": ["members of which organization", "is not a member?", "is a member?"],
              "medium": ["Which organization is it", "Which description fits", "until 2020"], "hard": ["member of the European Union?"]}
    for tier, phrases in wanted.items():
        for phrase in phrases:
            hits, seen = 0, set()
            for seed in range(1, 200):
                b = P.typical(families()["mf_org_map"], tier, seed)
                region, shaded, _ = read_real_map(b)
                key = (region, org_of(b, shaded))
                if phrase in b["prompt"] and key not in seen and hits < (5 if "which organization" in phrase else 2 if "description" in phrase else 1):
                    seen.add(key)
                    hits += 1
                    out.append({"name": f"mf_org_map_{tier}_{len(out)}", "tier": tier, "prompt": b["prompt"], "answer": right_of(b), "figure": fig_of(b)})
    # the history maps: one of each kind of question
    for name, tier, phrases in (("mf_union_1861", "easy", ["did not secede", "which lettered state seceded"]),
                                ("mf_union_1861", "hard", ["Fort Sumter"]), ("mf_eu_growth", "easy", ["between 2004 and 2013"]),
                                ("mf_eu_growth", "medium", ["founded", "joined in 1995"]), ("mf_eu_growth", "hard", ["best explains", "left in 2020"])):
        for phrase in phrases:
            b = next(b for b in (P.typical(families()[name], tier, seed) for seed in range(1, 200)) if phrase in b["prompt"])
            out.append({"name": f"{name}_{tier}_{len(out)}", "tier": tier, "prompt": b["prompt"], "answer": right_of(b), "figure": fig_of(b)})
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
