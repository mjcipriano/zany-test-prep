"""AP Chemistry: question families for topics of the course description that had few or none.

Topic codes are those of the AP Chemistry Course and Exam Description (Fall 2024); the list with
its question counts is ``content/coverage/apchem.json``. The hand-written sets for the other thin
topics are in ``topics_apchem_sets.py``. ``tools/tests/test_chem_families.py`` works every answer
out again from the printed question.

Substances called A, X or HA are invented, and so are their data. Real values (atomic masses and
radii, electrode potentials, the ion product of water) come from the pages listed in
``docs/fact-checks/v321-apchem.md``.
"""
from __future__ import annotations

import math

from . import figures as F
from .ap_core import Degenerate, dec, sup, table
from .ap_data import ask as _ask


# =================================================================== shared parts

def ask(rng, prompt, right, wrong, why, stim=None, **kw):
    kw.setdefault("rank", False)
    return _ask(rng, prompt, right, wrong, why, stim, tags=["chemistry"], tag="data-question" if stim else "reasoning",
                qtype="data_interpretation" if stim else "multiple_choice", **kw)


def num(rng, prompt, val, wrong, why, stim=None, f=str, gap=0.03, **kw):
    """A numeric answer. Wrong answers too close to it or to one another are dropped; the three shown are
    picked so that the right one is as often the smallest or the largest as in between."""
    kept, vals = [], [val]
    for v, note in wrong:
        if v is None or any(abs(v - u) <= gap * max(abs(v), abs(u)) for u in vals) or f(v) in {f(val), *(o for o, _ in kept)}:
            continue
        vals.append(v)
        kept.append((f(v), note))
    pairs = list(zip(kept, vals[1:]))
    below, above = [p for p, v in pairs if v < val], [p for p, v in pairs if v > val]
    ks = [k for k in range(4) if k <= len(below) and 3 - k <= len(above)]
    if not ks:
        raise Degenerate("too few wrong answers")
    want = rng.choice((0, 0, 1, 2, 3, 3))
    k = min(ks, key=lambda k: (abs(k - want), k))
    return ask(rng, prompt, f(val), below[:k] + above[:3 - k], why, stim, **kw)


def grid(rng, prompt, verdicts, reasons, note_v, note_r, why, stim=None, join=", because ", **kw):
    """Two verdicts by two reasons, the right one of each first."""
    (a, x), (b, y) = verdicts, reasons
    return ask(rng, prompt, f"{a}{join}{b}", [(f"{x}{join}{b}", note_v), (f"{a}{join}{y}", note_r), (f"{x}{join}{y}", f"{note_v} {note_r}")], why, stim, **kw)


def co(n):
    return "" if n == 1 else str(n)


def ion(symbol, charge):
    n = abs(charge)
    return f"{symbol}{sup(n) if n > 1 else ''}{'⁺' if charge > 0 else '⁻'}"


def neg(s):
    return str(s).replace("-", "−")


# =================================================================== 1.4 Composition of mixtures

AM = {"H": 1.0, "Li": 6.9, "C": 12.0, "O": 16.0, "Na": 23.0, "Mg": 24.3, "S": 32.1, "Cl": 35.5, "K": 39.1, "Ca": 40.1, "Fe": 55.8, "Cu": 63.5, "Zn": 65.4, "Br": 79.9, "Rb": 85.5}
# (compound, element measured, its name, atoms of it, molar mass)
PURE = [("NaCl", "Cl", "chlorine", 1, AM["Na"] + AM["Cl"]), ("CaCO₃", "Ca", "calcium", 1, AM["Ca"] + AM["C"] + 3 * AM["O"]), ("CuO", "Cu", "copper", 1, AM["Cu"] + AM["O"]),
        ("Fe₂O₃", "Fe", "iron", 2, 2 * AM["Fe"] + 3 * AM["O"]), ("MgO", "Mg", "magnesium", 1, AM["Mg"] + AM["O"]), ("KBr", "Br", "bromine", 1, AM["K"] + AM["Br"]), ("ZnO", "Zn", "zinc", 1, AM["Zn"] + AM["O"])]
CHLORIDES = [("LiCl", AM["Li"], 1), ("NaCl", AM["Na"], 1), ("KCl", AM["K"], 1), ("RbCl", AM["Rb"], 1), ("MgCl₂", AM["Mg"], 2), ("CaCl₂", AM["Ca"], 2)]


def sample_purity(rng, d):
    """What an elemental analysis says about a mixture (1.4)."""
    if d == "hard":
        # A sample sold as one chloride has too much or too little chlorine: which second chloride explains it?
        rows = [(n, m + 35.5 * k, 35.5 * k) for n, m, k in CHLORIDES]
        share = {n: 100 * c / m for n, m, c in rows}
        name = rng.choice(["NaCl", "KCl", "CaCl₂", "RbCl", "MgCl₂"])
        high = rng.random() < 0.5
        fits = [n for n in share if n != name and (share[n] > share[name]) == high]
        off = [n for n in share if n != name and (share[n] > share[name]) != high]
        if not fits or len(off) < 3:
            raise Degenerate
        right = rng.choice(fits)
        found = share[name] + (share[right] - share[name]) * rng.choice([0.15, 0.2, 0.3])
        shown = sorted([right, *rng.sample(off, 3)], key=[r[0] for r in rows].index)
        if abs(found - share[name]) < 0.7:
            raise Degenerate
        stim = table("Mass of one mole of four chlorides, and of the Cl in it (g)", ["Compound", "One mole", "Cl in it"], [[n, f"{m:.1f}", f"{c:.1f}"] for n, m, c in rows if n in shown])
        return ask(rng, f"Pure {name} is {share[name]:.1f}% chlorine by mass. A sample sold as {name} is found to be {found:.1f}% chlorine. It is mixed with one of the compounds in the table. Which one could it be?", right,
                   [(n, f"{n} is {share[n]:.1f}% chlorine, so mixing it in would make the percent {'fall' if high else 'rise'}.") for n in shown if n != right],
                   f"The percent of chlorine in a mixture lies between those of its two parts. The sample has {'more' if high else 'less'} than {share[name]:.1f}%, so the other compound must be {'richer' if high else 'poorer'} in chlorine: {right} is {share[right]:.1f}%.", stim)
    c, el, name, k, M = rng.choice(PURE)
    pct = 100 * k * AM[el] / M
    if d == "easy":
        vals = [pct, pct - rng.uniform(3, 8), pct - rng.uniform(10, 18), pct + rng.uniform(3, 9)]
        order = rng.sample(range(4), 4)
        stim = table(f"Elemental analysis of four samples said to be {c}", ["Sample", f"{name.capitalize()} (% by mass)"], [[i + 1, f"{vals[j]:.1f}"] for i, j in enumerate(order)])
        L = {j: f"Sample {i + 1}" for i, j in enumerate(order)}
        gives = f"One mole of {c} has a mass of {M:.1f} g and holds {k * AM[el]:.1f} g of {name}."
        return ask(rng, f"{gives} Which sample could be pure {c}?", L[0],
                   [(L[j], f"Pure {c} is {pct:.1f}% {name}. This sample has {'more' if vals[j] > pct else 'less'}, so it holds something {'richer' if vals[j] > pct else 'poorer'} in {name} as well.") for j in (1, 2, 3)],
                   f"By the law of definite proportions every pure sample of {c} has the same percent of {name}: {k * AM[el]:.1f} ÷ {M:.1f} = {pct:.1f}%.", stim)
    p = rng.choice([25, 40, 50, 60, 75, 80, 90])
    tot = rng.choice([5.00, 8.00, 10.00, 20.00])
    m = round(tot * p / 100 * k * AM[el] / M, 2)
    all_ = m * M / (k * AM[el])                             # worked from the figures as printed
    f = lambda v: f"{v:.0f}%"
    return num(rng, f"A {tot:.2f} g mixture of {c} and sand contains {m:.2f} g of {name}. There is no {name} in sand. What percent of the mixture, by mass, is {c}? (Molar masses: {c} {M:.1f} g/mol, {el} {AM[el]:.1f} g/mol)",
               p, [(100 - p, "That is the percent of sand."), (100 * m / tot, f"That is the percent of {name} alone. The rest of the {c} counts too."), (pct, f"That is the percent of {name} in pure {c}."),
                   (100 * m / tot * AM[el] / M, f"Divide the mass of {name} by its share of {c}; do not multiply."), (100 * m * M / (AM[el] * tot) if k > 1 else None, f"Each formula unit of {c} holds {k} atoms of {el}.")],
               f"{M:.1f} g of {c} holds {k * AM[el]:.1f} g of {name}, so there are {m:.2f} × {M:.1f} ÷ {k * AM[el]:.1f} = {all_:.2f} g of {c}. That is {all_:.2f} ÷ {tot:.2f} = {p}% of the mixture.", None, f, gap=0.06)


# =================================================================== 2.4 Alloys

# Radii in pm: metals from metallic radii, small atoms from covalent radii.
RADII = {"iron": 126, "copper": 128, "nickel": 124, "zinc": 134, "silver": 144, "gold": 144, "aluminum": 143, "magnesium": 160, "platinum": 139, "chromium": 128, "titanium": 147, "potassium": 227, "sodium": 186}
SMALL = {"carbon": 76, "nitrogen": 71, "boron": 84, "hydrogen": 31}


def _like(host):
    """Metals whose atoms are close in size to the host's. Magnesium is left out for titanium: the two hardly mix."""
    return [m for m, r in RADII.items() if m != host and abs(r - RADII[host]) <= 0.09 * RADII[host] and (host, m) != ("titanium", "magnesium")]


def _lattice(kind, seed_rng):
    """A 6 by 4 sheet of metal atoms with 4 atoms of a second element: in the gaps, or in place of host atoms."""
    R, step, x0, y0 = 13, 27, 68, 22
    cells = [(c, r) for r in range(4) for c in range(6)]
    els = []
    if kind == "interstitial":
        gaps = seed_rng.sample([(c, r) for r in range(3) for c in range(5)], 4)
        els += [F.circle(x0 + c * step, y0 + r * step, R) for c, r in cells]
        els += [F.circle(x0 + (c + 0.5) * step, y0 + (r + 0.5) * step, 4.5, fill="ink", solid=True) for c, r in gaps]
    else:
        put = set(seed_rng.sample(cells, 5))
        els += [F.circle(x0 + c * step, y0 + r * step, R, **({"fill": "ink", "solid": True} if (c, r) in put else {})) for c, r in cells]
    return els, 128


def alloys(rng, d):
    """Interstitial and substitutional alloys (2.4)."""
    if d == "easy":
        host = rng.choice(["iron", "copper", "nickel", "titanium"])
        inter = rng.random() < 0.5
        close = _like(host)
        far = [m for m, r in RADII.items() if r >= 1.3 * RADII[host]]
        if inter:
            right, others = rng.choice(["carbon", "nitrogen", "boron"]), rng.sample(close, 2) + rng.sample([*far, *[m for m in RADII if m != host and m not in close and m not in far]], 1)
        else:
            if not close or len(far) < 1:
                raise Degenerate
            right, others = rng.choice(close), [rng.choice(["carbon", "nitrogen", "boron"]), "hydrogen", rng.choice(far)]
        size = {**RADII, **SMALL}
        shown = sorted([right, *others])
        stim = table("Atomic radii", ["Element", "Radius (pm)"], [[f"{host.capitalize()} (host)", size[host]], *[[e.capitalize(), size[e]] for e in shown]])
        kind = "an interstitial" if inter else "a substitutional"
        note = lambda e: (f"At {size[e]} pm its atoms are {'about as large as' if e in close else 'larger than'} those of {host}, so they cannot fit into the gaps." if inter else
                          f"At {size[e]} pm its atoms are far {'smaller' if size[e] < size[host] else 'larger'} than those of {host}, so they cannot take their places.")
        return ask(rng, f"Which element in the table is most likely to form {kind} alloy with {host}?", right.capitalize(), [(e.capitalize(), note(e)) for e in others],
                   (f"In an interstitial alloy small atoms sit in the gaps between the host atoms. {right.capitalize()} atoms, at {size[right]} pm, are much smaller than {host} atoms." if inter else
                    f"In a substitutional alloy atoms of about the same size take the places of some host atoms. {right.capitalize()}, at {size[right]} pm, is close to {host}, at {size[host]} pm."), stim)
    kind = rng.choice(["interstitial", "substitutional"])
    els, h = _lattice(kind, rng)
    size = "small filled circles in the gaps between the open ones" if kind == "interstitial" else "filled circles of the same size in place of some open ones"
    stim = F.stimulus(F.diagram(els, height=h, caption="Atoms in one layer of an alloy", alt=f"Rows of large open circles, with {size}."))
    if d == "medium":
        inter = kind == "interstitial"
        if rng.random() < 0.7:
            # name the second element from its size
            host = rng.choice(["iron", "copper", "nickel", "titanium", "silver", "gold", "platinum"])
            R = RADII[host]
            close = _like(host)
            far = [m for m, r in RADII.items() if r >= 1.25 * R]
            small = ["carbon", "nitrogen", "boron"]
            right, others = (rng.choice(small), rng.sample(close, 2) + [rng.choice(far)]) if inter else (rng.choice(close), rng.sample(small, 2) + [rng.choice(far)])
            size = {**RADII, **SMALL}
            say = lambda e: f"{e.capitalize()}, {size[e]} pm"
            note = lambda e: (f"The filled circles are {'small and lie in the gaps' if inter else 'as large as the open ones and take their places'}. {e.capitalize()} atoms are "
                              + (f"about as large as {host} atoms." if e in close else f"much {'smaller' if size[e] < R else 'larger'} than {host} atoms."))
            return ask(rng, f"The open circles in the drawing are {host} atoms, with a radius of {R} pm. Which element could the filled circles be?", say(right), [(say(e), note(e)) for e in others],
                       (f"The filled circles are small and lie in the gaps, as in an interstitial alloy. Only {right} has atoms that small." if inter else
                        f"The filled circles are about as large as the open ones and take their places, as in a substitutional alloy. {right.capitalize()} atoms are close in size to {host} atoms."), stim)
        ex = ("steel, iron with a little carbon", "brass, copper with zinc") if inter else ("brass, copper with zinc", "steel, iron with a little carbon")
        return grid(rng, "The drawing shows the atoms in one layer of an alloy. What kind of alloy is it, and which alloy could it be?",
                    ("Interstitial", "Substitutional") if inter else ("Substitutional", "Interstitial"), ex,
                    "In the drawing the atoms of the second element " + ("lie in the gaps between the others." if inter else "take the places of some of the others."),
                    ("Zinc atoms are about as large as copper atoms, so they cannot sit in gaps." if inter else "Carbon atoms are much smaller than iron atoms, so they would sit in the gaps."),
                    ("The second element's atoms are small and fill gaps: an interstitial alloy. Carbon atoms are small enough to do that in iron." if inter else
                     "The second element's atoms are as large as the others and replace some of them: a substitutional alloy. Zinc and copper atoms are close in size."), stim, join="; ")
    inter = kind == "interstitial"
    q = rng.choice(["hard", "conduct"])
    if q == "hard":
        return ask(rng, "The drawing shows the atoms in one layer of an alloy. Why is it harder to bend than the pure host metal?",
                   "The added atoms make it harder for layers of atoms to slide past one another",
                   [("The added atoms form covalent bonds with the host, which turns it into a network solid", "The bonding stays metallic: all of the valence electrons are shared by the whole piece."),
                    ("The added atoms take up the delocalized electrons, so the metal ions repel one another", "The delocalized electrons are still there; the alloy conducts electricity."),
                    ("The added atoms make the alloy more dense, and a denser metal is a harder one", "Density does not decide hardness: lead is dense and soft.")],
                   ("The atoms in the gaps" if inter else "The added atoms are not quite like the host's, so they") + " disturb the regular layers, and the layers cannot slide as easily. The sea of electrons is still there.", stim)
    return grid(rng, "The drawing shows the atoms in one layer of an alloy of two elements. Would a wire made of it conduct electricity?", ("Yes", "No"),
                ("its valence electrons are still free to move", f"the added atoms {'fill the gaps the electrons moved through' if inter else 'break up the rows that the electrons moved along'}"),
                "Alloys conduct: steel and brass both do.", "Electrons are spread over the whole metal. They do not need open gaps or straight rows of atoms.",
                "An alloy has metallic bonding. Its valence electrons are delocalized, so they can carry a current.", stim)


# =================================================================== 2.5 Lewis diagrams

DOT = 2.0


def _pair(x, y, side):
    """A lone pair beside an atom at (x, y)."""
    dx, dy = {"n": (0, -13), "s": (0, 13), "e": (13, 0), "w": (-13, 0)}[side]
    a, b = ((-3.6, 0), (3.6, 0)) if dy else ((0, -3.6), (0, 3.6))
    return F.dots([(x + dx + a[0], y + dy + a[1]), (x + dx + b[0], y + dy + b[1])], r=DOT, fill="ink")


def _bond(p, q, order):
    """One, two or three parallel lines between two atoms."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    n = math.hypot(dx, dy)
    ux, uy = dx / n, dy / n
    out = []
    for k in {1: (0,), 2: (-2.6, 2.6), 3: (-4.6, 0, 4.6)}[order]:
        ox, oy = -uy * k, ux * k
        out.append(F.segment((round(p[0] + ux * 13 + ox, 1), round(p[1] + uy * 13 + oy, 1)), (round(q[0] - ux * 13 + ox, 1), round(q[1] - uy * 13 + oy, 1))))
    return out


S = 46                                                   # distance between bonded atoms
# name: (atoms with positions and lone pairs, bonds (i, j, order), valence electrons, words)
LEWIS = {
    "CO₂": ([("O", 104, 40, "ns"), ("C", 150, 40, ""), ("O", 196, 40, "ns")], [(0, 1, 2), (1, 2, 2)], 16),
    "N₂": ([("N", 127, 40, "w"), ("N", 173, 40, "e")], [(0, 1, 3)], 10),
    "O₂": ([("O", 127, 40, "ns"), ("O", 173, 40, "ns")], [(0, 1, 2)], 12),
    "HCN": ([("H", 104, 40, ""), ("C", 150, 40, ""), ("N", 196, 40, "e")], [(0, 1, 1), (1, 2, 3)], 10),
    "NH₃": ([("N", 150, 34, "n"), ("H", 104, 34, ""), ("H", 196, 34, ""), ("H", 150, 80, "")], [(0, 1, 1), (0, 2, 1), (0, 3, 1)], 8),
    "H₂O": ([("O", 150, 40, "ns"), ("H", 104, 40, ""), ("H", 196, 40, "")], [(0, 1, 1), (0, 2, 1)], 8),
    "CH₂O": ([("C", 150, 40, ""), ("O", 196, 40, "ns"), ("H", 104, 40, ""), ("H", 150, 86, "")], [(0, 1, 2), (0, 2, 1), (0, 3, 1)], 12),
    "NF₃": ([("N", 150, 34, "n"), ("F", 104, 34, "nsw"), ("F", 196, 34, "nse"), ("F", 150, 80, "sew")], [(0, 1, 1), (0, 2, 1), (0, 3, 1)], 26),
    "PCl₃": ([("P", 150, 34, "n"), ("Cl", 102, 34, "nsw"), ("Cl", 198, 34, "nse"), ("Cl", 150, 80, "sew")], [(0, 1, 1), (0, 2, 1), (0, 3, 1)], 26),
    "OF₂": ([("O", 150, 40, "ns"), ("F", 104, 40, "nsw"), ("F", 196, 40, "nse")], [(0, 1, 1), (0, 2, 1)], 20),
    "HF": ([("H", 127, 40, ""), ("F", 173, 40, "nse")], [(0, 1, 1)], 8),
    "Cl₂": ([("Cl", 126, 40, "nsw"), ("Cl", 174, 40, "nse")], [(0, 1, 1)], 14),
    "H₂S": ([("S", 150, 40, "ns"), ("H", 104, 40, ""), ("H", 196, 40, "")], [(0, 1, 1), (0, 2, 1)], 8),
}
ORDER = {1: "a single bond", 2: "a double bond", 3: "a triple bond"}


def _draw(atoms, bonds, caption="Lewis diagram", hide=None):
    els = []
    for i, j, k in bonds:
        els += _bond(atoms[i][1:3], atoms[j][1:3], k)
    for s, x, y, lone in atoms:
        els.append(F.text(x, y, hide.get(s, s) if hide else s, size="l", weight="bold"))
        els += [_pair(x, y, side) for side in lone]
    words = lambda i: (hide.get(atoms[i][0], atoms[i][0]) if hide else atoms[i][0])
    said = [f"{words(i)} and {words(j)} are joined by {ORDER[k]}" for i, j, k in bonds]
    said += [f"{words(i)} has {len(a[3])} lone pair{'s' if len(a[3]) != 1 else ''}" for i, a in enumerate(atoms) if a[0] != "H"]
    return F.stimulus(F.diagram(els, height=max(a[2] for a in atoms) + 24, caption=caption, alt="; ".join(said) + "."))


def _electrons(atoms, bonds):
    return 2 * sum(k for *_, k in bonds) + 2 * sum(len(a[3]) for a in atoms)


GROUP_E = {"H": 1, "C": 4, "N": 5, "O": 6, "F": 7, "P": 5, "S": 6, "Cl": 7}


def lewis_drawings(rng, d):
    """Reading, completing and correcting a Lewis diagram (2.5)."""
    if d == "easy":
        # The central atom is hidden: which second-period element is it?
        name = rng.choice(["NH₃", "H₂O", "CO₂", "CH₂O", "NF₃", "OF₂", "HCN"])
        atoms, bonds, _ = LEWIS[name]
        mid = 1 if name in ("CO₂", "HCN") else 0
        el = atoms[mid][0]
        shown = [("X" if i == mid else s, x, y, lone) for i, (s, x, y, lone) in enumerate(atoms)]
        stim = _draw(shown, bonds)
        lone = len(atoms[mid][3])
        shared = sum(k for i, j, k in bonds if mid in (i, j))
        own = {"B": 3, "C": 4, "N": 5, "O": 6, "F": 7}
        return ask(rng, "The diagram shows every valence electron of a neutral molecule. X is an element of the second period. Which element is X?", {"C": "Carbon", "N": "Nitrogen", "O": "Oxygen"}[el],
                   [({"B": "Boron", "C": "Carbon", "N": "Nitrogen", "O": "Oxygen", "F": "Fluorine"}[e], f"A neutral {dict(B='boron', C='carbon', N='nitrogen', O='oxygen', F='fluorine')[e]} atom has {v} valence electrons. X has {own[el]} of its own here.") for e, v in own.items() if e != el],
                   f"X brings one electron to each of its {shared} bonds{f' and owns the {2 * lone} in its lone pair' + ('s' if lone > 1 else '') if lone else ''}: {shared + 2 * lone} valence electrons.", stim)
    name = rng.choice(list(LEWIS))
    atoms, bonds, total = LEWIS[name]
    calc = {}
    for s, *_ in atoms:
        calc[s] = calc.get(s, 0) + 1
    count = " + ".join(f"{f'{n} × ' if n > 1 else ''}{GROUP_E[s]}" for s, n in calc.items())
    if d == "medium":
        in_bonds = 2 * sum(k for *_, k in bonds)
        pairs = (total - in_bonds) // 2
        stim = _draw([(s, x, y, "") for s, x, y, _ in atoms], bonds, f"Unfinished Lewis diagram of {name}")
        f = lambda v: f"{v:.0f}"
        return num(rng, f"The diagram shows all of the bonds in {name} but none of the lone pairs. How many lone pairs must be added to finish it?", pairs,
                   [(total - in_bonds, "That is the number of electrons left. Two make a pair."), (total // 2, "That counts the shared pairs as well."), (pairs + 1, f"That would put {in_bonds + 2 * pairs + 2} electrons in the diagram, and the atoms bring only {total}."),
                    (pairs - 1 if pairs > 1 else None, f"That would leave the diagram with {in_bonds + 2 * pairs - 2} electrons, and the atoms bring {total}."), (pairs + 2, f"That would put {in_bonds + 2 * pairs + 4} electrons in the diagram, and the atoms bring only {total}."),
                    (pairs - 2 if pairs > 2 else None, f"That would leave the diagram with {in_bonds + 2 * pairs - 4} electrons, and the atoms bring {total}.")],
                   f"The atoms bring {count} = {total} valence electrons. The bonds use {in_bonds}, which leaves {total - in_bonds}, or {pairs} pair{'s' if pairs > 1 else ''}.", stim, f, gap=0.0)
    # hard: one fault has been planted
    fault = rng.choice(["missing", "extra", "bond"])
    new_atoms, new_bonds = [list(a) for a in atoms], [list(b) for b in bonds]
    heavy = [i for i, a in enumerate(atoms) if a[0] != "H"]
    if fault == "missing":
        i = rng.choice([i for i in heavy if atoms[i][3]])           # every molecule in the list has a lone pair
        new_atoms[i][3] = atoms[i][3][1:]
    elif fault == "extra":
        spots = [i for i in heavy if len(atoms[i][3]) < 3]
        if not spots:
            raise Degenerate
        i = rng.choice(spots)
        used = {("e" if atoms[b if a == i else a][1] > atoms[i][1] else "w" if atoms[b if a == i else a][1] < atoms[i][1] else "s" if atoms[b if a == i else a][2] > atoms[i][2] else "n") for a, b, _ in bonds if i in (a, b)}
        free = [s for s in "nsew" if s not in used and s not in atoms[i][3]]
        if not free or (atoms[i][2] <= 20 and free[0] == "n"):
            raise Degenerate
        new_atoms[i][3] = atoms[i][3] + free[0]
    else:
        multi = [k for k, b in enumerate(bonds) if b[2] > 1]
        if not multi:
            raise Degenerate
        k = rng.choice(multi)
        i = bonds[k][0] if atoms[bonds[k][0]][0] in ("C", "N") else bonds[k][1]
        new_bonds[k][2] -= 1
    shown = _electrons(new_atoms, new_bonds)
    octet = lambda j: 2 * len(new_atoms[j][3]) + 2 * sum(b[2] for b in new_bonds if j in b[:2])
    stim = _draw([tuple(a) for a in new_atoms], [tuple(b) for b in new_bonds], f"A student's Lewis diagram of {name}")
    el = {"C": "carbon", "N": "nitrogen", "O": "oxygen", "F": "fluorine", "P": "phosphorus", "S": "sulfur", "Cl": "chlorine"}
    ups, downs = total + 2, total - 2
    nb, nl = sum(b[2] for b in new_bonds), sum(len(a[3]) for a in new_atoms)
    shared_words, lone_words = f"{nb} shared pair{'s' if nb > 1 else ''}", f"{nl} lone pair{'s' if nl != 1 else ''}"
    right = f"It shows {shown} valence electrons, and {name} has {total}"
    wrong = [(f"It shows {downs if shown == ups else ups} valence electrons, and {name} has {total}", f"Count again: {shared_words} and {lone_words} make {shown} electrons."),
             (f"It shows {shown} valence electrons, and {name} has {shown + 2 if shown == ups else shown - 2}", f"{name} has {count} = {total} valence electrons."),
             (f"It shows the {total} valence electrons of {name}, but in the wrong places", f"It does not: {shared_words} and {lone_words} make {shown} electrons.")]
    bad = [j for j in heavy if octet(j) != 8]
    names = [el[new_atoms[j][0]] for j in bad]
    say = (f"both {names[0]} atoms have {octet(bad[0])} electrons around them" if len(bad) == 2 and names[0] == names[1] else
           " and ".join(f"{'the' if sum(a[0] == new_atoms[j][0] for a in atoms) == 1 else 'one'} {n} atom has {octet(j)}{' electrons around it' if k == 0 else ''}" for k, (n, j) in enumerate(zip(names, bad))))
    return ask(rng, f"A student drew this Lewis diagram for {name}. What is wrong with it?", right, wrong,
               f"The atoms bring {count} = {total} valence electrons, and the drawing holds {shown}. As a result {say} instead of 8.", stim)


# =================================================================== 3.8 Particle pictures of solutions

SALTS = [("NaCl", "Na⁺", "Cl⁻", 1, 1), ("KNO₃", "K⁺", "NO₃⁻", 1, 1), ("MgCl₂", "Mg²⁺", "Cl⁻", 1, 2), ("CaBr₂", "Ca²⁺", "Br⁻", 1, 2), ("Na₂SO₄", "Na⁺", "SO₄²⁻", 2, 1), ("K₂CO₃", "K⁺", "CO₃²⁻", 2, 1), ("AlCl₃", "Al³⁺", "Cl⁻", 1, 3), ("K₃PO₄", "K⁺", "PO₄³⁻", 3, 1), ("CaCl₂", "Ca²⁺", "Cl⁻", 1, 2), ("LiBr", "Li⁺", "Br⁻", 1, 1)]


def solution_boxes(rng, d):
    """Drawings of the solute particles in equal volumes of solution (3.8)."""
    if d == "easy":
        by = {}
        for s in SALTS:
            by.setdefault((s[3], s[4]), []).append(s)
        kinds = rng.sample(list(by), 4)
        a, b = kinds[0]
        k = rng.choice([2, 3])
        if a * k + b * k > 12:
            raise Degenerate
        right = rng.choice(by[kinds[0]])
        stim = F.stimulus(F.particles([("Solution", {"Positive ion": a * k, "Negative ion": b * k})], seed=rng.randrange(1000)))
        pick = [rng.choice(by[x]) for x in kinds[1:]]
        ratio = lambda c, n: f"{c} positive for each {'' if n == 1 else str(n) + ' '}negative" if n == 1 or c == 1 else f"{c} to {n}"
        say = lambda s: f"{s[0]} gives {s[3]} positive ion{'s' if s[3] > 1 else ''} for every {s[4]} negative."
        return ask(rng, "The box shows the ions in a small volume of a solution of one salt. The water molecules are left out. Which salt could it be?", right[0], [(s[0], f"{say(s)} The box holds {a * k} positive and {b * k} negative ions.") for s in pick],
                   f"The box holds {a * k} positive and {b * k} negative ions, a ratio of {a} to {b}. {say(right)}", stim)
    if d == "medium":
        n = rng.choice([6, 8, 10, 12])
        way = rng.choice(["water", "evaporate", "pour"])
        stim = F.stimulus(F.particles([("Before", {"Glucose molecule": n})], seed=rng.randrange(1000)))
        f = lambda v: "1 molecule" if v == 1 else f"{v:.0f} molecules"
        if way == "water":
            k = rng.choice([2] if n in (10, 8) else [2, 3] if n in (6, 12) else [2])
            val, what = n / k, f"Water is added until the volume of the solution is {'twice' if k == 2 else 'three times'} as large."
            why = f"The same molecules are spread through {k} times the volume, so an equal box holds {n} ÷ {k} = {n // k}."
            wrong = [(n, "The number in the whole solution is the same, but each part of it now holds fewer."), (n * k, "Adding water spreads the molecules out."), (n - k, "The volume is multiplied, so divide the number of molecules."), (n / k + 1, f"{n} ÷ {k} is {n // k}."), (n / k / 2, f"The volume grew by a factor of {k} only.")]
        elif way == "evaporate":
            val, what = n * 2, "Water is allowed to evaporate until half of the volume is left."
            why = f"The glucose stays behind in half of the volume, so an equal box holds twice as many: {n * 2}."
            wrong = [(n, "The molecules are now crowded into half the volume."), (n / 2, "Water leaves, not glucose, so the solution becomes more concentrated."), (n * 2 - 2, f"Twice {n} is {2 * n}."), (n * 3, "The volume fell to one half, so the concentration doubles."), (n + 2, "The number in a box is multiplied by 2, not increased by 2.")]
        else:
            val, what = n, "Half of the solution is poured away."
            why = "The solution that is left has the same concentration, so an equal box still holds the same number."
            wrong = [(n / 2, "There is less solution, but it is just as concentrated."), (n * 2, "Pouring away solution removes water and glucose together."), (n - 2, "The molecules are spread evenly, so an equal volume of what is left holds as many as before."), (n + 2, "Nothing has made the solution more concentrated.")]
        return num(rng, f"The box shows the glucose molecules in a very small volume of a solution. The water is left out. {what} How many glucose molecules should a box of the same size now hold, on average?", val, wrong, why, stim, f, gap=0.0)
    # hard: two solutions of different salts in equal volumes, compared as concentrations
    pairs = [(s, t, j, k) for s in SALTS for t in SALTS for j in (1, 2, 3) for k in (1, 2, 3)
             if s[3] != s[4] and t[3] != t[4] and j != k and not {s[1], s[2]} & {t[1], t[2]} and max((s[3] + s[4]) * j, (t[3] + t[4]) * k) <= 12 and (s[3] + s[4]) * j != (t[3] + t[4]) * k]
    (s1, c1, a1, p1, n1), (s2, c2, a2, p2, n2), k1, k2 = rng.choice(pairs)
    stim = F.stimulus(F.particles([("Solution 1", {plain(c1): p1 * k1, plain(a1): n1 * k1}), ("Solution 2", {plain(c2): p2 * k2, plain(a2): n2 * k2})], seed=rng.randrange(1000)))
    hi, lo, kh, kl = ("Solution 1", "Solution 2", k1, k2) if k1 > k2 else ("Solution 2", "Solution 1", k2, k1)
    r = kh / kl
    t = lambda v: {2.0: "twice", 3.0: "three times", 1.5: "1.5 times"}.get(v, f"{dec(v, 1)} times")
    ions = {"Solution 1": (p1 + n1) * k1, "Solution 2": (p2 + n2) * k2}
    many, few = max(ions, key=ions.get), min(ions, key=ions.get)
    q = ions[many] / ions[few]
    return ask(rng, f"The boxes show the ions in equal volumes of solutions of {s1} and {s2}. The water is left out. How do the molarities of the two salts compare?", f"{hi} has {t(r)} the molarity of {lo}",
               [(f"{lo} has {t(r)} the molarity of {hi}", f"Count formula units: {k1} of {s1} in solution 1 and {k2} of {s2} in solution 2."), (f"{many} has {t(q)} the molarity of {few}", "That compares the numbers of ions. The molarity of a salt counts formula units."),
                (f"The two solutions have the same molarity", f"The volumes are equal, but Solution 1 holds {k1} of {s1} and Solution 2 holds {k2} of {s2}."), (f"{few} has {t(q)} the molarity of {many}", "That compares the numbers of ions, and the wrong way round.")],
               f"Solution 1 holds {p1 * k1} {c1} and {n1 * k1} {a1}, which is {k1} formula unit{'s' if k1 > 1 else ''} of {s1}. Solution 2 holds {p2 * k2} {c2} and {n2 * k2} {a2}, which is {k2} of {s2}. In equal volumes that is a ratio of {kh} to {kl}.", stim)


def plain(s):
    """An ion's name for a label inside a figure, where small raised digits do not show in the previews."""
    return s.translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")).replace("²⁺", " 2+").replace("³⁺", " 3+").replace("²⁻", " 2-").replace("³⁻", " 3-").replace("⁺", " +").replace("⁻", " -").replace("-", "−")


# =================================================================== 4.3 Particle pictures of reactions

RX = [("H₂", "O₂", "H₂O", 2, 1, 2), ("N₂", "H₂", "NH₃", 1, 3, 2), ("CO", "O₂", "CO₂", 2, 1, 2), ("NO", "O₂", "NO₂", 2, 1, 2), ("H₂", "Cl₂", "HCl", 1, 1, 2), ("SO₂", "O₂", "SO₃", 2, 1, 2), ("P₄", "Cl₂", "PCl₃", 1, 6, 4)]


def reaction_pictures(rng, d):
    """From drawings of the particles before and after to the balanced equation (4.3)."""
    A, B, P, a, b, p = rng.choice(RX[:6])
    k = rng.choice([2, 3])
    eqn = lambda x, y, z: f"{co(x)}{A} + {co(y)}{B} → {co(z)}{P}"
    if d == "easy":
        # complete reaction, no leftover: read the ratio
        if (a + b) * k > 12:
            raise Degenerate
        stim = F.stimulus(F.particles([("Before", {plain(A): a * k, plain(B): b * k}), ("After", {plain(P): p * k})], seed=rng.randrange(1000)))
        wrong = [(eqn(a * k, b * k, p * k), f"Those are the numbers in the boxes. Divide them all by {k} to get the smallest whole numbers."), (eqn(1, 1, 1), "That gives different numbers of atoms on the two sides."),
                 (eqn(b, a, p), f"The box holds {a * k} {A} and {b * k} {B}, not the other way round."), (eqn(a, b, a + b), f"Particles are not conserved; atoms are. The second box holds {p * k} {P}."), (eqn(a, b, 1), f"The box shows {p * k} {P} from {b * k} {B}." )]
        return ask(rng, "The boxes show a mixture before and after a complete reaction. Which equation, in the smallest whole numbers, do they show?", eqn(a, b, p), [w for w in wrong if w[0] != eqn(a, b, p)],
                   f"{a * k} {A} and {b * k} {B} became {p * k} {P}. Dividing by {k} gives {eqn(a, b, p)}, which has the same number of each kind of atom on both sides.", stim)
    xa, xb = rng.choice([(rng.choice([1, 2, 3]), 0), (0, rng.choice([1, 2, 3]))])
    na, nb = a * k + xa, b * k + xb
    if na + nb > 14:
        raise Degenerate
    if d == "medium":
        # leftover present: the equation leaves it out
        after = {plain(P): p * k, plain(A if xa else B): xa or xb}
        stim = F.stimulus(F.particles([("Before", {plain(A): na, plain(B): nb}), ("After", after)], seed=rng.randrange(1000)))
        left = A if xa else B
        g = math.gcd(math.gcd(na, nb), p * k)
        wrong = [(eqn(na // g, nb // g, p * k // g), f"That counts all of the {left}, but {xa or xb} of them did not react."), (eqn(b, a, p), f"{a * k} {A} were used up with {b * k} {B}, not the other way round."), (eqn(a, b, 1) if p != 1 else eqn(a, b, 2), f"The boxes show {p * k} {P} made from {a * k} {A} and {b * k} {B}."),
                 (eqn(1, 1, 1), "That gives different numbers of atoms on the two sides."), (eqn(a, b, a + b), f"Atoms are conserved, not particles: {p * k} {P} were made.")]
        return ask(rng, "The boxes show a mixture before and after the reaction has gone as far as it can. Which equation do they show?", eqn(a, b, p), [w for w in wrong if w[0] != eqn(a, b, p)],
                   f"{xa or xb} {left} {'is' if (xa or xb) == 1 else 'are'} still there at the end, so {a * k} {A} and {b * k} {B} reacted to make {p * k} {P}. Dividing by {k} gives {eqn(a, b, p)}.", stim)
    # hard: the box is a sample of a gas mixture; what must have been there, or what a second portion does
    after_p, more = p * k, rng.choice([1, 2])
    left, lim = (A, B) if xa else (B, A)
    cl, cm = (a, b) if xa else (b, a)
    x = xa or xb
    stim = F.stimulus(F.particles([("After", {plain(P): after_p, plain(left): x})], seed=rng.randrange(1000)))
    f = lambda v: f"{v:.0f}"
    total_left = x + cl * k
    if after_p + x > 14:
        raise Degenerate
    return num(rng, f"The box shows what is left when {A} and {B} have reacted as far as they can: {eqn(a, b, p)}. How many {left} molecules were there at the start?", total_left,
               [(x, "Those are the ones that did not react. Add the ones that did."), (cl * k, f"Those are the ones that reacted. The box still holds {x} more."), (after_p + x, f"One {P} does not always come from one {left}. Use the coefficients: {p} {P} come from {cl} {left}."), (cl * after_p + x, f"Making {after_p} {P} takes {cl * k} {left}: {cl} for every {p} {P}."),
                (cm * k, f"That is the number of {lim} molecules."), (total_left + 1, f"{after_p} {P} came from {cl * k} {left}, and {x} are left."), (total_left - 1, f"{after_p} {P} came from {cl * k} {left}, and {x} are left.")],
               f"The {after_p} {P} came from {after_p} × {cl}/{p} = {cl * k} {left}. Another {x} did not react, so there were {total_left} at the start.", stim, f, gap=0.0)


# =================================================================== 4.9 Redox equations from half-reactions

# (reduced form, oxidized form, electrons, E° of the reduction in volts)
METALS = [("Mg", "Mg²⁺", 2, -2.37), ("Al", "Al³⁺", 3, -1.66), ("Zn", "Zn²⁺", 2, -0.76), ("Fe", "Fe²⁺", 2, -0.44), ("Ni", "Ni²⁺", 2, -0.26), ("Pb", "Pb²⁺", 2, -0.13), ("Cu", "Cu²⁺", 2, 0.34), ("Ag", "Ag⁺", 1, 0.80), ("Au", "Au³⁺", 3, 1.52)]
# In acid: (ion, H⁺, electrons, product, coefficient of the product, H₂O)
ACID = [("MnO₄⁻", 8, 5, "Mn²⁺", 1, 4), ("Cr₂O₇²⁻", 14, 6, "Cr³⁺", 2, 7), ("H₂O₂", 2, 2, None, 0, 2), ("NO₃⁻", 4, 3, "NO", 1, 2)]
GIVERS = [("Fe²⁺", "Fe³⁺", 1), ("Sn²⁺", "Sn⁴⁺", 2), ("H₂C₂O₄", "CO₂", 2), ("I⁻", "I₂", 2)]


def _acid_text(o):
    ox, h, e, prod, c, w = o
    return f"{ox} + {co(h)}H⁺ + {co(e)}e⁻ → " + (f"{co(c)}{prod} + " if prod else "") + f"{co(w)}H₂O"


def half_reactions(rng, d):
    """Half-reactions and the balanced equations they add up to (4.9)."""
    if d == "easy":
        m, i, n, _ = rng.choice([x for x in METALS if x[2] > 1])
        ox = rng.random() < 0.5
        e = f"{n}e⁻"
        lose, bad_side, gain = f"{m} → {i} + {e}", f"{m} + {e} → {i}", f"{i} + {e} → {m}"
        name = {"Mg": "magnesium", "Al": "aluminum", "Zn": "zinc", "Fe": "iron", "Ni": "nickel", "Pb": "lead", "Cu": "copper", "Au": "gold"}[m]
        right = lose if ox else gain
        wrong = [(gain if ox else lose, f"Here {i if ox else m} {'gains electrons: that is reduction' if ox else 'loses electrons: that is oxidation'}."),
                 (bad_side if ox else f"{i} → {m} + {e}", f"The charge is {'−' + str(n) if ox else '+' + str(n)} on the left and {'+' + str(n) if ox else '−' + str(n)} on the right."),
                 (f"{m} → {i} + e⁻" if ox else f"{i} + e⁻ → {m}", f"The charge is {'0' if ox else '+' + str(n - 1)} on the left and {'+' + str(n - 1) if ox else '0'} on the right.")]
        return ask(rng, f"Which half-reaction shows the {'oxidation of ' + name + ' metal' if ox else 'reduction of ' + i + ' ions'}?", right, wrong,
                   f"{'Oxidation is a loss of electrons, so they are on the right' if ox else 'Reduction is a gain of electrons, so they are on the left'}. {n} electrons make the total charge the same on both sides.")
    if d == "medium":
        lo, hi = sorted(rng.sample(METALS, 2), key=lambda x: x[3])
        (m1, i1, n1, _), (m2, i2, n2, _) = lo, hi                # the first is oxidized
        if n1 == n2 or m2 == "Al":                                # aluminum is not deposited from water
            raise Degenerate
        L = n1 * n2 // math.gcd(n1, n2)
        a, b = L // n1, L // n2
        eq = lambda x, y, u=None, v=None: f"{co(x)}{m1} + {co(y)}{i2} → {co(u or x)}{i1} + {co(v or y)}{m2}"
        charge = lambda x, y: (y * n2, x * n1)
        wrong = [(eq(1, 1), f"Each {m1} gives up {n1} electron{'s' if n1 > 1 else ''} and each {i2} takes {n2}, so one to one does not balance the charge: +{n2} on the left, +{n1} on the right."),
                 (eq(b, a), f"The multipliers are switched. The charge is +{a * n2} on the left and +{b * n1} on the right."),
                 (f"{co(a)}{i1} + {co(b)}{m2} → {co(a)}{m1} + {co(b)}{i2}", f"That is the reverse reaction: here {m2} would be oxidized."),
                 (eq(a, b, 1, 1), "The numbers of atoms are not the same on the two sides.")]
        return ask(rng, f"{m1} metal reacts with {i2} ions. The half-reactions are {m1} → {i1} + {co(n1)}e⁻ and {i2} + {co(n2)}e⁻ → {m2}. What is the balanced equation for the reaction?", eq(a, b), wrong,
                   f"The electrons given up must equal the electrons taken. Multiply the first half-reaction by {a} and the second by {b}, so that {L} electrons cancel. The charge is then +{L} on both sides.")
    o, (g, gp, ge) = rng.choice(ACID), rng.choice(GIVERS)
    ox, h, e, prod, c, w = o
    if ox in ("NO₃⁻", "H₂O₂") and g not in ("Fe²⁺", "Sn²⁺"):
        raise Degenerate
    L = e * ge // math.gcd(e, ge)
    p, r = L // e, L // ge
    give = {"H₂C₂O₄": "H₂C₂O₄ → 2CO₂ + 2H⁺ + 2e⁻", "I⁻": "2I⁻ → I₂ + 2e⁻"}.get(g, f"{g} → {gp} + {co(ge)}e⁻")
    per = 2 if g == "I⁻" else 1
    what = "H⁺" if g != "H₂C₂O₄" and rng.random() < 0.5 else g
    val = p * h if what == "H⁺" else r * per
    f = lambda v: f"{v:.0f}"
    pool = [(h, "That is the number in one half-reaction. Multiply it by the same factor as the electrons."), (r * per, f"That is the coefficient of {g}."), (p * h * 2, "Use the smallest whole numbers."), (p, f"That is the coefficient of {ox}."), (p * w, "That is the coefficient of H₂O."), (L, "That is the number of electrons that cancel."), (h * r, f"The {ox} half-reaction is multiplied by {p}, not by {r}.")] if what == "H⁺" else \
           [(1 * per, f"One {g} gives up {ge if per == 1 else 1} electron{'s' if ge > 1 and per == 1 else ''}, and one {ox} takes {e}."), (e, f"That is the number of electrons one {ox} takes." if e != val else ""), (L, "That is the number of electrons that cancel."), (p * h, "That is the coefficient of H⁺."), (r * per * 2, "Use the smallest whole numbers."), (p, f"That is the coefficient of {ox}."), (r * per + 1, f"{r * per + 1} {g} would give up {(r * per + 1) * ge // per} electrons, and {p} {ox} can take {L}.")]
    return num(rng, f"In acid solution {ox} reacts with {g}. The half-reactions are {_acid_text(o)} and {give}. When the overall equation is balanced with the smallest whole numbers, what is the coefficient of {what}?", val, pool,
               f"To cancel {L} electrons, multiply the first half-reaction by {p} and the second by {r}. That gives {val} {what}.", None, f, gap=0.0)


# =================================================================== 5.4 Elementary reactions

STEPS = [("NO + O₃ → NO₂ + O₂", ["NO", "O₃"], ["NO₂", "O₂"]), ("Cl + O₃ → ClO + O₂", ["Cl", "O₃"], ["ClO", "O₂"]), ("2NO₂ → NO₃ + NO", ["NO₂", "NO₂"], ["NO₃", "NO"]), ("N₂O₄ → 2NO₂", ["N₂O₄"], ["NO₂", "NO₂"]), ("H + Br₂ → HBr + Br", ["H", "Br₂"], ["HBr", "Br"]),
         ("O₃ → O₂ + O", ["O₃"], ["O₂", "O"]), ("2HI → H₂ + I₂", ["HI", "HI"], ["H₂", "I₂"]), ("NO₃ + CO → NO₂ + CO₂", ["NO₃", "CO"], ["NO₂", "CO₂"]), ("CH₃ + Cl₂ → CH₃Cl + Cl", ["CH₃", "Cl₂"], ["CH₃Cl", "Cl"]), ("2ClO → Cl₂O₂", ["ClO", "ClO"], ["Cl₂O₂"])]


def _rate(side):
    out = ""
    for s in dict.fromkeys(side):
        n = side.count(s)
        out += f"[{s}]" + (sup(n) if n > 1 else "")
    return "rate = k" + out


def elementary_steps(rng, d):
    """The rate law of an elementary reaction follows from its equation (5.4)."""
    eq, left, right_side = rng.choice(STEPS)
    if d == "easy":
        right = _rate(left)
        one = f"rate = k[{left[0]}]" if len(left) > 1 else f"rate = k[{left[0]}]²"
        wrong = [(_rate(right_side), "The rate depends on how often the reactants meet, not on the products."), (one, f"{'Two particles collide in this step, so both count' if len(left) > 1 else 'Only one particle takes part in this step'}."),
                 (_rate(left) + " / " + _rate(right_side)[len("rate = k"):], "That looks like an equilibrium expression turned over. A rate law of one step has only its reactants."),
                 ("rate = k", "The step needs its reactants, so the rate rises with their concentrations.")]
        return ask(rng, f"Suppose that {eq} happens in one elementary step in the gas phase. What is the rate law of that step?", right, wrong,
                   f"In an elementary reaction the particles on the left {'meet in one collision' if len(left) > 1 else 'break up on their own'}, so each of them appears in the rate law with its coefficient as the exponent: {right}.")
    if d == "medium":
        kinds = list(dict.fromkeys(left))
        t = lambda v: {2: "twice", 3: "three times"}[v]
        k = rng.choice([2, 3])
        if len(kinds) == 2:
            how = rng.choice(["one", "both", "mixed"])
            x, y = rng.sample(kinds, 2)
            val, change = {"one": (k, f"[{x}] is made {t(k)} as large and [{y}] is kept the same"), "both": (k * k, f"[{x}] and [{y}] are both made {t(k)} as large"), "mixed": (k / 2 if k == 3 else 4 / 2, f"[{x}] is made {k if k == 3 else 4} times as large and [{y}] is cut in half")}[how]
        else:
            x = kinds[0]
            n = left.count(x)
            val, change = k ** n, f"[{x}] is made {t(k)} as large"
        f = lambda v: "It does not change" if v == 1 else f"It becomes {'half' if v == 0.5 else 'twice' if v == 2 else dec(v, 2) + ' times'} as large"
        pool = [(1, "The rate of a step depends on the concentrations of its reactants."), (k, f"Each reactant particle in the step counts: {_rate(left)}."), (k * k, f"Put the changes into {_rate(left)}."), (2 * k, "The factors are multiplied, not added."), (k ** 3, f"Only {len(left)} particle{'s take' if len(left) > 1 else ' takes'} part in the step."),
                (1 / k, "More of a reactant makes the step faster, not slower." if len(kinds) == 1 or how != "mixed" else f"Put the changes into {_rate(left)}."), (val * 2, f"Put the changes into {_rate(left)}."), (val / 2, f"Put the changes into {_rate(left)}."), (val + 1, f"Put the changes into {_rate(left)}; the factors are multiplied.")]
        return num(rng, f"Suppose that {eq} happens in one elementary step. At constant temperature {change}. How does the rate of the step change?", val, pool,
                   f"The rate law follows from the equation: {_rate(left)}. Putting in the changes multiplies the rate by {dec(val, 2)}.", None, f, gap=0.0)
    if rng.random() < 0.5:
        # which proposed step is least likely?
        three = rng.choice(["2NO + O₂ → 2NO₂", "2NO + H₂ → N₂O + H₂O", "2NO + Cl₂ → 2NOCl", "H₂ + 2ICl → I₂ + 2HCl", "2SO₂ + O₂ → 2SO₃"])
        others = rng.sample(STEPS, 3)
        return ask(rng, "Four reactions are proposed as elementary steps in the gas phase. Which one is the least likely to happen in a single step?", three,
                   [(e, f"This step needs only {'one particle' if len(l) == 1 else 'two particles to meet'}, which is common.") for e, l, _ in others],
                   f"{three} would need three particles to meet at the same moment with the right energy and orientation. Collisions of three particles are rare.")
    n = len(left)
    unit = {1: "s⁻¹", 2: "M⁻¹s⁻¹", 3: "M⁻²s⁻¹", 0: "M/s"}
    say = {1: "one particle takes part, so the step is first order", 2: "two particles meet, so the step is second order"}
    right = f"{unit[n]}, because {say[n]}"
    return ask(rng, f"Suppose that {eq} happens in one elementary step, and that its rate is measured in M/s. What are the units of its rate constant?", right,
               [(f"{unit[3 - n]}, because {say[3 - n]}", f"Count the particles on the left: there {'is one' if n == 1 else 'are two'}."),
                (f"{unit[3 - n]}, because {say[n]}", f"The order is right, but k = rate ÷ {'M' if n == 1 else 'M²'}, which has units of {unit[n]}."), (f"M/s, because every rate constant has the units of a rate", "Only for a zero-order reaction does k have the units of the rate.")],
               f"The rate law is {_rate(left)}, so k has units of (M/s) ÷ {'M' if n == 1 else 'M²'} = {unit[n]}.")


# =================================================================== 5.9 Pre-equilibrium approximation

# (reactants of the fast step, its product, what that meets in the slow step, products of the slow step)
FAST_FIRST = [(("NO", "NO"), "N₂O₂", "O₂", "2NO₂"), (("NO", "NO"), "N₂O₂", "H₂", "N₂O + H₂O"), (("NO", "Br₂"), "NOBr₂", "NO", "2NOBr"), (("NO", "O₂"), "NO₃", "NO", "2NO₂"),
              (("A", "B"), "X", "B", "C"), (("A", "B"), "X", "A", "C + D"), (("A", "B"), "X", "C", "D"), (("A", "A"), "X", "B", "C"), (("D", "E"), "Y", "E", "2G"), (("D", "D"), "Y", "E", "G")]


def _law_of(names):
    return "".join(f"[{n}]" + (sup(names.count(n)) if names.count(n) > 1 else "") for n in dict.fromkeys(names))


def _times(v):
    return "It does not change" if v == 1 else f"It becomes {'half' if v == 0.5 else 'twice' if v == 2 else dec(v, 2) + ' times'} as large"


def fast_equilibrium(rng, d):
    """A fast equilibrium comes before the slow step, so the rate law needs the intermediate replaced (5.9)."""
    left, mid, other, made = rng.choice(FAST_FIRST)
    two = left[0] == left[1]
    step1 = f"{'2' + left[0] if two else ' + '.join(left)} ⇌ {mid}"
    if d == "easy" and rng.random() < 0.6:
        k = _law_of(left)
        wrong = [(f"{k}/K", f"K = [{mid}]/({k}), so [{mid}] is K multiplied by {k}."), (f"K/({k})" if not two else f"K/{k}", f"More of the reactants of step 1 gives more {mid}, not less."),
                 (f"K[{left[0]}]", f"Two particles of {left[0]} make one {mid}, so [{left[0]}] is squared in K." if two else f"Step 1 needs {left[1]} as well."),
                 (f"2K[{left[0]}]" if two else f"K([{left[0]}] + [{left[1]}])", "A coefficient becomes an exponent in K, not a factor." if two else "In K the concentrations are multiplied, not added.")]
        rng.shuffle(wrong)
        return ask(rng, f"The first step of a proposed mechanism is fast and stays at equilibrium: {step1}. Its equilibrium constant is K. Which expression gives the concentration of the intermediate, [{mid}]?", f"K{k}", wrong,
                   f"For step 1, K = [{mid}]/({k}). Solving for the intermediate gives [{mid}] = K{k}. A slow step that uses {mid} then has a rate that depends on {' and '.join(dict.fromkeys(left))}.")
    order = list(left) + ([] if d == "easy" else [other])
    law = _law_of(order)
    if d == "medium":
        wrong = [(f"rate = k[{mid}][{other}]", f"{mid} is an intermediate. Replace it by using the equilibrium of step 1."), (f"rate = k{_law_of(left)}", f"That is the rate of the fast step. The slow step sets the rate, and it uses {other}."),
                 (f"rate = k[{left[0]}][{other}]" if left[0] != other else f"rate = k[{left[0]}]²", f"[{mid}] is proportional to {_law_of(left)}, not to [{left[0]}] alone."), (f"rate = k[{other}]", f"The slow step also needs {mid}, and its amount depends on step 1."),
                 (f"rate = k{_law_of(left)}[{mid}]" + (f"[{other}]" if other not in left else ""), f"{mid} is an intermediate, so it cannot stand in the final rate law.")]
        seen = {f"rate = k{law}"}
        wrong = [w for w in wrong if not (w[0] in seen or seen.add(w[0]))]
        first, rest = wrong[0], wrong[1:]
        rng.shuffle(rest)
        return ask(rng, f"A proposed mechanism has two steps. Step 1 (fast, at equilibrium): {step1}. Step 2 (slow): {mid} + {other} → {made}. Which rate law does it give?", f"rate = k{law}", [first] + rest,
                   f"The slow step gives rate = k₂[{mid}][{other}]. From step 1, [{mid}] = K{_law_of(left)}. Putting that in gives rate = k{law}, where k = k₂K.")
    names = list(dict.fromkeys(order))
    changes = rng.choice([c for c in ((2,), (3,), (2, 0.5), (0.5, 2), (3, 0.5), (0.5, 3), (4, 0.5), (2, 2), (0.5, 4)) if len(c) <= len(names)])
    who = rng.sample(names, len(changes))
    say = {2: "doubled", 3: "made three times as large", 4: "made four times as large", 0.5: "cut in half"}
    val = math.prod(c ** order.count(n) for c, n in zip(changes, who))
    change = " and ".join(f"[{n}] is {say[c]}" for n, c in zip(who, changes))
    if len(names) > len(who):
        rest = [f"[{n}]" for n in names if n not in who]
        change = change.replace(" and [", ", [") + f", and {' and '.join(rest)} {'is' if len(rest) == 1 else 'are'} kept the same"
    what = f"[{mid}]" if d == "easy" else "the rate of the reaction"
    target = f"K{law}" if d == "easy" else f"k{law}"
    rule = f"{'[' + mid + ']' if d == 'easy' else 'Rate'} = {target}. Raise each change to the exponent of its substance, then multiply."
    once = math.prod(changes)
    step2_only = math.prod(c for c, n in zip(changes, who) if n == other)
    pool = [(once, f"Each change counts as many times as its exponent says: {target}."), (sum(changes), "The effects are multiplied, not added."), (step2_only, f"The amount of {mid} changes too, because step 1 stays at equilibrium.") if d == "hard" else (1, f"Step 1 stays at equilibrium, so [{mid}] follows its reactants."),
            (math.prod(c ** left.count(n) for c, n in zip(changes, who)), f"That is the change in [{mid}] only. {other} takes part in the slow step.") if d == "hard" else (once * 2, rule), (1 / val, "The change goes the other way."), (val * 2, rule), (val / 2, rule), (val * 3, rule), (val * 4, rule)]
    if d == "hard":
        q = f"A proposed mechanism has two steps. Step 1 (fast, at equilibrium): {step1}. Step 2 (slow): {mid} + {other} → {made}. At constant temperature {change}. How does the rate of the reaction change?"
        why = f"The slow step gives rate = k₂[{mid}][{other}], and step 1 gives [{mid}] = K{_law_of(left)}. So rate = k{law}, and the changes multiply the rate by {dec(val, 2)}."
    else:
        q = f"The first step of a proposed mechanism is fast and stays at equilibrium: {step1}. At constant temperature {change}. How does the concentration of the intermediate, {what}, change?"
        why = f"At equilibrium [{mid}] = K{law}. K does not change at constant temperature, so the changes multiply [{mid}] by {dec(val, 2)}."
    return num(rng, q, val, pool, why, None, _times, gap=0.0)


# =================================================================== 5.10 Energy profiles of several steps

def step_profiles(rng, d):
    """The energy profile of a mechanism of two or three steps (5.10)."""
    steps = rng.choice([2, 2, 3])
    levels = [rng.choice([40, 60, 80])]
    tops = []
    for i in range(steps):
        nxt = levels[-1] + rng.choice([-60, -40, -20, 20, 40])
        top = max(levels[-1], nxt) + rng.choice([20, 40, 60, 80, 100])
        levels.append(nxt)
        tops.append(top)
    if min(levels) < 0 or max(tops) > 180:
        raise Degenerate
    up = [t - l for t, l in zip(tops, levels)]
    slow = up.index(max(up))
    # the slow step is plain only if its peak is also the highest
    if sorted(up)[-1] < sorted(up)[-2] + 20 or tops[slow] != max(tops) or tops.count(max(tops)) > 1:
        raise Degenerate
    w = 2.0
    pts = [(0, levels[0]), (0.6, levels[0])]
    x = 0.6
    for i in range(steps):
        a, t, b = levels[i], tops[i], levels[i + 1]
        pts += [(x + 0.5 * w / 2, a + 0.42 * (t - a)), (x + w / 2, t), (x + 1.5 * w / 2, b + 0.42 * (t - b)), (x + w, b)]
        x += w
    pts.append((x + 0.6, levels[-1]))
    end = x + 0.6
    said = f"The curve starts at {levels[0]} kJ/mol" + "".join(f", rises to a peak at {tops[i]} and falls to {levels[i + 1]}" for i in range(steps)) + ", where it ends."
    stim = F.stimulus(F.graph("Energy during a reaction", "Progress of reaction", "Energy (kJ/mol)", F.axis(0, round(end, 1), ticks=[(0.5, "Reactants"), (round(end - 0.5, 1), "Products")]), (0, 200, 20), lines=[F.line("", pts, curve=True, label_at="none")], alt=said))
    if d == "easy":
        what, val, why = rng.choice([("steps does the mechanism have", steps, f"Each peak is a transition state, and each step has one: {steps} peaks, {steps} steps."), ("reaction intermediates are formed", steps - 1, f"An intermediate sits in each dip between two peaks: {steps - 1}."),
                                     ("transition states does the reaction pass through", steps, f"Each peak is a transition state: {steps}.")])
        inter = "intermediates" in what
        pool = [(steps - 1 if not inter else steps, "That is the number of dips between peaks: the intermediates." if not inter else "That is the number of peaks: the transition states."), (steps + 1, "That counts the reactants and products as well." if inter else "Count only the peaks."), (steps + 2, "That counts every flat or turning point of the curve."), (2 * steps + 1, "That counts the peaks and the levels between them together."),
                (steps - 2 if steps > 2 else None, "Look again: the curve dips between its peaks."), (0 if inter else None, "The curve dips between its peaks, and something is formed there.")]
        return num(rng, f"The graph shows the energy during a reaction. How many {what}?", val, pool, why, stim, lambda v: f"{v:.0f}", gap=0.0)
    if d == "medium":
        k = slow
        others = [i for i in range(steps) if i != k]
        j = rng.choice(others)
        say = lambda i, v: f"Step {i + 1}, which has a barrier of {v} kJ/mol"
        high = f"Step {k + 1}, which has a barrier of {tops[k]} kJ/mol"
        wrong = [(say(j, up[j]), f"Step {k + 1} has the higher barrier: {tops[k]} − {levels[k]} = {up[k]} kJ/mol."), (high, "It is the slow step, but its barrier is measured from the level where the step begins, not from zero."),
                 (say(j, tops[j]), f"Measured from the level where it begins, the barrier of step {j + 1} is only {up[j]} kJ/mol."), (say(j, tops[j] - levels[j + 1]), f"That is the barrier for step {j + 1} in reverse.")]
        return ask(rng, "The graph shows the energy during a reaction. Which step sets the rate of the reaction?", say(k, up[k]), wrong,
                   f"The barrier of a step is the climb from the level where it begins to its peak: " + ", ".join(f"step {i + 1}, {tops[i]} − {levels[i]} = {up[i]}" for i in range(steps)) + f". The slowest step is the one with the highest barrier, step {k + 1}.", stim)
    k = rng.randrange(steps)
    mode = rng.choice(["dh", "rev", "match"])
    f = lambda v: neg(f"{v:.0f}") + " kJ/mol"
    fs = lambda v: (f"+{v:.0f}" if v > 0 else neg(f"{v:.0f}")) + " kJ/mol"
    if mode == "dh":
        val = levels[k + 1] - levels[k]
        total = levels[-1] - levels[0]
        return num(rng, f"The graph shows the energy during a reaction. What is ΔH for step {k + 1}?", val, [(-val, f"Subtract the level where the step begins from the level where it ends."), (total if total else None, "That is ΔH for the whole reaction."), (up[k], f"That is the activation energy of step {k + 1}."), (levels[k + 1], "Take away the energy at the start of the step."), (-(tops[k] - levels[k + 1]), "That is the drop from the peak. Measure from the start of the step.")],
                   f"Step {k + 1} begins at {levels[k]} and ends at {levels[k + 1]} kJ/mol: {levels[k + 1]} − {levels[k]} = {fs(val)}.", stim, fs)
    if mode == "rev":
        val = tops[k] - levels[k + 1]
        return num(rng, f"The graph shows the energy during a reaction. What is the activation energy of step {k + 1} in the reverse direction?", val, [(up[k], "That is the barrier in the forward direction."), (tops[k], "Measure from the level where the reverse step begins, not from zero."), (abs(levels[k + 1] - levels[k]), "That is the size of ΔH for the step."), (tops[k] - levels[-1], "Measure from the end of this step, not from the end of the reaction."), (tops[k] - levels[0], "Measure from the end of this step, not from the reactants.")],
                   f"In reverse, step {k + 1} begins at {levels[k + 1]} kJ/mol and climbs to the same peak at {tops[k]}: {val} kJ/mol.", stim, f)
    if steps != 2:
        raise Degenerate
    s1, s2 = ("endothermic" if levels[1] > levels[0] else "exothermic"), ("endothermic" if levels[2] > levels[1] else "exothermic")
    fl = {"endothermic": "exothermic", "exothermic": "endothermic"}
    sp = lambda a, b: f"Step 1: {a}, {b}"
    fast = ("slow", "fast") if slow == 0 else ("fast", "slow")
    line = lambda h1, h2, r1, r2: f"Step 1 is {r1} and {h1}; step 2 is {r2} and {h2}"
    return ask(rng, "The graph shows the energy during a reaction with two steps. Which description fits it?", line(s1, s2, *fast),
               [(line(s1, s2, *fast[::-1]), f"The barriers are {up[0]} and {up[1]} kJ/mol. The step with the higher one is the slow one."), (line(fl[s1], fl[s2], *fast), f"The levels are {levels[0]}, {levels[1]} and {levels[2]} kJ/mol. A step is endothermic if it ends higher than it begins."),
                (line(s1, fl[s2], *fast) if rng.random() < 0.5 else line(fl[s1], s2, *fast), f"The levels are {levels[0]}, {levels[1]} and {levels[2]} kJ/mol. A step is endothermic if it ends higher than it begins.")],
               f"The barriers are {tops[0]} − {levels[0]} = {up[0]} and {tops[1]} − {levels[1]} = {up[1]} kJ/mol, so step {slow + 1} is the slow one. The energy goes from {levels[0]} to {levels[1]} to {levels[2]}: step 1 is {s1} and step 2 is {s2}.", stim)


# =================================================================== 6.2 Energy diagrams

# (change, words, does the system end higher?)
CHANGES = [("H₂O(g) → H₂O(l)", "Condensing releases energy as molecules come together.", False), ("H₂O(l) → H₂O(s)", "Freezing releases energy as the molecules lock into place.", False), ("CH₄(g) + 2O₂(g) → CO₂(g) + 2H₂O(l)", "Burning methane releases heat.", False),
           ("H⁺(aq) + OH⁻(aq) → H₂O(l)", "Neutralization releases heat.", False), ("2Cl(g) → Cl₂(g)", "Forming a bond releases energy.", False), ("Na⁺(g) + Cl⁻(g) → NaCl(s)", "Ions of opposite charge release energy as they come together.", False), ("I₂(g) → I₂(s)", "A gas releases energy as it turns into a solid.", False),
           ("H₂O(s) → H₂O(l)", "Melting takes in energy.", True), ("H₂O(l) → H₂O(g)", "Evaporating takes in energy.", True), ("CO₂(s) → CO₂(g)", "Subliming takes in energy.", True), ("Cl₂(g) → 2Cl(g)", "Breaking a bond takes in energy.", True), ("Na(g) → Na⁺(g) + e⁻", "Removing an electron from an atom takes in energy.", True),
           ("NaCl(s) → Na⁺(g) + Cl⁻(g)", "Pulling ions apart takes in energy.", True), ("CaCO₃(s) → CaO(s) + CO₂(g)", "Breaking down calcium carbonate takes in heat.", True)]


def energy_levels(rng, d):
    """Energy diagrams with the levels of the reactants and products (6.2)."""
    a = rng.choice([20, 40, 60, 80, 100, 120, 140])
    gap = rng.choice([40, 60, 80, 100])
    up = rng.random() < 0.5
    b = a + gap if up else a - gap
    if not 0 < b <= 180:
        raise Degenerate
    if d != "hard":
        # a named change has a size of its own, so the easy tier shows levels without numbers
        named = d == "easy"
        stim = F.stimulus(F.graph("Energy before and after a change", "Progress of the change", "Energy" if named else "Energy (kJ/mol)", F.axis(0, 6, ticks=[(1.2, "Before"), (4.8, "After")]), F.axis(0, 200, ticks=[(20, "Low"), (180, "High")]) if named else (0, 200, 20),
                                  lines=[F.line("", [(0.4, a), (2.0, a)], label_at="none"), F.line("", [(2.0, a), (4.0, b)], style="dashed", label_at="none"), F.line("", [(4.0, b), (5.6, b)], label_at="none")], alt=f"The level after the change is {'higher' if up else 'lower'} than the level before it." if named else f"The energy is {a} kJ/mol before the change and {b} kJ/mol after it."))
        if d == "easy":
            right = rng.choice([c for c in CHANGES if c[2] == up])
            wrong = rng.sample([c for c in CHANGES if c[2] != up], 3)
            return ask(rng, "The diagram shows the energy of a system before and after a change. Which change could it show?", right[0], [(c[0], f"{c[1]} The system would end {'higher' if c[2] else 'lower'} than it began.") for c in wrong],
                       f"The system ends {'higher' if up else 'lower'} in energy, so the change {'takes in' if up else 'gives off'} energy. {right[1]}", stim)
        val = b - a
        f = lambda v: ("+" if v > 0 else "−") + f"{abs(v):.0f} kJ/mol"
        rev = rng.random() < 0.5
        ans = -val if rev else val
        return grid(rng, f"The diagram shows the energy of a system before and after a change. What is ΔH for the {'reverse change' if rev else 'change'}, and what happens to the temperature of the surroundings?",
                    (f(ans), f(-ans)), (f"they {'cool down' if ans > 0 else 'warm up'}", f"they {'warm up' if ans > 0 else 'cool down'}"),
                    f"{'In reverse the system goes from ' + str(b) + ' to ' + str(a) if rev else 'The system goes from ' + str(a) + ' to ' + str(b)} kJ/mol. ΔH is the level at the end minus the level at the start.",
                    f"Energy that the system {'takes in comes' if ans > 0 else 'gives off goes'} {'from' if ans > 0 else 'into'} the surroundings.",
                    f"ΔH = {b if not rev else a} − {a if not rev else b} = {f(ans)}. The system {'takes in' if ans > 0 else 'gives off'} heat, so the surroundings {'lose' if ans > 0 else 'gain'} it.", stim, join="; ")
    # hard: dissolving a salt as a cycle: separate the ions, then surround them with water
    lattice, hyd = rng.choice(range(600, 1001, 50)), 0
    diff = rng.choice([-80, -60, -40, -20, 20, 40, 60, 80])
    hyd = lattice - diff                                       # heat given off by hydration
    f = lambda v: ("+" if v > 0 else "−") + f"{abs(v):,.0f} kJ/mol"
    stim = table("Dissolving a salt MX (kJ/mol)", ["Step", "ΔH"], [["1. The ions are separated", f"+{lattice}"], ["2. Water surrounds the ions", f"−{hyd}"]])
    q = rng.random() < 0.5
    if q:
        return num(rng, "Dissolving a salt can be split into two steps, as in the table. What is ΔH for MX(s) → M⁺(aq) + X⁻(aq)?", diff, [(-diff, "The first step takes in energy and the second gives it off: add the two values with their signs."), (lattice + hyd, "The second step gives off energy, so its ΔH is negative."), (-(lattice + hyd), "The first step takes in energy, so its ΔH is positive."), (lattice, "That is the first step alone."), (-hyd, "That is the second step alone.")],
                   f"The two steps add up to the whole change: +{lattice} − {hyd} = {f(diff)}.", stim, f)
    hot = diff < 0
    return grid(rng, "Dissolving a salt can be split into two steps, as in the table. What happens to the temperature of the water when some MX dissolves in it?", ("It rises", "It falls") if hot else ("It falls", "It rises"),
                (f"the ions attract water {'more' if hot else 'less'} strongly than they attract each other", f"the ions attract water {'less' if hot else 'more'} strongly than they attract each other"),
                f"ΔH for dissolving is +{lattice} − {hyd} = {f(diff)}: heat is {'given off to' if hot else 'taken from'} the water.", f"Compare the two sizes: {lattice} kJ/mol to separate the ions and {hyd} kJ/mol given off when water surrounds them.",
                f"Separating the ions takes {lattice} kJ/mol and surrounding them with water gives off {hyd}. The difference is {f(diff)}, so dissolving is {'exothermic and the water warms' if hot else 'endothermic and the water cools'}.", stim)


# =================================================================== 7.1 and 7.2 Reaching equilibrium

def _settle(t, T):
    return 1 - (1 - min(t, T) / T) ** 3


def toward_equilibrium(rng, d):
    """Concentrations against time until they stop changing (7.1)."""
    a, b = rng.choice([(1, 2), (2, 1), (1, 1), (1, 3), (3, 1), (3, 2), (2, 3)])
    step = 0.1
    x = rng.choice([1, 2, 3])                                  # tenths of a mole per liter that react, per coefficient
    a0 = a * x + rng.choice([1, 2, 3, 4])
    ae, be = (a0 - a * x) / 10, b * x / 10
    if a0 > 10 or be > 1.0 or abs(ae - be) < 0.05:
        raise Degenerate
    T, end = rng.choice([(20, 50), (30, 60), (40, 80), (60, 100)])
    A = [(t, round(a0 / 10 - a * x / 10 * _settle(t, T), 4)) for t in [T * i / 8 for i in range(9)] + [end]]
    B = [(t, round(be * _settle(t, T), 4)) for t in [T * i / 8 for i in range(9)] + [end]]
    top = max(a0 / 10, be)
    lab = ("A", "B")
    stim = F.stimulus(F.graph("Concentrations in a sealed flask", "Time (s)", "M", (0, end, 10 if end <= 60 else 20), F.axis(0, round(math.ceil(top * 10 + 0.01) / 10, 1), 0.1), lines=[F.line("A", A, curve=False), F.line("B", B, style="dashed")], legend=True,
                              alt=f"[A] starts at {a0 / 10} M and falls until {T} s, when it is {ae:.1f} M. [B] starts at 0 and rises until {T} s, when it is {be:.1f} M. After that both lines are flat."))
    if d == "easy":
        if rng.random() < 0.5:
            cross = None
            pool = [(T / 2, "Both concentrations are still changing then."), (end, "That is the end of the graph. The lines were flat before that."), (0, "At that time there is no B at all, so the reverse reaction has not begun."), (T + 10, "The lines have been flat for a while by then."), (T * 1.5, "The lines have been flat for a while by then."), (T / 4, "Both concentrations are still changing fast then.")]
            return num(rng, "Some A is put into an empty flask, and the reversible reaction A ⇌ B begins (the coefficients are not shown). The graph shows what is measured. When is equilibrium first reached?".replace(" (the coefficients are not shown)", "") if a == b else "Some A is put into an empty flask. It turns into B in a reversible reaction, and the graph shows what is measured. When is equilibrium first reached?", T, pool,
                       f"At equilibrium the concentrations no longer change. Both lines become flat at {T} s. They need not meet.", stim, lambda v: f"At about {v:.0f} s", gap=0.0)
        return grid(rng, "Some A is put into an empty flask. It turns into B in a reversible reaction, and the graph shows what is measured. " + f"Why do the lines stay flat after {T} s?", ("A turns into B as fast as B turns into A", "A no longer turns into B, and B no longer turns into A"),
                    ("the concentrations stay the same", "one reactant has been used up"), "At equilibrium both reactions go on. Their rates are equal.", "The graph shows that some A is left, and B is there too.",
                    f"Equilibrium is dynamic. Both reactions keep going at equal rates, so [A] stays at {ae:.1f} M and [B] at {be:.1f} M.", stim, join=", so ")
    if d == "medium":
        return grid(rng, f"Some A is put into an empty flask. It turns into B in a reversible reaction, and the graph shows what is measured. Which statement about the flask after {T} s is correct?",
                    (f"The forward and reverse rates are equal", "The forward and reverse rates are both zero"), (f"[A] is {'greater' if ae > be else 'less'} than [B]", "[A] is equal to [B]"),
                    "Both reactions go on at equilibrium; only the net change is zero.", f"Read the flat parts: [A] is {ae:.1f} M and [B] is {be:.1f} M. The rates are equal, not the concentrations.",
                    f"The concentrations are constant, so the two rates are equal. The concentrations themselves are {ae:.1f} M and {be:.1f} M.", stim, join=", and ")
    eq = lambda p, q: f"{co(p)}A ⇌ {co(q)}B"
    if rng.random() < 0.5:
        others = [(p, q) for p, q in [(1, 1), (1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2)] if (p, q) != (a, b)]
        first = [(b, a)] if a != b else []
        pick = first + [o for o in rng.sample(others, len(others)) if o not in first][:3 - len(first)]
        return ask(rng, "Some A is put into an empty flask, and it reaches equilibrium with B. The graph shows what is measured. Which equation fits the graph?", eq(a, b),
                   [(eq(p, q), f"Then [B] would rise by {q}/{p} of the fall in [A], which is {a * x / 10 * q / p:.2f} M. It rises by {be:.1f} M.") for p, q in pick],
                   f"[A] falls from {a0 / 10:.1f} to {ae:.1f} M, by {a * x / 10:.1f} M. [B] rises by {be:.1f} M. The changes are in the ratio {a} to {b}, the ratio of the coefficients.", stim)
    k = be ** b / ae ** a
    if a * b > 3 or k < 0.02:
        raise Degenerate
    expr = f"[B]{sup(b) if b > 1 else ''}/[A]{sup(a) if a > 1 else ''}"
    f = lambda v: f"{float(f'{v:.3g}'):g}"
    return num(rng, f"Some A is put into an empty flask, and the reaction {eq(a, b)} reaches equilibrium. The graph shows what is measured. What is Kc?", k,
               [(be / ae, "Raise each concentration to its coefficient." if a != b else ""), (ae ** a / be ** b, "Kc is products over reactants."), (be ** b / (a0 / 10) ** a, "Use the concentration of A at equilibrium, not at the start."), (b * be / (a * ae), "A coefficient becomes an exponent; it does not multiply."), (be ** a / ae ** b, "Each exponent goes with its own substance."), (k * 2, f"Check the values read from the flat parts: {ae:.1f} and {be:.1f} M."), (k / 2, f"Check the values read from the flat parts: {ae:.1f} and {be:.1f} M.")],
               f"On the flat parts [A] = {ae:.1f} M and [B] = {be:.1f} M. Kc = {expr} = {f(k)}.", stim, f, gap=0.06)


def two_rates(rng, d):
    """The rates of the forward and the reverse reaction (7.2)."""
    T, end = rng.choice([(20, 50), (30, 60), (40, 80)])
    r = rng.choice([2, 3, 4])                                 # equal rate at equilibrium
    hi = r + rng.choice([2, 3, 4, 5])
    fwd_first = rng.random() < 0.5                             # started with reactants only, or with products only
    ts = [T * i / 4 for i in range(5)] + [end]
    big = [hi - (hi - r) * _settle(t, T) for t in ts]
    small = [r * _settle(t, T) for t in ts]
    f, g = (big, small) if fwd_first else (small, big)
    start = "reactants" if fwd_first else "products"
    if d == "medium":
        if T % 20:                                            # quarter times that are not whole seconds
            raise Degenerate
        rows = [[f"{t:.0f}", f"{x:.1f}", f"{y:.1f}"] for t, x, y in zip(ts, f, g)]
        stim = table("Rates in a sealed flask (mM/s)", ["Time (s)", "Forward", "Reverse"], rows)
        i = rng.choice([1, 2])
        x, y = float(rows[i][1]), float(rows[i][2])
        net = x - y
        up = net > 0
        say = lambda who, v: f"The amount of {who} is rising, at {v:.1f} mM/s"
        a, b = ("product", "reactant") if up else ("reactant", "product")
        wrong = [(say(b, abs(net)), f"The {'forward' if up else 'reverse'} reaction is the faster one, so {a} is made faster than it is used up."), (say(a, x + y), "The two reactions undo each other's work, so subtract the rates."), (say(a, max(x, y)), f"The {'reverse' if up else 'forward'} reaction uses some of it up at the same time.")]
        return ask(rng, f"The table gives the rates of the forward and reverse reactions A ⇌ B in a sealed flask. What is happening at {rows[i][0]} s?", say(a, abs(net)), wrong,
                   f"The forward reaction makes B at {x:.1f} mM/s and the reverse reaction uses it up at {y:.1f}. The net change is {abs(net):.1f} mM/s toward {'B, the product' if up else 'A, the reactant'}.", stim)
    fine = [T * i / 8 for i in range(9)] + [end]
    L1 = [(t, round((hi - (hi - r) * _settle(t, T)) if fwd_first else r * _settle(t, T), 3)) for t in fine]
    L2 = [(t, round(r * _settle(t, T) if fwd_first else hi - (hi - r) * _settle(t, T), 3)) for t in fine]
    stim = F.stimulus(F.graph("Rates of the two reactions in a flask", "Time (s)", "mM/s", (0, end, 10 if end <= 60 else 20), (0, 10, 2), lines=[F.line("Forward", L1), F.line("Reverse", L2, style="dashed")], legend=True,
                              alt=f"The forward rate starts at {L1[0][1]:g} mM/s and the reverse rate at {L2[0][1]:g}. They approach each other and are both {r} mM/s from {T} s on."))
    if d == "easy":
        t = rng.choice([T // 2, end - 5])
        if t == T // 2:
            v = ("Reactants are turning into products overall", "Products are turning into reactants overall") if fwd_first else ("Products are turning into reactants overall", "Reactants are turning into products overall")
            rs = (f"the {'forward' if fwd_first else 'reverse'} reaction is the faster one", f"the {'reverse' if fwd_first else 'forward'} reaction is the faster one")
            return grid(rng, f"The graph shows the rates of the forward and reverse reactions in a sealed flask. What is happening at {t} s?", v, rs, f"Overall change goes in the direction of the faster reaction.", f"At {t} s the line for the {'forward' if fwd_first else 'reverse'} reaction is the higher one.",
                        f"At {t} s the {'forward' if fwd_first else 'reverse'} rate is higher, so there is a net change toward {'products' if fwd_first else 'reactants'}.", stim)
        return grid(rng, f"The graph shows the rates of the forward and reverse reactions in a sealed flask. What is happening at {t} s?", ("There is no overall change", "Reactants are turning into products overall"), ("the two reactions have equal rates", "both reactions have come to an end"),
                    "The two rates are equal, so what one reaction makes the other uses up.", f"Both rates are {r} mM/s, not zero.", f"From {T} s on both rates are {r} mM/s. Each reaction undoes the work of the other, so nothing changes overall.", stim)
    return grid(rng, "The graph shows the rates of the forward and reverse reactions A ⇌ B in a sealed flask. What was in the flask at the start, and how do you know?", (f"Only {'A' if fwd_first else 'B'}", f"Only {'B' if fwd_first else 'A'}"),
                (f"the {'reverse' if fwd_first else 'forward'} rate is zero at the start", f"the {'forward' if fwd_first else 'reverse'} rate falls to zero at the end"),
                f"The {'forward' if fwd_first else 'reverse'} reaction runs from the start, so its starting material, {'A' if fwd_first else 'B'}, was there.", f"Neither rate falls to zero: both level off at {r} mM/s.",
                f"The {'reverse' if fwd_first else 'forward'} reaction needs {'B' if fwd_first else 'A'}. Its rate starts at zero, so there was no {'B' if fwd_first else 'A'} at first. It speeds up as {'B' if fwd_first else 'A'} is formed.", stim)


# =================================================================== 7.8 Particle pictures of equilibrium

def equilibrium_boxes(rng, d):
    """K from a drawing, and the drawing from K (7.8)."""
    f = lambda v: f"{v:.0f}"
    if d == "easy":
        k = rng.choice([(1, 2), (1, 3), (1, 4), (1, 5), (2, 1), (3, 1), (4, 1), (2, 3), (3, 2)])
        m = rng.choice([1, 2, 3])
        x, y = k[0] * m, k[1] * m
        if x + y > 14 or x + y < 5:
            raise Degenerate
        stim = F.stimulus(F.particles([("At equilibrium", {"X": x, "Y": y})], seed=rng.randrange(1000)))
        g = lambda v: dec(v, 2)
        return num(rng, "The box shows a sample of the mixture X(g) ⇌ Y(g) at equilibrium. What is K for the reaction?", y / x, [(x / y, "K is products over reactants."), (y / (x + y), "That is the share of the particles that are Y. K compares Y with X."), (x / (x + y), "That is the share of the particles that are X. K compares Y with X."), (float(y), f"Divide by the {x} particles of X."), (float(x * y), "K is a ratio, not a product."), (float(abs(y - x)) or None, "K is a ratio, not a difference.")],
                   f"Both substances share one volume, so the numbers of particles can stand for the concentrations: K = {y} ÷ {x} = {g(y / x)}.", stim, g, gap=0.03)
    if d == "medium":
        k, n = rng.choice([(1, 8), (1, 10), (1, 12), (2, 9), (2, 12), (3, 8), (3, 12), (4, 10), (5, 12), (0.5, 9), (0.5, 12), (0.25, 10)])
        from_y = rng.random() < 0.4
        y = round(n * k / (1 + k))
        x = n - y
        stim = F.stimulus(F.particles([("At the start", {"Y" if from_y else "X": n})], seed=rng.randrange(1000)))
        kt = {0.5: "0.5", 0.25: "0.25"}.get(k, str(k))
        return num(rng, f"The box shows the start of the reaction X(g) ⇌ Y(g), which has K = {kt} at this temperature. How many particles of Y should the box hold at equilibrium?", y,
                   [(x if x != y else None, f"That is the number of X. K = [Y]/[X] = {kt}."), (n, f"Then no X would be left, and K = {kt} says that some is."), (n // 2, "The numbers are equal only if K = 1."), (n / k if k >= 2 and n % k == 0 else None, f"{n} is the total of X and Y, not the number of X."), (0, "Some Y must be there, because K is not zero."), (y + 1, f"Then the ratio Y to X would be {y + 1} to {x - 1}."), (y - 1, f"Then the ratio Y to X would be {y - 1} to {x + 1}."), (y + 2 if y + 2 < n else None, f"Then the ratio Y to X would be {y + 2} to {x - 2}.")],
                   f"X and Y always add up to {n}. With {y} Y and {x} X the ratio is {y}/{x} = {kt}, which is K." + (" It does not matter that the box began with Y." if from_y else ""), stim, f, gap=0.0)
    k, n, x = rng.choice([(1, 3, 1), (1, 6, 2), (4, 4, 2), (4, 6, 3), (16, 3, 2), (16, 6, 4), (0.25, 5, 1)])
    stim = F.stimulus(F.particles([("At the start", {"A2": n, "B2": n})], seed=rng.randrange(1000)))
    say = lambda p, q, r: f"{p} A₂, {q} B₂ and {r} AB"
    Q = lambda p, r: f"{r * r}/{p * p}" if r * r % (p * p) else f"{r * r // (p * p)}"
    kt = "0.25" if k == 0.25 else str(k)
    options = [(n - j, 2 * j) for j in range(1, n) if j != x]
    rng.shuffle(options)
    wrong = [(say(p, p, r), f"Then Q = [AB]²/([A₂][B₂]) = {Q(p, r)}, which is not {kt}.") for p, r in options[:2]]
    if len(options) < 2:
        wrong.append((say(0, 0, 2 * n), "Then the reaction would have gone to completion, and K would have no limit."))
    wrong.append((say(n - x, n - x, x), f"Each {'A₂ and B₂ that react' } make two AB. Here {2 * n} A atoms and B atoms went in, and fewer are left."))
    return ask(rng, f"The box shows the start of the reaction A₂(g) + B₂(g) ⇌ 2AB(g), which has K = {kt} at this temperature. What should the box hold at equilibrium?", say(n - x, n - x, 2 * x), wrong,
               f"If {x} of each react, {n - x} A₂ and {n - x} B₂ are left and {2 * x} AB are formed. Then ({2 * x})² ÷ ({n - x} × {n - x}) = {kt}, which is K.", stim)


# =================================================================== 8.1 Water at other temperatures

PKW = [(0, 14.95), (10, 14.54), (20, 14.17), (30, 13.83), (40, 13.54), (50, 13.26)]          # docs/fact-checks/v321-apchem.md


def neutral_water(rng, d):
    """Kw changes with temperature, and the pH of neutral water with it (8.1)."""
    rows = sorted(rng.sample([p for p in PKW if p[0]], 3))
    t, pk = rng.choice(rows)
    stim = table("Ion product of water", ["Temperature (°C)", "pKw"], [[a, f"{b:.2f}"] for a, b in rows])
    f = lambda v: f"{v:.2f}"
    if d == "easy":
        return num(rng, f"What is the pH of pure water at {t}°C?", pk / 2, [(7.0, "Pure water has a pH of 7.00 only at 25°C, where pKw is 14.0."), (pk, "That is pKw, the sum of pH and pOH. In pure water the two are equal."), (pk - 7, f"pH and pOH add up to {pk:.2f}, but neither of them is 7 here."), (14 - pk / 2, f"At {t}°C pH and pOH add up to {pk:.2f}, not 14.")],
                   f"In pure water [H₃O⁺] = [OH⁻], so pH = pOH = {pk:.2f} ÷ 2 {'=' if round(pk * 100) % 2 == 0 else '≈'} {pk / 2:.2f}. The water is still neutral.", stim, f, gap=0.005)
    if d == "medium":
        warm = pk < 14
        x = 7.0 if abs(pk / 2 - 7) > 0.15 else None
        if x is None:
            raise Degenerate
        v = ("Basic", "Acidic") if warm else ("Acidic", "Basic")
        return grid(rng, f"A solution has a pH of 7.00 at {t}°C. Is it acidic or basic?", v, (f"its pOH is {pk - 7:.2f}, {'below' if warm else 'above'} its pH", f"its pOH is 7.00, equal to its pH"),
                    f"At {t}°C neutral water has a pH of {pk / 2:.2f}, and 7.00 is {'above' if warm else 'below'} that.", f"At {t}°C pH and pOH add up to {pk:.2f}, not 14.",
                    f"pOH = {pk:.2f} − 7.00 = {pk - 7:.2f}. The {'lower pOH means that there is more OH⁻ than H₃O⁺' if warm else 'lower pH means that there is more H₃O⁺ than OH⁻'}, so the solution is {'basic' if warm else 'acidic'}.", stim)
    c = rng.choice([1, 2, 3])
    ph = pk - c
    return num(rng, f"What is the pH of a {['0.10', '0.010', '0.0010'][c - 1]} M solution of the strong base NaOH at {t}°C?", ph, [(14 - c, "pH and pOH add up to 14 only at 25°C."), (float(c), "That is the pOH."), (pk / 2 + c, f"Start from pKw: pH = {pk:.2f} − pOH."), (pk / 2, "That is the pH of pure water at this temperature."), (pk - c - 1, f"[OH⁻] is 10⁻{sup(c)} M, so the pOH is {c}."), (pk + c, f"Subtract the pOH from {pk:.2f}.")],
               f"NaOH gives [OH⁻] = {['0.10', '0.010', '0.0010'][c - 1]} M, so pOH = {c}.00. pH = pKw − pOH = {pk:.2f} − {c}.00 = {ph:.2f}.", stim, f, gap=0.005)


# =================================================================== 8.7 pH and pKa

COLORS = [("yellow", "blue"), ("red", "yellow"), ("colorless", "pink")]


def main_form(rng, d):
    """Which form of an acid is the main one at a given pH (8.7)."""
    if d == "easy":
        if rng.random() < 0.5:
            c1, c2 = rng.choice(COLORS)
            pka = rng.choice([4, 5, 7, 8, 9])
            low = rng.random() < 0.5
            ph = pka + (-1 if low else 1) * rng.choice([2, 3])
            if not 1 <= ph <= 13:
                raise Degenerate
            return grid(rng, f"An indicator is a weak acid, HIn, with a pKa of {pka}.0. HIn is {c1} and In⁻ is {c2}. What color does it have in a solution of pH {ph}.0?", (c1.capitalize(), c2.capitalize()) if low else (c2.capitalize(), c1.capitalize()),
                        (f"most of it is {'HIn' if low else 'In⁻'} when the pH is {'below' if low else 'above'} the pKa", f"most of it is {'In⁻' if low else 'HIn'} when the pH is {'below' if low else 'above'} the pKa"),
                        f"{'HIn' if low else 'In⁻'} is the main form here, and it is {c1 if low else c2}.", f"A {'low' if low else 'high'} pH means {'plenty of H₃O⁺, which keeps the acid in the form HIn' if low else 'little H₃O⁺, so the acid has given up its H⁺'}.",
                        f"pH {ph} is {'below' if low else 'above'} the pKa of {pka}, so there is about {10 ** abs(ph - pka):,} times as much {'HIn as In⁻' if low else 'In⁻ as HIn'}.")
        pks = sorted(rng.sample([2.0, 3.2, 4.2, 4.8, 6.4, 7.2, 7.5, 9.2, 10.3], 4))
        i = rng.choice([0, 3])
        ph = round((pks[0] + pks[1]) / 2, 1) if i == 0 else round((pks[2] + pks[3]) / 2, 1)
        if min(abs(ph - p) for p in pks) < 0.5:
            raise Degenerate
        order = rng.sample(range(4), 4)
        L = {j: f"Acid {'PQRS'[n]}" for n, j in enumerate(order)}
        stim = table("pKa of four weak acids", ["Acid", "pKa"], [[f"Acid {'PQRS'[n]}", f"{pks[j]:.1f}"] for n, j in enumerate(order)])
        base = i == 0
        return ask(rng, f"A little of each acid is added to its own flask of a buffer with a pH of {ph}. Which acid is present mostly {'as its conjugate base' if base else 'in its acid form, HA'}?", L[i],
                   [(L[j], f"Its pKa, {pks[j]:.1f}, is {'above' if pks[j] > ph else 'below'} the pH, so most of it is {'HA' if pks[j] > ph else 'A⁻'}.") for j in range(4) if j != i],
                   f"{'A⁻' if base else 'HA'} is the main form when the pH is {'above' if base else 'below'} the pKa. Only {L[i]} has a pKa {'below' if base else 'above'} {ph}.", stim)
    if d == "medium":
        pka = rng.choice([3.2, 3.8, 4.2, 4.8, 6.4, 7.2, 7.5, 9.2])
        s = rng.choice([-3, -2, -1, 1, 2, 3])
        ph = pka + s
        f = lambda v: f"{v:,.0f} to 1" if v >= 1 else f"1 to {1 / v:,.0f}"
        return num(rng, f"A weak acid HA has a pKa of {pka}. What is the ratio of [A⁻] to [HA] in a solution with a pH of {ph:.1f}?", 10.0 ** s, [(10.0 ** -s, f"The pH is {'above' if s > 0 else 'below'} the pKa, so there is more {'A⁻' if s > 0 else 'HA'}."), (float(abs(s)) if abs(s) > 1 and s > 0 else 1 / abs(s) if abs(s) > 1 else None, f"Each pH unit is a factor of 10: the ratio is 10 to the power {neg(s)}."), (1.0, "The two are equal only when pH = pKa."), (10.0 ** (s + 1), f"The difference between pH and pKa is {neg(s)}, not {neg(s + 1)}."), (10.0 ** (s - 1), f"The difference between pH and pKa is {neg(s)}, not {neg(s - 1)}.")],
                   f"pH = pKa + log([A⁻]/[HA]), so the log of the ratio is {ph:.1f} − {pka} = {neg(s)}. The ratio is 10{sup(s)}.", None, f, gap=0.0)
    pks = rng.choice([(2.1, 7.2, 12.3), (3.1, 4.8, 6.4), (2.0, 6.0, 10.0), (3.0, 7.0, 11.0), (2.3, 6.9, 11.8)])
    forms = ["H₃A", "H₂A⁻", "HA²⁻", "A³⁻"]
    i = rng.randrange(4)
    lo, hi = (0.5 if i == 0 else pks[i - 1]), (13.8 if i == 3 else pks[i])
    if rng.random() < 0.4 and 0 < i < 4:
        # a pH equal to one pKa: two forms in equal amounts
        p = pks[i - 1]
        pair = lambda a, b: f"{forms[a]} and {forms[b]} in equal amounts"
        wrong = [(pair(j, j + 1), f"That pair is equal at pH {pks[j]}, the pKa of {forms[j]}.") for j in range(3) if j != i - 1] + [(f"{forms[i]} alone", f"At a pH equal to the pKa of {forms[i - 1]} half of it is still {forms[i - 1]}.")]
        return ask(rng, f"H₃A is a triprotic acid with pKa values of {pks[0]}, {pks[1]} and {pks[2]}. What are the main forms of the acid in a solution of pH {p}?", pair(i - 1, i), wrong,
                   f"pH = {p} is the pKa of {forms[i - 1]}, so {forms[i - 1]} and its conjugate base {forms[i]} are present in equal amounts.")
    ph = round((lo + hi) / 2 + rng.uniform(-0.3, 0.3), 1)
    if min(abs(ph - p) for p in pks) < 0.6:
        raise Degenerate
    note = lambda j: (f"{forms[j]} is the main form only below pH {pks[0]}." if j == 0 else f"{forms[j]} is the main form only above pH {pks[2]}." if j == 3 else f"{forms[j]} is the main form between pH {pks[j - 1]} and {pks[j]}.")
    return ask(rng, f"H₃A is a triprotic acid with pKa values of {pks[0]}, {pks[1]} and {pks[2]}. Which form of the acid has the highest concentration in a solution of pH {ph}?", forms[i], [(forms[j], note(j)) for j in range(4) if j != i],
               f"The acid loses one H⁺ after another as the pH passes each pKa. pH {ph} is {'below the first pKa, so no H⁺ has been lost by most of the molecules' if i == 0 else 'above the third pKa, so most have lost all three' if i == 3 else f'above {pks[i - 1]} and below {pks[i]}'}: the main form is {forms[i]}.")


# =================================================================== 8.10 Buffer capacity

def buffer_capacity(rng, d):
    """How much acid or base a buffer can take up (8.10)."""
    L = [f"Buffer {i}" for i in (1, 2, 3, 4)]
    f2 = lambda v: f"{v:.2f}"
    if d == "easy":
        acids, bases = rng.sample([0.10, 0.20, 0.30, 0.40, 0.50, 0.60], 4), rng.sample([0.10, 0.20, 0.30, 0.40, 0.50, 0.60], 4)
        add = rng.choice(["NaOH", "HCl"])
        vals, others = (acids, bases) if add == "NaOH" else (bases, acids)
        i, j = vals.index(max(vals)), others.index(max(others))
        tot = [a + b for a, b in zip(acids, bases)]
        if i == j or tot.index(max(tot)) == i:
            raise Degenerate
        stim = table("Four buffers of HA and A⁻, 1.0 L each", ["", "[HA] (M)", "[A⁻] (M)"], [[k + 1, f2(a), f2(b)] for k, (a, b) in enumerate(zip(acids, bases))])
        x = "HA" if add == "NaOH" else "A⁻"
        return ask(rng, f"To which buffer can the most {add} be added before the buffer fails?", L[i], [(L[k], f"It has only {f2(vals[k])} mol of {x} to react with the {add}.") for k in range(4) if k != i],
                   f"Added {add} is used up by {x}. {L[i]} holds the most {x}, {f2(vals[i])} mol, so it can take up the most.", stim)
    if d == "medium":
        a, b = rng.choice([(0.10, 0.20), (0.20, 0.10), (0.10, 0.10), (0.20, 0.30), (0.10, 0.30)])
        k = rng.choice([2, 3])
        rows = [("ref", a, b), ("right", a * k, b * k), ("weak", a / 2, b / 2), ("more", *((a * k, b) if rng.random() < 0.5 else (a, b * k)))]
        rest = rows[1:]
        rng.shuffle(rest)
        rows = [rows[0], *rest]
        name = {r[0]: L[i] for i, r in enumerate(rows)}
        # a fourth option: the reference itself is not offered, so add one with the same total as the right one
        five = ("same total", a * k + 0.05, b * k - 0.05)
        rows.append(five)
        name["same total"] = "Buffer 5"
        stim = table("Five buffers of HA and A⁻, 1.0 L each", ["", "[HA] (M)", "[A⁻] (M)"], [[i + 1, f"{r[1]:.3g}", f"{r[2]:.3g}"] for i, r in enumerate(rows)])
        notes = {"weak": "It has the same ratio, so the same pH, but half as much of each component.", "more": "Only one of the two concentrations is higher, so the ratio and the pH are different.", "same total": "It holds as much in all, but in another ratio, so its pH is different."}
        return ask(rng, "Which buffer has the same pH as Buffer 1 and can take up more added acid or base?", name["right"], [(name[n], notes[n]) for n in notes],
                   f"The pH depends on the ratio [A⁻]/[HA], which is {b / a:.3g} in Buffer 1 and in {name['right']}. {name['right']} holds {k} times as much of each, so its capacity is larger.", stim)
    ha, a_, vol = rng.choice([0.10, 0.20, 0.30, 0.40]), rng.choice([0.10, 0.20, 0.30, 0.40]), rng.choice([50, 100, 200, 250])
    c = rng.choice([0.50, 1.0, 2.0])
    if ha == a_:
        raise Degenerate
    base = rng.random() < 0.5
    use, not_ = (ha, a_) if base else (a_, ha)
    val = use * vol / c
    f = lambda v: f"{v:g} mL"
    if val != round(val):
        raise Degenerate
    return num(rng, f"A buffer is made of {vol} mL of a solution with [HA] = {f2(ha)} M and [A⁻] = {f2(a_)} M. How much {c:.2f} M {'NaOH' if base else 'HCl'} can be added before all of the {'HA' if base else 'A⁻'} has reacted?", val,
               [(not_ * vol / c, f"{'NaOH reacts with HA' if base else 'HCl reacts with A⁻'}, not with {'A⁻' if base else 'HA'}."), ((ha + a_) * vol / c, f"Only the {'HA' if base else 'A⁻'} reacts with the added {'base' if base else 'acid'}."), (use * vol, f"That is the number of millimoles. Divide by {c:.2f} M." if c != 1 else ""), (use * vol * c, "Divide the millimoles by the concentration; do not multiply."), (float(vol), "Equal volumes would be needed only if the concentrations were equal."), (val / 2, f"At that point half of the {'HA' if base else 'A⁻'} is left.")],
               f"The buffer holds {f2(use)} M × {vol} mL = {use * vol:g} mmol of {'HA' if base else 'A⁻'}. It takes {use * vol:g} ÷ {c:.2f} = {val:g} mL to supply as many mmol of {'OH⁻' if base else 'H₃O⁺'}.", None, f)


# =================================================================== 9.10 Cells that are not at standard conditions

CELLS = [("Zn", "Cu", 1.10), ("Fe", "Cu", 0.78), ("Ni", "Cu", 0.60), ("Zn", "Ni", 0.50), ("Zn", "Fe", 0.32), ("Mg", "Zn", 1.61), ("Zn", "Pb", 0.63), ("Fe", "Pb", 0.31), ("Pb", "Cu", 0.47)]


def cell_conditions(rng, d):
    """How concentrations change the voltage of a galvanic cell (9.10)."""
    an, ca, e0 = rng.choice(CELLS)
    cs = ["0.010", "0.10", "0.50", "1.0", "2.0"]
    eq = f"{an}(s) + {ca}²⁺(aq) → {an}²⁺(aq) + {ca}(s)"
    if d == "hard":
        m = rng.choice(["Ag", "Cu", "Zn", "Ni"])
        n = "⁺" if m == "Ag" else "²⁺"
        lo, hi = rng.choice([("0.010", "1.0"), ("0.10", "1.0"), ("0.010", "0.10"), ("0.050", "0.50")])
        left_low = rng.random() < 0.5
        L, R = (lo, hi) if left_low else (hi, lo)
        dil, con = ("left", "right") if left_low else ("right", "left")
        return grid(rng, f"A cell has two {m} electrodes. The left one stands in {L} M {m}{n} and the right one in {R} M {m}{n}. The solutions are joined by a salt bridge. Which way do electrons flow through the wire?", (f"From {dil} to {con}", f"From {con} to {dil}"),
                    ("the two concentrations then become more alike", "the two concentrations then become more different"),
                    f"Electrons leave the electrode in the dilute solution, where {m} atoms turn into ions.", "A cell runs toward equilibrium, and here that means equal concentrations.",
                    f"The cell runs until the concentrations are equal. {m} is oxidized in the dilute solution on the {dil}, which raises its concentration, and {m}{n} is reduced on the {con}. The electrons flow from {dil} to {con}.")
    rows = [(a, c) for a in cs for c in cs]
    pick = rng.sample(rows, 4)
    q = [float(a) / float(c) for a, c in pick]
    if len(set(round(v, 6) for v in q)) < 4:
        raise Degenerate
    L = [f"Cell {i}" for i in (1, 2, 3, 4)]
    stim = table(f"Four cells: {eq}", ["", f"[{an}²⁺] (M)", f"[{ca}²⁺] (M)"], [[i + 1, a, c] for i, (a, c) in enumerate(pick)])
    qt = lambda v: f"{v:.3g}"
    if d == "easy":
        if 1.0 not in [round(v, 6) for v in q]:
            raise Degenerate
        i = [round(v, 6) for v in q].index(1.0)
        return ask(rng, f"The four cells run on the same reaction, with E° = {e0:.2f} V, but the concentrations differ. All are at 25°C. Which cell has a voltage of {e0:.2f} V?", L[i],
                   [(L[k], f"Here Q = {pick[k][0]} ÷ {pick[k][1]} = {qt(q[k])}, so the voltage is {'above' if q[k] < 1 else 'below'} E°.") for k in range(4) if k != i],
                   f"The voltage equals E° when Q = [{an}²⁺]/[{ca}²⁺] = 1. In {L[i]} the two concentrations are equal.", stim)
    top = rng.random() < 0.5
    i = q.index(min(q) if top else max(q))
    return ask(rng, f"The four cells run on the same reaction, but the concentrations differ. All are at 25°C. Which cell has the {'highest' if top else 'lowest'} voltage?", L[i],
               [(L[k], f"Here Q = {pick[k][0]} ÷ {pick[k][1]} = {qt(q[k])}, which is {'larger' if top else 'smaller'} than the {qt(q[i])} of {L[i]}, so this cell is {'closer to' if top else 'farther from'} equilibrium.") for k in range(4) if k != i],
               f"Q = [{an}²⁺]/[{ca}²⁺]. The smaller Q is, the farther the cell is from equilibrium and the higher its voltage. Q is {'smallest' if top else 'largest'} in {L[i]}: {qt(q[i])}.", stim)


COURSE = {"apchem": [
    ("moles_formulas", sample_purity, 4), ("bonding_solids", alloys, 4), ("lewis_vsepr", lewis_drawings, 4), ("solutions_spectroscopy", solution_boxes, 4),
    ("reaction_types", reaction_pictures, 4), ("reaction_types", half_reactions, 4), ("mechanisms_energy", elementary_steps, 4), ("mechanisms_energy", fast_equilibrium, 3), ("mechanisms_energy", step_profiles, 4),
    ("enthalpy", energy_levels, 4), ("equilibrium_constants", toward_equilibrium, 4), ("equilibrium_shifts", two_rates, 3), ("equilibrium_constants", equilibrium_boxes, 4),
    ("ph_weak_acids", neutral_water, 3), ("buffers_titrations", main_form, 4), ("buffers_titrations", buffer_capacity, 3), ("electrochemistry", cell_conditions, 3),
]}
