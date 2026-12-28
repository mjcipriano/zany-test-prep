"""The computed families of AP Environmental Science that no other test solves, worked out again from
what the student sees: the table, the graph or the numbers in the prompt.

Every check reads the question alone. It must fit exactly one option, and that option must be the key."""
from __future__ import annotations

import random
import re
import unittest

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from content_gen import env_data as D, env_figures as G, env_gen as V, topics_apes2 as T, util
from content_gen.ap_core import _NEAR_NOTE

DRAWS = 200
NUM = r"-?[\d,]*\.?\d+"


def nums(text):
    """The numbers in a text; the 2 of m² and of CO2 are not among them."""
    return [float(x.replace(",", "")) for x in re.findall(NUM, text.replace("−", "-"))]


def rows(body):
    return [[float(c.replace(",", "")) if re.fullmatch(NUM, c) else c for c in r] for r in body["stimulus"]["table"]["rows"]]


def curve(body, name=""):
    return next(ln["points"] for ln in body["stimulus"]["figure"]["lines"] if ln.get("label", "") == name)


def at(points, x):
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    raise AssertionError(x)


def half(points):
    return next(x0 + (50 - y0) * (x1 - x0) / (y1 - y0) for (x0, y0), (x1, y1) in zip(points, points[1:]) if y0 <= 50 <= y1 and y1 > y0)


# --------------------------------------------------------------- one solver for each family: the value of the answer

def water(b):
    t, p = rows(b), b["prompt"]
    if "stretch" in p:
        jump = [t[i + 1][2] - t[i][2] for i in range(4)]
        i = jump.index(max(jump))
        assert t[i][1] - t[i + 1][1] == max(t[k][1] - t[k + 1][1] for k in range(4))
        return f"Between sites {i + 1} and {i + 2}"
    if "percent" in p:
        return 100 * (t[0][1] - t[4][1]) / t[0][1]
    i, j = (int(v) - 1 for v in re.findall(r"site (\d)", p))
    c = 2 if "nitrate" in p else 1
    return abs(t[j][c] - t[i][c])


def energy(b):
    t = {r[0]: (r[1], r[2]) for r in rows(b)}
    if "renewable" in b["prompt"]:
        return sum(t[k][0] for k in ("Hydroelectric", "Wind", "Solar"))
    per = sum(s * g / 100 for s, g in t.values())
    if "On average" in b["prompt"]:
        return per
    k = "Coal" if "all of its coal" in b["prompt"] else "Natural gas"
    return 100 * t[k][0] * t[k][1] / 100 / per


def population(b):
    c, p = curve(b), b["prompt"]
    if "carrying capacity" in p:
        assert c[-1][1] == c[-2][1]
        return c[-1][1]
    if "fastest" in p:
        i = max(range(len(c) - 1), key=lambda i: c[i + 1][1] - c[i][1])
        return f"Between years {c[i][0]} and {c[i + 1][0]}"
    i, j = (int(v) for v in re.findall(r"year (\d+)", p))
    return (at(c, j) - at(c, i)) / (j - i)


def trend(b):
    c, p = curve(b), b["prompt"]
    year = int(re.findall(r"in (\d{4})\?", p)[0]) if "in 2" in p or "in 19" in p.split("?")[0].split(".")[-1] else None
    slope = (c[-1][1] - c[0][1]) / 5
    if "average rate" in p:
        return abs(slope)
    return c[0][1] + slope * (year - 1970) / 10


def dose(b):
    t, p = rows(b), b["prompt"]
    ld = {k: next(r[0] for r in t if r[k] == 50) for k in (1, 2)}
    if "What is the LD50" in p:
        return ld[1]
    if "more toxic" in p:
        return f"{'Compound A' if ld[1] < ld[2] else 'Compound B'}, because its LD50 is lower"
    return max(r[0] for r in t if r[1] == 0) / 100


def age(b):
    t, p = rows(b), b["prompt"]
    if "grow fastest" in p:
        return max(t, key=lambda r: r[1])[0]
    if "last stage" in p:
        r = min(t, key=lambda r: r[1])
        assert r[3] == max(x[3] for x in t)
        return r[0]
    r = next(r for r in t if f"for {r[0]}," in p)
    return 100 * (r[1] + r[3]) / r[2]


def trophic(b):
    p = b["prompt"]
    steps = {"primary": 1, "secondary": 2, "tertiary": 3}
    if "What is its gross" in p:
        return sum(nums(p.replace("m²", "m"))[:2])
    if "gross primary" in p:
        g, r = nums(p.replace("m²", "m"))[:2]
        return (g - r) / 10
    k = steps[re.search(r"(primary|secondary|tertiary) consumers", p)[1]]
    return nums(p)[0] * (10 ** k if "did the producers store" in p else 0.1 ** k)


def growth(b):
    v = nums(b["prompt"])
    if "steady" in b["prompt"]:
        return 70 / v[0]
    assert v[1] == v[3] == 1000
    rate = 100 * (v[0] - v[2]) / 1000
    return rate if "annual rate" in b["prompt"] else 70 / rate


def power(b):
    p, v = b["prompt"], nums(b["prompt"].replace("-watt", " watt"))
    if "electrical energy does" in p:
        return v[0] * v[1] * v[2] / 1000
    if "LED save" in p:
        return (v[0] - v[1]) / 1000 * v[3] * v[2]
    if "What share" in p:
        return v[0] * v[1] * v[2] / 10000
    put_in = v[1] / (v[0] / 100)
    return f"{put_in:,.0f} MJ in; {put_in - v[1]:,.0f} MJ lost"


def halflife(b):
    p = b["prompt"]
    life = nums(re.search(rf"half-life (?:of|is) about ({NUM})", p)[1])[0]
    if "how long does it take" in p:
        return life * {"one quarter": 2, "one eighth": 3, "one sixteenth": 4}[re.search(r"to (one \w+) of", p)[1]]
    if "storage" in p:
        time, left = nums(re.search(rf"After ({NUM})", p)[1])[0], nums(re.search(rf"hold ({NUM}) g", p)[1])[0]
        return left * 2 ** (time / life)
    time = nums(re.search(rf"after ({NUM})", p)[1])[0]
    share = 0.5 ** (time / life)
    if "contains" in p:
        return nums(re.search(rf"contains ({NUM}) g", p)[1])[0] * share
    return 100 * (1 - share if "decayed" in p else share)


def percent(b):
    p, a = b["prompt"], nums(b["prompt"].replace("PM2.5", "PM").replace("CO2", "CO"))
    if "What was the percent" in p:
        return 100 * abs(a[1] - a[0]) / a[0]
    k = a[1] if "What was the new value" in p else a[0]
    f = 1 + k / 100 if re.search(r"\b(rose|risen)\b", p) else 1 - k / 100
    return a[0] * f if "What was the new value" in p else a[1] / f


def inversion(b):
    line, p = b["stimulus"]["figure"]["lines"][0]["points"], b["prompt"]
    pts = sorted((z, t) for t, z in line)
    if "at an altitude of" in p:
        return at(pts, nums(re.search(r"altitude of ([\d,]+) m", p)[1])[0])
    lo, hi = next((u, v) for u, v in zip(pts, pts[1:]) if v[1] > u[1])
    if "Between which" in p:
        return f"From {lo[0]:,} m to {hi[0]:,} m"
    return hi[1] - lo[1] if "How much warmer" in p else (hi[1] - lo[1]) / (hi[0] - lo[0]) * 100


def magnification(b):
    alt, p = b["stimulus"]["figure"]["alt"], b["prompt"]
    level = {m[0].strip().lower(): float(m[1]) if m[1] != "?" else None for m in re.findall(r"([A-Z][a-z ]+) \(([\d.]+|\?)(?: ppm)?\)", alt)}
    if None in level.values():
        top, _, low = level.values()
        return (top * low) ** 0.5
    hi, lo = re.search(r" in ([a-z ]+) as in ([a-z ]+)\?", p).groups()
    return level[hi] / level[lo]


def transition(b):
    alt, p = b["stimulus"]["figure"]["alt"], b["prompt"]
    birth, death = ([float(v) for v in re.search(rf"{w} rate ([\d, ]+)", alt)[1].strip(", ").split(",")] for w in ("Birth", "death"))
    k = re.search(r"end of Stage (\d)", p)
    if "In which stage" in p:
        return {"both the birth rate and the death rate are high": "Stage 1", "the death rate falls quickly while the birth rate stays high": "Stage 2",
                "the birth rate falls toward the death rate": "Stage 3", "both the birth rate and the death rate are low": "Stage 4"}[re.search(r"true that (.*)\?", p)[1]]
    rate = (birth[int(k[1])] - death[int(k[1])]) / 10
    return rate if "natural increase" in p else 70 / rate


def ore(b):
    p = b["prompt"]
    if "How much ore" in p:
        g, w = nums(p)[:2]
        return w * 100 / g
    if "richest" in p:
        old, new, want = nums(p)[:3]
        return want * 100 / new - want * 100 / old
    g, o = nums(p)[:2]
    return o * g / 100


def fuel(b):
    v, p = nums(b["prompt"]), b["prompt"]
    if "How much gasoline does it use" in p:
        return v[1] / v[0]
    if "It trades a car" in p:
        return v[0] / v[1] - v[0] / v[2]
    m, (a, c, d, e) = v[0], (v[2], v[3], v[5], v[6])
    s = {1: m / a - m / c, 2: m / d - m / e}
    k = max(s, key=s.get)
    return f"Car {k}, which would save {s[k]:,.0f} gallons a year"


def dose_curve(b):
    p, q = curve(b, "Chemical P"), curve(b, "Chemical Q")
    if "what percent" in b["prompt"]:
        return at(p, nums(b["prompt"])[0])
    if "more toxic" in b["prompt"]:
        return f"Chemical {'P' if half(p) < half(q) else 'Q'}, with an LD50 of {min(half(p), half(q)):g} mg/kg"
    return half(p) * nums(b["prompt"])[0] / 1000


SOLVERS = {D.ed_water: water, D.ed_energy: energy, D.ed_population: population, D.ed_trend: trend, D.ed_dose: dose, D.ed_age: age,
           V.ev_trophic: trophic, V.ev_growth: growth, V.ev_energy_calc: power, V.ev_halflife: halflife, V.ev_percent: percent, G.ef_inversion: inversion, G.ef_biomagnification: magnification, G.ef_transition: transition,
           T.mn_ore_grade: ore, T.en_fuel_economy: fuel, T.tx_dose_curve: dose_curve}


def fits(option, want, key):
    """Whether an option states the value: exactly if the key does, or within the rounding of the key's last digit."""
    if isinstance(want, str):
        return option == want
    digits = re.search(NUM, key)[0]
    places = len(digits.split(".")[1]) if "." in digits else 0
    room = 1e-6 if abs(nums(key)[0] - want) < 1e-6 else 0.5 * 10 ** -places + 1e-9
    return bool(nums(option)) and abs(nums(option)[0] - want) <= room


class EnvironmentalFamilies(unittest.TestCase):
    def test_every_key_worked_out_again(self):
        util.set_option_count(4)
        for fn, solve in SOLVERS.items():
            rng = random.Random(20261228)
            for tier in ("easy", "medium", "hard"):
                right, places = set(), [0, 0, 0, 0]
                for _ in range(DRAWS):
                    body = fn(rng, tier)
                    texts = {c["id"]: c["text"] for c in body["choices"]}
                    key, want = texts[body["correct_choice"]], solve(body)
                    self.assertEqual(len(set(texts.values())), 4, body["prompt"])
                    self.assertTrue(fits(key, want, key), (fn.__name__, tier, body["prompt"], key, want))
                    self.assertEqual([t for t in texts.values() if fits(t, want, key)], [key], (fn.__name__, tier, body["prompt"], want))
                    right.add(key)
                    values = [nums(t)[0] if nums(t) else 0 for t in texts.values()]
                    if not isinstance(want, str) and len(set(values)) == 4:
                        places[sorted(values).index(nums(key)[0])] += 1
                self.assertGreaterEqual(len(right), 2, (fn.__name__, tier))
                if sum(places) == DRAWS:                     # no rank of the right answer holds half of the draws
                    self.assertLess(max(places), 0.62 * DRAWS, (fn.__name__, tier, places))

    def test_new_families_explain_their_own_wrong_answers(self):
        """The filler note of by_rank says nothing about the question. It may appear, but seldom."""
        util.set_option_count(4)
        for fn in (T.mn_ore_grade, T.en_fuel_economy, T.tx_dose_curve):
            rng, dull, n = random.Random(5), 0, 0
            for tier in ("easy", "medium", "hard"):
                for _ in range(DRAWS):
                    notes = [c.get("rationale", "") for c in fn(rng, tier)["choices"]]
                    dull += sum(_NEAR_NOTE in t or "check each step" in t for t in notes)
                    n += 3
            self.assertLess(dull / n, 0.08, fn.__name__)


if __name__ == "__main__":
    unittest.main()
