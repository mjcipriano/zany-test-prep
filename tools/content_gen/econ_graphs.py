"""Graph questions for AP Microeconomics and AP Macroeconomics.

The exams are built around a handful of graphs: supply and demand, a
monopoly's curves, the production possibilities curve, AD-AS, the money
market, loanable funds and foreign exchange. Each family here draws one with
straight lines that cross on the grid, so every value can be read off, and
asks what the exam asks: read the equilibrium, say what a shift does, find a
gap, a shortage or an area. Answers are computed from the same lines.
"""
from __future__ import annotations

from .ap_core import Degenerate, by_rank, retrying, text
from . import figures as F
from . import util

TAGS = ["graph"]


def graph(caption, x_label, y_label, x_max, y_max, lines, *, x_step, y_step, points=(), guides=(), hlines=(),
          vlines=(), y_min=0):
    """A figure of labeled straight lines on numbered axes. ``lines`` are
    (label, [(x, y), ...]) or (label, points, {"dashed": True}). The alt text
    says where each line runs, for readers who cannot see the figure."""
    drawn, said = [], []
    for line in lines:
        label, pts = line[0], [list(p) for p in line[1]]
        drawn.append({"label": label, "points": pts, **(line[2] if len(line) > 2 else {})})
        said.append(f"{label} runs from ({_g(pts[0][0])}, {_g(pts[0][1])}) to ({_g(pts[-1][0])}, {_g(pts[-1][1])}).")
    for h in hlines:
        said.append(f"A dashed horizontal line marks {h['label']} at {_g(h['y'])}.")
    for v in vlines:
        said.append(f"A dashed vertical line marks {v['label']} at {_g(v['x'])}.")
    for p in points:
        said.append(f"Point {p['label']} is at ({_g(p['x'])}, {_g(p['y'])}).")
    fig = {"kind": "graph", "caption": caption, "x_label": x_label, "y_label": y_label, "x_max": x_max, "y_max": y_max,
           "x_ticks": list(range(0, x_max + 1, x_step)), "y_ticks": list(range(y_min, y_max + 1, y_step)), "lines": drawn,
           # the lines come first: content checks tell two figures apart by the start of this text
           "alt": " ".join(said) + f" Horizontal axis: {x_label}, 0 to {x_max}. Vertical axis: {y_label}, {y_min} to {y_max}."}
    if y_min:
        fig["y_min"] = y_min
    for key, value in (("points", points), ("guides", guides), ("hlines", hlines), ("vlines", vlines)):
        if value:
            fig[key] = list(value)
    return {"type": "figure", "figure": fig}


def _g(v):
    return f"{v:g}"


def _seg(at_zero, slope, x_max, y_max):
    """The part of y = at_zero + slope*x that lies inside the plot."""
    xs = [0.0, float(x_max)]
    if slope:
        xs += [(0 - at_zero) / slope, (y_max - at_zero) / slope]
    inside = sorted({round(x, 6) for x in xs if 0 <= x <= x_max and -1e-9 <= at_zero + slope * x <= y_max + 1e-9})
    return [(x, round(at_zero + slope * x, 5) + 0.0) for x in (inside[0], inside[-1])]      # no 1e-07 in the description


# The notes ap_core gives an option that by_rank had to add, and what is worth keeping of each.
_ADDED = {"That is double the answer": "That is double the answer. ", "That is ten times too large": "That is ten times too large. ",
          "That is half the answer": "That is half the answer. ", "That is ten times too small": "That is ten times too small. ",
          "Close, but not what the numbers give": ""}


def worked(picks, why):
    """The same wrong answers, with the working in place of "check each step" on an added one."""
    out = []
    for option, note in picks:
        start = next((k for k in _ADDED if note.startswith(k)), None)
        out.append((option, note if start is None else _ADDED[start] + why))
    return out


def _ask(rng, stim, prompt, right, wrong, *, sub, why, tags=(), redo=True):
    seen, opts = {right}, []
    for w, note in wrong:
        if w not in seen:
            seen.add(w)
            opts.append((w, note))
    if len(opts) < 3:
        raise Degenerate(prompt, right, wrong)
    picks = by_rank(rng, right, opts)
    return text(rng, prompt, right, worked(picks, why) if redo else picks, sub=sub, why=why, est=95, tags=TAGS + list(tags), stim=stim)


def spread(rng, value, right, cands):
    """The wrong answers of a question (three, or four where a course has five choices)
    from ``cands`` -- (value, text, why) in order of
    preference -- chosen so that the right answer is as often the smallest
    choice as the largest. For options by_rank cannot read as one number in
    one unit ("1 shirt" beside "2 shirts", "1 hat for 2 shirts")."""
    seen, below, above = {right}, [], []
    for v, option, note in cands:
        if option in seen or v == value:
            continue
        seen.add(option)
        (below if v < value else above).append((option, note))
    n = util.OPTION_COUNT - 1
    target = rng.randrange(n + 1)             # how many wrong answers sit below the right one
    feasible = [k for k in range(n + 1) if k <= len(below) and n - k <= len(above)]
    if not feasible:
        raise Degenerate(right, cands)
    k = min(feasible, key=lambda k: (abs(k - target), k))
    return below[:k] + above[:n - k]


class Market:
    """Straight supply and demand lines that cross at a grid point. Prices
    move ``sd`` (demand) and ``ss`` (supply) dollars for each ``step`` units."""

    def __init__(self, rng, *, q_max=100, step=20, p_max=20, unit=2):
        self.q_max, self.step, self.p_max, self.unit = q_max, step, p_max, unit
        for _ in range(200):
            self.q = rng.choice(range(2 * step, q_max - step, step))
            self.p = rng.choice(range(4 * unit, p_max - 3 * unit, unit))
            self.sd, self.ss = rng.choice([1, 2]) * unit, rng.choice([1, 2]) * unit
            if self.d(0) <= p_max and self.s(0) >= 0 and self.d(q_max) >= 0 and self.s(q_max) <= p_max + 2 * unit:
                return
        raise AssertionError("no market fits")

    def d(self, q, shift=0):                     # demand price at q, with the curve moved right by `shift`
        return self.p - (q - self.q - shift) * self.sd / self.step

    def s(self, q, shift=0):
        return self.p + (q - self.q - shift) * self.ss / self.step

    def qd(self, p, shift=0):
        return self.q + shift + (self.p - p) * self.step / self.sd

    def qs(self, p, shift=0):
        return self.q + shift + (p - self.p) * self.step / self.ss

    def meet(self, d_shift=0, s_shift=0):
        """Equilibrium (q, p) after horizontal shifts of demand and supply."""
        q = (self.sd * (self.q + d_shift) + self.ss * (self.q + s_shift)) / (self.sd + self.ss)
        return q, self.d(q, d_shift)

    def demand(self, label="D", shift=0):
        return (label, _seg(self.d(0, shift), -self.sd / self.step, self.q_max, self.p_max))

    def supply(self, label="S", shift=0):
        return (label, _seg(self.s(0, shift), self.ss / self.step, self.q_max, self.p_max))



def _usd(v):
    return f"${v:,g}"


# --------------------------------------------------------------------------- supply and demand

@retrying
def mg_equilibrium(rng, d):
    """Read a supply and demand graph: equilibrium, a price control, surplus areas."""
    m = Market(rng)

    def fig(**kw):
        return graph("Supply and demand in one market", "Quantity (units)", "Price ($)", m.q_max, m.p_max,
                     [m.demand(), m.supply()], x_step=m.step, y_step=2, **kw)
    if d == "easy":
        pair = lambda p, q: f"{_usd(p)} and {q:g} units"
        # a grid of two prices and two quantities, so that no number of the answer recurs more than another
        name, other, q, p = rng.choice([c for c in (("demand", "supply", m.q - m.step, m.p + m.sd), ("demand", "supply", m.q + m.step, m.p - m.sd),
                                                    ("supply", "demand", m.q - m.step, m.p - m.ss), ("supply", "demand", m.q + m.step, m.p + m.ss))
                                        if 0 < c[2] < m.q_max and 0 < c[3] < m.p_max])
        q2 = 2 * m.q - q                                    # and a point across the way, whose numbers stand nowhere else
        name2, p2 = rng.choice([("demand", m.d(q2)), ("supply", m.s(q2))])
        if not 0 < p2 < m.p_max:
            raise Degenerate("that point is off the plot")
        far = (pair(p2, q2), f"That point is on the {name2} curve only. At the equilibrium the two curves meet.")
        return _ask(rng, fig(), "According to the graph, what are the equilibrium price and quantity?", pair(m.p, m.q),
                    [(pair(p, q), f"That point is on the {name} curve but not on the {other} curve."), far,
                     (pair(m.p, q), "The price is right. Read the quantity straight down from the point where the curves cross."),
                     (pair(p, m.q), "The quantity is right. Read the price straight across from the point where the curves cross.")],
                    sub="equilibrium", why=f"The curves cross at a price of {_usd(m.p)} and a quantity of {m.q:g} units.")
    if d == "medium":
        ceiling = rng.random() < 0.5
        drop = max(m.sd, m.ss) * rng.choice([1, 2])         # a multiple of both slopes: both quantities land on the grid
        p = m.p - drop if ceiling else m.p + drop
        qd, qs = m.qd(p), m.qs(p)
        if not (m.step <= min(qd, qs) and max(qd, qs) <= m.q_max and 0 < p < m.p_max):
            return mg_equilibrium(rng, d)
        gap = abs(qd - qs)
        name, result, other = ("ceiling", "shortage", "surplus") if ceiling else ("floor", "surplus", "shortage")
        more, less = ("demanded", "supplied") if ceiling else ("supplied", "demanded")
        side = f"At {_usd(p)} the quantity {more} is the larger one, so this is a {result}."
        wrong, slip = rng.choice([(abs(m.q - min(qd, qs)), f"That is how far the quantity {less} is below the old equilibrium. Compare it with the quantity {more} at {_usd(p)}."),
                                  (max(qd, qs), f"That is the quantity {more} at {_usd(p)}. Subtract the quantity {less}.")])
        return _ask(rng, fig(hlines=[{"y": p, "label": name.capitalize()}]),
                    f"The government sets a price {name} of {_usd(p)}, shown by the dashed line. What is the result?",
                    f"A {result} of {gap:g} units",
                    [(f"A {other} of {gap:g} units", side), (f"A {result} of {wrong:g} units", slip),
                     (f"A {other} of {wrong:g} units", f"{side} Its size is the gap between the two quantities."),
                     ("No surplus and no shortage", f"That is true only at the equilibrium price, {_usd(m.p)}. The law keeps the price at {_usd(p)}.")],
                    sub="price_controls",
                    why=f"At {_usd(p)}, quantity demanded is {qd:g} and quantity supplied is {qs:g}: a {result} of {gap:g} units.")
    cs, ps = (m.d(0) - m.p) * m.q / 2, (m.p - m.s(0)) * m.q / 2
    which, value, top, bottom = rng.choice([("consumer surplus", cs, m.d(0), m.p), ("producer surplus", ps, m.p, m.s(0)),
                                            ("total surplus", cs + ps, m.d(0), m.s(0))])
    return _ask(rng, fig(guides=[{"x": m.q, "y": m.p}]),
                f"At the market equilibrium, what is the {which}?", _usd(value),
                [(_usd(value * 2), "The area is a triangle: half of base times height."),
                 (_usd(ps if which != "producer surplus" else cs), f"That is the {'consumer' if which == 'producer surplus' else 'producer'} surplus" +
                  (" alone. Add the other triangle." if which == "total surplus" else ".")),
                 (_usd(m.p * m.q), "That is what buyers spend, not a surplus."),
                 (_usd(cs + ps), "That is the surplus of both sides together.") if which != "total surplus" else
                 (_usd(cs), "That is the consumer surplus alone. Add the other triangle.")],
                sub="surplus",
                why=f"The area is a triangle {m.q:g} units wide whose height runs from {_usd(bottom)} to {_usd(top)}: "
                    f"½ × {m.q:g} × {top - bottom:g} = {_usd(value)}.")


_EVENTS = {
    ("D", 1): ["Buyers' incomes rise, and the good is a normal good", "The price of a substitute for the good rises",
               "The good becomes more fashionable among buyers", "The number of buyers in the market rises",
               "The price of a complement to the good falls", "Buyers' incomes fall, and the good is an inferior good"],
    ("D", -1): ["Buyers' incomes fall, and the good is a normal good", "The price of a complement to the good rises",
                "A news report makes buyers doubt the good's safety", "The number of buyers in the market falls",
                "The price of a substitute for the good falls", "Buyers' incomes rise, and the good is an inferior good"],
    ("S", 1): ["The price of an input used to make the good falls", "A new technology lowers the cost of making the good",
               "More firms enter the market for the good", "The government pays producers a subsidy for each unit of the good"],
    ("S", -1): ["The price of an input used to make the good rises", "A new tax is charged to producers on each unit of the good",
                "A storm destroys part of the producers' output", "Several firms leave the market for the good"],
}


def _moved(a, b, what):
    return f"{what} stays at {a:g}" if a == b else f"{what} {'rises' if b > a else 'falls'} from {a:g} to {b:g}"


@retrying
def mg_shift(rng, d):
    """A curve shifts: what happens, what could cause it, and two shifts at once."""
    m = Market(rng)
    size = 2 * m.step
    if d == "hard":
        ds, ss = rng.choice([(size, size), (size, -size), (-size, size), (-size, -size)])
        if m.sd != m.ss:
            m.ss = m.sd                                   # equal slopes keep the new crossing on the grid
        q2, p2 = m.meet(ds, ss)
        lines = [m.demand("D1"), m.demand("D2", ds), m.supply("S1"), m.supply("S2", ss)]
        if not (0 < q2 < m.q_max and 0 < p2 < m.p_max and m.s(0) >= 0 and m.d(0) <= m.p_max):
            return mg_shift(rng, d)
        stim = graph("Supply and demand in one market", "Quantity (units)", "Price ($)", m.q_max, m.p_max, lines, x_step=m.step, y_step=2)
        def say(q, p):
            price = (f"Price stays at {_usd(m.p)}" if p == m.p
                     else f"Price {'rises' if p > m.p else 'falls'} from {_usd(m.p)} to {_usd(p)}")
            return f"{price}; {_moved(m.q, q, 'quantity')}"
        only_d, only_s = m.meet(ds, 0), m.meet(0, ss)
        wrong = [(say(*w), note) for w, note in
                     ((m.meet(-ds, -ss), "Check the direction of each shift."),
                      (m.meet(ds, -ss), "Check the direction of the supply shift."),
                      (only_d, "That is the effect of the demand shift alone."),
                      (m.meet(-ds, ss), "Check the direction of the demand shift."),
                      (only_s, "That is the effect of the supply shift alone."))
                     if 0 < w[0] < m.q_max and 0 < w[1] < m.p_max]
        if len(wrong) < util.OPTION_COUNT - 1:
            raise Degenerate("too few crossings inside the plot")
        return _ask(rng, stim, "Demand shifts from D1 to D2 and supply shifts from S1 to S2. What happens to the "
                               "equilibrium price and quantity?", say(q2, p2), wrong,
                    sub="shifts", why=f"D2 and S2 cross at a price of {_usd(p2)} and a quantity of {q2:g} units; D1 and S1 crossed at "
                                      f"{_usd(m.p)} and {m.q:g}.")
    curve, sign = rng.choice([("D", 1), ("D", -1), ("S", 1), ("S", -1)])
    q2, p2 = m.meet(sign * size, 0) if curve == "D" else m.meet(0, sign * size)
    lines = ([m.demand("D1"), m.demand("D2", sign * size), m.supply("S")] if curve == "D"
             else [m.demand("D"), m.supply("S1"), m.supply("S2", sign * size)])
    if not (0 < q2 < m.q_max and 0 < p2 < m.p_max and q2 == int(q2) and p2 == int(p2)):
        return mg_shift(rng, d)
    stim = graph("Supply and demand in one market", "Quantity (units)", "Price ($)", m.q_max, m.p_max, lines, x_step=m.step, y_step=2)
    name = "Demand" if curve == "D" else "Supply"
    if d == "easy":
        say = lambda p1, p_, q1, q_: (f"Price {'rises' if p_ > p1 else 'falls'} from {_usd(p1)} to {_usd(p_)}, and quantity "
                                      f"{'rises' if q_ > q1 else 'falls'} from {q1:g} to {q_:g} units")
        flat = m.q + sign * size
        return _ask(rng, stim, f"{name} shifts from {curve}1 to {curve}2. What happens to the equilibrium price and quantity?",
                    say(m.p, p2, m.q, q2),
                    [(say(p2, m.p, q2, m.q), "Start from the first curve and move to the second."),
                     (f"Price stays at {_usd(m.p)}, and quantity {'rises' if flat > m.q else 'falls'} from {m.q:g} to {flat:g} units",
                      "The price changes too: the new equilibrium is where the new curve meets the other curve."),
                     (say(m.p, p2, q2, m.q), "Read both the price and the quantity at the new crossing."),
                     (say(m.p, 2 * m.p - p2, m.q, q2), "Read the new price where the curves now cross.")],
                    sub="shifts", why=f"The curves first cross at {_usd(m.p)} and {m.q:g} units, and after the shift at {_usd(p2)} and {q2:g} units.")
    right = rng.choice(_EVENTS[(curve, sign)])
    wrong = [(rng.choice(v), f"That would shift {'demand' if k[0] == 'D' else 'supply'} to the {'right' if k[1] > 0 else 'left'}.")
             for k, v in _EVENTS.items() if k != (curve, sign)]
    wrong.append((f"The price of the good itself {'falls' if (curve == 'D') == (sign > 0) else 'rises'}",
                  f"A change in the good's own price is a movement along {'a demand' if curve == 'D' else 'a supply'} curve. It does not shift the curve."))
    return text(rng, f"Which event would cause the shift from {curve}1 to {curve}2 shown in the graph?", right, wrong,
                sub="shifts", est=95, tags=TAGS, stim=stim,
                why=f"{name} has shifted to the {'right' if sign > 0 else 'left'}: at every price, the quantity "
                    f"{'demanded' if curve == 'D' else 'supplied'} is {'greater' if sign > 0 else 'smaller'}.")


# --------------------------------------------------------------------------- monopoly

@retrying
def mg_monopoly(rng, d):
    """A monopolist's demand, marginal revenue and marginal cost."""
    a, c = rng.choice([(10, 2), (12, 4), (12, 8), (10, 6), (8, 4), (6, 2)])
    b, x_max = rng.choice([(0.2, 60), (0.1, 120), (0.05, 240), (0.025, 480)])   # demand falls $1 for every 5, 10, 20 or 40 units
    qm, pm, qc = round((a - c) / (2 * b)), (a + c) / 2, round((a - c) / b)
    stim = graph("A monopolist's demand, marginal revenue and marginal cost", "Quantity (units)", "Price and cost ($)",
                 x_max, 12, [("D", _seg(a, -b, x_max, 12)), ("MR", _seg(a, -2 * b, x_max, 12)), ("MC", [(0, c), (x_max, c)])],
                 x_step=x_max // 6, y_step=2)
    if d == "easy":
        early = lambda q: (f"{q:g} units", f"At {q:g} units MR is still above MC: one more unit would add to profit.")
        return _ask(rng, stim, "What quantity does the profit-maximizing monopolist produce?", f"{qm:g} units",
                    [(f"{qc:g} units", "That is where demand meets marginal cost, the competitive quantity."),
                     (f"{a / (2 * b):g} units", "That is where marginal revenue reaches zero, which maximizes revenue, not profit."),
                     (f"{a / b:g} units", "That is where the demand curve reaches a price of zero."),
                     early(qm * 0.5), early(qm * 0.75), early(qm * 0.25)],
                    sub="monopoly", why=f"Profit is greatest where MR = MC. The two lines cross at {qm:g} units.")
    if d == "medium":
        pair = lambda p, q: f"{_usd(p)} and {q:g} units"
        return text(rng, "What price does the profit-maximizing monopolist charge, and what quantity does it sell?", pair(pm, qm),
                    [(pair(c, qm), "That price is marginal cost. The monopolist charges the price on the demand curve at its chosen quantity."),
                     (pair(c, qc), "That is where demand meets marginal cost: the outcome of a competitive market, not of a monopoly."),
                     (pair(pm, qc), f"The price is right, but at {_usd(pm)} buyers take only {qm:g} units."),
                     (pair(a / 2, round(a / (2 * b))), "That is where marginal revenue reaches zero, which gives the most revenue, not the most profit."),
                     (pair(a, qm), f"{_usd(a)} is where D meets the price axis: at that price no one buys.")],
                    sub="monopoly", est=95, tags=TAGS, stim=stim,
                    why=f"MR = MC at {qm:g} units. The demand curve shows buyers will pay {_usd(pm)} for that quantity.")
    profit, dwl = (pm - c) * qm, (pm - c) * (qc - qm) / 2
    if rng.random() < 0.5:
        return _ask(rng, stim, "Marginal cost is constant and equal to average total cost. What is the monopolist's "
                               "maximum profit?", _usd(profit),
                    [(_usd(pm * qm), "That is total revenue; subtract total cost."),
                     (_usd(dwl), "That is the deadweight loss triangle, not profit."),
                     (_usd((a - c) * qm), "Use the price the monopolist charges, not the top of the demand curve."),
                     (_usd(c * qm), "That is total cost.")],
                    sub="monopoly", why=f"It sells {qm:g} units at {_usd(pm)} and each costs {_usd(c)}: ({pm:g} − {c:g}) × {qm:g} = {_usd(profit)}.")
    return _ask(rng, stim, "Compared with the outcome where price equals marginal cost, what deadweight loss does the "
                           "monopoly cause?", _usd(dwl),
                [(_usd(profit), "That is the monopolist's profit rectangle, not the lost surplus."),
                 (_usd(dwl * 2), "The lost surplus is a triangle: half of base times height."),
                 (_usd((pm - c) * qc), "The triangle is only as wide as the units no longer produced."),
                 (_usd(pm * (qc - qm)), "Its height is the gap between price and marginal cost.")],
                sub="monopoly",
                why=f"Output falls from {qc:g} to {qm:g} units while price is {_usd(pm)} and marginal cost {_usd(c)}: "
                    f"½ × {qc - qm:g} × {pm - c:g} = {_usd(dwl)}.")


# --------------------------------------------------------------------------- production possibilities

_PPC_GOODS = [("Robots", "Bread (tons)", "bread"), ("Tractors", "Wheat (tons)", "wheat"), ("Bridges", "Steel (tons)", "steel"),
              ("Computers", "Rice (tons)", "rice")]


@retrying
def mg_ppc(rng, d):
    """Points on, inside and beyond a production possibilities curve."""
    gx, gy, y_name = rng.choice(_PPC_GOODS)
    y_max, x_max = rng.choice([(8, 80), (10, 100), (12, 60)])
    step = x_max // (y_max // 2)                          # x moved for 2 units of y
    on = lambda x: y_max - 2 * x / step
    xs = list(range(step, x_max, step))
    xb, xd = sorted(rng.sample(xs, 2))
    pts = {"A": (xb, on(xb) - 2 if on(xb) > 2 else on(xb) / 2), "B": (xb, on(xb)), "C": (xd, on(xd) + 2), "D": (xd, on(xd))}
    xe = rng.choice([x for x in xs if x not in (xb, xd)])
    pts["E"] = (xe, on(xe))
    names = list(pts)
    labels = rng.sample(["J", "K", "L", "M", "N"], 5)     # letters that carry no hint
    key = dict(zip(names, labels))
    stim = graph("Production possibilities", gx, gy, x_max, y_max + 2, [("PPC", [(0, y_max), (x_max, 0)])],
                 x_step=step, y_step=2, points=[{"x": x, "y": y, "label": key[n]} for n, (x, y) in pts.items()])
    point = lambda n: f"Point {key[n]}"
    tons = lambda v: f"{v:g} ton{'' if v == 1 else 's'} of {y_name}"
    if d == "easy":
        which, right, why = rng.choice([
            ("shows resources that are idle or used inefficiently", "A", "It lies inside the curve: more of both goods could be made."),
            ("cannot be reached with the economy's present resources and technology", "C", "It lies beyond the curve."),
        ])
        place = {"A": "inside the curve: it can be reached, but resources are idle or wasted there",
                 "B": "on the curve: it can be reached, and no resources are idle", "C": "beyond the curve: it is out of reach for now",
                 "D": "on the curve: it can be reached, and no resources are idle", "E": "on the curve: it can be reached, and no resources are idle"}
        return text(rng, f"Which point {which}?", point(right), [(point(n), f"{point(n)} is {place[n]}.") for n in names if n != right],
                    sub="ppc", est=80, tags=TAGS, stim=stim, why=f"{point(right)}: {why}")
    if d == "medium":
        gain, cost = xd - xb, on(xb) - on(xd)
        subtract = f"Subtract the amount at point {key['D']} from the amount at point {key['B']}."
        picks = spread(rng, cost, tons(cost), [
            (on(xd), tons(on(xd)), f"That is what is still produced at point {key['D']}, not what was given up."),
            (on(xb), tons(on(xb)), f"That is the amount produced at point {key['B']}."),
            (cost / 2, tons(cost / 2), subtract),
            (cost * 2, tons(cost * 2), subtract),
            (cost / gain, tons(cost / gain), f"That is the cost of one of the {gain:g} additional {gx.lower()}, not of all of them."),
            (on(xb) + on(xd), tons(on(xb) + on(xd)), "That adds the two amounts. " + subtract),
            (y_max, tons(y_max), f"That is the most {y_name} the economy could produce."),
            (cost / 4, tons(cost / 4), subtract)])
        return text(rng, f"The economy moves from point {key['B']} to point {key['D']}. What is the opportunity cost of "
                         f"the additional {gx.lower()}?", tons(cost), picks, sub="ppc", est=95, tags=TAGS, stim=stim,
                    why=f"Output of {y_name} falls from {on(xb):g} to {on(xd):g}: {cost:g} given up for {gain:g} more {gx.lower()}.")
    if rng.random() < 0.34:
        more = f"each {step} more {gx.lower()} cost"
        return text(rng, f"The curve is a straight line. What does that show about the opportunity cost of {gx.lower()}?",
                    f"It is constant: {more} the same 2 tons of {y_name}",
                    [(f"It rises: {more} more tons of {y_name} than the {step} before", "That would bend the curve outward, away from the origin."),
                     (f"It falls: {more} less {y_name} than the {step} before", "That would bend the curve inward, toward the origin."),
                     (f"It is zero: {step} more {gx.lower()} can be made with no loss of {y_name}", "Along the curve, more of one good always means less of the other."),
                     (f"It falls at first and then rises: {more} the fewest tons of {y_name} at the middle of the curve", "A straight line has the same slope at its middle as at its ends.")],
                    sub="ppc", est=90, tags=TAGS, stim=stim,
                    why=f"A straight line has one slope: every {step} {gx.lower()} gained cost 2 tons of {y_name}. A curve bowed "
                        f"outward would show a rising cost.")
    which, right, wrong = rng.choice([
        (f"allow the economy to produce at point {key['C']}",
         rng.choice(["An advance in technology that raises output of both goods", "A growing labor force and a larger stock of capital",
                     "The discovery of new resources that both industries use"]),
         [("Putting unemployed workers and idle factories back to work", "That moves the economy from a point inside the curve toward the curve, not beyond it."),
          (f"Moving workers out of {gx.lower()} and into making {y_name}", "That moves the economy along the curve to another mix of the two goods."),
          ("A rise in the prices of both goods, with nothing else changed", "The curve depends on resources and technology. Prices alone do not move it."),
          ("A rise in the amount of both goods that people would like to have", "Wanting more of both goods does not raise what the economy is able to make.")]),
        (f"move the economy from point {key['A']} to point {key['B']}",
         rng.choice(["Putting idle workers and factories to use", "Rehiring the workers whom both industries have laid off"]),
         [("A rise in the prices that both goods sell for", "Prices alone give the economy no more workers or machines in use."),
          (f"Giving up some {gx.lower()} in order to make more {y_name}", f"The two points show the same number of {gx.lower()}: only {y_name} rises, and nothing is given up."),
          ("A fall in the number of people in the labor force", "With fewer workers the economy could make less, and the curve would move inward."),
          ("A law that shortens the working day in both industries", "With fewer hours of work output would fall, not rise.")]),
    ])
    return text(rng, f"Which change would {which}?", right, wrong,
                sub="ppc", est=90, tags=TAGS, stim=stim,
                why="A point beyond the curve needs more resources or better technology; a point inside it needs only "
                    "that idle resources be used.")


# --------------------------------------------------------------------------- AD-AS

@retrying
def ag_adas(rng, d):
    """Aggregate demand and supply with long-run supply at full employment."""
    step = 100
    y = rng.choice([200, 300, 400])
    pl = rng.choice([80, 100, 120])
    full = y + rng.choice([-200, -100, 100, 200])
    ad0, as0 = pl + 20 * y / step, pl - 20 * y / step
    if as0 < 0 or ad0 > 200 or not 100 <= full <= 500:
        return ag_adas(rng, d)
    stim = graph("Aggregate demand and aggregate supply", "Real GDP ($ billions)", "Price level", 600, 200,
                 [("AD", _seg(ad0, -0.2, 600, 200)), ("SRAS", _seg(as0, 0.2, 600, 200))], x_step=100, y_step=20,
                 vlines=[{"x": full, "label": "LRAS"}])
    gap = abs(full - y)
    kind, other = ("recessionary", "inflationary") if y < full else ("inflationary", "recessionary")
    if d == "easy":
        pair = lambda p, q: f"A price level of {p:g} and real GDP of ${q:g} billion"
        return _ask(rng, stim, "What is the short-run equilibrium?", pair(pl, y),
                    [(pair(pl, full), "Short-run equilibrium is where AD crosses SRAS, not where LRAS stands."),
                     (pair(ad0 - 0.2 * full, full), "That is where AD crosses LRAS."),
                     (pair(as0 + 0.2 * full, full), "That is where SRAS crosses LRAS."),
                     (pair(pl + 20, y - 100), "That point is on AD but not on SRAS."), (pair(pl + 20, y + 100), "That point is on SRAS but not on AD.")],
                    sub="ad_as", why=f"AD and SRAS cross at a price level of {pl:g} and real GDP of ${y:g} billion.")
    if d == "medium":
        say = lambda k, out, size: (f"Real GDP is ${out:g} billion, and there is {'a' if k[0] == 'r' else 'an'} {k} gap "
                                    f"of ${size:g} billion")
        return text(rng, "The economy is in short-run equilibrium. Which statement is correct?", say(kind, y, gap),
                    [(say(other, y, gap), f"Output of ${y:g} billion is {'below' if y < full else 'above'} full-employment output of ${full:g} billion."),
                     (say(other, full, gap), "Short-run output is where AD crosses SRAS; LRAS marks full-employment output."),
                     (say(kind, y, full), "The gap is the distance between actual and full-employment output."),
                     (say(kind, y, y), "That is output itself. The gap is its distance from full-employment output."),
                     (say(kind, full, gap), f"The gap is right, but ${full:g} billion is full-employment output. AD crosses SRAS at ${y:g} billion.")],
                    sub="ad_as", est=95, tags=TAGS, stim=stim, why=f"Short-run output is ${y:g} billion and LRAS is at ${full:g} billion: {'a' if kind[0] == 'r' else 'an'} {kind} gap of ${gap:g} billion.")
    if rng.random() < 0.5:
        boost = ["An increase in government spending", "A decrease in income taxes",
                 "A decrease in the rate of interest the central bank pays on bank reserves"]
        brake = ["A decrease in government spending", "An increase in income taxes",
                 "An increase in the rate of interest the central bank pays on bank reserves"]
        helps, hurts = (boost, brake) if y < full else (brake, boost)
        need, away = ("right", "left") if y < full else ("left", "right")
        i, j, t = rng.sample(range(3), 3)
        k = rng.choice([j, t])
        right = f"{helps[i]}, which shifts AD to the {need}"
        wrong = [(f"{hurts[i]}, which shifts AD to the {away}", f"That would widen the {kind} gap."),
                 (f"{hurts[j]}, which shifts AD to the {need}", f"That action shifts AD to the {away}, which would widen the {kind} gap."),
                 (f"{helps[k]}, which shifts AD to the {away}", f"That action shifts AD to the {need}, not to the {away}."),
                 (f"{hurts[t]}, which shifts AD to the {away}", f"That would move output further from LRAS, not toward it.")]
        return text(rng, "Which policy would move the economy toward full-employment output?", right, wrong, sub="ad_as",
                    est=95, tags=TAGS, stim=stim,
                    why=f"Output is {'below' if y < full else 'above'} LRAS, so aggregate demand must {'rise' if y < full else 'fall'}.")
    back = f"real GDP returns to ${full:g} billion"
    fall = f"Nominal wages fall, SRAS shifts to the right, and {back} at a lower price level"
    rise = f"Nominal wages rise, SRAS shifts to the left, and {back} at a higher price level"
    right = fall if y < full else rise
    off = right.replace("a lower", "a higher") if y < full else right.replace("a higher", "a lower")
    wrong = [(rise if y < full else fall, f"That is the adjustment to {'an' if other[0] == 'i' else 'a'} {other} gap."),
             (f"LRAS shifts to the {'left' if y < full else 'right'} until it meets the short-run equilibrium at ${y:g} billion",
              "Full-employment output does not move to meet a gap."),
             (f"AD shifts to the {'right' if y < full else 'left'} as the government {'raises' if y < full else 'cuts'} its spending, and {back}",
              "The question rules out a change in policy."),
             (off, f"AD has not moved. SRAS moves along it to a {'lower' if y < full else 'higher'} price level.")]
    return text(rng, "If the government and the central bank take no action, how does the economy adjust in the long run?",
                right, wrong, sub="ad_as", est=95, tags=TAGS, stim=stim,
                why=f"With output {'below' if y < full else 'above'} full employment, wages and other input prices eventually "
                    f"{'fall' if y < full else 'rise'}, moving SRAS until output returns to LRAS.")


# --------------------------------------------------------------------------- the money market

@retrying
def ag_money(rng, d):
    """Money demand and a vertical money supply."""
    m1 = rng.choice([200, 300, 400])
    i1 = rng.choice([4, 5, 6])
    if d == "easy":
        m1, i1 = rng.choice([100, 200, 300, 400, 500]), rng.choice([2, 3, 4, 5, 6, 7])
    md0 = i1 + m1 / 100                                    # the rate falls 1 point per $100 billion
    if md0 > 10:
        return ag_money(rng, d)
    md = ("MD", _seg(md0, -0.01, 600, 10))
    rate = lambda q: md0 - q / 100
    if d == "easy":
        stim = graph("The money market", "Quantity of money ($ billions)", "Nominal interest rate (%)", 600, 10,
                     [md, ("MS", [(m1, 0), (m1, 10)])], x_step=100, y_step=1)
        return _ask(rng, stim, "What is the equilibrium nominal interest rate?", f"{i1:g}%",
                    [(f"{md0:g}%", "That is where money demand meets the vertical axis."),
                     (f"{m1 / 100:g}%", "Read the interest rate on the vertical axis, not the quantity of money."),
                     *[(f"{r:g}%", f"At {r:g}% people would want to hold {'less' if r > i1 else 'more'} money than the ${m1:g} billion supplied.")
                       for r in (i1 + 1, i1 - 1, i1 + 2, i1 - 2, i1 + 3, i1 - 3) if 0 < r < 10]],
                    sub="money_market", redo=True, why=f"MS crosses MD at a quantity of ${m1:g} billion and a rate of {i1:g}%.")
    m2 = m1 + rng.choice([-100, 100])
    i2 = rate(m2)
    stim = graph("The money market", "Quantity of money ($ billions)", "Nominal interest rate (%)", 600, 10,
                 [md, ("MS1", [(m1, 0), (m1, 10)]), ("MS2", [(m2, 0), (m2, 10)])], x_step=100, y_step=1)
    up = i2 > i1
    if d == "medium":
        say = lambda a, b, act: (f"It stays at {a:g}%" if a == b else f"It {'rises' if b > a else 'falls'} from {a:g}% to {b:g}%") + f"; the central bank {act} government bonds"
        return text(rng, "In a banking system with limited reserves, the money supply shifts from MS1 to MS2. What happens "
                         "to the nominal interest rate, and which action by the central bank would cause the shift?",
                    say(i1, i2, "sold" if up else "bought"),
                    [(say(i1, i2, "bought" if up else "sold"), "Buying bonds puts money into the banking system; selling bonds takes it out."),
                     (say(i2, i1, "sold" if up else "bought"), "Read the rate at MS1 first, then at MS2."),
                     (say(i2, i1, "bought" if up else "sold"), "Both parts are wrong. Read the rate at MS1 first, then at MS2, and think about which way the money goes."),
                     (say(i1, i1, rng.choice(["bought", "sold"])), f"MS2 crosses MD at another point, where the rate is {i2:g}%.")],
                    sub="money_market", est=95, tags=TAGS, stim=stim,
                    why=f"The money supply {'falls' if up else 'rises'} from ${m1:g} to ${m2:g} billion, which a bond "
                        f"{'sale' if up else 'purchase'} would cause, and the rate moves from {i1:g}% to {i2:g}%.")
    if rng.random() < 0.5:                                  # money demand moves, the money supply stays put
        sign = rng.choice([1, -1])
        j2 = i1 + sign
        if not (1 <= j2 <= 9 and md0 + sign <= 10):
            raise Degenerate("the shifted money demand line leaves the axes")
        stim = graph("The money market", "Quantity of money ($ billions)", "Nominal interest rate (%)", 600, 10,
                     [("MD1", _seg(md0, -0.01, 600, 10)), ("MD2", _seg(md0 + sign, -0.01, 600, 10)),
                      ("MS", [(m1, 0), (m1, 10)])], x_step=100, y_step=1)
        say = lambda cause, a, b: f"{cause}; the nominal interest rate {'rises' if b > a else 'falls'} from {a:g}% to {b:g}%"
        more, less = rng.choice([("The price level rises", "The price level falls"),
                                 ("Real GDP rises, and people make more purchases", "Real GDP falls, and people make fewer purchases")])
        cause, reverse = (more, less) if sign > 0 else (less, more)
        bonds = f"The central bank {'sells' if sign > 0 else 'buys'} government bonds"
        return text(rng, "Money demand shifts from MD1 to MD2 while the money supply stays at MS. Which event would cause the "
                         "shift, and what happens to the nominal interest rate?", say(cause, i1, j2),
                    [(say(reverse, i1, j2), f"That would shift money demand to the {'left' if sign > 0 else 'right'}."),
                     (say(cause, j2, i1), "Read the rate where MS crosses MD1 first, then where it crosses MD2."),
                     (say(bonds, i1, j2), "A bond trade by the central bank moves the money supply line, which has not moved here."),
                     (say(reverse, j2, i1), "Both parts are wrong. Read the rate at MD1 first, then at MD2, and ask when people need to hold more money.")],
                    sub="money_market", est=95, tags=TAGS, stim=stim,
                    why=f"People hold more money when prices or incomes are higher. Money demand has shifted "
                        f"{'right' if sign > 0 else 'left'}, and MS crosses it at {j2:g}% where it crossed MD1 at {i1:g}%.")
    chain = lambda a, b, inv, ad: (f"The interest rate {'rises' if b > a else 'falls'} from {a:g}% to {b:g}%, investment {inv}, "
                                   f"and aggregate demand shifts to the {ad}")
    inv, ad = ("falls", "left") if up else ("rises", "right")
    flip = {"falls": "rises", "rises": "falls", "left": "right", "right": "left"}
    return text(rng, "The money supply shifts from MS1 to MS2. What happens in the short run to the nominal interest rate, to "
                     "investment spending and to aggregate demand?", chain(i1, i2, inv, ad),
                [(chain(i2, i1, flip[inv], flip[ad]), "Read the rate at MS1 first, then at MS2."),
                 (chain(i1, i2, flip[inv], flip[ad]), f"A {'higher' if up else 'lower'} interest rate makes borrowing {'dearer' if up else 'cheaper'}, so investment {inv}."),
                 (chain(i1, i2, inv, flip[ad]), "Investment is part of aggregate demand, so the two move together."),
                 (chain(i2, i1, inv, ad), f"The effects are right, but MS1 crosses MD at {i1:g}% and MS2 crosses it at {i2:g}%.")],
                sub="money_market", est=95, tags=TAGS, stim=stim,
                why=f"The interest rate {'rises' if up else 'falls'} from {i1:g}% to {i2:g}%. Borrowing becomes "
                    f"{'dearer' if up else 'cheaper'}, so investment {'falls' if up else 'rises'} and AD shifts {'left' if up else 'right'}.")


# --------------------------------------------------------------------------- loanable funds

@retrying
def ag_loanable(rng, d):
    """The market for loanable funds and crowding out."""
    m = Market(rng, q_max=500, step=100, p_max=10, unit=1)
    if d != "easy":
        m.sd = m.ss = 1
    if not (m.s(0) >= 0 and m.d(0) <= 10 and 200 <= m.q <= 300):
        return ag_loanable(rng, d)
    axes = ("Quantity of loanable funds ($ billions)", "Real interest rate (%)")
    if d == "easy":
        stim = graph("The market for loanable funds", *axes, 500, 10, [m.demand(), m.supply()], x_step=100, y_step=1)
        pair = lambda r, q: f"{r:g}% and ${q:g} billion"
        return _ask(rng, stim, "What are the equilibrium real interest rate and quantity of loanable funds?", pair(m.p, m.q),
                    [(pair(m.d(0), m.q), "That rate is where demand meets the vertical axis."),
                     (pair(m.p, m.q + 100), "Read the quantity below the crossing."),
                     (pair(m.p + m.sd, m.q - 100), "That point is on the demand curve only."),
                     (pair(m.p - m.ss, m.q - 100), "That point is on the supply curve only.")],
                    sub="loanable_funds", why=f"Supply and demand cross at {m.p:g}% and ${m.q:g} billion.")
    demand_side = d == "hard" or rng.random() < 0.5
    shift = 200
    q2, r2 = m.meet(shift, 0) if demand_side else m.meet(0, shift)
    lines = ([m.demand("D1"), m.demand("D2", shift), m.supply("S")] if demand_side
             else [m.demand("D"), m.supply("S1"), m.supply("S2", shift)])
    if not (0 < r2 < 10 and q2 < 500):
        return ag_loanable(rng, d)
    stim = graph("The market for loanable funds", *axes, 500, 10, lines, x_step=100, y_step=1)
    if d == "medium":
        say = lambda cause, a, b: f"{cause}; the real interest rate {'rises' if b > a else 'falls'} from {a:g}% to {b:g}%"
        borrow = [("The government runs a larger budget deficit", "The government runs a smaller budget deficit"),
                  ("Firms become more optimistic about the returns on new investment", "Firms become less optimistic about the returns on new investment"),
                  ("The government gives firms a tax credit for investment", "The government ends a tax credit for investment")]
        lend = [("Households save a larger share of their income", "Households save a smaller share of their income"),
                ("Foreign savers send more funds into the country", "Foreign savers pull funds out of the country")]
        (cause, reverse), (other, against) = (rng.choice(borrow), rng.choice(lend)) if demand_side else (rng.choice(lend), rng.choice(borrow))
        sides = "Saving and foreign funds shift supply; borrowing by government and firms shifts demand."
        right = say(cause, m.p, r2)
        return text(rng, "Which event would cause the shift shown, and what is its effect?", right,
                    [(say(other, m.p, r2), sides), (say(against, m.p, r2), f"{sides} This event would also shift its curve to the left."),
                     (say(cause, r2, m.p), "Read the rate at the first crossing, then at the second."),
                     (say(reverse, m.p, r2), "The curve has shifted to the right, not to the left.")],
                    sub="loanable_funds", est=95, tags=TAGS, stim=stim,
                    why=f"{'Demand' if demand_side else 'Supply'} has shifted right, and the crossing moves from {m.p:g}% to {r2:g}%.")
    for _ in range(200):                                    # a finer grid, and borrowing of three sizes
        m = Market(rng, q_max=400, step=50, p_max=10, unit=1)
        m.sd = m.ss = 1
        shift = rng.choice([100, 200, 300])
        q2, r2 = m.meet(shift, 0)
        if m.s(0) >= 0 and m.d(0) <= 10 and q2 <= 350 and r2 <= 9 and q2 - shift >= 50:   # private borrowers still borrow
            break
    else:
        raise Degenerate("no loanable-funds market fits")
    stim = graph("The market for loanable funds", *axes, 400, 10, [m.demand("D1"), m.demand("D2", shift), m.supply("S")],
                 x_step=50, y_step=1)
    crowded = shift - (q2 - m.q)
    if rng.random() < 0.5:
        left = m.q - crowded
        return _ask(rng, stim, f"The government borrows an extra ${shift:g} billion, which shifts demand from D1 to D2. How much "
                               "do private borrowers borrow at the new equilibrium?", f"${left:g} billion",
                    [(f"${q2:g} billion", "That is all lending at the new equilibrium, the government's included."),
                     (f"${m.q:g} billion", "The higher interest rate makes private borrowers borrow less than before."),
                     (f"${crowded:g} billion", "That is the fall in private borrowing, not what remains."),
                     (f"${q2 - m.q:g} billion", "That is the rise in total lending."),
                     (f"${m.q + shift:g} billion", "The interest rate rises, so total lending grows by less than the government borrows.")],
                    sub="loanable_funds", redo=True,
                    why=f"Total lending rises from ${m.q:g} to ${q2:g} billion, and the government takes ${shift:g} billion of it. "
                        f"Private borrowers are left with {q2:g} − {shift:g} = ${left:g} billion, down from ${m.q:g} billion.")
    say = lambda a, b, way, amount: (f"The rate {'rises' if b > a else 'falls'} from {a:g}% to {b:g}%, and private borrowing "
                                     f"{way} by ${amount:g} billion")
    return _ask(rng, stim, f"The government borrows an extra ${shift:g} billion, which shifts demand from D1 to D2. What happens "
                           "to the real interest rate and to private borrowing?", say(m.p, r2, "falls", crowded),
                [(say(m.p, r2, "falls", shift), "That is the government's borrowing; total lending also rises, so less than that is crowded out."),
                 (say(m.p, r2, "rises", q2 - m.q), "That is the rise in total lending. Private borrowers borrow less at the higher rate."),
                 (say(r2, m.p, "rises", crowded), "Read the rate where D1 crosses S first, then where D2 crosses it."),
                 (say(m.p, r2, "falls", q2), "That is the new total quantity of loanable funds.")],
                sub="loanable_funds",
                why=f"Total lending rises only from ${m.q:g} to ${q2:g} billion, by ${q2 - m.q:g} billion, while the government takes "
                    f"${shift:g} billion more. Private borrowers get ${crowded:g} billion less: they are crowded out by the rise "
                    f"in the rate from {m.p:g}% to {r2:g}%.")


# --------------------------------------------------------------------------- foreign exchange

@retrying
def ag_forex(rng, d):
    """The market for a currency."""
    m = Market(rng, q_max=500, step=100, p_max=24, unit=2)
    m.sd = m.ss = 2
    if not (m.s(0) >= 0 and m.d(0) <= 24 and 200 <= m.q <= 300):
        return ag_forex(rng, d)
    axes = ("Quantity of U.S. dollars (billions)", "Mexican pesos per dollar")
    if d == "easy":
        stim = graph("The market for U.S. dollars", *axes, 500, 24, [m.demand(), m.supply()], x_step=100, y_step=2)
        return _ask(rng, stim, "What is the equilibrium exchange rate?", f"{m.p:g} pesos per dollar",
                    [(f"{m.d(0):g} pesos per dollar", "That is where demand meets the vertical axis."),
                     (f"{m.s(0):g} pesos per dollar", "That is where supply meets the vertical axis."),
                     *[(f"{r:g} pesos per dollar", f"At {r:g} pesos the quantity of dollars {'supplied' if r > m.p else 'demanded'} is the larger, so the rate would {'fall' if r > m.p else 'rise'}.")
                       for r in (m.p + 2, m.p - 4, m.p - 2, m.p + 4, m.p - 6, m.p + 6, m.p - 1, m.p + 1) if r > 0]],
                    sub="exchange_rates", redo=True, why=f"Supply and demand cross at {m.p:g} pesos per dollar.")
    sign = rng.choice([1, -1])
    if d == "hard" and rng.random() < 0.5:
        return _forex_supply(rng, m, sign, axes)
    q2, p2 = m.meet(sign * 200, 0)
    if not (0 < p2 < 24 and 0 < q2 < 500):
        return ag_forex(rng, d)
    stim = graph("The market for U.S. dollars", *axes, 500, 24, [m.demand("D1"), m.demand("D2", sign * 200), m.supply("S")],
                 x_step=100, y_step=2)
    up = p2 > m.p
    if d == "medium":
        say = lambda cause, word: f"{cause}; the dollar {word}"
        more, less = rng.choice([
            ("Mexican buyers want more goods made in the United States", "Mexican buyers want fewer goods made in the United States"),
            ("More Mexican tourists travel to the United States", "Fewer Mexican tourists travel to the United States"),
            ("Mexican investors want to buy more U.S. stocks and bonds", "Mexican investors want to buy fewer U.S. stocks and bonds")])
        right = say(more if up else less, "appreciates" if up else "depreciates")
        return text(rng, "Which event would cause the shift from D1 to D2, and what happens to the dollar?", right,
                    [(say(less if up else more, "appreciates" if up else "depreciates"), "To spend or invest in the United States, people in Mexico must first buy dollars."),
                     (say(more if up else less, "depreciates" if up else "appreciates"), f"A dollar now costs {p2:g} pesos where it cost {m.p:g}."),
                     (say(f"U.S. buyers want {'more' if up else 'fewer'} goods made in Mexico", "appreciates" if up else "depreciates"),
                      "U.S. buyers supply dollars to get pesos: that would move the supply curve, and the dollar the other way."),
                     (say(less if up else more, "depreciates" if up else "appreciates"), f"That goes with a shift of demand to the {'left' if up else 'right'}. D2 lies to the {'right' if up else 'left'} of D1.")],
                    sub="exchange_rates", est=95, tags=TAGS, stim=stim,
                    why=f"Demand for dollars has shifted {'right' if up else 'left'}, and a dollar's price moves from {m.p:g} to {p2:g} pesos.")
    return _forex_effect(rng, stim, "Demand for dollars shifts from D1 to D2.", m.p, p2)


_FX_ASKS = [("what happens to the dollar and to the price Mexican buyers pay for U.S. goods?",
             "U.S. goods become more expensive for Mexican buyers", "U.S. goods become cheaper for Mexican buyers",
             "U.S. goods cost Mexican buyers the same as before"),
            ("what happens to the dollar and to the price U.S. buyers pay for Mexican goods?",
             "Mexican goods become cheaper for U.S. buyers", "Mexican goods become more expensive for U.S. buyers",
             "Mexican goods cost U.S. buyers the same as before"),
            ("what happens to the dollar and to U.S. net exports?",
             "U.S. net exports fall", "U.S. net exports rise", "U.S. net exports stay the same")]


def _forex_effect(rng, stim, moved, p1, p2):
    """What a move of the dollar from p1 to p2 pesos does. The answer names both rates, so it
    differs from figure to figure. Two moves and two effects make a grid, so neither part of the
    answer stands out; the fifth option says that the price of the dollar changes nothing."""
    up = p2 > p1
    ask, strong, weak, none = rng.choice(_FX_ASKS)           # what follows a stronger dollar, and a weaker one
    say = lambda word, a, b, effect: f"The dollar {word} from {a:g} to {b:g} pesos; {effect}"
    word, other = ("appreciates", "depreciates") if up else ("depreciates", "appreciates")
    effect, wrong_effect = (strong, weak) if up else (weak, strong)
    follows = (f"A dollar that costs {'more' if up else 'fewer'} pesos makes U.S. goods {'dearer' if up else 'cheaper'} abroad and "
               f"foreign goods {'cheaper' if up else 'dearer'} at home.")
    reads = "Read the rate at the first crossing, then at the second."
    still = (word, p1, p2) if rng.random() < 0.5 else (other, p2, p1)
    return text(rng, f"{moved} Because of the change in the exchange rate alone, {ask}", say(word, p1, p2, effect),
                [(say(word, p1, p2, wrong_effect), follows),
                 (say(other, p2, p1, effect), f"The effect is right, but the dollar goes from {p1:g} to {p2:g} pesos. {reads}"),
                 (say(other, p2, p1, wrong_effect), f"{reads} The dollar has {'gained' if up else 'lost'} value."),
                 (say(*still, none), f"The dollar goes from {p1:g} to {p2:g} pesos, and that changes what each side pays. {follows}")],
                sub="exchange_rates", est=95, tags=TAGS, stim=stim,
                why=f"The dollar moves from {p1:g} to {p2:g} pesos, so it {word}. U.S. goods then cost Mexican buyers "
                    f"{'more' if up else 'fewer'} pesos and Mexican goods cost U.S. buyers {'fewer' if up else 'more'} dollars, "
                    f"so U.S. exports {'fall' if up else 'rise'} and imports {'rise' if up else 'fall'}.")


def _forex_supply(rng, m, sign, axes):
    """The supply of dollars shifts: people in the United States buy more or less abroad."""
    q2, p2 = m.meet(0, sign * 200)
    if not (0 < p2 < 24 and 0 < q2 < 500 and m.s(0, sign * 200) >= 0 and m.s(500, sign * 200) <= 26):
        raise Degenerate("the shifted supply line leaves the axes")
    stim = graph("The market for U.S. dollars", *axes, 500, 24, [m.demand("D"), m.supply("S1"), m.supply("S2", sign * 200)],
                 x_step=100, y_step=2)
    return _forex_effect(rng, stim, "The supply of dollars shifts from S1 to S2.", m.p, p2)


# =========================================================================== graphs added in the source check
# Every family below draws straight lines that cross on ticks (one tick is `t`
# units of quantity), so each value a question needs can be read exactly.

_SCALES = (10, 20, 50, 100)


def _curve_alt(curves, extra, x_label, x_max, y_label, y_max):
    """A description that names every plotted point of each curve. (The
    figure builder's own description of a curve names only its ends and
    turning points, which is not enough to answer from.)"""
    said = [f"{label} passes through " + ", ".join(f"({_g(x)}, {_g(y)})" for x, y in pts) + "." for label, pts in curves]
    return " ".join(said + list(extra) + [f"Horizontal axis: {x_label}, 0 to {_g(x_max)}.", f"Vertical axis: {y_label}, 0 to {_g(y_max)}."])


def _fits(*values, lo=0, hi=12):
    return all(lo <= v <= hi for v in values)


# --------------------------------------------------------------------------- externalities

@retrying
def mg_externality(rng, d):
    """A market with an external cost or an external benefit: the market
    quantity, the socially optimal quantity, the corrective tax or subsidy,
    and the deadweight loss."""
    t = rng.choice(_SCALES)
    sd, ss, gap, move = rng.choice([(1, 1, 2, 1), (1, 1, 4, 2), (2, 2, 4, 1), (2, 1, 3, 1), (1, 2, 3, 1), (2, 1, 6, 2), (1, 2, 6, 2)])
    cost = rng.random() < 0.5                              # an external cost (pollution) or an external benefit (vaccines)
    km, pm = rng.choice([2, 3, 4]), rng.choice([3, 4, 5, 6, 7])
    ks = km - move if cost else km + move                  # the socially optimal quantity, in ticks
    d0, s0 = pm + sd * km, pm - ss * km                    # where demand and supply meet the price axis
    if not (1 <= ks <= 5 and 1 <= 2 * km - ks <= 5 and _fits(d0, d0 + (0 if cost else gap)) and s0 >= 0
            and _fits(s0 + (gap if cost else 0))):
        raise Degenerate("the lines do not fit the axes")
    qm, qs = km * t, ks * t
    dem, sup = ("MSB", _seg(d0, -sd / t, 6 * t, 12)), ("MSC", _seg(s0, ss / t, 6 * t, 12))
    if cost:
        lines = [dem, ("MPC", _seg(s0, ss / t, 6 * t, 12)), ("MSC", _seg(s0 + gap, ss / t, 6 * t, 12))]
        told = ("Buyers' demand is MSB. Sellers' supply is MPC, their private cost; MSC adds the cost that each unit "
                "imposes on bystanders.")
    else:
        lines = [("MPB", _seg(d0, -sd / t, 6 * t, 12)), ("MSB", _seg(d0 + gap, -sd / t, 6 * t, 12)), sup]
        told = ("Sellers' supply is MSC. Buyers' demand is MPB, their private benefit; MSB adds the benefit that each unit "
                "gives to bystanders.")
    stim = graph("A market with an external " + ("cost" if cost else "benefit"), "Quantity (units)", "Price, cost and benefit ($)",
                 6 * t, 12, lines, x_step=t, y_step=1)
    tool, other = ("tax", "subsidy") if cost else ("subsidy", "tax")
    if d == "easy":
        say = lambda a, b: f"The market produces {a:g} units; the socially optimal quantity is {b:g} units"
        return text(rng, f"{told} With no government action, how much does the market produce, and what quantity is "
                         f"socially optimal?", say(qm, qs),
                    [(say(qs, qm), "The market ignores the effect on bystanders: it produces where its own supply and demand cross."),
                     (say(qm, 2 * qm - qs), f"Counting the external {'cost' if cost else 'benefit'} makes the best quantity "
                                            f"{'smaller' if cost else 'larger'} than the market's, not {'larger' if cost else 'smaller'}."),
                     (say(2 * qm - qs, qm), f"{qm:g} units is where the two private curves cross. That is the market's quantity, not society's best."),
                     (say(qs, qs), f"With no government action the market ignores bystanders and goes on to {qm:g} units." if cost else
                                   f"With no government action the market ignores bystanders and stops at {qm:g} units.")],
                    sub="externalities", est=95, tags=TAGS, stim=stim,
                    why=f"The private curves cross at {qm:g} units. MSB and MSC cross at {qs:g} units, the quantity at which the "
                        f"last unit is worth to everyone exactly what it costs everyone.")
    if d == "medium":
        say = lambda kind, size: f"A {kind} of {_usd(size)} on each unit"
        half = pm + sd * move - pm if cost else ss * move  # how far the market price moves
        return text(rng, f"{told} Which policy would lead this market to the socially optimal quantity?", say(tool, gap),
                    [(say(other, gap), f"A {other} would move the quantity further from the optimum."),
                     (say(tool, half), f"That is the change in the market price. The {tool} must equal the gap between the "
                                       f"private and the social curve, {_usd(gap)}."),
                     (say(other, half), f"A {other} would move the quantity further from the optimum."),
                     (("A ban on making the good", f"The best quantity is {qs:g} units, not zero. Up to there each unit is worth more than it costs everyone.") if cost else
                      ("A law that everyone must buy the good", f"The best quantity is {qs:g} units. Past there a unit costs more than it is worth to everyone."))],
                    sub="externalities", est=95, tags=TAGS, stim=stim,
                    why=f"The external {'cost' if cost else 'benefit'} is the vertical gap between the two "
                        f"{'cost' if cost else 'benefit'} curves, {_usd(gap)} a unit. A {tool} of that size makes the private "
                        f"curve match the social one, and the market moves from {qm:g} to {qs:g} units.")
    dwl, budget = gap * abs(qm - qs) / 2, gap * qs
    if rng.random() < 0.5:
        return _ask(rng, stim, f"{told} What is the deadweight loss when the market is left alone?", _usd(dwl),
                    [(_usd(dwl * 2), "The loss is a triangle: half of base times height."),
                     (_usd(gap * qm), "That is the whole external " + ("cost" if cost else "benefit") + " at the market quantity, not the lost surplus."),
                     (_usd(gap * qm / 2), "The triangle is only as wide as the gap between the market quantity and the optimal one."),
                     (_usd(budget), f"That is what a corrective {tool} would {'raise' if cost else 'cost'}.")],
                    sub="externalities",
                    why=f"The market trades {abs(qm - qs):g} units {'too many' if cost else 'too few'}. On those units the social "
                        f"curves are up to {_usd(gap)} apart: ½ × {abs(qm - qs):g} × {gap:g} = {_usd(dwl)}.")
    return _ask(rng, stim, f"{told} The government sets a {tool} of {_usd(gap)} a unit, and the market moves to the socially "
                           f"optimal quantity. How much does the {tool} {'raise' if cost else 'cost the government'}?", _usd(budget),
                [(_usd(gap * qm), f"Use the quantity traded with the {tool}, {qs:g} units, not the old quantity."),
                 (_usd(dwl), f"That is the deadweight loss the {tool} removes."),
                 (_usd(budget / 2), f"Multiply the {tool} per unit by the quantity traded; this is a rectangle, not a triangle."),
                 (_usd(gap * abs(qm - qs)), "Multiply by every unit traded, not only by the change in quantity.")],
                sub="externalities",
                why=f"{_usd(gap)} on each of {qs:g} units is {_usd(budget)}.")


# --------------------------------------------------------------------------- a tax and its wedge

@retrying
def mg_tax(rng, d):
    """A per-unit tax on sellers: the two prices, who bears it, revenue and deadweight loss."""
    t = rng.choice(_SCALES)
    sd, ss, move = rng.choice([(1, 1, 1), (2, 1, 1), (1, 2, 1), (1, 1, 2), (2, 2, 1), (3, 1, 1), (1, 3, 1), (2, 1, 2), (1, 2, 2)])
    k0, p0 = rng.choice([3, 4, 5]), rng.choice([4, 5, 6, 7])
    tax, k1 = (sd + ss) * move, k0 - move
    pb, ps = p0 + sd * move, p0 - ss * move                # what buyers pay and what sellers keep
    d0, s0 = p0 + sd * k0, p0 - ss * k0
    if not (k1 >= 1 and _fits(d0) and s0 >= 0 and ps >= 1):
        raise Degenerate("the lines do not fit the axes")
    q0, q1 = k0 * t, k1 * t
    stim = graph("A market before and after a tax on sellers", "Quantity (units)", "Price ($)", 6 * t, 12,
                 [("D", _seg(d0, -sd / t, 6 * t, 12)), ("S", _seg(s0, ss / t, 6 * t, 12)),
                  ("S + tax", _seg(s0 + tax, ss / t, 6 * t, 12), {"dashed": True})], x_step=t, y_step=1)
    told = f"A tax of {_usd(tax)} a unit is collected from sellers, which moves supply from S to the dashed line, S + tax."
    if d == "easy":
        if p0 - tax < 1:
            raise Degenerate("sellers could not bear the whole tax")
        say = lambda a, b, q: f"Buyers pay {_usd(a)}, sellers keep {_usd(b)}, and {q:g} units are sold"
        return text(rng, f"{told} With the tax, what price do buyers pay, what do sellers keep after the tax, and how much is sold?",
                    say(pb, ps, q1),
                    [(say(p0 + tax, p0, q1), f"The price does not rise by the whole tax: at {q1:g} units buyers will pay only {_usd(pb)}."),
                     (say(p0 + tax, p0, q0), "The price does not rise by the whole tax, and the quantity falls: find where D meets S + tax."),
                     (say(pb, ps, q0), "The prices are right. Read the quantity where D meets S + tax, not at the old crossing."),
                     (say(p0, p0 - tax, q0), f"Sellers pass part of the tax on: the price buyers pay rises from {_usd(p0)} to {_usd(pb)}, and fewer units sell.")],
                    sub="taxes", est=95, tags=TAGS, stim=stim,
                    why=f"D meets S + tax at {q1:g} units and {_usd(pb)}. Sellers keep {_usd(pb)} − {_usd(tax)} = {_usd(ps)}, "
                        f"the price on S at {q1:g} units.")
    if d == "medium":
        cents = lambda v: f"${v:.2f}" if v != int(v) else _usd(v)
        say = lambda b, s: f"Buyers bear {cents(b)} of each {_usd(tax)} and sellers bear {cents(s)}"
        bb, sb = pb - p0, p0 - ps
        part = rng.choice([1, 3]) * tax / 4                 # an unequal split, wrong when the tax is shared equally
        steeper = ("D is the steeper curve, so buyers bear more." if sd > ss else "S is the steeper curve, so sellers bear more." if ss > sd else
                   "The curves are equally steep, so the two sides share the tax equally.")
        wrong = [(say(tax, 0), "The price buyers pay rises by less than the tax."),
                 (say(0, tax), f"Sellers pass part of the tax on: the price rises from {_usd(p0)} to {_usd(pb)}."),
                 (say(sb, bb) if sb != bb else say(part, tax - part), f"Compare each side's price with {_usd(p0)}, the price before the tax."),
                 (say(tax / 2, tax / 2) if sb != bb else say(tax - part, part),
                  "The sides share a tax equally only when the two curves are equally steep." if sb != bb else
                  f"Compare each side's price with {_usd(p0)}, the price before the tax.")]
        return text(rng, f"{told} How is the burden of the tax divided?", say(bb, sb), wrong,
                    sub="taxes", est=95, tags=TAGS, stim=stim,
                    why=f"Before the tax the price was {_usd(p0)}. Buyers now pay {_usd(pb)}, {_usd(bb)} more; sellers keep "
                        f"{_usd(ps)}, {_usd(sb)} less. {steeper}")
    revenue, dwl = tax * q1, tax * (q0 - q1) / 2
    if rng.random() < 0.5:
        return _ask(rng, stim, f"{told} How much revenue does the tax raise?", _usd(revenue),
                    [(_usd(tax * q0), "Use the quantity sold with the tax, not the quantity before it."),
                     (_usd(dwl), "That is the deadweight loss, not the revenue."),
                     (_usd(pb * q1), "That is what buyers spend; the government collects only the tax on each unit."),
                     (_usd(revenue / 2), "Revenue is a rectangle: the tax times the quantity sold.")],
                    sub="taxes", why=f"{_usd(tax)} × {q1:g} units = {_usd(revenue)}.")
    return _ask(rng, stim, f"{told} What is the deadweight loss of the tax?", _usd(dwl),
                [(_usd(dwl * 2), "The loss is a triangle: half of base times height."),
                 (_usd(revenue), "That is the tax revenue, which is transferred, not lost."),
                 (_usd(tax * q0 / 2), "The triangle is as wide as the fall in quantity, not as the old quantity."),
                 (_usd((pb - p0) * (q0 - q1) / 2), "The triangle's height is the whole tax, not only the rise in the buyers' price.")],
                sub="taxes", why=f"The quantity falls from {q0:g} to {q1:g} units: ½ × {q0 - q1:g} × {tax:g} = {_usd(dwl)}.")


# --------------------------------------------------------------------------- a labor market with one employer

@retrying
def mg_labor(rng, d):
    """A monopsony: labor supply, marginal factor cost and marginal revenue product."""
    t = rng.choice([10, 20, 40, 50, 100, 200])
    a = rng.choice([2, 4, 6, 8])                           # the wage at which supply starts
    s, fall = 2, 2                                         # supply rises $2 a tick, MRP falls $2 a tick
    top = a + 12                                           # MRP at zero workers
    km, kc = 2, 3                                          # MFC = MRP at 2 ticks; S = MRP at 3 ticks
    wm, wc, mrp = a + s * km, a + s * kc, top - fall * km
    lm, lc = km * t, kc * t
    stim = graph("A labor market with a single employer", "Quantity of labor (workers)", "Wage and revenue ($ per hour)", 6 * t, 20,
                 [("S", _seg(a, s / t, 6 * t, 20)), ("MFC", _seg(a, 2 * s / t, 6 * t, 20)), ("MRP", _seg(top, -fall / t, 6 * t, 20))],
                 x_step=t, y_step=2)
    told = "One firm is the only employer in this labor market. S is the supply of labor, MFC the firm's marginal factor cost and MRP its marginal revenue product."
    if d == "easy":
        under = lambda n: (n, f"{n:,g} workers", f"At {n:,g} workers MRP is still above MFC: one more worker would add to profit.")
        over = lambda n: (n, f"{n:,g} workers", f"At {n:,g} workers MFC is above MRP: the last workers cost more than they bring in.")
        picks = spread(rng, lm, f"{lm:,g} workers", [
            (lc, f"{lc:,g} workers", "That is where supply meets MRP: the number a competitive labor market would employ."),
            under(t), over(4 * t), under(1.5 * t), over(5 * t), under(0.5 * t), over(6 * t), under(0.75 * t), over(3.5 * t)])
        return text(rng, f"{told} How many workers does the firm hire to maximize profit?", f"{lm:,g} workers", picks,
                    sub="factor_markets", est=95, tags=TAGS, stim=stim, why=f"The firm hires until the last worker adds as much to revenue as to cost: MFC = MRP at {lm:,g} workers.")
    if d == "medium":
        pair = lambda w, n: f"{_usd(w)} an hour, with {n:,g} workers hired"
        return text(rng, f"{told} What wage does the firm pay, and how many workers does it hire?", pair(wm, lm),
                    [(pair(mrp, lm), f"That is MRP at {lm:,g} workers. The firm pays only what the supply curve requires at that quantity."),
                     (pair(wc, lc), "That is where supply meets MRP, the outcome of a competitive labor market."),
                     (pair(wm, lc), "The quantity is set where MFC meets MRP; the wage is then read from S at that quantity."),
                     (pair(wc, lm), f"{_usd(wc)} is the competitive wage. S shows that {lm:,g} workers will come for {_usd(wm)}.")],
                    sub="factor_markets", est=95, tags=TAGS, stim=stim,
                    why=f"MFC = MRP at {lm:,g} workers. The supply curve shows that {lm:,g} workers will work for {_usd(wm)} an hour, so "
                        f"that is the wage, well below their MRP of {_usd(mrp)}.")
    if rng.random() < 0.5:
        say = lambda w1, w2, n1, n2: f"It pays {_usd(w1)} where a competitive market would pay {_usd(w2)}, and hires {n1:,g} workers where it would hire {n2:,g}"
        return text(rng, f"{told} How does this firm's choice compare with the outcome of a competitive labor market?", say(wm, wc, lm, lc),
                    [(say(wc, wm, lc, lm), "A single employer holds wages and employment down, not up."),
                     (say(mrp, wc, lm, lc), f"The firm pays the wage on the supply curve at {lm:,g} workers, {_usd(wm)}, not their MRP."),
                     (say(wm, wc, lc, lm), "Lower pay goes with fewer workers hired, not more."),
                     (f"It pays {_usd(wc)}, the same as a competitive market would, but hires {lm:,g} workers where it would hire {lc:,g}",
                      f"To get {lm:,g} workers it needs to pay only the wage on the supply curve there, {_usd(wm)}.")],
                    sub="factor_markets", est=95, tags=TAGS, stim=stim,
                    why=f"The firm stops at {lm:,g} workers (MFC = MRP) and pays {_usd(wm)}. A competitive market would reach "
                        f"S = MRP: {lc:,g} workers at {_usd(wc)}.")
    say = lambda n: f"{n:,g} workers, {'more than' if n > lm else 'fewer than' if n < lm else 'the same as'} before"
    fixed = f"At a fixed wage of {_usd(wc)} each extra worker costs just {_usd(wc)}, so the firm hires until MRP falls to that."
    fewer = "Against a single employer, a minimum wage up to the competitive level raises employment."
    more = f"The firm hires only while MRP is at least the wage: MRP equals {_usd(wc)} at {lc:,g} workers."
    short = f"At {2.5 * t:,g} workers MRP is still above {_usd(wc)}: one more worker would add to profit."
    picks = spread(rng, lc, say(lc), [(lm, say(lm), fixed), (4 * t, say(4 * t), more), (t, say(t), fewer), (5 * t, say(5 * t), more),
                                      (1.5 * t, say(1.5 * t), fewer), (6 * t, say(6 * t), more), (2.5 * t, say(2.5 * t), short),
                                      (3.5 * t, say(3.5 * t), more)])
    return text(rng, f"{told} The government sets a minimum wage of {_usd(wc)} an hour. How many workers does the firm now hire?",
                say(lc), picks, sub="factor_markets", est=95, tags=TAGS, stim=stim,
                why=f"With the wage fixed at {_usd(wc)}, hiring one more worker no longer raises everyone's pay, so the firm's "
                    f"marginal factor cost is {_usd(wc)}. MRP equals {_usd(wc)} at {lc:,g} workers, up from {lm:,g}.")


# --------------------------------------------------------------------------- the Phillips curve

@retrying
def ag_phillips(rng, d):
    """Short-run and long-run Phillips curves: long-run equilibrium, gaps,
    moves along the short-run curve, and what shifts it."""
    un, pi, k = rng.choice([4, 5, 6]), rng.choice([3, 4, 5]), rng.choice([1, 2])
    sign = rng.choice([1, -1]) if d == "hard" else 1       # hard: demand rose (+1) or fell (-1), and the curve follows
    names = dict(zip("ABCDE", rng.sample(["J", "K", "L", "M", "N"], 5)))     # letters that carry no hint
    at = {"A": (un, pi),                                   # long-run equilibrium
          "B": (un - k, pi + k),                           # on SRPC, unemployment below the natural rate
          "C": (un + k, pi - k),                           # on SRPC, unemployment above the natural rate
          "D": (un, pi + sign * k),                        # on LRPC, where expectations have caught up
          "E": (un, pi - sign * k)}                        # on LRPC, on the other side of long-run equilibrium
    lines = [("SRPC", _seg(pi + un, -1, 10, 10))]
    if d == "hard":                                        # the lower curve is named below its left part: at its end the other curve is in the way
        ends = {"SRPC1": pi + un, "SRPC2": pi + un + sign * k}
        low = min(ends.values())
        lines = [(name, _seg(s, -1, 10, 10), {"label_at": [1.4, s - 3.2]} if s == low else {}) for name, s in ends.items()]
    stim = graph("Phillips curves", "Unemployment rate (%)", "Inflation rate (%)", 10, 10, lines, x_step=1, y_step=1,
                 vlines=[{"x": un, "label": "LRPC"}], points=[{"x": x, "y": y, "label": names[n]} for n, (x, y) in at.items()])
    place = lambda n: f"Point {names[n]}: {at[n][0]:g}% unemployment and {at[n][1]:g}% inflation"
    others = lambda n, notes: [(place(m), notes[m]) for m in "ABCDE" if m != n]
    if d == "easy":
        return text(rng, "At which point is this economy in long-run equilibrium?", place("A"),
                    others("A", {"B": "That point is on SRPC but to the left of LRPC: unemployment is below its natural rate.",
                                 "C": "That point is on SRPC but to the right of LRPC: unemployment is above its natural rate.",
                                 "D": "That point is on LRPC but above SRPC, the short-run curve drawn here.",
                                 "E": "That point is on LRPC but below SRPC, the short-run curve drawn here."}),
                    sub="phillips_curve", est=90, tags=TAGS, stim=stim,
                    why=f"Long-run equilibrium is where SRPC crosses LRPC: unemployment is at its natural rate, {un:g}%, and "
                        f"inflation is {pi:g}%.")
    if d == "medium":
        ask, right, why = rng.choice([
            ("At which point is the economy in a recessionary gap?", "C",
             "Unemployment above the natural rate means output is below full employment."),
            ("At which point is the economy in an inflationary gap?", "B",
             "Unemployment below the natural rate means output is above full employment."),
            (f"The economy starts at point {names['A']}, and aggregate demand rises. To which point does it move in the short run?", "B",
             "More spending lowers unemployment and raises inflation: a move up along SRPC."),
            (f"The economy starts at point {names['A']}, and aggregate demand falls. To which point does it move in the short run?", "C",
             "Less spending raises unemployment and lowers inflation: a move down along SRPC.")])
        notes = {"A": "That is long-run equilibrium: unemployment is at its natural rate.",
                 "B": "There unemployment is below the natural rate: an inflationary gap, reached when aggregate demand rises.",
                 "C": "There unemployment is above the natural rate: a recessionary gap, reached when aggregate demand falls.",
                 "D": "That point is above SRPC, and there unemployment is at its natural rate, so there is no gap.",
                 "E": "That point is below SRPC, and there unemployment is at its natural rate, so there is no gap."}
        return text(rng, ask, place(right), others(right, notes), sub="phillips_curve", est=95, tags=TAGS, stim=stim,
                    why=f"{place(right)}. {why}")
    short = "B" if sign > 0 else "C"                       # where the demand change takes the economy first
    if rng.random() < 0.5:
        kinds = [("A rise in the inflation that people expect", "A fall in the inflation that people expect"),
                 ("A sudden rise in the price of oil", "A sudden fall in the price of oil")]
        rng.shuffle(kinds)
        (up, down), (up2, down2) = kinds
        cause, reverse, reverse2 = (up, down, down2) if sign > 0 else (down, up, up2)
        result = f"at {un:g}% unemployment, inflation is {pi + sign * k:g}% where it was {pi:g}%"
        wrong_way = f"That would shift the curve {'down' if sign > 0 else 'up'}, not {'up' if sign > 0 else 'down'}."
        return text(rng, "Which event would shift the short-run Phillips curve from SRPC1 to SRPC2, and what does the shift mean?",
                    f"{cause}; {result}",
                    [(f"{reverse}; {result}", wrong_way), (f"{reverse2}; {result}", wrong_way),
                     (f"A {'rise' if sign > 0 else 'fall'} in the natural rate of unemployment; {result}",
                      f"That would move LRPC, which still stands at {un:g}%."),
                     (f"A {'fall' if sign > 0 else 'rise'} in the natural rate of unemployment; {result}",
                      f"The natural rate has not changed: LRPC still stands at {un:g}%.")],
                    sub="phillips_curve", est=95, tags=TAGS, stim=stim,
                    why=f"Supply shocks and changes in expected inflation shift the short-run curve. SRPC2 lies {k:g} point"
                        f"{'s' if k > 1 else ''} {'above' if sign > 0 else 'below'} SRPC1 at every rate of unemployment.")
    notes = {"A": "Expected inflation has changed, so the economy does not return to its old rate of inflation.",
             "B": "Unemployment cannot stay away from its natural rate once expectations adjust.",
             "C": "Unemployment cannot stay away from its natural rate once expectations adjust.",
             "D": "", "E": f"Spending {'rose' if sign > 0 else 'fell'}, so inflation settles {'above' if sign > 0 else 'below'} its old rate, not {'below' if sign > 0 else 'above'} it."}
    return text(rng, f"Aggregate demand {'rose' if sign > 0 else 'fell'}, moving the economy from point {names['A']} to point "
                     f"{names[short]}. If spending stays at its new level and people come to expect the new rate of inflation, "
                     f"where does the economy settle in the long run?", place("D"), others("D", notes),
                sub="phillips_curve", est=95, tags=TAGS, stim=stim,
                why=f"Once {at[short][1]:g}% inflation is expected, the short-run curve shifts to SRPC2 and unemployment returns to its "
                    f"natural rate. That is point {names['D']}, at {un:g}% unemployment and {at['D'][1]:g}% inflation.")


# --------------------------------------------------------------------------- the market for reserves

def _pc(v):
    return f"{v:g}%"


@retrying
def ag_reserves(rng, d):
    """The reserve market: a demand for reserves that is flat at the discount
    rate, slopes down, and is flat again at the interest rate paid on
    reserves; a vertical supply set by the central bank."""
    ior = rng.choice([2, 3, 4, 5])
    disc = ior + 2
    xa, xb = rng.choice([(100, 300), (200, 400)])          # the sloping part: 1 point per $100 billion
    ample = rng.random() < 0.5
    r1 = rng.choice([x for x in (xb + 100, xb + 200) if x <= 500]) if ample else xa + 100
    rate = lambda x: disc if x <= xa else ior if x >= xb else disc - (x - xa) / 100
    told = (f"DR is banks' demand for reserves and SR the supply set by the central bank. The discount rate is {_pc(disc)}, "
            f"and the central bank pays {_pc(ior)} interest on reserves.")

    def fig(*supplies):
        return F.stimulus(F.graph("The market for bank reserves", "Quantity of reserves ($ billions)", "Interest rate (%)",
                                  (0, 600, 100), (0, 8, 1),
                                  lines=[F.line("DR", [(0, disc), (xa, disc), (xb, ior), (600, ior)])] +
                                        [F.line(name, [(x, 0), (x, 8)]) for name, x in supplies]))
    if d == "easy":
        p1 = rate(r1)
        off = lambda r: f"SR stands at ${r1:g} billion, and there DR is at {_pc(p1)}, not at {_pc(r)}."
        return _ask(rng, fig(("SR", r1)), f"{told} What is the policy rate, the rate at which banks lend reserves to one another overnight?",
                    _pc(p1),
                    [(_pc(disc), "That is the discount rate, the top of the demand curve; the policy rate is where SR crosses DR."),
                     (_pc(ior), "That is the interest paid on reserves, the floor of DR. SR crosses DR higher up."),
                     (_pc(r1 / 100), "Read the interest rate on the vertical axis, not the quantity of reserves."),
                     *[(_pc(r), off(r)) for r in (p1 - 1, p1 + 1, p1 - 2, p1 + 2, p1 + 3, p1 - 3) if 0 < r <= 8]],
                    sub="reserve_market", redo=True, why=f"SR stands at ${r1:g} billion and crosses DR at {_pc(p1)}.")
    if d == "medium":
        step = rng.choice([1, -1])
        now = rate(r1)
        goal = now + step
        pay = lambda a, b: f"{'Raise' if b > a else 'Lower'} the interest rate it pays on reserves from {_pc(a)} to {_pc(b)}"
        sell, buy = "Sell bonds to remove $100 billion of reserves", "Buy bonds to add $100 billion of reserves"
        if ample:
            right = pay(ior, goal)
            flat = f"SR would still cross the flat part of DR, so the rate would stay at {_pc(ior)}."
            wrong = [(pay(ior, ior - step), "That would move the policy rate the other way."), (sell, flat), (buy, flat),
                     (f"{'Raise' if step > 0 else 'Lower'} the discount rate from {_pc(disc)} to {_pc(disc + step)}",
                      "That moves the top of DR. With ample reserves SR crosses DR at the bottom, on the flat part.")]
            why = (f"Reserves are ample: SR crosses DR where it is flat, at the rate paid on reserves. Banks will not lend "
                   f"for less than they can earn at the central bank, so moving that rate to {_pc(goal)} moves the policy rate "
                   f"with it. A $100 billion change in reserves leaves SR on the flat part.")
        else:
            right, other = (sell, buy) if step > 0 else (buy, sell)
            still = f"SR crosses the sloping part of DR, above the interest paid on reserves, so the policy rate would stay at {_pc(now)}."
            wrong = [(other, f"That would move the policy rate to {_pc(now - step)}."), (pay(ior, ior + 1), still), (pay(ior, ior - 1), still),
                     (right.replace("$100 billion", "$50 billion"), f"That is half the change needed: the rate would reach only {_pc(now + step / 2)}.")]
            why = (f"Reserves are limited: SR crosses the sloping part of DR, where the rate changes by 1 point for each $100 billion. "
                   f"Moving SR from ${r1:g} to ${r1 - 100 * step:g} billion takes the policy rate from {_pc(now)} to {_pc(goal)}.")
        return text(rng, f"{told} The central bank wants the policy rate to move from {_pc(now)} to {_pc(goal)}. Which action would do it?",
                    right, wrong, sub="reserve_market", est=95, tags=TAGS, stim=fig(("SR", r1)), why=why)
    buys = rng.random() < 0.5
    r2 = r1 + (100 if buys else -100)
    p1, p2 = rate(r1), rate(r2)
    say = lambda a, b: f"It remains level at {_pc(a)}" if a == b else f"It {'rises' if b > a else 'falls'} from {_pc(a)} to {_pc(b)}"
    seen = (f"SR1 and SR2 both cross the flat part of DR, where the rate equals the {_pc(ior)} paid on reserves." if p1 == p2 else
            f"SR1 crosses DR at {_pc(p1)} and SR2 crosses it at {_pc(p2)}.")

    def note(b):
        if p1 == p2:
            return (f"{'More' if buys else 'Fewer'} reserves {'lower' if buys else 'raise'} the rate only on the sloping part of DR. {seen}" if (b < p1) == buys else
                    f"{'Buying' if buys else 'Selling'} bonds {'adds' if buys else 'removes'} reserves, which cannot {'raise' if buys else 'lower'} the rate. {seen}")
        if b == p1:
            return f"That happens when both supply lines cross the flat part of DR. {seen}"
        return (f"{'Adding' if buys else 'Removing'} reserves moves the rate the other way. {seen}" if (b > p1) != (p2 > p1) else
                f"The direction is right, but the size is not. {seen}")
    wrong = [(say(p1, b), note(b)) for b in (p1 + 1, p1 - 1, p1, p1 - 2 if buys else p1 + 2, p1 + 2 if buys else p1 - 2, p1 + 3)
             if b != p2 and b > 0]
    return text(rng, f"{told} The central bank {'buys' if buys else 'sells'} $100 billion of bonds, which moves the supply of "
                     f"reserves from SR1 to SR2. What happens to the policy rate?", say(p1, p2), wrong,
                sub="reserve_market", est=95, tags=TAGS, stim=fig(("SR1", r1), ("SR2", r2)),
                why=seen + (" With ample reserves, changing their quantity does not move the rate." if p1 == p2 else
                            " With limited reserves, the quantity of reserves sets the rate."))


# --------------------------------------------------------------------------- a competitive firm's cost curves

# Costs at 1, 2, 4, 6 and 8 ticks of output. At every tick listed for both curves, ATC − AVC is the same fixed cost
# divided by the quantity; MC passes through the lowest point of AVC (2 ticks) and of ATC (6 ticks).
_FIRM = [  # (top of the cost axis, its step, MC, AVC, ATC, a price below every AVC)
    (28, 2, [(1, 3), (2, 4), (4, 10), (6, 16), (8, 28)], [(1, 7), (2, 4), (4, 6), (6, 8), (8, 12)], [(2, 28), (4, 18), (6, 16), (8, 18)], 2),
    (14, 1, [(1, 1.5), (2, 2), (4, 5), (6, 8), (8, 14)], [(1, 3.5), (2, 2), (4, 3), (6, 4), (8, 6)], [(2, 14), (4, 9), (6, 8), (8, 9)], 1),
    (42, 3, [(1, 4.5), (2, 6), (4, 15), (6, 24), (8, 42)], [(1, 10.5), (2, 6), (4, 9), (6, 12), (8, 18)], [(2, 42), (4, 27), (6, 24), (8, 27)], 3),
]


@retrying
def mg_firm(rng, d):
    """A price-taking firm's MC, ATC and AVC with a price line: output,
    profit or loss, the shutdown decision and long-run entry or exit."""
    t = rng.choice(_SCALES)
    y_max, y_step, mc, avc, atc, low = rng.choice(_FIRM)
    MC, AVC, ATC = dict(mc), dict(avc), dict(atc)
    case = rng.choice({"easy": ["profit", "even", "loss"], "medium": ["profit", "profit", "loss", "loss", "even"],
                       "hard": ["loss", "shut", "profit", "loss"]}[d])
    k = {"profit": 8, "even": 6, "loss": 4, "shut": 0}[case]
    price = MC[k] if k else low
    q = k * t
    scale = lambda pts: [(x * t, y) for x, y in pts]
    stim = F.stimulus(F.graph("A competitive firm's cost curves", "Quantity (units)", "Price and cost ($ per unit)",
                              (0, 10 * t, 2 * t), (0, y_max, y_step),
                              lines=[F.line("MC", scale(mc), curve=True), F.line("ATC", scale(atc), curve=True),
                                     F.line("AVC", scale(avc), curve=True)],
                              hlines=[{"y": price, "label": "P"}],
                              alt=_curve_alt([("MC", scale(mc)), ("ATC", scale(atc)), ("AVC", scale(avc))],
                                             [f"A dashed horizontal line marks P at {_g(price)}."],
                                             "Quantity (units)", 10 * t, "Price and cost ($ per unit)", y_max)))
    told = f"This firm sells in a perfectly competitive market at the price shown by the dashed line P, {_usd(price)}."
    if d == "easy":
        find = lambda x: (f"At {x * t:g} units marginal cost is still below {_usd(price)}: one more unit would add to profit." if x < k else
                          f"At {x * t:g} units marginal cost is above {_usd(price)}: the last units cost more than they bring in.")
        notes = {6: "That is where average total cost is lowest. The firm produces where marginal cost equals the price.",
                 2: "That is where average variable cost is lowest. The firm produces where marginal cost equals the price."}
        picks = spread(rng, q, f"{q:g} units", [(x * t, f"{x * t:g} units", notes.get(x) or find(x)) for x in (6, 2, 4, 8, 10, 5, 9, 3, 7, 1)])
        return text(rng, f"{told} How many units does it produce to do as well as it can?", f"{q:g} units", picks,
                    sub="cost_curves", est=95, tags=TAGS, stim=stim,
                    why=f"A price-taking firm produces where marginal cost equals the price: MC reaches {_usd(price)} at {q:g} units.")
    fixed = (ATC[4] - AVC[4]) * 4 * t
    if d == "medium":
        gain = (price - ATC[k]) * q
        zero = "Zero economic profit"
        right = zero if case == "even" else f"A {'profit' if gain > 0 else 'loss'} of {_usd(abs(gain))}"
        pool = [(f"A profit of {_usd((price - AVC[k]) * q)}", "Profit per unit is price minus average total cost, not average variable cost."),
                (f"A loss of {_usd(fixed)}", "That is the firm's fixed cost, which it would lose by producing nothing."),
                (f"A profit of {_usd(price * q)}", "That is total revenue; subtract total cost."),
                (zero, f"Compare the price with average total cost at {q:g} units."),
                (f"A {'loss' if gain > 0 else 'profit'} of {_usd(abs(gain) or fixed / 2)}", "Compare the price with average total cost to see the sign.")]
        pool = [w for w in pool if w[0] != right]
        rng.shuffle(pool)
        return text(rng, f"{told} What is its economic profit or loss at its best output?", right, pool[:util.OPTION_COUNT - 1],
                    sub="cost_curves", est=95, tags=TAGS, stim=stim,
                    why=f"It produces {q:g} units, where MC = P. Average total cost there is {_usd(ATC[k])}: "
                        f"({price:g} − {ATC[k]:g}) × {q:g} = {_usd(gain) if gain >= 0 else '−' + _usd(-gain)}.")
    floor, best = AVC[2], ATC[6]                             # the lowest AVC and the lowest ATC
    if case == "shut":
        return text(rng, f"{told} What should the firm do in the short run?",
                    f"Shut down: the price is below its lowest average variable cost, {_usd(floor)}",
                    [(f"Produce {2 * t:g} units, where average variable cost is lowest", f"Every unit would bring in {_usd(price)} and add at least {_usd(floor)} of variable cost."),
                     (f"Produce {6 * t:g} units, where average total cost is lowest", f"Every unit would bring in {_usd(price)} and add more than that in variable cost."),
                     (f"Shut down: the price is below average total cost, {_usd(best)}, though above average variable cost", f"The price, {_usd(price)}, is below every point of AVC."),
                     ("Produce as before, since it must pay its fixed cost whether it runs or not", "It owes the fixed cost either way. Producing would add a loss on every unit to it.")],
                    sub="cost_curves", est=95, tags=TAGS, stim=stim,
                    why=f"At {_usd(price)} the firm cannot cover even its variable cost at any output, since AVC never falls below "
                        f"{_usd(floor)}. Producing nothing limits its loss to its fixed cost.")
    if case == "loss" and rng.random() < 0.5:
        return text(rng, f"{told} What should the firm do in the short run?",
                    f"Produce {q:g} units: the price covers average variable cost, {_usd(AVC[k])}, though not average total cost, {_usd(ATC[k])}",
                    [(f"Shut down: the price is below average total cost at every output, so each unit sold adds to the loss", "A unit that brings in more than its variable cost reduces the loss."),
                     (f"Produce {6 * t:g} units: average total cost is lowest there, {_usd(best)}, so the loss on each unit is smallest", "The firm produces where MC equals the price, not where ATC is lowest."),
                     (f"Shut down: the price is below average variable cost, {_usd(AVC[k])}, so it cannot pay its workers or suppliers", f"The price, {_usd(price)}, is above AVC at {q:g} units."),
                     (f"Produce {8 * t:g} units: the more it makes, the thinner its fixed cost is spread over them", f"Past {q:g} units each unit costs more than {_usd(price)} to make, and brings in only {_usd(price)}.")],
                    sub="cost_curves", est=95, tags=TAGS, stim=stim,
                    why=f"MC = P at {q:g} units. Producing loses ({ATC[k]:g} − {price:g}) × {q:g} = {_usd((ATC[k] - price) * q)}; shutting "
                        f"down would lose the whole fixed cost, {_usd(fixed)}.")
    enter = case == "profit"
    say = lambda verb, way, to: f"Firms {verb} the market, and the price {way} until it reaches {_usd(to)}"
    return text(rng, f"{told} Every firm in the market has these costs, and firms can enter or leave freely. What happens in the long run?",
                say("enter", "falls", best) if enter else say("leave", "rises", best),
                [(say("leave", "rises", best) if enter else say("enter", "falls", best),
                  f"Firms here are {'earning profits, which attract entry' if enter else 'taking losses, which drive some out'}."),
                 (say("enter", "falls", floor) if enter else say("leave", "rises", MC[8]),
                  f"The price settles at the lowest point of ATC, {_usd(best)}, where economic profit is zero."),
                 (f"No firm enters or leaves the market, and the price stays where it is now, at {_usd(price)}",
                  f"At {_usd(price)} firms earn {'a profit' if enter else 'a loss'}, so the number of firms changes."),
                 (say("enter", "rises", price + y_step) if enter else say("leave", "falls", floor),
                  "More firms means more supply, which lowers the price." if enter else "Fewer firms means less supply, which raises the price.")],
                sub="cost_curves", est=95, tags=TAGS, stim=stim,
                why=f"At {_usd(price)} price is {'above' if enter else 'below'} average total cost, so firms {'enter' if enter else 'leave'}. "
                    f"Supply {'rises' if enter else 'falls'} and the price moves to the minimum of ATC, {_usd(best)}, where profit is zero.")


# --------------------------------------------------------------------------- a monopolist with a fixed cost

@retrying
def mg_monopoly_cost(rng, d):
    """A monopolist with constant marginal cost and a fixed cost: price and
    average total cost, the profit rectangle, and marginal-cost pricing."""
    t = rng.choice(_SCALES)
    sd, km = rng.choice([(2, 2), (1, 3)])                  # demand falls sd dollars a tick; MR = MC at km ticks
    c = rng.choice([2, 3, 4] if sd == 2 else [2, 3, 4, 5, 6])
    h = rng.choice([2, 4, 6] if sd == 2 else [2, 4])       # ATC is h dollars above MC at the monopoly quantity
    a = c + 2 * sd * km
    pm, atc_m, kc = c + sd * km, c + h, 2 * km
    qm, qc, fixed = km * t, kc * t, h * km * t
    atc = [(k * t, round(c + h * km / k, 2)) for k in range(1, 7) if c + h * km / k <= 12]
    stim = F.stimulus(F.graph("A monopolist with a fixed cost", "Quantity (units)", "Price and cost ($)", (0, 6 * t, t), (0, 12, 1),
                              lines=[F.line("D", _seg(a, -sd / t, 6 * t, 12)), F.line("MR", _seg(a, -2 * sd / t, 6 * t, 12)),
                                     F.line("MC", [(0, c), (6 * t, c)]), F.line("ATC", atc, curve=True)], legend=True,
                              alt=_curve_alt([("D", _seg(a, -sd / t, 6 * t, 12)), ("MR", _seg(a, -2 * sd / t, 6 * t, 12)),
                                              ("MC", [(0, c), (6 * t, c)]), ("ATC", atc)], [], "Quantity (units)", 6 * t,
                                             "Price and cost ($)", 12)))
    gain = (pm - atc_m) * qm
    if d == "easy":
        say = lambda p, x: f"It charges {_usd(p)}, and its average total cost is {_usd(x)}"
        return text(rng, "At its profit-maximizing output, what price does this monopolist charge, and what is its average total cost?",
                    say(pm, atc_m),
                    [(say(c, atc_m), "That price is marginal cost. The monopolist charges the price on D at the quantity where MR = MC."),
                     (say(pm, c), "That is marginal cost. Read ATC at the quantity where MR = MC."),
                     (say(pm, c + h / 2), f"That is ATC at {qc:g} units, where D meets MC, not at the monopolist's {qm:g} units."),
                     (say(c, c + h / 2), f"Those are the price and ATC at {qc:g} units, where D meets MC: the efficient output, not the monopolist's.")],
                    sub="monopoly", est=95, tags=TAGS, stim=stim,
                    why=f"MR = MC at {qm:g} units. Above that quantity D is at {_usd(pm)} and ATC at {_usd(atc_m)}.")
    if d == "medium":
        zero = "Zero economic profit"
        right = zero if gain == 0 else f"A {'profit' if gain > 0 else 'loss'} of {_usd(abs(gain))}"
        pool = [(f"A profit of {_usd((pm - c) * qm)}", "That leaves out the fixed cost: use average total cost, not marginal cost."),
                (f"A profit of {_usd(pm * qm)}", "That is total revenue; subtract total cost."),
                (zero, f"Compare the price with average total cost at {qm:g} units."),
                (f"A {'loss' if gain >= 0 else 'profit'} of {_usd(abs(gain) or fixed)}", "Compare the price with average total cost to see the sign."),
                (f"A loss of {_usd(fixed)}", "That is the fixed cost alone."),
                (f"A profit of {_usd(c * qm)}", "That is the variable cost: marginal cost times the quantity."),
                (f"A loss of {_usd(atc_m * qm)}", "That is the total cost. Set it against total revenue.")]
        pool = [w for i, w in enumerate(pool) if w[0] != right and w[0] not in [x[0] for x in pool[:i]]]
        rng.shuffle(pool)
        return text(rng, "What is this monopolist's economic profit or loss at its profit-maximizing output?", right, pool[:util.OPTION_COUNT - 1],
                    sub="monopoly", est=95, tags=TAGS, stim=stim,
                    why=f"It sells {qm:g} units at {_usd(pm)}, and each costs {_usd(atc_m)} on average: ({pm:g} − {atc_m:g}) × {qm:g} = "
                        f"{_usd(gain) if gain >= 0 else '−' + _usd(-gain)}.")
    if rng.random() < 0.5:
        say = lambda q, end: f"It sells {q:g} units and {end}"
        return text(rng, "A regulator orders this monopolist to charge a price equal to its marginal cost. What is the result?",
                    say(qc, f"takes a loss of {_usd(fixed)}"),
                    [(say(qc, "earns zero economic profit"), f"At {qc:g} units ATC is {_usd(c + h / 2)}, above the price of {_usd(c)}."),
                     (say(qm, f"takes a loss of {_usd(fixed)}"), f"At a price of {_usd(c)} buyers take {qc:g} units: read the quantity where D meets MC."),
                     (say(qc, f"earns a profit of {_usd(abs(gain) or fixed)}"), f"The price, {_usd(c)}, is below average total cost, {_usd(c + h / 2)}."),
                     (say(qm, "earns zero economic profit"), f"At a price of {_usd(c)} buyers take {qc:g} units, and ATC there is {_usd(c + h / 2)}.")],
                    sub="monopoly", est=95, tags=TAGS, stim=stim,
                    why=f"D meets MC at {qc:g} units. There ATC is {_usd(c + h / 2)} and the price {_usd(c)}: a loss of "
                        f"{h / 2:g} × {qc:g} = {_usd(fixed)}, the whole fixed cost. The quantity is efficient, but the firm needs a "
                        f"subsidy to stay in business.")
    dwl = (pm - c) * (qc - qm) / 2
    return _ask(rng, stim, "Compared with the quantity at which price equals marginal cost, what deadweight loss does this "
                           "monopolist cause?", _usd(dwl),
                [(_usd(dwl * 2), "The lost surplus is a triangle: half of base times height."),
                 (_usd((pm - c) * qm), "That is the rectangle between price and marginal cost on the units sold, not the lost surplus."),
                 (_usd(abs(gain)) if gain else _usd(fixed), "That is the firm's profit or loss, not the lost surplus."),
                 (_usd((pm - atc_m) * (qc - qm) / 2) if pm > atc_m else _usd(pm * (qc - qm) / 2), "The triangle's height is the gap between price and marginal cost.")],
                sub="monopoly",
                why=f"Output is {qm:g} units where {qc:g} would be efficient, and price is {_usd(pm)} where marginal cost is {_usd(c)}: "
                    f"½ × {qc - qm:g} × {pm - c:g} = {_usd(dwl)}.")


# --------------------------------------------------------------------------- Lorenz curves

# Cumulative shares of income (%) held by the poorest 20, 40, 60 and 80% of households.
_LORENZ = [(10, 30, 50, 70), (10, 20, 40, 70), (10, 20, 40, 60), (10, 20, 30, 60), (10, 20, 30, 50), (10, 20, 30, 40),
           (5, 10, 30, 60), (5, 10, 30, 50), (5, 10, 20, 50)]       # 5 falls between gridlines, so it is drawn but never asked for


def _lorenz_fig(curves):
    axes = ("Cumulative share of households (%)", "Cumulative share of income (%)")
    pts = [(name, [(0, 0)] + [(20 * (i + 1), v) for i, v in enumerate(c)] + [(100, 100)]) for name, c in curves]
    return F.stimulus(F.graph("Lorenz curve" + ("s of two countries" if len(curves) > 1 else ""), *axes, (0, 100, 20), (0, 100, 10),
                              lines=[F.line("Equality", [(0, 0), (100, 100)], dashed=True, label_at=(20, 38))] +
                                    [F.line(name, p, curve=True) for name, p in pts],
                              alt=_curve_alt(pts, ["The dashed line Equality runs from (0, 0) to (100, 100)."], axes[0], 100, axes[1], 100)))


@retrying
def mg_lorenz(rng, d):
    """Read a Lorenz curve: a cumulative share, the share of one group, and
    which of two countries is the more equal."""
    if d != "hard":
        c = rng.choice(_LORENZ)
        cum = dict(zip((20, 40, 60, 80), c))
        cum[0], cum[100] = 0, 100
        stim = _lorenz_fig([("Lorenz", c)])
        pc = lambda v: f"{v:g}%"
        if d == "easy":
            p = rng.choice([x for x in (20, 40, 60, 80) if cum[x] % 10 == 0])
            v = cum[p]
            read = "Go up from that share of households to the Lorenz curve, then across to the income axis."
            picks = spread(rng, v, pc(v), [(p, pc(p), "That is the share they would receive if all incomes were equal: read the Lorenz curve, not the dashed line."),
                                           (100 - v, pc(100 - v), "That is the share received by everyone else."),
                                           (cum[p + 20], pc(cum[p + 20]), read), (cum[p - 20], pc(cum[p - 20]), read),
                                           (v / 2, pc(v / 2), read), (v + 5, pc(v + 5), read), (v - 5, pc(v - 5), read)])
            return text(rng, f"What share of all income do the poorest {p}% of households receive?", pc(v), picks,
                        sub="inequality", est=90, tags=TAGS, stim=stim,
                        why=f"Above {p}% on the household axis the Lorenz curve stands at {v:g}%.")
        groups = [("richest 20%", 80, 100), ("richest 40%", 60, 100), ("middle fifth (from 40% to 60%)", 40, 60),
                  ("second-poorest fifth (from 20% to 40%)", 20, 40), ("second-richest fifth (from 60% to 80%)", 60, 80)]
        who, lo, hi = rng.choice([grp for grp in groups if cum[grp[2]] - cum[grp[1]] >= 20])
        v = cum[hi] - cum[lo]
        sub = "The curve is cumulative: subtract its height at the bottom of the group from its height at the top."
        cands = [(cum[lo], "That is the share of everyone below this group. " + sub),
                 (hi - lo, "That is the group's share of households, which would be its share of income only if incomes were equal."),
                 (cum[hi], "That is the share of this group and everyone below it together. " + sub),
                 (v - 10, sub), (v + 10, sub), (v / 2, sub), (100 - v, sub), (v - 5, sub), (v + 5, sub)]
        picks = spread(rng, v, pc(v), [(x, pc(x), note) for x, note in cands if 0 < x < 100])
        return text(rng, f"What share of all income does the {who} of households receive?", pc(v), picks,
                    sub="inequality", est=95, tags=TAGS, stim=stim,
                    why=f"The curve stands at {cum[hi]:g}% above {hi}% of households and at {cum[lo]:g}% above {lo}%: "
                        f"{cum[hi]:g} − {cum[lo]:g} = {v:g}%.")
    for _ in range(200):                                    # two curves, one above the other at every point
        x, y = rng.sample(_LORENZ, 2)
        if all(a >= b for a, b in zip(x, y)):
            break
    else:
        raise Degenerate("no ordered pair of curves")
    even, uneven = rng.sample(["A", "B"], 2)                # the more equal country is A or B at random
    stim = _lorenz_fig(sorted([(even, x), (uneven, y)]))
    p = rng.choice([q for q, a, b in zip((20, 40, 60, 80), x, y) if a != b and a % 10 == b % 10 == 0])
    vx, vy = dict(zip((20, 40, 60, 80), x))[p], dict(zip((20, 40, 60, 80), y))[p]
    say = lambda one, a, two, b: f"Country {one}: its poorest {p}% receive {a:g}% of all income, and Country {two}'s receive {b:g}%"
    return text(rng, "Curves A and B are the Lorenz curves of two countries. Which country has the lower Gini coefficient, "
                     "and what in the graph shows it?", say(even, vx, uneven, vy),
                [(say(uneven, vy, even, vx), "A smaller share for the poorest households means more inequality and a higher Gini coefficient, not a lower one."),
                 (say(uneven, vx, even, vy), f"Read each curve by its label: above {p}% of households, curve {even} is the higher one."),
                 (say(even, vy, uneven, vx), f"Read each curve by its label: above {p}% of households, curve {even} is the higher one."),
                 ("Neither: the two curves start at 0% and end at 100%, so the coefficients are equal", "Every Lorenz curve does that. What counts is how far each one bows away from the line of equality.")],
                sub="inequality", est=95, tags=TAGS, stim=stim,
                why=f"Above {p}% of households curve {even} stands at {vx:g}%, against {vy:g}% for curve {uneven}, and it is nowhere below curve "
                    f"{uneven}. So it leaves the smaller gap to the line of equality: Country {even} has the more equal incomes and the lower "
                    f"Gini coefficient.")


# --------------------------------------------------------------------------- monopolistic competition in the long run

@retrying
def mg_moncomp(rng, d):
    """A monopolistically competitive firm in long-run equilibrium: demand
    touches ATC at the output where MR = MC, short of the output with the
    lowest ATC."""
    t = rng.choice(_SCALES)
    # Demand falls b a tick and MC rises n a tick; MR = MC at ks ticks and ATC is lowest at kmin. In the last four the shortfall,
    # kmin - ks, is not the firm's output, so "how large is the excess capacity" uses only those.
    shapes = [(1, 2 / 3, 3, 6), (1.5, 1, 2, 4), (4, 1, 1, 3), (2, 0.5, 2, 6), (1.25, 2, 2, 3), (0.625, 1, 4, 6)]
    b, n, ks, kmin = rng.choice(shapes[2:] if d == "medium" else shapes[:4])
    rise = ks * (2 * b + n)                                # how far demand starts above MC
    m = rng.choice([v for v in (1, 2, 3, 4) if v + rise <= 12])            # marginal cost at zero output
    a, fixed = m + rise, ks * ks * (b + n / 2)             # with this fixed cost D is tangent to ATC at ks ticks
    price, mc_s, low = (round(v, 6) for v in (a - b * ks, m + n * ks, m + n * kmin))     # price = ATC at ks; MC there; the lowest ATC
    cost = lambda k: m + n * k / 2 + fixed / k
    assert abs(cost(ks) - price) < 1e-9 and abs(cost(kmin) - low) < 1e-9
    assert d == "medium" or price == int(price) and mc_s == int(mc_s) and low == int(low)
    qs, qmin = ks * t, kmin * t
    atc = [(k * t, round(cost(k), 2)) for k in (ks - 1, ks - 0.5, ks - 0.25, ks, ks + 0.5, ks + 1, ks + 2, kmin - 1, kmin, 6)
           if 0.5 <= k <= 6 and (k != ks - 0.25 or ks == 1) and cost(k) <= 12]
    atc = sorted(set(atc))
    lines = [("D", _seg(a, -b / t, 6 * t, 12)), ("MR", _seg(a, -2 * b / t, 6 * t, 12)), ("MC", _seg(m, n / t, 6 * t, 12)), ("ATC", atc)]
    lines = [(name, [(round(x, 2) + 0.0, round(y, 2) + 0.0) for x, y in pts]) for name, pts in lines]     # no -1e-08 in the description
    stim = F.stimulus(F.graph("A firm in monopolistic competition, in the long run", "Quantity (units)", "Price and cost ($)",
                              (0, 6 * t, t), (0, 12, 1),
                              lines=[F.line(name, pts, curve=name == "ATC") for name, pts in lines], legend=True,
                              alt=_curve_alt(lines, [], "Quantity (units)", 6 * t, "Price and cost ($)", 12)))
    if d == "easy":
        pair = lambda p, q: f"{_usd(p)} and {q:g} units"
        return text(rng, "This firm is in long-run equilibrium. What price does it charge, and how much does it sell?", pair(price, qs),
                    [(pair(mc_s, qs), "That price is marginal cost. The firm charges the price on D at the quantity where MR = MC."),
                     (pair(low, qmin), "That is the lowest point of ATC, which a perfectly competitive firm would reach; this firm stops where MR = MC."),
                     (pair(price, qmin), "The price is right. Read the quantity where MR crosses MC."),
                     (pair(low, qs), f"{_usd(low)} is the lowest ATC, reached only at {qmin:g} units. At {qs:g} units D stands at {_usd(price)}.")],
                    sub="monopolistic_competition", est=95, tags=TAGS, stim=stim,
                    why=f"MR = MC at {qs:g} units, and D shows a price of {_usd(price)} there. D just touches ATC at that point, so "
                        f"economic profit is zero.")
    if d == "medium":
        gap = qmin - qs
        find = f"Subtract the firm's output, {qs:g} units, from the output at the lowest point of ATC, {qmin:g} units."
        notes = {qmin: "That is the output with the lowest ATC, not the shortfall.", qs: "That is what the firm produces, not how far it falls short.",
                 qs + qmin: "That adds the two outputs. " + find}
        picks = spread(rng, gap, f"{gap:g} units", [(v, f"{v:g} units", notes.get(v, find))
                                                    for v in (qs, qmin, qs + qmin, gap + t, gap - t, gap / 2, gap * 1.5, gap + 2 * t, t / 2) if v > 0])
        return text(rng, "This firm is in long-run equilibrium. How large is its excess capacity: by how much does its output "
                         "fall short of the output at which average total cost is lowest?", f"{gap:g} units", picks,
                    sub="monopolistic_competition", est=95, tags=TAGS, stim=stim,
                    why=f"It produces {qs:g} units (MR = MC). ATC is lowest at {qmin:g} units, where MC crosses it: {qmin:g} − {qs:g} = {gap:g}.")
    if rng.random() < 0.5:
        return text(rng, "This firm is in long-run equilibrium. Which statement about it is correct?",
                    f"Price, {_usd(price)}, equals average total cost and is above marginal cost, {_usd(mc_s)}: zero profit, and too little output",
                    [(f"Price, {_usd(price)}, is above average total cost, {_usd(low)}: an economic profit, which will draw new firms into the market", f"At {qs:g} units ATC is {_usd(price)}, not {_usd(low)}; D only touches ATC."),
                     (f"Price, {_usd(mc_s)}, equals marginal cost and is below average total cost: a loss, though output is efficient", f"The firm charges the price on D, {_usd(price)}, which is above marginal cost."),
                     (f"Price, {_usd(low)}, equals the lowest average total cost and marginal cost: zero profit, and efficient output", f"That is where MC crosses ATC, at {qmin:g} units; the firm produces only {qs:g}."),
                     (f"Price, {_usd(price)}, equals average total cost and marginal cost: zero profit, and efficient output", f"Price does equal ATC, but at {qs:g} units MC is only {_usd(mc_s)}.")],
                    sub="monopolistic_competition", est=95, tags=TAGS, stim=stim,
                    why=f"At {qs:g} units D touches ATC at {_usd(price)}, so profit is zero, while MC is only {_usd(mc_s)}: buyers value "
                        f"another unit above its cost, so output is below the efficient level.")
    tr = price * qs
    say = lambda r_, c_, end: f"Total revenue is {_usd(r_)} and total cost is {_usd(c_)}: {end}"
    return text(rng, "This firm is in long-run equilibrium. What are its total revenue and total cost?", say(tr, tr, "zero economic profit"),
                [(say(tr, mc_s * qs, f"an economic profit of {_usd(tr - mc_s * qs)}"), "Total cost is average total cost times quantity; marginal cost is the cost of the last unit only."),
                 (say(tr, low * qs, f"a profit of {_usd(tr - low * qs)}"), f"Read ATC at {qs:g} units, not at its lowest point."),
                 (say(mc_s * qs, tr, f"an economic loss of {_usd(tr - mc_s * qs)}"), "The firm sells at the price on D, not at marginal cost."),
                 (say(mc_s * qs, mc_s * qs, "zero economic profit"), f"Profit is zero, but both figures use marginal cost, {_usd(mc_s)}, in place of the price and ATC, {_usd(price)}.")],
                sub="monopolistic_competition", est=95, tags=TAGS, stim=stim,
                why=f"It sells {qs:g} units at {_usd(price)}, and ATC at {qs:g} units is also {_usd(price)}: revenue and cost are both {_usd(tr)}.")


# --------------------------------------------------------------------------- long-run average total cost

@retrying
def mg_lratc(rng, d):
    """A long-run average total cost curve: where there are economies of scale; the minimum efficient scale; total cost at two outputs."""
    t = rng.choice(_SCALES)
    low = rng.choice([6, 8, 10, 12])
    a = rng.choice([3, 4, 5])                                # cost stops falling at a·t units: the minimum efficient scale
    b = a + rng.choice([0, 2, 3])                            # and starts rising after b·t units
    fall = {3: [9, 3], 4: [10, 5, 2], 5: [12, 7, 3, 1]}[a]
    rise = [1, 2, 4, 6, 9, 12, 16]
    cost = {}
    for q in range(1, 11):
        cost[q] = low + (fall[q - 1] if q < a else 0 if q <= b else rise[q - b - 1])
    y_max = (max(cost.values()) // 4 + 1) * 4
    pts = [(q * t, cost[q]) for q in range(1, 11)]
    stim = F.stimulus(F.graph("A firm's long-run average total cost", "Quantity (units per month)", "Cost ($ per unit)",
                              (0, 10 * t, 2 * t if t >= 20 else t), (0, y_max, 2 if y_max <= 24 else 4),
                              lines=[F.line("LRATC", pts, curve=True)],
                              alt=_curve_alt([("LRATC", pts)], [], "Quantity (units per month)", 10 * t, "Cost ($ per unit)", y_max)))
    told = "The graph shows a firm's long-run average total cost (LRATC) at each level of output. "
    span = lambda x0, x1: f"From {x0 * t:,} to {x1 * t:,} units"
    if d == "easy":
        kinds = ["economies of scale", "diseconomies of scale"] + (["constant returns to scale"] if b > a else [])
        kind = rng.choice(kinds)
        right = {"economies of scale": span(1, a), "diseconomies of scale": span(b, 10), "constant returns to scale": span(a, b)}[kind]
        notes = {span(1, a): "There the cost per unit falls as output grows: economies of scale.",
                 span(b, 10): "There the cost per unit rises as output grows: diseconomies of scale.",
                 span(a, b): "There the cost per unit stays the same as output grows: constant returns to scale.",
                 span(1, b): f"Cost per unit falls as far as {a * t:,} units and is level from there to {b * t:,}.",
                 span(a, 10): f"Cost per unit is level as far as {b * t:,} units and rises after that.",
                 span(1, 10): "The curve does not do the same thing over its whole length."}
        if b == a:                                           # the curve turns at one point: no level stretch to name
            notes = {span(1, a): "There the cost per unit falls as output grows: economies of scale.",
                     span(b, 10): "There the cost per unit rises as output grows: diseconomies of scale.",
                     span(1, 10): "The curve does not do the same thing over its whole length.",
                     span(a - 1, a + 2): f"Cost per unit falls as far as {a * t:,} units and rises after that.",
                     span(a - 2, a + 1): f"Cost per unit falls as far as {a * t:,} units and rises after that."}
        return text(rng, f"{told}Over which range of output does the firm have {kind}?", right,
                    [(o, n) for o, n in notes.items() if o != right], sub="cost_curves", est=95, tags=TAGS, stim=stim,
                    why={"economies of scale": f"Economies of scale mean that cost per unit falls as the firm grows. The curve falls until {a * t:,} units.",
                         "diseconomies of scale": f"Diseconomies of scale mean that cost per unit rises as the firm grows. The curve rises beyond {b * t:,} units.",
                         "constant returns to scale": f"Constant returns to scale mean that cost per unit does not change as the firm grows. The curve is level from {a * t:,} to {b * t:,} units."}[kind])
    if d == "medium":
        q = a * t
        cands = [(b * t, f"{b * t:,} units", "That is the largest output at the lowest cost. The minimum efficient scale is the smallest.") if b > a else
                 ((a + 1) * t, f"{(a + 1) * t:,} units", "Cost per unit has already begun to rise there."),
                 (10 * t, f"{10 * t:,} units", "That is the largest output shown, where cost per unit is well above its lowest."),
                 ((a - 1) * t, f"{(a - 1) * t:,} units", "Cost per unit is still falling there."), (t, f"{t:,} units", "That is the smallest output shown, where cost per unit is highest."),
                 ((a + 1) * t, f"{(a + 1) * t:,} units", "Read the smallest output at which the curve reaches its lowest level."),
                 ((a - 2) * t, f"{(a - 2) * t:,} units", "Cost per unit is still falling there."), ((b + 2) * t, f"{(b + 2) * t:,} units", "Cost per unit is rising there.")]
        return text(rng, f"{told}What is the firm's minimum efficient scale?", f"{q:,} units", spread(rng, q, f"{q:,} units", [c for c in cands if c[0] > 0]),
                    sub="cost_curves", est=95, tags=TAGS, stim=stim,
                    why=f"The minimum efficient scale is the smallest output at which long-run average total cost is at its lowest. "
                        f"The curve first reaches its lowest level, {_usd(low)}, at {q:,} units.")
    q1, q2 = rng.choice([(x, y) for x in range(1, 10) for y in range(x + 1, 11) if y - x >= 2 and cost[x] != cost[y]])
    tc1, tc2 = cost[q1] * q1 * t, cost[q2] * q2 * t
    change = tc2 - tc1
    if change <= 0:
        raise Degenerate("total cost does not rise")
    right = _usd(change)
    wrong = [(_usd((cost[q2] - cost[q1]) * q2 * t), "Find the total cost at each output (cost per unit times quantity), then subtract.") if cost[q2] > cost[q1] else
             (_usd(cost[q1] * (q2 - q1) * t), "The cost per unit is different at the two outputs: find each total cost, then subtract."),
             (_usd(cost[q2] * (q2 - q1) * t), "The cost per unit is different at the two outputs: find each total cost, then subtract."),
             (_usd(tc2), "That is the whole cost at the larger output. Subtract the cost at the smaller one."),
             (_usd(tc1), "That is the cost at the smaller output."),
             (_usd((cost[q1] + cost[q2]) * (q2 - q1) * t // 2), "Average cost times the extra units is not the extra cost: find each total cost, then subtract."),
             (_usd(change * 2), "Total cost is cost per unit times quantity at each output."), (_usd(change // 2), "Total cost is cost per unit times quantity at each output.")]
    return _ask(rng, stim, f"{told}By how much does the firm's long-run total cost rise when it increases its output from "
                           f"{q1 * t:,} to {q2 * t:,} units per month?", right, [w for w in wrong if w[0] != "$0"],
                sub="cost_curves", tags=["total_cost"],
                why=f"Total cost is average total cost times quantity. At {q1 * t:,} units it is {_usd(cost[q1])} × {q1 * t:,} = {_usd(tc1)}; "
                    f"at {q2 * t:,} units it is {_usd(cost[q2])} × {q2 * t:,} = {_usd(tc2)}. The rise is {right}.")


# --------------------------------------------------------------------------- payoff matrices

# (what the two firms are, the two choices open to each)
# (who, the two firms, each choice as the table names it, each choice in words). Names and labels are short:
# the whole matrix has to fit across a phone, where a table wider than the screen hides its last column.
_GAMES = [("two rival airlines, Aero and Skye", ("Aero", "Skye"), ("High", "Low"), ("charge a high fare", "charge a low fare")),
          ("two coffee chains, Alba and Brio", ("Alba", "Brio"), ("Ads", "No ads"), ("advertise", "do without advertising")),
          ("two phone makers, Vega and Orion", ("Vega", "Orion"), ("New", "Old"), ("launch a new model", "keep its old model")),
          ("two rival supermarkets, Mira and Dale", ("Mira", "Dale"), ("Late", "Early"), ("stay open late", "close early")),
          ("the only two cement producers in a region, Atlas and Onyx", ("Atlas", "Onyx"), ("High", "Low"),
           ("produce a high output", "produce a low output")),
          ("two streaming services, Lumen and Kite", ("Lumen", "Kite"), ("Raise", "Hold"), ("raise its price", "hold its price"))]


def _payoffs(rng):
    """A 2 × 2 game with no ties: payoff[i][j] = (first firm's profit, second firm's) when they choose i and j."""
    vals = rng.sample(range(10, 100, 10), 8)
    return [[(vals[0], vals[1]), (vals[2], vals[3])], [(vals[4], vals[5]), (vals[6], vals[7])]]


def _dominant(pay, who):
    """The row (or column) that is better for a firm whatever the other does, or None."""
    if who == 0:
        better = [pay[0][j][0] > pay[1][j][0] for j in (0, 1)]
    else:
        better = [pay[i][0][1] > pay[i][1][1] for i in (0, 1)]
    return 0 if all(better) else 1 if not any(better) else None


def _nash(pay):
    return [(i, j) for i in (0, 1) for j in (0, 1) if pay[i][j][0] > pay[1 - i][j][0] and pay[i][j][1] > pay[i][1 - j][1]]


@retrying
def mg_payoff(rng, d):
    """A payoff matrix for two firms: read a payoff; dominant strategies; Nash equilibria and what cooperation would add."""
    who, (fa, fb), acts, means = rng.choice(_GAMES)
    pay = _payoffs(rng)
    cell = lambda i, j: f"${pay[i][j][0]}, ${pay[i][j][1]}"
    stim = {"type": "table", "table": {"caption": f"Daily profit in thousands of dollars: {fa}'s, then {fb}'s",
                                       "headers": ["", f"{fb}: {acts[0]}", f"{fb}: {acts[1]}"],
                                       "rows": [[f"{fa}: {acts[i]}", cell(i, 0), cell(i, 1)] for i in (0, 1)]}}
    told = (f"The payoff matrix shows the daily profit, in thousands of dollars, of {who}. Each decides whether to {means[0]} "
            f"(“{acts[0]}”) or to {means[1]} (“{acts[1]}”) without knowing what the other will choose. Each cell gives {fa}'s "
            f"profit first, then {fb}'s. ")
    low = lambda x: x                                       # a choice is named as the table names it
    usd = lambda v: f"${v},000"
    if d == "easy":
        i, j, k = rng.randrange(2), rng.randrange(2), rng.randrange(2)
        name = (fa, fb)[k]
        right = pay[i][j][k]
        cands = [(pay[i][j][1 - k], usd(pay[i][j][1 - k]), f"That is the profit of {(fa, fb)[1 - k]} in the same cell."),
                 (pay[j][i][k], usd(pay[j][i][k]), f"Read the row for {fa}'s choice and the column for {fb}'s."),
                 (pay[1 - i][j][k], usd(pay[1 - i][j][k]), f"That is the cell in which {fa} chooses “{low(acts[1 - i])}”."),
                 (pay[i][1 - j][k], usd(pay[i][1 - j][k]), f"That is the cell in which {fb} chooses “{low(acts[1 - j])}”."),
                 (pay[1 - i][1 - j][k], usd(pay[1 - i][1 - j][k]), "Read the row for the first firm's choice and the column for the second's."),
                 (sum(pay[i][j]), usd(sum(pay[i][j])), "That is the two firms' profit together.")]
        return text(rng, f"{told}If {fa} chooses “{low(acts[i])}” and {fb} chooses “{low(acts[j])}”, what is {name}'s profit?", usd(right),
                    spread(rng, right, usd(right), cands), sub="game_theory", est=90, tags=["game_theory", "table"], stim=stim,
                    why=f"In the row “{fa}: {acts[i]}” and the column “{fb}: {acts[j]}”, the cell reads {cell(i, j)}, {fa}'s profit first: {name} earns {usd(right)}.")
    da, db = _dominant(pay, 0), _dominant(pay, 1)

    def reason(k):
        dom, name, other = (da, fa, fb) if k == 0 else (db, fb, fa)
        get = (lambda mine, theirs: pay[mine][theirs][0]) if k == 0 else (lambda mine, theirs: pay[theirs][mine][1])
        if dom is None:
            best = [max((0, 1), key=lambda mine: get(mine, theirs)) for theirs in (0, 1)]
            return (f"{name} does better with “{low(acts[best[0]])}” if {other} chooses “{low(acts[0])}” (${get(best[0], 0)} against "
                    f"${get(1 - best[0], 0)}) but with “{low(acts[best[1]])}” if {other} chooses “{low(acts[1])}” (${get(best[1], 1)} against "
                    f"${get(1 - best[1], 1)}), so it has no dominant strategy.")
        return (f"{name} earns more with “{low(acts[dom])}” whichever {other} chooses (${get(dom, 0)} against ${get(1 - dom, 0)}, and "
                f"${get(dom, 1)} against ${get(1 - dom, 1)}), so that is its dominant strategy.")
    if d == "medium":
        # Each firm has three possible answers: one choice, the other, or none. Two wrong options change one firm's
        # part, one changes both, and the last gives both firms the answer that stands nowhere else.
        name = lambda k: "none" if k is None else acts[k]
        say = lambda x, y: f"{fa}: {name(x)}; {fb}: {name(y)}"

        def short(k, claim):
            dom, me, other = (da, fa, fb) if k == 0 else (db, fb, fa)
            if claim == dom:
                return ""
            if dom is None:
                return f"{me}'s better choice depends on what {other} does, so it has no dominant strategy."
            return f"“{acts[dom]}” earns {me} more whatever {other} does, so that is its dominant strategy."
        a2, a3 = rng.sample([x for x in (0, 1, None) if x != da], 2)
        b2, b3 = rng.sample([x for x in (0, 1, None) if x != db], 2)
        return text(rng, f"{told}What is the dominant strategy of each firm, if it has one?", say(da, db),
                    [(say(x, y), " ".join(filter(None, (short(0, x), short(1, y))))) for x, y in ((a2, db), (da, b2), (a2, b2), (a3, b3))],
                    sub="game_theory", est=110, tags=["game_theory", "table", "dominant_strategy"], stim=stim,
                    why=reason(0) + " " + reason(1))
    eq = _nash(pay)
    if not eq or len(eq) == 2 and rng.random() < 0.3:        # one draw in five or so has two
        raise Degenerate("no Nash equilibrium")
    i, j = eq[0]
    outcome = lambda x, y: f"{fa}: {low(acts[x])}; {fb}: {low(acts[y])}"
    best = max(((x, y) for x in (0, 1) for y in (0, 1)), key=lambda c: sum(pay[c[0]][c[1]]))
    gain = sum(pay[best[0]][best[1]]) - sum(pay[i][j])
    if rng.random() < 0.5 or gain == 0 or len(eq) == 2:
        two = lambda x, y: ("Two outcomes: the firms make the same choice, whichever it is" if x == y else
                            "Two outcomes: the firms make different choices, either way round")
        switch = lambda x, y: (f"{fa} would gain by switching (${pay[1 - x][y][0]} against ${pay[x][y][0]})" if pay[1 - x][y][0] > pay[x][y][0]
                               else f"{fb} would gain by switching (${pay[x][1 - y][1]} against ${pay[x][y][1]})")
        ask_it = f"{told}Which outcome or outcomes are a Nash equilibrium?"
        if len(eq) == 2:
            x, y = eq[0]
            return text(rng, ask_it, two(x, y),
                        [(outcome(*e), f"That is one of two. At {outcome(*o)}, neither firm would gain by switching either.") for e, o in (eq, eq[::-1])] +
                        [(outcome(u, v), f"From there {switch(u, v)}.") for u in (0, 1) for v in (0, 1) if (u, v) not in eq], sub="game_theory", est=120,
                        tags=["game_theory", "table", "nash_equilibrium"], stim=stim,
                        why=f"At {outcome(*eq[0])} and at {outcome(*eq[1])}, neither firm can earn more by changing its own choice. At the other two "
                            f"outcomes one of them can.")
        notes = {}
        for x in (0, 1):
            for y in (0, 1):
                if (x, y) != (i, j):
                    notes[outcome(x, y)] = f"From there {switch(x, y)}."
        notes[two(i, j)] = f"Only {outcome(i, j)} is one. From {outcome(1 - i, 1 - j)}, {switch(1 - i, 1 - j)}."
        return text(rng, ask_it, outcome(i, j), list(notes.items()), sub="game_theory", est=120,
                    tags=["game_theory", "table", "nash_equilibrium"], stim=stim,
                    why=f"At {outcome(i, j)}, neither firm can earn more by changing its own choice: {fa} would get ${pay[1 - i][j][0]} in place "
                        f"of ${pay[i][j][0]}, and {fb} ${pay[i][1 - j][1]} in place of ${pay[i][j][1]}.")
    total = lambda c: sum(pay[c[0]][c[1]])
    cands = [(v, usd(v), note) for v, note in
             [(total(best), "That is the joint profit under the agreement. Subtract the joint profit at the Nash equilibrium."),
              (total((i, j)), "That is the joint profit at the Nash equilibrium. Subtract it from the largest joint profit in the table."),
              (abs(pay[best[0]][best[1]][0] - pay[i][j][0]) or 5, f"That is the change in {fa}'s profit alone."),
              (abs(pay[best[0]][best[1]][1] - pay[i][j][1]) or 15, f"That is the change in {fb}'s profit alone."),
              (gain * 2, "Add the two firms' profits in each cell, then subtract."), (gain + 10, "Add the two firms' profits in each cell, then subtract."),
              (max(gain - 10, 5), "Add the two firms' profits in each cell, then subtract."), (gain // 2 if gain > 10 else gain + 20, "Add the two firms' profits in each cell, then subtract.")]]
    return text(rng, f"{told}Suppose the firms could make a binding agreement to choose the outcome with the largest joint profit. "
                     f"How much more would the two earn together each day than at the Nash equilibrium?", usd(gain),
                spread(rng, gain, usd(gain), cands), sub="game_theory", est=130, tags=["game_theory", "table", "cooperation"], stim=stim,
                why=f"The Nash equilibrium is {outcome(i, j)}, with a joint profit of ${total((i, j))},000. The largest joint profit is at "
                    f"{outcome(*best)}: ${total(best)},000. The difference is {usd(gain)}.")
