"""Hard-tier questions of several steps for AP Chemistry, Biology, Physics 1 and Environmental
Science. See hard_tasks.py.

Most families here ask one thing with new numbers or a new case each time, and are registered
for one or two questions, so that the four to six questions of a skill come from three or four
different families. Every key is computed; ``tools/tests/test_hard_science.py`` works each one
out again from the printed question.

Three helpers do the common work:

* :func:`num`: a numeric answer with wrong answers that each come from a named slip. Values too
  close to one another are dropped, and the three that are shown are picked so that the right
  answer is as often the smallest or largest as not.
* :func:`grid`: two claims by two reasons.
* :func:`mistake`: "which mistake in the procedure would make the result too large?", from a table
  of mistakes and their effects. Each mistake is the right answer in some draws and a wrong one
  in others, so its wording cannot give it away.

Values taken from published tables (ionization energies, electrode potentials, enthalpies of
formation, indicator ranges) are listed in docs/fact-checks.md. Everything else is invented.
"""
from __future__ import annotations

import math
import re

from . import figures as F
from .ap_core import Degenerate, dec, sub, sup, table
from .hard_tasks import ask as _ask, hard

R = 0.0821
WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 8: "eight", 10: "ten"}


# =================================================================== shared parts

def sf(x, n=3):
    """``x`` to ``n`` significant figures, written out in full: 0.250, 12.5, 1,250."""
    if x == 0:
        return "0"
    x *= 1 + 1e-12                                          # 26.25 rounds to 26.3, as students are taught
    d = n - 1 - math.floor(math.log10(abs(x)))
    x = round(x, d)
    d = n - 1 - math.floor(math.log10(abs(x)))
    s = f"{abs(x):,.{max(d, 0)}f}"
    return ("−" if x < 0 else "") + s


def sci(x, n=2):
    """Scientific notation: 1.8 × 10⁻⁵."""
    a, e = f"{x:.{n - 1}e}".split("e")
    return f"{a} × 10{sup(int(e))}"


def cc(v):
    """A concentration or pressure as a laboratory writes it: 0.50, 0.010, 0.0125, 1.00."""
    for p in range(2, 9):
        t = f"{v:.{p}f}"
        if abs(float(t) - v) < 1e-9 and len(t.replace(".", "").lstrip("0")) >= 2:
            return t
    return t


def an(word):
    return ("an " if word[0] in "aeiou" else "a ") + word


def neg(s):
    return str(s).replace("-", "−")


def signed(x, places=0):
    return f"{'+' if x > 0 else '−'}{abs(x):,.{places}f}"


def tidy(t, years=False):
    """Commas in 1,000 and above, and "1 day"; years are left alone."""
    keep = lambda m: m[0] if years or re.search(r"[Ii]n $", t[:m.start()]) and 1900 <= int(m[0]) < 2200 else f"{int(m[0]):,}"
    t = re.sub(r"(?<![\d.,])[1-9]\d{3,}(?!\d)", keep, t)
    return re.sub(r"(?<![\d.,])1 (day|year)s\b", r"1 \1", t)


def ask(rng, prompt, right, wrong, why, stim=None, years=False, **kw):
    fix = lambda t: tidy(t, years)
    return _ask(rng, fix(prompt), fix(right), [(fix(o), fix(n)) for o, n in wrong], fix(why), stim, **kw)


def n3(v):
    """A number inside a note: up to three figures, no zeros at the end."""
    if v and abs(v) < 0.001:
        return sci(v)
    s = sf(v)
    return s.rstrip("0").rstrip(".") if "." in s else s


def num(rng, prompt, val, wrong, why, stim=None, f=sf, *, gap=0.05, check=None, below_zero=False, **kw):
    """``wrong`` holds ``(value, note)`` pairs, best first. Those that round to the answer or to one
    another, or lie within ``gap`` of them, are dropped.

    A note that names a slip must belong to a value that the slip gives. A value that no slip leads
    to has the note ``None``: ``check(value)`` then says what would follow in this very question if
    the value were right, so that a student who picked it sees what it clashes with.

    Beside a positive answer, a value below zero is dropped unless the quantity can have either sign:
    ``below_zero=True``, or options printed with their sign."""
    right, kept, vals = f(val), [], [val]
    for v, note in wrong:
        if v is None or isinstance(v, complex) or not math.isfinite(v):
            continue
        if v < 0 < val and not below_zero and right[0] != "+":
            continue
        if any(abs(v - u) <= gap * max(abs(v), abs(u)) for u in vals) or f(v) in {right, *(o for o, _ in kept)}:
            continue
        note = check(v) if note is None else note
        if not note:
            continue
        vals.append(v)
        kept.append((f(v), note))
    first = {}                                             # a note is used twice only if nothing else is left
    for i, (_, note) in enumerate(kept):
        first.setdefault(note, i)
    pairs = sorted(zip(kept, vals[1:], range(len(kept))), key=lambda t: (first[t[0][1]] != t[2], t[2]))
    below = [p for p, v, _ in pairs if v < val]
    above = [p for p, v, _ in pairs if v > val]
    ks = [k for k in range(4) if k <= len(below) and 3 - k <= len(above)]
    if not ks:
        raise Degenerate("too few wrong answers")
    want = rng.choice((0, 0, 1, 2, 3, 3))                  # many families have no room at one end
    k = min(ks, key=lambda k: (abs(k - want), k))
    return ask(rng, prompt, right, below[:k] + above[:3 - k], why, stim, rank=False, **kw)


def words(rng, prompt, right, wrong, why, stim=None, **kw):
    """Four options in words; ``wrong`` holds three or more ``(option, note)`` pairs."""
    return ask(rng, prompt, right, wrong, why, stim, rank=False, **kw)


def grid(rng, prompt, claims, reasons, note_claim, note_reason, why, stim=None, join=", because ", **kw):
    """Two claims by two reasons; the first of each pair is right."""
    (a, x), (b, y) = claims, reasons
    wrong = [(f"{x}{join}{b}", note_claim), (f"{a}{join}{y}", note_reason), (f"{x}{join}{y}", f"{note_claim} {note_reason}")]
    return ask(rng, prompt, f"{a}{join}{b}", wrong, why, stim, rank=False, **kw)


OUTCOME = {1: "The result comes out too high.", -1: "The result comes out too low.", 0: "The result does not change."}


def mistake(rng, prompt, table_, want, why, stim=None, outcome=OUTCOME, **kw):
    """``table_``: list of (mistake, effect, reason), effect +1, −1 or 0. One with the effect
    ``want`` is right; the wrong ones have other effects, not all the same where possible."""
    right = rng.choice([m for m in table_ if m[1] == want])
    others = {e: [m for m in table_ if m[1] == e] for e in (-1, 0, 1) if e != want}
    a, b = list(others)
    pick = []
    for e in rng.sample([a, b, rng.choice([a, b])], 3):
        pool = [m for m in others[e] if m not in pick] or [m for m in others[a] + others[b] if m not in pick]
        pick.append(rng.choice(pool))
    return ask(rng, prompt, right[0], [(m[0], f"{m[2]} {outcome[m[1]]}") for m in pick],
               f"{right[2]} {why}".strip(), stim, rank=False, **kw)


# =================================================================== AP CHEMISTRY

CHEM = {"tags": ["chemistry"]}

# ------------------------------------------------------------------- Unit 1

def hydrate_formula(rng, d):
    M = rng.choice([111.0, 120.4, 129.8, 142.0, 154.8, 159.6, 208.2])
    x = rng.choice([2, 4, 5, 6, 7])
    n = rng.choice([0.010, 0.015, 0.020, 0.025])
    cruc = rng.randint(1800, 2600) / 100
    m2 = round(cruc + n * M, 2)
    m1 = round(m2 + n * x * 18.0, 2)
    lost, dry = m1 - m2, m2 - cruc
    f = lambda v: f"{v:.0f}"
    wrong = [(round(lost / 18 / ((m1 - cruc) / M)), "The moles of salt come from the mass of the dry solid, not from the mass of the hydrate."),
             (x + 1, None), (x - 1, None), (x + 2, None), (x - 2, None), (x + 3, None)]
    share = lambda v: f"Q·{v if v > 1 else ''}H₂O is {100 * 18 * v / (M + 18 * v):.0f}% water by mass. This sample lost {100 * lost / (lost + dry):.0f}% of its mass."
    wrong = [(w, t) for w, t in wrong if w >= 1]
    return num(rng, f"A student heats the hydrate of a salt Q, written Q·xH₂O, until its mass no longer changes. The table gives the masses. What is the value of x? (Molar masses: Q {M}, H₂O 18.0 g/mol)",
               x, wrong, f"Water lost: {m1:.2f} − {m2:.2f} = {lost:.2f} g, or {lost / 18:.3f} mol. Dry Q: {m2:.2f} − {cruc:.2f} = {dry:.2f} g, or {dry / M:.3f} mol. The ratio is {x} to 1.",
               table("Heating a hydrate", ["Object", "Mass (g)"], [["Empty crucible", f"{cruc:.2f}"], ["Crucible + hydrate", f"{m1:.2f}"], ["Crucible + dry solid", f"{m2:.2f}"]]), f, gap=0.0, check=share, **CHEM)


HYDRATE_SLIPS = [
    ("Heating was stopped while some water was still held in the solid", -1, "Water that stays in the solid is not counted as lost, and it is weighed as dry salt."),
    ("The hot solid was left in open, humid air for an hour before it was weighed", -1, "The dry salt takes up water again, so less water seems to have been lost."),
    ("Some of the solid jumped out of the crucible while it was being heated", 1, "The lost solid is counted as water, and less dry salt is weighed."),
    ("The solid was heated so strongly that the salt itself gave off a gas", 1, "The gas from the salt is counted as water."),
    ("The empty crucible was wet when it was first weighed", 1, "That water leaves on heating. The dry salt seems lighter than it is, so there are fewer moles of it to divide by."),
    ("The student began with a larger sample of the hydrate than the directions called for", 0, "A larger sample holds more water and more salt in the same ratio."),
    ("The balance read 0.20 g too high every time it was used", 0, "Both masses are found by subtraction, and the same error in each reading cancels."),
]


def hydrate_error(rng, d):
    want = rng.choice([-1, 1])
    return mistake(rng, "To find x in the formula MSO₄·xH₂O, a student weighs an empty crucible, weighs it again with the hydrate, heats it, and weighs it a last time. "
                        f"Which mistake would make the calculated value of x too {'large' if want > 0 else 'small'}?",
                   HYDRATE_SLIPS, want, "x is the moles of water lost divided by the moles of dry salt.", **CHEM)


def two_salt_mixture(rng, d):
    kind = rng.choice(["carbonate", "chloride"])
    if kind == "carbonate":
        (A, MA), (B, MB), ma, part = ("MgCO₃", 84.3), ("CaCO₃", 100.1), 44.0, "CO₂"
    else:
        (A, MA), (B, MB), ma, part = ("NaCl", 58.4), ("KCl", 74.6), 35.5, "chloride"
    if rng.random() < 0.5:
        ask_for, other = A, B
    else:
        ask_for, other = B, A
    p = rng.choice([20, 25, 30, 35, 40, 60, 65, 70, 75, 80])       # percent of A by mass
    tot = rng.choice([10.00, 20.00, 5.00])
    a = tot * p / 100
    out = a / MA * ma + (tot - a) / MB * ma
    if kind == "carbonate":
        text = f"A {tot:.2f} g mixture of MgCO₃ and CaCO₃ is heated until both have broken down completely into a metal oxide and CO₂. The mass of CO₂ given off is {out:.2f} g."
    else:
        text = f"A {tot:.2f} g mixture of NaCl and KCl is found to contain {out:.2f} g of chloride."
    # solve from the printed mass, not the hidden one
    fa, fb = ma / MA, ma / MB
    shown = round(out, 2)
    a2 = (shown - fb * tot) / (fa - fb)
    pa = 100 * a2 / tot
    if abs(pa - p) > 1.0:
        raise Degenerate
    ans = p if ask_for == A else 100 - p
    Mx = MA if ask_for == A else MB
    f = lambda v: f"{v:.0f}%"
    molar = 100 * (a / MA) / (a / MA + (tot - a) / MB)
    return num(rng, f"{text} About what percent of the mixture, by mass, is {ask_for}? (Molar masses: {A} {MA}, {B} {MB}, {'CO₂ 44.0' if kind == 'carbonate' else 'Cl 35.5'} g/mol)",
               ans, [(100 - ans, f"That is the percent of {other}."), (50, None),
                     (100 * shown / tot, f"That is the percent of the mixture that is {part}."), (100 * shown / ma * Mx / tot if shown / ma * Mx < tot else None, f"That treats all of the {part} as coming from {ask_for}."),
                     (molar if ask_for == A else 100 - molar, "That is the percent by moles."), (ans / 2, None),
                     (ans + 15 if ans < 80 else None, None), (ans - 15 if ans > 20 else None, None)],
               f"Let m be the grams of {A}. Then m({ma}/{MA}) + ({tot:.2f} − m)({ma}/{MB}) = {shown:.2f}, which gives m ≈ {a2:.2f} g, or about {p}% {A} and {100 - p}% {B}.", None, f, gap=0.08, check=lambda v: f"A mixture with {f(v)} {ask_for} would {'give off' if kind == 'carbonate' else 'contain'} {tot * (v / 100 * ma / Mx + (1 - v / 100) * ma / (MA + MB - Mx)):.2f} g of {part}, not {shown:.2f} g.", **CHEM)


# Molar ionization energies, kJ/mol, rounded to the nearest 10 (docs/fact-checks.md).
IONIZATION = {"Na": (1, [500, 4560, 6910, 9540, 13350]), "Mg": (2, [740, 1450, 7730, 10540, 13630]), "Al": (3, [580, 1820, 2740, 11580, 14840]),
              "K": (1, [420, 3050, 4420, 5880, 7980]), "Ca": (2, [590, 1150, 4910, 6490, 8150])}


def formula(cat, qc, an, qa):
    g = math.gcd(qc, qa)
    a, b = qa // g, qc // g
    return f"{cat}{sub(a) if a > 1 else ''}{an}{sub(b) if b > 1 else ''}"


def ionization_table(rng, d):
    el = rng.choice(list(IONIZATION))
    q, e = IONIZATION[el]
    an_, qa, name = rng.choice([("O", 2, "oxygen"), ("N", 3, "nitrogen"), ("Cl", 1, "chlorine"), ("S", 2, "sulfur")])
    right = formula("X", q, an_, qa)
    opts = [(formula("X", k, an_, qa), f"That takes the ion of X as X{sup(k) if k > 1 else ''}⁺. The largest jump in the table comes after electron {q}, not after electron {k}.") for k in (1, 2, 3, 4) if k != q]
    swap = formula("X", qa, an_, q)
    opts = [o for o in opts if o[0] != swap] + ([(swap, "The charges are right, but they do not cancel in this ratio: the subscripts are switched.")] if swap != right else [])
    rng.shuffle(opts)
    jump = max(range(1, 5), key=lambda i: e[i] / e[i - 1])
    return words(rng, f"The table lists the energy needed to remove five electrons, one after another, from an atom of element X. What is the formula of the compound that X forms with {name}?",
                 right, opts,
                 f"The largest jump comes after electron {jump}, so X has {q} valence electron{'s' if q > 1 else ''} and forms {'X⁺' if q == 1 else 'X' + sup(q) + '⁺'}. With {an_}{sup(qa) if qa > 1 else ''}⁻ that gives {right}.",
                 table("Ionization energies of element X", ["Electron", "Energy (kJ/mol)"], [[i + 1, f"{v:,}"] for i, v in enumerate(e)]), **CHEM)


def isoelectronic_ions(rng, d):
    gas, z = rng.choice([("neon", 10), ("argon", 18), ("krypton", 36)])
    p, n = rng.choice([(1, 1), (1, 2), (2, 1), (2, 2), (3, 1), (3, 2), (2, 3), (3, 3), (1, 3)])
    ion = lambda s, q, sign: f"{s}{sup(q) if q > 1 else ''}{sign}"
    X, Y = ion("X", p, "⁺"), ion("Y", n, "⁻")
    diff = p + n
    bad = rng.choice([v for v in (abs(p - n), p, n, diff + 1) if v != diff and v > 0])
    pl = lambda v: f"X has {v} more proton{'s' if v > 1 else ''} than Y"
    return grid(rng, f"The ions {X} and {Y} each have the same number of electrons as an atom of {gas}. Which statement about them is correct?",
                (pl(diff), pl(bad)), (f"{Y} is the larger ion", f"{X} is the larger ion"),
                f"X lost {p} electron{'s' if p > 1 else ''} to reach {z} and Y gained {n}, so their nuclei differ by {p} + {n}.", "The same number of electrons is held less tightly by fewer protons, which makes that ion larger.",
                f"X has {z} + {p} = {z + p} protons and Y has {z} − {n} = {z - n}, a difference of {diff}. With equal numbers of electrons, the ion with fewer protons, {Y}, is larger.", join=", and ", **CHEM)


# ------------------------------------------------------------------- Unit 2

def lattice_table(rng, d):
    """Charge and distance pull in different directions; energy of a pair goes as q₁q₂/r. The two ions of
    a compound have equal charges: only then can four compounds share one type of crystal."""
    rows = []
    for i in range(4):
        qc = qa = rng.choice([1, 1, 2, 2, 3])
        rc, ra = rng.choice(range(60, 151, 10)), rng.choice(range(130, 221, 10))
        rows.append((qc, qa, rc, ra))
    s = [a * b / (r1 + r2) for a, b, r1, r2 in rows]
    if len({round(1e4 * v) for v in s}) < 4:
        raise Degenerate
    order = sorted(range(4), key=lambda i: s[i])
    names = [f"Compound {i + 1}" for i in range(4)]
    stim = table("Four ionic compounds with the same type of crystal", ["", "Charges", "Cation (pm)", "Anion (pm)"],
                 [[i + 1, f"{a}+, {b}−", r1, r2] for i, (a, b, r1, r2) in enumerate(rows)])
    if rng.random() < 0.5:
        top = rng.random() < 0.5
        i, j = (order[3], order[2]) if top else (order[0], order[1])
        if abs(s[i] - s[j]) < 0.12 * max(s[i], s[j]):
            raise Degenerate
        if rows[i][0] != rows[j][0]:                         # the charges alone must not settle it
            raise Degenerate
        dist = [r1 + r2 for *_, r1, r2 in rows]
        easy = dist.index(min(dist) if top else max(dist))
        if easy == i:                                        # nor the distances alone
            raise Degenerate
        q = "highest" if top else "lowest"
        return words(rng, f"The table gives the charges and the radii of the ions in four compounds. Which compound should have the {q} melting point?", names[i],
                     [(names[k], f"Compare (charge × charge) ÷ (sum of the radii): {s[k] * 100:.2f} here against {s[i] * 100:.2f} for {names[i]}, in the same units.") for k in range(4) if k != i],
                     f"The attraction between neighboring ions grows with the product of the charges and falls with the distance between their centers. The values of q₁q₂/r, times 100, are " + ", ".join(f"{v * 100:.2f}" for v in s) + f", so {names[i]} is held together {'most' if top else 'least'} strongly.", stim, **CHEM)
    i, j = rng.sample(range(4), 2)
    ratio = s[i] / s[j]
    if not 1.3 < ratio < 6:
        raise Degenerate
    (a, b, r1, r2), (c, e, r3, r4) = rows[i], rows[j]
    f = lambda v: f"{v:.1f} times"
    return num(rng, f"The table gives the charges and the radii of the ions in four compounds. The energy needed to pull one pair of neighboring ions apart is proportional to the product of their charges divided by the distance between their centers. About how many times as large is that energy in {names[i]} as in {names[j]}?",
               ratio, [(a * b / (c * e), "That compares the charges alone; divide by the distances as well."), ((r3 + r4) / (r1 + r2), "That compares the distances alone; the charges matter too."),
                       (a * b / (c * e) * (r1 + r2) / (r3 + r4), "A greater distance makes the energy smaller, not larger."), (1 / ratio, "That is the ratio turned upside down."),
                       ((a + b) / (c + e) * (r3 + r4) / (r1 + r2), "Multiply the charges of the two ions; do not add them."), (a * b / (c * e) * ((r3 + r4) / (r1 + r2)) ** 2, "The force depends on the square of the distance; the energy depends on the distance itself."),
                       (a * b / (c * e) * r3 / r1, "Use the distance between centers, the sum of the two radii.")],
               f"{names[i]}: {a} × {b} ÷ ({r1} + {r2}) = {s[i]:.5f}. {names[j]}: {c} × {e} ÷ ({r3} + {r4}) = {s[j]:.5f}. The ratio is {ratio:.1f}.", stim, f, gap=0.07, **CHEM)


def bond_wells(rng, d):
    """Potential energy against distance: depth is bond energy, position is bond length."""
    r1, r2 = rng.choice([(100, 160), (110, 180), (120, 200), (130, 190)])
    deep, shallow = rng.choice([(800, 400), (700, 300), (600, 300), (900, 500), (500, 200)])
    lab = rng.sample(["Molecule 1", "Molecule 2"], 2)
    # the deeper well is the one farther out, so depth and position do not agree
    a = 0.028
    morse = lambda D, r0: (lambda r: D * ((1 - math.exp(-a * (r - r0))) ** 2 - 1))
    curves = sorted([(lab[0], deep, r2), (lab[1], shallow, r1)])
    lines = [F.fn(n, morse(D, r0), r0 - 24, 400, n=60, **s) for (n, D, r0), s in zip(curves, ({}, {"style": "dashed"}))]
    stim = F.stimulus(F.graph("Energy of two pairs of atoms", "Distance between nuclei (pm)", "Energy (kJ/mol)", (0, 400, 50), (-1000, 200, 200), lines=lines, legend=True,
                              alt=f"{curves[0][0]}: the energy is lowest, −{curves[0][1]} kJ/mol, at {curves[0][2]} pm. {curves[1][0]}: the energy is lowest, −{curves[1][1]} kJ/mol, at {curves[1][2]} pm. Both curves rise steeply at shorter distances and approach zero at long ones."))
    if rng.random() < 0.5:
        return grid(rng, "The graph shows the potential energy of two pairs of bonded atoms. Which molecule has the stronger bond, and what in the graph shows it?",
                    (lab[0], lab[1]), ("the lowest point of its curve is farther below zero", "the lowest point of its curve is at a shorter distance"),
                    "The strength of a bond is the energy needed to climb from the lowest point to zero.", "The distance at the lowest point is the length of the bond, and a shorter bond is not stronger here.",
                    f"It takes {deep} kJ/mol to separate the atoms of {lab[0]} and {shallow} kJ/mol for {lab[1]}. Shorter bonds are often stronger, but the graph shows that this pair is an exception.", stim, **CHEM)
    n1, n2 = rng.choice([(1, 2), (2, 1), (2, 3), (3, 1), (1, 3)])
    D, D2 = (deep, shallow)
    val = n1 * D + n2 * D2
    f = lambda v: f"{v:,.0f} kJ"
    return num(rng, f"The graph shows the potential energy of two pairs of bonded atoms. How much energy is needed to break all of the bonds in {WORDS[n1]} mole{'s' if n1 > 1 else ''} of {lab[0]} and {WORDS[n2]} mole{'s' if n2 > 1 else ''} of {lab[1]}, all in the gas phase?", val,
               [(n1 * D2 + n2 * D, "The two molecules are switched. Match each curve with its label."), (D + D2, "Multiply each bond energy by the number of moles."),
                (n1 * r2 + n2 * r1, "Those are the bond lengths. Read the energy at the lowest point."), ((n1 + n2) * D, f"{lab[1]} has a weaker bond; use its own curve."),
                ((n1 + n2) * D2, f"{lab[0]} has a stronger bond; use its own curve."), (abs(n1 * D - n2 * D2), "Breaking bonds takes in energy in both cases, so add the two amounts."), (val * 2, "One mole of molecules holds one mole of these bonds."), (val + D, "Count the moles of each molecule once.")],
               f"The lowest points are at −{deep} kJ/mol for {lab[0]} and −{shallow} kJ/mol for {lab[1]}. The energy needed is {n1}({deep}) + {n2}({shallow}) = {val:,} kJ.", stim, f, **CHEM)


SHAPES = {(2, 0): "linear", (2, 1): "bent", (2, 2): "bent", (2, 3): "linear", (3, 0): "trigonal planar", (3, 1): "trigonal pyramidal", (3, 2): "T-shaped", (4, 0): "tetrahedral",
          (4, 1): "seesaw", (4, 2): "square planar", (5, 0): "trigonal bipyramidal", (5, 1): "square pyramidal", (6, 0): "octahedral"}


def species(b, q):
    return f"XF{sub(b)}" + ("" if q == 0 else (sup(abs(q)) if abs(q) > 1 else "") + ("⁺" if q > 0 else "⁻"))


def _domains(ve, b, q):
    lone = ve - q - b
    return lone // 2 if lone >= 0 and lone % 2 == 0 else None


def shape_to_shape(rng, d):
    """The shape of one fluoride gives the valence electrons of X, and they give another shape."""
    ve = rng.choice([4, 5, 6, 7, 8])
    known = [(b, q) for b in range(3, 7) for q in (-1, 0, 1) if (b, _domains(ve, b, q)) in SHAPES]
    b1, q1 = rng.choice(known)
    want = [(b, q) for b in range(2, 7) for q in (-1, 0, 1) if (b, _domains(ve, b, q)) in SHAPES and (b, q) != (b1, q1) and b != b1]
    if not want:
        raise Degenerate
    b2, q2 = rng.choice(want)
    l1, l2 = _domains(ve, b1, q1), _domains(ve, b2, q2)
    s1, s2 = SHAPES[(b1, l1)], SHAPES[(b2, l2)]
    if (b1, l1) == (b2, l2):
        raise Degenerate
    near = [SHAPES[k] for k in ((b2, l) for l in range(4)) if k in SHAPES and SHAPES[k] != s2]
    far = [s for s in ("tetrahedral", "trigonal pyramidal", "square planar", "seesaw", "T-shaped", "bent", "octahedral", "trigonal planar", "trigonal bipyramidal") if s != s2]
    opts = list(dict.fromkeys(near))
    count = lambda k: {"linear": 2, "bent": 2, "trigonal planar": 3, "trigonal pyramidal": 3, "T-shaped": 3, "tetrahedral": 4, "seesaw": 4, "square planar": 4, "trigonal bipyramidal": 5, "square pyramidal": 5, "octahedral": 6}[k]
    rng.shuffle(far)
    far.sort(key=lambda k: abs(count(k) - b2))
    for o in far:
        if len(opts) >= 3:
            break
        if o not in opts:
            opts.append(o)
    A = lambda s: s[0].upper() + s[1:]
    ion = lambda q: "molecule" if q == 0 else "ion"
    made = lambda s: next((f"{k[0]} bonds and {pairs(k[1])}" for k in SHAPES if SHAPES[k] == s and k[0] == b2), None)

    def note(o):
        if made(o):
            return f"That shape goes with {made(o)}. Find the valence electrons of X from {species(b1, q1)}, then count the lone pairs that are left in {species(b2, q2)}."
        return f"{(an(o) + ' shape')[0].upper() + (an(o) + ' shape')[1:]} needs {count(o)} atoms around X, and {species(b2, q2)} has {'only ' if count(o) > b2 else ''}{b2}."
    pairs = lambda n: f"{n} lone pair{'s' if n != 1 else ''}" if n else "no lone pairs"
    return words(rng, f"Element X is the central atom of the {ion(q1)} {species(b1, q1)}, which is {s1}. Every bond is a single bond to fluorine. What is the shape of the {ion(q2)} {species(b2, q2)}?",
                 A(s2), [(A(o), note(o)) for o in opts],
                 f"{an(s1)[0].upper() + an(s1)[1:]} {ion(q1)} with {b1} bonds has {pairs(l1)} on X, so X uses {b1} + {2 * l1} = {b1 + 2 * l1} electrons" + (f"; allowing for the charge, X" if q1 else " and") + f" has {ve} valence electrons. In {species(b2, q2)} that leaves {pairs(l2)} beside {b2} bonds: {s2}.", None, **CHEM)


def _other_group(v, b, q, shape):
    """What the fluoride would look like if X had ``v`` valence electrons."""
    left = round(v - q - b)
    start = f"With {v:.0f} valence electron{'s' if round(v) != 1 else ''}, X would have {v - q:.0f} of its own in {species(b, q)}"
    if left < 0:
        return f"{start}, too few for {b} bonds."
    if left % 2:
        return f"{start}. The {b} bonds use {b}, and the {left} left over cannot all be in pairs."
    n = left // 2
    other = SHAPES.get((b, n))
    return f"{start}. The {b} bonds use {b}, which leaves {'no lone pairs' if n == 0 else 'one lone pair' if n == 1 else f'{n} lone pairs'}. The shape would {f'be {other}, not {shape}' if other else f'not be {shape}'}."


def shape_to_group(rng, d):
    ve = rng.choice([3, 4, 5, 6, 7, 8])
    known = [(b, q) for b in range(3, 7) for q in (-1, 0, 1) if (b, _domains(ve, b, q)) in SHAPES and (_domains(ve, b, q) or q)]
    b, q = rng.choice(known)
    l = _domains(ve, b, q)
    s = SHAPES[(b, l)]
    return num(rng, f"In the {'molecule' if q == 0 else 'ion'} {species(b, q)}, every bond is a single bond, and the shape is {s}. How many valence electrons does a neutral atom of X have?", ve,
               [(b + 2 * l if q else b + l, "Allow for the charge of the ion." if q else "A lone pair is two electrons."), (b, "That counts the bonds only; add the electrons in lone pairs, and allow for any charge."),
                (b + 2 * l - q, "The charge is applied the wrong way: a negative ion has gained electrons."), (b + l, None), (ve + 1, None), (ve - 1, None),
                (ve - 2, None), (ve + 2, None)],
               f"{an(s)[0].upper() + an(s)[1:]} {'molecule' if q == 0 else 'ion'} with {b} bonds has {l if l else 'no'} lone pair{'s' if l != 1 else ''} on X, so X has {b} + {2 * l} = {b + 2 * l} electrons of its own there." + ("" if q == 0 else f" The charge means that it has {'lost one' if q > 0 else 'gained one'}, so the neutral atom has {ve}."),
               None, lambda v: f"{v:.0f}", gap=0.0, check=lambda v: _other_group(v, b, q, s), **CHEM)


# order of atoms: list of (bond orders, formal charges); the first is the best structure
RESONANCE = [("N₂O, with the atoms in the order N–N–O", [("N≡N–O", (0, 1, -1)), ("N=N=O", (-1, 1, 0)), ("N–N≡O", (-2, 1, 1))], "oxygen, the most electronegative atom"),
             ("OCN⁻, with the atoms in the order O–C–N", [("O–C≡N", (-1, 0, 0)), ("O=C=N", (0, 0, -1)), ("O≡C–N", (1, 0, -2))], "oxygen, the most electronegative atom"),
             ("SCN⁻, with the atoms in the order S–C–N", [("S=C=N", (0, 0, -1)), ("S–C≡N", (-1, 0, 0)), ("S≡C–N", (1, 0, -2))], "nitrogen, the most electronegative atom")]


def best_resonance(rng, d):
    name, st, where = rng.choice(RESONANCE)
    fc = lambda q: "0" if q == 0 else f"{'+' if q > 0 else '−'}{abs(q)}"
    lab = lambda s, q: f"{s}, with formal charges {fc(q[0])}, {fc(q[1])} and {fc(q[2])}"
    best = st[0]
    false = tuple([-q for q in best[1]]) if any(q > 0 for q in best[1]) else tuple(reversed(best[1]))
    wrong = [(lab(*st[1]), f"Its charges are small, but the negative charge is not on {where}."), (lab(*st[2]), "It has the largest formal charges of the three."), (lab(best[0], false), "Work out the charges again: valence electrons, minus electrons in lone pairs, minus one for each bond.")]
    return words(rng, f"Three structures that obey the octet rule can be drawn for {name}. Which contributes most to the real structure, and what are the formal charges on its atoms, from left to right?",
                 lab(*best), wrong, f"The best structure has the smallest formal charges and puts the negative charge on {where}. For {best[0]} the charges are {fc(best[1][0])}, {fc(best[1][1])} and {fc(best[1][2])}.", None, **CHEM)


# ------------------------------------------------------------------- Unit 3

def _vapor_check(v, V, T, pv, have, liquid, f):
    """What a pressure ``v`` would mean in a flask that ends with or without liquid."""
    if liquid:
        return f"At {f(v)} the vapor would be {'below' if v < pv else 'above'} its equilibrium pressure, with liquid there, so {'more liquid would evaporate' if v < pv else 'some of it would condense'}."
    return f"That pressure takes {sf(v * V / (R * T), 2)} mol of vapor in {V:g} L, and there are {sf(have, 2)} mol of Q in all."


def sealed_flask(rng, d):
    """How much of a liquid evaporates into a closed flask: compare PV/RT with what is there."""
    T = rng.choice([290, 300, 310, 320])
    pv = rng.choice([0.050, 0.080, 0.10, 0.12, 0.15, 0.20, 0.25])
    V = rng.choice([5.0, 10.0, 15.0, 20.0])
    cap = pv * V / (R * T)                                 # moles of vapor that saturate the flask
    mode = rng.choice(["pressure", "volume", "double"])
    f = lambda v: f"{sf(v, 2)} atm"
    base = f"The equilibrium vapor pressure of liquid Q is {cc(pv)} atm at {T} K."
    if mode == "pressure":
        full = rng.random() < 0.5
        n = float(f"{cap * (rng.choice([1.6, 2.0, 2.5]) if full else rng.choice([0.4, 0.5, 0.6])):.2g}")
        would = n * R * T / V
        if not (would > 1.3 * pv if full else would < 0.75 * pv):
            raise Degenerate
        ans = pv if full else would
        return num(rng, f"{base} A {n:g} mol sample of Q is sealed in an empty {V:g} L flask at that temperature. What is the pressure in the flask at equilibrium? (R = 0.0821 L·atm/(mol·K))", ans,
                   [(would, "That is the pressure if all of Q evaporated. The vapor cannot stay above the equilibrium vapor pressure; the rest remains liquid.") if full else (pv, "That needs enough Q to fill the flask with vapor at equilibrium, and there is less."),
                    (would + pv, "Q is the only gas in the flask, so there is one pressure, not two to add."), (abs(would - pv), "The pressure is one of the two values, not the difference between them."), (n / V, "Pressure is nRT/V; the temperature and R are missing."), (ans / 2, None), (ans * V / 22.4, None), (1.0, "The flask holds no air; the vapor is the only gas.")],
                   f"If all of Q evaporated, P would be nRT/V = {sf(would, 2)} atm. " + (f"That is more than the vapor pressure, {cc(pv)} atm, so liquid remains and the pressure is {f(pv)}." if full else f"That is less than {cc(pv)} atm, so all of it does evaporate, and that is the pressure."), None, f, check=lambda v: _vapor_check(v, V, T, pv, n, full, f), **CHEM)
    if mode == "volume":
        n = rng.choice([0.020, 0.030, 0.040, 0.050, 0.060])
        v = n * R * T / pv
        g = lambda x: f"{sf(x, 2)} L"
        return num(rng, f"{base} What is the smallest empty flask in which {n:.3f} mol of Q can evaporate completely at {T} K? (R = 0.0821 L·atm/(mol·K))", v,
                   [(n * 22.4, "One mole fills 22.4 L only at 0°C and 1 atm. Use the vapor pressure of Q."), (n * R * T, "That is the volume at a pressure of 1 atm. The vapor of Q reaches only its vapor pressure."), (n * R * T * pv, "Divide by the pressure; do not multiply."), (n * T / pv / 100, None), (2 * v, None), (v / 2, None), (n * R * (T - 273) / pv, "The temperature in the gas law is in kelvins.")],
                   f"The last drop evaporates when the vapor just reaches {cc(pv)} atm. V = nRT/P = ({n:.3f})(0.0821)({T}) ÷ {pv:.3g} = {sf(v, 2)} L.", None, g, check=lambda v: f"In {g(v)} the {n:.3f} mol of vapor would have a pressure of {sf(n * R * T / v, 2)} atm. " + ("That is above the vapor pressure, so some of Q would stay liquid." if n * R * T / v > pv else "That is below the vapor pressure, so a smaller flask will do."), **CHEM)
    k = rng.choice([2, 3, 4])
    liq = rng.choice([0.5, 1.5, 3.0, 6.0]) * cap            # liquid left before the change
    liq = float(f"{liq:.2g}")
    total = cap + liq
    p_if = total * R * T / (k * V)
    stays = p_if > 1.15 * pv
    if not stays and p_if > 0.85 * pv:
        raise Degenerate
    ans = pv if stays else p_if
    return num(rng, f"{base} A {V:g} L container holds Q vapor in equilibrium with {liq:g} mol of liquid Q. The volume is slowly increased to {k * V:g} L at the same temperature. What is the pressure when equilibrium is reached again? (R = 0.0821 L·atm/(mol·K). Ignore the volume of the liquid.)", ans,
               [(pv / k, "That would hold if no more liquid evaporated. Liquid is there to replace the vapor."), (p_if if stays else pv, f"That would need all of Q to be vapor, and some is still liquid." if stays else "That needs liquid to remain, and there is not enough of it to fill the larger volume."), (pv * k, "A larger volume does not raise the pressure."),
                (liq * R * T / (k * V), "Count the vapor that was already there as well as the liquid."), (ans * 2 / 3, None), (ans * 1.5, None), (p_if * k, "Use the new volume.")],
               f"There are PV/RT = {sf(cap, 2)} mol of vapor and {liq:g} mol of liquid. To fill {k * V:g} L at {cc(pv)} atm takes {sf(cap * k, 2)} mol, and there are {sf(total, 2)} mol. " + ("Liquid remains, so the pressure is still the vapor pressure." if stays else f"All of Q evaporates, and P = nRT/V = {sf(p_if, 2)} atm."), None, f, check=lambda v: _vapor_check(v, k * V, T, pv, total, stays, f), **CHEM)


def chromatography(rng, d):
    front = rng.choice([8.0, 10.0, 12.0])
    rf = rng.sample([0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90], 4)
    dyes = ["Dye 1", "Dye 2", "Dye 3", "Dye 4"]
    dist = [r * front for r in rf]
    first = rng.random() < 0.5
    polar_first = rng.random() < 0.5
    order = sorted(range(4), key=lambda i: rf[i])          # slowest first
    slow, fast = order[0], order[3]
    stim = table("Distance moved by four dyes", ["Dye", "Distance (cm)"], [[i + 1, f"{x:.1f}"] for i, x in enumerate(dist)])
    a, b = ("polar paper", "a nonpolar solvent") if polar_first else ("a sheet coated with a nonpolar wax", "a polar solvent")
    c, e = ("a sheet coated with a nonpolar wax", "a polar solvent") if polar_first else ("polar paper", "a nonpolar solvent")
    i = slow if first else fast
    place = ["the shortest distance", "the third farthest", "the second farthest", "the farthest"]
    why = f"On {a}, the dye that clings to the sheet moves least. The slowest, {dyes[slow]}, is the {'most' if polar_first else 'least'} polar, and the fastest, {dyes[fast]}, the {'least' if polar_first else 'most'}. With {c} and {e} the attractions are reversed, so the order is too."
    return words(rng, f"A mixture of four dyes was separated on {a} with {b}. The table shows how far each dye moved. The separation is repeated on {c} with {e}. Which dye should move the {'farthest' if first else 'shortest distance'} this time?",
                 dyes[i], [(dyes[k], f"It moved {place[order.index(k)]} the first time. The new sheet holds back the dyes that moved far on the first one, so now it should move {place[3 - order.index(k)]}.") for k in range(4) if k != i], why, stim, **CHEM)


def joined_flasks(rng, d):
    v1, v2 = rng.choice([1.0, 2.0, 3.0, 4.0]), rng.choice([1.0, 2.0, 3.0, 4.0])
    p1, p2 = rng.choice([1.0, 1.5, 2.0, 3.0, 4.0]), rng.choice([1.0, 1.5, 2.0, 3.0, 4.0])
    V = v1 + v2
    f = lambda x: f"{sf(x, 3)} atm"
    if rng.random() < 0.5:                                  # 2CO + O2 -> 2CO2
        co, o2 = p1 * v1 / V, p2 * v2 / V
        run = min(co / 2, o2)
        ans = co + o2 - run
        if abs(co / 2 - o2) < 0.02:
            raise Degenerate
        return num(rng, f"A {v1:g} L flask of CO at {p1:.1f} atm is connected by a closed valve to a {v2:g} L flask of O₂ at {p2:.1f} atm. The valve is opened, the gases mix, and a spark sets off the reaction 2CO(g) + O₂(g) → 2CO₂(g), which goes to completion. What is the total pressure after the flasks return to the starting temperature?", ans,
                   [(co + o2, "That is the pressure after mixing and before the reaction. Three moles of gas become two."), (2 * run, "Some of one reactant is left over, and it pushes on the walls too."), (p1 + p2 - min(p1 / 2, p2), "Each gas spreads into both flasks before it reacts, so its pressure falls first."), (p1 + p2, "Each gas spreads into both flasks, so its pressure falls."), ((p1 + p2) / 2, "The flasks need not be equal in size, and the reaction changes the moles of gas."), (co + o2 - 2 * run if co + o2 > 2 * run + 0.01 else None, "Each time the reaction runs, two CO and one O₂ make two CO₂: a loss of one, not two."), (co + o2 + run, "The reaction lowers the number of moles of gas."), ((co + o2) * 2 / 3, "That holds only if neither reactant is left over.")],
                   f"After mixing in {V:g} L: P(CO) = {sf(co)} atm and P(O₂) = {sf(o2)} atm. The limiting reactant is {'CO' if co / 2 < o2 else 'O₂'}. The reaction uses {sf(2 * run)} atm of CO and {sf(run)} atm of O₂ and makes {sf(2 * run)} atm of CO₂, so the total falls by {sf(run)} atm to {f(ans)}.", None, f, gap=0.03, **CHEM)
    # find the unknown pressure
    tot = (p1 * v1 + p2 * v2) / V
    if abs(tot * 100 - round(tot * 100)) > 1e-6 or p1 == p2 or v1 == v2:
        raise Degenerate
    return num(rng, f"A {v1:g} L flask of helium and a {v2:g} L flask of neon at {p2:.1f} atm are joined by a closed valve. When the valve is opened at constant temperature, the total pressure settles at {cc(tot)} atm. What was the pressure in the helium flask before the valve was opened?", p1,
               [(2 * tot - p2 if 2 * tot > p2 else None, "That is right only for flasks of equal size."), (tot * V / v1, "Some of the final pressure comes from the neon."), (tot - p2 * v2 / V, "That is the pressure of helium after it has spread into both flasks."), (abs(tot - p2), "Pressures in separate flasks do not simply subtract; the volumes change."), (tot * V / v2, "Use the helium flask's own volume, and take away the neon first."), (p1 * v1 / v2, "Divide by the volume of the helium flask, not the neon flask."), (p1 + p2, "The two pressures do not add, because each gas spreads out."), (tot, "The pressure in the helium flask changed when the valve was opened.")],
               f"PV is proportional to moles, so p({v1:g}) + ({p2:g})({v2:g}) = ({tot:g})({V:g}). That gives p = {p1:.2f} atm.", None, lambda x: f"{x:.2f} atm", gap=0.03, **CHEM)


VAPOR_SLIPS = [
    ("Drops of water were still on the outside of the flask when it was weighed with the condensed vapor", 1, "The water is counted as part of the vapor's mass."),
    ("The flask was taken out of the bath before the last of the liquid had evaporated", 1, "The liquid that remained is weighed with the vapor."),
    ("The flask holds more than the volume marked on it, and the marked volume was used", 1, "V is in the denominator of mRT/(PV), and the value used is too small."),
    ("The thermometer read 5 degrees below the true temperature of the bath", -1, "T is in the numerator of mRT/(PV), and the value used is too small."),
    ("The barometer read higher than the true air pressure", -1, "P is in the denominator of mRT/(PV), and the value used is too large."),
    ("Some of the condensed liquid was lost when the flask was opened before the last weighing", -1, "The mass of vapor recorded is too small."),
    ("More of the liquid was put in at the start than was needed, and all of the extra boiled away", 0, "The extra vapor leaves through the hole. What fills the flask at the end is the same."),
    ("The flask was left in the boiling bath five minutes longer than necessary", 0, "Once all of the liquid is vapor at the temperature of the bath, waiting changes nothing."),
]


def vapor_mass_error(rng, d):
    want = rng.choice([-1, 1])
    return mistake(rng, "To find the molar mass of a volatile liquid, a student puts some in a flask closed by a cap with a pinhole and heats it in boiling water until the flask holds only vapor. The flask is cooled, dried and weighed, and the molar mass is calculated as mRT/(PV). "
                        f"Which mistake would make the calculated molar mass too {'high' if want > 0 else 'low'}?", VAPOR_SLIPS, want, "", est=130, **CHEM)


def density_mixture(rng, d):
    (g1, m1), (g2, m2) = rng.choice([(("He", 4.0), ("O₂", 32.0)), (("He", 4.0), ("N₂", 28.0)), (("CH₄", 16.0), ("CO₂", 44.0)), (("Ne", 20.0), ("Ar", 40.0)), (("H₂", 2.0), ("N₂", 28.0)), (("N₂", 28.0), ("CO₂", 44.0))])
    x = rng.choice([0.20, 0.25, 0.30, 0.40, 0.60, 0.70, 0.75, 0.80])     # mole fraction of the lighter
    T, P = rng.choice([300, 320, 350, 400]), rng.choice([1.0, 1.5, 2.0])
    M = x * m1 + (1 - x) * m2
    rho = M * P / (R * T)
    shown = float(f"{rho:.3g}")
    M2 = shown * R * T / P
    x2 = (m2 - M2) / (m2 - m1)
    if abs(x2 - x) > 0.01:
        raise Degenerate
    light = rng.random() < 0.5
    ans, who, oth = (x, g1, g2) if light else (1 - x, g2, g1)
    mw = m1 if light else m2
    return num(rng, f"A mixture of {g1} and {g2} has a density of {shown:.3g} g/L at {T} K and {P:.1f} atm. What is the mole fraction of {who} in the mixture? (Molar masses: {g1} {m1:.1f}, {g2} {m2:.1f} g/mol; R = 0.0821 L·atm/(mol·K))", ans,
               [(1 - ans, f"That is the mole fraction of {oth}."), (ans * mw / M, f"That is the fraction of the mass that is {who}."), (0.5, None), (m1 / m2, "That is the ratio of the molar masses, whatever the mixture."), (M / (m1 + m2), "Average the molar masses with the mole fractions as weights; do not add them."), (ans + 0.12 if ans < 0.8 else None, None), (ans - 0.12 if ans > 0.2 else None, None), (1 - ans * mw / M, f"That is the fraction of the mass that is {oth}.")],
               f"M = dRT/P = ({shown:.3g})(0.0821)({T}) ÷ {P:.1f} = {sf(M2)} g/mol on average. With x for {g1}, {m1:g}x + {m2:g}(1 − x) = {sf(M2)}, so x ≈ {x:.2f}" + ("." if light else f" and the fraction of {g2} is {1 - x:.2f}."), None, lambda v: f"{v:.2f}", gap=0.06, check=lambda v: f"With a mole fraction of {v:.2f} for {who}, the average molar mass would be {sf(v * mw + (1 - v) * (m1 + m2 - mw))} g/mol, not {sf(M2)}.", **CHEM)


def beer_alloy(rng, d):
    metal, M, ion = rng.choice([("copper", 63.5, "Cu²⁺"), ("nickel", 58.7, "Ni²⁺"), ("cobalt", 58.9, "Co²⁺")])
    slope = rng.choice([5.0, 8.0, 10.0, 12.0])
    V1, a, V2 = rng.choice([(100.0, 10.0, 100.0), (250.0, 10.0, 100.0), (250.0, 25.0, 100.0), (100.0, 5.0, 50.0), (100.0, 20.0, 100.0)])
    pct = rng.choice([24, 32, 45, 55, 62, 70, 78, 85])
    mass = rng.choice([0.500, 0.800, 1.000, 1.250, 1.500, 2.000])
    c1 = mass * pct / 100 / M / (V1 / 1000)
    A = slope * c1 * a / V2
    shown = round(A, 3)
    if not 0.08 < shown < 1.2:
        raise Degenerate
    c2 = shown / slope
    p = 100 * c2 * V2 / a * V1 / 1000 * M / mass
    f = lambda v: f"{v:.0f}%"
    k = V2 / a
    low = lambda v: v if v < 99 else None                  # no alloy is more than 100% copper
    return num(rng, f"A {mass:.3f} g piece of an alloy is dissolved in acid, and the solution is made up to {V1:g} mL. A {a:g} mL portion of it is diluted to {V2:g} mL. The absorbance of the diluted solution, due only to {ion}, is {shown:.3f}. A calibration line for {ion} in the same cell is A = ({slope:.1f} M⁻¹)c. What percent of the alloy, by mass, is {metal}? (Molar mass of {metal}: {M} g/mol)", p,
               [(p / k, "That leaves out the second dilution. The solution in the cell is weaker than the first one."), (100 - p, f"That is everything in the alloy but the {metal}."), (low(p * V2 / V1) if V1 != V2 else None, "The metal was dissolved in the first volume; use it with the first concentration."), (p / 2, None), (p * 1.3 if p * 1.3 < 98 else None, None), (low(100 * c2 * k * V1 / 1000), "That is moles, not grams, for each gram of alloy."), (p / 1.3, None), (low(100 * shown), "That is the absorbance as a percent, not the metal.")],
               f"c = {shown:.3f} ÷ {slope:g} = {sf(c2)} M in the cell, and {k:g} times that, {sf(c2 * k)} M, in the first solution. In {V1:g} mL that is {sf(c2 * k * V1 / 1000)} mol, or {sf(c2 * k * V1 / 1000 * M)} g of {metal}: {f(p)} of {mass:.3f} g.", None, f, gap=0.08, est=150, check=lambda v: f"An alloy with {f(v)} {metal} would give the diluted solution an absorbance of {shown * v / p:.3f}, not {shown:.3f}.", **CHEM)


CELL_SLIPS = [
    ("There was a fingerprint on the clear side of the cell when the sample was read", 1, "The smudge blocks some light, so the absorbance reads too high."),
    ("The cell was rinsed with a more concentrated sample and not emptied completely", 1, "What was left in the cell raises the concentration of the sample that is read."),
    ("The sample was read in a cell twice as wide as the one used for the calibration", 1, "Light passes through more solution, so the absorbance is higher at the same concentration."),
    ("The cell was rinsed with water and still held a little of it when the sample was added", -1, "The water dilutes the sample in the cell."),
    ("The blank used to set the instrument to zero already held a little of the dye", -1, "The dye in the blank is subtracted from the reading."),
    ("The sample was read at a wavelength that the dye absorbs less than the one used for the calibration", -1, "The dye absorbs less of that light, so the absorbance is lower at the same concentration."),
    ("The cell was filled a little higher with the sample than with the standards", 0, "The beam crosses the same width of solution at the same height, so the extra liquid does not matter."),
    ("Twice as much of the sample was prepared as was needed for the reading", 0, "The concentration, and so the absorbance, is the same in any amount of the solution."),
]


def absorbance_error(rng, d):
    want = rng.choice([-1, 1])
    return mistake(rng, "A student measures the absorbance of a dye solution and reads its concentration from a calibration line made earlier with standard solutions. "
                        f"Which mistake would make the reported concentration too {'high' if want > 0 else 'low'}?", CELL_SLIPS, want, "Concentration is read from absorbance, and a higher absorbance gives a higher concentration.", **CHEM)


def shared_ion(rng, d):
    s1, s2, n2 = rng.choice([("NaCl", "CaCl₂", 2), ("NaCl", "AlCl₃", 3), ("KCl", "MgCl₂", 2), ("NaNO₃", "Ca(NO₃)₂", 2), ("KNO₃", "Al(NO₃)₃", 3)])
    ion = "Cl⁻" if "Cl" in s1 else "NO₃⁻"
    c1, c2 = rng.choice([0.10, 0.15, 0.20, 0.30]), rng.choice([0.20, 0.25, 0.30, 0.40, 0.50])
    v1 = rng.choice([50.0, 100.0, 150.0, 200.0])
    v2 = rng.choice([25.0, 50.0, 75.0, 100.0, 150.0, 200.0])
    c = (c1 * v1 + n2 * c2 * v2) / (v1 + v2)
    if abs(c * 100 - round(c * 100)) > 1e-6 or c <= c1 * 1.1:
        raise Degenerate
    if c < c2 * 0.98 and c > c1:
        plain = v1 * (c - c1) / (c2 - c)
    else:
        plain = None
    return num(rng, f"What volume of {c2:.2f} M {s2} must be added to {v1:g} mL of {c1:.2f} M {s1} to make the concentration of {ion} equal to {c:.2f} M? Assume that the volumes add.", v2,
               [(plain, f"That takes the concentration of {ion} in the {s2} solution as {c2:.2f} M; each formula unit gives {n2}."), (v1 * (c - c1) / (n2 * c2), "That leaves out the change in volume: the added solution also dilutes what was there."), (v1 * c1 / (n2 * c2), f"That makes the moles of {ion} from the two salts equal, which is not what is asked."), (v1 * c / (n2 * c2), f"The first solution already holds some {ion}, and the volume grows."), (v1 * c1 / c, "That is a dilution with water."), (n2 * v2, f"Each mole of {s2} gives {n2} moles of {ion}, so less of it is needed, not more."), (v2 * 1.5, None), (v2 / 1.5, None)],
               f"[{ion}] is {n2} × {c2:.2f} = {n2 * c2:.2f} M in the second solution. Then ({c1:.2f})({v1:g}) + ({n2 * c2:.2f})V = {c:.2f}({v1:g} + V), so V = {v2:g} mL.", None, lambda x: f"{sf(x, 3)} mL" if x < 100 else f"{x:.0f} mL", check=lambda v: f"With {n3(v)} mL, [{ion}] would be {sf((c1 * v1 + n2 * c2 * v) / (v1 + v))} M, not {c:.2f} M.", **CHEM)


# ------------------------------------------------------------------- Unit 4

def ratio_curve(rng, d):
    """Continuous variation: the volumes at the greatest mass of solid give the formula."""
    qm, qa = rng.choice([(2, 1), (1, 2), (2, 3), (3, 2), (3, 1), (1, 3), (1, 1)])
    fm = lambda a, b: f"M{sub(a) if a > 1 else ''}A{sub(b) if b > 1 else ''}"
    a, b = qa // math.gcd(qm, qa), qm // math.gcd(qm, qa)      # atoms of M and A in the formula
    tot = 12.0
    c = 0.10
    mm = rng.choice([120, 150, 200, 240])
    vs = [2, 3, 4, 6, 8, 9, 10]
    peak = tot * a / (a + b)
    rows = []
    for v in vs:
        n = min(c * v / a, c * (tot - v) / b) / 1000
        rows.append([v, f"{tot - v:g}", f"{n * mm * 1000:.0f}"])
    if peak not in vs:
        raise Degenerate
    at = {fm(x, y): x / (x + y) * tot for x, y in ((1, 1), (1, 2), (2, 1), (2, 3), (3, 2), (1, 3), (3, 1)) if (x, y) != (a, b)}
    opts = list(at)
    first = [fm(b, a)] if a != b else []
    rest = [o for o in opts if o not in first]
    rng.shuffle(rest)
    return words(rng, "Solutions of a metal ion, M, and of an anion, A, have the same molar concentration. They are mixed in different proportions, always 12 mL in all, and the solid that forms is dried and weighed. What is the formula of the solid?",
                 fm(a, b), [(o, f"That solid would be heaviest with {at[o]:g} mL of M and {tot - at[o]:g} mL of A, when neither ion is left over." if o not in first else "The ratio is right, but M and A are switched.") for o in first + rest[:3 - len(first)]],
                 f"The most solid forms with {peak:g} mL of M and {tot - peak:g} mL of A, when both ions are used up. The concentrations are equal, so the moles are in the ratio {peak:g} : {tot - peak:g} = {a} : {b}, and the solid is {fm(a, b)}.",
                 table("Solid formed from 12 mL of mixture", ["M (mL)", "A (mL)", "Solid (mg)"], rows), **CHEM)


def back_titration(rng, d):
    name, base, M, k = rng.choice([("a sample of limestone", "CaCO₃", 100.1, 2), ("a piece of eggshell", "CaCO₃", 100.1, 2), ("an antacid tablet", "Mg(OH)₂", 58.3, 2), ("an antacid tablet", "NaHCO₃", 84.0, 1)])
    ca, va = rng.choice([0.500, 0.400, 1.000]), rng.choice([25.0, 40.0, 50.0])
    cb = rng.choice([0.100, 0.200, 0.250])
    vb = rng.randint(100, 400) / 10
    m = rng.randint(50, 150) / 100
    used = ca * va / 1000 - cb * vb / 1000
    pct = 100 * used / k * M / m
    if not 30 < pct < 95 or used < 0.002:
        raise Degenerate
    eq = {"CaCO₃": "CaCO₃ + 2HCl → CaCl₂ + H₂O + CO₂", "Mg(OH)₂": "Mg(OH)₂ + 2HCl → MgCl₂ + 2H₂O", "NaHCO₃": "NaHCO₃ + HCl → NaCl + H₂O + CO₂"}[base]
    f = lambda v: f"{v:.0f}%"
    g = lambda n: 100 * n * M / m if 100 * n * M / m < 99 else None      # no sample is more than 100% anything
    return num(rng, f"{name[0].upper() + name[1:]} of mass {m:.2f} g is dropped into {va:g} mL of {ca:.3f} M HCl. Its {base} reacts completely: {eq}. The acid that is left over needs {vb:.1f} mL of {cb:.3f} M NaOH to be neutralized. What percent of the sample, by mass, is {base}? (Molar mass: {M} g/mol)", pct,
               [(g(used / k * k * k) if k > 1 else g(used / 2), f"The equation uses {k} HCl for each {base}." if k > 1 else f"The equation uses one HCl for each {base}, not two."), (g(cb * vb / 1000 / k), "That is based on the acid left over, not on the acid that reacted with the sample."), (g(ca * va / 1000 / k), "That takes all of the acid as having reacted with the sample; some was left over."), (100 - pct, f"That is the part of the sample that is not {base}."), (g((ca * va + cb * vb) / 1000 / k), "Subtract the acid left over from the acid added; do not add."), (pct * 0.8, None), (pct * 1.2 if pct < 82 else None, None)],
               f"HCl added: {ca * va:.2f} mmol; left over: {cb * vb:.2f} mmol; used by the sample: {used * 1000:.2f} mmol. That is {used * 1000 / k:.2f} mmol of {base}, or {used / k * M:.3f} g, which is {f(pct)} of {m:.2f} g.", None, f, gap=0.06, est=150, check=lambda v: f"{f(v)} of {m:.2f} g is {v / 100 * m / M * 1000:.2f} mmol of {base}, which would use up {v / 100 * m / M * 1000 * k:.2f} mmol of HCl. The sample used {used * 1000:.2f} mmol.", **CHEM)


EQUAL_MASS = [("2Mg + O₂ → 2MgO", ("Mg", 24.3, 2), ("O₂", 32.0, 1)), ("4Al + 3O₂ → 2Al₂O₃", ("Al", 27.0, 4), ("O₂", 32.0, 3)), ("N₂ + 3H₂ → 2NH₃", ("N₂", 28.0, 1), ("H₂", 2.0, 3)), ("2Fe + 3Cl₂ → 2FeCl₃", ("Fe", 55.8, 2), ("Cl₂", 71.0, 3)),
              ("CH₄ + 2O₂ → CO₂ + 2H₂O", ("CH₄", 16.0, 1), ("O₂", 32.0, 2)), ("2Al + 3Cl₂ → 2AlCl₃", ("Al", 27.0, 2), ("Cl₂", 71.0, 3)), ("S + O₂ → SO₂", ("S", 32.1, 1), ("O₂", 32.0, 1)), ("Zn + S → ZnS", ("Zn", 65.4, 1), ("S", 32.1, 1))]


def equal_masses(rng, d):
    eq, A, B = rng.choice([e for e in EQUAL_MASS if e[0] != "S + O₂ → SO₂"])
    m = rng.choice([10.0, 12.0, 15.0, 20.0, 24.0, 30.0, 40.0])
    ka, kb = m / A[1] / A[2], m / B[1] / B[2]
    lim, exc = (A, B) if ka < kb else (B, A)
    k = min(ka, kb)
    left = m - k * exc[2] * exc[1]
    f = lambda v: f"{sf(v, 3)} g"
    used = f"{m - left:.{len(sf(left, 3).partition('.')[2])}f}"           # as many decimals as the answer
    return num(rng, f"Equal masses of {A[0]} and {B[0]}, {m:g} g of each, react as completely as possible: {eq}. What mass of the reactant in excess is left? (Molar masses: {A[0]} {A[1]}, {B[0]} {B[1]} g/mol)", left,
               [(k * exc[2] * exc[1], "That is the mass of the excess reactant that was used up."), (m - k * exc[1] * lim[2] if m > k * exc[1] * lim[2] else k * exc[1] * lim[2], "The coefficients in the equation are switched."), (m - m / lim[1] * exc[1] if m > m / lim[1] * exc[1] else m / lim[1] * exc[1], "That uses the reactants mole for mole; the equation has other coefficients."), (2 * m - 2 * left if 2 * m > 2 * left else None, "That is the mass that reacted, not the mass left over."), (m, "Some of the reactant in excess does react."), (left / 2, None), (m + left if left < m else None, "Start from the mass of one reactant, not the two together.")],
               f"{lim[0]} is limiting: {m:g} ÷ {lim[1]} = {sf(m / lim[1])} mol, which needs {sf(m / lim[1])} × {exc[2]}/{lim[2]} = {sf(k * exc[2])} mol of {exc[0]}, or {used} g. That leaves {m:g} − {used} = {f(left)}.", None, f, gap=0.06, check=lambda v: f"Then {n3(m - v)} g of {exc[0]} would have reacted, and that takes {n3((m - v) / exc[1] / exc[2] * lim[2] * lim[1])} g of {lim[0]}. There are only {m:g} g.", **CHEM)


# salt 1 (ion that precipitates, count), salt 2, precipitate, ratio cation:anion
PRECIPS = [("AgNO₃", "Ag⁺", 1, "CaCl₂", "Cl⁻", 2, "AgCl", 1, 1), ("AgNO₃", "Ag⁺", 1, "NaCl", "Cl⁻", 1, "AgCl", 1, 1), ("Pb(NO₃)₂", "Pb²⁺", 1, "KI", "I⁻", 1, "PbI₂", 1, 2), ("BaCl₂", "Ba²⁺", 1, "Na₂SO₄", "SO₄²⁻", 1, "BaSO₄", 1, 1), ("CaCl₂", "Ca²⁺", 1, "Na₃PO₄", "PO₄³⁻", 1, "Ca₃(PO₄)₂", 3, 2), ("BaCl₂", "Ba²⁺", 1, "Al₂(SO₄)₃", "SO₄²⁻", 3, "BaSO₄", 1, 1)]


def ion_left_over(rng, d):
    s1, i1, n1, s2, i2, n2, ppt, a, b = rng.choice(PRECIPS)
    c1, c2 = rng.choice([0.10, 0.20, 0.30, 0.40]), rng.choice([0.10, 0.15, 0.20, 0.30])
    v1, v2 = rng.choice([25.0, 50.0, 75.0, 100.0]), rng.choice([25.0, 50.0, 75.0, 100.0])
    m1, m2 = n1 * c1 * v1, n2 * c2 * v2                     # mmol of each ion
    k = min(m1 / a, m2 / b)
    l1, l2 = m1 - a * k, m2 - b * k
    if max(l1, l2) < 0.8:
        raise Degenerate
    ion, left, start, c0, coef = (i1, l1, m1, c1, n1) if l1 > l2 else (i2, l2, m2, c2, n2)
    V = v1 + v2
    ans = left / V
    simple = abs(c1 * v1 - c2 * v2)
    f = lambda x: f"{sf(x, 2)} M"
    return num(rng, f"{v1:g} mL of {c1:.2f} M {s1} is mixed with {v2:g} mL of {c2:.2f} M {s2}. {ppt} precipitates until almost none of one ion is left. What is the concentration of the {ion} that remains in solution?", ans,
               [(start / V, f"That is the {ion} before any of it precipitates."), (left / (v1 if ion == i1 else v2), "Divide by the volume of the whole mixture."), (simple / V if simple > 0.1 else None, "Count the ions that each formula unit gives, and the ratio in which they form the solid."), (coef * c0, f"That is the {ion} in the solution before mixing."), (min(m1, m2) / V, "That is the amount that reacted, not the amount left."), (ans * 2, None), (ans / 2, None), ((m1 + m2) / V, "The ions remove each other from solution; do not add them.")],
               f"There are {m1:g} mmol of {i1} and {m2:g} mmol of {i2}. They form {ppt} in the ratio {a} to {b}, which uses up the {i2 if ion == i1 else i1} and {sf((a if ion == i1 else b) * k)} mmol of {ion}. The {sf(left)} mmol left over is in {V:g} mL: {f(ans)}.", None, f, gap=0.06, check=lambda v: f"In {V:g} mL that would be {sf(v * V)} mmol of {ion}. After the solid forms, {sf(left)} mmol is left.", **CHEM)


def conductivity(rng, d):
    cb, vb = rng.choice([0.010, 0.020, 0.050]), rng.choice([20.0, 25.0, 40.0, 50.0])
    ca = rng.choice([x for x in (0.010, 0.020, 0.040, 0.050, 0.100) if 8 <= cb * vb / x <= 60 and x != cb])
    v = cb * vb / ca
    acid = "H₂SO₄"
    f = lambda x: f"After {x:g} mL"
    bad = rng.choice([2 * v, v / 2])
    return grid(rng, f"A light bulb is wired so that it shines when the solution between two electrodes conducts. The electrodes stand in {vb:g} mL of {cb:.3f} M Ba(OH)₂, and {ca:.3f} M {acid} is added drop by drop. The products are solid BaSO₄ and water. When is the bulb dimmest?",
                (f(v), f(bad)), ("almost all of the ions have left the solution", "the solution holds only the ions of a dissolved salt"),
                "One mole of Ba(OH)₂ reacts with one mole of H₂SO₄: two H⁺ for its two OH⁻, and one SO₄²⁻ for its Ba²⁺.", "BaSO₄ is a solid here, not a dissolved salt, so its ions no longer carry current.",
                f"Moles are equal when ({cb:.3f})({vb:g}) = ({ca:.3f})V, or V = {v:g} mL. There, Ba²⁺ and SO₄²⁻ are in the solid, and H⁺ and OH⁻ have become water. More acid adds ions, and the bulb brightens again.", **CHEM)


def redox_titration(rng, d):
    ox, half, e = rng.choice([("KMnO₄", "MnO₄⁻ + 8H⁺ + 5e⁻ → Mn²⁺ + 4H₂O", 5), ("K₂Cr₂O₇", "Cr₂O₇²⁻ + 14H⁺ + 6e⁻ → 2Cr³⁺ + 7H₂O", 6)])
    (red, what, M, n, rh) = rng.choice([("Fe²⁺", "iron", 55.8, 1, "Fe²⁺ → Fe³⁺ + e⁻"), ("Sn²⁺", "tin", 118.7, 2, "Sn²⁺ → Sn⁴⁺ + 2e⁻")])
    c = rng.choice([0.0100, 0.0200, 0.0250])
    v = rng.randint(120, 380) / 10
    m = rng.choice([0.500, 0.800, 1.000, 1.200, 1.500])
    nox = c * v / 1000
    r = e / n
    pct = 100 * nox * r * M / m
    if not 8 < pct < 90:
        raise Degenerate
    g = lambda ratio: 100 * nox * ratio * M / m if 100 * nox * ratio * M / m < 99 else None
    f = lambda x: f"{sf(x, 3)}%"
    return num(rng, f"A {m:.3f} g sample of an ore is dissolved so that all of its {what} is present as {red}. The solution needs {v:.1f} mL of {c:.4f} M {ox} for complete reaction. The half-reactions are {half} and {rh}. What percent of the ore, by mass, is {what}? (Molar mass of {what}: {M} g/mol)", pct,
               [(g(1), "The two half-reactions do not have the same number of electrons, so the ions do not react one to one."), (g(1 / r), "The ratio is upside down."), (g(e) if n == 2 else g(e / 2), f"Each {red} gives up {n} electron{'s' if n > 1 else ''}."), (g(e * n) if n == 2 else g(8 if e == 5 else 14), "Match the electrons lost with the electrons gained." if n == 2 else "That is the coefficient of H⁺. Match the electrons."), (pct * 0.7, None), (g(e + n), "Multiply to match the electrons; do not add them."), (pct / 10, None)],
               f"Matching electrons, one {half.split(" ")[0]} ion reacts with {dec(r, 1)} {red}. Moles of {red}: ({c:.4f})({v / 1000:.4f}) × {dec(r, 1)} = {sf(nox * r)}. Mass of {what}: {sf(nox * r * M)} g, which is {f(pct)} of {m:.3f} g.", None, f, est=140, check=lambda v: f"{f(v)} of {m:.3f} g is {sf(v / 100 * m / M)} mol of {what}, which gives up {sf(v / 100 * m / M * n)} mol of electrons. The {ox} takes up {sf(nox * e)} mol.", **CHEM)


# ------------------------------------------------------------------- Unit 5

def two_changes(rng, d):
    """Every pair of trials changes both concentrations, or only one pair changes a single one."""
    m, n = rng.choice([(1, 1), (2, 1), (1, 2), (2, 0), (0, 2), (1, 0), (0, 1), (2, 2)])
    k = rng.choice([0.20, 0.50, 1.0, 2.0, 4.0])
    a, b = rng.choice([0.10, 0.20]), rng.choice([0.10, 0.20])
    x, y, z = rng.choice([(2, 3, 3), (3, 2, 2), (2, 3, 2), (2, 4, 2), (3, 2, 3), (2, 4, 3)])
    trials = [(a, b), (a * x, b), (a * y, b * z)]            # third trial changes both
    rate = lambda p, q: k * p ** m * q ** n
    p, q = rng.choice([(a * 4, b * 2), (a * 2, b * 4), (a * 3, b * 4), (a * 4, b * 3), (a * 5, b * 2)])
    rows = [[i + 1, f"{u:.2f}", f"{v:.2f}", sf(rate(u, v), 2)] for i, (u, v) in enumerate(trials)]
    ans = rate(p, q)
    f = lambda v: f"{sf(v, 2)} M/s"
    base = rate(a, b)
    pa, qb = p / a, q / b
    alt = {(i, j): base * pa ** i * qb ** j for i in range(3) for j in range(3) if (i, j) != (m, n)}
    wrong = [(v, f"That fits order {i} in A and order {j} in B. Check those orders against all three trials.") for (i, j), v in alt.items() if i + j]
    rng.shuffle(wrong)
    ordn = {0: "zero", 1: "first", 2: "second"}
    return num(rng, f"The table gives the initial rate of the reaction A + B → C in three trials. What is the initial rate when [A] = {p:.2f} M and [B] = {q:.2f} M?", ans, wrong,
               f"From trials 1 and 2 the reaction is {ordn[m]} order in A. From trial 1 to trial 3, [A] is multiplied by {y}, which alone multiplies the rate by {y ** m}; the rate rises {y ** m * z ** n} times, so B, multiplied by {z}, accounts for {z ** n}: {ordn[n]} order. From trial 1 the rate is multiplied by {pa:g}{sup(m)} × {qb:g}{sup(n)} = {pa ** m * qb ** n:g}: {sf(base, 2)} × {pa ** m * qb ** n:g} = {sf(ans, 2)} M/s.",
               table("Initial rates", ["Trial", "[A] (M)", "[B] (M)", "Rate (M/s)"], rows), f, gap=0.02, **CHEM)


def squeeze_rate(rng, d):
    m, n = rng.choice([(1, 1), (2, 1), (1, 2), (0, 2), (2, 0), (1, 0)])
    v = rng.choice([2, 3])                                  # volume divided by v
    side, frac = rng.choice([("A", 2), ("B", 2), ("A", 3), ("B", 3)])
    from fractions import Fraction as Fr
    out = Fr(v) ** (m + n) / Fr(frac) ** (m if side == "A" else n)
    s = lambda x: "The same as before" if x == 1 else f"{x} times as fast" if x > 1 else f"{x} as fast"
    law = "rate = k" + "".join(f"[{c}]{sup(e) if e > 1 else ''}" for c, e in (("A", m), ("B", n)) if e)
    cands = [(Fr(v) ** (m + n), f"That leaves out the change in the amount of {side}."), (1 / Fr(frac) ** (m if side == "A" else n), "That leaves out the smaller volume, which raises every concentration."), (Fr(1, v) ** (m + n) / Fr(frac) ** (m if side == "A" else n), "A smaller volume raises the concentrations."), (Fr(v) ** (m + n) / Fr(frac), f"Raise the change in [{side}] to its order in the rate law."), (Fr(v, frac), "Raise each change to the order in the rate law."), (Fr(v) / Fr(frac) ** (m if side == "A" else n), f"The volume changes both concentrations; add up the orders."), (Fr(v) ** (m + n) * Fr(frac) ** (m if side == "A" else n), f"The amount of {side} is reduced, not increased."), (Fr(v) ** 3, "Use the orders in the rate law, not the number of substances.")]
    part = {2: "half", 3: "two thirds"}[frac]
    o = m if side == "A" else n
    left = f"1/{frac}" if o == 1 else f"(1/{frac}){sup(o)} = {1 / Fr(frac) ** o}"
    return num(rng, f"The gases A and B react with the rate law {law}. A mixture of them is squeezed into {'half' if v == 2 else 'one third'} of its volume at constant temperature, and at the same moment {part} of the {side} is removed. How does the new rate compare with the rate before?",
               float(out), [(float(c), t) for c, t in cands], f"The smaller volume multiplies both concentrations by {v}, and the rate by {v}{sup(m + n)} = {v ** (m + n)}. Leaving {'one half' if frac == 2 else 'one third'} of the {side} multiplies the rate by {left}. Together: {out}.",
               None, lambda x: s(Fr(x).limit_denominator(200)), gap=0.0, **CHEM)


def later_decay(rng, d):
    th = rng.choice([4, 5, 6, 8, 12, 15, 20])
    n1, n2 = rng.choice([(2, 3), (3, 2), (2, 4), (3, 1), (3, 4), (2, 1), (4, 2)])
    c0 = rng.choice([0.80, 0.64, 1.60, 0.96, 1.28])
    c1, c2 = c0 / 2 ** n1, c0 / 2 ** (n1 + n2)
    t1, t2 = n1 * th, n2 * th
    g = lambda v: f"{cc(v)} M"
    f = lambda v: f"{v:g} min"
    return num(rng, f"The breakdown of a drug in solution is first order. Its concentration falls from {g(c0)} to {g(c1)} in {t1} minutes. How much longer will it take to fall to {g(c2)}?", t2,
               [(t1 + t2, f"That is the time from the start. The question asks how much longer after reaching {g(c1)}."), (round(t1 * (c1 - c2) / (c0 - c1), 1), "That assumes a constant rate. In a first-order reaction the rate falls with the concentration."), (t1, "The time to fall by the same factor would be the same, but this is a different factor."), (th, "That is one half-life."), (t1 * 2, None), (n2 * t1, f"{t1} minutes is {n1} half-lives, not one."), (t2 + th, "That is one half-life too many."), (t2 - th if n2 > 1 else None, "That is one half-life too few.")],
               f"{g(c0)} to {g(c1)} is a factor of {2 ** n1}, or {n1} half-lives, so one half-life is {th} min. {g(c1)} to {g(c2)} is a factor of {2 ** n2}: {n2} half-li{'ves' if n2 > 1 else 'fe'}, {t2} min.", None, f, check=lambda v: f"In {f(v)} the concentration would fall from {g(c1)} to {sf(c1 / 2 ** (v / th), 2)} M, not to {g(c2)}.", **CHEM)


def _law(parts):
    s = "Rate = k"
    for name, e in parts:
        if e == 0:
            continue
        s += f"[{name}]" + ("" if e == 1 else "¹ᐟ²" if e == 0.5 else sup(int(e)) if e == int(e) else "³ᐟ²")
    return s


def fast_first_step(rng, d):
    """Rate laws when a fast equilibrium comes before the slow step."""
    a = rng.choice([("2A ⇌ I", [("A", 2)], "2A"), ("A + B ⇌ I", [("A", 1), ("B", 1)], "A + B"), ("A₂ ⇌ 2I", None, "A₂"), ("A + B ⇌ I + D", "D", "A + B")])
    step1, kind, _ = a
    if kind is None:
        c = "C"
        right = _law([("A₂", 0.5), (c, 1)])
        s2 = "I + C → P"
        over = "The slow step has I, which is not a reactant. From step 1, [I] is proportional to [A₂]¹ᐟ²."
        wrong = [(_law([("A₂", 1), (c, 1)]), "In step 1 one A₂ makes two I, so [I]² is proportional to [A₂]."), (_law([("I", 1), (c, 1)]), "I is an intermediate. A rate law is written with substances that can be measured at the start."), (_law([("A₂", 1)]), "Step 1 is fast. The slow step limits the rate."), ("Rate = k[A₂][I]²[C]", "I is an intermediate, so it cannot appear in the rate law."), (_law([("A₂", 1), (c, 2)]), "Those are the coefficients of the overall equation, not of the slow step.")]
    elif kind == "D":
        s2 = "I + C → P"
        right = "Rate = k[A][B][C]/[D]"
        over = "The slow step gives rate = k₂[I][C]. From step 1, K = [I][D]/([A][B]), so [I] = K[A][B]/[D]."
        wrong = [("Rate = k[A][B][C]", "D is a product of the fast step. More of it pushes that step back and lowers [I]."), ("Rate = k[I][C]", "I is an intermediate. Replace it by using the fast equilibrium."), ("Rate = k[A][B]", "Step 1 is fast. The slow step limits the rate."), ("Rate = k[A][B][C][D]", "D pushes the fast step back, so it belongs in the denominator."), ("Rate = k[I][A][B][C]", "The slow step has only I and C. Replace [I]; do not put the reactants of step 1 beside it."), ("Rate = k[A]²[B]²[C]/[D]", "Each of A and B enters step 1 once, with a coefficient of 1."), ("Rate = k[A][B][D]/[C]", "C reacts in the slow step, so more of it speeds the reaction up. D is the one that slows it.")]
    else:
        two = rng.random() < 0.4
        s2 = "I + C → P" if not two else "2I → P"
        if two:
            right = _law([(n, 2 * e) for n, e in kind])
            wrong = [(_law(kind), "The slow step takes two I, so [I] is squared."), (_law([("I", 2)]), "I is an intermediate. Replace it by using the fast equilibrium."), (_law([("A", 1)]) if len(kind) == 1 else _law([("A", 1), ("B", 2)]), "[I] is proportional to the product of the reactants of step 1, each raised to its coefficient."), (_law([("A", 3)]) if len(kind) == 1 else _law([("A", 2), ("B", 1)]), "Square the whole expression for [I].")]
            over = "The slow step gives rate = k₂[I]². From step 1, [I] is proportional to " + "".join(f"[{n}]{sup(e) if e > 1 else ''}" for n, e in kind) + "."
        else:
            right = _law([*kind, ("C", 1)])
            wrong = [(_law(kind), "Step 1 is fast. The slow step limits the rate, and it includes C."), (_law([("I", 1), ("C", 1)]), "I is an intermediate. Replace it by using the fast equilibrium."), (_law([("A", 1), ("C", 1)]), "[I] is proportional to the product of the reactants of step 1, each raised to its coefficient."), (_law([*kind, ("I", 1), ("C", 1)]), "I is an intermediate, so it cannot appear in the rate law."), (_law([("C", 1)]), "The amount of I depends on the reactants of step 1, so they affect the rate.")]
            over = "The slow step gives rate = k₂[I][C]. From step 1, [I] is proportional to " + "".join(f"[{n}]{sup(e) if e > 1 else ''}" for n, e in kind) + "."
    rng.shuffle(wrong)
    return words(rng, f"A gas-phase reaction has this mechanism. Step 1 (fast, at equilibrium): {step1}. Step 2 (slow): {s2}. Which rate law does the mechanism predict?", right, wrong, f"{over} Putting that in gives {right[0].lower() + right[1:]}.", None, **CHEM)


# (mechanism, rate law as orders of A and B, overall equation)
MECHANISMS = [("Step 1 (slow): A + B → C + X. Step 2 (fast): X + A → D", (1, 1), "2A + B → C + D"), ("Step 1 (slow): A + A → C + X. Step 2 (fast): X + B → D", (2, 0), "2A + B → C + D"), ("Step 1 (fast, at equilibrium): A + B ⇌ X. Step 2 (slow): X + A → C + D", (2, 1), "2A + B → C + D"),
              ("Step 1 (slow): B → C + X. Step 2 (fast): X + 2A → D", (0, 1), "2A + B → C + D"), ("Step 1 (slow): A → C + X. Step 2 (fast): X + A + B → D", (1, 0), "2A + B → C + D"),
              ("Step 1 (slow): A + B → C + X. Step 2 (fast): X + B → D", (1, 1), "A + 2B → C + D"), ("Step 1 (slow): A + A → C + X. Step 2 (fast): X + 2B → D", (2, 0), "2A + 2B → C + D"), ("Step 1 (fast, at equilibrium): A + B ⇌ X. Step 2 (slow): X + B → C + D", (1, 2), "A + 2B → C + D"),
              ("Step 1 (fast, at equilibrium): 2A ⇌ X. Step 2 (slow): X + B → C + D", (2, 1), "2A + B → C + D")]


def pick_mechanism(rng, d):
    overall = "2A + B → C + D"
    right = rng.choice([m for m in MECHANISMS if m[2] == overall])
    law = _law([("A", right[1][0]), ("B", right[1][1])])
    twin = [m for m in MECHANISMS if m[1] == right[1] and m[2] != overall]
    rest = [m for m in MECHANISMS if m[1] != right[1]]
    pick = twin[:1] + rng.sample(rest, 3 - len(twin[:1]))
    def note(m):
        if m[1] == right[1]:
            return f"The rate law fits, but the steps add up to {m[2]}."
        rate = _law([("A", m[1][0]), ("B", m[1][1])])
        fast = "From step 1, [X] is proportional to " + ("[A]²" if "2A ⇌" in m[0] else "[A][B]") + f", and X meets {m[0][-9]} in the slow step. That" if "equilibrium" in m[0] else "Its slow step"
        return f"{fast} would give {rate[0].lower() + rate[1:]}" + ("." if m[2] == overall else f", and its steps add up to {m[2]}.")
    return words(rng, f"The reaction {overall} has the experimental rate law {law[0].lower() + law[1:]}. Which mechanism is consistent with both the equation and the rate law?", right[0], [(m[0], note(m)) for m in pick],
                 f"The steps must add up to {overall}, and the slow step must give {law[0].lower() + law[1:]}, with any intermediate replaced by using the fast equilibrium before it. Only this mechanism passes both tests.", None, est=140, **CHEM)


def two_step_profile(rng, d):
    r = 0
    i, p = rng.choice([(40, -60), (30, -80), (20, -40), (50, 20), (30, 10), (60, -20), (-20, -90)])
    t1, t2 = rng.choice([(90, 120), (80, 150), (130, 90), (150, 100), (120, 70), (70, 110), (100, 160)])
    if t1 <= max(r, i) + 15 or t2 <= max(i, p) + 15:
        raise Degenerate
    f1, f2 = t1 - r, t2 - i                                 # forward barriers
    b1, b2 = t2 - p, t1 - i                                 # reverse barriers, in reverse order
    if (f1 > f2) != (t1 > t2) or (b1 > b2) != (t2 > t1) or abs(f1 - f2) < 20 or abs(b1 - b2) < 20:
        raise Degenerate                                     # the slow step should be plain by either rule
    rows = [["Reactants", r], ["Transition state 1", t1], ["Intermediate", neg(i)], ["Transition state 2", t2], ["Products", neg(p)]]
    fwd = rng.random() < 0.4
    ans = max(f1, f2) if fwd else max(b1, b2)
    f = lambda v: f"{v:.0f} kJ/mol"
    pool = [(max(b1, b2) if fwd else max(f1, f2), f"That is the slow step of the {'reverse' if fwd else 'forward'} reaction."), (min(f1, f2) if fwd else min(b1, b2), "That is the lower of the two barriers in this direction. The slow step has the higher one."), (max(t1, t2), "Measure the climb from the level where the step begins."), (abs(p - r), "That is the size of ΔH for the whole reaction."), (max(f1, f2) + (min(f1, f2)) if fwd else b1 + b2, "The barriers of the two steps are not added."), (t2 - r if fwd else t1 - p, "Measure from the start of the step, not from the start of the whole reaction."), (min(t1, t2), "Measure the climb from the level where the step begins.")]
    step = (f"step 1, from the reactants at {r} to {t1}" if f1 > f2 else f"step 2, from the intermediate at {neg(i)} to {t2}") if fwd else (f"the climb from the products at {neg(p)} to {t2}" if b1 > b2 else f"the climb from the intermediate at {neg(i)} to {t1}")
    return num(rng, f"The table gives the energy at each stage of a reaction that happens in two steps, relative to the reactants. What is the activation energy of the slow step of the {'forward' if fwd else 'reverse'} reaction?", ans, pool,
               f"In the {'forward' if fwd else 'reverse'} direction the two barriers are {f1 if fwd else b1} and {f2 if fwd else b2} kJ/mol. The larger is {step}: {ans} kJ/mol.",
               table("Energy during a two-step reaction", ["Stage", "Energy (kJ/mol)"], rows), f, **CHEM)


# ------------------------------------------------------------------- Unit 6

def ice_and_water(rng, d):
    c, L = 4.18, 334
    M, T = rng.choice([100, 150, 200, 250]), rng.choice([20.0, 25.0, 30.0, 40.0])
    melts = rng.random() < 0.5
    mi = rng.choice([10, 15, 20, 25, 30, 40] if melts else [60, 80, 100, 120, 150])
    q = c * M * T
    if melts:
        if q < 1.25 * mi * L:
            raise Degenerate
        t = (q - mi * L) / (c * (M + mi))
        f = lambda v: f"{v:.1f}°C"
        return num(rng, f"{mi} g of ice at 0°C is stirred into {M} g of water at {T:.1f}°C in an insulated cup. What is the final temperature? (Heat of fusion of ice: 334 J/g; specific heat of water: 4.18 J/(g·°C))", t,
                   [((q - mi * L) / (c * M), "The melted ice must be warmed too; use the total mass of water."), (M * T / (M + mi), "That mixes water at 0°C with the warm water. Melting the ice takes heat as well."), (0.0 if t > 3 else None, "There is more than enough heat to melt all of the ice."), (T - mi * L / (c * (M + mi)), "Only the warm water starts at the higher temperature; the melted ice starts at 0°C."), (T / 2, "The final temperature is not halfway: the masses differ, and melting takes heat."), ((q + mi * L) / (c * (M + mi)), "Melting takes in heat, so subtract it."), (mi * L / (c * (M + mi)), "That is the cooling caused by melting alone, not a final temperature.")],
                   f"Cooling the water to 0°C would release {q:,.0f} J, and melting the ice takes {mi * L:,} J. The {q - mi * L:,.0f} J left over warms all {M + mi} g from 0°C: {q - mi * L:,.0f} ÷ ({M + mi} × 4.18) = {f(t)}.", None, f, **CHEM)
    if q > 0.8 * mi * L:
        raise Degenerate
    melt = q / L
    f = lambda v: f"{v:.0f} g"
    return num(rng, f"{mi} g of ice at 0°C is stirred into {M} g of water at {T:.1f}°C in an insulated cup. How much ice is left when the temperature stops changing? (Heat of fusion of ice: 334 J/g; specific heat of water: 4.18 J/(g·°C))", mi - melt,
               [(melt, "That is the ice that melted."), (0, "The water does not hold enough heat to melt all of the ice."), (mi - melt / 2, None), (mi / 2, None), (mi - 2 * melt if mi > 2.2 * melt else None, None), (M * T / 334 if M * T / 334 < mi else None, "The specific heat of water is missing, and this is ice melted, not ice left."), (mi + melt, "Ice melts here; none is formed."), (M * T * 4.18 / 334 / 1.5 if melt / 1.5 < mi else None, None)],
               f"Cooling to 0°C, the water gives up ({M})(4.18)({T:g}) = {q:,.0f} J. That melts {q:,.0f} ÷ 334 = {melt:.0f} g, less than the {mi} g there. The mixture stays at 0°C with {mi} − {melt:.0f} = {mi - melt:.0f} g of ice.", None, f, check=lambda v: f"With {f(v)} left, {mi - v:.0f} g would have melted, which takes {n3((mi - v) * L)} J. Cooling to 0°C, the water gives up {n3(q)} J.", **CHEM)


HEAT_SLIPS = [
    ("The cup had no lid, and some heat escaped to the air of the room", -1, "The water warms less than it should, so the heat found is too small."),
    ("Some of the weighed solid stuck to the paper and never reached the water", -1, "Less solid dissolves than the student divides by, so the heat for each mole is too small."),
    ("The highest temperature was missed, and a lower one was written down later", -1, "The rise in temperature is recorded as smaller than it was."),
    ("The cup held more water than the student wrote down", -1, "The true mass of water is larger than the one used to find the heat."),
    ("The cup held less water than the student wrote down", 1, "The student multiplies the rise in temperature by too large a mass."),
    ("The starting temperature was read as 0.5 degree lower than it was", 1, "The rise in temperature is recorded as larger than it was."),
    ("The balance read below the true mass of the solid", 1, "More solid dissolved than the student divides by, so the heat for each mole is too large."),
    ("The thermometer read 1 degree too high in every reading", 0, "Only the change in temperature is used, and the same error in both readings cancels."),
    ("The solid was ground to a fine powder, which dissolved much faster", 0, "The heat released depends on the amount that dissolves, not on how fast it does."),
]


def dissolving_error(rng, d):
    want = rng.choice([-1, 1])
    return mistake(rng, "A salt that releases heat as it dissolves is added to water in a foam cup. From the rise in temperature a student calculates the heat released for each mole of the salt. "
                        f"Which mistake would make that result too {'large' if want > 0 else 'small'}?", HEAT_SLIPS, want, "The result is (mass of water × specific heat × rise in temperature) ÷ moles of salt.", **CHEM)


def scaled_neutralization(rng, d):
    # rises for equal volumes, from 56 kJ for each mole of water formed
    c0 = rng.choice([0.50, 1.0, 2.0])
    dt = {0.50: 3.4, 1.0: 6.7, 2.0: 13.4}[c0]
    va, vb = rng.choice([(50, 100), (100, 50), (100, 100), (25, 75), (75, 25), (150, 50), (50, 150), (200, 100)])
    ca, cb = c0 * rng.choice([0.5, 1, 2]), c0 * rng.choice([0.5, 1, 2])
    n0 = c0 * 50
    n = min(ca * va, cb * vb)
    ans = dt * (n / n0) * 100 / (va + vb)
    f = lambda v: f"{v:.1f}°C"
    if (va, vb, ca, cb) == (100, 100, c0, c0):
        same = True
    else:
        same = False
    return num(rng, f"When 50 mL of {cc(c0)} M HCl and 50 mL of {cc(c0)} M NaOH, both at room temperature, are mixed in a foam cup, the temperature rises by {dt}°C. By how much will it rise when {va} mL of {cc(ca)} M HCl is mixed with {vb} mL of {cc(cb)} M NaOH, also at room temperature? Assume that all of the solutions have the same density and specific heat, and that no heat escapes.", ans,
               [(dt * n / n0, "That much heat is spread over a different volume of solution."), (dt * 100 / (va + vb), "The number of moles that react has changed as well."), (dt * max(ca * va, cb * vb) / n0 * 100 / (va + vb), "The reaction stops when the smaller amount is used up."), (dt * (ca * va + cb * vb) / (2 * n0) * 100 / (va + vb), "The leftover reactant releases no heat; use the limiting reactant."), (dt, None), (2 * dt, None), (dt / 2, None), (ans * 1.5, None)],
               f"The first trial neutralizes {n0:g} mmol in 100 mL. The second neutralizes {n:g} mmol" + ("" if abs(ca * va - cb * vb) < 1e-9 else f" ({'HCl' if ca * va < cb * vb else 'NaOH'} runs out first)") + f" in {va + vb} mL. {dt} × ({n:g}/{n0:g}) × (100/{va + vb}) = {f(ans)}." + (" Twice the heat warms twice the solution by the same amount." if same else ""), None, f, est=130, check=lambda v: f"By the first trial, warming {va + vb} mL by {f(v)} takes the heat of {n3(v / dt * n0 * (va + vb) / 100)} mmol. Here {n:g} mmol react.", **CHEM)


# Standard enthalpies of formation, kJ/mol (docs/fact-checks.md)
HF = {"CO₂(g)": -393.5, "H₂O(l)": -285.8, "C₂H₆(g)": -83.7, "C₃H₈(g)": -104.6, "C₂H₄(g)": 52.5, "C₂H₂(g)": 226.8, "CH₃OH(l)": -238.4, "C₂H₅OH(l)": -277.0, "CH₄(g)": -74.9}
FUELS = {"C₂H₆(g)": (2, 6, 0, "ethane"), "C₃H₈(g)": (3, 8, 0, "propane"), "C₂H₄(g)": (2, 4, 0, "ethene"), "C₂H₂(g)": (2, 2, 0, "ethyne"), "CH₃OH(l)": (1, 4, 1, "methanol"), "C₂H₅OH(l)": (2, 6, 1, "ethanol"), "CH₄(g)": (1, 4, 0, "methane")}


def _burn(f):
    c, h, *_ = FUELS[f]
    return c * HF["CO₂(g)"] + h / 2 * HF["H₂O(l)"] - HF[f]


def formation_from_burning(rng, d):
    fuel = rng.choice(list(FUELS))
    c, h, _, name = FUELS[fuel]
    q = -_burn(fuel)
    co2, h2o = HF["CO₂(g)"], HF["H₂O(l)"]
    ans = HF[fuel]
    f = lambda v: f"{signed(v, 1)} kJ/mol"
    w = h // 2
    return num(rng, f"Burning 1.00 mol of {name}, {fuel}, in excess oxygen to form CO₂(g) and H₂O(l) releases {q:,.1f} kJ. What is the standard enthalpy of formation of {name}? (ΔH°f: CO₂(g) −393.5 kJ/mol, H₂O(l) −285.8 kJ/mol)", ans,
               [(-ans, "The sign is reversed: ΔH = products − reactants, and the fuel is a reactant."), (co2 + h2o + q, f"One mole of {name} makes {c} mol of CO₂ and {w} mol of H₂O; multiply by the coefficients."), (c * co2 + w * h2o - q, "The reaction releases heat, so its ΔH is negative."), (-q, "That is the enthalpy of combustion."), (c * co2 + w * h2o, "That is the products alone; the enthalpy of combustion has to be taken into account."), (c * co2 + h * h2o + q, f"{h} atoms of H make {w} molecules of H₂O."), (c * co2 + w * h2o + q / 2, None)],
               f"ΔH = [{c}(−393.5) + {w}(−285.8)] − ΔH°f = −{q:,.1f}. The bracket is −{abs(c * co2 + w * h2o):,.1f}, so ΔH°f = −{abs(c * co2 + w * h2o):,.1f} + {q:,.1f} = {f(ans)}.", None, f, gap=0.02, check=lambda v: f"With that value, burning 1.00 mol would release {neg(f'{v - c * co2 - w * h2o:,.1f}')} kJ, not {q:,.1f} kJ.", **CHEM)


HESS = [("C₂H₄(g) + H₂(g) → C₂H₆(g)", {"C₂H₄(g)": 1, "H₂(g)": 1}, {"C₂H₆(g)": 1}), ("C₂H₂(g) + 2H₂(g) → C₂H₆(g)", {"C₂H₂(g)": 1, "H₂(g)": 2}, {"C₂H₆(g)": 1}), ("C₂H₂(g) + H₂(g) → C₂H₄(g)", {"C₂H₂(g)": 1, "H₂(g)": 1}, {"C₂H₄(g)": 1}),
        ("C₂H₆(g) + H₂(g) → 2CH₄(g)", {"C₂H₆(g)": 1, "H₂(g)": 1}, {"CH₄(g)": 2}), ("C₃H₈(g) + 2H₂(g) → 3CH₄(g)", {"C₃H₈(g)": 1, "H₂(g)": 2}, {"CH₄(g)": 3})]


def hess_from_burning(rng, d):
    eq, lhs, rhs = rng.choice(HESS)
    comb = {k: _burn(k) for k in FUELS}
    comb["H₂(g)"] = HF["H₂O(l)"]
    names = list(lhs) + list(rhs)
    L, P = sum(n * comb[k] for k, n in lhs.items()), sum(n * comb[k] for k, n in rhs.items())
    ans = L - P
    once = sum(comb[k] for k in lhs) - sum(comb[k] for k in rhs)
    f = lambda v: f"{signed(v, 1)} kJ"
    tw = lambda dct: " + ".join(f"{'' if n == 1 else n}({neg(f'{comb[k]:,.1f}')})" for k, n in dct.items())
    h2 = lhs["H₂(g)"]
    return num(rng, f"The table gives the enthalpy change when one mole of each gas burns completely to CO₂(g) and H₂O(l). What is ΔH for the reaction {eq}?", ans,
               [(-ans, "These are enthalpies of combustion, not of formation: take reactants minus products."), (once if abs(once - ans) > 1 else None, "Multiply each value by its coefficient in the equation."), (L - h2 * comb["H₂(g)"] - P, "Hydrogen burns too, so it has a value in the sum."), (L + P, "The product's combustion is run in reverse, so its sign changes."), (P - (L - h2 * comb["H₂(g)"]), "Hydrogen burns too, and the reactants come first."), (L, "That burns the reactants only; the product still has to be put back together."), (P, "That burns the product only; the reactants have to be burned as well.")],
               f"Burn the reactants and run the burning of the product backward: ΔH = [{tw(lhs)}] − [{tw(rhs)}] = {f(ans)}.",
               table("Enthalpies of combustion", ["Gas", "ΔH (kJ/mol)"], [[k, neg(f"{comb[k]:,.1f}")] for k in names]), f, gap=0.02, **CHEM)


def unknown_bond(rng, d):
    eq, a, b, c = rng.choice([("X₂(g) + 3Y₂(g) → 2XY₃(g)", 1, 3, 6), ("X₂(g) + Y₂(g) → 2XY(g)", 1, 1, 2), ("X₂(g) + 2Y₂(g) → 2XY₂(g)", 1, 2, 4)])
    xx, yy = rng.choice(range(150, 501, 10)), rng.choice(range(150, 451, 10))
    xy = rng.choice(range(200, 501, 10))
    dh = a * xx + b * yy - c * xy
    if abs(dh) < 40 or abs(dh) > 900:
        raise Degenerate
    f = lambda v: f"{v:.0f} kJ/mol"
    s = a * xx + b * yy
    return num(rng, f"For the reaction {eq}, ΔH is {signed(dh)} kJ. The bond energy of X–X is {xx} kJ/mol and that of Y–Y is {yy} kJ/mol. All of the bonds are single bonds. What is the bond energy of X–Y?", xy,
               [((s + dh) / c if s + dh > 20 * c else None, "ΔH is bonds broken minus bonds formed, so the bonds formed equal bonds broken minus ΔH."), ((s - dh) / (c / 2) if c > 2 else s - dh, f"Two molecules of product hold {c} X–Y bonds."), ((xx + yy - dh) / c if b > 1 else None, f"The equation breaks {b} Y–Y bonds."), (s / c, "That would make ΔH zero."), (abs(dh) / c, "That spreads ΔH over the new bonds and leaves out the bonds that are broken."), ((xx + yy) / 2, "The new bond is not the average of the old ones; ΔH shows by how much it differs."), (xy * 1.25, None), (xy * 0.75, None)],
               f"Bonds broken: {xx} + {b}({yy}) = {s:,} kJ. Then {s:,} − {c}(X–Y) = {neg(dh)}, so X–Y = {s - dh:,} ÷ {c} = {xy} kJ/mol.", None, f, check=lambda v: f"With {f(v)}, ΔH would be {s:,} − {c}({v:.0f}) = {neg(f'{s - c * round(v):,.0f}')} kJ, not {signed(dh)} kJ.", **CHEM)


# ------------------------------------------------------------------- Unit 7

def k_from_total(rng, d):
    kind = rng.choice(["2B", "B + C", "B + 2C"])
    p0 = rng.choice([1.00, 2.00, 3.00, 4.00, 5.00])
    x = round(p0 * rng.choice([0.2, 0.25, 0.4, 0.5, 0.6]), 2)
    gain = {"2B": 1, "B + C": 1, "B + 2C": 2}[kind]
    tot = p0 + gain * x
    A = p0 - x
    K = {"2B": (2 * x) ** 2 / A, "B + C": x * x / A, "B + 2C": x * (2 * x) ** 2 / A}[kind]
    eq = {"2B": "A(g) ⇌ 2B(g)", "B + C": "A(g) ⇌ B(g) + C(g)", "B + 2C": "A(g) ⇌ B(g) + 2C(g)"}[kind]
    bad = {"2B": [(x * x / A, "Each A makes two B, so P(B) is 2x."), ((2 * x) / A, "The coefficient of B is an exponent in Kp."), ((tot - p0) ** 2 / p0, "Some of the A has reacted; use what is left."), ((2 * x) ** 2 / p0, "Some of the A has reacted; use what is left."), (A / (2 * x) ** 2, "That is reactants over products.")],
           "B + C": [(x / A, "Kp has the product of both pressures on top."), (2 * x / A, "The two pressures are multiplied, not added."), (x * x / p0, "Some of the A has reacted; use what is left."), (A / (x * x), "That is reactants over products."), ((2 * x) ** 2 / A, "The rise in total pressure is x, and each product has a pressure of x.")],
           "B + 2C": [(x * 2 * x / A, "The coefficient of C is an exponent in Kp."), (x * x * x / A, "Each A makes two C, so P(C) is 2x."), (x * (2 * x) ** 2 / p0, "Some of the A has reacted; use what is left."), (A / (x * (2 * x) ** 2), "That is reactants over products."), ((2 * x) * (4 * x) ** 2 / (p0 - 2 * x) if p0 > 2 * x else None, "The total rises by 2x when x of the A reacts, because one mole of gas becomes three.")]}[kind]
    bad += [(tot / p0, "Kp is found from the partial pressures at equilibrium, not from totals."), (K * 2, None), (K / 2, None)]
    need = lambda v: f"With the products at the pressures found from the total, that Kp needs P(A) = {sf(A * K / v)} atm. {A:.2f} atm is left."
    f = lambda v: sf(v, 2)
    return num(rng, f"Pure A at {p0:.2f} atm is sealed in a rigid container and reaches equilibrium at constant temperature: {eq}. The total pressure is then {tot:.2f} atm. What is Kp?", K, bad,
               f"If x of the A reacts, the total rises by {'x' if gain == 1 else '2x'}: {tot:.2f} − {p0:.2f} = {gain * x:.2f}, so x = {x:.2f}. P(A) = {A:.2f} atm" + {"2B": f" and P(B) = {2 * x:.2f} atm. Kp = ({2 * x:.2f})² ÷ {A:.2f}", "B + C": f", and B and C are each {x:.2f} atm. Kp = ({x:.2f})² ÷ {A:.2f}", "B + 2C": f", P(B) = {x:.2f} atm and P(C) = {2 * x:.2f} atm. Kp = ({x:.2f})({2 * x:.2f})² ÷ {A:.2f}"}[kind] + f" = {f(K)}.", None, f, check=need, **CHEM)


def after_disturbance(rng, d):
    """Q just after a change, against the K found from the equilibrium concentrations."""
    from fractions import Fraction as Fr
    shape = rng.choice([("A(g) + B(g) ⇌ C(g)", (1, 1), 1), ("A(g) ⇌ 2C(g)", (1, 0), 2), ("A(g) + 2B(g) ⇌ C(g)", (1, 2), 1), ("2A(g) ⇌ C(g)", (2, 0), 1)])
    eq, (na, nb), nc = shape
    a, b, c = (Fr(rng.choice([1, 2, 4, 5]), 10) for _ in range(3))
    K = c ** nc / (a ** na * (b ** nb if nb else 1))
    change = rng.choice(["halved", "doubled", "add"])
    if change == "add":
        who = rng.choice(["A", "C"])
        k = 2
        Q = K / Fr(k) ** na if who == "A" else K * Fr(k) ** nc
        text = f"Enough {who} is added at constant volume to double its concentration."
    else:
        k = Fr(2) if change == "halved" else Fr(1, 2)
        Q = K * k ** (nc - na - nb)
        text = f"The volume is suddenly {change} at constant temperature."
    if Q == K:
        raise Degenerate
    side = "products" if Q < K else "reactants"
    other = "reactants" if side == "products" else "products"
    s = lambda v: sf(float(v), 3)
    inv = K * K / Q
    right = f"Q becomes {s(Q)}, and more {side} form"
    conc = f"[A] = {float(a):.2f} M, " + (f"[B] = {float(b):.2f} M, " if nb else "") + f"[C] = {float(c):.2f} M"
    if len({s(Q), s(K), s(inv)}) < 3:
        raise Degenerate
    return words(rng, f"At equilibrium, a mixture for the reaction {eq} has {conc}. {text} What happens?", right,
                 [(f"Q becomes {s(Q)}, and more {other} form", f"Q is {'less' if Q < K else 'greater'} than K = {s(K)}. The reaction runs in the direction that brings Q back to K."), (f"Q becomes {s(inv)}, and more {other} form", "Put the new concentrations into the expression for Q again; the change goes the other way."), (f"Q stays at {s(K)}, and more {side} form", "K stays the same, but Q changes as soon as the concentrations do. If Q were equal to K, nothing would happen."), (f"Q becomes {s(inv)}, and more {side} form", "Put the new concentrations into the expression for Q again, then compare it with K.")],
                 f"K = {s(K)} from the equilibrium values. Right after the change Q = {s(Q)}, which is {'less' if Q < K else 'greater'} than K, so the reaction runs toward the {side}.", None, est=130, **CHEM)


def amount_needed(rng, d):
    K = rng.choice([2.0, 4.0, 5.0, 10.0, 20.0])
    a0 = rng.choice([0.20, 0.40, 0.50, 1.00])
    pct = rng.choice([50, 60, 75, 80])
    x = a0 * pct / 100
    left = a0 - x
    beq = x / (K * left)
    b0 = beq + x
    f = lambda v: f"{sf(v, 2)} mol"
    return num(rng, f"For the reaction A(g) + B(g) ⇌ C(g), K = {K:.1f} at a certain temperature, in terms of concentrations. A 1.0 L container holds {a0:.2f} mol of A. How many moles of B must be put in so that {pct}% of the A has been changed into C at equilibrium?", b0,
               [(beq, "That is the B left at equilibrium. The B that reacted must be put in as well."), (x, "That is the B that reacts. Some must be left over to hold the equilibrium."), (a0, "Equal amounts would not reach this conversion."), (x / (K * a0) + x, "Use the A that is left at equilibrium, not the A at the start."), (K * x / left + x, "K = [C]/([A][B]), so [B] is [C]/[A] divided by K, not multiplied by it."), (x + K * left, "[B] is not K × [A]. The concentration of C belongs in the expression too."), (b0 * 1.6, None), (b0 / 1.8, None)],
               f"At equilibrium [C] = {cc(x)} M and [A] = {cc(left)} M. From K = [C]/([A][B]), [B] = {cc(x)} ÷ ({K:g} × {cc(left)}) = {sf(beq, 2)} M. Another {cc(x)} mol reacted, so {f(b0)} must be put in.", None, f, check=lambda v: f"With {f(v)}, " + (f"there is less B than the {cc(x)} mol that must react." if v <= x else f"[B] would be {sf(v - x, 2)} M after {cc(x)} mol reacts, and [C]/([A][B]) would be {sf(x / left / (v - x), 2)}, not {K:g}."), **CHEM)


def first_to_fall(rng, d):
    """Two ions share a precipitating agent: how much of the first is left when the second begins?"""
    e1, e2 = rng.choice([(-12, -8), (-11, -8), (-10, -6), (-13, -9), (-11, -7), (-10, -7)])
    k1, k2 = rng.choice([1.0, 2.0, 4.0, 5.0]) * 10.0 ** e1, rng.choice([1.0, 2.0, 5.0]) * 10.0 ** e2
    c = rng.choice([0.010, 0.020, 0.050, 0.10])
    A = k2 / c
    left = k1 / A
    f = lambda v: f"{sci(v, 1)} M"
    s = lambda v: sci(v, 2)
    if float(f"{left:.0e}") and abs(left / float(f"{left:.0e}") - 1) > 0.02:
        raise Degenerate
    return num(rng, f"A solution holds {cc(c)} M M²⁺ and {cc(c)} M N²⁺. Carbonate ion is added slowly, with no change in volume. MCO₃ precipitates first. What is the concentration of M²⁺ at the moment when NCO₃ begins to precipitate? (Ksp: MCO₃ {s(k1)}, NCO₃ {s(k2)})", left,
               [(A, "That is the concentration of carbonate at that moment."), (math.sqrt(k1), "That is the solubility of MCO₃ in pure water. Here the carbonate is set by the other salt."), (k1 / c, "That is the carbonate needed to begin to precipitate MCO₃."), (c * 1.0, "Much of the M²⁺ has already precipitated by then."), (math.sqrt(k2), "That is the solubility of NCO₃ in pure water."), (k1 / k2, "Multiply by the concentration of N²⁺."), (left * 100, None), (left / 100, None)],
               f"NCO₃ begins to precipitate when [CO₃²⁻] = {s(k2)} ÷ {cc(c)} = {s(A)} M. MCO₃ is still in equilibrium, so [M²⁺] = {s(k1)} ÷ {s(A)} = {f(left)}.", None, f, gap=0.02, check=lambda v: f"With that much M²⁺ in solution, [CO₃²⁻] = Ksp/[M²⁺] would be {sci(k1 / v)} M, {'above' if k1 / v > A else 'below'} the {s(A)} M at which NCO₃ begins to precipitate.", **CHEM)


def dissolve_in_acid(rng, d):
    two = rng.random() < 0.5
    ksp = rng.choice([1.0, 2.0, 4.0]) * 10.0 ** rng.choice([-9, -10, -11, -12])
    ka = rng.choice([1.0, 2.0, 5.0]) * 10.0 ** rng.choice([-4, -5, -6])
    K = ksp / ka ** (2 if two else 1)
    eq = "MA₂(s) + 2H⁺(aq) ⇌ M²⁺(aq) + 2HA(aq)" if two else "MA(s) + H⁺(aq) ⇌ M⁺(aq) + HA(aq)"
    salt = "MA₂" if two else "MA"
    s = lambda v: sci(v, 2)
    return num(rng, f"The salt {salt} has Ksp = {s(ksp)}. Its anion, A⁻, is the conjugate base of the weak acid HA, for which Ka = {s(ka)}. What is K for the reaction {eq}?", K,
               [(ksp * ka ** (2 if two else 1), "The acid equation is used in reverse, so divide by Ka."), (ksp / ka if two else ksp / ka ** 2, "Two A⁻ ions pick up H⁺, so the acid equation is used twice." if two else "Only one A⁻ picks up H⁺, so the acid equation is used once."), (ka / ksp if not two else ka ** 2 / ksp, "That is K for the reverse reaction."), (ksp, "The reaction of A⁻ with H⁺ pulls more of the salt into solution."), (ksp / (2 * ka) if two else ksp * 2 / ka, "Doubling an equation squares its K; it does not double it." if two else "The equation is used once; there is no factor of 2."), (1 / ka, "That leaves out the dissolving of the salt."), (K * 100, None), (K / 100, None)],
               f"Add {salt}(s) ⇌ {'M²⁺ + 2A⁻' if two else 'M⁺ + A⁻'} (K = Ksp) and {'twice ' if two else ''}the reverse of HA ⇌ H⁺ + A⁻ (K = 1/Ka{' each time' if two else ''}). K = {s(ksp)} ÷ {'(' if two else ''}{s(ka)}{')²' if two else ''} = {s(K)}.", None, s, gap=0.02, check=lambda v: f"Work backward: that K times Ka{'²' if two else ''} is {s(v * ka ** (2 if two else 1))}, and Ksp is {s(ksp)}.", **CHEM)


def yield_table(rng, d):
    dh, dn = rng.choice([-1, 1]), rng.choice([-1, 1])
    base = rng.choice([30, 34, 38, 42])
    t, p = rng.choice([12, 15, 18]), rng.choice([9, 11, 13])
    T = rng.choice([(400, 500), (450, 600), (500, 700)])
    P = rng.choice([(10, 50), (20, 100), (5, 40)])
    val = lambda i, j: base + (t if i else 0) * dh + (p if j else 0) * -dn + rng.choice([0, 1])
    cells = [[val(i, j) for j in (0, 1)] for i in (0, 1)]
    if min(map(min, cells)) < 4 or max(map(max, cells)) > 90:
        raise Degenerate
    stim = table("Percent of product at equilibrium", ["T (K)", f"{P[0]} atm", f"{P[1]} atm"], [[T[i], f"{cells[i][0]}%", f"{cells[i][1]}%"] for i in (0, 1)])
    hot, sq = ("endothermic", "exothermic") if dh > 0 else ("exothermic", "endothermic"), ("fewer", "more") if dn < 0 else ("more", "fewer")
    return grid(rng, "Reactants and products of a reaction are all gases. The table shows the share of product in the mixture at equilibrium under four sets of conditions. What do the data show about the forward reaction?",
                (f"It is {hot[0]}", f"It is {hot[1]}"), (f"it makes {sq[0]} moles of gas than it uses", f"it makes {sq[1]} moles of gas than it uses"),
                "Go down a column: only the temperature changes. Heating favors the direction that takes in heat.", "Go across a row: only the pressure changes. Squeezing favors the side with fewer moles of gas.",
                f"At {P[0]} atm, heating from {T[0]} to {T[1]} K {'raises' if dh > 0 else 'lowers'} the share of product, so the forward reaction is {hot[0]}. At {T[0]} K, raising the pressure {'raises' if dn < 0 else 'lowers'} it, so the product side has {sq[0]} moles of gas.", stim, join=", and ", **CHEM)


# ------------------------------------------------------------------- Unit 8

def _weak_ph(ka, c):
    """pH of a weak acid of concentration ``c``, without approximation."""
    return -math.log10((-ka + math.sqrt(ka * ka + 4 * ka * c)) / 2)


def same_ph_acids(rng, d):
    ph = rng.choice([2.0, 3.0, 4.0])
    e = rng.choice([1, 1.3, 1.7, 2])
    ka = float(f"{10 ** (-ph - e):.1e}")
    h = 10 ** -ph
    C = h * h / ka + h
    ratio = C / h
    if rng.random() < 0.5:
        f = lambda x: "The same amount" if abs(x - 1) < 0.01 else f"About {sf(x, 2)} times as much"
        return num(rng, f"A solution of HCl and a solution of the weak acid HA both have a pH of {ph:.2f}. For HA, Ka = {sci(ka)}. Equal volumes of the two are titrated with the same NaOH solution. How much NaOH does HA need, compared with HCl?", ratio,
                   [(1.001, "Equal pH means equal [H⁺], but most of the weak acid has not ionized. NaOH reacts with that part as well."), (1 / ratio, "That is the ratio turned upside down."), (math.sqrt(ratio), "Ka = [H⁺]²/[HA]; no square root is needed when [H⁺] is known."), (ratio * 10, None), (ratio * ratio, "Ka = [H⁺]²/[HA]; divide by Ka once."), (ratio / 4, None)],
                   f"[H⁺] = {sci(h, 2)} M in both. For HCl that is the concentration. For HA, Ka = [H⁺]²/[HA], so [HA] = {sci(h * h / ka)} M un-ionized. The base reacts with all of it: about {sf(ratio, 2)} times as many moles.", None, f, gap=0.1, check=lambda v: f"Then HA would be {sci(v * h)} M, and a solution of that strength has a pH of {_weak_ph(ka, v * h):.2f}, not {ph:.2f}.", **CHEM)
    f = lambda x: f"{sci(x)} M"
    return num(rng, f"What concentration of the weak acid HA (Ka = {sci(ka)}) has the same pH as {sci(h)} M HCl?", C,
               [(h, "That much HA would be mostly un-ionized and give a higher pH."), (math.sqrt(ka * h), f"That is [H⁺] in {sci(h)} M HA."), (h / ka, "Ka = [H⁺]²/[HA]: square [H⁺]."), (h * ka, "Divide by Ka; do not multiply."), (h * h, "Divide [H⁺]² by Ka."), (ka / h, "That is the fraction upside down, and [H⁺] must be squared."), (C * 10, None)],
               f"[H⁺] must be {sci(h)} M. From Ka = [H⁺][A⁻]/[HA], [HA] = ({sci(h)})² ÷ {sci(ka)} = {sci(h * h / ka)} M, plus the {sci(h)} M that has ionized: about {f(C)}.", None, f, gap=0.1, check=lambda v: f"HA at {f(v)} has a pH of {_weak_ph(ka, v):.2f}, not {ph:.2f}.", **CHEM)


def diluted_weak_acid(rng, d):
    pk = rng.choice([5.0, 6.0, 7.0, 8.0])
    c = rng.choice([0.10, 1.0])
    k = 100 if pk == 5 else rng.choice([100, 10000, 10000])
    up = int(math.log10(k) / 2)
    times = int(math.sqrt(k))
    ka = 10 ** -pk
    if ka / (c / k) > 0.011:
        raise Degenerate
    ph0 = -math.log10(math.sqrt(ka * c))
    return grid(rng, f"A {c:.2f} M solution of a weak acid with Ka = {sci(ka)} is diluted with water to {k:,} times its volume. Which statement describes the diluted solution?",
                (f"Its pH is higher by {up}", f"Its pH is higher by {2 * up}"), (f"about {times} times as large a fraction of the acid is ionized", "about the same fraction of the acid is ionized"),
                "[H⁺] is √(Ka × C) for a weak acid, so it falls as the square root of the concentration.", "On dilution [H⁺] falls less than the concentration of the acid does, so the fraction ionized grows.",
                f"[H⁺] = √(Ka·C). Dividing C by {k:,} divides [H⁺] by {times}, and the pH rises from {ph0:.1f} to {ph0 + up:.1f}. The fraction ionized, [H⁺]/C, is multiplied by {k:,}/{times} = {times}.", join=", and ", **CHEM)


def salt_ph_table(rng, d):
    phs = rng.sample([7.0, 7.9, 8.4, 8.9, 9.3, 9.8, 10.4, 10.9, 11.3], 4)
    L = ["W", "X", "Y", "Z"]
    stim = table("pH of 0.10 M solutions of four salts", ["Salt", "pH"], [[f"Na{l}", f"{p:.1f}"] for l, p in zip(L, phs)])
    pairs = [(a, b) for a in range(4) for b in range(4) if a != b]
    good = [(a, b) for a, b in pairs if phs[a] < phs[b]]           # Ha + b- -> a- + Hb is favored when Ha is stronger
    bad = [(a, b) for a, b in pairs if phs[a] > phs[b]]
    r = rng.choice(good)
    eq = lambda a, b: f"H{L[a]} + {L[b]}⁻ ⇌ {L[a]}⁻ + H{L[b]}"
    w = rng.sample([p for p in bad if p != (r[1], r[0])], 2) + [(r[1], r[0])]
    return words(rng, "HW, HX, HY and HZ are monoprotic acids. The table gives the pH of a solution of the sodium salt of each. Which of these reactions has an equilibrium constant greater than 1?", eq(*r),
                 [(eq(a, b), f"Na{L[a]} is more basic than Na{L[b]}, so H{L[a]} is the weaker acid. The equilibrium lies on the side of the weaker acid.") for a, b in w],
                 f"The more basic the salt, the weaker its acid. Na{L[r[0]]} has the lower pH ({phs[r[0]]}, against {phs[r[1]]}), so H{L[r[0]]} is the stronger acid and gives its proton to {L[r[1]]}⁻.", stim, **CHEM)


def base_to_target(rng, d):
    ca, va = rng.choice([0.10, 0.20, 0.050]), rng.choice([50.0, 100.0, 40.0])
    cb = rng.choice([0.050, 0.10, 0.025])                   # Ba(OH)2
    ph = rng.choice([2.0, 12.0])
    cx = 0.010
    na = ca * va
    if ph == 2.0:
        v = (na - cx * va) / (2 * cb + cx)
    else:
        v = (na + cx * va) / (2 * cb - cx)
    if v <= 5 or v > 250:
        raise Degenerate
    veq = na / (2 * cb)
    other = (na + cx * va) / (2 * cb - cx) if ph == 2.0 else (na - cx * va) / (2 * cb + cx)
    f = lambda x: f"{sf(x, 3)} mL"
    one = (na - cx * va) / (cb + cx) if ph == 2.0 else (na + cx * va) / (cb - cx)
    return num(rng, f"What volume of {cc(cb)} M Ba(OH)₂ must be added to {va:g} mL of {cc(ca)} M HCl to give a solution with a pH of {ph:.1f} at 25°C? Assume that the volumes add.", v,
               [(veq, "That is the equivalence point, where the pH is 7."), (one, "Each Ba(OH)₂ gives two OH⁻ ions."), (other, "That gives the other side of neutral: " + ("too much base." if ph == 2.0 else "acid is still left over.")), (na / cb, "That is the volume for equivalence with one OH⁻ in each formula unit."), (v / 2, None), (abs(na - cx * va) / (2 * cb) if ph == 2.0 else (na + cx * va) / (2 * cb), "The volume of the mixture grows as base is added, so the amount left over grows with it."), (v * 1.5, None)],
               (f"At pH 2.0, [H⁺] = 0.010 M is left: {na:g} − 2({cc(cb)})V = 0.010({va:g} + V)." if ph == 2.0 else f"At pH 12.0, [OH⁻] = 0.010 M is left: 2({cc(cb)})V − {na:g} = 0.010({va:g} + V).") + f" With amounts in millimoles, V = {f(v)}.", None, f, gap=0.03, est=140, check=lambda v: f"After {f(v)}, {n3(abs(na - 2 * cb * v))} mmol of {'H⁺' if na > 2 * cb * v else 'OH⁻'} would be left in {n3(va + v)} mL, or {sf(abs(na - 2 * cb * v) / (va + v), 2)} M. The target is 0.010 M {'H⁺' if ph == 2.0 else 'OH⁻'}.", **CHEM)


# (name, low, high) of the color change (docs/fact-checks.md)
INDICATORS = [("Methyl orange", 3.1, 4.4), ("Methyl red", 4.4, 6.2), ("Bromothymol blue", 6.0, 7.6), ("Phenolphthalein", 8.3, 10.0), ("Alizarin yellow R", 10.2, 12.0)]


def which_indicator(rng, d):
    kind = rng.choice(["acid", "base", "base", "acid", "strong"])
    c = rng.choice([0.10, 0.20])
    k = rng.choice([1.0, 2.0, 4.0, 5.0]) * 10.0 ** rng.choice([-4, -5, -6])
    if kind == "acid":
        cs = c / 2
        ph = 14 + math.log10(math.sqrt(1e-14 / k * cs))
        text = f"{c:.2f} M solution of a weak acid, Ka = {sci(k)}, is titrated with {c:.2f} M NaOH"
        why = f"At the equivalence point only the conjugate base is left, at {cs:.2f} M. Kb = {sci(1e-14 / k)}, [OH⁻] = √(Kb × {cs:.2f}), and the pH is about {ph:.1f}."
    elif kind == "base":
        cs = c / 2
        ph = -math.log10(math.sqrt(1e-14 / k * cs))
        text = f"{c:.2f} M solution of a weak base, Kb = {sci(k)}, is titrated with {c:.2f} M HCl"
        why = f"At the equivalence point only the conjugate acid is left, at {cs:.2f} M. Ka = {sci(1e-14 / k)}, [H⁺] = √(Ka × {cs:.2f}), and the pH is about {ph:.1f}."
    else:
        ph = 7.0
        text = f"{c:.2f} M solution of HBr is titrated with {c:.2f} M KOH"
        why = "A strong acid and a strong base leave a neutral salt, so the pH is 7.0 at the equivalence point."
    inside = [i for i in INDICATORS if i[1] <= ph <= i[2]]
    if len(inside) != 1 or min(ph - inside[0][1], inside[0][2] - ph) < 0.15:
        raise Degenerate
    r = inside[0]
    others = sorted([i for i in INDICATORS if i != r], key=lambda i: abs((i[1] + i[2]) / 2 - ph))
    show = [r, *others[:3]]
    stim = table("Four indicators", ["Indicator", "Changes color at pH"], [[n, f"{a} to {b}"] for n, a, b in sorted(show, key=lambda i: i[1])])
    note = lambda n, a, b: f"It changes color between pH {a} and {b}, " + ("before" if b < ph else "after") + f" the equivalence point, which is near pH {ph:.1f}."
    return words(rng, f"A {text}. Which indicator in the table changes color at the equivalence point?", r[0], [(n, note(n, a, b)) for n, a, b in others[:3]],
                 f"{why} {r[0]} changes between {r[1]} and {r[2]}.", stim, est=140, **CHEM)


def make_a_buffer(rng, d):
    r, dp = rng.choice([(2, 0.30), (3, 0.48), (4, 0.60), (0.5, -0.30), (1 / 3, -0.48), (0.25, -0.60)])
    pka = rng.choice([4.20, 4.74, 3.75, 4.87, 7.21, 9.25])
    ca, va = rng.choice([0.10, 0.20, 0.30]), rng.choice([100.0, 200.0, 150.0])
    cb = rng.choice([0.10, 0.20, 0.50, 1.0])
    n = ca * va
    frac = r / (1 + r)
    v = n * frac / cb
    if not 4 < v < 300:
        raise Degenerate
    f = lambda x: f"{sf(x, 2)} mL" if x < 100 else f"{x:.0f} mL"
    rr = {2: "2", 3: "3", 4: "4", 0.5: "1/2", 1 / 3: "1/3", 0.25: "1/4"}[r]
    return num(rng, f"About what volume of {cb:.2f} M NaOH must be added to {va:g} mL of a {ca:.2f} M solution of a weak acid with pKa = {pka:.2f} to make a buffer with a pH of {pka + dp:.2f}?", v,
               [(n * (1 / (1 + r)) / cb, "That gives the ratio of base to acid upside down."), (n / 2 / cb, "Half of the acid neutralized gives a pH equal to pKa."), (n * r / cb if r < 1 else n / cb, "The base that is added removes acid as it makes A⁻, so the two add up to the acid at the start." if r < 1 else "That is the equivalence point, where no acid is left to act as a buffer."), (n / cb, "That is the equivalence point, where no acid is left to act as a buffer."), (n * abs(dp) / cb, "The difference between pH and pKa is the logarithm of the ratio, not the ratio."), (v * 2, None), (v / 2, None)],
               f"pH − pKa = log([A⁻]/[HA]) = {neg(f'{dp:.2f}')}, so the ratio is about {rr}. Of the {n:g} mmol of acid, {sf(frac, 2)} must become A⁻: {sf(n * frac)} mmol of NaOH, or {f(v)}.", None, f, est=130, check=lambda v: f"{f(v)} holds {n3(cb * v)} mmol of NaOH. " + (f"There are only {n:g} mmol of acid, so none would be left to act as a buffer." if cb * v >= n * 0.99 else f"That would turn {n3(cb * v)} of the {n:g} mmol of acid into A⁻ and give a pH of {pka + math.log10(cb * v / (n - cb * v)):.2f}."), gap=0.2, **CHEM)


TITRATION_SLIPS = [
    ("The buret was rinsed with water, but not with the NaOH solution, before it was filled", 1, "Water left in the buret dilutes the base, so more of it is needed."),
    ("A bubble of air was in the tip of the buret at the start and was gone at the end", 1, "The space the bubble filled is counted as base that was added."),
    ("NaOH was added until the solution was bright pink, not faintly pink", 1, "Base was added after the acid had been used up."),
    ("The NaOH solution had grown weaker since its label was written, and the label was used", 1, "More of the weaker base is needed, and each milliliter is counted at the full strength."),
    ("The pipet was rinsed with water and still wet when it was used to measure the acid", -1, "Water takes up some of the volume, so the sample holds less acid."),
    ("Some of the measured acid splashed out of the flask before the titration", -1, "Less acid is there to react, so less base is needed."),
    ("The NaOH solution was stronger than the concentration on its label", -1, "Less of the stronger base is needed, and each milliliter is counted at the lower strength."),
    ("The flask was still wet with water when the measured acid was put in", 0, "The water dilutes the acid but does not change how many moles of it are there."),
    ("The student rinsed the walls of the flask with water partway through", 0, "The water changes the volume in the flask, not the moles of acid."),
    ("Twice as many drops of indicator were used as the directions called for", 0, "A few more drops of indicator hardly change the amount of base that is needed."),
]


def titration_error(rng, d):
    want = rng.choice([-1, 1, 0, 1])
    q = {1: "make the calculated concentration of the acid too high", -1: "make the calculated concentration of the acid too low", 0: "have almost no effect on the calculated concentration of the acid"}[want]
    return mistake(rng, f"A student measures a sample of a strong acid with a pipet and titrates it with NaOH from a buret to find the concentration of the acid. Which of these would {q}?", TITRATION_SLIPS, want,
                   "The concentration is (concentration of base × volume of base) ÷ volume of acid.", **CHEM)


# ------------------------------------------------------------------- Unit 9

def k_and_temperature(rng, d):
    up = rng.random() < 0.5
    T1, T2 = rng.choice([(300, 400), (350, 450), (298, 398), (400, 500)])
    dh = rng.choice([30, 40, 50, 60]) * (1 if up else -1)
    ds = rng.choice([120, 150, 180, 200]) * (1 if up else -1)
    k = lambda T: math.exp(-(dh * 1000 - T * ds) / (8.314 * T))
    k1, k2 = k(T1), k(T2)
    if up and not k2 > 3 or not up and not k2 < 0.3 or max(k1, k2) > 1e6 or min(k1, k2) < 1e-6:
        raise Degenerate
    s = lambda v: sf(v, 2) if 0.01 <= v < 1000 else sci(v)
    p, q = ("positive", "negative") if up else ("negative", "positive")
    return grid(rng, "The table gives the equilibrium constant of a reaction at two temperatures. ΔH° and ΔS° are about the same at both. What are their signs?",
                (f"ΔH° is {p}", f"ΔH° is {q}"), (f"ΔS° is {p}", f"ΔS° is {q}"),
                "K rises with temperature only for an endothermic reaction.", f"At {T2} K, K is {'above' if up else 'below'} 1, so ΔG° is {'negative' if up else 'positive'} there. Since ΔH° is {p}, only the term −TΔS° can make it so.",
                f"K {'rises' if up else 'falls'} on heating, so ΔH° is {p}. At {T2} K, K {'> 1 and ΔG° < 0' if up else '< 1 and ΔG° > 0'}. ΔG° = ΔH° − TΔS°, and ΔH° has the opposite sign from ΔG°, so ΔS° must be {p}, and TΔS° is the larger of the two in size.",
                table("Equilibrium constant", ["T (K)", "K"], [[T1, s(k1)], [T2, s(k2)]]), join=", and ", **CHEM)


def coupled_reactions(rng, d):
    if rng.random() < 0.5:
        a = rng.choice([40, 70, 85, 100, 110, 130])
        b = rng.choice([30.5, 25.0, 35.0, 45.0])
        n = math.ceil(a / b + 1e-9)
        if a % b == 0 or a / b < 1.15 or n - a / b < 0.04:
            raise Degenerate
        return num(rng, f"Reaction 1 has ΔG° = +{a} kJ/mol and does not happen to any useful extent on its own. Reaction 2 has ΔG° = −{b:g} kJ/mol. If the two share an intermediate, how many times at least must reaction 2 happen for each time that reaction 1 does for the combined process to have K > 1?", n,
                   [(n - 1, None), (n + 1, None), (1 if n > 2 else None, None), (n + 2, None), (n + 3, None), (n - 2 if n > 3 else None, None), (2 * n, None)],
                   f"K > 1 means that ΔG° for the sum is negative: {a} − {b:g}n < 0, so n > {a / b:.2f}. The smallest whole number is {n}: {a} − {n * b:g} = {neg(f'{a - n * b:g}')} kJ.", None, lambda v: f"{v:.0f}", gap=0.0, check=lambda v: f"{a} − {v:.0f} × {b:g} = {neg(f'{a - v * b:g}')} kJ. " + ("The sum is still positive." if a - v * b > 0 else f"That is negative, but so is the sum for {n}."), **CHEM)
    e1, e2 = rng.choice([-3, -4, -5, -6, -8]), rng.choice([5, 6, 8, 9, 10, 12])
    a, b = -5.7 * e1, -5.7 * e2
    K = e1 + e2
    if K == 0 or abs(K) < 2:
        raise Degenerate
    f = lambda v: f"1 × 10{sup(round(v))}"
    return words(rng, f"At 298 K, ΔG° is {signed(a, 1)} kJ/mol for A ⇌ B and {signed(b, 1)} kJ/mol for B ⇌ C. What is the equilibrium constant for A ⇌ C at 298 K? (At 298 K, ΔG° = −(5.7 kJ/mol) log K.)", f(K),
                 [(f(-K), "The sign is reversed: a negative ΔG° goes with a K greater than 1."), (f(e2 - e1), "The two values of ΔG° have different signs; add them as they are."), (f(e2), "That is K for the second step alone."), (f(e1), "That is K for the first step alone.")],
                 f"ΔG° for A ⇌ C is {signed(a, 1)} + ({signed(b, 1)}) = {signed(a + b, 1)} kJ/mol. log K = −({signed(a + b, 1)}) ÷ 5.7 = {neg(K)}, so K = {f(K)}. That is also the product of the two constants.", None, **CHEM)


def boiling_free_energy(rng, d):
    name = rng.choice(["Liquid X", "Liquid Y", "A cleaning solvent", "A refrigerant"])
    tb = rng.choice([250, 300, 320, 350, 400])
    hv = rng.choice([24.0, 28.0, 30.0, 32.0, 35.0, 40.0])
    T = tb + rng.choice([-50, -30, -25, 25, 40, 50])
    g = hv * (1 - T / tb)
    f = lambda v: f"{signed(v, 1)} kJ/mol"
    return num(rng, f"{name} boils at {tb} K at a pressure of 1 atm, and its enthalpy of vaporization is {hv:g} kJ/mol. Assume that ΔH° and ΔS° do not change with temperature. What is ΔG° for its vaporization at {T} K?", g,
               [(-g, "Check the sign: the liquid is favored below the boiling point and the vapor above it."), (hv * (T / tb), "That is TΔS°. Subtract it from ΔH°."), (hv, "That is ΔH°. The entropy term is missing."), (hv * (1 - tb / T), f"ΔS° is ΔH° divided by the boiling point, {tb} K, not by {T} K."), (g * 2, None), (g / 2, None), (hv * (1 + T / tb), "Subtract TΔS°; do not add it.")],
               f"At the boiling point ΔG° = 0, so ΔS° = {hv:g} ÷ {tb} = {hv / tb:.4f} kJ/(mol·K). At {T} K, ΔG° = {hv:g} − {T}({hv / tb:.4f}) = {f(g)}.", None, f, gap=0.03, check=lambda v: f"That needs ΔS° = {(hv - v) / T:.4f} kJ/(mol·K), which would put the boiling point at {hv / ((hv - v) / T):.0f} K, not {tb} K.", **CHEM)


# Standard reduction potentials, V (docs/fact-checks.md)
E0 = {"Cu": 0.34, "Pb": -0.13, "Ni": -0.26, "Co": -0.28, "Cd": -0.40, "Fe": -0.44, "Zn": -0.76, "Mn": -1.19}
ION = {k: k + "²⁺" for k in E0}


def cell_disturbed(rng, d):
    names = sorted(E0, key=lambda k: E0[k])
    a, c = rng.sample(names, 2)
    if E0[a] > E0[c]:
        a, c = c, a
    if E0[c] - E0[a] < 0.12:
        raise Degenerate
    want = rng.choice([1, -1])
    ch = [(f"Adding water to the {a} half-cell, which dilutes the {ION[a]}", 1, f"Dilution lowers [{ION[a]}], so Q falls."), (f"Dissolving more of a soluble {c.replace('Cu', 'copper').replace('Pb', 'lead').replace('Ni', 'nickel').replace('Co', 'cobalt').replace('Cd', 'cadmium').replace('Fe', 'iron').replace('Zn', 'zinc').replace('Mn', 'manganese')} salt in the {c} half-cell", 1, f"[{ION[c]}] rises, so Q falls."),
          (f"Adding a substance to the {a} half-cell that precipitates {ION[a]}", 1, f"The solid takes {ION[a]} out of solution, so Q falls."), (f"Adding water to the {c} half-cell, which dilutes the {ION[c]}", -1, f"Dilution lowers [{ION[c]}], so Q rises."),
          (f"Adding a substance to the {c} half-cell that precipitates {ION[c]}", -1, f"The solid takes {ION[c]} out of solution, so Q rises."), (f"Replacing the {a} electrode with one twice as large", 0, "A solid is not in Q, so the size of an electrode does not affect the voltage."),
          (f"Replacing the {c} electrode with one twice as large", 0, f"Q holds only the two concentrations. More solid {c} changes neither."), (f"Doubling both [{ION[a]}] and [{ION[c]}]", 0, "Q is the ratio of the two concentrations, and the ratio does not change.")]
    return mistake(rng, f"A galvanic cell has an electrode of {a} in 1.0 M {ION[a]} and an electrode of {c} in 1.0 M {ION[c]}. The cell reaction is {a}(s) + {ION[c]}(aq) → {ION[a]}(aq) + {c}(s). Which change would {'raise' if want > 0 else 'lower'} the voltage of the cell?".replace("  ", " "), ch, want,
                   f"Q = [{ION[a]}]/[{ION[c]}]. The {'smaller' if want > 0 else 'larger'} Q is compared with K, the {'greater' if want > 0 else 'smaller'} the voltage.", outcome={1: "The voltage rises.", -1: "The voltage falls.", 0: "The voltage does not change."}, **CHEM)


def unknown_electrode(rng, d):
    known = rng.sample([k for k in E0 if k != "Mn"], 2)
    x = rng.choice([-1.05, -0.95, -0.60, -0.52, 0.10, 0.15, 0.52, 0.60])
    a, b = known
    anode = x < E0[a]
    v1 = abs(E0[a] - x)
    v2 = abs(E0[b] - x)
    if min(v1, v2) < 0.08 or abs(v1 - v2) < 0.05:
        raise Degenerate
    f = lambda v: f"{abs(v):.2f} V"
    wrong_x = E0[a] + (E0[a] - x)
    return num(rng, f"A cell made from an unknown metal, X, in 1.0 M X²⁺ and {a} in 1.0 M {ION[a]} reads {v1:.2f} V, and the X electrode {'loses' if anode else 'gains'} mass. What voltage will a standard cell made from X and {b} give? (E°: {ION[a]} + 2e⁻ → {a}, {signed(E0[a], 2)} V; {ION[b]} + 2e⁻ → {b}, {signed(E0[b], 2)} V)", v2,
               [(abs(E0[b] - wrong_x), f"X is the {'anode' if anode else 'cathode'} in the first cell, so its E° is {'below' if anode else 'above'} that of {a}."), (v1 + abs(E0[a] - E0[b]) if abs(v1 + abs(E0[a] - E0[b]) - v2) > 0.02 else abs(v1 - abs(E0[a] - E0[b])), f"{a} and {b} are {abs(E0[a] - E0[b]):.2f} V apart. " + (f"X lies between them on the scale of E°, so the two voltages add up to that." if min(E0[a], E0[b]) < x < max(E0[a], E0[b]) else f"X is not between them on the scale of E°, so that {'is added to' if v2 > v1 else 'is taken from'} the first voltage.")), (abs(E0[a] - E0[b]), f"That is a cell made from {a} and {b}."), (abs(E0[b] + x), "Subtract the two reduction potentials; do not add them."), (abs(x), "That is the size of E° for X, compared with hydrogen."), (v1, f"{a} and {b} have different potentials, so the voltage changes."), (2 * v2, "E° does not depend on the number of electrons.")],
               f"X {'loses' if anode else 'gains'} mass, so it is the {'anode' if anode else 'cathode'}: E°(X) = {neg(f'{E0[a]:.2f}')} {'−' if anode else '+'} {v1:.2f} = {neg(f'{x:.2f}')} V. With {b}, the voltage is the difference between {neg(f'{E0[b]:.2f}')} and {neg(f'{x:.2f}')}: {f(v2)}.", None, f, gap=0.03, **CHEM)


def electrode_masses(rng, d):
    met = {"Zn": (65.4, 2), "Mg": (24.3, 2), "Al": (27.0, 3), "Ag": (107.9, 1), "Cu": (63.5, 2), "Ni": (58.7, 2), "Cr": (52.0, 3)}
    a, c = rng.choice([("Zn", "Ag"), ("Mg", "Ag"), ("Al", "Cu"), ("Al", "Ag"), ("Zn", "Cu"), ("Al", "Ni"), ("Cr", "Ag"), ("Ni", "Ag"), ("Cr", "Cu"), ("Mg", "Ni")])
    (Ma, na), (Mc, nc) = met[a], met[c]
    if na == nc:
        raise Degenerate
    lose = rng.random() < 0.6
    m = rng.choice([1.20, 1.50, 2.40, 3.00, 0.90, 0.60])
    ion = lambda s, n: f"{s}{sup(n) if n > 1 else ''}⁺"
    if lose:
        ans = m / Ma * na / nc * Mc
        q = f"The {a} electrode of a galvanic cell loses {m:.2f} g. By how much does the mass of the {c} electrode grow?"
        w = [(m / Ma * Mc, f"Each {a} gives up {na} electron{'s' if na > 1 else ''}, and each {ion(c, nc)} takes {nc}. The moles are not equal."), (m / Ma * nc / na * Mc, "The ratio of electrons is upside down."), (m, "Electrons are conserved between the electrodes; the masses are not equal."), (m / Ma * na / nc * Ma, f"Multiply by the molar mass of {c} at the end."), (m / Ma * na * Mc, f"Each {ion(c, nc)} needs {nc} electron{'s' if nc > 1 else ''}." if nc > 1 else f"Each {a} gives {na} electrons: count them once."), (ans * 1.5, None), (ans / 1.5, None)]
        why = f"{m:.2f} g ÷ {Ma} = {sf(m / Ma)} mol of {a}, which releases {na} × {sf(m / Ma)} = {sf(m / Ma * na)} mol of electrons. That reduces {sf(m / Ma * na / nc)} mol of {ion(c, nc)}: {sf(ans)} g."
    else:
        ans = m / Mc * nc / na * Ma
        q = f"The {c} electrode of a galvanic cell gains {m:.2f} g. By how much does the mass of the {a} electrode fall?"
        w = [(m / Mc * Ma, f"Each {a} gives up {na} electron{'s' if na > 1 else ''}, and each {ion(c, nc)} takes {nc}. The moles are not equal."), (m / Mc * na / nc * Ma, "The ratio of electrons is upside down."), (m, "Electrons are conserved between the electrodes; the masses are not equal."), (m / Mc * nc / na * Mc, f"Multiply by the molar mass of {a} at the end."), (ans * 1.5, None), (ans / 1.5, None), (m / Mc * nc * Ma, f"Each {a} gives {na} electrons.")]
        why = f"{m:.2f} g ÷ {Mc} = {sf(m / Mc)} mol of {c}, which took {sf(m / Mc * nc)} mol of electrons. That came from {sf(m / Mc * nc / na)} mol of {a}: {sf(ans)} g."
    return num(rng, f"{q} The ions are {ion(a, na)} and {ion(c, nc)}. (Molar masses: {a} {Ma}, {c} {Mc} g/mol)", ans, w, why, None, lambda v: f"{sf(v, 3)} g", gap=0.06,
               check=lambda v: f"{sf(v)} g of {c} takes {sf(v / Mc * nc)} mol of electrons. The {a} electrode gives up {sf(m / Ma * na)} mol." if lose else f"{sf(v)} g of {a} gives up {sf(v / Ma * na)} mol of electrons. The {c} electrode takes {sf(m / Mc * nc)} mol.", **CHEM)


def cells_in_series(rng, d):
    """The same charge passes through two solutions: the mass of the second metal gives its charge."""
    # chromium, copper, tin, gold, thallium: each has two common ions, so the molar mass alone does not tell
    M, n = rng.choice([(52.0, 2), (52.0, 3), (63.5, 1), (63.5, 2), (118.7, 2), (118.7, 4), (197.0, 1), (197.0, 3), (204.4, 1), (204.4, 3)])
    ne = rng.choice([0.020, 0.030, 0.040, 0.060, 0.120])
    ag = ne * 107.9
    mm = ne / n * M
    ch = lambda k: f"M{sup(k) if k > 1 else ''}⁺"
    return words(rng, f"The same current runs for the same time through a solution of AgNO₃ and a solution of a salt of metal M. {ag:.2f} g of silver and {mm:.2f} g of M are deposited. What is the ion of M? (Molar masses: Ag 107.9, M {M:g} g/mol)", ch(n),
                 [(ch(k), f"That would give {ne / k * M:.2f} g of M for the same number of electrons.") for k in (1, 2, 3, 4) if k != n],
                 f"{ag:.2f} g of Ag is {ne:.3f} mol, which took {ne:.3f} mol of electrons. {mm:.2f} g of M is {mm / M:.4g} mol. {ne:.3f} ÷ {mm / M:.4g} = {n} electron{'s' if n > 1 else ''} for each ion.", None, **CHEM)


hard("apchem",
     ("moles_formulas", hydrate_formula, 1), ("moles_formulas", hydrate_error, 1), ("moles_formulas", two_salt_mixture, 1),
     ("atomic_structure_trends", ionization_table, 2), ("atomic_structure_trends", isoelectronic_ions, 1),
     ("bonding_solids", lattice_table, 2), ("bonding_solids", bond_wells, 1),
     ("lewis_vsepr", shape_to_shape, 2), ("lewis_vsepr", shape_to_group, 1), ("lewis_vsepr", best_resonance, 1),
     ("intermolecular_forces", sealed_flask, 3), ("intermolecular_forces", chromatography, 1),
     ("gases", joined_flasks, 2), ("gases", vapor_mass_error, 1), ("gases", density_mixture, 1),
     ("solutions_spectroscopy", beer_alloy, 1), ("solutions_spectroscopy", absorbance_error, 1), ("solutions_spectroscopy", shared_ion, 1),
     ("stoichiometry", ratio_curve, 1), ("stoichiometry", back_titration, 1), ("stoichiometry", equal_masses, 1),
     ("reaction_types", ion_left_over, 1), ("reaction_types", conductivity, 1), ("reaction_types", redox_titration, 1),
     ("rate_laws", two_changes, 1), ("rate_laws", squeeze_rate, 1), ("rate_laws", later_decay, 1),
     ("mechanisms_energy", fast_first_step, 1), ("mechanisms_energy", pick_mechanism, 2), ("mechanisms_energy", two_step_profile, 1),
     ("calorimetry", ice_and_water, 1), ("calorimetry", dissolving_error, 1), ("calorimetry", scaled_neutralization, 1),
     ("enthalpy", formation_from_burning, 1), ("enthalpy", hess_from_burning, 1), ("enthalpy", unknown_bond, 1),
     ("equilibrium_constants", k_from_total, 1), ("equilibrium_constants", after_disturbance, 1), ("equilibrium_constants", amount_needed, 1),
     ("equilibrium_shifts", first_to_fall, 1), ("equilibrium_shifts", dissolve_in_acid, 1), ("equilibrium_shifts", yield_table, 1),
     ("ph_weak_acids", same_ph_acids, 1), ("ph_weak_acids", diluted_weak_acid, 1), ("ph_weak_acids", salt_ph_table, 1), ("ph_weak_acids", base_to_target, 1),
     ("buffers_titrations", which_indicator, 1), ("buffers_titrations", make_a_buffer, 1), ("buffers_titrations", titration_error, 2),
     ("entropy_free_energy", k_and_temperature, 1), ("entropy_free_energy", coupled_reactions, 1), ("entropy_free_energy", boiling_free_energy, 1),
     ("electrochemistry", cell_disturbed, 1), ("electrochemistry", unknown_electrode, 1), ("electrochemistry", electrode_masses, 1), ("electrochemistry", cells_in_series, 1))


# =================================================================== AP BIOLOGY

BIO = {"tags": ["biology"]}

# ------------------------------------------------------------------- Unit 1

def chains_and_water(rng, d):
    if rng.random() < 0.5:
        k = rng.choice([2, 3, 4])
        each = [rng.choice(range(80, 261, 5)) for _ in range(k)]
        n = sum(each)
        return num(rng, f"A protein is made of {WORDS[k]} separate polypeptide chains, with {', '.join(map(str, each[:-1]))} and {each[-1]} amino acids, held together only by weak attractions. How many molecules of water are used up when the whole protein is broken down into single amino acids?", n - k,
                   [(n, "A chain of n amino acids has n − 1 peptide bonds."), (n - 1, "That treats the protein as one long chain."), (n + k, "Each chain has one bond fewer than it has amino acids, not one more."), (n - k - 1, None), (n - k + 1, None), (2 * (n - k), "Breaking one peptide bond uses one water molecule."), ((n - k) // 2, "Every peptide bond uses its own water molecule.")],
                   f"Each peptide bond takes one water. The chains have " + " + ".join(str(e - 1) for e in each) + f" = {n - k} bonds.", None, lambda v: f"{v:,.0f}", gap=0.0, check=lambda v: f"That many molecules of water would mean {v:,.0f} peptide bonds. {n:,} amino acids in {WORDS[k]} chains have {n:,} − {k} = {n - k:,}.", **BIO)
    k = rng.choice([2, 3, 4])
    n = rng.choice(range(100, 401, 20))
    a = rng.choice([128, 130, 125, 120])
    mass = k * (n * a - (n - 1) * 18)
    f = lambda v: f"{v:,.0f}"
    return num(rng, f"A protein of {k} identical polypeptide chains has a molar mass of {mass:,} g/mol. The free amino acids it is made from have an average molar mass of {a} g/mol, and water has 18 g/mol. How many amino acids are in each chain?", n,
               [(round(mass / k / a), "One water is lost for each bond, so an amino acid adds less than its full mass."), (round(mass / (a - 18)), f"That is the whole protein, not one of its {k} chains."), (round(mass / k / (a + 18)), "Water is lost, not gained, when a bond forms."), (round(mass / a), "Divide among the chains, and allow for the water lost at each bond."), (round(n * 1.5), None), (round(n * 0.6), None)],
               f"Each chain has a mass of {mass:,} ÷ {k} = {mass // k:,} g/mol = {a}n − 18(n − 1) = {a - 18}n + 18, so n = {n}.", None, f, gap=0.03, check=lambda v: f"{WORDS[k].capitalize()} chains of {f(v)} amino acids would have a mass of {k} × ({a - 18} × {f(v)} + 18) = {k * ((a - 18) * round(v) + 18):,} g/mol, not {mass:,}.", **BIO)


# class: (takes up labeled phosphorus, takes up labeled sulfur, dissolves in an oily solvent)
FRACTIONS = {"Nucleic acids": (1, 0, 0), "Phospholipids": (1, 0, 1), "Proteins": (0, 1, 0), "Starch": (0, 0, 0), "Triglycerides": (0, 0, 1)}


def labeled_fractions(rng, d):
    yes = lambda b: "yes" if b else "no"
    kinds = rng.sample(list(FRACTIONS), 4)
    ask_i = rng.randrange(4)
    right = kinds[ask_i]
    others = [k for k in FRACTIONS if k != right]
    rng.shuffle(others)
    a = FRACTIONS[right]
    def note(k):
        b = FRACTIONS[k]
        bits = [t for x, y, t in zip(a, b, ("take up phosphorus" if b[0] else "hold no phosphorus", "take up sulfur" if b[1] else "hold no sulfur", "dissolve in an oily solvent" if b[2] else "do not dissolve in an oily solvent")) if x != y]
        joined = bits[0] if len(bits) == 1 else f"{', '.join(bits[:-1])}{',' if len(bits) > 2 else ''} and {bits[-1]}"
        t = f"{k} {joined}."
        return t.replace("Starch hold", "Starch holds").replace("Starch do not", "Starch does not").replace("and do not", "and does not") if k == "Starch" else t
    return words(rng, f"Plant cells were grown with radioactive phosphorus and radioactive sulfur, and four kinds of molecule were separated from them, one kind in each fraction. What is Fraction {ask_i + 1}?", right, [(k, note(k)) for k in others],
                 f"Nucleic acids and phospholipids contain phosphorus, and proteins contain sulfur. Starch and triglycerides contain neither. Lipids are the ones that dissolve in an oily solvent. Fraction {ask_i + 1} fits {right[0].lower() + right[1:]}.",
                 table("Radioactive phosphorus (P), radioactive sulfur (S), and what each fraction does in an oily solvent", ["Fraction", "P", "S", "In oil"], [[i + 1, yes(FRACTIONS[k][0]), yes(FRACTIONS[k][1]), "dissolves" if FRACTIONS[k][2] else "does not"] for i, k in enumerate(kinds)]), **BIO)


def second_change(rng, d):
    """A side chain pair holds a fold; one half is changed; what second change could make up for it?"""
    p, q = sorted(rng.sample(range(20, 240), 2))
    far = rng.choice([v for v in range(20, 260, 7) if abs(v - p) > 20 and abs(v - q) > 20])
    if rng.random() < 0.5:
        a, b = rng.choice([("positively charged", "negatively charged"), ("negatively charged", "positively charged")])
        first = f"position {p} now has a {b} side chain"
        right = f"Position {q}: {b} to {a}"
        opts = [(f"Position {q}: {b} to a different side chain that is also {b}", "Two side chains with the same charge would still push apart."), (f"Position {far}: {b} to {a}", f"The partner of position {p} is position {q}. Nothing suggests that {far} takes part in this attraction."), (f"Position {q}: {b} to nonpolar", "A nonpolar side chain does not attract a charged one.")]
        why = f"The fold depends on opposite charges at {p} and {q}. With a {b} side chain at {p}, a {a} one at {q} brings the attraction back."
        intro = f"In a folded protein, a {a} side chain at position {p} attracts a {b} side chain at position {q}, and the protein needs this attraction to hold its shape."
    else:
        intro = f"In a folded protein, a large nonpolar side chain at position {p} fits against a small nonpolar one at position {q} in the core, away from water, and the protein needs this close fit to hold its shape."
        first = f"position {p} now has a small nonpolar side chain, which leaves a gap"
        right = f"Position {q}: small nonpolar to large nonpolar"
        opts = [(f"Position {q}: small nonpolar to large and charged", "A charged side chain is drawn to water and does not belong in the core."), (f"Position {far}: small nonpolar to large nonpolar", f"The gap is between {p} and {q}. Nothing suggests that a larger side chain at {far} would reach it."), (f"Position {q}: small nonpolar to small and polar", "That leaves the gap and puts a polar group in the core.")]
        why = f"The gap in the core is filled again if the neighbor at {q} is larger, and it must be nonpolar to stay away from water."
    return words(rng, f"{intro} In a mutant, {first}, and the protein does not work. Which second change is most likely to make it work again?", right, opts, why, None, **BIO)


# ------------------------------------------------------------------- Unit 2

ROUTE = ["In the rough ER", "In the Golgi apparatus", "In vesicles just inside the plasma membrane", "Outside the cell", "In lysosomes", "In the cytosol"]
BLOCKS = {"keeps vesicles from leaving the rough ER": 0, "keeps vesicles from leaving the Golgi apparatus": 1, "keeps vesicles from fusing with the plasma membrane": 2}
CARGO = {"a digestive enzyme that the cell secretes": "out", "an enzyme that works inside lysosomes": "lys", "an enzyme of glycolysis": "cyt", "a hormone that the cell secretes, in a mutant whose copy lacks the signal that brings a ribosome to the ER": "cyt"}


def where_label(cargo, block):
    """Where a labeled protein ends up."""
    if CARGO[cargo] == "cyt":
        return 5
    path = [0, 1, 2, 3] if CARGO[cargo] == "out" else [0, 1, 4]
    stop = BLOCKS[block]
    return stop if stop in path else path[-1]


def follow_the_label(rng, d):
    names = list(CARGO)
    cargo, block = rng.choice([names[0], names[0], names[1], names[1], names[1], names[2], names[3]]), rng.choice(list(BLOCKS))
    i = where_label(cargo, block)
    final = {"out": 3, "lys": 4, "cyt": 5}[CARGO[cargo]]
    if CARGO[cargo] == "cyt":
        notes = {0: "This protein is finished on free ribosomes in the cytosol, so it never enters the ER.", 1: "Proteins come to the Golgi only from the ER, and this one never enters the ER.", 2: "Those vesicles are filled in the Golgi, and this protein never gets there.",
                 3: "To be released, it would first have to enter the ER, and it does not.", 4: "Enzymes for lysosomes come by way of the ER and the Golgi. This protein takes neither step."}
    else:
        held = {0: "the rough ER", 1: "the Golgi apparatus", 2: "the vesicles by the plasma membrane"}
        goal = {**held, 3: "the outside of the cell", 4: "the lysosomes"}
        path = [0, 1, 2, 3] if CARGO[cargo] == "out" else [0, 1, 4]
        past = lambda j: f"The drug holds this protein in {held[i]}, so it never reaches {goal[j]}." if i in held else ""
        passed = {0: "The protein is made there, but vesicles still leave the ER in these cells, and in an hour they have carried it on.", 1: "The protein passes through the Golgi, but vesicles still leave it in these cells, and in an hour they have carried it on.", 2: "The protein passes through these vesicles, but they still fuse with the plasma membrane."}
        off = {2: "Vesicles with enzymes for lysosomes do not go to the plasma membrane.", 3: "An enzyme that works inside lysosomes stays in the cell.", 4: "This protein is made for export, not for lysosomes.", 5: "A protein that has entered the ER does not return to the cytosol."}
        notes = {j: (off[j] if j not in path else passed[j] if path.index(j) < path.index(i) else past(j)) for j in range(6) if j != i}
    order = [k for k in dict.fromkeys([BLOCKS[block], final, 1, 0, 5, 3, 4, 2]) if k != i]
    return words(rng, f"Cells are given labeled amino acids for three minutes and then unlabeled ones. At the same time they are given a drug that {block}. The label is followed in {cargo}. Where is most of it an hour later?", ROUTE[i], [(ROUTE[k], notes[k]) for k in order[:3]],
                 {5: "This protein is made by free ribosomes and never enters the ER, so a drug that acts on vesicles does not affect it. It stays in the cytosol.", 4: "Enzymes for lysosomes go from the ER to the Golgi and on to lysosomes. They do not cross the plasma membrane, so this drug does not stop them."}.get(i, f"The protein enters the rough ER and moves on through the Golgi in vesicles. The drug stops it at one step, so it collects there: {ROUTE[i][0].lower() + ROUTE[i][1:]}."), None, **BIO)


def split_into_small(rng, d):
    k = rng.choice([2, 3, 4, 5])
    n = k ** 3
    s = rng.choice([12, 24, 30, 60])
    if s % k:
        raise Degenerate
    f = lambda v: f"{sf(v, 2)} times as fast" if v != int(v) else f"{v:.0f} times as fast"
    a = lambda c: 6 * c * c
    return num(rng, f"A cube-shaped cell {s} µm on a side divides without growing until its volume is shared by {n} cube-shaped cells of equal size. Nutrients cross each square micrometer of membrane at a steady rate. How fast can the {n} cells together take in nutrients, compared with the single cell?", k,
               [(n, "There are that many cells, but each has less surface than the first one."), (k * k, f"Each small cell has 1/{k * k} of the surface of the large one, and there are {n} of them."), (1 / k, "The small cells have more surface in all, not less."), (1.001 if k > 2 else None, "The volume stays the same, but the surface does not."), (1 / (k * k), "That is one small cell compared with the large one."), (k * 1.5, None), (2 * k, None), (k * 0.6, None)],
               f"Each small cell has 1/{n} of the volume, so its side is {s} ÷ {k} = {s // k} µm. The total surface is {n} × 6({s // k})² = {n * a(s // k):,} µm², against 6({s})² = {a(s):,} µm²: {k} times as much.", None, lambda v: "Just as fast" if abs(v - 1) < 0.01 else f(v), gap=0.02, check=lambda v: f"The surface would then be {n3(v)} × {a(s):,} = {n3(v * a(s))} µm². Cubes {s // k} µm on a side have {a(s // k):,} µm² each, and {n} of them have {n * a(s // k):,} µm².", **BIO)


ORGANELLES = [("Rough ER", "keeps ribosomes from attaching to membranes", "Proteins for export are made on the rough ER."), ("Smooth ER", "stops cells from making steroids and other lipids", "Lipids, steroids among them, are made on the smooth ER."), ("Mitochondria", "stops the electron transport chain of respiration", "Mitochondria supply most of the ATP of a cell that uses a great deal of it."), ("Lysosomes", "keeps the inside of the cell's organelles from becoming acidic", "Lysosomes digest with enzymes that work in acid.")]


def hardest_hit(rng, d):
    cells = [f"Cell type {i}" for i in range(1, 5)]
    k = rng.randrange(4)
    who = rng.sample(range(4), 4)                          # who[i] = the organelle cell type i is rich in
    rows = []
    for i in range(4):
        rows.append([i + 1] + [rng.randint(28, 40) if who[i] == j else rng.randint(3, 12) for j in range(4)])
    i = who.index(k)
    name, drug, why = ORGANELLES[k]
    return words(rng, f"The table compares four types of cell from one animal. Which type is likely to be harmed most by a drug that {drug}?", cells[i],
                 [(cells[j], f"It is rich in {ORGANELLES[who[j]][0]}, and little of its volume is {name}." .replace("Rough", "rough").replace("Smooth", "smooth").replace("Mitochondria", "mitochondria").replace("Lysosomes", "lysosomes")) for j in range(4) if j != i],
                 f"{why} {cells[i]} has by far the most of them.".replace("the most of them", "the largest share of its volume in " + (name[0].lower() + name[1:])), table("Percent of cell volume", ["Cell type", "1", "2", "3", "4"], [[o[0], *[r[j + 1] for r in rows]] for j, o in enumerate(ORGANELLES)]), **BIO)


def pressure_at_rest(rng, d):
    s = rng.choice([-0.6, -0.7, -0.8, -0.9, -1.0, -1.2])
    p0 = rng.choice([0, 0.1, 0.2, 0.3])
    out = rng.choice([-0.1, -0.2, -0.3, -0.4, -0.5, -0.9, -1.1, -1.4])
    limp = out <= s
    if abs(out - s) < 0.05 or abs(s + p0 - out) < 0.05:
        raise Degenerate
    ans = 0.0 if limp else round(out - s, 2)
    f = lambda v: "0 MPa" if abs(v) < 1e-9 else f"{neg(f'{v:.1f}')} MPa"
    pool = [(round(out - s, 2) if limp else 0.0, "The pressure potential does not fall below zero in a cell that has lost its firmness; the membrane pulls away from the wall." if limp else "Water enters until the wall pushes back; the cell does not end up limp."), (round(-s, 2), "That would balance pure water, not this solution."), (round(s + p0, 2), "That is the water potential of the cell at the start."), (round(-out, 2), "Set the water potential of the cell, solute plus pressure, equal to that of the solution."),
            (out, "That is the water potential of the solution. It equals the whole water potential of the cell, not the pressure part."), (p0, "Water moves, so the pressure changes."), (round(p0 + out - s, 2), "The pressure at the start is replaced, not added to."), (round(s + out, 2), "Subtract the solute potential of the cell; do not add it.")]
    return num(rng, f"A plant cell has a solute potential of {neg(s)} MPa and a pressure potential of {p0:g} MPa. It is placed in a large beaker of solution, open to the air, with a solute potential of {neg(out)} MPa. Assume that the solute potential of the cell hardly changes. What is the pressure potential of the cell when water stops moving?", ans, pool,
                 f"In an open beaker the pressure potential is 0, so the solution has Ψ = {neg(out)} MPa. " + (f"That is {'below' if out < s else 'equal to'} the cell's solute potential, so the cell loses water until its wall no longer pushes: the pressure potential is 0." if limp else f"At equilibrium the cell has the same Ψ: {neg(s)} + Ψp = {neg(out)}, so Ψp = {f(ans)}."), None, f, gap=0.0, below_zero=True, **BIO)


def three_cells(rng, d):
    L = ["X", "Y", "Z"]
    s = [rng.choice([-0.5, -0.6, -0.7, -0.8, -0.9, -1.0, -1.1]) for _ in L]
    p = [rng.choice([0.1, 0.2, 0.3, 0.4, 0.5, 0.6]) for _ in L]
    w = [round(a + b, 1) for a, b in zip(s, p)]
    if len(set(w)) < 3 or max(w) > 0:
        raise Degenerate
    order = sorted(range(3), key=lambda i: -w[i])
    bys = sorted(range(3), key=lambda i: -s[i])
    path = lambda o: " to ".join(L[i] for i in o)
    right = path(order)
    if len(set(s)) == 3 and path(bys) == right and rng.random() < 0.7:
        raise Degenerate
    def uphill(o):
        k, (i, j) = next((k, (i, j)) for k, (i, j) in enumerate(zip(o, o[1:])) if w[i] < w[j])
        return f"The {'second' if k else 'first'} step sends water from {L[i]} ({neg(w[i])} MPa in all) to {L[j]} ({neg(w[j])} MPa), toward the higher water potential."
    others = [(path(o), uphill(o)) for o in ([0, 1, 2], [0, 2, 1], [1, 0, 2], [1, 2, 0], [2, 0, 1], [2, 1, 0]) if o != order]
    lead = [(path(bys), "That follows the solute potential alone; pressure counts too.")] if len(set(s)) == 3 else []
    rev = [(path(order[::-1]), "Water moves toward the lower (more negative) water potential.")]
    opts = [o for o in dict((k, v) for k, v in [*others, *rev, *lead]).items() if o[0] != right]
    first = {path(bys), path(order[::-1])}
    opts.sort(key=lambda o: o[0] not in first)
    return words(rng, "The table gives the solute potential and the pressure potential of three plant cells that touch one another. In which direction does water move through them?", right, opts[:3],
                 "The water potentials are " + ", ".join(f"{l}: {neg(a)} + {b} = {neg(c)} MPa" for l, a, b, c in zip(L, s, p, w)) + ". Water moves from the highest to the lowest.",
                 table("Three cells", ["Cell", "Solute (MPa)", "Pressure (MPa)"], [[l, neg(a), b] for l, a, b in zip(L, s, p)]), **BIO)


SOLUTES = [("sucrose", 1), ("NaCl", 2), ("KCl", 2), ("CaCl₂", 3), ("MgCl₂", 3), ("mannitol", 1)]


def swell_or_shrink(rng, d):
    c0 = rng.choice([0.24, 0.30, 0.36])
    want = rng.choice(["swell", "shrink"])
    def pick(kind):
        n, i = rng.choice(SOLUTES)
        m = {"same": 1, "low": rng.choice([0.5, 0.67, 0.75]), "high": rng.choice([1.33, 1.5, 2])}[kind]
        return n, i, round(c0 * m / i, 2)
    r = pick("low" if want == "swell" else "high")
    w = [pick("same"), pick("same"), pick("high" if want == "swell" else "low")]
    tot = lambda t: t[1] * t[2]
    if len({(t[0]) for t in [r, *w]}) < 4 or any(abs(tot(t) - c0) > 0.011 for t in w[:2]):
        raise Degenerate
    if (want == "swell") != (tot(r) < c0 - 0.03) or not (tot(w[2]) > c0 + 0.03 if want == "swell" else tot(w[2]) < c0 - 0.03):
        raise Degenerate
    lab = lambda t: f"{t[2]:.2f} M {t[0]}"
    note = lambda t: (f"Each {t[0]} unit makes {t[1]} ions, so {t[2]:.2f} M is" if t[1] > 1 else f"A molecule of {t[0]} stays whole, so {t[2]:.2f} M is still") + f" {tot(t):.2f} M of dissolved particles, " + ("about the same as the cells: no net movement of water." if abs(tot(t) - c0) < 0.012 else f"{'more' if tot(t) > c0 else 'less'} than the cells: they {'shrink' if tot(t) > c0 else 'swell'}.")
    return words(rng, f"Animal cells neither gain nor lose water in {c0:.2f} M sucrose. In which solution will they {want}? Salts separate completely into ions, and none of the solutes can cross the membrane.", lab(r), [(lab(t), note(t)) for t in w],
                 f"Water follows the number of dissolved particles. The cells match {c0:.2f} M. {lab(r)} gives {r[2]:.2f} × {r[1]} = {tot(r):.2f} M, so water moves {'into' if want == 'swell' else 'out of'} the cells.", None, **BIO)


UPTAKE = [("Lowering the pH of the solution outside the cells", 1, "More H⁺ outside makes the gradient that drives the carrier steeper."), ("Adding more sucrose to the solution outside the cells", 1, "More carriers have sucrose to bring in at any moment."),
          ("Adding a poison that stops cells from making ATP", -1, "Without ATP the pump stops, and the H⁺ gradient runs down."), ("Adding a substance that lets H⁺ slip freely through the membrane", -1, "The gradient collapses, and nothing drives the carrier."), ("Raising the pH of the solution outside the cells", -1, "Less H⁺ outside makes the gradient smaller."),
          ("Adding a sugar that takes sucrose's place on the carrier", -1, "Some carriers bring in the other sugar."), ("Adding a sugar that the carrier cannot bind", 0, "It does not compete with sucrose, and it leaves the H⁺ gradient alone.")]


def sucrose_carrier(rng, d):
    want = rng.choice([1, -1])
    return mistake(rng, "Some plant cells use ATP to pump H⁺ out across the plasma membrane. H⁺ comes back in only through a carrier that brings in a molecule of sucrose with it. "
                        f"Which change would {'speed up' if want > 0 else 'slow'} the uptake of sucrose?", UPTAKE, want, "The H⁺ gradient, which ATP pays for, is what pulls sucrose in.",
                   outcome={1: "Uptake speeds up.", -1: "Uptake slows.", 0: "Uptake does not change."}, **BIO)


def across_the_lung(rng, d):
    a, t = rng.choice([(2, 2), (2, 3), (4, 2), (3, 2), (2, 1.5), (4, 1.5)])
    from fractions import Fraction as Fr
    back = rng.random() < 0.6
    area = {2: "half", 3: "one third", 4: "one fourth"}[a]
    thick = {2: "twice", 3: "three times", 1.5: "1.5 times"}[t]
    base = f"Oxygen crosses the lining of the lung at a rate proportional to the area of the lining and to the difference in oxygen between air and blood, and inversely proportional to the thickness of the lining. A disease leaves a patient with {area} the area and makes the lining {thick} as thick."
    cut = Fr(1, a) / Fr(t).limit_denominator(10)
    need = 1 / cut
    s = lambda v: "The same as before" if v == 1 else f"{dec(float(v), 2)} times what it was" if v > 1 else f"{v} of what it was"
    ans = need if back else cut
    pool = [(1 / ans, "That is the inverse of the factor that is asked for." if back else "The loss of area and the thicker lining both slow the oxygen."), (Fr(a), "That allows for the area only; the lining is thicker as well." if back else "A smaller area slows the oxygen, and so does the thicker lining."), (Fr(1, a), "The oxygen is slowed, so a larger difference is needed." if back else "The thickness of the lining has changed as well."), (Fr(t).limit_denominator(10), "That allows for the thickness only; the area is smaller as well." if back else "A thicker lining slows the oxygen, and so does the smaller area."), (1 / Fr(t).limit_denominator(10), "The lining is thicker, which calls for a larger difference." if back else "The area has changed as well."), (Fr(t).limit_denominator(10) / a, "A thicker lining slows the oxygen; the two changes work in the same direction."), (a / Fr(t).limit_denominator(10), "The two changes work in the same direction, so they multiply."), (Fr(a) + Fr(t).limit_denominator(10), "The two factors multiply; they are not added."), (Fr(1), "The two changes do not cancel; both slow the oxygen.")]
    q = "What must happen to the difference in oxygen between air and blood for the rate to be the same as before the disease?" if back else "If the difference in oxygen between air and blood is unchanged, what is the new rate?"
    if back:
        s = lambda v: "It must stay the same" if v == 1 else f"It must rise to {dec(float(v), 2)} times what it was" if v > 1 else f"It must fall to {v} of what it was"
    return num(rng, f"{base} {q}", float(ans), [(float(v), n) for v, n in pool], f"The area divides the rate by {a}, and the thickness divides it by {dec(t, 1)}: together by {dec(float(need), 2)}." + (f" The difference must be {dec(float(need), 2)} times as large to make up for it." if back else f" The rate is {cut} of what it was."), None, lambda x: s(Fr(x).limit_denominator(60)), gap=0.0, **BIO)


# ------------------------------------------------------------------- Unit 3

def growth_on_supplements(rng, d):
    """A chain of intermediates worked out from which supplement lets each mutant grow."""
    L = rng.sample(["P", "Q", "R", "S"], 4)                # true order; the last one is the end product
    blocks = rng.sample(range(4), 3)                       # step i makes L[i]; strain k cannot do step blocks[k]
    grows = lambda b, sup_: sup_ >= b                       # helped by its product or anything later
    cols = sorted(L)
    rows = [[i + 1, *["+" if grows(b, L.index(c)) else "−" for c in cols]] for i, b in enumerate(blocks)]
    if len(set(blocks)) < 3 or 0 in blocks:
        raise Degenerate
    stim = table("Growth of three mutant strains", ["Strain", *[f"+ {c}" for c in cols]], rows)
    path = lambda o: " → ".join(o)
    saves = {c: sum(L.index(c) >= b for b in blocks) for c in L}
    strains = lambda n: "no strain" if n == 0 else f"{n} strain{'s' if n > 1 else ''}"

    def clashes(orders):
        """For each wrong order, a pair of substances that it has the wrong way round; no pair twice."""
        used, out = set(), {}
        turned = lambda o: [(x, y) for i, x in enumerate(o) for y in o[i + 1:] if saves[x] > saves[y]]
        for o in sorted(orders, key=lambda o: len(turned(o))):
            x, y = next((p for p in turned(o) if p not in used), turned(o)[0])
            used.add((x, y))
            out[path(o)] = f"This puts {x} before {y}, but {x} rescues {strains(saves[x])} and {y} {strains(saves[y])}. The later a substance is made, the more strains it rescues."
        return out
    if rng.random() < 0.5:
        alts = [L[::-1], [L[1], L[0], L[2], L[3]], [L[0], L[2], L[1], L[3]], [L[0], L[1], L[3], L[2]], [L[3], *L[:3]]]
        rng.shuffle(alts)
        clash = clashes(alts[:3])
        return words(rng, "A mold makes a substance it needs through a chain of steps in which P, Q, R and S each occur once. Three mutant strains each lack one enzyme of the chain. The table shows whether each strain grows (+) when a single one of the four is added to its food. In what order are they made?", path(L),
                     [(path(o), clash[path(o)]) for o in alts[:3]],
                     f"{L[3]} rescues all three strains, so it comes last. " + ", ".join(f"{L[k]} rescues {sum(k >= b for b in blocks)}" for k in (2, 1, 0)) + ". Each rescues fewer the earlier it is made.", stim, est=150, **BIO)
    k = rng.randrange(3)
    b = blocks[k]
    right = L[b - 1]
    return words(rng, "A mold makes a substance it needs through a chain of steps in which P, Q, R and S each occur once. Three mutant strains each lack one enzyme of the chain. The table shows whether each strain grows (+) when a single one of the four is added to its food. "
                      f"Which substance should pile up in Strain {k + 1}?", right, [(c, (f"{c} is made after the block, so this strain cannot make it." if L.index(c) >= b else f"{c} is made before the block, but the strain can still turn it into the next substance.")) for c in L if c != right],
                 f"The substances that rescue the most strains come last, so the order is {path(L)}. Strain {k + 1} is rescued by {', '.join(L[b:])} and not by {', '.join(L[:b])}: it cannot turn {right} into {L[b]}, and {right} piles up.", stim, est=150, **BIO)


def right_control(rng, d):
    drug, enz, sub_, solv, amount = rng.choice([("a plant extract", "amylase", "starch", "alcohol", "0.1 mL"), ("a new drug", "lactase", "lactose", "alcohol", "0.2 mL"), ("a compound from a fungus", "catalase", "hydrogen peroxide", "a salt solution", "0.5 mL"), ("a compound from an insect", "a protein-digesting enzyme", "gelatin", "an oily solvent", "0.1 mL"), ("a dye", "lipase", "a fat", "alcohol", "0.3 mL")])
    the = "the " + drug.split(" ", 1)[1].split(" from ")[0].replace("plant extract", "extract").replace("new drug", "drug")
    show = lambda parts: ", ".join(parts[:-1]) + " and " + parts[-1]
    E, S, V, D = enz, sub_, f"{amount} of {solv}", f"{amount} of {solv} with {the} in it"
    right = show([E, S, V])
    cap = lambda t: t[0].upper() + t[1:]
    wrong = [(cap(show([S, D])), "Without the enzyme there is no reaction for the substance to slow."), (cap(show([E, D])), "Without the substrate there is no reaction to measure."), (cap(show([S, V])), f"This tests whether {sub_} breaks down on its own, not whether the solvent affects the enzyme."), (cap(show([E, S, f"twice as much of the {solv} with {the} in it"])), "This tests a larger dose. The solvent and the substance still change together.")]
    if "solvent" in solv or "salt" in solv:
        wrong[3] = (cap(show([E, S, f"twice as much of the solution of {the}"])), "This tests a larger dose. The solvent and the substance still change together.")
    rng.shuffle(wrong)
    return words(rng, f"To test whether {drug} slows {enz}, a student dissolves it in {solv}. Tube 1 holds {enz} and {sub_}. Tube 2 holds {show([E, S, D])}. The reaction is slower in Tube 2. Which third tube is needed before the student can say that {the} is the cause?", cap(right), wrong,
                 f"Tubes 1 and 2 differ in two things, {the} and the {solv.replace('a ', '').replace('an ', '')} it is dissolved in. A tube with the solvent alone shows how much of the change is due to the solvent.", None, **BIO)


def saturated(rng, d):
    vmax = rng.choice([24, 30, 36, 40, 48, 60])
    s = [1, 2, 4, 8, 16, 32]
    rate = [round(vmax * x / (1.0 + x)) for x in s[:3]] + [round(vmax * 0.95), vmax, vmax]
    k = rng.choice([2, 3])
    f = lambda v: f"{v:.0f} µmol/min"
    more = rng.choice([32, 64])
    half = rng.random() < 0.4
    e = 0.5 if half else k
    ans = vmax * e
    return num(rng, f"The table shows the rate of a reaction with a fixed amount of enzyme. What rate should be expected with {'half' if half else WORDS[k].replace('two', 'twice') + ('' if k == 2 else ' times')} as much enzyme and {more} mM of substrate?", ans,
               [(vmax, "The rate at high substrate is set by the amount of enzyme, which has changed."), (vmax * e * more / 16, "At 16 mM the enzyme is already saturated; more substrate does not raise the rate."), (vmax * more / 16, "At 16 mM the enzyme is already saturated; more substrate does not raise the rate. The amount of enzyme does."), (vmax / e, "The rate at saturation goes up and down with the amount of enzyme."), (rate[2] * e, "That uses the rate at 4 mM, where the enzyme is not yet saturated."), (vmax * (e + more / 16), "The two changes are not added; one of them has no effect.")],
               f"The rate stops rising at {vmax} µmol/min: every active site is busy, and more substrate makes no difference. {'Half' if half else 'Twice' if k == 2 else 'Three times'} the enzyme means {'half' if half else 'twice' if k == 2 else 'three times'} the active sites: {f(ans)}.",
               table("Rate and substrate", ["Substrate (mM)", "Rate (µmol/min)"], list(zip(s, rate))), f, **BIO)


# effect of a drug on (oxygen used, ATP made, H+ gradient): percent of untreated mitochondria
DRUGS = {"It blocks the flow of electrons to oxygen": (4, 3, 10), "It blocks the channel through which H⁺ returns and drives ATP synthase": (18, 4, 130), "It lets H⁺ leak back across the inner membrane": (170, 12, 25), "It speeds up ATP synthase": (125, 130, 85)}
DRUG_NOTES = ["Without the flow of electrons, oxygen use and the gradient would both fall to almost nothing.", "With that channel blocked, H⁺ would pile up: the gradient would be larger than normal and slow the flow of electrons.", "A leak would empty the gradient while electrons flowed faster than normal, and little ATP would be made.", "A faster ATP synthase would make more ATP than normal."]


def name_the_drug(rng, d):
    keys = list(DRUGS)
    k = rng.randrange(4)
    j = lambda v: max(2, round(v * rng.uniform(0.92, 1.08)))
    o, a, g = (j(v) for v in DRUGS[keys[k]])
    return words(rng, "Mitochondria were given a drug along with plenty of fuel, oxygen, ADP and phosphate. The table shows what was measured. Which action of the drug explains the data?", keys[k], [(keys[i], DRUG_NOTES[i]) for i in range(4) if i != k],
                 {0: "Electrons cannot reach oxygen, so almost none is used, no H⁺ is pumped, and ATP synthase has nothing to run on.", 1: "H⁺ is still pumped but cannot return, so the gradient grows until it holds back the pumps and, with them, the use of oxygen.", 2: "H⁺ returns without passing through ATP synthase. With no gradient to push against, electrons flow faster and use more oxygen, but little ATP is made.", 3: "H⁺ returns faster through ATP synthase. More ATP is made, the gradient is a little smaller, and electrons flow faster."}[k],
                 table("Compared with untreated mitochondria", ["Measured", "Percent"], [["Oxygen used", o], ["ATP made", a], ["H⁺ gradient", g]]), **BIO)


def two_drugs(rng, d):
    """Drug 1, then a leak for H+: does oxygen use recover, and does ATP?"""
    first = rng.choice(["synthase", "chain"])
    text = {"synthase": "blocks the channel in ATP synthase through which H⁺ returns", "chain": "blocks the last step of the electron transport chain, in which oxygen accepts electrons"}[first]
    o = first == "synthase"
    return grid(rng, f"Drug 1 {text}. When it is added to mitochondria with plenty of fuel and ADP, the use of oxygen drops sharply. Drug 2, which lets H⁺ leak freely across the inner membrane, is then added as well. What happens?",
                ("The use of oxygen rises" if o else "The use of oxygen stays low", "The use of oxygen stays low" if o else "The use of oxygen rises"),
                ("ATP synthase still makes no ATP", "ATP synthase begins to make ATP"),
                "Oxygen use had fallen because H⁺ piled up and held back the flow of electrons. The leak removes that hold." if o else "Electrons still cannot pass to oxygen, whatever happens to the H⁺ gradient.",
                "ATP synthase needs a gradient of H⁺ to run, and the leak removes it.",
                "The leak lets the H⁺ out. Electrons flow freely again and oxygen is used, but no H⁺ passes through ATP synthase." if o else "The leak removes what is left of the gradient. The chain is still blocked at oxygen, so none is used, and without a gradient there is no ATP from ATP synthase.", join=", and ", **BIO)


def sealed_plant(rng, d):
    r = rng.choice([2, 3, 4, 5, 6])
    netl = rng.choice([8, 10, 12, 14, 15, 18])
    h = rng.choice([8, 10, 12, 14, 16])
    day = netl * h - r * (24 - h)
    f = lambda v: f"{'Falls' if v > 0 else 'Rises'} by {abs(v):.0f} mg" if v else "Does not change"
    base = f"A plant is sealed in a clear container. In the light, the carbon dioxide in the container falls by {netl} mg each hour. In the dark, it rises by {r} mg each hour. Respiration goes on at the same rate in light and dark."
    if rng.random() < 0.5:
        g = lambda v: f"{v:.0f} mg"
        return num(rng, f"{base} How much carbon dioxide does photosynthesis take up in {h} hours of light?", (netl + r) * h,
                   [(netl * h, "That is the net change. Photosynthesis also takes up the carbon dioxide that respiration gives off in the light."), ((netl - r) * h, "Add the respiration that is hidden by photosynthesis; do not subtract it."), (day, "That is the change over a whole day."), (netl * h + r * 24, "Count respiration during the hours of light only."), (netl * h + r * (24 - h), "Count respiration during the hours of light, not during the dark."), (netl + r, "That is for one hour."), (r * h, "That is the carbon dioxide given off by respiration in the light.")],
                   f"In the light, respiration still gives off {r} mg each hour, so photosynthesis takes up {netl} + {r} = {netl + r} mg each hour. In {h} hours: {(netl + r) * h} mg.", None, g, **BIO)
    if day == 0:
        raise Degenerate
    cand = [((netl + r) * h - r * (24 - h), "The figure for the light already includes respiration."), ((netl - r) * h - r * (24 - h), "The figure for the light already includes respiration; do not subtract it twice."), (netl * h, "The dark hours count too."), (-day, "Compare the two totals again: which is larger?"), (netl * h - r * 24, "In the light, the net figure already includes respiration."), (netl * h + r * (24 - h), "In the dark the carbon dioxide rises, so that part is subtracted."), (netl * 24 - r * 24, "Use the number of hours of light and of dark.")]
    rng.shuffle(cand)
    kept, seen = [], {f(day)}
    for v, n in cand:
        if f(v) not in seen and abs(v - day) > 4:
            seen.add(f(v))
            kept.append((f(v), n))
    return words(rng, f"{base} How does the amount of carbon dioxide change over a day with {h} hours of light?", f(day), kept[:3],
                 f"In the light it falls by {netl} × {h} = {netl * h} mg. In the dark it rises by {r} × {24 - h} = {r * (24 - h)} mg. Over the day it {f(day)[0].lower() + f(day)[1:]}.", None, **BIO)


def bypass(rng, d):
    donor = rng.random() < 0.5
    base = "In chloroplasts, electrons pass from water to photosystem II, along a chain of carriers to photosystem I, and on to NADP⁺. A weed killer blocks the chain between the two photosystems."
    if donor:
        return grid(rng, f"{base} Treated chloroplasts in the light are given a chemical that hands electrons directly to photosystem I. What happens?", ("NADPH is made again", "NADPH is still not made"), ("oxygen is still not released", "oxygen is released again"),
                    "Photosystem I has a new source of electrons, and it can still pass them to NADP⁺.", "Oxygen comes from splitting water to refill photosystem II, which is still blocked.", "The chemical makes up for the missing electrons at photosystem I, so NADP⁺ is reduced. Photosystem II cannot pass its electrons on, so water is not split.", join=", and ", **BIO)
    return grid(rng, f"{base} Treated chloroplasts in the light are given a chemical that takes electrons directly from photosystem II. What happens?", ("Oxygen is released again", "Oxygen is still not released"), ("NADPH is still not made", "NADPH is made again"),
                "Photosystem II can pass on its electrons again, so it takes new ones from water.", "The electrons go to the chemical, not to photosystem I and NADP⁺.", "The chemical empties photosystem II, which then splits water to refill itself and releases oxygen. Photosystem I still gets no electrons, so NADP⁺ is not reduced.", join=", and ", **BIO)


def two_ways_with_sugar(rng, d):
    a, b = rng.choice([1, 2, 3, 4, 5]), rng.choice([1, 2, 3, 4, 6, 8, 9, 10])
    o2, co2 = 6 * a, 6 * a + 2 * b
    if rng.random() < 0.5:
        f = lambda v: f"{v:.0f} mmol"
        return num(rng, f"Yeast in a closed flask uses {o2} mmol of oxygen and gives off {co2} mmol of carbon dioxide in an hour. Respiration uses 6 O₂ and makes 6 CO₂ for each glucose; fermentation uses no O₂ and makes 2 CO₂ for each glucose. How much glucose did the yeast ferment?", b,
                   [(co2 - o2, "That is the carbon dioxide from fermentation; each glucose gives two."), (a, "That is the glucose used in respiration."), (a + b, "That is all of the glucose, respired and fermented."), (co2 / 2, "Some of the carbon dioxide came from respiration."), (co2 / 6, "That treats all of the carbon dioxide as coming from respiration."), ((co2 - o2) / 6, "Each glucose that is fermented gives 2 CO₂, not 6."), (b * 1.5 if b % 2 == 0 else b + 2, None), (2 * (co2 - o2), "Divide by 2; do not multiply.")],
                   f"Respiration made as much CO₂ as it used O₂: {o2} mmol. The other {co2 - o2} mmol came from fermentation, 2 for each glucose: {b} mmol.", None, f, gap=0.01, check=lambda v: f"Fermenting {f(v)} of glucose gives {2 * v:.0f} mmol of CO₂. With the {o2} mmol from respiration that makes {o2 + 2 * v:.0f} mmol, not {co2}.", **BIO)
    x = rng.choice([30, 32])
    tot = x * a + 2 * b
    share = 100 * 2 * b / tot
    f = lambda v: f"{v:.0f} mmol"
    return num(rng, f"Yeast in a closed flask uses {o2} mmol of oxygen and gives off {co2} mmol of carbon dioxide in an hour. Respiration uses 6 O₂ and makes 6 CO₂ and about {x} ATP for each glucose; fermentation uses no O₂ and makes 2 CO₂ and 2 ATP for each glucose. About how much ATP did the yeast make?", tot,
               [(x * a, "Fermentation made some ATP as well."), (x * (a + b), "Only the glucose that was respired gives that much ATP."), (x * a + (co2 - o2) * 2, "The carbon dioxide from fermentation has to be divided by 2 to find the glucose."), (x * o2 / 6 * 6, "Six O₂ are used for each glucose."), (2 * (a + b), "Part of the glucose was respired, which gives far more ATP."), (x * co2 / 6, "Some of the carbon dioxide came from fermentation."), (2 * a + x * b, "The two pathways are switched.")],
               f"Respired: {o2} ÷ 6 = {a} mmol of glucose, for {x * a} mmol of ATP. Fermented: ({co2} − {o2}) ÷ 2 = {b} mmol, for {2 * b} mmol of ATP. Together {tot} mmol, of which fermentation gave about {share:.0f}%.", None, f, gap=0.02, **BIO)


# ------------------------------------------------------------------- Unit 4

def run_pathway(signs, signal, mutant=None):
    """``signs[i]`` is +1 or −1: how each member acts on the next. The signal acts on the first
    protein, the last protein on the gene. ``mutant``: {protein index: "missing" or "always on"}."""
    on = signal
    for i in range(len(signs)):
        on = on if signs[i] > 0 else not on
        state = (mutant or {}).get(i)
        if i < len(signs) - 1 and state:
            on = state == "always on"
    return on


def pathway_mutants(rng, d):
    n = rng.choice([3, 4])
    signs = [rng.choice([1, -1]) for _ in range(n + 1)]
    if all(s > 0 for s in signs):
        raise Degenerate
    P = "KLMN"[:n]
    verb = lambda s: "turns on" if s > 0 else "shuts off"
    text = f"A signal {verb(signs[0])} protein {P[0]}. " + " ".join(f"{P[i]} {verb(signs[i + 1])} {P[i + 1]}." for i in range(n - 1)) + f" {P[-1]} {verb(signs[-1])} a gene. A protein or gene that something turns on is off without it, and one that something shuts off is on without it."
    singles = [({i: st}, f"{P[i]} is {'missing' if st == 'missing' else 'always on'}") for i in range(n) for st in ("missing", "always on")]
    doubles = [({i: a, j: b}, f"{P[i]} is {a} and {P[j]} is {b}") for i in range(n) for j in range(i + 1, n) for a in ("missing", "always on") for b in ("missing", "always on")]
    pool = singles + doubles
    normal = {s: run_pathway(signs, s) for s in (False, True)}
    want = rng.choice(["on", "off"])                       # in which mutant is the gene on whether or not the signal is there?
    goal = want == "on"
    fits = lambda m: run_pathway(signs, False, m) == goal and run_pathway(signs, True, m) == goal
    good, bad = [p for p in pool if fits(p[0])], [p for p in pool if not fits(p[0])]
    r = rng.choice(good)
    w = rng.sample(bad, 3)
    if sum(len(x[0]) == 2 for x in w) == 0 and len(r[0]) == 2 or sum(len(x[0]) == 1 for x in w) == 0 and len(r[0]) == 1:
        raise Degenerate
    last = lambda m: max(m)
    def note(m, name):
        i = last(m)
        after = run_pathway(signs, True, m)
        gene = f"the gene is {'on' if after else 'off'} with or without the signal"
        return f"{P[min(m)]} is {m[min(m)]}, but {P[i]} comes after it and is {m[i]}. That settles it: {gene}." if len(m) == 2 else f"With {P[i]} {m[i]}, nothing before it matters, and {gene}."
    i = last(r[0])
    return words(rng, f"{text} In which mutant is the gene {want} whether or not the signal is present?", r[1][0].upper() + r[1][1:], [(x[1], note(*x)) for x in w],
                 f"Start from the changed protein nearest the gene, {P[i]}. With {P[i]} {r[0][i]}, following the arrows to the gene leaves it {want}, and nothing before {P[i]} can change that. (In normal cells the gene is {'on' if normal[True] else 'off'} with the signal and {'on' if normal[False] else 'off'} without it.)", None, est=150, **BIO)


def amplification(rng, d):
    g, c, k = rng.choice([5, 10, 20]), rng.choice([50, 100, 200, 500]), rng.choice([10, 20, 50])
    per = rng.choice([2, 4])
    base = f"In a cell, one receptor bound to its signal activates {g} G proteins. Each G protein turns on one enzyme, which makes {c} molecules of cyclic AMP. It takes {per} molecules of cyclic AMP to activate one kinase, and each kinase then acts on {k} target proteins."
    full = g * c / per * k
    f = lambda v: f"{v:,.0f}"
    if rng.random() < 0.5:
        return num(rng, f"{base} How many target proteins are acted on because of one bound receptor?", full,
                   [(g * c * k, f"Each kinase needs {per} molecules of cyclic AMP, not one."), (g * c * k * per, f"Divide by {per}; it takes {per} cyclic AMP for each kinase."), (g * c / per, "That is the number of kinases."), (g * k, "Leave no step out: the enzyme makes many molecules of cyclic AMP."), (c / per * k, f"The receptor activates {g} G proteins, not one."), (g + c + k, "The steps multiply; they are not added."), (g * c, "That is the number of cyclic AMP molecules.")],
                   f"{g} × {c} = {g * c:,} cyclic AMP; ÷ {per} = {g * c // per:,} kinases; × {k} = {full:,.0f} target proteins.", None, f, **BIO)
    cut = rng.choice([80, 75, 60, 50, 90])
    left = (100 - cut) / 100
    new = full * left
    need = 1 / left
    h = lambda v: "The same number" if v == 1 else f"{dec(v, 1)} times as many"
    return num(rng, f"{base} A drug destroys {cut}% of the cyclic AMP as soon as it is made. How many receptors must be bound for the same number of target proteins to be acted on as before, compared with the number without the drug?", need,
               [(100 / cut, f"The drug destroys {cut}%, so {100 - cut}% is left. Divide by what is left."), (1 + cut / 100, f"Adding {cut}% more receptors does not make up for losing {cut}% of every receptor's output."), (need * per, "The number of cyclic AMP for each kinase is the same with and without the drug."), (need * need, f"That makes up for the loss twice. The drug destroys cyclic AMP at one step only, so one factor of {dec(need, 1)} is enough."), (1.0, "Each receptor now has less effect, so more of them are needed."), (need / 2, None), (need * 1.5, None)],
               f"With {100 - cut}% of the cyclic AMP left, each receptor leads to {new:,.0f} target proteins and not {full:,.0f}. It takes {full:,.0f} ÷ {new:,.0f} = {dec(need, 1)} times as many receptors.", None, h, check=lambda v: f"{dec(v, 1)} times as many receptors, at {new:,.0f} target proteins each, do the work of {dec(v * new / full, 2)} receptors without the drug. It should be 1.", **BIO)


CAMP = [("A drug that blocks the enzyme that makes cyclic AMP", -1, "It acts after the G protein, so it stops the output."), ("A drug that speeds up the enzyme that breaks down cyclic AMP", -1, "Cyclic AMP is removed faster than before."), ("A drug that keeps the signal molecule from binding to the receptor", 0, "The G protein no longer waits for the receptor."),
        ("A drug that removes the receptor from the cell surface", 0, "The G protein is stuck in its active form with or without the receptor."), ("More of the signal molecule", 0, "The G proteins are already active, whatever the receptor does."), ("A drug that blocks the kinase that cyclic AMP activates", 0, "The kinase comes after cyclic AMP, so blocking it does not lower the amount of cyclic AMP."),
        ("A drug that blocks the enzyme that breaks down cyclic AMP", 1, "Cyclic AMP is removed more slowly and builds up even more.")]


def stuck_g_protein(rng, d):
    return mistake(rng, "A bacterial toxin changes a G protein so that it can no longer switch itself off. The G protein keeps turning on the enzyme that makes cyclic AMP, and the cells lose salt and water. Which treatment would lower the amount of cyclic AMP in these cells?", CAMP, -1,
                   "To help, a treatment must act on the pathway after the G protein that is stuck, and before or at cyclic AMP itself.", outcome={1: "Cyclic AMP rises.", -1: "Cyclic AMP falls.", 0: "Cyclic AMP does not change."}, **BIO)


def two_hormones(rng, d):
    """(level of the first hormone, level of the second)"""
    defects = {"Gland 2 cannot make its hormone": ("high", "low"), "Gland 1 cannot make its hormone": ("low", "low"), "Gland 2 makes its hormone without waiting for a signal": ("low", "high"), "Gland 1 does not respond to the hormone of Gland 2": ("high", "high")}
    k = rng.choice(list(defects))
    a, b = defects[k]
    notes = {("high", "low"): "Then Hormone 2 would be low, and with nothing to hold Gland 1 back, Hormone 1 would be high.", ("low", "low"): "Then Hormone 1 would be low, and Hormone 2 would be low because nothing calls for it.", ("low", "high"): "Then Hormone 2 would be high, and it would hold Hormone 1 low.", ("high", "high"): "Then Gland 1 would go on releasing Hormone 1, and Gland 2 would answer with more Hormone 2: both high."}
    va = {"high": rng.choice([14, 18, 22]), "low": rng.choice([0.2, 0.3, 0.4])}[a]
    vb = {"high": rng.choice([260, 310, 340]), "low": rng.choice([12, 18, 25])}[b]
    return words(rng, "Gland 1 releases Hormone 1, which makes Gland 2 release Hormone 2. Hormone 2 acts on the body and also makes Gland 1 release less Hormone 1. The table shows a patient's levels. Which defect explains them?", k, [(o, notes[v]) for o, v in defects.items() if o != k],
                 f"Hormone 1 is {a} and Hormone 2 is {b}. " + {("high", "low"): "Gland 1 is calling for Hormone 2 and getting none, so nothing holds Gland 1 back.", ("low", "low"): "With so little Hormone 2, a healthy Gland 1 would release much Hormone 1. It does not.", ("low", "high"): "Gland 2 is active though Hormone 1 is hardly there, and its hormone holds Gland 1 back as usual.", ("high", "high"): "So much Hormone 2 should have shut Gland 1 down, and it has not."}[(a, b)],
                 table("Hormones in the blood", ["", "Patient", "Healthy range"], [["Hormone 1", va, "1 to 5"], ["Hormone 2", vb, "50 to 150"]]), **BIO)


def dna_through_division(rng, d):
    n2 = rng.choice([8, 12, 14, 16, 20, 24, 36, 40])
    c = rng.choice([4.0, 6.0, 8.0, 10.0, 12.0])
    n = n2 // 2
    stages = {"in metaphase of mitosis": (n2, 2 * c), "in metaphase I of meiosis": (n2, 2 * c), "in metaphase II of meiosis": (n, c), "in G2, before mitosis begins": (n2, 2 * c), "in anaphase of mitosis, just after the sister chromatids separate": (2 * n2, 2 * c), "in anaphase II of meiosis, just after the sister chromatids separate": (n2, c), "at the end of meiosis, as a sperm cell": (n, c / 2)}
    k = rng.choice(list(stages))
    ch, pg = stages[k]
    f = lambda a, b: f"{a} chromosomes and {b:g} pg of DNA"
    cand = [(a, b) for a in (n, n2, 2 * n2) for b in (c / 2, c, 2 * c) if (a, b) != (ch, pg)]
    near = [x for x in cand if (x[0] == ch) != (x[1] == pg)]
    far = [x for x in cand if x not in near]
    rng.shuffle(near), rng.shuffle(far)
    def note(a, b):
        out = []
        apart, halved = "separate" in k, "metaphase II " in k or "anaphase II " in k or "sperm" in k
        if a != ch:
            if apart and a < ch and not (halved is False and a == n):
                out.append(f"Once sister chromatids are apart, each one counts as a chromosome, so there are {ch}.")
            elif halved and a > ch:
                out.append(f"Meiosis I has already halved the number of chromosomes, so there are not {a}.")
            elif a == n:
                out.append(f"Only meiosis I halves the number of chromosomes, and it is not over yet, so there are not {n}." if "meiosis" in k else f"Mitosis does not halve the number of chromosomes, so there are not {n}.")
            else:
                out.append(f"Joined sister chromatids count as one chromosome, so S phase did not raise the number to {a}.")
        if b != pg:
            out.append(f"{b:g} pg is the amount " + ("in a cell after both divisions of meiosis." if b == c / 2 else "before S phase doubled the DNA." if b == c and pg == 2 * c else "after meiosis I. Meiosis II halves it again." if b == c else "after S phase. " + ("The cell has divided once since then." if pg == c else "The cell has divided twice since then.")))
        return " ".join(out)
    return words(rng, f"A body cell of an animal in G1 has {n2} chromosomes and {c:g} picograms (pg) of DNA. What does one of its cells hold {k}?", f(ch, pg), [(f(*x), note(*x)) for x in [*near[:2], *far[:1]]],
                 f"S phase doubled the DNA to {2 * c:g} pg. " + (f"The sister chromatids are still joined, so the number of chromosomes is {n2}." if (ch, pg) == (n2, 2 * c) else f"Each separated chromatid now counts as a chromosome, and the cell has not yet divided: {ch}." if ch == 2 * n2 else f"Meiosis I has halved both the chromosomes, to {n}, and the DNA, to {c:g} pg." + (f" When the sister chromatids separate, the count goes back up to {n2}, still in one cell." if ch == n2 else f" Meiosis II halves the DNA again, to {c / 2:g} pg." if pg == c / 2 else " The sister chromatids are still joined.")), None, **BIO)


CYCLIN = [("cannot make the cyclin", "The cells stop before mitosis, with their DNA copied", "Without the cyclin the kinase stays off, and the cell never enters mitosis."), ("make a cyclin that cannot be broken down", "The cells enter mitosis and do not finish it", "The kinase stays on, and leaving mitosis requires it to be switched off."),
          ("have a kinase that is active even without the cyclin", "The cells enter mitosis early, some before their DNA is copied", "Nothing holds the kinase back until the cyclin has built up."), ("make the cyclin at the normal rate but have twice the normal amount of the kinase", "The cells divide about as they did before", "There was already more of the kinase than the cyclin could join. The number of pairs depends on the cyclin, which builds up at the same pace as before.")]


def cyclin_mutants(rng, d):
    k = rng.randrange(4)
    m, out, why = CYCLIN[k]
    return words(rng, f"In dividing cells of one species, a kinase starts mitosis, but only when a cyclin is joined to it. The cells always hold more of the kinase than of the cyclin, which builds up during G2. When enough of the pairs have formed, mitosis starts. The cyclin is then broken down, which switches the kinase off and lets the cell leave mitosis. What should happen in mutant cells that {m}?", out, [(o, f"That would follow if the cells could {'not make the cyclin' if i == 0 else 'not break the cyclin down' if i == 1 else 'switch on the kinase without the cyclin' if i == 2 else 'build up the cyclin and break it down as usual, with the kinase waiting for it'}.") for i, (_, o, _) in enumerate(CYCLIN) if i != k], why, None, **BIO)


def two_genes_tumor(rng, d):
    want_top = rng.random() < 0.6
    if want_top:
        r = rng.choice([(0, 1), (0, 2)])
        w = rng.sample([(2, 1), (1, 1), (0, 0), (2, 2), (1, 2)], 3)
        if (0, 0) not in w and not any(s == 1 for s, _ in w):
            raise Degenerate
    else:
        r = (1, 0)
        w = rng.sample([(0, 0), (2, 1), (0, 1), (1, 1), (2, 2)], 3)
    cells = [r, *w]
    order = rng.sample(range(4), 4)
    rows = [[i + 1, cells[order[i]][0], cells[order[i]][1]] for i in range(4)]
    pos = {order[i]: f"Cell {i + 1}" for i in range(4)}
    note = lambda s, g: f"It has {'no working copy' if s == 0 else 'one working copy' if s == 1 else 'two working copies'} of Gene S, so the brake {'is gone' if s == 0 else 'still works'}, and {'no copy' if g == 0 else 'one copy' if g == 1 else 'two copies'} of Gene G {'is' if g < 2 else 'are'} stuck on, so the push to divide is {'normal' if g == 0 else 'constant'}."
    return words(rng, f"The protein of Gene S stops cells with damaged DNA from dividing; one working copy is enough. The protein of Gene G starts division when a growth signal arrives; some mutant copies are always on, and one is enough to have an effect. The table shows four cells. Which cell is most likely to {'divide without control' if want_top else 'divide normally'}?",
                 pos[0], [(pos[i + 1], note(*x)) for i, x in enumerate(w)], note(*r) + (" Both controls have failed." if want_top else " Neither control has failed."),
                 table("Copies of two genes in four cells", ["Cell", "Working S", "Always-on G"], rows), **BIO)


# ------------------------------------------------------------------- Unit 5

GENES = [("tomato", "plants", ("tall", "short"), ("round fruit", "pear-shaped fruit")), ("fruit", "flies", ("gray body", "black body"), ("long wings", "short wings")), ("corn", "plants", ("purple kernels", "white kernels"), ("smooth kernels", "wrinkled kernels")), ("field", "mice", ("dark coat", "pale coat"), ("straight tail", "kinked tail"))]


def linked_offspring(rng, d):
    org, kind, (A, a), (B, b) = rng.choice(GENES)
    dist = rng.choice([4, 6, 8, 10, 12, 16, 20, 24, 30])
    N = rng.choice([200, 400, 500, 1000, 800])
    coupled = rng.random() < 0.5
    cls = [(A, B), (A, b), (a, B), (a, b)]
    parental = {(A, B), (a, b)} if coupled else {(A, b), (a, B)}
    k = rng.choice(cls)
    exp = {c: N * ((100 - dist) if c in parental else dist) / 200 for c in cls}
    ans = exp[k]
    if ans != int(ans):
        raise Degenerate
    p1, p2 = (f"{A} and {B}", f"{a} and {b}") if coupled else (f"{A} and {b}", f"{a} and {B}")
    f = lambda v: f"{v:.0f}"
    swap = N * (dist if k in parental else 100 - dist) / 200
    return num(rng, f"In {org} {kind}, the genes for two traits are {dist} map units apart on one chromosome. The allele for {A} is dominant to the one for {a}, and the allele for {B} to the one for {b}. A true-breeding parent with {p1} is crossed with a true-breeding parent with {p2}. Their offspring are crossed with {kind} that show both recessive traits, and {N:,} young are raised. About how many are expected to have {k[0]} and {k[1]}?", ans,
               [(swap, "Work out which combinations came from the first parents. Those are the common ones."), (N / 4, "That would hold for genes on different chromosomes."), (ans * 2, f"That is both {'parental' if k in parental else 'recombinant'} classes together."), (swap * 2, "Work out which combinations came from the first parents, and split each kind between two classes."), (N * dist / 100 / 4, "The recombinants fall into two classes, not four."), (N * 9 / 16, "That is for a cross of two heterozygous parents with unlinked genes."), (N * 3 / 16, "That is for a cross of two heterozygous parents with unlinked genes."), (ans / 2, "The two classes of each kind share the total for that kind equally.")],
               f"The combinations {p1}, and {p2}, come from the first parents. {k[0][0].upper() + k[0][1:]} with {k[1]} is {'one of them' if k in parental else 'a new combination, made by crossing over'}. " + (f"{100 - dist}% of the young are parental, half of them in each class" if k in parental else f"{dist}% of the young are recombinant, half of them in each class") + f": {N:,} × {(100 - dist if k in parental else dist)}% ÷ 2 = {f(ans)}.", None, f, gap=0.03, est=140, **BIO)


def testcross_counts(rng, d):
    org, kind, (A, a), (B, b) = rng.choice(GENES)
    dist = rng.choice([8, 10, 12, 14, 16, 18, 20, 22, 25])
    N = rng.choice([400, 500, 800, 1000])
    coupled = rng.random() < 0.5
    rec = N * dist // 100
    j1, j2 = rng.randint(-4, 4), rng.randint(-6, 6)
    r1, p1 = rec // 2 + j1, (N - rec) // 2 + j2
    r2, p2 = rec - r1, N - rec - p1
    counts = {(A, B): p1, (a, b): p2, (A, b): r1, (a, B): r2} if coupled else {(A, b): p1, (a, B): p2, (A, B): r1, (a, b): r2}
    f = lambda v: f"{v:.0f} map units"
    rows = [[f"{x}, {y}", counts[(x, y)]] for x, y in [(A, B), (A, b), (a, B), (a, b)]]
    x = 100 * (r1 + r2) / N
    return num(rng, f"In {org} {kind}, the allele for {A} is dominant to the one for {a}, and the allele for {B} to the one for {b}. A parent heterozygous for both genes is crossed with one that shows both recessive traits. The table shows the {N:,} offspring. About how far apart are the genes?", x,
               [(100 - x, "The two smaller classes are the recombinants, whichever traits they show."), (x / 2, "Both recombinant classes count."), (50, "At 50% recombinant the genes would sort independently; here the four classes are far from equal."), (2 * x, "Divide the recombinants by all of the offspring, not by half of them."), (100 * (r1 + r2) / (p1 + p2) if abs(100 * (r1 + r2) / (p1 + p2) - x) > 1.5 else None, "Divide by all of the offspring, not by the parental classes."), (100 * p1 / N, "That is one of the parental classes."), ((r1 + r2) / 10 if N < 1000 else None, f"Divide by the {N} offspring counted here."), (x + 25, None)],
               f"The two smallest classes, {min(r1, r2)} and {max(r1, r2)}, are the recombinants. ({r1} + {r2}) ÷ {N:,} = {x:.0f}%, which is {f(x)}.",
               table("Offspring of the cross", ["Traits", "Number"], rows), f, gap=0.06, check=lambda v: f"Genes that far apart would give about {v / 100 * N:.0f} recombinants among {N:,} young. The two smaller classes hold {r1 + r2}.", **BIO)


def gene_order(rng, d):
    L = rng.sample(["r", "s", "t", "v"], 4)
    gaps = [rng.choice([3, 4, 5, 6, 7, 8, 9, 11, 12]) for _ in range(3)]
    if len(set(gaps)) < 3:
        raise Degenerate
    pos = {L[0]: 0, L[1]: gaps[0], L[2]: gaps[0] + gaps[1], L[3]: sum(gaps)}
    dist = lambda a, b: abs(pos[a] - pos[b])
    pairs = [(a, b) for i, a in enumerate(sorted(L)) for b in sorted(L)[i + 1:]]
    hide = rng.choice(pairs)
    show = [p for p in pairs if p != hide]
    # leave out one more pair, if the distances that are left still fix the answer
    rng.shuffle(show)

    def answers(ps):
        """Every distance between the hidden pair that agrees with the known ones."""
        d_ = {frozenset(p_): dist(*p_) for p_ in ps}
        spots = [{ps[0][0]: 0}]
        while spots and len(spots[0]) < 4:
            done = spots[0]
            new = next((g for g in L if g not in done and any(frozenset((g, h)) in d_ for h in done)), None)
            if new is None:
                return set()
            near = next(h for h in done if frozenset((new, h)) in d_)
            spots = [{**q_, new: q_[near] + k * d_[frozenset((new, near))]} for q_ in spots for k in (1, -1)]
            spots = [q_ for q_ in spots if all(abs(q_[a] - q_[b]) == dist(a, b) for a, b in ps if a in q_ and b in q_)]
        return {abs(q_[hide[0]] - q_[hide[1]]) for q_ in spots}
    use = sorted(show[:4]) if len(answers(show[:4])) == 1 else sorted(show)
    if len(answers(use)) != 1:
        raise Degenerate
    ans = dist(*hide)
    f = lambda v: f"{v:.0f} map units"
    known = {p: dist(*p) for p in use}
    vals = sorted(set(known.values()))
    pool = [(abs(x - y), f"Place all four genes on one line that fits every distance; {x} − {y} does not fit it.") for x in vals for y in vals if x > y] + [(x + y, f"Place all four genes on one line that fits every distance; {x} + {y} does not fit it.") for i, x in enumerate(vals) for y in vals[i:]]
    rng.shuffle(pool)
    path = "–".join(L if L[0] < L[-1] else L[::-1])
    return num(rng, f"Four genes, r, s, t and v, lie on one chromosome. The table gives the distances between some of them. What is the distance between {hide[0]} and {hide[1]}?", ans, [(v, n) for v, n in pool if v > 0],
               f"The only order that fits every distance is {path}, with gaps of {', '.join(str(g) for g in (gaps if L[0] < L[-1] else gaps[::-1]))}. {hide[0]} and {hide[1]} are {ans} apart.",
               table("Distances", ["Genes", "Map units"], [[f"{a} and {b}", v] for (a, b), v in known.items()]), f, gap=0.01, est=150, **BIO)


def carrier_odds(rng, d):
    from fractions import Fraction as Fr
    case = rng.choice(["sib+carrier", "sib+sib", "sib+pop", "xlinked"])
    s = lambda v: "0" if v == 0 else str(Fr(v))
    if case == "sib+carrier":
        text = "Cystic fibrosis is an autosomal recessive condition. Ana does not have it, but her brother does; their parents do not. Ana's partner is known to be a carrier. What is the probability that their first child will have the condition?"
        ans, bad = Fr(1, 6), [(Fr(1, 4), "Ana is not certain to be a carrier. Among the unaffected children of two carriers, 2 in 3 are."), (Fr(1, 8), "Ana is known not to have the condition, so the chance that she is a carrier is 2 in 3, not 1 in 2."), (Fr(2, 3), "That is the chance that Ana is a carrier."), (Fr(1, 12), "The partner is a carrier for certain."), (Fr(1, 3), "Two carriers have an affected child 1 time in 4.")]
        why = "Both of Ana's parents are carriers. She is unaffected, so she is AA or Aa in the ratio 1 : 2, a carrier with probability 2/3. 2/3 × 1 × 1/4 = 1/6."
    elif case == "sib+sib":
        text = "Two unaffected people each have a sibling with the same autosomal recessive condition. All four of their parents are unaffected. What is the probability that their first child will have the condition?"
        ans, bad = Fr(1, 9), [(Fr(1, 4), "Neither of them is certain to be a carrier. Each has a chance of 2 in 3."), (Fr(1, 16), "Each is known to be unaffected, so the chance of being a carrier is 2 in 3, not 1 in 2."), (Fr(4, 9), "That is the chance that both are carriers."), (Fr(1, 6), "That holds when one of the two is a carrier for certain."), (Fr(2, 9), "Two carriers have an affected child 1 time in 4.")]
        why = "Each has two carrier parents and is unaffected, so each is a carrier with probability 2/3. 2/3 × 2/3 × 1/4 = 1/9."
    elif case == "sib+pop":
        q = rng.choice([20, 25, 30, 40, 50])
        text = f"Dev does not have a certain autosomal recessive condition, but his sister does; their parents do not. In the population that his partner comes from, 1 person in {q} is a carrier, and she is unaffected, with no family history of it. What is the probability that their first child will have the condition?"
        ans = Fr(2, 3) * Fr(1, q) * Fr(1, 4)
        bad = [(Fr(1, q) * Fr(1, 4), "Dev is not certain to be a carrier. His chance is 2 in 3."), (Fr(1, 2) * Fr(1, q) * Fr(1, 4), "Dev is known to be unaffected, so his chance of being a carrier is 2 in 3, not 1 in 2."), (Fr(2, 3) * Fr(1, q), "That is the chance that both are carriers; then 1 child in 4 is affected."), (Fr(1, 6), "That treats the partner as a carrier for certain."), (Fr(2, 3) * Fr(1, q) * Fr(1, 2), "Two carriers have an affected child 1 time in 4, not 1 time in 2.")]
        why = f"Dev is a carrier with probability 2/3 and his partner with probability 1/{q}. 2/3 × 1/{q} × 1/4 = {s(ans)}."
    else:
        boy = rng.random() < 0.5
        text = f"A form of color blindness is caused by a recessive allele on the X chromosome. Mia has normal vision, and so do both of her parents, but her brother is color-blind. Her partner has normal vision. What is the probability that their first {'son' if boy else 'child'} will be color-blind?"
        ans = Fr(1, 4) if boy else Fr(1, 8)
        bad = [(Fr(1, 2), "Mia is not certain to be a carrier. Her chance is 1 in 2."), (Fr(1, 8) if boy else Fr(1, 4), "The question is about a son, so the chance of having a boy does not enter." if boy else "Only sons would be affected, and the child may be a girl."), (Fr(1, 3), "That takes Mia's chance of being a carrier as 2 in 3, as for a condition that is not X-linked" + (". Her parents can have no color-blind daughter, so her good vision tells nothing, and her chance is 1 in 2." if boy else ", and counts sons only. Her parents can have no color-blind daughter, so her good vision tells nothing, and her chance is 1 in 2.")), (Fr(1, 6), "That is 2/3 × 1/4, the rule for a recessive condition on another chromosome. On the X chromosome, Mia is a carrier 1 time in 2, and sons need only one copy."), (Fr(1, 16), "Mia's partner has normal vision, so he does not carry the allele.")]
        why = "Mia's mother must be a carrier. Mia got a normal X from her father and either X from her mother: a carrier with probability 1/2. She passes the allele to half of her sons: " + ("1/2 × 1/2 = 1/4." if boy else "1/2 × 1/2 × 1/2 (a boy) = 1/8.")
    return num(rng, text, float(ans), [(float(v), n) for v, n in bad], why, None, lambda v: s(Fr(v).limit_denominator(5000)), gap=0.0, **BIO)


def reciprocal_crosses(rng, d):
    org, (t, r) = rng.choice([("flies", ("red eyes", "white eyes")), ("moths", ("striped wings", "plain wings")), ("fish", ("spotted fins", "plain fins")), ("beetles", ("green shells", "brown shells")), ("mice", ("fast growth", "slow growth"))])
    modes = {"It is recessive, on the X chromosome": {1: (t, t), 2: (t, r)}, "It is dominant, on a chromosome other than X or Y": {1: (r, r), 2: (r, r)}, "It is recessive, on a chromosome other than X or Y": {1: (t, t), 2: (t, t)}, "It is in the DNA of mitochondria, not on a chromosome": {1: (t, t), 2: (r, r)}}
    k = rng.choice(list(modes))
    m = modes[k]                                            # (daughters, sons); cross 1: r father, cross 2: r mother
    notes = {"It is recessive, on the X chromosome": f"Then a mother with {r} would have only sons with {r} and only daughters with {t}.", "It is dominant, on a chromosome other than X or Y": f"Then every one of the young would show {r} in both crosses.", "It is recessive, on a chromosome other than X or Y": f"Then every one of the young would show {t} in both crosses.", "It is in the DNA of mitochondria, not on a chromosome": f"Then all of the young would be like their mother in both crosses."}
    return words(rng, f"In a species of {org} in which females are XX and males are XY, true-breeding animals with {t} and with {r} were crossed in both directions. The table shows all of the young. What do the results show about the allele for {r}?", k, [(o, notes[o]) for o in modes if o != k],
                 {"It is recessive, on the X chromosome": f"The two crosses differ, and in Cross 2 sons differ from daughters. Sons get their only X from their mother, so all show {r}; daughters also get an X from a father with {t}.", "It is dominant, on a chromosome other than X or Y": f"The direction of the cross and the sex of the young make no difference, and the young, which have one allele of each kind, show {r}.", "It is recessive, on a chromosome other than X or Y": f"The direction of the cross and the sex of the young make no difference, and the young, which have one allele of each kind, show {t}.", "It is in the DNA of mitochondria, not on a chromosome": "The two crosses differ, but sons and daughters do not. In each cross all of the young are like their mother, who supplies the mitochondria."}[k],
                 table("Two crosses", ["", "Cross 1", "Cross 2"], [["Mother", t.split()[0], r.split()[0]], ["Father", r.split()[0], t.split()[0]], ["Daughters", m[1][0].split()[0], m[2][0].split()[0]], ["Sons", m[1][1].split()[0], m[2][1].split()[0]]]), **BIO)


# ------------------------------------------------------------------- Unit 6

def heavy_nitrogen(rng, d):
    from fractions import Fraction as Fr
    n = rng.choice([2, 3, 4])
    back = rng.random() < 0.5
    # molecules as pairs of strands (H or L)
    pop = ["HH"]
    for _ in range(n):
        pop = [s + "L" for m in pop for s in m]
    if back:
        pop = ["".join(sorted(s + "H")) for m in pop for s in m]
    pop = ["".join(sorted(m)) for m in pop]
    N = len(pop)
    share = {k: Fr(pop.count(k), N) for k in ("HH", "HL", "LL")}
    kind = "HL" if not back else rng.choice(["HL", "HH"])
    name = {"HH": "two heavy strands", "HL": "one heavy strand and one light one", "LL": "two light strands"}
    ans = share[kind]
    f = lambda v: str(Fr(v).limit_denominator(200))
    text = f"Bacteria whose DNA holds only heavy nitrogen are moved to food with light nitrogen, where they divide {WORDS[n]} times. " + ("They are then moved back to food with heavy nitrogen and divide once more. " if back else "")
    pool = [(Fr(1, 2 ** n), "Two of the original strands remain, one in each of two molecules."), (Fr(1, 2), "That is right after one division in light food, not later."), (Fr(1, 2 ** (n + 1)), None), (share["LL"], "That is the share with two light strands."), (1 - ans, f"That is the share without {name[kind]}."), (Fr(3, 4) if ans != Fr(3, 4) else Fr(3, 8), None), (Fr(1, 2 ** (n - 1)) if ans != Fr(1, 2 ** (n - 1)) else Fr(1, 2 ** (n + 2)), None), (Fr(1), None)]
    count = lambda v: f"One molecule at the start has become {N}. {f(v)} of them would be {f(v * N)}, and {pop.count(kind)} of the {N} have {name[kind]}." if (v * N) % 1 == 0 else None
    return num(rng, f"{text}What fraction of the DNA molecules now have {name[kind]}?", float(ans), [(float(v), t) for v, t in pool if 0 < v <= 1],
               (f"After {n} divisions there are {2 ** n} molecules for each one at the start. The two old heavy strands are in two different molecules: 2/{2 ** n} = {f(share['HL'])}." if not back else f"After {n} divisions in light food there are {2 ** n} molecules with {2 ** (n + 1)} strands, 2 of them heavy. In heavy food every strand gets a new heavy partner, which makes {2 ** (n + 1)} molecules. The 2 old heavy strands give molecules with two heavy strands (2/{2 ** (n + 1)} = {f(share['HH'])}); the others are half heavy ({f(share['HL'])})."), None, f, gap=0.0, check=count, **BIO)


def second_mutation(rng, d):
    """A lost or added base, and the second change that keeps most of the protein normal."""
    total = rng.choice([150, 180, 200, 240])
    c = rng.randint(20, 60)
    first = rng.choice([-1, 1])
    word = lambda k: ("the loss of " if k < 0 else "the insertion of ") + ("one base" if abs(k) == 1 else "two bases" if abs(k) == 2 else "three bases")
    near, far = c + rng.randint(3, 8), rng.randint(total - 40, total - 15)
    fixes = [(-first, near), (2 * first, near)]             # both bring the total to 0 or to 3 bases
    r = rng.choice(fixes)
    wrong = [((-first if r[0] != -first else 2 * first), far), (first, near + 1), (-2 * first, near)]
    spoiled = lambda k, at: (at - c if (first + k) % 3 == 0 else total - c)
    cap = lambda t: t[0].upper() + t[1:]
    lab = lambda k, at: f"{cap(word(k))} in codon {at}"
    notes = lambda k, at: (f"That does bring the reading frame back, but only after about {at - c} wrong amino acids." if (first + k) % 3 == 0 else f"With the first mutation, that shifts the frame by {abs(first + k)} base{'s' if abs(first + k) > 1 else ''}, which is not a multiple of three. Every codon after {c} is still misread.")
    return words(rng, f"A gene codes for a protein of {total} amino acids. A mutation, {word(first)} in codon {c}, leaves the protein useless. Which second mutation in the same gene would leave the most of the protein's amino acids normal?", lab(*r), [(lab(*w), notes(*w)) for w in wrong],
                 f"The two changes together must add or remove a multiple of three bases, so that later codons are read as before, and they should be close together. This one leaves only about {spoiled(*r)} amino acids wrong, between codons {c} and {r[1]}.", None, est=130, **BIO)


def skipped_exon(rng, d):
    ex = [rng.randint(90, 240) for _ in range(4)]
    tail = lambda v: v - v % 3
    ex = [tail(v) for v in ex]
    k = rng.choice([1, 2])                                  # exon 2 or 3 is skipped
    keep = rng.random() < 0.5
    if not keep:
        ex[k] += rng.choice([1, 2])
        ex[3] += 3 - ex[k] % 3
    ex[3] = max(ex[3], 60)
    tot = sum(ex)
    if tot % 3:
        raise Degenerate
    aa = tot // 3 - 1
    lost = ex[k] // 3
    base = f"The table gives the lengths of the coding parts of the four exons of a gene, from the start codon through the stop codon. A mutation at a splice site causes exon {k + 1} to be left out of the mRNA."
    before = sum(ex[:k]) // 3
    if keep:
        right = f"It is shorter by {lost} amino acids and otherwise normal"
        wrong = [(f"It is shorter by {ex[k]} amino acids and otherwise normal", "Three bases code for one amino acid."), (f"It is normal for {before} amino acids and wrong after that", f"{ex[k]} is a multiple of 3, so the reading frame after the gap is unchanged."), (f"It ends after {before} amino acids, where the exon is missing", f"The exons on either side are joined, and translation goes on into exon {k + 2}.")]
        why = f"Exon {k + 1} has {ex[k]} bases, which is {lost} whole codons. The frame is kept, and the protein lacks {lost} amino acids of {aa}."
    else:
        right = f"It is normal for {before} amino acids and wrong after that"
        wrong = [(f"It is shorter by {lost} amino acids and otherwise normal", f"{ex[k]} is not a multiple of 3, so the codons after the gap are read in a different frame."), (f"It is normal for {before + lost} amino acids and wrong after that", f"Exon {k + 1} itself is missing, so the change begins where exon {k} ends."), (f"It ends after {before} amino acids, where the exon is missing", f"The exons on either side are joined, and translation goes on into exon {k + 2}, though in the wrong frame.")]
        why = f"The exons before it have {sum(ex[:k])} bases, or {before} codons, which are read as usual. Exon {k + 1} has {ex[k]} bases, not a multiple of 3, so the bases after the gap are read in a shifted frame."
    return words(rng, f"{base} What is the protein like?", right, wrong, why, table("Coding bases in each exon", ["Exon", "Bases"], [[i + 1, v] for i, v in enumerate(ex)]), est=130, **BIO)


CODONS = {"UUU": "Phe", "UCU": "Ser", "UAU": "Tyr", "UGU": "Cys", "CUU": "Leu", "CCU": "Pro", "CAU": "His", "CGU": "Arg", "AUG": "Met", "ACU": "Thr", "AAU": "Asn", "AGU": "Ser", "GUU": "Val", "GCU": "Ala", "GAU": "Asp", "GGU": "Gly",
          "AAA": "Lys", "GAA": "Glu", "CAA": "Gln", "CCA": "Pro", "ACC": "Thr", "GAC": "Asp", "AAG": "Lys", "UUC": "Phe", "CUG": "Leu", "GUC": "Val", "GAG": "Glu", "CUC": "Leu", "CAG": "Gln", "GGA": "Gly", "UCC": "Ser", "AGG": "Arg"}
COMP = {"A": "U", "T": "A", "G": "C", "C": "G"}


def read_template(rng, d):
    """The template strand is written 5' to 3', so the mRNA is its complement read backward."""
    pool = sorted(CODONS)
    m = [rng.choice(pool) for _ in range(3)]
    mrna = "".join(m)
    back = {"A": "T", "U": "A", "G": "C", "C": "G"}
    templ = "".join(back[b] for b in reversed(mrna))
    comp_forward = "".join(COMP[b] for b in templ)          # complement without turning it round
    coding = templ.replace("T", "U")
    cut = lambda s: [s[i:i + 3] for i in (0, 3, 6)]
    reads = [m, cut(comp_forward), cut(mrna[::-1]), cut(coding), m[::-1]]
    if any(c not in CODONS for r in reads[:2] for c in r):
        raise Degenerate
    prot = lambda cs: "–".join(CODONS[c] for c in cs)
    right = prot(m)
    opts, seen = [], {right}
    for r, n in ((reads[1], "The mRNA runs the opposite way from the template: its 5' end pairs with the template's 3' end."), (reads[4], "The mRNA is read from its 5' end, not from its 3' end."), (reads[3], "The template is copied into its complement; it is not itself the message."), (reads[2], "The mRNA is read from its 5' end, not from its 3' end.")):
        if all(c in CODONS for c in r) and prot(r) not in seen:
            seen.add(prot(r))
            opts.append((prot(r), n))
    if len(opts) < 3:
        raise Degenerate
    need = sorted({c for r in reads for c in r if c in CODONS})
    dna = " ".join(cut(templ))
    return words(rng, f"The template strand of part of a gene, in the middle of the coding region, reads 5'-{dna}-3'. The three codons are in frame. Which amino acids does it code for, in the order in which they are joined?", right, opts,
                 f"The mRNA pairs with the template in the opposite direction, so it is 5'-{' '.join(m)}-3', starting from the right-hand end of the template. That reads {right}.",
                 table("Some codons (mRNA, 5' to 3')", ["Codon", "Amino acid"], [[c, CODONS[c]] for c in need]), est=130, **BIO)


# (description, state of repressor) for an operon whose repressor works only with the end product
OPERON = [("The repressor cannot bind to the operator", {"rep": "never"}), ("The repressor cannot bind to the amino acid", {"rep": "never"}), ("The operator's sequence is changed so that the repressor cannot bind", {"rep": "never"}), ("The repressor is active even without the amino acid", {"rep": "always"}),
          ("RNA polymerase cannot bind to the promoter", {"pol": False}), ("The first enzyme no longer works, though its mRNA is made", {"enz": False})]


def operon_state(m, supply):
    """Is the mRNA of the operon made when the cell has (``supply``) or lacks the end product?"""
    if m.get("pol") is False:
        return False
    rep = {"never": False, "always": True}.get(m.get("rep"), supply)
    return not rep


def repressible_operon(rng, d):
    want = rng.choice(["both", "neither"])
    goal = {"both": (True, True), "neither": (False, False)}[want]
    pool = OPERON
    st = lambda o: (operon_state(o[1], True), operon_state(o[1], False))
    good, bad = [o for o in pool if st(o) == goal], [o for o in pool if st(o) != goal]
    r = rng.choice(good)
    w = rng.sample(bad, 3)
    word = {True: "is made", False: "is not made"}
    def note(o):
        a, b = st(o)
        cause = {"The repressor cannot bind to the operator": "The repressor picks up the amino acid but has no hold on the DNA.", "The repressor cannot bind to the amino acid": "Without the amino acid the repressor never takes the form that binds to the operator.", "The operator's sequence is changed so that the repressor cannot bind": "A working repressor finds no operator to bind to.",
                 "The repressor is active even without the amino acid": "The repressor sits on the operator all the time.", "RNA polymerase cannot bind to the promoter": "Transcription has nowhere to start.", "The first enzyme no longer works, though its mRNA is made": "The enzyme does not take part in the control of its own gene."}[o[0]]
        return f"{cause} The mRNA {word[a]} when the amino acid is plentiful and {word[b]} when it is scarce" + (", as in normal cells." if (a, b) == (False, True) else ".")
    return words(rng, f"A bacterium has an operon for the enzymes that make an amino acid. The amino acid itself, when it is plentiful, binds to a repressor, which then binds to the operator and stops transcription. In which mutant is the operon's mRNA {'made whether the amino acid is plentiful or scarce' if want == 'both' else 'not made even when the amino acid is scarce'}?", r[0], [(o[0], note(o)) for o in w],
                 "In normal cells the mRNA is made only when the amino acid is scarce. " + ("Without a working repressor on the operator, nothing stops RNA polymerase." if want == "both" else "Here something stops transcription all the time: " + ("the repressor no longer needs the amino acid." if r[1].get("rep") else "RNA polymerase has nowhere to start.")), None, **BIO)


def colony_counts(rng, d):
    blue, white = rng.choice([(180, 45), (150, 50), (120, 80), (240, 60), (90, 60), (210, 90), (320, 80), (170, 30)])
    if rng.random() < 0.5:
        plain = rng.choice([20000, 30000, 50000])
        f = lambda v: f"{sf(v, 2)}%" if v < 1 else f"{v:.0f}%"
        x = 100 * white / (blue + white)
        return num(rng, f"A gene is spliced into the middle of the lacZ gene of a plasmid that also carries a gene for resistance to ampicillin. Cells with a working lacZ turn blue on the plates used. Bacteria are mixed with the plasmids, some of which closed up without taking in the gene. On plates with ampicillin there are {blue} blue colonies and {white} white ones; on plates without it, with the same number of cells, there are about {plain:,}. What percent of the cells that took up a plasmid took up one with the gene in it?", x,
                   [(100 * white / plain, "Most cells on the plates without ampicillin took up no plasmid at all."), (100 - x, "Blue colonies have a lacZ gene that still works, so nothing was put into it."), (100 * white / blue, "Divide by all of the cells that took up a plasmid, blue and white."), (100 * (blue + white) / plain, "That is the share of cells that took up any plasmid."), (100 * blue / plain, "Blue cells have a plasmid without the gene."), (x / 2, None), (x * 1.4 if x < 60 else None, None)],
                   f"Only cells with a plasmid grow on ampicillin: {blue} + {white} = {blue + white}. The gene breaks lacZ, so the {white} white colonies have it: {white} ÷ {blue + white} = {f(x)}.", None, f, gap=0.04, est=140, check=lambda v: f"{f(v)} of the {blue + white} colonies with a plasmid would be {v / 100 * (blue + white):.0f} white ones. There are {white}.", **BIO)
    first, second = rng.choice([("ampicillin", "tetracycline"), ("tetracycline", "ampicillin"), ("kanamycin", "ampicillin"), ("ampicillin", "kanamycin")])
    return words(rng, f"A plasmid carries genes for resistance to {first} and to {second}. A scientist splices a jellyfish gene into the middle of the gene for resistance to {first}, mixes the plasmids with bacteria that have no resistance, and tests the colonies that result. Some plasmids closed up without the jellyfish gene, and some cells took up no plasmid. Which colonies carry the jellyfish gene?",
                 f"Those that grow with {second} but not with {first}", [(f"Those that grow with {first} but not with {second}", f"The jellyfish gene breaks the gene for resistance to {first}, not the one for {second}."), (f"Those that grow with {first} and with {second}", "Both genes work, so nothing was spliced into either of them."), ("Those that grow with neither of the two drugs", "These cells took up no plasmid.")],
                 f"The spliced gene interrupts the gene for resistance to {first}, which no longer works. The plasmid still gives resistance to {second}. That tells these cells from cells with the unchanged plasmid and from cells with none.", None, **BIO)


def missing_band(rng, d):
    """Bands that add up to less than the plasmid: two fragments of one size share a band."""
    unit = rng.sample([0.7, 1.1, 1.6, 2.3, 2.9, 3.4, 4.2, 5.0], rng.choice([2, 3, 4, 5]))
    unit.sort(reverse=True)
    twin = rng.choice(unit)
    circ = rng.random() < 0.5
    total = sum(unit) + twin
    # the shortfall must be explained by one band only
    tenths = [round(10 * u) for u in unit]
    ways = [1] + [0] * round(10 * twin)
    for u in tenths:
        for v in range(u, len(ways)):
            ways[v] += ways[v - u]
    if ways[-1] != 1:
        raise Degenerate
    frags = len(unit) + 1
    cuts = frags if circ else frags - 1
    f = lambda v: f"{v:.0f} time{'s' if v != 1 else ''}"
    return num(rng, f"A {'circular plasmid' if circ else 'linear piece of DNA'} of {total:g} kilobases (kb) is cut completely by an enzyme. On a gel the pieces give {WORDS[len(unit)]} bands, at {', '.join(f'{u:g}' for u in unit[:-1])} and {unit[-1]:g} kb. How many times did the enzyme cut each molecule?", cuts,
               [(len(unit), f"The bands add up to {sum(unit):g} kb, not {total:g}. One of them must hold two pieces of the same size." if circ else "Cutting a linear molecule once gives two pieces."), (len(unit) - 1, None), (cuts + 1, "A circle cut once gives one piece, so it is cut as many times as there are pieces." if circ else "A linear molecule cut n times gives n + 1 pieces."), (cuts + 2, None), (cuts - 1 if cuts > 2 else None, None), (cuts + 3, None)],
               f"The bands add up to {sum(unit):g} kb. The missing {twin:g} kb is a second piece the same size as one of the others, so there are {frags} pieces. A {'circle cut into ' + str(frags) + ' pieces has been cut ' + str(cuts) + ' times' if circ else 'line cut into ' + str(frags) + ' pieces has been cut ' + str(cuts) + ' times'}.", None, f, gap=0.0, check=lambda v: f"{f(v)[0].upper() + f(v)[1:]} would give {v if circ else v + 1:.0f} piece{'s' if (v if circ else v + 1) != 1 else ''} from a {'circle' if circ else 'line'}. The bands, with one of them counted twice, show {frags}.", **BIO)


def enhancer_logic(rng, d):
    T = ["Liver", "Muscle", "Brain", "Skin"]
    prot = ["Activator 1", "Activator 2", "Repressor"]
    have = [[rng.random() < 0.55 for _ in prot] for _ in T]
    on = [a and b and not r for a, b, r in have]
    if sum(on) != 1:
        raise Degenerate
    mut = rng.random() < 0.5
    on2 = [a and b for a, b, r in have]                    # the repressor's site is lost
    yes = lambda b: "yes" if b else "no"

    def lacks(t, h):
        gone = "both activators" if not h[0] and not h[1] else "Activator 1" if not h[0] else "Activator 2" if not h[1] else ""
        return (f"{t} lacks {gone}" + (", and the Repressor is bound there." if h[2] else ", and the gene needs both activators.")) if gone else f"{t} has both activators, but it has the Repressor as well."
    stim = table("Proteins present in four tissues", ["Tissue", "Act. 1", "Act. 2", "Rep."], [[t, *map(yes, h)] for t, h in zip(T, have)])
    base = "A gene is transcribed only when Activator 1 and Activator 2 are both bound to its enhancer and the Repressor is not bound to its own site near the promoter. The proteins bind wherever they are present."
    if mut:
        if sum(on2) != 2:
            raise Degenerate
        i = next(k for k in range(4) if on2[k] and not on[k])
        return words(rng, f"{base} In a mutant, the site for the Repressor has been deleted. In which tissue is the gene transcribed in the mutant but not in a normal animal?", T[i],
                     [(T[k], f"{T[k]} has no Repressor, so the gene is on there in normal animals as well." if on[k] else f"{T[k]} lacks {'both activators' if not have[k][0] and not have[k][1] else 'Activator 1' if not have[k][0] else 'Activator 2'}, so the gene is off there with or without the Repressor.") for k in range(4) if k != i],
                     f"In {T[i].lower()}, both activators are present, and only the Repressor held the gene off.", stim, **BIO)
    i = on.index(True)
    return words(rng, f"{base} In which tissue is the gene transcribed?", T[i], [(T[k], lacks(T[k], have[k])) for k in range(4) if k != i],
                 f"Only {T[i].lower()} has both activators and lacks the Repressor.", stim, **BIO)


# ------------------------------------------------------------------- Unit 7

def recessives_removed(rng, d):
    q = rng.choice([0.1, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6])
    q1 = q / (1 + q)
    org = rng.choice(["snails", "field mice", "guppies", "moths", "lizards"])
    want = rng.choice(["allele", "newborn", "carrier"])
    base = f"In a large population of {org} that mates at random, a recessive allele has a frequency of {q:g} among the newborn. Every animal with two copies dies before it can breed. The genotype has no effect on the others."
    f = lambda v: f"{v:.2f}" if v >= 0.095 else f"{v:.3f}"
    if want == "allele":
        return num(rng, f"{base} What is the frequency of the allele among the newborn of the next generation?", q1,
                   [(q, "Some copies of the allele are lost with the animals that die."), (q - q * q, "The animals that die leave the total as well, so divide by the survivors."), (q1 / 2, "The survivors that carry the allele have it in one of two copies; count both kinds of survivor."), (q * q, "That is the share of newborn that die."), (2 * q * (1 - q) / (1 - q * q), "That is the share of survivors that carry one copy; half of their alleles are the recessive one."), (0.001, "Animals with one copy survive and pass the allele on."), (q1 ** 2, "That is the share of the next newborn with two copies.")],
                   f"Among the newborn, {2 * q * (1 - q):.3g} are carriers and {q * q:.3g} die. Of the survivors, {1 - q * q:.3g} of the newborn, half of the carriers' alleles are recessive: {q * (1 - q):.3g} ÷ {1 - q * q:.3g} = {f(q1)}.", None, f, gap=0.04, est=140, **BIO)
    if want == "newborn":
        a = q1 ** 2
        return num(rng, f"{base} What fraction of the newborn of the next generation will have two copies of it?", a,
                   [(q * q, "That is the fraction in this generation. The deaths have lowered the frequency."), (q1, "That is the new frequency of the allele. Two copies occur with the square of it."), ((q - q * q) ** 2, "The animals that die leave the total as well, so divide by the survivors before squaring."), (2 * q1 * (1 - q1), "That is the fraction with one copy."), (0.0001, "Animals with one copy survive and pass the allele on."), (q * q1, "Both parents come from the survivors."), (a / 2, None)],
                   f"Among the survivors the allele has a frequency of q/(1 + q) = {q:g}/{1 + q:g} = {q1:.3f}. The next newborn have two copies with a frequency of {q1:.3f}² = {f(a)}.", None, f, gap=0.04, est=150, check=lambda v: f"Then the allele would have a frequency of √{f(v)} = {math.sqrt(v):.3f} among the survivors. It has {q1:.3f}.", **BIO)
    a = 2 * q / (1 + q)
    return num(rng, f"{base} What fraction of the animals that survive to breed carry one copy of it?", a,
               [(2 * q * (1 - q), "That is the fraction of the newborn. The survivors are fewer, and all of the carriers are among them."), (q1, "That is the frequency of the allele among the survivors, not of the carriers."), (q, "That is the frequency of the allele among the newborn."), (1 - q, "That is the frequency of the other allele among the newborn."), (1 - a, "That is the fraction with no copy."), (q * q, "That is the fraction that dies."), (a * 0.7, None)],
               f"Of the newborn, 2pq = {2 * q * (1 - q):.3g} are carriers, and 1 − q² = {1 - q * q:.3g} survive. {2 * q * (1 - q):.3g} ÷ {1 - q * q:.3g} = {f(a)}.", None, f, gap=0.04, est=140, check=lambda v: f"{f(v)} of the {1 - q * q:.3g} that survive would be {v * (1 - q * q):.2g} of all the newborn. Carriers make up {2 * q * (1 - q):.3g}.", **BIO)


def expected_genotypes(rng, d):
    n = rng.choice([200, 400, 500, 1000])
    p = rng.choice([0.3, 0.4, 0.5, 0.6, 0.7, 0.8])
    h_exp = 2 * p * (1 - p)
    k = rng.choice([0.5, 0.6, 0.75, 1.25, 1.4])
    het = round(n * h_exp * k)
    aa = p * n - het / 2
    bb = n - het - aa
    if aa != int(aa) or min(aa, bb) < 5 or het % 2:
        raise Degenerate
    aa, bb = int(aa), int(bb)
    E = n * h_exp
    f = lambda v: f"{v:.0f}"
    few = het < E
    if rng.random() < 0.5:
        return num(rng, f"The table shows the genotypes in a sample of {n:,} wild plants. How many heterozygous plants would be expected if the population were in Hardy-Weinberg equilibrium with the same allele frequencies?", E,
                   [(het, "That is the number observed."), (n / 2, "Half of the plants are expected to be heterozygous only when both alleles have a frequency of 0.5."), (2 * n * math.sqrt(aa / n) * (1 - math.sqrt(aa / n)), "Count alleles to find p. The square root of the share of RR gives p only if the population is already in equilibrium."), (n * p * (1 - p), "The heterozygotes are 2pq, not pq."), (2 * n * math.sqrt(bb / n) * (1 - math.sqrt(bb / n)), "Count alleles to find q. The square root of the share of rr gives q only if the population is already in equilibrium."), (n * (p * p + (1 - p) ** 2), "Those are the plants with two alleles alike."), (E * 1.3 if E * 1.3 < n else None, None)],
                   f"p = (2 × {aa} + {het}) ÷ {2 * n:,} = {p:g} and q = {1 - p:.1f}. The expected number is 2pq × {n:,} = 2({p:g})({1 - p:.1f})({n:,}) = {f(E)}. The sample has {'fewer' if few else 'more'}.",
                   table("Genotypes", ["Genotype", "Plants"], [["RR", aa], ["Rr", het], ["rr", bb]]), f, gap=0.04, check=lambda v: f"Then 2pq would be {v / n:.3g}. Counting alleles gives p = {p:g}, and 2({p:g})({1 - p:.1f}) = {h_exp:.3g}.", **BIO)
    a = "plants tend to fertilize themselves or mate with relatives" if few else "plants with two different alleles survive better than the others"
    b = "plants with two different alleles survive better than the others" if few else "plants tend to fertilize themselves or mate with relatives"
    return grid(rng, f"The table shows the genotypes in a sample of {n:,} wild plants. How does the number of heterozygous plants compare with the number expected at Hardy-Weinberg equilibrium for these allele frequencies, and what could explain it?",
                (f"There are {'fewer' if few else 'more'} than expected", f"There are {'more' if few else 'fewer'} than expected"), (a, b), "Find p and q by counting alleles, and compare 2pq with what was observed.",
                ("Better survival of heterozygotes would raise their number." if few else "Mating with relatives lowers the number of heterozygotes."),
                f"p = (2 × {aa} + {het}) ÷ {2 * n:,} = {p:g}, so {f(E)} heterozygotes are expected and {het} were found. {'Mating with relatives turns heterozygotes into both kinds of homozygote without changing the allele frequencies.' if few else 'A higher survival of heterozygotes raises their share above 2pq.'}",
                table("Genotypes", ["Genotype", "Plants"], [["RR", aa], ["Rr", het], ["rr", bb]]), join="; ", **BIO)


def clock(rng, d):
    r = rng.choice([2, 3, 4, 5])                            # substitutions per 10 million years between a pair
    t0 = rng.choice([30, 40, 50, 60, 80])
    a = r * t0 // 10
    x = rng.choice([v for v in (6, 8, 9, 10, 12, 14, 15, 18, 20, 24, 28, 30) if v != a and v % r == 0])
    t = x * 10 // r
    f = lambda v: f"{v:.0f} million years ago"
    y = rng.choice([v for v in range(x + 2, x + 9)])
    if a in (x, y) or y == x:
        raise Degenerate
    return num(rng, f"The table gives the number of amino acids that differ in one protein between pairs of animals. Fossils show that the last common ancestor of W and Z lived {t0} million years ago. If the protein has changed at a steady rate, when did the last common ancestor of X and Y live?", t,
               [(t0, "X and Y differ by a different amount than W and Z do."), (t0 * a / x, "More differences mean more time, not less."), (x * 10, f"That takes 10 million years for each difference. The fossil date gives {t0} ÷ {a} = {t0 / a:.3g} million."), (t / 2, "The date for W and Z already allows for change along both branches."), (2 * t, "The date for W and Z already allows for change along both branches."), (t0 * y / a, "That uses the wrong row of the table."), (t0 + x - a if t0 + x - a != t else None, "Compare by a ratio, not by a difference.")],
               f"W and Z: {a} differences in {t0} million years, or {t0 / a:.3g} million years for each. X and Y: {x} × {t0 / a:.3g} = {t} million years.",
               table("Differences in one protein", ["Pair", "Differences"], [["W and Z", a], ["X and Y", x], ["W and X", y]]), f, **BIO)


def lifetime_fitness(rng, d):
    names = ["Dark", "Spotted", "Pale", "Striped"]
    rows = []
    for _ in names:
        rows.append([rng.choice([20, 30, 40, 50, 60, 70, 80]), rng.choice([2, 3, 4, 5, 6, 8, 10, 12])])
    w = [a / 100 * b for a, b in rows]
    o = sorted(range(4), key=lambda i: -w[i])
    if w[o[0]] < 1.15 * w[o[1]]:
        raise Degenerate
    i = o[0]
    s, k = max(range(4), key=lambda j: rows[j][0]), max(range(4), key=lambda j: rows[j][1])
    if i in (s, k):
        raise Degenerate
    return words(rng, "Beetles of one species come in four inherited color patterns. The table shows what percent of each survive to breed, and how many young a surviving beetle leaves on average. If conditions stay the same, which pattern should become more common the fastest?", names[i],
                 [(names[j], f"Its fitness is {rows[j][0] / 100:g} × {rows[j][1]} = {w[j]:.3g}, less than {w[i]:.3g}." + (" The best survival is not enough by itself." if j == s else " The most young for each survivor is not enough by itself." if j == k else "")) for j in range(4) if j != i],
                 f"Fitness is the number of young left on average by each beetle that starts life: survival times young for each survivor. " + ", ".join(f"{n}: {v:.3g}" for n, v in zip(names, w)) + ".",
                 table("Survival and young", ["Pattern", "Survive (%)", "Young each"], [[n, *r] for n, r in zip(names, rows)]), **BIO)


def drift_or_selection(rng, d):
    sel = rng.random() < 0.5
    p0 = rng.choice([0.40, 0.50, 0.60])
    big = rng.choice([2000, 5000]) if sel else rng.choice([12, 16, 20])
    if sel:
        s = rng.choice([1, -1])
        end = [round(p0 + s * rng.uniform(0.20, 0.30), 2) for _ in range(4)]
    else:
        end = [round(p0 + v, 2) for v in rng.sample([-0.35, -0.22, 0.18, 0.27, -0.12, 0.33], 4)]
        if len({x > p0 for x in end}) < 2 or sum(x > p0 for x in end) not in (1, 2, 3):
            raise Degenerate
    if min(end) < 0.03 or max(end) > 0.97:
        raise Degenerate
    return grid(rng, f"Four separate cages of flies were each started with an allele at a frequency of {p0:.2f} and kept in the same conditions with {big:,} flies in every generation. The table shows the frequency after 20 generations. What do the data suggest?",
                ("Natural selection caused most of the change", "Genetic drift caused most of the change") if sel else ("Genetic drift caused most of the change", "Natural selection caused most of the change"),
                ("the frequency moved the same way in every cage", "the cages ended up at different frequencies") if sel else ("the cages moved in different directions", "the conditions were the same in every cage"),
                "Chance changes go up in some cages and down in others, and they are small in large populations." if sel else "Selection in the same conditions would push every cage the same way.",
                "Small differences among the cages are expected. What matters is that all of them moved in one direction." if sel else "The same conditions would lead to the same result if selection were at work.",
                f"All four cages {'rose' if sel and end[0] > p0 else 'fell'} by about the same amount, and with {big:,} flies chance has little effect. A steady push in one direction is selection." if sel else f"With only {big} flies in a generation, chance has a large effect, and the frequency rose in some cages and fell in others.",
                table("Frequency of the allele", ["Cage", "Start", "Generation 20"], [[i + 1, f"{p0:.2f}", f"{e:.2f}"] for i, e in enumerate(end)]), **BIO)


def newcomers(rng, d):
    N, m = rng.choice([(400, 100), (300, 100), (180, 20), (450, 50), (160, 40), (240, 60), (80, 20), (700, 300)])
    p, pm = rng.choice([(0.2, 0.8), (0.1, 0.5), (0.3, 0.9), (0.6, 0.1), (0.8, 0.2), (0.5, 0.9), (0.4, 1.0), (0.9, 0.4)])
    p2 = (N * p + m * pm) / (N + m)
    want = rng.choice(["allele", "young"])
    f = lambda v: f"{v:.2f}"
    base = f"On an island, {N} lizards have an allele for blue throats at a frequency of {p:g}. A storm brings {m} lizards from the mainland, where its frequency is {pm:g}. The two groups mix and mate at random."
    if want == "allele":
        return num(rng, f"{base} What is the frequency of the allele on the island now, before any selection?", p2,
                   [((p + pm) / 2, "The two groups are not the same size, so weight each frequency by the number of lizards."), (p, "The newcomers bring their alleles with them."), ((N * pm + m * p) / (N + m), "The sizes of the two groups are switched."), (abs(m * pm - N * p) / (N + m), "Add the copies from the two groups."), (p2 * p2, "That is the share with two copies."), ((N * p + m * pm) / N if (N * p + m * pm) / N <= 1 else None, "Divide by all of the lizards now on the island."), (p2 / 2, "Copies and lizards both double when alleles are counted; the 2 cancels.")],
                   f"({N} × {p:g} + {m} × {pm:g}) ÷ {N + m} = {f(p2)}.", None, f, gap=0.04, **BIO)
    a = 2 * p2 * (1 - p2)
    return num(rng, f"{base} What fraction of their young should have one copy of the allele and one of the other allele?", a,
               [(p2, "That is the new frequency of the allele."), (2 * ((p + pm) / 2) * (1 - (p + pm) / 2), "The two groups are not the same size, so weight each frequency by the number of lizards."), (p2 * (1 - p2), "There are two ways to get one copy of each, so multiply by 2."), (2 * p * (1 - p), "That was the fraction before the storm."), (p2 * p2, "That is the fraction with two copies."), ((1 - p2) ** 2, "That is the fraction with no copy."), ((N * 2 * p * (1 - p) + m * 2 * pm * (1 - pm)) / (N + m), "That is the average of the two groups before they mate with each other.")],
               f"The mixed population has p = ({N} × {p:g} + {m} × {pm:g}) ÷ {N + m} = {p2:.3g}. With random mating, 2pq = 2({p2:.3g})({1 - p2:.3g}) = {f(a)}.", None, f, gap=0.04, **BIO)


# ------------------------------------------------------------------- Unit 8

def bottles(rng, d):
    lab = ["Surface", "5 m", "10 m", "15 m"]
    r = [rng.choice([1.0, 1.2, 1.5, 0.8]) for _ in lab]
    g = [rng.choice([7.0, 8.0, 9.0]), rng.choice([4.0, 5.0, 6.0]), rng.choice([2.0, 2.5, 3.0]), rng.choice([0.4, 0.5, 0.6])]
    st = rng.choice([8.0, 9.0, 8.5])
    light, dark = [round(st + a - b, 1) for a, b in zip(g, r)], [round(st - b, 1) for b in r]
    stim = table(f"Oxygen after one day (mg/L); all bottles started at {st:g}", ["Depth", "Clear", "Dark"], [[a, f"{b:.1f}", f"{c:.1f}"] for a, b, c in zip(lab, light, dark)])
    base = "Bottles of lake water with its algae were hung at four depths for a day, one clear and one wrapped in black at each depth."
    if rng.random() < 0.6:
        i = rng.randrange(3)
        f = lambda v: f"{v:.1f} mg/L"
        return num(rng, f"{base} How much oxygen did photosynthesis release in the {'bottle at the surface' if i == 0 else 'clear bottle at ' + lab[i]}?", g[i],
                   [(light[i] - st, "That is what was left after respiration. The algae used some of the oxygen they made."), (st - dark[i], "That is the oxygen used in respiration."), (light[i], "That is all of the oxygen in the bottle, most of it there from the start."), (abs(light[i] - st - r[i]), "Respiration hides some of the oxygen that was made, so add it back; do not subtract it."), (g[i + 1], "That is another depth."), (g[i] * 1.5, None), (dark[i], "That is the oxygen left in the dark bottle.")],
                   f"In the dark bottle respiration alone took {st:g} − {dark[i]} = {r[i]:g} mg/L. The clear bottle had the same respiration and still ended at {light[i]}. Photosynthesis made {light[i]} − {dark[i]} = {f(g[i])}.", stim, f, check=lambda v: f"Then the clear bottle would have ended at {st:g} + {n3(v)} − {r[i]:g} = {st + v - r[i]:.1f} mg/L. It ended at {light[i]}.", **BIO)
    # the depth at which algae use more than they make
    return grid(rng, f"{base} What do the results at 15 m show?", ("The algae there made some oxygen", "The algae there made no oxygen"), ("they used more than they made", "they used less than they made"),
                "Compare the clear bottle with the dark one: the clear one has more, and only photosynthesis can account for that.", f"The clear bottle ended below the {st:g} mg/L that it started with.",
                f"The clear bottle has {light[3]} mg/L and the dark one {dark[3]}, so photosynthesis released {g[3]:g} mg/L. Respiration used {r[3]:g} mg/L, and the clear bottle fell below its starting value.", stim, join=", and ", **BIO)


RECAPTURE = [("The marks made the fish easier for predators to find, and many marked fish were eaten", 1, "Fewer marked fish are left to be caught again, so R is too small."), ("Many of the marks fell off before the second catch", 1, "Fish that lost their marks are counted as unmarked, so R is too small."), ("Fish that had been caught once learned to stay away from the net", 1, "Marked fish are caught less often than others, so R is too small."),
             ("The marked fish were hungry and were drawn to the baited net more than the others", -1, "Marked fish are caught more often than others, so R is too large."), ("The second catch was made in the same small cove just after the marked fish were let go there", -1, "The marked fish had not mixed with the rest, so R is too large."),
             ("The second catch was twice as large as the first", 0, "C and R both grow with the size of the catch, so M × C/R does not change on average."), ("Fish died during the study, marked and unmarked ones at the same rate", 0, "The share of marked fish in the lake stays the same, so R/C does too, and the estimate is still right for the start of the study.")]


def marked_fish(rng, d):
    if rng.random() < 0.6:
        want = rng.choice([1, -1])
        return mistake(rng, "To estimate the number of fish in a lake, biologists catch and mark M fish and let them go. Later they catch C fish, of which R have marks, and estimate the population as M × C/R. "
                            f"Which of these would make the estimate too {'high' if want > 0 else 'low'}?", RECAPTURE, want, "R is in the denominator of M × C/R.", **BIO)
    M, C, R = rng.choice([80, 100, 120, 150]), rng.choice([60, 80, 90, 120]), rng.choice([8, 10, 12, 15])
    lost = rng.choice([20, 25, 40, 50])
    left = M * (100 - lost) / 100
    N = left * C / R
    if N != int(N) or R >= left:
        raise Degenerate
    f = lambda v: f"{v:,.0f}"
    return num(rng, f"Biologists mark {M} turtles in a large pond. A month later they catch {C} turtles, and {R} of them have marks. Tests in a tank show that about {lost}% of the marks fall off within a month. What is the best estimate of the number of turtles in the pond?", N,
               [(M * C / R, f"Only about {left:.0f} of the turtles still had marks at the second catch."), (M * C / R * (100 + lost) / 100, f"That raises the simple estimate by {lost}%. Lost marks make it too high already, so it has to come down."), (M * lost / 100 * C / R, f"{lost}% is the share that fell off; use the marks that are left."), (M * C / R / ((100 - lost) / 100), f"That divides the simple estimate by {(100 - lost) / 100:g}, the share of the marks that is left. Fewer marks mean fewer turtles: multiply by it."), (M + C - R, "That is the number of different turtles handled."), (left + C, "Compare the share of marked turtles in the catch with the share in the pond."), (N / 2, None)],
               f"About {left:.0f} marks were left. The share with marks in the catch, {R}/{C}, stands for the share in the pond: N = {left:.0f} × {C}/{R} = {f(N)}.", None, f, check=lambda v: f"{left:.0f} marks among {f(v)} turtles is {100 * left / v:.0f}%. In the catch, {R} of {C}, or {100 * R / C:.0f}%, had marks.", **BIO)


def animal_budget(rng, d):
    pred, prey = rng.choice([("a caterpillar", "leaves"), ("a vole", "grass"), ("a grasshopper", "grass"), ("a snail", "algae"), ("a deer mouse", "seeds"), ("a trout", "insects")])
    I = rng.choice([200, 400, 500, 800, 1000])
    fe = rng.choice([20, 30, 40, 50, 60])
    re = rng.choice([20, 24, 30, 35, 40, 50])
    gr = 100 - fe - re
    if gr < 5 or gr > 40:
        raise Degenerate
    G = I * gr / 100
    F_, Re = I * fe // 100, I * re // 100
    if rng.random() < 0.5:
        k = rng.choice([2, 3, 4, 5])
        need = I * k
        target = G * k
        f = lambda v: f"{v:,.0f} J"
        return num(rng, f"Of every {I} J in the {prey} that {pred} eats, {F_} J leave in its wastes and {Re} J are used in respiration. How much energy in {prey} must it eat to store {target:,.0f} J in new body tissue?", need,
                   [(target * I / (I - F_), "Energy used in respiration is not stored either."), (target * I / (I - Re), "Energy in wastes is not stored either."), (target + F_ + Re, "The losses grow with the amount eaten; use a ratio."), (target * 10, "The 10% rule is an average between trophic levels. The numbers here are given."), (target * I / Re, f"{Re} J is respired, not stored."), (target * 2, None), (need * 0.6, None), (need * 1.5, None)],
                   f"From {I} J, {I} − {F_} − {Re} = {G:.0f} J is stored, or {gr}%. To store {target:,.0f} J takes {target:,.0f} ÷ {gr / 100:g} = {need:,} J.", None, f, check=lambda v: f"Of {f(v)} eaten, {gr}% would be stored: {v * gr / 100:,.0f} J, not {target:,.0f} J.", **BIO)
    f = lambda v: f"{v:.0f}%"
    ab = I - F_
    x = 100 * G / ab
    return num(rng, f"Of every {I} J in the {prey} that {pred} eats, {F_} J leave in its wastes and {Re} J are used in respiration. What percent of the energy that it absorbs goes into new body tissue?", x,
               [(gr, "That is the percent of the energy eaten. What leaves in the wastes was never absorbed."), (100 * Re / ab, "That is the percent of the absorbed energy that is respired."), (100 * ab / I, "That is the percent of the energy eaten that is absorbed."), (re, "That is the percent of the energy eaten that is respired."), (fe, "That is the percent of the energy eaten that leaves in wastes."), (10, "The 10% rule is an average between trophic levels. The numbers here are given."), (x * 1.4 if x < 65 else None, None)],
               f"Absorbed: {I} − {F_} = {ab} J. Stored: {ab} − {Re} = {G:.0f} J. {G:.0f} ÷ {ab} = {f(x)}.", None, f, gap=0.04, check=lambda v: f"{f(v)} of the {ab} J absorbed is {v / 100 * ab:.0f} J. The new tissue holds {G:.0f} J.", **BIO)


def twin_growth(rng, d):
    K = rng.choice([400, 500, 600, 800, 1000, 1200, 2000])
    fr = rng.choice([0.1, 0.2, 0.25, 0.3, 0.4])
    a, b = K * fr, K * (1 - fr)
    r = rng.choice([0.2, 0.3, 0.4, 0.5, 0.6])
    g = r * a * (K - a) / K
    if a != int(a) or abs(g - round(g)) > 1e-9:
        raise Degenerate
    f = lambda v: f"{v:,.0f}"
    base = f"A population of deer grows according to dN/dt = rN(K − N)/K. It grew by {g:,.0f} per year when it stood at {a:,.0f}, and again by {g:,.0f} per year when it stood at {b:,.0f}."
    if rng.random() < 0.5:
        return num(rng, f"{base} What is the carrying capacity?", K,
                   [(b, "The population was still growing there, so it was below the carrying capacity."), ((a + b) / 2, "That is where growth is fastest, at half of the carrying capacity."), (b + g, "The carrying capacity is where growth reaches zero, not next year's number."), (b - a, "Growth is equal at two sizes that lie equally far from K/2."), (2 * b, "Growth is equal at two sizes that lie equally far from K/2, so K is the sum of the two."), (K * 1.25, None)],
                   f"Setting r({a:,.0f})(K − {a:,.0f}) = r({b:,.0f})(K − {b:,.0f}) gives K = {a:,.0f} + {b:,.0f} = {K:,}. The curve of growth against N is symmetric about K/2.", None, f, check=lambda v: f"With K = {f(v)}, N(K − N) would be {n3(a * (v - a))} at {a:,.0f} and {n3(b * (v - b))} at {b:,.0f}. Equal growth needs them to be equal.", **BIO)
    top = r * K / 4
    if abs(top * 10 - round(top * 10)) > 1e-9:
        raise Degenerate
    h = lambda v: f"{dec(v, 1)} per year"
    return num(rng, f"{base} What is the fastest that this population can grow?", top,
               [(g, "Between those two sizes the population grows faster."), (r * K / 2, "At N = K/2 the factor (K − N)/K is 1/2 as well."), (r * (a + b) / 2 * 0.75, None), (2 * g, None), (r * K, "That leaves out the factors N/K and (K − N)/K."), (g * 1.1 if abs(g * 1.1 - top) > 0.1 * top else None, None), (top * 0.75 if abs(top * .75 - g) > 0.06 * g else None, None)],
               f"Equal growth at {a:,.0f} and {b:,.0f} means K = {K:,}, and {g:,.0f} = r({a:,.0f})({K - a:,.0f})/{K:,} gives r = {r:g}. Growth is fastest at N = {K // 2:,}: {r:g} × {K // 2:,} × 1/2 = {h(top)}.", None, h, est=150, check=lambda v: f"Half of the carrying capacity is N = {K // 2:,}, and there the formula gives {r:g} × {K // 2:,} × 1/2, not {n3(v)}.", **BIO)


CHAINS = [["kelp", "sea urchins", "sea otters", "killer whales"], ["algae", "small crustaceans", "minnows", "bass"], ["grass", "grasshoppers", "songbirds", "hawks"], ["shrubs", "voles", "weasels", "owls"], ["pond algae", "tadpoles", "dragonfly larvae", "sunfish"]]


def cascade(rng, d):
    ch = rng.choice(CHAINS)
    n = rng.choice([3, 4])
    ch = ch[:n]
    gone = n - 1
    add = n == 3 and rng.random() < 0.5
    eff = [0] * n
    # removing the top: the level below rises, the next falls, and so on
    sgn = -1 if not add else 1
    eff[gone] = sgn
    for i in range(gone - 1, -1, -1):
        eff[i] = -eff[i + 1]
    w = lambda i, s: f"{'more' if s > 0 else 'less' if ch[i] in ('kelp', 'algae', 'grass', 'pond algae') else 'fewer'} {ch[i]}"
    i, j = (0, 1)
    A = lambda s: s[0].upper() + s[1:]
    text = f"In a community, each of these mainly eats the one before it: {', '.join(ch)}. Each population is held down mostly by the one that eats it."
    q = f"{A(ch[gone])} disappear because of a disease." if not add else f"{A(ch[gone])}, which had been rare, are protected and become common."
    return grid(rng, f"{text} {q} What should be found some years later?", (A(w(j, eff[j])), A(w(j, -eff[j]))), (w(i, eff[i]), w(i, -eff[i])),
                f"Start with the {ch[gone]} and work down one step at a time.", f"The {ch[0]} go the opposite way from the {ch[1]} that eat them." if ch[0] not in ("kelp", "grass", "algae", "pond algae") else f"The {ch[0]} goes the opposite way from the {ch[1]} that eat it.",
                " ".join(f"{A(w(k, eff[k]))}." for k in range(gone - 1, -1, -1)) + " Each change passes down the chain with its direction reversed.", join=" and ", **BIO)


def who_limits_whom(rng, d):
    a, b = rng.choice([("Barnacle A", "Barnacle B"), ("Grass A", "Grass B"), ("Ant A", "Ant B"), ("Mussel A", "Mussel B")])
    zones = ["Low", "Middle", "High"]
    alone_a, alone_b = [62, 58, 55], [60, 57, 3]
    j = lambda v: max(0, v + rng.randint(-4, 4))
    # A can live everywhere but is crowded out of the lower zones; B cannot stand the high zone
    both_a, both_b = [j(4), j(7), j(54)], [j(58), j(52), j(2)]
    alone_a, alone_b = [j(v) for v in alone_a], [j(v) for v in alone_b]
    flip = rng.random() < 0.5
    if flip:
        a, b = b, a
    first, second = sorted([(a, alone_a, both_a), (b, alone_b, both_b)])
    stim = table("Percent of the ground covered", ["", *zones], [[f"{first[0][-1]} alone", *first[1]], [f"{second[0][-1]} alone", *second[1]], [f"{first[0][-1]} with {second[0][-1]}", *first[2]], [f"{second[0][-1]} with {first[0][-1]}", *second[2]]])
    kind = {"Barnacle": "barnacle", "Grass": "grass", "Ant": "ant", "Mussel": "mussel"}[a[:-2]]
    if rng.random() < 0.5:
        return grid(rng, f"Two species of {kind} live in zones along a slope. Plots were cleared and started with one species alone or with both together. What keeps {a} out of the low zone, and what is the evidence?",
                    (f"Competition with {b} keeps it out", "The conditions in the low zone keep it out"), ("it does well there when it is alone", "it does badly there when both are present"),
                    f"Alone, {a} covers {alone_a[0]}% of the low zone, so it can stand the conditions.", "That shows that it is missing, not why. The plots where it grew alone show what it can stand.",
                    f"{a} covers {alone_a[0]}% of the low zone alone and {both_a[0]}% with {b}. The conditions suit it, and only the presence of {b} makes the difference.", stim, **BIO)
    return grid(rng, f"Two species of {kind} live in zones along a slope. Plots were cleared and started with one species alone or with both together. What keeps {b} out of the high zone, and what is the evidence?",
                ("The conditions in the high zone keep it out", f"Competition with {a} keeps it out"), ("it does badly there even when it is alone", f"it does badly there when {a} is present"),
                f"Taking {a} away does not help {b} in the high zone.", f"That would fit both explanations. The plots without {a} tell them apart.",
                f"{b} covers {alone_b[2]}% of the high zone alone and {both_b[2]}% with {a}. It fails there either way, so the conditions, not {a}, keep it out.", stim, **BIO)


hard("apbio",
     ("bio_chemistry", chains_and_water, 2), ("bio_chemistry", labeled_fractions, 1), ("bio_chemistry", second_change, 1),
     ("bio_cells", follow_the_label, 2), ("bio_cells", split_into_small, 1), ("bio_cells", hardest_hit, 1),
     ("bio_membranes", pressure_at_rest, 1), ("bio_membranes", three_cells, 1), ("bio_membranes", swell_or_shrink, 1), ("bio_membranes", sucrose_carrier, 1), ("bio_membranes", across_the_lung, 1),
     ("bio_enzymes", growth_on_supplements, 2), ("bio_enzymes", right_control, 1), ("bio_enzymes", saturated, 1),
     ("bio_energetics", name_the_drug, 1), ("bio_energetics", two_drugs, 1), ("bio_energetics", sealed_plant, 1), ("bio_energetics", bypass, 1), ("bio_energetics", two_ways_with_sugar, 1),
     ("bio_signaling", pathway_mutants, 2), ("bio_signaling", amplification, 1), ("bio_signaling", stuck_g_protein, 1), ("bio_signaling", two_hormones, 1),
     ("bio_cell_cycle", dna_through_division, 2), ("bio_cell_cycle", cyclin_mutants, 1), ("bio_cell_cycle", two_genes_tumor, 1),
     ("bio_heredity", linked_offspring, 1), ("bio_heredity", testcross_counts, 1), ("bio_heredity", gene_order, 1), ("bio_heredity", carrier_odds, 2), ("bio_heredity", reciprocal_crosses, 1),
     ("bio_expression", heavy_nitrogen, 1), ("bio_expression", second_mutation, 1), ("bio_expression", skipped_exon, 1), ("bio_expression", read_template, 1),
     ("bio_regulation", repressible_operon, 1), ("bio_regulation", colony_counts, 1), ("bio_regulation", missing_band, 1), ("bio_regulation", enhancer_logic, 1),
     ("bio_evolution", recessives_removed, 2), ("bio_evolution", expected_genotypes, 1), ("bio_evolution", clock, 1), ("bio_evolution", lifetime_fitness, 1), ("bio_evolution", drift_or_selection, 1), ("bio_evolution", newcomers, 1),
     ("bio_ecology", bottles, 1), ("bio_ecology", marked_fish, 1), ("bio_ecology", animal_budget, 1), ("bio_ecology", twin_growth, 1), ("bio_ecology", cascade, 1), ("bio_ecology", who_limits_whom, 1))


# =================================================================== AP PHYSICS 1

PHY = {"tags": ["physics"]}
G10 = " Use g = 10 m/s²."
ANGLES = [(37, 3, 4, 5), (53, 4, 3, 5)]                      # degrees, sin = a/c, cos = b/c


def trig(t):
    deg, a, b, c = t
    return deg, a / c, b / c, f"(sin {deg}° = {a / c:g}, cos {deg}° = {b / c:g})"


def u(unit, n=None):
    """A formatter: whole numbers plain, others to two or three figures."""
    def f(v):
        if n:
            s_ = sf(v, n)
        elif abs(v - round(v)) < 1e-9:
            s_ = f"{v:,.0f}"
        elif abs(v) < 100:
            s_ = sf(v, 3).rstrip("0").rstrip(".")
        else:
            s_ = f"{v:,.1f}" if abs(2 * v - round(2 * v)) < 1e-6 else f"{v:,.0f}"
        return neg(f"{s_} {unit}") if unit else neg(s_)
    return f


# ------------------------------------------------------------------- kinematics

def catching_up(rng, d):
    v, t0, T = rng.choice([10, 12, 15, 18, 20, 24]), rng.choice([1, 2, 3, 4, 5]), rng.choice([6, 8, 10, 12, 15])
    a = 2 * v * (T + t0) / T ** 2
    if abs(a * 10 - round(a * 10)) > 1e-9 or not 2 <= a <= 9:
        raise Degenerate
    who = rng.choice(["motorcycle", "police car", "rescue drone"])
    if rng.random() < 0.5:
        return num(rng, f"A truck passes a parked {who} at a steady {v} m/s. The {who} starts from rest {t0} s later, speeds up at a constant rate in the same direction, and draws level with the truck {T} s after it starts. What is its acceleration?", a,
                   [(2 * v / T, f"The truck was already {v * t0} m ahead when the {who} started."), (v / T, "Drawing level means the same position, not the same speed."), (v * (T + t0) / T ** 2, "Starting from rest, d = ½at²."), (2 * v * (T + t0) / (T + t0) ** 2, f"The {who} moves for {T} s, not {T + t0} s."), (2 * v * (T - t0) / T ** 2, "The truck moves for the longer time."), (a / 1.4, None), (a * 1.5, None)],
                   f"The truck travels {v}({T} + {t0}) = {v * (T + t0)} m. The {who} covers the same distance from rest in {T} s: {v * (T + t0)} = ½a({T})², so a = {a:g} m/s².", None, u("m/s²"), check=lambda v_: f"At {n3(v_)} m/s² the {who} would be ½({n3(v_)})({T})² = {n3(v_ * T * T / 2)} m along after {T} s. The truck is at {v * (T + t0)} m.", **PHY)
    w = a * T
    return num(rng, f"A truck passes a parked {who} at a steady {v} m/s. The {who} starts from rest {t0} s later, speeds up at a constant rate in the same direction, and draws level with the truck {T} s after it starts. How fast is it moving at that moment?", w,
               [(v, "They are at the same place, not at the same speed."), (2 * v, "That would hold if both had started from the same place at the same time."), (v * (T + t0) / T, f"That is the average speed of the {who}. It started from rest, so its final speed is twice that."), (v * T / (T + t0) * 2, f"The truck moves for {T + t0} s and the {who} for {T} s."), (v * (T + t0) / T + v, None), (w * 1.4, None)],
               f"Both have gone {v}({T} + {t0}) = {v * (T + t0)} m. The {who} took {T} s, an average of {v * (T + t0) / T:g} m/s. Speeding up steadily from rest, it ends at twice its average speed: {w:g} m/s.", None, u("m/s"), check=lambda v_: f"Speeding up from rest to {n3(v_)} m/s, the {who} would average {n3(v_ / 2)} m/s and cover {n3(v_ / 2 * T)} m in {T} s. The truck is at {v * (T + t0)} m.", **PHY)


def stop_to_stop(rng, d):
    a1, a2 = rng.choice([(2, 3), (1, 3), (2, 6), (3, 6), (4, 4), (2, 2), (1.5, 3), (1, 4)])
    v = rng.choice([12, 15, 18, 20, 24, 30, 36])
    D0 = v * v / 2 * (1 / a1 + 1 / a2)
    if D0 != int(D0) or v / a1 != int(v / a1 * 2) / 2:
        raise Degenerate
    t0 = v / a1 + v / a2
    if rng.random() < 0.5:
        return num(rng, f"A test car starts from rest at one line, speeds up at {a1:g} m/s², and then at once begins to brake at {a2:g} m/s², coming to rest at a second line {D0:,.0f} m away. What is the greatest speed that it reaches?", v,
                   [(math.sqrt(2 * a1 * D0), "The car covers only part of the distance while it speeds up."), (math.sqrt(2 * a2 * D0), "The car covers only part of the distance while it brakes."), (math.sqrt(a1 * D0) if a1 != a2 else None, "It covers half of the distance speeding up only if the two rates are equal."), (math.sqrt(D0 * (a1 + a2) / 2), "The two rates act one after the other; do not average them."), (math.sqrt(D0 * a1 * a2 / (a1 + a2)), "Each distance is v²/(2a)."), (v / 2, "That is the average speed."), (1.5 * v, None)],
                   f"Speeding up takes v²/(2 × {a1:g}) and braking v²/(2 × {a2:g}). The sum is {D0:,.0f} m, so v² = {v * v} and v = {v} m/s.", None, u("m/s"), check=lambda w: f"Reaching {n3(w)} m/s takes {n3(w * w / 2 / a1)} m, and stopping from it {n3(w * w / 2 / a2)} m. That is {n3(w * w / 2 / a1 + w * w / 2 / a2)} m in all, not {D0:,.0f} m.", **PHY)
    cr = rng.choice([200, 300, 400, 600, 900, 1200])
    if cr % v:
        raise Degenerate
    D = D0 + cr
    t = t0 + cr / v
    return num(rng, f"A test car starts from rest at one line, speeds up at {a1:g} m/s² to {v} m/s, travels at that speed for a while, and brakes at {a2:g} m/s² to rest at a second line, {D:,.0f} m from the first. How long does the trip take?", t,
               [(D / v, "The car is slower than that while it speeds up and while it brakes."), (t0, "That leaves out the time at constant speed."), (2 * D / v, "The average speed over the whole trip is more than half of the top speed."), (t0 + D / v, "Part of the distance is covered while speeding up and braking."), (cr / v, "That is the time at constant speed only."), (v / a1 + D / v, "Add the time for braking, and take away the distances covered while the speed changes."), (t * 1.3, None)],
               f"Speeding up: {v / a1:g} s over {v * v / 2 / a1:g} m. Braking: {v / a2:g} s over {v * v / 2 / a2:g} m. That leaves {cr} m at {v} m/s, {cr / v:g} s. Total: {t:g} s.", None, u("s"), gap=0.04, check=lambda w: f"Speeding up and braking take {t0:g} s, which leaves {n3(w - t0)} s, or {n3((w - t0) * v)} m, at {v} m/s. Only {cr} m is covered at that speed.", **PHY)


def speed_squared_line(rng, d):
    v0, a = rng.choice([1, 2, 3, 4, 5]), rng.choice([1.5, 2, 2.5, 3, 4])
    top = rng.choice([2, 3, 4])
    y = lambda x: v0 * v0 + 2 * a * x
    ymax = y(top)
    step = next(s_ for s_ in (2, 5, 10, 20) if ymax / s_ <= 7)
    hi = math.ceil(ymax / step) * step
    if ymax % 1 or v0 * v0 > 0.6 * ymax:
        raise Degenerate
    stim = F.stimulus(F.graph("A cart on a sloping track", "Position (m)", "Speed squared (m²/s²)", (0, top, 0.5 if top < 3 else 1), (0, hi, step), lines=[F.line("", [(0, v0 * v0), (top, ymax)], label_at="none")],
                              alt=f"A straight line from {v0 * v0} m²/s² at 0 m to {ymax:g} m²/s² at {top} m."))
    if rng.random() < 0.5:
        return num(rng, "The square of a cart's speed is plotted against its position along a track. The line starts at " + f"{v0 * v0} m²/s² and reaches {ymax:g} m²/s² at {top} m. What is the cart's acceleration?", a,
                   [(2 * a, "That is the slope. From v² = v₀² + 2ax, the slope is 2a."), (ymax / top, "The line does not start at zero; use the change in v²."), (ymax / top / 2, f"The factor of 2 is right, but v² rises from {v0 * v0}, not from zero."), (4 * a, "The slope is 2a, so divide it by 2."), (a / 2, "The slope is 2a; divide by 2 once."), ((math.sqrt(ymax) - v0) / top, "That is a change in speed for each meter, not for each second."), (v0 * v0, "That is the square of the speed at the start.")],
                   f"v² = v₀² + 2ax, so the slope is 2a. The slope is ({ymax:g} − {v0 * v0}) ÷ {top} = {2 * a:g} m/s², and a = {a:g} m/s².", stim, u("m/s²"), **PHY)
    x2 = rng.choice([x for x in (4, 5, 6, 7, 8, 9, 10, 12) if x > top and math.isqrt(int(y(x) * 4)) ** 2 == y(x) * 4 and math.sqrt(y(x)) == int(math.sqrt(y(x)))] or [0])
    if not x2:
        raise Degenerate
    v2 = math.sqrt(y(x2))
    return num(rng, f"The square of a cart's speed is plotted against its position along a track. The line starts at {v0 * v0} m²/s² and reaches {ymax:g} m²/s² at {top} m. If the slope of the track does not change, how fast will the cart be moving at {x2} m?", v2,
               [(y(x2), "That is the square of the speed."), (math.sqrt(2 * a * x2), "The cart was already moving at 0 m."), (v0 + 2 * a * x2 / 4 if v0 + a * x2 / 2 != v2 else None, None), (math.sqrt(ymax) * x2 / top, "The speed is not proportional to the position."), (math.sqrt(ymax) + (math.sqrt(ymax) - v0) * (x2 - top) / top, "It is v², not v, that grows evenly with position."), (math.sqrt(ymax), f"That is the speed at {top} m."), (v2 / 2, None)],
               f"The slope is ({ymax:g} − {v0 * v0}) ÷ {top} = {2 * a:g}. At {x2} m, v² = {v0 * v0} + {2 * a:g}({x2}) = {y(x2):g}, so v = {v2:g} m/s.", stim, u("m/s"), check=lambda v: f"Then v² would be {n3(v * v)} m²/s² at {x2} m. The line reaches {y(x2):g} there.", **PHY)


def over_the_wall(rng, d):
    vx, vy = rng.choice([8, 10, 12, 15, 16, 20]), rng.choice([10, 12, 14, 15, 16, 18, 20])
    t = rng.choice([0.5, 1, 1.5, 2, 2.5, 3])
    x = vx * t
    y = vy * t - 5 * t * t
    if y < 2 or t >= 2 * vy / 10:
        raise Degenerate
    down = t > vy / 10
    top = vy * vy / 20
    wall = rng.choice([w for w in (1, 2, 3, 4, 5, 6, 8, 10) if w < y - 0.4])
    c = y - wall
    up = lambda v: v if v > 0.05 else None                    # "by how much does it clear" has a positive answer
    return num(rng, f"A ball leaves the ground with a horizontal velocity of {vx} m/s and a vertical velocity of {vy} m/s. A wall {wall} m high stands {x:g} m away. There is no air resistance. By how much does the ball clear the top of the wall?{G10}", c,
               [(y, "That is the height of the ball above the ground."), (up(top - wall), "The ball is not at the top of its path when it passes the wall."), (up(vy * t - 10 * t * t - wall), "The ball falls ½gt² below a straight line, not gt²."), (vy * t - wall, "Gravity pulls the ball below a straight line."), (top, "That is the greatest height of the ball, above the ground."), (up(vy * t - 5 * t - wall), "The time is squared in ½gt²."), (c / 2, None), (c + 1.5, None)],
               f"The ball reaches the wall after {x:g} ÷ {vx} = {t:g} s, when it is {'on its way down' if down else 'still rising' if t < vy / 10 else 'at the top of its path'}. Its height is {vy}({t:g}) − 5({t:g})² = {y:g} m, which is {c:g} m above the wall.", None, u("m"), check=lambda v: f"Then the ball would be {n3(wall + v)} m up at the wall. It gets there after {t:g} s, when it is {y:g} m up.", **PHY)


LAUNCH = [("The barrel of the launcher pointed slightly above the horizontal", 1, "The ball stays in the air longer and lands farther away than one launched level at the same speed."), ("The height was measured to the bottom of the table and not to the barrel", 1, "With too small a height, the time of fall comes out too short, and x divided by it too large."),
          ("The distance x was measured from a point behind the end of the barrel", 1, "The distance recorded is larger than the distance the ball traveled in the air."), ("The barrel of the launcher pointed slightly below the horizontal", -1, "The ball reaches the floor sooner and lands closer than one launched level at the same speed."),
          ("The height was measured from the floor to a point above the barrel", -1, "With too great a height, the time of fall comes out too long, and x divided by it too small."), ("Air resistance slowed the light ball as it flew", -1, "The ball lands closer to the table than it would without air."),
          ("A heavier ball was used, though it left the barrel at the same speed", 0, "The mass does not appear in x = v√(2h/g)."),
          ("The launcher was moved to a lower table, and h and x were both measured there", 0, "The ball lands closer, but the formula allows for that through the smaller h.")]


def launcher_error(rng, d):
    want = rng.choice([1, -1])
    return mistake(rng, "A spring launcher on a table fires a small ball horizontally. A student measures the height h of the barrel above the floor and the horizontal distance x at which the ball lands, and calculates the launch speed as x√(g/(2h)). "
                        f"Which of these would make the calculated speed {'greater' if want > 0 else 'less'} than the true launch speed?", LAUNCH, want, "", outcome={1: "The calculated speed is too great.", -1: "The calculated speed is too small.", 0: "The calculated speed does not change."}, **PHY)


def ball_from_braking_cart(rng, d):
    vy, a, u0 = rng.choice([10, 15, 20, 5]), rng.choice([1, 2, 3, 4]), rng.choice([10, 12, 15, 18, 20])
    t = 2 * vy / 10
    if u0 <= a * t:
        raise Degenerate
    gap = 0.5 * a * t * t
    way = rng.random() < 0.7
    verb = "brakes" if way else "speeds up"
    return num(rng, f"A cart rolls along a level track at {u0} m/s. A tube on it shoots a ball straight up, as seen from the cart, at {vy} m/s. At the same moment the cart {verb} at {a} m/s². There is no air resistance. How far from the tube is the ball when it comes back down to the same height?{G10}", gap,
               [(0, f"That would hold if the cart kept its speed. It {verb}, and the ball does not."), (u0 * t, "That is how far the ball travels along the track. The cart moves too."), (a * t * t, "The gap is ½at²."), (abs(u0 * t - (gap if way else -gap)), "That is how far the cart travels."), (0.5 * a * (t / 2) ** 2, f"That is the gap after {t / 2:g} s, when the ball is at the top of its path. It still has to come down."), (a * t, "That is the change in the cart's speed, not a distance."), (gap * 1.6, None)],
               f"The ball is in the air for 2({vy}) ÷ 10 = {t:g} s and keeps the horizontal velocity of {u0} m/s. In that time the cart covers ½({a})({t:g})² = {gap:g} m {'less' if way else 'more'} than the ball, whatever the speed of the cart was at first.", None, u("m"), check=lambda v: f"A gap of {n3(v)} m takes √(2 × {n3(v)}/{a}) = {n3(math.sqrt(2 * v / a))} s to open. The ball is in the air for {t:g} s.", **PHY)


# ------------------------------------------------------------------- dynamics

def rope_between(rng, d):
    m1, m2 = rng.choice([2, 3, 4, 5, 6]), rng.choice([2, 3, 4, 5, 6])
    mu = rng.choice([0.1, 0.2, 0.25, 0.3])
    a = rng.choice([1, 2, 3, 4])
    P = (m1 + m2) * (a + 10 * mu)
    T = m2 * (a + 10 * mu)
    if m1 == m2 and rng.random() < 0.8:
        raise Degenerate
    return num(rng, f"Two blocks, of {m1} kg and {m2} kg, are joined by a light string on a level floor. A horizontal force of {P:g} N pulls on the {m1} kg block, and the {m2} kg block follows. The coefficient of kinetic friction is {mu:g} for both. What is the tension in the string?{G10}", T,
               [(m2 * a, f"That is the net force on the {m2} kg block. The string must also overcome its friction."), (P, "Part of the pull goes to moving the block in front."), (m1 * (a + 10 * mu) if m1 != m2 else None, f"The string pulls only the {m2} kg block."), (P / 2 if m1 != m2 else None, "The string does not carry half of the force unless the masses are equal."), (P - 10 * mu * (m1 + m2), "That is the net force on both blocks together."), (P - 10 * mu * m1, "The front block is accelerating, which takes some of the pull as well."), (10 * mu * m2, "That is only the friction on the second block.")],
               f"Together: {P:g} − {mu:g}({m1 + m2})(10) = {m1 + m2}a, so a = {a} m/s². For the block behind: T − {mu:g}({m2})(10) = {m2}({a}), so T = {T:g} N. That is {m2}/{m1 + m2} of the pull, whatever the friction.", None, u("N"), **PHY)


def scale_in_elevator(rng, d):
    m, a = rng.choice([50, 60, 70, 80]), rng.choice([-3, -2, -1, 1, 2, 3])
    t = rng.choice([2, 3, 4, 5])
    N = m * (10 + a)
    up = a > 0
    dist = 0.5 * abs(a) * t * t
    v = abs(a) * t
    if rng.random() < 0.5:
        return num(rng, f"A {m} kg person stands on a scale in an elevator at rest. The elevator begins to move, and for {t} s the scale reads {N:,} N. How far does the elevator travel in those {t} s?{G10}", dist,
                   [(0.5 * N / m * t * t, "The net force is the difference between the scale reading and the weight."), (v, "That is the speed at the end, in m/s."), (abs(a) * t * t, "Starting from rest, d = ½at²."), (0.5 * 10 * t * t, "The elevator is not in free fall."), (dist * 2.5, None), (v / 2, "That is the average speed; multiply by the time."), (dist / 2, None)],
                   f"The net force is {N:,} − {m * 10} = {neg(N - 10 * m)} N, so the acceleration is {abs(a)} m/s² {'upward' if up else 'downward'}. From rest, d = ½({abs(a)})({t})² = {dist:g} m.", None, u("m"), check=lambda v: f"Covering {n3(v)} m from rest in {t} s takes {n3(2 * v / t ** 2)} m/s². The scale would then read {n3(m * (10 + (2 if up else -2) * v / t ** 2))} N.", **PHY)
    return grid(rng, f"A {m} kg person stands on a scale in an elevator. At one moment the scale reads {N:,} N. What can be said about the motion of the elevator?{G10}",
                (f"Its acceleration is {abs(a)} m/s² {'upward' if up else 'downward'}", f"Its acceleration is {abs(a)} m/s² {'downward' if up else 'upward'}"), (f"it may be moving either up or down", f"it must be moving {'up' if up else 'down'}"),
                f"The scale pushes up with {N:,} N against a weight of {m * 10} N, so the net force is {'upward' if up else 'downward'}.", f"The reading shows the acceleration, not the velocity. An elevator that is {'slowing on its way down' if up else 'slowing on its way up'} gives the same reading.",
                f"The net force is {neg(N - 10 * m)} N on {m} kg. That fits an elevator speeding up on its way {'up' if up else 'down'} or slowing on its way {'down' if up else 'up'}.", join=", and ", **PHY)


def hanging_pair(rng, d):
    m1, a = rng.choice([2, 3, 4, 6, 8, 9]), rng.choice([1, 2, 2.5, 4, 5, 6])
    m2 = m1 * (10 + a) / (10 - a)
    if abs(m2 * 10 - round(m2 * 10)) > 1e-9 or m2 > 40:
        raise Degenerate
    f = u("kg")
    return num(rng, f"A {m1} kg mass and a heavier one hang from the ends of a light string over a light, frictionless pulley. When they are let go, the {m1} kg mass rises with an acceleration of {a:g} m/s². What is the heavier mass?{G10}", m2,
               [(m1 * (10 + a) / 10, "The heavier mass is speeding up downward, so the tension is less than its weight."), (m1 * 10 / (10 - a), "The tension must do more than hold up the lighter mass; it accelerates it upward."), (m1 * (10 - a) / (10 + a), "That would be lighter than the mass that rises."), (m1 * a, None), (m1 + a, None), (m2 * 1.4, None), (2 * m1, None)],
               f"For the lighter mass, T = {m1}(10 + {a:g}) = {m1 * (10 + a):g} N. For the heavier, m(10) − T = m({a:g}), so m = {m1 * (10 + a):g} ÷ {10 - a:g} = {m2:g} kg.", None, f, check=lambda v: f"A mass of {f(v)} is not the heavier one." if v <= m1 else f"With {f(v)}, the acceleration would be ({n3(v)} − {m1})(10) ÷ ({n3(v)} + {m1}) = {n3((v - m1) * 10 / (v + m1))} m/s², not {a:g} m/s².", **PHY)


def pull_yourself_up(rng, d):
    M, p = rng.choice([60, 70, 80]), rng.choice([10, 20, 30, 40])
    a = rng.choice([0, 0, 1, 2])
    W = (M + p) * (10 + a)
    T = W / 2
    how = "at a constant speed" if a == 0 else f"with an upward acceleration of {a} m/s²"
    if rng.random() < 0.5:
        return num(rng, f"A {M} kg painter stands on a {p} kg platform. A light rope runs from the platform up over a light, frictionless pulley and down to the painter's hands. The painter pulls on the rope and rises with the platform {how}. With what force do they pull?{G10}", T,
                   [(W, "The rope pulls up on the system in two places: at the platform and at the painter's hands."), (M * (10 + a) / 2, "The platform has to be lifted too."), (M * (10 + a), "The rope pulls up in two places, and the platform has to be lifted too."), (p * (10 + a) / 2 if p > 20 else p * (10 + a), "The rope lifts the painter as well as the platform."), ((M - p) * (10 + a), "Take the painter and the platform as one system."), (W * 0.75, None), ((M + p) * 10 / 2 if a else None, "The system is speeding up, so the forces do not balance.")],
                   f"Take the painter and platform as one system of {M + p} kg. The rope pulls up twice with the tension T: 2T − {(M + p) * 10} = {(M + p) * a}, so T = {T:g} N.", None, u("N"), check=lambda v: f"Pulling with {n3(v)} N, the painter and platform would be drawn up by {n3(2 * v)} N against a weight of {(M + p) * 10} N, an acceleration of {n3((2 * v - (M + p) * 10) / (M + p))} m/s².", **PHY)
    N = M * (10 + a) - T
    return num(rng, f"A {M} kg painter stands on a {p} kg platform. A light rope runs from the platform up over a light, frictionless pulley and down to the painter's hands. The painter pulls on the rope and rises with the platform {how}. With what force does the platform push up on the painter's feet?{G10}", N,
               [(M * (10 + a), "The rope holds up part of the painter's weight."), (T, "That is the tension in the rope."), (W, "That is the force needed to lift both together."), (p * (10 + a) if abs(p * (10 + a) - N) > 5 else None, "That concerns the platform alone."), (M * 10 - T if a else None, "The painter is speeding up, so the forces on them do not balance."), (N * 1.5, None), (N / 2, None)],
               f"For the whole system, 2T = {W:,} N, so T = {T:g} N. For the painter alone, N + {T:g} − {M * 10} = {M * a}, so N = {N:g} N.", None, u("N"), check=lambda v: f"Then the painter would feel {n3(v)} + {T:g} − {M * 10} = {n3(v + T - M * 10)} N in all. {'Rising steadily takes a net force of 0 N' if a == 0 else f'An upward acceleration of {a} m/s² takes {M * a} N'}.", **PHY)


def ramp_and_hanger(rng, d):
    t = rng.choice(ANGLES)
    deg, s_, c, note = trig(t)
    m = rng.choice([5, 10, 15, 20])
    mu = rng.choice([0.1, 0.2, 0.25, 0.3, 0.4, 0.5])
    most = rng.random() < 0.5
    hi, lo = m * (s_ + mu * c), m * (s_ - mu * c)
    ans = hi if most else lo
    if lo < 0.5 or abs(ans * 10 - round(ans * 10)) > 1e-9:
        raise Degenerate
    return num(rng, f"A {m} kg block rests on a ramp at {deg}° to the horizontal. A light string runs from it, up along the ramp and over a frictionless pulley, to a hanging mass. The coefficient of static friction is {mu:g}. What is the {'greatest' if most else 'smallest'} hanging mass for which the block stays at rest? {note}{G10}", ans,
               [(lo if most else hi, f"That is the {'smallest' if most else 'greatest'}. Friction acts {'down' if most else 'up'} the ramp when the block is about to move {'up' if most else 'down'} it."), (m * s_, "That is the mass that needs no friction at all."), (m * (c + mu * s_ if most else c - mu * s_), "The part of the weight along the ramp uses the sine of the angle."), (m * mu * c, "The part of the block's weight along the ramp counts too."), (m * (s_ + mu if most else s_ - mu), "The normal force is mg cos θ, not mg."), (m, "The ramp holds up part of the block's weight."), (ans * 1.3, None)],
               f"When the hanging mass is {'greatest, the block is about to slide up, and friction points down' if most else 'smallest, the block is about to slide down, and friction points up'} the ramp. m = {m}({s_:g} {'+' if most else '−'} {mu:g} × {c:g}) = {ans:g} kg.", None, u("kg"), check=lambda v: f"With {n3(v)} kg, friction would have to supply {n3(abs(10 * v - m * 10 * s_))} N. It can supply up to {n3(mu * m * 10 * c)} N, " + ("which is too little." if abs(10 * v - m * 10 * s_) > mu * m * 10 * c else f"so a {'greater' if most else 'smaller'} mass would hold as well."), **PHY)


def pushed_down_at_angle(rng, d):
    t = rng.choice(ANGLES)
    deg, s_, c, note = trig(t)
    m, P = rng.choice([4, 5, 8, 10, 12, 20]), rng.choice([20, 30, 40, 50, 60, 80, 100])
    pull = rng.random() < 0.4
    N = m * 10 - P * s_ if pull else m * 10 + P * s_
    mu = P * c / N if N > 5 else 9
    if not 0.12 < mu < 0.75 or N <= 5:
        raise Degenerate
    f = lambda v: f"{v:.2f}"
    w = m * 10
    return num(rng, f"A person {'pulls' if pull else 'pushes'} a {m} kg box across a level floor with a force of {P} N directed {deg}° {'above' if pull else 'below'} the horizontal. The box moves at a constant velocity. What is the coefficient of kinetic friction? {note}{G10}", mu,
               [(P * c / w, f"The {'pull lifts the box a little' if pull else 'push also presses the box into the floor'}, so the normal force is not equal to the weight."), (P * c / (w + P * s_ if pull else w - P * s_) if w - P * s_ > 5 or pull else None, f"The vertical part of the force points {'up' if pull else 'down'}."), (P * s_ / w, "The part of the force along the floor uses the cosine."), (P / w, "Only the horizontal part of the force balances friction."), (P * s_ / (w - P * c if pull else w + P * c) if w - P * c > 5 or not pull else None, "The sine and the cosine are switched."), (mu * 1.5, None), (mu / 1.5, None)],
               f"Horizontally, friction = {P}({c:g}) = {P * c:g} N. Vertically, N = {w} {'−' if pull else '+'} {P}({s_:g}) = {N:g} N. μ = {P * c:g} ÷ {N:g} = {f(mu)}.", None, f, gap=0.08, check=lambda v: f"With μ = {f(v)}, friction would be {f(v)} × {N:g} = {n3(v * N)} N. The horizontal part of the force is {P * c:g} N, and at constant velocity the two are equal.", **PHY)


def stacked_blocks(rng, d):
    m, M = rng.choice([1, 2, 3, 4]), rng.choice([3, 4, 5, 6, 8])
    mus = rng.choice([0.2, 0.3, 0.4, 0.5, 0.6])
    rough = rng.random() < 0.4
    muk = rng.choice([0.1, 0.2]) if rough else 0
    if m == M:
        raise Degenerate
    P = (m + M) * 10 * (mus + muk)
    floor = f"The coefficient of kinetic friction between the lower block and the floor is {muk:g}." if rough else "The floor is frictionless."
    return num(rng, f"A {m} kg block rests on top of a {M} kg block. The coefficient of static friction between them is {mus:g}. {floor} What is the greatest horizontal force that can pull the lower block without the upper one slipping?{G10}", P,
               [(mus * m * 10, "That is the greatest friction on the upper block. The force must accelerate both blocks."), (M * 10 * (mus + muk), "The upper block moves too, so the force must accelerate both."), ((m + M) * 10 * mus if rough else mus * (M - m) * 10 if M > m else None, "The force must also overcome the friction of the floor." if rough else "Friction from the upper block does not reduce the mass to be moved."), (mus * M * 10, "The friction on the upper block depends on its own weight; the force must accelerate both blocks."), (P * 1.5, None), (P / 2, None), ((m + M) * 10, "Only friction moves the upper block, and it can give it an acceleration of μg at most.")],
               f"Friction can give the upper block an acceleration of at most {mus:g} × 10 = {10 * mus:g} m/s², and both blocks must share it. The net force is ({m} + {M})({10 * mus:g}) = {(m + M) * 10 * mus:g} N" + (f", and {muk:g}({m + M})(10) = {muk * (m + M) * 10:g} N more is needed against the floor: {P:g} N." if rough else "."), None, u("N"), check=lambda v: f"{n3(v)} N would give both blocks {n3((v - muk * (m + M) * 10) / (m + M))} m/s². Friction can give the upper block up to {10 * mus:g} m/s².", **PHY)


def pull_and_acceleration(rng, d):
    m, mu = rng.choice([2, 4, 5, 8]), rng.choice([0.1, 0.15, 0.2, 0.25, 0.3, 0.4])
    fr = mu * m * 10
    a = lambda P: (P - fr) / m
    Ps = [fr + m * k for k in rng.choice([(1, 2, 4, 6), (0.5, 1.5, 2.5, 4.5), (1, 3, 4, 5)])]
    f = lambda v: f"{v:.2f}"
    stim = table("A block pulled along a level surface", ["Pull (N)", "Acceleration (m/s²)"], [[f"{P:g}", f"{a(P):.1f}"] for P in Ps])
    if rng.random() < 0.6:
        return num(rng, f"A block slides along a level surface, pulled by a horizontal force. The table shows its acceleration for different pulls. What is the coefficient of kinetic friction?{G10}", mu,
                   [(mu * 1.25, None), (1 / m, "That is the slope of a graph of acceleration against pull, 1/m."), (Ps[0] / m / 10, "At that pull the block is accelerating, so friction is less than the pull."), (mu * 0.75, None), (mu * 1.5, None), (mu * 2, None), (mu / 2, None)],
                   f"From the first row to the last, the pull rises {Ps[-1] - Ps[0]:g} N and the acceleration {a(Ps[-1]) - a(Ps[0]):g} m/s², so m = {m} kg. In the first row, {Ps[0]:g} − f = {m}({a(Ps[0]):g}), so f = {fr:g} N. μ = {fr:g} ÷ {m * 10} = {f(mu)}.", stim, f, gap=0.06, est=140, check=lambda v: f"With μ = {f(v)}, friction on this {m} kg block would be {n3(v * m * 10)} N. The table puts the acceleration at zero at a pull of {fr:g} N.", **PHY)
    return num(rng, f"A block slides along a level surface, pulled by a horizontal force. The table shows its acceleration for different pulls. What pull would keep it moving at a constant velocity?", fr,
               [(Ps[0], "The block is still speeding up at that pull."), (0.001, "Without a pull, friction would slow the block."), (Ps[0] / 2, "The acceleration is not proportional to the pull, because friction does not change."), (Ps[1] - Ps[0], "That is the difference between two pulls in the table."), (m, "That is the mass of the block, in kilograms."), (Ps[0] - a(Ps[0]), "The acceleration has to be multiplied by the mass."), (fr * 1.4 if fr * 1.4 < Ps[0] * 0.95 else None, None)],
               f"From the first row to the last, the pull rises {Ps[-1] - Ps[0]:g} N and the acceleration {a(Ps[-1]) - a(Ps[0]):g} m/s², so m = {m} kg. In the first row, {Ps[0]:g} − f = {m}({a(Ps[0]):g}), so friction is {fr:g} N. A pull equal to that gives zero acceleration.", stim, lambda v: "0 N" if v < 0.01 else u("N")(v), est=130, check=lambda v: f"At {n3(v)} N the acceleration would be ({n3(v)} − {fr:g}) ÷ {m} = {n3((v - fr) / m)} m/s², not zero.", **PHY)


def banked_turn(rng, d):
    t = rng.choice([(37, 3, 4, 5), (53, 4, 3, 5), (45, 1, 1, 1)])
    deg = t[0]
    tan = t[1] / t[2]
    v = rng.choice([12, 15, 18, 20, 24, 30, 36])
    r = v * v / (10 * tan)
    if abs(r - round(r)) > 1e-9:
        raise Degenerate
    note = f"(tan {deg}° = {'3/4' if deg == 37 else '4/3' if deg == 53 else '1'})"
    if rng.random() < 0.6:
        mode = rng.random() < 0.5
        if mode:
            return num(rng, f"A curve in a road has a radius of {r:.0f} m and is banked at {deg}°. At what speed can a car take it when the road is covered with ice and there is no friction? {note}{G10}", v,
                       [(math.sqrt(r * 10), "That leaves out the angle of the bank."), (math.sqrt(r * 10 / tan), "The angle is the wrong way round: v² is rg times tan θ, not divided by it."), (v * 1.3, None), (v * v, "That is the square of the speed."), (math.sqrt(r * 10) / 2, None), (r * tan, None), (2 * v, None), (v / 2, None)],
                       f"The horizontal part of the normal force turns the car: N sin θ = mv²/r, with N cos θ = mg. Dividing, v² = rg tan θ = ({r:.0f})(10)({tan:.4g}) = {v * v}, so v = {v} m/s. The mass does not matter.", None, u("m/s"), check=lambda w: f"At {n3(w)} m/s a curve of this radius needs tan θ = v²/(rg) = {n3(w * w / r / 10)}. This bank has {n3(tan)}.", **PHY)
        return num(rng, f"Engineers plan a curve banked at {deg}° that cars can take at {v} m/s without any help from friction. What should the radius of the curve be? {note}{G10}", r,
                   [(v * v / 10, "That leaves out the angle of the bank."), (v * v * tan / 10, "Divide by the tangent; a steeper bank allows a tighter curve."), (2 * r, None), (v / (10 * tan), "The speed is squared in mv²/r."), (r / 2, None), (v * v / (20 * tan) * 3, None), (v * v / tan, "Divide by g as well.")],
                   f"N sin θ = mv²/r and N cos θ = mg, so tan θ = v²/(rg) and r = {v}² ÷ (10 × {tan:.4g}) = {r:.0f} m.", None, u("m"), check=lambda w: f"With a radius of {n3(w)} m, the speed that needs no friction would be √(rg tan θ) = {n3(math.sqrt(w * 10 * tan))} m/s, not {v} m/s.", **PHY)
    fast = rng.random() < 0.5
    return grid(rng, f"A banked curve is built so that a car at {v} m/s can take it without friction. A car takes the same curve at {v + rng.choice([5, 8, 10]) if fast else v - rng.choice([3, 5, 6])} m/s without sliding. Which way does the friction on it point, along the slope of the road?",
                ("Down the slope" if fast else "Up the slope", "Up the slope" if fast else "Down the slope"), (f"the car needs {'more' if fast else 'less'} force toward the center than the bank alone supplies", "friction always points against the direction in which the car moves"),
                f"At this speed mv²/r is {'greater' if fast else 'smaller'} than at {v} m/s, and friction makes up the difference.", "The car is not sliding. Static friction here points across the car's motion, not against it.",
                f"At {v} m/s the leaning normal force is just enough. {'Faster' if fast else 'Slower'} than that, the car would drift {'up' if fast else 'down'} the bank, and static friction, pointing {'down' if fast else 'up'} the slope, prevents it.", **PHY)


def swinging_in_circle(rng, d):
    t = rng.choice(ANGLES)
    deg, s_, c, note = trig(t)
    m = rng.choice([0.2, 0.4, 0.5, 0.8, 1.0, 1.2, 2.0])
    r = rng.choice([0.3, 0.48, 0.6, 0.75, 1.2, 1.5, 2.7, 3.0])
    T = m * 10 / c
    v = math.sqrt(10 * r * s_ / c)
    if rng.random() < 0.45:
        return num(rng, f"A {m:g} kg ball on a light string swings around in a horizontal circle, with the string at {deg}° to the vertical. What is the tension in the string? {note}{G10}", T,
                   [(m * 10, "The vertical part of the tension equals the weight, so the tension itself is larger."), (m * 10 * c, "The weight is not resolved along the string: the ball accelerates horizontally, so the vertical forces balance."), (m * 10 / s_, "The angle is measured from the vertical, so the vertical part of the tension is T cos θ."), (m * 10 * s_ / c, "That is the horizontal part of the tension, which turns the ball."), (m * 10 * (1 + s_), "The tension is one force; find it from its vertical part."), (T * 1.6, None)],
                   f"The ball stays at one height, so T cos θ = mg and T = {m * 10:g} ÷ {c:g} = {sf(T, 3)} N. The horizontal part, T sin θ, supplies the centripetal force.", None, u("N"), check=lambda v: f"With {n3(v)} N, the string would hold the ball up with {n3(v)} × {c:g} = {n3(v * c)} N. The ball weighs {m * 10:g} N.", **PHY)
    return num(rng, f"A {m:g} kg ball on a light string swings around in a horizontal circle of radius {r:g} m, with the string at {deg}° to the vertical. How fast does it move? {note}{G10}", v,
               [(math.sqrt(10 * r), "That leaves out the angle: v² = rg tan θ."), (math.sqrt(10 * r * c / s_), "T sin θ = mv²/r and T cos θ = mg, so v² = rg tan θ, not rg ÷ tan θ."), (v * v, "That is the square of the speed."), (math.sqrt(10 * r * s_), "The tension is more than mg, because only its vertical part holds up the ball."), (math.sqrt(m * 10 * r * s_ / c) if abs(m - 1) > 0.15 else None, "The mass cancels."), (math.sqrt(20 * r), "That is the speed after falling a distance r."), (v / 2, None)],
               f"T sin θ = mv²/r and T cos θ = mg. Dividing, v² = rg tan θ = ({r:g})(10)({s_ / c:.4g}) = {sf(v * v, 3)}, so v = {sf(v, 2)} m/s.", None, lambda x: f"{sf(x, 2)} m/s", gap=0.06, check=lambda w: f"At {n3(w)} m/s, tan θ = v²/(rg) would be {n3(w * w / 10 / r)}, an angle of about {math.degrees(math.atan(w * w / 10 / r)):.0f}°, not {deg}°.", **PHY)


def string_that_breaks(rng, d):
    m, L = rng.choice([0.5, 1, 2, 3, 4]), rng.choice([0.5, 0.8, 1, 1.2, 1.5, 2])
    k = rng.choice([1.4, 1.5, 1.6, 1.8, 2, 2.2, 2.4, 2.5])
    T = k * m * 10
    h = (k - 1) * L / 2
    if h > L:
        raise Degenerate
    return num(rng, f"A {m:g} kg ball hangs from a light string {L:g} m long that breaks if the tension in it goes above {T:g} N. The ball is pulled to one side with the string straight and let go from rest. What is the greatest height above its lowest point from which it can be let go without breaking the string?{G10}", h,
               [(k * L / 2, "At the lowest point the string must hold up the weight as well as turn the ball."), ((k - 1) * L, "mgh = ½mv², so mv²/L = 2mgh/L."), (L, "From that height the tension at the bottom would be 3mg, more than this string can take." if k < 2.95 else "That is the full height."), (k * L / 3, None), ((k + 1) * L / 2 if (k + 1) * L / 2 < 2 * L else None, "The weight points away from the center at the lowest point, so T − mg = mv²/L."), (h / 2, None), (h * 1.5, None)],
               f"The tension is greatest at the lowest point: T − mg = mv²/L, and v² = 2gh. So {T:g} − {m * 10:g} = 2({m * 10:g})h/{L:g}, which gives h = {h:.3g} m.", None, u("m"), check=lambda v: f"Let go from {n3(v)} m, the ball would pull the string with mg(1 + 2h/L) = {n3(m * 10 * (1 + 2 * v / L))} N at the bottom. The string can take {T:g} N" + (", so it would break." if v > h else ", so the ball can start higher."), **PHY)


def where_gravity_cancels(rng, d):
    k = rng.choice([2, 3, 4, 5, 9])
    D = rng.choice([1, 2, 3, 4, 5, 6, 8]) * (k + 1) * 10
    big = rng.random() < 0.5
    ans = D * k / (k + 1) if big else D / (k + 1)
    who = "heavier" if big else "lighter"
    f = lambda v: f"{v:,.0f} thousand km"
    return num(rng, f"The centers of two moons are {D:,} thousand km apart, and one moon has {k * k} times the mass of the other. At a point between them, a probe feels no net gravitational force from the two. How far is that point from the center of the {who} moon?", ans,
               [(D - ans, f"That is the distance from the {'lighter' if big else 'heavier'} moon."), (D / 2, "Halfway between them, the pull of the heavier moon is stronger."), (D * k * k / (k * k + 1) if big else D / (k * k + 1), "The force falls with the square of the distance, so the distances are in the ratio of the square roots of the masses."), (D / (k * k + 1) if big else D * k * k / (k * k + 1), "The force falls with the square of the distance, and the point is closer to the lighter moon."), (D / k, None), (ans / 2, None), (ans * 1.2 if big and ans * 1.2 < D * 0.98 else None, None)],
               f"The pulls are equal when {k * k}/R² = 1/r², so R = {k}r. With R + r = {D:,}, r = {D // (k + 1):,} and R = {D * k // (k + 1):,} thousand km. The point is closer to the lighter moon.", None, f, check=lambda v: f"{f(v)} from the {who} moon is {f(D - v)} from the other. " + (lambda q: f"There the heavier moon would pull {n3(q)} times as hard as the lighter one." if q > 1 else f"There the lighter moon would pull {n3(1 / q)} times as hard as the heavier one.")(k * k * ((D - v) / v) ** 2 if big else k * k * (v / (D - v)) ** 2), **PHY)


# ------------------------------------------------------------------- energy

def climbing_power(rng, d):
    v = rng.choice([10, 15, 20, 25])
    m = rng.choice([800, 1000, 1200, 1500, 2000])
    fr = rng.choice([400, 500, 600, 800, 1000])
    n = rng.choice([10, 20, 25])                           # the road rises 1 m for every n m of road
    P0, extra = fr * v, m * 10 * v / n
    if P0 + extra > 90000:
        raise Degenerate
    f = lambda w: f"{w / 1000:g} kW"
    if rng.random() < 0.5:
        return num(rng, f"On a level road, a {m:,} kg car needs {P0 / 1000:g} kW from its engine to keep a steady speed of {v} m/s. What power does it need to keep the same speed on a road that rises 1 m for every {n} m traveled? Air resistance and friction are the same on both roads.{G10}", P0 + extra,
                   [(extra, "That lifts the car but leaves out the friction and air resistance."), (P0, "Climbing takes more power than driving on the level."), (P0 + m * 10 * v, f"The car rises only 1 m for every {n} m, not at {v} m/s."), (abs(extra - P0), "Both the climb and the friction take power; add them."), (P0 * (1 + 1 / n), f"The extra power depends on the weight of the car, not on the power used on the level."), ((P0 + extra) * 1.3, None), (P0 + extra / 2, None)],
                   f"The car gains {v}/{n} = {v / n:g} m of height each second, which takes ({m:,})(10)({v / n:g}) = {extra:,.0f} W = {extra / 1000:g} kW, on top of the {P0 / 1000:g} kW against friction and air: {f(P0 + extra)}.", None, f, check=lambda w: f"That leaves {n3((w - P0) / 1000)} kW for the climb, enough to lift the car {n3((w - P0) / m / 10)} m each second. It gains {v / n:g} m each second.", **PHY)
    P = rng.choice([20, 24, 30, 36, 40, 45, 48, 60]) * 1000
    F_ = fr + m * 10 / n
    s_ = P / F_
    if abs(s_ - round(s_)) > 1e-9 or not 8 <= s_ <= 40:
        raise Degenerate
    return num(rng, f"A {m:,} kg car climbs a road that rises 1 m for every {n} m traveled. Friction and air resistance together are {fr} N. If the engine delivers {P / 1000:g} kW, what steady speed can the car keep?{G10}", s_,
               [(P / fr, "The engine must also push against the part of the weight along the road."), (P / (m * 10 / n), "Friction and air resistance act too."), (P / (fr + m * 10), "Only part of the weight, mg/n here, acts along the road."), (P / abs(m * 10 / n - fr) if abs(m * 10 / n - fr) > 50 else None, "Friction and the part of the weight along the road both point backward; add them."), (s_ * 1.4, None), (s_ / 1.5, None)],
               f"The part of the weight along the road is {m * 10:,} ÷ {n} = {m * 10 / n:g} N. At a steady speed the engine pushes with {m * 10 / n:g} + {fr} = {F_:g} N. v = P/F = {P:,} ÷ {F_:g} = {s_:g} m/s.", None, u("m/s"), check=lambda w: f"At {n3(w)} m/s against {F_:g} N the engine would have to deliver {n3(F_ * w / 1000)} kW, not {P / 1000:g} kW.", **PHY)


def rope_and_friction(rng, d):
    t = rng.choice(ANGLES)
    deg, s_, c, note = trig(t)
    P, x, m, v = rng.choice([20, 25, 30, 40, 50, 60]), rng.choice([2, 4, 5, 8, 10]), rng.choice([4, 5, 8, 10]), rng.choice([2, 3, 4, 5])
    fr = P * c - 0.5 * m * v * v / x
    if fr < 2 or abs(fr * 10 - round(fr * 10)) > 1e-9:
        raise Degenerate
    return num(rng, f"A rope pulls a {m} kg sled along level snow with a force of {P} N at {deg}° above the horizontal. Starting from rest, the sled reaches {v} m/s after {x} m. What is the average friction force on it? {note}", fr,
               [(P * c, "That much friction would leave nothing to speed the sled up."), (P - 0.5 * m * v * v / x, "Only the horizontal part of the pull does work."), (0.5 * m * v * v / x, "That is the net force."), (P * c - m * v * v / x, "Kinetic energy is ½mv²."), (P * s_ - 0.5 * m * v * v / x, "The horizontal part of the pull uses the cosine."), (P * c * x - 0.5 * m * v * v, "That is the energy lost to friction, in joules; divide by the distance."), (fr * 1.4, None), (fr / 1.5, None)],
               f"The rope does {P}({c:g})({x}) = {P * c * x:g} J of work, and the sled gains ½({m})({v})² = {0.5 * m * v * v:g} J. The other {P * c * x - 0.5 * m * v * v:g} J went to friction over {x} m: {fr:g} N.", None, u("N"), check=lambda w: f"Friction of {n3(w)} N would take {n3(w * x)} J of the {P * c * x:g} J that the rope supplies" + (f" and leave {n3(P * c * x - w * x)} J, not the {0.5 * m * v * v:g} J that the sled has." if w < P * c else ", which is more than there is."), **PHY)


def kinetic_energy_graph(rng, d):
    x1 = rng.choice([2, 3, 4, 5])
    pull = rng.choice([6, 8, 10, 12, 15])
    fr = rng.choice([2, 3, 4, 5])
    if pull <= fr + 1:
        raise Degenerate
    k0 = rng.choice([0, 10])
    K1 = k0 + (pull - fr) * x1
    x2 = x1 + K1 / fr
    if x2 != int(x2) or x2 > 20:
        raise Degenerate
    step = 5 if K1 <= 30 else 10
    stim = F.stimulus(F.graph("Kinetic energy of a sled on a level track", "Position (m)", "Kinetic energy (J)", (0, math.ceil(x2 / 2) * 2, 2 if x2 > 8 else 1), (0, math.ceil(K1 / step) * step, step), lines=[F.line("", [(0, k0), (x1, K1), (x2, 0)], label_at="none")],
                              alt=f"The kinetic energy rises in a straight line from {k0} J at 0 m to {K1} J at {x1} m and then falls in a straight line to 0 J at {x2:.0f} m."))
    base = f"A child pulls a sled with a constant horizontal force for the first {x1} m and then lets go. The graph shows the sled's kinetic energy, which is {k0} J at the start, {K1} J when the child lets go and zero at {x2:.0f} m. Friction is the same all the way."
    if rng.random() < 0.7:
        return num(rng, f"{base} With what force did the child pull?", pull,
                   [(pull - fr, "That is the net force, the slope of the first part. Friction acted then too."), (fr, "That is friction, the slope of the second part."), (K1 / x1 if k0 else None, "Use the change in kinetic energy, and add friction to the net force."), (pull - 2 * fr if pull > 2 * fr else None, "Friction worked against the pull, so it is added to the net force, not taken from it."), (K1 / x2, "The child pulled only over the first part."), (pull + fr, "Friction is counted twice."), (pull * 1.5, None), (pull / 2, None)],
                   f"The slope is the net force. After the child lets go it is −{K1}/{x2 - x1:.0f} = −{fr} N, which is friction. Before, it is ({K1} − {k0})/{x1} = {pull - fr} N, so the pull was {pull - fr} + {fr} = {pull} N.", stim, u("N"), check=lambda v: f"Pulling with {n3(v)} N against friction of {fr} N, the child would change the kinetic energy by {n3((v - fr) * x1)} J in {x1} m. The graph shows a rise of {K1 - k0} J.", **PHY)
    W = fr * x2
    return num(rng, f"{base} How much energy was lost to friction altogether?", W,
               [(K1, "Friction also acted while the child was pulling."), (fr * x1, "That is only the first part."), (pull * x1 + fr * x2, "The work done by the child is where the energy came from; it is not a second loss."), (K1 - k0, "That is the gain in kinetic energy over the first part."), (W * 1.5, None), (W / 2, None), (K1 + k0, None)],
               f"Friction is the slope of the second part, {K1}/{x2 - x1:.0f} = {fr} N. Over all {x2:.0f} m it takes {W:.0f} J: " + (f"the {k0} J at the start and the {pull * x1} J of work done by the child." if k0 else "all of the work that the child did."), stim, u("J"), check=lambda v: f"{n3(v)} J over {x2:.0f} m would mean friction of {n3(v / x2)} N. The second part of the graph falls by {fr} J in each meter.", **PHY)


def spring_patch_ramp(rng, d):
    k, x = rng.choice([200, 400, 500, 800, 1000]), rng.choice([0.1, 0.2, 0.3, 0.4, 0.5])
    m, mu, L = rng.choice([0.5, 1, 2, 2.5]), rng.choice([0.1, 0.2, 0.25, 0.4, 0.5]), rng.choice([0.5, 1, 2, 3])
    E, W = 0.5 * k * x * x, mu * m * 10 * L
    h = (E - W) / (m * 10)
    if not 0.2 <= h <= 6 or W < 0.12 * E or abs(h * 100 - round(h * 100)) > 1e-7:
        raise Degenerate
    if rng.random() < 0.6:
        return num(rng, f"A spring (k = {k:,} N/m) compressed by {x:g} m launches a {m:g} kg block along a level track. The block crosses a rough patch {L:g} m long, where the coefficient of kinetic friction is {mu:g}, and then slides up a frictionless ramp. How high does it rise?{G10}", h,
                   [(E / (m * 10), "The rough patch takes some of the energy."), ((2 * E - W) / (m * 10), "The spring stores ½kx²."), ((E + W) / (m * 10), "Friction takes energy away; it does not add any."), (abs(k * x - mu * m * 10) / (m * 10) if abs(k * x) < 60 * m * 10 else None, "Compare energies, not forces."), (W / (m * 10), "That is the height that the energy lost to friction could have given."), (h * 2, None), (h / 2, None)],
                   f"The spring stores ½({k:,})({x:g})² = {E:g} J. Friction takes {mu:g}({m:g})(10)({L:g}) = {W:g} J. The other {E - W:g} J becomes mgh: h = {E - W:g} ÷ {m * 10:g} = {h:g} m.", None, u("m"), check=lambda v: f"Rising {n3(v)} m takes {n3(m * 10 * v)} J. After the rough patch the block has {E:g} − {W:g} = {E - W:g} J.", **PHY)
    n = (E / W)
    passes = math.floor(n)
    if not 1 <= passes <= 6 or n - passes < 0.12 or n - passes > 0.88:
        raise Degenerate
    return num(rng, f"A spring (k = {k:,} N/m) compressed by {x:g} m launches a {m:g} kg block along a level track. The block comes to a rough patch {L:g} m long, where the coefficient of kinetic friction is {mu:g}. Past the patch is a frictionless ramp. The ramp and the spring each send the block back toward the patch without taking any of its energy. How many times does it cross the whole patch before it stops?{G10}", passes,
               [(passes + 1, None), (passes - 1 if passes > 1 else None, None), (math.floor(n / 2) if passes > 3 else None, "Friction acts on the way back as well, and each crossing counts."), (math.floor(2 * n), "The energy of the spring is ½kx², not kx²."), (passes + 2, None), (passes + 3, None), (passes - 2 if passes > 2 else None, None)],
               f"The block starts with ½({k:,})({x:g})² = {E:g} J and loses {W:g} J in each crossing, in either direction. {E:g} ÷ {W:g} = {n:.2f}, so it makes {passes} whole crossing{'s' if passes > 1 else ''} and stops during the next.", None, lambda v: f"{v:.0f}", gap=0.0, check=lambda v: f"{v:.0f} crossing{'s' if round(v) != 1 else ''} would take {v:.0f} × {W:g} = {n3(v * W)} J. The spring holds " + (f"only {E:g} J." if v > n else f"{E:g} J, enough for another crossing."), **PHY)


def loop_the_loop(rng, d):
    r = rng.choice([4, 5, 6, 8, 10, 12])
    n = rng.choice([0, 0.5, 1, 2, 3])                       # force of the track at the top, in multiples of the weight
    h = 2 * r + (n + 1) * r / 2
    ask_n = n > 0 and rng.random() < 0.5
    if not ask_n:
        what = "just barely stays on the track at the top of the loop" if n == 0 else f"is pressed against the track at the top of the loop with a force equal to {'its weight' if n == 1 else 'half its weight' if n == 0.5 else f'{n} times its weight'}"
        return num(rng, f"A small cart starts from rest on a frictionless track, runs down, and goes around the inside of a vertical loop of radius {r} m. From what height above the bottom of the loop must it start so that it {what}?", h,
                   [(2 * r, "Started from the height of the top, it would arrive there with no speed and fall."), (2 * r + (n + 1) * r, "½mv² = mgh, so a speed v needs a height of v²/(2g)."), (2.5 * r if n else 3 * r, "At the top the weight and the push of the track together supply mv²/r." if n else "At the top the weight alone supplies mv²/r, so v² = gr."), ((n + 1) * r / 2, "That is the height above the top of the loop."), (r + (n + 1) * r / 2, "The top of the loop is 2r above the bottom."), (2 * r + abs(n - 1) * r / 2 if n not in (0, 1) else None, "The track pushes down at the top, in the same direction as the weight."), (h + r, None)],
                   f"At the top, " + (f"mg = mv²/r" if n == 0 else f"mg + {n:g}mg = mv²/r").replace("1mg", "mg") + f", so v² = {'' if n == 0 else f'{n + 1:g}'}gr. From energy, h = 2r + v²/(2g) = 2r + {'' if n == 1 else f'{(n + 1) / 2:g}'}r = {h:g} m.", None, u("m"), check=lambda v: f"From {n3(v)} m, v² at the top would be 2g({n3(v)} − {2 * r}) = {n3(2 * (v - 2 * r) / r)}gr. The cart needs {'' if n == 0 else f'{n + 1:g}'}gr there.", **PHY)
    f = lambda v: "Equal to its weight" if v == 1 else "Half its weight" if v == 0.5 else f"{dec(v, 1)} times its weight"
    return num(rng, f"A small cart starts from rest {h:g} m above the bottom of a frictionless track and goes around the inside of a vertical loop of radius {r} m. With what force does the track push on it at the top of the loop?", n,
               [(n + 1, "The weight supplies part of the centripetal force."), (n + 2, "At the top the weight and the push of the track point the same way: N + mg = mv²/r."), (2 * h / r - 1, "The cart is 2r above the bottom at the top of the loop, so part of its energy is still potential."), ((n + 1) / 2 if (n + 1) / 2 != n else None, "mv²/r is twice the kinetic energy divided by r."), (n / 2, None), (2 * n, None), (n + 6, "That is the push at the bottom of the loop.")],
               f"From the start to the top the cart drops {h:g} − {2 * r} = {h - 2 * r:g} m, so v² = 2g({h - 2 * r:g}) and mv²/r = {2 * (h - 2 * r) / r:g}mg. The weight supplies mg of that, and the track the other {'' if n == 1 else f'{n:g}'}mg.", None, f, check=lambda v: f"That push and the weight would add up to {n3(v + 1)}mg. After a drop of {h - 2 * r:g} m, mv²/r at the top is {2 * (h - 2 * r) / r:g}mg.", **PHY)


def valley_with_rough_floor(rng, d):
    mu, L, H = rng.choice([0.1, 0.2, 0.25, 0.3, 0.4, 0.5]), rng.choice([2, 3, 4, 5]), rng.choice([1, 1.2, 1.5, 1.8, 2, 2.4, 3])
    D = H / mu
    n = D / L
    if abs(D * 10 - round(D * 10)) > 1e-9 or not 1.2 < n < 6 or abs(n - round(n)) < 0.08:
        raise Degenerate
    k = math.floor(n + 1e-9)
    rest = D - k * L
    pos = rest if k % 2 == 0 else L - rest                  # from the left end, entering from the left
    text = f"Two frictionless ramps curve down to a level floor {L} m long that lies between them. The coefficient of kinetic friction on the floor is {mu:g}. A block is let go from rest {H:g} m up on the left ramp and slides back and forth."
    if rng.random() < 0.4:
        return num(rng, f"{text} What total distance does it slide on the rough floor before it stops for good?", D,
                   [(L, "It has energy left after one crossing."), (H * mu, "Divide by the coefficient of friction; do not multiply."), (D + H, "Only the floor is rough."), (L * k, f"After {k} crossing{'s' if k > 1 else ''} it still has some energy, enough for part of another."), (L * (k + 1), f"Its energy runs out partway through crossing {k + 1}, not at the end of it."), (D / 2, None), (D * 1.5, None)],
                   f"All of the energy goes to friction on the floor: mgh = μmgd, so d = {H:g} ÷ {mu:g} = {D:g} m. The mass and the length of the floor do not matter.", None, u("m"), check=lambda v: f"Sliding {n3(v)} m takes μgd = {n3(mu * 10 * v)} J from each kilogram. The drop of {H:g} m gives each kilogram {n3(10 * H)} J.", **PHY)
    if abs(pos - L / 2) < 0.15 or pos < 0.2:
        raise Degenerate
    return num(rng, f"{text} How far from the left end of the floor does it stop for good?", pos,
               [(L - pos, f"It makes {k} whole crossing{'s' if k > 1 else ''} first, so it is moving {'left' if k % 2 else 'right'} on the last one."), (D, "That is the total distance it slides on the floor."), (L / 2, "Nothing brings it to the middle; it stops when its energy is gone."), (H, "That is the height it started from."), (H * mu, "Set mgh equal to μmgd to find the total distance."), (L, "It stops partway across the floor, not at the end."), (pos + 0.8 if pos + 0.8 < L else None, None)],
               f"mgh = μmgd gives a total of d = {H:g} ÷ {mu:g} = {D:g} m on the floor. That is {k} crossing{'s' if k > 1 else ''} of {L} m and {rest:.3g} m more, sliding {'left' if k % 2 else 'right'}: {pos:.3g} m from the left end.", None, u("m"), est=140, check=lambda v: f"After {k} whole crossing{'s' if k > 1 else ''} the block starts from the {'right' if k % 2 else 'left'} end. Stopping there would mean {n3(k * L + (L - v if k % 2 else v))} m in all, not {D:g} m.", **PHY)


def falling_block_pulls(rng, d):
    m1, m2, mu, h = rng.choice([2, 3, 4, 5, 6]), rng.choice([2, 3, 4, 5, 6]), rng.choice([0, 0.1, 0.2, 0.25, 0.3, 0.5]), rng.choice([0.5, 0.8, 1, 1.2, 1.5, 2, 2.5])
    E = m2 * 10 * h - mu * m1 * 10 * h
    v2 = 2 * E / (m1 + m2)
    if E <= 0 or mu == 0 or m1 == m2:
        raise Degenerate
    v = math.sqrt(v2)
    return num(rng, f"A {m1} kg block on a level table is joined by a light string, over a light pulley, to a {m2} kg block that hangs over the edge. The coefficient of kinetic friction on the table is {mu:g}. The blocks are let go from rest. How fast are they moving after the hanging block has fallen {h:g} m?{G10}", v,
               [(math.sqrt(20 * h), "That is free fall. The hanging block has to pull the other one along."), (math.sqrt(2 * m2 * 10 * h / (m1 + m2)), "That leaves out the energy lost to friction on the table."), (math.sqrt(2 * E / m2), "Both blocks gain kinetic energy."), (math.sqrt(2 * E / m1), "Both blocks gain kinetic energy."), (math.sqrt(E / (m1 + m2)), "Kinetic energy is ½mv²."), (v2, "That is the square of the speed."), (math.sqrt(2 * (m2 * 10 * h + mu * m1 * 10 * h) / (m1 + m2)), "Friction takes energy away.")],
               f"The hanging block loses {m2}(10)({h:g}) = {m2 * 10 * h:g} J, and friction takes {mu:g}({m1})(10)({h:g}) = {mu * m1 * 10 * h:g} J. The other {E:g} J is ½({m1} + {m2})v², so v = {sf(v, 2)} m/s.", None, u("m/s", 2), gap=0.04, **PHY)


def drop_on_spring(rng, d):
    m, h, x = rng.choice([0.5, 1, 2, 3, 4, 5]), rng.choice([0.3, 0.4, 0.5, 0.6, 0.8, 0.9, 1.1, 1.4]), rng.choice([0.1, 0.2, 0.4, 0.5])
    k = 2 * m * 10 * (h + x) / x ** 2
    if abs(k - round(k)) > 1e-6 or k > 4000:
        raise Degenerate
    f = u("N/m")
    return num(rng, f"A {m:g} kg ball is dropped from rest {h:g} m above the top of a vertical spring and presses it down by {x:g} m at most. What is the spring constant? Ignore air resistance and the mass of the spring.{G10}", k,
               [(2 * m * 10 * h / x ** 2, "The ball goes on losing height while it presses the spring down."), (m * 10 / x, "At its lowest point the ball is not in balance; the spring pushes harder than its weight."), (m * 10 * (h + x) / x ** 2, "The spring stores ½kx²."), (2 * m * 10 * (h + x) / x, "The spring stores ½kx²: divide by x squared."), (2 * m * 10 * x / x ** 2, "The ball also fell before it met the spring."), (k * 1.5, None), (2 * m * 10 * abs(h - x) / x ** 2 if abs(h - x) > 0.05 else None, "The ball falls h and then x more.")],
               f"From the start to the lowest point the ball falls {h:g} + {x:g} = {h + x:g} m and is at rest at both ends. {m:g}(10)({h + x:g}) = ½k({x:g})², so k = {k:,.0f} N/m.", None, f, check=lambda v: f"A spring of {f(v)} pressed down {x:g} m would store {n3(v * x * x / 2)} J. The ball loses {n3(m * 10 * (h + x))} J of potential energy.", **PHY)


# ------------------------------------------------------------------- momentum

def stream_of_balls(rng, d):
    m, n, v = rng.choice([0.05, 0.1, 0.2, 0.25]), rng.choice([4, 5, 8, 10, 20]), rng.choice([10, 12, 15, 20])
    e = rng.choice([0, 0.5, 0.75, 1])
    w = v * e
    Fv = n * m * (v + w)
    end = "and stick to it" if e == 0 else f"and bounce straight back at {w:g} m/s"
    return num(rng, f"Each second, {n} balls of clay or rubber, {m:g} kg each, hit a wall at {v} m/s {end}. What is the average force on the wall?".replace("balls of clay or rubber", "balls of clay" if e == 0 else "rubber balls"), Fv,
               [(n * m * v if e else 2 * n * m * v, "The balls bounce back, so their momentum changes by more than mv." if e else "The balls do not bounce, so the momentum of each changes by mv, not 2mv."), (m * (v + w), "That is the change in momentum of one ball."), (n * m * (v - w) if 0 < e < 1 else None, "The velocity reverses, so the two speeds add."), (n * m * v * v / 2, "That is the energy that arrives each second."), (2 * n * m * v if 0 < e < 1 else None, "That would need the balls to bounce back at their full speed."), (Fv * 1.5, None), (Fv / 2 if e != 1 else None, None), (n * m * 10, "That is the weight of the balls.")],
               f"The momentum of each ball changes by {m:g}({v}{f' + {w:g}' if e else ''}) = {m * (v + w):g} kg·m/s. With {n} balls each second, the wall takes {Fv:g} N on average.", None, u("N"), check=lambda w_: f"{n3(w_)} N for one second is an impulse of {n3(w_)} kg·m/s. The momentum of {n} balls changes by {n} × {n3(m * (v + w))} = {n3(Fv)} kg·m/s.", **PHY)


def walk_on_raft(rng, d):
    m, M, L = rng.choice([40, 50, 60, 80]), rng.choice([80, 100, 120, 150, 160, 200, 240]), rng.choice([3, 4, 5, 6, 7])
    if M <= m:
        raise Degenerate
    x, X = M * L / (m + M), m * L / (m + M)
    if abs(x * 10 - round(x * 10)) > 1e-9:
        raise Degenerate
    raft = rng.random() < 0.5
    ans = X if raft else x
    return num(rng, f"A {m} kg swimmer stands at one end of a {M} kg raft that floats at rest, {L} m long. They walk to the other end. Friction with the water is negligible. How far does {'the raft' if raft else 'the swimmer'} move relative to the shore?", ans,
               [(x if raft else X, f"That is how far the {'swimmer' if raft else 'raft'} moves."), (L, "The raft moves the other way while the swimmer walks." if not raft else "That is the distance the swimmer walks along the raft."), (m * L / M, f"That has the swimmer move {L} m relative to the shore. {L} m is the distance along the raft, which moves the other way."), (L / 2, "The two distances are in the inverse ratio of the masses."), (abs(x - X), "The two distances add up to the length of the raft."), (L - m * L / M, f"That has the raft move {n3(m * L / M)} m, as if the swimmer moved the whole {L} m relative to the shore."), (L + X, "The raft moves the other way, which makes the swimmer's distance shorter.")],
               f"The center of mass stays where it is: {m}x = {M}X, and x + X = {L}. So the swimmer moves {x:g} m one way and the raft {X:g} m the other.", None, u("m"), gap=0.06, **PHY)


def triangle_pulse(rng, d):
    m, v1, v2 = rng.choice([0.1, 0.15, 0.2, 0.4, 0.5]), rng.choice([10, 15, 20, 30]), rng.choice([10, 20, 25, 30, 40])
    ms = rng.choice([4, 5, 8, 10, 20])
    dp = m * (v1 + v2)
    F_ = 2 * dp / (ms / 1000)
    if F_ != round(F_, 0) or F_ > 12000:
        raise Degenerate
    f = u("N")
    return num(rng, f"A {m:g} kg ball arrives at {v1} m/s, is struck by a bat, and goes back the way it came at {v2} m/s. The bat touches it for {ms} ms. The force rises in a straight line from zero to a peak and falls in a straight line to zero. What is the peak force?", F_,
               [(F_ / 2, "That is the average force. The area of the triangle is half of the peak times the time."), (2 * m * abs(v2 - v1) / (ms / 1000), "The ball reverses direction, so the two speeds add."), (2 * m * v2 / (ms / 1000), "The ball was moving the other way at first."), (F_ * 2, "The area under a triangle is ½ × base × height."), (m * abs(v2 - v1) / (ms / 1000), "The ball reverses direction, and that is only an average force."), (m * v2 / (ms / 1000), "The ball was moving the other way at first, and that is only an average force."), (F_ * 1.5, None)],
               f"The momentum changes by {m:g}({v1} + {v2}) = {dp:g} kg·m/s. That is the area of the triangle: ½ × F × {ms / 1000:g} s, so F = {F_:,.0f} N.", None, f, check=lambda v: f"With a peak of {f(v)}, the impulse would be ½ × {f(v).replace(' N', '')} × {ms / 1000:g} = {n3(v * ms / 2000)} N·s. The momentum changes by {dp:g} kg·m/s.", **PHY)


def swinging_block(rng, d):
    m, k = rng.choice([0.01, 0.02, 0.05]), rng.choice([19, 39, 49, 99, 9])
    M = m * k
    h = rng.choice([0.05, 0.2, 0.45, 0.8])
    V = math.sqrt(20 * h)
    v = V * (k + 1)
    if v > 450:
        raise Degenerate
    if rng.random() < 0.6:
        return num(rng, f"A {m:g} kg pellet is shot into a {M:.3g} kg block of wood that hangs at rest from strings. The pellet stays in the block, which swings up until it is {h:g} m higher. How fast was the pellet moving before it hit?{G10}", v,
                   [(V, "That is the speed of the block and pellet just after the hit."), (math.sqrt((k + 1) * 20 * h), "Kinetic energy is not conserved in the hit; momentum is."), (V * k if k < 15 else None, "The pellet moves with the block after the hit, so the mass is the sum of the two."), (v / 2, None), (v * 1.41421, None), (v * 2, None)],
                   f"After the hit, energy is conserved: V = √(2 × 10 × {h:g}) = {V:g} m/s. In the hit, momentum is: {m:g}v = {m * (k + 1):.3g}({V:g}), so v = {v:g} m/s.", None, u("m/s"), check=lambda w: f"At {n3(w)} m/s, the pellet would set the block moving at {n3(w / (k + 1))} m/s, and it would rise {n3((w / (k + 1)) ** 2 / 20)} m, not {h:g} m.", **PHY)
    f = lambda x: f"{x:.0f}%" if x == int(x) else f"{x:.1f}%"
    a = 100 * k / (k + 1)
    return num(rng, f"A {m:g} kg pellet is shot into a {M:.3g} kg block of wood that hangs at rest from strings, and stays in it. What percent of the pellet's kinetic energy becomes thermal energy and sound in the hit?", a,
               [(100 / (k + 1), "That is the share that is left as kinetic energy."), (100 * (1 - 1 / (k + 1) ** 2) if k < 15 else None, "The mass that moves afterward is larger, so the share that is left is m/(M + m), not its square."), (50, None), (100 / (k + 1) ** 2 if k < 15 else None, "That is the square of the share that is left as kinetic energy."), (100, "The block swings, so some kinetic energy is left."), (a * 0.8, None), (a * 0.6, None)],
               f"mv = (M + m)V, so V = v/{k + 1}. The kinetic energy left is ½({k + 1}m)(v/{k + 1})² = (1/{k + 1})(½mv²), which is {f(100 / (k + 1))}. The other {f(a)} is lost.", None, f, gap=0.008, check=lambda w: f"That would leave {f(round(100 - w, 1))} of the kinetic energy. With V = v/{k + 1}, the pellet and block keep ½({k + 1}m)(v/{k + 1})², or {f(100 / (k + 1))}.", **PHY)


def slide_after_crash(rng, d):
    m1, m2 = rng.choice([1000, 1200, 1500, 2000]), rng.choice([1000, 1500, 2000, 3000, 500])
    mu, x = rng.choice([(0.4, 2), (0.5, 10), (0.4, 8), (0.2, 4), (0.8, 4), (0.5, 2.5), (0.6, 3), (0.8, 9), (0.5, 3.6), (0.4, 4.5), (0.2, 9)])
    V = math.sqrt(20 * mu * x)
    if abs(V - round(V)) > 1e-9:
        raise Degenerate
    v = V * (m1 + m2) / m1
    if abs(v * 10 - round(v * 10)) > 1e-9:
        raise Degenerate
    return num(rng, f"A {m1:,} kg car runs into the back of a {m2:,} kg car that is stopped. They lock together and slide {x:g} m before they come to rest. The coefficient of kinetic friction between tires and road is {mu:g}. How fast was the first car moving just before the crash?{G10}", v,
               [(V, "That is the speed of the two together just after the crash."), (math.sqrt((m1 + m2) / m1) * V, "Kinetic energy is not conserved when the cars lock together; momentum is."), (V * m2 / m1 if m1 != m2 else None, "Both cars move after the crash, so use the total mass."), (V * (m1 + m2) / m2 if m1 != m2 else None, "Only the first car had momentum before the crash."), (1.5 * V, None), (3 * V, None), (V * V, "Take the square root: V² = 2μgd."), (v / 1.41421, None), (v * 1.4, None)],
               f"Friction stops the two cars: V² = 2μgd = 2({mu:g})(10)({x:g}) = {V * V:g}, so V = {V:g} m/s. Momentum in the crash: {m1:,}v = {m1 + m2:,}({V:g}), so v = {v:g} m/s.", None, u("m/s"), check=lambda w: f"At {n3(w)} m/s, the first car would set the pair moving at {n3(w * m1 / (m1 + m2))} m/s, and they would slide {n3((w * m1 / (m1 + m2)) ** 2 / 20 / mu)} m, not {x:g} m.", **PHY)


def corner_crash(rng, d):
    """Perpendicular velocities, so each component is one equation in one unknown."""
    m1, m2 = rng.choice([1000, 1500, 2000]), rng.choice([1000, 1500, 2000, 3000])
    v1 = rng.choice([8, 10, 12, 15, 16, 18, 20, 24])
    ratio = rng.choice([(1, 1, "at 45° to both roads"), (4, 3, "with 4 m of travel north for every 3 m east"), (3, 4, "with 3 m of travel north for every 4 m east"), (2, 1, "with 2 m of travel north for every 1 m east"), (1, 2, "with 1 m of travel north for every 2 m east")])
    n, e, words_ = ratio
    v2 = m1 * v1 * n / e / m2
    if abs(v2 - round(v2)) > 1e-9 or not 4 <= v2 <= 28:
        raise Degenerate
    return num(rng, f"A {m1:,} kg car going east at {v1} m/s and a {m2:,} kg truck going north collide at a crossing and lock together. They slide off {words_}. How fast was the truck moving?", v2,
               [(v1 * n / e if m1 != m2 else None, "The momenta are in that ratio, not the speeds."), (m1 * v1 * e / n / m2 if n != e else None, "The ratio is upside down: north is the truck's direction."), (m2 * v1 * n / e / m1 if m1 != m2 else None, "The heavier vehicle needs less speed for the same momentum."), (v1, "Equal speeds do not give equal momenta here." if m1 != m2 else "Equal speeds would send them off at 45°."), (m1 * v1 / (m1 + m2), "That is the eastward velocity after the crash."), (v2 * 1.41421, None), (v2 / 2, None), (v2 * 1.7, None)],
               f"The car brings all of the eastward momentum, {m1 * v1:,} kg·m/s, and the truck all of the northward. After the crash they are in the ratio {n} to {e}, so {m2:,}v = {m1 * v1 * n / e:,.0f} and v = {v2:g} m/s.", None, u("m/s"), gap=0.06, check=lambda w: f"At {n3(w)} m/s the truck would bring {n3(m2 * w)} kg·m/s northward, against {m1 * v1:,} eastward: {n3(m2 * w / m1 / v1)} m of travel north for every 1 m east, not {n3(n / e)}.", **PHY)


def bounce_back(rng, d):
    from fractions import Fraction as Fr
    v = 6
    va, vb = rng.choice([(1, 1), (2, 2), (2, 4), (1, 3), (1, 5), (3, 3), (2, 1), (3, 1), (4, 1), (1, 2), (4, 2), (3, 2)])
    k = Fr(v + va, vb)                                      # mB/mA
    before, after = Fr(v * v), Fr(va * va) + k * vb * vb
    if after > before or k == 1 or k.denominator not in (1, 2, 5):       # a ratio that a short decimal gives exactly
        raise Degenerate
    el = after == before
    s_ = rng.choice([1, 2])
    bad = Fr(v - va, vb)
    if bad == k or bad <= 0:
        raise Degenerate
    lab = lambda r: f"B has {dec(float(r), 1) if r.denominator in (1, 2, 5, 10) else r} times the mass of A" if r != 1 else "B has the same mass as A"
    return grid(rng, f"Cart A moves at {v * s_} m/s toward Cart B, which is at rest on a level track with no friction. After they collide, A moves back at {va * s_} m/s and B forward at {vb * s_} m/s. What do these speeds show?",
                (lab(k), lab(bad)), ("the collision is elastic" if el else "the collision is not elastic", "the collision is not elastic" if el else "the collision is elastic"),
                "Cart A reverses, so its momentum changes by the sum of its two speeds times its mass.", f"Compare the kinetic energies, in units of ½m(A): {before * s_ * s_} before and {dec(float(after * s_ * s_), 1)} after.",
                f"Momentum: m({v * s_}) = −m({va * s_}) + M({vb * s_}), so M = {dec(float(k), 2)}m. Kinetic energy, in units of ½m: {before * s_ * s_} before, {va * s_}² + {dec(float(k), 2)}({vb * s_})² = {dec(float(after * s_ * s_), 1)} after. {'It is conserved.' if el else 'Some of it is lost.'}", join=", and ", est=140, **PHY)


# ------------------------------------------------------------------- torque and rotation

def walking_the_plank(rng, d):
    M, L, over = rng.choice([20, 30, 40, 50, 60]), rng.choice([4, 5, 6, 8]), rng.choice([1, 1.5, 2, 2.5, 3])
    m = rng.choice([40, 50, 60, 80])
    arm = L / 2 - over
    x = M * arm / m
    if arm <= 0.2 or x >= over - 0.1 or abs(x * 100 - round(x * 100)) > 1e-7 or x < 0.15:
        raise Degenerate
    return num(rng, f"A uniform plank of {M} kg and length {L} m lies on a flat roof with {over:g} m of it sticking out over the edge. How far past the edge can a {m} kg person walk before the plank tips?", x,
               [(over, "The plank tips before the person reaches its end."), (M * (L / 2) / m if M * (L / 2) / m < over + 1.5 else None, "The weight of the plank acts at its middle, and its lever arm is measured from the edge of the roof."), (M * (L - over) / m if M * (L - over) / m < 9 else None, "The weight of the plank acts at its middle, not at its far end."), (arm, "That would hold for a person with the same mass as the plank."), (m * arm / M, "The heavier the person, the shorter the distance: the ratio is upside down."), (x / 2, None), (x * 1.5, None)],
               f"The plank turns about the edge of the roof. Its middle is {L / 2:g} − {over:g} = {arm:g} m back from the edge. At the point of tipping, {M}g({arm:g}) = {m}gx, so x = {x:g} m.", None, u("m"), check=lambda v: f"At {n3(v)} m, the person's torque about the edge would be {m}g({n3(v)}) = {n3(m * v)}g and the plank's {M}g({arm:g}) = {n3(M * arm)}g. " + ("The plank would have tipped already." if v > x else "The plank would not tip yet."), **PHY)


def where_they_stand(rng, d):
    L, M, m = rng.choice([4, 5, 6, 8, 10]), rng.choice([20, 40, 60]), rng.choice([40, 50, 60, 80])
    x = rng.choice([v / 2 for v in range(2, 2 * L - 1)])
    R = (M * 10 * L / 2 + m * 10 * x) / L
    if abs(x - L / 2) < 0.4 or R != round(R):
        raise Degenerate
    near = rng.random() < 0.5
    ans = x if near else L - x
    on = lambda v: v if 0 <= v <= L else None                # an answer must lie on the plank
    return num(rng, f"A uniform {M} kg plank {L} m long rests on a scale at each end. A {m} kg person stands on it, and the scale at the right end reads {R:.0f} N. How far is the person from the {'left' if near else 'right'} end?{G10}", ans,
               [(L - ans, f"That is the distance from the {'right' if near else 'left'} end."), (on(R * L / (m * 10) if near else L - R * L / (m * 10)), "The plank's own weight is part of the reading."), ((R - M * 10) * L / (m * 10) if near and R > M * 10 else None, "The right scale holds up half of the plank, not all of it."), (L / 2, "In the middle the two scales would read the same."), (on(R * L / ((M + m) * 10) if near else L - R * L / ((M + m) * 10)), "The plank's weight acts at its middle, not where the person stands."), (ans / 2, None), (ans + 0.8 if ans + 0.8 < L else None, None)],
               f"About the left end: {R:.0f}({L}) = {M * 10}({L / 2:g}) + {m * 10}x, so x = {x:g} m from the left end" + ("." if near else f", which is {L - x:g} m from the right."), None, u("m"), gap=0.06, check=lambda v: f"With the person {n3(v)} m from the {'left' if near else 'right'} end, the right scale would read {n3(M * 5 + m * 10 * (v if near else L - v) / L)} N, not {R:.0f} N.", **PHY)


def cable_and_beam(rng, d):
    t = rng.choice([(37, 3, 4, 5), (53, 4, 3, 5), (30, 1, None, 2)])
    deg, s_ = t[0], t[1] / t[3]
    W = rng.choice([100, 120, 200, 240, 300])
    w = rng.choice([0, 60, 90, 120, 150, 180, 240, 300])
    frac = rng.choice([(1, 1, "at the far end"), (1, 2, "at the middle"), (3, 4, "three fourths of the way out")])
    T = (W / 2 + w * frac[0] / frac[1]) / s_
    if w == 0 or T != round(T):
        raise Degenerate
    c = frac[0] / frac[1]
    return num(rng, f"A uniform beam that weighs {W} N is hinged to a wall and held level by a cable from its far end to the wall above. The cable makes an angle of {deg}° with the beam. A sign that weighs {w} N hangs from the beam {frac[2]}. What is the tension in the cable? (sin {deg}° = {s_:g})", T,
               [((W + w) / s_ if abs(W + w - W / 2 - w * c) > 1 else None, None), (W / 2 + w * c, "Only the vertical part of the tension, T sin θ, turns the beam."), ((W + w * c) / s_, "The weight of the beam acts at its middle, so its lever arm is half of the length."), ((W / 2 + w * c) * s_, "Divide by the sine; only part of the tension is vertical."), ((W / 2 + w) / s_ if c != 1 else (W / 2) / s_, f"The sign's lever arm is measured to where it hangs." if c != 1 else "The sign pulls the beam down as well."), (W / 2 / s_, "The sign pulls the beam down as well."), (T * 1.3, None)],
               f"About the hinge, with L the length of the beam: T({s_:g})L = {W}(L/2) + {w}({'' if c == 1 else f'{c:g}'}L). The length cancels: T = {W / 2 + w * c:g} ÷ {s_:g} = {T:,.0f} N.", None, u("N"), check=lambda v: f"A tension of {n3(v)} N would pull the far end up with {n3(v * s_)} N. Balancing the beam and the sign takes {n3(W / 2 + w * c)} N there.", **PHY)


def heavy_pulley(rng, d):
    m1, m2, M = rng.choice([1, 2, 3, 4, 5]), rng.choice([2, 3, 4, 5, 6, 7, 8]), rng.choice([2, 4, 6, 8])
    if m2 <= m1:
        raise Degenerate
    a = (m2 - m1) * 10 / (m1 + m2 + M / 2)
    if abs(a * 10 - round(a * 10)) > 1e-9:
        raise Degenerate
    if rng.random() < 0.55:
        return num(rng, f"Blocks of {m1} kg and {m2} kg hang from a light string over a pulley, a uniform disk of {M} kg (I = ½MR²) that turns freely. The string does not slip. What is the size of the blocks' acceleration?{G10}", a,
                   [((m2 - m1) * 10 / (m1 + m2), "That leaves out the pulley, which has to be set turning."), ((m2 - m1) * 10 / (m1 + m2 + M), "The disk counts as half of its mass, because I = ½MR²."), ((m2 - m1) * 10 / (M / 2 + m2), "Both blocks accelerate."), (m2 * 10 / (m1 + m2 + M / 2), "The lighter block pulls back on the string."), (10 * (m2 - m1) / m2, None), (a * 1.6, None), (a / 2, None)],
                   f"The net pull is ({m2} − {m1})(10) = {(m2 - m1) * 10} N. It accelerates both blocks and turns the disk, which acts like an extra ½({M}) = {M / 2:g} kg: a = {(m2 - m1) * 10} ÷ {m1 + m2 + M / 2:g} = {a:g} m/s².", None, u("m/s²"), check=lambda v: f"At {n3(v)} m/s², the blocks and the disk would need a net pull of ({m1} + {m2} + {M / 2:g})({n3(v)}) = {n3((m1 + m2 + M / 2) * v)} N. The weights differ by {(m2 - m1) * 10} N.", **PHY)
    T1, T2 = m1 * (10 + a), m2 * (10 - a)
    dT = T2 - T1
    return num(rng, f"Blocks of {m1} kg and {m2} kg hang from a light string over a pulley, a uniform disk of {M} kg (I = ½MR²) that turns freely. The string does not slip, and the blocks accelerate at {a:g} m/s². By how much do the tensions in the two parts of the string differ?{G10}", dT,
               [(0.001, "That would hold for a pulley with no mass. A net torque is needed to turn this one."), ((m2 - m1) * 10, "That is the difference between the weights. The blocks accelerate, so the tensions are not equal to the weights."), (M * a, "The disk has I = ½MR², which gives half of that."), (M * 10 / 2, "The pulley turns with the blocks' acceleration, not with g."), (T2, "That is one of the two tensions."), (T1, "That is one of the two tensions."), (dT * 1.5, None)],
               f"The difference turns the pulley: (T₂ − T₁)R = ½({M})R²(a/R), so T₂ − T₁ = ½({M})({a:g}) = {dT:g} N. Check: {m2}(10 − {a:g}) − {m1}(10 + {a:g}) = {dT:g} N.", None, lambda v: "0 N" if v < 0.01 else u("N")(v), check=lambda v: f"A difference of {n3(v)} N would speed the rim of the disk up at {n3(v)} ÷ {M / 2:g} = {n3(v / (M / 2))} m/s², but the string speeds up at {a:g} m/s².", **PHY)


def falling_rod(rng, d):
    L, M, m = rng.choice([1, 1.5, 2, 3]), rng.choice([3, 6, 9, 12]), rng.choice([1, 2, 3, 4])
    I = M * L * L / 3 + m * L * L
    tau = M * 10 * L / 2 + m * 10 * L
    al = tau / I
    if abs(al * 10 - round(al * 10)) > 1e-6:
        raise Degenerate
    return num(rng, f"A uniform rod, {M} kg and {L:g} m long, turns freely about a pivot at one end (I = ⅓ML²). A {m} kg ball is fixed to the other end. The rod is held level and let go. What is its angular acceleration at that moment?{G10}", al,
               [((M * 10 * L + m * 10 * L) / I, "The weight of the rod acts at its middle."), (tau / (M * L * L / 3), "The ball adds rotational inertia, mL²."), (tau / ((M + m) * L * L), "The rod's mass is spread along its length, so its rotational inertia is ⅓ML²."), (tau / ((M + m) * L * L / 3), "All of the ball's mass is at the far end; its rotational inertia is mL²."), (M * 10 * L / 2 / I, "The weight of the ball exerts a torque too."), (tau / (M * L * L / 12 + m * L * L), "That is the rotational inertia of a rod about its center."), (al * L, "That is the acceleration of the ball, in m/s².") if L != 1 else (al * 1.4, None), (al / 2, None)],
               f"Torque: {M * 10}({L / 2:g}) + {m * 10}({L:g}) = {tau:g} N·m. Rotational inertia: ⅓({M})({L:g})² + {m}({L:g})² = {I:g} kg·m². α = {tau:g} ÷ {I:g} = {al:g} rad/s².", None, u("rad/s²"), gap=0.06, check=lambda v: f"{n3(v)} rad/s² would take a torque of {I:g} × {n3(v)} = {n3(I * v)} N·m. The two weights supply {tau:g} N·m.", **PHY)


def spool_experiment(rng, d):
    m, r = rng.choice([0.5, 1, 2]), rng.choice([0.1, 0.2, 0.25, 0.5])
    a = rng.choice([1, 2, 2.5, 4, 5])
    t = rng.choice([1, 2, 0.5])
    h = 0.5 * a * t * t
    I = m * r * r * (10 / a - 1)
    f = lambda v: f"{sf(v, 3).rstrip('0').rstrip('.')} kg·m²"
    if h < 0.4 or h > 5:
        raise Degenerate
    if rng.random() < 0.6:
        return num(rng, f"To find the rotational inertia of a wheel, students wind a light string around its rim, of radius {r:g} m, and hang a {m:g} kg mass from it. Let go from rest, the mass falls {h:g} m in {t:g} s. Friction in the axle is negligible. What is the rotational inertia of the wheel?{G10}", I,
                   [(m * r * r * 10 / a, "The tension is less than the weight, because the mass speeds up downward."), (m * r * r, None), (m * r * (10 - a) / a, "α = a/r, which brings in a second factor of r."), (m * r * r * (10 / a + 1), "The mass speeds up downward, so T = m(g − a)."), (m * (10 - a) * r, "That is the torque on the wheel; divide by its angular acceleration."), (m * r * r * a / 10, "The slower the fall, the larger the rotational inertia."), (I * 2, None), (I / 2, None)],
                   f"h = ½at² gives a = {a:g} m/s². The tension is {m:g}(10 − {a:g}) = {m * (10 - a):g} N. Its torque, {m * (10 - a) * r:g} N·m, gives the wheel α = a/r = {a / r:g} rad/s², so I = {m * (10 - a) * r:g} ÷ {a / r:g} = {f(I)}.", None, f, gap=0.04, est=140, check=lambda v: f"With {f(v)}, a = g ÷ (1 + I/(mr²)) would be {n3(10 / (1 + v / m / r / r))} m/s², and the mass would fall {n3(5 / (1 + v / m / r / r) * t * t)} m in {t:g} s, not {h:g} m.", **PHY)
    tab = [("The string slipped a little on the rim as the mass fell", -1, "The mass falls faster than the rim turns, so the wheel seems easier to turn than it is."), ("The axle had some friction, which the students did not know about", 1, "Friction slows the wheel, which makes it seem harder to turn than it is."), ("The stopwatch was started a moment before the mass was let go", 1, "The time recorded is too long, so the acceleration comes out too small."), ("The stopwatch was stopped a moment before the mass reached the floor", -1, "The time recorded is too short, so the acceleration comes out too large."),
           ("The mass was given a small downward push when it was let go", -1, "The mass falls in less time than from rest, so the acceleration comes out too large."), ("The height was read as greater than it was", -1, "The acceleration comes out too large, so the wheel seems easier to turn."), ("The whole experiment was moved to a higher table and the mass fell the same distance", 0, "Only the distance and the time of the fall are used, not the height of the table."), ("The string was much longer than it needed to be, but still light", 0, "The mass of a light string is negligible, whatever its length.")]
    want = rng.choice([1, -1])
    return mistake(rng, "To find the rotational inertia of a wheel, students wind a light string around its rim and hang a mass from it. They time the fall of the mass from rest through a measured distance, find its acceleration, and calculate I = mr²(g/a − 1). "
                        f"Which of these would make their value of I too {'large' if want > 0 else 'small'}?", tab, want, "A smaller acceleration gives a larger I.", outcome={1: "I comes out too large.", -1: "I comes out too small.", 0: "I does not change."}, **PHY)


SHAPE_I = [("a hoop", 1.0, "MR²"), ("a solid disk", 0.5, "½MR²"), ("a solid ball", 0.4, "⅖MR²"), ("a hollow ball", 2 / 3, "⅔MR²")]


def roll_uphill(rng, d):
    (n, b, w) = rng.choice(SHAPE_I)
    v = rng.choice([2, 3, 4, 5, 6, 8, 10])
    h = (1 + b) * v * v / 20
    if abs(h * 100 - round(h * 100)) > 1e-7:
        raise Degenerate
    if rng.random() < 0.5:
        return num(rng, f"{n[0].upper() + n[1:]} (I = {w}) rolls without slipping along level ground at {v} m/s and on up a hill. How high does it rise before it stops?{G10}", h,
                   [(v * v / 20, "That is for a block that slides without friction. Some of the energy here is in the turning."), (b * v * v / 20 if b != 1 else None, "The motion of the center holds energy as well as the turning."), (1.5 * v * v / 20 if b == 1 else None, "That is right for a solid disk. In a hoop, as much energy is in the turning as in the motion of the center."), ((1 + b) * v * v / 10, "Kinetic energy is ½Mv² + ½Iω²."), (v * v / 20 / (1 + b), "The turning adds energy, so it rises higher than a sliding block, not lower."), (h * 1.35, None), (abs(1 - b) * v * v / 20 if b < 0.9 else None, "The two kinds of kinetic energy add up; do not subtract."), (h * 0.8, None), (h / 4, None)],
                   f"Rolling, ω = v/R, so the kinetic energy is ½Mv² + ½({w})(v/R)² = {'' if b == 1 else f'{(1 + b) / 2:.3g}'}Mv². That equals Mgh: h = {'' if b == 1 else f'{(1 + b) / 2:.3g}'}({v})² ÷ 10 = {h:.3g} m. The mass and radius cancel.", None, u("m"), check=lambda w: f"Rising {n3(w)} m takes gh = {n3(10 * w)} J for each kilogram. Rolling at {v} m/s, the object has {n3((1 + b) * v * v / 2)} J for each kilogram.", **PHY)
    others = [o for o in SHAPE_I if o[0] != n]
    H = rng.choice([1.4, 2.1, 2.8, 3, 1.5, 4.2, 5, 3.5])
    vf = math.sqrt(20 * H / (1 + b))
    cap = lambda t: t[0].upper() + t[1:]
    return words(rng, f"An object rolls from rest down a ramp without slipping and drops {H:g} m. At the bottom its center moves at {vf:.2f} m/s. Which of these could it be? (I = MR² for a hoop, ⅔MR² for a hollow ball, ½MR² for a solid disk, ⅖MR² for a solid ball.){G10}", cap(n),
                 [(cap(o), f"With I = {ww} its speed would be √(2gh/(1 + {bb:.2g})) = {math.sqrt(20 * H / (1 + bb)):.2f} m/s.") for o, bb, ww in others],
                 f"With I = βMR², gh = ½v²(1 + β). Here 1 + β = 2(10)({H:g}) ÷ {vf:.2f}² = {1 + b:.2f}, so β = {b:.2f}: {n}.", None, est=130, **PHY)


def masses_on_a_rod(rng, d):
    L = rng.choice([1, 1.2, 1.5, 1.8, 2, 2.4, 3])
    m1, m2 = rng.choice([1, 2, 3, 4]), rng.choice([1, 2, 3, 4])
    s1, s2 = m1 * L / 2 + m2 * L, m1 * L * L / 4 + m2 * L * L
    w2 = 20 * s1 / s2
    v = math.sqrt(w2) * L
    f = lambda x: f"{sf(x, 2)} m/s"
    return num(rng, f"A light rod {L:g} m long turns freely about a pivot at one end. A {m1} kg ball is fixed at its middle and a {m2} kg ball at its far end. The rod is held level and let go. How fast is the ball at the far end moving when the rod hangs straight down?{G10}", v,
               [(math.sqrt(20 * L), "That is a ball falling freely. The two balls share their energy through the rod."), (v / 2, "That is the ball at the middle."), (math.sqrt(w2), "That is the angular speed, in rad/s; multiply by the length of the rod.") if abs(L - 1) > 0.1 else (v * 1.4, None), (math.sqrt(20 * s1 / (m1 + m2)), "The two balls do not move at the same speed."), (math.sqrt(20 * m2 * L * L / s2 * L) if m1 > 1 else None, "The ball at the middle loses height too."), (v * v / 2, "Take the square root."), (math.sqrt(w2 / 2) * L, "Kinetic energy is ½Iω²."), (v * 1.25, None)],
               f"Energy lost: {m1}(10)({L / 2:g}) + {m2}(10)({L:g}) = {10 * s1:g} J. I = {m1}({L / 2:g})² + {m2}({L:g})² = {s2:.4g} kg·m². ½Iω² = {10 * s1:g} gives ω = {math.sqrt(w2):.3g} rad/s, and v = ωL = {f(v)}.", None, f, gap=0.03, est=140, check=lambda w: f"At {f(w)} the two balls would have ½Iω² = {n3(s2 * (w / L) ** 2 / 2)} J of kinetic energy. They lose {10 * s1:g} J of potential energy.", **PHY)


def bucket_and_drum(rng, d):
    m, M, h = rng.choice([1, 2, 3, 4, 5]), rng.choice([2, 4, 6, 8, 10, 12]), rng.choice([0.5, 0.6, 0.8, 0.9, 1, 1.2, 1.25, 1.5, 1.6, 1.8, 2, 2.4, 2.5, 3, 4, 5])
    v2 = 2 * m * 10 * h / (m + M / 2)
    v = math.sqrt(v2)
    if abs(v * 10 - round(v * 10)) > 1e-7:
        raise Degenerate
    if rng.random() < 0.5:
        return num(rng, f"A {m} kg bucket hangs from a rope wound around a solid drum of {M} kg (I = ½MR²) that turns freely. The bucket is let go from rest. How fast is it moving after it has fallen {h:g} m?{G10}", v,
                   [(math.sqrt(20 * h), "That is free fall. The bucket has to set the drum turning."), (math.sqrt(2 * m * 10 * h / (m + M)), "The drum's kinetic energy is ¼Mv², because I = ½MR²."), (math.sqrt(m * 10 * h / (m + M / 2)), "Kinetic energy is ½mv²."), (v2, "That is the square of the speed."), (math.sqrt(2 * m * 10 * h / (M / 2)), "The bucket has kinetic energy as well as the drum."), (v / 2, None), (v * 1.4, None)],
                   f"mgh = ½mv² + ½(½MR²)(v/R)², so {m * 10 * h:g} = ½({m} + {M / 2:g})v² and v = {v:g} m/s.", None, u("m/s"), gap=0.04, check=lambda w: f"At {n3(w)} m/s, the bucket and drum would have ½({m + M / 2:g})({n3(w)})² = {n3((m + M / 2) * w * w / 2)} J. The bucket loses {m * 10 * h:g} J.", **PHY)
    f = lambda x: f"{x:.0f}%"
    p = 100 * (M / 2) / (m + M / 2)
    return num(rng, f"A {m} kg bucket hangs from a rope wound around a solid drum of {M} kg (I = ½MR²) that turns freely. The bucket is let go from rest. As it falls, what percent of the kinetic energy of the system is in the turning drum?", p,
               [(100 - p, "That is the share of the bucket."), (100 * M / (m + M), "The drum's kinetic energy is ¼Mv², because I = ½MR²."), (50, None), (100 / 3, "That is the share of turning in a disk that rolls. This drum stays in place."), (100 * (M / 4) / (m + M / 4), "Both kinds of kinetic energy have a factor of ½."), (p * 1.35 if p < 70 else None, None), (p / 1.6, None)],
               f"The bucket has ½({m})v² and the drum ½(½ × {M}R²)(v/R)² = ½({M / 2:g})v². The drum's share is {M / 2:g} ÷ {m + M / 2:g} = {f(p)}, at every moment of the fall.", None, f, gap=0.04, check=lambda w: f"For that share, the drum would have to count as {n3(m * w / (100 - w))} kg beside the {m} kg of the bucket. With I = ½MR² it counts as {M / 2:g} kg.", **PHY)


def dropped_ring(rng, d):
    i1, i2 = rng.choice([(2, 1), (3, 1), (4, 1), (2, 3), (3, 2), (1, 1), (1, 2), (1, 3), (4, 6)])
    from fractions import Fraction as Fr
    left = Fr(i1, i1 + i2)
    w = rng.choice([6, 8, 10, 12, 15, 20])
    if rng.random() < 0.55:
        s_ = lambda v: str(Fr(v).limit_denominator(100))
        return num(rng, f"A disk with rotational inertia {i1} kg·m² spins freely at {w} rad/s. A ring with rotational inertia {i2} kg·m² that is not turning is dropped onto it, centered on the axle. They rub until they turn together. What fraction of the kinetic energy is lost?", float(1 - left),
                   [(float(left), "That is the fraction that remains."), (float(1 - left ** 2), "The rotational inertia grew, so the fraction that remains is not the square of the ratio of speeds."), (float(left ** 2), "Compare ½Iω² before and after, with the new rotational inertia."), (0.5 if left != Fr(1, 2) else 0.25, None), (float(Fr(i2, i1)) if i2 < i1 else float(Fr(i1, i2)), "Compare the ring with the disk and ring together."), (float((1 - left) / 2), None), (1.0, "The two go on turning together, so some kinetic energy remains.")],
                   f"Angular momentum is conserved: ω becomes {i1}/{i1 + i2} of what it was. K = L²/(2I), so with L fixed it falls to {left} of what it was, and {1 - left} is lost to friction between the two.", None, s_, gap=0.01, check=lambda v: f"Then {s_(1 - v)} of the energy would be left. With L the same, L²/(2I) falls in the ratio of the rotational inertias, to {i1}/{i1 + i2}.", **PHY)
    wf = float(w * left)
    if abs(wf * 10 - round(wf * 10)) > 1e-9 or i1 == i2:
        raise Degenerate
    return num(rng, f"A disk that spins freely at {w} rad/s has rotational inertia {i1} kg·m². A ring that is not turning is dropped onto it, centered on the axle, and the two soon turn together at {wf:g} rad/s. What is the rotational inertia of the ring?", i2,
               [(i1 + i2, "That is the disk and the ring together."), (i1 * (w / wf) ** 2 - i1, "That conserves kinetic energy. Some is lost to rubbing; angular momentum is what stays the same."), (i1 * wf / w, "The ratio of speeds is upside down."), (i1, "Equal rotational inertias would halve the angular speed."), (i1 * (w - wf) / w, "Divide by the final angular speed, not by the one at the start."), (i2 * 1.6, None), (i2 / 1.6, None)],
               f"Iω is conserved: {i1}({w}) = ({i1} + I)({wf:g}), so {i1} + I = {i1 + i2} and I = {i2} kg·m².", None, u("kg·m²"), check=lambda v: f"With {n3(v)} kg·m², the two would turn together at {i1}({w}) ÷ {n3(i1 + v)} = {n3(i1 * w / (i1 + v))} rad/s, not {wf:g} rad/s.", **PHY)


def raise_an_orbit(rng, d):
    from fractions import Fraction as Fr
    n = rng.choice([2, 3, 4, 5])
    want = rng.choice(["energy", "energy", "kinetic", "kinetic", "escape"])
    s_ = lambda v: "K₀" if v == 1 else f"{Fr(v).limit_denominator(60)}K₀" if Fr(v).limit_denominator(60).denominator == 1 else f"({Fr(v).limit_denominator(60)})K₀"
    base = "A satellite in a circular orbit of radius r around a planet has kinetic energy K₀. (In a circular orbit, GMm/r² = mv²/r. The gravitational potential energy is −GMm/r.)"
    if want == "energy":
        a = 1 - Fr(1, n)
        return num(rng, f"{base} How much energy must be added to the satellite to move it to a circular orbit of radius {n}r?", float(a),
                   [(float(2 * a), "That is the gain in potential energy alone. The kinetic energy falls."), (float(3 * a), "The kinetic energy falls as the orbit grows, so it is subtracted."), (float(Fr(1, n)), f"That is the new kinetic energy."), (1.0, "That much would let it escape altogether."), (n - 1, "The speed is lower in a larger orbit, not higher."), (float(1 - Fr(1, n * n)), "The energies go as 1/r, not as 1/r²."), (float(a / 2), None)],
                   f"K = GMm/(2r), so U = −2K and the total energy is −K. At {n}r the kinetic energy is K₀/{n}, and the total is −K₀/{n}. The energy added is −K₀/{n} − (−K₀) = {s_(a)}.", None, s_, gap=0.0, check=lambda v: f"Added to −K₀, that gives a total energy of {neg(s_(1 - v)) if v > 1 else '−' + s_(1 - v)}. In a circular orbit at {n}r the total is −K₀/{n}.", **PHY)
    if want == "escape":
        return num(rng, f"{base} How much energy, at least, must be added to the satellite for it to escape from the planet?", 1.0,
                   [(2.0, "That would be needed if it were at rest. It already has kinetic energy K₀."), (0.5, "That would bring the total energy only to −(1/2)K₀. It must rise from −K₀ to zero."), (3.0, "That adds the kinetic energy to the 2K₀ needed from rest. The satellite already has it, so it is taken away."), (4.0, "That would leave the satellite with a total energy of 3K₀, far more than the zero it needs."), (float(Fr(1, 4)), "That would bring the total energy only to −(3/4)K₀. It must rise from −K₀ to zero.")],
                   "GMm/r² = mv²/r gives GMm/r = mv² = 2K₀, so U = −2K₀ and the total energy is −K₀. To escape, the total must be at least zero, so K₀ must be added.", None, s_, gap=0.0, **PHY)
    a = Fr(1, n)
    return num(rng, f"{base} The satellite is moved to a circular orbit of radius {n}r. What is its total energy, kinetic plus potential, there?", -float(a),
               [(float(a), "That is its kinetic energy. The potential energy is negative and twice as large."), (-float(2 * a), "That is its potential energy alone."), (-1.0, "That was its total energy in the first orbit."), (-float(n), "The energy goes as 1/r."), (-float(a * a), "The energy goes as 1/r, not as 1/r²."), (float(3 * a), "The potential energy is negative.")],
               f"In a circular orbit K = GMm/(2r) and U = −GMm/r = −2K, so the total is −K. At {n}r, K = K₀/{n}, and the total energy is −K₀/{n}.", None, lambda v: neg(s_(v)) if v > 0 else "−" + s_(-v), gap=0.0, **PHY)


def ends_of_an_orbit(rng, d):
    r1, k = rng.choice([30, 40, 50, 60, 80, 100, 120]), rng.choice([2, 3, 4, 5])
    v1 = rng.choice([18, 20, 24, 30, 36, 40, 45, 48, 60])
    m = rng.choice([100, 200, 400, 500, 1000])
    suns = v1 ** 2 * r1 * 1e6 * (k + 1) / (2 * k) / 1.327e11     # the mass of the star, in suns, from this orbit
    if v1 % k or not 0.1 < suns < 2:
        raise Degenerate
    v2 = v1 // k
    if rng.random() < 0.5:
        dK = 0.5 * m * (v1 ** 2 - v2 ** 2)                  # m in kg, v in km/s, energy in MJ
        f = lambda v: f"{v:,.0f} MJ"
        return num(rng, f"A {m} kg probe orbits a star in an ellipse. At its closest it is {r1} million km from the star's center and moves at {v1} km/s. At its farthest it is {r1 * k} million km away. By how much does the gravitational potential energy of the system change from the closest point to the farthest? (1 kg·km²/s² = 1 MJ)", dK,
                   [(0.5 * m * v1 ** 2, "The probe is still moving at the farthest point."), (0.5 * m * v2 ** 2, "That is the kinetic energy left at the farthest point."), (0.5 * m * (v1 - v2) ** 2, "Square each speed first, then subtract."), (0.5 * m * (v1 ** 2 - (v1 / math.sqrt(k)) ** 2), "Angular momentum mvr is the same at both points, so the speed goes as 1/r."), (m * (v1 ** 2 - v2 ** 2), "Kinetic energy is ½mv²."), (dK * 1.4, None)],
                   f"No outside torque acts about the star, so mvr is conserved: v = {v1}/{k} = {v2} km/s at the farthest point. The kinetic energy falls by ½({m})({v1}² − {v2}²) = {dK:,.0f} MJ, and the potential energy rises by the same amount.", None, f, check=lambda v: f"That is more than all of the kinetic energy at the closest point, {n3(0.5 * m * v1 ** 2)} MJ." if v > 0.5 * m * v1 ** 2 else f"That would leave {n3(0.5 * m * v1 ** 2 - v)} MJ of kinetic energy at the farthest point. Angular momentum gives a speed of {v2} km/s there, which is {n3(0.5 * m * v2 ** 2)} MJ.", **PHY)
    return grid(rng, f"A probe orbits a star in an ellipse. At its closest it is {r1} million km from the star's center and moves at {v1} km/s. What is its speed at its farthest point, {r1 * k} million km away, and why?",
                (f"{v2} km/s", f"{v1 / math.sqrt(k):.3g} km/s"), ("the star's pull exerts no torque about the star", "the star's pull does no work on the probe"),
                "The speed goes as 1/r at these two points: mvr is the same.", "The pull does work: it slows the probe on its way out.",
                f"The pull points straight at the star, so its torque about the star is zero, and mvr stays the same. v = {v1}({r1}/{r1 * k}) = {v2} km/s.", **PHY)


# ------------------------------------------------------------------- oscillations

def mass_of_the_tray(rng, d):
    T1, T2 = rng.choice([(1, 2), (2, 3), (3, 4), (3, 5), (4, 5), (2, 4)])
    s_ = rng.choice([0.1, 0.2, 0.3, 0.4])
    m1 = rng.choice([0.2, 0.3, 0.4, 0.5, 0.6, 1.0])
    q = (T2 / T1) ** 2
    m0 = rng.choice([0.1, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6])
    m2 = q * (m0 + m1) - m0
    if abs(m2 * 100 - round(m2 * 100)) > 1e-6 or m2 > 6:
        raise Degenerate
    return num(rng, f"A tray hangs from a spring. With a {m1:g} kg load on it the tray bobs up and down with a period of {T1 * s_:.1f} s, and with a {m2:.3g} kg load, {T2 * s_:.1f} s. What is the mass of the tray? Ignore the mass of the spring.", m0,
               [(abs(T1 * m2 - T2 * m1) / (T2 - T1), "The period goes as the square root of the mass, so square the periods first."), (m1 / (q - 1), "The larger load is not simply the smaller one scaled up; the tray is there both times."), (m1, "That is one of the loads."), (m2 / q, "That leaves out the tray: the whole mass, load and tray, is what oscillates."), (m2 - m1, "That is the difference between the loads."), (m0 + m1, "That is the tray with the smaller load on it."), (m0 * 2, None), (m0 / 2, None)],
               f"T² is proportional to the whole mass: (m + {m2:.3g})/(m + {m1:g}) = ({T2 * s_:.1f}/{T1 * s_:.1f})² = {q:.3g}. Solving, m = {m0:g} kg.", None, u("kg"), est=140, check=lambda v: f"With a tray of {n3(v)} kg, the whole masses would be {n3(v + m2)} and {n3(v + m1)} kg, in the ratio {n3((v + m2) / (v + m1))}. The squares of the periods are in the ratio {n3(q)}.", **PHY)


PENDULUM = [("The length was measured to the top of the ball and not to its center", -1, "L is too small, and g = 4π²L/T² is proportional to L."), ("The length was measured to the bottom of the ball and not to its center", 1, "L is too large, and g = 4π²L/T² is proportional to L."), ("The students timed 10 swings but believed they had counted 9", -1, "Dividing by too small a number gives a period that is too long."), ("The students timed 10 swings but believed they had counted 11", 1, "Dividing by too large a number gives a period that is too short."),
            ("The pendulum was let go from 50° to the vertical", -1, "At large angles the true period is longer than 2π√(L/g)."), ("The stopwatch ran slow, showing less time than had passed", 1, "The period recorded is too short, and it is squared in the denominator."), ("A heavier ball of the same size was used", 0, "The mass does not affect the period."), ("The pendulum was let go from 4° in some trials and 8° in others", 0, "At angles this small the period hardly depends on the angle.")]


def pendulum_error(rng, d):
    want = rng.choice([1, -1])
    return mistake(rng, "Students find g by timing 10 swings of a ball on a string and using g = 4π²L/T². "
                        f"Which of these would make their value of g too {'large' if want > 0 else 'small'}?", PENDULUM, want, "", outcome={1: "g comes out too large.", -1: "g comes out too small.", 0: "g hardly changes."}, **PHY)


def two_clocks(rng, d):
    k = rng.choice([(1, 4), (4, 9), (9, 16), (1, 9), (16, 25), (4, 1), (9, 4), (25, 16), (9, 25), (36, 25)])
    r = math.sqrt(k[0] / k[1])
    t = rng.choice([30, 36, 40, 45, 48, 60, 72, 90, 120])
    a = t * r
    if abs(a - round(a)) > 1e-9:
        raise Degenerate
    ratio = f"{k[0]}/{k[1]}" if k[1] != 1 else f"{k[0]} times"
    f = u("minutes")
    return num(rng, f"Two clocks keep the same time on Earth. One is run by a pendulum and the other by a mass on a spring. Both are taken to a planet where the gravitational field is {ratio}{' as strong as' if k[1] != 1 else ' that'} on Earth. When the spring clock has counted off {t} minutes there, how many minutes has the pendulum clock counted off?", a,
               [(t, "The pendulum's period depends on g; only the spring's does not."), (t / r, f"A {'weaker' if r < 1 else 'stronger'} field makes the pendulum swing more {'slowly' if r < 1 else 'quickly'}, so it counts {'fewer' if r < 1 else 'more'} minutes."), (t * r * r, "The period goes as the square root of 1/g."), (t / r / r, "The period goes as the square root of 1/g, and the clock changes the other way."), ((t + a) / 2, None), (a / 2, None), (a * 1.4 if abs(a * 1.4 - t) > 3 else None, None)],
               f"The spring's period, 2π√(m/k), does not depend on g, so that clock keeps true time. The pendulum's period, 2π√(L/g), is multiplied by √({k[1]}/{k[0]}) = {1 / r:.3g}, so it makes {r:.3g} times as many swings: {t} × {r:.3g} = {a:g} minutes.", None, f, check=lambda v: f"Then the pendulum clock would run at {n3(v)} ÷ {t} = {n3(v / t)} of its usual rate. Its rate goes as √g, and √({k[0]}/{k[1]}) = {n3(r)}.", **PHY)


def clay_on_oscillator(rng, d):
    q = rng.choice([2, 3])
    M = rng.choice([0.5, 1, 1.5, 2] if q == 2 else [0.1, 0.25, 0.5])      # a few kilograms of clay at most
    add = M * (q * q - 1)
    A = rng.choice([6, 12, 18, 24, 30])
    mid = rng.random() < 0.6
    if mid:
        if rng.random() < 0.5:
            return num(rng, f"A {M:g} kg block oscillates on a frictionless table at the end of a spring with an amplitude of {A} cm. As it passes its equilibrium position, {add:g} kg of clay drops straight down onto it and sticks. What is the new amplitude?", A / q,
                       [(A, "The clay takes some of the kinetic energy: the block slows when it hits."), (A / q ** 2, "The speed is divided by that, but the mass is larger, so the energy falls less."), (A * q, "The block loses energy when the clay sticks."), (A / math.sqrt(q), "Compare the energies: ½kA² is proportional to p²/(2m)."), (A / 2 if q == 3 else A / 3, None), (A * 0.75, None)],
                       f"Horizontal momentum is conserved as the clay sticks. The mass is {q * q} times as large, so the speed is 1/{q * q} of what it was, and the kinetic energy, p²/(2m), 1/{q * q} of what it was. That equals ½kA², so A is 1/{q} as large: {A / q:g} cm.", None, u("cm"), check=lambda v: f"With an amplitude of {n3(v)} cm, ½kA² would be {n3((v / A) ** 2)} of what it was. The clay leaves 1/{q * q} of the kinetic energy.", **PHY)
        return grid(rng, f"A {M:g} kg block oscillates on a frictionless table at the end of a spring. As it passes its equilibrium position, {add:g} kg of clay drops straight down onto it and sticks. How do the amplitude and the period change?", ("The amplitude decreases", "The amplitude stays the same"), (f"the period is {q} times as long", f"the period is {q * q} times as long"),
                    "The clay sticks to a moving block, and kinetic energy is lost.", "T = 2π√(m/k): the mass comes under a square root.",
                    f"The block slows when the clay sticks, and kinetic energy is lost, so the spring is stretched less at the ends. The mass is {q * q} times as large, so the period is √{q * q} = {q} times as long.", join=", and ", **PHY)
    return grid(rng, f"A {M:g} kg block oscillates on a frictionless table at the end of a spring. At the moment when it is at rest at one end of its motion, {add:g} kg of clay drops straight down onto it and sticks. How do the amplitude and the greatest speed change?", ("The amplitude stays the same", "The amplitude decreases"), (f"the greatest speed is 1/{q} of what it was", "the greatest speed is what it was"),
                "The block is at rest and the spring is fully stretched, so no energy of the oscillation is lost.", "The same energy now moves a larger mass.",
                f"All of the energy is in the spring at that moment, and the clay does not change the stretch. ½kA² = ½mv² with {q * q} times the mass gives 1/{q} of the greatest speed.", join=", and ", **PHY)


def riding_without_slipping(rng, d):
    m, M, k = rng.choice([1, 2, 3]), rng.choice([2, 3, 4, 5, 7]), rng.choice([50, 80, 100, 200, 250, 400])
    mu = rng.choice([0.2, 0.3, 0.4, 0.5, 0.6])
    A = mu * 10 * (m + M) / k
    if abs(A * 1000 - round(A * 1000)) > 1e-7 or not 0.04 <= A <= 0.6:
        raise Degenerate
    return num(rng, f"A {m} kg block sits on top of a {M} kg block that oscillates on a frictionless table at the end of a spring (k = {k} N/m). The coefficient of static friction between the blocks is {mu:g}. What is the greatest amplitude at which the upper block does not slip?{G10}", A,
               [(mu * 10 * m / k, "That gives the spring only the upper block to move. It moves both, so the acceleration is kA/(m + M)."), (mu * 10 * M / k, "That gives the spring only the lower block to move. It moves both, so the acceleration is kA/(m + M)."), (mu * (m + M) / k, "The greatest acceleration that friction can give is μg."), (mu * 10 * (m + M) / (2 * k), "The greatest force of the spring is kA."), (A * 1.5, None), (10 * (m + M) / k, "Friction can supply at most μmg.")],
               f"The acceleration is greatest at the ends: a = kA/(m + M). Friction can give the upper block at most μg = {mu * 10:g} m/s². So A = {mu * 10:g}({m + M}) ÷ {k} = {A:g} m.", None, u("m"), check=lambda v: f"With an amplitude of {n3(v)} m, the blocks would reach kA/(m + M) = {n3(k * v / (m + M))} m/s² at the ends. Friction can give the upper block up to {n3(mu * 10)} m/s².", **PHY)


def energy_split(rng, d):
    n = rng.choice([3, 8, 15, 24])                          # K = n U at x = A/sqrt(n+1)
    q = math.isqrt(n + 1)
    A = rng.choice([v for v in (6, 10, 12, 15, 20, 24, 30, 40, 60) if v % q == 0])
    flip = rng.random() < 0.4
    if not flip:
        x = A / q
        return num(rng, f"A block oscillates on a spring with no friction and an amplitude of {A} cm. How far is it from its equilibrium position when its kinetic energy is {n} times the energy stored in the spring?", x,
                   [(A / n, "The energy in the spring goes as the square of the distance."), (A / (n + 1), "The spring holds that share of the energy; take a square root to find the distance."), (A * math.sqrt(n / (n + 1)), "At that distance the spring holds most of the energy."), (A / math.sqrt(n), f"The spring holds 1 part in {n + 1} of the total, not 1 part in {n}."), (A / 2 if q != 2 else A / 3, None), (A - x, "That is the distance from the end of the motion."), (A * 0.9, None)],
                   f"K = {n}U, so U is 1/{n + 1} of the total: ½kx² = (1/{n + 1})(½kA²). x = A/{q} = {x:g} cm.", None, u("cm"), gap=0.04, check=lambda v: f"At {n3(v)} cm the spring holds ({n3(v)}/{A})² = {n3((v / A) ** 2)} of the energy, so K would be {n3((1 - (v / A) ** 2) / (v / A) ** 2)} times U, not {n} times.", **PHY)
    v = rng.choice([2, 3, 4, 5, 6])
    x = A / q
    vv = v * math.sqrt(n / (n + 1))
    f = lambda t: f"{sf(t, 2)} m/s"
    return num(rng, f"A block oscillates on a spring with no friction and an amplitude of {A} cm. Its greatest speed is {v:.1f} m/s. How fast does it move when it is {x:g} cm from its equilibrium position?", vv,
               [(v * (1 - 1 / q), "The speed does not fall evenly with distance; the energies go as squares."), (v * n / (n + 1), "That is the fraction of the energy that is kinetic; take its square root for the speed."), (v / q, "That is the ratio of the distances. The speed is greatest at equilibrium."), (v / 2 if q != 2 else v / 3, None), (v, "The block slows as it moves away from equilibrium."), (v * 1 / (n + 1), "That is the share of the energy in the spring."), (v * 1.15, "The block is never faster than at equilibrium.")],
               f"At x = A/{q} the spring holds 1/{n + 1} of the energy, and {n}/{n + 1} is kinetic. The speed is √({n}/{n + 1}) of the greatest speed: {f(vv)}.", None, f, gap=0.025, check=lambda w: f"At {f(w)}, the kinetic energy would be {n3((w / v) ** 2)} of its greatest value. At this distance the spring holds 1/{n + 1} of the energy, which leaves {n}/{n + 1}.", **PHY)


# ------------------------------------------------------------------- fluids

def loaded_raft(rng, d):
    A, h = rng.choice([4, 5, 6, 8, 10]), rng.choice([0.2, 0.25, 0.3, 0.4])
    rho = rng.choice([400, 500, 600, 700, 800])
    m = rng.choice([60, 70, 75, 80])
    V = A * h
    lift = (1000 - rho) * V
    n = lift / m
    k = math.floor(n + 1e-9)
    if not 2 <= k <= 30 or n - k < 0.1:
        raise Degenerate
    f = lambda v: f"{v:.0f}"
    if rng.random() < 0.6:
        return num(rng, f"A raft made of wood with a density of {rho} kg/m³ has an area of {A} m² and is {h:g} m thick. How many people of {m} kg can stand on it before its top goes under water? (The density of water is 1,000 kg/m³.)", k,
                   [(k + 1, "That many would push the top just under; round down."), (math.floor(1000 * V / m), "The water must hold up the raft as well as the people."), (math.floor(rho * V / m), "That is the mass of the raft compared with that of a person."), (math.floor(n / 2) if n > 5 else None, None), (k + 3, None), (k - 2 if k > 3 else None, None), (k * 2, None)],
                   f"Fully under water, the raft pushes aside {1000 * V:,.0f} kg of water and has a mass of {rho * V:,.0f} kg itself. That leaves {lift:,.0f} kg for people: {lift:,.0f} ÷ {m} = {n:.1f}, so {k}.", None, f, gap=0.0, check=lambda v: f"{f(v)} people have a mass of {v * m:,.0f} kg. The water can hold up {lift:,.0f} kg besides the raft" + (", which is less." if v * m > lift else ", so there is room for more."), **PHY)
    p = rng.choice([2, 3, 4])
    sink = p * m / (1000 * A)
    if rho * h / 1000 + sink > h * 0.97:
        raise Degenerate
    g = lambda v: f"{v * 100:.1f} cm"
    dep = rho * h / 1000 + sink
    return num(rng, f"A raft made of wood with a density of {rho} kg/m³ has an area of {A} m² and is {h * 100:g} cm thick. {WORDS[p].capitalize()} people of {m} kg each stand on it. How deep is the bottom of the raft below the surface of the water? (The density of water is 1,000 kg/m³.)", dep,
               [(rho * h / 1000, "That is the depth with nobody on the raft."), (sink, "That is how much farther the people push it down."), (h - dep, "That is the height of the raft's top above the water."), (rho * h / 1000 + sink / p, "All of the people count."), (h, "The top of the raft is still above the water."), (dep * 1.3 if dep * 1.3 < h else None, None), (dep / 2, None)],
               f"The raft and people have a mass of {rho * V:,.0f} + {p * m} = {rho * V + p * m:,.0f} kg, and must push aside that much water: {(rho * V + p * m) / 1000:g} m³. Over {A} m² that is {g(dep)}.", None, g, check=lambda v: f"With {g(v)} under water, the raft pushes aside {n3(1000 * A * v)} kg of water. The raft and people have a mass of {rho * V + p * m:,.0f} kg.", **PHY)


def lowered_into_beaker(rng, d):
    W, V = rng.choice([5, 6, 8, 10, 12, 15]), rng.choice([100, 200, 250, 300, 400, 500])    # N, cm³
    B = V / 100                                              # N, in water with g = 10
    S = rng.choice([10, 12, 15, 20, 25])
    if B >= W - 0.5:
        raise Degenerate
    f = u("N")
    which = rng.choice(["scale", "string", "bottom"])
    base = f"A beaker of water on a scale weighs {S} N. A stone that weighs {W} N and has a volume of {V} cm³ hangs from a string and is lowered into the water until it is completely under, without touching the beaker. No water spills. (Water: 1,000 kg/m³, so 100 cm³ weighs 1 N.)"
    if which == "scale":
        return num(rng, f"{base} What does the scale read now?", S + B,
                   [(S, "The water pushes up on the stone, so the stone pushes down on the water."), (S + W, "That counts all of the stone's weight, and the string still holds up part of it."), (S + W - B, "That adds the part of the weight that the string holds."), (S - B, "The stone pushes down on the water, not up."), (S + W + B, "The push of the stone on the water is all that the stone adds. The string holds the rest of its weight."), (S + B / 2, None)],
                   f"The buoyant force on the stone is the weight of {V} cm³ of water, {B:g} N. The stone pushes down on the water with the same force, and the scale reads {S} + {B:g} = {f(S + B)}.", None, f, gap=0.04, check=lambda v: f"A reading of {f(v)} would mean that the stone pushes down on the water with {n3(v - S)} N. The buoyant force, and so the push, is {B:g} N.", **PHY)
    if which == "string":
        return num(rng, f"{base} What is the tension in the string now?", W - B,
                   [(W, "The water holds up part of the stone."), (B, "That is the buoyant force."), (W + B, "The buoyant force points up, so the string needs less force."), (S - W if S > W else None, "The beaker's weight does not act on the stone."), ((W + B) / 2 if abs((W + B) / 2 - W + B) > .4 else None, None), (W - B / 2 if B > 1 else W - B - 1, None), (S, "That is the weight of the beaker of water.")],
                   f"The buoyant force is the weight of {V} cm³ of water, {B:g} N. The string holds up the rest: {W} − {B:g} = {f(W - B)}.", None, f, gap=0.04, check=lambda v: f"With {n3(v)} N from the string and {B:g} N from the water, the stone would be held up by {n3(v + B)} N. It weighs {W} N.", **PHY)
    return num(rng, f"{base} The string is then cut, and the stone comes to rest on the bottom of the beaker. By how much does the reading of the scale rise when the string is cut?", W - B,
               [(W, f"The scale already read {B:g} N more once the stone was in the water."), (B, "That is how much the reading rose when the stone went into the water."), (0, "The string held up part of the stone, and now the beaker does."), (W + B, "The push of the stone on the water was already in the reading; it is not added to the stone's weight."), (S + W, "That is the final reading, not the change."), ((W - B) / 2, None)],
               f"Before the cut the scale read {S} + {B:g} = {S + B:g} N, because the stone pushed down on the water with the buoyant force. Afterward it reads {S} + {W} = {S + W} N. The rise, {f(W - B)}, is the tension that the string had.", None, f, gap=0.04, check=lambda v: f"The scale read {S + B:g} N before the cut, so it would then read {n3(S + B + v)} N. The beaker, water and stone weigh {S + W} N together.", **PHY)


def third_weighing(rng, d):
    r = rng.choice([600, 700, 800, 900, 1100, 1200, 1250, 1300, 1500])
    B = rng.choice([1, 2, 3, 4, 5])
    W = rng.choice([6, 8, 9, 10, 12, 15, 18, 20])
    W1, W2 = W - B, W - B * r / 1000
    if min(W1, W2) < 1.5:
        raise Degenerate
    f = u("kg/m³")
    if rng.random() < 0.65:
        return num(rng, f"A metal ball hangs from a spring scale. The scale reads {W} N in air, {W1:g} N when the ball is completely under water, and {W2:g} N when it is completely under an unknown liquid. What is the density of the liquid? (The density of water is 1,000 kg/m³.)", r,
                   [(1000 * W2 / W1, "Compare the drops in the reading, which are the buoyant forces, not the readings themselves."), (1000 * (W - W1) / (W - W2), "The denser liquid gives the larger drop in the reading: the ratio is upside down."), (1000 * W / W1, "Use the reading in the liquid."), (1000 * W / (W - W1), "That is the density of the metal."), (1000 * W1 / W2, "Compare the buoyant forces, not the readings."), (r + 250, None), (r - 250, None)],
                   f"The buoyant forces are {W} − {W1:g} = {B} N in water and {W} − {W2:g} = {W - W2:g} N in the liquid. The volume is the same, so the densities are in that ratio: 1,000 × {W - W2:g}/{B} = {r:,} kg/m³.", None, f, gap=0.03, check=lambda v: f"In a liquid of {f(v)} the buoyant force would be {n3(B * v / 1000)} N, and the scale would read {n3(W - B * v / 1000)} N, not {W2:g} N.", **PHY)
    rho = 1000 * W / B
    if abs(rho - round(rho)) > 1e-6:
        raise Degenerate
    return num(rng, f"A metal ball hangs from a spring scale. The scale reads {W} N in air and {W2:g} N when the ball is completely under oil or brine with a density of {r:,} kg/m³. What is the density of the metal?".replace("oil or brine", "oil" if r < 1000 else "salt water"), rho,
               [(r * W / W2, "Divide by the buoyant force, not by the reading under the liquid."), (1000 * W / (W - W2), f"The liquid is not water; its density is {r:,} kg/m³."), (r * (W - W2) / W, "The ratio is upside down: a ball that sinks is denser than the liquid."), (r * W2 / (W - W2), "Use the weight in air, not the reading under the liquid."), (rho * 1.4, None), (rho / 1.5, None)],
               f"The buoyant force is {W} − {W2:g} = {W - W2:g} N. Weight and buoyant force are for the same volume, so the densities are in the ratio {W} : {W - W2:g}: {r:,} × {W}/{W - W2:g} = {rho:,.0f} kg/m³.", None, f, gap=0.04, check=lambda v: f"For a metal of {f(v)}, a ball of {W} N would feel a buoyant force of {W} × {r:,}/{v:,.0f} = {n3(W * r / v)} N in this liquid. The scale drops by {n3(W - W2)} N.", **PHY)


def two_liquids_in_tube(rng, d):
    ho, diff = rng.choice([(10, 1), (10, 2), (12, 3), (15, 3), (20, 2), (20, 4), (20, 5), (25, 5), (16, 4), (30, 6), (24, 6), (40, 8)])
    rho = 1000 * (ho - diff) / ho
    f = u("kg/m³")
    if rng.random() < 0.5:
        return num(rng, f"A tube bent into a U and open at both ends holds water. Oil is poured into one arm, where it forms a layer {ho} cm tall on top of the water. The surface of the oil is then {diff} cm higher than the surface of the water in the other arm. What is the density of the oil? (The density of water is 1,000 kg/m³.)", rho,
                   [(1000 * diff / ho, "The water that balances the oil stands above the bottom of the oil: its height is the oil's height minus the difference."), (1000 * ho / (ho - diff), "Oil floats on water, so it is less dense."), (1000 * ho / (ho + diff), "The surface of the water is lower than that of the oil, so subtract."), (1000 * (1 - 2 * diff / ho) if ho > 2 * diff else None, None), (1000, "Equal densities would leave the two surfaces level."), (rho * 0.8, None)],
                   f"At the level of the bottom of the oil the pressure is the same in both arms. {ho} cm of oil balances {ho} − {diff} = {ho - diff} cm of water, so the density is 1,000 × {ho - diff}/{ho} = {rho:,.0f} kg/m³.", None, f, gap=0.04, check=lambda v: f"{ho} cm of oil at {f(v)} would balance {n3(ho * v / 1000)} cm of water. The water stands {ho} − {diff} = {ho - diff} cm above the bottom of the oil.", **PHY)
    g = u("cm")
    return num(rng, f"A tube bent into a U and open at both ends holds water. Oil with a density of {rho:,.0f} kg/m³ is poured into one arm, where it forms a layer {ho} cm tall on top of the water. How much higher is the surface of the oil than the surface of the water in the other arm? (The density of water is 1,000 kg/m³.)", diff,
               [(ho - diff, "That is the height of the water above the bottom of the oil."), (ho, "The oil's weight pushes the water up in the other arm."), (0, "Equal heights would need equal densities."), (ho / 2, None), (ho * 1000 / rho - ho if abs(ho * 1000 / rho - ho - diff) > 0.05 * diff else None, "The denser liquid stands lower: multiply the oil's height by its density over that of water."), (diff * 1.5, None), (diff / 2, None)],
               f"At the level of the bottom of the oil the pressures are equal: {rho:,.0f} × {ho} = 1,000h, so the water stands h = {ho - diff} cm above that level. The oil stands {ho} cm above it: {diff} cm higher.", None, g, gap=0.04, check=lambda v: f"Then the water would stand {ho} − {n3(v)} = {n3(ho - v)} cm above the bottom of the oil. Balancing the oil takes {ho - diff} cm.", **PHY)


def up_to_the_next_floor(rng, d):
    v1, k = rng.choice([1, 2, 3]), rng.choice([(4, 2), (4, 1), (2, 1), (9, 3)])
    A1, A2 = k
    v2 = v1 * A1 / A2
    h = rng.choice([2, 3, 4, 5, 8])
    P1 = rng.choice([200, 250, 300, 350, 400])
    if v2 > 13:
        raise Degenerate
    P2 = P1 - 10 * h - 0.5 * (v2 ** 2 - v1 ** 2)            # kPa
    if P2 < 40:
        raise Degenerate
    f = u("kPa")
    kin, lift = 0.5 * (v2 ** 2 - v1 ** 2), 10 * h
    return num(rng, f"Water flows through a pipe at {v1} m/s in the basement of a building, where the pressure is {P1} kPa. The pipe rises {h} m to the next floor, where its cross-sectional area is {'half' if A1 == 2 * A2 else 'one third' if A1 == 3 * A2 else 'one fourth'} as large. What is the pressure there? (The density of water is 1,000 kg/m³.){G10}", P2,
               [(P1 - lift, "The water also speeds up in the narrower pipe, which lowers the pressure further."), (P1 - kin, "The water has also been raised, which lowers the pressure further."), (P1 - lift + kin, "The water is faster upstairs, so its pressure is lower for that reason too."), (P1 + lift - kin, "Pressure falls as the water rises."), (P1 - lift - 0.5 * v2 ** 2 if abs(0.5 * v1 ** 2) > 0.05 * P2 else None, "Subtract the kinetic term that the water already had."), (P1, "The pressure changes with height and with speed."), (P1 - lift - 2 * kin, "The kinetic term is ½ρv²."), (P1 * A2 / A1, "The pressure is not proportional to the area.")],
               f"Continuity: the speed upstairs is {v1} × {A1 // A2 if A1 % A2 == 0 else A1 / A2} = {v2:g} m/s. Bernoulli: P = {P1} − ρgh − ½ρ({v2:g}² − {v1}²) = {P1} − {lift} − {kin:g} = {P2:g} kPa.", None, f, gap=0.03, est=140, **PHY)


def hole_in_the_tank(rng, d):
    H = rng.choice([1, 1.2, 1.5, 2, 2.5, 3, 4, 5])
    y = rng.choice([v / 10 for v in range(2, int(H * 10) - 1)])    # height of the hole above the ground
    dep = round(H - y, 2)
    if abs(dep - y) < 0.15 * H or dep < 0.15:
        raise Degenerate
    if rng.random() < 0.5:
        return num(rng, f"An open tank standing on level ground is filled with water to a height of {H:g} m. Water squirts out horizontally from a small hole {y:g} m above the ground and lands some distance away. At what other height would a second hole send its water to the same spot?", dep,
                   [(H / 2 if abs(H / 2 - y) > 0.06 else None, "Water from halfway up lands farther away than from any other height."), (y / 2, None), (H - y / 2 if abs(H - 1.5 * y) > 0.06 else None, None), (H, "At the surface the water has no speed."), (min(2 * y, H * 0.95) if abs(min(2 * y, H * .95) - dep) > 0.08 and y < 0.45 * H else None, None), (0.0001, "Water that leaves at ground level has no time to travel."), (abs(H / 2 - y), "The two heights lie equally far from the middle, one above and one below.")],
                   f"The water leaves at v = √(2g × depth) and falls for t = √(2 × height/g), so it lands 2√(depth × height) away. Here depth = {dep:g} m and height = {y:g} m. Switching the two gives the same distance: a hole {dep:g} m up.", None, lambda v: u("m")(v) if v > 0.001 else "At ground level", est=140, check=lambda v: f"A hole {n3(v)} m up has {n3(H - v)} m of water above it, and depth × height is {n3(v * (H - v))} m². The first hole gives {n3(y * dep)} m², and the two must match.", **PHY)
    x = 2 * math.sqrt(dep * y)
    f = lambda v: f"{sf(v, 2)} m"
    return num(rng, f"An open tank standing on level ground is filled with water to a height of {H:g} m. Water squirts out horizontally from a small hole {y:g} m above the ground. How far from the tank does it land?{G10}", x,
               [(math.sqrt(dep * y), "Both the speed and the time of fall hold a factor of √2."), (2 * y, "That uses the height of the hole for the depth of the water above it as well."), (2 * dep, "That uses the depth of the hole for the height it falls as well."), (2 * math.sqrt(H * y), f"The hole is {dep:g} m below the surface, not {H:g} m."), (4 * dep * y, "That is the square of the distance."), (H, "That would be the distance from a hole halfway up."), (x * 1.41421, None)],
               f"The hole is {H:g} − {y:g} = {dep:g} m deep, so v = √(2 × 10 × {dep:g}) = {math.sqrt(20 * dep):.3g} m/s. Falling {y:g} m takes √(2 × {y:g}/10) = {math.sqrt(y / 5):.3g} s. The distance is {f(x)}.", None, f, gap=0.05, check=lambda v: f"To travel {f(v)} in the {n3(math.sqrt(y / 5))} s of the fall, the water would have to leave at {n3(v / math.sqrt(y / 5))} m/s. It leaves at {n3(math.sqrt(20 * dep))} m/s.", **PHY)


def fountain(rng, d):
    h, k = rng.choice([0.8, 1.25, 1.8, 3.2, 5, 7.2]), rng.choice([2, 3, 4, 5])
    v = math.sqrt(20 * h)
    dn = rng.choice([1, 2])
    V = v / k ** 2
    f = lambda x: f"{sf(x, 2)} m/s"
    if rng.random() < 0.5:
        return num(rng, f"The water of a fountain leaves a nozzle {dn} cm in diameter and rises {h:g} m above it. The pipe that feeds the nozzle is {dn * k} cm in diameter. How fast does the water move in the pipe? Ignore air resistance.{G10}", V,
                   [(v / k, "The area goes as the square of the diameter."), (v, "That is the speed in the nozzle."), (v * k ** 2, "The water is slower in the wider pipe."), (20 * h / k ** 2 if abs(20 * h - v) > 0.5 else None, "Take the square root: v² = 2gh."), (math.sqrt(10 * h) / k ** 2, "From ½v² = gh, v² = 2gh."), (V * 2, None), (V / 2, None)],
                   f"To rise {h:g} m the water leaves at √(2 × 10 × {h:g}) = {v:g} m/s. The pipe has {k}² = {k * k} times the area, so the water there moves at {v:g} ÷ {k * k} = {f(V)}.", None, f, check=lambda w: f"At {f(w)} in the pipe, the water would leave the nozzle {k * k} times as fast, at {n3(w * k * k)} m/s, and rise {n3((w * k * k) ** 2 / 20)} m, not {h:g} m.", **PHY)
    k2 = rng.choice([2, 3])
    h = rng.choice([0.5, 0.8, 1.2, 1.5, 2] if k2 == 2 else [0.1, 0.2, 0.25, 0.3, 0.4])      # 81 times 0.4 m is 32 m
    from fractions import Fraction as Fr
    r_ = {2: "half", 3: "one third of"}[k2]
    g = lambda x: f"{x:g} times as high"
    return num(rng, f"The water of a fountain rises {h:g} m above its nozzle. The nozzle is replaced by one with {r_} the diameter, and the pump still sends the same volume of water through it each second. How high does the water rise, compared with before? Ignore air resistance.", k2 ** 4,
               [(k2, "The area goes as the square of the diameter, and the height as the square of the speed."), (k2 ** 2, "The speed goes up by that factor. The height goes as the square of the speed."), (k2 ** 3, "Each step is a square: the area with the diameter, and the height with the speed."), (2 * k2 ** 2 if k2 == 3 else 12, None), (2 * k2 ** 4, "h = v²/(2g), so the factor of 2 is the same before and after."), (float(Fr(1, k2 ** 2)), "The same volume through a smaller opening must move faster.")],
               f"The opening has 1/{k2 ** 2} of the area, so the water leaves {k2 ** 2} times as fast. The height, v²/(2g), is {k2 ** 2}² = {k2 ** 4} times as great.", None, g, check=lambda w: f"Rising {n3(w)} times as high takes √{n3(w)} = {n3(math.sqrt(w))} times the speed. With 1/{k2 ** 2} of the area, the water leaves {k2 ** 2} times as fast.", **PHY)


hard("apphysics1",
     ("motion_1d", catching_up, 1), ("motion_1d", stop_to_stop, 1), ("motion_1d", speed_squared_line, 1),
     ("motion_2d", over_the_wall, 1), ("motion_2d", launcher_error, 1), ("motion_2d", ball_from_braking_cart, 1),
     ("newtons_laws", rope_between, 1), ("newtons_laws", scale_in_elevator, 1), ("newtons_laws", hanging_pair, 1), ("newtons_laws", pull_yourself_up, 1),
     ("friction_inclines", ramp_and_hanger, 1), ("friction_inclines", pushed_down_at_angle, 1), ("friction_inclines", stacked_blocks, 1), ("friction_inclines", pull_and_acceleration, 1),
     ("circular_gravity", banked_turn, 2), ("circular_gravity", swinging_in_circle, 1), ("circular_gravity", string_that_breaks, 1), ("circular_gravity", where_gravity_cancels, 1),
     ("work_power", climbing_power, 1), ("work_power", rope_and_friction, 1), ("work_power", kinetic_energy_graph, 2),
     ("energy_conservation", spring_patch_ramp, 1), ("energy_conservation", loop_the_loop, 1), ("energy_conservation", valley_with_rough_floor, 1), ("energy_conservation", falling_block_pulls, 1), ("energy_conservation", drop_on_spring, 1),
     ("impulse_momentum", stream_of_balls, 1), ("impulse_momentum", walk_on_raft, 1), ("impulse_momentum", triangle_pulse, 1),
     ("collisions", swinging_block, 1), ("collisions", slide_after_crash, 1), ("collisions", corner_crash, 1), ("collisions", bounce_back, 1),
     ("torque_equilibrium", walking_the_plank, 1), ("torque_equilibrium", where_they_stand, 1), ("torque_equilibrium", cable_and_beam, 1),
     ("rotational_dynamics", heavy_pulley, 1), ("rotational_dynamics", falling_rod, 1), ("rotational_dynamics", spool_experiment, 1),
     ("rotational_energy", roll_uphill, 1), ("rotational_energy", masses_on_a_rod, 1), ("rotational_energy", bucket_and_drum, 1),
     ("angular_momentum_orbits", dropped_ring, 1), ("angular_momentum_orbits", raise_an_orbit, 1), ("angular_momentum_orbits", ends_of_an_orbit, 1),
     ("shm_period", mass_of_the_tray, 1), ("shm_period", pendulum_error, 1), ("shm_period", two_clocks, 1),
     ("shm_energy", clay_on_oscillator, 1), ("shm_energy", riding_without_slipping, 1), ("shm_energy", energy_split, 1),
     ("pressure_buoyancy", loaded_raft, 1), ("pressure_buoyancy", lowered_into_beaker, 1), ("pressure_buoyancy", third_weighing, 1), ("pressure_buoyancy", two_liquids_in_tube, 1),
     ("fluid_flow", up_to_the_next_floor, 1), ("fluid_flow", hole_in_the_tank, 1), ("fluid_flow", fountain, 1))


# =================================================================== AP ENVIRONMENTAL SCIENCE

ENV = {"tags": ["environmental_science"]}


def shown(rng, prompt, val, wrong, why, stim=None, f=sf, *, check=None, **kw):
    """:func:`num`, with each ``check`` note worked out from the value as it is printed: "20% of the 662
    survivors would be 132", not the 131 that an unrounded 19.8% gives."""
    def printed(v):
        m = re.search(r"\d[\d,]*(?:\.\d+)?", f(v))
        p = float(m[0].replace(",", "")) if m else 0
        return check(p if p and abs(p - v) <= 0.06 * abs(v) else v)
    return num(rng, prompt, val, wrong, why, stim, f, check=printed if check else None, **kw)


def tradeoff(name, items):
    """Which drawback does a named solution bring? ``items``: (setting, right, wrong pairs, why).
    Each skill's list has a name of its own, so that the review log follows each one's text."""
    def family(rng, d):
        setting, right, wrong, why = rng.choice(items)
        return words(rng, f"{setting} Which drawback of this choice should they plan for?", right, wrong, why, None, est=80, **ENV)
    family.__name__ = f"tradeoff_{name}"
    return family


# ------------------------------------------------------------------- Unit 1

def what_limits_algae(rng, d):
    place, stuff = rng.choice([("a lake", "algae"), ("a bay", "algae"), ("a pond", "duckweed"), ("a reservoir", "algae")])
    kind = rng.choice(["P", "N", "both"])
    c = rng.randint(4, 9)
    j = lambda v: round(v * rng.uniform(0.9, 1.1), 1)
    none, up, more = lambda: j(c), lambda: j(c * 6), lambda: j(c * 6)
    vals = {"P": [none(), none(), up(), more()], "N": [none(), up(), none(), more()], "both": [none(), j(c * 1.1), j(c * 1.1), up()]}[kind]
    stim = table(f"Growth of {stuff} after three weeks", ["Nutrient added", "Mass (g/m²)"], list(zip(["None", "Nitrogen", "Phosphorus", "Both"], vals)))
    o = {"P": "Phosphorus is in short supply, and nitrogen is not", "N": "Nitrogen is in short supply, and phosphorus is not", "both": "Both are in short supply, and neither helps alone", "none": "Neither is in short supply, and something else limits growth"}
    n = {"P": "Then phosphorus alone would raise growth and nitrogen alone would not.", "N": "Then nitrogen alone would raise growth and phosphorus alone would not.", "both": "Then growth would stay low until both were added.", "none": "Then no treatment, not even both nutrients, would raise growth."}
    return words(rng, f"Four large tubs were filled with water from {place}, with the {stuff} in it. One had nothing added, one nitrogen, one phosphorus, and one both. What do the results show about the nutrients in the water?", o[kind], [(o[k], n[k]) for k in o if k != kind],
                 {"P": f"Growth rose about sixfold with phosphorus, whether or not nitrogen was added, and nitrogen alone did nothing.", "N": "Growth rose about sixfold with nitrogen, whether or not phosphorus was added, and phosphorus alone did nothing.", "both": "Adding either one alone made almost no difference. Growth rose only when both were added."}[kind], stim, **ENV)


def shared_waters(rng, d):
    """Three species' tolerances for salt and temperature: at which site could all three live?"""
    sp = ["Crab", "Oyster", "Fish"]
    sal = [(rng.choice([5, 8, 10]), rng.choice([30, 32, 35])), (rng.choice([10, 12, 14]), rng.choice([26, 28, 30])), (rng.choice([0, 2, 5]), rng.choice([18, 20, 22]))]
    tmp = [(rng.choice([4, 6, 8]), rng.choice([28, 30, 32])), (rng.choice([2, 4, 6]), rng.choice([32, 34, 35])), (rng.choice([10, 12, 14]), rng.choice([24, 26, 27]))]
    lo_s, hi_s = max(a for a, _ in sal), min(b for _, b in sal)
    lo_t, hi_t = max(a for a, _ in tmp), min(b for _, b in tmp)
    good = (rng.randint(lo_s + 1, hi_s - 1), rng.randint(lo_t + 2, hi_t - 2))
    bad = [(rng.randint(hi_s + 2, hi_s + 7), rng.randint(lo_t + 2, hi_t - 2)), (rng.randint(max(0, lo_s - 7), lo_s - 2), rng.randint(lo_t + 2, hi_t - 2)), (rng.randint(lo_s + 1, hi_s - 1), rng.choice([rng.randint(lo_t - 7, lo_t - 2), rng.randint(hi_t + 2, hi_t + 6)]))]
    ok = lambda s_, t_, i: sal[i][0] <= s_ <= sal[i][1] and tmp[i][0] <= t_ <= tmp[i][1]
    lab = lambda x: f"Salinity {x[0]} parts per thousand, {x[1]}°C"
    def note(x):
        s_, t_ = x
        out = [f"The {sp[i].lower()} needs a salinity of {sal[i][0]} to {sal[i][1]}, not {s_}." for i in range(3) if not sal[i][0] <= s_ <= sal[i][1]]
        out += [f"The {sp[i].lower()} needs {tmp[i][0]} to {tmp[i][1]}°C, not {t_}°C." for i in range(3) if not tmp[i][0] <= t_ <= tmp[i][1]]
        return " ".join(out)
    return words(rng, "The table gives the salinity (parts per thousand) and the water temperature (°C) that three species of an estuary can stand. At which site could all three live?", lab(good), [(lab(b), note(b)) for b in bad],
                 f"All three can stand a salinity from {lo_s} to {hi_s} and a temperature from {lo_t} to {hi_t}°C. Only this site is inside both ranges.",
                 table("What each species can stand", ["Species", "Salinity", "Temp. (°C)"], [[sp[i], f"{sal[i][0]} to {sal[i][1]}", f"{tmp[i][0]} to {tmp[i][1]}"] for i in range(3)]), **ENV)


def land_and_productivity(rng, d):
    A = rng.sample([("Forest", rng.choice([900, 1000, 1200])), ("Grassland", rng.choice([500, 600, 700])), ("Marsh", rng.choice([1800, 2000, 2400])), ("Desert scrub", rng.choice([60, 80, 100]))], 4)
    area = {"Forest": rng.choice([20, 30, 40]), "Grassland": rng.choice([60, 80, 100]), "Marsh": rng.choice([5, 8, 10]), "Desert scrub": rng.choice([200, 300, 400])}
    tot = {n: area[n] * p for n, p in A}
    o = sorted(tot, key=lambda n: -tot[n])
    if tot[o[0]] < 1.12 * tot[o[1]]:
        raise Degenerate
    big, best = max(area, key=area.get), max(A, key=lambda x: x[1])[0]
    if rng.random() < 0.5:
        return words(rng, "The table gives the area of each kind of land in a region and its net primary productivity, the plant matter it adds in a year. Which kind of land adds the most plant matter in the region as a whole?", o[0],
                     [(n, f"{area[n]} km² × {dict(A)[n]:,} t/km² = {tot[n]:,} t." + (" It is the most productive for its size, but there is little of it." if n == best else " It covers the most land, but little grows on each square kilometer." if n == big else "")) for n in o[1:]],
                     f"Multiply the area by the productivity: " + ", ".join(f"{n} {tot[n]:,} t" for n, _ in A) + ".", table("Land in a region", ["Land", "Area (km²)", "NPP (t/km²)"], [[n, area[n], f"{p:,}"] for n, p in A]), **ENV)
    lose, km = "Marsh", rng.choice([1, 2, 3, 4])
    if km >= area["Marsh"]:
        raise Degenerate
    p = dict(A)
    need = km * p["Marsh"] / p["Grassland"]
    f = lambda v: f"{sf(v, 2)} km²"
    return shown(rng, f"The table gives the area of each kind of land in a region and its net primary productivity, the plant matter it adds in a year. A plan would drain {km} km² of {lose.lower()}. How much new grassland would have to be made to replace the plant matter that is lost each year?", need,
               [(km, "Marsh adds more plant matter than grassland on the same area."), (km * p["Grassland"] / p["Marsh"], "The ratio is upside down: it takes more grassland, not less."), (km * area["Grassland"] / area["Marsh"], "The areas in the region do not matter here; the productivity does."), (need * 2, None), (km * p["Marsh"] / p["Forest"], "That is the area of forest that would be needed."), (need / 2 if need / 2 > km * 1.1 else None, None), (need + km, "The marsh is gone; it does not have to be replaced twice.")],
               f"The marsh adds {km} × {p['Marsh']:,} = {km * p['Marsh']:,} t a year. Grassland adds {p['Grassland']} t on each km², so {km * p['Marsh']:,} ÷ {p['Grassland']} = {f(need)} is needed.", table("Land in a region", ["Land", "Area (km²)", "NPP (t/km²)"], [[n, area[n], f"{q:,}"] for n, q in A]), f, check=lambda v: f"{f(v)} of grassland would add {n3(v * p['Grassland'])} t a year. The {km} km² of marsh adds {km * p['Marsh']:,} t.", **ENV)


def how_long_it_stays(rng, d):
    what, place = rng.choice([("water", "a lake"), ("nitrogen", "the soil of a field"), ("carbon", "the soil of a forest"), ("phosphorus", "a wetland")])
    unit = {"water": "million m³", "nitrogen": "t", "carbon": "t", "phosphorus": "kg"}[what]
    flow = rng.choice([20, 25, 40, 50, 80, 100])
    yrs = rng.choice([3, 4, 5, 6, 8, 12, 15])
    stock = flow * yrs
    ins = rng.choice([v for v in (10, 15, 20, 30) if v < flow])
    a, b = flow - ins, ins
    if rng.random() < 0.5:
        return shown(rng, f"{place[0].upper() + place[1:]} holds {stock:,} {unit} of {what}, and the amount does not change from year to year. Each year {a} {unit} enter from one source and {b} {unit} from another. On average, how long does {what} stay there?", yrs,
                   [(stock / a, f"That uses only the first source. The other {b} {unit} a year pass through as well."), (stock / b, f"That uses only the second source. The other {a} {unit} a year pass through as well."), (stock / abs(a - b) if a != b else None, "The two sources add; neither takes anything away."), (stock / (2 * flow), "What enters equals what leaves; count the flow once."), (flow / stock * 100, "Divide the amount held by the flow, not the flow by the amount held."), (yrs + 4, None), (yrs * 0.7, None)],
                   f"The flow in is {a} + {b} = {flow} {unit} a year, and the same amount leaves. {stock:,} ÷ {flow} = {yrs} years.", None, u("years"), check=lambda v: f"Staying {n3(v)} years with {flow} {unit} entering each year would mean {n3(v * flow)} {unit} held, not {stock:,}.", **ENV)
    cut = rng.choice([0.5, 0.25, 0.75, 0.2])
    new = flow * (1 - cut)
    ans = new * yrs
    return shown(rng, f"{place[0].upper() + place[1:]} holds {stock:,} {unit} of {what}. Each year {flow} {unit} enter and {flow} {unit} leave. The amount that leaves in a year is always the same fraction of what is there. If the inflow is cut by {cut * 100:.0f}% for good, at what amount will the {what} level off?", ans,
               [(stock * 0.25 if abs(cut - 0.5) < 0.01 else None, None), (stock * cut if abs(cut - 0.5) > 0.01 else None, f"The inflow is cut by {cut * 100:.0f}%, so {100 - cut * 100:.0f}% of it remains."), (stock, "With less coming in, the old amount cannot be kept up."), (0.001, "It falls until the outflow matches the new inflow, not to nothing."), (new, "That is the new flow each year, not the amount held."), (stock - flow * cut, "That is the amount after one year. It goes on falling."), (ans * 1.3, None), (ans / 1.6, None)],
               f"Each year 1/{yrs} of the amount leaves. It levels off when that equals the new inflow, {new:g} {unit}: {new:g} × {yrs} = {ans:g} {unit}. A cut of {cut * 100:.0f}% in the inflow ends as a cut of {cut * 100:.0f}% in the amount.", None, lambda v: "None is left" if v < 0.01 else u(unit)(v), check=lambda v: f"At {n3(v)} {unit}, 1/{yrs} of the amount would be {n3(v / yrs)} {unit} leaving each year, with {new:g} entering. The amount would still {'fall' if v > ans else 'rise'}.", **ENV)


def nitrogen_budget(rng, d):
    fert, legume, rain = rng.choice([90, 100, 120, 140, 150]), rng.choice([10, 15, 20, 30]), rng.choice([5, 8, 10])
    crop, gas = rng.choice([60, 70, 80, 90]), rng.choice([10, 12, 15, 20])
    left = fert + legume + rain - crop - gas
    if left < 20:
        raise Degenerate
    want = rng.choice(["leach", "cut"])
    stim = table("Nitrogen in a corn field (kg/ha each year)", ["Path", "Amount"], [["Fertilizer", fert], ["Fixed by bacteria", legume], ["From rain", rain], ["Taken away in the crop", crop], ["Lost to the air as gas", gas]])
    f = lambda v: f"{v:.0f} kg/ha"
    if want == "leach":
        return shown(rng, "The amount of nitrogen in the soil of a corn field stays the same from year to year. The table gives all of the paths by which nitrogen enters and leaves except one: washing out in water. How much is washed out each year?", left,
                   [(fert - crop, "Bacteria, rain and loss to the air count as well."), (fert - crop - gas, "Bacteria and rain add nitrogen too."), (fert + legume + rain - crop, "Some leaves as gas."), (fert + legume + rain + gas - crop, "Loss to the air takes nitrogen out of the soil."), (crop + gas, "That is what leaves by the other paths."), (left * 1.4, None), (left / 1.5, None)],
                   f"In: {fert} + {legume} + {rain} = {fert + legume + rain}. Out by the paths listed: {crop} + {gas} = {crop + gas}. The soil neither gains nor loses, so {f(left)} is washed out.", stim, f, check=lambda v: f"If {v:.0f} kg/ha washed out, {crop + gas + v:.0f} would leave in all, and {fert + legume + rain} enters. The soil would {'lose' if v > left else 'gain'} nitrogen every year.", **ENV)
    goal = rng.choice([10, 15, 20])
    if left - goal < 10:
        raise Degenerate
    ans = fert - (left - goal)
    return shown(rng, f"The amount of nitrogen in the soil of a corn field stays the same from year to year. The table gives all of the paths by which nitrogen enters and leaves except washing out in water. How much fertilizer would the farmer use if only {goal} kg/ha were to wash out, with the other paths unchanged?", ans,
               [(fert - goal, f"{goal} kg/ha is what may still wash out, not the cut in fertilizer."), (left - goal, "That is the cut in fertilizer, not the amount that is used."), (crop + goal, "Bacteria and rain supply some of the nitrogen, and some is lost as gas."), (crop + gas + goal, "Bacteria and rain supply some of the nitrogen."), (fert - left, "That would leave nothing to wash out."), (ans * 1.25, None), (ans * 0.75, None)],
               f"Now {left} kg/ha washes out. To bring that down to {goal}, inputs must fall by {left - goal}: {fert} − {left - goal} = {f(ans)}.", stim, f, gap=0.04, check=lambda v: f"With {v:.0f} kg/ha of fertilizer, {neg(f'{v + legume + rain - crop - gas:.0f}')} kg/ha would be left over to wash out, not {goal}.", **ENV)


def field_to_plate(rng, d):
    grain = rng.choice([24, 30, 36, 40, 45, 60])            # GJ/ha of food energy
    need = 4.0                                              # GJ per person per year
    eff = rng.choice([5, 10, 20, 25])
    n = rng.choice([100, 200, 300, 500, 600])
    direct = n * need / grain
    meat = direct * 100 / eff
    f = lambda v: f"{sf(v, 2)} ha" if v < 100 else f"{v:,.0f} ha"
    share = rng.choice([25, 50, 75])
    mix = direct * (1 - share / 100) + meat * share / 100
    if rng.random() < 0.5:
        return shown(rng, f"One hectare of a grain crop yields {grain} GJ of food energy a year, and one person needs about {need:g} GJ a year. Animals fed on the grain turn {eff}% of its energy into meat. How much land would feed {n} people if {share}% of their food energy came from the meat and the rest from the grain?", mix,
                   [(direct, "That is the land needed if everyone ate only grain."), (meat, "That is the land needed if everyone ate only meat."), (direct * 1.5, None), (meat * 0.75, None), ((direct + meat) / 2 if share != 50 else None, "Weight the two kinds of food by their shares."), (direct * share / 100 + meat * (1 - share / 100) if share != 50 else None, "The shares of meat and grain are switched."), (direct * share / 100 + meat, "Only part of the food energy comes from meat."), (direct * (1 + share / 100), "Meat takes far more land, because most of the energy in the feed is lost."), (meat * share / 100, "The part of the food that comes from grain needs land too.")],
                   f"Eating only grain, {n} people need {n} × {need:g} ÷ {grain} = {f(direct)}. Meat takes {100 / eff:g} times as much land for the same energy. {100 - share}% of {direct:.4g} plus {share}% of {meat:.4g} is {f(mix)}.", None, f, est=130, check=lambda v: f"The grain eaten directly takes {n3(direct * (1 - share / 100))} ha, which leaves {n3(max(0, v - direct * (1 - share / 100)))} ha for meat. Meat for {share}% of the energy takes {n3(meat * share / 100)} ha.", **ENV)
    H = rng.choice([100, 200, 400, 500])
    a, b = H * grain / need, H * grain / need * eff / 100
    g = lambda v: f"{v:,.0f}"
    return shown(rng, f"One hectare of a grain crop yields {grain} GJ of food energy a year, and one person needs about {need:g} GJ a year. Animals fed on the grain turn {eff}% of its energy into meat. A district grows this grain on {H} ha and feeds all of it to animals. How many more people could it feed if they ate the grain instead of the meat?", a - b,
               [(a, "That is everyone the grain could feed. The meat already feeds some."), (b, "That is the number the meat feeds now."), (a * eff / 100 * 2, None), (H * grain * (1 - eff / 100), "That is the energy lost, in GJ; divide by what one person needs."), (a + b, "The same grain cannot be used twice."), ((a - b) / 2, None), (H * grain / 10 if abs(need - 10) > 1 else None, "Divide the energy by what one person needs.")],
               f"As grain: {H} × {grain} ÷ {need:g} = {a:,.0f} people. As meat, {eff}% of that: {b:,.0f}. The difference is {a - b:,.0f}.", None, g, gap=0.04, est=130, check=lambda v: f"As meat the grain feeds {b:,.0f} people, so that would make {b + v:,.0f} with the grain itself. The grain itself feeds {a:,.0f}.", **ENV)


def trees_for_a_plant(rng, d):
    grow = rng.choice([6, 8, 10, 12])                       # t dry wood /ha/yr
    out = rng.choice([1.1, 2.2, 3.3, 4.4, 5.5])             # million t CO2 per year
    per = grow * 0.5 * 44 / 12
    ha = out * 1e6 / per
    g = lambda v: f"{sf(v / 1000, 2)} thousand ha"
    return shown(rng, f"A new forest adds {grow} t of dry wood on each hectare in a year, and half of the mass of dry wood is carbon. A power plant gives off {out} million t of carbon dioxide a year. How much new forest would it take to hold the carbon from one year of the plant's emissions, using one year of growth? (12 t of carbon makes 44 t of carbon dioxide.)", ha,
               [(out * 1e6 / (grow * 0.5), "That compares carbon with carbon dioxide. Turn the carbon in the wood into carbon dioxide."), (out * 1e6 / (grow * 44 / 12), "Only half of the wood is carbon."), (out * 1e6 / grow, "Wood is not carbon dioxide: half of it is carbon, and 12 t of carbon makes 44 t of carbon dioxide."), (out * 1e6 / (grow * 0.5 * 12 / 44), "The factor for turning carbon into carbon dioxide is upside down."), (ha * 12 / 44, "The carbon has been turned into carbon dioxide twice."), (ha * 1.5, None)],
               f"One hectare stores {grow * 0.5:g} t of carbon a year, which was {grow * 0.5:g} × 44/12 = {per:.3g} t of carbon dioxide. {out * 1e6:,.0f} ÷ {per:.3g} ≈ {g(ha)}.", None, g, gap=0.06, est=130, check=lambda v: f"{g(v)} would take up {n3(v * per / 1e6)} million t of carbon dioxide in a year. The plant gives off {out} million t.", **ENV)


# ------------------------------------------------------------------- Unit 2

def four_islands(rng, d):
    area = [rng.choice([20, 40]), rng.choice([20, 40]), rng.choice([400, 600]), rng.choice([400, 600])]
    dist = [rng.choice([10, 15]), rng.choice([200, 250]), rng.choice([10, 15]), rng.choice([200, 250])]
    o = rng.sample(range(4), 4)
    pos = {o[i]: f"Island {i + 1}" for i in range(4)}
    stim = table("Four islands of one kind", ["Island", "Area (km²)", "Distance (km)"], [[i + 1, area[o[i]], dist[o[i]]] for i in range(4)])
    most = rng.random() < 0.5
    k = 2 if most else 1
    note = {0: "It is close to the mainland, so species arrive often, but it is small, so its populations are small and die out more often.", 3: "It is large, so few species die out, but it is far from the mainland, and few arrive.", 1: "It is small and far away: few species arrive, and many die out.", 2: "It is large and close to the mainland: many species arrive, and few die out."}
    named = lambda i: note[i].replace("It is", f"{pos[i]} is", 1)
    if rng.random() < 0.6:
        return words(rng, f"The table describes four islands with similar climates and their distance from the same mainland. Which island is likely to have the {'most' if most else 'fewest'} species of birds?", pos[k], [(pos[i], note[i]) for i in range(4) if i != k], f"{named(k)} Both effects work in the same direction there.", stim, **ENV)
    i = rng.choice([0, 3])                                  # one factor good, one bad
    lab = pos[i]
    other = pos[2]
    return grid(rng, f"The table describes four islands with similar climates and their distance from the same mainland. {other} has more species of birds than {lab}. What is the most likely reason?",
                ("More species die out on " + lab, "Fewer species arrive on " + lab) if i == 0 else ("Fewer species arrive on " + lab, "More species die out on " + lab), ("it is smaller", "it is farther from the mainland") if i == 0 else ("it is farther from the mainland", "it is smaller"),
                f"The two islands are at {'about the same distance from the mainland' if i == 0 else 'different distances from the mainland, and both are large'}.", f"Compare {lab} and {other} in the table: they differ mainly in {'area' if i == 0 else 'distance'}.", f"{named(i)} {other} differs from it mainly in {'area' if i == 0 else 'distance'}.", stim, **ENV)


def shrinking_habitat(rng, d):
    s0, tens = rng.choice([80, 120, 160, 200, 240, 400]), rng.choice([1, 2])
    a0 = rng.choice([5000, 20000, 60000, 100000])
    s1 = s0 / 2 ** tens
    a1 = a0 // 10 ** tens
    f = lambda v: f"{v:.0f}"
    lost = rng.random() < 0.5
    return shown(rng, f"Studies of the birds of one region show that a forest cut down to one tenth of its area keeps about half of its species in the end. A forest there of {a0:,} km² with {s0} species of birds is cut until {a1:,} km² is left. About how many species of birds should {'be lost' if lost else 'remain'} in the end?", s0 - s1 if lost else s1,
               [(s1 if lost else s0 - s1, f"That is the number that {'remain' if lost else 'are lost'}."), (s0 / 10 ** tens, f"That cuts the species to 1/{10 ** tens}, like the area. The number of species falls much more slowly." if not lost else None), (s0 * (1 - 1 / 10 ** tens), f"That cuts the species to 1/{10 ** tens}, like the area. The number of species falls much more slowly." if lost else None), (s0 / 2 if tens == 2 else s0 / 4, f"That halves the number {'once' if tens == 2 else 'twice'}. The area falls to one tenth {'twice' if tens == 2 else 'only once'}." if tens == 2 or not lost else None), (s0 * 0.75 if tens == 1 else s0 / 3, None), (s0 / 5, None), (s0 * 0.9, None)],
               f"{a0:,} to {a1:,} km² is a fall to 1/{10 ** tens}{', which is one tenth twice over' if tens == 2 else ''}. {s0} is halved {'twice' if tens == 2 else 'once'}: {s1:.0f} species remain and {s0 - s1:.0f} are lost.", None, f, gap=0.04, check=lambda v: f"{'Losing' if lost else 'Keeping'} {f(v)} of {s0} species would leave {100 * (1 - v / s0 if lost else v / s0):.0f}% of them. {'Two falls' if tens == 2 else 'One fall'} to one tenth of the area leave{'' if tens == 2 else 's'} {100 / 2 ** tens:.0f}%.", **ENV)


def resistant_few(rng, d):
    who, stress = rng.choice([("frogs", "a fungus"), ("ash trees", "a beetle"), ("bats", "a new disease"), ("wild sheep", "a lung disease"), ("oysters", "a parasite")])
    N, p = rng.choice([2000, 5000, 10000, 20000]), rng.choice([2, 4, 5, 10, 20])
    kr, kn = rng.choice([10, 20, 25]), rng.choice([80, 90, 95])
    r, n = N * p / 100 * (1 - kr / 100), N * (1 - p / 100) * (1 - kn / 100)
    x = 100 * r / (r + n)
    f = lambda v: f"{v:.0f}%"
    return shown(rng, f"In a population of {N:,} {who}, {p}% carry a gene variant that helps them survive {stress}. The {stress[2:]} kills {kn}% of those without the variant and {kr}% of those with it. About what percent of the survivors carry the variant?", x,
               [(p, "The share changes, because the two groups do not die at the same rate."), (100 - kr, "That is the share of carriers that survive."), (100 * r / N, "Divide by the survivors, not by the whole population at the start."), (100 - x, "That is the share of survivors without the variant."), (100 * (1 - kr / 100) / (2 - kr / 100 - kn / 100), "The two groups were not the same size at first."), (x * 1.3 if x < 70 else None, None), (x * 0.7, None)],
               f"Carriers: {N * p // 100:,} at first, {r:,.0f} left. Others: {N - N * p // 100:,} at first, {n:,.0f} left. {r:,.0f} ÷ {r + n:,.0f} = {f(x)}.", None, f, gap=0.06, check=lambda v: f"{f(v)} of the {r + n:,.0f} survivors would be {v / 100 * (r + n):,.0f}. Of the carriers, {r:,.0f} are left.", **ENV)


# ------------------------------------------------------------------- Unit 3

def when_equal(rng, d):
    ta, tb = rng.choice([(20, 40), (20, 60), (25, 50), (14, 28), (10, 20), (35, 70), (14, 70), (30, 60), (20, 30)])
    P = rng.choice([5, 8, 10, 12, 20])
    k = rng.choice([1, 2, 3])                               # P_b / P_a = 2^k
    t = k / (1 / ta - 1 / tb)
    if abs(t - round(t)) > 1e-9 or t > 210 or t % ta or t % tb and tb != 2 * ta and tb != 3 * ta:
        raise Degenerate
    ra, rb = 70 / ta, 70 / tb
    if abs(ra * 10 - round(ra * 10)) > 1e-6 or abs(rb * 100 - round(rb * 100)) > 1e-6:
        raise Degenerate
    f = u("years")
    return shown(rng, f"Country A has {P} million people and grows by {ra:g}% a year. Country B has {P * 2 ** k} million and grows by {rb:g}% a year. If these rates hold, about how long will it be before the two have the same number of people?", t,
               [(k * ta, "That is how long A takes to reach B's present size. B grows as well."), (k * tb, "That is how long B takes to grow by that factor."), (ta, "That is one doubling of A."), (100 * (2 ** k - 1) / (ra - rb) if 100 * (2 ** k - 1) / (ra - rb) < 400 else None, "Growth is compounded; the gap does not close by the same amount each year."), (t * 1.4, None), (t / 2, None), (tb if abs(tb - t) > 1 else None, "That is one doubling of B.")],
               f"By the rule of 70, A doubles in {ta} years and B in {tb}. In {t:.0f} years A doubles {t / ta:g} times, to {P * 2 ** (t / ta):,.0f} million, and B {t / tb:.3g} time{'s' if t / tb != 1 else ''}, to {P * 2 ** k * 2 ** (t / tb):,.0f} million.", None, f, gap=0.06, check=lambda v: f"After {f(v)} A would have about {n3(P * 2 ** (v / ta))} million people and B about {n3(P * 2 ** (k + v / tb))} million.", **ENV)


def with_migration(rng, d):
    b, dd = rng.choice([12, 14, 18, 22, 25, 30]), rng.choice([6, 7, 8, 9, 10, 11])
    N = rng.choice([2, 4, 5, 10, 20])                       # millions
    if rng.random() < 0.5:
        m = rng.choice([-8, -6, -5, -4, 2, 4, 5, 6])        # per 1,000
        g = (b - dd + m) / 10
        t = 70 / g if g > 0.3 else 0
        if not t or abs(t - round(t)) > 1e-6:
            raise Degenerate
        return shown(rng, f"In a country of {N} million people there are {b} births and {dd} deaths each year for every 1,000 people. Each year {abs(m) * N * 1000:,} more people {'leave than arrive' if m < 0 else 'arrive than leave'}. If this goes on, about how long will the population take to double?", t,
                   [(700 / (b - dd), "People who move count as well."), (700 / (b - dd - m) if b - dd - m > 0 else None, f"{'Leaving takes people away' if m < 0 else 'Arriving adds people'}: the sign is wrong."), (700 / b, "Deaths and migration count as well."), (70 / (b - dd + m), "Rates for every 1,000 have to be divided by 10 to give percent."), (t * 1.5, None), (t / 2, None), (100 / g, "A population that grows by a percent each year doubles in about 70 ÷ the rate, not 100.")],
                   f"Migration is {abs(m) * N * 1000:,} ÷ {N} million = {abs(m)} for every 1,000. {b} − {dd} {'−' if m < 0 else '+'} {abs(m)} = {b - dd + m} for every 1,000, or {g:g}%. 70 ÷ {g:g} = {t:.0f} years.", None, u("years"), check=lambda v: f"Doubling in {n3(v)} years takes a growth of about 70 ÷ {n3(v)} = {n3(70 / v)}% a year. Births, deaths and migration together give {g:g}%.", **ENV)
    need = (b - dd) * N * 1000
    f = lambda v: f"{v:,.0f} more people must leave than arrive"
    return shown(rng, f"In a country of {N} million people there are {b} births and {dd} deaths each year for every 1,000 people. What migration would keep the population the same size?", need,
               [(b * N * 1000, "Deaths make up for part of the births."), (dd * N * 1000, "That is the number of deaths."), ((b + dd) * N * 1000, "Births add people and deaths take them away, so subtract."), (need * 10, "The rates are for every 1,000 people, not for every 100."), (need / 10, "The rates are for every 1,000 people."), (need * 1.5, None), (need / 2, None)],
               f"Births exceed deaths by {b - dd} for every 1,000 people. In {N} million people that is {need:,.0f} a year, and as many must leave on balance.", None, f, check=lambda v: f"Births less deaths add {need:,.0f} people a year. With that many leaving, the population {'would still grow' if v < need else 'would fall'} by {n3(abs(v - need))} a year.", **ENV)


def momentum_of_youth(rng, d):
    tfr = 2.1
    young, old = rng.choice([38, 40, 42, 44]), rng.choice([3, 4, 5])
    y2, o2 = rng.choice([15, 16, 17]), rng.choice([20, 22, 24])
    A_young = rng.random() < 0.5
    rows = [["Country A", tfr, young if A_young else y2, old if A_young else o2], ["Country B", tfr, y2 if A_young else young, o2 if A_young else old]]
    k = "Country A" if A_young else "Country B"
    j = "Country B" if A_young else "Country A"
    return grid(rng, "Women in the two countries in the table now have, on average, just enough children to replace themselves and their partners. Death rates at each age are alike, and few people move. Which population will grow more over the next 30 years, and why?",
                (k, j), ("more of its people have yet to reach the age of having children", "a larger share of its people are old and living longer"),
                "Compare the share of people under 15. They will become parents in the next 30 years.", "Old people do not add births; a large share of them means more deaths.",
                f"With {young}% of its people under 15, {k} will have many new parents for decades. Even at about two children each, births will outnumber deaths until the age groups even out.",
                table("Two countries: children for each woman, and percent of people under 15 and over 64", ["", "Children", "< 15", "> 64"], rows), **ENV)


def life_table(rng, d):
    kind = rng.choice(["I", "II", "III"])
    start = 1000
    if kind == "I":
        l = [1000, rng.randint(960, 980), rng.randint(920, 945), rng.randint(840, 880), rng.randint(240, 340)]
    elif kind == "II":
        f_ = rng.choice([0.5, 0.6, 0.7])
        l = [round(start * f_ ** i) for i in range(5)]
    else:
        l = [1000, rng.randint(40, 80), rng.randint(28, 36), rng.randint(20, 26), rng.randint(12, 18)]
    stim = table("Of 1,000 born, number still alive", ["Fifth of life span", "Alive"], [[n, f"{v:,}"] for n, v in zip(["Birth", "End of 1st", "End of 2nd", "End of 3rd", "End of 4th"], l)])
    o = {"I": ("It has few young and cares for them for a long time", "Then most of the young would live, and most deaths would come late in life."), "II": ("Its chance of dying is about the same at every age", "Then the same fraction would die in each period."),
         "III": ("It has a great many young and gives them little care", "Then most would die in the first period."), "x": ("It has few young and gives them little care", "Few young with little care would leave almost no survivors to replace the parents, and the table does not fit that.")}
    frac = [1 - l[i + 1] / l[i] for i in range(4)]
    return words(rng, "The table follows 1,000 animals of one species from birth. Which statement most likely describes the species?", o[kind][0], [(v[0], v[1]) for k, v in o.items() if k != kind],
                 {"I": f"Only {100 * frac[0]:.0f}% die in the first period, and most deaths come near the end of the life span. That goes with few young and long care.", "II": f"About {100 * frac[0]:.0f}% of those still alive die in every period, young or old.", "III": f"About {100 * frac[0]:.0f}% die in the first period, and the few that are left live long. That goes with many young and little care."}[kind], stim, **ENV)


def crowding_or_weather(rng, d):
    dens = [10, 20, 40, 80]
    j = lambda v: max(1, round(v + rng.uniform(-1.4, 1.4)))
    a = rng.choice([4, 5, 6])
    rise = [j(a * m_) for m_ in (1, 2, 4, 7)]
    level = rng.choice([18, 22, 26])
    flat = [level + rng.randint(-2, 2) for _ in range(4)]
    first_up = rng.random() < 0.5
    rows = [[n, *(x if first_up else x[::-1])] for n, x in zip(dens, zip(rise, flat))]
    right, bad = ("Cause 1", "Cause 2") if first_up else ("Cause 2", "Cause 1")
    return grid(rng, "The table shows the percent of the voles in four meadows that died of two causes in one year. Which cause can by itself hold a vole population near a steady size, and what kind of cause is it likely to be?",
                (right, bad), ("a disease that spreads by contact", "a hard frost in spring"),
                f"{bad} takes about the same share of the voles at every density, so it does not press harder on a crowded population.", "A frost kills about the same share whether voles are crowded or not. Contact between animals grows with crowding.",
                f"The share killed by {right} rises from {rise[0]}% to {rise[-1]}% as voles become more crowded. That slows growth when numbers are high and lets it recover when they are low. Disease acts this way.",
                table("Deaths of voles (%)", ["Voles per ha", "Cause 1", "Cause 2"], rows), join=", ", **ENV)


# ------------------------------------------------------------------- Unit 4

def over_the_mountain(rng, d):
    T0 = rng.choice([20, 22, 24, 25, 28, 30])
    base, top = rng.choice([1, 1.5, 2]), rng.choice([3, 3.5, 4])
    dry, wet = 10, rng.choice([5, 6])
    peak = T0 - dry * base - wet * (top - base)
    end = peak + dry * top
    f = lambda v: neg(f"{v:g}°C")
    if rng.random() < 0.6:
        return shown(rng, f"Air at sea level on the ocean side of a mountain is at {T0}°C. As it rises it cools by {dry}°C for each kilometer until clouds form at {base:g} km, and by {wet}°C for each kilometer above that, while it rains. It crosses the top at {top:g} km and comes down on the other side, warming by {dry}°C for each kilometer. What is its temperature when it reaches sea level again?", end,
                   [(T0, "Condensing water released heat on the way up, so the air ends warmer than it began."), (peak, "That is the temperature at the top."), (peak + wet * top, "The air is dry on the way down, so it warms at the faster rate."), (T0 + dry * top - wet * top if abs(T0 + (dry - wet) * top - end) > 0.4 else None, "Below the clouds the rising air cooled at the faster rate."), (T0 - (end - T0), "The air ends warmer than it began, not cooler."), (end + 5, None), (end - 4, None)],
                   f"At the base of the clouds: {T0} − {dry * base:g} = {neg(f'{T0 - dry * base:g}')}°C. At the top: {neg(f'{T0 - dry * base:g}')} − {wet * (top - base):g} = {f(peak)}. Back at sea level: {neg(f'{peak:g}')} + {dry * top:g} = {f(end)}. The far side is warmer and drier.", None, f, gap=0.02, est=130, below_zero=True, check=lambda v: f"At the top the air is at {f(peak)}. Coming down {top:g} km it warms by {dry * top:g} degrees, not by {n3(v - peak)}.", **ENV)
    return grid(rng, f"Moist air rises over a mountain range from the ocean side and comes down on the other side. It cools by {wet}°C for each kilometer while water condenses in it and changes by {dry}°C for each kilometer while it is dry. How does the air at sea level on the far side compare with the air at sea level on the ocean side?",
                ("It is warmer", "It is cooler"), ("condensing water gave off heat that the air kept", "it spent more time at the cold heights near the top"),
                "The air cools slowly while it rains and warms quickly as it comes down.", "Time does not matter here. The rates of cooling and warming do.",
                f"On the way up, part of the cooling is only {wet}°C for each kilometer because condensing water releases heat. On the way down it is all {dry}°C for each kilometer, so the air gains more than it lost. The far side is also drier: a rain shadow.", **ENV)


def soil_in_a_jar(rng, d):
    H = rng.choice([80, 100, 120, 50])                      # mm of settled soil
    pct = rng.choice([(40, 40, 20), (60, 30, 10), (20, 20, 60), (70, 20, 10), (30, 50, 20), (10, 30, 60), (20, 65, 15), (45, 15, 40), (90, 5, 5)])
    s_, si, c = pct
    hs = [H * p / 100 for p in pct]
    if any(h != int(h) for h in hs):
        raise Degenerate
    a, b = int(hs[0]), int(hs[0] + hs[1])
    f = lambda v: f"{v:.0f} L"
    goals = [g for g in (36, 40, 50, 55, 60, 64, 70, 75, 80) if g >= s_ + 10 and 100 * (g - s_) % (100 - g) == 0 and 100 * (g - s_) <= 120 * (100 - g)]
    if goals and rng.random() < 0.6:
        goal = rng.choice(goals)
        add = 100 * (goal - s_) // (100 - goal)
        return shown(rng, f"A student shakes soil with water in a jar and lets it settle. Sand settles first, then silt, then clay. Measured from the bottom of the jar, the top of the sand is at {a} mm, the top of the silt at {b} mm, and the top of the clay at {H} mm. How much sand must be mixed into each 100 L of this soil to make it {goal}% sand by volume? Assume that the volumes add.", add,
                   [(goal - s_, "That much sand makes the whole larger as well, so the share of sand comes out below the goal."), (goal, f"The soil holds {s_} L of sand in 100 L already, and what is added makes the whole larger."), (100 * (goal - s_) / goal, None), (100 * (goal - s_) / (100 - s_), None), (add * 1.5, None), (add * 2, None), (add / 2, None)],
                   f"The sand layer is {a} mm of {H} mm, so 100 L of soil holds {s_} L of sand. With x more, (_S + x) ÷ (100 + x) = {goal / 100:g}, which gives x = {add} L.".replace("_S", str(s_)), None, f, gap=0.06, check=lambda v: f"With {f(v)} more, {s_ + round(v)} L of the {100 + round(v)} L would be sand: {100 * (s_ + round(v)) / (100 + round(v)):.0f}%, not {goal}%.", est=130, **ENV)
    kind = "sandy" if s_ >= 60 else "clay" if c >= 60 else None
    if not kind:
        raise Degenerate
    good = "It drains quickly and holds few nutrients" if kind == "sandy" else "It drains slowly and holds many nutrients"
    opt = [("It drains quickly and holds few nutrients", "That goes with a soil that is mostly sand."), ("It drains slowly and holds many nutrients", "That goes with a soil that is mostly clay."), ("It drains quickly and holds many nutrients", "The large particles that let water through hold on to few nutrients."), ("It drains slowly and holds few nutrients", "The tiny particles that slow water down have much surface to hold nutrients.")]
    return words(rng, f"A student shakes soil with water in a jar and lets it settle. Sand settles first, then silt, then clay. Measured from the bottom of the jar, the top of the sand is at {a} mm, the top of the silt at {b} mm, and the top of the clay at {H} mm. How is this soil likely to behave in a garden?", good, [o for o in opt if o[0] != good],
                 f"The soil is {s_}% sand, {si}% silt and {c}% clay. " + ("Water runs quickly through the large spaces between sand grains, and sand has little surface to hold nutrients." if kind == "sandy" else "Clay particles are tiny. They leave small spaces, through which water moves slowly, and have a great deal of surface to hold nutrients."), None, **ENV)


def paved_watershed(rng, d):
    A = rng.choice([2, 4, 5, 8, 10])                        # km²
    rain = rng.choice([20, 25, 30, 40, 50])                 # mm
    p0, p1 = rng.choice([(10, 40), (10, 50), (5, 30), (20, 60), (15, 45), (10, 30)])
    rs, rh = rng.choice([(0.1, 0.9), (0.2, 0.9), (0.2, 1.0), (0.1, 1.0)])
    coef = lambda p: (p * rh + (100 - p) * rs) / 100
    V = lambda p: A * 1e6 * rain / 1000 * coef(p)
    extra = V(p1) - V(p0)
    f = lambda v: f"{v:,.0f} m³"
    if rng.random() < 0.6:
        return shown(rng, f"In a watershed of {A} km², {rh * 100:.0f}% of the rain that falls on roofs and pavement runs off, and {rs * 100:.0f}% of the rain that falls on other land. Building raises the share of roofs and pavement from {p0}% to {p1}% of the area. By how much does the runoff from a {rain} mm rainstorm rise?", extra,
                   [(V(p1), "That is all of the runoff afterward; take away the runoff from before."), (A * 1e6 * rain / 1000 * (p1 - p0) / 100, "Some rain ran off that land before it was built on."), (A * 1e6 * rain / 1000 * (p1 - p0) / 100 * rh if rh < 1 else V(p0), "Some rain ran off that land before it was built on." if rh < 1 else "That is the runoff from before."), (extra / 1000, "A square kilometer is a million square meters."), (extra * 1.5, None), (extra / 2, None), (A * 1e6 * rain / 1000, "That is all of the rain.")],
                   f"The change is on {p1 - p0}% of {A} km², or {A * (p1 - p0) * 10000:,} m². {rain} mm on it is {A * (p1 - p0) * 10000 * rain / 1000:,.0f} m³, of which {rh * 100:.0f}% runs off and not {rs * 100:.0f}%: {rh - rs:.1f} × {A * (p1 - p0) * 10000 * rain / 1000:,.0f} = {f(extra)}.", None, f, est=130, check=lambda v: f"The {A * (p1 - p0) * 10000 * rain / 1000:,.0f} m³ of rain on the land that was built on would have to give {100 * v / (A * (p1 - p0) * 10000 * rain / 1000):.0f}% of itself as extra runoff. The share that runs off goes from {rs * 100:.0f}% to {rh * 100:.0f}%.", **ENV)
    ratio = coef(p1) / coef(p0)
    g = lambda v: f"{sf(v, 2)} times as much"
    return shown(rng, f"In a watershed, {rh * 100:.0f}% of the rain that falls on roofs and pavement runs off, and {rs * 100:.0f}% of the rain that falls on other land. Building raises the share of roofs and pavement from {p0}% to {p1}% of the area. How much runoff does the same rainstorm give, compared with before?", ratio,
               [(p1 / p0, "The rest of the land gives some runoff too."), (rh / rs, "That compares pavement with other land, not the whole watershed before and after."), (1 + (p1 - p0) / 100, "The runoff grows by more than the share of land that changes."), (ratio * 1.4, None), (1 / ratio, "Building raises the runoff; it does not lower it."), ((ratio + 1) / 2, None)],
               f"Before: {p0 / 100:g}({rh:g}) + {1 - p0 / 100:g}({rs:g}) = {coef(p0):.3g} of the rain runs off. After: {p1 / 100:g}({rh:g}) + {1 - p1 / 100:g}({rs:g}) = {coef(p1):.3g}. The ratio is {sf(ratio, 2)}.", None, g, gap=0.06, check=lambda v: f"That would take {n3(100 * v * coef(p0))}% of all the rain running off, against {n3(100 * coef(p0))}% before. The new share is {n3(100 * coef(p1))}%.", **ENV)


def losing_ground(rng, d):
    loss, form = rng.choice([14, 18, 20, 26, 30, 39, 52]), rng.choice([1, 2, 4])
    net = loss - form
    cm = rng.choice([2, 4, 5, 10])
    t = 130 * cm / net                                      # 1 cm over 1 ha at 1.3 t/m³ is 130 t
    f = u("years", 2)
    if rng.random() < 0.6:
        return shown(rng, f"Erosion takes {loss} t of soil from each hectare of a sloping field every year, and {form} t forms. The soil has a mass of 1.3 t for each cubic meter. About how long will it take the field to lose {cm} cm of soil? (1 ha = 10,000 m²)", t,
                   [(130 * cm / loss, "New soil forms while the old is lost."), (130 * cm / (loss + form), "New soil makes up for part of the loss; subtract it."), (100 * cm / net, "A cubic meter of this soil has a mass of 1.3 t, not 1 t."), (100 * cm / 1.3 / net, "Multiply the volume by 1.3 t to get the mass."), (t * 10, None), (t / 10, None), (t * 1.6, None)],
                   f"{cm} cm over a hectare is {cm / 100:g} × 10,000 = {cm * 100:,} m³, or {130 * cm:,} t. The field loses {loss} − {form} = {net} t a year on balance: {130 * cm:,} ÷ {net} = {f(t)}.", None, f, check=lambda v: f"In {f(v)} the field would lose {n3(net * v)} t on balance. The top {cm} cm of a hectare has a mass of {130 * cm:,} t.", **ENV)
    cut = rng.choice([50, 60, 75, 80, 90])
    new = loss * (100 - cut) / 100
    if abs(new - form) < 0.3:
        raise Degenerate
    ok = new < form
    return grid(rng, f"Erosion takes {loss} t of soil from each hectare of a sloping field every year, and {form} t forms. Terraces would cut the erosion by {cut}%. With terraces, will the field still lose soil on balance?",
                ("No" if ok else "Yes", "Yes" if ok else "No"), (f"erosion would be {new:.3g} t a year and {form} t forms", f"erosion would be {loss - new:.3g} t a year and {form} t forms"),
                f"Compare the erosion that is left with the {form} t that forms.", f"{cut}% is the part that is prevented; {100 - cut}% is left.",
                f"{100 - cut}% of {loss} t is {new:.3g} t, which is {'less' if ok else 'more'} than the {form} t that forms each year.", **ENV)


# ------------------------------------------------------------------- Unit 5

IRRIGATION = [("furrow irrigation", 33), ("flood irrigation", 20), ("spray irrigation", 25), ("drip irrigation", 5)]      # percent lost; AP course description, 5.5


def switch_irrigation(rng, d):
    (a, la) = rng.choice(IRRIGATION[:3])
    lb, b = 5, "drip irrigation"
    need = rng.choice([3800, 5700, 7600, 9500])             # m³/ha that the crop needs
    old, new = need / (1 - la / 100), need / (1 - lb / 100)
    H = rng.choice([10, 20, 40, 50])
    save = (old - new) * H
    f = lambda v: f"{sf(v, 2) if v < 100 else f'{round(v, 1 - int(math.floor(math.log10(v)))):,.0f}'} m³"
    return shown(rng, f"The crop on a {H} ha field needs {need:,} m³ of water on each hectare in a season. With {a}, about {la}% of the water is lost before it reaches the plants; with {b}, about {lb}%. About how much less water would have to be pumped in a season after a change to {b}?", save,
               [(need * H * (la - lb) / 100, "The losses are a share of the water that is pumped, which is more than the crop needs."), (save / H, "That is the saving on one hectare."), (old * H, "That is all of the water pumped now."), (new * H, "That is all of the water that would be pumped with drip irrigation."), (need * H * la / 100, "Some water is lost with drip irrigation too, and losses are a share of the water pumped."), (save * 1.6, None), (save / 1.8, None)],
               f"With {a}, {need:,} ÷ {1 - la / 100:g} = {old:,.0f} m³ must be pumped for each hectare; with {b}, {need:,} ÷ {1 - lb / 100:g} = {new:,.0f}. The difference, {old - new:,.0f} m³, times {H} ha is about {f(save)}.", None, f, gap=0.08, est=130, check=lambda v: f"On {H} ha that is a saving of {n3(v / H)} m³ a hectare. The two methods pump {old:,.0f} and {new:,.0f} m³ a hectare, {old - new:,.0f} apart.", **ENV)


def survivors_of_the_spray(rng, d):
    N = rng.choice([100000, 200000, 1000000, 500000])
    r0 = rng.choice([10, 20, 50, 100, 200])
    kn, kr = rng.choice([90, 95, 99]), rng.choice([0, 10, 20, 50])
    n = 2
    a = (N - r0)
    s_, t_ = a * (1 - kn / 100) ** n, r0 * (1 - kr / 100) ** n
    x = 100 * t_ / (s_ + t_)
    if not 2 < x < 96:
        raise Degenerate
    f = lambda v: f"{sf(v, 2)}%" if v < 10 else f"{v:.0f}%"
    one = 100 * r0 * (1 - kr / 100) / (a * (1 - kn / 100) + r0 * (1 - kr / 100))
    return shown(rng, f"Of {N:,} beetles in a field, {r0} carry a gene that protects them from an insecticide. A spraying kills {kn}% of the other beetles and {f'{kr}%' if kr else 'none'} of those with the gene. The field is sprayed twice before any beetles breed. About what percent of the beetles that are left carry the gene?", x,
               [(one, "That is after one spraying. The second changes the share again."), (100 * r0 / N if 100 * r0 / N > 0.005 else None, "That is the share before the first spraying."), (100 - kn, f"That is the share of the other beetles that survive one spraying."), (100 - x, "That is the share without the gene."), (100, f"Some of the other beetles are left: {100 - kn}% of {100 - kn}%."), (x * 1.5 if x < 60 else x * 0.6, None), (x / 2, None)],
               f"Without the gene, {N - r0:,} × {(1 - kn / 100):g}² ≈ {s_:,.0f} are left. With it, {f'{r0} × {1 - kr / 100:g}² ≈ {t_:,.0f}' if kr else f'all {r0}'} are left. The share is {t_:,.0f} ÷ {s_ + t_:,.0f} ≈ {f(x)}.", None, f, gap=0.1, est=130, check=lambda v: f"About {s_ + t_:.0f} beetles are left, and {f(v)} of them would be {n3(v / 100 * (s_ + t_))}. About {n3(t_)} carry the gene.", **ENV)


def grain_for_meat(rng, d):
    k = {"beef": rng.choice([7, 8]), "pork": rng.choice([3, 4]), "chicken": 2}
    a, b = rng.choice([("beef", "chicken"), ("beef", "pork"), ("pork", "chicken")])
    P = rng.choice([20000, 50000, 80000, 100000, 200000])
    kg = rng.choice([10, 15, 20, 25])
    y = rng.choice([5, 6, 8, 10])                            # t grain per ha
    land = P * kg * (k[a] - k[b]) / 1000 / y
    f = lambda v: f"{v:,.0f} ha"
    stim = table("Grain needed for meat", ["Meat", "kg of grain per kg"], [[n, v] for n, v in k.items()])
    return shown(rng, f"Each of the {P:,} people of a city eats {kg} kg of {a} a year from animals fed on grain. If they all ate the same mass of {b} instead, how much cropland would be freed? One hectare yields {y} t of grain a year.", land,
               [(P * kg * k[a] / 1000 / y, f"That is the land for the {a}. The {b} needs land too."), (P * kg * k[b] / 1000 / y, f"That is the land that the {b} would need."), (P * kg * (k[a] + k[b]) / 1000 / y, "Subtract the grain for the new diet from the grain for the old one."), (P * kg / 1000 / y, "Each kilogram of meat takes several kilograms of grain."), (P * kg * (k[a] - k[b]) / 1000, "That is the grain saved, in tons; divide by the yield."), (land * 1.5, None), (land / 10, None)],
               f"The grain saved is {k[a]} − {k[b]} = {k[a] - k[b]} kg for each kilogram of meat: {P:,} × {kg} × {k[a] - k[b]} = {P * kg * (k[a] - k[b]):,} kg, or {P * kg * (k[a] - k[b]) / 1000:,.0f} t. At {y} t/ha that is {f(land)}.", stim, f, check=lambda v: f"{f(v)} yields {n3(v * y)} t of grain a year. The change saves {P * kg * (k[a] - k[b]) / 1000:,.0f} t.", **ENV)


FARM_CHOICES = [
    ("Farmers in a dry valley change from sprinklers to drip irrigation.", "Salts can build up in the soil, because little water drains down through it", [("More of the water is lost to the air, as it is spread over the whole field", "Drip lines put water at the roots, which lowers the loss to the air."), ("Roots can drown, because the whole field stands in water for days", "That is a risk of flooding a field, not of dripping water at the plants."), ("More soil is washed off the field, as water runs down between the rows", "Water given drop by drop hardly runs over the ground.")], "Each watering leaves some salt behind. With sprinklers or flooding, extra water carries salt down out of the root zone; drip lines give little extra."),
    ("Grain growers stop plowing and plant straight into the stubble of the last crop.", "They may use more herbicide, because plowing no longer kills the weeds", [("They may lose more topsoil, because the stubble leaves the ground bare", "The stubble covers the ground, and less soil is lost."), ("They may burn more fuel, because the tractors cross the fields more often", "Without plowing there are fewer trips across the field."), ("They may need more water, because the stubble speeds up evaporation", "The stubble shades the ground, and it dries more slowly.")], "Plowing buries weeds. Without it, growers often turn to herbicides. The gains are less erosion, less fuel and moister soil."),
    ("Growers plant a corn variety that makes its own insecticide.", "Insects that can survive it become more common over the years", [("The growers must spray more insecticide than they did before", "The plant's own insecticide replaces some of the spraying."), ("The corn draws more nitrogen from the air than other corn does", "Corn does not fix nitrogen, with or without this trait."), ("The insecticide in the corn kills every kind of insect in the fields nearby", "It acts on certain insects that eat the corn.")], "An insecticide that is always there kills the insects that are sensitive to it, season after season. Those that can stand it leave the most young."),
]
LAND_CHOICES = [
    ("A city replaces the asphalt of its parking lots with pavement that lets rain through.", "The pores fill with fine dirt and have to be cleaned regularly", [("More rain runs into the storm drains in each storm than it did before", "Rain passes through this pavement, so less of it runs off."), ("Less of the rain sinks into the ground and reaches the groundwater under the lots", "Water that passes through the pavement can sink into the ground."), ("The streams nearby rise faster and higher after heavy rain than before", "Less runoff means that streams rise more slowly.")], "Fine particles clog the pores. Without regular cleaning the pavement begins to act like ordinary asphalt."),
    ("A coastal town begins to raise salmon in net pens in its bay.", "Waste and disease from the crowded fish can spread to wild ones", [("It takes more land and fresh water than raising cattle would", "Net pens take little land and no fresh water."), ("Many fish of other species are caught and thrown away at harvest", "That happens with nets in open water. Here the harvest is only the fish in the pens."), ("It takes more feed for each kilogram of meat than raising cattle does", "Salmon turn feed into meat far better than cattle do.")], "Many fish in a small space leave much waste, and disease passes easily among them and to wild fish outside. Fish that escape can also compete with wild ones."),
    ("A dry coastal city builds a plant that takes the salt out of seawater.", "The very salty water left over can harm life on the seafloor", [("The river that supplies the city now will carry less water", "The plant uses seawater, so less has to be taken from the river."), ("The groundwater under the city will be used up sooner", "The plant takes the place of some pumping."), ("The supply of water will fail whenever it does not rain", "Seawater is there in dry years as well as wet ones.")], "The plant returns brine to the sea. It is denser than seawater, sinks, and can harm the life on the bottom. The process also takes a good deal of energy."),
]


def best_catch(rng, d):
    r = rng.choice([0.4, 0.5, 0.6, 0.8])
    K = rng.choice([1000, 2000, 4000, 5000, 8000])
    Ns = [K * p // 10 for p in (2, 3, 5, 7, 9)]
    g = [r * n * (K - n) / K for n in Ns]
    if any(v != int(v) for v in g):
        raise Degenerate
    g = [int(v) for v in g]
    stim = table("Yearly growth of a fish stock without fishing", ["Fish (t)", "Added in a year (t)"], [[f"{n:,}", f"{v:,}"] for n, v in zip(Ns, g)])
    i = rng.choice([1, 3])
    q = g[i]
    over = q + rng.choice([20, 30, 50])
    if over >= g[2]:
        raise Degenerate
    hi = i == 3
    return grid(rng, f"The table shows how much a fish stock adds in a year at different sizes. The stock now stands at {Ns[i]:,} t, and the fleet takes {over:,} t every year from now on. What will happen to the stock?",
                ("It will shrink and then hold steady", "It will shrink until the fishery collapses") if hi else ("It will shrink until the fishery collapses", "It will shrink and then hold steady"),
                ("a smaller stock adds more fish each year", "a smaller stock adds fewer fish each year") if hi else ("a smaller stock adds fewer fish each year", "a smaller stock adds more fish each year"),
                f"The catch is {over} t, a little more than the {q} t added now. Read what the stock adds as it gets smaller.", f"Compare the rows below {Ns[i]:,} t in size: growth is greatest at {Ns[2]:,} t.",
                f"The catch is larger than the {q} t that is added now, so the stock shrinks. " + (f"As it falls toward {Ns[2]:,} t it adds more each year, up to {g[2]:,} t, and growth catches up with the catch." if hi else f"Below {Ns[i]:,} t it adds even less, {g[0]:,} t at {Ns[0]:,} t, so the shortfall grows every year."), stim, est=130, **ENV)


def falling_water_table(rng, d):
    S = rng.choice([200, 240, 300, 400, 500, 600])
    pump, rech = rng.choice([12, 15, 18, 20, 25, 30]), rng.choice([3, 5, 6, 8, 10])
    ret = rng.choice([0, 0, 20])
    left = rng.choice([25, 50])
    back = pump * ret / 100
    net = pump - rech - back
    if net < 4:
        raise Degenerate
    t = S * (100 - left) / 100 / net
    f = u("years", 2)
    if abs(t * 10 - round(t * 10)) > 1e-6:
        raise Degenerate
    extra = f" About {ret}% of the water pumped seeps back down." if ret else ""
    if rng.random() < 0.55:
        return shown(rng, f"An aquifer holds {S} million m³ of water. Farms pump {pump} million m³ from it each year, and rain adds {rech} million.{extra} Pumping gets too costly when only {left}% of the water is left. How long until then?", t,
                   [(S / net, f"Pumping stops with {left}% of the water still there."), (S * (100 - left) / 100 / pump, "Water is added to the aquifer while it is pumped."), (S * 0.25 / net if left == 50 else None, None), (S * left / 100 / net if left != 50 else None, f"{left}% is what is left, not what is used."), (S * (100 - left) / 100 / (pump + rech), "Rain adds water; it does not take it away."), (S * (100 - left) / 100 / (pump - rech) if ret else None, "Some of the water that is pumped seeps back."), (t * 1.5, None), (t / 2, None)],
                   f"Each year the aquifer loses {pump} − {rech}{f' − {back:g}' if ret else ''} = {net:g} million m³. It can lose {100 - left}% of {S}, or {S * (100 - left) // 100} million. {S * (100 - left) // 100} ÷ {net:g} = {f(t)}.", None, f, check=lambda v: f"In {f(v)} the aquifer would lose {net:g} × {n3(v)} = {n3(net * v)} million m³, {f'which leaves {100 * (1 - net * v / S):.0f}% of it, not {left}%' if net * v < S else 'more than it holds'}.", **ENV)
    ans = 100 * (pump - rech) / pump
    g = lambda v: f"{v:.0f}%"
    return shown(rng, f"An aquifer holds {S} million m³ of water. Farms pump {pump} million m³ from it each year, and rain adds {rech} million. By what percent must the pumping be cut for the amount of water in the aquifer to stay the same?", ans,
               [(100 * rech / pump, "That is the share of the pumping that rain makes up for. The rest must be cut."), (100 * (pump - rech) / rech if (pump - rech) / rech < 1 else None, "Divide by the pumping, which is what is being cut."), (100 * (pump - rech) / S, "Compare the cut with the pumping, not with the water in the aquifer."), (100, "Some pumping can go on, because rain adds water."), (50 if abs(ans - 50) > 4 else 25, None), (ans * 0.7, None), (ans * 1.25 if ans < 75 else None, None)],
               f"Pumping must fall from {pump} to {rech} million m³, a cut of {pump - rech}: {pump - rech} ÷ {pump} = {g(ans)}.", None, g, check=lambda v: f"A cut of {g(v)} would leave {n3(pump * (1 - v / 100))} million m³ pumped each year. Rain adds {rech} million.", **ENV)


def footprint(rng, d):
    pop = rng.choice([4, 5, 6, 8, 10, 12, 20])
    fp, cap = rng.choice([3.0, 4.0, 4.5, 5.0, 6.0, 7.5]), rng.choice([1.5, 1.6, 2.0, 2.4, 2.5, 3.0])
    if fp <= cap * 1.15:
        raise Degenerate
    if rng.random() < 0.5:
        n = pop * cap / fp
        f = lambda v: f"{sf(v, 2)} million"
        return shown(rng, f"A country has {pop} million people. Its land and waters can renew the resources of {cap:g} global hectares for each of them, and each uses the output of {fp:g}. How many people living the same way could the country support without drawing on other places or on its own reserves?", n,
                   [(pop * (fp - cap) / fp, "That is the number of people beyond what the country can support."), (pop * fp / cap, "The ratio is upside down: people use more than the country can renew."), (pop, "Each person now uses more than the country renews."), (pop * (1 - (fp - cap) / 10), None), (pop / fp, "The capacity for each person counts too."), (pop / 2 if abs(n - pop / 2) > 0.1 * n else pop / 3, None), (n * 1.3, None)],
                   f"The country can renew {pop} × {cap:g} = {pop * cap:g} million global hectares. At {fp:g} for each person that supports {pop * cap:g} ÷ {fp:g} = {f(n)}.", None, f, gap=0.06, check=lambda v: f"{f(v)} people at {fp:g} each would use {n3(v * fp)} million global hectares. The country can renew {n3(pop * cap)} million.", **ENV)
    cut = 100 * (fp - cap) / fp
    g = lambda v: f"{v:.0f}%"
    grow = rng.choice([20, 25, 50])
    c2 = 100 * (1 - cap / (1 + grow / 100) / fp)
    return shown(rng, f"A country's land and waters can now renew the resources of {cap:g} global hectares for each of its people, and each uses the output of {fp:g}. Its population is expected to grow by {grow}% while the land stays the same. By what percent will each person's use have to fall for the country to live within its means?", c2,
               [(cut, "The larger population leaves less land for each person."), (100 * cap / fp, "That is the share of its use that the country can now renew."), (100 - c2, "That is the share of use that can go on."), (cut + grow if cut + grow < 98 and abs(cut + grow - c2) > 3 else None, "The percents do not add; find the new capacity for each person first."), (grow, "People already use more than the country renews."), (c2 * 0.8 if abs(c2 * .8 - cut) > 3 else None, None), (c2 / 2, None)],
               f"With {grow}% more people, the capacity is {cap:g} ÷ {1 + grow / 100:g} = {cap / (1 + grow / 100):.3g} global hectares each. Use must fall from {fp:g} to that, a cut of {g(c2)}.", None, g, gap=0.04, check=lambda v: f"A cut of {g(v)} would bring each person's use to {n3(fp * (1 - v / 100))} global hectares. With {grow}% more people the land can renew {n3(cap / (1 + grow / 100))} for each.", **ENV)


# ------------------------------------------------------------------- Unit 6

def bulbs_that_pay(rng, d):
    w0, w1 = rng.choice([(60, 9), (75, 11), (100, 15), (60, 10), (40, 6), (100, 20)])
    n, h, p = rng.choice([10, 20, 25, 40]), rng.choice([3, 4, 5, 6, 8]), rng.choice([0.12, 0.15, 0.20, 0.25])
    c = rng.choice([2.0, 3.0, 4.0, 5.0, 6.0])
    day = n * (w0 - w1) * h / 1000 * p
    t = n * c / day
    f = lambda v: f"About {v:.0f} days"
    if t < 20 or t > 400:
        raise Degenerate
    if rng.random() < 0.6:
        return shown(rng, f"A school replaces {n} bulbs of {w0} W with LED bulbs of {w1} W that cost ${c:.2f} each. The bulbs are on for {h} hours a day, and electricity costs ${p:.2f} for each kilowatt-hour. After how long has the saving paid for the new bulbs?", t,
                   [(n * c / (n * w0 * h / 1000 * p), "The new bulbs use some electricity too."), (n * c / (n * w1 * h / 1000 * p) if n * c / (n * w1 * h / 1000 * p) < 3000 else None, "That is based on what the new bulbs use, not on what is saved."), (c / day if c / day > 5 else None, "The saving is for all of the bulbs, and so is the cost."), (t * h, "The hours each day have been counted already."), (n * c / (n * (w0 - w1) * 24 / 1000 * p), f"The bulbs are on for {h} hours a day, not 24."), (t * 1.5, None), (t / 2, None)],
                   f"The saving is {w0} − {w1} = {w0 - w1} W for each bulb: {n} × {w0 - w1} × {h} ÷ 1,000 = {n * (w0 - w1) * h / 1000:g} kWh a day, worth ${day:.2f}. The bulbs cost ${n * c:.2f}. {n * c:.0f} ÷ {day:.2f} ≈ {t:.0f} days. The number of bulbs cancels out.", None, f, est=130, check=lambda v: f"In {v:.0f} days the bulbs save {v:.0f} × ${day:.2f} = ${v * day:.0f}. They cost ${n * c:.0f}.", **ENV)
    kg = rng.choice([0.4, 0.5, 0.8, 0.9])
    yr = n * (w0 - w1) * h * 365 / 1000 * kg
    g = lambda v: f"About {sf(v, 2) if v < 100 else f'{round(v, 1 - int(math.floor(math.log10(v)))):,.0f}'} kg"
    return shown(rng, f"A school replaces {n} bulbs of {w0} W with LED bulbs of {w1} W. The bulbs are on for {h} hours a day all year, and the power plant gives off {kg:g} kg of carbon dioxide for each kilowatt-hour. By how much do the plant's emissions fall in a year?", yr,
               [(n * w0 * h * 365 / 1000 * kg, "The new bulbs use some electricity too."), (n * (w0 - w1) * h * 365 / 1000, "That is the electricity saved, in kilowatt-hours."), (yr / n, "That is the saving from one bulb."), (n * (w0 - w1) * h * 365 / 1000 / kg, "Multiply the electricity saved by the emissions for each kilowatt-hour."), (yr * 24 / h, f"The bulbs are on for {h} hours a day, not 24."), (yr / 2, None), (yr * 1.5, None)],
               f"{n} × {w0 - w1} W × {h} h × 365 ÷ 1,000 = {n * (w0 - w1) * h * 365 / 1000:,.0f} kWh a year. Times {kg:g} kg: {g(yr)[0].lower() + g(yr)[1:]}.", None, g, gap=0.12, est=130, check=lambda v: f"At {kg:g} kg for each kilowatt-hour, that would mean {n3(v / kg)} kWh saved. The bulbs save {n3(yr / kg)} kWh in a year.", **ENV)


def roof_of_panels(rng, d):
    use = rng.choice([12, 15, 18, 20, 24, 30])              # kWh/day
    sun = rng.choice([4, 5, 6])                             # kWh/m² per day
    eff = rng.choice([15, 20, 25])
    loss = rng.choice([0, 10, 20])
    A = use / (sun * eff / 100 * (1 - loss / 100))
    f = lambda v: f"{sf(v, 2)} m²"
    if rng.random() < 0.6:
        return shown(rng, f"A house uses {use} kWh of electricity a day. On average, {sun} kWh of sunlight falls on each square meter of its roof in a day. Solar panels turn {eff}% of that into electricity" + (f", and {loss}% of the electricity is lost in wiring and storage" if loss else "") + ". What area of panels would supply the house?", A,
                   [(use / sun, "The panels turn only part of the sunlight into electricity."), (use / (sun * eff / 100) if loss else use / (sun * (1 - eff / 100)), "Some of the electricity is lost in wiring and storage." if loss else f"{eff}% is the part that is used, not the part that is lost."), (use * sun * eff / 100, "Divide the electricity needed by what one square meter supplies."), (use / (sun * eff / 100) * (1 - loss / 100) if loss else use / eff * 100, "Losses mean that more panels are needed, not fewer." if loss else f"Each square meter gets {sun} kWh a day."), (use / (sun * (eff - loss) / 100) if loss and eff > loss else None, "The two percents do not subtract; the loss is a share of the electricity."), (A * 1.6, None), (A / 1.7, None)],
                   f"One square meter supplies {sun} × {eff / 100:g}{f' × {1 - loss / 100:g}' if loss else ''} = {sun * eff / 100 * (1 - loss / 100):.3g} kWh a day. {use} ÷ {sun * eff / 100 * (1 - loss / 100):.3g} = {f(A)}.", None, f, check=lambda v: f"{f(v)} would supply {n3(v * use / A)} kWh a day. The house uses {use} kWh.", **ENV)
    cap_s, cap_g = rng.choice([20, 25]), rng.choice([80, 90, 75])
    MW = rng.choice([300, 400, 500, 600])
    need = MW * cap_g / cap_s
    g = lambda v: f"{v:,.0f} MW"
    return shown(rng, f"The capacity factor of a power plant is its average output as a percent of its greatest output. A {MW} MW coal plant has a capacity factor of {cap_g}%. How large a solar farm, with a capacity factor of {cap_s}%, would supply the same amount of electricity in a year?", need,
               [(MW, "The solar farm runs at full output for less of the year."), (MW * cap_s / cap_g, "The ratio is upside down: more solar capacity is needed, not less."), (MW * cap_g / 100, "That is the average output of the coal plant."), (MW / (cap_s / 100), "The coal plant does not run at full output all year either."), (MW * (cap_g - cap_s) / cap_s, "Set the average outputs equal; do not subtract."), (need * 1.4, None), (need / 1.5, None)],
               f"The coal plant averages {MW} × {cap_g / 100:g} = {MW * cap_g / 100:g} MW. The solar farm must average the same: {MW * cap_g / 100:g} ÷ {cap_s / 100:g} = {g(need)}.", None, g, check=lambda v: f"A solar farm of {g(v)} would average {n3(v * cap_s / 100)} MW. The coal plant averages {n3(MW * cap_g / 100)} MW.", **ENV)


def coal_for_a_day(rng, d):
    MW, eff = rng.choice([200, 300, 400, 500, 600]), rng.choice([30, 32, 36, 40])
    MJ = rng.choice([20, 24, 25, 30])
    t = MW * 86400 / (eff / 100) / MJ / 1000                # t/day
    f = lambda v: f"{sf(v, 2) if v < 100 else f'{round(v, 1 - int(math.floor(math.log10(v)))):,.0f}'} t"
    return shown(rng, f"A coal plant delivers {MW} MW of electricity day and night and turns {eff}% of the energy in its coal into electricity. The coal holds {MJ} MJ in each kilogram. About how much coal does the plant burn in a day? (1 MW = 1 MJ each second; a day has 86,400 s.)", t,
               [(MW * 86400 / MJ / 1000, "Most of the energy in the coal is lost as heat, so more coal is needed."), (MW * 86400 * eff / 100 / MJ / 1000, "Divide by the efficiency; more energy goes in than comes out."), (MW * 86400 / (1 - eff / 100) / MJ / 1000, f"{eff}% is the part that becomes electricity."), (MW * 3600 / (eff / 100) / MJ / 1000, "That is the coal for one hour."), (MW * 86400 / (eff / 100) / 1000 / 10 if abs(MJ - 10) > 2 else None, f"Each kilogram holds {MJ} MJ."), (t * 1.6, None), (t / 10, None)],
               f"Electricity: {MW} × 86,400 = {MW * 86400:,} MJ a day. Coal energy: that ÷ {eff / 100:g} = {MW * 86400 / (eff / 100):,.0f} MJ. ÷ {MJ} MJ/kg ≈ {t * 1000:,.0f} kg, or about {f(t)}.", None, f, gap=0.1, est=130, check=lambda v: f"{f(v)} of coal holds {n3(v * MJ / 1000)} million MJ, and {eff}% of that is {n3(v * MJ / 1000 * eff / 100)} million MJ of electricity. The plant delivers {n3(MW * 0.0864)} million MJ a day.", **ENV)


def heat_two_ways(rng, d):
    pp, line, furn = rng.choice([35, 40, 45, 50]), rng.choice([90, 95]), rng.choice([85, 90, 95])
    hp = rng.choice([2.5, 3, 3.5])
    q = rng.choice([90, 100, 120, 180])
    el = q / (pp / 100 * line / 100)
    gas = q / (furn / 100)
    pump = el / hp
    f = lambda v: f"{sf(v, 3)} MJ"
    kind = rng.choice(["heater", "pump"])
    if kind == "heater":
        return shown(rng, f"A room needs {q} MJ of heat. A gas furnace in the house delivers {furn}% of the energy in the gas as heat. An electric heater delivers all of the electricity as heat, but the electricity comes from a gas power plant that is {pp}% efficient, over lines that deliver {line}% of it. How much more gas energy does the electric heater take?", el - gas,
                   [(el, "That is all of the gas energy for the electric heater; take away what the furnace needs."), (gas, "That is the gas energy for the furnace."), (q / (pp / 100) - gas, "Some electricity is lost in the lines as well."), (el - q, "The furnace loses some energy too."), (q / (furn / 100) - q, "Most of the energy is lost at the power plant."), ((el - gas) * 1.5, None), ((el - gas) / 2, None)],
                   f"Furnace: {q} ÷ {furn / 100:g} = {gas:.0f} MJ of gas. Electric heater: {q} ÷ ({pp / 100:g} × {line / 100:g}) = {el:.0f} MJ. The difference is {f(el - gas)}.", None, f, gap=0.06, est=130, check=lambda v: f"The furnace takes {gas:.0f} MJ of gas, so the electric heater would take {gas + v:.0f} MJ. That much gas would bring {(gas + v) * pp / 100 * line / 100:.0f} MJ of heat to the room, not {q} MJ.", **ENV)
    return shown(rng, f"A room needs {q} MJ of heat. A heat pump moves {hp:g} MJ of heat into the room for each 1 MJ of electricity. The electricity comes from a gas power plant that is {pp}% efficient, over lines that deliver {line}% of it. How much gas energy does the plant use to heat the room?", pump,
               [(q / hp, "That is the electricity at the heat pump. The plant and the lines lose energy."), (el, "The heat pump delivers more heat than the electricity it uses."), (q / hp / (pp / 100), "Some electricity is lost in the lines as well."), (q / hp * pp / 100 * line / 100, "Divide by each efficiency when working backward."), (q * hp / (pp / 100 * line / 100), f"The pump needs less electricity than the heat it moves; divide by {hp:g}."), (pump * 1.5, None), (pump / 2, None)],
               f"Electricity at the pump: {q} ÷ {hp:g} = {q / hp:.3g} MJ. At the plant: ÷ {line / 100:g} = {q / hp / (line / 100):.3g} MJ. Gas: ÷ {pp / 100:g} = {f(pump)}.", None, f, gap=0.06, est=130, check=lambda v: f"From {f(v)} of gas, {n3(v * pp / 100 * line / 100)} MJ of electricity would reach the pump and move {n3(v * pp / 100 * line / 100 * hp)} MJ of heat, not {q} MJ.", **ENV)


def two_wastes(rng, d):
    ha, hb = rng.choice([(30, 15), (30, 10), (60, 20), (24, 8), (40, 20), (28, 14)])
    a0, b0 = rng.choice([(100, 400), (100, 800), (200, 800), (50, 800), (100, 1600), (100, 200)])
    k = math.log2(b0 / a0)
    t = k / (1 / hb - 1 / ha)
    if abs(t - round(t)) > 1e-9 or t > 400 or t % hb:
        raise Degenerate
    still = lambda T: f"By then A is down to {sf(a0 / 2 ** (T / ha), 2)} units and B to {sf(b0 / 2 ** (T / hb), 2)}."
    if rng.random() < 0.5:
        return shown(rng, f"A drum of waste holds isotope A, with a half-life of {ha} years and an activity of {a0} units, and isotope B, with a half-life of {hb} years and an activity of {b0} units. After how long will the two have the same activity?", t,
                   [(k * hb, f"That is when B has fallen to {a0}. A has fallen too."), (k * ha, "That uses only the half-life of A."), (ha, "That is one half-life of A."), (t * 1.5, still(t * 1.5)), (t / 2 if abs(t / 2 - k * hb) > 0.05 * t else None, still(t / 2)), (2 * t, still(2 * t)), ((ha + hb) / 2 * k if abs((ha + hb) / 2 * k - t) > 1 else None, "The two decay side by side, each at its own rate.")],
                   f"After {t:.0f} years A has gone through {t / ha:g} half-li{'fe' if t / ha == 1 else 'ves'} and B through {t / hb:g}: {a0} ÷ 2{sup(int(t / ha)) if t / ha == int(t / ha) else ''} = {a0 / 2 ** (t / ha):.3g} and {b0} ÷ 2{sup(int(t / hb))} = {b0 / 2 ** (t / hb):.3g}.", None, u("years"), **ENV)
    n = rng.choice([1, 2, 3])
    T = ha * n
    if T % hb:
        raise Degenerate
    tot = a0 / 2 ** n + b0 / 2 ** (T / hb)
    pct = 100 * tot / (a0 + b0)
    f = lambda v: f"{sf(v, 2)}%"
    return shown(rng, f"A drum of waste holds isotope A, with a half-life of {ha} years and an activity of {a0} units, and isotope B, with a half-life of {hb} years and an activity of {b0} units. What percent of the total activity is left after {T} years?", pct,
               [(100 / 2 ** n, "That is the share of A that is left. B decays faster."), (100 / 2 ** (T / hb), "That is the share of B that is left. A decays more slowly."), ((100 / 2 ** n + 100 / 2 ** (T / hb)) / 2, "The two did not start with the same activity, so weight each by its amount."), (tot if tot < 100 else None, "That is the activity in units; divide by the total at the start."), (100 / 2 ** (T / ((ha + hb) / 2)), "The half-lives cannot be averaged; follow each isotope by itself."), (100 - pct, "That is the percent that has decayed."), (pct * 1.6, None)],
               f"A: {a0} ÷ 2{sup(n)} = {a0 / 2 ** n:g}. B: {b0} ÷ 2{sup(int(T / hb))} = {b0 / 2 ** (T / hb):g}. Together {tot:g} of {a0 + b0}, or {f(pct)}.", None, f, gap=0.06, check=lambda v: f"{f(v)} of the {a0 + b0} units at the start is {n3(v / 100 * (a0 + b0))} units. Isotope A has {a0 / 2 ** n:g} left and B {b0 / 2 ** (T / hb):g}.", **ENV)


ENERGY_CHOICES = [
    ("A country builds a large dam to replace its coal plants.", "Sediment settles behind the dam, and the riverbanks downstream wear away", [("The plant gives off sulfur dioxide whenever its turbines are running", "No fuel is burned to turn the turbines."), ("The plant leaves an ash that has to be buried and watched for years", "Ash comes from burning coal or waste."), ("The river below the dam runs warmer, because the water cools the reactor", "A dam has no reactor. Water from deep in a reservoir is often colder than the river.")], "Slow water in the reservoir drops its load of sediment. The water released below carries little, so the river cuts into its bed and banks. The dam also floods land and blocks fish."),
    ("A utility replaces a gas plant with a nuclear plant on a river.", "Warm water returned to the river can harm the life in it", [("Its smokestacks give off nitrogen oxides, which lead to smog", "Fission does not burn fuel, so it gives off no nitrogen oxides."), ("It can run only at times of day when demand is at its highest", "Nuclear plants run steadily, day and night."), ("It gives off more carbon dioxide for each unit of electricity than gas did", "Fission gives off no carbon dioxide. Counting the building and the fuel, the total is still far below that of gas.")], "A nuclear plant gives off much of its heat to cooling water. Warm water holds less oxygen. The plant also leaves radioactive waste."),
    ("An island replaces its diesel generators with a wind farm.", "Turning blades can kill birds and bats that fly through the site", [("The output never changes, so extra power is wasted at night", "The output rises and falls with the wind."), ("The turbines give off carbon dioxide each time that they start", "The turbines burn no fuel."), ("The turbines use up the wind at the site, so the output falls year by year", "Wind is renewed all the time; using it today leaves no less for next year.")], "Wind farms burn no fuel, but some birds and bats are killed by the blades. The output also changes with the wind."),
    ("Farmers clear a forest to grow crops that are made into ethanol for cars.", "The clearing and farming can release more carbon than the fuel saves for years", [("The growing crops give off more carbon dioxide than they take in", "A growing crop takes in more carbon dioxide than it gives off. Clearing the forest is what releases the carbon."), ("The fuel runs out for good once the first crop has been harvested, as oil does", "The crop can be grown again each year, so the fuel is renewable."), ("The ethanol cannot be mixed with gasoline, so every car needs a second tank", "Ethanol is commonly blended into gasoline and burned in the same engine.")], "A forest holds a great deal of carbon in its trees and soil. Clearing it, and running a farm on fuel and fertilizer, can outweigh the carbon that the crops take up."),
]


# ------------------------------------------------------------------- Unit 7

def two_filters(rng, d):
    a, b = rng.choice([60, 70, 75, 80, 90]), rng.choice([50, 60, 70, 80, 90, 95])
    out = rng.choice([400, 500, 800, 1000, 2000])
    if rng.random() < 0.45:
        x = 100 - (100 - a) * (100 - b) / 100
        f = lambda v: f"{dec(v, 1)}%"
        return shown(rng, f"The gas from a smelter passes through one device that removes {a}% of the soot and then through a second that removes {b}% of the soot that reaches it. What percent of the soot is removed in all?", x,
                   [((a + b) / 2, "The devices work one after the other, so the total is more than either alone."), (a * b / 100, "Multiply the shares that get through, not the shares that are removed."), (a + b if a + b < 100 else 100, "The second device works only on what the first lets through."), (max(a, b), "Both devices remove some."), (100 - x, "That is the percent that gets through."), (b + (100 - b) / 3 if abs(b + (100 - b) / 3 - x) > 2 else None, None), (a * 0.9, None)],
                   f"{100 - a}% gets through the first device, and {100 - b}% of that through the second: {100 - a}% × {(100 - b) / 100:g} = {dec(100 - x, 1)}%. So {f(x)} is removed.", None, f, gap=0.01, check=lambda v: f"That would let {n3(100 - v)}% of the soot through. The first device passes {100 - a}% of it, and the second {100 - b}% of what is left.", **ENV)
    limit = out * (100 - a) / 100 * (100 - b) / 100
    if limit != int(limit):
        raise Degenerate
    f = lambda v: f"{dec(v, 1)}%"
    return shown(rng, f"A smelter makes {out:,} kg of soot a day. A filter already removes {a}% of it. A new rule allows it to give off {limit:.0f} kg a day. What percent of the soot that reaches it must a second device, placed after the first, remove?", b,
               [(100 - 100 * limit / out, "That is the percent that the two together must remove."), (100 - b, "That is the percent that may pass through the second device."), (100 * limit / out, "That is the percent of all the soot that may be given off."), (a, "The second device need not match the first."), (100 - 100 * limit / out - a if 100 - 100 * limit / out - a > 1 else None, "The percents do not subtract: the second device works on the soot that is left."), (b * 0.8, None), (b + (100 - b) / 2, None)],
               f"The first device lets through {out:,} × {(100 - a) / 100:g} = {out * (100 - a) / 100:g} kg. Of that, {limit:.0f} kg may pass: {limit:.0f} ÷ {out * (100 - a) / 100:g} = {100 - b}%, so {f(b)} must be removed.", None, f, gap=0.015, check=lambda v: f"Removing {f(v)} of the {out * (100 - a) / 100:g} kg that reaches it, the second device would let {n3(out * (100 - a) / 100 * (100 - v) / 100)} kg through. The rule allows {limit:.0f} kg.", **ENV)


def smog_chamber(rng, d):
    low = lambda: rng.randint(4, 9)
    high = lambda v: v + rng.randint(-4, 4)
    top = rng.choice([90, 110, 120, 140])
    voc_limited = rng.random() < 0.5
    rows = [["NOx, VOCs, light", high(top)], ["NOx, VOCs, dark", low()], ["Half the NOx, light", high(round(top * (0.95 if voc_limited else 0.5)))], ["Half the VOCs, light", high(round(top * (0.5 if voc_limited else 0.95)))]]
    stim = table("Ozone after six hours in a chamber (ppb)", ["Mixture", "Ozone"], rows)
    good, bad = ("volatile organic compounds", "nitrogen oxides") if voc_limited else ("nitrogen oxides", "volatile organic compounds")
    g2, b2 = ("VOCs", "NOx") if voc_limited else ("NOx", "VOCs")
    return grid(rng, "Chemists filled a clear chamber with city air that held nitrogen oxides (NOx) and volatile organic compounds (VOCs), and changed one thing at a time. What should this city cut first to lower its ozone?",
                (f"The {good}", f"The {bad}"), (f"halving the {g2} cut ozone by about half", f"halving the {b2} cut ozone by about half"), "Compare the last two rows with the first.", f"Halving the {b2} hardly changed the ozone.",
                f"With half the {g2}, ozone fell from {rows[0][1]} to {rows[3 if voc_limited else 2][1]} ppb. With half the {b2} it was still {rows[2 if voc_limited else 3][1]} ppb.", stim, **ENV)


def acid_in_the_lake(rng, d):
    p0, p1 = rng.choice([(5.6, 4.6), (6.6, 4.6), (6.5, 5.5), (5.6, 4.3), (6.3, 5.0), (7.0, 5.0), (6.0, 4.7), (6.0, 5.7), (5.6, 5.3)])
    x = 10 ** (p0 - p1)
    if rng.random() < 0.5:
        g = lambda v: f"About {round(v):,} times as many" if v > 1.8 else f"About {sf(v, 2)} times as many"
        return shown(rng, f"The pH of a lake fell from {p0} to {p1} after years of acid rain. How many hydrogen ions does each liter hold now, compared with before?", x,
                   [(p0 / p1, "The pH scale is not a simple scale: each step of 1 is a factor of 10."), (1 + p0 - p1, "Each step of 1 in pH is a factor of 10, not one more."), (10 * (p0 - p1) if abs(10 * (p0 - p1) - x) > 1 else None, "Raise 10 to the change in pH; do not multiply."), (5, None), (x * 10, None), (x / 5 if x > 15 else 100, None), (x * 3, None)],
                   f"The pH fell by {p0 - p1:.1f}, and 10 raised to the power {p0 - p1:.1f} is about {round(x)}. A lower pH means more hydrogen ions.", None, g, gap=0.15, check=lambda v: f"{g(v)} hydrogen ions goes with a fall in pH of {math.log10(v):.1f}. Here it fell by {p0 - p1:.1f}.", **ENV)
    dp = round(p0 - p1, 1)
    V = rng.choice([10, 20, 50])
    if dp not in (1.0, 2.0):
        raise Degenerate
    k = int(10 ** dp)
    return grid(rng, f"Two lakes get the same acid rain. The pH of Lake 1 fell from {p0} to {p1} in {V} years, and that of Lake 2 stayed at {p0}. Which lake probably lies on limestone, and how much did the hydrogen ions in Lake 1 increase?",
                ("Lake 2", "Lake 1"), (f"they increased to {k} times what they were", f"they increased to {2 * int(dp) if dp == 1 else 20} times what they were"),
                "Limestone reacts with acid and uses it up, so the pH holds steady.", "Each step of 1 in pH is a factor of 10.",
                f"Limestone neutralizes acid, which protects Lake 2. In Lake 1 the pH fell by {dp:g}, a factor of {k} in hydrogen ions.", join="; ", **ENV)


AIR_CHOICES = [
    ("A power company sprays limestone slurry into the smoke of a coal plant to take out sulfur dioxide.", "It leaves a solid waste, and the reaction gives off carbon dioxide", [("It turns the sulfur dioxide into nitrogen oxides, which lead to smog", "The limestone forms solid sulfur compounds, not nitrogen oxides."), ("It makes the rain downwind more acidic, because limestone is an acid", "Limestone is a base. It reacts with an acid gas and takes it out of the smoke."), ("It takes up the carbon dioxide too, which must then be stored for good", "The slurry takes up sulfur dioxide. The reaction gives carbon dioxide off.")], "CaCO₃ + SO₂ gives calcium sulfite and CO₂. The solid must be disposed of or made into gypsum."),
    ("A country requires catalytic converters on all of its cars.", "The cars still give off carbon dioxide, so warming goes on", [("The cars give off more carbon monoxide than they did before", "The converter turns carbon monoxide into carbon dioxide."), ("The cars give off more nitrogen oxides than they did before", "The converter turns nitrogen oxides into nitrogen."), ("The converters clean the exhaust only before the engine warms up", "It is the other way around: a converter works well only when it is hot.")], "A converter turns carbon monoxide and unburned fuel into carbon dioxide and water, and nitrogen oxides into nitrogen. It does not lower carbon dioxide."),
    ("A cement works puts an electrostatic precipitator on its chimney.", "Gases such as sulfur dioxide still pass through it", [("Fine dust gets through, and only large grit is caught", "Charged plates catch fine particles as well."), ("It uses up limestone, which has to be mined and trucked in", "That is a scrubber. This device uses electric charge."), ("The dust sticks to its plates for good, so new plates are needed every day", "The plates are knocked, and the dust falls into bins below.")], "The device gives particles an electric charge and collects them on plates. Gas molecules are not caught."),
]


# ------------------------------------------------------------------- Unit 8

def safe_to_drink(rng, d):
    noael = rng.choice([1, 2, 5, 10])                       # mg/kg/day with no effect in rats
    sf_ = 100
    m, L = rng.choice([60, 70, 50]), rng.choice([2, 2.5])
    lim = noael / sf_ * m / L
    f = lambda v: f"{sf(v, 2)} mg/L"
    c = rng.choice([0.05, 0.1, 0.2, 0.5, 1.0, 2.0])
    child, cl = rng.choice([(10, 1), (20, 1), (15, 1)])
    dose = c * cl / child
    if rng.random() < 0.55:
        return shown(rng, f"The highest daily dose of a chemical that did no harm to rats was {noael} mg for each kilogram of body mass. To be safe, the limit for people is set at 1/{sf_} of that. What is the highest concentration in drinking water that keeps a {m} kg adult who drinks {L:g} L a day within the limit?", lim,
                   [(noael * m / L, f"The limit for people is 1/{sf_} of the dose for rats."), (noael / sf_ * m, "That is the dose for a day, in milligrams; divide by the liters drunk."), (noael / sf_ / L, "The dose is for each kilogram of body mass."), (noael / sf_ * m * L, "Divide by the liters drunk; do not multiply."), (noael / sf_, "That is the dose for each kilogram, not a concentration."), (lim / 10, None), (lim * 1.7, None)],
                   f"The limit is {noael / sf_:g} mg/kg a day, or {noael / sf_ * m:g} mg for {m} kg. In {L:g} L of water that is {f(lim)}.", None, f, est=130, check=lambda v: f"At {f(v)}, {L:g} L would bring {n3(v * L)} mg a day. The limit for {m} kg is {noael / sf_ * m:g} mg.", **ENV)
    a_dose = c * L / m
    ratio = dose / a_dose
    if abs(ratio - 1) < 0.2:
        raise Degenerate
    g = lambda v: f"{sf(v, 2)} times as large"
    return shown(rng, f"Drinking water holds {c:g} mg/L of a chemical. A {m} kg adult drinks {L:g} L a day, and a {child} kg child {cl} L. How large is the child's dose for each kilogram of body mass, compared with the adult's?", ratio,
               [(m / child, "The child also drinks less water."), (cl / L, "The dose is spread over a smaller body."), (1 / ratio, "The ratio is upside down: the child's dose is the larger one."), (child / m, "A smaller body makes the dose for each kilogram larger."), (L * m / child / cl, "The child drinks less than the adult, which lowers the ratio."), (1.0, "The concentration is the same, but the dose for each kilogram is not."), (ratio * 1.4 if abs(ratio * 1.4 - m / child) > 0.4 else None, None)],
               f"Child: {c:g} × {cl} ÷ {child} = {sf(dose, 2)} mg/kg. Adult: {c:g} × {L:g} ÷ {m} = {sf(a_dose, 2)} mg/kg. The ratio is {sf(ratio, 2)}; the concentration cancels out.", None, g, gap=0.06, check=lambda v: f"That would make the child's dose {n3(v * a_dose)} mg/kg. It is {sf(dose, 2)} mg/kg, against {sf(a_dose, 2)} for the adult.", **ENV)


def river_and_outfall(rng, d):
    Q, q = rng.choice([8, 9, 12, 18, 19, 24, 38]), rng.choice([1, 2])
    cr, ce = rng.choice([0.5, 1, 2]), rng.choice([10, 15, 20, 30, 40])
    mix = (Q * cr + q * ce) / (Q + q)
    f = lambda v: f"{sf(v, 2)} mg/L"
    if rng.random() < 0.5:
        return shown(rng, f"A river carries {Q} m³ of water a second with {cr:g} mg/L of nitrate. A sewage plant adds {q} m³ a second with {ce} mg/L. What is the concentration in the river once the two have mixed?", mix,
                   [((cr + ce) / 2, "The two flows are not the same size."), (cr + ce, "The sewage is diluted by the river."), (cr + ce * q / Q if abs(cr + ce * q / Q - mix) > 0.06 * mix else None, "Divide by the whole flow after mixing."), (q * ce / (Q + q), "The river carried some nitrate already."), ((Q * ce + q * cr) / (Q + q), "The two flows are switched."), (mix * 1.7, None), (mix / 2, None)],
                   f"Each second the river brings {Q} × {cr:g} = {Q * cr:g} g and the plant {q} × {ce} = {q * ce} g. Together {Q * cr + q * ce:g} g in {Q + q} m³: {f(mix)}.", None, f, check=lambda v: f"At {f(v)}, the {Q + q} m³ passing each second would hold {n3(v * (Q + q))} g of nitrate. The river and the plant bring {Q * cr + q * ce:g} g.", **ENV)
    f = lambda v: f"{n3(v)} mg/L"                            # a limit must not be rounded up to two figures
    lim = rng.choice([1.5, 2, 2.5, 3, 4])
    if lim <= cr * 1.2 or lim >= mix * 0.95:
        raise Degenerate
    ans = (lim * (Q + q) - Q * cr) / q
    if ans >= ce * 0.95:
        raise Degenerate
    return shown(rng, f"A river carries {Q} m³ of water a second with {cr:g} mg/L of nitrate. A sewage plant adds {q} m³ a second. A rule says that the river may hold no more than {lim:g} mg/L after the two have mixed. What is the highest concentration that the plant's water may have?", ans,
               [(lim, "The river dilutes the plant's water, so it may be stronger than that."), (lim * (Q + q) / q, "The river brings some nitrate of its own."), ((lim - cr) * Q / q if abs((lim - cr) * Q / q - ans) > 0.05 * ans else None, "The plant's water must itself be brought down to the limit too: count the whole flow."), (lim - cr, "That is the rise that is allowed in the river, not the concentration in the plant's water."), (lim + cr, None), (ans * 1.5, None), (ans / 2, None)],
               f"The mixed water may carry {lim:g} × {Q + q} = {lim * (Q + q):g} g each second. The river brings {Q * cr:g} g, which leaves {lim * (Q + q) - Q * cr:g} g for the plant's {q} m³: {f(ans)}.", None, f, est=130, check=lambda v: f"With {f(v)} in the plant's water, the mixed river would hold {n3((Q * cr + q * v) / (Q + q))} mg/L, " + (f"over the limit of {lim:g}." if v > ans else f"and {lim:g} is allowed."), **ENV)


def years_of_landfill(rng, d):
    pop, per = rng.choice([50000, 100000, 200000, 250000]), rng.choice([1.5, 2.0, 2.5])      # kg/day to landfill
    yr = pop * per * 365 / 1000                              # t/yr
    y0 = rng.choice([8, 10, 12, 15, 20, 24])
    cut = rng.choice([20, 25, 40, 50, 60])
    y1 = y0 / (1 - cut / 100)
    if rng.random() < 0.5:
        return shown(rng, f"At the present rate, a city's landfill will be full in {y0} years. If the city begins now to recycle and compost {cut}% of what it buries, how much longer will the landfill last than under the old plan?", y1 - y0,
                   [(y1, "That is how long it will last in all."), (y0 * cut / 100, f"Burying {cut}% less each year stretches the time by more than {cut}%."), (y0, "That would hold only if the waste were cut in half."), (y0 * (1 - cut / 100), "Less waste makes the landfill last longer."), (y0 / (cut / 100) - y0 if cut != 50 else None, f"{100 - cut}% is still buried."), ((y1 - y0) * 1.5, None), ((y1 - y0) / 2, None)] if cut != 50 else
                   [(y1, "That is how long it will last in all."), (y0 * cut / 100, f"Burying {cut}% less each year stretches the time by more than {cut}%."), (y0 * 1.5, None), (y0 * 0.75, None), (y0 / 3, None), (y0 * 3, None)],
                   f"With {100 - cut}% of the waste still buried each year, the space lasts {y0} ÷ {(100 - cut) / 100:g} = {y1:.3g} years, which is {y1 - y0:.3g} years more.", None, u("years"), check=lambda w_: f"That makes {n3(y0 + w_)} years in all. At {100 - cut}% of the present rate, the city would by then have buried what now takes {n3((y0 + w_) * (100 - cut) / 100)} years, and there is room for {y0}.", **ENV)
    dens = rng.choice([0.5, 0.6, 0.8])
    space = rng.choice([1, 2, 3, 5])                          # million m³
    t = space * 1e6 * dens / (yr * (1 - cut / 100))
    f = lambda v: f"About {sf(v, 2)} years"
    if not 5 < t < 90:
        raise Degenerate
    return shown(rng, f"Each of the {pop:,} people of a city throws away {per:g} kg of waste a day, and {cut}% of it is recycled or composted. The rest goes to a landfill with {space} million m³ of space left, where a cubic meter holds {dens:g} t. How long will the landfill last?", t,
               [(space * 1e6 * dens / yr, "Only part of the waste is buried."), (space * 1e6 * dens / (yr * cut / 100), f"{cut}% is what is not buried."), (space * 1e6 / (yr * (1 - cut / 100)), f"A cubic meter holds {dens:g} t, not 1 t."), (space * 1e6 / dens / (yr * (1 - cut / 100)), "Multiply the space by the mass that each cubic meter holds."), (t * 1.6, None), (t / 10, None), (t / 1.8, None)],
               f"Buried each year: {pop:,} × {per:g} × 365 × {1 - cut / 100:g} ÷ 1,000 = {yr * (1 - cut / 100):,.0f} t. The space holds {space * 1e6 * dens:,.0f} t, so it lasts {f(t)[0].lower() + f(t)[1:]}.", None, f, gap=0.08, est=140, check=lambda v: f"In {n3(v)} years the city would bury {n3(v * yr * (1 - cut / 100) / 1e6)} million t. The space holds {n3(space * dens)} million t.", **ENV)


def up_and_down_stream(rng, d):
    """Oxygen below an outfall: why the sag lies downstream, and what would remove it."""
    pl = rng.choice(["a cannery", "a dairy", "a paper mill", "a sewage plant"])
    top = rng.choice([8.6, 8.8, 9.0, 9.2])
    dip = rng.choice([2.0, 2.4, 3.0])
    ox = [round(v, 1) for v in (top, top - 0.2, dip + rng.choice([2.6, 3.0]), dip, dip + 2.4, top - 0.6)]
    bact = [max(1, b + rng.randint(-1, 3)) for b in (2, 2, 60, 85, 30, 5)]
    stim = table("A river near an outfall: oxygen (mg/L) and bacteria (thousands per mL)", ["Site (km)", "Oxygen", "Bacteria"], [[neg(k), o, b] for k, o, b in zip([-2, -1, 1, 5, 15, 40], ox, bact)])
    base = f"The table gives the oxygen and the bacteria in a river at six sites. {pl[0].upper() + pl[1:]} empties waste water full of organic matter into the river at 0 km; sites with a minus sign are upstream."
    if rng.random() < 0.5:
        return grid(rng, f"{base} Why is there less oxygen at 5 km than at 1 km, though 1 km is closer to the source?",
                    ("Bacteria use oxygen as they break down the waste, which takes time", "The waste itself holds little oxygen, and more of it has arrived there"), ("the table shows the most bacteria at 5 km", "the oxygen has nearly recovered at 40 km"),
                    "If the waste simply diluted the oxygen, the lowest value would be right at the outfall.", "That shows that the river recovers. It does not explain why the low point is downstream.",
                    f"Bacteria rise from {bact[1]} to {bact[3]} thousand at 5 km, where oxygen is lowest, {ox[3]} mg/L. They feed on the waste as the water carries it along, and use oxygen faster than the air can replace it.", stim, join="; ", **ENV)
    return grid(rng, f"{base} The owners plan to bubble air through the waste water before it is let out, so that it holds as much oxygen as the river, but not to remove any of the organic matter. What should happen to the oxygen at 5 km?",
                ("It will still fall well below its level upstream", "It will stay close to its level upstream"), ("bacteria in the river will still have the waste to feed on", "the waste water will no longer dilute the oxygen in the river"),
                "The low point lies downstream of the outfall, where bacteria are most numerous. The oxygen is used up in the river itself.", "Dilution would show most at 1 km. The oxygen goes on falling to 5 km, so something in the river is using it.",
                f"Oxygen goes on falling from {ox[2]} mg/L at 1 km to {ox[3]} at 5 km, while bacteria increase. They use oxygen to break down the organic matter, and that matter would still be there. Treatment has to remove it.", stim, **ENV)


WASTE_CHOICES = [
    ("A city stops adding chlorine to its drinking water and treats it with ultraviolet light instead.", "Germs that get into the pipes after the plant are no longer killed", [("The water at the tap tastes more of chlorine than before", "No chlorine is added any more."), ("Harmful by-products form when the light reacts with chlorine", "Without chlorine those by-products do not form."), ("The light works only on viruses, so bacteria pass through alive", "Ultraviolet light damages the DNA of bacteria too.")], "Chlorine stays in the water on its way through the pipes. Ultraviolet light acts only at the plant and leaves nothing behind."),
    ("A crowded island burns its trash to make electricity and stops burying it.", "Some of the ash is toxic and needs a special place to be buried", [("The ash and cinders take up more space than the trash did before it was burned", "Burning shrinks the volume of trash greatly."), ("Methane leaks from the plant for decades after it is closed", "Methane comes from trash that rots without air in a landfill."), ("The plant yields no useful energy, because trash does not burn", "Much of trash is paper, plastic and food, which burn.")], "Metals and other toxic substances in the trash end up in the fly ash or the smoke. The smoke must be cleaned and the ash kept apart."),
    ("A town begins to compost its food and yard waste.", "The piles can smell and draw rats if they are not well kept", [("The town must buy more chemical fertilizer for its parks, gardens and ball fields", "Compost can take the place of some fertilizer."), ("The landfill fills up faster than it did before the change to compost", "Less waste goes to the landfill."), ("The finished compost has to be buried as toxic waste in the landfill", "Compost from food and yard waste is used on soil.")], "Compost makes a useful fertilizer and saves space in the landfill, but rotting food smells and attracts animals."),
]


# ------------------------------------------------------------------- Unit 9

def parts_per_million(rng, d):
    c0 = rng.choice([420, 425, 430])
    E = rng.choice([36, 39, 40, 42])                          # Gt CO2 a year
    share = 50
    gt = 7.8
    rise = E * share / 100 / gt
    goal = rng.choice([450, 460, 480, 500, 550])
    t = (goal - c0) / rise
    f = lambda v: f"About {v:.0f} years"
    if rng.random() < 0.6:
        return shown(rng, f"The air holds {c0} ppm of carbon dioxide. People give off {E} billion tons of it a year, about half of which stays in the air. It takes 7.8 billion tons to raise the concentration by 1 ppm. If emissions stay the same, how long until the air holds {goal} ppm?", t,
                   [((goal - c0) / (E / gt), "Only about half of the emissions stay in the air."), (goal / rise, "The air holds much carbon dioxide already; find the rise that is needed."), ((goal - c0) * gt / E * 4, "That takes half of the emissions twice. Half stays in the air, not a quarter."), ((goal - c0) / (E * 0.5), "It takes 7.8 billion tons to raise the concentration by 1 ppm."), (goal - c0, "The rise is not 1 ppm a year."), (t * 1.5, None), (t / 1.5, None)],
                   f"Each year {E} × 0.5 = {E / 2:g} billion tons stays in the air, which raises the concentration by {E / 2:g} ÷ 7.8 = {rise:.2f} ppm. {goal - c0} ÷ {rise:.2f} ≈ {t:.0f} years.", None, f, gap=0.08, est=130, check=lambda v: f"In {n3(v)} years the air would gain {rise:.2f} × {n3(v)} = {n3(rise * v)} ppm. It takes {goal - c0} ppm to reach {goal}.", **ENV)
    want = rng.choice([25, 40, 50])
    Emax = (goal - c0) / want * gt / 0.5
    if Emax > 0.92 * E or Emax < 8:
        raise Degenerate
    g = lambda v: f"About {v:.0f} billion tons a year"
    return shown(rng, f"The air holds {c0} ppm of carbon dioxide. About half of what people give off stays in the air, and it takes 7.8 billion tons to raise the concentration by 1 ppm. What yearly emissions would bring the air to {goal} ppm in {want} years?", Emax,
               [((goal - c0) / want * gt, "Only about half of the emissions stay in the air, so twice as much can be given off."), ((goal - c0) / want * gt * 0.5, "Half of the emissions stay in the air: divide by 0.5; do not multiply."), (Emax * 2.2, None), (goal * gt / 0.5 / want, "Use the rise in concentration, not the final value."), (Emax * 1.5, None), (Emax / 1.5, None), ((goal - c0), "That is the rise in ppm.")],
               f"The rise is {goal - c0} ppm in {want} years, or {(goal - c0) / want:g} ppm a year. That is {(goal - c0) / want:g} × 7.8 = {(goal - c0) / want * gt:.3g} billion tons staying in the air, half of what is given off: about {Emax:.0f} billion tons.", None, g, gap=0.08, est=130, check=lambda v: f"Half of {v:.0f} billion tons a year, over {want} years, would raise the air by {v * 0.5 / gt * want:.0f} ppm. The rise is {goal - c0} ppm.", **ENV)


def leaky_gas(rng, d):
    gwp = 30
    coal, gas = rng.choice([(1000, 400), (900, 400), (1000, 450), (950, 390), (900, 420)])          # kg CO2 per MWh
    be = (coal - gas) / gwp                                   # kg methane leaked per MWh
    f = lambda v: f"{sf(v, 2)} kg"
    if rng.random() < 0.5:
        return shown(rng, f"For each megawatt-hour of electricity, a coal plant gives off {coal:,} kg of carbon dioxide and a gas plant {gas} kg. Some of the gas, which is methane, leaks before it reaches the plant. Over 100 years, 1 kg of methane warms the climate as much as {gwp} kg of carbon dioxide. How much methane would have to leak for each megawatt-hour to cancel the climate advantage of gas?", be,
                   [(coal / gwp, "The gas plant gives off carbon dioxide too."), (coal - gas, "That is in kilograms of carbon dioxide. Methane is far stronger."), (gas / gwp, "Compare the leak with the difference between the two plants."), ((coal - gas) * gwp / 1000 if abs((coal - gas) * gwp / 1000 - be) > 2 else None, "Divide by the strength of methane; do not multiply."), ((coal + gas) / gwp, "Subtract the emissions of the gas plant; do not add them."), (be * 1.7, None), (be / 2, None)],
                   f"Gas saves {coal:,} − {gas} = {coal - gas} kg of carbon dioxide. Leaked methane with the same effect: {coal - gas} ÷ {gwp} = {f(be)}.", None, f, est=130, check=lambda v: f"A leak of {f(v)} counts as {n3(v * gwp)} kg of carbon dioxide and brings gas to {n3(gas + v * gwp)} kg. Coal stands at {coal:,} kg.", **ENV)
    leak = rng.choice([v for v in (2, 4, 5, 6, 8, 10) if v < be * 0.92])
    tot = gas + leak * gwp
    cut = 100 * (coal - tot) / coal
    g = lambda v: f"{v:.0f}%"
    return shown(rng, f"For each megawatt-hour of electricity, a coal plant gives off {coal:,} kg of carbon dioxide and a gas plant {gas} kg, and {leak} kg of methane leaks on the way to the gas plant. Over 100 years, 1 kg of methane warms the climate as much as {gwp} kg of carbon dioxide. By what percent does a change from coal to gas lower the effect on the climate?", cut,
               [(100 * (coal - gas) / coal, "That leaves out the methane that leaks."), (100 * tot / coal, "That is the share of the effect that remains."), (100 * (coal - gas - leak) / coal if abs(100 * (coal - gas - leak) / coal - 100 * (coal - gas) / coal) > 3 else None, f"Each kilogram of methane counts as {gwp} kg of carbon dioxide."), (100 * (coal - tot) / tot if (coal - tot) / tot < 1 else None, "Divide by the emissions of the coal plant, where the change begins."), (100 * leak * gwp / coal, "That is the effect of the leak alone."), (cut * 1.4, None), (cut / 2, None)],
               f"The leak counts as {leak} × {gwp} = {leak * gwp} kg of carbon dioxide, so gas comes to {tot} kg. ({coal:,} − {tot}) ÷ {coal:,} = {g(cut)}.", None, g, gap=0.05, est=130, check=lambda v: f"A cut of {g(v)} would bring the effect to {n3(coal * (1 - v / 100))} kg. Gas with its leak comes to {gas} + {leak} × {gwp} = {tot} kg.", **ENV)


def which_ice(rng, d):
    a, b = rng.choice([(300, 200), (400, 250), (250, 150), (500, 200)])
    land = rng.choice([(a, b), (b, a)])
    L, S = land
    rise = L / 360
    f = lambda v: f"About {sf(v, 2)} mm"
    if rng.random() < 0.6:
        return shown(rng, f"In one year, {L} billion tons of ice melts from ice sheets on land, and {S} billion tons of sea ice that was floating melts as well. It takes about 360 billion tons of water to raise the level of the ocean by 1 mm. By how much does the melting raise the sea level?", rise,
                   [((L + S) / 360, "Floating ice already pushes aside its own weight of water, so it adds almost nothing when it melts."), (S / 360, "Floating ice adds almost nothing. The ice on land does."), (abs(L - S) / 360, "Melting sea ice does not take water away from the ocean."), (360 / L, "Divide the mass of water added by the mass needed for 1 mm."), (rise * 2, None), (rise / 2 if abs(rise / 2 - S / 360) > 0.04 else None, None), (L / 100, None)],
                   f"Floating ice displaces its own weight of water, so its melting hardly changes the level. The ice from land adds {L} ÷ 360 = {rise:.2f} mm.", None, f, gap=0.06, check=lambda v: f"Raising the ocean by {sf(v, 2)} mm takes {n3(360 * v)} billion tons of water. The ice on land gives {L} billion.", **ENV)
    return grid(rng, "Suppose that all of the sea ice of the Arctic Ocean melted in one summer, and no ice on land did. What would happen to the sea level and to the warming of the region?", ("The level would hardly change", "The level would rise by several meters"), ("the darker water would take in more sunlight", "the melting would keep the region cool for years"),
                "Floating ice already pushes aside its own weight of water.", "Ice reflects sunlight, and open water absorbs it. Once the ice is gone, nothing holds the warming back.",
                "Floating ice takes the place of its own weight of water, so melting it adds almost nothing. Without its bright cover the sea absorbs more sunlight, which speeds up the warming.", join=", and ", **ENV)


def spreading_vine(rng, d):
    r0, v = rng.choice([1, 2, 3, 5]), rng.choice([1, 2, 3])
    k = rng.choice([2, 3, 4, 5])
    t = r0 * (k - 1) / v
    if abs(t * 2 - round(t * 2)) > 1e-9:
        raise Degenerate
    if rng.random() < 0.5:
        return shown(rng, f"An invasive vine covers a roughly circular area and spreads outward by {v} km a year in every direction. It now reaches {r0} km from its center. How long will it take to cover {k * k} times its present area?", t,
                   [(r0 * (k * k - 1) / v, "The area grows as the square of the distance from the center."), (r0 * k / v, f"It already reaches {r0} km."), (k * k, "The area does not grow by the same amount each year."), (t * 2, None), (t / 2, None), (r0 * k * k / v, None)],
                   f"The area goes as the square of the radius, so the radius must grow {k} times, from {r0} to {r0 * k} km. At {v} km a year that takes {t:g} year{'s' if t != 1 else ''}.", None, u("years"), check=lambda w: f"In {n3(w)} years the vine will reach {n3(r0 + v * w)} km, {n3((r0 + v * w) / r0)} times as far as now, and cover {n3(((r0 + v * w) / r0) ** 2)} times the area.", **ENV)
    back = rng.choice([2, 3, 4, 5])
    r1 = r0 + v * back
    ratio = (r1 / r0) ** 2
    g = lambda x: f"{n3(x) if x >= 10 else sf(x, 2)} times as much"
    return shown(rng, f"An invasive vine covers a roughly circular area and spreads outward by {v} km a year in every direction. It now reaches {r0} km from its center. Removing it costs the same for each square kilometer. How much will it cost to remove the vine if the work is put off for {back} years, compared with now?", ratio,
               [(r1 / r0, "The cost goes with the area, which grows as the square of the distance."), (back, "The cost goes with the area, which does not grow evenly with time."), (1 + v * back / r0 * 2 if abs(1 + 2 * v * back / r0 - ratio) > 0.4 else None, None), (2 * ratio, None), ((v * back / r0) ** 2 if v * back != r0 else None, "Add the distance it reaches now."), (ratio / 2, None), (ratio * 1.5, None), (back ** 2 if abs(back ** 2 - ratio) > 0.3 else None, None)],
               f"In {back} years it will reach {r0} + {v} × {back} = {r1} km. The area goes as the square: ({r1}/{r0})² {'=' if float(n3(ratio)) == ratio else '≈'} {n3(ratio)}.", None, g, gap=0.05, check=lambda w: f"That would be the cost at {n3(r0 * math.sqrt(w))} km from the center. In {back} years the vine will reach {r1} km.", **ENV)


GLOBAL_CHOICES = [
    ("To protect the ozone layer, countries replaced CFCs in refrigerators with HFCs.", "HFCs that leak out trap heat many times as strongly as carbon dioxide", [("HFCs release chlorine high in the air, where it destroys ozone faster", "HFCs hold no chlorine, which is why they were chosen."), ("HFCs block ultraviolet light, so plants on the ground grow more slowly", "Ozone does that, not the small amount of HFCs in the air."), ("HFCs turn to acid in rain clouds and lower the pH of lakes", "Acid rain comes from oxides of sulfur and nitrogen.")], "HFCs do little harm to ozone, but they are strong greenhouse gases. In 2016 countries agreed to phase them down as well."),
    ("To control a beetle that eats its sugarcane, a country brings in a toad from another continent.", "The toad may eat or poison native animals and spread out of control", [("The toad will wipe out the beetle and then starve, so the beetle returns", "A toad that eats many kinds of prey does not depend on the beetle."), ("The toad will breed with native frogs and make them resistant to the beetle", "Different species like these do not breed with each other, and frogs do not need protection from the beetle."), ("The toad will leave a chemical in the soil that harms the sugarcane", "The toad acts on other animals, not on the soil.")], "An animal that eats many things and has no enemies in its new home can become a pest itself. Specialists that attack only one species are safer."),
    ("A nation pays to plant one fast-growing kind of tree over old pastures to take up carbon.", "A forest of one species shelters few kinds of wildlife and can fall to one pest", [("The trees give off more carbon dioxide than they take in while they grow", "A growing tree takes in more than it gives off."), ("The trees must be cut and burned each year to keep the carbon out of the air", "The carbon stays in the wood while the trees stand. Burning them would send it back."), ("The trees store no carbon until they have reached their full height", "They store carbon in new wood all the time that they grow.")], "Trees of one kind and one age offer food and shelter to few species, and a pest that attacks one can attack all of them. A mix of native trees would shelter more."),
]


# ------------------------------------------------------------------- data and experiments

def total_and_each(rng, d):
    names = [f"Country {c}" for c in rng.sample("PQRS", 4)]
    pop = [rng.choice([10, 20, 25]), rng.choice([40, 50, 80]), rng.choice([100, 200, 250]), rng.choice([400, 500, 800])]
    per = [rng.choice([16, 18, 20]), rng.choice([12, 14, 15]), rng.choice([6, 8, 9]), rng.choice([1.5, 2, 2.5])]
    tot = [a * b for a, b in zip(pop, per)]
    o = sorted(range(4), key=lambda i: -tot[i])
    if tot[o[0]] < 1.1 * tot[o[1]] or o[0] == 0:
        raise Degenerate
    sh = sorted(range(4), key=lambda i: names[i])
    stim = table("People, in millions, and carbon dioxide emitted in a year, in millions of tons", ["Country", "People", "CO₂"], [[names[i][-1], pop[i], f"{tot[i]:,.0f}"] for i in sh])
    if rng.random() < 0.5:
        i = 0
        return words(rng, "A treaty asks that every person in the world be allowed the same yearly emissions of carbon dioxide. By this standard, which of the four countries has the most to cut for each of its people?", names[i],
                    [(names[k], f"It gives off {tot[k]:,g} ÷ {pop[k]} = {per[k]:g} t for each person, less than {per[i]:g} t." + (" Its total is the largest." if k == o[0] else "")) for k in range(1, 4)],
                    "Divide the total by the number of people: " + ", ".join(f"{names[k][-1]} {per[k]:g} t" for k in sh) + f". {names[0]} has the smallest population and the largest emissions for each person.", stim, **ENV)
    a, b = rng.sample(range(4), 2)
    if per[a] < per[b]:
        a, b = b, a
    new = pop[a] * per[b]
    f = lambda v: f"{v:,.0f} million t"
    return shown(rng, f"If the people of {names[a]} came to give off as much carbon dioxide each as the people of {names[b]} do now, by how much would the total emissions of {names[a]} fall?", tot[a] - new,
               [(new, "That is the new total, not the fall."), (abs(tot[a] - tot[b]), "The two countries do not have the same number of people."), (tot[a], "Some emissions would remain."), ((per[a] - per[b]) * pop[b], f"Multiply by the population of {names[a]}."), ((tot[a] - new) * 1.4, None), ((tot[a] - new) / 2, None)],
               f"{names[a]}: {tot[a]:,g} ÷ {pop[a]} = {per[a]:g} t each. {names[b]}: {tot[b]:,g} ÷ {pop[b]} = {per[b]:g} t each. At the lower figure {names[a]} would give off {pop[a]} × {per[b]:g} = {new:,g} million t, a fall of {f(tot[a] - new)}.", stim, f, est=130, check=lambda v: f"That fall would leave {n3(tot[a] - v)} million t, or {n3((tot[a] - v) / pop[a])} t for each person in {names[a]}. In {names[b]} it is {per[b]:g} t.", **ENV)


def lines_that_cross(rng, d):
    a0, a1 = rng.choice([(200, -4), (240, -6), (180, -3), (300, -5), (260, -8)])
    b0, b1 = rng.choice([(20, 5), (40, 2), (30, 3), (60, 4), (50, 5), (20, 4), (10, 3)])
    x = (a0 - b0) / (b1 - a1)
    if abs(x - round(x)) > 1e-9 or not 14 < x < 60:
        raise Degenerate
    y = [0, 5, 10]
    nm = rng.choice([("Coal", "Wind and solar", "TWh"), ("Forest", "Cropland", "thousand ha"), ("Landfilled", "Recycled", "thousand t")])
    stim = table(f"Two trends in a country ({nm[2]})", ["Year", nm[0], nm[1]], [[2015 + t, a0 + a1 * t, b0 + b1 * t] for t in y])
    f = lambda v: f"{v:.0f}"
    Y = 2015 + x
    if rng.random() < 0.65:
        return shown(rng, f"If both trends in the table go on in straight lines, in what year will the two figures be equal?", Y,
                   [(2025 + x, "Count from 2015, the first year in the table."), (2015 + (a0 - b0) / abs(a1) if (a0 - b0) / abs(a1) < 150 else None, "Both figures change, so the gap closes faster than that."), (2015 + (a0 - b0) / b1 if (a0 - b0) / b1 < 150 else None, "Both figures change, so the gap closes faster than that."), (2015 + a0 / abs(a1) if a0 / abs(a1) < 150 else None, f"That is when the first figure would reach zero."), (Y - 6, None), (Y + 7, None), (Y - 12 if Y - 12 > 2026 else None, None)],
                   f"In 2015 the gap is {a0} − {b0} = {a0 - b0}. Each year the first figure falls by {-a1} and the second rises by {b1}, so the gap closes by {b1 - a1} a year. {a0 - b0} ÷ {b1 - a1} = {x:.0f} years after 2015: {f(Y)}.", stim, f, gap=0.0005, years=True, check=lambda v: f"In {f(v)} the first figure would be {a0 + a1 * round(v - 2015)} and the second {b0 + b1 * round(v - 2015)}: " + ("still apart." if v < Y else "they have crossed already."), **ENV)
    t = rng.choice([15, 20])
    s_ = lambda v: f"{v:.0f}%"
    a, b = a0 + a1 * t, b0 + b1 * t
    if a <= 5:
        raise Degenerate
    p = 100 * b / (a + b)
    return shown(rng, f"If both trends in the table go on in straight lines, what percent of the two together will {nm[1].lower()} make up in {2015 + t}?", p,
               [(100 * (b0 + 10 * b1) / (a0 + 10 * a1 + b0 + 10 * b1), "That is for 2025, the last year in the table."), (100 * b / a if b < a else None, "Divide by the two together."), (100 * a / (a + b), f"That is the share of {nm[0].lower()}."), (100 * b / a0, "Divide by the two together in the same year."), (p * 1.35 if p < 70 else None, None), (p * 0.7, None)],
               f"In {2015 + t}: {nm[0].lower()} {a0} − {-a1} × {t} = {a}, and {nm[1].lower()} {b0} + {b1} × {t} = {b}. {b} ÷ {a + b} = {s_(p)}.", stim, s_, gap=0.05, years=True, check=lambda v: f"In {2015 + t} the two make {a} + {b} = {a + b}. {s_(v)} of that would be {n3(v / 100 * (a + b))}, and {nm[1].lower()} will be at {b}.", **ENV)


STUDIES = [
    ("To see whether compost helps tomatoes, a student puts compost on the plants along a sunny south wall and none on the plants along a north wall. The plants with compost yield more.", "Give compost to half of the plants along each wall", [("Weigh the tomatoes from both walls on a more exact scale", "A better scale would measure the same confused result."), ("Use twice as many tomato plants along each of the two walls", "More plants would still leave sunlight and compost changing together."), ("Go on with the same experiment for two more summers", "The south wall would be sunnier every summer.")], "The two groups differ in sunlight as well as compost. With both treatments along each wall, sunlight affects them alike."),
    ("To see whether a new trap lowers the number of mosquitoes, a town counts them in June, puts up traps, and counts again in October. There are far fewer in October.", "Count in a similar town without traps in the same two months", [("Count at twice as many places in the town in June and in October", "That would give better counts of a change that has another possible cause."), ("Count on ten nights in each month and take the average", "That smooths out chance, but the season still changes."), ("Put up twice as many traps at the start of the study", "The season would still change along with the traps.")], "Mosquitoes may be fewer in October because it is cooler. A town without traps shows how much of the fall comes from the season."),
    ("To see whether road salt harms frogs, students compare one pond beside a highway with one pond in a forest. The pond by the highway is saltier and has fewer tadpoles.", "Raise tadpoles in tanks that differ only in the amount of salt", [("Count the tadpoles in the two ponds every week, not once", "The ponds would still differ in many ways besides salt."), ("Measure the salt in the two ponds with a better meter", "The salt is not in doubt; its effect is."), ("Take water from the middle of each pond and not the edge", "The place in the pond is not in question. One pond lies beside a road and the other does not.")], "The ponds also differ in noise, shade, oil and traffic. In tanks that are alike except for salt, a difference must come from the salt."),
    ("To see whether a river cleanup worked, an agency measures the oxygen once before it, on a cold morning in March, and once after it, on a hot afternoon in August.", "Measure at the same time of day and season, before and after", [("Have two people read the meter each time and compare", "Careful reading does not make March and August alike."), ("Measure at five depths on each of the two days and take the averages", "The water would still be cold on one day and warm on the other."), ("Report the oxygen to two decimal places, not one", "More decimal places do not make the two days alike.")], "Cold water holds more oxygen than warm water, so the season alone changes the reading. The two measurements must be made in like conditions."),
    ("To see whether shade-grown coffee supports more birds, a researcher counts birds for one hour on a shade farm at dawn and for one hour on a sunny farm at noon, and finds more on the shade farm.", "Count on several farms of each kind at the same time of day", [("Count for three hours on each of the two farms and not for only one", "The counts would still be made at different times of day."), ("Use stronger binoculars on the farm in full sun", "That adds another difference between the two counts."), ("Ask the two farmers which birds they have seen", "Their reports would not be made in the same way or at the same hours.")], "Birds are more active at dawn than at noon, so the hour alone could explain the result. One farm of each kind is also too few."),
    ("To see whether a fertilizer pollutes streams, a class samples a stream below a farm that uses it and finds a high level of nitrate.", "Sample the same stream above the farm on the same day", [("Sample the stream at three more points farther below the farm", "That says more about the water below the farm, not about where the nitrate came from."), ("Test the samples for phosphate as well as for nitrate", "Another nutrient would not show where the nitrate came from."), ("Send the samples to two different laboratories and compare", "The level is not in doubt; its source is.")], "The nitrate may already have been in the water. A sample from above the farm shows how much the farm added."),
]


def mend_the_study(rng, d):
    setting, right, wrong, why = rng.choice(STUDIES)
    return words(rng, f"{setting} Which change would do the most to show whether the {'cleanup worked' if 'cleanup' in setting else 'conclusion is sound'}?", right, wrong, why, None, est=80, **ENV)


hard("apes",
     ("env_ecosystems", what_limits_algae, 1), ("env_ecosystems", shared_waters, 1), ("env_ecosystems", land_and_productivity, 1),
     ("env_cycles", how_long_it_stays, 1), ("env_cycles", nitrogen_budget, 1), ("env_cycles", field_to_plate, 1), ("env_cycles", trees_for_a_plant, 1),
     ("env_biodiversity", four_islands, 1), ("env_biodiversity", shrinking_habitat, 1), ("env_biodiversity", resistant_few, 1),
     ("env_populations", when_equal, 1), ("env_populations", with_migration, 1), ("env_populations", momentum_of_youth, 1), ("env_populations", life_table, 1), ("env_populations", crowding_or_weather, 1),
     ("env_earth", over_the_mountain, 1), ("env_earth", soil_in_a_jar, 1), ("env_earth", paved_watershed, 1), ("env_earth", losing_ground, 1),
     ("env_agriculture", switch_irrigation, 1), ("env_agriculture", survivors_of_the_spray, 1), ("env_agriculture", grain_for_meat, 1), ("env_agriculture", tradeoff("farm", FARM_CHOICES), 1),
     ("env_land", best_catch, 1), ("env_land", falling_water_table, 1), ("env_land", footprint, 1), ("env_land", tradeoff("land", LAND_CHOICES), 1),
     ("env_energy", bulbs_that_pay, 1), ("env_energy", roof_of_panels, 1), ("env_energy", coal_for_a_day, 1), ("env_energy", heat_two_ways, 1), ("env_energy", two_wastes, 1), ("env_energy", tradeoff("energy", ENERGY_CHOICES), 1),
     ("env_air", two_filters, 1), ("env_air", smog_chamber, 1), ("env_air", acid_in_the_lake, 1), ("env_air", tradeoff("air", AIR_CHOICES), 1),
     ("env_pollution", safe_to_drink, 1), ("env_pollution", river_and_outfall, 1), ("env_pollution", years_of_landfill, 1), ("env_pollution", up_and_down_stream, 1), ("env_pollution", tradeoff("waste", WASTE_CHOICES), 1),
     ("env_global", parts_per_million, 1), ("env_global", leaky_gas, 1), ("env_global", which_ice, 1), ("env_global", spreading_vine, 1), ("env_global", tradeoff("global", GLOBAL_CHOICES), 1),
     ("env_data", total_and_each, 1), ("env_data", lines_that_cross, 1), ("env_data", mend_the_study, 1))
