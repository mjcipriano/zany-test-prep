"""Every computed question type of AP Chemistry, solved again from what the student sees.

One solver for each family of ``chem_gen.py``, ``ap_data_chem.py`` and ``topics_apchem.py``. A solver
reads the prompt, the table or the figure of a question and returns a number, a text or a test to put
to each option; exactly one option may fit, and it must be the key. Facts that a question leaves to the
student (charges of ions, electronegativities, which salts dissolve) are written down again here.

Run from the repo root:  python3 -m unittest tools.tests.test_chem_families
"""
from __future__ import annotations

import collections
import math
import random
import re
import unittest
from fractions import Fraction

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from tools.tests.test_hard_science import DOWN, Q, num, read, the_option
from content_gen import ap_data_chem, chem_gen, registry, topics_apchem, util
from content_gen.ap_core import retrying

TIERS = ("easy", "medium", "hard")
DRAWS = 40
S = {}


def check(fn):
    S[fn.__name__] = fn
    return fn


# ------------------------------------------------------------------- what a student is expected to know

EN = dict(H=2.20, Li=0.98, Be=1.57, B=2.04, C=2.55, N=3.04, O=3.44, F=3.98, Na=0.93, Mg=1.31, Al=1.61, Si=1.90, P=2.19, S=2.58, Cl=3.16, K=0.82, Ca=1.00, Se=2.55, Br=2.96, Sr=0.95, Te=2.10, I=2.66, Cs=0.79)
IE = dict(Li=520, Be=900, O=1314, F=1681, Na=496, Mg=738, Si=787, P=1012, S=1000, Cl=1251, K=419, Ca=590, Se=941, Br=1140, Sr=550, Te=869, I=1008, Cs=376)
RADIUS = dict(Li=152, Be=112, O=66, F=57, Na=186, Mg=160, Al=143, Si=118, P=110, S=104, Cl=100, K=227, Ca=197, Se=117, Br=114, Sr=215, Te=136, I=133, Cs=265)
Z = {e: i + 1 for i, e in enumerate("H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca".split())}
NAMES = dict(lithium="Li", carbon="C", nitrogen="N", oxygen="O", fluorine="F", neon="Ne", sodium="Na", magnesium="Mg", aluminum="Al", silicon="Si", phosphorus="P", sulfur="S", chlorine="Cl", argon="Ar", potassium="K", calcium="Ca")
VAL = dict(H=1, B=3, C=4, N=5, O=6, F=7, P=5, S=6, Cl=7)
CHARGE = dict(Li=1, Na=1, K=1, Mg=2, Ca=2, Ba=2, Al=3, Cl=-1, Br=-1, F=-1, I=-1, O=-2, S=-2, N=-3)
WEAK_ACIDS = {"NH₄⁺", "HF", "CH₃COOH", "HNO₂", "HCN", "H₂CO₃", "H₂PO₄⁻"}


def digits(s):
    return s.translate(DOWN)


def parse(formula):
    """Atoms of a formula, brackets allowed: parse("Ca(NO₃)₂") -> {"Ca": 1, "N": 2, "O": 6}."""
    f = digits(re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹]*[⁺⁻]|\((?:s|l|g|aq)\)", "", formula))
    while m := re.search(r"\(([A-Za-z0-9]+)\)(\d*)", f):
        inner = "".join(f"{e}{int(n or 1) * int(m[2] or 1)}" for e, n in re.findall(r"([A-Z][a-z]?)(\d*)", m[1]))
        f = f[:m.start()] + inner + f[m.end():]
    out = collections.Counter()
    for e, n in re.findall(r"([A-Z][a-z]?)(\d*)", f):
        out[e] += int(n or 1)
    return out


def side(text):
    """Atoms and charge of one side of an equation."""
    atoms, charge = collections.Counter(), 0
    for part in re.split(r" \+ ", text.strip()):
        m = re.match(r"(\d*)\s*(.+)", part)
        k, sp = int(m[1] or 1), m[2]
        if sp == "e⁻":
            charge -= k
            continue
        for e, n in parse(sp).items():
            atoms[e] += k * n
        c = re.search(r"([⁰¹²³⁴⁵⁶⁷⁸⁹]*)([⁺⁻])", sp)
        if c:
            charge += k * (1 if c[2] == "⁺" else -1) * int(digits(c[1]) or 1)
    return atoms, charge


def balanced(eq):
    a, b = re.split(r" → | ⇌ ", eq)
    return side(a) == side(b)


def reduced(eq):
    ks = [int(k or 1) for k in re.findall(r"(?:^|\+ |→ |⇌ )(\d*)(?=[A-Z(])", eq)]
    g = 0
    for k in ks:
        g = math.gcd(g, k)
    return g == 1


def species(eq):
    """[(coefficient, formula)] left and right."""
    return [[(int(m[1] or 1), m[2]) for m in (re.match(r"(\d*)(.+)", p.strip()) for p in s.split(" + "))] for s in re.split(r" → | ⇌ ", eq)]


def pick(options, best, most=max):
    """The one option in ``best`` (option -> value) that is the most (or the least)."""
    want = most(options, key=lambda o: best[o])
    return want


def sci(o):
    return num(o)


# ------------------------------------------------------------------- Unit 1

@check
def at_moles(q, d):
    if d == "easy":
        return q.f("are in # g") / q.f("mass = # g/mol")
    if d == "medium":
        return q.f("are in # g") / q.f("mass = # g/mol") * 6.02e23
    el, f = re.search(r"moles of (\w+) atoms.*, (\S+)\?", q.p).groups()
    return q.f("are in # g") / q.f("mass = # g/mol") * parse(f)[dict(hydrogen="H", carbon="C", oxygen="O")[el]]


@check
def at_isotopes(q, d):
    if d == "easy":
        name, a = re.search(r"atom of (\w+)-(\d+)", q.p).groups()
        z = Z[NAMES[name]]
        return z if "How many protons" in q.p else int(a) - z
    if d == "medium":
        p, m, r, n = q.f("X, #% of the atoms have a mass of # amu and #% have a mass of # amu")
        assert p + r == 100
        return (p * m + r * n) / 100
    m, n, avg, which = q.f("of mass # amu and # amu, and an average atomic mass of # amu...of mass # amu?")
    assert which == m
    return 100 * (n - avg) / (n - m)


@check
def at_formulas(q, d):
    if d == "easy":
        whole, part = q.f("has a mass of # g, of which # g")
        return 100 * part / whole
    if d == "medium":
        mass = dict(hydrogen=("H", 1.0), carbon=("C", 12.0), nitrogen=("N", 14.0), oxygen=("O", 16.0), sulfur=("S", 32.1), iron=("Fe", 55.8))
        moles = {mass[n][0]: float(x) / mass[n][1] for x, n in re.findall(r"([\d.]+)% (\w+)", q.p)}
        low = min(moles.values())

        def fits(o):
            a = parse(o)
            if set(a) != set(moles):
                return False
            k = min(a[e] / (moles[e] / low) for e in a)
            return all(abs(a[e] / k - moles[e] / low) < 0.06 * moles[e] / low for e in a) and math.gcd(*a.values()) == 1
        return fits
    emp = re.search(r"empirical formula (\S+) \(", q.p)[1]
    k = q.f("molar mass of # g/mol") / q.f("formula mass # g/mol")
    return lambda o: parse(o) == collections.Counter({e: n * k for e, n in parse(emp).items()})


def shell(z):
    """Electron configuration by filling order."""
    out = []
    for s, cap in (("1s", 2), ("2s", 2), ("2p", 6), ("3s", 2), ("3p", 6), ("4s", 2)):
        if z > 0:
            out.append((s, min(z, cap)))
            z -= cap
    return out


@check
def at_config(q, d):
    if d == "hard":
        n = sum(int(r[1]) for r in q.rows)
        return next(k for k, e in NAMES.items() if Z[e] == n).capitalize()
    if "same electron configuration" in q.p:
        ion = re.search(r"the ion (\S+)\?", q.p)[1]
        a, c = side(ion)
        n = Z[next(iter(a))] - c
        return {2: "Helium", 10: "Neon", 18: "Argon", 36: "Krypton"}[n]
    name = re.search(r"(?:atom of|configuration of) (\w+)", q.p)[1]
    cfg = shell(Z[NAMES[name]])
    if "What is the ground-state" in q.p:
        return " ".join(s + str(n).translate(str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")) for s, n in cfg)
    top = max(s[0] for s, _ in cfg)
    if "valence electrons" in q.p:
        return sum(n for s, n in cfg if s[0] == top)
    s, n = cfg[-1]
    cap = {"s": 1, "p": 3}[s[1]]
    return n if n <= cap else 2 * cap - n


@check
def at_trends(q, d):
    table = {"atomic radius": RADIUS, "ionization energy": IE, "electronegativity": EN}
    if d == "easy":
        t = next(v for k, v in table.items() if k in q.p)
        most = max if re.search("largest|highest", q.p) else min
        best = most(q.opts, key=t.get)
        assert sorted(t[o] for o in q.opts)[0] < sorted(t[o] for o in q.opts)[1] and len({t[o] for o in q.opts}) == 4
        return best
    if d == "medium":
        a, label, b = re.match(r"(\w+) has a (.+) than (\w+)\.", q.p).groups()
        t = next(v for k, v in table.items() if k in label)
        assert t[a] > t[b], q.p
        row = lambda e: 1 if e in ("Li", "Be", "O", "F") else 2 if Z.get(e, 99) <= 18 else 3
        want = "protons pull" if row(a) == row(b) and a in ("Na", "Mg", "Al", "Si", "P", "S", "Cl") and b in ("Na", "Mg", "Al", "Si", "P", "S", "Cl") else "shell, "
        return lambda o: want in o
    if "ions" in q.p:
        a, b = re.search(r"The ions (\S+) and (\S+) have", q.p).groups()
        za, zb = (Z[next(iter(side(x)[0]))] for x in (a, b))
        big = a if za < zb else b
        return lambda o: o.startswith(big + ",") and "fewer protons" in o
    return lambda o: "nuclear charge increases" in o


@check
def at_ions(q, d):
    if d == "easy":
        e = NAMES.get(re.search(r"that (\w+) most", q.p)[1]) or {"barium": "Ba", "bromine": "Br"}[re.search(r"that (\w+) most", q.p)[1]]
        c = CHARGE[e]
        return f"{abs(c)}{'+' if c > 0 else '−'}"
    if d == "medium":
        cat, an = re.search(r"formula of (\w+) (\w+)\?", q.p).groups()
        want = {{**NAMES, "barium": "Ba"}[cat], dict(chloride="Cl", oxide="O", nitride="N", sulfide="S", bromide="Br", fluoride="F")[an]}

        def fits(o):
            a = parse(o)
            return set(a) == want and sum(CHARGE[e] * n for e, n in a.items()) == 0 and math.gcd(*a.values()) == 1
        return fits
    ions = {"nitrate": ("NO₃", 1), "sulfate": ("SO₄", 2), "carbonate": ("CO₃", 2), "hydroxide": ("OH", 1), "phosphate": ("PO₄", 3)}
    cat, an = re.search(r"formula of (\w+) (\w+)\?", q.p).groups()
    (a, c1), (b, c2) = (("NH₄", 1) if cat == "ammonium" else ({**NAMES, "barium": "Ba"}[cat], CHARGE[{**NAMES, "barium": "Ba"}[cat]])), ions[an]
    g = math.gcd(c1, c2)
    x, y = c2 // g, c1 // g
    low = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
    grp = lambda s, n: s if n == 1 else (f"({s})" if len(re.findall("[A-Z]", s)) > 1 else s) + str(n).translate(low)
    return grp(a, x) + grp(b, y)


# ------------------------------------------------------------------- Unit 2

@check
def bs_bond_type(q, d):
    if d == "easy":
        what = re.search(r"present in (.+)\?", q.p)[1]
        if "metal" in what or "brass" in what:
            return "Metallic"
        f = re.search(r"([A-Z]\S*?)[–]", what)
        els = re.findall(r"[A-Z][a-z]?", re.search(r"the (\S+) bond", what)[1]) if "bond in" in what else list(parse(what))
        if len(set(els)) == 1:
            return "Nonpolar covalent"
        return "Ionic" if any(e in ("Na", "Mg", "K", "Ca", "Li") for e in els) else "Polar covalent"
    if d == "medium":
        gap = lambda b: abs(EN[b.split("–")[0]] - EN[b.split("–")[1]])
        if "Which of these bonds" in q.p:
            v = sorted(map(gap, q.opts))
            assert min(b - a for a, b in zip(v, v[1:])) > 0.05, q.opts
            return (max if "most" in q.p else min)(q.opts, key=gap)
        a, b = re.search(r"In the (\w+)–(\w+) bond", q.p).groups()
        return f"{a if EN[a] > EN[b] else b}, because it attracts the shared electrons more strongly"
    for k, v in (("conducts electricity as a solid", "Metallic"), ("ductile", "Metallic"), ("only when molten", "Ionic"), ("extremely hard", "Network covalent"), ("", "Molecular covalent")):
        if k in q.p:
            return v


LE = dict(LiF=1030, LiCl=853, LiBr=807, LiI=757, NaF=923, NaCl=786, NaBr=747, NaI=704, KF=821, KCl=715, KBr=682, KI=649, RbF=785, RbCl=689, RbBr=660, RbI=630, MgO=3795, CaO=3414, BaO=3029)
MELT = {"MgO": 2852, "NaCl": 801, "NaF": 993, "KCl": 770, "CaO": 2613, "LiF": 845, "LiBr": 550, "MgS": 2000, "Al₂O₃": 2072, "Na₂O": 1132, "CsCl": 646, "KF": 858, "KI": 681}


@check
def bs_lattice(q, d):
    if d == "easy":
        return lambda o: ("≡" in o.split(" bond")[0] and "shortest" in o and "largest" in o) or (re.search(r"[A-Z]–[A-Z]", o) and "longest" in o and "smallest" in o)
    if d == "medium":
        return (max if "greatest" in q.p else min)(q.opts, key=LE.get)
    a, b = re.match(r"(\S+) has a higher melting point than (\S+)\.", q.p).groups()
    assert MELT[a] > MELT[b]
    return lambda o: "strengthens the attractions" in o


SHAPE = {"CH₄": (4, 0), "NH₃": (3, 1), "H₂O": (2, 2), "CO₂": (2, 0), "BF₃": (3, 0), "CCl₄": (4, 0), "BeCl₂": (2, 0), "SO₃": (3, 0), "PH₃": (3, 1), "H₂S": (2, 2), "HCN": (2, 0), "CH₂O": (3, 0), "NH₄⁺": (4, 0), "PCl₅": (5, 0), "SF₆": (6, 0),
         "XeF₄": (4, 2), "SF₄": (4, 1), "ClF₃": (3, 2), "CO₃²⁻": (3, 0), "NO₃⁻": (3, 0), "CH₃Cl": (4, 0), "PCl₃": (3, 1)}      # bonding groups, lone pairs
GEOM = {(2, 0): "Linear", (3, 0): "Trigonal planar", (4, 0): "Tetrahedral", (3, 1): "Trigonal pyramidal", (2, 2): "Bent", (5, 0): "Trigonal bipyramidal", (4, 1): "Seesaw", (3, 2): "T-shaped", (6, 0): "Octahedral", (4, 2): "Square planar"}


@check
def bs_vsepr(q, d):
    f = next(s for s in sorted(SHAPE, key=len, reverse=True) if re.search(re.escape(s) + r"(\?| polar)", q.p))
    b, lone = SHAPE[f]
    if "geometry" in q.p:
        return GEOM[b, lone]
    if "hybridization" in q.p:
        return {2: "sp", 3: "sp²", 4: "sp³"}[b + lone]
    if "bond angle" in q.p:
        return {(2, 0): "180°", (3, 0): "120°", (4, 0): "109.5°", (3, 1): "about 107°", (2, 2): "about 104.5°", (6, 0): "90°", (4, 2): "90°"}[b, lone]
    polar = GEOM[b, lone] in ("Trigonal pyramidal", "Bent", "Seesaw", "T-shaped") or f in ("HCN", "CH₂O", "CH₃Cl")
    return lambda o: (o.startswith("Polar") and "leaves the bond dipoles unbalanced" in o) if polar else (o.startswith("Nonpolar") and "makes the bond dipoles cancel" in o)


ORDERS = {"N₂": [3], "CO₂": [2, 2], "C₂H₄": [2, 1, 1, 1, 1], "C₂H₂": [3, 1, 1], "HCN": [1, 3], "CH₂O": [2, 1, 1], "C₂H₆": [1] * 7, "O₂": [2], "H₂O": [1, 1], "NH₃": [1] * 3, "CH₄": [1] * 4, "C₃H₈": [1] * 10, "C₃H₆": [2] + [1] * 7}
# element, bonds, lone pairs in the structure that the question names
FC = {"nitrogen in NH₄⁺": ("N", 4, 0), "carbon in CO (": ("C", 3, 1), "oxygen in CO (": ("O", 3, 1), "oxygen in H₃O⁺": ("O", 3, 1), "boron in BF₄⁻": ("B", 4, 0), "nitrogen in NH₃": ("N", 3, 1), "nitrogen in NO₃⁻": ("N", 4, 0),
      "singly bonded oxygen in NO₃⁻": ("O", 1, 3), "carbon in CO₂": ("C", 4, 0), "central oxygen in O₃": ("O", 3, 1), "sulfur in SO₄²⁻ drawn with four": ("S", 4, 0), "oxygen in OH⁻": ("O", 1, 3)}


@check
def bs_lewis(q, d):
    if d == "easy":
        atoms, c = side(re.search(r"structure of (\S+)\?", q.p)[1])
        return sum(VAL[e] * n for e, n in atoms.items()) - c
    if d == "medium":
        o = ORDERS[re.search(r"molecule of (\S+?)[ ?]", q.p + " ")[1]]
        return len(o) if "sigma" in q.p else sum(o) - len(o)
    e, b, lone = max(((k, v) for k, v in FC.items() if k in q.p), key=lambda kv: len(kv[0]))[1]
    v = VAL[e] - b - 2 * lone
    return "0" if v == 0 else f"{v:+d}".replace("-", "−")


@check
def bs_resonance(q, d):
    three, two = ("NO₃⁻", "CO₃²⁻", "SO₃"), ("O₃", "SO₂", "NO₂⁻", "HCO₂⁻", "C₆H₆")
    if d == "easy":
        return lambda o: o in three + two
    f = max((s for s in three + two if s in q.p), key=len)
    if d == "medium":
        return 3 if f in three else 2
    return "4/3" if f in three else "3/2"


# ------------------------------------------------------------------- Unit 3

HB = {"H₂O", "NH₃", "HF", "CH₃OH", "CH₃NH₂"}
POLAR = {"HCl", "CH₃Cl", "H₂S", "CH₃OCH₃", "SO₂", "CH₃F", "CH₂O"}
BP = {"H₂O": 100, "H₂S": -60, "C₄H₁₀": 0, "C₂H₆": -89, "Br₂": 59, "Cl₂": -34, "HF": 19.5, "HCl": -85, "NH₃": -33, "PH₃": -88, "CH₃CH₂OH": 78, "CH₃OCH₃": -24, "I₂": 184, "F₂": -188, "C₈H₁₈": 126, "C₅H₁₂": 36, "CH₃OH": 65, "CH₄": -161,
      "pentane": 36, "2,2-dimethylpropane": 9.5, "HBr": -67, "NaCl": 1413, "CH₃CH₂CH₂OH": 97, "CH₃CH₂CH₃": -42, "Kr": -153, "Ne": -246, "CH₃COOH": 118, "CH₃CHO": 20, "C₃H₈": -42, "C₆H₁₄": 69, "He": -269, "Ar": -186, "Xe": -108,
      "SiH₄": -112, "GeH₄": -88, "SnH₄": -52, "C₂H₅OH": 78, "C₃H₇OH": 97, "C₄H₉OH": 118, "CH₃Cl": -24, "KBr": 1435, "N₂": -196, "H₂": -253, "CH₃NH₂": -6}


@check
def im_identify(q, d):
    if d == "easy":
        f = re.search(r"pure (\S+)\?", q.p)[1]
        return "London dispersion forces, dipole–dipole forces and hydrogen bonds" if f in HB else "London dispersion and dipole–dipole forces" if f in POLAR else "London dispersion forces only"
    if d == "medium":
        return lambda o: o in HB
    for k, v in (("NaCl", "Ion–dipole forces"), ("KBr", "Ion–dipole forces"), ("I₂", "London dispersion forces"), ("nitrogen", "London dispersion forces"), ("ethanol", "Hydrogen bonding"), ("ammonia", "Hydrogen bonding"), ("aceto", "Dipole–dipole forces")):
        if k in q.p:
            return v


@check
def im_boiling(q, d):
    if d == "easy":
        a, b = re.search(r"point, (\S+) or (\S+), and", q.p).groups()
        high = a if BP[a] > BP[b] else b
        return lambda o: o.startswith(high + ",") and "harder to break" not in o
    a, b = re.match(r"(\S+) has a higher boiling point than (\S+)\.", q.p).groups()
    assert BP[a] > BP[b]
    return lambda o: not re.search(r"covalent bonds within|greater molar mass", o) and not o.startswith(f"{b} molecules")


@check
def im_rank(q, d):
    high = bool(re.search("highest boiling|lowest vapor", q.p))
    return (max if high else min)(q.opts, key=BP.get)


@check
def gs_ideal(q, d):
    if "at STP? (Molar volume" in q.p and "What volume" in q.p:
        return q.f("does # mol") * 22.4
    if d == "easy":
        v, p, p2 = q.f("occupies # L at # atm...volume at # atm")
        return v * p / p2
    if d == "medium":
        v, t, t2 = q.f("occupies # L at #°C...volume at #°C")
        return v * (t2 + 273) / (t + 273)
    if "density of" in q.p and "What is the density" in q.p:
        return q.f("mass = # g/mol") / 22.4
    return q.f("density of # g/L") * 22.4


@check
def gs_partial(q, d):
    if d == "easy":
        return sum(q.f("N₂ at # atm, O₂ at # atm and Ar at # atm"))
    if d == "medium":
        a, b, p = q.f("holds # mol of He and # mol of Ne at a total pressure of # atm")
        return p * a / (a + b)
    v, t = q.f("water is # torr...tube is # torr")
    return t - v


@check
def gs_molarity(q, d):
    if d == "easy":
        n, v = q.f("contains # mol...in # L")
        assert n / v <= 2                                                # a solution that can be made
        return n / v
    if d == "hard":
        c = q.f("in a # M")
        f = re.search(r"solution of (\S+?)\? ", q.p)[1]
        ion = re.search(r"concentration of (\S+) ions", q.p)[1]
        el = next(iter(parse(ion)))
        return c * (parse(f)[el] / parse(ion)[el])
    if "dilutes" in q.p:
        v, m, w = q.f("dilutes # mL of # M...volume of # mL")
        return m * v / w
    g, v, M = q.f("dissolving # g...make # L...mass = # g/mol")
    return g / M / v


@check
def gs_light(q, d):
    if d == "easy":
        c, a, c2 = q.f("A # mM solution...absorbance of #. Using...of a # mM")
        return a * c2 / c
    if d == "medium":
        s, a = q.f("slope of # M...absorbance of #.")
        return a / s
    return "Infrared" if re.search("vibration|stretching", q.p) else "Microwave" if "rotation" in q.p else "X-ray" if "core" in q.p else "Ultraviolet or visible"


SOLID_IONIC = {"NaCl", "KNO₃", "MgCl₂", "Na₂SO₄", "NH₄Cl", "CaCl₂"}


@check
def gs_solubility(q, d):
    nonpolar = {"I₂", "C₆H₁₄", "CCl₄", "C₈H₁₈", "Br₂", "C₆H₆"}
    if d == "easy":
        return lambda o: o not in nonpolar
    if d == "medium":
        # nothing offered beside the key may dissolve in hexane; ethanol does, in all proportions
        assert all(o in nonpolar or o in SOLID_IONIC or o in ("glucose", "sucrose") for o in q.opts), q.opts
        return lambda o: o in nonpolar
    s = re.search(r"Why is (\S+) much", q.p)[1]
    if "in hexane than in water" in q.p:
        assert s in nonpolar
        return lambda o: "is nonpolar and cannot replace" in o
    return lambda o: ("ion–dipole" if s in SOLID_IONIC else "hydrogen bonds with water") in o


# ------------------------------------------------------------------- Unit 4

@check
def rx_stoich(q, d):
    eq = re.search(r"reaction (.+?), ", q.p)[1]
    assert balanced(eq), eq
    left, right = species(eq)
    k = {f: c for c, f in left + right}
    if d == "easy":
        b, n, a = re.search(r"how many moles of (\S+) form when ([\d.]+) mol of (\S+) reacts", q.p).groups()
        return float(n) * k[b] / k[a]
    if d == "medium":
        b, g, a = re.search(r"what mass of (\S+) forms when ([\d.,]+) g of (\S+) reacts", q.p).groups()
        M = dict(re.findall(r"(\S+) = ([\d.]+) g/mol", q.p.replace("(Molar masses: ", "")))
        return num(g) / float(M[a]) * k[b] / k[a] * float(M[b])
    n, a, m, c, b = re.search(r", ([\d.]+) mol of (\S+) is mixed with ([\d.]+) mol of (\S+)\. .*amount of (\S+) that", q.p).groups()
    return k[b] * min(float(n) / k[a], float(m) / k[c])


@check
def rx_balance(q, d):
    eq = re.search(r"equation (.+?) is balanced", q.p)[1]
    l, r = ([parse(s) for s in x.split(" + ")] for x in eq.split(" → "))
    names = [s for x in eq.split(" → ") for s in x.split(" + ")]
    els = sorted({e for a in l + r for e in a})
    # Gaussian elimination by brute force: the smallest whole numbers that balance
    n = len(l) + len(r)
    for total in range(n, 60):
        for ks in _parts(total, n):
            if all(sum(k * a[e] for k, a in zip(ks, l)) == sum(k * a[e] for k, a in zip(ks[len(l):], r)) for e in els):
                return total if d == "hard" else ks[names.index("O₂")]


def _parts(total, n):
    if n == 1:
        yield (total,)
        return
    for k in range(1, total - n + 2):
        for rest in _parts(total - k, n - 1):
            yield (k, *rest)


@check
def rx_yield(q, d):
    if d == "easy":
        t, a = q.f("yield of # g, but only # g")
        return 100 * a / t
    eq = re.search(r"reaction (.+?), ", q.p)[1]
    left, right = species(eq)
    k = {f: c for c, f in left + right}
    if d == "medium":
        n, a, m, b = re.search(r", ([\d.]+) mol of (\S+) reacts and ([\d.]+) mol of (\S+) is", q.p).groups()
        return 100 * float(m) / (float(n) * k[b] / k[a])
    b, p, a, n = re.search(r"yield of (\S+) is known to be (\d+)%\. How many moles of (\S+) are needed to collect ([\d.]+) mol", q.p).groups()
    return float(n) / (int(p) / 100) * k[a] / k[b]


@check
def rx_types(q, d):
    mix = re.search(r"when (.+?) are combined", q.p)[1]
    metal = "(s)" in mix
    acid = re.search(r"\bH(Cl|NO₃|Br)\(aq\)", mix) and "OH" in mix
    if d == "easy":
        return "Oxidation–reduction" if metal else "Acid–base" if acid else "Precipitation"
    ions = {"AgNO₃": ("Ag⁺", "NO₃⁻"), "NaCl": ("Na⁺", "Cl⁻"), "HCl": ("H⁺", "Cl⁻"), "NaOH": ("Na⁺", "OH⁻"), "Pb(NO₃)₂": ("Pb²⁺", "NO₃⁻"), "KI": ("K⁺", "I⁻"), "BaCl₂": ("Ba²⁺", "Cl⁻"), "Na₂SO₄": ("Na⁺", "SO₄²⁻"), "CaCl₂": ("Ca²⁺", "Cl⁻"),
            "Na₂CO₃": ("Na⁺", "CO₃²⁻"), "CuSO₄": ("Cu²⁺", "SO₄²⁻"), "HNO₃": ("H⁺", "NO₃⁻"), "KOH": ("K⁺", "OH⁻"), "FeCl₃": ("Fe³⁺", "Cl⁻"), "HBr": ("H⁺", "Br⁻")}
    there = {i for f, i in ions.items() if re.search(r"(?<![A-Za-z(₀-₉])" + re.escape(f) + r"\(aq\)", mix) for i in i}
    idle = {"Na⁺", "K⁺", "NO₃⁻", "Cl⁻", "Br⁻", "SO₄²⁻"}
    if d == "medium":
        def fits(o):
            l, r = o.split(" → ")
            ions_in = {re.sub(r"^\d", "", x).replace("(aq)", "") for x in l.split(" + ") if "(aq)" in x}
            used = {i for i in ions_in if re.search("[⁺⁻]", i)}
            whole = any(not re.search("[⁺⁻]", i) for i in ions_in)
            return balanced(re.sub(r"\((s|l|g|aq)\)", "", o)) and not whole and used and used <= there and not re.search(r"\(aq\)", r.split(" + ")[0]) or (metal and balanced(re.sub(r"\((s|l|g|aq)\)", "", o)) and not whole and "(s)" in l and used <= there)
        good = [o for o in q.opts if fits(o)]
        # a solid of two spectators would also balance, but those compounds dissolve
        good = [o for o in good if not re.search(r"→ (NaCl|KNO₃|NaNO₃|KBr|ZnSO₄|MgCl₂|Cu\(NO₃\)₂)\(s\)", o)]
        assert len(good) == 1, (q.p, good)
        return good[0]
    spect = there - {"H⁺", "OH⁻", "Ag⁺", "Pb²⁺", "Ba²⁺", "Ca²⁺", "Cu²⁺", "Fe³⁺", "I⁻", "CO₃²⁻"}
    if not metal and "Na₂SO₄" in mix:
        spect -= {"SO₄²⁻"}
    if "AgNO₃" in mix and not metal:
        spect -= {"Cl⁻"}
    return lambda o: {x for x in re.findall(r"[A-Z][A-Za-z₀-₉]*[⁰-⁹²³]*[⁺⁻]", o)} == spect


@check
def rx_redox(q, d):
    if d != "hard":
        el, sp = re.search(r"number of (\w+) in (\S+)\?", q.p).groups()
        a, c = side(sp)
        known = {"H": 1, "O": -2, "K": 1, "Na": 1}
        v = Fraction(c - sum(known[e] * n for e, n in a.items() if e != el), a[el])
        return "0" if v == 0 else f"{int(v):+d}".replace("-", "−")
    eq = re.sub(r"\((s|l|g|aq)\)", "", re.search(r"In the reaction (.+?), which", q.p)[1])
    if "NaCl" not in eq:
        assert balanced(eq)
    l, r = species(eq)
    state = lambda f: Fraction(side(f)[1], sum(side(f)[0].values()))
    change = {}
    for _, f in l:
        el = next(iter(parse(f)))
        to = next(g for _, g in r if el in parse(g))
        after = {"Na": 1, "Cl": -1}[el] if to == "NaCl" else state(to)
        change[f] = after - state(f)
    up = next(f for f, v in change.items() if v > 0)
    down = next(f for f, v in change.items() if v < 0)
    return up if re.search("oxidized|gives electrons", q.p) else down


@check
def rx_precipitate(q, d):
    soluble = lambda f: bool(re.search(r"^(Na|K|\(?NH₄)|NO₃", f))
    if d == "hard":
        # each solution is a cation with an anion; a swap that leaves a salt without Na⁺, K⁺, NH₄⁺ or NO₃⁻ gives the solid
        def solid(o):
            cut = [re.match(r"(NH₄|[A-Z][a-z]?)[₀-₉]*(.+)", x).groups() for x in o.split(" and ")]
            return any(not (cat in ("Na", "K", "NH₄") or "NO₃" in an) for cat, an in ((cut[0][0], cut[1][1]), (cut[1][0], cut[0][1])))
        return solid
    if "What happens?" in q.p:
        return "All of the ions stay in solution"
    a, b = re.search(r"solutions of (\S+) and (\S+) are mixed", q.p).groups()
    return lambda o: not soluble(o) and o not in (a, b)


# ------------------------------------------------------------------- Unit 5

def _orders(q):
    r = [[num(x) for x in row] for row in q.rows]
    f = lambda i, c: round(math.log(r[i][3] / r[0][3]) / math.log(r[i][c] / r[0][c]))
    return f(1, 1), f(2, 2), r[0][3] / (r[0][1] ** f(1, 1) * r[0][2] ** f(2, 2))


@check
def ki_order(q, d):
    a, b, k = _orders(q)
    if d == "easy":
        return ["Zero", "First", "Second"][a if "to A" in q.p else b] + " order"
    part = lambda s, n: "" if not n else f"[{s}]" + ("²" if n == 2 else "")
    if d == "medium":
        return "rate = k" + part("A", a) + part("B", b)
    x, y = q.f("[A] = # M and [B] = # M")
    return k * x ** a * y ** b


@check
def ki_half_life(q, d):
    if d == "easy":
        h, m, t = q.f("half-life of #...If # g...after #")
        return m * 0.5 ** (t / h)
    if d == "medium":
        h = q.f("half-life of #")
        return h * math.log2(int(re.search(r"to 1/(\d+)", q.p)[1]))
    for k, v in (("ln[A]", "First"), ("1/[A]", "Second"), ("plot of [A]", "Zero"), ("half-life stays", "First"), ("quadruples", "Second"), ("unchanged", "Zero"), ("doubles the rate", "First"), ("M⁻¹s⁻¹", "Second"), ("s⁻¹", "First")):
        if k in q.p:
            return v + " order"


@check
def ki_energy(q, d):
    r, t, p = q.col(1)
    return p - r if d == "easy" else t - r if d == "medium" else t - p


@check
def ki_rates(q, d):
    eq = re.search(r"reaction (.+?), ", q.p)[1]
    assert balanced(eq)
    k = {f: c for s in species(eq) for c, f in s}
    x, v, y = re.search(r", (\S+) is \w+ at a rate of ([\d.]+) M/s\. At what rate is (\S+) ", q.p).groups()
    return float(v) * k[y] / k[x]


@check
def ki_mechanism(q, d):
    s1, s2 = (species(re.search(rf"Step {i} \(\w+\): (.+?)\. ", q.p + " ")[1]) for i in (1, 2))
    net = collections.Counter()
    for l, r in (s1, s2):
        for c, f in l:
            net[f] -= c
        for c, f in r:
            net[f] += c
    if d == "easy":
        return lambda o: o in {f for _, f in s1[1]} and o in {f for _, f in s2[0]}
    if d == "medium":
        return "rate = k" + "".join(f"[{f}]" + ("²" if c == 2 else "") for c, f in s1[0])

    def fits(o):
        l, r = species(o)
        got = collections.Counter()
        for c, f in l:
            got[f] -= c
        for c, f in r:
            got[f] += c
        return {f: v for f, v in got.items() if v} == {f: v for f, v in net.items() if v} and not {f for _, f in l} & {f for _, f in r}
    return fits


# ------------------------------------------------------------------- Unit 6

@check
def th_heat(q, d):
    if d == "easy":
        m, t = q.f("of # g of water by #°C")
        return m * 4.2 * t
    if d == "medium":
        m, h, t = q.f("A # g sample...absorbs # J...rises by #°C")
        return h / (m * t)
    n, m, t = q.f("When # mol...to make # g...by #°C")
    assert m * 4.2 * t / 1000 / n < 85
    return (-1 if "rises" in q.p else 1) * m * 4.2 * t / 1000 / n


@check
def th_hess(q, d):
    v = [num(x) for x in re.findall(r"ΔH = ([+−][\d,]+) kJ", q.p)]
    if d == "easy":
        return -v[0] if "B → A?" in q.p else v[0] * int(re.search(r"reaction (\d)A", q.p)[1])
    if d == "medium":
        return v[0] + v[1]
    return v[0] - v[1]


def _terms(eq):
    return [[(float(m[1] or 1), m[2]) for m in (re.match(r"([\d.]*)(.+)", p) for p in s.split(" + "))] for s in eq.split(" → ")]


@check
def th_formation(q, d):
    eq = re.search(r"reaction (.+?)\? \(", q.p)[1]
    assert balanced(re.sub(r"\((s|l|g)\)", "", eq))
    h = {r[0]: num(r[1]) for r in q.rows}
    l, r = _terms(eq)
    return sum(c * h.get(f, 0) for c, f in r) - sum(c * h.get(f, 0) for c, f in l)


@check
def th_bond(q, d):
    h = {r[0]: num(r[1]) for r in q.rows}
    take = lambda s: sum(int(n) * h[b] for n, b in re.findall(r"(\d+) ([A-Z][a-z]?[–=≡][A-Z][a-z]?)", s))
    a, b = re.search(r"Bonds broken: (.+?)\. Bonds formed: (.+?)\.\)", q.p).groups()
    eq = re.sub(r"\((s|l|g)\)", "", re.search(r"reaction (.+?)\. \(Bonds", q.p)[1])
    assert balanced(eq), eq
    return take(a) - take(b)


@check
def th_phase(q, d):
    if d == "hard":
        m, t = q.f("warm # g of water from #°C")
        return m * 4.2 * (100 - t) / 1000 + m / 18 * 41
    if d == "easy":
        n, h = q.f(" # mol of...= # kJ/mol")
        return n * h
    g, M, h = q.f(" # g of...mass = # g/mol...= # kJ/mol")
    return g / M * h


# ------------------------------------------------------------------- Unit 7

@check
def eq_expression(q, d):
    if d == "easy":
        l, r = species(re.search(r"reaction (.+)\?$", q.p)[1])
        vals = {f[:-3]: 1.3 + 0.37 * i for i, f in enumerate(f for _, f in l + r)}
        K = math.prod(vals[f[:-3]] ** c for c, f in r if f.endswith("(g)")) / math.prod(vals[f[:-3]] ** c for c, f in l if f.endswith("(g)"))

        def fits(o):
            e = re.sub(r"\[([^\]]+)\]([²³]?)", lambda m: f"*({vals[m[1]]})**{digits(m[2]) or 1}", o)
            e = re.sub(r"(\d)\*\(", r"\1*(", re.sub(r"(^|\(|/ ?|\+ ?)\*", r"\1", e))
            return abs(eval(e) - K) < 1e-9 and not any(f"[{f[:-3]}]" in o for _, f in l + r if f.endswith("(s)"))
        return fits
    if d == "medium":
        k = q.f("K = #.")
        return 1 / k if "2B ⇌ A" in q.p else k * k if "2A ⇌ 4B" in q.p else math.sqrt(k)
    a, b = q.f("K₁ = #,...K₂ = #.")
    return a * b if "B ⇌ C" in q.p else a / b


@check
def eq_calc(q, d):
    if d == "easy":
        if "[NO₂]" in q.p:
            a, b = q.f("[NO₂] = # M and [N₂O₄] = # M")
            return a * a / b
        h, a, b = q.f("[HI] = # M, [H₂] = # M and [I₂] = # M")
        return h * h / a / b
    if d == "medium":
        k, a, b = q.f("K = #. A mixture has [A] = # M and [B] = # M")
        v = b * b / a
        return "Q = K, so the system is at equilibrium" if abs(v - k) < 1e-9 else f"Q {'<' if v < k else '>'} K, so the reaction proceeds toward {'products' if v < k else 'reactants'}"
    if "contains only A" in q.p:
        k, c = q.f("K = #. A flask initially contains only A, at # M")
        return k * c / (1 + k)
    k, c = q.f("K = #. A flask initially contains # M")
    x = _bisect(lambda x: (2 * x) ** 2 / (c - x) ** 2 - k, 0, c - 1e-9)
    return 2 * x


def _bisect(f, lo, hi):
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
    return lo


@check
def eq_magnitude(q, d):
    if d == "easy":
        return f"{'Products' if num(re.search(r'K = (.+?)\. ', q.p)[1]) > 1 else 'Reactants'} are strongly favored at equilibrium"
    if d == "medium":
        v, a, b = q.f("a # L flask contains # mol of A and # mol of B")
        return (b / v) ** 2 / (a / v)
    a, b = q.f("are # atm for A and # atm for B")
    return b * b / a


HEAT_IN = {"N₂(g) + 3H₂(g) ⇌ 2NH₃(g)": False, "2SO₂(g) + O₂(g) ⇌ 2SO₃(g)": False, "N₂O₄(g) ⇌ 2NO₂(g)": True, "PCl₅(g) ⇌ PCl₃(g) + Cl₂(g)": True, "H₂(g) + I₂(g) ⇌ 2HI(g)": False, "CO(g) + 2H₂(g) ⇌ CH₃OH(g)": False, "CH₄(g) + H₂O(g) ⇌ CO(g) + 3H₂(g)": True}


@check
def eq_lechatelier(q, d):
    eq = re.search(r"reaction (.+?) is at equilibrium", q.p)[1]
    endo = "forward reaction is endothermic" in q.p
    assert endo == HEAT_IN[eq] and balanced(re.sub(r"\(g\)", "", eq)), eq
    l, r = species(eq)
    dn = sum(c for c, _ in r) - sum(c for c, _ in l)
    p = q.p.split("thermic. ")[1]
    hot = bool(re.search("raised|temperature is increased", p))
    if "value of K" in p:
        if "constant temperature" in p:
            return "It stays the same"
        return "It increases" if hot == endo else "It decreases"
    lnq = 0.0
    if "temperature is" in p:
        lnq = -1 if hot == endo else 1                                  # ln Q − ln K
    elif "volume of the container" in p:
        lnq = dn * (1 if "decreased" in p else -1)
    elif m := re.search(r"(?:More|Some) (\S+) is (added|removed)", p):
        right = any(f.startswith(m[1] + "(") for _, f in r)
        lnq = (1 if right else -1) * (1 if m[2] == "added" else -1)
    if lnq == 0:
        return "It does not shift, because Q still equals K"
    return "It shifts toward the products, because Q is now less than K" if lnq < 0 else "It shifts toward the reactants, because Q is now greater than K"


@check
def eq_ksp(q, d):
    if d == "easy":
        salt = re.search(r"for (\S+)\?", q.p)[1]
        ions = {"Ag₂CrO₄": "[Ag⁺]²[CrO₄²⁻]", "Ag₂S": "[Ag⁺]²[S²⁻]", "PbI₂": "[Pb²⁺][I⁻]²", "CaF₂": "[Ca²⁺][F⁻]²", "Mg(OH)₂": "[Mg²⁺][OH⁻]²", "PbCl₂": "[Pb²⁺][Cl⁻]²", "Fe(OH)₂": "[Fe²⁺][OH⁻]²",
                "AgCl": "[Ag⁺][Cl⁻]", "BaSO₄": "[Ba²⁺][SO₄²⁻]", "AgBr": "[Ag⁺][Br⁻]", "CaCO₃": "[Ca²⁺][CO₃²⁻]"}
        return ions[salt]
    if "molar solubility" in q.p:
        s = num(re.search(r"solubility(?: in water)? is (.+?) M", q.p)[1])
        a, b = (1, 1) if d == "medium" else (1, 2)
        return lambda o: abs(num(o) / ((a * s) ** a * (b * s) ** b) - 1) < 1e-6
    if "How does the solubility" in q.p:
        return lambda o: o.startswith("It is lower")
    return "When the ion product Q is greater than Ksp"


@check
def eq_solubility(q, d):
    if d == "easy":
        return (max if "most" in q.p else min)(q.opts, key={r[0]: num(r[1]) for r in q.rows}.get)
    if d == "medium":
        salt = re.search(r"solution of (\S+) with", q.p)[1]
        strong = salt in ("AgCl", "PbI₂", "AgBr")                      # anions of HCl, HI and HBr
        return lambda o: o.startswith("It stays") if strong else o.startswith("It increases")
    k, c = num(re.search(r"Ksp = (.+?)\. ", q.p)[1]), q.f("contains # M")
    s = _bisect(lambda s: s * (s + c) - k, 0, 1)
    return lambda o: abs(num(o) / s - 1) < 0.02


# ------------------------------------------------------------------- Unit 8

@check
def ab_ph(q, d):
    if "[H₃O⁺] = " in q.p:
        return -math.log10(num(re.search(r"= (.+?) M", q.p)[1]))
    if "pOH" in q.p:
        return 14 - q.f("pH of #.")
    if d == "medium":
        c = q.f("of a # M")
        return 14 + math.log10(c) if "base" in q.p else -math.log10(c)
    if "diluted" in q.p:
        ph, k = q.f("pH of #. It is diluted with water to # times")
        return ph + math.log10(k)
    a, b = q.f("of # M HCl and # M NaOH")
    x = (a - b) / 2
    return -math.log10(x) if x > 0 else 14 + math.log10(-x)


@check
def ab_weak(q, d):
    if d == "easy":
        f = re.search(r"of (\S+)\?", q.p)[1]
        a, c = side(f)
        k = -1 if "conjugate base" in q.p else 1
        want = (a + collections.Counter({"H": 1}) if k > 0 else a - collections.Counter({"H": 1}), c + k)
        return lambda o: side(o) == want
    if "What is the pH" in q.p:
        c, ka = q.f("of a # M"), num(re.search(r"Ka = (.+?)\? ", q.p)[1])
        h = _bisect(lambda h: h * h / (c - h) - ka, 0, c)
        return lambda o: abs(num(o) + math.log10(h)) < 0.05
    if "What is Kb" in q.p:
        ka = num(re.search(r"Ka = (.+?) at", q.p)[1])
        return lambda o: abs(num(o) * ka / 1e-14 - 1) < 1e-6
    c, ph = q.f("A # M solution...pH of #.")
    h = 10 ** -ph
    if "percentage" in q.p:
        return 100 * h / c
    exact = h * h / (c - h)
    return lambda o: abs(num(o) / exact - 1) < 0.05


@check
def ab_strength(q, d):
    pka = {"HF": 3.2, "HCl": -6, "HBr": -9, "HI": -10, "HClO": 7.5, "HClO₂": 2.0, "HClO₃": -1, "HClO₄": -10, "CH₃COOH": 4.76, "CH₂ClCOOH": 2.86, "CHCl₂COOH": 1.3, "CCl₃COOH": 0.7, "CH₂FCOOH": 2.6, "CHF₂COOH": 1.33, "CF₃COOH": 0.3, "H₂O": 14, "H₂S": 7,
           "H₂Se": 3.9, "H₂Te": 2.6, "HNO₃": -1.4, "HNO₂": 3.3, "H₂SO₄": -3, "H₂SO₃": 1.9, "HBrO": 8.6, "H₃PO₄": 2.1, "H₂PO₄⁻": 7.2}
    if d == "easy":
        a, b = (num(x) for x in re.search(r"Ka = (.+?) and acid HY has Ka = (.+?)\. ", q.p).groups())
        return f"{'HX' if a > b else 'HY'} is the stronger acid, because its Ka is larger"
    if d == "medium":
        strongest = bool(re.search("strongest acid|weakest conjugate", q.p))
        return (min if strongest else max)(q.opts, key=pka.get)
    a, b = re.match(r"(\S+) is a stronger acid than (\S+)\.", q.p).groups()
    assert pka[a] < pka[b]
    return lambda o: o.startswith(f"In {a}") and "held more tightly" not in o and "dissolves better" not in o


@check
def ab_buffer(q, d):
    if d == "easy":
        strong = ("HCl", "HBr", "HNO₃", "NaOH", "KOH")
        return lambda o: not any(re.search(rf"(^| ){re.escape(s)}( |$)", o) for s in strong) and o != "NaCl and KNO₃"
    if d == "medium":
        r = {"equal to": 1, "one hundred times": 100, "ten times": 10, "one-tenth of": 0.1}
        k = next(v for w, v in r.items() if w in q.p)
        return q.f("pKa = #)") + math.log10(k)
    if "most effective" in q.p:
        ph = q.f("at pH #?")
        return min(q.opts, key=lambda o: abs(num(re.search(r"= ([\d.]+)", o)[1]) - ph))
    return lambda o: "falls only slightly" in o or o.startswith("Buffer 1 can neutralize more")


@check
def ab_titration(q, d):
    if d == "easy":
        v, w, c = q.f("A # mL...with # mL of # M")
        return w * c / v
    if "equivalence point?" in q.p:
        a, b = re.search(r"solution of (\S+) is titrated with (\S+) at", q.p).groups()
        weak = a in ("CH₃COOH", "HF", "HCN", "NH₃", "CH₃NH₂")
        if not weak:
            return lambda o: o.startswith("7,")
        return lambda o: o.startswith("Below 7, because the cation") if a in ("NH₃", "CH₃NH₂") else o.startswith("Above 7, because the anion")
    if d == "medium":
        b, v, a = q.f("volume of # M NaOH...neutralize # mL of # M")
        return (2 if "H₂SO₄" in q.p else 1) * v * a / b
    if "indicator" in q.p:
        c = 0.05
        ph = 14 + math.log10(math.sqrt(1e-14 / 1.8e-5 * c)) if "weak acid" in q.p else -math.log10(math.sqrt(1e-14 / 1.8e-5 * c))
        return min(q.opts, key=lambda o: abs(num(o.split("pH ")[1]) - ph))
    if "buffer region" in q.p:
        return lambda o: "changes slowly" in o
    v, ka, x = q.f("A # mL"), num(re.search(r"Ka = (.+?)\)", q.p)[1]), q.f("after # mL")
    return -math.log10(ka) + math.log10(x / (v - x))


SALT = {**{s: 0 for s in ("NaCl", "KNO₃", "KBr", "LiClO₄")}, **{s: -1 for s in ("NH₄Cl", "NH₄NO₃", "NH₄Br", "AlCl₃")}, **{s: 1 for s in ("NaF", "CH₃COONa", "Na₂CO₃", "KCN", "NaNO₂", "NaHCO₃")}}


@check
def ab_salts(q, d):
    if d != "hard":
        want = 0 if "neutral" in q.p else -1 if "acidic" in q.p else 1
        return lambda o: SALT[o] == want
    s = re.search(r"solution of (\S+) is (\w+)", q.p)
    assert {"acidic": -1, "basic": 1}[s[2]] == SALT[s[1]]
    ion = {"NH₄": "NH₄⁺", "Al": "Hydrated Al³⁺"}
    return lambda o: (re.match("NH₄⁺ donates|Hydrated Al³⁺ donates", o) if SALT[s[1]] < 0 else re.match(r"(F⁻|CH₃COO⁻|CO₃²⁻|CN⁻|NO₂⁻|HCO₃⁻) accepts", o)) and ion


# ------------------------------------------------------------------- Unit 9

GASES = lambda s: sum(c for c, f in species(s)[1] if f.endswith("(g)")) - sum(c for c, f in species(s)[0] if f.endswith("(g)"))
ORDER = {"s": 0, "l": 1, "aq": 2}


def _ds(proc):
    g = GASES(proc)
    if g:
        return g > 0
    st = lambda i: max(ORDER[re.search(r"\((\w+)\)$", f)[1]] for _, f in species(proc)[i])
    return st(1) > st(0)


@check
def te_entropy(q, d):
    if d == "easy":
        a, b = re.search(r"Process 1: (.+?)\. Process 2: (.+?)\. What", q.p).groups()
        w = lambda up: "positive" if up else "negative"
        return f"{w(_ds(a)).capitalize()} for process 1 and {w(_ds(b))} for process 2"
    if d == "medium":
        return lambda o: _ds(o) == ("positive" in q.p)
    s = {r[0]: num(r[1]) for r in q.rows}
    l, r = _terms(re.search(r"reaction (.+)\?", q.p)[1])
    return sum(c * s[f] for c, f in r) - sum(c * s[f] for c, f in l)


@check
def te_gibbs(q, d):
    if d == "easy":
        h, s = re.search(r"a (\w+) ΔH and a (\w+) ΔS", q.p).groups()
        h, s = (1 if x == "positive" else -1 for x in (h, s))
        cold, hot = h - 0.01 * s < 0, 0.01 * h - s < 0
        return "At all temperatures" if cold and hot else "At no temperature" if not cold and not hot else "Only at low temperatures" if cold else "Only at high temperatures"
    if d == "medium":
        h, s, t = q.f("ΔH° = # kJ/mol and ΔS° = # J/(mol·K). What is ΔG° at # K")
        return h - t * s / 1000
    h, s = q.f("ΔH° = # kJ/mol and ΔS° = # J/(mol·K)")
    return h * 1000 / s


@check
def te_cell(q, d):
    e = {re.search(r"→ (\w+)\(s\)", r[0])[1]: num(r[1].replace("+", "")) for r in q.rows}
    hi, lo = max(e, key=e.get), min(e, key=e.get)
    if d == "easy":
        return e[hi] - e[lo]
    if d == "hard":
        n = 2
        assert abs(q.f("E°cell = # V") - (e[hi] - e[lo])) < 0.006
        return -n * 96500 * (e[hi] - e[lo]) / 1000
    if "anode" in q.p:
        return f"{lo}, because its atoms lose electrons there"
    if "cathode" in q.p:
        return f"{hi}, because ions of {hi} gain electrons there"
    return f"{lo}(s)" if "oxidized" in q.p else (lambda o: o.startswith(hi) and re.search("[⁺]", o))


@check
def te_electrolysis(q, d):
    a, t = q.f("of # A flows for # s")
    mol = a * t / 96500
    if d == "easy":
        return mol
    n = side(re.search(r"containing (\S+?)\. ", q.p)[1])[1]
    assert "Al³⁺" not in q.p or "molten" in q.p
    return mol / n if d == "medium" else mol / n * q.f("mass of...= # g/mol")


@check
def te_gk(q, d):
    if d == "easy":
        g = re.search(r"25°C, (.+?)\. What", q.p)[1]
        if g.startswith("ΔG°"):
            return "K is greater than 1" if "negative" in g else "K is less than 1"
        return "ΔG° is zero" if "equal to 1" in g else "ΔG° is negative" if re.search("greater|positive", g) else "ΔG° is positive"
    if d == "medium":
        a, b = q.f("ΔG° = +# kJ/mol and reaction 2 has ΔG° = # kJ/mol")
        return a + b
    k = num(re.search(r"K = (.+?) at 298", q.p)[1])
    return -8.314 * 298 * math.log(k) / 1000


# ------------------------------------------------------------------- topics_apchem.py

MASS = dict(H=1.0, Li=6.9, C=12.0, O=16.0, Na=23.0, Mg=24.3, Cl=35.5, K=39.1, Ca=40.1, Fe=55.8, Cu=63.5, Zn=65.4, Br=79.9, Rb=85.5)


def share(f, el):
    return 100 * MASS[el] * parse(f)[el] / sum(MASS[e] * n for e, n in parse(f).items())


@check
def sample_purity(q, d):
    if d == "easy":
        M, m = q.f("mass of # g and holds # g")
        return min(({f"Sample {r[0]}": abs(num(r[1]) - 100 * m / M) for r in q.rows}).items(), key=lambda kv: kv[1])[0]
    if d == "medium":
        tot, m = q.f("A # g mixture...contains # g")
        f = re.search(r"mixture of (\S+) and sand", q.p)[1]
        el = re.search(r", (\w+) [\d.]+ g/mol\)", q.p)[1]
        return m / share(f, el) * 100 / tot * 100
    f, have = re.match(r"Pure (\S+) is", q.p)[1], q.f("found to be #%")
    lies = lambda o: min(share(f, "Cl"), share(o, "Cl")) < have < max(share(f, "Cl"), share(o, "Cl"))
    return lies


@check
def alloys(q, d):
    if d == "easy":
        size = {r[0].split(" ")[0]: num(r[1]) for r in q.rows}
        host = q.rows[0][0].split(" ")[0]
        ratio = {o: size[o] / size[host] for o in q.opts}
        return min(ratio, key=ratio.get) if "interstitial" in q.p else min(ratio, key=lambda o: abs(ratio[o] - 1))
    r = sorted({e["r"] for e in q.fig["elements"]})
    inter = len(r) == 2
    if "Which element could" in q.p:
        R = q.f("radius of # pm")
        ratio = {o: num(o) / R for o in q.opts}
        return min(ratio, key=ratio.get) if inter else min(ratio, key=lambda o: abs(ratio[o] - 1))
    if d == "medium":
        return "Interstitial; steel, iron with a little carbon" if inter else "Substitutional; brass, copper with zinc"
    return lambda o: "still free to move" in o and o.startswith("Yes") or "harder for layers" in o


@check
def lewis_drawings(q, d):
    els = q.fig["elements"]
    atoms = [(e["text"], e["x"], e["y"]) for e in els if e["type"] == "text"]
    near = lambda x, y: min(range(len(atoms)), key=lambda i: math.hypot(atoms[i][1] - x, atoms[i][2] - y))
    around, total = collections.Counter(), 0
    for e in els:
        if e["type"] == "line":
            total += 2
            for x, y in (e["from"], e["to"]):
                around[near(x, y)] += 1
        elif e["type"] == "dots":
            total += len(e["points"])
            x, y = (sum(p[i] for p in e["points"]) / 2 for i in (0, 1))
            around[near(x, y)] += len(e["points"])
    if d == "easy":
        i = next(i for i, a in enumerate(atoms) if a[0] == "X")
        return {3: "Boron", 4: "Carbon", 5: "Nitrogen", 6: "Oxygen", 7: "Fluorine"}[around[i]]
    f = re.search(r"(?:bonds in|diagram for) (\S+?)[. ]", q.p)[1]
    want = sum(VAL[e] * n for e, n in parse(f).items())
    assert collections.Counter(a[0] for a in atoms) == parse(f)
    if d == "medium":
        return (want - total) // 2
    assert total != want
    return f"It shows {total} valence electrons, and {f} has {want}"


def boxes(q):
    """[{kind: count}] for each box of a particle diagram, from its description."""
    text = q.fig["alt"].split(" Particle diagram key")[0]
    return [{k: int(n) for n, k in re.findall(r"(\d+) ([A-Z][^,]*?)(?= and |, |$)", b.split(": ", 1)[1])} for b in re.split(r"\. ", text) if ": " in b]


def counted(q):
    """The same counts, taken from the dots themselves."""
    walls = [e for e in q.fig["elements"] if e["type"] == "rect"]
    out = [[] for _ in walls]
    for e in q.fig["elements"]:
        if e["type"] == "dots" and e["points"][0][1] < walls[0]["y"] + walls[0]["h"]:
            x = e["points"][0][0]
            out[next(i for i, w in enumerate(walls) if w["x"] <= x <= w["x"] + w["w"])].append(len(e["points"]))
    return [sorted(b) for b in out]


@check
def solution_boxes(q, d):
    b = boxes(q)
    assert [sorted(x.values()) for x in b] == counted(q)
    if d == "easy":
        p, n = b[0]["Positive ion"], b[0]["Negative ion"]
        cat = {"NaCl": (1, 1), "KNO₃": (1, 1), "LiBr": (1, 1), "MgCl₂": (1, 2), "CaBr₂": (1, 2), "CaCl₂": (1, 2), "Na₂SO₄": (2, 1), "K₂CO₃": (2, 1), "AlCl₃": (1, 3), "K₃PO₄": (3, 1)}
        return lambda o: cat[o][0] * n == cat[o][1] * p
    if d == "medium":
        n = next(iter(b[0].values()))
        return n / 2 if "twice" in q.p else n / 3 if "three times" in q.p else n * 2 if "evaporate" in q.p else n
    units = [math.gcd(*x.values()) for x in b]

    def fits(o):
        if "same molarity" in o:
            return units[0] == units[1]
        a, r, c = re.match(r"Solution (\d) has (.+?) the molarity of Solution (\d)", o).groups()
        r = {"twice": 2, "three times": 3}.get(r) or num(r)
        return abs(units[int(a) - 1] / units[int(c) - 1] - r) < 0.06
    return fits


@check
def reaction_pictures(q, d):
    b = boxes(q)
    assert [sorted(x.values()) for x in b] == counted(q)
    if d == "hard":
        eq = re.search(r"can: (.+?)\. ", q.p)[1]
        want = digits(re.search(r"How many (\S+) molecules", q.p)[1])
        l, r = species(digits(eq))
        k = {f: c for c, f in l + r}
        made = b[0][r[0][1]]
        return b[0].get(want, 0) + made * k[want] / r[0][0]
    change = {k: b[1].get(k, 0) - b[0].get(k, 0) for k in {*b[0], *b[1]}}

    def fits(o):
        l, r = species(digits(o))
        return balanced(o) and reduced(o) and {f: -c for c, f in l} | {f: c for c, f in r} == {f: v / (max(change.values()) / r[0][0]) for f, v in change.items() if v}
    return fits


@check
def half_reactions(q, d):
    if d == "easy":
        ox = "oxidation" in q.p
        return lambda o: balanced(o) and ("e⁻" in o.split(" → ")[1]) == ox
    if d == "medium":
        return lambda o: balanced(o) and reduced(o) and o.split(" → ")[0].split(" + ")[0].lstrip("0123456789") == re.match(r"(\w+) metal", q.p)[1]
    a, b = re.search(r"half-reactions are (.+?) and (.+?)\. When", q.p).groups()
    assert balanced(a) and balanced(b)
    e1, e2 = (int(re.search(r"(\d*)e⁻", x)[1] or 1) for x in (a, b))
    L = math.lcm(e1, e2)
    want = re.search(r"coefficient of (\S+)\?", q.p)[1]
    net = collections.Counter()
    for eq, k in ((a, L // e1), (b, L // e2)):
        l, r = species(eq)
        for s, sg in ((l, 1), (r, -1)):
            for c, f in s:
                net[f] += sg * c * k
    g = math.gcd(*(abs(v) for v in net.values() if v))
    return abs(net[want]) // g


@check
def elementary_steps(q, d):
    if "least likely" in q.p:
        return lambda o: sum(c for c, _ in species(o)[0]) == 3
    eq = re.search(r"Suppose that (.+?) happens", q.p)[1]
    assert balanced(eq), eq
    l = species(eq)[0]
    if d == "easy":
        return "rate = k" + "".join(f"[{f}]" + ("²" if c == 2 else "") for c, f in l)
    if d == "medium":
        ch, r = q.p.split("temperature ")[1], 1.0
        w = {"twice": 2, "three times": 3, "4 times": 4, "3 times": 3}
        for c, f in l:
            if re.search(re.escape(f"[{f}]") + r" is cut in half", ch):
                x = 0.5
            elif re.search(re.escape(f"[{f}]") + r" is kept", ch):
                x = 1
            else:
                x = w[re.search(r"made (twice|three times|\d times)", ch)[1]]
            r *= x ** c
        return lambda o: abs({"It does not change": 1}.get(o, {"half": 0.5, "twice": 2}.get(o.split()[2], num(o))) - r) < 0.006
    n = sum(c for c, _ in l)
    return f"{ {1: 's⁻¹', 2: 'M⁻¹s⁻¹'}[n]}, because {'one particle takes part, so the step is first order' if n == 1 else 'two particles meet, so the step is second order'}"


@check
def fast_equilibrium(q, d):
    left, mid = re.search(r"at equilibrium\)?: (.+?) ⇌ (\S+?)\. ", q.p).groups()
    need = collections.Counter({f: c for c, f in species(f"{left} → Z")[0]})
    if "Which expression" in q.p:
        vals = {f: 1.3 + 0.7 * i for i, f in enumerate(need)}
        K = 3.7
        want = K * math.prod(vals[f] ** n for f, n in need.items())

        def fits(o):
            e = re.sub(r"\[([^\]]+)\](²?)", lambda m: f"*({vals[m[1]]})**{2 if m[2] else 1}", o).replace("K", "*K")
            e = re.sub(r"(^|[(/]|\+ )\*", r"\1", e)
            return abs(eval(e.replace("K(", "K*("), {"K": K}) - want) < 1e-9
        return fits
    m = re.search(r"Step 2 \(slow\): (\S+) \+ (\S+) → (.+?)\. ", q.p)
    if m:
        assert m[1] == mid
        need[m[2]] += 1
        if re.search("[a-z₂]", mid):
            assert balanced(f"{left} + {m[2]} → {m[3]}")
    if "Which rate law" in q.p:
        law = lambda o: collections.Counter({f: 2 if s else 1 for f, s in re.findall(r"\[([^\]]+)\](²?)", o)})
        return lambda o: law(o) == need
    w = {"doubled": 2, "made three times as large": 3, "made four times as large": 4, "cut in half": 0.5}
    r = math.prod(w[c] ** need[f] for f, c in re.findall(r"\[(\S+?)\] is (doubled|cut in half|made \w+ times as large)", q.p))
    return lambda o: abs({"It does not change": 1}.get(o, {"half": 0.5, "twice": 2}.get(o.split()[2], num(o))) - r) < 0.006


def turns(q):
    """Levels and peaks along a drawn profile."""
    y = [p[1] for p in q.fig["lines"][0]["points"]]
    out = [y[0]]
    for a, b, c in zip(y, y[1:], y[2:]):
        if (b > a and b >= c and b > out[-1]) or (b < a and b <= c):
            out.append(b)
    return out + ([y[-1]] if y[-1] != out[-1] else [])


@check
def step_profiles(q, d):
    t = turns(q)
    lev, top = t[0::2], t[1::2]
    assert len(lev) == len(top) + 1, t
    up = [b - a for a, b in zip(lev, top)]
    slow = up.index(max(up))
    if d == "easy":
        return len(top) - 1 if "intermediates" in q.p else len(top)
    if d == "medium":
        return f"Step {slow + 1}, which has a barrier of {up[slow]:g} kJ/mol"
    if "two steps" in q.p:
        w = ["endothermic" if b > a else "exothermic" for a, b in zip(lev, lev[1:])]
        return f"Step 1 is {'slow' if slow == 0 else 'fast'} and {w[0]}; step 2 is {'slow' if slow == 1 else 'fast'} and {w[1]}"
    k = int(re.search(r"step (\d)", q.p)[1])
    return top[k - 1] - lev[k] if "reverse" in q.p else lev[k] - lev[k - 1]


UPHILL = {"H₂O(g) → H₂O(l)": 0, "H₂O(l) → H₂O(s)": 0, "CH₄(g) + 2O₂(g) → CO₂(g) + 2H₂O(l)": 0, "H⁺(aq) + OH⁻(aq) → H₂O(l)": 0, "2Cl(g) → Cl₂(g)": 0, "Na⁺(g) + Cl⁻(g) → NaCl(s)": 0, "I₂(g) → I₂(s)": 0,
          "H₂O(s) → H₂O(l)": 1, "H₂O(l) → H₂O(g)": 1, "CO₂(s) → CO₂(g)": 1, "Cl₂(g) → 2Cl(g)": 1, "Na(g) → Na⁺(g) + e⁻": 1, "NaCl(s) → Na⁺(g) + Cl⁻(g)": 1, "CaCO₃(s) → CaO(s) + CO₂(g)": 1}


@check
def energy_levels(q, d):
    if d == "hard":
        dh = sum(q.col(1)) if all("+" not in r[1] for r in q.rows) else sum(num(r[1].replace("+", "")) for r in q.rows)
        if "What is ΔH" in q.p:
            return lambda o: abs(num(o.replace("+", "")) - dh) < 0.5
        return f"It {'falls' if dh > 0 else 'rises'}, because the ions attract water {'less' if dh > 0 else 'more'} strongly than they attract each other"
    a, b = q.fig["lines"][0]["points"][0][1], q.fig["lines"][2]["points"][-1][1]
    if d == "easy":
        return lambda o: UPHILL[o] == (b > a)
    dh = (a - b) if "reverse" in q.p else (b - a)
    return f"{'+' if dh > 0 else '−'}{abs(dh):g} kJ/mol; they {'cool down' if dh > 0 else 'warm up'}"


@check
def toward_equilibrium(q, d):
    A, B = (ln["points"] for ln in q.fig["lines"])
    ae, be, a0 = A[-1][1], B[-1][1], A[0][1]
    T = next(t for t, y in A if abs(y - ae) < 1e-6)
    if d == "easy":
        return T if "When is" in q.p else "A turns into B as fast as B turns into A, so the concentrations stay the same"
    if d == "medium":
        return f"The forward and reverse rates are equal, and [A] is {'greater' if ae > be else 'less'} than [B]"
    if "Which equation" in q.p:
        return lambda o: abs(species(o)[1][0][0] / species(o)[0][0][0] - be / (a0 - ae)) < 1e-6
    l, r = species(re.search(r"the reaction (.+?) reaches", q.p)[1])
    return be ** r[0][0] / ae ** l[0][0]


@check
def two_rates(q, d):
    if d == "medium":
        t = re.search(r"at (\d+) s\?", q.p)[1]
        f, r = next((num(x[1]), num(x[2])) for x in q.rows if x[0] == t)
        return f"The amount of {'product' if f > r else 'reactant'} is rising, at {abs(f - r):.1f} mM/s"
    F, R = (ln["points"] for ln in q.fig["lines"])
    at = lambda pts, t: next(y + (z - y) * (t - x) / (w - x) for (x, y), (w, z) in zip(pts, pts[1:]) if x <= t <= w)
    if d == "easy":
        t = q.f("at # s?")
        f, r = at(F, t), at(R, t)
        if abs(f - r) < 0.02:
            return "There is no overall change, because the two reactions have equal rates"
        return f"{'Reactants' if f > r else 'Products'} are turning into {'products' if f > r else 'reactants'} overall, because the {'forward' if f > r else 'reverse'} reaction is the faster one"
    return f"Only {'A' if R[0][1] == 0 else 'B'}, because the {'reverse' if R[0][1] == 0 else 'forward'} rate is zero at the start"


@check
def equilibrium_boxes(q, d):
    b = boxes(q)[0]
    if d == "easy":
        return b["Y"] / b["X"]
    k = q.f("K = # at")
    if d == "medium":
        n = sum(b.values())
        return n * k / (1 + k)
    n = b["A2"]

    def fits(o):
        p, r, s = (int(x) for x in re.findall(r"(\d+) [AB]", o))
        return p == r and 2 * p + s == 2 * n and p > 0 and abs(s * s / (p * r) - k) < 1e-9
    return fits


@check
def neutral_water(q, d):
    t = str(int(q.f("at #°C")))
    pk = next(num(r[1]) for r in q.rows if str(r[0]) == t)
    assert abs(pk - {"10": 14.535, "20": 14.167, "30": 13.830, "40": 13.535, "50": 13.262}[t]) < 0.006
    if d == "easy":
        return lambda o: abs(num(o) - pk / 2) < 0.0051
    if d == "medium":
        poh = pk - 7
        return f"{'Basic' if poh < 7 else 'Acidic'}, because its pOH is {poh:.2f}, {'below' if poh < 7 else 'above'} its pH"
    return lambda o: abs(num(o) - (pk + math.log10(q.f("of a # M")))) < 0.0051


@check
def main_form(q, d):
    if "indicator" in q.p:
        pka, ph = q.f("pKa of #. HIn...pH #?")
        c1, c2 = re.search(r"HIn is (\w+) and In⁻ is (\w+)\.", q.p).groups()
        low = ph < pka
        return f"{(c1 if low else c2).capitalize()}, because most of it is {'HIn' if low else 'In⁻'} when the pH is {'below' if low else 'above'} the pKa"
    if d == "easy":
        ph, base = q.f("pH of #."), "conjugate base" in q.p
        t = {r[0]: num(r[1]) for r in q.rows}
        return lambda o: (t[o] < ph) == base
    if d == "medium":
        pka, ph = q.f("pKa of #. What...pH of #?")

        def fits(o):
            a, b = (float(x.replace(",", "")) for x in o.split(" to "))
            return abs(math.log10(a / b) - (ph - pka)) < 0.02
        return fits
    p1, p2, p3 = q.f("values of #, # and #.")
    ph = q.f("of pH #?")
    c = [1.0]
    for p in (p1, p2, p3):
        c.append(c[-1] * 10 ** (ph - p))
    names = ["H₃A", "H₂A⁻", "HA²⁻", "A³⁻"]
    order = sorted(range(4), key=lambda i: -c[i])
    if "main forms" in q.p:
        i, j = sorted(order[:2])
        assert abs(c[i] / c[j] - 1) < 0.01
        return f"{names[i]} and {names[j]} in equal amounts"
    return names[order[0]]


@check
def buffer_capacity(q, d):
    t = {f"Buffer {r[0]}": (num(r[1]), num(r[2])) for r in q.rows}
    if d == "easy":
        return max(q.opts, key=lambda o: t[o][0 if "NaOH" in q.p else 1])
    if d == "medium":
        a, b = t["Buffer 1"]
        return lambda o: abs(t[o][1] / t[o][0] - b / a) < 0.004 * b / a and t[o][0] > a
    v, ha, a_, c = q.f("of # mL of a solution with [HA] = # M and [A⁻] = # M. How much # M")
    return v * (ha if "NaOH" in q.p else a_) / c


@check
def cell_conditions(q, d):
    if d == "hard":
        l, r = q.f("stands in # M...the right one in # M")
        return f"From {'left to right' if l < r else 'right to left'}, because the two concentrations then become more alike"
    Q_ = {f"Cell {r[0]}": num(r[1]) / num(r[2]) for r in q.rows}
    volts = {c: -math.log(v) for c, v in Q_.items()}                    # E − E°, in units of RT/nF
    if d == "easy":
        return min(volts, key=lambda c: abs(volts[c]))
    return (max if "highest" in q.p else min)(volts, key=volts.get)


# ------------------------------------------------------------------- the tests

CONCEPTS = {"bs_concepts", "im_concepts", "gs_concepts", "ki_concepts", "th_concepts", "te_concepts"}      # hand-written pools


def families():
    """(name, function) of every family that this file must solve."""
    out = {}
    for tiers in chem_gen.FAMILIES.values():
        for fns in tiers.values():
            out.update({f.__name__: f for f in fns})
    out.update({f.__name__: retrying(f) for _, f, _ in topics_apchem.COURSE["apchem"]})
    return {k: v for k, v in out.items() if k not in CONCEPTS}


class ChemistryFamilyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        util.set_option_count(4)

    def verify(self, name, body, d):
        q = Q(body)
        want = S[name](q, d)
        self.assertIsNotNone(want, q.p)
        hits = the_option(q, want)
        self.assertEqual(hits, [q.key], f"{name}/{d}: {q.p}\n  {q.opts}\n  keyed {q.key!r}; worked out {want if not callable(want) else hits!r}")

    def test_every_key_worked_out_again(self):
        fams = families()
        self.assertEqual(set(fams) - set(S), set(), "families without a solver")
        for name, fn in fams.items():
            for d in TIERS:
                rng = random.Random(f"{name}/{d}")
                for _ in range(DRAWS):
                    with self.subTest(family=name, tier=d):
                        self.verify(name, registry.run_family(fn, rng, d), d)

    def test_every_wrong_option_has_its_own_option_and_a_note(self):
        for name, fn in families().items():
            for d in TIERS:
                rng = random.Random(f"notes {name}/{d}")
                for _ in range(DRAWS // 2):
                    b = registry.run_family(fn, rng, d)
                    with self.subTest(family=name, tier=d):
                        self.assertEqual(len({c["text"] for c in b["choices"]}), 4)
                        for c in b["choices"]:
                            self.assertTrue(c["rationale"].strip())
                        text = " ".join([b["prompt"], b["explanation"], *(c["text"] + " " + c["rationale"] for c in b["choices"])])
                        self.assertIsNone(re.search(r"\bNone\b(?! of)|\bnan\b|--|  |_|It cannot be predicted|They are equal", text), text)

    def test_the_tables_agree_with_one_another(self):
        for sp, _, _, _ in ((c[0], *c[1:]) for c in chem_gen.OXNUM):
            self.assertIn(sp, chem_gen.EN | {"Mn": 0, "Cr": 0, "S": 0, "Fe": 0})
        for m, _, eq, _ in chem_gen.MIXES:
            with self.subTest(mix=m):
                self.assertTrue(balanced(re.sub(r"\((s|l|g|aq)\)", "", eq)))
                full = re.sub(r"\((s|l|g|aq)\)", "", chem_gen.NET_WRONG[m][1])
                self.assertTrue(balanced(full), full)                    # the full equation is right; it is only not the net one
        for eq, *_ in chem_gen.STOICH + chem_gen.BOND_RX + chem_gen.FORMATION:
            self.assertTrue(balanced(re.sub(r"\((s|l|g|aq)\)", "", eq)), eq)


if __name__ == "__main__":
    unittest.main()
