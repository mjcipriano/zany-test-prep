"""The multi-step questions of hard_science.py, with every computed key worked out again.

Each check below reads only what the student sees (the prompt, the table or the figure's data)
and solves the question by another route where there is one: small time steps in place of a
formula, substitution of every option into a balance, a simulation of a mistake in the
laboratory, a brute-force search over genotypes or atoms. It must pick exactly one option, and
that option must be the key.

Run from the repo root:  python3 -m unittest tools.tests.test_hard_science
"""
from __future__ import annotations

import collections
import itertools
import json
import math
import random
import re
import unittest
from fractions import Fraction

from tools.tests import helpers
from content_gen import ap_data, hard_science as H, registry, util
from content_gen.ap_core import numeric_values

EXAMS = ("apchem", "apbio", "apphysics1", "apes")
CONTENT = helpers.ROOT / "content" / "exams"
R = 0.0821
# Written by hand, with facts that are listed in docs/fact-checks.md; no computation can check them.
BY_HAND = {"tradeoff_farm", "tradeoff_land", "tradeoff_energy", "tradeoff_air", "tradeoff_waste", "tradeoff_global",
           "mend_the_study", "second_change", "cyclin_mutants"}

NUM = r"−?\d[\d,]*(?:\.\d+)?(?: × 10[⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)?"
DOWN = str.maketrans("₀₁₂₃₄₅₆₇₈₉⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "01234567890123456789-+")


def num(s):
    """The number that a cell or an option states: "1,250 kJ", "1.8 × 10⁻⁵ M", "1/9", "(3/4)K₀"."""
    s = str(s)
    m = re.search(r"(−?)\(?(\d+)/(\d+)", s)
    if m:
        return (-1 if m[1] else 1) * int(m[2]) / int(m[3])
    m = re.search(NUM, s)
    if not m:
        return None
    t = m[0].replace(",", "").replace("−", "-")
    if "×" in t:
        a, e = t.split(" × 10")
        return float(a) * 10 ** int(e.translate(DOWN))
    return float(t)


def read(text, pattern):
    """The numbers at the # signs of ``pattern``; "..." skips any text."""
    rx = "".join(f"({NUM})" if p == "#" else ".*?" if p == "..." else re.escape(p) for p in re.split(r"(#|\.\.\.)", pattern))
    m = re.search(rx, text, re.S)
    if not m:
        raise AssertionError(f"{pattern!r} not found in {text!r}")
    out = [num(x) for x in m.groups()]
    return out if len(out) != 1 else out[0]


class Q:
    def __init__(self, body):
        self.p = re.sub(r"\b([Aa])n (?=\d)", r"\1 ", body["prompt"])        # "an 8 kg" as "a 8 kg", for one pattern
        self.opts = [c["text"] for c in body["choices"]]
        self.key = next(c["text"] for c in body["choices"] if c["id"] == body["correct_choice"])
        stim = body.get("stimulus") or {}
        self.rows = (stim.get("table") or {}).get("rows", [])
        self.head = (stim.get("table") or {}).get("headers", [])
        self.fig = stim.get("figure")

    def f(self, pattern):
        return read(self.p, pattern)

    def has(self, *words):
        return any(w in self.p for w in words)

    def col(self, i):
        return [num(r[i]) for r in self.rows]


def the_option(q, answer):
    """Options that fit ``answer``: a number, a text, or a test to put to each option."""
    if callable(answer):
        return [o for o in q.opts if answer(o)]
    if isinstance(answer, str):
        return [o for o in q.opts if o == answer]
    vals = [(abs((num(o) if num(o) is not None else ZERO.get(o, 1.0)) - answer), o) for o in q.opts]
    vals.sort()
    size = max(abs(answer), 1e-12)
    decimals = len((re.search(r"\.(\d+)", vals[0][1]) or [None, ""])[1])
    slack = max(0.03 * size, 0.0 if "×" in vals[0][1] else 0.51 * 10 ** -decimals)
    if vals[0][0] > slack:
        return []
    return [vals[0][1]] + [o for e, o in vals[1:] if e < 1.35 * vals[0][0] + 1e-9]


ZERO = {"The same number": 1.0, "Equal to its weight": 1.0, "Half its weight": 0.5, "The same amount": 1.0, "At ground level": 0.0, "None is left": 0.0, "Just as fast": 1.0, "K₀": 1.0, "−K₀": -1.0, "The same as before": 1.0, "It must stay the same": 1.0}


def by_mistake(effect_of, high, low):
    """For "which mistake would make the result too large": ``effect_of(option)`` is the result with
    the mistake divided by the true one."""
    def check(q):
        up = q.has(*high)
        assert up != q.has(*low), q.p
        return lambda o: (effect_of(o) > 1.0005) if up else (effect_of(o) < 0.9995)
    return check


def lookup(table, option):
    hits = [v for k, v in table.items() if k in option]
    assert len(hits) == 1, (option, hits)
    return hits[0]


C = {}


def check(fn):
    C[fn.__name__] = fn
    return fn


# =================================================================== chemistry

@check
def hydrate_formula(q):
    M = q.f("Q #,")
    a, b, c = q.col(1)
    return next(x for x in range(1, 40) if abs((b - a) * M / (M + 18 * x) - (c - a)) < 0.02)


def _hydrate(o):
    cruc, n, x, M = 20.0, 0.02, 5, 160.0
    def result(m0, m1, m2):
        return ((m1 - m2) / 18) / ((m2 - m0) / M)
    m0, m1, m2 = cruc, cruc + n * (M + 18 * x), cruc + n * M
    new = lookup({"stopped while": (m0, m1, m2 + 0.3), "humid air": (m0, m1, m2 + 0.4), "jumped out": (m0, m1, m2 - 0.5), "gave off a gas": (m0, m1, m2 - 0.4),
                  "crucible was wet": (m0 + 0.2, m1 + 0.2, m2), "larger sample": (cruc, cruc + 2 * n * (M + 18 * x), cruc + 2 * n * M), "0.20 g too high": (m0 + .2, m1 + .2, m2 + .2)}, o)
    return result(*new) / result(m0, m1, m2)


C["hydrate_error"] = by_mistake(_hydrate, ["too large"], ["too small"])


@check
def two_salt_mixture(q):
    ma = {"MgCO₃": 44 / 84.3, "CaCO₃": 44 / 100.1, "NaCl": 35.5 / 58.4, "KCl": 35.5 / 74.6}
    if q.has("CO₂ given off"):
        tot, out = q.f("A # g mixture...is # g.")
        a, b = "MgCO₃", "CaCO₃"
    else:
        tot, out = q.f("A # g mixture...contain # g")
        a, b = "NaCl", "KCl"
    want = re.search(r"by mass, is (\S+)\?", q.p)[1]
    other = b if want == a else a
    best = min(range(0, 101), key=lambda p: abs(tot * (p / 100 * ma[want] + (1 - p / 100) * ma[other]) - out))
    return lambda o: abs(num(o) - best) <= 1.5


@check
def ionization_table(q):
    e = q.col(1)
    v = max(range(1, 5), key=lambda i: e[i] / e[i - 1])
    an, qa = {"oxygen": ("O", 2), "nitrogen": ("N", 3), "chlorine": ("Cl", 1), "sulfur": ("S", 2)}[re.search(r"with (\w+)\?", q.p)[1]]
    def neutral(o):
        m = re.fullmatch(rf"X(\d*){an}(\d*)", o.translate(DOWN))
        a, b = int(m[1] or 1), int(m[2] or 1)
        return a * v == b * qa and math.gcd(a, b) == 1
    return neutral


@check
def isoelectronic_ions(q):
    m = re.search(r"ions X(\S*)⁺ and Y(\S*)⁻", q.p)
    p, n = (int(s.translate(DOWN) or 1) for s in m.groups())
    z = {"neon": 10, "argon": 18, "krypton": 36}[re.search(r"atom of (\w+)", q.p)[1]]
    protons = {"X": z + p, "Y": z - n}
    return lambda o: num(o) == protons["X"] - protons["Y"] and re.search(r"and (\w)\S* is the larger", o)[1] == min(protons, key=protons.get)


@check
def lattice_table(q):
    s = []
    for r in q.rows:
        a, b = (int(x[0]) for x in r[1].split(", "))
        assert a == b, "one type of crystal needs one ratio of ions"
        s.append(a * b / (num(r[2]) + num(r[3])))
    if q.has("highest"):
        return f"Compound {s.index(max(s)) + 1}"
    if q.has("lowest"):
        return f"Compound {s.index(min(s)) + 1}"
    i, j = (int(x) - 1 for x in re.search(r"in Compound (\d) as in Compound (\d)", q.p).groups())
    return s[i] / s[j]


@check
def bond_wells(q):
    low = {}
    for ln in q.fig["lines"]:
        pts = ln["points"]
        low[ln["label"]] = min((y, x) for x, y in pts)
    if q.has("stronger"):
        best = min(low, key=lambda k: low[k][0])
        assert low[best][1] > max(v[1] for k, v in low.items() if k != best)      # the shorter bond is the weaker one
        return lambda o: o.startswith(best) and "farther below zero" in o
    words = {"one": 1, "two": 2, "three": 3}
    total = sum(words[w] * -low[k][0] for w, k in re.findall(r"(\w+) moles? of (Molecule \d)", q.p))
    return round(total, -2)


GEOM = {"linear": [(2, 0), (2, 3)], "bent": [(2, 1), (2, 2)], "trigonal planar": [(3, 0)], "trigonal pyramidal": [(3, 1)], "T-shaped": [(3, 2)], "tetrahedral": [(4, 0)], "seesaw": [(4, 1)],
        "square planar": [(4, 2)], "trigonal bipyramidal": [(5, 0)], "square pyramidal": [(5, 1)], "octahedral": [(6, 0)]}


def _ion(s):
    m = re.fullmatch(r"XF(\d)([+-]?)", s.translate(DOWN))
    return int(m[1]), {"": 0, "+": 1, "-": -1}[m[2]]


def _valence(formula, shape):
    b, c = _ion(formula)
    found = {b + 2 * l + c for bb, l in GEOM[shape] if bb == b}
    assert len(found) == 1
    return found.pop()


@check
def shape_to_shape(q):
    m = re.search(r"(XF\S+), which is ([\w -]+)\..*?(XF\S+)\?", q.p)
    v = _valence(m[1], m[2])
    b, c = _ion(m[3])
    lone = (v - c - b) / 2
    return lambda o: (b, lone) in GEOM[o if o in GEOM else o[0].lower() + o[1:]]


@check
def shape_to_group(q):
    m = re.search(r"(XF[^ ,]+), every.*shape is ([\w -]+)\.", q.p)
    return _valence(m[1], m[2])


@check
def best_resonance(q):
    val, en = {"N": 5, "O": 6, "C": 4, "S": 6}, {"O": 3.44, "N": 3.04, "S": 2.58, "C": 2.55}
    order = {"–": 1, "=": 2, "≡": 3}
    scored = {}
    for o in q.opts:
        s, said = o.split(", with formal charges ")
        a, b1, m, b2, c = s
        b1, b2 = order[b1], order[b2]
        fc = [val[a] - (8 - 2 * b1) - b1, val[m] - (8 - 2 * (b1 + b2)) - (b1 + b2), val[c] - (8 - 2 * b2) - b2]
        said = [int(x.replace("−", "-").replace("+", "")) for x in re.findall(r"[+−]?\d", said)]
        if fc == said:
            scored[o] = (sum(map(abs, fc)), -max(en[x] for x, f in zip((a, m, c), fc) if f < 0))
    best = min(scored.values())
    return lambda o: scored.get(o) == best


@check
def sealed_flask(q):
    pv, T = q.f("is # atm at # K")
    if q.has("smallest empty flask"):
        n = q.f("which # mol")
        return next(v / 1000 for v in range(1, 200000) if n * R * T / (v / 1000) <= pv)
    if q.has("A sample") or q.has("is sealed in an empty"):
        n, V = q.f("A # mol sample...empty # L")
    else:
        V, liq, V2 = q.f("A # L container...with # mol...to # L")
        n, V = pv * V / (R * T) + liq, V2
    return min(pv, n * R * T / V)


@check
def chromatography(q):
    d = q.col(1)
    # most polar dye: slowest on polar paper, fastest on a nonpolar sheet
    polar_first = q.p.index("polar paper") < q.p.index("The table") and "on polar paper with a nonpolar" in q.p.split("The table")[0]
    rank = sorted(range(4), key=lambda i: d[i], reverse=not polar_first)          # most polar first
    second_polar = not polar_first
    moves = rank[::-1] if second_polar else rank                                  # fastest first in the second run
    return f"Dye {(moves[0] if q.has('farthest') else moves[-1]) + 1}"


@check
def joined_flasks(q):
    if q.has("spark"):
        v1, p1, v2, p2 = q.f("A # L flask of CO at # atm...to a # L flask of O₂ at # atm")
        co, o2, co2 = p1 * v1, p2 * v2, 0.0
        step = 1e-3
        while co >= 2 * step and o2 >= step:
            co, o2, co2 = co - 2 * step, o2 - step, co2 + 2 * step
        return (co + o2 + co2) / (v1 + v2)
    v1, v2, p2, tot = q.f("A # L flask of helium and a # L flask of neon at # atm...settles at # atm")
    return lambda o: abs((num(o) * v1 + p2 * v2) / (v1 + v2) - tot) < 0.006


def _dumas(o):
    m, T, P, V = 0.4, 373.0, 1.0, 0.13
    k = lookup({"Drops of water": (m + .05, T, P, V), "before the last of the liquid": (m + .05, T, P, V), "holds more than the volume": (m * 1.05, T, P, V), "below the true temperature": (m, T - 5, P, V), "barometer": (m, T, P * 1.03, V),
                "was lost when": (m - .05, T, P, V), "More of the liquid": (m, T, P, V), "five minutes longer": (m, T, P, V)}, o)
    return (k[0] * k[1] / (k[2] * k[3])) / (m * T / (P * V))


C["vapor_mass_error"] = by_mistake(_dumas, ["too high"], ["too low"])


@check
def density_mixture(q):
    a, b = re.search(r"mixture of (\S+) and (\S+) has", q.p).groups()
    d, T, P = q.f("density of # g/L at # K and # atm")
    m1, m2 = (float(x) for x in re.search(rf"masses: {a} ([\d.]+), {b} ([\d.]+)", q.p).groups())
    want = re.search(r"mole fraction of (\S+) in", q.p)[1]
    def fits(o):
        x = num(o)
        M = x * m1 + (1 - x) * m2 if want == a else x * m2 + (1 - x) * m1
        return abs(P * M / (R * T) - d) < 0.012 * d
    return fits


@check
def beer_alloy(q):
    m, V1, a, V2, A, k, M = q.f("A # g piece...up to # mL. A # mL portion...to # mL...is #. A calibration...(# M⁻¹)...: # g/mol")
    def fits(o):
        n = m * num(o) / 100 / M
        return abs(k * n / (V1 / 1000) * a / V2 - A) < 0.03 * A
    return fits


def _cell(o):
    return lookup({"fingerprint": 1.1, "more concentrated sample": 1.1, "twice as wide": 2, "rinsed with water": 0.9, "blank": 0.9, "wavelength": 0.8, "a little higher": 1, "Twice as much of the sample": 1}, o)


C["absorbance_error"] = by_mistake(_cell, ["too high"], ["too low"])


@check
def shared_ion(q):
    c2, v1, c1, c = q.f("volume of # M...to # mL of # M...equal to # M")
    s2 = re.search(r"M (\S+) must be added", q.p)[1]
    n = {"CaCl₂": 2, "AlCl₃": 3, "MgCl₂": 2, "Ca(NO₃)₂": 2, "Al(NO₃)₃": 3}[s2]
    return next(v for v in range(1, 2000) if (c1 * v1 + n * c2 * v) / (v1 + v) >= c - 1e-9)


@check
def ratio_curve(q):
    v, w, s = q.col(0), q.col(1), q.col(2)
    i = s.index(max(s))
    r = Fraction(int(v[i]), int(w[i]))
    def same(o):
        m = re.fullmatch(r"M(\d*)A(\d*)", o.translate(DOWN))
        return Fraction(int(m[1] or 1), int(m[2] or 1)) == r
    return same


@check
def back_titration(q):
    m, va, ca, vb, cb, M = q.f("mass # g...into # mL of # M HCl...needs # mL of # M...mass: # g/mol")
    k = 1 if q.has("NaHCO₃ + HCl") else 2
    return lambda o: abs(ca * va - k * m * num(o) / 100 / M * 1000 - cb * vb) < 0.02 * ca * va


@check
def equal_masses(q):
    m = q.f("of # g of each") if "of # g" in q.p else q.f(", # g of each")
    eq = re.search(r"possible: (.*?)\. What", q.p)[1]
    a, b = re.findall(r"(\d*)(\S+)", eq.split(" → ")[0].replace(" + ", " "))
    M = {n: float(x) for n, x in re.findall(r"(\S+) ([\d.]+)(?:,| g/mol)", q.p.split("Molar masses: ")[1])}
    n = [m / M[a[1]], m / M[b[1]]]
    c = [int(a[0] or 1), int(b[0] or 1)]
    k = min(n[0] / c[0], n[1] / c[1])
    return max((n[i] - k * c[i]) * M[x[1]] for i, x in enumerate((a, b)))


SALTS = {"AgNO₃": {"Ag⁺": 1}, "CaCl₂": {"Ca²⁺": 1, "Cl⁻": 2}, "NaCl": {"Cl⁻": 1}, "Pb(NO₃)₂": {"Pb²⁺": 1}, "KI": {"I⁻": 1}, "BaCl₂": {"Ba²⁺": 1, "Cl⁻": 2}, "Na₂SO₄": {"SO₄²⁻": 1}, "Na₃PO₄": {"PO₄³⁻": 1}, "Al₂(SO₄)₃": {"SO₄²⁻": 3}}
SOLIDS = {"AgCl": ("Ag⁺", 1, "Cl⁻", 1), "PbI₂": ("Pb²⁺", 1, "I⁻", 2), "BaSO₄": ("Ba²⁺", 1, "SO₄²⁻", 1), "Ca₃(PO₄)₂": ("Ca²⁺", 3, "PO₄³⁻", 2)}


@check
def ion_left_over(q):
    v1, c1, v2, c2 = q.f("# mL of # M...with # mL of # M")
    s1, s2, ppt = re.search(r"M (\S+) is mixed.*?M (\S+)\. (\S+) precipitates", q.p).groups()
    ion = re.search(r"concentration of the (\S+) that", q.p)[1]
    have = collections.Counter()
    for s, n in ((s1, v1 * c1), (s2, v2 * c2)):
        for i, k in SALTS[s].items():
            have[i] += k * n
    a, na, b, nb = SOLIDS[ppt]
    step = 1e-3
    while have[a] >= na * step and have[b] >= nb * step:
        have[a] -= na * step
        have[b] -= nb * step
    return have[ion] / (v1 + v2)


@check
def conductivity(q):
    vb, cb, ca = q.f("in # mL of # M Ba(OH)₂, and # M")
    def ions(v):                                            # mmol of charge carriers, counted by hand
        ba, acid = cb * vb, ca * v
        return abs(ba - acid) * 3
    best = min((k / 100 for k in range(1, 12000)), key=ions)
    return lambda o: abs(num(o) - best) < 0.02 and "left the solution" in o


@check
def redox_titration(q):
    m, v, c = q.f("A # g sample...needs # mL of # M")
    M = q.f("of iron: #" if q.has("of iron:") else "of tin: #")
    e = 5 if q.has("5e⁻") else 6
    lost = 2 if q.has("2e⁻.") else 1
    return lambda o: abs(m * num(o) / 100 / M * lost - e * c * v / 1000) < 0.006 * e * c * v / 1000 + 1e-7


@check
def two_changes(q):
    t = [[num(x) for x in r[1:]] for r in q.rows]
    a, b = q.f("[A] = # M and [B] = # M")
    fits = []
    for m, n in itertools.product(range(4), repeat=2):
        ks = [r / (x ** m * y ** n) for x, y, r in t]
        if max(ks) / min(ks) < 1.08:
            fits.append((m, n, sum(ks) / 3))
    assert len(fits) == 1, (t, fits)
    m, n, k = fits[0]
    return k * a ** m * b ** n


@check
def squeeze_rate(q):
    law = re.search(r"rate = k(\S+)\. A", q.p)[1].translate(DOWN)
    e = {c: int(n or 1) for c, n in re.findall(r"\[(\w)\](\d?)", law)}
    c = {"A": Fraction(2) if q.has("into half") else Fraction(3)}
    c["B"] = c["A"]
    part, who = re.search(r"moment (half|two thirds) of the (\w)", q.p).groups()
    c[who] *= Fraction(1, 2) if part == "half" else Fraction(1, 3)
    out = math.prod(c[x] ** n for x, n in e.items())
    return lambda o: abs((ZERO[o] if o in ZERO else num(o)) - out) < 1e-9


@check
def later_decay(q):
    a, b, t, c = q.f("from # M to # M in # minutes...fall to # M")
    k = math.log(a / b) / t
    return math.log(b / c) / k


@check
def fast_first_step(q):
    """Give the substances numbers, let step 1 reach equilibrium, and compare rates."""
    s1, s2 = re.search(r"equilibrium\): (.*?)\. Step 2 \(slow\): (.*?)\. Which", q.p).groups()
    def rate(c):
        K = 1.7e-4
        if s1 == "2A ⇌ I":
            I = K * c["A"] ** 2
        elif s1 == "A + B ⇌ I":
            I = K * c["A"] * c["B"]
        elif s1 == "A₂ ⇌ 2I":
            I = math.sqrt(K * c["A2"])
        else:
            I = K * c["A"] * c["B"] / c["D"]
        return I * I if s2.startswith("2I") else I * c["C"]
    def law(o, c):
        if "[I]" in o:
            return None                                      # not a rate law in measurable concentrations
        up, _, down = o.replace("Rate = k", "").partition("/")
        val = 1.0
        for part, sign in ((up, 1), (down, -1)):
            for n, e in re.findall(r"\[(\w₂?)\](¹ᐟ²|³ᐟ²|[²³⁴])?", part):
                p = {"": 1, "¹ᐟ²": .5, "³ᐟ²": 1.5, "²": 2, "³": 3, "⁴": 4}[e]
                val *= c[n.replace("₂", "2")] ** (sign * p)
        return val
    sets = [dict(zip(("A", "B", "C", "D", "A2"), v)) for v in ((1, 1, 1, 1, 1), (2, 1, 1, 1, 3), (1, 3, 1, 1, 1), (1, 1, 5, 1, 1), (1, 1, 1, 7, 1), (2, 3, 5, 7, 11))]
    def fits(o):
        if law(o, sets[0]) is None:
            return False
        r = [rate(c) / law(o, c) for c in sets]
        return max(r) / min(r) < 1 + 1e-9
    return fits


@check
def pick_mechanism(q):
    overall, law = re.search(r"reaction (.*?) has the experimental rate law (rate = \S+)\. Which", q.p).groups()
    def side(s):
        out = collections.Counter()
        for n, x in re.findall(r"(\d*)([A-Z])", s):
            out[x] += int(n or 1)
        return out
    def fits(o):
        s1, s2 = re.search(r"Step 1 \(.*?\): (.*?)\. Step 2 \(.*?\): (.*)", o).groups()
        l1, r1 = map(side, re.split(" → | ⇌ ", s1))
        l2, r2 = map(side, re.split(" → | ⇌ ", s2))
        net = l1 + l2
        net.subtract(r1)
        net.subtract(r2)
        a, b = map(side, overall.split(" → "))
        a.subtract(b)
        if {k: v for k, v in net.items() if v} != {k: v for k, v in a.items() if v}:
            return False
        orders = collections.Counter(l1)
        if "Step 2 (slow)" in o:
            orders.update({k: v for k, v in l2.items() if k != "X"})
        said = {c: int(n or 1) for c, n in re.findall(r"\[(\w)\](\d?)", law.translate(DOWN))}
        return dict(orders) == said
    return fits


@check
def two_step_profile(q):
    e = q.col(1)
    if q.has("reverse"):
        e = e[::-1]
    return max(e[1] - e[0], e[3] - e[2])


@check
def ice_and_water(q):
    mi, M, T = q.f("# g of ice at 0°C is stirred into # g of water at #°C")
    heat, ice = 0.0, mi                                      # take heat from the water in small steps
    t, dq = T, 5.0
    while ice > 0 and t > 0:
        t -= dq / (4.18 * M)
        ice -= dq / 334
    if q.has("How much ice"):
        return max(ice, 0)
    return (M * t) / (M + mi)


def _coffee_cup(o):
    base = dict(mw=100.0, used=100.0, n=0.05, nused=0.05, dT=10.0, c=1.0)
    def res(k):
        return k["used"] * k["dT"] / k["nused"]
    k = dict(base)
    k.update(lookup({"no lid": dict(dT=9.5), "stuck to the paper": dict(dT=9.0), "highest temperature was missed": dict(dT=9.4), "held more water": dict(dT=9.1), "held less water": dict(dT=11.0), "starting temperature": dict(dT=10.5),
                     "below the true mass": dict(nused=0.045), "1 degree too high": {}, "fine powder": {}}, o))
    return res(k) / res(base)


C["dissolving_error"] = by_mistake(_coffee_cup, ["too large"], ["too small"])


@check
def scaled_neutralization(q):
    c0, dt = q.f("50 mL of # M HCl...rises by #°C")
    va, ca, vb, cb = q.f("when # mL of # M HCl is mixed with # mL of # M")
    per = dt * 100 / (c0 * 50)                               # degrees × mL for each mmol
    return per * min(va * ca, vb * cb) / (va + vb)


ATOMS = {"ethane": (2, 6), "propane": (3, 8), "ethene": (2, 4), "ethyne": (2, 2), "methanol": (1, 4), "ethanol": (2, 6), "methane": (1, 4)}


@check
def formation_from_burning(q):
    n = re.search(r"mol of (\w+),", q.p)[1]
    heat = q.f("releases # kJ")
    c, h = ATOMS[n]
    return lambda o: abs(c * -393.5 + h / 2 * -285.8 - num(o.replace("+", "")) + heat) < 0.2


@check
def hess_from_burning(q):
    comb = {r[0]: num(r[1]) for r in q.rows}
    # enthalpies of formation from the table, then products minus reactants
    atoms = {"C₂H₄(g)": (2, 4), "C₂H₂(g)": (2, 2), "C₂H₆(g)": (2, 6), "C₃H₈(g)": (3, 8), "CH₄(g)": (1, 4), "H₂(g)": (0, 2)}
    hf = {k: atoms[k][0] * -393.5 + atoms[k][1] / 2 * comb["H₂(g)"] - v for k, v in comb.items()}
    l, r = re.search(r"reaction (.*?)\?", q.p)[1].split(" → ")
    tot = lambda s: sum(int(n or 1) * hf[x] for n, x in re.findall(r"(\d*)([A-Z]\S*\(g\))", s))
    return lambda o: abs(num(o.replace("+", "")) - (tot(r) - tot(l))) < 0.3


@check
def unknown_bond(q):
    dh = float(re.search(r"ΔH is ([+−][\d,]+) kJ", q.p)[1].replace("−", "-").replace(",", ""))
    xx, yy = q.f("X–X is # kJ/mol and that of Y–Y is # kJ/mol")
    y2, n, y = re.search(r"\+ (\d?)Y₂\(g\) → 2XY([₂₃]?)()", q.p).groups()
    b, bonds = int(y2 or 1), 2 * int((n or "₁").translate(DOWN))
    return lambda o: abs(xx + b * yy - bonds * num(o) - dh) < bonds * 0.6


@check
def k_from_total(q):
    p0, tot = q.f("Pure A at # atm...is then # atm")
    kind = re.search(r"A\(g\) ⇌ (.*?)\. The", q.p)[1]
    b, c = {"2B(g)": (2, 0), "B(g) + C(g)": (1, 1), "B(g) + 2C(g)": (1, 2)}[kind]
    x = min((k / 1000 for k in range(int(p0 * 1000))), key=lambda x: abs(p0 - x + (b + c) * x - tot))
    return (b * x) ** b * ((c * x) ** c if c else 1) / (p0 - x)


@check
def after_disturbance(q):
    eq = re.search(r"reaction (.*?) has \[A\]", q.p)[1]
    c = {k: float(v) for k, v in re.findall(r"\[(\w)\] = ([\d.]+) M", q.p)}
    l, r = eq.split(" ⇌ ")
    side = lambda s: {x: int(n or 1) for n, x in re.findall(r"(\d?)(\w)\(g\)", s)}
    Qr = lambda c: math.prod(c[x] ** n for x, n in side(r).items()) / math.prod(c[x] ** n for x, n in side(l).items())
    K = Qr(c)
    if q.has("halved", "doubled at"):
        k = 2 if q.has("suddenly halved") else 0.5
        new = {x: v * k for x, v in c.items()}
    else:
        who = re.search(r"Enough (\w) is", q.p)[1]
        new = {x: v * (2 if x == who else 1) for x, v in c.items()}
    Qn = Qr(new)
    want = "products" if Qn < K else "reactants"
    return lambda o: "becomes" in o and abs(num(o) - Qn) < 0.006 * Qn + 5e-4 and want in o


@check
def amount_needed(q):
    K, a0, pct = q.f("K = # at...holds # mol of A...that #% of")
    def conv(b0):
        lo, hi = 0.0, min(a0, b0)
        for _ in range(60):
            x = (lo + hi) / 2
            lo, hi = (x, hi) if x < K * (a0 - x) * (b0 - x) else (lo, x)
        return 100 * lo / a0
    return min((k / 1000 for k in range(1, 20000)), key=lambda b: abs(conv(b) - pct))


@check
def first_to_fall(q):
    c = q.f("holds # M M²⁺")
    k1, k2 = q.f("MCO₃ #, NCO₃ #")
    return k1 / (k2 / c)


@check
def dissolve_in_acid(q):
    ksp, ka = q.f("Ksp = #. Its...Ka = #. What")
    # choose [H+] = [HA] = 1 M, so that [A-] = Ka
    return ksp / ka if q.has("MA(s)") else ksp / ka / ka


@check
def yield_table(q):
    (a, b), (c, d) = [[num(x) for x in r[1:]] for r in q.rows]
    hot = c > a and d > b
    squeeze = b > a and d > c
    return lambda o: (("is endothermic" in o) == hot) and (("makes fewer" in o) == squeeze)


def _ph_of_weak(ka, c):
    return -math.log10((-ka + math.sqrt(ka * ka + 4 * ka * c)) / 2)


@check
def same_ph_acids(q):
    if q.has("What concentration"):
        ka, c = q.f("Ka = #) has the same pH as # M")
        return lambda o: abs(_ph_of_weak(ka, num(o)) + math.log10(c)) < 0.02
    ph, ka = q.f("pH of #. For HA, Ka = #.")
    h = 10 ** -ph
    c = next(h * (1 + k / 200) for k in range(10 ** 7) if _ph_of_weak(ka, h * (1 + k / 200)) <= ph)
    return c / h


@check
def diluted_weak_acid(q):
    c, ka, k = q.f("A # M solution of a weak acid with Ka = # is diluted with water to # times")
    up = _ph_of_weak(ka, c / k) - _ph_of_weak(ka, c)
    ion = (10 ** -_ph_of_weak(ka, c / k) / (c / k)) / (10 ** -_ph_of_weak(ka, c) / c)
    def fits(o):
        rise, frac = o.split(", and about ")
        said = 1 if "the same fraction" in frac else num(frac)
        return abs(num(rise) - up) < 0.1 and abs(math.log(said / ion)) < 0.12
    return fits


@check
def salt_ph_table(q):
    ph = {r[0][2:]: num(r[1]) for r in q.rows}
    def favored(o):
        a, b = re.match(r"H(\w) \+ (\w)⁻", o).groups()
        return ph[a] < ph[b]                                 # the stronger acid has the less basic salt
    return favored


@check
def base_to_target(q):
    cb, va, ca, ph = q.f("volume of # M Ba(OH)₂ must be added to # mL of # M HCl to give a solution with a pH of # at")
    def out(v):
        net = ca * va - 2 * cb * v
        return -math.log10(net / (va + v)) if net > 0 else 14 + math.log10(-net / (va + v))
    return lambda o: abs(ca * va - 2 * cb * num(o)) > 1e-9 and abs(out(num(o)) - ph) < 0.02


@check
def which_indicator(q):
    c = q.f("A # M solution")
    if q.has("HBr"):
        ph = 7.0
    else:
        k = q.f("Ka = #," if q.has("weak acid") else "Kb = #,")
        x = 10 ** -_ph_of_weak(1e-14 / k, c / 2)
        ph = 14 + math.log10(x) if q.has("weak acid") else -math.log10(x)
    hits = [r[0] for r in q.rows if num(r[1]) <= ph <= num(r[1].split(" to ")[1])]
    assert len(hits) == 1
    return hits[0]


@check
def make_a_buffer(q):
    cb, va, ca, pk, ph = q.f("volume of # M NaOH must be added to # mL of a # M...pKa = # to make a buffer with a pH of #?")
    def buffer(o):
        a = cb * num(o)
        left = ca * va - a
        return left > 0 and abs(pk + math.log10(a / left) - ph) < 0.06
    return buffer


def _titrate(o):
    """Concentration of acid that the student reports, true value 1."""
    return lookup({"rinsed with water, but not": 1.05, "bubble of air": 1.03, "bright pink": 1.03, "grown weaker": 1.05, "pipet was rinsed with water": 0.97, "splashed out": 0.95, "stronger than": 0.95,
                   "flask was still wet": 1, "rinsed the walls": 1, "drops of indicator": 1}, o)


@check
def titration_error(q):
    want = 1 if q.has("too high") else -1 if q.has("too low") else 0
    return lambda o: (_titrate(o) > 1) - (_titrate(o) < 1) == want


@check
def k_and_temperature(q):
    (T1, k1), (T2, k2) = [[num(x) for x in r] for r in q.rows]
    g1, g2 = -T1 * math.log(k1), -T2 * math.log(k2)
    s = -(g2 - g1) / (T2 - T1)
    h = g1 + T1 * s
    return f"ΔH° is {'positive' if h > 0 else 'negative'}, and ΔS° is {'positive' if s > 0 else 'negative'}"


@check
def coupled_reactions(q):
    if q.has("Reaction 1"):
        a = float(re.search(r"ΔG° = \+(\d+)", q.p)[1])
        b = float(re.search(r"Reaction 2 has ΔG° = −([\d.]+)", q.p)[1])
        return next(n for n in range(1, 50) if a - n * b < 0)
    a, b = (float(x.replace("−", "-")) for x in re.findall(r"([+−][\d.]+) kJ/mol for", q.p))
    k = 10 ** (-a / 5.7) * 10 ** (-b / 5.7)
    return lambda o: abs(math.log10(num(o) / k)) < 0.05


@check
def boiling_free_energy(q):
    tb, hv, T = q.f("boils at # K...vaporization is # kJ/mol...vaporization at # K")
    # ln K for the vapor pressure, by the van 't Hoff relation from K = 1 at the boiling point
    lnK = -hv * 1000 / 8.314 * (1 / T - 1 / tb)
    return lambda o: abs(num(o.replace("+", "")) + 8.314 * T * lnK / 1000) < 0.06


@check
def cell_disturbed(q):
    a, c = re.search(r"galvanic cell has an electrode of (\w+) in.*?and an electrode of (\w+) in", q.p).groups()
    names = {"copper": "Cu", "lead": "Pb", "nickel": "Ni", "cobalt": "Co", "cadmium": "Cd", "iron": "Fe", "zinc": "Zn", "manganese": "Mn"}
    def change(o):
        conc = {a: 1.0, c: 1.0}
        if o.startswith("Adding water"):
            conc[re.search(r"to the (\w+) half", o)[1]] = 0.5
        elif o.startswith("Adding a substance"):
            conc[re.search(r"to the (\w+) half", o)[1]] = 1e-6
        elif o.startswith("Dissolving"):
            conc[names[re.search(r"soluble (\w+) salt", o)[1]]] = 2.0
        elif o.startswith("Doubling"):
            conc = {a: 2.0, c: 2.0}
        else:
            assert o.startswith("Replacing"), o
        return -0.0128 * math.log(conc[a] / conc[c])
    return lambda o: change(o) > 1e-6 if q.has("would raise") else change(o) < -1e-6


@check
def unknown_electrode(q):
    a, v = re.search(r"X²⁺ and (\w+) in .*? reads ([\d.]+) V", q.p).groups()
    b = re.search(r"made from X and (\w+) give", q.p)[1]
    e = {k: float(x.replace("−", "-")) for k, x in re.findall(r"→ (\w+), ([+−][\d.]+) V", q.p)}
    x = e[a] - float(v) if q.has("loses mass") else e[a] + float(v)
    return lambda o: abs(num(o) - abs(e[b] - x)) < 0.006


@check
def electrode_masses(q):
    m = q.f("s # g.")
    who, other = re.match(r"The (\w+) electrode.*?of the (\w+) electrode", q.p).groups()
    n = {x: int(s.translate(DOWN) or 1) for x, s in re.findall(r"(\b[A-Z][a-z])([²³]?)⁺", q.p)}
    M = {x: float(v) for x, v in re.findall(r"(\w+) ([\d.]+)(?:,| g/mol)", q.p.split("Molar masses: ")[1])}
    return m / M[who] * n[who] / n[other] * M[other]


@check
def cells_in_series(q):
    ag, m, M = q.f("# g of silver and # g of M...M # g/mol")
    ions = {52.0: "23", 63.5: "12", 118.7: "24", 197.0: "13", 204.4: "13"}      # common ions of the metal with this molar mass
    assert (q.key.translate(DOWN).strip("M+") or "1") in ions[M], (M, q.key)
    e = ag / 107.9
    return lambda o: abs(e / int(o.translate(DOWN).strip("M+") or 1) * M - m) < 0.02 * m


# =================================================================== biology

@check
def chains_and_water(q):
    if q.has("used up"):
        sizes = [int(x) for x in re.findall(r"\d+", q.p.split(" with ")[1].split(" amino")[0])]
        return lambda o: num(o) == sum(len(range(1, n)) for n in sizes)
    k, mass, a = q.f("of # identical...of # g/mol...of # g/mol")
    return lambda o: abs(k * (num(o) * a - (num(o) - 1) * 18) - mass) < 1


@check
def labeled_fractions(q):
    i = int(q.f("Fraction #?")) - 1
    p, s, oil = (x in ("yes", "dissolves") for x in q.rows[i][1:])
    has_p, has_s, lipid = {"Nucleic acids", "Phospholipids"}, {"Proteins"}, {"Phospholipids", "Triglycerides"}
    return lambda o: ((o in has_p), (o in has_s), (o in lipid)) == (p, s, oil)


@check
def follow_the_label(q):
    label = q.p.split("followed in ")[1]
    if "glycolysis" in label or "lacks the signal" in label:
        place = "cytosol"
    else:
        place, goal = "rough ER", "lysosomes" if "inside lysosomes" in label else "Outside"
        if "leaving the rough ER" not in q.p:
            place = "Golgi"
            if "leaving the Golgi" not in q.p:
                place = "lysosomes" if goal == "lysosomes" else "vesicles"
    return lambda o: place in o


@check
def split_into_small(q):
    s, n = q.f("cell # µm on a side...shared by # cube")
    side = (s ** 3 / n) ** (1 / 3)
    return n * 6 * side ** 2 / (6 * s ** 2)


@check
def hardest_hit(q):
    col = 1 + next(i for i, w in enumerate(["ribosomes from attaching", "steroids", "electron transport", "acidic"]) if w in q.p)
    v = [num(c) for c in q.rows[col - 1][1:]]
    return f"Cell type {v.index(max(v)) + 1}"


@check
def pressure_at_rest(q):
    s, p, out = q.f("solute potential of # MPa and a pressure potential of # MPa...solute potential of # MPa")
    for _ in range(20000):                                  # water moves until the potentials match or the wall goes slack
        flow = 0.001 * (out - (s + p))
        p = max(p + flow, 0.0)
    return lambda o: abs(num(o) - p) < 0.03


@check
def three_cells(q):
    w = {r[0]: num(r[1]) + num(r[2]) for r in q.rows}
    return " to ".join(sorted(w, key=w.get, reverse=True))


@check
def swell_or_shrink(q):
    c = q.f("in # M sucrose")
    ions = {"sucrose": 1, "mannitol": 1, "NaCl": 2, "KCl": 2, "CaCl₂": 3, "MgCl₂": 3}
    def fits(o):
        v = num(o) * ions[o.split(" M ")[1]]
        return v < c - 0.02 if q.has("they swell") else v > c + 0.02
    return fits


def _symport(o):
    """H+ gradient × share of carriers with sucrose; ATP pays for the gradient."""
    return lookup({"Lowering the pH": 1.5, "Adding more sucrose": 1.4, "stops cells from making ATP": 0.1, "slip freely": 0.1, "Raising the pH": 0.6, "takes sucrose's place": 0.5, "cannot bind": 1.0}, o)


C["sucrose_carrier"] = by_mistake(_symport, ["speed up"], ["would slow"])


@check
def across_the_lung(q):
    a = {"half": 1 / 2, "one third": 1 / 3, "one fourth": 1 / 4}[re.search(r"patient with (.*?) the area", q.p)[1]]
    t = {"twice": 2, "three times": 3, "1.5 times": 1.5}[re.search(r"lining ([\w. ]+) as thick", q.p)[1]]
    want = t / a if q.has("What must happen") else a / t
    return lambda o: abs((ZERO[o] if o in ZERO else num(o)) - want) < 1e-6


@check
def growth_on_supplements(q):
    """Every order of P, Q, R and S and every set of blocked steps, against the table."""
    cols = [h[-1] for h in q.head[1:]]
    grid = [[c == "+" for c in r[1:]] for r in q.rows]
    fits = []
    for order in itertools.permutations(cols):
        blocks = []
        for row in grid:
            b = [k for k in range(4) if all(row[cols.index(c)] == (order.index(c) >= k) for c in cols)]
            blocks.append(b[0] if len(b) == 1 else None)
        if None not in blocks:
            fits.append((order, blocks))
    assert len(fits) == 1, fits
    order, blocks = fits[0]
    if q.has("In what order"):
        return " → ".join(order)
    return order[blocks[int(q.f("Strain #?")) - 1] - 1]


@check
def right_control(q):
    """The third tube must be Tube 2 without the substance under test, and nothing else changed."""
    tube2 = re.search(r"Tube 2 holds (.*?)\. The", q.p)[1]
    parts = lambda s: {x.strip().lower() for x in re.split(r", (?=\S)| and (?=\d)| and (?=gelatin|a fat|starch|lactose|hydrogen|the)", s) if x.strip()}
    want = parts(re.sub(r" with .* in it$", "", tube2))
    return lambda o: parts(o) == want


@check
def saturated(q):
    s, r = q.col(0), q.col(1)
    assert r[-1] == r[-2]
    k = 0.5 if q.has("with half") else 2 if q.has("twice") else 3
    assert q.f("and # mM") >= s[-2]
    return k * r[-1]


@check
def name_the_drug(q):
    o2, atp, grad = q.col(1)
    kind = "electrons to oxygen" if o2 < 50 and grad < 50 else "blocks the channel" if o2 < 50 else "leak back" if atp < 50 else "speeds up"
    return lambda o: kind in o


@check
def two_drugs(q):
    chain_works = "blocks the channel" in q.p
    return lambda o: ("oxygen rises" in o) == chain_works and "still makes no ATP" in o


@check
def sealed_plant(q):
    net, r = q.f("falls by # mg...rises by # mg")
    h = q.f("in # hours of light" if q.has("take up in") else "with # hours of light")
    co2 = made = 0.0
    for m in range(24 * 60):
        light = m < h * 60
        gross = (net + r) / 60 if light else 0
        co2 += r / 60 - gross
        made += gross
    if q.has("take up in"):
        return made
    return lambda o: abs((num(o) or 0) * (-1 if "Falls" in o else 1) - co2) < 0.5


@check
def bypass(q):
    links = {"PSII out": False, "PSI in": False}
    if q.has("hands electrons directly to photosystem I"):
        links["PSI in"] = True
    else:
        links["PSII out"] = True
    return lambda o: (("NADPH is made again" in o) == links["PSI in"]) and (("released again" in o) == links["PSII out"])


@check
def two_ways_with_sugar(q):
    o2, co2 = q.f("uses # mmol of oxygen and gives off # mmol")
    a, b = next((a, b) for a in range(0, 60) for b in range(0, 60) if 6 * a == o2 and 6 * a + 2 * b == co2)
    return lambda o: num(o) == (b if q.has("did the yeast ferment") else q.f("about # ATP") * a + 2 * b)


@check
def pathway_mutants(q):
    text = q.p.split("A protein or gene")[0]
    effect = {}
    first = re.match(r"A signal (turns on|shuts off) protein (\w)", text)
    effect["signal", first[2]] = first[1] == "turns on"
    order = [first[2]]
    for a, v, b in re.findall(r"(\w) (turns on|shuts off) (\w|a gene)\.", text):
        effect[a, b] = v == "turns on"
        if b != "a gene":
            order.append(b)
    def gene(signal, mut):
        on, prev = signal, "signal"
        for p in order + ["a gene"]:
            on = on if effect[prev, p] else not on
            if p in mut:
                on = mut[p]
            prev = p
        return on
    want = q.has("gene on whether")
    def fits(o):
        mut = {p: s == "always on" for p, s in re.findall(r"(\w) is (missing|always on)", o)}
        return gene(True, mut) == gene(False, mut) == want
    return fits


@check
def amplification(q):
    g, c, per, k = q.f("activates # G proteins...makes # molecules...takes # molecules...acts on # target")
    if q.has("How many receptors"):
        left = 1 - q.f("destroys #%") / 100
        return next(r / 100 for r in range(100, 20000) if r / 100 * g * c * left / per * k >= g * c / per * k - 1e-6)
    return sum(k for _ in range(int(g * c / per)))


@check
def stuck_g_protein(q):
    return lambda o: lookup({"blocks the enzyme that makes": 0.2, "speeds up the enzyme that breaks down": 0.5, "from binding to the receptor": 1, "removes the receptor": 1, "More of the signal": 1, "blocks the kinase": 1, "blocks the enzyme that breaks down": 2}, o) < 1


@check
def two_hormones(q):
    def state(defect):
        h1 = h2 = 1.0
        for _ in range(4000):
            drive = 0.0 if defect == "g1" else 4 / (1 + (0 if defect == "deaf" else h2) ** 2) if defect != "deaf" else 4
            make = 0.0 if defect == "g2" else 4 if defect == "auto" else h1
            h1 += 0.02 * (drive - h1)
            h2 += 0.02 * (make - h2)
        return h1, h2
    normal = state(None)
    word = lambda v, n: "high" if v > n * 1.3 else "low"
    seen = tuple("high" if num(r[1]) > num(r[2].split(" to ")[1]) else "low" for r in q.rows)
    names = {"Gland 2 cannot": "g2", "Gland 1 cannot": "g1", "without waiting": "auto", "does not respond": "deaf"}
    return lambda o: tuple(word(v, n) for v, n in zip(state(lookup(names, o)), normal)) == seen


@check
def dna_through_division(q):
    n2, c = q.f("has # chromosomes and # picograms")
    dna, chrom = 2 * c, n2                                    # after S phase
    s = q.p
    if "anaphase of mitosis" in s:
        chrom = 2 * n2
    elif "metaphase II" in s:
        dna, chrom = c, n2 / 2
    elif "anaphase II" in s:
        dna, chrom = c, n2
    elif "sperm cell" in s:
        dna, chrom = c / 2, n2 / 2
    return lambda o: read(o, "# chromosomes and # pg") == [chrom, dna]


@check
def two_genes_tumor(q):
    faults = {r[0]: (num(r[1]) == 0) + (num(r[2]) >= 1) for r in q.rows}
    best = (max if q.has("without control") else min)(faults.values())
    hits = [k for k, v in faults.items() if v == best]
    assert len(hits) == 1
    return f"Cell {hits[0]}"


@check
def linked_offspring(q):
    d, n = q.f("are # map units...and # young")
    first = re.search(r"parent with (.*?) and (.*?) is crossed.*?parent with (.*?) and (.*?)\. Their", q.p).groups()
    want = re.search(r"expected to have (.*?) and (.*?)\?", q.p).groups()
    gametes = {first[:2]: (100 - d) / 200, first[2:]: (100 - d) / 200, (first[0], first[3]): d / 200, (first[2], first[1]): d / 200}
    return n * gametes[want]


@check
def testcross_counts(q):
    v = sorted(q.col(1))
    return 100 * (v[0] + v[1]) / sum(v)


@check
def gene_order(q):
    known = {tuple(r[0].split(" and ")): num(r[1]) for r in q.rows}
    want = re.search(r"between (\w) and (\w)\?", q.p).groups()
    found = set()
    for x in itertools.product(range(-40, 41), repeat=3):
        pos = dict(zip("rstv", (0, *x)))
        if all(abs(pos[a] - pos[b]) == v for (a, b), v in known.items()):
            found.add(abs(pos[want[0]] - pos[want[1]]))
    assert len(found) == 1, (known, found)
    return float(found.pop())


@check
def carrier_odds(q):
    kids = [x + y for x in "Aa" for y in "Aa"]               # children of two carriers
    healthy = [k for k in kids if k != "aa"]
    def child(p, m):
        return Fraction(sum(x + y == "aa" for x in p for y in m), 4)
    mean = lambda xs: sum(xs, Fraction(0)) / len(xs)
    if q.has("known to be a carrier"):
        ans = mean([child(k, "Aa") for k in healthy])
    elif q.has("Two unaffected people"):
        ans = mean([child(j, k) for j in healthy for k in healthy])
    elif q.has("1 person in"):
        ans = mean([child(k, "Aa") for k in healthy]) / int(q.f("1 person in # is"))
    else:
        mia = ["XX", "Xx"]                                   # X from her father, X or x from her mother
        sons = mean([Fraction(k.count("x"), 2) for k in mia])
        ans = sons if q.has("first son") else sons / 2
    return lambda o: Fraction(o) == ans


@check
def reciprocal_crosses(q):
    t = re.search(r"with (\S+) \S+ and with (\S+) ", q.p).groups()[0]
    r = re.search(r"allele for (\S+) ", q.p)[1]
    def young(mode, mother, father):
        out = []
        for sex in "DS":
            if mode == "mito":
                out.append(mother)
            elif mode == "xrec":
                out.append((t if t in (mother, father) else r) if sex == "D" else mother)
            else:
                out.append(t if mode == "rec" else r)
        return out
    names = {"recessive, on the X": "xrec", "dominant, on a": "dom", "recessive, on a": "rec", "mitochondria": "mito"}
    crosses = [[r[i] for r in q.rows] for i in (1, 2)]          # mother, father, daughters, sons
    return lambda o: all(young(lookup(names, o), c[0], c[1]) == c[2:] for c in crosses)


@check
def heavy_nitrogen(q):
    n = {"two": 2, "three": 3, "four": 4}[re.search(r"divide (\w+) times", q.p)[1]]
    pop = [("H", "H")]
    for _ in range(n):
        pop = [(s, "L") for m in pop for s in m]
    if q.has("moved back"):
        pop = [(s, "H") for m in pop for s in m]
    heavy = 2 if q.has("two heavy strands") else 1
    ans = Fraction(sum(m.count("H") == heavy for m in pop), len(pop))
    return lambda o: Fraction(o) == ans


@check
def second_mutation(q):
    """Read a random gene with both mutations and count the amino acids that match."""
    n, at = q.f("protein of # amino acids...codon #,")
    n, at = int(n), int(at)
    rng = random.Random(7)
    gene = "".join(rng.choice("ACGU") for _ in range(3 * n))
    first = -1 if q.has("the loss of one base in codon") else 1
    def edit(s, codon, k):
        i = 3 * (codon - 1) + 1
        return s[:i] + s[i - k:] if k < 0 else s[:i] + "ACG"[:k] + s[i:]
    sizes = {"one base": 1, "two bases": 2, "three bases": 3}
    def normal(o):
        word, size, c = re.match(r"The (loss|insertion) of (\w+ bases?) in codon (\d+)", o).groups()
        k = sizes[size] * (-1 if word == "loss" else 1)
        c = int(c)
        s = edit(gene, c, k) if c > at else edit(gene, at, first)
        s = edit(s, at, first) if c > at else edit(s, c, k)
        head = sum(gene[3 * i:3 * i + 3] == s[3 * i:3 * i + 3] for i in range(at - 1))
        shift = (first + k) // 3 if (first + k) % 3 == 0 else None
        tail = n - c - 1 if shift is not None else 0
        # after the second change the codons line up again only if the total is a multiple of three
        if shift is not None:
            assert s[3 * (c + 1 + shift):] == gene[3 * (c + 1):], (o, shift)
        return head + tail
    score = {o: normal(o) for o in q.opts}
    return lambda o: score[o] == max(score.values())


@check
def skipped_exon(q):
    ex = [int(num(r[1])) for r in q.rows]
    k = int(q.f("exon # to be left")) - 1
    before = sum(ex[:k]) // 3
    codons = [(i, i + 1, i + 2) for i in range(0, sum(ex), 3)]
    kept = [i for i in range(sum(ex)) if not sum(ex[:k]) <= i < sum(ex[:k + 1])]
    new = [tuple(kept[i:i + 3]) for i in range(0, len(kept) - 2, 3)]
    if set(new) <= set(codons):
        return f"It is shorter by {len(codons) - len(new)} amino acids and otherwise normal"
    good = next(i for i, c in enumerate(new) if c not in codons)
    assert good == before
    return f"It is normal for {good} amino acids and wrong after that"


@check
def read_template(q):
    t = re.search(r"5'-([ACGT ]+)-3'", q.p)[1].replace(" ", "")
    code = {r[0]: r[1] for r in q.rows}
    rna = "".join({"A": "U", "T": "A", "G": "C", "C": "G"}[b] for b in t)[::-1]
    return "–".join(code[rna[i:i + 3]] for i in (0, 3, 6))


@check
def repressible_operon(q):
    def made(o, plenty):
        bound = plenty
        if "cannot bind to the operator" in o or "cannot bind to the amino acid" in o or "so that the repressor cannot bind" in o:
            bound = False
        if "active even without" in o:
            bound = True
        return not bound and "RNA polymerase cannot" not in o
    if q.has("whether the amino acid is plentiful or scarce"):
        return lambda o: made(o, True) and made(o, False)
    return lambda o: not made(o, False)


@check
def colony_counts(q):
    if q.has("lacZ"):
        b, w = q.f("there are # blue colonies and # white")
        return 100 * w / (b + w)
    broken = re.search(r"middle of the gene for resistance to (\w+),", q.p)[1]
    works = next(x for x in re.search(r"resistance to (\w+) and to (\w+)\.", q.p).groups() if x != broken)
    return lambda o: re.fullmatch(rf"Those that grow with {works} but not with {broken}", o) is not None


@check
def missing_band(q):
    total = q.f("of # kilobases")
    bands = [float(x) for x in re.findall(r"[\d.]*\d", q.p.split("bands, at ")[1].split(" kb.")[0])]
    counts = set()
    for ks in itertools.product(range(1, 9), repeat=len(bands)):
        if abs(sum(k * b for k, b in zip(ks, bands)) - total) < 1e-6:
            counts.add(sum(ks))
    assert len(counts) == 1, (total, bands, counts)
    pieces = counts.pop()
    return float(pieces if q.has("circular") else pieces - 1)


@check
def enhancer_logic(q):
    on = {r[0]: r[1] == r[2] == "yes" and r[3] == "no" for r in q.rows}
    if q.has("mutant"):
        mut = {r[0]: r[1] == r[2] == "yes" for r in q.rows}
        return lambda o: mut[o] and not on[o]
    return lambda o: on[o]


@check
def recessives_removed(q):
    v = q.f("frequency of # among")
    n = {"AA": (1 - v) ** 2, "Aa": 2 * v * (1 - v)}           # those that survive
    tot = sum(n.values())
    q1 = n["Aa"] / 2 / tot
    ans = q1 if q.has("frequency of the allele") else q1 ** 2 if q.has("two copies of it?") else n["Aa"] / tot
    return lambda o: abs(num(o) - ans) < 0.0051 if ans >= 0.095 else abs(num(o) - ans) < 0.00051


@check
def expected_genotypes(q):
    a, h, b = q.col(1)
    n = a + h + b
    pool = ["R"] * int(2 * a + h) + ["r"] * int(2 * b + h)
    p = pool.count("R") / len(pool)
    E = 2 * p * (1 - p) * n
    if q.has("How many"):
        return E
    few = h < E
    return lambda o: (("There are fewer" in o) == few) and (("mate with relatives" in o) == few)


@check
def clock(q):
    t = q.f("lived # million")
    d = {r[0]: num(r[1]) for r in q.rows}
    return t / d["W and Z"] * d["X and Y"]


@check
def lifetime_fitness(q):
    w = {r[0]: sum(num(r[2]) for _ in range(int(num(r[1])))) for r in q.rows}      # young from 100 that start
    return max(w, key=w.get)


@check
def drift_or_selection(q):
    change = [num(r[2]) - num(r[1]) for r in q.rows]
    same = len({c > 0 for c in change}) == 1
    word = "Natural selection" if same else "Genetic drift"
    big = q.f("with # flies")
    assert same == (big > 1000)
    return lambda o: o.startswith(word) and ("same way in every cage" in o or "moved in different directions" in o)


@check
def newcomers(q):
    n, p, m, pm = q.f("island, # lizards...frequency of #. A...brings # lizards...frequency is #.")
    copies = 2 * n * p + 2 * m * pm
    f = copies / (2 * (n + m))
    ans = f if q.has("What is the frequency") else 1 - f ** 2 - (1 - f) ** 2
    return lambda o: abs(num(o) - ans) < 0.0051


@check
def bottles(q):
    st = num(re.search(rf"started at ({NUM})", json.dumps(q.table_caption, ensure_ascii=False))[1])
    rows = {r[0]: (num(r[1]), num(r[2])) for r in q.rows}
    if q.has("at 15 m show"):
        c, d = rows["15 m"]
        return lambda o: (("made some" in o) == (c > d)) and (("used more" in o) == (c < st))
    where = "Surface" if q.has("at the surface?") else re.search(r"clear bottle at (\d+ m)\?", q.p)[1]
    c, d = rows[where]
    return (c - st) + (st - d)


def _recapture(o):
    N, M, C_, R_ = 1000, 100, 100, 10
    k = lookup({"easier for predators": R_ * .6, "marks fell off": R_ * .6, "stay away from the net": R_ * .6, "drawn to the baited net": R_ * 1.6, "same small cove": R_ * 1.6, "twice as large": None, "same rate": R_}, o)
    est = M * (2 * C_) / (2 * R_) if k is None else M * C_ / k
    return est / N


@check
def marked_fish(q):
    if q.has("M × C/R"):
        return lambda o: _recapture(o) > 1.01 if q.has("too high") else _recapture(o) < 0.99
    M, c, r, lost = q.f("mark # turtles...catch # turtles, and # of them...about #% of")
    return lambda o: abs(M * (1 - lost / 100) / num(o) - r / c) < 0.01 * r / c


@check
def animal_budget(q):
    i, w, r = q.f("Of every # J...eats, # J leave...and # J are")
    if q.has("What percent"):
        return lambda o: abs((i - w) * num(o) / 100 - (i - w - r)) <= 0.0051 * (i - w)
    goal = q.f("to store # J")
    return lambda o: abs(num(o) * (i - w - r) / i - goal) < 0.01 * goal


@check
def twin_growth(q):
    g, a, _, b = q.f("grew by # per year when it stood at #, and again by # per year when it stood at #.")
    K = next(k for k in range(int(b) + 1, 20000) if abs(a * (k - a) - b * (k - b)) < 1e-6)
    r = g * K / (a * (K - a))
    if q.has("carrying capacity?"):
        return float(K)
    return max(r * n * (K - n) / K for n in range(1, K))


@check
def cascade(q):
    ch = re.search(r"the one before it: (.*?)\. Each", q.p)[1].split(", ")
    x = [1.0] * len(ch)
    pressed = q.p.split("eats it. ")[1]
    x[-1] = 3.0 if "become common" in pressed else 0.2
    for i in range(len(ch) - 2, -1, -1):                       # each level is set by the one that eats it
        x[i] = 1 / x[i + 1]
    def fits(o):
        parts = o[0].lower() + o[1:]
        said = {n: w == "more" for w, n in re.findall(r"(more|fewer|less) (.*?)(?: and |$)", parts)}
        return all((x[ch.index(n)] > 1) == up for n, up in said.items())
    return fits


@check
def who_limits_whom(q):
    kind = re.search(r"keeps (\w+) (\w) out of the (\w+) zone", q.p)
    who, zone = kind[2], kind[3].capitalize()
    other = "B" if who == "A" else "A"
    row = {r[0]: r[q.head.index(zone)] for r in q.rows}
    alone, both = num(row[f"{who} alone"]), num(row[f"{who} with {other}"])
    if alone > 30 and alone > 4 * both:
        return lambda o: o.startswith("Competition") and "does well there when it is alone" in o
    return lambda o: o.startswith("The conditions") and "even when it is alone" in o


# =================================================================== physics 1

def fall(v, x, a, t, dt=1e-3):
    for _ in range(round(t / dt)):
        x += v * dt + 0.5 * a * dt * dt
        v += a * dt
    return v, x


@check
def catching_up(q):
    v, t0, T = q.f("steady # m/s...from rest # s later...truck # s after")
    a = next(k / 1000 for k in range(1, 40000) if 0.5 * k / 1000 * T * T >= v * (T + t0) - 1e-6)
    return a if q.has("acceleration?") else a * T


@check
def stop_to_stop(q):
    if q.has("greatest speed"):
        a, b, D = q.f("speeds up at # m/s²...brake at # m/s²...second line # m away")
        return next(v / 100 for v in range(1, 9000) if (v / 100) ** 2 / (2 * a) + (v / 100) ** 2 / (2 * b) >= D - 1e-6)
    a, v, b, D = q.f("speeds up at # m/s² to # m/s...brakes at # m/s²...second line, # m")
    t = x = s = 0.0
    dt = 0.002
    while x < D and t < 1000:
        want = a if s < v else 0
        if D - x <= s * s / (2 * b) + 1e-9:
            want = -b
        s = min(max(s + want * dt, 0.0), v)
        x += s * dt
        t += dt
        if s == 0 and x > D / 2:
            break
    return t


@check
def speed_squared_line(q):
    a, b, x = q.f("starts at # m²/s² and reaches # m²/s² at # m")
    slope = (b - a) / x
    if q.has("acceleration?"):
        return slope / 2
    far = q.f("moving at # m?")
    v, d = math.sqrt(a), 0.0
    while d < far:
        d += v * 1e-4
        v += slope / 2 * 1e-4
    return v


@check
def over_the_wall(q):
    vx, vy, h, x = q.f("horizontal velocity of # m/s...vertical velocity of # m/s. A wall # m high stands # m")
    _, y = fall(vy, 0, -10, x / vx)
    return y - h


def _launcher(o):
    x, h = 2.0, 1.0
    k = lookup({"slightly above the horizontal": (x * 1.05, h), "bottom of the table": (x, h * .9), "behind the end of the barrel": (x * 1.03, h), "slightly below the horizontal": (x * .95, h), "above the barrel": (x, h * 1.1), "Air resistance": (x * .95, h), "heavier ball": (x, h), "lower table": (x * math.sqrt(0.8), 0.8 * h)}, o)
    return k[0] / math.sqrt(k[1]) / (x / math.sqrt(h))


C["launcher_error"] = by_mistake(_launcher, ["speed greater than"], ["speed less than"])


@check
def ball_from_braking_cart(q):
    u = q.f("track at # m/s")
    vy, a = q.f("from the cart, at # m/s. At the same moment the cart " + ("brakes" if q.has("brakes at") else "speeds up") + " at # m/s²")
    t = 2 * vy / 10
    _, cart = fall(u, 0, -a if q.has("brakes at") else a, t)
    return abs(u * t - cart)


@check
def rope_between(q):
    m1, m2, P, mu = q.f("of # kg and # kg...force of # N...friction is #")
    def fits(o):
        T = num(o)
        return abs((P - T - mu * m1 * 10) / m1 - (T - mu * m2 * 10) / m2) < 0.02
    return fits


@check
def scale_in_elevator(q):
    m = q.f("A # kg person")
    if q.has("How far"):
        t, N = q.f("for # s the scale reads # N")
        return abs(fall(0, 0, (N - 10 * m) / m, t)[1])
    a = (q.f("scale reads # N") - 10 * m) / m
    return lambda o: num(o) == abs(a) and (("upward" in o) == (a > 0)) and "either up or down" in o


@check
def hanging_pair(q):
    m, a = q.f("A # kg mass...acceleration of # m/s²")
    return lambda o: abs((num(o) - m) * 10 / (num(o) + m) - a) < 0.02


@check
def pull_yourself_up(q):
    M, p = q.f("A # kg painter stands on a # kg")
    a = q.f("acceleration of # m/s²") if q.has("upward acceleration") else 0
    # unknown pull T and push N: T + N - 10M = Ma and T - N - 10p = pa
    T = ((M + p) * a + 10 * (M + p)) / 2
    N = M * a + 10 * M - T
    assert abs(T - N - 10 * p - p * a) < 1e-9
    return N if q.has("painter's feet") else T


ANG = {37: (0.6, 0.8), 53: (0.8, 0.6), 30: (0.5, math.sqrt(3) / 2), 45: (math.sqrt(.5), math.sqrt(.5))}


@check
def ramp_and_hanger(q):
    m, deg, mu = q.f("A # kg block rests on a ramp at #°...friction is #.")
    s, c = ANG[int(deg)]
    holds = lambda h: abs(h - m * s) <= mu * m * c + 1e-9
    ok = [h / 100 for h in range(0, 6000) if holds(h / 100)]
    return max(ok) if q.has("greatest hanging") else min(ok)


@check
def pushed_down_at_angle(q):
    m, P, deg = q.f("a # kg box...force of # N directed #°")
    s, c = ANG[int(deg)]
    N = 10 * m + (-P * s if q.has("above the") else P * s)
    return lambda o: abs(num(o) * N - P * c) < 0.0052 * N


@check
def stacked_blocks(q):
    m, M, mu = q.f("A # kg block rests on top of a # kg block...between them is #.")
    k = q.f("and the floor is #.") if q.has("lower block and the floor") else 0
    slips = lambda P: (P - k * (m + M) * 10) / (m + M) > mu * 10 + 1e-9
    return max(P / 10 for P in range(1, 3000) if not slips(P / 10))


@check
def pull_and_acceleration(q):
    P, a = q.col(0), q.col(1)
    n = len(P)
    mx, my = sum(P) / n, sum(a) / n
    b = sum((x - mx) * (y - my) for x, y in zip(P, a)) / sum((x - mx) ** 2 for x in P)      # least squares
    f0 = mx - my / b
    return f0 if q.has("What pull") else (lambda o: abs(num(o) - f0 * b / 10) < 0.0075)


@check
def banked_turn(q):
    if q.has("Which way does the friction"):
        v0, v = q.f("a car at # m/s can take...curve at # m/s")
        fast = v > v0
        return lambda o: o.startswith("Down" if fast else "Up") and (("more force" if fast else "less force") in o)
    if q.has("What should the radius"):
        deg, v = q.f("banked at #°...at # m/s")
        r = None
    else:
        r, deg = q.f("radius of # m and is banked at #°")
        v = None
    s, c = ANG[int(deg)]
    N = 10 / c                                               # for 1 kg
    return lambda o: abs(N * s - ((v or num(o)) ** 2 / (r or num(o)))) < 0.05


@check
def swinging_in_circle(q):
    m, deg = q.f("A # kg ball...string at #°")
    s, c = ANG[int(deg)]
    if q.has("tension in the string?"):
        return lambda o: abs(num(o) * c - 10 * m) < 0.006 * 10 * m
    r = q.f("radius # m")
    return lambda o: abs(num(o) ** 2 / r / 10 - s / c) < 0.07 * s / c


@check
def string_that_breaks(q):
    m, L, T = q.f("A # kg ball hangs from a light string # m long...above # N")
    return lambda o: abs(10 * m + m * (2 * 10 * num(o)) / L - T) < 0.012 * T


@check
def where_gravity_cancels(q):
    D, k = q.f("are # thousand...has # times")
    x = min((i * D / 20000 for i in range(1, 20000)), key=lambda x: abs(k / x ** 2 - 1 / (D - x) ** 2))
    return x if q.has("heavier moon?") else D - x


@check
def climbing_power(q):
    if q.has("On a level road"):
        m, P, v, n = q.f("a # kg car needs # kW...speed of # m/s...every # m")
        return P + 10 * m * v / n / 1000
    m, n, f, P = q.f("A # kg car climbs...every # m...are # N...delivers # kW")
    return lambda o: abs(num(o) * (f + 10 * m / n) - P * 1000) < 0.01 * P * 1000


@check
def rope_and_friction(q):
    m, P, deg, v, x = q.f("a # kg sled...force of # N at #°...reaches # m/s after # m")
    a = v * v / (2 * x)
    return P * ANG[int(deg)][1] - m * a


@check
def kinetic_energy_graph(q):
    pts = q.fig["lines"][0]["points"]
    (x0, k0), (x1, k1), (x2, k2) = pts
    fr = (k1 - k2) / (x2 - x1)
    if q.has("With what force"):
        return (k1 - k0) / (x1 - x0) + fr
    return fr * x2


@check
def spring_patch_ramp(q):
    k, x, m, L, mu = q.f("(k = # N/m) compressed by # m launches a # kg...patch # m long...friction is #")
    E, w = 0.5 * k * x * x, mu * m * 10 * L
    if q.has("How high"):
        return lambda o: abs(m * 10 * num(o) + w - E) < 0.01 * E
    n = 0
    while E >= w - 1e-9:
        E -= w
        n += 1
    return float(n)


@check
def loop_the_loop(q):
    if q.has("With what force"):
        h, r = q.f("from rest # m...radius # m")
        return 2 * (h - 2 * r) / r - 1
    r = q.f("radius # m")
    if q.has("just barely"):
        n = 0
    elif q.has("equal to its weight"):
        n = 1
    elif q.has("half its weight"):
        n = 0.5
    else:
        n = q.f("equal to # times")
    return lambda o: abs(2 * (num(o) - 2 * r) / r - 1 - n) < 0.06


@check
def valley_with_rough_floor(q):
    L, mu, H_ = q.f("floor # m long...floor is #. A...rest # m")
    E, x, way, run, dx = 10 * H_, 0.0, 1, 0.0, 0.001           # energy for each kilogram
    while E > 0:
        x += way * dx
        run += dx
        E -= mu * 10 * dx
        if x >= L:
            x, way = L, -1
        elif x <= 0:
            x, way = 0.0, 1
    return run if q.has("total distance") else x


@check
def falling_block_pulls(q):
    m1, m2, mu, h = q.f("A # kg block...to a # kg block...table is #. The...fallen # m")
    a = (m2 * 10 - mu * m1 * 10) / (m1 + m2)
    v = y = 0.0
    while y < h:
        v += a * 1e-4
        y += v * 1e-4
    return v


@check
def drop_on_spring(q):
    m, h, x = q.f("A # kg ball is dropped from rest # m...by # m at most")
    return lambda o: abs(0.5 * num(o) * x * x - m * 10 * (h + x)) < 0.01 * m * 10 * (h + x)


@check
def stream_of_balls(q):
    n, m, v = q.f("Each second, #...balls...# kg each, hit a wall at # m/s")
    w = q.f("back at # m/s") if q.has("bounce") else 0
    return n * m * (v + w)


@check
def walk_on_raft(q):
    m, M, L = q.f("A # kg swimmer...a # kg raft...rest, # m")
    def fits(o):
        d = num(o)
        raft = d if q.has("How far does the raft") else L - d
        return abs(m * (L - raft) - M * raft) < 0.012 * M * raft + 0.3
    return fits


@check
def triangle_pulse(q):
    m, v1, v2, ms = q.f("A # kg ball arrives at # m/s...came at # m/s...it for # ms")
    def after(F):
        v, n = -v1, 2000
        for i in range(n):
            t = (i + 0.5) / n
            v += F * (2 * t if t < 0.5 else 2 - 2 * t) * ms / 1000 / n / m
        return v
    return lambda o: abs(after(num(o)) - v2) < 0.05 * v2


@check
def swinging_block(q):
    m, M = q.f("A # kg pellet is shot into a # kg")
    if q.has("What percent"):
        v = 100.0
        V = m * v / (m + M)
        return lambda o: abs(num(o) - 100 * (1 - (m + M) * V * V / (m * v * v))) < 0.06
    h = q.f("it is # m higher")
    return lambda o: abs((m * num(o) / (m + M)) ** 2 / 20 - h) < 0.02 * h


@check
def slide_after_crash(q):
    m1, m2, x, mu = q.f("A # kg car...a # kg car...slide # m...road is #.")
    return lambda o: abs((m1 * num(o) / (m1 + m2)) ** 2 / (2 * mu * 10) - x) < 0.02 * x


@check
def corner_crash(q):
    m1, v1, m2 = q.f("A # kg car going east at # m/s and a # kg truck")
    n, e = (1, 1) if q.has("45°") else q.f("with # m of travel north for every # m east")
    return lambda o: abs(math.atan2(m2 * num(o), m1 * v1) - math.atan2(n, e)) < 0.004


@check
def bounce_back(q):
    v, a, b = q.f("moves at # m/s...back at # m/s and B forward at # m/s")
    k = (v + a) / b
    el = abs(v * v - a * a - k * b * b) < 1e-9
    def ratio(o):
        return 1.0 if "the same mass" in o else num(o)
    return lambda o: abs(ratio(o) - k) < 0.03 and (("is elastic" in o) == el)


@check
def walking_the_plank(q):
    M, L, over = q.f("plank of # kg and length # m...with # m of it")
    m = q.f("can a # kg")
    tips = lambda x: m * x > M * (L / 2 - over) + 1e-9
    return max(x / 1000 for x in range(0, int(over * 1000) + 1) if not tips(x / 1000))


@check
def where_they_stand(q):
    M, L = q.f("uniform # kg plank # m")
    m, R_ = q.f("each end. A # kg person...reads # N")
    x = min((i / 1000 for i in range(int(L * 1000))), key=lambda x: abs(R_ * L - M * 10 * L / 2 - m * 10 * x))
    return x if q.has("from the left end?") else L - x


@check
def cable_and_beam(q):
    W, deg, w = q.f("weighs # N...angle of #°...weighs # N")
    at = 1 if q.has("at the far end") else 0.5 if q.has("at the middle") else 0.75
    return lambda o: abs(num(o) * ANG[int(deg)][0] - W / 2 - w * at) < 0.6


@check
def heavy_pulley(q):
    m1, m2, M = q.f("Blocks of # kg and # kg...disk of # kg")
    if q.has("what is the size", "What is the size"):
        def fits(o):
            a = num(o)
            return abs(m2 * (10 - a) - m1 * (10 + a) - M / 2 * a) < 0.06
        return fits
    a = q.f("accelerate at # m/s²")
    return m2 * (10 - a) - m1 * (10 + a)


@check
def falling_rod(q):
    M, L, m = q.f("rod, # kg and # m long...A # kg ball")
    n = 4000                                                 # the rod as many small pieces
    parts = [((i + 0.5) * L / n, M / n) for i in range(n)] + [(L, m)]
    return sum(10 * x * w for x, w in parts) / sum(x * x * w for x, w in parts)


def _spool(o):
    h, t = 1.0, 1.0
    k = lookup({"slipped a little": (h, t * .95), "had some friction": (h, t * 1.05), "started a moment before": (h, t * 1.05), "stopped a moment before": (h, t * .95), "downward push": (h, t * .95), "read as greater": (h * 1.05, t), "higher table": (h, t), "much longer than": (h, t)}, o)
    val = lambda h, t: 10 / (2 * h / t ** 2) - 1
    return val(*k) / val(h, t)


@check
def spool_experiment(q):
    if q.has("Which of these"):
        return lambda o: _spool(o) > 1.001 if q.has("too large") else _spool(o) < 0.999
    r, m, h, t = q.f("radius # m, and hang a # kg...falls # m in # s")
    def fall_time(I):
        a = m * 10 / (m + I / r ** 2)
        return math.sqrt(2 * h / a)
    return lambda o: abs(fall_time(num(o)) - t) < 0.012 * t


@check
def roll_uphill(q):
    beta = {"hoop": 1, "solid disk": .5, "solid ball": .4, "hollow ball": 2 / 3}
    if q.has("How high"):
        b = lookup(beta, q.p.split(" (I")[0].lower())
        v = q.f("ground at # m/s")
        return lambda o: abs(10 * num(o) - 0.5 * v * v - 0.5 * b * v * v) < 0.06 * v
    H_, v = q.f("drops # m...at # m/s")
    return lambda o: abs(math.sqrt(20 * H_ / (1 + lookup(beta, o.lower()))) - v) < 0.012


@check
def masses_on_a_rod(q):
    L, m1, m2 = q.f("rod # m long...A # kg ball...and a # kg ball")
    def lost(o):
        v = num(o)
        return 0.5 * m2 * v * v + 0.5 * m1 * (v / 2) ** 2
    E = 10 * (m1 * L / 2 + m2 * L)
    return lambda o: abs(lost(o) - E) < 0.03 * E


@check
def bucket_and_drum(q):
    m, M = q.f("A # kg bucket...drum of # kg")
    if q.has("What percent", "what percent"):
        v = 3.0
        b, d = 0.5 * m * v * v, 0.5 * (0.5 * M) * v * v
        return 100 * d / (b + d)
    h = q.f("has fallen # m")
    a = m * 10 / (m + M / 2)
    return math.sqrt(2 * a * h)


@check
def dropped_ring(q):
    if q.has("fraction"):
        a, w, b = q.f("inertia # kg·m² spins freely at # rad/s...inertia # kg·m²")
        w2 = a * w / (a + b)
        lost = 1 - (a + b) * w2 ** 2 / (a * w ** 2)
        return lambda o: abs(num(o) - lost) < 1e-6
    w, a, w2 = q.f("at # rad/s has rotational inertia # kg·m²...together at # rad/s")
    return lambda o: abs((a + num(o)) * w2 - a * w) < 0.01 * a * w


@check
def raise_an_orbit(q):
    # GMm = 2 and r = 1 make K0 = 1
    E = lambda r: 1 / r - 2 / r
    if q.has("escape"):
        ans = 0 - E(1)
    elif q.has("How much energy must be added"):
        ans = E(q.f("radius #r?")) - E(1)
    else:
        ans = E(q.f("radius #r."))
    return lambda o: abs((ZERO[o] if o in ZERO else num(o)) - ans) < 1e-3


@check
def ends_of_an_orbit(q):
    r1, v1, r2 = q.f("it is # million...moves at # km/s...farthest" + (" it is" if q.has("farthest it is") else " point,") + " # million")
    v2 = v1 * r1 / r2
    if q.has("By how much"):
        m = q.f("A # kg probe")
        return 0.5 * m * v1 ** 2 - 0.5 * m * v2 ** 2
    return lambda o: abs(num(o) - v2) < 0.05 and "no torque" in o


@check
def mass_of_the_tray(q):
    m1, T1, m2, T2 = q.f("a # kg load...period of # s, and with a # kg load, # s")
    return lambda o: abs((num(o) + m2) / (num(o) + m1) - (T2 / T1) ** 2) < 0.006 * (T2 / T1) ** 2


def _pendulum(o):
    L, T = 1.0, 2.0
    k = lookup({"top of the ball": (L * .97, T), "bottom of the ball": (L * 1.03, T), "counted 9": (L, T * 10 / 9), "counted 11": (L, T * 10 / 11), "from 50°": (L, T * 1.05), "ran slow": (L, T * .97), "heavier ball": (L, T), "from 4°": (L, T)}, o)
    return k[0] / k[1] ** 2 / (L / T ** 2)


C["pendulum_error"] = by_mistake(_pendulum, ["too large"], ["too small"])


@check
def two_clocks(q):
    m = re.search(r"field is (?:(\d+)/(\d+)|(\d+) times)", q.p)
    g = int(m[1]) / int(m[2]) if m[1] else int(m[3])
    t = q.f("counted off # minutes there")
    return t * (2 * math.pi * math.sqrt(1 / 10)) / (2 * math.pi * math.sqrt(1 / (10 * g)))


@check
def clay_on_oscillator(q):
    M, add = q.f("A # kg block...position, # kg of clay") if q.has("As it passes") else q.f("A # kg block...motion, # kg of clay")
    k, A = 50.0, 1.0
    if q.has("As it passes"):
        v = A * math.sqrt(k / M) * M / (M + add)
        A2 = v * math.sqrt((M + add) / k)
    else:
        A2 = A
    if q.has("What is the new amplitude"):
        return q.f("amplitude of # cm") * A2
    T = math.sqrt((M + add) / M)
    vm = A2 * math.sqrt(k / (M + add)) / (A * math.sqrt(k / M))
    def fits(o):
        if ("decreases" in o) != (A2 < 0.99):
            return False
        if "period" in o:
            return abs(num(o) - T) < 0.01
        return abs((1.0 if "what it was" in o and "of what" not in o else num(o)) - vm) < 0.01
    return fits


@check
def riding_without_slipping(q):
    m, M, k, mu = q.f("A # kg block sits on top of a # kg block...(k = # N/m)...blocks is #.")
    return lambda o: abs(k * num(o) / (m + M) * m - mu * m * 10) < 0.012 * mu * m * 10


@check
def energy_split(q):
    if q.has("How far"):
        A, n = q.f("amplitude of # cm...energy is # times")
        return lambda o: abs((A ** 2 - num(o) ** 2) / num(o) ** 2 - n) < 0.05 * n
    A, v, x = q.f("amplitude of # cm...speed is # m/s...it is # cm")
    t = math.asin(x / A)
    return v * math.cos(t)


@check
def loaded_raft(q):
    rho, A, h = q.f("density of # kg/m³ has an area of # m² and is # ")
    if q.has("cm thick"):
        h /= 100
        n = {"Two": 2, "Three": 3, "Four": 4}[re.search(r"(\w+) people of", q.p)[1]]
        m = q.f("people of # kg")
        return (rho * A * h + n * m) / 1000 / A * 100
    m = q.f("people of # kg")
    n = 0
    while rho * A * h + (n + 1) * m <= 1000 * A * h + 1e-9:
        n += 1
    return float(n)


@check
def lowered_into_beaker(q):
    S, W, V = q.f("weighs # N...weighs # N and has a volume of # cm³")
    B = V / 1e6 * 1000 * 10
    if q.has("What does the scale read"):
        return S + W - (W - B)
    return W - B


@check
def third_weighing(q):
    if q.has("unknown liquid"):
        W, a, b = q.f("reads # N in air, # N when...and # N")
        vol = (W - a) / 10 / 1000
        return (W - b) / 10 / vol
    W, b, rho = q.f("reads # N in air and # N...density of # kg/m³")
    vol = (W - b) / 10 / rho
    return W / 10 / vol


@check
def two_liquids_in_tube(q):
    if q.has("density of the oil?"):
        h, d = q.f("layer # cm tall...then # cm higher")
        return lambda o: abs(num(o) * h - 1000 * (h - d)) < 6 * h
    rho, h = q.f("density of # kg/m³ is poured...layer # cm")
    return h - rho * h / 1000


@check
def up_to_the_next_floor(q):
    v, P, h = q.f("at # m/s in the basement...is # kPa. The pipe rises # m")
    k = 2 if q.has("is half as large") else 3 if q.has("one third as large") else 4
    before = P * 1000 + 500 * v * v
    return lambda o: abs(num(o) * 1000 + 500 * (k * v) ** 2 + 10000 * h - before) < 60


@check
def hole_in_the_tank(q):
    H_, y = q.f("height of # m. Water...hole # m above")
    reach = lambda y: math.sqrt(20 * (H_ - y)) * math.sqrt(y / 5) if 0 <= y <= H_ else 0
    if q.has("other height"):
        return lambda o: abs(reach(num(o) or 0) - reach(y)) < 0.01
    return reach(y)


@check
def fountain(q):
    if q.has("diameter and rises"):
        d, h, D = q.f("nozzle # cm in diameter and rises # m...nozzle is # cm")
        return lambda o: abs((num(o) * D ** 2 / d ** 2) ** 2 / 20 - h) < 0.12 * h
    k = 2 if q.has("half the diameter") else 3
    return float((k * k) ** 2)


# =================================================================== environmental science

@check
def what_limits_algae(q):
    none, n, p, both = q.col(1)
    up = [v > 3 * none for v in (n, p, both)]
    want = {(True, False, True): "Nitrogen is in short supply, and", (False, True, True): "Phosphorus is in short supply, and", (False, False, True): "Both are in"}[tuple(up)]
    return lambda o: o.startswith(want)


@check
def shared_waters(q):
    lim = [[tuple(num(x) for x in c.split(" to ")) for c in r[1:]] for r in q.rows]
    def ok(o):
        s, t = read(o, "Salinity # parts per thousand, #°C")
        return all(a <= s <= b and c <= t <= d for (a, b), (c, d) in lim)
    return ok


@check
def land_and_productivity(q):
    t = {r[0]: num(r[1]) * num(r[2]) for r in q.rows}
    if q.has("adds the most"):
        return max(t, key=t.get)
    km = q.f("drain # km²")
    p = {r[0]: num(r[2]) for r in q.rows}
    return lambda o: abs(num(o) * p["Grassland"] - km * p["Marsh"]) < 0.045 * km * p["Marsh"]


@check
def how_long_it_stays(q):
    if q.has("one source"):
        s = q.f("holds #")
        a, b = (float(x) for x in re.search(r"Each year (\d+) .*? enter from one source and (\d+)", q.p).groups())
        return s / (a + b)
    s, f, cut = q.f("holds #...Each year #...cut by #%")
    x = s
    for _ in range(40000):                                   # small steps of a hundredth of a year
        x += (f * (1 - cut / 100) - x * f / s) / 100
    return x


@check
def nitrogen_budget(q):
    v = {r[0]: num(r[1]) for r in q.rows}
    out = sum(list(v.values())[:3]) - v["Taken away in the crop"] - v["Lost to the air as gas"]
    if q.has("How much is washed"):
        return out
    goal = q.f("only # kg/ha")
    return next(f for f in range(0, 1000) if f + v["Fixed by bacteria"] + v["From rain"] - v["Taken away in the crop"] - v["Lost to the air as gas"] >= goal) * 1.0


@check
def field_to_plate(q):
    g, need, eff = q.f("yields # GJ...needs about # GJ a year...turn #%")
    if q.has("How much land"):
        n, share = q.f("feed # people if #%")
        def fed(ha_grain, ha_meat):
            return ha_grain * g, ha_meat * g * eff / 100
        a = n * need * (1 - share / 100) / fed(1, 1)[0]
        b = n * need * share / 100 / fed(1, 1)[1]
        return a + b
    ha = q.f("grain on # ha")
    return ha * g / need - ha * g * eff / 100 / need


@check
def trees_for_a_plant(q):
    w, e = q.f("adds # t...gives off # million")
    return lambda o: abs(num(o) * 1000 * w * 0.5 / 12 * 44 - e * 1e6) < 0.03 * e * 1e6


@check
def four_islands(q):
    t = {f"Island {r[0]}": (num(r[1]), num(r[2])) for r in q.rows}
    size = lambda k: math.log(t[k][0]) - math.log(t[k][1])
    if q.has("likely to have"):
        return (max if q.has("the most species") else min)(t, key=size)
    b, a = re.search(r"(Island \d) has more species of birds than (Island \d)", q.p).groups()
    by_area = t[b][0] / t[a][0] > t[a][1] / t[b][1]
    return lambda o: (("More species die out" in o) and "smaller" in o) if by_area else (("Fewer species arrive" in o) and "farther" in o)


@check
def shrinking_habitat(q):
    a, s, b = q.f("there of # km² with # species...until # km²")
    n = s
    while a > b * 1.01:
        a, n = a / 10, n / 2
    return s - n if q.has("be lost") else n


@check
def resistant_few(q):
    N, p, kn, kr = q.f("population of #...trees, #%" if q.has("trees") else "population of #..., #%") + q.f("kills #% of those without the variant and #%")
    r, n = N * p / 100, N * (100 - p) / 100
    r, n = r - r * kr / 100, n - n * kn / 100
    return 100 * r / (r + n)


@check
def when_equal(q):
    a, ra, b, rb = q.f("A has # million people and grows by #% a year. Country B has # million and grows by #%")
    grow = lambda n, r, t: n * 2 ** (t * r / 70)
    return next(t / 10 for t in range(1, 5000) if grow(a, ra, t / 10) >= grow(b, rb, t / 10))


@check
def with_migration(q):
    N, b, d = q.f("of # million people there are # births and # deaths")
    if q.has("What migration"):
        return lambda o: abs(N * 1e6 * (b - d) / 1000 - num(o)) < 1
    m = q.f("Each year # more") * (-1 if q.has("more people leave") else 1)
    g = (N * 1e6 * (b - d) / 1000 + m) / (N * 1e6)
    return 0.7 / g


@check
def momentum_of_youth(q):
    k = max(q.rows, key=lambda r: num(r[2]))[0]
    return lambda o: o.startswith(k) and "yet to reach" in o


@check
def life_table(q):
    l = q.col(1)
    die = [1 - b / a for a, b in zip(l, l[1:])]
    if die[0] > 0.8:
        want = "a great many young"
    elif max(die) - min(die) < 0.06:
        want = "same at every age"
    else:
        assert die[0] < 0.05 and die[-1] > 0.5
        want = "cares for them"
    return lambda o: want in o


@check
def crowding_or_weather(q):
    a, b = q.col(1), q.col(2)
    k = 1 if a[-1] > 2 * a[0] else 2
    assert (b if k == 2 else a)[-1] > 2 * (b if k == 2 else a)[0]
    return lambda o: o.startswith(f"Cause {k}") and "disease" in o


@check
def over_the_mountain(q):
    if q.has("How does the air"):
        return lambda o: o.startswith("It is warmer") and "gave off heat" in o
    T, dry, base, wet, top = q.f("is at #°C. As it rises it cools by #°C...form at # km, and by #°C...top at # km")
    for i in range(int(top * 100)):
        T -= (dry if i < base * 100 else wet) / 100
    return lambda o: abs(num(o) - (T + dry * top)) < 0.06


@check
def soil_in_a_jar(q):
    a, b, h = q.f("sand is at # mm, the top of the silt at # mm, and the top of the clay at # mm")
    v = {"sand": a, "silt": b - a, "clay": h - b}
    if q.has("How much sand"):
        goal = q.f("to make it #% sand")
        return lambda o: abs(100 * (100 * v["sand"] / h + num(o)) / (100 + num(o)) - goal) < 0.2
    sandy = v["sand"] / h > 0.5
    assert sandy or v["clay"] / h > 0.5
    return "It drains quickly and holds few nutrients" if sandy else "It drains slowly and holds many nutrients"


@check
def paved_watershed(q):
    hard, soft = q.f("#% of the rain that falls on roofs and pavement runs off, and #%")
    p0, p1 = q.f("from #% to #% of")
    off = lambda p, mm, km: sum((hard if i < p else soft) / 100 * mm / 1000 * km * 1e6 / 100 for i in range(100))
    if q.has("By how much"):
        km, mm = q.f("watershed of # km²"), q.f("a # mm")
        return off(p1, mm, km) - off(p0, mm, km)
    return off(p1, 10, 1) / off(p0, 10, 1)


@check
def losing_ground(q):
    loss, form = q.f("takes # t of soil...and # t form")
    if q.has("How long", "how long"):
        cm = q.f("lose # cm")
        soil, t = cm / 100 * 1e4 * 1.3, 0
        while soil > 0:
            soil -= (loss - form) / 10
            t += 0.1
        return t
    left = loss - loss * q.f("by #%") / 100
    word = "Yes" if left > form else "No"
    return lambda o: o.startswith(word) and abs(num(o) - left) < 0.06


@check
def switch_irrigation(q):
    H_, need = q.f("on a # ha field needs # m³")
    a, b = q.f("about #% of the water is lost...about #%")
    reach = lambda pumped, loss: pumped * (100 - loss) / 100
    x, y = need * H_ / reach(1, a), need * H_ / reach(1, b)
    return lambda o: abs(num(o) - (x - y)) < 0.055 * (x - y)


@check
def survivors_of_the_spray(q):
    N, r = q.f("Of # beetles in a field, # carry")
    kn = q.f("kills #% of the other")
    kr = 0 if q.has("none of those") else q.f("and #% of those")
    n = N - r
    for _ in range(2):
        n, r = n - n * kn / 100, r - r * kr / 100
    return 100 * r / (n + r)


@check
def grain_for_meat(q):
    k = {r[0]: num(r[1]) for r in q.rows}
    P, kg, y = q.f("the # people of a city eats # kg...yields # t")
    a, b = re.search(r"kg of (\w+) a year.*same mass of (\w+) instead", q.p).groups()
    return P * kg * k[a] / (1000 * y) - P * kg * k[b] / (1000 * y)


@check
def best_catch(q):
    N, g = q.col(0), q.col(1)
    now, take = q.f("stands at # t, and the fleet takes # t")
    K = next(k for k in range(int(N[-1]) + 100, 40000, 100) if all(abs(g[0] / (N[0] * (1 - N[0] / k)) * n * (1 - n / k) - v) < 1e-6 * v + 0.5 for n, v in zip(N, g)))
    r = g[0] / (N[0] * (1 - N[0] / K))
    x = now
    for _ in range(3000):
        x = max(0.0, x + r * x * (1 - x / K) - take)
    return lambda o: (("hold steady" in o) if x > 1 else ("collapses" in o)) and (("adds more" in o) == (now > K / 2))


@check
def falling_water_table(q):
    S, P, r = q.f("holds # million...pump # million...adds # million")
    if q.has("percent must the pumping"):
        return lambda o: abs(P * (1 - num(o) / 100) - r) < 0.0051 * P
    back = q.f("About #% of the water pumped") if q.has("seeps back") else 0
    left = q.f("only #% of")
    w, t = S, 0.0
    while w > S * left / 100 + 1e-9:
        w -= (P - r - P * back / 100) / 100
        t += 0.01
    return t


@check
def footprint(q):
    if q.has("How many people"):
        n, cap, use = q.f("has # million...of # global hectares...output of #.")
        return n * cap / use
    cap, use, grow = q.f("of # global hectares...output of #. Its...by #%")
    return lambda o: abs(use * (1 - num(o) / 100) * (1 + grow / 100) - cap) < 0.0055 * use * (1 + grow / 100)


@check
def bulbs_that_pay(q):
    n, a, b = q.f("replaces # bulbs of # W with LED bulbs of # W")
    h = q.f("for # hours")
    if q.has("paid for"):
        c, p = q.f("cost $# each...costs $# for")
        saved, d = 0.0, 0
        while saved < n * c:
            saved += n * (a - b) * h / 1000 * p
            d += 1
        return lambda o: abs(num(o) - d) <= 1.01
    kg = q.f("gives off # kg")
    x = sum(n * (a - b) / 1000 * h * kg for _ in range(365))
    return lambda o: abs(num(o) - x) < 0.055 * x


@check
def roof_of_panels(q):
    if q.has("capacity factor"):
        MW, g, s = q.f("A # MW...factor of #%...factor of #%")
        return lambda o: abs(num(o) * s - MW * g) < 0.006 * MW * g
    use, sun, eff = q.f("uses # kWh...average, # kWh...turn #%")
    loss = q.f("and #% of the electricity") if q.has("is lost in wiring") else 0
    return lambda o: abs(num(o) * sun * eff / 100 * (1 - loss / 100) - use) < 0.03 * use


@check
def coal_for_a_day(q):
    MW, eff, MJ = q.f("delivers # MW...turns #%...holds # MJ")
    t = sum(MW * 3600 / eff * 100 / MJ for _ in range(24)) / 1000
    return lambda o: abs(num(o) - t) < 0.055 * t


@check
def heat_two_ways(q):
    Q_ = q.f("needs # MJ")
    if q.has("heat pump"):
        k, p, l = q.f("moves # MJ...is #% efficient...deliver #%")
        return lambda o: abs(num(o) * p / 100 * l / 100 * k - Q_) < 0.012 * Q_
    f, p, l = q.f("delivers #% of the energy in the gas...is #% efficient...deliver #%")
    return Q_ / (p / 100 * l / 100) - Q_ / (f / 100)


@check
def two_wastes(q):
    ha, a, hb, b = q.f("isotope A, with a half-life of # years and an activity of # units, and isotope B, with a half-life of # years and an activity of # units")
    A = lambda t: a * 0.5 ** (t / ha)
    B = lambda t: b * 0.5 ** (t / hb)
    if q.has("same activity?"):
        return next(t / 10 for t in range(1, 9000) if A(t / 10) >= B(t / 10) - 1e-9)
    t = q.f("left after # years")
    return 100 * (A(t) + B(t)) / (a + b)


@check
def two_filters(q):
    if q.has("in all?"):
        a, b = q.f("removes #%...removes #%")
        soot = 1000.0
        soot -= soot * a / 100
        soot -= soot * b / 100
        return lambda o: abs(num(o) - (1000 - soot) / 10) < 0.051
    out, a, lim = q.f("makes # kg...removes #%...give off # kg")
    return lambda o: abs(out * (1 - a / 100) * (1 - num(o) / 100) - lim) < 0.01


@check
def smog_chamber(q):
    base, dark, n, v = q.col(1)
    voc = v < n
    return lambda o: o.startswith("The volatile" if voc else "The nitrogen") and ("halving the VOCs" if voc else "halving the NOx") in o


@check
def acid_in_the_lake(q):
    if q.has("Two lakes"):
        a, b, _, _ = q.f("fell from # to # in # years, and that of Lake 2 stayed at #")
        k = 10 ** -b / 10 ** -a
        return lambda o: o.startswith("Lake 2") and abs(num(o.split(";")[1]) - k) < 0.02 * k
    a, b = q.f("fell from # to #")
    k = 10 ** -b / 10 ** -a
    return lambda o: abs(math.log(num(o) / k)) < 0.06


@check
def safe_to_drink(q):
    if q.has("highest concentration"):
        d, m, L = q.f("rats was # mg...keeps a # kg adult who drinks # L")
        return lambda o: abs(num(o) * L / m - d / 100) < 0.03 * d / 100
    m, L, c, l = q.f("A # kg adult drinks # L a day, and a # kg child # L")
    return (l / c) / (L / m)


@check
def river_and_outfall(q):
    Q_, a, w = q.f("carries # m³ of water a second with # mg/L of nitrate. A sewage plant adds # m³")
    if q.has("once the two have mixed?"):
        b = q.f("a second with # mg/L. What")
        return (Q_ * a + w * b) / (Q_ + w)
    lim = q.f("no more than # mg/L")
    return lambda o: abs((Q_ * a + w * num(o)) / (Q_ + w) - lim) < 0.045 * lim


@check
def years_of_landfill(q):
    if q.has("how much longer"):
        y, cut = q.f("full in # years...compost #%")
        space, t = y * 1.0, 0.0
        while space > 1e-9:
            space -= (1 - cut / 100) / 100
            t += 0.01
        return t - y
    n, kg, cut, sp, d = q.f("the # people...away # kg...and #% of it...with # million...holds # t")
    space, t = sp * 1e6 * d, 0
    while space > 0:
        space -= n * kg / 1000 * (1 - cut / 100)
        t += 1
    return t / 365


@check
def up_and_down_stream(q):
    km, ox, b = q.col(0), q.col(1), q.col(2)
    low = ox.index(min(ox))
    assert km[low] == 5 and b.index(max(b)) == low and ox[km.index(1)] > ox[low]
    if q.has("bubble air"):
        return lambda o: "still fall" in o and "still have the waste" in o
    return lambda o: o.startswith("Bacteria use oxygen") and "most bacteria at 5 km" in o


@check
def parts_per_million(q):
    c0 = q.f("holds # ppm")
    if q.has("What yearly emissions"):
        goal, t = q.f("the air to # ppm in # years")
        return lambda o: abs(c0 + num(o) / 2 / 7.8 * t - goal) < 0.05 * (goal - c0)
    E, goal = q.f("give off # billion...holds # ppm?")
    c, t = c0, 0
    while c < goal:
        c += E / 2 / 7.8 / 10
        t += 0.1
    return t


@check
def leaky_gas(q):
    coal, gas = q.f("gives off # kg of carbon dioxide and a gas plant # kg")
    if q.has("By what percent"):
        leak = q.f("and # kg of methane")
        return 100 - 100 * (gas + 30 * leak) / coal
    return lambda o: abs(gas + 30 * num(o) - coal) < 0.03 * coal


@check
def which_ice(q):
    if q.has("all of the sea ice"):
        return lambda o: "hardly change" in o and "more sunlight" in o
    land = q.f("one year, # billion")
    return land / 360


@check
def spreading_vine(q):
    v, r = q.f("outward by # km a year...reaches # km")
    area = lambda t: math.pi * (r + v * t) ** 2
    if q.has("How long"):
        k = q.f("cover # times")
        return next(t / 100 for t in range(1, 5000) if area(t / 100) >= k * area(0) - 1e-6)
    return area(q.f("put off for # years")) / area(0)


@check
def total_and_each(q):
    n = {f"Country {r[0]}": (num(r[1]), num(r[2])) for r in q.rows}
    if q.has("treaty"):
        return max(n, key=lambda k: n[k][1] / n[k][0])
    a, b = re.search(r"people of (Country \w) .*?people of (Country \w)", q.p).groups()
    return n[a][1] - n[a][0] * n[b][1] / n[b][0]


@check
def lines_that_cross(q):
    y, a, b = q.col(0), q.col(1), q.col(2)
    at = lambda v, t: v[0] + (v[-1] - v[0]) / (y[-1] - y[0]) * (t - y[0])
    if q.has("in what year"):
        t = next(t for t in range(2015, 2200) if at(a, t) <= at(b, t))
        return lambda o: num(o) == t
    t = q.f("make up in #?")
    return 100 * at(b, t) / (at(a, t) + at(b, t))


# =================================================================== the tests

def families():
    for exam in EXAMS:
        for skill, fn, counts in ap_data.load()[exam]:
            if fn.__module__ == H.__name__:
                yield exam, skill, fn, counts["hard"]


def name(body):
    return next(t[7:] for t in body["tags"] if t.startswith("family:"))


def question(body):
    q = Q(body)
    stim = body.get("stimulus") or {}
    q.table_caption = (stim.get("table") or {}).get("caption", "")
    return q


class HardScience(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        util.set_option_count(4)

    def verify(self, body):
        q = question(body)
        hits = the_option(q, C[name(body)](q))
        self.assertEqual(hits, [q.key], f"{name(body)}: {q.p}\n{q.rows}\n{q.opts}")

    def test_keys_worked_out_again(self):
        """Forty draws of every family, each solved from the printed question."""
        checked = total = 0
        for exam, skill, fn, n in families():
            rng = random.Random(f"{exam}/{skill}/{fn.__name__}")
            total += n
            if fn.__name__ in BY_HAND:
                continue
            checked += n
            for _ in range(40):
                with self.subTest(family=fn.__name__):
                    self.verify(registry.run_family(fn, rng, "hard"))
        self.assertGreater(checked / total, 0.94)

    def test_generated_questions(self):
        """The questions in content/, when they have been generated."""
        found = checked = 0
        for exam in EXAMS:
            for path in sorted((CONTENT / exam / "questions").rglob("*-data.json")):
                for body in json.loads(path.read_text(encoding="utf-8")):
                    if "multistep" not in body.get("tags", []):
                        continue
                    found += 1
                    self.assertEqual(body["difficulty"], "hard")
                    if name(body) in C:
                        checked += 1
                        with self.subTest(question=body["question_id"]):
                            self.verify(body)
        if not found:
            self.skipTest("the multi-step questions have not been generated")
        self.assertGreater(checked / found, 0.9)

    def test_every_family_draws(self):
        """Three hundred draws: no failure, four different options and notes, several right answers."""
        for exam, skill, fn, _ in families():
            rng = random.Random(f"stress {exam}/{skill}/{fn.__name__}")
            rights, ranks = set(), collections.Counter()
            with self.subTest(family=fn.__name__, skill=skill):
                for _ in range(300):
                    b = registry.run_family(fn, rng, "hard")
                    opts = [c["text"] for c in b["choices"]]
                    self.assertEqual(len(set(opts)), 4)
                    v = numeric_values(opts)
                    if v:
                        self.assertEqual(len(set(v)), 4, opts)
                        right = next(i for i, c in enumerate(b["choices"]) if c["id"] == b["correct_choice"])
                        ranks[sorted(v).index(v[right])] += 1
                    for c in b["choices"]:
                        self.assertTrue(c["rationale"].strip())
                    notes = [c["rationale"] for c in b["choices"] if c["id"] != b["correct_choice"]]
                    self.assertEqual(len(set(notes)), 3, notes)            # each wrong answer has a reason of its own
                    text = json.dumps(b, ensure_ascii=False)
                    bad = re.search(r"\bnan\b|\binf\b|(?<!\")\bNone\b|  |--|(?<![\d.,/])1 times |Recheck the arithmetic", text)
                    self.assertIsNone(bad, f"{bad and bad[0]!r} in {text}")
                    rights.add(next(c["text"] for c in b["choices"] if c["id"] == b["correct_choice"]))
                self.assertGreater(len(rights), 1)
                if sum(ranks.values()) >= 200:
                    self.assertLess(max(ranks.values()) / sum(ranks.values()), 0.8, ranks)

    def test_length_and_rank_tell_nothing(self):
        for exam in EXAMS:
            longest = shortest = total = 0.0
            ranks = collections.Counter()
            for e, skill, fn, n in families():
                if e != exam:
                    continue
                rng = random.Random(f"length {skill}/{fn.__name__}")
                for _ in range(60):
                    b = registry.run_family(fn, rng, "hard")
                    z = [len(c["text"]) for c in b["choices"]]
                    i = next(i for i, c in enumerate(b["choices"]) if c["id"] == b["correct_choice"])
                    total += n
                    longest += n * (z[i] == max(z)) / z.count(max(z))
                    shortest += n * (z[i] == min(z)) / z.count(min(z))
                    v = numeric_values([c["text"] for c in b["choices"]])
                    if v:
                        ranks[sorted(v).index(v[i])] += n
            with self.subTest(exam=exam):
                for share in (longest / total, shortest / total):
                    self.assertTrue(0.17 < share < 0.31, (longest / total, shortest / total))
                for k in range(4):
                    self.assertGreater(ranks[k] / sum(ranks.values()), 0.11, ranks)

    def test_a_value_no_slip_gives_is_checked(self):
        """A wrong value that is only the answer times a constant has no slip to name. Its note is
        worked out from the question (``check`` in ``num``) and must not pretend to a slip."""
        source = (helpers.ROOT / "tools" / "content_gen" / "hard_science.py").read_text(encoding="utf-8")
        scaled = re.findall(r"\((?:ans|val|t|v|a|p|x|h|k|K|E|T|P|F_|Fv|dT|al|need|pct|cut|mix|ratio|rise|save|land|lim|be|extra) ?(?:\*|/) ?(?:0\.\d+|1\.\d+)(?: if [^\"()]*)?, f?\"[^\"]*\"", source)
        self.assertEqual([s for s in scaled if "never faster than at equilibrium" not in s], [])

        b = H.num(random.Random(1), "How strong?", 10.0, [(20.0, None), (5.0, None), (40.0, "Named slip.")], "Because.", None, lambda v: f"{v:g} N",
                  check=lambda v: f"With {v:g} N it breaks.", tags=["physics"])
        notes = {c["text"]: c["rationale"] for c in b["choices"] if c["id"] != b["correct_choice"]}
        self.assertEqual(notes, {"20 N": "With 20 N it breaks.", "5 N": "With 5 N it breaks.", "40 N": "Named slip."})

    def test_hand_written_sets(self):
        groups = [H.FARM_CHOICES, H.LAND_CHOICES, H.ENERGY_CHOICES, H.AIR_CHOICES, H.WASTE_CHOICES, H.GLOBAL_CHOICES, H.STUDIES]
        items = [i for g in groups for i in g]
        longest = sum(len(r) > max(len(w) for w, _ in ws) for _, r, ws, _ in items)
        shortest = sum(len(r) < min(len(w) for w, _ in ws) for _, r, ws, _ in items)
        self.assertLessEqual(longest, len(items) // 3)
        self.assertLessEqual(shortest, len(items) // 3)
        self.assertGreaterEqual(min(longest, shortest), 4)
        for _, right, wrong, _ in items:
            self.assertEqual(len({right, *(w for w, _ in wrong)}), 4)
            self.assertTrue(all(n for _, n in wrong))

    def test_every_skill_is_covered(self):
        per = collections.Counter()
        for exam, skill, _, n in families():
            per[exam, skill] += n
        for exam in EXAMS:
            skills = {s for e, s in per if e == exam}
            all_skills = {s for s, *_ in ap_data.load()[exam]}
            self.assertEqual(skills, all_skills)
            self.assertGreaterEqual(min(v for (e, _), v in per.items() if e == exam), 3)


if __name__ == "__main__":
    unittest.main()
