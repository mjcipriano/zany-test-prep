"""AP Biology questions on data: tables, graphs, pedigrees and cladograms. See ap_data.py."""
from __future__ import annotations

import itertools
import math

from . import figures as F
from .ap_core import Degenerate, dec, table
from .ap_data import ask, both_ways, course
from .util import count, count as count_of          # ``count`` is also a list of cells in one family

TAGS = ["biology"]


def _ask(rng, prompt, right, wrong, why, stim, **kw):
    return ask(rng, prompt, right, [(o, n.strip()) for o, n in wrong], why, stim, tags=TAGS, **kw)


# ------------------------------------------------------------------- Unit 1: base composition

def base_composition(rng, d):
    """Chargaff's rule, single strands, and the hydrogen bonds that hold two strands."""
    if d == "medium":
        names = [f"Sample {c}" for c in "PQRS"]
        odd = rng.choice(names)
        rows = []
        for n in names:
            a = rng.randint(16, 34)
            if n == odd:
                a, t, g = rng.sample(range(17, 33), 3)
                c = 100 - a - t - g
                if min(abs(a - t), abs(g - c)) < 4 or not 10 <= c <= 40:
                    raise Degenerate
                rows.append([n, a, t, g, c])
            else:
                rows.append([n, a, a, 50 - a, 50 - a])
        return _ask(rng, "Which sample is most likely DNA that is single-stranded?", odd,
                    [(n, "Its A equals its T and its G equals its C, as in paired strands.") for n in names if n != odd],
                    f"In double-stranded DNA every A pairs with a T and every G with a C, so A = T and G = C. Only {odd} breaks both.",
                    table("Base composition of four DNA samples (%)", ["Sample", "A", "T", "G", "C"], rows))
    names = [f"Species {i}" for i in (1, 2, 3)]
    a = {n: v for n, v in zip(names, rng.sample([18, 19, 21, 22, 23, 27, 28, 29, 31, 32], 3))}
    who = rng.choice(names)
    if d == "easy":
        known, want = rng.choice([("A", "G"), ("A", "C"), ("G", "T"), ("C", "A")])
        val = {n: (a[n] if known == "A" else 50 - a[n]) for n in names}
        right = 50 - val[who]
        return _ask(rng, f"The table gives the percent of one base in double-stranded DNA from three species. What percent of "
                         f"the bases in the DNA of {who} are {want}?", f"{right}%",
                    [(f"{val[who]}%", f"That is {known} itself; {want} does not pair with {known}."),
                     (f"{100 - val[who]}%", "That is the other three bases together."),
                     (f"{(100 - val[who]) // 2}%", "Take away the partner of the known base too, then halve."),
                     (f"{100 - 2 * val[who]}%", f"That is {want} and its partner together; halve it.")],
                    f"{known} and its partner are each {val[who]}%, which leaves {100 - 2 * val[who]}% for the other pair, half of it "
                    f"{want}: {right}%.",
                    table("One base in the DNA of three species", ["Species", f"{known} (%)"], [[n, val[n]] for n in names]))
    pairs = rng.choice([100, 200, 500, 1000])
    bonds = {n: pairs * 2 * a[n] // 100 * 2 + pairs * 2 * (50 - a[n]) // 100 * 3 for n in names}
    gc = 50 - a[who]
    return _ask(rng, f"An A–T pair is held by two hydrogen bonds and a G–C pair by three. How many hydrogen bonds hold together a "
                     f"stretch of {pairs:,} base pairs with the base composition of {who}?", f"{bonds[who]:,}",
                [(f"{pairs * 2:,}", "That is two bonds for every pair; G–C pairs have three."),
                 (f"{pairs * 3:,}", "That is three bonds for every pair; A–T pairs have two."),
                 (f"{pairs * 2 + pairs * gc // 100:,}", f"{gc}% is G alone; G–C pairs are twice that share of the pairs."),
                 (f"{pairs * 2 * gc // 100 * 2 + pairs * 2 * a[who] // 100 * 3:,}", "The two kinds of pair are switched.")],
                f"G is {gc}%, so G–C pairs are {2 * gc}% of the pairs: {pairs * 2 * gc // 100} pairs with 3 bonds and "
                f"{pairs * 2 * a[who] // 100} with 2, which is {bonds[who]:,}.",
                table("Guanine in the DNA of three species", ["Species", "G (%)"], [[n, 50 - a[n]] for n in names]))


# ------------------------------------------------------------------- Unit 2: size, osmosis

def cell_size(rng, d):
    if d == "easy":
        sides = rng.sample([2, 3, 4, 5, 6, 10, 12], 4)
        k = rng.randrange(4)
        s = sides[k]
        ratio = lambda x: f"{dec(6 / x, 1)} to 1"
        if any(6 / x * 10 % 1 > 1e-9 for x in sides):
            raise Degenerate
        return _ask(rng, f"The table gives the side lengths of four cube-shaped cells. What is the surface area-to-volume ratio of "
                         f"Cell {k + 1}?", ratio(s),
                    [(ratio(x), "That is the ratio of another cell in the table.") for x in sides if x != s]
                    + [(f"{dec(s / 6, 1)} to 1", "That is volume to surface area.")],
                    f"Surface area is 6 × {s}² = {6 * s * s} µm² and volume is {s}³ = {s ** 3} µm³; {6 * s * s} ÷ {s ** 3} = {dec(6 / s, 1)}.",
                    table("Side lengths of four cells", ["Cell", "Side (µm)"], [[i + 1, x] for i, x in enumerate(sides)]))
    boxes = set()
    while len(boxes) < 4:
        boxes.add(tuple(sorted((rng.choice([1, 2, 4, 5, 10, 20]) for _ in range(3)), reverse=True)))
    boxes = rng.sample(sorted(boxes), 4)
    sa = [2 * (a * b + b * c + a * c) for a, b, c in boxes]
    vol = [a * b * c for a, b, c in boxes]
    r = [x / y for x, y in zip(sa, vol)]
    order = sorted(r, reverse=True)
    if order[0] - order[1] < 0.15 * order[0]:
        raise Degenerate
    stim = table("Dimensions of four box-shaped cells (µm)", ["Cell", "Length", "Width", "Height"],
                 [[i + 1, *b] for i, b in enumerate(boxes)])
    if d == "medium":
        k = r.index(order[0])
        if vol[k] == min(vol) and rng.random() < 0.7:          # the smallest cell should not always be the answer
            raise Degenerate
        return _ask(rng, "Which cell can take in oxygen through its surface fastest in proportion to its volume?", f"Cell {k + 1}",
                    [(f"Cell {i + 1}", f"Its ratio of surface area to volume is {dec(r[i])}, lower than {dec(r[k])}.") for i in range(4) if i != k],
                    f"Uptake depends on surface area and need on volume. The ratios are "
                    + ", ".join(f"{dec(x)}" for x in r) + f"; Cell {k + 1} has the highest.", stim)
    k = rng.randrange(4)
    a, b, c = boxes[k]
    if any(abs(x * 100 - round(x * 100)) > 1e-9 for x in r):
        raise Degenerate
    return _ask(rng, f"What is the ratio of surface area to volume of Cell {k + 1}?", f"{dec(r[k])} to 1",
                [(f"{dec(r[k] / 2)} to 1", "Each of the three faces occurs twice."),
                 (f"{dec(vol[k] / sa[k])} to 1", "That is volume to surface area."),
                 (f"{dec(6 / a)} to 1", "That treats the cell as a cube with its longest side."),
                 (f"{dec(6 / c)} to 1", "That treats the cell as a cube with its shortest side.")]
                + [(f"{dec(r[i])} to 1", "That is another cell.") for i in range(4) if i != k],
                f"Surface area = 2({a}×{b} + {b}×{c} + {a}×{c}) = {sa[k]} µm²; volume = {a}×{b}×{c} = {vol[k]} µm³; the ratio is {dec(r[k])}.", stim)


def potato_cores(rng, d):
    tissue = rng.choice(["potato", "carrot", "beet", "apple"])
    c0 = rng.choice([0.2, 0.3, 0.4, 0.5])
    slope = rng.choice([40, 50, 60])
    xs = [0, 0.2, 0.4, 0.6, 0.8, 1.0]
    pts = [(x, round(slope * (c0 - x), 1)) for x in xs]
    stim = F.stimulus(F.line_graph(f"Mass change of {tissue} cores after a day in sucrose", "Sucrose (M)", "Change in mass (%)",
                                   (0, 1, 0.2), (-50, 30, 10), [("Cores", pts)]))
    if d == "easy":
        x, y = rng.choice([p for p in pts if abs(p[1]) >= 4])
        moved = "out of" if y < 0 else "into"
        verdict = f"Water {'left' if y < 0 else 'entered'} the cells, and the solution was {'hypertonic' if y < 0 else 'hypotonic'} to them"
        opts = [f"Water {m} the cells, and the solution was {t} to them" for m in ("left", "entered") for t in ("hypertonic", "hypotonic")]
        return _ask(rng, f"Which statement best describes the cores in the {dec(x, 1)} M solution?", verdict,
                    [(o, "Read the sign of the mass change, then recall that water moves toward the higher solute concentration.")
                     for o in opts if o != verdict],
                    f"The cores {'lost' if y < 0 else 'gained'} mass, so water moved {moved} them, toward the higher solute concentration.", stim)
    if d == "medium":
        return _ask(rng, f"The solute concentration inside the {tissue} cells is closest to that of which sucrose solution?", f"{dec(c0, 1)} M",
                    [(f"{dec(x, 1)} M", "In that solution the cores would gain or lose mass.") for x in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8) if abs(x - c0) > 0.05],
                    f"With equal concentrations there is no net movement of water and no change in mass. The line crosses 0% at {dec(c0, 1)} M.", stim, rank=False)
    t = rng.choice([7, 17, 22, 27, 37])
    k = t + 273
    psi = c0 * 0.0831 * k
    f = lambda v: f"−{v:.1f} bars"
    return _ask(rng, f"Use Ψs = −iCRT, with i = 1 for sucrose, R = 0.0831 L·bar/(mol·K) and a temperature of {t}°C ({k} K). In the "
                     "solution that left the mass of the cores unchanged, what was the solute potential?", f(psi),
                [(f(c0 * 0.0831 * t), "Use the temperature in kelvins, not in degrees Celsius."),
                 (f(0.0831 * k), "Use the concentration at which the line crosses 0%, not 1 M."),
                 (f(2 * psi), "Sucrose does not break into ions, so i = 1."),
                 (f(psi / 2), "Read again where the line crosses 0%.")],
                f"The mass is unchanged at {dec(c0, 1)} M. Ψs = −(1)({dec(c0, 1)})(0.0831)({k}) = {f(psi)}.", stim)


# ------------------------------------------------------------------- Unit 3: enzymes, respiration

def enzyme_curves(rng, d):
    if d == "hard":
        vmax, km = rng.choice([80, 100, 120]), rng.choice([1, 1.5, 2])
        kind = rng.choice(["competitive", "noncompetitive"])
        v2, k2 = (vmax, km * 4) if kind == "competitive" else (vmax * rng.choice([0.4, 0.5, 0.6]), km)
        stim = F.stimulus(F.graph("Reaction rate with and without an inhibitor", "Substrate (mM)", "Rate (µmol/min)", (0, 80, 20), (0, 140, 20),
                                  lines=[F.fn("No inhibitor", lambda x: vmax * x / (km + x), 0, 80, n=40),
                                         F.fn("With inhibitor", lambda x: v2 * x / (k2 + x), 0, 80, n=40, style="dashed")], legend=True))
        yes, no = "enough substrate nearly restores the full rate", "the rate stays low however much substrate is added"
        right, wrong = both_ways(["It binds the active site", "It binds away from the active site"], [yes, no],
                                 "It binds the active site" if kind == "competitive" else "It binds away from the active site",
                                 yes if kind == "competitive" else no,
                                 lambda v, r: (f"At 80 mM of substrate the two rates are {'almost equal' if kind == 'competitive' else 'still far apart'}. " if r != (yes if kind == "competitive" else no) else "")
                                 + ("" if v == ("It binds the active site" if kind == "competitive" else "It binds away from the active site") else
                                    "Plentiful substrate can outcompete an inhibitor only if both need the active site."))
        return _ask(rng, "Which conclusion about the inhibitor does the graph best support?", right, wrong,
                    ("The curves come together at high substrate: plentiful substrate outcompetes an inhibitor for the active site."
                     if kind == "competitive" else
                     "The curve with the inhibitor levels off lower: substrate cannot displace an inhibitor that binds elsewhere."), stim)
    what, unit, opt, spread, ax = rng.choice([("pH", "pH", [(2, 7), (3, 8), (4, 9), (5, 9)], 2.2, (0, 12, 2)),
                                              ("temperature", "Temperature (°C)", [(20, 60), (30, 70), (40, 80), (25, 65)], 18, (0, 100, 20))])
    a, b = rng.choice(opt)
    pa, pb = rng.sample([60, 70, 80, 90], 2)
    bell = lambda top, c: (lambda x: top * math.exp(-((x - c) / spread) ** 2))
    stim = F.stimulus(F.graph(f"Activity of two enzymes and {what}", unit, "Activity (units)", ax, (0, 100, 20),
                              lines=[F.fn("Enzyme 1", bell(pa, a), ax[0], ax[1], n=48), F.fn("Enzyme 2", bell(pb, b), ax[0], ax[1], n=48, style="dashed")],
                              legend=True))
    say = (lambda v: f"pH {dec(v, 1)}") if what == "pH" else (lambda v: f"{dec(v, 0)}°C")
    if d == "easy":
        who, c, other = rng.choice([(1, a, b), (2, b, a)])
        step = 1 if what == "pH" else 10
        return _ask(rng, f"At about what {what} does Enzyme {who} work fastest?", say(c),
                    [(say(other), f"That is the peak of Enzyme {3 - who}."), (say((a + b) / 2), "Neither curve peaks midway between the two."),
                     (say(c + 2 * step), "The curve has already turned down there."), (say(c - 2 * step if c > 2 * step else c + 3 * step), "The curve is not at its highest there.")],
                    f"The curve of Enzyme {who} is highest at {say(c)}.", stim, rank=False)
    # where the two curves cross
    cross = (a + b) / 2 + spread ** 2 * math.log(pa / pb) / (2 * (b - a))
    grid = [v for v in (range(1, 12) if what == "pH" else range(10, 91, 10))]
    low = [v for v in grid if bell(pa, a)(v) > bell(pb, b)(v) + 12]
    high = [v for v in grid if bell(pb, b)(v) > bell(pa, a)(v) + 12]
    v = rng.choice(low + high)
    x = 1 if v in low else 2
    va, vb = bell(pa, a)(v), bell(pb, b)(v)
    right, wrong = both_ways([f"Enzyme {x}", f"Enzyme {3 - x}"], ["its curve is the higher one there", "it has the higher peak"],
                             f"Enzyme {x}", "its curve is the higher one there",
                             lambda e, r: ("" if e == f"Enzyme {x}" else f"At {say(v)} the curve of Enzyme {3 - x} is the lower of the two. ")
                             + ("" if "there" in r else "How high a curve rises somewhere else does not matter here."))
    if (pa > pb) == (x == 1):                                   # then "has the higher peak" is true as well; make the peak a false lead
        raise Degenerate
    return _ask(rng, f"Equal amounts of the two enzymes are tested at {say(v)}. Which is more active?", right, wrong,
                f"At {say(v)} the curves stand at about {dec(max(va, vb), 0)} and {count(round(min(va, vb)), 'units')}; Enzyme {x} is higher. The curves "
                f"cross at about {say(round(cross, 1)) if what == 'pH' else say(cross)}.", stim)


def respirometer(rng, d):
    seed = rng.choice(["pea", "bean", "corn", "barley"])
    warm, cool = rng.choice([(0.20, 0.10), (0.16, 0.08), (0.12, 0.04), (0.15, 0.05), (0.18, 0.06), (0.20, 0.05), (0.16, 0.04)])
    hot, cold = rng.choice([(25, 10), (22, 12), (24, 14)])
    mins = [0, 5, 10, 15, 20]
    data = {f"Sprouting, {hot}°C": warm, f"Sprouting, {cold}°C": cool, f"Dry, {hot}°C": 0.01}
    stim = F.stimulus(F.line_graph(f"Oxygen used by {seed} seeds", "Time (min)", "Oxygen used (mL)", (0, 20, 5), (0, 4, 1),
                                   [(k, [(t, round(r * t, 2)) for t in mins]) for k, r in data.items()]))
    if d == "easy":
        t = rng.choice([10, 20])
        hi = round(warm * t, 1)
        return _ask(rng, f"About how much oxygen had the sprouting seeds at {hot}°C used by {t} minutes?", f"{dec(hi, 1)} mL",
                    [(f"{dec(cool * t, 1)} mL", f"That is the sprouting seeds at {cold}°C."), (f"{dec(warm * (30 - t), 1)} mL", "Check the time on the horizontal axis."),
                     (f"{dec(0.01 * t, 1)} mL", "That is the dry seeds."), (f"{dec(hi + cool * t, 1)} mL", "Read one line; do not add two.")],
                    f"Go up from {t} minutes to the highest line: {dec(hi, 1)} mL.", stim)
    if d == "medium":
        return _ask(rng, f"At what rate did the sprouting seeds at {hot}°C use oxygen?", f"{dec(warm)} mL per minute",
                    [(f"{dec(cool)} mL per minute", f"That is the rate at {cold}°C."), (f"{dec(1 / warm, 1)} mL per minute", "That is minutes for each milliliter."),
                     (f"{dec(warm * 20, 1)} mL per minute", "That is the total after 20 minutes; divide by the time."), (f"{dec(warm - cool)} mL per minute", "That is the difference between two rates.")],
                    f"The rate is the slope: {dec(warm * 20, 1)} mL ÷ 20 min = {dec(warm)} mL per minute.", stim)
    times = round(warm / cool)
    claims = [("Sprouting seeds respire faster in warmth", True, f"Sprouting seeds used {times} times as much oxygen at {hot}°C as at {cold}°C."),
              ("Dry seeds respire slowly at that temperature", True, "The line for dry seeds at the same temperature stays near zero.")]
    say, _, why = rng.choice(claims)
    if say.startswith("Sprouting"):
        right = f"The sprouting seeds at {hot}°C and at {cold}°C"
        q = "that a higher temperature speeds respiration"
        note = "Two things must differ in temperature only."
    else:
        right = f"The sprouting and the dry seeds, both at {hot}°C"
        q = "that sprouting speeds respiration"
        note = "Two things must differ in sprouting only."
    options = [f"The sprouting seeds at {hot}°C and at {cold}°C", f"The sprouting and the dry seeds, both at {hot}°C",
               f"The sprouting seeds at {cold}°C and the dry seeds at {hot}°C", f"The dry seeds at {hot}°C, at 5 and at 20 minutes"]
    return _ask(rng, f"Which comparison in the graph best supports the claim {q}?", right, [(o, note) for o in options if o != right],
                f"A fair comparison changes one factor. {why}", stim)


# ------------------------------------------------------------------- Unit 4: signaling, cell cycle

def signal_response(rng, d):
    ligand, cell, out, unit = rng.choice([("epinephrine", "liver", "cyclic AMP", "pmol/mg"), ("a growth factor", "skin", "active kinase", "units/mg"),
                                          ("a hormone", "kidney", "cyclic AMP", "pmol/mg"), ("a pheromone", "yeast", "reporter protein", "units/mg")])
    names = ["No signal", "Signal", "Signal + inhibitor", "Inhibitor only"]
    base, top = rng.randint(8, 14), rng.randint(50, 80)
    works = rng.random() < 0.5
    mid = rng.randint(22, 34) if works else top - rng.randint(3, 6)
    means = [base, top, mid, base + rng.choice([-1, 1, 2])]
    err = [rng.randint(3, 5), rng.randint(5, 8), rng.randint(5, 8), rng.randint(3, 5)]
    lo, hi = [m - e for m, e in zip(means, err)], [m + e for m, e in zip(means, err)]
    apart = lambda i, j: lo[i] > hi[j] or lo[j] > hi[i]
    stim = table(f"{out[0].upper() + out[1:]} in {cell} cells ({unit})", ["Treatment", "Mean ± 2 SE"], [[n, f"{m} ± {e}"] for n, m, e in zip(names, means, err)])
    intro = f"Cultured {cell} cells were given {ligand} (the signal), a drug (the inhibitor) that may block the pathway, both or neither. "
    if d == "easy":
        i = rng.randrange(4)
        return _ask(rng, intro + f"Which range is the 95% interval (mean ± 2 SE) for the treatment “{names[i]}”?", f"{lo[i]} to {hi[i]}",
                    [(f"{means[i]} to {hi[i]}", "The interval extends below the mean as well."), (f"{means[i] - 2 * err[i]} to {means[i] + 2 * err[i]}", "The table already gives 2 SE; do not double it."),
                     (f"{lo[i]} to {means[i]}", "The interval extends above the mean as well."), (f"0 to {hi[i]}", "The interval is centered on the mean.")],
                    f"{means[i]} − {err[i]} = {lo[i]} and {means[i]} + {err[i]} = {hi[i]}.", stim)
    if d == "medium":
        order = rng.sample(range(4), 4)                       # unnamed treatments, so the pair cannot be guessed
        names, means, err = [f"Treatment {i}" for i in (1, 2, 3, 4)], [means[i] for i in order], [err[i] for i in order]
        lo, hi = [m - e for m, e in zip(means, err)], [m + e for m, e in zip(means, err)]
        stim = table(f"{out[0].upper() + out[1:]} in {cell} cells ({unit})", ["Treatment", "Mean ± 2 SE"], [[i + 1, f"{m} ± {e}"] for i, (m, e) in enumerate(zip(means, err))])
        intro = f"Cultured {cell} cells were given four different treatments. "
        pairs = list(itertools.combinations(range(4), 2))
        diff = [p for p in pairs if apart(*p)]
        same = [p for p in pairs if not apart(*p)]
        name = lambda p: f"Treatments {p[0] + 1} and {p[1] + 1}"
        if len(same) >= 3:
            raise Degenerate
        if len(same) == 0:
            raise Degenerate
        p = rng.choice(same)
        return _ask(rng, intro + "By their 95% intervals, which two treatments do NOT differ significantly?", name(p),
                    [(name(q), "These intervals do not overlap, so the means differ significantly.") for q in diff],
                    f"Intervals that overlap give no evidence of a difference: {lo[p[0]]} to {hi[p[0]]} and {lo[p[1]]} to {hi[p[1]]} do.", stim)
    truly = apart(1, 2)
    right, wrong = both_ways(["The claim is supported", "The claim is not supported"],
                             ["the intervals for the signal with and without the inhibitor overlap", "the intervals for the signal with and without the inhibitor are separate"],
                             "The claim is supported" if truly else "The claim is not supported",
                             "the intervals for the signal with and without the inhibitor are separate" if truly else "the intervals for the signal with and without the inhibitor overlap",
                             lambda v, r: (f"The intervals are {lo[1]} to {hi[1]} and {lo[2]} to {hi[2]}: they {'do not overlap' if truly else 'overlap'}. " if ("separate" in r) != truly else "")
                             + ("" if (v == "The claim is supported") == truly else "Separate intervals support a difference; overlapping ones do not."))
    return _ask(rng, intro + f"A student claims that the inhibitor reduces the cells' response to the signal. Do the data support the claim?", right, wrong,
                f"With the signal alone the interval is {lo[1]} to {hi[1]}; with the inhibitor added it is {lo[2]} to {hi[2]}. These "
                f"{'do not overlap' if truly else 'overlap'}.", stim)


def mitotic_index(rng, d):
    phases = ["Interphase", "Prophase", "Metaphase", "Anaphase", "Telophase"]
    organ = rng.choice(["onion root tip", "garlic root tip", "whitefish embryo", "bean root tip"])
    n = rng.choice([200, 400, 500])
    pct = [0, rng.choice([5, 6, 8, 10]), rng.choice([3, 4]), rng.choice([1, 2]), rng.choice([2, 4])]
    pct[0] = 100 - sum(pct)
    count = [p * n // 100 for p in pct]
    if d != "hard":
        stim = table(f"Cells in each phase, {organ}", ["Phase", "Cells"], list(zip(phases, count)))
        k = rng.randrange(1, 5)
        if d == "easy":
            return _ask(rng, f"What percent of the {n} cells were in {phases[k].lower()}?", f"{pct[k]}%",
                        [(f"{count[k]}%", "That is the number of cells; divide by the total."), (f"{pct[k] * 2}%", f"That would take {2 * count[k]} of the {n} cells."),
                         (f"{dec(100 * count[k] / (n - count[0]), 0)}%", "That is the share of the dividing cells only."), (f"{100 - pct[k]}%", "That is every other phase."),
                         (f"{100 - pct[0]}%", "That is all of mitosis.")],
                        f"{count[k]} ÷ {n} = {pct[k]}%.", stim)
        hours = rng.choice([10, 20, 24, 25])
        mins = pct[k] * hours * 60 / 100
        if mins != int(mins):
            raise Degenerate
        return _ask(rng, f"The cells take {hours} hours to complete one cycle. If the share of cells in a phase matches the share of time spent in it, "
                         f"about how long does {phases[k].lower()} last?", f"{dec(mins, 0)} minutes",
                    [w for w in [(f"{dec(count[k], 0)} minutes", "That is the number of cells, not a time."), (f"{dec(pct[k] * hours, 0)} minutes", f"{pct[k]}% of {hours} hours is {count_of(mins / 60, 'hours')}. Multiply by 60, not by 100, to get minutes."),
                     (f"{pct[k]} minutes", "That is the percent of the cells, not a time."), (f"{dec(mins * 2, 0)} minutes", f"That would take {2 * count[k]} cells in {phases[k].lower()}."),
                     (f"{dec(100 * count[k] / (n - count[0]) * hours * 0.6, 0)} minutes", "That divides by the dividing cells only. Interphase is part of the cycle too.")] if not w[0].startswith("1 ")],
                    f"{count[k]} of {n} cells is {pct[k]}%, and {pct[k]}% of {hours} hours is {dec(mins, 0)} minutes.", stim)
    block = rng.choice([0, 2, 4])
    treated = list(pct)
    if block == 0:
        treated = [100, 0, 0, 0, 0]
        treated[1:] = [1, 0, 0, 0]
        treated[0] = 99
    else:
        extra = rng.choice([24, 28, 32])
        treated[block] += extra
        treated[0] -= extra
        for j in range(block + 1, 5):
            treated[0] += treated[j]
            treated[j] = 0
    effect = {0: "It stops cells from copying their DNA", 2: "It stops the spindle from pulling sister chromatids apart",
              4: "It stops nuclear envelopes from forming around the separated chromosomes"}
    options = list(effect.values()) + ["It stops chromosomes from condensing as mitosis begins"]
    if block == 0:                                              # that fault would leave cells in interphase as well
        options[-1] = "It stops the cytoplasm from dividing in two"
    piles = {effect[0]: "Then the cells would pile up in interphase, before mitosis.", effect[2]: "Then the cells would pile up in metaphase, with their chromosomes lined up.",
             effect[4]: "Then the cells would pile up in telophase, with their chromosomes already apart.", "It stops chromosomes from condensing as mitosis begins": "Then the cells could not get past the very start of mitosis.",
             "It stops the cytoplasm from dividing in two": "Then nuclei would go on dividing, and cells with two nuclei would appear."}
    stim = table(f"Cells in each phase, {organ} (%)", ["Phase", "Untreated", "Treated"], [[p, a, b] for p, a, b in zip(phases, pct, treated)])
    return _ask(rng, "Dividing cells were treated with a drug for several hours. Which effect of the drug best explains the data?", effect[block],
                [(o, piles[o]) for o in options if o != effect[block]],
                f"Treated cells pile up in {phases[block].lower()}, so the step that ends {phases[block].lower()} is blocked.", stim)


# ------------------------------------------------------------------- Unit 5: chi-square, pedigrees

CROSSES = [("pea plants", "flowers", "purple", "white"), ("fruit flies", "wings", "normal", "vestigial"), ("mice", "fur", "black", "brown"),
           ("corn plants", "kernels", "yellow", "white"), ("tomato plants", "stems", "tall", "short"), ("rabbits", "fur", "gray", "white")]
CRITICAL = {1: 3.84, 2: 5.99, 3: 7.81}


def chi_square(rng, d):
    org, part, dom, rec = rng.choice(CROSSES)
    if d in ("easy", "medium"):
        parts = rng.choice([(3, 1), (1, 1)])
        n = rng.choice([80, 100, 120, 160, 200, 240])
        exp = [n * p // sum(parts) for p in parts]
        if d == "medium" and rng.random() < 0.5:
            n, exp = n, exp
        off = rng.choice([4, 5, 6, 8, 9, 10, 12]) * rng.choice([-1, 1])
        obs = [exp[0] + off, exp[1] - off]
        cross = "two heterozygous parents" if parts == (3, 1) else "a heterozygous parent and a homozygous recessive parent"
        stim = table(f"Offspring of a cross in {org}", [part[0].upper() + part[1:], "Observed"], [[dom, obs[0]], [rec, obs[1]]])
        intro = f"In {org}, the allele for {dom} {part} is dominant to the allele for {rec} {part}. The table shows the offspring of {cross}. "
        if d == "easy":
            k = rng.randrange(2)
            name = (dom, rec)[k]
            return _ask(rng, intro + f"How many offspring with {name} {part} are expected?", exp[k],
                        [(obs[k], "That is the number observed."), (exp[1 - k], "That is the other phenotype." if parts == (3, 1) else ""), (n // 2, "The two phenotypes are not expected in equal numbers."),
                         (n * 9 // 16, "9/16 belongs to a cross that follows two genes."), (n // 4, "One quarter is expected only from two heterozygous parents."), (n * 3 // 4, "Three quarters are expected only from two heterozygous parents.")]
                        if parts == (3, 1) else
                        [(obs[k], "That is the number observed."), (n // 4, "One quarter is expected from two heterozygous parents."), (n * 3 // 4, "Three quarters are expected from two heterozygous parents."),
                         (n, "That is every offspring.")],
                        f"The cross gives {parts[0]} {dom} to {parts[1]} {rec}, and {parts[k]}/{sum(parts)} of {n} is {exp[k]}.", stim, rank=False)
        terms = [(o - e) ** 2 / e for o, e in zip(obs, exp)]
        chi = sum(terms)
        if chi < 0.3:
            raise Degenerate
        return _ask(rng, intro + "What is the value of chi-square for these data, to two decimal places?", f"{chi:.2f}",
                    [(f"{terms[0]:.2f}", f"Add the term for the {rec} offspring as well."), (f"{terms[1]:.2f}", f"Add the term for the {dom} offspring as well."),
                     (f"{sum(abs(o - e) / e for o, e in zip(obs, exp)):.2f}", "Square each difference before dividing."),
                     (f"{sum((o - e) ** 2 / o for o, e in zip(obs, exp)):.2f}", "Divide by the expected number, not by the observed one."),
                     (f"{2 * off * off / n:.2f}", f"That divides by all {n} offspring. Divide each term by its own expected number."),
                     (f"{2 * off * off / exp[1]:.2f}", f"That divides both terms by {exp[1]}. The {dom} offspring have their own expected number, {exp[0]}."),
                     (f"{2 * off * off:.2f}", "Divide each squared difference by its expected number before adding.")],
                    f"Expected: {exp[0]} and {exp[1]}. Each differs from the observed number by {abs(off)}, so χ² = {off * off}/{exp[0]} + {off * off}/{exp[1]} = {chi:.2f}.", stim)
    org2 = rng.choice([("fruit flies", ["gray, normal wings", "gray, vestigial wings", "black, normal wings", "black, vestigial wings"]),
                       ("pea plants", ["yellow, round seeds", "yellow, wrinkled seeds", "green, round seeds", "green, wrinkled seeds"]),
                       ("corn plants", ["purple, smooth kernels", "purple, shrunken kernels", "yellow, smooth kernels", "yellow, shrunken kernels"])])
    n = rng.choice([160, 320, 480])
    exp = [n * k // 16 for k in (9, 3, 3, 1)]
    big = rng.random() < 0.5
    s = n // 160
    a, b = (rng.randint(9, 14) * s, rng.randint(-5, 0) * s) if big else (rng.randint(-4, 4) * s, rng.randint(-3, 3) * s)
    obs = [exp[0] + a, exp[1] - a // 2 + b, exp[2] - a // 2 - b, exp[3]]
    obs[3] += n - sum(obs)
    if big:
        obs = [obs[0], obs[1] - 4 * s, obs[2] - 4 * s, obs[3] + 8 * s]
    if min(obs) < 1:
        raise Degenerate
    chi = sum((o - e) ** 2 / e for o, e in zip(obs, exp))
    crit = CRITICAL[3]
    if abs(chi - crit) < 1.2 or chi > 60:
        raise Degenerate
    rej = chi > crit
    right, wrong = both_ways(["Reject the hypothesis", "Do not reject the hypothesis"], [f"chi-square is greater than {crit}", f"chi-square is less than {crit}"],
                             "Reject the hypothesis" if rej else "Do not reject the hypothesis", f"chi-square is {'greater' if rej else 'less'} than {crit}",
                             lambda v, r: (f"The 9:3:3:1 numbers give χ² = {chi:.1f}, which is {'greater' if rej else 'less'} than {crit}. " if ("greater" in r) != rej else "")
                             + ("" if v.startswith("Reject") == rej else "Reject only when chi-square is above the critical value."))
    return _ask(rng, f"Two {org2[0].rstrip('s') if org2[0] != 'fruit flies' else 'fruit fly'} parents heterozygous for two genes were crossed. A student hypothesizes that the genes assort "
                     f"independently. With 3 degrees of freedom, the critical value at p = 0.05 is {crit}. What should the student conclude?", right, wrong,
                f"9:3:3:1 predicts {exp[0]}, {exp[1]}, {exp[2]} and {exp[3]}. χ² = {chi:.1f}, which is {'above' if rej else 'below'} {crit}.",
                table(f"Offspring of {org2[0]}", ["Phenotype", "Observed"], list(zip(org2[1], obs))))


# A pedigree: I-1 x I-2 have II-1, II-3 and II-4; II-1 x II-2 and II-4 x II-5 have children.
_PARENTS = {"c1": ("p", "m"), "c2": ("p", "m"), "c3": ("p", "m"), "g1": ("c1", "s1"), "g2": ("c1", "s1"), "g3": ("c1", "s1"),
            "g4": ("c3", "s3"), "g5": ("c3", "s3")}
_ROWS = [["p", "m"], ["c1", "s1", "c2", "c3", "s3"], ["g1", "g2", "g3", "g4", "g5"]]
_LABEL = {pid: f"{['I', 'II', 'III'][g]}-{i + 1}" for g, row in enumerate(_ROWS) for i, pid in enumerate(row)}


def _grow(rng, dominant):
    """Genotypes for one autosomal gene, handed down by chance: (sexes, genotypes, affected)."""
    sex = {pid: rng.choice("MF") for row in _ROWS for pid in row}
    sex["p"], sex["m"] = "M", "F"
    sex["s1"], sex["s3"] = ("F" if sex["c1"] == "M" else "M"), ("F" if sex["c3"] == "M" else "M")
    freq = 0.35 if dominant else 0.5
    geno = {}
    for row in _ROWS:
        for pid in row:
            if pid in _PARENTS:
                geno[pid] = "".join(sorted(rng.choice(geno[q]) for q in _PARENTS[pid]))
            else:
                geno[pid] = "".join(sorted("A" if rng.random() < (freq if dominant else 1 - freq) else "a" for _ in "xx"))
    hit = {pid: ("A" in g) if dominant else g == "aa" for pid, g in geno.items()}
    return sex, geno, hit


def possible(hit, dominant, who):
    """Every genotype that ``who`` could have, by trying all assignments that fit the pedigree."""
    ids = [pid for row in _ROWS for pid in row]
    allowed = {pid: [g for g in ("AA", "Aa", "aa") if (("A" in g) if dominant else g == "aa") == hit[pid]] for pid in ids}
    found = set()
    for combo in itertools.product(*(allowed[p] for p in ids)):
        g = dict(zip(ids, combo))
        if all(any("".join(sorted(x + y)) == g[k] for x in g[a] for y in g[b]) for k, (a, b) in _PARENTS.items()):
            found.add(g[who])
    return found


def pedigrees(rng, d):
    dominant = rng.random() < 0.5
    sex, geno, hit = _grow(rng, dominant)
    n = sum(hit.values())
    if not 3 <= n <= 8:
        raise Degenerate
    st = lambda pid: "affected" if hit[pid] else "unaffected"
    stim = F.stimulus(F.pedigree([[(pid, sex[pid], st(pid)) for pid in row] for row in _ROWS],
                                 [("p", "m", ["c1", "c2", "c3"]), ("c1", "s1", ["g1", "g2", "g3"]), ("c3", "s3", ["g4", "g5"])]))
    kids = {("p", "m"): ["c1", "c2", "c3"], ("c1", "s1"): ["g1", "g2", "g3"], ("c3", "s3"): ["g4", "g5"]}
    L = _LABEL
    key = "The pedigree follows one trait; filled symbols are affected people, squares are males and circles are females. "
    if d == "easy":
        who = rng.choice([pid for pid in _PARENTS])
        a, b = _PARENTS[who]
        sibs = [k for k in kids[(a, b)] if k != who]
        right = f"{L[a]} and {L[b]}"
        others = [f"{L[x]} and {L[y]}" for x, y in kids if (x, y) != (a, b)] + [f"{L['s1']} and {L['c2']}", f"{L['c2']} and {L['c3']}"]
        q = rng.choice(["parents", "status"])
        if q == "parents":
            return _ask(rng, key + f"Who are the parents of {L[who]}?", right, [(o, "Follow the line up from the person to the bar that joins two partners.") for o in others],
                        f"The line up from {L[who]} meets the line that joins {right}.", stim)
        people = [pid for row in _ROWS for pid in row]
        desc = lambda pid: f"An {st(pid)} {'male' if sex[pid] == 'M' else 'female'}"
        opts = [f"An {s} {x}" for s in ("affected", "unaffected") for x in ("male", "female")]
        who = rng.choice(people)
        return _ask(rng, key + f"Which describes {L[who]}?", desc(who), [(o, "Check the shape for sex and the fill for the trait.") for o in opts if o != desc(who)],
                    f"{L[who]} is {'a filled' if hit[who] else 'an open'} {'square' if sex[who] == 'M' else 'circle'}.", stim)
    if d == "medium":
        cands = [pid for row in _ROWS for pid in row]
        rng.shuffle(cands)
        want = rng.choice(["one", "one", "either"])
        for who in cands:
            gs = possible(hit, dominant, who)
            if (want == "either" and gs == {"AA", "Aa"}) or (want == "one" and gs == {"Aa"}):
                break
        else:
            raise Degenerate
        right = "Aa" if gs == {"Aa"} else "Either AA or Aa"
        mode = "dominant" if dominant else "recessive"
        why = ("Only one genotype fits everyone related to this person: at least one a must have come from, or gone to, a relative who is aa."
               if right == "Aa" else "Both genotypes give this phenotype, and nothing in the family rules either one out.")
        return _ask(rng, key + f"The trait is autosomal {mode} (alleles A and a, with A dominant). What is the genotype of {L[who]}, as far as the pedigree shows?", right,
                    [(o, "Start with the people whose genotype is certain, those who show the recessive phenotype, and work outward.") for o in ("AA", "Aa", "aa", "Either AA or Aa") if o != right],
                    f"{L[who]} shows the dominant phenotype. {why}", stim)
    trios = [(a, b, k) for (a, b), ks in kids.items() for k in ks]
    rec_proof = [(a, b, k) for a, b, k in trios if not hit[a] and not hit[b] and hit[k]]
    dom_proof = [(a, b, k) for a, b, k in trios if hit[a] and hit[b] and not hit[k]]
    proof, word = (rec_proof, "recessive") if not dominant else (dom_proof, "dominant")
    if not proof:
        raise Degenerate
    a, b, k = rng.choice(proof)
    right = (f"{L[a]} and {L[b]} are both unaffected, but their child {L[k]} is affected" if not dominant else
             f"{L[a]} and {L[b]} are both affected, but their child {L[k]} is unaffected")
    weak = []
    for a, b, k in trios:
        if hit[a] != hit[b]:
            one, two = (a, b) if hit[a] else (b, a)
            weak.append((f"{L[one]} is affected and {L[two]} is not, and their child {L[k]} is {st(k)}", "True, but it can happen with a dominant or a recessive trait."))
        elif hit[a] and hit[b] and hit[k]:
            weak.append((f"{L[a]} and {L[b]} are both affected, and so is their child {L[k]}", "True, but it can happen with a dominant or a recessive trait."))
        elif not (hit[a] or hit[b] or hit[k]):
            weak.append((f"{L[a]} and {L[b]} are both unaffected, and so is their child {L[k]}", "True, but it can happen with a dominant or a recessive trait."))
    m, f = sum(hit[p] for p in hit if sex[p] == "M"), sum(hit[p] for p in hit if sex[p] == "F")
    weak.append((f"The trait appears in {m} male{'s' * (m != 1)} and {f} female{'s' * (f != 1)}, in all three generations" if all(any(hit[p] for p in row) for row in _ROWS) else
                 f"The trait appears in {m} male{'s' * (m != 1)} and {f} female{'s' * (f != 1)} of this family", "Counts of males and females do not separate dominant from recessive."))
    return _ask(rng, key + f"Which observation shows that the trait must be {word}?", right, weak,
                ("A child gets every allele from its parents. Two unaffected parents can have an affected child only if both carry a hidden, recessive allele."
                 if not dominant else "Two affected parents with a recessive trait would both be aa and could have only affected children, so the trait is dominant."), stim)


# ------------------------------------------------------------------- Unit 6: the code, the lac operon

_AMINO = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"     # the standard code, bases in the order UCAG
_NAMES = {"F": "Phe", "L": "Leu", "S": "Ser", "Y": "Tyr", "*": "Stop", "C": "Cys", "W": "Trp", "P": "Pro", "H": "His", "Q": "Gln", "R": "Arg",
          "I": "Ile", "M": "Met", "T": "Thr", "N": "Asn", "K": "Lys", "V": "Val", "A": "Ala", "D": "Asp", "E": "Glu", "G": "Gly"}
CODON = {a + b + c: _NAMES[_AMINO[16 * i + 4 * j + k]] for i, a in enumerate("UCAG") for j, b in enumerate("UCAG") for k, c in enumerate("UCAG")}


def reading_codons(rng, d):
    sense = [c for c, a in CODON.items() if a not in ("Stop", "Met")]
    cods = ["AUG"] + rng.sample(sense, 2)
    if len({CODON[c] for c in cods}) < 3:
        raise Degenerate
    mrna = "".join(cods)
    template = mrna.translate(str.maketrans("AUGC", "TACG"))
    group = lambda s: " ".join(s[i:i + 3] for i in range(0, len(s), 3))
    chain = lambda cs: "–".join(CODON[c] for c in cs)
    if d == "easy":
        rows = rng.sample(cods[1:] + rng.sample([c for c in sense if c not in cods], 3), 5) + [["AUG"][0]]
        stim = table("Part of the genetic code (mRNA codons)", ["Codon", "Amino acid"], [[c, CODON[c]] for c in sorted(rows)])
        wrong = [(group(template.replace("T", "U")), "Pair each base with its partner; do not just copy the template."), (group(mrna.replace("U", "T")), "RNA has U where DNA has T."),
                 (group(mrna[::-1]), "Keep the order: the mRNA begins opposite the 3' end of the template."), (group(template), "That is the template strand itself.")]
        return _ask(rng, f"The template strand of a gene begins 3'-{group(template)}-5'. What mRNA (5' to 3') is made from it?", group(mrna), wrong,
                    f"A pairs with U, T with A, G with C and C with G: 5'-{group(mrna)}-3'.", stim)
    if d == "medium":
        rev = [mrna[::-1][i:i + 3] for i in range(0, 9, 3)]
        same = [template.replace("T", "U")[i:i + 3] for i in range(0, 9, 3)]
        swap = [cods[0], cods[2], cods[1]]
        need = sorted(set(cods + rev + same))
        if any("Stop" in chain(x) for x in (rev, same)) or len(need) > 9:
            raise Degenerate
        stim = table("Part of the genetic code (mRNA codons)", ["Codon", "Amino acid"], [[c, CODON[c]] for c in need])
        return _ask(rng, f"The template strand of a gene begins 3'-{group(template)}-5'. Which amino acids does it code for, in order?", chain(cods),
                    [(chain(same), "Those are the amino acids for the template's own letters. Transcribe it first."), (chain(rev), "The mRNA is read from its 5' end, opposite the 3' end of the template."),
                     (chain(swap), "Keep the codons in order.")],
                    f"The mRNA is 5'-{group(mrna)}-3', which reads {chain(cods)}.", stim)
    want = rng.choice(["silent", "missense", "nonsense"])
    kind = lambda old, new: "nonsense" if CODON[new] == "Stop" else ("silent" if CODON[new] == CODON[old] else "missense")
    hits = [(k, pos, b) for k in (1, 2) for pos in range(3) for b in "UCAG"
            if b != cods[k][pos] and kind(cods[k], cods[k][:pos] + b + cods[k][pos + 1:]) == want]
    if not hits:
        cods[rng.choice([1, 2])] = "UAC" if "UAC" not in cods else "UGG"      # one base away from a stop codon
        mrna = "".join(cods)
        hits = [(k, pos, b) for k in (1, 2) for pos in range(3) for b in "UCAG"
                if b != cods[k][pos] and kind(cods[k], cods[k][:pos] + b + cods[k][pos + 1:]) == want]
    k, pos, b = rng.choice(hits)
    c = cods[k][:pos] + b + cods[k][pos + 1:]
    extra = rng.sample([x for x in CODON if x not in cods + [c]], 3)
    stim = table("Part of the genetic code (mRNA codons)", ["Codon", "Amino acid"], [[x, CODON[x]] for x in sorted({*cods, c, *extra})])
    says = {"silent": "No amino acid is changed", "missense": "Only one amino acid is changed", "nonsense": "The protein is cut short there",
            "frame": "Every later amino acid is changed"}
    n = 3 * k + pos + 1
    return _ask(rng, f"A gene's mRNA begins 5'-{group(mrna)}-3'. A mutation changes base {n} of this mRNA from {mrna[n - 1]} to {c[pos]}. What is the effect on the protein?",
                says[want], [(v, "Write out the new codon and look both codons up.") for key, v in says.items() if key != want],
                f"The codon {cods[k]} ({CODON[cods[k]]}) becomes {c} ({CODON[c]}). One base is swapped for another, so the reading frame does not shift.", stim)


def lac_operon(rng, d):
    lo, hi = rng.choice([2, 3, 4, 5]), rng.choice([200, 240, 300, 360, 400])
    j = lambda v: max(1, v + rng.choice([-1, 0, 1]) * (1 if v < 10 else 5))
    if d == "easy":
        t = rng.choice([1, 2, 3])
        rows = [["No lactose", lo], ["Lactose", hi]]
        if hi % lo:
            raise Degenerate
        would = lambda x: f"{lo} units × {dec(x, 1)} would be {dec(lo * x, 0)} units, not {hi}."
        return _ask(rng, "E. coli were grown without glucose, with or without lactose. By what factor did lactose raise the activity of β-galactosidase?", hi // lo,
                    [(hi - lo, "That is the difference between the two. A factor comes from dividing."), (hi, f"Divide by the {lo} units without lactose."), (hi // lo // 2, would(hi // lo // 2)),
                     (hi // lo // 10, would(hi // lo // 10)), (hi // lo // 4, would(hi // lo // 4)), (hi // lo * 2, would(hi // lo * 2))],
                    f"{hi} ÷ {lo} = {hi // lo}. Lactose, converted to allolactose, removes the repressor and lets the operon be transcribed.",
                    table("β-galactosidase activity (units)", ["Medium", "Activity"], rows))
    on = {"always on": (hi, hi), "always off": (lo, lo), "normal": (lo, hi)}
    if d == "medium":
        kind = rng.choice(["always on", "always off"])
        a, b = on[kind]
        stim = table("β-galactosidase activity (units) without and with lactose", ["Strain", "Without", "With"], [["Normal", lo, hi], ["Mutant", j(a), j(b)]])
        why = {"always on": "The repressor can no longer bind to the operator", "always off": "RNA polymerase can no longer bind to the promoter"}
        options = list(why.values()) + ["The enzyme is made but can no longer bind lactose tightly", "The cell has extra copies of the gene for the repressor"]
        options[2] = "The ribosomes of the mutant translate every mRNA faster"
        if kind == "always off":
            options = [why["always off"], why["always on"], "The gene for the repressor has been deleted from the cell", "Lactose now removes the repressor more easily than before"]
        off = "Then lactose would make no difference, and the enzyme would be scarce with and without it."
        on_ = "Then nothing would hold the genes back, and the enzyme would be plentiful with and without lactose."
        does = {why["always on"]: on_, why["always off"]: off, "The gene for the repressor has been deleted from the cell": on_, "The ribosomes of the mutant translate every mRNA faster": "Without lactose there is almost no mRNA to translate, so little enzyme would be made.",
                "The cell has extra copies of the gene for the repressor": "Then the genes would be held back at least as firmly as before without lactose.", "Lactose now removes the repressor more easily than before": "Then the enzyme would still be plentiful when lactose is present."}
        return _ask(rng, "E. coli of two strains were grown without glucose, with or without lactose. Which change best explains the mutant?", why[kind],
                    [(o, does[o]) for o in options if o != why[kind]],
                    ("The mutant makes the enzyme even without lactose, so nothing is blocking transcription." if kind == "always on" else
                     "The mutant makes almost no enzyme even with lactose, so the genes are not being transcribed."), stim)
    fixed = rng.random() < 0.5
    a, b = on["normal"] if fixed else on["always on"]
    stim = table("β-galactosidase activity (units) without and with lactose", ["Strain", "Without", "With"],
                 [["Normal", lo, hi], ["Mutant", j(hi), j(hi)], ["Mutant + repressor", j(a), j(b)]])
    right, wrong = both_ways(["The repressor gene is mutated", "The operator is mutated"],
                             ["a working repressor restores control", "a working repressor does not restore control"],
                             "The repressor gene is mutated" if fixed else "The operator is mutated",
                             "a working repressor restores control" if fixed else "a working repressor does not restore control",
                             lambda v, r: (f"With the plasmid and no lactose the mutant still makes {'little' if fixed else 'much'} enzyme: control {'has returned' if fixed else 'has not returned'}. " if ("restores" in r) != fixed else "")
                             + ("" if (v == "The repressor gene is mutated") == fixed else "A new supply of repressor can make up for a faulty repressor gene, not for a faulty operator."))
    return _ask(rng, "A mutant strain of E. coli makes β-galactosidase all the time. A plasmid carrying a normal gene for the lac repressor was added to it. "
                     "Which conclusion do the data support?", right, wrong,
                ("With a good repressor the mutant is normal again, so its own repressor was the fault." if fixed else
                 "Even a good repressor cannot shut the operon off, so the site it binds to must be at fault."), stim)


# ------------------------------------------------------------------- Unit 7: cladograms

_TRAITS = ["striped shell", "hooked beak", "webbed feet", "long tail", "spotted wings", "curved horns", "hollow spines", "forked tongue", "ridged scales", "tufted ears"]


def _split(rng, leaves):
    if len(leaves) == 1:
        return leaves[0]
    k = rng.randint(1, len(leaves) - 1)
    return (_split(rng, leaves[:k]), _split(rng, leaves[k:]))


def _leafset(t):
    return [t] if isinstance(t, str) else _leafset(t[0]) + _leafset(t[1])


def cladograms(rng, d):
    names = rng.sample("JKLMNPQRST", 5)
    tr = _split(rng, names)
    if max(len(_leafset(tr[0])), len(_leafset(tr[1]))) == 5 or isinstance(tr, str):
        raise Degenerate
    traits, clades = iter(rng.sample(_TRAITS, 8)), {}

    def build(t, top=False):
        if isinstance(t, str):
            return F.node(f"Species {t}")
        edge = "" if top else next(traits)
        if edge:
            clades[edge] = frozenset(_leafset(t))
        return F.node("", build(t[0]), build(t[1]), edge=edge)
    root = build(tr, True)
    if len(clades) < 2:
        raise Degenerate
    stim = F.stimulus(F.tree(root, style="cladogram", caption="Cladogram of five species"))
    share = lambda a, b: sum(a in c and b in c for c in clades.values())
    if d == "easy":
        trait, group = rng.choice(sorted(clades.items()))
        inside, outside = sorted(group), [n for n in names if n not in group]
        x, y = rng.sample(inside, 2)
        if len(clades) >= 3 and rng.random() < 0.4:
            x = rng.choice(names)
            own = [t for t, c in clades.items() if x in c]
            return _ask(rng, f"According to the cladogram, how many of the labeled traits does Species {x} have?", len(own),
                        [(n, "Follow the path from the root to the species and count the labels on it.") for n in range(0, 5) if n != len(own)],
                        f"The path from the root to Species {x} passes {len(own)} labeled branch{'es' * (len(own) != 1)}.", stim, rank=False)
        right = f"{trait[0].upper() + trait[1:]}"
        group_name = lambda c: "Species " + ", ".join(sorted(c)[:-1]) + (" and " + sorted(c)[-1])
        subsets = [frozenset(c) for k in range(2, 5) for c in itertools.combinations(names, k)]
        wrong = [c for c in subsets if c != group]
        rng.shuffle(wrong)
        near = sorted(wrong, key=lambda c: len(c ^ group))[:6]
        return _ask(rng, f"According to the cladogram, which species have the trait “{trait}”?", group_name(group),
                    [(group_name(c), "A labeled trait belongs to every species to the right of its mark, and to no others.") for c in near],
                    f"The mark for “{trait}” sits on the branch that leads to {group_name(group)}.", stim)
    if d == "medium":
        x = rng.choice(names)
        score = {n: share(x, n) for n in names if n != x}
        best = max(score.values())
        top = [n for n in score if score[n] == best]
        if len(top) != 1 or best == 0:
            raise Degenerate
        return _ask(rng, f"Which species is most closely related to Species {x}?", f"Species {top[0]}",
                    [(f"Species {n}", f"Its last common ancestor with Species {x} is farther back.") for n in score if n != top[0]],
                    f"Relatedness is read from the last shared branching point, not from which names stand next to each other. Species {x} and {top[0]} share the most recent one.", stim)
    real = list(dict.fromkeys(clades.values()))       # in a fixed order: a set's order changes from run to run
    sub = lambda c: "Species " + ", ".join(sorted(c)[:-1]) + f" and {sorted(c)[-1]}"
    good = rng.choice([c for c in real if 2 <= len(c) <= 4])
    bad = [frozenset(c) for c in itertools.combinations(names, len(good)) if frozenset(c) not in real]
    if len(bad) < 3:
        raise Degenerate
    return _ask(rng, "Which group is a clade, an ancestor's complete set of descendants?", sub(good), [(sub(c), "This group leaves out a species that shares its common ancestor.") for c in rng.sample(sorted(bad, key=sorted), 3)],
                f"Cutting one branch frees exactly {sub(good)}. Every other group listed would need more than one cut.", stim)


# ------------------------------------------------------------------- Unit 8: populations, diversity

def populations(rng, d):
    animal, place = rng.choice([("deer", "on an island"), ("rabbits", "in a reserve"), ("trout", "in a lake"), ("beetles", "in a grain store"), ("geese", "in a wetland")])
    if d != "hard":
        k = rng.choice([400, 600, 800, 1000])
        n0, r = k / 20, rng.choice([0.7, 0.8, 0.9])
        N = lambda t: k / (1 + (k - n0) / n0 * math.exp(-r * t))
        rnd = k // 40
        years = list(range(0, 13, 2))
        vals = [round(N(t) / rnd) * rnd for t in years]
        stim = F.stimulus(F.line_graph(f"Number of {animal} {place}", "Year", "Population", (0, 12, 2), (0, k * 5 // 4, k // 4), [("Population", list(zip(years, vals)))]))
        if d == "easy":
            return _ask(rng, f"About what is the carrying capacity of the habitat for the {animal}?", f"{k:,}",
                        [(f"{k // 2:,}", "That is where the population grows fastest."), (f"{k * 5 // 4:,}", "That is the top of the axis, not of the curve."), (f"{int(n0):,}", "That is the starting number."), (f"{k * 3 // 4:,}", "The population kept growing past this.")],
                        f"The curve levels off at about {k:,}: the largest population the habitat can support.", stim)
        i = rng.randrange(1, 4)
        rate = (vals[i + 1] - vals[i]) / 2
        if rate <= 0 or rate != int(rate):
            raise Degenerate
        return _ask(rng, f"What was the average growth rate of the population between year {years[i]} (N = {vals[i]:,}) and year {years[i + 1]} (N = {vals[i + 1]:,})?",
                    f"{int(rate):,} per year",
                    [(f"{vals[i + 1] - vals[i]:,} per year", "That is the change over two years; divide by 2."), (f"{(vals[i + 1] + vals[i]) // 2:,} per year", "That is the average population."),
                     (f"{vals[i + 1] // years[i + 1]:,} per year", "Use the change over the period, not the total since year 0."), (f"{int(rate / 2):,} per year", "The period is two years long.")],
                    f"({vals[i + 1]:,} − {vals[i]:,}) ÷ 2 = {int(rate):,} per year.", stim)
    kinds = rng.sample(["ash", "beech", "birch", "maple", "oak", "pine"], 3)
    n = rng.choice([10, 20, 50, 100])
    mk = lambda: (lambda a, b: [a * n // 10, b * n // 10, (10 - a - b) * n // 10])(*rng.choice([(8, 1), (6, 2), (5, 3), (4, 3), (7, 2), (4, 4), (5, 4), (6, 3)]))
    A, B = mk(), mk()
    D = lambda c: 1 - sum((x / n) ** 2 for x in c)
    if abs(D(A) - D(B)) < 0.05:
        raise Degenerate
    stim = table("Trees counted in two forest plots", ["Species", "Plot A", "Plot B"], [[s, a, b] for s, a, b in zip(kinds, A, B)])
    if rng.random() < 0.4:
        hi = "A" if D(A) > D(B) else "B"
        lo_ = "B" if hi == "A" else "A"
        right, wrong = both_ways([f"Plot {hi}", f"Plot {lo_}"], ["its trees are spread more evenly among the species", "it has more trees of its commonest species"],
                                 f"Plot {hi}", "its trees are spread more evenly among the species", lambda v, r: "Both plots have three species and equal totals, so evenness decides.")
        return _ask(rng, "Which plot has the greater species diversity?", right, wrong,
                    f"Simpson's index, 1 − Σ(n/N)², is {dec(D(A))} for Plot A and {dec(D(B))} for Plot B. With equal numbers of species, the more even plot is more diverse.", stim)
    who, c = rng.choice([("A", A), ("B", B)])
    oth = B if who == "A" else A
    return _ask(rng, f"Simpson's diversity index is 1 − Σ(n/N)², where n is the number of one species and N the total. What is the index for Plot {who}?", dec(D(c)),
                [(dec(1 - D(c)), "Subtract the sum from 1."), (dec(D(oth)), "That is the other plot."), (dec(1 - max(c) / n), "Square every share and add all three."), (dec(1 - 1 / 3), "That would be the index if the three species were equally common.")],
                "The shares are " + ", ".join(dec(x / n) for x in c) + f". Their squares add to {dec(1 - D(c))}, and 1 − {dec(1 - D(c))} = {dec(D(c))}.", stim)


course("apbio", ("bio_chemistry", base_composition, 5), ("bio_cells", cell_size, 5), ("bio_membranes", potato_cores, 5), ("bio_enzymes", enzyme_curves, 5),
       ("bio_energetics", respirometer, 5), ("bio_signaling", signal_response, 5), ("bio_cell_cycle", mitotic_index, 5), ("bio_heredity", chi_square, 5),
       ("bio_heredity", pedigrees, 6), ("bio_expression", reading_codons, 6), ("bio_regulation", lac_operon, 4), ("bio_evolution", cladograms, 7), ("bio_ecology", populations, 6))
