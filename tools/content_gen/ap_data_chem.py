"""AP Chemistry questions on graphs, diagrams and data. See ap_data.py.

Constants (R = 0.0821 L·atm/(mol·K), h = 6.63 × 10⁻³⁴ J·s, c = 3.00 × 10⁸ m/s) are given in
the question that needs them. Elements in the spectra are named only where the count of
electrons fixes them; isotopes belong to an invented element X.
"""
from __future__ import annotations

import math

from . import figures as F
from .ap_core import Degenerate, dec, sup, table
from .ap_data import ask, both_ways, course

SUBS = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def _ask(rng, prompt, right, wrong, why, stim, **kw):
    return ask(rng, prompt, right, wrong, why, stim, tags=["chemistry"], **kw)


def gas_samples(rng, d):
    R = 0.0821
    gases = rng.sample([("He", 4.0), ("N₂", 28.0), ("O₂", 32.0), ("CO₂", 44.0), ("CH₄", 16.0), ("Ar", 40.0)], 4)
    rows = [(rng.choice([0.5, 1.0, 1.5, 2.0, 3.0]), rng.choice([2.0, 4.0, 5.0, 6.0, 8.0, 10.0]), rng.choice([250, 300, 400, 500])) for _ in range(4)]
    n = [p * v / (R * t) for p, v, t in rows]
    i = rng.randrange(4)
    p, v, t = rows[i]
    L = [f"Flask {k}" for k in (1, 2, 3, 4)]
    if d == "easy":
        q = [p * v / t for p, v, t in rows]
        top = sorted(q, reverse=True)
        if top[0] < 1.2 * top[1]:
            raise Degenerate
        k = q.index(top[0])
        if rows[k][0] * rows[k][1] == max(a * b for a, b, _ in rows) and rng.random() < 0.4:
            raise Degenerate
        return _ask(rng, "Which flask holds the most moles of gas?", L[k], [(L[j], f"Its PV/T is {dec(q[j], 4)}, less than {dec(q[k], 4)}.") for j in range(4) if j != k],
                    f"From PV = nRT, n is proportional to PV/T, whatever the gas. {L[k]} has the largest value, {dec(q[k], 4)}.",
                    table("Four gas samples", ["Flask", "Gas", "P (atm)", "V (L)", "T (K)"], [[j + 1, g[0], dec(a, 1), dec(b, 1), c] for j, (g, (a, b, c)) in enumerate(zip(gases, rows))]))
    if d == "medium":
        ans = n[i]
        f = lambda x: f"{x:.3f} mol"
        return _ask(rng, f"How many moles of gas are in {L[i]}? (R = 0.0821 L·atm/(mol·K))", f(ans), [(f(p * v / (R * (t - 273))) if t > 280 else f(ans * 3), "The temperature is already in kelvins."), (f(1 / ans), "That is the inverse: n = PV/(RT)."), (f(p / (R * t)), "Multiply by the volume."), (f(v / (R * t)), "Multiply by the pressure."), (f(p * v / t), "Divide by R as well.")],
                    f"n = PV/(RT) = ({dec(p, 1)})({dec(v, 1)}) ÷ [(0.0821)({t})] = {f(ans)}.", table("Four gas samples", ["Flask", "P (atm)", "V (L)", "T (K)"], [[j + 1, dec(a, 1), dec(b, 1), c] for j, (a, b, c) in enumerate(rows)]))
    M = gases[i][1]
    masses = [g[1] * k for g, k in zip(gases, n)]
    names = [g[0] for g in gases]
    return _ask(rng, f"What is the gas in {L[i]}? (R = 0.0821 L·atm/(mol·K))", names[i], [(names[j], f"Its molar mass is {dec(gases[j][1], 0)} g/mol; the sample's is about {dec(M, 0)}.") for j in range(4) if j != i],
                f"n = PV/(RT) = {n[i]:.3f} mol, and {masses[i]:.2f} g ÷ {n[i]:.3f} mol = {dec(M, 0)} g/mol, the molar mass of {names[i]}.",
                table("Four samples of pure gas", ["Flask", "m (g)", "P (atm)", "V (L)", "T (K)"], [[j + 1, f"{m:.2f}", dec(a, 1), dec(b, 1), c] for j, (m, (a, b, c)) in enumerate(zip(masses, rows))]))


def speed_curves(rng, d):
    """Maxwell-Boltzmann distributions: one gas at two temperatures, or two gases at one."""
    vp = lambda T, M: math.sqrt(2 * 8.314 * T / (M / 1000))
    two_t = d == "easy" or (d == "hard" and rng.random() < 0.5)
    if two_t:
        gas, M = rng.choice([("N₂", 28), ("O₂", 32), ("Ar", 40), ("CO₂", 44)])
        T1, T2 = rng.choice([(300, 900), (300, 1000), (250, 800)])
        a, b = (T1, M), (T2, M)
        cap = f"Speeds of molecules in two samples of {gas}"
    else:
        (g1, m1), (g2, m2) = rng.choice([(("Ar", 40), ("Ne", 20)), (("CO₂", 44), ("CH₄", 16)), (("O₂", 32), ("CH₄", 16)), (("Kr", 84), ("N₂", 28))])
        a, b = (300, m1), (300, m2)
        cap = f"Speeds of particles of {g1} and {g2} at 300 K"
    va, vb = vp(*a), vp(*b)                              # a is the slower curve
    top = 100
    f = lambda v: (lambda x: top * math.e * (x / v) ** 2 * math.exp(-(x / v) ** 2) * va / v)
    lab = rng.sample(["Curve 1", "Curve 2"], 2)
    lines = [F.fn(n, f(v), 0, 1800, n=48, **s) for (n, v), s in zip(sorted([(lab[0], va), (lab[1], vb)]), ({}, {"style": "dashed"}))]
    stim = F.stimulus(F.graph(cap, "Speed (m/s)", "Number of particles", (0, 1800, 300), F.axis(0, 110, ticks=[(0, "0")]), lines=lines, legend=True))
    if d == "easy":
        right, wrong = both_ways([lab[1], lab[0]], ["its particles have the higher average speed", "its peak is taller"], lab[1], "its particles have the higher average speed", lambda v, r: "Temperature sets the average kinetic energy. Look at where the curve sits along the axis, not at its height.")
        return _ask(rng, "Both curves are for equal amounts of the same gas. Which one is for the hotter sample?", right, wrong, f"{lab[1]} is shifted toward higher speeds. Its peak is lower only because the same number of particles is spread over a wider range.", stim)
    if d == "medium":
        right = f"{lab[0]} is {g1}, because heavier particles are slower on average"
        return _ask(rng, "The two samples are at the same temperature and hold equal numbers of particles. Which statement is correct?", right, [
            (f"{lab[1]} is {g1}, because heavier particles have more kinetic energy", "At the same temperature the average kinetic energies are equal."),
            (f"{lab[0]} is {g2}, because lighter particles have less kinetic energy", "At the same temperature the average kinetic energies are equal."),
            (f"{lab[1]} is {g1}, because its peak is lower and there are fewer particles", "The samples hold equal numbers of particles.")],
                    f"Average kinetic energy depends only on temperature, so the particles with more mass have the lower speeds. {g1} ({m1} g/mol) is heavier than {g2} ({m2} g/mol).", stim)
    if two_t:
        right, wrong = both_ways([lab[1], lab[0]], ["more of its molecules are beyond the energy a reaction needs", "its molecules all have the same energy"], lab[1], "more of its molecules are beyond the energy a reaction needs", lambda v, r: "Only molecules in the far right tail have enough energy to react. Compare the tails.")
        return _ask(rng, "A reaction of this gas has a high activation energy. In which sample is it faster?", right, wrong, f"The tail of {lab[1]} at high speeds holds far more molecules, and only fast molecules can get over the energy barrier.", stim)
    right, wrong = both_ways(["The average kinetic energies are equal", "The average kinetic energies differ"], ["the samples are at the same temperature", "the curves peak at different speeds"], "The average kinetic energies are equal", "the samples are at the same temperature", lambda v, r: "Kinetic energy depends on mass as well as speed. Which single property fixes its average?")
    return _ask(rng, "How do the average kinetic energies of the particles in the two samples compare?", right, wrong, "Average kinetic energy depends on temperature alone. The lighter particles make up for their smaller mass with higher speed.", stim)


def mass_spectra(rng, d):
    lo = rng.choice([24, 35, 46, 63, 69, 79, 107, 121])
    gap = rng.choice([1, 2])
    three = d == "medium"
    if three:
        p = rng.choice([[70, 20, 10], [60, 30, 10], [50, 30, 20], [80, 10, 10], [10, 30, 60], [20, 20, 60]])
        ms = [lo, lo + 1, lo + 2]
    else:
        x = rng.choice([20, 25, 30, 40, 60, 70, 75, 80])
        p, ms = [x, 100 - x], [lo, lo + gap]
    avg = sum(m * q for m, q in zip(ms, p)) / 100
    stim = F.stimulus(F.bar_chart("Mass spectrum of element X", "Mass (amu)", "Relative abundance (%)", ms, p, y=(0, 100, 20), show_values=d != "hard"))
    if d == "easy":
        k = p.index(max(p))
        near = min(ms, key=lambda m: abs(m - avg))
        return _ask(rng, "To which value is the average atomic mass of element X closest?", f"{dec(avg, 1)} amu", [(f"{dec(sum(ms) / len(ms), 1)} amu", "That is the plain average of the masses. Weight each mass by its abundance."), (f"{dec(sum(m * q for m, q in zip(ms, p[::-1])) / 100, 1)} amu", "The abundances are switched."), (f"{ms[k]}.0 amu", "That is the most common isotope alone."), (f"{ms[1 - k]}.0 amu", "That is the less common isotope alone.")],
                    f"({p[0] / 100:.2f})({ms[0]}) + ({p[1] / 100:.2f})({ms[1]}) = {dec(avg, 1)}.", stim, rank=False)
    if d == "medium":
        return _ask(rng, "What is the average atomic mass of element X?", f"{avg:.1f} amu", [(f"{sum(ms) / 3:.1f} amu", "That is the plain average. Weight each mass by its abundance."), (f"{sum(m * q for m, q in zip(ms, p[::-1])) / 100:.1f} amu", "The abundances are matched with the wrong masses."), (f"{ms[p.index(max(p))]:.1f} amu", "That is the most common isotope alone."), (f"{ms[2]:.1f} amu", "That is the heaviest isotope alone."), (f"{ms[0]:.1f} amu", "That is the lightest isotope alone.")],
                    " + ".join(f"({q / 100:.2f})({m})" for m, q in zip(ms, p)) + f" = {avg:.1f}.", stim, rank=False)
    x = rng.choice([v for v in (10, 20, 30, 40, 60, 70, 80, 90)])
    avg = (ms[0] * x + ms[1] * (100 - x)) / 100
    stim = table("Isotopes of element X", ["", "Mass (amu)"], [["Lighter isotope", ms[0]], ["Heavier isotope", ms[1]], ["Average atomic mass", dec(avg, 1)]])
    return _ask(rng, "Element X has only these two isotopes. What percent of its atoms are the lighter isotope?", f"{x}%", [(f"{100 - x}%", "That is the heavier isotope."), ("50%", "The average would then lie midway between the two masses."), (f"{x + 5}%", "Check the algebra."), (f"{x - 5}%", "Check the algebra."), (f"{dec((avg - ms[0]) * 10, 0)}%", "Divide the distance from the average by the gap between the masses.")],
                f"Let x be the fraction of the lighter isotope: {ms[0]}x + {ms[1]}(1 − x) = {dec(avg, 1)}, so x = {x / 100:.2f}. The average lies nearer the more common isotope.", stim, rank=False)


_SHELLS = [("1s", 2), ("2s", 2), ("2p", 6), ("3s", 2), ("3p", 6), ("4s", 2)]
_EL = {5: "B", 6: "C", 7: "N", 8: "O", 9: "F", 10: "Ne", 11: "Na", 12: "Mg", 13: "Al", 14: "Si", 15: "P", 16: "S", 17: "Cl", 18: "Ar", 19: "K", 20: "Ca"}


def photoelectron(rng, d):
    z = rng.choice(list(_EL))
    left, peaks = z, []
    for name, cap in _SHELLS:
        if left <= 0:
            break
        peaks.append((name, min(cap, left)))
        left -= cap
    stim = F.stimulus(F.bar_chart("Photoelectron spectrum of an element", "Peak, from highest binding energy to lowest", "Relative number of electrons", [str(i + 1) for i in range(len(peaks))], [n for _, n in peaks], y=(0, 7, 1), show_values=True))
    if d == "easy":
        k = rng.randrange(len(peaks))
        return _ask(rng, f"Which sublevel do the electrons of peak {k + 1} come from?", peaks[k][0], [(n, "Sublevels fill in the order 1s, 2s, 2p, 3s, 3p, 4s, and those closest to the nucleus have the highest binding energy.") for n, _ in _SHELLS if n != peaks[k][0]],
                    f"Reading from the highest binding energy, the peaks are {', '.join(n for n, _ in peaks)}.", stim)
    if d == "medium":
        near = [q for q in (z - 2, z - 1, z + 1, z + 2, z + 8, z - 8) if q in _EL]
        return _ask(rng, "Which element gives this spectrum?", _EL[z], [(_EL[q], f"It has {q} electrons; the peaks here add up to {z}.") for q in near], f"The peaks hold {' + '.join(str(n) for _, n in peaks)} = {z} electrons in a neutral atom, which is {_EL[z]}.", stim)
    if z + 1 not in _EL or z in (10, 18):
        raise Degenerate
    right, wrong = both_ways(["It would be at a higher energy", "It would be at a lower energy"], ["the nucleus has one more proton", "the atom has one more electron"], "It would be at a higher energy", "the nucleus has one more proton", lambda v, r: "Binding energy measures how strongly the nucleus holds an electron.") if rng.random() < 0.5 else (None, None)
    if right:
        return _ask(rng, "How would peak 1 differ in the spectrum of the next element in the periodic table?", right, wrong, "Each added proton pulls the 1s electrons more strongly, so more energy is needed to remove them.", stim)
    val = peaks[-1]
    return _ask(rng, "How many of this atom's electrons are in its outermost shell?", sum(n for s, n in peaks if s[0] == val[0][0]), [(val[1], f"That is the {val[0]} sublevel alone; count every sublevel of the shell."), (z, "That is every electron in the atom."), (len(peaks), "That is the number of peaks."), (peaks[0][1] + 1, "Add the peaks that belong to the highest shell."), (z - sum(n for s, n in peaks if s[0] == val[0][0]), "Those are the inner electrons.")],
                f"The highest shell is n = {val[0][0]}: {' + '.join(f'{n} in {s}' for s, n in peaks if s[0] == val[0][0])}.", stim, rank=False)


def _titration(ca, va, cb, ka):
    """pH after adding v mL of strong base; ka None for a strong acid."""
    def ph(v):
        na, nb, tot = ca * va, cb * v, va + v
        if ka is None:
            x = (na - nb) / tot
            return -math.log10(x) if x > 1e-7 else (14 + math.log10(-x) if x < -1e-7 else 7.0)
        if v <= 0:
            return -math.log10((-ka + math.sqrt(ka * ka + 4 * ka * ca)) / 2)
        if nb < na - 1e-9:
            return max(-math.log10((-ka + math.sqrt(ka * ka + 4 * ka * ca)) / 2), -math.log10(ka) + math.log10(nb / (na - nb)))
        if abs(nb - na) <= 1e-9:
            return 14 + math.log10(math.sqrt(1e-14 / ka * na / tot))
        return 14 + math.log10((nb - na) / tot)
    return ph


def titrations(rng, d):
    va = rng.choice([20.0, 25.0])
    veq = rng.choice([20.0, 25.0, 30.0])
    cb = rng.choice([0.10, 0.20])
    ca = cb * veq / va
    pka = rng.choice([3.8, 4.2, 4.8, 5.4])
    weak = d == "medium" or rng.random() < 0.5
    ph = _titration(ca, va, cb, 10 ** -pka if weak else None)
    vs = sorted({*[i * 2.5 for i in range(0, 21)], veq - 1, veq - 0.3, veq - 0.05, veq, veq + 0.05, veq + 0.3, veq + 1})
    pts = [(v, round(ph(v), 2)) for v in vs]
    acid = "a weak acid" if weak else "an acid"
    name = "a monoprotic acid"
    peq = pts[vs.index(veq)][1]
    stim = F.stimulus(F.graph(f"Titration of {va:.0f} mL of {name} with {cb:.2f} M NaOH", "NaOH added (mL)", "pH", (0, 50, 10), (0, 14, 2), lines=[F.line("", pts, label_at="none")],
                              alt=f"The pH starts at {pts[0][1]}, is {round(ph(veq / 2), 1)} after {veq / 2:g} mL, rises steeply around {veq:g} mL, where it is {round(peq, 1)}, and levels off near {pts[-1][1]}."))
    if d == "easy":
        return _ask(rng, "About how much NaOH was needed to reach the equivalence point?", f"{veq:.0f} mL", [(f"{veq / 2:.0f} mL" if veq / 2 == int(veq / 2) else f"{veq / 2:.1f} mL", "That is halfway to the equivalence point."), ("50 mL", "That is the end of the experiment."), (f"{veq + 10:.0f} mL", "The curve has leveled off by then."), (f"{veq - 10:.0f} mL", "The steep rise has not begun.")],
                    f"The equivalence point is in the middle of the steepest part of the curve, at about {veq:.0f} mL.", stim, rank=False)
    if d == "medium":
        return _ask(rng, "Which value is closest to the pKa of the acid?", dec(pka, 1), [(dec(round(peq, 1), 1), "That is the pH at the equivalence point, not halfway to it."), (dec(round(pts[0][1], 1), 1), "That is the pH before any base is added."), ("7.0", "Only for a strong acid is the pH 7 at the equivalence point, and it is not the pKa in any case."), (dec(round(pts[-1][1], 1), 1), "That is the pH with excess base.")],
                    f"Halfway to the equivalence point, at {veq / 2:g} mL, half of the acid has been converted, [HA] = [A⁻], and pH = pKa. The curve reads about {dec(pka, 1)} there.", stim, rank=False)
    if rng.random() < 0.5:
        f = lambda x: f"{x:.3f} M"
        return _ask(rng, "What was the original concentration of the acid?", f(ca), [(f(cb), "The volumes of acid and base are not equal.") if abs(ca - cb) > 1e-9 else (f(cb * 2), "Check the moles of base."), (f(cb * va / veq), "Divide the moles of base by the volume of the acid."), (f(ca / 2), "Use the volume at the equivalence point, not halfway to it."), (f(ca * 2), "The acid gives up one proton, so the moles are equal."), (f(cb * veq / (va + veq)), "The question asks for the acid before any base was added.")],
                    f"At the equivalence point moles of base equal moles of acid: ({cb:.2f} M)({veq:.0f} mL) ÷ {va:.0f} mL = {f(ca)}.", stim, rank=False)
    a, b = "the pH is above 7 at the equivalence point", "the pH is 7 at the equivalence point"
    right, wrong = both_ways(["The acid is weak", "The acid is strong"], [a, b], "The acid is weak" if weak else "The acid is strong", a if weak else b, lambda v, r: "Read the pH in the middle of the steep rise, and ask what ions are in solution there.")
    return _ask(rng, "What does the curve show about the acid?", right, wrong, (f"At {veq:.0f} mL only the salt remains, and the pH is about {dec(peq, 1)}. The conjugate base of a weak acid reacts with water to make OH⁻." if weak else "At the equivalence point the pH is 7: neither ion of the salt reacts with water, so the acid was strong. The steep rise also begins from a very low pH."), stim)


def energy_profiles(rng, d):
    r = rng.choice([20, 40, 60, 80])
    dh = rng.choice([-60, -40, 40, 60, -20, 20])
    p = r + dh
    ea = rng.choice([60, 80, 100])
    top = max(r, p) + (ea if dh < 0 else max(ea - dh, 30))
    if p < 0 or top > 190:
        raise Degenerate
    ea_f, ea_r = top - r, top - p
    shape = lambda t: [(0, r), (1.2, r), (2.2, r + 0.35 * (t - r)), (3.2, t), (4.4, p + 0.3 * (t - p)), (5.4, p), (6.6, p)]
    lines = [F.line("Uncatalyzed" if d == "hard" else "", shape(top), curve=True, label_at="none")]
    cut = rng.choice([20, 30])
    if d == "hard":
        if top - cut <= max(r, p) + 8:
            raise Degenerate
        lines.append(F.line("Catalyzed", shape(top - cut), curve=True, style="dashed", label_at="none"))
    stim = F.stimulus(F.graph("Energy along a reaction", "Progress of reaction", "Energy (kJ/mol)", F.axis(0, 6.6, ticks=[(0.6, "Reactants"), (6.0, "Products")]), (0, 200, 20), lines=lines, legend=d == "hard",
                              alt=f"The reactants are at {r} kJ/mol. The curve rises to a peak at {top} kJ/mol and falls to the products at {p} kJ/mol." + (f" With a catalyst the peak is at {top - cut} kJ/mol and the ends are the same." if d == "hard" else "")))
    f = lambda v: f"{'+' if v > 0 else '−'}{abs(v)} kJ/mol"
    u = lambda v: f"{v} kJ/mol"
    if d == "easy":
        return _ask(rng, "What is ΔH for the forward reaction?", f(dh), [(f(-dh), "Subtract reactants from products, not the other way around."), (f(ea_f), "That is the activation energy."), (f(p), "Take away the energy of the reactants."), (f(top), "That is the energy of the peak.")], f"ΔH = {p} − {r} = {f(dh)}; the reaction is {'exothermic' if dh < 0 else 'endothermic'}.", stim)
    if d == "medium":
        fwd = rng.random() < 0.5
        return _ask(rng, f"What is the activation energy of the {'forward' if fwd else 'reverse'} reaction?", u(ea_f if fwd else ea_r), [(u(ea_r if fwd else ea_f), f"That is the {'reverse' if fwd else 'forward'} reaction."), (u(abs(dh)), "That is the size of ΔH."), (u(top), "Take away the energy at the starting point."), (u(p if fwd else r), "That is the energy at the end of this reaction.")],
                    f"The peak is at {top} kJ/mol and this reaction starts at {r if fwd else p}: {top} − {r if fwd else p} = {ea_f if fwd else ea_r}.", stim, rank=False)
    if rng.random() < 0.5:
        return _ask(rng, "By how much does the catalyst lower the activation energy of the reverse reaction?", u(cut), [(u(ea_r - cut), "That is the reverse activation energy with the catalyst."), (u(ea_r), "That is the reverse activation energy without it."), (u(cut * 2), "The catalyst lowers one peak, and by the same amount in both directions."), (u(ea_f - cut), "That is the forward activation energy with the catalyst."), ("0 kJ/mol", "The peak is lower for the reverse reaction as well.")],
                    f"The peak drops from {top} to {top - cut} kJ/mol. Both directions pass over the same peak, so both barriers fall by {cut}.", stim, rank=False)
    right, wrong = both_ways(["K stays the same", "K becomes larger"], ["the catalyst does not change ΔH or ΔS", "the catalyst speeds up only the forward reaction"], "K stays the same", "the catalyst does not change ΔH or ΔS", lambda v, r: "Compare the two ends of the curves, which set K, with the peak, which sets the rate.")
    return _ask(rng, "What effect does the catalyst have on the equilibrium constant, K, at the same temperature?", right, wrong, "The reactants and products are at the same energies on both curves. A catalyst speeds the forward and reverse reactions equally; equilibrium is reached sooner but is not moved.", stim)


def decay_curves(rng, d):
    """Concentration against time for a reactant."""
    c0 = rng.choice([0.80, 1.60, 0.40])
    th = rng.choice([10, 20, 30])
    end = th * 5
    first = [(t * th / 2, c0 * 0.5 ** (t / 2)) for t in range(0, 11)]
    step = c0 / 4
    f = lambda v: f"{dec(v, 3)} M"
    if d != "hard":
        stim = F.stimulus(F.line_graph("Concentration of a reactant, A", "Time (s)", "[A] (M)", (0, end, th), F.axis(0, c0, step), [("[A]", [(t, round(c, 4)) for t, c in first])]))
        if d == "easy":
            return _ask(rng, "What is the half-life of this reaction?", f"{th} s", [(f"{th * 2} s", "By then only one quarter is left."), (f"{th // 2} s", "More than half is left at that time."), (f"{end} s", "That is the end of the graph."), (f"{th * 5 // 2} s", "Half of the time shown is not a half-life.")], f"[A] falls from {f(c0)} to {f(c0 / 2)} in {th} s, and by half again in each further {th} s.", stim, rank=False)
        n = rng.choice([3, 4]) if rng.random() < 0.6 else 6
        t = n * th
        return _ask(rng, f"The reaction is first order. What will [A] be after {t} s?", f(c0 / 2 ** n), [(f(c0 / n), f"Halve {n} times; do not divide by {n}."), (f(c0 / 2 ** (n - 1)), "One more half-life has passed."), (f(c0 / 2 ** (n + 1)), "That is one half-life too many."), (f(c0 / 2), "That is after a single half-life."), ("0 M", "A first-order reactant never quite reaches zero.")],
                    f"{t} s is {n} half-lives of {th} s: {dec(c0, 2)} ÷ 2{sup(n)} = {f(c0 / 2 ** n)}.", stim, rank=False)
    order = rng.choice([0, 1, 2])
    ts = [0, 10, 20, 30, 40]
    k = {0: c0 / 80, 1: math.log(2) / 20, 2: 1 / (c0 * 20)}[order]
    c = {0: lambda t: c0 - k * t, 1: lambda t: c0 * math.exp(-k * t), 2: lambda t: 1 / (1 / c0 + k * t)}[order]
    vals = [c(t) for t in ts]
    stim = table("Concentration of a reactant, A", ["Time (s)", "[A] (M)", "ln [A]", "1/[A]"], [[t, f"{v:.3f}", f"{math.log(v):.2f}".replace("-", "−"), f"{1 / v:.2f}"] for t, v in zip(ts, vals)])
    names = ["Zero order", "First order", "Second order"]
    why = ["[A] falls by equal amounts in equal times", "ln [A] falls by equal amounts in equal times", "1/[A] rises by equal amounts in equal times"]
    rights = [f"{a}, because {b}" for a, b in zip(names, why)]
    return _ask(rng, "What is the order of the reaction in A?", rights[order], [(o, "Go down that column and compare the change from row to row. It is not constant.") for i, o in enumerate(rights) if i != order] + [("It has no order, because [A] never becomes zero", "Order describes how the rate depends on concentration.")],
                f"The column that changes by the same amount in every 10 s gives the straight-line plot: {why[order]}.", stim)


def heating_curves(rng, d):
    mp, bp = rng.choice([(-20, 60), (0, 80), (20, 90), (-40, 50), (10, 70)])
    lo, hi = mp - 30, bp + 30
    q = [0, rng.choice([2, 3]), 0, 0, 0, 0]
    fus, liq, vap = rng.choice([4, 5, 6]), rng.choice([6, 7, 8]), rng.choice([14, 16, 18])
    q[2] = q[1] + fus
    q[3] = q[2] + liq
    q[4] = q[3] + vap
    q[5] = q[4] + 2
    temps = [lo, mp, mp, bp, bp, hi]
    stim = F.stimulus(F.graph("Heating one mole of a substance", "Heat added (kJ)", "Temperature (°C)", (0, 40, 5), (-80, 140, 20), lines=[F.line("", list(zip(q, temps)), label_at="none")],
                              alt="The temperature rises from " + ", then ".join([f"{lo}°C to {mp}°C between {q[0]} and {q[1]} kJ", f"stays at {mp}°C until {q[2]} kJ", f"rises to {bp}°C at {q[3]} kJ", f"stays at {bp}°C until {q[4]} kJ", f"rises to {hi}°C at {q[5]} kJ"]) + "."))
    if d == "easy":
        what, val, other = rng.choice([("melting point", mp, bp), ("boiling point", bp, mp)])
        g = lambda v: f"{v}°C".replace("-", "−")
        return _ask(rng, f"What is the {what} of the substance?", g(val), [(g(other), "That is the other flat part of the curve."), (g(lo), "That is the starting temperature."), (g(hi), "That is the final temperature."), (g((mp + bp) // 2), "The temperature is still rising there.")], f"The temperature holds steady during a change of state. The {'lower' if what.startswith('m') else 'upper'} flat part is at {g(val)}.", stim, rank=False)
    if d == "medium":
        what, val, other = rng.choice([("enthalpy of fusion", fus, vap), ("enthalpy of vaporization", vap, fus)])
        k = lambda v: f"{v} kJ/mol"
        return _ask(rng, f"What is the {what} of the substance?", k(val), [(k(other), "That is the other change of state."), (k(liq), "That is the heat that warms the liquid."), (k(q[2] if val == fus else q[4]), "That is all of the heat added so far; subtract the heat at the start of the flat part."), (k(fus + vap), "Take one flat part, not both.")], f"The {'lower' if val == fus and what.endswith('fusion') else 'upper'} flat part runs from {q[1] if what.endswith('fusion') else q[3]} to {q[2] if what.endswith('fusion') else q[4]} kJ, and the sample is one mole: {k(val)}.", stim, rank=False)
    if rng.random() < 0.5:
        return _ask(rng, "Why is the upper flat part so much longer than the lower one?", "Boiling must separate the particles almost completely; melting only loosens them", [("Boiling breaks the bonds inside the molecules; melting leaves them whole", "Neither change of state breaks the bonds inside molecules."), ("Boiling happens at a higher temperature, and hotter samples take in heat more slowly", "The length shows an amount of heat, not a time."), ("Boiling raises the kinetic energy of the particles; melting does not raise it", "The temperature is constant in both, so the average kinetic energy does not change.")],
                    f"Vaporizing takes {vap} kJ/mol and melting {fus}. In a liquid the particles still touch and attract one another; in a gas they are far apart.", stim)
    right, wrong = both_ways(["The potential energy of the particles increases", "The kinetic energy of the particles increases"], ["the temperature is constant while heat is added", "the temperature rises while heat is added"], "The potential energy of the particles increases", "the temperature is constant while heat is added", lambda v, r: "Temperature measures average kinetic energy. Read what it does along the flat part.")
    return _ask(rng, "What happens along a flat part of the curve?", right, wrong, "The heat goes into pulling particles apart against their attractions, which raises potential energy. The average kinetic energy, and so the temperature, stays the same.", stim)


# Subscripts cannot be checked in the headless previews, so a label inside a figure has none.
PLAIN = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")


def particle_boxes(rng, d):
    if d != "hard":
        # A2 + B2 style reactions with a leftover
        (ra, rb, rp, names) = rng.choice([(2, 1, 2, ("H₂", "O₂", "H₂O")), (3, 1, 2, ("H₂", "N₂", "NH₃")), (1, 1, 2, ("H₂", "Cl₂", "HCl")), (2, 1, 2, ("NO", "O₂", "NO₂")), (2, 1, 2, ("CO", "O₂", "CO₂"))])
        k = rng.choice([2, 3])
        xa, xb = rng.choice([(rng.choice([1, 2]), 0), (0, rng.choice([1, 2]))])
        na, nb = ra * k + xa, rb * k + xb
        if na + nb > 14 or na < 2 or xa >= ra * 2 or xb >= rb * 2:
            raise Degenerate
        A, B, P = names
        stim = F.stimulus(F.particles([("Before the reaction", {A.translate(PLAIN): na, B.translate(PLAIN): nb})], seed=rng.randrange(1000)))
        co = lambda n: "" if n == 1 else str(n)
        eq = f"{co(ra)}{A} + {co(rb)}{B} → {co(rp)}{P}"
        intro = f"The box shows a mixture before the reaction {eq} goes to completion. "
        if d == "easy":
            if xa and xb == 0 and xa < 1:
                raise Degenerate
            lim, ex = (B, A) if xa else (A, B)
            right, wrong = both_ways([A, B], [f"it runs out while some {ex} is left", f"it runs out while some {lim} is left"], lim, f"it runs out while some {ex} is left", lambda v, r: "Count the particles, then divide each count by its coefficient. The smaller result belongs to the limiting reactant.")
            return _ask(rng, intro + "Which is the limiting reactant?", right, wrong, f"There are {na} {A} and {nb} {B}. The reaction can run {k} times, which uses {ra * k} {A} and {rb * k} {B}.", stim)
        left = f"{rp * k} {P} and {xa or xb} {A if xa else B}"
        wr = [(f"{rp * k} {P} only", "One reactant is in excess; some of it is left."), (f"{rp * k} {P} and {xa or xb} {B if xa else A}", "That is the limiting reactant, which is used up."), (f"{k} {P} and {xa or xb} {A if xa else B}", f"Each time the reaction runs it makes {rp} {P}."), (f"{na + nb} {P}", "Particles are not turned into product one for one.")]
        return _ask(rng, intro + "What will the box hold afterward?", left, wr, f"With {na} {A} and {nb} {B} the reaction runs {k} times: it makes {rp * k} {P} and leaves {xa or xb} {A if xa else B}.", stim)
    K = rng.choice([1, 2, 3])
    na, nb = rng.randint(2, 8), rng.randint(2, 9)
    Q = nb / na
    if Q < K and rng.random() < 0.65:
        raise Degenerate
    if abs(Q - K) < 0.3:
        raise Degenerate
    stim = F.stimulus(F.particles([("A mixture at one moment", {"X": na, "Y": nb})], seed=rng.randrange(1000)))
    fwd = Q < K
    right, wrong = both_ways(["More Y will form", "More X will form"], ["Q is less than K", "Q is greater than K"], "More Y will form" if fwd else "More X will form", "Q is less than K" if fwd else "Q is greater than K", lambda v, r: "Count the particles and work out Q = [Y]/[X], then compare it with K.")
    return _ask(rng, f"For the reaction X ⇌ Y, K = {K} at this temperature. The box shows the mixture at one moment. What will happen next?", right, wrong, f"Q = {nb} ÷ {na} = {dec(Q)}, which is {'less' if fwd else 'greater'} than {K}, so the reaction runs {'forward' if fwd else 'in reverse'}.", stim)


def weak_bases(rng, d):
    bases = rng.sample([("Base 1", 4), ("Base 2", 5), ("Base 3", 6), ("Base 4", 7), ("Base 5", 8), ("Base 6", 9)], 4)
    bases = [(f"Base {'PQRS'[i]}", e) for i, (_, e) in enumerate(bases)]
    i = rng.randrange(4)
    n, e = bases[i]
    # The base asked about in the hard question has a Kb whose square root is easy to take.
    ms = [rng.choice([1.0, 1.6, 2.0, 2.5, 4.0, 5.0, 8.0]) for _ in bases]
    if d == "hard":
        ms[i] = 1.0
    m = ms[i]
    kb = lambda a, b: f"{a:.1f} × 10⁻{sup(b)}" if a < 10 else f"{a / 10:.1f} × 10⁻{sup(b - 1)}"
    stim = table("Kb of four weak bases at 25°C", ["Base", "Kb"], [[b, kb(a, x)] for a, (b, x) in zip(ms, bases)])
    if d == "easy":
        q, k = rng.choice([("strongest base", min(range(4), key=lambda j: bases[j][1])), ("strongest conjugate acid", max(range(4), key=lambda j: bases[j][1]))])
        opts = [b[0] for b in bases]
        return _ask(rng, "Which is the strongest of these bases?" if q == "strongest base" else "Which of these bases has the strongest conjugate acid?", opts[k], [(o, "The larger the Kb, the stronger the base, and the weaker its conjugate acid.") for o in opts if o != opts[k]],
                    f"{opts[k]} has the {'largest' if q == 'strongest base' else 'smallest'} Kb." + ("" if q == "strongest base" else " For a conjugate pair, Ka × Kb = Kw, so the weakest base has the strongest conjugate acid."), stim)
    if d == "medium":
        a = round(10 / m, 3)
        if abs(a * 100 - round(a * 100)) > 1e-6:
            raise Degenerate
        f = lambda v, x: f"{v:.2f}".rstrip("0").ljust(3, "0") + f" × 10⁻{sup(x)}" if v < 10 else f"1.0 × 10⁻{sup(x - 1)}"
        x = 15 - e
        return _ask(rng, f"What is Ka for the conjugate acid of {n}? (Kw = 1.0 × 10⁻¹⁴)", f(a, x),
                    [(f(m, e), "That is Kb itself."), (f(m, 14 + e), "Divide Kw by Kb; do not multiply."), (f(m, 14 - e), "Divide the 1.0 by the number in front as well, or check that Ka × Kb gives 10⁻¹⁴."),
                     (f(a, x + 1), "Ka × Kb would then be 10⁻¹⁵."), (f(a, x - 1), "Ka × Kb would then be 10⁻¹³.")],
                    f"Ka = Kw ÷ Kb = (1.0 × 10⁻¹⁴) ÷ ({f(m, e)}) = {f(a, x)}.", stim)
    c = 0.10 if e % 2 else 1.0
    poh = (e + (1 if c == 0.10 else 0)) / 2
    if e < 5:
        raise Degenerate
    return _ask(rng, f"What is the pH of a {'0.10' if c == 0.10 else '1.0'} M solution of {n} at 25°C?", f"{14 - poh:.1f}", [(f"{poh:.1f}", "That is the pOH."), (f"{14 - e:.1f}", "That is 14 − pKb. Find [OH⁻] from the equilibrium first."), (f"{14 - poh * 2:.1f}", "Take the square root of Kb times the concentration."), (f"{14 - (1 if c == 0.10 else 0):.1f}", "That would be a strong base of the same concentration."), (f"{e:.1f}", "That is pKb.")],
                f"[OH⁻] ≈ √(Kb × C) = √(10⁻{sup(e)} × {'0.10' if c == 0.10 else '1.0'}) = 10⁻{sup(int(poh))} M, so pOH = {poh:.1f} and pH = {14 - poh:.1f}.", stim, rank=False)


def reaction_heat(rng, d):
    rxns = [("combustion of methane, CH₄", "CH₄", 16.0, -890), ("combustion of propane, C₃H₈", "C₃H₈", 44.1, -2220), ("combustion of ethanol, C₂H₅OH", "C₂H₅OH", 46.1, -1370), ("decomposition of CaCO₃", "CaCO₃", 100.1, 178), ("combustion of carbon, C", "C", 12.0, -394)]
    pick = rng.sample(rxns, 4)
    stim = table("Enthalpy changes (kJ per mole of the substance named)", ["Reaction", "ΔH°"], [[a[0].upper() + a[1:], f"{v:+,}".replace("-", "−")] for a, _, _, v in pick])
    i = rng.randrange(4)
    name, f, M, h = pick[i]
    if d == "easy":
        n = rng.choice([0.10, 0.20, 0.50, 2.0, 3.0])
        q = abs(h) * n
        verb = "released" if h < 0 else "absorbed"
        kj = lambda x: f"{x:,.1f}".removesuffix(".0")  # 0.2 × 178 is 35.6, not 36
        k = lambda x: f"{kj(x)} kJ {verb}"
        opp = "absorbed" if h < 0 else "released"
        return _ask(rng, f"How much heat is released or absorbed when {dec(n)} mol of {f} reacts?", k(q), [(f"{kj(q)} kJ {opp}", f"A {'negative' if h < 0 else 'positive'} ΔH means that heat is {verb}."), (k(abs(h)), "That is for one mole."), (k(abs(h) / n) , "Multiply by the number of moles."), (f"{abs(h):,.0f} kJ {opp}", "That is for one mole, and the direction is wrong.")], f"{dec(n)} mol × {abs(h):,} kJ/mol = {kj(q)} kJ, {verb} because ΔH is {'negative' if h < 0 else 'positive'}.", stim)
    if d == "medium":
        g = rng.choice([5.0, 10.0, 20.0, 25.0, 50.0])
        q = g / M * abs(h)
        k = lambda x: f"{x:,.0f} kJ"
        return _ask(rng, f"The molar mass of {f} is {M} g/mol. How much heat is {'released' if h < 0 else 'absorbed'} when {g:.0f} g of it reacts?", k(q), [(k(g * abs(h)), "Change grams to moles first."), (k(abs(h)), "That is for one mole, not for this mass."), (k(M / g * abs(h)), "Moles are grams divided by molar mass."), (k(abs(h) / M), "That is for one gram.")], f"{g:.0f} g ÷ {M} g/mol is about {g / M:.3g} mol, and each mole {'releases' if h < 0 else 'absorbs'} {abs(h):,} kJ: about {k(q)}.", stim, rank=False)
    fuels = [(a, b, m, v, abs(v) / m) for a, b, m, v in pick if v < 0]
    if len(fuels) < 4:
        raise Degenerate
    best = max(fuels, key=lambda x: x[4])
    stim = table("Molar mass (g/mol) and heat released by burning (kJ/mol)", ["Fuel", "g/mol", "kJ/mol"], [[b, m, f"{-v:,}"] for _, b, m, v, _ in fuels])
    order = sorted(fuels, key=lambda x: -x[4])
    which = rng.choice([0, -1])
    t = order[which]
    return _ask(rng, f"Which fuel releases the {'most' if which == 0 else 'least'} heat per gram?", t[1], [(x[1], f"It releases about {x[4]:.0f} kJ/g.") for x in fuels if x is not t], "Divide the heat per mole by the molar mass: " + ", ".join(f"{x[1]} {x[4]:.0f} kJ/g" for x in fuels) + ".", stim)


def photons(rng, d):
    colors = [("violet", 410), ("blue", 460), ("green", 530), ("yellow", 580), ("red", 660)]
    pick = rng.sample(colors, 4)
    stim = table("Lines in an emission spectrum", ["Line", "Color", "Wavelength (nm)"], [[i + 1, c, w] for i, (c, w) in enumerate(pick)])
    L = [f"Line {i + 1}" for i in range(4)]
    i = rng.randrange(4)
    E = lambda w: 6.63e-34 * 3.0e8 / (w * 1e-9)
    if d == "easy":
        q = rng.choice(["energy", "lowest"])
        ws = [w for _, w in pick]
        k = ws.index(min(ws)) if q == "energy" else ws.index(max(ws))
        return _ask(rng, f"Which line comes from photons of the {'highest' if q == 'energy' else 'lowest'} energy?", L[k], [(L[j], f"Its wavelength, {ws[j]} nm, is {'longer' if q == 'energy' else 'shorter'}.") for j in range(4) if j != k], "E = hc/λ: the shorter the wavelength, the greater the energy.", stim)
    if d == "medium":
        w = pick[i][1]
        s = lambda x: (lambda e: f"{x / 10 ** e:.2f} × 10{sup(e)} J".replace("⁰ J", "⁰ J"))(math.floor(math.log10(x)))
        return _ask(rng, f"What is the energy of one photon of {L[i]}? (h = 6.63 × 10⁻³⁴ J·s, c = 3.00 × 10⁸ m/s)", s(E(w)), [(s(E(w) * 1e-9), "Change nanometers to meters: 1 nm = 10⁻⁹ m."), (s(6.63e-34 * w * 1e-9 * 3e8), "Divide by the wavelength; do not multiply."), (s(6.63e-34 * 3e8), "Divide by the wavelength."), (s(E(w) * 10), "Check the powers of ten.")], f"E = hc/λ = (6.63 × 10⁻³⁴)(3.00 × 10⁸) ÷ ({w} × 10⁻⁹) = {s(E(w))}.", stim)
    ws = [w for _, w in pick]
    k = ws.index(min(ws))
    k2 = ws.index(max(ws))
    q = rng.random() < 0.5
    return _ask(rng, f"All four lines come from electrons falling to the same energy level. Which line comes from the {'highest' if q else 'lowest'} starting level?", L[k if q else k2], [(L[j], f"Its photons have {'less' if q else 'more'} energy, so the drop is {'smaller' if q else 'larger'}.") for j in range(4) if j != (k if q else k2)],
                f"The {'larger' if q else 'smaller'} the drop, the {'more' if q else 'less'} energy the photon carries and the {'shorter' if q else 'longer'} its wavelength: {(min if q else max)(ws)} nm.", stim)


course("apchem", ("gases", gas_samples, 5), ("gases", speed_curves, 5), ("moles_formulas", mass_spectra, 5), ("atomic_structure_trends", photoelectron, 5), ("solutions_spectroscopy", photons, 4), ("stoichiometry", particle_boxes, 5),
       ("rate_laws", decay_curves, 4), ("mechanisms_energy", energy_profiles, 5), ("calorimetry", heating_curves, 5), ("enthalpy", reaction_heat, 4), ("ph_weak_acids", weak_bases, 5), ("buffers_titrations", titrations, 5))
