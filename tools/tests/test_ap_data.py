"""Questions on data for the AP courses (ap_data*.py): their shape, and their keys worked out
a second time from the published table or figure, without calling the code that made them.

Run from the repo root:  python3 -m unittest tools.tests.test_ap_data
"""
from __future__ import annotations

import collections
import itertools
import json
import math
import os
import re
import statistics
import subprocess
import sys
import unittest

import yaml

from tools.tests import helpers, test_chem_families, test_topics_apbio
from tools.tests.test_hard_science import the_option
from tools.tests.test_topics_appsych import schedule
from content_gen import ap_data, exam_plans, free_response  # noqa: F401  (exam_plans loads before ap_exams)
from content_gen.ap_exams import FIVE_CHOICES

EXAMS = helpers.ROOT / "content" / "exams"
COURSES = {"apbio": 20, "apchem": 20, "appsych": 15, "apgov": 18, "aphug": 12}   # and how many a practice test takes;
# Biology and Human Geography deal four sets of three before them, Psychology five (their topics_*.py)


def num(s):
    return float(re.sub(r"[^\d.\-]", "", str(s).replace("−", "-")))


def questions(exam):
    for path in sorted((EXAMS / exam / "questions").rglob("*-data.json")):
        for q in json.loads(path.read_text(encoding="utf-8")):
            if "data-question" in q.get("tags", []):
                yield q


class Item:
    def __init__(self, q):
        self.q, self.prompt = q, q["prompt"]
        self.options = [c["text"] for c in q["choices"]]
        self.right = next(c["text"] for c in q["choices"] if c["id"] == q["correct_choice"])
        stim = q["stimulus"]
        t = stim.get("table") or {}
        self.heads, self.rows = t.get("headers", []), t.get("rows", [])
        self.cells = self.rows
        if self.heads[:1] == [""] and self.rows[0][0] == "A":
            self.rows = [["Country " + r[0], *r[1:]] for r in self.rows]
        if self.heads[:1] == ["Opinion"]:
            self.rows = [["Opinion " + r[0], *r[1:]] for r in self.rows]
        self.by = {r[0]: r[1:] for r in self.rows}
        self.fig = stim.get("figure") or {}
        self.caption = t.get("caption") or self.fig.get("caption", "")

    def col(self, i):
        return {r[0]: num(r[i]) for r in self.rows}

    def bars(self):
        b = self.fig["bars"]
        return {s["label"]: dict(zip(b["categories"], s["values"])) for s in b["series"]}

    def line(self, label=None):
        for ln in self.fig["lines"]:
            if label is None or ln.get("label") == label:
                return ln["points"]

    def find(self, pattern):
        m = re.search(pattern, self.prompt)
        return m.groups() if m else None


def top(d, best=max):
    v = best(d.values())
    names = [k for k, x in d.items() if x == v]
    return names[0] if len(names) == 1 else None


CODON = {}
for _i, _aa in enumerate("FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"):
    CODON["UCAG"[_i // 16] + "UCAG"[_i // 4 % 4] + "UCAG"[_i % 4]] = _aa
THREE = dict(A="Ala", R="Arg", N="Asn", D="Asp", C="Cys", Q="Gln", E="Glu", G="Gly", H="His", I="Ile", L="Leu", K="Lys", M="Met", F="Phe", P="Pro", S="Ser", T="Thr", W="Trp", Y="Tyr", V="Val")


def mrna(template):
    return "".join({"A": "U", "T": "A", "G": "C", "C": "G"}[b] for b in template if b in "ACGT")


# Each rule reads an Item and returns a text or a number the keyed option must match, a function
# that judges an option, or None where it does not apply.

def biology(i):
    p = i.prompt
    if m := i.find(r"What percent of the [\d,]+ cells were in (\w+)"):
        c = i.col(1)
        return 100 * c[m[0].capitalize()] / sum(c.values())
    if m := i.find(r"cells take (\d+) hours.*does (\w+) last"):
        c = i.col(1)
        return int(m[0]) * 60 * c[m[1].capitalize()] / sum(c.values())
    if m := i.find(r"side lengths.*of Cell (\d)"):
        return 6 / i.col(1)[m[0]]
    if m := i.find(r"surface area to volume of Cell (\d)"):
        a, b, c = map(num, i.by[m[0]])
        return 2 * (a * b + b * c + a * c) / (a * b * c)
    if "in proportion to its volume" in p:
        r = {}
        for k, v in i.by.items():
            a, b, c = map(num, v)
            r[k] = (a * b + b * c + a * c) / (a * b * c)
        return "Cell " + top(r)
    if m := i.find(r"DNA of (Species \d) are ([ACGT])"):
        given, v = i.heads[1][0], i.col(1)[m[0]]
        return v if {given, m[1]} in ({"A", "T"}, {"G", "C"}, {given}) else 50 - v
    if m := i.find(r"stretch of (\d+) base pairs.*of (Species \d)"):
        v, n = i.col(1)[m[1]] / 100, int(m[0])
        gc = 2 * v if i.heads[1][0] in "GC" else 1 - 2 * v
        return n * (2 + gc)
    if "single-stranded" in p:
        odd = [k for k, (a, t, g, c) in ((k, map(num, v)) for k, v in i.by.items()) if a != t or g != c]
        return odd[0] if len(odd) == 1 else None
    if "carrying capacity" in p:
        return i.line()[-1][1]
    if m := i.find(r"year (\d+) \(N = [\d,]+\) and year (\d+)"):
        pts = dict(map(tuple, i.line()))
        return (pts[int(m[1])] - pts[int(m[0])]) / (int(m[1]) - int(m[0]))
    if m := i.find(r"index for (Plot \w)"):
        v = list(i.col(i.heads.index(m[0])).values())
        return 1 - sum((x / sum(v)) ** 2 for x in v)
    if "used by" in p or "At what rate did" in p:
        temp = re.search(r"at (\d+)°C", p)[1]
        pts = dict(map(tuple, i.line(f"Sprouting, {temp}°C")))
        t = re.search(r"by (\d+) minutes", p)
        return pts[int(t[1])] if t else pts[20] / 20
    if m := i.find(r"3'-([ACGT ]+)-5'"):
        r = mrna(m[0])
        cods = [r[k:k + 3] for k in range(0, len(r), 3)]
        return "–".join(THREE[CODON[c]] for c in cods) if "amino acids" in p else " ".join(cods)
    if m := i.find(r"5'-([ACGU ]+)-3'.*changes base (\d+) of this mRNA from (\w) to (\w)"):
        r, k = m[0].replace(" ", ""), int(m[1]) - 1
        assert r[k] == m[2]
        s, j = r[:k] + m[3] + r[k + 1:], k // 3 * 3
        a, b = CODON[r[j:j + 3]], CODON[s[j:j + 3]]
        return "No amino acid is changed" if a == b else "The protein is cut short there" if b == "*" else "Only one amino acid is changed"
    if m := i.find(r"offspring of (two heterozygous|a heterozygous).*How many offspring with (.+) are expected"):
        c = i.col(1)
        ratio = (3, 1) if m[0].startswith("two") else (1, 1)
        share = dict(zip(c, (x / sum(ratio) for x in ratio)))
        return sum(c.values()) * share[next(k for k in c if k in m[1])]
    if "value of chi-square" in p or "independently" in p:
        o = list(i.col(1).values())
        ratio = (9, 3, 3, 1) if len(o) == 4 else (3, 1) if "two heterozygous" in p else (1, 1)
        x = sum((a - sum(o) * b / sum(ratio)) ** 2 / (sum(o) * b / sum(ratio)) for a, b in zip(o, ratio))
        if "value of" in p:
            return x
        return "Reject the hypothesis, because chi-square is greater than 7.81" if x > 7.81 else "Do not reject the hypothesis, because chi-square is less than 7.81"
    if m := i.find(r"in the ([\d.]+) M solution"):
        y = {round(a, 2): b for a, b in i.line()}[float(m[0])]
        want = "hypertonic" if y < 0 else "hypotonic" if y > 0 else "isotonic"
        return lambda o: want in o and (("left" in o) == (y < 0) if y else True)
    if "closest to that of which sucrose" in p or "solute potential" in p:
        pts = i.line()
        zero = next(a + (c - a) * b / (b - d) for (a, b), (c, d) in zip(pts, pts[1:]) if b >= 0 >= d and b != d)
        if "closest" in p:
            return zero
        return -zero * 0.0831 * num(re.search(r"\((\d+) K\)", p)[1])
    if m := i.find(r"treatment “(.+?)”"):
        a, b = map(num, i.by[m[0]][0].split("±"))
        return f"{a - b:.0f} to {a + b:.0f}"
    if "do NOT differ" in p:
        iv = {k: [num(x) for x in v[0].split("±")] for k, v in i.by.items()}
        pairs = [(a, b) for a in iv for b in iv if a < b and abs(iv[a][0] - iv[b][0]) <= iv[a][1] + iv[b][1]]
        return "Treatments {} and {}".format(*pairs[0]) if len(pairs) == 1 else None
    if "inhibitor reduces" in p:
        iv = {k: [num(x) for x in v[0].split("±")] for k, v in i.by.items()}
        (a, b), (c, d) = iv["Signal"], iv["Signal + inhibitor"]
        ov = "the intervals for the signal with and without the inhibitor"
        return f"The claim is supported, because {ov} are separate" if a - b > c + d else f"The claim is not supported, because {ov} overlap"
    if m := i.find(r"tested at (?:pH )?([\d.]+)(?:°C)?\. Which is more active"):
        y = {ln["label"]: height(ln["points"], float(m[0])) for ln in i.fig["lines"]}
        return f"{top(y)}, because its curve is the higher"
    if m := i.find(r"At about what (?:temperature|pH) does (Enzyme \d)"):
        return max(i.line(m[0]), key=lambda q: q[1])[0]
    if "conclusion about the inhibitor" in p:
        a, b = i.line("No inhibitor")[-1][1], i.line("With inhibitor")[-1][1]
        return "It binds the active site, because enough" if b > 0.85 * a else "It binds away from the active site, because the rate"
    if "greater species diversity" in p:
        d = {h: 1 - sum((x / sum(v)) ** 2 for x in v) for h in i.heads[1:] for v in [list(i.col(i.heads.index(h)).values())]}
        return f"{top(d)}, because its trees are spread"
    if p.startswith("The pedigree"):
        return pedigree(i)
    if "best supports the claim that" in p:
        t = sorted({int(x) for x in re.findall(r"(\d+)°C", i.fig["alt"])})
        return "The sprouting and the dry seeds, both at" if "sprouting speeds" in p else lambda o: "dry" not in o and all(f"{x}°C" in o for x in t)
    if i.caption.startswith("Cladogram"):
        return cladogram(i)
    if "By what factor" in p:
        return num(i.by["Lactose"][0]) / num(i.by["No lactose"][0])
    if "Which conclusion do the data support" in p and "Mutant + repressor" in i.by:
        none = num(i.by["Mutant + repressor"][0])
        return "The repressor gene is mutated, because a working repressor restores" if none < 50 else "The operator is mutated, because a working repressor does not"
    return test_topics_apbio.solve(test_topics_apbio.Item(i.q))


def cladogram(i):
    alt = i.fig["alt"]
    nest = json.loads(re.sub(r"Species (\w)", r'"\1"', re.search(r"together: (\[.*?\])\.", alt)[1]))
    leaves = lambda t: {t} if isinstance(t, str) else set().union(*map(leaves, t))
    clades = []

    def walk(t):
        if not isinstance(t, str):
            clades.append(leaves(t))
            for x in t:
                walk(x)
    walk(nest)
    names = lambda s: set(re.findall(r"\b([A-Z])\b", s.replace("Species", "")))
    if m := i.find(r"related to Species (\w)"):
        home = min((c for c in clades if m[0] in c), key=len)
        return f"Species {(home - {m[0]}).pop()}" if len(home) == 2 else None
    if "clade" in i.prompt:
        return lambda o: names(o) in clades
    marks = {t.strip().removeprefix("and "): names(b) for t, b in re.findall(r"([a-z][a-z ]+) on the branch leading to ([^;.]*)", alt)}
    if m := i.find(r"trait “(.+?)”"):
        return lambda o: names(o) == marks[m[0]]
    if m := i.find(r"labeled traits does Species (\w)"):
        return sum(m[0] in v for v in marks.values())


def pedigree(i):
    alt, p = i.fig["alt"], i.prompt
    who = {n: (st == "affected", sex) for n, st, sex in re.findall(r"(I+-\d) (affected|unaffected) (male|female)", alt)}
    child = {}
    for a, b, kids in re.findall(r"(I+-\d) and (I+-\d) are a couple with children ([^.]*)", alt):
        for k in re.findall(r"I+-\d", kids):
            child[k] = (a, b)
    if m := i.find(r"Which describes (I+-\d)"):
        a, sex = who[m[0]]
        return f"An {'affected' if a else 'unaffected'} {sex}"
    if m := i.find(r"parents of (I+-\d)"):
        return "{} and {}".format(*child[m[0]])
    if m := i.find(r"autosomal (dominant|recessive).*genotype of (I+-\d)"):
        shows = (lambda g: g == 0) if m[0] == "recessive" else (lambda g: g > 0)     # g counts the A alleles
        names, found = sorted(who), set()
        gives = {0: {0}, 1: {0, 1}, 2: {1}}
        for combo in itertools.product(*[[g for g in (0, 1, 2) if shows(g) == who[n][0]] for n in names]):
            g = dict(zip(names, combo))
            if all(any(x + y == g[k] for x in gives[g[a]] for y in gives[g[b]]) for k, (a, b) in child.items()):
                found.add(g[m[1]])
        return {(0,): "aa", (1,): "Aa", (2,): "AA", (1, 2): "Either AA or Aa"}[tuple(sorted(found))]
    if m := i.find(r"trait must be (dominant|recessive)"):
        parents = m[0] == "dominant"

        def proves(o):
            x = re.match(r"(I+-\d) and (I+-\d) are both (affected|unaffected), but their child (I+-\d) is (affected|unaffected)", o)
            return bool(x) and who[x[1]][0] == who[x[2]][0] == parents and who[x[4]][0] != parents and child[x[4]] == (x[1], x[2]) and (x[3] == "affected") == parents
        return proves


def power(s):
    """'4.32 × 10⁻¹⁹ J' as a number."""
    a, b = re.match(r"([\d.]+) × 10⁻([⁰¹²³⁴⁵⁶⁷⁸⁹]+)", s).groups()
    return float(a) * 10.0 ** -int("".join(str("⁰¹²³⁴⁵⁶⁷⁸⁹".index(c)) for c in b))


def chemistry(i):
    p, R = i.prompt, 0.0821
    family = next((t.split(":", 1)[1] for t in i.q.get("tags", []) if t.startswith("family:")), "")
    if family in test_chem_families.S:                    # topics_apchem.py: solved in test_chem_families.py
        body = test_chem_families.Q(i.q)
        hits = the_option(body, test_chem_families.S[family](body, i.q["difficulty"]))
        return hits[0] if len(hits) == 1 else "no single option fits"
    if "most moles of gas" in p:
        return "Flask " + top({r[0]: num(r[-3]) * num(r[-2]) / num(r[-1]) for r in i.rows})
    if m := i.find(r"moles of gas are in Flask (\d)"):
        P, V, T = map(num, i.by[m[0]][-3:])
        return P * V / R / T
    if m := i.find(r"the gas in Flask (\d)"):
        g, P, V, T = map(num, i.by[m[0]][-4:])
        M = g / (P * V / R / T)
        table = {"H₂": 2, "He": 4, "CH₄": 16, "Ne": 20, "N₂": 28, "O₂": 32, "Ar": 40, "CO₂": 44, "SO₂": 64, "Kr": 84, "Cl₂": 71}
        return min(table, key=lambda k: abs(table[k] - M))
    if "hotter sample" in p or "In which sample is it faster" in p:
        peak = lambda n: max(i.fig["lines"][n]["points"], key=lambda q: q[1])[0]
        why = "its particles have the higher average speed" if "hotter" in p else "more of its molecules are beyond the energy a reaction needs"
        return f"Curve {1 if peak(0) > peak(1) else 2}, because {why}"
    if i.caption.startswith("Speeds of particles") and "Which statement" in p:
        peak = lambda n: max(i.fig["lines"][n]["points"], key=lambda q: q[1])[0]
        mass = {"Ar": 40, "Ne": 20, "CO₂": 44, "CH₄": 16, "O₂": 32, "Kr": 84, "N₂": 28}
        g = sorted(re.search(r"particles of (\S+) and (\S+) at", i.caption).groups(), key=mass.get)
        slow = 1 if peak(0) < peak(1) else 2
        return lambda o: o in (f"Curve {slow} is {g[1]}, because heavier particles are slower on average", f"Curve {3 - slow} is {g[0]}, because lighter particles are faster on average")
    if "average atomic mass of element X" in p:
        b = next(iter(i.bars().values()))
        return sum(num(k) * v for k, v in b.items()) / sum(b.values())
    if "lighter isotope?" in p:
        lo, hi, avg = (num(r[1]) for r in i.rows)
        return 100 * (hi - avg) / (hi - lo)
    if i.caption.startswith("Photoelectron"):
        v = list(next(iter(i.bars().values())).values())
        order = ["1s", "2s", "2p", "3s", "3p", "4s"]
        if m := i.find(r"electrons of peak (\d)"):
            return order[int(m[0]) - 1]
        if "Which element" in p:
            return "H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca".split()[int(sum(v)) - 1]
        if "outermost shell" in p:
            shells = collections.Counter()
            for name, x in zip(order, v):
                shells[name[0]] += x
            return shells[max(shells)]
    if "emission spectrum" in i.caption:
        w = i.col(2)
        k = {r[0]: num(r[2]) for r in i.rows}
        if m := i.find(r"photon of Line (\d)"):
            e = 6.63e-34 * 3e8 / (k[m[0]] * 1e-9)
            return lambda o: abs(power(o) / e - 1) < 0.006
        return "Line " + top(w, min if "highest" in p else max)
    if "goes to completion" in p or p.startswith("For the reaction X"):
        dots = [e for e in i.fig["elements"] if e["type"] == "dots" and max(q[1] for q in e["points"]) < 112]
        a = sum(len(e["points"]) for e in dots if not e.get("hollow"))
        b = sum(len(e["points"]) for e in dots if e.get("hollow"))
        if p.startswith("For the reaction X"):
            K = num(re.search(r"K = ([\d.]+)", p)[1])
            return "More Y will form, because Q is less" if b / a < K else "More X will form, because Q is greater"
        ca, A, B, cp, P = re.search(r"reaction (\d?)(\S+) \+ (\S+) → (\d?)(\S+) goes", p).groups()
        ca, cp = int(ca or 1), int(cp or 1)
        n = min(a / ca, b)
        if "limiting" in p:
            return f"{A if a / ca < b else B}, because the reaction can run {int(n)} times"
        assert n == int(n)
        left = [f"{int(x)} {y}" for x, y in ((a - n * ca, A), (b - n, B)) if x]
        return " and ".join([f"{int(n * cp)} {P}"] + left) if left else None
    if "half-life" in p:
        pts = i.line()
        return next(t for t, c in pts if abs(c - pts[0][1] / 2) < 1e-3)
    if m := i.find(r"What will \[A\] be after (\d+) s"):
        pts = i.line()
        h = next(t for t, c in pts if abs(c - pts[0][1] / 2) < 1e-3)
        return pts[0][1] * 0.5 ** (int(m[0]) / h)
    if "order of the reaction in A" in p:
        spread = {}
        for k, name in ((1, "Zero"), (2, "First"), (3, "Second")):
            v = [num(r[k]) for r in i.rows]
            d = [b - a for a, b in zip(v, v[1:])]
            spread[name] = (max(d) - min(d)) / abs(sum(d))
        return top(spread, min) + " order"
    if i.caption.startswith("Energy along"):
        ln = i.fig["lines"][0]["points"]
        r, top_, pr = ln[0][1], max(q[1] for q in ln), ln[-1][1]
        if "have on ΔH" in p:
            return "ΔH stays the same, because both ends" if pr == i.fig["lines"][1]["points"][-1][1] else None
        if "ΔH for" in p:
            return pr - r
        if "What is the activation energy" in p:
            return top_ - (pr if "reverse" in p else r)
        if "By how much" in p:
            return abs(top_ - max(q[1] for q in i.fig["lines"][1]["points"]))
    if "ΔH°" in i.heads:
        n = re.search(r"when ([\d.]+) (mol|g) of (.+?) (?:reacts|of it)", p)
        f = n[3] if n[2] == "mol" else re.search(r"molar mass of (\S+) is", p)[1]
        h = next(num(r[1]) for r in i.rows if r[0].endswith((", " + f, "of " + f)))
        k = float(n[1]) if n[2] == "mol" else float(n[1]) / num(re.search(r"is ([\d.]+) g/mol", p)[1])
        if n[2] == "g":
            return abs(h) * k
        exact = f"{abs(h) * k:,.1f}".removesuffix(".0")       # a number of moles gives an exact figure: 0.2 × 178 = 35.6
        return f"{exact} kJ {'released' if h < 0 else 'absorbed'}"
    if "flat part" in p or "the substance?" in p or i.caption.startswith("Heating one mole"):
        m = re.search(r"stays at (\S+)°C until (\d+) kJ, then rises to (\S+)°C at (\d+) kJ, then stays at \S+°C until (\d+) kJ", i.fig["alt"])
        lo, a1, hi, b0, b1 = map(num, m.groups())
        a0 = num(re.search(r"between 0 and (\d+) kJ", i.fig["alt"])[1])
        for words, v in (("melting point", lo), ("boiling point", hi), ("enthalpy of fusion", a1 - a0), ("enthalpy of vaporization", b1 - b0)):
            if words in p:
                return v
        if "into gas" in p:
            return b1 - a0
        if "Which takes more heat" in p:
            melt, warm = a1 - a0, b0 - a1
            return f"{'Melting the sample' if melt > warm else 'Warming the liquid'}, by {abs(melt - warm):g} kJ"
        return None
    if "heat per gram" in p:
        return top({r[0]: num(r[2]) / num(r[1]) for r in i.rows}, max if "most" in p else min)
    if "Kb" in i.heads:
        kb = {r[0]: power(r[1]) for r in i.rows}
        if "strongest" in p:
            return top(kb, min if "conjugate" in p else max)
        if m := i.find(r"conjugate acid of (Base \w)"):
            return lambda o: abs(power(o) * kb[m[0]] / 1e-14 - 1) < 1e-6
        m = i.find(r"pH of a ([\d.]+) M solution of (Base \w)")
        return 14 + math.log10((kb[m[1]] * float(m[0])) ** 0.5)
    if "mL of a monoprotic acid" in i.caption:
        pts = i.line()
        steep = max(zip(pts, pts[1:]), key=lambda ab: (ab[1][1] - ab[0][1]) / (ab[1][0] - ab[0][0]))
        ve = round((steep[0][0] + steep[1][0]) / 2)
        if "How much" in p or "About how much" in p:
            return ve
        if "pKa" in p:
            return min(pts, key=lambda q: abs(q[0] - ve / 2))[1]
        if "original concentration" in p:
            va, cb = map(float, re.search(r"of ([\d.]+) mL .* with ([\d.]+) M", i.caption).groups())
            return ve * cb / va
        at = min(pts, key=lambda q: abs(q[0] - ve))[1]
        return "The acid is strong, because the pH is 7" if abs(at - 7) < 0.3 else "The acid is weak, because the pH is above 7"


def psychology(i):
    p = i.prompt
    cum = {-3: 0, -2: 2.5, -1: 16, 0: 50, 1: 84, 2: 97.5}
    if m := re.search(r"mean (\d+), SD (\d+)", i.caption):
        mu, sd = map(int, m.groups())
        z = lambda s: (num(s) - mu) / sd
        if m := i.find(r"What percent.*|percent of people score between ([\d,]+) and ([\d,]+)"):
            return {1: 68, 2: 95}[z(m[1])]
        if m := i.find(r"scores (\d+)\. What"):
            return cum[z(m[0])]
        n, a, b = re.search(r"If ([\d,]+) people.*between (\d+) and (\d+)", p).groups()
        return num(n) * (cum[z(b)] - cum[z(a)]) / 100
    if m := i.find(r"What is the (median|mode|range) of"):
        v = list(i.col(1).values())
        return {"median": statistics.median, "mode": statistics.mode, "range": lambda x: max(x) - min(x)}[m[0]](v)
    if m := i.find(r"score, (\d+), was recorded by mistake and should have been (\d+)"):
        a, b = map(int, m)
        v = list(i.col(1).values())
        w = v[:]
        w[w.index(a)] = b
        assert statistics.median(v) == statistics.median(w)
        return f"The mean {'rises' if b > a else 'falls'} and the median stays the same"
    if "scatterplot" in p or "correlation coefficient" in p:
        pts = [(q["x"], q["y"]) for q in i.fig["points"]]
        r = statistics.correlation(*map(list, zip(*pts)))
        if "coefficient" in p:
            return min(i.options, key=lambda o: abs(num(o) - r))
        return "A person's place" if abs(r) < 0.3 else "People high on one measure tend to be high" if r > 0 else "People high on one measure tend to be low"
    if i.caption.startswith("How often"):
        cross = {ln["label"]: next(x for x, y in ln["points"] if y >= 50) for ln in i.fig["lines"]}
        if m := i.find(r"^At (\d+) "):
            y = height(i.line(), int(m[0]))
            return "More than half" if y > 50 else "Less than half" if y < 50 else "About half"
        if "What is this person's absolute threshold" in p:
            return cross["Detected"]
        if "How far apart" in p:
            return abs(cross[min(cross)] - cross[max(cross)])
        return f"{min(cross, key=cross.get)} is more sensitive, because that person's threshold is lower"
    if i.caption.startswith("Share of"):
        good = {k: int(re.search(r"(\d+)%", k)[1]) for k in (i.by if "Description" in i.heads else [i.rows[0][1]])}
        if "How many percentage points more" in p:
            a, b = i.col(1).values()
            return a - b
        if "Which wording" in p:
            (said, g), = good.items()
            words = lambda s: re.sub(r"\d+%", "", s.strip("“”"))
            return lambda o: int(re.search(r"(\d+)%", o)[1]) == 100 - g and words(o) != words(said)
        same = sum(good.values()) == 100
        return f"{'Yes' if same else 'No'}, because the two descriptions give {'the same' if same else 'different'} facts"
    if i.caption.startswith(("Pecks of one", "Lever presses")):
        kinds = [schedule(ln["points"]) for ln in i.fig["lines"]]
        if len(kinds) == 2:
            return f"Rat A: {kinds[0].lower()}; Rat B: {kinds[1].lower()}"
        return kinds[0] if "Which schedule" in p else None
    if i.caption.startswith("Recall of") and i.fig:
        y = {q[0]: q[1] for q in i.line()}
        if m := i.find(r"forgotten after (\d)"):
            return 100 - y[int(m[0])]
        if m := i.find(r"There were (\d+) items"):
            return int(m[0]) * (y[1] - y[7]) / 100 if abs(num(i.right) - int(m[0]) * (y[1] - y[7]) / 100) <= 1 else -1
        return "More was lost on the first day" if "fits the curve" in p else None
    if i.caption.startswith("Results of an early"):
        iq = {n: 100 * num(m) / num(c) for n, (c, m) in i.by.items()}
        if m := i.find(r"What is (\w+)'s IQ"):
            return iq[m[0]]
        if "highest IQ" in p:
            return f"{top(iq)}, with {max(iq.values()):.0f}"
        age, mental = map(int, i.find(r"a person of (\d+) has a “mental age” of (\d+)"))
        return f"{mental * 100 // age}; the formula does not work for adults"
    if i.caption.startswith("Four experiments"):
        size = {k: num(v[0]) for k, v in i.by.items()}
        if "largest effect" in p:
            return top(size)
        if m := i.find(r"effect size for “(.+?)”"):
            return "Small" if size[m[0]] <= 0.2 else "Large" if size[m[0]] >= 0.8 else "Medium"
        real = {k for k, v in i.by.items() if v[1].startswith("<") or num(v[1].replace(".", "0.", 1)) < 0.05}
        if "Which result" in p:
            return next(k for k in real if (size[k] <= 0.2) == ("effect is small" in p))
        k = i.find(r"result for “(.+?)”")[0]
        return f"{'unlikely to be chance alone' if k in real else 'could easily be chance'}, and it is {'small' if size[k] <= 0.2 else 'large'}"
    if i.caption.startswith("Smallest noticeable"):
        f = {num(r[1]) / num(r[0]) for r in i.rows}
        assert max(f) - min(f) < 1e-9
        f = f.pop()
        if "by what percent" in p:
            return 100 * f
        if m := i.find(r"starting value of ([\d,]+)"):
            return num(m[0]) * f
        a, b = i.find(r"stimulus of ([\d,.]+) \S+ is increased by ([\d,.]+?) ")
        return f"{'Yes' if num(b) / num(a) > f else 'No'}, because the change is {'more' if num(b) / num(a) > f else 'less'} than"
    if m := i.find(r"identical twins has (Disorder \w)"):
        return num(i.by[m[0]][0])
    if "strongest influence of genes" in p:
        return top({k: num(a) - num(b) for k, (a, b) in i.by.items()})
    if "improvement is due to the drug itself" in p or "placebo effect" in p:
        c = i.col(1)
        return c["Drug"] - c["Placebo pill"] if "drug itself" in p else c["Placebo pill"] - c["No treatment"]
    if "group that studied over four days" in p or "spread its study out" in p:
        a, b = (list(map(num, i.by[k])) for k in ("One evening", "Four days"))
        return b[0] - b[1] if "fall" in p else b[1] - a[1]
    if m := i.find(r"How much (?:lower|higher) is the bar for (\S+) than the bar for (\S+)\?"):
        b = next(iter(i.bars().values()))
        return abs(b[m[0]] - b[m[1]])
    if m := i.find(r"score for ([\w ]+) mean"):
        return f"scored higher than about {i.by[m[0].capitalize()][0]}% of people"
    if "chance" not in p and "chose which group" in p or "coin toss" in p:
        chance = "coin toss" in p
        if "caused the difference?" in p:
            return "Yes, because people were assigned to the groups by chance" if chance else "No, because people chose"
        if "most important limit" in p:
            assert chance
            return "The results may not hold for people unlike"
        if "Which change would best" in p:
            assert not chance
            return "Assign people to the two groups by chance"
        return None
    if "describes the distribution" in p:
        v = i.fig["histogram"]["counts"] if "histogram" in i.fig else [q for q in map(int, re.findall(r"to \d+: (\d+)", i.fig["alt"]))]
        return "It is positively skewed, and the mean is probably above" if v.index(max(v)) < len(v) / 2 else "It is negatively skewed, and the mean is probably below"
    if i.caption.startswith("One night"):
        spells = [(int(a) * 60 + int(b), int(c) * 60 + int(d), st) for st, a, b, c, d in re.findall(r"(Awake|REM|N\d) from (\d+) h (\d+) min to (\d+) h (\d+) min", i.fig["alt"])]
        if m := i.find(r"sleeper ([\d.]+) hours after"):
            return next(st for a, b, st in spells if a <= float(m[0]) * 60 < b)
        if "separate periods of REM" in p:
            return sum(st == "REM" for *_, st in spells)
    if m := i.find(r"threshold of this neuron is −(\d+) mV.*by (\d+) mV"):
        rest = i.line()[0][1]
        top_ = max(q[1] for q in i.line())
        return f"An impulse with a peak of about +{top_} mV" if rest + int(m[1]) >= -int(m[0]) else "No impulse, because threshold is not reached"
    if m := i.find(r"what point (\w) shows"):
        x, y = next((q["x"], q["y"]) for q in i.fig["points"] if q["label"] == m[0])
        rest = i.line()[0][1]
        return "Depolarization" if height(i.line(), x + 0.05) > height(i.line(), x - 0.05) + 5 else "The refractory period" if y < rest else "The resting potential"
    if "do the rates for" in p:
        a, b = map(num, i.by[re.search(r"Disorder \w", p)[0]])
        return "Genes play a large part in it, because identical twins share it far" if a - b >= 20 else "Genes play a small part in it, because both kinds" if a - b <= 6 else None
    if "What do the results suggest" in p and "Drug" in i.by:
        c = i.col(1)
        better = c["Drug"] - c["Placebo pill"] > 10
        return f"The drug works {'better' if better else 'no better'} than a placebo, because its group {'clearly did better than' if better else 'did about as well as'} the placebo"
    if "response criterion" in p:
        a, b = (list(map(num, i.by[k])) for k in "AB")
        w = "A" if a[0] > b[0] and a[1] > b[1] else "B" if b[0] > a[0] and b[1] > a[1] else None
        return w and f"Observer {w} is readier to say “yes”, because {w} has"
    if m := i.find(r"rises from (\d+) to (\d+)\. What"):
        up = [height(ln["points"], int(m[1])) > height(ln["points"], int(m[0])) for ln in sorted(i.fig["lines"], key=lambda x: x["label"])]
        return {(True, False): lambda o: "Task 1 improves" in o and "Task 2 gets worse" in o, (False, True): lambda o: "Task 1 gets worse" in o and "Task 2 improves" in o, (True, True): "Performance improves on both", (False, False): "Performance gets worse on both"}[tuple(up)]
    if m := i.find(r"arousal is performance on (Task \d) best"):
        return max(next(ln["points"] for ln in i.fig["lines"] if ln["label"] == m[0]), key=lambda q: q[1])[0]
    if "Yerkes-Dodson" in p:
        best = {ln["label"]: max(ln["points"], key=lambda q: q[1])[0] for ln in i.fig["lines"]}
        return f"{top(best)} is the easier task, because it is done best at high"
    if m := i.find(r"lower was the score at 70 than at 30 in (Study \d)"):
        c = i.col(i.heads.index(m[0]))
        return c["30"] - c["70"]
    if m := i.find(r"What kind of design is (Study \d)"):
        return "Cross-sectional" if m[0] == "Study 1" else "Longitudinal"
    if "peak voltage" in p or "resting potential" in p:
        ys = [q[1] for q in i.line()]
        return max(ys) if "peak" in p else ys[0]


def government(i):
    from tools.tests import test_topics_apgov as topics      # the families of v3.21 have their solver there
    if topics.FAMILIES & set(i.q["tags"]):
        return topics.solve(topics.Item(i.q))
    p = i.prompt
    if i.caption.startswith("Votes in five districts"):
        return districts(i)
    if i.caption.startswith("Turnout by age"):
        b = i.bars()
        if m := i.find(r"In the (\w+) election.*aged (\S+) than among people aged (\S+)\?"):
            return b[m[0].capitalize()][m[1]] - b[m[0].capitalize()][m[2]]
        return top({k: b["Presidential"][k] - b["Midterm"][k] for k in b["Midterm"]})
    if "cast the most votes" in p:
        return top({r[0]: num(r[1]) * num(r[2]) for r in i.rows})
    if i.caption.startswith("A poll"):
        a, b, u, n, moe = (num(r[1]) for r in i.rows)
        assert u >= 3 and a + b + u == 100, i.rows
        assert abs(100 / n ** 0.5 - moe) < 0.5
        if m := i.find(r"poll, (\w+)'s true"):
            v = a if m[0] == "Vega" else b
            return f"{v - moe:.0f}% and {v + moe:.0f}%"
        if m := i.find(r"if ([\d,]+) people"):
            return 100 / num(m[0]) ** 0.5
        if "Which conclusion" in p:
            return "Vega has a clear lead, because the two candidates' ranges do not" if a - moe > b + moe else "The race is too close to call, because the two candidates' ranges overlap"
        return None
    if "Electoral" in i.heads:
        A, ev = i.col(i.heads.index("A (%)")), i.col(1)
        won = sum(ev[s] for s in ev if A[s] > 50)
        if "How many of these electoral votes" in p:
            return won
        if "who wins the most popular" in p:
            v = i.col(2)
            e = "A" if won > sum(ev.values()) / 2 else "B"
            q = "A" if sum(v[s] * A[s] for s in v) > 50 * sum(v.values()) else "B"
            return f"Candidate {e} wins both" if e == q else f"Candidate {e} wins the electoral votes and Candidate {q} the popular"
    if m := i.find(r"one additional state would have put Candidate (\w) ahead"):
        A, ev, t = i.col(i.heads.index("A (%)")), i.col(1), 0
        mine = [s for s in ev if (A[s] > 50) == (m[0] == "A")]
        t = sum(ev[s] for s in mine)
        ok = [s for s in ev if s not in mine and 2 * (t + ev[s]) > sum(ev.values())]
        return ok[0] if len(ok) == 1 else None
    if i.caption.startswith("Seats in Congress"):
        mine = re.search(r"belongs to the (\w+ Party)", i.caption)[1]
        k = i.heads.index(mine) - 1
        if "Which describes" in p:
            h, s = num(i.by["House"][k]) >= 218, num(i.by["Senate"][k]) >= 51
            return ("Unified" if h and s else "Divided government, with the other party" if not h and not s else f"president's party in control of the {'House' if h else 'Senate'} only")
    if "suggest about federalism" in p:
        b = i.bars()
        up = b["Block"]["Year 10"] > b["Block"]["Year 1"]
        assert up != (b["Categorical"]["Year 10"] > b["Categorical"]["Year 1"])
        return ("Power shifted toward the state, because block grants grew" if up else "Power shifted toward the national government, because categorical grants grew")
    if m := i.find(r"What kind of opinion is (Opinion \d)"):
        c = collections.Counter()
        for _, side, n in i.rows:
            c[side.split(",")[0]] += int(n)
        side, n = i.by[m[0]]
        return "dissenting" if side.split(",")[0] != c.most_common()[0][0] else "concurring" if "other reason" in side else "majority"
    if "Which statement does the graph support" in p:
        y = [q[1] for q in i.line()]
        true = {"Approval was below 50% in at least one quarter": min(y) < 50, "Approval was lower in quarter 8 than in quarter 1": y[7] < y[0], "Approval was higher in quarter 8 than in quarter 1": y[7] > y[0],
                "Approval was at its highest in quarter 1": max(y) == y[0], "Approval never rose from one quarter to the next": all(b <= a for a, b in zip(y, y[1:])),
                "Approval rose in every quarter after the first": all(b > a for a, b in zip(y, y[1:]))}
        return None if set(i.options) - set(true) else lambda o: true[o]
    if m := i.find(r"receive in all in (Year \d+)"):
        return sum(s[m[0]] for s in i.bars().values())
    if m := i.find(r"the (most|least) freedom"):
        b = i.bars()
        return top({y: b["Block"][y] / (b["Block"][y] + b["Categorical"][y]) for y in b["Block"]}, max if m[0] == "most" else min)
    if "How many more states" in p:
        return 38 - num(i.rows[-1][1])
    if "proposal became part" in p.lower() or "did Proposal" in p:
        def fails(r):
            h, s = num(r[1]), num(r[2])
            return ("House" if h < 290 else "Senate" if s < 67 else "states" if num(r[3]) < 38 else None)
        if "became part" in p:
            ok = [r[0] for r in i.rows if (r[3] != "not sent" and not fails(r))]
            return ok[0] if len(ok) == 1 else None
        r = next(r for r in i.rows if r[0] == re.search(r"Proposal \d", p)[0])
        word = {"House": "two thirds in the House", "Senate": "two thirds in the Senate", "states": "three fourths"}[fails(r)]
        return lambda o: word in o
    if "filibuster" in p:
        party = re.search(r"The (\w+ Party) wants", p)[1]
        return 60 - num(i.by["Senate"][i.heads.index(party) - 1])
    if "override the veto" in p:
        party = re.search(r"every (\w+ Party) member", p)[1]
        ch, need = ("Senate", 67) if "Senate vote" in p else ("House", 290)
        return need - num(i.by[ch][i.heads.index(party) - 1])
    if "How did the Court decide" in p:
        c = collections.Counter()
        for _, side, n in i.rows:
            c[side.split(",")[0].replace("State", "the state")] += int(n)
        (w, x), (_, y) = c.most_common()
        return f"For {w}, by {x} to {y}"
    if "reasoning as precedent" in p:
        return ("Lower courts have a majority opinion to follow, because five or more" if max(int(r[2]) for r in i.rows) >= 5
                else "Lower courts have no majority opinion to follow, because no single")
    if "approval lowest" in p:
        return "Quarter {}".format(min(i.line(), key=lambda q: q[1])[0])
    if "rally around" in p:
        pts = i.line()
        a, b = max(zip(pts, pts[1:]), key=lambda ab: ab[1][1] - ab[0][1])
        return f"From quarter {a[0]} to quarter {b[0]}"


def districts(i):
    p, x = i.prompt, list(i.col(1).values())
    seats = sum(v > 50 for v in x)
    if "How many seats" in p:
        return seats
    if "What share of all" in p:
        s = f"{sum(x) / 5:.1f}".removesuffix(".0")
        return f"{s}% of votes and {seats * 20}% of seats"
    return "Party X has been packed: its voters are crowded" if seats else "Party X has been cracked: its voters are spread"


def geography(i):
    p = i.prompt
    if i.caption.startswith("Votes in five districts"):
        return districts(i)
    land = re.search(r"(?:of|is it for|for) (Country \w)", p)
    if "Birth rate" in i.heads and land:
        b, d = map(num, i.by[land[1]])
        if "double" in p:
            return 70 / ((b - d) / 10)
        if "rate of natural increase of" in p:
            return (b - d) / 10
    if "dependency ratio" in p:
        a, w, o = map(num, i.by[land[1]])
        return 100 * (a + o) / w
    if "Farmed" in i.heads:
        v = {k: dict(zip(i.heads[1:], map(num, r))) for k, r in i.by.items()}
        f = {"arithmetic": lambda c: c["People"] / c["Land"], "physiological": lambda c: c["People"] / c["Farmed"], "agricultural": lambda c: c["Farmers"] / c["Farmed"]}
        for k, fn in f.items():
            if f"{k} density" in p and land:
                return fn(v[land[1]])
        if "presses hardest" in p or "press hardest" in p:
            return top({k: f["physiological"](c) for k, c in v.items()})
    if m := i.find(r"net migration (rate )?of (\w+)"):
        a, b, n = map(num, i.by[m[1]])
        return (a - b) / n * 1000 if m[0] else a - b
    if "gravity model" in p:
        return top({r[0]: num(r[1]) / num(r[2]) ** 2 for r in i.rows})
    if "reached first" in p:
        return top(i.col(3), min)
    if "order in which the towns" in p or "kind of diffusion" in p:
        rows = sorted(i.rows, key=lambda r: num(r[3]))
        near = [num(r[1]) for r in rows]
        size = [num(r[2]) for r in rows]
        by_distance, by_size = near == sorted(near), size == sorted(size, reverse=True)
        assert by_distance != by_size
        if "kind of" in p:
            return "Contagious diffusion, because nearer" if by_distance else "Hierarchical diffusion, because larger"
        return "From the nearest to the farthest" if by_distance else "From the largest to the smallest"
    if m := i.find(r"in all speak (\w+)"):
        return sum(map(num, i.by[m[0]]))
    if "lingua franca" in p:
        return top(i.col(2))
    if "dying out" in p:
        return top(i.col(2), min)
    if m := i.find(r"found (\d+) km from"):
        x = int(m[0])
        return top({ln["label"]: height(ln["points"], x) for ln in i.fig["lines"]})
    if m := i.find(r"change from (.+) to (.+)\?"):
        a, b = (next(ln["points"] for ln in i.fig["lines"] if ln["label"].lower() == n) for n in m)
        at = min((abs(height(a, x / 10) - height(b, x / 10)), x / 10) for x in range(1, 200) if height(a, x / 10) > 0)[1]
        return lambda o: abs(num(o) - at) <= 0.6
    if m := i.find(r"city of rank (\d)"):
        return num(i.rows[0][1]) / int(m[0])
    if "has a primate city" in p:
        return top({r[0]: num(r[1]) / num(r[2]) for r in i.rows})
    if i.caption.startswith("The three largest cities"):
        a, b, _ = (num(r[1]) for r in i.rows)
        return "It has a primate city, which suggests that services and jobs are concentrated" if a > 2.5 * b else "It follows the rank-size rule, which suggests that services and jobs are spread"
    if "developed?" in p:
        return top(i.col(1), max if "most developed" in p else min)
    if m := i.find(r"stage of the demographic transition is (Country \w)"):
        b, d = map(num, i.by[m[0]])
        return "Stage 5" if d > b else "Stage 1" if d >= 30 else "Stage 2" if b >= 35 and d < 15 else "Stage 3" if b >= 17 else "Stage 4" if b < 15 else None
    if "Which is most likely a" in p and "Primary" in i.heads:
        return top(i.col(1 if "farm" in p else 2 if "factories" in p else 3))
    if "Weber" in p or "lowest possible daily cost" in p:
        ore, goods = (num(r[1]) for r in i.rows)
        if "Weber" in p:
            return "Near the mine, because the product weighs less" if ore > goods else "Near the market, because the product weighs more"
        km, usd = re.search(r"are ([\d,]+) km apart.*costs \$([\d.]+)", p).groups()
        return min(ore, goods) * num(km) * num(usd.rstrip("."))
    if "Which process does the table show" in p:
        (_, a, _), (_, b, _) = (map(num, r[1:]) for r in i.rows)
        return "Industrialization" if b > a else "Deindustrialization"
    from tools.tests.test_topics_aphug import rules             # the question types written by topic
    return rules(i)


def height(points, x):
    for (a, b), (c, d) in zip(points, points[1:]):
        if a <= x <= c:
            return b + (d - b) * (x - a) / (c - a)
    return 0


RULES = {"apbio": biology, "apchem": chemistry, "appsych": psychology, "apgov": government, "aphug": geography}
# the least share of each course's data questions that the rules above must reach
REACH = {"apbio": 0.85, "apchem": 0.85, "appsych": 0.65, "apgov": 0.85, "aphug": 0.85}


def agrees(want, item):
    """Whether the keyed option, and no other, matches the answer worked out here."""
    if callable(want):
        return [o for o in item.options if want(o)] == [item.right]
    if isinstance(want, str):
        hits = [o for o in item.options if o == want] or [o for o in item.options if want in o]
        return hits == [item.right]
    value = {o: num(o.split(" to ")[0].split(" per")[0]) for o in item.options}
    near = min(value, key=lambda o: abs(value[o] - want))
    return near == item.right and abs(value[near] - want) <= max(0.06 * abs(want), 0.051)


class KeyTests(unittest.TestCase):
    def test_keys_worked_out_again(self):
        for exam, rule in RULES.items():
            total = checked = 0
            for q in questions(exam):
                total += 1
                item = Item(q)
                want = rule(item)
                if want is None:
                    continue
                checked += 1
                with self.subTest(question=q["question_id"]):
                    self.assertTrue(agrees(want, item), f"{item.prompt}\nkeyed {item.right!r}; worked out {want!r}; options {item.options}")
            with self.subTest(exam=exam):
                self.assertGreaterEqual(checked / total, REACH[exam], f"REACHED {exam}: {checked} of {total}")


class OrderTests(unittest.TestCase):
    def test_the_same_questions_every_run(self):
        """No family leans on the order of a set of strings, which Python changes from run to run."""
        code = ("import random, sys, zlib; sys.path.insert(0, 'tools')\n"
                "from content_gen import ap_data, registry\n"
                "rng = random.Random(5)\n"
                "out = [repr(registry.run_family(fn, rng, d)) for rows in ap_data.load().values() for _, fn, n in rows for d in registry.DIFFICULTIES if not isinstance(n, dict) or n.get(d) for _ in range(3)]\n"
                "print(zlib.crc32(''.join(out).encode()))")
        runs = {subprocess.run([sys.executable, "-c", code], cwd=helpers.ROOT, env={**os.environ, "PYTHONHASHSEED": seed}, capture_output=True, text=True, check=True).stdout for seed in ("1", "2", "3")}
        self.assertEqual(len(runs), 1, runs)


class ShapeTests(unittest.TestCase):
    def test_every_question_has_data_and_all_its_options(self):
        for exam in COURSES:
            choices = 5 if exam in FIVE_CHOICES else 4
            for q in questions(exam):
                with self.subTest(question=q["question_id"]):
                    self.assertIn(q["stimulus"]["type"], ("table", "figure", "set"))
                    texts = [c["text"] for c in q["choices"]]
                    self.assertEqual(len(set(texts)), choices, texts)
                    self.assertEqual(q["subskill"], ap_data.SUB)

    def test_tables_fit_a_phone(self):
        """A table wider than the card scrolls sideways, which hides the columns to compare.
        The estimate is set from rendered screens: 8.2 pixels a letter in a header, 7.4 in a
        cell and 18 a column, which runs a little high; the card holds 288."""
        for exam in COURSES:
            for i in map(Item, questions(exam)):
                if i.rows:
                    cols = zip(i.heads, *i.cells)
                    width = sum(max(8.2 * len(h), *(7.4 * len(str(c)) for c in cells)) + 18 for h, *cells in cols)
                    with self.subTest(question=i.q["question_id"]):
                        self.assertLessEqual(width, 312, i.heads)

    def test_other_new_tables_fit_too(self):
        """The same estimate for questions of several steps, source sets, the third batch of short
        texts and the free-response tasks."""
        def tables(stim):
            for part in (stim or {}).get("parts", []):
                yield from tables(part)
            if (stim or {}).get("table"):
                yield stim["table"]

        def shown():
            for folder in sorted(EXAMS.iterdir()):
                for file in sorted((folder / "questions").rglob("*.json")):
                    data = json.loads(file.read_text(encoding="utf-8"))
                    for q in data if isinstance(data, list) else data.get("questions", []):
                        if any(t in ("multistep", "source-set") or t.startswith("batch:") for t in q["tags"]):
                            yield q["question_id"], q.get("stimulus")
                for t in free_response.items(folder.name):
                    yield t["id"], t.get("stimulus")
                    for p in t["parts"]:
                        yield t["id"], p.get("answer_stimulus")

        for name, stim in shown():
            for t in tables(stim):
                cols = zip(t["headers"], *t["rows"])
                width = sum(max(8.2 * len(h), *(7.4 * len(str(c)) for c in cells)) + 18 for h, *cells in cols)
                with self.subTest(name=name):
                    self.assertLessEqual(width, 320, t["headers"])

    def test_enough_for_two_practice_tests_and_every_skill_named(self):
        for exam, share in COURSES.items():
            with self.subTest(exam=exam):
                qs = list(questions(exam))
                self.assertGreaterEqual(len(qs), 4 * share)
                self.assertEqual({q["skill"] for q in qs}, {row[0] for row in ap_data.load()[exam] if getattr(row[1], "sub", "") != "multistep"})

    def test_practice_tests_ask_for_them(self):
        """Each course's module sets aside its share, and the introduction says how many."""
        for exam, share in COURSES.items():
            with self.subTest(exam=exam):
                modules = yaml.safe_load((EXAMS / exam / "exam.yaml").read_text(encoding="utf-8"))["timed_test"]["modules"]
                self.assertEqual([m["quotas"][0] for m in modules if m.get("quotas")], [{"tag": ap_data.TAG, "count": share}])

    def test_no_question_repeats_more_than_three_times(self):
        """The same question with the same answer, over new data."""
        for exam in COURSES:
            seen = collections.Counter((i.prompt, i.right) for i in map(Item, questions(exam)))
            with self.subTest(exam=exam):
                self.assertLessEqual(max(seen.values()), 3, seen.most_common(3))


if __name__ == "__main__":
    unittest.main()
