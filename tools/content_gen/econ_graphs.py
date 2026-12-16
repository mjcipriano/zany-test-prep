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

TAGS = ["graph"]


def graph(caption, x_label, y_label, x_max, y_max, lines, *, x_step, y_step, points=(), guides=(), hlines=(),
          vlines=(), y_min=0):
    """A figure of labelled straight lines on numbered axes. ``lines`` are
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
    return [(inside[0], at_zero + slope * inside[0]), (inside[-1], at_zero + slope * inside[-1])]


def _ask(rng, stim, prompt, right, wrong, *, sub, why, tags=()):
    seen, opts = {right}, []
    for w, note in wrong:
        if w not in seen:
            seen.add(w)
            opts.append((w, note))
    if len(opts) < 3:
        raise Degenerate(prompt, right, wrong)
    return text(rng, prompt, right, by_rank(rng, right, opts), sub=sub, why=why, est=95, tags=TAGS + list(tags), stim=stim)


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
    return f"${v:g}"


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
        return _ask(rng, fig(), "According to the graph, what are the equilibrium price and quantity?", pair(m.p, m.q),
                    [(pair(m.d(0), m.q), "That price is where the demand curve meets the price axis."),
                     (pair(m.p, m.q + m.step), "Read the quantity directly below the point where the curves cross."),
                     (pair(m.p + m.sd, m.q - m.step), "That point is on the demand curve but not on the supply curve."),
                     (pair(m.p - m.ss, m.q - m.step), "That point is on the supply curve but not on the demand curve.")],
                    sub="equilibrium", why=f"The curves cross at a price of {_usd(m.p)} and a quantity of {m.q:g} units.")
    if d == "medium":
        ceiling = rng.random() < 0.5
        drop = max(m.sd, m.ss)                              # a multiple of both slopes: both quantities land on the grid
        p = m.p - drop if ceiling else m.p + drop
        qd, qs = m.qd(p), m.qs(p)
        if not (m.step <= min(qd, qs) and max(qd, qs) <= m.q_max and 0 < p < m.p_max):
            return mg_equilibrium(rng, d)
        gap = abs(qd - qs)
        name, result, other = ("ceiling", "shortage", "surplus") if ceiling else ("floor", "surplus", "shortage")
        return _ask(rng, fig(hlines=[{"y": p, "label": name.capitalize()}]),
                    f"The government sets a price {name} of {_usd(p)}, shown by the dashed line. What is the result?",
                    f"A {result} of {gap:g} units",
                    [(f"A {other} of {gap:g} units", f"At {_usd(p)} quantity demanded is {qd:g} and quantity supplied is {qs:g}."),
                     (f"A {result} of {abs(m.q - (qs if ceiling else qd)):g} units", "Compare quantity demanded with quantity supplied at the controlled price, not with the old equilibrium."),
                     (f"A {result} of {max(qd, qs):g} units", "That is one of the two quantities; the gap is the difference between them."),
                     (f"A {other} of {abs(m.q - (qd if ceiling else qs)):g} units", "Compare quantity demanded with quantity supplied at the controlled price.")],
                    sub="price_controls",
                    why=f"At {_usd(p)}, quantity demanded is {qd:g} and quantity supplied is {qs:g}: a {result} of {gap:g} units.")
    cs, ps = (m.d(0) - m.p) * m.q / 2, (m.p - m.s(0)) * m.q / 2
    which, value, top, bottom = rng.choice([("consumer surplus", cs, m.d(0), m.p), ("producer surplus", ps, m.p, m.s(0)),
                                            ("total surplus", cs + ps, m.d(0), m.s(0))])
    return _ask(rng, fig(guides=[{"x": m.q, "y": m.p}]),
                f"At the market equilibrium, what is the {which}?", _usd(value),
                [(_usd(value * 2), "The area is a triangle: half of base times height."),
                 (_usd(ps if which == "consumer surplus" else cs), "That is the other side's surplus."),
                 (_usd(m.p * m.q), "That is what buyers spend, not a surplus."),
                 (_usd(cs + ps if which != "total surplus" else cs), "Check which area the question asks for.")],
                sub="surplus",
                why=f"The area is a triangle {m.q:g} units wide whose height runs from {_usd(bottom)} to {_usd(top)}: "
                    f"½ × {m.q:g} × {top - bottom:g} = {_usd(value)}.")


_EVENTS = {
    ("D", 1): ["Buyers' incomes rise, and the good is a normal good", "The price of a substitute for the good rises",
               "The good becomes more fashionable among buyers"],
    ("D", -1): ["Buyers' incomes fall, and the good is a normal good", "The price of a complement to the good rises",
                "A news report makes buyers doubt the good's safety"],
    ("S", 1): ["The price of an input used to make the good falls", "A new technology lowers the cost of making the good",
               "More firms enter the market for the good"],
    ("S", -1): ["The price of an input used to make the good rises", "A new tax is collected from each producer of the good",
                "A storm destroys part of the producers' output"],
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
        return _ask(rng, stim, "Demand shifts from D1 to D2 and supply shifts from S1 to S2. What happens to the "
                               "equilibrium price and quantity?", say(q2, p2),
                    [(say(*w), note) for w, note in
                     ((only_d, "That is the effect of the demand shift alone."),
                      (only_s, "That is the effect of the supply shift alone."),
                      (m.meet(-ds, -ss), "Check the direction of each shift."),
                      (m.meet(ds, -ss), "Check the direction of the supply shift."),
                      (m.meet(-ds, ss), "Check the direction of the demand shift."))
                     if 0 < w[0] < m.q_max and 0 < w[1] < m.p_max],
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
    return text(rng, f"Which event would cause the shift from {curve}1 to {curve}2 shown in the graph?", right, wrong,
                sub="shifts", est=95, tags=TAGS, stim=stim,
                why=f"{name} has shifted to the {'right' if sign > 0 else 'left'}: at every price, the quantity "
                    f"{'demanded' if curve == 'D' else 'supplied'} is {'greater' if sign > 0 else 'smaller'}.")


# --------------------------------------------------------------------------- monopoly

@retrying
def mg_monopoly(rng, d):
    """A monopolist's demand, marginal revenue and marginal cost."""
    a, c = rng.choice([(10, 2), (12, 4), (12, 8), (10, 6), (8, 4), (6, 2)])
    b, x_max = rng.choice([(0.1, 120), (0.05, 240)])      # demand falls $1 for every 10 or 20 units
    qm, pm, qc = round((a - c) / (2 * b)), (a + c) / 2, round((a - c) / b)
    stim = graph("A monopolist's demand, marginal revenue and marginal cost", "Quantity (units)", "Price and cost ($)",
                 x_max, 12, [("D", _seg(a, -b, x_max, 12)), ("MR", _seg(a, -2 * b, x_max, 12)), ("MC", [(0, c), (x_max, c)])],
                 x_step=x_max // 6, y_step=2)
    if d == "easy":
        return _ask(rng, stim, "What quantity does the profit-maximizing monopolist produce?", f"{qm:g} units",
                    [(f"{qc:g} units", "That is where demand meets marginal cost, the competitive quantity."),
                     (f"{a / (2 * b):g} units", "That is where marginal revenue reaches zero, which maximizes revenue, not profit."),
                     (f"{a / b:g} units", "That is where the demand curve reaches a price of zero."),
                     (f"{qm / 2:g} units", "Find where the MR and MC lines cross.")],
                    sub="monopoly", why=f"Profit is greatest where MR = MC. The two lines cross at {qm:g} units.")
    if d == "medium":
        return _ask(rng, stim, "What price does the profit-maximizing monopolist charge?", _usd(pm),
                    [(_usd(c), "That is marginal cost. The monopolist charges the price on the demand curve at its chosen quantity."),
                     (_usd(a), "That is the price at which nothing would be sold."),
                     (_usd(a - b * qm / 2), "Go up from the quantity where MR = MC to the demand curve."),
                     (_usd(pm + 2 if pm + 2 < a else pm - 1), "Read the demand curve above the quantity where MR = MC.")],
                    sub="monopoly",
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
    names = list(pts)
    labels = rng.sample(["J", "K", "L", "M"], 4)          # letters that carry no hint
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
        return text(rng, f"Which point {which}?", point(right),
                    [(point(n), "Points on the curve are attainable and efficient; a point inside is inefficient and a point beyond is unattainable.")
                     for n in names if n != right], sub="ppc", est=80, tags=TAGS, stim=stim, why=f"{point(right)}: {why}")
    if d == "medium":
        gain, cost = xd - xb, on(xb) - on(xd)
        return _ask(rng, stim, f"The economy moves from point {key['B']} to point {key['D']}. What is the opportunity cost of "
                               f"the additional {gx.lower()}?", tons(cost),
                    [(tons(on(xd)), f"That is what is still produced at point {key['D']}, not what was given up."),
                     (tons(on(xb)), f"That is the amount produced at point {key['B']}."),
                     (tons(cost * 2), f"Subtract the amount at point {key['D']} from the amount at point {key['B']}."),
                     (tons(cost / 2), f"Subtract the amount at point {key['D']} from the amount at point {key['B']}.")],
                    sub="ppc", why=f"Output of {y_name} falls from {on(xb):g} to {on(xd):g}: {cost:g} given up for {gain:g} more {gx.lower()}.")
    which, right, wrong = rng.choice([
        (f"allow the economy to produce at point {key['C']}",
         "An advance in technology that raises output of both goods",
         ["Putting unemployed workers back to work", f"Producing fewer {gx.lower()} and more {y_name}",
          "A rise in the prices of both goods"]),
        (f"move the economy from point {key['A']} to point {key['B']}",
         "Putting idle workers and factories to use",
         ["An advance in technology that shifts the curve outward", f"Giving up some {gx.lower()} to make more {y_name}",
          "A fall in the size of the labor force"]),
    ])
    return text(rng, f"Which change would {which}?", right,
                [(w, "Compare where the point lies: inside the curve, on it or beyond it.") for w in wrong],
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
    full = y + rng.choice([-100, 100])
    ad0, as0 = pl + 20 * y / step, pl - 20 * y / step
    if as0 < 0 or ad0 > 200:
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
                     (pair(pl + 20, y - 100), "Read the point where AD and SRAS cross.")],
                    sub="ad_as", why=f"AD and SRAS cross at a price level of {pl:g} and real GDP of ${y:g} billion.")
    if d == "medium":
        return _ask(rng, stim, "The economy is in short-run equilibrium. Which statement is correct?",
                    f"There is {'a' if kind[0] == 'r' else 'an'} {kind} gap of ${gap:g} billion",
                    [(f"There is {'a' if other[0] == 'r' else 'an'} {other} gap of ${gap:g} billion",
                      f"Output of ${y:g} billion is {'below' if y < full else 'above'} full-employment output of ${full:g} billion."),
                     (f"There is {'a' if kind[0] == 'r' else 'an'} {kind} gap of ${full:g} billion", "The gap is the distance between actual and full-employment output."),
                     (f"There is {'a' if other[0] == 'r' else 'an'} {other} gap of ${y:g} billion", "The gap is the distance between actual and full-employment output."),
                     (f"There is {'a' if kind[0] == 'r' else 'an'} {kind} gap of ${gap * 2:g} billion", "Subtract actual output from full-employment output.")],
                    sub="ad_as", why=f"Short-run output is ${y:g} billion and LRAS is at ${full:g} billion: {'a' if kind[0] == 'r' else 'an'} {kind} gap of ${gap:g} billion.")
    if rng.random() < 0.5:
        right = ("An increase in government spending, which shifts AD to the right" if y < full
                 else "An increase in income taxes, which shifts AD to the left")
        wrong = [("A decrease in government spending, which shifts AD to the left" if y < full
                  else "A decrease in income taxes, which shifts AD to the right", f"That would widen the {kind} gap."),
                 ("A central bank sale of bonds, which shifts AD to the left" if y < full
                  else "A central bank purchase of bonds, which shifts AD to the right", f"That would widen the {kind} gap."),
                 ("An increase in government spending, which shifts LRAS to the right" if y < full
                  else "An increase in income taxes, which shifts LRAS to the left", "Spending and taxes work through aggregate demand.")]
        return text(rng, "Which policy would move the economy toward full-employment output?", right, wrong, sub="ad_as",
                    est=95, tags=TAGS, stim=stim,
                    why=f"Output is {'below' if y < full else 'above'} LRAS, so aggregate demand must {'rise' if y < full else 'fall'}.")
    right = ("Nominal wages fall, SRAS shifts to the right, and the price level falls" if y < full
             else "Nominal wages rise, SRAS shifts to the left, and the price level rises")
    wrong = [("Nominal wages rise, SRAS shifts to the left, and the price level rises" if y < full
              else "Nominal wages fall, SRAS shifts to the right, and the price level falls",
              f"That is the adjustment to {'an' if other[0] == 'i' else 'a'} {other} gap."),
             ("LRAS shifts to the left until it meets the short-run equilibrium" if y < full
              else "LRAS shifts to the right until it meets the short-run equilibrium", "Full-employment output does not move to meet a gap."),
             ("AD shifts to the right as the government raises its spending" if y < full
              else "AD shifts to the left as the government cuts its spending", "The question rules out a change in policy.")]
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
                     (f"{i1 + 1:g}%", "Read the rate where MS crosses MD."),
                     (f"{i1 - 2:g}%", "Read the rate where MS crosses MD.")],
                    sub="money_market", why=f"MS crosses MD at a quantity of ${m1:g} billion and a rate of {i1:g}%.")
    m2 = m1 + rng.choice([-100, 100])
    i2 = rate(m2)
    stim = graph("The money market", "Quantity of money ($ billions)", "Nominal interest rate (%)", 600, 10,
                 [md, ("MS1", [(m1, 0), (m1, 10)]), ("MS2", [(m2, 0), (m2, 10)])], x_step=100, y_step=1)
    up = i2 > i1
    if d == "medium":
        say = lambda a, b, act: f"It {'rises' if b > a else 'falls'} from {a:g}% to {b:g}%; the central bank {act} government bonds"
        return text(rng, "The money supply shifts from MS1 to MS2. What happens to the nominal interest rate, and which "
                         "action by the central bank would cause the shift?", say(i1, i2, "sold" if up else "bought"),
                    [(say(i1, i2, "bought" if up else "sold"), "Buying bonds puts money into the banking system; selling bonds takes it out."),
                     (say(i2, i1, "sold" if up else "bought"), "Read the rate at MS1 first, then at MS2."),
                     (say(i2, i1, "bought" if up else "sold"), "Read the rate at MS1 first, then at MS2.")],
                    sub="money_market", est=95, tags=TAGS, stim=stim,
                    why=f"The money supply {'falls' if up else 'rises'} from ${m1:g} to ${m2:g} billion, which a bond "
                        f"{'sale' if up else 'purchase'} would cause, and the rate moves from {i1:g}% to {i2:g}%.")
    say = lambda inv, ad: f"Investment {inv}, and aggregate demand shifts to the {ad}"
    right = say("falls", "left") if up else say("rises", "right")
    return text(rng, "The money supply shifts from MS1 to MS2. What is the short-run effect on investment spending and on "
                     "aggregate demand?", right,
                [(say("rises", "right") if up else say("falls", "left"), f"The interest rate {'rises' if up else 'falls'} here, from {i1:g}% to {i2:g}%."),
                 (say("falls", "right") if up else say("rises", "left"), "Investment is part of aggregate demand, so the two move together."),
                 (say("rises", "left") if up else say("falls", "right"), "Investment is part of aggregate demand, so the two move together.")],
                sub="money_market", est=95, tags=TAGS, stim=stim,
                why=f"The interest rate {'rises' if up else 'falls'} from {i1:g}% to {i2:g}%. Borrowing becomes "
                    f"{'dearer' if up else 'cheaper'}, so investment {'falls' if up else 'rises'} and AD shifts {'left' if up else 'right'}.")


# --------------------------------------------------------------------------- loanable funds

@retrying
def ag_loanable(rng, d):
    """The market for loanable funds and crowding out."""
    m = Market(rng, q_max=500, step=100, p_max=10, unit=1)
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
                     (pair(m.p + 1, m.q - 100), "That point is on the demand curve only."),
                     (pair(m.p - 1, m.q - 100), "That point is on the supply curve only.")],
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
        deficit, saving = "The government runs a larger budget deficit", "Households save a larger share of their income"
        right = say(deficit if demand_side else saving, m.p, r2)
        return text(rng, "Which event would cause the shift shown, and what is its effect?", right,
                    [(say(saving if demand_side else deficit, m.p, r2), "More saving shifts supply; more government borrowing shifts demand."),
                     (say(deficit if demand_side else saving, r2, m.p), "Read the rate at the first crossing, then at the second."),
                     (say("The government runs a smaller budget deficit" if demand_side else "Households save a smaller share of their income", m.p, r2),
                      "The curve has shifted to the right, not to the left.")],
                    sub="loanable_funds", est=95, tags=TAGS, stim=stim,
                    why=f"{'Demand' if demand_side else 'Supply'} has shifted right, and the crossing moves from {m.p:g}% to {r2:g}%.")
    for _ in range(200):                                    # a finer grid, and borrowing of three sizes
        m = Market(rng, q_max=400, step=50, p_max=10, unit=1)
        m.sd = m.ss = 1
        shift = rng.choice([100, 200, 300])
        q2, r2 = m.meet(shift, 0)
        if m.s(0) >= 0 and m.d(0) <= 10 and q2 <= 350 and r2 <= 9:
            break
    else:
        raise Degenerate("no loanable-funds market fits")
    stim = graph("The market for loanable funds", *axes, 400, 10, [m.demand("D1"), m.demand("D2", shift), m.supply("S")],
                 x_step=50, y_step=1)
    crowded = shift - (q2 - m.q)
    return _ask(rng, stim, f"The government borrows an extra ${shift:g} billion, which shifts demand from D1 to D2. By how much "
                           "does private borrowing fall?", f"${crowded:g} billion",
                [(f"${shift:g} billion", "That is the government's borrowing; total lending also rises."),
                 (f"${q2 - m.q:g} billion", "That is the rise in total lending."),
                 (f"${q2:g} billion", "That is the new total quantity of loanable funds."),
                 (f"${crowded / 2:g} billion", "Subtract the rise in total lending from the government's extra borrowing.")],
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
                     (f"{m.p + 2:g} pesos per dollar", "Read the rate where supply and demand cross."),
                     (f"{m.p - 4:g} pesos per dollar", "Read the rate where supply and demand cross.")],
                    sub="exchange_rates", why=f"Supply and demand cross at {m.p:g} pesos per dollar.")
    sign = rng.choice([1, -1])
    q2, p2 = m.meet(sign * 200, 0)
    if not (0 < p2 < 24 and 0 < q2 < 500):
        return ag_forex(rng, d)
    stim = graph("The market for U.S. dollars", *axes, 500, 24, [m.demand("D1"), m.demand("D2", sign * 200), m.supply("S")],
                 x_step=100, y_step=2)
    up = p2 > m.p
    if d == "medium":
        say = lambda cause, word: f"{cause}; the dollar {word}"
        more, less = "Mexican buyers want more goods made in the United States", "Mexican buyers want fewer goods made in the United States"
        right = say(more if up else less, "appreciates" if up else "depreciates")
        return text(rng, "Which event would cause the shift from D1 to D2, and what happens to the dollar?", right,
                    [(say(less if up else more, "appreciates" if up else "depreciates"), "To buy U.S. goods, Mexican buyers must first buy dollars."),
                     (say(more if up else less, "depreciates" if up else "appreciates"), f"A dollar now costs {p2:g} pesos where it cost {m.p:g}."),
                     (say("U.S. buyers want more goods made in Mexico", "appreciates" if up else "depreciates"),
                      "U.S. buyers supply dollars to get pesos; that would move the supply curve.")],
                    sub="exchange_rates", est=95, tags=TAGS, stim=stim,
                    why=f"Demand for dollars has shifted {'right' if up else 'left'}, and a dollar's price moves from {m.p:g} to {p2:g} pesos.")
    say = lambda a, b: f"U.S. goods become {a} for Mexican buyers, and Mexican goods become {b} for U.S. buyers"
    dear, cheap = "more expensive", "cheaper"
    right = say(dear, cheap) if up else say(cheap, dear)
    return text(rng, "Demand for dollars shifts from D1 to D2. Because of the change in the exchange rate alone, what "
                     "happens to the prices that buyers in each country pay for the other's goods?", right,
                [(say(cheap, dear) if up else say(dear, cheap), f"The dollar {'appreciates' if up else 'depreciates'}: it moves from {m.p:g} to {p2:g} pesos."),
                 (say(dear, dear), "When one currency gains value, the other loses it: the two prices move in opposite directions."),
                 (say(cheap, cheap), "When one currency gains value, the other loses it: the two prices move in opposite directions.")],
                sub="exchange_rates", est=95, tags=TAGS, stim=stim,
                why=f"The dollar moves from {m.p:g} to {p2:g} pesos, so it {'appreciates' if up else 'depreciates'}. A dollar's worth "
                    f"of U.S. goods costs Mexican buyers {'more' if up else 'fewer'} pesos, and a peso's worth of Mexican goods "
                    f"costs U.S. buyers {'fewer' if up else 'more'} dollars.")
