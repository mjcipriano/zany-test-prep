"""AP Macroeconomics, topic by topic (see topics.py): what the course description lists and the
course had little or nothing on. The description is "AP Macroeconomics Course and Exam
Description, effective Fall 2026"; the codes in the comments are its essential knowledge.

The computed families and the lesson screens are here; the written questions are in
topics_apmacro_sets.py, which topics.py finds by itself. Every wrong option is the result of a slip a student really makes, and its note
names the slip."""
from __future__ import annotations

import functools

from . import figures as F
from .ap_core import Degenerate, table
from .ap_reason_econ import CHAINS, DOWN, UP, chains, exact, tell
from .econ_graphs import _seg, graph, mg_equilibrium, mg_shift


def patient(fn):
    """Draw again, many times if need be, until the numbers come out even and the wrong answers differ."""
    @functools.wraps(fn)
    def run(rng, d):
        for _ in range(3000):
            try:
                return fn(rng, d)
            except Degenerate:
                continue
        raise Degenerate(f"{fn.__name__}: no draw fits at {d}")
    return run


def bn(v):
    """A dollar amount in billions, with a real minus sign."""
    return f"{'−' if v < 0 else ''}${abs(v):,g} billion"


def pc(v):
    return f"{'−' if v < 0 else ''}{abs(v):g}%"


def sgn(v):
    """A whole number with a real minus sign."""
    return str(v).replace("-", "−")


def one(v):
    """One decimal place, without a trailing zero."""
    return f"{round(v + 1e-9, 1):g}"


def _tell(rng, prompt, right, wrong, why, stim=None, **kw):
    """tell(), drawn again unless there are four different wrong answers to choose from."""
    if len({w for w, _ in wrong} - {right}) < 4:
        raise Degenerate("fewer than four different wrong answers")
    return tell(rng, prompt, right, wrong, why, stim, **kw)


# ------------------------------------------------------------------- Unit 1

@patient
def tm_market(rng, d):
    """1.6 (MKT-2.E, F, G): a demand and supply schedule: equilibrium, imbalance, a shift."""
    good, unit = rng.choice([("umbrellas", "a day"), ("pizzas", "a day"), ("toy trucks", "a week"), ("haircuts", "a day"), ("lamps", "a week"),
                             ("notebooks", "a week"), ("bus tours", "a day"), ("flower pots", "a week")])
    low, step = rng.choice([2, 3, 4, 5, 6, 8]), rng.choice([1, 2])
    prices = [low + step * i for i in range(6)]
    a, b = rng.choice([10, 20, 30, 40]), rng.choice([10, 20, 30, 40])      # fall of demand, rise of supply for each step
    e = rng.randint(1, 3)
    if d == "hard" and a + b not in (20, 40, 60, 80):
        raise Degenerate
    q = rng.choice(range(100, 301, 10))
    qd, qs = [q - a * (i - e) for i in range(6)], [q + b * (i - e) for i in range(6)]
    if min(qd + qs) < 10:
        raise Degenerate
    stim = table(f"The market for {good}: quantity demanded and quantity supplied {unit} at each price", ["Price", "Demanded", "Supplied"],
                 [[f"${p}", x, y] for p, x, y in zip(prices, qd, qs)])
    if d == "easy":
        return _tell(rng, f"What is the equilibrium price of {good}?", f"${prices[e]}",
                    [(f"${p}", f"At ${p} the quantity {'demanded' if qd[i] > qs[i] else 'supplied'} is larger, so the price would {'rise' if qd[i] > qs[i] else 'fall'}.")
                     for i, p in enumerate(prices) if i != e],
                    f"Quantity demanded equals quantity supplied, {q} {unit}, only at ${prices[e]}.", stim, rank=False)
    if d == "medium":
        i = rng.choice([k for k in range(6) if k != e])
        gap, short = abs(qd[i] - qs[i]), qd[i] > qs[i]
        say = lambda kind, n, way: f"A {kind} of {n}, and the price will {way}"
        kind, other, way, back = ("shortage", "surplus", "rise", "fall") if short else ("surplus", "shortage", "fall", "rise")
        near = abs(qd[i] - q) if abs(qd[i] - q) != gap else abs(qs[i] - q)
        return _tell(rng, f"The price of {good} is now ${prices[i]}. What is there at that price, and what will happen to the price?", say(kind, gap, way),
                    [(say(other, gap, back), f"At ${prices[i]} buyers want {qd[i]} and sellers offer {qs[i]}, so there is a {kind}."),
                     (say(kind, gap, back), f"A {kind} pushes the price {'up' if short else 'down'}: {'buyers who go without will pay more' if short else 'sellers with unsold goods will take less'}."),
                     (say(kind, near, way), f"Compare the two quantities at ${prices[i]} with each other, not with the {q} traded in equilibrium."),
                     (say(kind, max(qd[i], qs[i]), way), f"That is one of the two quantities. The {kind} is the difference between them.")],
                    f"At ${prices[i]}, {qd[i]} are demanded and {qs[i]} are supplied: a {kind} of {gap}. The price moves toward ${prices[e]}.", stim)
    k = rng.choice([1, 2])
    more = rng.random() < 0.5
    shift = k * (a + b) * (1 if more else -1)
    f = e + (k if more else -k)
    if not 0 <= f <= 5 or min(x + shift for x in qd) < 0:
        raise Degenerate
    say = lambda p, n: f"${p} and {n}"
    return _tell(rng, f"Buyers now want {abs(shift)} {'more' if more else 'fewer'} {good} {unit} at every price, and the supply does not change. What are the new equilibrium price and quantity?",
                say(prices[f], qs[f]),
                [(say(prices[e], qd[e] + shift), f"At ${prices[e]} sellers still offer only {qs[e]}." if more else f"At ${prices[e]} sellers still offer {qs[e]}, more than buyers now want."),
                 (say(prices[e], qs[e]), "That was the equilibrium before demand changed."),
                 (say(prices[f], qd[f]), f"The price is right, but {qd[f]} is what buyers wanted at that price before the change."),
                 (say(prices[f], qs[e]), f"The price is right, but at ${prices[f]} sellers offer {qs[f]}.")],
                f"At ${prices[f]} the quantity demanded is now {qd[f]} {'+' if more else '−'} {abs(shift)} = {qs[f]}, which equals the quantity supplied.", stim)


# ------------------------------------------------------------------- Unit 2

@patient
def tm_jobless(rng, d):
    """2.3 (MEA-1.E): the types of unemployment, the natural rate and the cyclical rate."""
    lf = rng.choice([200, 400, 500, 600, 800])
    f, s, c = (rng.choice([1, 1.5, 2, 2.5, 3, 3.5, 4]) for _ in range(3))
    n = [lf * r / 100 for r in (f, s, c)]
    if len({f, s, c, f + s}) < 4 or any(x != int(x) for x in n):
        raise Degenerate
    job = lf - sum(n)
    rate = f + s + c
    stim = table("A country's labor force (thousands of people)", ["Group", "Number"],
                 [["Employed", f"{job:,g}"], ["Between jobs", f"{n[0]:g}"], ["Skills not wanted", f"{n[1]:g}"], ["Laid off in slump", f"{n[2]:g}"]])
    told = f"The labor force is {lf} thousand people. "
    if d == "easy":
        return _tell(rng, told + "What is the natural rate of unemployment?", pc(f + s),
                    [(pc(rate), "That is the actual rate. Leave out the people laid off in the slump: their unemployment is cyclical."),
                     (pc(c), "That is cyclical unemployment, the part that the natural rate leaves out."),
                     (pc(f), "That is frictional unemployment alone. Add structural unemployment."),
                     (pc(s), "That is structural unemployment alone. Add frictional unemployment."),
                     (pc(f + c), "Unemployment from the slump is cyclical, and missing skills are structural. The natural rate is frictional plus structural."),
                     (pc(s + c), "Unemployment from the slump is cyclical. The natural rate is frictional plus structural.")],
                    f"Frictional ({n[0]:g}) and structural ({n[1]:g}) unemployment make up the natural rate: ({n[0]:g} + {n[1]:g}) ÷ {lf:,} = {pc(f + s)}.", stim, rank=False)
    if d == "medium":
        say = lambda v, why: f"It would be {pc(v)}, {why}"
        return _tell(rng, told + "Suppose output returned to its full-employment level. What would the unemployment rate be, and why?",
                    say(f + s, "since cyclical unemployment would end"),
                    [(say(0, "since everyone would have a job"), "At full employment some people are still between jobs or lack the skills that employers want."),
                     (say(rate, "since output does not affect unemployment"), "The people laid off in the slump would be hired again."),
                     (say(c, "since only cyclical unemployment would be left"), "Cyclical unemployment is the part that goes away."),
                     (say(f, "since only people between jobs would be left"), "Structural unemployment would be left too: better times do not supply missing skills."),
                     (say(s, "since only people without the right skills would be left"), "Frictional unemployment would be left too: some people are always between jobs.")],
                    f"Full employment means no cyclical unemployment. The frictional {pc(f)} and the structural {pc(s)} remain, {pc(f + s)} in all.", stim)
    # hard: the actual rate and an estimate of the natural rate, without the breakdown
    real = rng.choice([x / 2 for x in range(7, 20)])
    nat = rng.choice([4, 4.5, 5, 5.5, 6])
    if abs(real - nat) < 1:
        raise Degenerate
    people = lf * real / 100
    if people != int(people):
        raise Degenerate
    gap = real - nat
    say = lambda v, kind: f"{pc(v)}, and output is {kind} its full-employment level"
    up, dn = ("below", "above") if gap > 0 else ("above", "below")
    stim = table("A country's labor market this year", ["Measure", "Value"],
                 [["Employed", f"{lf - people:,g} thousand"], ["Unemployed", f"{people:g} thousand"], ["Natural rate", pc(nat)]])
    return _tell(rng, "What is the rate of cyclical unemployment, and what does it say about output?", say(gap, up),
                [(say(gap, dn), "Unemployment above its natural rate goes with output below full employment, and the other way round."),
                 (say(real, up), "That is the whole unemployment rate. Subtract the natural rate."),
                 (say(-gap, dn), "Subtract the natural rate from the actual rate, not the reverse."),
                 (say(real + nat, up), "Cyclical unemployment is the difference between the two rates, not their sum."),
                 (say(-gap, up), "The comparison with output is right, but subtract the natural rate from the actual rate.")],
                f"The unemployment rate is {people:g} ÷ {lf:,} = {pc(real)}. Less the natural rate of {pc(nat)} that leaves {pc(gap)}: output is {up} its full-employment level.", stim)


@patient
def tm_switch(rng, d):
    """2.4 (MEA-1.G): substitution bias, on a basket in which the household switches goods."""
    x, y = rng.choice([("beef", "chicken"), ("butter", "margarine"), ("lamb", "turkey"), ("rice", "pasta"), ("coffee", "tea")])
    p, r = rng.choice([4, 5, 6, 8, 10]), rng.choice([2, 3, 4, 5])
    p2 = p + r
    q1, q2 = rng.choice([(10, 10), (12, 8), (20, 10), (15, 5), (20, 20)])
    move = rng.choice([m for m in (4, 5, 6, 8, 10, 12, 15) if m < q1])
    base, fixed, paid = p * (q1 + q2), p2 * q1 + p * q2, p2 * (q1 - move) + p * (q2 + move)
    if 100 * (fixed - base) % base or 100 * (paid - base) % base or paid <= base:
        raise Degenerate
    up, real = 100 * (fixed - base) // base, 100 * (paid - base) // base
    stim = table(f"What one household buys in a year. In Year 1 {x} and {y} both cost ${p} a pound. In Year 2 {x} costs ${p2} a pound and {y} still costs ${p}.",
                 ["Pounds bought", "Year 1", "Year 2"], [[x.capitalize(), q1, q1 - move], [y.capitalize(), q2, q2 + move]])
    if d == "easy":
        return _tell(rng, "A price index keeps the Year 1 quantities fixed. By what percent does the cost of that fixed basket rise?", pc(up),
                    [(pc(real), "That uses the Year 2 quantities. A fixed basket keeps the quantities of Year 1."),
                     (pc(round(100 * r / p)), f"That is the rise in the price of {x} alone. {y.capitalize()} costs the same as before."),
                     (pc(fixed - base), f"That is the rise in dollars. Divide it by the Year 1 cost, ${base}."),
                     (pc(round(100 * (fixed - base) / fixed)), "Divide the rise by the Year 1 cost, not by the Year 2 cost."),
                     (pc(round(50 * r / p)), "That is the plain average of the two price changes. Weight each price by its quantity."),
                     (pc(0), f"The price of {x} rose, so the basket costs more.")],
                    f"The Year 1 basket cost ${base} and now costs {q1} × ${p2} + {q2} × ${p} = ${fixed}: up {up}%.", stim)
    if d == "medium":
        return _tell(rng, "By what percent did the household's own spending on the two goods rise from Year 1 to Year 2?", pc(real),
                    [(pc(up), "That is the rise in the cost of the Year 1 basket, which the household no longer buys."),
                     (pc(round(100 * r / p)), f"That is the rise in the price of {x} alone."),
                     (pc(paid - base), f"That is the rise in dollars. Divide it by the ${base} spent in Year 1."),
                     (pc(round(100 * (paid - base) / paid)), "Divide the rise by what was spent in Year 1, not in Year 2."),
                     (pc(up - real), "That is the difference between the rise in the fixed basket and the rise in spending."),
                     (pc(0), f"It still buys some {x}, which costs more.")],
                    f"Spending went from ${base} to {q1 - move} × ${p2} + {q2 + move} × ${p} = ${paid}: up {real}%.", stim)
    say = lambda a, b, why: f"It rises {a}% and overstates the {b}% rise in what the household spends, since {why}" if a > b else f"It rises {a}% and understates the {b}% rise in what the household spends, since {why}"
    fix, swap = f"it ignores the switch to {y}", f"it counts the switch to {y}"
    return _tell(rng, "A price index keeps the Year 1 quantities fixed. How does its rise compare with the rise in what this household pays for the two goods?",
                say(up, real, fix),
                [(say(real, up, swap), "The two figures are the wrong way round. The index prices the old quantities, so it shows the larger rise."),
                 (say(up, real, swap), f"The figures are right, but the index keeps the old quantities. That is why it misses the switch to {y}."),
                 (say(real, up, fix), "The reason is right, but the figures are the wrong way round."),
                 (f"It rises {up}%, the same as what the household spends, since both use the prices of Year 2", f"The household bought less {x} and more {y}, so its spending rose by only {real}%."),
                 (f"It rises {real}%, the same as what the household spends, since both use the quantities of Year 2", "The index keeps the quantities of Year 1.")],
                f"The Year 1 basket goes from ${base} to ${fixed}, up {up}%. The household pays ${paid}, up {real}%, because it buys less {x} and more {y}. "
                "This gap is called substitution bias.", stim)


_SIDES = {  # who pays (+1) or receives (-1) a fixed number of dollars, and which dollars those are
    "a homeowner repaying a fixed-rate mortgage": (1, "The mortgage payments are"), "a firm repaying a bond it sold last year": (1, "The payments to the bondholders are"),
    "a student repaying a fixed-rate loan": (1, "The loan payments are"), "a tenant whose rent is fixed for three years": (1, "The rent is"),
    "an employer whose workers' pay is fixed by contract": (1, "The workers' pay is"), "a bank that made fixed-rate car loans": (-1, "The payments on the loans are"),
    "a retiree with a pension of $2,000 a month for life": (-1, "The pension is"), "an investor who holds a ten-year bond": (-1, "The payments on the bond are"),
    "a worker whose raise was agreed two years ago": (-1, "The pay is"), "a landlord who has signed a three-year lease": (-1, "The rent is"),
    "a saver with a two-year certificate at a fixed rate": (-1, "The interest is"),
}


@patient
def tm_surprise(rng, d):
    """2.5 (MEA-1.H): whom unexpected inflation helps and hurts."""
    exp = rng.choice([2, 3, 4])
    more = rng.random() < 0.5 if d != "easy" else True
    act = exp + rng.choice([3, 4, 5]) if more else exp - rng.choice([1, 2])
    told = f"People expected inflation of {exp}% a year, and it turns out to be {act}%."
    cap = lambda t: t[0].upper() + t[1:]
    if d == "hard":
        raise_ = exp + rng.choice([0, 1, 2])
        if raise_ == act:
            raise Degenerate
        real, plan = raise_ - act, raise_ - exp
        say = lambda v, who: f"It {'rises' if v > 0 else 'falls' if v < 0 else 'does not change'}{f' by about {abs(v)}%' if v else ''}; the surprise helps the {who}"
        good, bad = ("employer", "worker") if more else ("worker", "employer")
        return _tell(rng, f"A worker signed a contract for a {raise_}% raise when both sides expected prices to rise {exp}%. Prices in fact rise {act}%. "
                         "What happens to the worker's real wage, and whom does the surprise help?", say(real, good),
                    [(say(real, bad), f"The {bad} would have been better off with the {exp}% inflation that both sides expected."),
                     (say(plan, good), f"That is what both sides planned. Use actual inflation: {raise_}% less {act}%."),
                     (say(raise_, bad), "That is the change in the nominal wage. Subtract the rise in prices."),
                     (say(plan, bad), f"That is what both sides planned. Use actual inflation, {act}%."),
                     (say(-real if real else act, good), "Subtract inflation from the raise, not the raise from inflation.")],
                    f"Real wage change: {raise_}% − {act}% is about {pc(real)}, against the {pc(plan)} that was planned. Prices rose {'more' if more else 'less'} than expected, so "
                    f"the fixed pay buys {'less' if more else 'more'}, which helps the {good}.")
    pays = lambda k: _SIDES[k][0] > 0
    gains, loses = [k for k in _SIDES if pays(k) == more], [k for k in _SIDES if pays(k) != more]
    worth = "less" if more else "more"
    ask_gain = d == "easy" or rng.random() < 0.5
    right = rng.choice(gains if ask_gain else loses)
    wrong = rng.sample(loses if ask_gain else gains, 4)
    helps = lambda k: f"That {'helps' if pays(k) == more else 'hurts'} the one who {'pays' if pays(k) else 'is paid'}."
    return _tell(rng, f"{told} Who {'gains' if ask_gain else 'loses'} from the surprise?", cap(right),
                 [(cap(w), f"{_SIDES[w][1]} fixed in dollars, and each dollar buys {worth} than expected. {helps(w)}") for w in wrong],
                 f"{_SIDES[right][1]} fixed in dollars. Prices rose {'more' if more else 'less'} than expected, so each dollar buys {worth} than both sides planned on. {helps(right)}")


@patient
def tm_cycle(rng, d):
    """2.7 (MEA-2.A): the phases and turning points of a business cycle, and the output gap."""
    # real GDP turns at the tops and bottoms; potential output is a straight line between them
    a0, g = rng.choice([(4, 0.5), (3, 0.5), (4, 0.4)])
    trend = lambda x: a0 + g * x
    amp = rng.choice([1.5, 2])
    first = rng.choice([1, -1])
    xs = [1, 3, 5, 7, 9]
    turn = [(x, round(trend(x) + amp * first * (1 if i % 2 == 0 else -1), 2)) for i, x in enumerate(xs)]
    start, end = (0, trend(0)), (10, trend(10))
    path = [start, *turn, end]
    kinds = ["peak" if first * (1 if i % 2 == 0 else -1) > 0 else "trough" for i in range(5)]
    level = lambda x: next(p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]) for p, q in zip(path, path[1:]) if p[0] <= x <= q[0])
    if d == "hard":
        return _phase(rng, path, start, end, xs, kinds, level)
    # letters: one peak, one trough, two points where output equals potential, one more turning point
    cross = [2, 4, 6, 8]                                    # midway between turns the two lines meet
    pk, tr = rng.choice([i for i in range(5) if kinds[i] == "peak"]), rng.choice([i for i in range(5) if kinds[i] == "trough"])
    down = [x for x in cross if level(x - 0.5) > level(x + 0.5)]
    rise = [x for x in cross if x not in down]
    spots = {"peak": xs[pk], "trough": xs[tr], "falling": rng.choice(down), "rising": rng.choice(rise)}
    rest = [x for x in xs + cross if x not in spots.values()]
    spots["other"] = rng.choice([x for x in rest if x in cross])
    names = dict(zip(sorted(spots, key=lambda k: spots[k]), "ABCDE"))     # letters in the order of time
    where = {k: (x, round(level(x), 2)) for k, x in spots.items()}
    fig = F.stimulus(F.graph("Real GDP and potential output of a country", "Year", "Real GDP ($ trillions)", (0, 10, 1), (0, 12, 2),
                             lines=[F.line("Real GDP", path), F.line("Potential output", [start, end], dashed=True)], legend=True,
                             points=[F.point(x, y, names[k]) for k, (x, y) in where.items()]))
    phase = lambda k: ("a peak: output stops rising and starts to fall" if k == "peak" else "a trough: output stops falling and starts to rise" if k == "trough" else
                       "in the middle of a recession, where output equals potential output" if where[k][0] in down else "in the middle of an expansion, where output equals potential output")
    pt, at = (lambda k: f"Point {names[k]}"), (lambda k: f"point {names[k]}")
    ks = list(spots)
    if d == "easy":
        want = rng.choice(["peak", "trough"])
        return _tell(rng, f"Which point is {'a peak' if want == 'peak' else 'a trough'} of the business cycle?", pt(want), [(pt(k), f"{pt(k)} is {phase(k)}.") for k in ks if k != want],
                    f"At {at(want)} real GDP stops {'rising and starts to fall' if want == 'peak' else 'falling and starts to rise'}.", fig)
    gap = {k: where[k][1] - trend(where[k][0]) for k in ks}
    say = lambda k: (f"At {at(k)} output is {'above' if gap[k] > 0.01 else 'below' if gap[k] < -0.01 else 'equal to'} potential output"
                     + (f", so {'there is no cyclical unemployment' if abs(gap[k]) < 0.01 else 'the gap is positive' if gap[k] > 0 else 'the gap is negative'}."))
    want, stem = rng.choice([("trough", "At which point is cyclical unemployment the highest?"), ("peak", "At which point is unemployment below its natural rate?"),
                             ("trough", "At which point does the economy have a negative output gap?"), ("peak", "At which point does the economy have a positive output gap?")])
    return _tell(rng, stem, pt(want), [(pt(k), say(k)) for k in ks if k != want],
                 f"{say(want)[:-1]}: firms {'have laid off workers who would have jobs in normal times' if want == 'trough' else 'are producing more than they can keep up, with fewer people out of work than usual'}.", fig)


def _phase(rng, path, start, end, xs, kinds, level):
    """tm_cycle, hard: which way output is moving and where it stands, read off the graph together."""
    spots = {}                                              # (rising, above potential): half a year from a turn
    for x, kind in zip(xs, kinds):
        for step in (-0.5, 0.5):
            spots.setdefault((kind == "peak" and step < 0 or kind == "trough" and step > 0, kind == "peak"), []).append(x + step)
    at = {k: rng.choice(v) for k, v in spots.items()}
    at["turn"] = rng.choice(xs)
    order = sorted(at.values())
    if any(b - a < 1 for a, b in zip(order, order[1:])) or not 0 < order[0] < order[-1] < 10:
        raise Degenerate("the names of the points would touch")
    name = dict(zip(order, "ABCDE"))
    fig = F.stimulus(F.graph("Real GDP and potential output of a country", "Year", "Real GDP ($ trillions)", (0, 10, 1), (0, 12, 2),
                             lines=[F.line("Real GDP", path), F.line("Potential output", [start, end], dashed=True)], legend=True,
                             points=[F.point(x, round(level(x), 2), name[x]) for x in order]))
    ask_for = lambda up, high: f"At which point is unemployment {'falling' if up else 'rising'} {'and already' if up == high else 'but still'} {'below' if high else 'above'} its natural rate?"
    def note(k):
        if k == "turn":
            kind = kinds[xs.index(at[k])]
            return f"Point {name[at[k]]} is a {kind}: output has stopped {'rising' if kind == 'peak' else 'falling'} and is about to {'fall' if kind == 'peak' else 'rise'}."
        up, high = k
        return f"At point {name[at[k]]} output is {'rising' if up else 'falling'}, so unemployment is {'falling' if up else 'rising'}. Output is {'above' if high else 'below'} potential output, so unemployment is {'below' if high else 'above'} its natural rate."
    want = rng.choice([k for k in at if k != "turn"])
    return _tell(rng, ask_for(*want), f"Point {name[at[want]]}", [(f"Point {name[at[k]]}", note(k)) for k in at if k != want], note(want), fig)


# ------------------------------------------------------------------- Unit 3

_AD = {UP: ["Households expect better times and spend more", "Firms expect higher profits and buy more equipment", "The government builds more highways",
            "Incomes rise in the countries that buy this country's exports", "The government cuts income taxes"],
       DOWN: ["Households fear for their jobs and spend less", "Firms expect lower profits and put off buying equipment", "The government cancels planned highways",
              "Incomes fall in the countries that buy this country's exports", "The government raises income taxes"]}
_AS = {UP: ["The world price of oil falls", "A fall in expected inflation holds down new wage contracts", "The wages that firms pay fall", "The price of imported parts falls"],
       DOWN: ["The world price of oil jumps", "A rise in expected inflation pushes up new wage contracts", "The wages that firms pay rise", "The price of imported parts jumps"]}


@patient
def tm_adas_shift(rng, d):
    """3.6 (MOD-2.H): a shock on the AD-AS graph: the new equilibrium, its cause, two shocks."""
    y, p = rng.choice([300, 400]), rng.choice([80, 100, 120])
    ad = lambda k=0: _seg(p + 0.2 * (y + k), -0.2, 700, 200)
    sr = lambda k=0: _seg(p - 0.2 * (y + k), 0.2, 700, 200)
    if p - 0.2 * (y + 200) < 0 and d == "hard":
        raise Degenerate
    axes = ("Real GDP ($ billions)", "Price level", 700, 200)
    pic = lambda lines: graph("Aggregate demand and aggregate supply", *axes, lines, x_step=100, y_step=20)
    demand, way = rng.random() < 0.5, rng.choice([UP, DOWN])
    move = 200 * way
    y2, p2 = y + move / 2, p + (20 * way if demand else -20 * way)
    if not demand and p - 0.2 * (y + move) < 0:
        raise Degenerate
    lines = [("AD1", ad()), ("AD2", ad(move), {"dashed": True}), ("SRAS", sr())] if demand else [("AD", ad()), ("SRAS1", sr()), ("SRAS2", sr(move), {"dashed": True})]
    name = "Aggregate demand" if demand else "Short-run aggregate supply"
    pair = lambda q, y_: f"A price level of {q:g} and real GDP of ${y_:g} billion"
    if d == "easy":
        old = "AD1 crosses SRAS" if demand else "AD crosses SRAS1"
        fixed = "SRAS" if demand else "AD"
        return _tell(rng, f"{name} shifts from {'AD1 to AD2' if demand else 'SRAS1 to SRAS2'}. What is the new short-run equilibrium?", pair(p2, y2),
                    [(pair(p, y), f"That is where {old}: the equilibrium before the shift."),
                     (pair(p, y + move), f"Output does not change by the whole shift, because the price level changes too. Follow the new curve to {fixed}."),
                     (pair(2 * p - p2, y2), f"The output is right, but the crossing is at a price level of {p2:g}."),
                     (pair(p2, 2 * y - y2), f"The price level is right, but the crossing is at real GDP of ${y2:g} billion."),
                     (pair(p2, y), f"The price level is right, but real GDP moves from ${y:g} billion as well.")],
                    f"{'AD2 crosses SRAS' if demand else 'AD crosses SRAS2'} at a price level of {p2:g} and real GDP of ${y2:g} billion.", pic(lines))
    if d == "medium":
        cause = rng.choice((_AD if demand else _AS)[way])
        reverse = rng.choice((_AD if demand else _AS)[-way])
        other = rng.choice((_AS if demand else _AD)[way])
        other2 = rng.choice((_AS if demand else _AD)[-way])
        say = lambda c, u: f"{c}, and unemployment {u}"
        u, v = ("falls", "rises") if way == UP else ("rises", "falls")
        side = f"That event moves {'short-run aggregate supply' if demand else 'aggregate demand'}, and here {'AD' if demand else 'SRAS'} has moved."
        return _tell(rng, f"Which event would cause the shift from {'AD1 to AD2' if demand else 'SRAS1 to SRAS2'}, and what happens to unemployment in the short run?", say(cause, u),
                    [(say(cause, v), f"Real GDP {'rises' if way == UP else 'falls'}, so firms need {'more' if way == UP else 'fewer'} workers."),
                     (say(reverse, u), f"That would move the curve to the {'left' if way == UP else 'right'}."),
                     (say(other, u), side), (say(other2, v), side)],
                    f"The curve moves to the {'right' if way == UP else 'left'}, so real GDP goes from ${y:g} to ${y2:g} billion and unemployment {u}.", pic(lines))
    # hard: both curves have moved, by the same distance
    w2 = rng.choice([UP, DOWN])
    m1, m2 = 200 * way, 200 * w2
    y3, p3 = y + (m1 + m2) / 2, p + 0.1 * (m1 - m2)
    if p - 0.2 * (y + m2) < 0 or not 100 <= y3 <= 600 or not 40 <= p3 <= 180:
        raise Degenerate
    stim = pic([("AD1", ad()), ("AD2", ad(m1), {"dashed": True}), ("SRAS1", sr()), ("SRAS2", sr(m2), {"dashed": True})])
    c1, c2 = rng.choice(_AD[way]), rng.choice(_AS[w2])
    same = way == w2
    result = (f"Real GDP {'rises' if way == UP else 'falls'} to ${y3:g} billion and the price level stays at {p:g}" if same else
              f"The price level {'rises' if way == UP else 'falls'} to {p3:g} and real GDP stays at ${y:g} billion")
    only = lambda yy, pp: f"Real GDP {'rises' if yy > y else 'falls'} to ${yy:g} billion and the price level {'rises' if pp > p else 'falls'} to {pp:g}"
    low = lambda t: t[0].lower() + t[1:]
    wrong = [(only(y + m1 / 2, p + 0.1 * m1), "That is where AD2 crosses SRAS1. Aggregate supply has moved too."),
             (only(y + m2 / 2, p - 0.1 * m2), "That is where AD1 crosses SRAS2. Aggregate demand has moved too."),
             ((f"The price level {'rises' if way == UP else 'falls'} to {p + 0.2 * m1:g} and real GDP stays at ${y:g} billion",
               "Both shifts push output the same way and the price level opposite ways, so it is output that changes.") if same else
              (f"Real GDP {'rises' if way == UP else 'falls'} to ${y + m1:g} billion and the price level stays at {p:g}",
               "Both shifts push the price level the same way and output opposite ways, so it is the price level that changes.")),
             (f"Real GDP stays at ${y:g} billion and the price level stays at {p:g}", "The two shifts cancel for only one of the two. Find where AD2 crosses SRAS2.")]
    return _tell(rng, f"{c1}. At the same time, {low(c2)}. The curves move from AD1 to AD2 and from SRAS1 to SRAS2. What is the result in the short run?", result, wrong,
                f"AD2 crosses SRAS2 at real GDP of ${y3:g} billion and a price level of {p3:g}. The two shocks work together on {'output' if same else 'the price level'} and against each "
                f"other on {'the price level' if same else 'output'}.", stim)


# ------------------------------------------------------------------- Unit 4

@patient
def tm_money(rng, d):
    """4.3 (MEA-3.C): the monetary base, M1 and M2 from their parts. Savings deposits count in M1,
    as the Federal Reserve has counted them since 2020; the question says so."""
    cur, chk, sav, cds, mmf = (rng.choice(r) for r in ((100, 150, 200, 250), (300, 400, 500, 600), (500, 700, 800, 900), (50, 150, 350), (120, 240, 420)))
    res = rng.choice([80, 180, 220, 280])
    parts = {"cur": cur, "chk": chk, "sav": sav, "cds": cds, "mmf": mmf, "res": res}
    if d == "hard":                                         # reserves that make the money multiplier come out even
        fits = [r for r in range(40, 400, 10) if (cur + chk + sav) * 2 % (cur + r) == 0]
        if not fits:
            raise Degenerate
        res = parts["res"] = rng.choice(fits)
    if len(set(parts.values())) < 6:
        raise Degenerate
    base, m1 = cur + res, cur + chk + sav
    m2 = m1 + cds + mmf
    stim = table("Money and bank reserves in a country ($ billions). Savings deposits can be moved to a checking account at any time and count in M1.",
                 ["Item", "Amount"], [["Currency in circulation", cur], ["Checkable deposits", chk], ["Savings deposits", sav], ["Small time deposits", cds],
                                      ["Money market funds", mmf], ["Bank reserves", res]])
    b = lambda v: f"${v:,} billion"
    if d == "easy":
        return _tell(rng, "How large is the monetary base?", b(base),
                    [(b(cur + chk), "Checkable deposits are part of M1, not of the monetary base."), (b(res), "Add the currency that the public holds."),
                     (b(cur), "Add the reserves that banks hold."), (b(m1), "That is M1. The monetary base is currency plus reserves."),
                     (b(chk + res), "The base counts currency and reserves. Deposits are created by banks."), (b(base + chk), "Leave the deposits out: they are part of M1, and banks create them."),
                     (b(abs(cur - res)), "Add the two parts of the base; do not subtract them.")],
                    f"Monetary base = currency in circulation + bank reserves = {cur} + {res} = {b(base)}.", stim)
    if d == "medium":
        which = rng.choice(["M1", "M2"])
        if which == "M1":
            wrong = [(b(m2), "That is M2. It adds small time deposits and money market funds."), (b(cur + chk), "Savings deposits count in M1 here, as the note above the table says."),
                     (b(m1 + res), "Bank reserves are not money that the public can spend, so M1 leaves them out."), (b(base), "That is the monetary base."),
                     (b(chk + sav), "Add the currency in circulation."), (b(m1 + cds), "Time deposits are locked in for a term, so they count in M2 only."),
                     (b(cur + sav), "Add the checkable deposits as well."), (b(m1 + mmf), "Money market funds count in M2, not in M1.")]
        else:
            wrong = [(b(m1), "That is M1. M2 adds small time deposits and money market funds."), (b(m2 + res), "Bank reserves are not money that the public can spend, so M2 leaves them out."),
                     (b(m2 - mmf), "Add the money market funds as well."), (b(cds + mmf), "M2 includes everything in M1."), (b(m2 - cds), "Add the small time deposits as well."),
                     (b(m2 - cur), "Add the currency in circulation."), (b(m2 + m1), "Everything in M1 is already in the list. Count it once."), (b(m2 + cur), "The currency is already part of M1. Count it once."),
                     (b(m2 + base), "The monetary base is not added: its currency is in M1 already, and reserves are not held by the public.")]
        return _tell(rng, f"How large is {which}?", b(m1 if which == "M1" else m2), wrong,
                    f"M1 = {cur} + {chk} + {sav} = {b(m1)}." + ("" if which == "M1" else f" M2 = M1 + small time deposits + money market funds = {m1:,} + {cds} + {mmf} = {b(m2)}."), stim)
    mult = m1 / base
    return _tell(rng, "Measure the money supply by M1. How large is the money multiplier?", f"{mult:g}",
                [(one(m1 / res), "Divide by the whole monetary base: currency in circulation is part of it."), (one(m2 / base), "That uses M2 as the money supply."),
                 (one(base / m1), "Divide the money supply by the monetary base, not the reverse."), (one((cur + chk) / base), "Savings deposits count in M1 here, as the note above the table says."),
                 (one((chk + sav) / res), "That compares deposits with reserves. The money multiplier is the money supply ÷ the monetary base."), (one(m2 / res), "Use M1 for the money supply and the whole monetary base below it.")],
                f"Money multiplier = money supply ÷ monetary base = {m1:,} ÷ {base} = {mult:g}.", stim)


@patient
def tm_ledger(rng, d):
    """4.4 (POL-2.A.1) and 4.6 (POL-1.D.3): how a transaction changes a bank's balance sheet."""
    rr = rng.choice([10, 20])
    dep = rng.choice([200, 300, 400, 500, 600, 800])
    req = dep * rr // 100
    exc = rng.choice([0, 10, 20])
    res = req + exc
    x = rng.choice([v for v in (10, 20, 30, 40) if v < res])
    sec = rng.choice([60, 80, 100])
    loans = dep + 40 - res - sec
    if loans < 40:
        raise Degenerate
    stim = table(f"Balance sheet of River Bank ($ millions). The reserve requirement is {rr}%.", ["Assets", "$", "Liabilities", "$"],
                 [["Reserves", res, "Deposits", dep], ["Loans", loans, "Equity", 40], ["Bonds", sec, "", ""]])
    say = lambda r, w: f"Reserves are ${r} million and deposits are ${w} million"
    if d == "easy":
        out = rng.random() < 0.5
        s = -1 if out else 1
        return _tell(rng, f"Customers {'withdraw' if out else 'deposit'} ${x} million in cash. What does the balance sheet show right after that?", say(res + s * x, dep + s * x),
                    [(say(res, dep + s * x), f"Cash {'leaves' if out else 'enters'} the vault, and vault cash is part of reserves."),
                     (say(res + s * x, dep), f"The bank now owes its customers ${x} million {'less' if out else 'more'}, so deposits change too."),
                     (say(res - s * x, dep + s * x), f"The cash goes {'out of' if out else 'into'} the bank, so reserves {'fall' if out else 'rise'}."),
                     (say(res + s * x * rr // 100, dep + s * x), f"All of the cash is part of reserves. The {rr}% is what the bank is required to keep.")],
                    f"Both sides change by ${x} million: reserves go from {res} to {res + s * x} and deposits from {dep} to {dep + s * x}.", stim)
    if d == "medium":
        buys = rng.random() < 0.5
        s = 1 if buys else -1
        say3 = lambda r, w, k: f"Reserves are ${r} million, bonds ${w} million and deposits ${k} million"
        return _tell(rng, f"The central bank {'buys' if buys else 'sells'} ${x} million of bonds {'from' if buys else 'to'} River Bank and {'pays' if buys else 'is paid'} with reserves. What does the balance sheet show right after that?",
                    say3(res + s * x, sec - s * x, dep),
                    [(say3(res - s * x, sec + s * x, dep), f"The central bank {'buys' if buys else 'sells'}, so the bank {'gives up' if buys else 'receives'} bonds and {'receives' if buys else 'gives up'} reserves."),
                     (say3(res + s * x, sec, dep + s * x), "No customer has put in or taken out money, so deposits stay the same. The bonds change hands."),
                     (say3(res + s * x, sec - s * x, dep + s * x), "The trade is right, but no customer has put in or taken out money, so deposits stay the same."),
                     (say3(res, sec - s * x, dep - s * x), f"The bank is {'paid for the bonds' if buys else 'the one that pays'}, and the payment changes its reserves.")],
                    f"The bank swaps one asset for another: reserves go from {res} to {res + s * x} and bonds from {sec} to {sec - s * x}. Its deposits have not changed.", stim)
    after_r, after_d = res - x, dep - x
    need = after_d * rr / 100
    if need != int(need):
        raise Degenerate
    need = int(need)
    over = after_r - need
    if over == 0:
        raise Degenerate
    say2 = lambda v: f"It holds ${abs(v)} million {'more' if v > 0 else 'less'} than it must" if v else "It holds exactly as much as it must"
    return _tell(rng, f"Customers withdraw ${x} million in cash. How do the bank's reserves then compare with what it is required to hold?", say2(over),
                [(say2(-over), f"It has ${after_r} million in reserves and must hold ${need} million."),
                 (say2(after_r - req), f"The requirement falls too: it is {rr}% of the ${after_d} million of deposits that are left."),
                 (say2(exc - x), f"The deposits that left had ${x * rr // 100} million of required reserves behind them. That amount is no longer needed."),
                 (say2(exc), "Compare reserves and deposits after the withdrawal, not before."),
                 (say2(over + x), f"The cash that customers took out was part of the bank's reserves."), (say2(over - 10), f"It has ${after_r} million in reserves and must hold ${need} million.")],
                f"Reserves are now {res} − {x} = ${after_r} million. The requirement is {rr}% × {after_d} = ${need} million. {'The bank has to borrow or call in loans.' if over < 0 else 'The rest is excess reserves.'}", stim)


@patient
def tm_saving(rng, d):
    """4.7 (MKT-4.B): private, public and national saving, and investment in an open economy."""
    y, c, g = rng.choice([800, 900, 1000, 1200, 2000]), rng.choice([500, 600, 700, 1300]), rng.choice([150, 200, 250])
    t = g + rng.choice([-60, -50, -40, -30, 20, 30, 40])
    flow = rng.choice([-40, -20, 20, 30, 50, 80])
    prv, pub = y - t - c, t - g
    nat = prv + pub
    if not 40 <= prv <= 400 or nat <= 40 or nat + flow <= 20:
        raise Degenerate
    rows = [["Total income (GDP)", f"{y:,}"], ["Consumption", f"{c:,}"], ["Taxes less transfers", t], ["Government purchases", g]]
    if d == "hard":
        rows.append(["Net capital inflow", f"{'−' if flow < 0 else ''}{abs(flow)}"])
    stim = table("A country's accounts for one year ($ billions)", ["Item", "Amount"], rows)
    if d == "easy":
        return _tell(rng, "How much do households save (private saving)?", bn(prv),
                    [(bn(y - c), "Households pay taxes before they save. Take those off as well."), (bn(y - t), "That is income after taxes. Take off consumption too."),
                     (bn(nat), "That is national saving. Private saving takes off taxes, not government purchases."), (bn(pub), "That is public saving: taxes less government purchases."),
                     (bn(y - c - t - g), "Government purchases are not paid by households a second time. Taxes already cover what households give up."),
                     (bn(y - c + t), "Taxes come out of income. Take them off; do not add them."), (bn(-prv), "Take taxes and consumption away from income, not the reverse.")],
                    f"Private saving = income − net taxes − consumption = {y:,} − {t} − {c:,} = {bn(prv)}.", stim)
    if d == "medium":
        return _tell(rng, "How large is national saving?", bn(nat),
                    [(bn(prv), f"That is private saving. Add public saving, which is {bn(pub)}."), (bn(prv - pub), f"Public saving is taxes less government purchases, {bn(pub)}. Add it; do not subtract it."),
                     (bn(pub), "That is public saving alone. Add private saving."), (bn(y - c), "Take off government purchases as well."),
                     (bn(y - c - t), "That takes off taxes. For the nation as a whole, take off what the government buys."), (bn(nat + pub), "That counts public saving twice."),
                     (bn(y - g), "Take off consumption as well."), (bn(y - t), "That is income after taxes. Take off consumption, and count public saving."), (bn(y - c - g - t), "Taxes move income from households to the government. For the nation as a whole they are not taken off.")],
                    f"Private saving is {y:,} − {t} − {c:,} = {prv}, and public saving is {t} − {g} = {sgn(pub)}. Together: {bn(nat)}, which is also {y:,} − {c:,} − {g}.", stim)
    return _tell(rng, "How much can this country invest?", bn(nat + flow),
                [(bn(nat), "That is national saving. In an open economy foreign funds are added, or home funds leave."), (bn(nat - flow), "A net inflow adds to the funds for investment, and a net outflow takes from them."),
                 (bn(prv + flow), "Public saving counts too: national saving is private plus public saving."), (bn(abs(flow)), "That is only the part that crosses the border. Add national saving."),
                 (bn(prv), "That is private saving alone. Add public saving and the net capital inflow."), (bn(y - c + flow), "Government purchases use up part of the nation's income. Take them off."), (bn(pub + flow), "That leaves out private saving."),
                 (bn(prv - pub + flow), "Public saving is taxes less government purchases. Add it; do not subtract it."), (bn(y - g + flow), "Take off consumption as well."), (bn(nat + 2 * flow), "Count the flow across the border once.")],
                f"National saving = {y:,} − {c:,} − {g} = {nat}. Investment = national saving + net capital inflow = {nat} {'+' if flow > 0 else '−'} {abs(flow)} = {bn(nat + flow)}.", stim)


# ------------------------------------------------------------------- Unit 5

_FISCAL = {UP: ["cuts income taxes", "raises its purchases of goods and services", "sends larger benefit payments to households"],
           DOWN: ["raises income taxes", "cuts its purchases of goods and services", "cuts benefit payments to households"]}
_BANK = {UP: ["lowers the interest rate it pays on reserves", "lowers its administered interest rates"],
         DOWN: ["raises the interest rate it pays on reserves", "raises its administered interest rates"]}


@patient
def tm_policy_mix(rng, d):
    """5.1 (POL-1.F): fiscal and monetary policy together. Fiscal expansion raises output and, through
    borrowing, interest rates; monetary expansion raises output and lowers interest rates."""
    f, m = rng.choice([UP, DOWN]), rng.choice([UP, DOWN])
    fiscal, bank = rng.choice(_FISCAL[f]), rng.choice(_BANK[m])
    if d == "easy":
        gap = rng.choice([UP, DOWN])                          # UP: a recessionary gap, so spending has to rise
        combo = lambda a, b: f"The government {rng.choice(_FISCAL[a])}, and the central bank {rng.choice(_BANK[b])}"
        kind = "recessionary" if gap == UP else "inflationary"
        right = combo(gap, gap)
        note = {(-gap, gap): "The two policies pull aggregate demand in opposite directions: the government's action works against the central bank's.",
                (gap, -gap): "The two policies pull aggregate demand in opposite directions: the central bank's action works against the government's.",
                (-gap, -gap): f"Both policies move aggregate demand to the {'left' if gap == UP else 'right'}, which widens the gap."}
        wrong = [(combo(*k), v) for k, v in note.items()]
        a = rng.choice([k for k in note])
        again = next((c for c in (combo(*a) for _ in range(20)) if c not in {w for w, _ in wrong}), None)
        if again is None:
            raise Degenerate
        return _tell(rng, f"A country has {'a' if gap == UP else 'an'} {kind} gap. In which case do fiscal and monetary policy work together to close it?", right, [*wrong, (again, note[a])],
                    f"Closing {'a' if gap == UP else 'an'} {kind} gap takes a {'rise' if gap == UP else 'fall'} in aggregate demand, and both of these actions bring one.")
    say = lambda out, rate: f"Real GDP {out}, and interest rates {rate}"
    outs = {UP: "rises", DOWN: "falls", 0: "could rise or fall"}
    rates = {UP: "rise", DOWN: "fall", 0: "could rise or fall"}
    out, rate = (f if f == m else 0), (f if f != m else 0)     # rates: fiscal expansion up, monetary expansion down
    told = f"In the same month the government {fiscal}, and the central bank {bank}."
    borrow = f"The government borrows {'more' if f == UP else 'less'}, which {'raises' if f == UP else 'lowers'} interest rates"
    does = f"the central bank's action {'lowers' if m == UP else 'raises'} them"
    if d == "medium":
        right = say(outs[out], rates[rate])
        why_out = (f"Both actions {'raise' if f == UP else 'lower'} aggregate demand." if out else "One action raises aggregate demand and the other lowers it.")
        why_rate = f"{borrow}, and {does}."
        pool = [(o, r) for o in (UP, DOWN, 0) for r in (UP, DOWN, 0) if (o, r) != (out, rate) and not (o == 0 and r == 0)]
        near = [k for k in pool if (k[0] == out) != (k[1] == rate)]
        far = [k for k in pool if k[0] != out and k[1] != rate]
        rng.shuffle(near)
        rng.shuffle(far)
        n = lambda o, r: (f"The part on interest rates is right. {why_out}" if r == rate else f"The part on real GDP is right. {why_rate}" if o == out else f"{why_out} {why_rate}")
        return _tell(rng, f"{told} What can be said about the short run?", right, [(say(outs[o], rates[r]), n(o, r)) for o, r in near[:2] + far[:2]],
                    f"{why_out} {why_rate} {'So the result for interest rates depends on which action is stronger.' if out else 'So the result for real GDP depends on which action is stronger.'}")
    # hard: choose the mix for a goal
    want_out, want_rate = rng.choice([(UP, "without a rise in interest rates"), (DOWN, "without a rise in interest rates"),
                                      (UP, "without a fall in interest rates"), (DOWN, "without a fall in interest rates")])
    low = "rise" in want_rate                                  # the goal: interest rates must not rise
    # the bank must move rates the way the goal allows
    if low:
        right_m, right_f = (UP, None) if want_out == UP else (None, DOWN)
    else:
        right_m, right_f = (None, UP) if want_out == UP else (DOWN, None)
    act_f = lambda s: f"The government {rng.choice(_FISCAL[s])}, and the central bank takes no action"
    act_m = lambda s: f"The central bank {rng.choice(_BANK[s])}, and the government takes no action"
    goal = f"A government wants aggregate demand to {'rise' if want_out == UP else 'fall'} {want_rate}."
    effect_f = {UP: "Fiscal expansion raises aggregate demand, and the extra borrowing raises interest rates.", DOWN: "Fiscal contraction lowers aggregate demand, and with less borrowing interest rates fall."}
    effect_m = {UP: "Monetary expansion works by lowering interest rates, which raises aggregate demand.", DOWN: "Monetary contraction works by raising interest rates, which lowers aggregate demand."}
    options = [(act_f(UP), effect_f[UP]), (act_f(DOWN), effect_f[DOWN]), (act_m(UP), effect_m[UP]), (act_m(DOWN), effect_m[DOWN])]
    idx = {("f", UP): 0, ("f", DOWN): 1, ("m", UP): 2, ("m", DOWN): 3}[("m", right_m) if right_m else ("f", right_f)]
    clash = (f"The government {rng.choice(_FISCAL[-want_out])}, and the central bank {rng.choice(_BANK[-want_out])}",
             f"Both actions make aggregate demand {'fall' if want_out == UP else 'rise'}.")
    right, why = options.pop(idx)
    return _tell(rng, f"{goal} Which policy would do that in the short run?", right, [*options, clash], why)


@patient
def tm_budget(rng, d):
    """5.4 (POL-3.B): the budget balance, the debt it adds to, and the interest on the debt."""
    debt = rng.choice([500, 800, 1000, 1200, 2000])
    rows, g, tr = [], rng.choice([200, 250, 300, 350]), rng.choice([100, 150, 200])
    for _ in range(3):
        rows.append((g + tr + rng.choice([-80, -60, -50, -40, -20, 20, 40]), g, tr))
        g, tr = g + rng.choice([-10, 10, 20]), tr + rng.choice([0, 5, 10])
    bal = [t - g - tr for t, g, tr in rows]
    if sum(bal) >= 0 or len(set(bal)) < 3 or len({b > 0 for b in bal}) < 2:
        raise Degenerate
    stim = table("A government's budget ($ billions)", ["Year", "Taxes", "Purchases", "Transfers"], [[i + 1, *r] for i, r in enumerate(rows)])
    i = rng.randrange(3)
    t, g, tr = rows[i]
    word = lambda v: f"a {'surplus' if v > 0 else 'deficit'} of ${abs(v)} billion"
    if d == "easy":
        opts = [(word(-bal[i]), f"Taxes of ${t} billion are {'more' if bal[i] > 0 else 'less'} than the ${g + tr} billion paid out."), (word(t - g), "Transfer payments are spending too. Take them off as well."),
                (word(t - tr), "Purchases are spending too. Take them off as well."), (word(t - g + tr) if t - g + tr else word(g), "Transfer payments are paid out by the government, so they are taken off, not added."),
                (word(-(t - g)), "Transfer payments are spending too, and spending is taken away from taxes.")]
        return _tell(rng, f"What was the government's budget balance in Year {i + 1}?", word(bal[i]), opts,
                     f"Taxes − purchases − transfers = {t} − {g} − {tr} = {sgn(bal[i])}: {word(bal[i])}.", stim)
    end = debt - sum(bal)
    if d == "medium":
        return _tell(rng, f"The national debt was ${debt:,} billion when Year 1 began. How large was it at the end of Year 3?", bn(end),
                     [(bn(debt + sum(bal)), "A deficit adds to the debt, and a surplus lowers it, not the other way round."), (bn(-sum(bal)), "That is what the three years added. The old debt is still owed."),
                      (bn(debt), "That was the debt when the three years began. The balances since then have changed it."), (bn(debt + sum(abs(b) for b in bal)), "A surplus pays back part of the debt; it does not add to it."),
                      (bn(debt - bal[2]), "That counts Year 3 alone. All three years change the debt."), (bn(debt + sum(-b for b in bal if b < 0)), "That leaves out the surplus, which paid back part of the debt."),
                      (bn(debt + sum(g_ + tr_ for _, g_, tr_ in rows)), "Only the part of spending that taxes did not cover was borrowed."), (bn(end - sum(bal)), "That adds what the three years borrowed twice.")],
                     f"The balances were {sgn(bal[0])}, {sgn(bal[1])} and {sgn(bal[2])}, which add to {sgn(sum(bal))}. So the debt went from ${debt:,} billion to {debt:,} + {-sum(bal)} = {bn(end)}.", stim)
    r = rng.choice([2, 4, 5])
    cost = end * r / 100
    if cost != int(cost):
        raise Degenerate
    cost = int(cost)
    nxt = rng.choice([v for v in (-60, -40, -20, 20) if v - cost < 0])
    return _tell(rng, f"The national debt was {bn(end)} at the end of Year 3, and the interest rate on it is {r}%. In Year 4, before any interest is paid, the budget has {word(nxt)}. How large is the debt at the end of Year 4?",
                 bn(end - nxt + cost),
                 [(bn(end - nxt), f"The government must also pay {r}% interest on its debt, {bn(cost)}."), (bn(end + cost), f"That adds the interest and leaves out the {word(nxt)[2:]}."),
                  (bn(end + nxt + cost), f"A {'surplus' if nxt > 0 else 'deficit'} {'lowers' if nxt > 0 else 'adds to'} the debt."), (bn(end - nxt - cost), "Interest is a cost to the government, so it adds to the debt."),
                  (bn(end - nxt + 2 * cost), "The interest is added once."), (bn(end - nxt + 3 * cost), "The interest is for Year 4 alone, not for each of the three years in the table."),
                  (bn(end - nxt + 10 * cost), f"{r}% of {end:,} is {cost}: check the decimal point."), (bn(end + cost + 2 * abs(nxt)), f"The {word(nxt)[2:]} counts once" + (", and it lowers the debt." if nxt > 0 else ".")),
                  (bn(end), "The debt stays the same only if the budget is balanced after interest.")],
                 f"Interest = {r}% × {end:,} = {cost}. New debt = {end:,} {'−' if nxt > 0 else '+'} {abs(nxt)} + {cost} = {bn(end - nxt + cost)}.", stim)


@patient
def tm_growth(rng, d):
    """5.6 (MEA-2.B): real GDP per person and its growth."""
    names = rng.sample(["Arda", "Belmar", "Corin", "Dovany", "Elsk", "Farrow"], 2)
    pop1 = [rng.choice([10, 20, 25, 40, 50]) for _ in names]
    popg = rng.sample([0, 2, 4, 5, 10, 20, 25], 2)
    perg = rng.sample([-5, 0, 2, 4, 5, 10, 12, 20, 25], 2)
    per1 = [rng.choice([10, 15, 20, 25, 30, 40]) for _ in names]          # thousands of dollars a person
    pop2 = [p * (100 + g) / 100 for p, g in zip(pop1, popg)]
    gdp1 = [p * y for p, y in zip(pop1, per1)]
    gdp2 = [p * y * (100 + g) / 100 for p, y, g in zip(pop2, per1, perg)]
    if any(v != int(v) for v in pop2 + gdp2):
        raise Degenerate
    pop2, gdp2 = [int(v) for v in pop2], [int(v) for v in gdp2]
    tot = [round(100 * (b - a) / a, 1) for a, b in zip(gdp1, gdp2)]
    k = rng.randrange(2)
    dollars = lambda v: f"${round(v):,}"
    if d == "easy":
        stim = table(f"{names[k]}: real GDP and population", ["", "Year 1", "Year 11"], [["GDP ($ billions)", f"{gdp1[k]:,}", f"{gdp2[k]:,}"], ["People (millions)", pop1[k], pop2[k]]])
        a, b = per1[k] * 1000, gdp2[k] / pop2[k] * 1000
        if a == b:
            raise Degenerate
        return _tell(rng, "What was real GDP per person in Year 11?", dollars(b),
                     [(dollars(a), "That is Year 1."), (dollars(gdp1[k] / pop2[k] * 1000), "Use the real GDP of Year 11 too."), (dollars(gdp2[k] / pop1[k] * 1000), "Use the population of Year 11 too."),
                      (dollars(b * 1000), "A billion is 1,000 million. Divide $ billions by millions of people and multiply by 1,000."),
                      (dollars(b / 1000), "That is in thousands of dollars. Multiply by 1,000."), (dollars((gdp1[k] + gdp2[k]) / pop2[k] * 1000), "That adds the output of two years. Year 11 alone is asked for."),
                      (dollars((gdp1[k] + gdp2[k]) / (pop1[k] + pop2[k]) * 1000), "That is an average of the two years. Year 11 alone is asked for.")],
                     f"${gdp2[k]:,} billion ÷ {pop2[k]} million people = {dollars(b)} a person.", stim)
    if d == "medium":
        g = perg[k]
        stim = table(f"{names[k]}: real GDP and population", ["", "Year 1", "Year 11"], [["GDP ($ billions)", f"{gdp1[k]:,}", f"{gdp2[k]:,}"], ["People (millions)", pop1[k], pop2[k]]])
        if popg[k] == 0 or g == 0:
            raise Degenerate
        a, b = per1[k] * 1000, gdp2[k] / pop2[k] * 1000
        say = lambda v: f"It {'grew' if v > 0 else 'fell'} by {one(abs(v))}%"
        return _tell(rng, "By how much did real GDP per person change over the ten years?", say(g),
                     [(say(tot[k]) if tot[k] else "It did not change", "That is the change in total real GDP. The population changed as well."),
                      (say(popg[k]), "That is the growth of the population."), (say(tot[k] + popg[k]), "More people means less output for each one. Do not add the growth of the population."),
                      (say(-g), f"Real GDP per person went from {dollars(a)} to {dollars(b)}."), (say(g / 10), "That is the change for one year on average. The question asks about all ten.")],
                     f"Year 1: ${gdp1[k]:,} billion ÷ {pop1[k]} million people = {dollars(a)} a person. Year 11: ${gdp2[k]:,} billion ÷ {pop2[k]} million people = {dollars(b)}. That is {'up' if g > 0 else 'down'} {abs(g)}%.", stim, rank=False)
    stim = table("Real GDP ($ billions) and population (millions)", ["Country", "Year 1", "Year 11"],
                 [[f"{names[0]}: GDP", f"{gdp1[0]:,}", f"{gdp2[0]:,}"], [f"{names[0]}: people", pop1[0], pop2[0]], [f"{names[1]}: GDP", f"{gdp1[1]:,}", f"{gdp2[1]:,}"], [f"{names[1]}: people", pop1[1], pop2[1]]])
    if abs(perg[0] - perg[1]) < 2 or tot[0] == tot[1] or (perg[0] > perg[1]) == (tot[0] > tot[1]):
        raise Degenerate                                       # the country whose total grew faster is not the one whose people gained more
    w, l = (0, 1) if perg[0] > perg[1] else (1, 0)
    if popg[w] == 0:
        raise Degenerate("with the same population the total says as much as the figure per person")
    say = lambda i, why: f"{names[i]}, {why}"
    did = lambda v: "rose by " + one(v) + "%" if v > 0 else "fell by " + one(-v) + "%" if v < 0 else "did not change"
    return _tell(rng, "In which country did the standard of living improve more, measured by real GDP per person?", say(w, f"where real GDP per person {did(perg[w])}"),
                 [(say(l, f"where real GDP {did(tot[l])}"), f"Total real GDP there grew faster, but so did the population. Real GDP per person {did(perg[l])}."),
                  (say(l, f"where real GDP per person {did(perg[w])}"), f"Divide real GDP by population for each country. In {names[l]} it {did(perg[l])}."),
                  (say(w, f"where real GDP {did(tot[w])}"), "The country is right, but total real GDP does not show the standard of living. Divide by the number of people."),
                  (say(l, f"where the population {did(popg[l])}" if popg[l] else "where the population did not change"), "Growth in the number of people does not raise the output each one has.")],
                 f"Real GDP per person: {names[w]} {dollars(per1[w] * 1000)} to {dollars(gdp2[w] / pop2[w] * 1000)} ({did(perg[w])}); {names[l]} {dollars(per1[l] * 1000)} to {dollars(gdp2[l] / pop2[l] * 1000)} ({did(perg[l])}).", stim)


_APF = [[(0, 0), (20, 30), (40, 50), (60, 60), (80, 65)], [(0, 0), (20, 25), (40, 40), (60, 50), (80, 55)]]


@patient
def tm_production(rng, d):
    """5.6 (MEA-2.B.2 to B.5): the aggregate production function: along the curve or to a new one."""
    pts = rng.choice(_APF)
    up = rng.choice([1.2, 1.4]) if pts is _APF[0] else rng.choice([1.2, 1.4, 1.6])
    top = [(x, y * up) for x, y in pts]
    i = rng.choice([1, 2])
    j = i + 1
    A, B, C = pts[i], pts[j], top[i]
    if any(v != int(v) or int(v) % 5 for v in (C[1],)):
        raise Degenerate
    names = dict(zip("ABC", rng.sample(["K", "L", "M"], 3)))
    axes = ("Physical capital per worker ($ thousands)", "Real GDP per worker ($ thousands)", (0, 80, 20), (0, 100, 10))
    both = [F.line("APF1", pts, curve=True), F.line("APF2", top, curve=True, dashed=True)]
    alt = lambda cs: " ".join(f"{n} passes through " + ", ".join(f"({x:g}, {y:g})" for x, y in c) + "." for n, c in cs)
    end = " Horizontal axis: physical capital per worker, 0 to 80 thousand dollars. Vertical axis: real GDP per worker, 0 to 100 thousand dollars."
    if d in ("easy", "hard") and rng.random() < (1 if d == "easy" else 0.5):
        fig = F.stimulus(F.graph("An aggregate production function", *axes, lines=[F.line("APF", pts, curve=True)], alt=alt([("APF", pts)]) + end))
        a, b = rng.choice([(1, 2), (2, 3), (3, 4)])
        gain = pts[b][1] - pts[a][1]
        if d == "easy":
            return _tell(rng, f"Capital per worker rises from ${pts[a][0]} thousand to ${pts[b][0]} thousand, and nothing else changes. By how much does real GDP per worker rise?", f"${gain} thousand",
                         [(f"${pts[b][1]} thousand", "That is the new level of output per worker, not the rise."), (f"${pts[b][0] - pts[a][0]} thousand", "That is the rise in capital per worker, read on the horizontal axis."),
                          (f"${pts[a][1]} thousand", "That is output per worker before the change."), (f"${pts[1][1]} thousand", "That is what the first $20 thousand of capital adds. The curve gets flatter after that."),
                          (f"${pts[a][1] + pts[b][1]} thousand", "Subtract the two readings; do not add them.")],
                         f"The curve is at ${pts[b][1]} thousand above {pts[b][0]} and at ${pts[a][1]} thousand above {pts[a][0]}: a rise of {pts[b][1]} − {pts[a][1]} = ${gain} thousand.", fig)
        g1, g2 = pts[1][1] - pts[0][1], pts[4][1] - pts[3][1]
        dim, inc = "because added capital brings smaller and smaller gains", "because each machine is worth more beside others"
        return _tell(rng, "Country P has almost no capital per worker, and Country Q has $60 thousand. Each adds $20 thousand of capital per worker. Which gains more output per worker, and why?",
                     f"Country P gains ${g1} thousand and Country Q ${g2} thousand, {dim}",
                     [(f"Country Q gains ${g1} thousand and Country P ${g2} thousand, {inc}", "Read the curve again: it is steepest where there is little capital."),
                      (f"Country P gains ${g1} thousand and Country Q ${g2} thousand, because the curve shifts up in Country P", "The gains are right, but both countries move along the same curve."),
                      (f"Each country gains ${g1} thousand, because the added capital is the same", f"The same capital does not add the same output everywhere on the curve: Country Q gains only ${g2} thousand."),
                      (f"Country Q ends with ${pts[4][1]} thousand and Country P with ${g1} thousand, so Country Q gains more", f"Those are levels of output, not gains. Country Q had ${pts[3][1]} thousand before.")],
                     f"From 0 to 20 the curve rises by {g1}; from 60 to 80 it rises by {pts[4][1]} − {pts[3][1]} = {g2}. The curve flattens because capital has diminishing returns.", fig)
    fig = F.stimulus(F.graph("Aggregate production functions of one country at two times", *axes, lines=both, points=[F.point(*A, names["A"]), F.point(*B, names["B"]), F.point(*C, names["C"])],
                             alt=alt([("APF1", pts), ("APF2, dashed,", top)]) + f" Point {names['A']} is at ({A[0]}, {A[1]:g}) on APF1, point {names['B']} at ({B[0]}, {B[1]:g}) on APF1 and point {names['C']} at ({C[0]}, {C[1]:g}) on APF2." + end))
    along = ["Firms add machines, and the number of workers stays the same", "A high rate of saving pays for more factories and equipment for each worker"]
    shift = ["A new method lets workers make more with the same machines", "Better schooling makes workers more skilled, with the same machines"]
    left = f"so capital per worker falls: a move to the left along APF1, away from {names['B']}."
    if d == "medium":
        to_c = rng.random() < 0.5
        right = rng.choice(shift if to_c else along)
        l1, l2 = f"That raises capital per worker: a move along APF1, from {names['A']} to {names['B']}.", f"With the same capital per worker output rises, so the whole curve moves up, from {names['A']} to {names['C']}."
        wrong = [(rng.choice(along if to_c else shift), l1 if to_c else l2),
                 ("Many machines wear out and are not replaced", f"The same workers have fewer machines, {left}"),
                 ("The number of workers grows, and the stock of machines stays the same", f"More workers share the same machines, {left}"),
                 ("Prices double, and firms sell the same quantity of goods", "Only nominal GDP rises. The graph shows real GDP per worker.")]
        return _tell(rng, f"Which event would take the country from point {names['A']} to point {names['C'] if to_c else names['B']}?", right, wrong,
                     l2 if to_c else l1, fig)
    say = lambda a, b: f"{a} from better technology or skills and {b} from more capital per worker"
    end_ = top[j]
    tech, cap_ = C[1] - A[1], end_[1] - C[1]
    if any(v != int(v) for v in (tech, cap_)) or tech == cap_:
        raise Degenerate
    m = lambda v: f"${v:g} thousand" if v else "nothing"
    return _tell(rng, f"In ten years the country goes from point {names['A']} to the point on APF2 above ${j * 20} thousand of capital, where real GDP per worker is ${end_[1]:g} thousand. Take the move up to APF2 first and the move along APF2 second. Where does the gain come from?",
                 say(m(tech), m(cap_)),
                 [(say(m(cap_), m(tech)), f"The two parts are the wrong way round. The move up to the new curve, from {names['A']} to {names['C']}, comes from technology or skills."),
                  (say(m(end_[1] - A[1]), m(0)), "Capital per worker rose as well, so part of the gain is a move along the curve."),
                  (say(m(0), m(end_[1] - A[1])), "With the old technology the country would have stayed on APF1."),
                  (say(m(C[1]), m(end_[1])), "Those are levels of output per worker at two points, not gains.")],
                 f"At the old level of capital the new curve is at ${C[1]:g} thousand, {tech:g} above point {names['A']}. The move along APF2 to ${end_[1]:g} thousand adds the other {cap_:g}.", fig)


# ------------------------------------------------------------------- Unit 6

@patient
def tm_bop(rng, d):
    """6.1 (MEA-4.A): the current account, and the capital and financial account that matches it."""
    x, m = rng.choice([200, 300, 400, 500]), rng.choice([250, 320, 380, 450, 520])
    inc, tr = rng.choice([-40, -30, -20, 10, 20, 30]), rng.choice([-50, -25, -15, 15, 25])
    tb, ca = x - m, x - m + inc + tr
    if tb in (0, ca) or ca == 0 or abs(inc) == abs(tr):
        raise Degenerate
    neg = lambda v: f"{'−' if v < 0 else ''}{abs(v)}"
    stim = table("A country's dealings with the rest of the world ($ billions)", ["Item", "Amount"],
                 [["Exports", x], ["Imports", m], ["Net income from abroad", neg(inc)], ["Net transfers", neg(tr)]])
    say = lambda v: f"A {'surplus' if v > 0 else 'deficit'} of ${abs(v)} billion"
    low = lambda v: "a" + say(v)[1:]
    if d == "easy":
        return _tell(rng, "What is the country's balance of trade?", say(tb),
                     [(say(-tb), "Take imports away from exports, not the reverse."), (say(ca), "That is the current account balance. The balance of trade is exports less imports only."),
                      (say(x), "That is exports alone. Take imports away."), (say(-m), "That is imports alone. Compare them with exports."), (say(tb + inc), "Income from abroad belongs in the current account, not in the balance of trade.")],
                     f"Exports − imports = {x} − {m} = {neg(tb)}: {low(tb)}.", stim)
    if d == "medium":
        return _tell(rng, "What is the balance of the current account?", say(ca),
                     [(say(tb), "That is the balance of trade. Add net income from abroad and net transfers."), (say(-ca), "That has the wrong sign: it is what the capital and financial account must show."),
                      (say(tb - inc - tr) if tb != inc + tr else say(tb - inc), "Add net income and net transfers with the signs they have in the table."), (say(tb + inc), "Add net transfers as well."), (say(tb + tr), "Add net income from abroad as well.")],
                     f"{x} − {m} {'+' if inc > 0 else '−'} {abs(inc)} {'+' if tr > 0 else '−'} {abs(tr)} = {neg(ca)}: {low(ca)}.", stim)
    buy = lambda v: "foreigners bought more of its assets than it bought of theirs" if v > 0 else "it bought more foreign assets than foreigners bought of its own"
    cap = lambda v, w: f"{say(v)}: {buy(w)}"
    return _tell(rng, "What does the capital and financial account show?", cap(-ca, -ca),
                 [(cap(ca, ca), "That repeats the current account. The two accounts add to zero, so the other one has the opposite sign."),
                  (cap(-ca, ca), "The amount is right. A surplus means that more money came in for assets than went out, and a deficit the reverse."),
                  (cap(-tb, -tb) if tb != ca else cap(tb, tb), "That matches the balance of trade alone. Net income and net transfers are in the current account too."),
                  (f"A balance of zero: purchases of assets in the two directions are equal", f"It would be zero only if the current account were zero, and that shows {low(ca)}.")],
                 f"The current account is {x} − {m} {'+' if inc > 0 else '−'} {abs(inc)} {'+' if tr > 0 else '−'} {abs(tr)} = {neg(ca)}. The two accounts add to zero, so the capital and financial account shows {low(-ca)}.", stim)


@patient
def tm_capital(rng, d):
    """6.6 (MKT-5.G): real interest rates in two countries, the flow of funds, and what it does."""
    a, b = rng.sample([("Arda", "ardo"), ("Belmar", "belo"), ("Corin", "crown"), ("Dovany", "dov"), ("Farrow", "faro")], 2)
    r = rng.sample([1, 2, 3, 4, 5], 2)
    e = rng.sample([1, 2, 3, 4, 5, 6, 7], 2)
    nom = [x + y for x, y in zip(r, e)]
    if nom[0] == nom[1] or (nom[0] > nom[1]) == (r[0] > r[1]):
        raise Degenerate                                       # the country with the higher nominal rate has the lower real one
    c = (a, b)
    w, l = (0, 1) if r[0] > r[1] else (1, 0)
    stim = table("The nominal interest rate and the inflation that people expect, in percent a year", ["Country", "Rate", "Inflation"], [[c[i][0], pc(nom[i]), pc(e[i])] for i in (0, 1)])
    real = f"Real rates: {c[0][0]} {nom[0]} − {e[0]} = {r[0]}%, {c[1][0]} {nom[1]} − {e[1]} = {r[1]}%."
    if d == "easy":
        say = lambda i, t: f"To {c[i][0]}, {t}"
        return _tell(rng, "Financial capital can move freely between the two countries. To which one will it flow, and why?", say(w, f"where the real interest rate is {r[w]}% against {r[l]}%"),
                     [(say(l, f"where the interest rate is {nom[l]}% against {nom[w]}%"), "Those are nominal rates. Investors care about what the return will buy, so subtract expected inflation."),
                      (say(l, f"where the real interest rate is {r[w]}% against {r[l]}%"), f"Subtract each country's own expected inflation: in {c[l][0]} that leaves {r[l]}%."),
                      (say(w, f"where expected inflation is {'lower' if e[w] < e[l] else 'higher'}, at {e[w]}% against {e[l]}%"), "The country is right, but what draws funds is the real interest rate, not inflation by itself."),
                      (say(l, f"where expected inflation is {'higher' if e[l] > e[w] else 'lower'}, at {e[l]}% against {e[w]}%"), "Expected inflation takes away from a return. Look at the real interest rate.")],
                     f"{real} Savers move their funds to the higher real return.", stim)
    cur = c[w][1]
    if d == "medium":
        say = lambda i, t: f"Funds flow to {c[i][0]}, and its currency {t}"
        up, dn = "gains value, as investors buy it", "loses value, as investors sell it"
        flat = "keeps its value, since funds are not goods"
        return _tell(rng, "Financial capital can move freely between the two countries. What happens in the market for their currencies?", say(w, up),
                     [(say(l, up), f"{c[l][0]} has the higher nominal rate but the lower real one."), (say(w, dn), f"To buy assets in {c[w][0]}, investors must first buy its currency."),
                      (say(l, dn), f"{c[l][0]} has the lower real rate, so funds leave it."), (say(w, flat), f"Assets in {c[w][0]} are paid for in its currency, so the demand for that currency rises.")],
                     f"{real} Funds flow to {c[w][0]}, and investors need the {cur} to buy assets there, so the demand for it rises.", stim)
    say = lambda s, rr, i, nx: f"The supply of loanable funds {s}, the real interest rate {rr}, investment {i}, and net exports {nx}"
    return _tell(rng, f"Financial capital begins to move freely between the two countries. What happens in {c[w][0]} as a result?", say("rises", "falls", "rises", "fall"),
                 [(say("falls", "rises", "falls", "rise"), f"That is what happens in {c[l][0]}, which has the lower real rate and loses funds."),
                  (say("rises", "falls", "rises", "rise"), f"The {cur} gains value when investors buy it, so exports cost foreigners more and net exports fall."),
                  (say("rises", "rises", "falls", "fall"), "More supply of loanable funds lowers the real interest rate, and cheaper loans raise investment."),
                  (say("falls", "rises", "falls", "fall"), f"Funds flow into {c[w][0]}, so the supply of loanable funds there rises.")],
                 f"{real} Foreign savers lend in {c[w][0]}, which adds to the supply of loanable funds there. The {cur} gains value, so net exports fall as the inflow of funds grows.", stim)


CHAINS["mac_trade_policy"] = [                               # 6.4 (MKT-5.E): what a policy does to the exchange rate
    ("The Federal Reserve raises its administered interest rates, and rates abroad do not change.", "The Federal Reserve lowers its administered interest rates, and rates abroad do not change.",
     [("the demand for dollars", UP, 1), ("the value of the dollar", UP, 1), ("the price that foreigners pay for U.S. goods", UP, 2), ("+U.S. net exports", DOWN, 2)],
     "U.S. assets pay more, so foreign savers buy dollars to get them, and the dollar gains value. U.S. goods then cost foreigners more.",
     "U.S. assets pay less, so foreign savers buy fewer dollars, and the dollar loses value. U.S. goods then cost foreigners less."),
    ("The United States puts a tariff on goods from Europe, and Europe does not answer. In the market in which dollars trade for euros,",
     "The United States ends a tariff on goods from Europe. In the market in which dollars trade for euros,",
     [("the supply of dollars", DOWN, 1), ("the value of the dollar", UP, 1), ("the value of the euro", DOWN, 1), ("+U.S. exports to Europe", DOWN, 2)],
     "Americans buy fewer European goods, so they offer fewer dollars for euros, and the dollar gains value. That in turn makes U.S. goods dearer in Europe.",
     "Americans buy more European goods, so they offer more dollars for euros, and the dollar loses value. That in turn makes U.S. goods cheaper in Europe."),
    ("The U.S. budget deficit grows, which pushes U.S. real interest rates up. Through the change in interest rates alone,", "The U.S. budget deficit shrinks, which brings U.S. real interest rates down. Through the change in interest rates alone,",
     [("+purchases of U.S. bonds by foreigners", UP, 1), ("the value of the dollar", UP, 1), ("+U.S. imports", UP, 2), ("+U.S. net exports", DOWN, 2)],
     "Foreign savers want U.S. bonds and buy dollars to get them, so the dollar gains value. Imports become cheaper and exports dearer.",
     "Foreign savers want fewer U.S. bonds and buy fewer dollars, so the dollar loses value. Imports become dearer and exports cheaper."),
]



mg_equilibrium.sub, mg_shift.sub = "equilibrium", "shifts"       # the topic each is filed under (scaffold_exams.py)

COURSE = {"apmacro": [
    ("mac_basics", tm_market, {"easy": 3, "medium": 4, "hard": 4}),
    ("mac_basics", mg_equilibrium, {"easy": 3}),
    ("mac_basics", mg_shift, {"medium": 4, "hard": 3}),
    ("mac_indicators", tm_jobless, 3), ("mac_indicators", tm_switch, {"easy": 2, "medium": 3, "hard": 3}),
    ("mac_indicators", tm_surprise, {"easy": 3, "medium": 4, "hard": 4}), ("mac_indicators", tm_cycle, 4),
    ("mac_adas", tm_adas_shift, {"easy": 3, "medium": 5, "hard": 5}),
    ("mac_money", tm_money, 3), ("mac_money", tm_ledger, {"easy": 3, "medium": 3, "hard": 4}),
    ("mac_assets", tm_saving, 3),
    ("mac_longrun", tm_policy_mix, {"easy": 3, "medium": 5, "hard": 4}), ("mac_longrun", tm_budget, {"easy": 3, "medium": 4, "hard": 3}),
    ("mac_longrun", tm_growth, {"easy": 3, "medium": 4, "hard": 4}), ("mac_longrun", tm_production, {"easy": 3, "medium": 4, "hard": 4}),
    ("mac_trade", tm_bop, {"easy": 3, "medium": 3, "hard": 4}), ("mac_trade", tm_capital, {"easy": 3, "medium": 3, "hard": 4}),
    ("mac_trade", chains("mac_trade_policy"), {"easy": 4, "medium": 5}),
]}


SCREENS = {
    "mac_basics": [
        ("Shortage, surplus and the way back",
         "Equilibrium is the one price at which buyers want exactly what sellers offer. At any other price, read both quantities at that price and compare them with each other.",
         ["Price too low: more demanded than supplied, a shortage. Buyers compete and the price rises.",
          "Price too high: more supplied than demanded, a surplus. Sellers compete and the price falls.",
          "At $4, 90 demanded and 50 supplied: a shortage of 90 − 50 = 40."]),
        ("Along the curve or a new curve?",
         "A change in a good's own price moves buyers and sellers along their curves. Anything else that changes how much they want or offer at every price moves a curve.",
         ["Demand moves with incomes, tastes, the number of buyers, and the prices of substitutes and complements.",
          "Supply moves with the prices of inputs, technology, taxes and the number of sellers.",
          "Demand right: price and quantity rise. Supply right: price falls, quantity rises."]),
    ],
    "mac_gdp": [
        ("What GDP leaves out",
         "GDP adds up what is produced and sold. It is a useful measure of output, but it was never meant to measure well-being, and it misses some output too.",
         ["Not counted: unpaid work at home, food grown for the family, sales hidden from the government.",
          "Not shown: free time, harm to health and nature, better quality, how income is shared.",
          "Rebuilding after a storm adds to GDP, but the loss of the old houses is not subtracted."]),
    ],
    "mac_indicators": [
        ("Why the CPI runs a little high",
         "The CPI prices the same basket every year. When beef becomes dear, people buy more chicken, so their own spending rises less than the cost of the fixed basket. This is substitution bias.",
         ["The basket went from $160 to $240: the index says +50%.",
          "The household switched and now spends $208: +30%.",
          "Improvements in quality that go unnoticed push the index up as well."]),
        ("Who gains when inflation surprises?",
         "Loans, rents and wages are often fixed in dollars. Inflation that everyone expected is already built in. A surprise moves wealth from one side of the contract to the other.",
         ["Higher than expected: each dollar buys less. Those who pay fixed dollars gain, and those who receive them lose.",
          "Lower than expected: the other way round.",
          "Borrowers, tenants and employers pay. Lenders, landlords and workers receive."]),
        ("The business cycle and the output gap",
         "Real GDP moves up and down around potential output, the amount produced when unemployment is at its natural rate. The turning points are peaks and troughs.",
         ["Peak: output stops rising. Trough: it stops falling. Between them lie contraction and expansion.",
          "Output gap = actual output − potential output. Negative: a recessionary gap.",
          "Cyclical unemployment = actual rate − natural rate. Natural rate = frictional + structural."]),
    ],
    "mac_adas": [
        ("One shock, three results",
         "Decide which curve moves, find the new crossing, and read three things from it: output, the price level, and unemployment, which goes the opposite way from output.",
         ["AD right: output and the price level rise. AD left: both fall.",
          "SRAS left (dearer oil, higher expected inflation): output falls and the price level rises.",
          "SRAS slopes up because wages lag behind prices. In the long run they catch up, and LRAS is vertical."]),
    ],
    "mac_fiscal": [
        ("Stabilizers that need no vote",
         "When incomes fall, people owe less tax and more of them receive benefits. Nobody has to pass a law. Disposable income falls less than output does, and so does spending.",
         ["Recession: taxes fall, benefits rise, and the budget moves toward a deficit.",
          "Boom: taxes rise, benefits fall, and spending grows more slowly.",
          "A rule that the budget must balance every year would undo this."]),
    ],
    "mac_money": [
        ("Adding up money",
         "Three totals are built from the same list. Start with the most liquid items and work outward. Bank reserves belong to the monetary base only: the public cannot spend them.",
         ["Monetary base = currency in circulation + bank reserves.",
          "M1 = currency + checkable deposits + savings deposits, which the Federal Reserve has counted here since 2020.",
          "M2 = M1 + small time deposits + money market funds. Money multiplier = money supply ÷ monetary base."]),
        ("What a transaction does to a bank",
         "Both sides of a balance sheet always change by the same total. Ask what the bank gains or gives up, and to whom it owes more or less.",
         ["A customer withdraws $20 in cash: reserves −20, deposits −20.",
          "The central bank buys $20 of bonds from the bank: reserves +20, bonds −20, deposits unchanged.",
          "After a withdrawal, work out the requirement again from the deposits that are left."]),
    ],
    "mac_assets": [
        ("Old bonds and new interest rates",
         "A bond pays a fixed amount each year. When new bonds pay more, nobody will give the full price for an old one, so its price falls until its return matches.",
         ["A bond that pays $60: at $1,000 it returns 6%, at $1,200 only 5%.",
          "Interest rates and the prices of existing bonds move in opposite directions.",
          "Cash pays nothing, so the interest given up is the cost of holding it."]),
        ("Where the funds for investment come from",
         "A nation saves what it neither consumes nor spends through its government. Foreign savers can add to that, and home savers can lend abroad.",
         ["Private saving = income − net taxes − consumption. Public saving = net taxes − government purchases.",
          "National saving = private + public saving = income − consumption − government purchases.",
          "Investment = national saving + net capital inflow."]),
    ],
    "mac_longrun": [
        ("Two policies at once",
         "Take each policy's effect on output and on interest rates one at a time. Where both push the same way, the result is certain. Where they pull apart, it depends on which is stronger.",
         ["Fiscal expansion: output up, and interest rates up, because the government borrows.",
          "Monetary expansion: output up, because interest rates go down.",
          "Both together: output up for sure, interest rates uncertain."]),
        ("Deficits, debt and money over the years",
         "A deficit is one year's shortfall. The debt is everything still owed. In the long run borrowing changes how much capital a country has, and money growth changes only prices.",
         ["Budget balance = taxes − purchases − transfers. Each deficit, and the interest on old debt, adds to the debt.",
          "More borrowing, a higher real interest rate, less private investment, less capital later.",
          "At full employment, twice the money means twice the price level and the same real output."]),
        ("What makes output per person grow",
         "Divide real GDP by population in each year before you compare. The aggregate production function shows what one worker produces with more and more capital.",
         ["More capital per worker: a move along the curve, with smaller and smaller gains.",
          "Better technology or skills: the whole curve moves up.",
          "Policy helps through schools, research, infrastructure and incentives to work, save and invest. LRAS and the PPC move outward together."]),
    ],
    "mac_trade": [
        ("Two accounts that add to zero",
         "Every payment into a country is a credit and every payment out of it is a debit. What a country spends abroad beyond its earnings is paid for by selling assets to foreigners.",
         ["Current account = net exports + net income from abroad + net transfers.",
          "Capital and financial account: purchases and sales of assets such as bonds, shares and factories.",
          "Current account −$55 billion: the other account shows +$55 billion."]),
        ("Real rates move funds, and funds move currencies",
         "Savers compare what their money will buy, so take expected inflation off each nominal rate first. To buy assets abroad, they must first buy that country's currency.",
         ["8% with 6% inflation is 2% real. 5% with 2% inflation is 3% real, so funds go there.",
          "Funds flow in: the currency gains value, the supply of loanable funds rises, and net exports fall.",
          "A tariff cuts imports, so fewer dollars are offered, and the dollar gains value."]),
    ],
}
