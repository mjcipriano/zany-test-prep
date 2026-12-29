"""Graph-reading families for AP Calculus AB and BC.

Every family draws its figure with the builders in ``figures.py`` and
computes its answer from the same numbers the figure is drawn from. The
families are registered in ``calc_topics.FAMILIES`` (this module holds no
table of its own). ``precalc_graphs`` reuses the helpers at the top.

Conventions: ``fn(rng, difficulty) -> body``; four options; the three tiers of
a family ask different things of the figure; a draw whose numbers would make
two options equal raises ``Degenerate`` and is drawn again (``@retrying``).
The description (``alt``) of every figure starts with its data, because the
duplicate check reads the first characters of the figure.
"""
from __future__ import annotations

import math
import re
from fractions import Fraction

from . import figures as G
from .ap_core import Degenerate, by_rank, m, retrying, text
from .util import factor

TAGS = ["graph"]
_PLAIN = re.compile(r"^[−-]?\d+(\.\d+)?$")
DNE = "The limit does not exist"


# --------------------------------------------------------------------------- helpers

class Pi:
    """An exact number of the form q + pπ (areas with a semicircle in them)."""

    def __init__(self, q=0, p=0):
        self.q, self.p = Fraction(q), Fraction(p)

    def __add__(self, o):
        o = o if isinstance(o, Pi) else Pi(o)
        return Pi(self.q + o.q, self.p + o.p)

    __radd__ = __add__

    def __neg__(self):
        return Pi(-self.q, -self.p)

    def __sub__(self, o):
        return self + (-(o if isinstance(o, Pi) else Pi(o)))

    def __rsub__(self, o):
        return Pi(o) - self

    def __mul__(self, k):
        return Pi(self.q * k, self.p * k)

    __rmul__ = __mul__

    def __abs__(self):
        return self if float(self) >= 0 else -self

    def __float__(self):
        return float(self.q) + float(self.p) * math.pi

    def __str__(self):
        def pis(p):
            num = {1: "", -1: "−"}.get(p.numerator, m(p.numerator))
            return f"{num}π" + ("" if p.denominator == 1 else f"/{p.denominator}")
        if self.p == 0:
            return n_(self.q)
        if self.q == 0:
            return pis(self.p)
        return f"{n_(self.q)} {'+' if self.p > 0 else '−'} {pis(abs(self.p))}"


def n_(v) -> str:
    """A number as a student reads it: 3, −2, 2.5, 4/3 (and 2 + π/2)."""
    if isinstance(v, Pi):
        return str(v)
    if isinstance(v, float):                      # a rounded reading, not an exact value: write it as a decimal
        return f"{round(v, 3):g}".replace("-", "−")
    v = Fraction(v)
    if v.denominator == 1:
        return m(v.numerator)
    if v.denominator in (2, 4, 5, 10, 20):
        return f"{float(v):g}".replace("-", "−")
    return m(v)


def ask(rng, fig, prompt, right, wrong, *, sub, why, tags=(), est=90):
    """A question over text options. Options that are plain numbers go through
    ``by_rank``; a draw with fewer than three distinct wrong options is
    degenerate."""
    seen, opts = {right}, []
    for w, note in wrong:
        if w not in seen:
            seen.add(w)
            opts.append((w, note))
    if len(opts) < 3:
        raise Degenerate(prompt)
    return text(rng, prompt, right, by_rank(rng, right, opts), sub=sub, why=why, est=est, tags=TAGS + list(tags),
                stim=G.stimulus(fig))


def asknum(rng, fig, prompt, val, wrong, *, sub, why, tags=(), est=90, fmt=n_, slips="scale"):
    """A question whose answer is a number. ``wrong`` is ``(value, note)``.
    Plain numbers are ranked by ``by_rank``; numbers written another way
    (a fraction, a multiple of π) are spread over the ranks here."""
    right = fmt(val)
    seen, opts, vals = {right}, [], []
    for v, note in wrong:
        s = fmt(v)
        if s not in seen and abs(float(v) - float(val)) > 1e-9:
            seen.add(s)
            opts.append((s, note))
            vals.append(float(v))
    if len(opts) < 3:
        raise Degenerate(prompt)
    if all(_PLAIN.match(s) for s in [right] + [o for o, _ in opts]):
        chosen = by_rank(rng, right, opts, slips=slips)
    else:
        below = [o for o, v in zip(opts, vals) if v < float(val)]
        above = [o for o, v in zip(opts, vals) if v > float(val)]
        target = rng.randrange(4)
        feasible = [k for k in range(4) if k <= len(below) and 3 - k <= len(above)]
        if not feasible:
            raise Degenerate(prompt)
        k = min(feasible, key=lambda k: (abs(k - target), k))
        chosen = below[:k] + above[:3 - k]
    return text(rng, prompt, right, chosen, sub=sub, why=why, est=est, tags=TAGS + list(tags), stim=G.stimulus(fig))


def pt(p) -> str:
    return f"({n_(p[0])}, {n_(p[1])})"


def par(v) -> str:
    """A number for use after a minus sign: −2 becomes (−2)."""
    return f"({n_(v)})" if float(v) < 0 else n_(v)


def plain(text) -> str:
    """A figure's description with ordinary hyphens for minus signs. The
    duplicate checks read only the first 160 characters of a figure, in which
    every other character outside ASCII counts as six: a description must
    get all of its data in before that."""
    return text.replace("−", "-")


def herm(x0, y0, s0, x1, y1, s1, n=8):
    """Points on the cubic through (x0, y0) and (x1, y1) with slopes s0, s1."""
    h, out = x1 - x0, []
    for i in range(n + 1):
        t = i / n
        y = ((2 * t ** 3 - 3 * t ** 2 + 1) * y0 + (t ** 3 - 2 * t ** 2 + t) * h * s0
             + (-2 * t ** 3 + 3 * t ** 2) * y1 + (t ** 3 - t ** 2) * h * s1)
        out.append((round(x0 + h * t, 3), round(y, 3)))
    return out


def powpts(far, tip, power, n=9):
    """Points from ``far`` to ``tip`` on y − y_tip ∝ |x − x_tip|^power, close
    together near the tip, where the slope is infinite (power 2/3 makes a
    cusp when both sides rise or fall together, 1/3 a vertical tangent)."""
    out = []
    for i in range(n + 1):
        t = 1 - i / n
        out.append((round(tip[0] + (far[0] - tip[0]) * t ** 3, 4), round(tip[1] + (far[1] - tip[1]) * t ** (3 * power), 4)))
    return out


def axes(lo, hi, step=1):
    return (lo, hi, step)


def axis_words(xr, yr, xl="x", yl="y"):
    return (f"Horizontal axis: {xl}, {n_(xr[0])} to {n_(xr[1])}. Vertical axis: {yl}, {n_(yr[0])} to {n_(yr[1])}. "
            f"Grid lines every {n_(xr[2])} and {n_(yr[2])}.")


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


# --------------------------------------------------------------------------- a graph with marked features

_FEATURE_WORDS = {"corner": "a sharp corner", "cusp": "a sharp point where the curve is vertical on both sides (a cusp)",
                  "vtan": "a point where it is vertical for an instant, without a corner",
                  "smooth": "a smooth turning point with a level tangent"}


class Features:
    """The graph of f on [lo, hi] with one feature at each of several whole
    x-values: ``jump``, ``hole`` (with the point moved), ``gap`` (a hole
    with no value), ``corner``, ``cusp``, ``vtan`` (vertical tangent) or
    ``smooth`` (a smooth turning point). Everything a question needs is in
    ``self.at[x]``: ``kind``, ``left`` and ``right`` (the one-sided limits)
    and ``value`` (None if f is not defined there)."""

    def __init__(self, rng, kinds, *, lo=-5, hi=5, ylo=-4, yhi=4, caption="Graph of f"):
        self.lo, self.hi = lo, hi
        self.xr, self.yr = axes(lo, hi), axes(ylo, yhi)
        for _ in range(400):
            if self._try(rng, list(kinds), ylo, yhi):
                break
        else:
            raise Degenerate("features")
        self.fig = self._draw(caption)

    def _try(self, rng, kinds, ylo, yhi):
        lo, hi = self.lo, self.hi
        xs = sorted(rng.sample(range(lo + 2, hi - 1), len(kinds)))
        if any(b - a < 2 for a, b in zip(xs, xs[1:])):
            return False
        ys = lambda: rng.randint(ylo + 1, yhi - 1)
        nodes = []
        for x, kind in zip(xs, kinds):
            left = ys()
            right, value = left, left
            if kind == "jump":
                right = ys()
                if abs(right - left) < 2:
                    return False
                value = rng.choice([left, right])
            elif kind == "hole":
                value = ys()
                if abs(value - left) < 2:
                    return False
            elif kind == "gap":
                value = None
            nodes.append({"x": x, "kind": kind, "left": left, "right": right, "value": value})
        ends = [rng.randint(ylo, yhi), rng.randint(ylo, yhi)]
        stops = [(lo, ends[0], ends[0])] + [(nd["x"], nd["left"], nd["right"]) for nd in nodes] + [(hi, ends[1], ends[1])]
        # secant slope of each piece
        sec = [(stops[i + 1][1] - stops[i][2]) / (stops[i + 1][0] - stops[i][0]) for i in range(len(stops) - 1)]
        if any(abs(s) < 0.3 for s in sec):
            return False
        for i, nd in enumerate(nodes):
            d1, d2 = sec[i], sec[i + 1]
            if nd["kind"] == "corner" and (abs(d1 - d2) < 1.5 or d1 * d2 > 0 and min(abs(d1), abs(d2)) > 1.2):
                return False
            if nd["kind"] in ("cusp", "smooth") and d1 * d2 > 0:
                return False                    # both sides must rise to it, or both fall
            if nd["kind"] == "vtan" and d1 * d2 < 0:
                return False
            if nd["kind"] in ("cusp", "vtan") and min(abs(d1), abs(d2)) < 0.5:
                return False
            # A piece that ends in a cusp or a vertical tangent is drawn from a power curve, whose slope at its
            # other end cannot be chosen: a neighbor that needs a set slope there (a smooth turn, a corner of a
            # given sharpness) or is itself such a piece is not allowed.
            if nd["kind"] in ("cusp", "vtan") and any(0 <= j < len(nodes) and nodes[j]["kind"] in ("cusp", "vtan", "smooth", "corner")
                                                      for j in (i - 1, i + 1)):
                return False
        self.nodes, self.stops, self.sec = nodes, stops, sec
        self.at = {nd["x"]: nd for nd in nodes}
        return True

    def _end_slope(self, i, side):
        """The slope piece ``i`` must have at its ``side`` (0 left, 1 right),
        or None when it is free."""
        j = i - 1 + side                         # index of the node at that end
        if j < 0 or j >= len(self.nodes):
            return None
        kind = self.nodes[j]["kind"]
        d1, d2 = self.sec[j], self.sec[j + 1]
        if kind == "smooth":
            return 0.0
        if kind == "corner":
            return self.sec[i]
        if kind in ("hole", "gap"):
            return 0.0 if d1 * d2 <= 0 else math.copysign(min(abs(d1), abs(d2)), d1)
        return None

    def _draw(self, caption):
        lines, marks, said = [], [], []
        for i in range(len(self.stops) - 1):
            a, b = (self.stops[i][0], self.stops[i][2]), (self.stops[i + 1][0], self.stops[i + 1][1])
            ka = self.nodes[i - 1]["kind"] if i >= 1 else None
            kb = self.nodes[i]["kind"] if i < len(self.nodes) else None
            d = self.sec[i]
            if kb in ("cusp", "vtan"):
                pts = powpts(a, b, 2 / 3 if kb == "cusp" else 1 / 3)
            elif ka in ("cusp", "vtan"):
                pts = list(reversed(powpts(b, a, 2 / 3 if ka == "cusp" else 1 / 3)))
            else:
                s0, s1 = self._end_slope(i, 0), self._end_slope(i, 1)
                if s0 is None and s1 is None:
                    s0 = d * (0.4 if (i + len(self.nodes)) % 2 else 1.6)
                if s0 is None:
                    s0 = clamp(2 * d - s1, min(0, 3 * d), max(0, 3 * d))
                if s1 is None:
                    s1 = clamp(2 * d - s0, min(0, 3 * d), max(0, 3 * d))
                s0, s1 = (clamp(s, min(0, 3 * d), max(0, 3 * d)) for s in (s0, s1))
                pts = [a, b] if abs(s0 - d) < 1e-9 and abs(s1 - d) < 1e-9 else herm(a[0], a[1], s0, b[0], b[1], s1)
            lines.append(G.line("", pts, curve=len(pts) > 2, color="accent", label_at="none"))
            said.append(f"{pt(a)} to {pt(b)}")
        notes = []
        for nd in self.nodes:
            x, kind = nd["x"], nd["kind"]
            if kind == "jump":
                marks.append(G.point(x, nd["left"], open=nd["value"] != nd["left"], color="accent"))
                marks.append(G.point(x, nd["right"], open=nd["value"] != nd["right"], color="accent"))
                dot = lambda y: "a filled dot" if nd["value"] == y else "an open circle"
                notes.append(f"At x = {n_(x)} the graph breaks: the part on the left ends at {pt((x, nd['left']))} with "
                             f"{dot(nd['left'])} and the part on the right starts at {pt((x, nd['right']))} with "
                             f"{dot(nd['right'])}.")
            elif kind in ("hole", "gap"):
                marks.append(G.point(x, nd["left"], open=True, color="accent"))
                if kind == "hole":
                    marks.append(G.point(x, nd["value"], color="accent"))
                notes.append(f"At x = {n_(x)} the curve passes through an open circle at {pt((x, nd['left']))}"
                             + (f", and a separate filled dot is at {pt((x, nd['value']))}." if kind == "hole"
                                else "; no dot is drawn at that x-value."))
            else:
                notes.append(f"At {pt((x, nd['left']))} the unbroken graph has {_FEATURE_WORDS[kind]}.")
        codes = {"jump": lambda nd: f"break from height {nd['left']} to {nd['right']} (dot at {nd['value']})",
                 "hole": lambda nd: f"open circle at height {nd['left']}, dot at {nd['value']}",
                 "gap": lambda nd: f"open circle at height {nd['left']}, no dot",
                 "corner": lambda nd: f"sharp corner at height {nd['left']}", "cusp": lambda nd: f"cusp at height {nd['left']}",
                 "vtan": lambda nd: f"vertical for an instant at height {nd['left']}",
                 "smooth": lambda nd: f"level turn at height {nd['left']}"}
        key = "; ".join(f"x = {nd['x']}: {codes[nd['kind']](nd)}" for nd in self.nodes)
        alt = (f"Graph of f, ends at heights {self.stops[0][1]} and {self.stops[-1][1]}; {key}. Its pieces run " + "; ".join(said) + ". " + " ".join(notes)
               + " Between these x-values the graph is a smooth curve. " + axis_words(self.xr, self.yr))
        return G.graph(caption, "x", "y", self.xr, self.yr, lines=lines, points=marks, alt=plain(alt))

    def ordinary(self, rng, count=1):
        """Whole x-values strictly inside the graph where nothing happens."""
        free = [x for x in range(self.lo + 1, self.hi) if x not in self.at]
        return rng.sample(free, count)

    def span(self):
        return f"{n_(self.lo)} ≤ x ≤ {n_(self.hi)}"


def _xeq(x):
    return f"x = {n_(x)}"


# --------------------------------------------------------------------------- Unit 1: limits from a graph

@retrying
def gl_limits(rng, d):
    """One-sided limits, a jump, and a hole whose point sits elsewhere."""
    g = Features(rng, rng.sample(["jump", "hole", rng.choice(["corner", "jump", "hole"])], 3))
    jumps = [nd for nd in g.nodes if nd["kind"] == "jump"]
    holes = [nd for nd in g.nodes if nd["kind"] == "hole"]
    intro = f"The graph of the function f is shown for {g.span()}. "
    if d == "easy":
        nd = rng.choice(jumps)
        side = rng.choice(["left", "right"])
        val, other = (nd["left"], nd["right"]) if side == "left" else (nd["right"], nd["left"])
        wrong = [(other, f"That is the limit from the other side; follow the graph toward x = {n_(nd['x'])} from the {side}."),
                 (nd["x"], "That is the x-value being approached, not the height of the graph."),
                 (Fraction(val + other, 2), "A one-sided limit follows one branch; the two branches are not averaged.")]
        wrong += [(h["value"], "That is a value of f at another point.") for h in holes]
        wrong += [(val + k, f"From the {side} the graph heads for the height {n_(val)}. Check it on the grid.") for k in (1, -1, 2, -2, 3, -3)]
        return asknum(rng, g.fig, intro + f"What is the limit of f(x) as x approaches {n_(nd['x'])} from the {side}?",
                      val, wrong, sub="one_sided_limits", tags=["limits", "one-sided"],
                      why=f"Coming from the {side}, the graph heads for the point {pt((nd['x'], val))}, so the limit is "
                          f"{n_(val)}. Whether the circle there is open or filled does not matter.")
    if d == "medium":
        nd = rng.choice(holes if rng.random() < 0.7 else jumps)
        a = nd["x"]
        stem = intro + f"What is the limit of f(x) as x approaches {n_(a)}?"
        if nd["kind"] == "hole":
            L, V = nd["left"], nd["value"]
            numbers = [(n_(V), f"That is f({n_(a)}), the filled dot. The limit follows the curve, which heads for {n_(L)}."),
                       (n_(Fraction(L + V, 2)), "The limit is where the curve heads, not a mix of that and the dot."),
                       (n_(a), "That is the x-value, not the height of the graph.")]
            rng.shuffle(numbers)
            return ask(rng, g.fig, stem, n_(L),
                       [numbers[0], (DNE, "Both sides head for the same height, so the limit exists."), *numbers[1:]],
                       sub="estimate_limits", tags=["limits", "removable"],
                       why=f"From both sides the curve heads for the open circle at {pt((a, L))}, so the limit is {n_(L)}. "
                           f"The filled dot shows f({n_(a)}) = {n_(V)}, which does not change the limit.")
        L, R = nd["left"], nd["right"]
        numbers = [(n_(L), "That is only the limit from the left."), (n_(R), "That is only the limit from the right."),
                   (n_(Fraction(L + R, 2)), "Averaging the two one-sided limits does not make a limit.")]
        rng.shuffle(numbers)
        return ask(rng, g.fig, stem, DNE, numbers, sub="estimate_limits", tags=["limits", "jump"],
                   why=f"From the left the graph heads for {n_(L)}; from the right it heads for {n_(R)}. The one-sided "
                       f"limits differ, so the limit does not exist.")
    if not (jumps and holes):
        raise Degenerate("needs a jump and a hole")
    j, h = rng.choice(jumps), rng.choice(holes)
    side = rng.choice(["left", "right"])
    one, other = (j["left"], j["right"]) if side == "left" else (j["right"], j["left"])
    if rng.random() < 0.5:
        val = one + h["left"]
        return asknum(rng, g.fig, intro + f"What is the sum of the limit of f(x) as x approaches {n_(j['x'])} from the "
                                          f"{side} and the limit of f(x) as x approaches {n_(h['x'])}?", val,
                      [(one + h["value"], f"The limit at x = {n_(h['x'])} is where the curve heads, {n_(h['left'])}, not the filled dot."),
                       (other + h["left"], f"Use the branch on the {side} of x = {n_(j['x'])}."),
                       (other + h["value"], "Check both readings: the side of the jump, and the open circle rather than the dot."),
                       *[(val + k, f"The two heights are {n_(one)} and {n_(h['left'])}. Check them on the grid.") for k in (1, -1, 2, -2, 3, -3)]],
                      sub="estimate_limits", tags=["limits", "one-sided", "removable"],
                      why=f"From the {side} at x = {n_(j['x'])} the graph heads for {n_(one)}. At x = {n_(h['x'])} both sides "
                          f"head for the open circle at height {n_(h['left'])}. The sum is {n_(val)}.")
    val = h["value"] - one
    return asknum(rng, g.fig, intro + f"What is f({n_(h['x'])}) minus the limit of f(x) as x approaches {n_(j['x'])} from "
                                      f"the {side}?", val,
                  [(h["left"] - one, f"f({n_(h['x'])}) is the filled dot, {n_(h['value'])}; the open circle marks the limit."),
                   (h["value"] - other, f"Use the branch on the {side} of x = {n_(j['x'])}."),
                   (one - h["value"], "Subtract in the order asked."), (h["left"] - other, f"f({n_(h['x'])}) is the filled dot, and the limit is taken from the {side}."),
                   *[(val + k, f"The two heights are {n_(h['value'])} and {n_(one)}. Check them on the grid.") for k in (1, -1, 2, -2, 3, -3)]],
                  sub="estimate_limits", tags=["limits", "one-sided", "removable"],
                  why=f"The filled dot gives f({n_(h['x'])}) = {n_(h['value'])}. From the {side} at x = {n_(j['x'])} the "
                      f"graph heads for {n_(one)}. The difference is {n_(val)}.")


@retrying
def gl_asymptotes(rng, d):
    """Infinite limits and limits at infinity read from a graph with asymptotes."""
    a, L = rng.randint(-3, 3), rng.randint(-3, 3)
    k, p = rng.choice([-2, -1, 1, 2]), rng.choice([1, 2])
    xr, yr = axes(-6, 6), axes(-6, 6)
    f = lambda x: L + k / (x - a) ** p
    up_right = k > 0
    up_left = up_right if p == 2 else not up_right
    inf = lambda up: "∞" if up else "−∞"
    word = lambda up: "rises without bound" if up else "falls without bound"
    alt = (f"Curve through {pt((a - 1, f(a - 1)))} and {pt((a + 1, f(a + 1)))} with dashed lines x = {n_(a)} and y = {n_(L)}. "
           f"Dashed vertical line at x = {n_(a)} and dashed horizontal line at y = {n_(L)}. The curve has two branches. "
           f"Left of the vertical line it stays close to the horizontal line at the far left and {word(up_left)} as x "
           f"nears {n_(a)}. Right of the vertical line it {word(up_right)} as x nears {n_(a)} and comes back close to "
           f"the horizontal line at the far right. It passes through {pt((a - 1, f(a - 1)))} and {pt((a + 1, f(a + 1)))}. "
           + axis_words(xr, yr))
    fig = G.graph("Graph of f", "x", "y", xr, yr, lines=[G.fn("", f, -6, 6, n=60, color="accent", arrows="both", label_at="none")],
                  vlines=[{"x": a}], hlines=[{"y": L}], alt=plain(alt))
    intro = "The graph of the function f is shown, with its asymptotes dashed. "
    if d == "easy":
        if rng.random() < 0.6:
            side = rng.choice(["left", "right"])
            right = inf(up_left if side == "left" else up_right)
            return ask(rng, fig, intro + f"What is the limit of f(x) as x approaches {n_(a)} from the {side}?", right,
                       [(inf(right == "−∞"), f"Follow the branch on the {side} of the dashed vertical line: it "
                                             f"{word(right == '∞')}."),
                        (n_(L), "That is the level the graph approaches far to the left and right, not near the vertical asymptote."),
                        (n_(a), "That is the x-value being approached."),
                        (n_(f(a + 1) if side == "right" else f(a - 1)), "That is one value of f near the asymptote, not what f approaches.")],
                       sub="infinite_limits", tags=["limits", "infinite", "asymptotes"],
                       why=f"On the {side} of x = {n_(a)} the graph {word(right == '∞')}, so the limit is {right}.")
        return ask(rng, fig, intro + "Which line is the vertical asymptote of the graph?", _xeq(a),
                   [(f"y = {n_(L)}", "That is the horizontal asymptote."), (f"x = {n_(L)}" if L != a else f"x = {n_(a + 1)}", "Read where the dashed vertical line meets the x-axis."),
                    (f"y = {n_(a)}" if L != a else f"y = {n_(a - 1)}", "A vertical line has an equation of the form x = a number."),
                    (_xeq(-a) if a else _xeq(1), "Check the sign of the x-value.")],
                   sub="vertical_asymptotes", tags=["limits", "asymptotes"],
                   why=f"The graph is unbounded on both sides of the dashed vertical line, which crosses the x-axis at {n_(a)}.")
    if d == "medium":
        end = rng.choice(["∞", "−∞"])
        wrong = [(n_(a), "That is where the vertical asymptote is."), (inf(up_right), "Far from the vertical asymptote the graph levels off."),
                 (inf(not up_right), "Far from the vertical asymptote the graph levels off."), ("0" if L else "1", "Read the height of the dashed horizontal line."),
                 (n_(-L) if L else "−1", "Check the sign of the level the graph approaches.")]
        rng.shuffle(wrong)
        return ask(rng, fig, intro + f"What is the limit of f(x) as x approaches {end}?", n_(L), wrong,
                   sub="limits_at_infinity", tags=["limits", "infinity", "asymptotes"],
                   why=f"Far to the {'right' if end == '∞' else 'left'} the graph gets closer and closer to the dashed "
                       f"horizontal line y = {n_(L)}, so the limit is {n_(L)}.")
    say = lambda lf, rt: (f"The limit of f(x) as x approaches {n_(a)} is {inf(lf)} from the left and {inf(rt)} from the right")
    right = say(up_left, up_right)
    return ask(rng, fig, intro + f"Which statement about f near x = {n_(a)} is true?", right,
               [(say(lf, rt), " ".join([f"On the left of the dashed line the graph {word(up_left)}."] * (lf != up_left) + [f"On the right of the dashed line the graph {word(up_right)}."] * (rt != up_right)))
                for lf in (True, False) for rt in (True, False) if (lf, rt) != (up_left, up_right)],
               sub="infinite_limits", tags=["limits", "infinite", "one-sided"],
               why=f"Left of x = {n_(a)} the graph {word(up_left)}; right of it the graph {word(up_right)}.")


# --------------------------------------------------------------------------- Units 1 and 2: continuity and differentiability

@retrying
def gc_continuity(rng, d):
    """Where a graphed function is continuous, and which condition fails."""
    intro = "The graph of the function f is shown for {}. "
    if d == "easy":
        bad = rng.choice(["jump", "hole", "gap"])
        g = Features(rng, rng.sample([bad, "corner", rng.choice(["smooth", "vtan", "corner"])], 3))
        x = next(nd["x"] for nd in g.nodes if nd["kind"] == bad)
        others = [nd["x"] for nd in g.nodes if nd["kind"] != bad] + g.ordinary(rng, 1)
        why = {"jump": "the two sides head for different heights", "hole": "the filled dot is not where the curve heads",
               "gap": "f has no value there (only an open circle)"}[bad]
        return ask(rng, g.fig, intro.format(g.span()) + "At which of these values of x is f not continuous?", _xeq(x),
                   [(_xeq(o), "The graph is unbroken there: you can trace through that point without lifting the pencil.") for o in others],
                   sub="continuity", tags=["continuity"],
                   why=f"At x = {n_(x)} {why}. At the other values the graph is unbroken, even where it has a corner.")
    if d == "medium":
        g = Features(rng, rng.sample(["jump", rng.choice(["hole", "gap"]), rng.choice(["corner", "vtan"])], 3))
        jump = next(nd for nd in g.nodes if nd["kind"] == "jump")
        hole = next(nd for nd in g.nodes if nd["kind"] in ("hole", "gap"))
        rest = [nd["x"] for nd in g.nodes if nd not in (jump, hole)] + g.ordinary(rng, 1)
        if rng.random() < 0.5:
            return ask(rng, g.fig, intro.format(g.span()) + "At which value of x does the limit of f(x) exist although f "
                                                           "is not continuous there?", _xeq(hole["x"]),
                       [(_xeq(jump["x"]), "There the two sides head for different heights, so the limit does not exist."),
                        *[(_xeq(o), "f is continuous there.") for o in rest]],
                       sub="removable_discontinuity", tags=["continuity", "removable"],
                       why=f"At x = {n_(hole['x'])} both sides head for the open circle at height {n_(hole['left'])}, so the "
                           f"limit exists, but f({n_(hole['x'])}) is not that height.")
        return ask(rng, g.fig, intro.format(g.span()) + "At which value of x does the limit of f(x) fail to exist?",
                   _xeq(jump["x"]),
                   [(_xeq(hole["x"]), "Both sides head for the same open circle there, so the limit exists."),
                    *[(_xeq(o), "The graph is unbroken there, so the limit is the height of the graph.") for o in rest]],
                   sub="discontinuities", tags=["continuity", "jump"],
                   why=f"At x = {n_(jump['x'])} the graph heads for {n_(jump['left'])} from the left and {n_(jump['right'])} "
                       f"from the right.")
    kinds = rng.sample(["jump", "hole", "gap", "corner"], 3)
    g = Features(rng, kinds)
    nd = rng.choice(g.nodes)
    a = n_(nd["x"])
    opts = {"gap": f"f({a}) is not defined",
            "jump": f"f({a}) is defined, but the limit of f(x) as x approaches {a} does not exist",
            "hole": f"f({a}) is defined and the limit of f(x) as x approaches {a} exists, but the two are not equal",
            "corner": f"f is continuous at x = {a}"}
    notes = {"gap": "f has a value at that x-value: one of the circles there is filled, or the curve passes through it.",
             "jump": "Compare the heights the graph heads for from the left and from the right.",
             "hole": "Compare where the curve heads with where the filled dot is.",
             "corner": "Continuity needs a value, a limit, and the two to be equal."}
    why = {"gap": lambda: f"Only an open circle is drawn at x = {a}, so f has no value there.",
           "jump": lambda: f"One of the two circles at x = {a} is filled, so f({a}) is defined; the sides head for "
                           f"{n_(nd['left'])} and {n_(nd['right'])}, so there is no limit.",
           "hole": lambda: f"Both sides head for {n_(nd['left'])}, but the filled dot puts f({a}) at {n_(nd['value'])}.",
           "corner": lambda: f"The graph is unbroken at x = {a}: the limit and the value are both {n_(nd['left'])}. A "
                             f"corner affects the derivative, not continuity."}
    return ask(rng, g.fig, intro.format(g.span()) + f"Which statement about f at x = {a} is true?", opts[nd["kind"]],
               [(opts[k], notes[k]) for k in ("gap", "jump", "hole", "corner") if k != nd["kind"]],
               sub="continuity", tags=["continuity", "definition"], why=why[nd["kind"]]())


@retrying
def gd_differentiable(rng, d):
    """Corners, cusps, vertical tangents and breaks: where f′ does not exist."""
    intro = "The graph of the function f is shown for {}. "
    if d == "easy":
        sharp = rng.choice(["corner", "corner", "cusp"])
        g = Features(rng, rng.sample([sharp, rng.choice(["jump", "hole"]), rng.choice(["jump", "gap", "smooth"])], 3))
        x = next(nd["x"] for nd in g.nodes if nd["kind"] == sharp)
        wrong = [(_xeq(nd["x"]), "f is not continuous there." if nd["kind"] != "smooth" else
                  "The graph turns smoothly there, with a level tangent: f is differentiable.") for nd in g.nodes if nd["x"] != x]
        wrong += [(_xeq(o), "The graph is smooth there, so f is differentiable.") for o in g.ordinary(rng, 1)]
        return ask(rng, g.fig, intro.format(g.span()) + "At which value of x is f continuous but not differentiable?", _xeq(x), wrong,
                   sub="differentiability", tags=["derivative", "differentiability"],
                   why=f"At x = {n_(x)} the graph is unbroken but comes to a sharp point, so the slopes from the two "
                       f"sides do not agree.")
    if d == "medium":
        kind = rng.choice(["corner", "break", "vtan"])
        other = [k for k in ("corner", "jump", "vtan", "smooth") if k != {"break": "jump"}.get(kind, kind)]
        first = {"corner": "corner", "break": rng.choice(["jump", "hole"]), "vtan": "vtan"}[kind]
        g = Features(rng, rng.sample([first, *rng.sample(other, 2)], 3))
        nd = next(nd for nd in g.nodes if nd["kind"] == first)
        opts = {"corner": "The graph turns a sharp corner there", "break": "The graph has a break at that point",
                "vtan": "The tangent to the graph is vertical", "flat": "The tangent to the graph is level"}
        notes = {"corner": {"break": "The two parts of the graph do not meet at that point, so there is no corner: the graph is broken.",
                            "vtan": "The graph passes through that point without turning sharply."}.get(kind),
                 "break": "The graph is unbroken at that point.",
                 "vtan": {"break": "The graph is not vertical at that point; it is broken there.",
                          "corner": "The graph is not vertical at that point; it turns sharply."}.get(kind),
                 "flat": "A horizontal tangent would mean the derivative is 0, which exists."}
        return ask(rng, g.fig, intro.format(g.span()) + f"Why is f not differentiable at x = {n_(nd['x'])}?", opts[kind],
                   [(opts[k], notes[k]) for k in ("corner", "break", "vtan", "flat") if k != kind],
                   sub="differentiability", tags=["derivative", "differentiability"],
                   why={"corner": f"At x = {n_(nd['x'])} the graph is unbroken, but its slope changes abruptly from one side to the other.",
                        "break": f"At x = {n_(nd['x'])} the graph is broken, and a function that is not continuous at a point cannot be differentiable there.",
                        "vtan": f"At x = {n_(nd['x'])} the graph is unbroken and smooth, but it is vertical for an instant, so the slope is not a real number."}[kind])
    kinds = [rng.choice(["jump", "hole", "gap", "corner", "cusp", "vtan", "smooth", "smooth"]) for _ in range(4)]
    if kinds.count("smooth") == 4:
        raise Degenerate("nothing to count")
    g = Features(rng, kinds, lo=-6, hi=6)
    count = sum(1 for k in kinds if k != "smooth")
    breaks = sum(1 for k in kinds if k in ("jump", "hole", "gap"))
    return asknum(rng, g.fig, intro.format(g.span()) + f"At how many values of x in the interval "
                                                      f"{n_(g.lo)} < x < {n_(g.hi)} is f not differentiable?", count,
                  [(breaks, "Count the sharp points and vertical tangents as well as the breaks."),
                   (count - breaks, "A function is not differentiable where it is not continuous: count the breaks too."),
                   (4, "A smooth turning point has a level tangent; f is differentiable there."),
                   *[(v, "Count each break, sharp point and vertical tangent once.") for v in (count + 1, count - 1, count + 2, 0, 5, 6)]],
                  sub="differentiability", tags=["derivative", "differentiability"], slips="step",
                  why="f fails to be differentiable at " + ", ".join(_xeq(nd["x"]) for nd in g.nodes if nd["kind"] != "smooth")
                      + f": {count} value{'s' if count != 1 else ''}. Breaks, sharp points and vertical tangents count; smooth turning points do not.")


# --------------------------------------------------------------------------- a cubic whose derivatives are known

class Cubic:
    """f(x) = c + 1.5A(v³/3 − v) with v = (x − mid)/w: a turning point of
    height c + A at x = mid − w, one of height c − A at x = mid + w, and a
    point of inflection at (mid, c). ``d1`` and ``d2`` are f′ and f″."""

    def __init__(self, rng):
        self.w = rng.choice([1, 2])
        self.mid = rng.randint(-1, 1)
        self.A = rng.choice([-3, -2, 2, 3])
        self.c = rng.randint(-1, 1)
        half = 3 if self.w == 1 else 5
        self.xr = axes(self.mid - half, self.mid + half)
        self.yr = axes(self.c - abs(self.A) - 1, self.c + abs(self.A) + 1)

    def x(self, v):
        return self.mid + v * self.w

    def f(self, x):
        v = (x - self.mid) / self.w
        return self.c + 1.5 * self.A * (v ** 3 / 3 - v)

    def d1(self, x):
        v = (x - self.mid) / self.w
        return 1.5 * self.A / self.w * (v * v - 1)

    def d2(self, x):
        return 3 * self.A * (x - self.mid) / self.w ** 3

    def shape(self):
        hi, lo = ("high", "low") if self.A > 0 else ("low", "high")
        return (f"a {hi} point at {pt((self.x(-1), self.c + self.A))} and a {lo} point at {pt((self.x(1), self.c - self.A))}, "
                f"changing the way it bends at {pt((self.mid, self.c))}")

    def fig(self, labeled, caption="Graph of f"):
        """The curve with named points ``[(name, x)]`` marked on it."""
        pts = [G.point(round(x, 3), round(self.f(x), 3), name) for name, x in labeled]
        where = ", ".join(f"{name} at {pt((round(x, 2), round(self.f(x), 2)))}" for name, x in labeled)
        alt = (f"Points marked on the curve: {where}. The curve {'rises' if self.A > 0 else 'falls'} from the lower left "
               f"edge of the grid, has {self.shape()}, and leaves through the {'upper' if self.A > 0 else 'lower'} right. "
               if self.A > 0 else
               f"Points marked on the curve: {where}. The curve falls from the upper left edge of the grid, has "
               f"{self.shape()}, and leaves through the lower right. ") + axis_words(self.xr, self.yr)
        return G.graph(caption, "x", "y", self.xr, self.yr,
                       lines=[G.fn("", self.f, self.xr[0], self.xr[1], n=40, color="accent", label_at="none")], points=pts, alt=plain(alt))


_NAMES = "PQRS"


@retrying
def gd_slope_signs(rng, d):
    """The sign and size of f′ and f″ at labeled points of the graph of f."""
    cu = Cubic(rng)
    intro = "The graph of the function f is shown, with labeled points on it. "
    sign = lambda v: "positive" if v > 0 else "negative"
    if d == "easy":
        vs = rng.choice([[-1.6, -1, 0, 1], [-1, 0, 1, 1.6]])
        pts = [(name, cu.x(v)) for name, v in zip(_NAMES, vs)]
        want = rng.choice(["positive", "negative"])
        hit = [name for name, x in pts if abs(cu.d1(x)) > 1e-9 and sign(cu.d1(x)) == want]
        if len(hit) != 1:
            raise Degenerate("slope sign")
        return ask(rng, cu.fig(pts), intro + f"At which of the points is f′(x) {want}?", hit[0],
                   [(name, "The tangent there is level, so f′ is 0." if abs(cu.d1(x)) < 1e-9 else
                     f"The graph is {'rising' if cu.d1(x) > 0 else 'falling'} there, so f′ is {sign(cu.d1(x))}.")
                    for name, x in pts if name != hit[0]],
                   sub="concavity", tags=["derivative", "slope"],
                   why=f"f′ is the slope of the graph. Only at {hit[0]} is the graph {'rising' if want == 'positive' else 'falling'}; "
                       f"at the turning points the slope is 0.")
    if d == "medium":
        pts = [(name, cu.x(v)) for name, v in zip(_NAMES, [-1.5, -0.5, 0.5, 1.5])]
        s1, s2 = rng.choice(["positive", "negative"]), rng.choice(["positive", "negative"])
        hit = next(name for name, x in pts if sign(cu.d1(x)) == s1 and sign(cu.d2(x)) == s2)
        both = f"both {s1}" if s1 == s2 else f"{s1} and f″(x) {s2}"
        stem = (f"At which of the points are f′(x) and f″(x) {both}?" if s1 == s2 else
                f"At which of the points is f′(x) {both}?")
        return ask(rng, cu.fig(pts), intro + stem, hit,
                   [(name, f"There the graph is {'rising' if cu.d1(x) > 0 else 'falling'} and concave "
                           f"{'up' if cu.d2(x) > 0 else 'down'}: f′ is {sign(cu.d1(x))} and f″ is {sign(cu.d2(x))}.")
                    for name, x in pts if name != hit],
                   sub="concavity", tags=["derivative", "concavity"],
                   why=f"f′ {s1} means the graph is {'rising' if s1 == 'positive' else 'falling'}; f″ {s2} means it is concave "
                       f"{'up' if s2 == 'positive' else 'down'}. Only {hit} is on such a stretch.")
    vs = sorted([rng.choice([-1.6, 1.6]), rng.choice([-1, 1]), rng.choice([-0.5, 0, 0.5])])
    pts = [(name, cu.x(v)) for name, v in zip("PQR", vs)]
    order = sorted(pts, key=lambda p: cu.d1(p[1]))
    say = lambda seq: " < ".join(f"f′({name})" for name, _ in seq)
    how = lambda x: "0" if abs(cu.d1(x)) < 1e-9 else "positive" if cu.d1(x) > 0 else "negative"

    def slip(seq):                                             # the first two neighbors that stand the wrong way round
        (n1, x1), (n2, x2) = next(pair for pair in zip(seq, seq[1:]) if cu.d1(pair[0][1]) > cu.d1(pair[1][1]))
        a, b = how(x1), how(x2)
        return f"The slope is {b} at {n2} and {a} at {n1}, so f′({n2}) is less than f′({n1})." if a != b else f"The graph is steeper at {n1 if a == 'positive' else n2}, so f′({n2}) is less than f′({n1})."
    alts = [[order[i] for i in perm] for perm in ((2, 1, 0), (1, 0, 2), (0, 2, 1), (1, 2, 0), (2, 0, 1))]
    rng.shuffle(alts)
    return ask(rng, cu.fig(pts), intro + "Which list puts the values of f′ at the three points in order from least to greatest?",
               say(order), [(say(a), slip(a)) for a in alts],
               sub="concavity", tags=["derivative", "slope"],
               why=" ".join(f"At {name} the graph is " + ("level, so the slope is 0." if abs(cu.d1(x)) < 1e-9 else
                                                          "rising, so the slope is positive." if cu.d1(x) > 0 else "falling, so the slope is negative.")
                            for name, x in order) + f" So {say(order)}.")


# --------------------------------------------------------------------------- a curve through whole-number points

class Wave:
    """A curve through whole-number points that turns only at such points and
    crosses the x-axis only at such points (the app draws a curve that passes
    through every point and never swings past one). ``turns`` are its interior
    high and low points, ``cross`` its sign changes, ``touch`` the turning
    points that lie on the axis."""

    def __init__(self, rng, k, *, lo=-5, hi=5, ymax=3, touch=False, min_cross=1):
        for _ in range(600):
            if self._try(rng, k, lo, hi, ymax, touch) and len(self.cross) >= min_cross:
                break
        else:
            raise Degenerate("wave")
        self.lo, self.hi = lo, hi
        self.xr, self.yr = axes(lo, hi), axes(-ymax - 1, ymax + 1)

    def _try(self, rng, k, lo, hi, ymax, touch):
        up = rng.random() < 0.5
        vals, kinds = [rng.choice([v for v in range(-ymax, ymax + 1) if v])], []
        spot = rng.randrange(k) if touch else None
        for i in range(k + 1):
            prev = vals[-1]
            if i == spot:
                if (prev > 0) == up or prev == 0:
                    return False
                nxt = 0
            else:
                pool = [v for v in range(-ymax, ymax + 1) if v and (v > prev if up else v < prev)]
                if not pool:
                    return False
                nxt = rng.choice(pool)
            vals.append(nxt)
            kinds.append("high" if up else "low")
            up = not up
        need = [2 if a * b < 0 else 1 for a, b in zip(vals, vals[1:])]
        extra = (hi - lo) - sum(need)
        if extra < 0:
            return False
        for _ in range(extra):
            need[rng.randrange(len(need))] += 1
        nodes, turns, cross, touches = [(lo, vals[0])], [], [], []
        x = lo
        for i, w in enumerate(need):
            a, b = vals[i], vals[i + 1]
            if a * b < 0:
                z = x + rng.randint(1, w - 1)
                nodes.append((z, 0))
                cross.append((z, "up" if b > 0 else "down"))
            x += w
            nodes.append((x, b))
            if i < k:
                turns.append((x, b, kinds[i]))
                if b == 0:
                    touches.append(x)
        self.nodes, self.turns, self.cross, self.touch, self.vals = nodes, turns, cross, touches, vals
        return True

    def value(self, x):
        """The height at x, were the points joined by straight lines."""
        for (xa, ya), (xb, yb) in zip(self.nodes, self.nodes[1:]):
            if xa <= x <= xb:
                return Fraction(ya) + Fraction(yb - ya) * Fraction(x - xa) / (xb - xa)
        raise ValueError(x)

    def signs(self):
        """[(x0, x1, sign)]: the stretches between sign changes."""
        edges = [self.lo] + [x for x, _ in self.cross] + [self.hi]
        first = 1 if self.vals[0] > 0 else -1
        return [(a, b, first * (-1) ** i) for i, (a, b) in enumerate(zip(edges, edges[1:]))]

    def runs(self):
        """[(x0, x1, "up" | "down")]: the stretches between turning points."""
        edges = [self.lo] + [x for x, _, _ in self.turns] + [self.hi]
        ups = ["up" if b > a else "down" for a, b in zip(self.vals, self.vals[1:])]
        return [(a, b, u) for (a, b), u in zip(zip(edges, edges[1:]), ups)]

    def fig(self, caption, name, *, straight=False, yl="y"):
        words = []
        for x, y in self.nodes[1:-1]:
            turn = next((k for tx, _, k in self.turns if tx == x), None)
            if turn:
                words.append(f"a {turn} point at {pt((x, y))}" + (" on the x-axis" if y == 0 else ""))
            else:
                words.append(f"crossing the x-axis at x = {n_(x)} going {next(k for cx, k in self.cross if cx == x)}")
        alt = ("Curve through " + ", ".join(pt(p) for p in self.nodes) + ". "
               + f"It is the graph of {name}; from {pt(self.nodes[0])}: " + ", then ".join(words) + f", ending at {pt(self.nodes[-1])}. "
               + ("The points are joined by straight line segments. " if straight else
                  "It is a smooth curve, level at its high and low points. ") + axis_words(self.xr, self.yr))
        return G.graph(caption, "x", yl, self.xr, self.yr,
                       lines=[G.line("", self.nodes, curve=not straight, color="accent", label_at="none")], alt=plain(alt))


def _iv(a, b):
    return f"{n_(a)} < x < {n_(b)}"


@retrying
def ga_fprime_extrema(rng, d):
    """The graph of f′ is given: where f rises, and where it has extrema."""
    if d == "hard":
        w = Wave(rng, rng.choice([2, 3]), min_cross=2)
        fig = w.fig("Graph of f′, the derivative of f", "f′", straight=True)
        # f relative to f(lo), at every node, by exact areas of the triangles and trapezoids
        rel, total = {w.lo: Fraction(0)}, Fraction(0)
        for (xa, ya), (xb, yb) in zip(w.nodes, w.nodes[1:]):
            total += Fraction(ya + yb, 2) * (xb - xa)
            rel[xb] = total
        want = rng.choice(["maximum", "minimum"])
        cands = [w.lo, w.hi] + [x for x, k in w.cross]
        best = sorted(cands, key=lambda x: rel[x], reverse=want == "maximum")
        if abs(rel[best[0]] - rel[best[1]]) < 1:
            raise Degenerate("two candidates too close")
        ext = [x for x, _, k in w.turns if k == ("high" if want == "maximum" else "low")]
        wrong = [(_xeq(x), f"f is {'higher' if want == 'maximum' else 'lower'} at x = {n_(best[0])}: compare the areas "
                           f"between the graph of f′ and the x-axis.") for x in best[1:]]
        wrong += [(_xeq(x), f"That is where f′, not f, has its {want}.") for x in ext]
        return ask(rng, fig, f"The graph of f′, the derivative of f, consists of line segments, as shown, for "
                             f"{n_(w.lo)} ≤ x ≤ {n_(w.hi)}. At what value of x does f attain its absolute {want} on "
                             f"that interval?", _xeq(best[0]), wrong,
                   sub="extrema", tags=["derivative", "extrema", "candidates-test"], est=120,
                   why="Compare f at the endpoints and where f′ changes sign, using areas under f′ as the change in f. "
                       "Relative to f(" + n_(w.lo) + "): " + ", ".join(f"x = {n_(x)}: {n_(rel[x])}" for x in sorted(cands))
                       + f". The {want} is at x = {n_(best[0])}.")
    w = Wave(rng, rng.choice([2, 3]), min_cross=2)
    fig = w.fig("Graph of f′, the derivative of f", "f′")
    intro = f"The graph of f′, the derivative of the function f, is shown for {n_(w.lo)} ≤ x ≤ {n_(w.hi)}. "
    if d == "easy":
        want = rng.choice(["increasing", "decreasing"])
        s = 1 if want == "increasing" else -1
        good = [(a, b) for a, b, sg_ in w.signs() if sg_ == s]
        bad = [(a, b) for a, b, sg_ in w.signs() if sg_ != s]
        # stretches where f′ itself rises (or falls) that are not inside one sign region
        runs = [(a, b) for a, b, u in w.runs() if u == ("up" if s > 0 else "down")
                and not any(ga <= a and b <= gb for ga, gb in good)]
        other = [(a, b) for a, b, u in w.runs() if not any(ga <= a and b <= gb for ga, gb in good) and (a, b) not in runs]
        right = rng.choice(good)
        wrong = [(_iv(a, b), f"There f′ is {want}, but f′ is not {'positive' if s > 0 else 'negative'} throughout: the "
                             f"sign of f′, not its direction, decides whether f rises.") for a, b in runs]
        wrong += [(_iv(a, b), f"There f′ is {'negative' if s > 0 else 'positive'}, so f is "
                              f"{'decreasing' if s > 0 else 'increasing'}.") for a, b in bad]
        wrong += [(_iv(a, b), f"f′ changes sign inside that interval, so f is not {want} throughout.") for a, b in other]
        return ask(rng, fig, intro + f"On which interval is f {want}?", _iv(*right), wrong,
                   sub="increasing_decreasing", tags=["derivative", "first-derivative"],
                   why=f"f is {want} where f′ is {'positive' if s > 0 else 'negative'}, that is where the graph of f′ lies "
                       f"{'above' if s > 0 else 'below'} the x-axis: {_iv(*right)}.")
    want = rng.choice(["maximum", "minimum"])
    hits = [x for x, k in w.cross if k == ("down" if want == "maximum" else "up")]
    if len(hits) != 1:
        raise Degenerate("one extremum of the kind asked")
    wrong = [(_xeq(x), f"There f′ changes from {'negative to positive' if k == 'up' else 'positive to negative'}: a relative "
                       f"{'minimum' if k == 'up' else 'maximum'} of f.") for x, k in w.cross if x != hits[0]]
    wrong += [(_xeq(x), f"That is a {k} point of f′. f has an extremum where f′ changes sign, not where f′ turns.")
              for x, _, k in w.turns]
    return ask(rng, fig, intro + f"At what value of x does f have a relative {want}?", _xeq(hits[0]), wrong,
               sub="extrema", tags=["derivative", "first-derivative-test"],
               why=f"f has a relative {want} where f′ changes from "
                   f"{'positive to negative' if want == 'maximum' else 'negative to positive'}: at x = {n_(hits[0])}.")


@retrying
def ga_fprime_concavity(rng, d):
    """The graph of f′ is given: concavity and points of inflection of f."""
    if d == "hard":
        w = Wave(rng, rng.choice([2, 3, 4]), touch=rng.random() < 0.6, min_cross=0)
        fig = w.fig("Graph of f′, the derivative of f", "f′")
        n = len(w.turns)
        zeros = len(w.cross) + len(w.touch)
        return asknum(rng, fig, f"The graph of f′, the derivative of the function f, is shown for {n_(w.lo)} ≤ x ≤ {n_(w.hi)}. "
                                f"How many points of inflection does the graph of f have for {n_(w.lo)} < x < {n_(w.hi)}?", n,
                      [(zeros, "Those are the places where f′ is 0. Inflection points of f are where f′ turns."),
                       (len(w.cross), "Those are the sign changes of f′, which give the extrema of f."),
                       (n - len(w.touch), "A turning point of f′ on the x-axis still counts: f′ changes direction there."),
                       *[(v, "Count the high and low points of the graph of f′.") for v in (n + 1, n - 1, n + 2, 0, 5, 6)]],
                      sub="inflection_points", tags=["derivative", "concavity"], slips="step",
                      why=f"The graph of f changes concavity where f′ changes from rising to falling or back: at its "
                          f"high and low points, x = {', '.join(n_(x) for x, _, _ in w.turns)}. That is {n} point"
                          f"{'s' if n != 1 else ''}.")
    w = Wave(rng, rng.choice([2, 3] if d == "easy" else [1, 1, 2, 3]), min_cross=1)
    fig = w.fig("Graph of f′, the derivative of f", "f′")
    intro = f"The graph of f′, the derivative of the function f, is shown for {n_(w.lo)} ≤ x ≤ {n_(w.hi)}. "
    if d == "easy":
        want = rng.choice(["up", "down"])
        good = [(a, b) for a, b, u in w.runs() if u == want]
        right = rng.choice(good)
        wrong = [(_iv(a, b), f"There f′ is {'falling' if want == 'up' else 'rising'}, so the graph of f is concave "
                             f"{'down' if want == 'up' else 'up'}.") for a, b, u in w.runs() if u != want]
        wrong += [(_iv(a, b), f"That is where f′ is {'positive' if sg_ > 0 else 'negative'}. Concavity depends on whether "
                              f"f′ is rising or falling, and it does both in that interval.")
                  for a, b, sg_ in w.signs() if not any(ga <= a and b <= gb for ga, gb in good)
                  and not any(ra <= a and b <= rb for ra, rb, u in w.runs() if u != want)]
        return ask(rng, fig, intro + f"On which interval is the graph of f concave {want}?", _iv(*right), wrong,
                   sub="concavity", tags=["derivative", "concavity"],
                   why=f"The graph of f is concave {want} where f′ is {'increasing' if want == 'up' else 'decreasing'}: "
                       f"{_iv(*right)}.")
    turns = [x for x, _, _ in w.turns]
    zeros = [x for x, _ in w.cross]
    lst = lambda xs: " and ".join(_xeq(x) for x in xs) if len(xs) <= 2 else ", ".join(_xeq(x) for x in xs[:-1]) + f" and {_xeq(xs[-1])}"
    wrong = [(lst(zeros), "Those are the zeros of f′: possible extrema of f, not points of inflection."),
             (lst(sorted(turns + zeros)[:len(turns)]), "Use only the points where f′ changes from rising to falling or back."),
             (lst(sorted(turns + zeros)[-len(turns):]), "Use only the points where f′ changes from rising to falling or back.")]
    if len(turns) > 1:
        wrong += [(lst(turns[:1]), "f′ turns at more than one point."), (lst(turns[1:]), "f′ turns at more than one point.")]
    else:
        wrong += [(lst(sorted(turns + zeros[:1])), "Only one of those is a turning point of f′.")]
    return ask(rng, fig, intro + "At which value or values of x does the graph of f have a point of inflection?", lst(turns), wrong,
               sub="inflection_points", tags=["derivative", "concavity"],
               why=f"A point of inflection of f is where f′ changes from increasing to decreasing or back, which is at the "
                   f"high and low points of the graph of f′: {lst(turns)}.")


# --------------------------------------------------------------------------- the Mean Value Theorem

@retrying
def gt_mvt_graph(rng, d):
    """Average rate of change and the Mean Value Theorem, read from a graph."""
    if d == "easy":
        w = Wave(rng, rng.choice([1, 2]), min_cross=0, ymax=3)
        fig = w.fig("Graph of f", "f")
        xs = [x for x, _ in w.nodes]
        a, b = sorted(rng.sample(xs, 2))
        fa, fb = dict(w.nodes)[a], dict(w.nodes)[b]
        if fa == fb or b - a < 2:
            raise Degenerate("flat or short")
        val = Fraction(fb - fa, b - a)
        return asknum(rng, fig, f"The graph of the function f is shown. What is the average rate of change of f over the "
                                f"interval {n_(a)} ≤ x ≤ {n_(b)}?", val,
                      [(fb - fa, "That is the change in f. Divide by the length of the interval."),
                       (-val, "Subtract in the same order on top and bottom."),
                       (Fraction(b - a, fb - fa), "Divide the change in f by the change in x, not the other way round."),
                       (Fraction(fa + fb, 2), "That averages the two heights; a rate of change is a slope."),
                       (Fraction(fb, b) if b else Fraction(fa, a), "Use the slope between the two points, not f(x)/x."),
                       (Fraction(fb - fa, b - a + 1), "Count the units from one end of the interval to the other."),
                       (Fraction(fb - fa, b - a - 1), "Count the units from one end of the interval to the other."),
                       (Fraction(fa - fb, b - a + 1), "Check the order of subtraction and the length of the interval."),
                       (val * 2, "Check the length of the interval."), (val / 2, "Check the length of the interval.")],
                      sub="mean_value_theorem", tags=["rate-of-change", "secant"],
                      why=f"f({n_(a)}) = {n_(fa)} and f({n_(b)}) = {n_(fb)}, so the average rate of change is "
                          f"({n_(fb)} − {par(fa)})/({n_(b)} − {par(a)}) = {n_(val)}.")
    if d == "medium" and rng.random() < 0.5:
        # counting the points c has only two possible answers (a cubic has one or two); half the time ask for f'(c) itself
        w = Wave(rng, rng.choice([1, 2]), min_cross=0, ymax=3)
        fig = w.fig("Graph of f", "f")
        a, b = sorted(rng.sample([x for x, _ in w.nodes], 2))
        fa, fb = dict(w.nodes)[a], dict(w.nodes)[b]
        if fa == fb or b - a < 2:
            raise Degenerate("flat or short")
        val = Fraction(fb - fa, b - a)
        return asknum(rng, fig, f"The graph of the differentiable function f is shown. The Mean Value Theorem guarantees a number c, "
                                f"with {n_(a)} < c < {n_(b)}, at which f′(c) has what value?", val,
                      [(fb - fa, "That is f(b) − f(a). The theorem divides it by b − a."),
                       (-val, "Subtract in the same order on top and bottom."),
                       (Fraction(b - a, fb - fa), "The theorem gives [f(b) − f(a)]/(b − a), not its reciprocal."),
                       (Fraction(fa + fb, 2), "That averages the two heights. The theorem gives the slope of the line through the endpoints."),
                       (Fraction(0), "f′(c) = 0 is what Rolle's theorem gives, when f(a) = f(b). Here the two heights differ."),
                       (Fraction(fb - fa, b - a + 1), "Count the units from one end of the interval to the other."),
                       (Fraction(fb - fa, b - a - 1), "Count the units from one end of the interval to the other."),
                       (val * 2, "Check the length of the interval."), (val / 2, "Check the length of the interval.")],
                      sub="mean_value_theorem", tags=["mvt", "secant"],
                      why=f"The theorem gives a c with f′(c) = [f({n_(b)}) − f({n_(a)})]/({n_(b)} − {par(a)}) = "
                          f"({n_(fb)} − {par(fa)})/{n_(b - a)} = {n_(val)}.")
    if d == "medium":
        cu = Cubic(rng)
        steps = [-2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2] if cu.w == 2 else [-2, -1, 0, 1, 2]
        v1, v2 = sorted(rng.sample(steps, 2))
        if v2 - v1 < 1.5:
            raise Degenerate("short")
        m2 = (v1 * v1 + v1 * v2 + v2 * v2) / 3
        roots = [r for r in (-math.sqrt(m2), math.sqrt(m2)) if v1 < r < v2]
        if m2 < 0.05 or any(min(r - v1, v2 - r) < 0.25 for r in (-math.sqrt(m2), math.sqrt(m2)) if v1 - 0.25 < r < v2 + 0.25):
            raise Degenerate("a tangent point too close to an end")
        a, b = cu.x(v1), cu.x(v2)
        fa, fb = cu.f(a), cu.f(b)
        count = len(roots)
        slope = (fb - fa) / (b - a)
        cuts = [a] + [cu.x(r) for r in roots] + [b]
        parts = []
        for x0, x1 in zip(cuts, cuts[1:]):
            mid = (x0 + x1) / 2
            parts.append(f"from x = {n_(round(x0, 1))} to {n_(round(x1, 1))} the curve's slope is "
                         f"{'greater' if cu.d1(mid) > slope else 'less'} than the dashed line's")
        alt = (f"Curve from {pt((a, round(fa, 2)))} to {pt((b, round(fb, 2)))} with a dashed straight line joining its two "
               f"ends. Following the curve, " + "; ".join(parts) + ". " + axis_words(cu.xr, cu.yr))
        fig = G.graph("Graph of f", "x", "y", cu.xr, cu.yr,
                      lines=[G.fn("", cu.f, a, b, n=32, color="accent", label_at="none"),
                             G.line("", [(a, round(fa, 3)), (b, round(fb, 3))], dashed=True, color="ink", label_at="none")],
                      points=[G.point(a, round(fa, 3), color="accent"), G.point(b, round(fb, 3), color="accent")], alt=plain(alt))
        return asknum(rng, fig, f"The graph of the differentiable function f is shown for {n_(a)} ≤ x ≤ {n_(b)}, with the "
                                f"dashed line through its endpoints. How many values of c in the interval "
                                f"{n_(a)} < c < {n_(b)} satisfy the conclusion of the Mean Value Theorem for f on "
                                f"that interval?", count,
                      [(v, "Count the points where the tangent to the curve is parallel to the dashed line.")
                       for v in (3 - count, 0, 3, 4, 5)],
                      sub="mean_value_theorem", tags=["mvt"], slips="step",
                      why=f"The theorem's conclusion is f′(c) = the slope of the dashed line. The tangent to the curve is "
                          f"parallel to the dashed line at {count} point{'s' if count != 1 else ''} between the ends"
                          f" (near x = {' and x = '.join(n_(round(cu.x(r), 1)) for r in roots)}).")
    g = Features(rng, rng.sample(["jump", rng.choice(["corner", "cusp"]), rng.choice(["hole", "gap", "corner"])], 3))
    broken = [nd["x"] for nd in g.nodes if nd["kind"] in ("jump", "hole", "gap")]
    sharp = [nd["x"] for nd in g.nodes if nd["kind"] in ("corner", "cusp", "vtan")]
    good, bad = [], []
    for a in range(g.lo, g.hi - 1):
        for b in range(a + 2, min(a + 5, g.hi) + 1):
            if any(a <= x <= b for x in broken):
                if any(a < x < b for x in broken):
                    bad.append((a, b, f"f is not continuous at x = {n_(next(x for x in broken if a < x < b))}, inside the interval."))
                continue                          # a break at an endpoint: left out, it invites argument
            inside = [x for x in sharp if a < x < b]
            if inside:
                bad.append((a, b, f"f is not differentiable at x = {n_(inside[0])}, inside the interval."))
            else:
                good.append((a, b))
    if not good or len(bad) < 3:
        raise Degenerate("intervals")
    edge = [iv for iv in good if iv[0] in sharp or iv[1] in sharp]
    right = rng.choice(edge if edge and rng.random() < 0.6 else good)
    rng.shuffle(bad)
    bad.sort(key=lambda t: "continuous" in t[2])          # a mix of the two reasons
    picks = bad[:2] + bad[-2:]
    box = lambda a, b: f"{n_(a)} ≤ x ≤ {n_(b)}"
    return ask(rng, g.fig, f"The graph of the function f is shown for {g.span()}. On which of these intervals do the "
                           f"hypotheses of the Mean Value Theorem hold for f?", box(*right),
               [(box(a, b), note) for a, b, note in picks],
               sub="mean_value_theorem", tags=["mvt", "hypotheses"],
               why=f"The theorem needs f continuous on the closed interval and differentiable inside it. On "
                   f"{box(*right)} the graph has no break, and no sharp point strictly inside"
                   + (" (a sharp point at an endpoint does no harm)." if right in edge else "."))


# --------------------------------------------------------------------------- line segments and a semicircle

class Blocks:
    """A graph made of blocks that each start and end on the horizontal axis
    at a whole number: a triangle, a trapezoid, or a semicircle; the first
    block may instead start above or below the axis (a ramp) and the last may
    end off it (a rise). Areas are exact (``Pi``)."""

    def __init__(self, rng, *, total=8, semi=None, ramps=True, changes=1):
        for _ in range(600):
            if self._try(rng, total, semi, ramps) and self.changes >= changes:
                break
        else:
            raise Degenerate("blocks")

    def _try(self, rng, total, semi, ramps):
        x0 = rng.choice([-4, -2, 0, 0])
        blocks, x, sign = [], x0, rng.choice([1, -1])
        want_semi = rng.random() < 0.6 if semi is None else semi
        kinds = [rng.choice(["tri", "tri", "trap"]) for _ in range(rng.choice([3, 3, 4]))]
        if want_semi:
            kinds[rng.randrange(len(kinds))] = "semi"
        if ramps and kinds[0] != "semi" and rng.random() < 0.5:
            kinds[0] = "ramp"
        if ramps and kinds[-1] != "semi" and rng.random() < 0.4:
            kinds[-1] = "rise"
        for kind in kinds:
            h = sign * rng.randint(1, 3)
            if kind == "semi":
                r = rng.choice([1, 2])
                b = {"kind": kind, "x0": x, "x1": x + 2 * r, "r": r, "h": sign * r, "area": Pi(0, Fraction(sign * r * r, 2))}
            elif kind == "tri":
                w = rng.choice([2, 2, 3, 4])
                peak = x + rng.randint(1, w - 1)
                b = {"kind": kind, "x0": x, "x1": x + w, "h": h, "pts": [(x, 0), (peak, h), (x + w, 0)]}
            elif kind == "trap":
                w = rng.choice([3, 4])
                b = {"kind": kind, "x0": x, "x1": x + w, "h": h, "pts": [(x, 0), (x + 1, h), (x + w - 1, h), (x + w, 0)]}
            elif kind == "ramp":
                w = rng.choice([1, 2, 3])
                b = {"kind": kind, "x0": x, "x1": x + w, "h": h, "pts": [(x, h), (x + w, 0)]}
            else:
                w = rng.choice([1, 2])
                b = {"kind": kind, "x0": x, "x1": x + w, "h": h, "pts": [(x, 0), (x + w, h)]}
            if "pts" in b:
                b["area"] = Pi(sum(Fraction(ya + yb, 2) * (xb - xa) for (xa, ya), (xb, yb) in zip(b["pts"], b["pts"][1:])))
            blocks.append(b)
            x = b["x1"]
            if rng.random() < 0.75:
                sign = -sign
        if x - x0 != total:
            return False
        self.blocks, self.lo, self.hi = blocks, x0, x
        self.changes = sum(1 for a, b in zip(blocks, blocks[1:]) if a["h"] * b["h"] < 0)
        top = max(abs(b["h"]) for b in blocks)
        self.xr, self.yr = axes(x0, x), axes(-max(top, 2) - 1, max(top, 2) + 1)
        return True

    def block(self, x, side=1):
        """The block that holds x (the one on the right of a shared end when ``side`` is 1)."""
        for b in (self.blocks if side < 0 else reversed(self.blocks)):
            if b["x0"] <= x <= b["x1"]:
                return b
        raise ValueError(x)

    def value(self, x):
        b = self.block(x)
        if b["kind"] == "semi":
            c = b["x0"] + b["r"]
            return math.copysign(math.sqrt(max(0.0, b["r"] ** 2 - (x - c) ** 2)), b["h"])
        for (xa, ya), (xb, yb) in zip(b["pts"], b["pts"][1:]):
            if xa <= x <= xb:
                return Fraction(ya) + Fraction(yb - ya, xb - xa) * (Fraction(x) - xa)
        raise ValueError(x)

    def slope(self, x):
        """The slope at an x strictly inside a straight segment, else None."""
        for b in self.blocks:
            for (xa, ya), (xb, yb) in zip(b.get("pts", []), b.get("pts", [])[1:]):
                if xa < x < xb:
                    return Fraction(yb - ya, xb - xa)
        return None

    def safe(self):
        """Whole x-values where an exact area can start or stop."""
        out = []
        for x in range(self.lo, self.hi + 1):
            b = self.block(x)
            if b["kind"] != "semi" or x in (b["x0"], b["x1"], b["x0"] + b["r"]) or self.block(x, -1)["kind"] != "semi":
                out.append(x)
        return out

    def area(self, a, b):
        """The signed area from a to b (a < b, both from :meth:`safe`)."""
        total = Pi()
        for blk in self.blocks:
            lo, hi = max(a, blk["x0"]), min(b, blk["x1"])
            if lo >= hi:
                continue
            if blk["kind"] == "semi":
                c = blk["x0"] + blk["r"]
                halves = (1 if lo < c else 0) + (1 if hi > c else 0)
                total = total + blk["area"] * Fraction(halves, 2)
            else:
                for (xa, ya), (xb, yb) in zip(blk["pts"], blk["pts"][1:]):
                    l2, h2 = max(lo, xa), min(hi, xb)
                    if l2 < h2:
                        y = lambda x: Fraction(ya) + Fraction(yb - ya, xb - xa) * (Fraction(x) - xa)
                        total = total + (y(l2) + y(h2)) / 2 * (h2 - l2)
        return total

    def corners(self):
        """The x-values where the graph's height is a whole number that can be read off the grid: the ends of its
        segments, and the ends and middle of a semicircle."""
        out = set()
        for b in self.blocks:
            out |= {x for x, _ in b["pts"]} if "pts" in b else {b["x0"], b["x0"] + b["r"], b["x1"]}
        return sorted(out)

    def zeros(self):
        """[(x, changes_sign)] for the interior points on the axis."""
        return [(a["x1"], a["h"] * b["h"] < 0) for a, b in zip(self.blocks, self.blocks[1:])]

    def fig(self, caption, name, *, xl="x", yl="y"):
        lines, said, run = [], [], []

        def flush():
            if len(run) >= 2:
                lines.append(G.line("", list(run), color="accent", label_at="none"))
                said.append("line segments joining " + ", ".join(pt(p) for p in run))
            run.clear()
        for b in self.blocks:
            if b["kind"] == "semi":
                flush()
                c, r = b["x0"] + b["r"], b["r"]
                arc = [(round(c - r * math.cos(math.pi * i / 16), 4), round(math.copysign(r * math.sin(math.pi * i / 16), b["h"]), 4))
                       for i in range(17)]
                lines.append(G.line("", arc, curve=True, color="accent", label_at="none"))
                said.append(f"a semicircle {'above' if b['h'] > 0 else 'below'} the axis from {pt((b['x0'], 0))} to "
                            f"{pt((b['x1'], 0))}, {'highest' if b['h'] > 0 else 'lowest'} at {pt((c, b['h']))}")
            else:
                for p in b["pts"]:
                    if not run or run[-1] != p:
                        run.append(p)
        flush()
        key, last = [], None
        for b in self.blocks:
            pts = b.get("pts", [(b["x0"], 0), (b["x0"] + b.get("r", 0), b["h"]), (b["x1"], 0)])
            key.append(("semicircle " if b["kind"] == "semi" else "") + " ".join(f"({x},{y})" for x, y in pts if b["kind"] == "semi" or (x, y) != last))
            last = pts[-1]
        key = " ".join(k for k in key if k)
        alt = f"Graph through {key}. It is the graph of {name}: " + "; then ".join(said) + ". " + axis_words(self.xr, self.yr, xl, yl)
        return G.graph(caption, xl, yl, self.xr, self.yr, lines=lines, alt=plain(alt))


def _areas_why(bl, a, b):
    parts = []
    for blk in bl.blocks:
        lo, hi = max(a, blk["x0"]), min(b, blk["x1"])
        if lo < hi:
            parts.append(f"{n_(bl.area(lo, hi))} on [{n_(lo)}, {n_(hi)}]")
    return ", ".join(parts)


@retrying
def gi_accumulation(rng, d):
    """g(x) = the integral of a graphed f: values of g, g′, g″ and extrema of g."""
    semi = {"easy": False, "medium": True, "hard": None}[d]
    bl = Blocks(rng, semi=semi)
    safe = bl.safe()
    a = bl.lo if rng.random() < 0.7 else rng.choice([x for x, _ in bl.zeros()])
    fig = bl.fig("Graph of f", "f", xl="t")
    shape = "line segments and a semicircle" if any(b["kind"] == "semi" for b in bl.blocks) else "line segments"
    intro = (f"The graph of the function f, which consists of {shape}, is shown. Let g(x) be the integral of f(t) from "
             f"t = {n_(a)} to t = x. ")
    if d == "easy":
        ends = [x for x in bl.corners() if x > a and bl.block(x, -1)["x0"] >= a and bl.block(x, -1)["x0"] != a]
        if not ends:
            raise Degenerate("needs two blocks")
        c = rng.choice(ends)
        val = bl.area(a, c)
        total = sum((abs(bl.area(max(a, b["x0"]), min(c, b["x1"]))) for b in bl.blocks if max(a, b["x0"]) < min(c, b["x1"])), Pi())
        last = bl.block(c, -1)
        return asknum(rng, fig, intro + f"What is g({n_(c)})?", val,
                      [(total, "Area below the axis counts as negative in an integral."), (-val, "Keep the sign of each region."),
                       (bl.area(max(a, last["x0"]), c), f"Accumulate from t = {n_(a)}, including the earlier regions."),
                       (bl.value(c), f"That is f({n_(c)}), which is g′({n_(c)}), not g({n_(c)})."),
                       *[(val + j, f"The signed areas are {_areas_why(bl, a, c)}. Add them.") for j in (1, -1, 2, -2, 3, -3)],
                       (val * 2, "The area of a triangle is half its base times its height."),
                       (-total, "Regions above the axis count as positive.")],
                      sub="accumulation_functions", tags=["integration", "accumulation", "area"], est=110,
                      why=f"g({n_(c)}) is the signed area between the graph and the axis from {n_(a)} to {n_(c)}: "
                          f"{_areas_why(bl, a, c)}. The total is {n_(val)}.")
    if d == "medium":
        form = rng.choice(["semi", "semi", "g1", "g2"])
        if form == "semi":
            sb = next(b for b in bl.blocks if b["kind"] == "semi")
            ends = [x for x in safe if x >= sb["x1"] and x > a] if sb["x0"] >= a else []
            if not ends:
                raise Degenerate("semicircle before the start")
            c = rng.choice(ends)
            val = bl.area(a, c)
            circ = Pi(0, sb["area"].p * 2)
            rest = val - sb["area"]
            return asknum(rng, fig, intro + f"What is the value of g({n_(c)})?", val,
                          [(rest + circ, "The curved region is half a circle: its area is πr²/2."),
                           (rest - sb["area"], "Check whether the semicircle is above or below the axis."),
                           (rest + Pi(0, sb["area"].p / sb["r"]), "The area of a semicircle is πr²/2, not πr/2."),
                           (rest, "Include the semicircle."), (sb["area"], "Include the regions bounded by line segments."),
                           (-val, "Keep the sign of each region."), (val + 1, f"The signed areas are {_areas_why(bl, a, c)}. Add them."),
                           (val - 1, f"The signed areas are {_areas_why(bl, a, c)}. Add them.")],
                          sub="accumulation_functions", tags=["integration", "accumulation", "area"], est=120,
                          why=f"Signed areas from {n_(a)} to {n_(c)}: {_areas_why(bl, a, c)} (the semicircle has radius "
                              f"{sb['r']}, area π·{sb['r']}²/2). The total is {n_(val)}.")
        inner = [Fraction(x, 2) for x in range(2 * bl.lo + 1, 2 * bl.hi) if bl.slope(Fraction(x, 2)) not in (None, 0)
                 and bl.value(Fraction(x, 2)) != 0 and bl.value(Fraction(x, 2)) != bl.slope(Fraction(x, 2))
                 and (2 * bl.value(Fraction(x, 2))).denominator == 1]       # a height on a grid line or half-way between two
        if not inner:
            raise Degenerate("no point inside a sloping segment")
        c = rng.choice(inner)
        fc, sc = bl.value(c), bl.slope(c)
        if form == "g1":
            return asknum(rng, fig, intro + f"What is g′({n_(c)})?", fc,
                          [(sc, f"That is the slope of f at {n_(c)}, which is g″({n_(c)})."), (bl.area(min(a, c), max(a, c)) if c in safe and c != a else -sc, "That is not the height of the graph there. g′ is the integrand itself."),
                           (-fc, "Check whether the graph is above or below the axis there."), (0, "g′(x) = f(x), which is not 0 here."),
                           *[(fc + k, f"The graph has the height {n_(fc)} at t = {n_(c)}. Check it on the grid.") for k in (1, -1, 2, -2, 3, -3)]],
                          sub="accumulation_functions", tags=["integration", "ftc"],
                          why=f"By the Fundamental Theorem, g′(x) = f(x). The graph gives f({n_(c)}) = {n_(fc)}.")
        return asknum(rng, fig, intro + f"What is g″({n_(c)})?", sc,
                      [(fc, f"That is f({n_(c)}), which is g′({n_(c)})."), (-sc, "Check whether the segment rises or falls."),
                       (0, f"g″ = f′, and f is not level at t = {n_(c)}."), (1 / sc, "Slope is rise over run."),
                       *[(sc + k, f"The segment through t = {n_(c)} has the slope {n_(sc)}. Take rise over run between two of its grid points.") for k in (1, -1, 2, -2, 3, -3)]],
                      sub="accumulation_functions", tags=["integration", "ftc", "second-derivative"],
                      why=f"g′ = f, so g″ = f′: the slope of the segment through t = {n_(c)}, which is {n_(sc)}.")
    want = rng.choice(["maximum", "minimum"])
    cands = [bl.lo, bl.hi] + [x for x, _ in bl.zeros()]
    g = {x: float(bl.area(a, x)) if x > a else -float(bl.area(x, a)) if x < a else 0.0 for x in cands}
    best = sorted(cands, key=lambda x: g[x], reverse=want == "maximum")
    if abs(g[best[0]] - g[best[1]]) < 0.4:
        raise Degenerate("too close")
    peaks = [b["pts"][1][0] for b in bl.blocks if b["kind"] == "tri" and (b["h"] > 0) == (want == "maximum")]
    peaks += [b["x0"] + b["r"] for b in bl.blocks if b["kind"] == "semi" and (b["h"] > 0) == (want == "maximum")]
    wrong = [(_xeq(x), f"g is {'greater' if want == 'maximum' else 'less'} at x = {n_(best[0])}: compare the signed areas.") for x in best[1:]]
    wrong += [(_xeq(x), f"That is where f, not g, has a {want}.") for x in peaks]
    return ask(rng, fig, intro + f"At what value of x in the interval {n_(bl.lo)} ≤ x ≤ {n_(bl.hi)} does g attain its "
                               f"absolute {want}?", _xeq(best[0]), wrong,
               sub="accumulation_functions", tags=["integration", "accumulation", "extrema"], est=120,
               why=f"g′ = f, so g can only have an extremum at an endpoint or where f changes sign. Values of g there: "
                   + ", ".join(f"g({n_(x)}) = {n_(bl.area(a, x) if x > a else -bl.area(x, a) if x < a else 0)}" for x in sorted(cands))
                   + f". The {want} is at x = {n_(best[0])}.")


@retrying
def gi_ftc_area(rng, d):
    """Definite integrals from the graph by geometry, and net change."""
    bl = Blocks(rng, semi={"easy": False, "medium": False, "hard": True}[d])
    a, b = sorted(rng.sample(bl.corners(), 2))           # limits where the height is a whole number on the grid
    spans = [blk for blk in bl.blocks if max(a, blk["x0"]) < min(b, blk["x1"])]
    if len(spans) < 2 or len({blk["h"] > 0 for blk in spans}) < 2:
        raise Degenerate("needs regions of both signs")
    val = bl.area(a, b)
    total = sum((abs(bl.area(max(a, blk["x0"]), min(b, blk["x1"]))) for blk in spans), Pi())
    if d == "easy":
        fig = bl.fig("Graph of f", "f")
        return asknum(rng, fig, f"The graph of the function f consists of line segments, as shown. What is the value of the "
                                f"integral of f(x) from x = {n_(a)} to x = {n_(b)}?", val,
                      [(total, "Area below the x-axis counts as negative in an integral."), (-val, "Keep the sign of each region."),
                       (-total, "Regions above the x-axis count as positive."), (val * 2, "The area of a triangle is half its base times its height."),
                       (total * 2, "The area of a triangle is half its base times its height, and regions below the axis are negative."),
                       (val + 1, f"The signed areas are {_areas_why(bl, a, b)}. Add them."), (val - 1, f"The signed areas are {_areas_why(bl, a, b)}. Add them."),
                       (val + 2, f"The signed areas are {_areas_why(bl, a, b)}. Add them."), (val - 2, f"The signed areas are {_areas_why(bl, a, b)}. Add them.")],
                      sub="definite_integrals", tags=["integration", "area"], est=110,
                      why=f"Signed areas: {_areas_why(bl, a, b)}. The integral is {n_(val)}.")
    if d == "medium":
        fig = bl.fig("Graph of f′, the derivative of f", "f′")
        fa = rng.randint(-6, 8)
        return asknum(rng, fig, f"The graph of f′, the derivative of the function f, consists of line segments, as shown. "
                                f"If f({n_(a)}) = {n_(fa)}, what is f({n_(b)})?", fa + val,
                      [(val, f"That is the change in f. Add it to f({n_(a)})."), (fa + total, "Area below the x-axis lowers f."),
                       (fa - val, "Add the integral of f′; do not subtract it."), (fa + bl.value(b), f"f′({n_(b)}) is a slope, not the change in f."),
                       (fa + val * 2, "The area of a triangle is half its base times its height."),
                       *[(fa + val + j, f"The signed areas are {_areas_why(bl, a, b)}. Add them.") for j in (1, -1, 2, -2, 3, -3)]],
                      sub="ftc", tags=["integration", "ftc", "net-change"], est=120,
                      why=f"f({n_(b)}) = f({n_(a)}) + the integral of f′ from {n_(a)} to {n_(b)}. Signed areas: "
                          f"{_areas_why(bl, a, b)}, total {n_(val)}. So f({n_(b)}) = {n_(fa)} {"−" if float(val) < 0 else "+"} {n_(abs(val))} = {n_(fa + val)}.")
    fig = bl.fig("Graph of f", "f")
    k = rng.choice([1, 2, 3, -1, -2])
    width = b - a
    ans = val + k * width
    sb = next(blk for blk in bl.blocks if blk["kind"] == "semi")
    if not (a <= sb["x0"] and sb["x1"] <= b):
        raise Degenerate("semicircle outside")
    return asknum(rng, fig, f"The graph of the function f consists of line segments and a semicircle, as shown. What is the "
                            f"value of the integral of (f(x) {'+' if k > 0 else '−'} {abs(k)}) from x = {n_(a)} to x = {n_(b)}?", ans,
                  [(val, f"Add the integral of the constant: {n_(k)} times the length of the interval."),
                   (val + k, f"The constant is integrated over an interval of length {width}."),
                   (total + k * width, "Area below the x-axis counts as negative."),
                   (ans + sb["area"], "A semicircle of radius r has area πr²/2."),
                   (ans - sb["area"] * 2, "Check whether the semicircle is above or below the axis."),
                   (val - k * width, "Check the sign of the constant."), (ans + 1, f"The signed areas are {_areas_why(bl, a, b)}. Add them and the part from the constant."),
                   (ans - 1, f"The signed areas are {_areas_why(bl, a, b)}. Add them and the part from the constant.")],
                  sub="definite_integrals", tags=["integration", "area", "properties"], est=130,
                  why=f"Split the integral. The integral of f is the signed area: {_areas_why(bl, a, b)}, total {n_(val)}. "
                      f"The constant adds {n_(k)}·{width} = {n_(k * width)}. Together: {n_(ans)}.")


# --------------------------------------------------------------------------- velocity graphs

def _vel(rng, changes=1):
    bl = Blocks(rng, semi=False, changes=changes)
    shift = -bl.lo
    for b in bl.blocks:                               # time starts at 0
        b["x0"], b["x1"] = b["x0"] + shift, b["x1"] + shift
        b["pts"] = [(x + shift, y) for x, y in b["pts"]]
    bl.lo, bl.hi = 0, bl.hi + shift
    bl.xr = axes(0, bl.hi)
    return bl, bl.fig("Velocity of a particle", "v", xl="t (seconds)", yl="v (m/s)")


def _tiv(a, b):
    return f"{n_(a)} < t < {n_(b)}"


@retrying
def gm_velocity_motion(rng, d):
    """A velocity graph: acceleration, changes of direction, speeding up."""
    bl, fig = _vel(rng)
    intro = (f"A particle moves along a line. The graph shows its velocity v, in meters per second, for "
             f"0 ≤ t ≤ {n_(bl.hi)} seconds. ")
    if d == "easy":
        times = [Fraction(2 * x + 1, 2) for x in range(bl.lo, bl.hi) if bl.slope(Fraction(2 * x + 1, 2)) not in (None, 0)]
        if not times:
            raise Degenerate("no sloping segment")
        c = rng.choice(times)
        a, v = bl.slope(c), bl.value(c)
        others = sorted({bl.slope(t) for t in times} - {a, 0}, key=float)
        return asknum(rng, fig, intro + f"What is the acceleration of the particle, in meters per second per second, at "
                                        f"t = {n_(c)}?", a,
                      [(v, "That is the velocity at that time. Acceleration is the slope of the velocity graph."),
                       (-a, "Check whether the graph is rising or falling at that time."),
                       *[(o, "That is the slope of a different segment of the graph.") for o in others],
                       (1 / a, "Slope is the change in v divided by the change in t."), (0, "The graph is not level at that time."),
                       *[(a + k, f"The segment through t = {n_(c)} has the slope {n_(a)}. Take rise over run between two of its grid points.") for k in (1, -1, 2, -2, 3, -3)]],
                      sub="motion", tags=["motion", "acceleration"],
                      why=f"Acceleration is the slope of the velocity graph. The segment through t = {n_(c)} has slope {n_(a)}.")
    if d == "medium":
        turn = [x for x, ch in bl.zeros() if ch]
        rest = [x for x, ch in bl.zeros() if not ch]
        peaks = [b["pts"][1][0] for b in bl.blocks if b["kind"] == "tri"]
        lst = lambda xs: "t = " + (" and t = ".join(n_(x) for x in xs) if len(xs) <= 2 else
                                   ", ".join(n_(x) for x in xs[:-1]) + f" and {n_(xs[-1])}")
        if len(turn) > 2:
            raise Degenerate("too many")
        wrong = []
        if rest:
            wrong.append((lst(sorted(turn + rest)), "The velocity is 0 at each of those times, but it changes sign at only some of them."))
            wrong.append((lst(rest), "There the velocity touches 0 without changing sign, so the particle keeps its direction."))
        if peaks:
            wrong.append((lst(peaks[:2]), "There the acceleration changes sign. Direction changes when the velocity changes sign."))
            wrong.append((lst(sorted(set(turn[:1] + peaks[:1]))), "Only a sign change of the velocity reverses the particle."))
        if len(turn) == 2:
            wrong += [(lst(turn[:1]), "The velocity changes sign more than once."), (lst(turn[1:]), "The velocity changes sign more than once.")]
        wrong += [(lst([x]), "The velocity does not change sign at that time.") for x in range(1, bl.hi) if x not in turn]
        return ask(rng, fig, intro + "At what time or times does the particle change direction?", lst(turn), wrong,
                   sub="motion", tags=["motion", "direction"],
                   why=f"The particle reverses when its velocity changes sign, which is where the graph crosses the t-axis: "
                       f"{lst(turn)}.")
    up, down = [], []
    for b in bl.blocks:
        for (xa, ya), (xb, yb) in zip(b["pts"], b["pts"][1:]):
            if ya == yb:
                continue
            (up if abs(yb) > abs(ya) else down).append((xa, xb, b["h"] > 0, yb > ya))
    want = rng.choice(["speeding up", "slowing down"])
    good, bad = (up, down) if want == "speeding up" else (down, up)
    if not good or len(bad) < 2:
        raise Degenerate("intervals")
    right = rng.choice(good)
    whole = [(b["x0"], b["x1"]) for b in bl.blocks if b["kind"] in ("tri", "trap")]
    wrong = [(_tiv(a, b), f"There the velocity is {'positive' if pos else 'negative'} and {'rising' if rising else 'falling'}, so "
                          f"velocity and acceleration have {'the same sign' if pos == rising else 'opposite signs'}: the particle is "
                          f"{'speeding up' if pos == rising else 'slowing down'}.") for a, b, pos, rising in bad]
    wrong += [(_tiv(a, b), "The particle speeds up during part of that interval and slows down during the rest.") for a, b in whole]
    a, b, pos, rising = right
    return ask(rng, fig, intro + f"During which of these intervals is the particle {want}?", _tiv(a, b), wrong,
               sub="motion", tags=["motion", "speed"],
               why=f"A particle speeds up when velocity and acceleration have the same sign, that is when the graph moves "
                   f"away from the t-axis. On {_tiv(a, b)} the velocity is {'positive' if pos else 'negative'} and "
                   f"{'rising' if rising else 'falling'}, so the particle is {want}.")


@retrying
def gm_velocity_distance(rng, d):
    """A velocity graph: displacement, total distance, position."""
    bl, fig = _vel(rng)
    intro = (f"A particle moves along the x-axis. The graph shows its velocity v, in meters per second, for "
             f"0 ≤ t ≤ {n_(bl.hi)} seconds. ")
    T = rng.choice([x for x in bl.corners() if x >= 3 and bl.block(x, -1)["x0"] > 0])
    disp = bl.area(0, T).q
    dist = sum(abs(bl.area(max(0, b["x0"]), min(T, b["x1"])).q) for b in bl.blocks if b["x0"] < T)
    if disp == dist or disp == -dist:
        raise Degenerate("one direction only")
    steps = _areas_why(bl, 0, T)
    sizes = steps.replace("−", "")
    if d == "easy":
        return asknum(rng, fig, intro + f"What is the displacement of the particle, in meters, from t = 0 to t = {n_(T)}?", disp,
                      [(dist, "That is the total distance. Displacement counts motion in the negative direction as negative."),
                       (-disp, "Keep the sign of each region."), (bl.value(T) - bl.value(0), "That is a change in velocity. Displacement is the area under the graph."),
                       (-dist, "Regions above the t-axis count as positive."), (disp * 2, "The area of a triangle is half its base times its height."),
                       *[(disp + j, f"The signed areas are {steps}. Add them.") for j in (1, -1, 2, -2, 3, -3)]],
                      sub="motion", tags=["motion", "displacement"], est=110,
                      why=f"Displacement is the signed area between the graph and the t-axis: {steps}. The total is {n_(disp)}.")
    if d == "medium":
        return asknum(rng, fig, intro + f"What is the total distance the particle travels, in meters, from t = 0 to t = {n_(T)}?", dist,
                      [(disp, "That is the displacement. Distance counts motion in both directions as positive."),
                       (abs(disp), "Add the sizes of the areas; do not let them cancel."), (dist * 2, "The area of a triangle is half its base times its height."),
                       (dist / 2, "The area of a triangle is half its base times its height, and all the regions count."),
                       *[(dist + j, f"The sizes of the areas are {sizes}. Add them.") for j in (1, -1, 2, -2, 3, -3)]],
                      sub="motion", tags=["motion", "distance"], est=110,
                      why=f"Total distance is the integral of |v|: add the sizes of the areas, {sizes}. The total is {n_(dist)}.")
    if rng.random() < 0.5:
        x0 = rng.randint(-6, 9)
        return asknum(rng, fig, intro + f"At t = 0 the particle is at x = {n_(x0)}. What is its position at t = {n_(T)}?", x0 + disp,
                      [(disp, "That is the displacement. Add it to the starting position."), (x0 + dist, "Position uses displacement, not total distance."),
                       (x0 - disp, "Add the displacement; do not subtract it."), (x0 + bl.value(T), "The velocity at the end is not the change in position."),
                       (x0 - dist, "Position uses displacement, the signed area."),
                       *[(x0 + disp + j, f"The signed areas are {steps}. Add them.") for j in (1, -1, 2, -2, 3, -3)]],
                      sub="motion", tags=["motion", "position"], est=120,
                      why=f"Position = starting position + displacement. Signed areas: {steps}, total {n_(disp)}. "
                          f"{n_(x0)} {"−" if disp < 0 else "+"} {n_(abs(disp))} = {n_(x0 + disp)}.")
    side = rng.choice(["right", "left"])
    cands = [0, bl.hi] + [x for x, ch in bl.zeros() if ch]
    pos = {x: bl.area(0, x).q if x else Fraction(0) for x in cands}
    best = sorted(cands, key=lambda x: pos[x], reverse=side == "right")
    if abs(pos[best[0]] - pos[best[1]]) < 1:
        raise Degenerate("too close")
    peaks = [b["pts"][1][0] for b in bl.blocks if b["kind"] == "tri" and (b["h"] > 0) == (side == "right")]
    wrong = [(f"t = {n_(x)}", f"The particle is farther to the {side} at t = {n_(best[0])}: compare the signed areas.") for x in best[1:]]
    wrong += [(f"t = {n_(x)}", "That is when the velocity, not the position, is at an extreme.") for x in peaks]
    wrong += [(f"t = {n_(x)}", "The velocity does not change sign then, so the particle is still moving the same way.") for x, ch in bl.zeros() if not ch]
    return ask(rng, fig, intro + f"At what time in that interval is the particle farthest to the {side}?", f"t = {n_(best[0])}", wrong,
               sub="motion", tags=["motion", "position", "extrema"], est=130,
               why=f"The position can only be extreme at the start, at the end, or when the velocity changes sign. Displacement "
                   f"from the start: " + ", ".join(f"t = {n_(x)}: {n_(pos[x])}" for x in sorted(cands)) + f". Farthest to the {side} at t = {n_(best[0])}.")


# --------------------------------------------------------------------------- Riemann and trapezoidal sums from a graph

_SHAPES = {("up", "down"): lambda x, a, c: c + a * math.sqrt(x + 1) - a, ("up", "up"): lambda x, a, c: c + a * x * x / 32,
           ("down", "up"): lambda x, a, c: c + a * (8 - x) ** 2 / 32, ("down", "down"): lambda x, a, c: c + a * math.sqrt(9 - x) - a}


@retrying
def gi_riemann_graph(rng, d):
    """Left, right, midpoint and trapezoidal sums with heights read from a graph."""
    xr = axes(0, 8)
    if d == "hard":
        way, bend = rng.choice(["up", "down"]), rng.choice(["up", "down"])
        a, c = rng.choice([1.5, 2, 2.5, 3]), rng.choice([1, 1.5, 2])
        f = lambda x: _SHAPES[(way, bend)](x, a, c)
        yr = axes(0, 10, 2)
        alt = (f"Curve from {pt((0, round(f(0), 2)))} through {pt((2, round(f(2), 2)))}, {pt((4, round(f(4), 2)))} and "
               f"{pt((6, round(f(6), 2)))} to {pt((8, round(f(8), 2)))}: it {'rises' if way == 'up' else 'falls'} all the way and "
               f"is concave {bend} all the way. " + axis_words(xr, yr))
        fig = G.graph("Graph of f", "x", "y", xr, yr, lines=[G.fn("", f, 0, 8, n=24, color="accent", label_at="none")], alt=plain(alt))
        over = {("up", "down"): "right", ("up", "up"): "right+trap", ("down", "up"): "left+trap", ("down", "down"): "left"}[(way, bend)]
        opts = {"left": "The left Riemann sum only", "right": "The right Riemann sum only",
                "left+trap": "The left Riemann sum and the trapezoidal sum", "right+trap": "The right Riemann sum and the trapezoidal sum"}
        return ask(rng, fig, "The graph of the function f is shown for 0 ≤ x ≤ 8. The integral of f from 0 to 8 is approximated "
                             "by a left Riemann sum, a right Riemann sum and a trapezoidal sum, each with four subintervals of "
                             "equal width. Which of these approximations are greater than the integral?", opts[over],
                   [(opts[k], " ".join([f"f is {'increasing' if way == 'up' else 'decreasing'}, so the left sum is too {'small' if way == 'up' else 'large'} and the right sum too {'large' if way == 'up' else 'small'}."] * (k[0] != over[0])
                                       + [f"The graph is concave {bend}, so the trapezoidal sum is too {'large' if bend == 'up' else 'small'}."] * (("trap" in k) != ("trap" in over)))) for k in opts if k != over],
                   sub="riemann_sums", tags=["riemann", "error"], est=110,
                   why=f"f is {'increasing' if way == 'up' else 'decreasing'}, so the {'right' if way == 'up' else 'left'} sum "
                       f"is too large and the {'left' if way == 'up' else 'right'} sum too small. The graph is concave {bend}, so each "
                       f"trapezoid's top lies {'above' if bend == 'up' else 'below'} the curve and the trapezoidal sum is too "
                       f"{'large' if bend == 'up' else 'small'}.")
    ys = [rng.randint(2, 7)]
    while len(ys) < 9:
        ys.append(clamp(ys[-1] + rng.choice([-2, -1, -1, 1, 1, 2]), 1, 8))
    if len(set(ys[::2])) < 3:
        raise Degenerate("too flat")
    nodes = list(zip(range(9), ys))
    yr = axes(0, 9)
    alt = ("Curve through " + ", ".join(pt(p) for p in nodes) + ". It is smooth and passes through a grid point at every whole "
           "number x. " + axis_words(xr, yr))
    fig = G.graph("Graph of f", "x", "y", xr, yr, lines=[G.line("", nodes, curve=True, color="accent", label_at="none")], alt=plain(alt))
    left, right = 2 * sum(ys[0:8:2]), 2 * sum(ys[2:9:2])
    mid, trap = 2 * sum(ys[1:8:2]), Fraction(left + right, 2)
    sums = {"left Riemann": left, "right Riemann": right, "midpoint Riemann": mid, "trapezoidal": trap}
    kind = rng.choice(["left Riemann", "right Riemann"] if d == "easy" else ["trapezoidal", "midpoint Riemann"])
    val = sums[kind]
    heights = {"left Riemann": ys[0:8:2], "right Riemann": ys[2:9:2], "midpoint Riemann": ys[1:8:2]}
    why = (f"Each subinterval has width 2. Heights at x = {', '.join(str(x) for x in {'left Riemann': (0, 2, 4, 6), 'right Riemann': (2, 4, 6, 8), 'midpoint Riemann': (1, 3, 5, 7)}[kind])}: "
           f"{', '.join(map(str, heights[kind]))}. Sum: 2({' + '.join(map(str, heights[kind]))}) = {n_(val)}." if kind != "trapezoidal" else
           f"Each trapezoid has width 2: (2/2)[{ys[0]} + 2({ys[2]}) + 2({ys[4]}) + 2({ys[6]}) + {ys[8]}] = {n_(val)}.")
    wrong = [(v, f"That is the {k} sum.") for k, v in sums.items() if k != kind]
    wrong += [(val / 2, "Multiply each height by the width of its subinterval, 2."), (sum(ys[0:9:2]) * 2, "Use four heights, one for each subinterval."),
              *[(val + j, f"The heights are {', '.join(map(str, heights.get(kind, ys[0:9:2])))}. Check them on the grid.") for j in (2, -2, 4, -4, 6, -6)]]
    return asknum(rng, fig, f"The graph of the function f is shown for 0 ≤ x ≤ 8. Using a {kind} sum with four subintervals of "
                            f"equal width, what is the approximation of the integral of f from 0 to 8?", val, wrong,
                  sub="riemann_sums", tags=["riemann"], est=110, why=why)


# --------------------------------------------------------------------------- area between curves

def _line_str(a, b):
    """ax + b as text."""
    from .ap_core import poly
    return poly([a, b]) if a else n_(b)


@retrying
def gb_area_between(rng, d):
    """A shaded region between a line and a parabola, and the integral for its area."""
    from .ap_core import poly
    a = rng.choice([1, -1] if d != "hard" else [1, -1, 2, -2])
    p = rng.randint(-3, 1)
    q = p + rng.choice([2, 3, 4] if abs(a) == 1 else [2, 3])
    h = rng.randint(p, q)
    v = rng.randint(-2, 2)
    para = lambda x: a * (x - h) ** 2 + v
    line = lambda x: para(x) - a * (x - p) * (x - q)
    names = rng.choice([("f", "g"), ("g", "f")])               # (the line, the parabola)
    top, bot = (names[0], names[1]) if a > 0 else (names[1], names[0])
    r = q + 1 if d == "medium" else q
    lo_x, hi_x = p - 1, q + 1
    sample = [fn(x) for fn in (para, line) for x in (lo_x, hi_x, p, q, h)]
    ylo, yhi = math.floor(min(sample)) - 1, math.ceil(max(sample)) + 1
    step = 1 if yhi - ylo <= 12 else 2
    if step == 2:
        ylo, yhi = ylo - ylo % 2, yhi + yhi % 2
    if yhi - ylo > 24:
        raise Degenerate("too tall")
    xr, yr = axes(lo_x - 1, hi_x + 1), axes(ylo, yhi, step)
    regions = [G.between(names[0], names[1], p, q, label="R")]
    if d == "medium":
        regions.append(G.between(names[0], names[1], q, r, label="S", hatch=True))
    alt = (f"Line {names[0]} through {pt((p, line(p)))} and {pt((q, line(q)))}; parabola {names[1]} opening "
           f"{'up' if a > 0 else 'down'} with vertex {pt((h, v))}, through the same two points. Between x = {n_(p)} and "
           f"x = {n_(q)} the {'line' if a > 0 else 'parabola'} is on top and the region between the graphs is shaded and "
           f"labeled R." + (f" Between x = {n_(q)} and x = {n_(r)} the {'parabola' if a > 0 else 'line'} is on top and the "
                             f"region between the graphs is hatched and labeled S." if d == "medium" else "")
           + " " + axis_words(xr, yr))
    fig = G.graph("Graphs of f and g", "x", "y", xr, yr,
                  lines=[G.fn(names[0], line, xr[0], xr[1], n=2, color="ink"), G.fn(names[1], para, xr[0], xr[1], n=40, color="accent")],
                  regions=regions, alt=plain(alt))
    diff = lambda t, b: f"({t}(x) − {b}(x))"
    if d == "easy":
        yp, yq = sorted([line(p), line(q)])
        integ = lambda t, b, lo, hi: f"The integral from {n_(lo)} to {n_(hi)} of {diff(t, b)} dx"
        # exact values, so that no wrong integral happens to equal the area (a line along the x-axis would
        # make "f + g" and "f − g" the same)
        simpson = lambda fn, lo, hi: Fraction(hi - lo, 6) * (fn(Fraction(lo)) + 4 * fn(Fraction(lo + hi, 2)) + fn(Fraction(hi)))   # exact for a quadratic
        gap = lambda lo, hi: simpson(lambda x: abs(a) * (x - p) * (q - x), lo, hi)       # the integral of top − bottom
        area = gap(p, q)
        both = simpson(lambda x: line(x) + para(x), p, q)
        wrong = [(integ(bot, top, p, q), f"Subtract the lower graph from the upper one: {top} is on top between the crossing points.")]
        if (yp, yq) != (p, q) and yp < yq and gap(yp, yq) != area:
            wrong.append((integ(top, bot, yp, yq), "The limits are the x-values where the graphs cross, not the y-values."))
        if both != area:
            wrong.append((f"The integral from {n_(p)} to {n_(q)} of ({top}(x) + {bot}(x)) dx", "The height of the region is the difference of the two functions."))
        for lo, hi in ((xr[0], xr[1]), (0, q) if p else (p, q + 1), (p - 1, q)):
            if gap(lo, hi) != area and lo < hi:
                wrong.append((integ(top, bot, lo, hi), "The region runs only between the two crossing points: read both limits there."))
        return ask(rng, fig, "The graphs of the functions f and g are shown. Which integral gives the area of the shaded region R?",
                   integ(top, bot, p, q), wrong, sub="area", tags=["integration", "area-between"],
                   why=f"The graphs cross at x = {n_(p)} and x = {n_(q)}, and between them {top} lies above {bot}. The area is the "
                       f"integral of the upper function minus the lower one over that interval.")
    if d == "medium":
        two = lambda u, w: (f"The integral from {n_(p)} to {n_(q)} of {diff(*u)} dx plus the integral from {n_(q)} to {n_(r)} of {diff(*w)} dx")
        tb, bt = (top, bot), (bot, top)
        return ask(rng, fig, "The graphs of the functions f and g are shown. Which expression gives the total area of the two "
                             "shaded regions, R and S?", two(tb, bt),
                   [(two(bt, tb), f"On each interval subtract the lower graph from the upper one: {top} is on top over R."),
                    (two(tb, tb), f"Past x = {n_(q)} the graphs swap places, so that single difference is negative over S: this gives area R minus area S."),
                    (two(bt, bt), f"That is negative over R, where {top} is on top: it gives area S minus area R.")],
                   sub="area", tags=["integration", "area-between"], est=110,
                   why=f"Over R (x from {n_(p)} to {n_(q)}) {top} is above {bot}; over S (x from {n_(q)} to {n_(r)}) {bot} is above "
                       f"{top}. Each region's area is the integral of upper minus lower, and the two are added.")
    val = Fraction(abs(a) * (q - p) ** 3, 6)
    whole = lambda fn: Fraction(q - p, 6) * (fn(Fraction(p)) + 4 * fn(Fraction(p + q, 2)) + fn(Fraction(q)))   # exact for a quadratic
    U, L = (whole(line), whole(para)) if a > 0 else (whole(para), whole(line))
    under = [(v, note) for v, note in ((U, f"That is the integral of {top} alone. Subtract the integral of {bot}."), (U + L, f"Subtract the integral of {bot}, do not add it."), (-L, f"That leaves out the integral of {top}.")) if v > 0]
    eq = {names[0]: _line_str(a * (p + q) - 2 * a * h, a * h * h + v - a * p * q), names[1]: poly([a, -2 * a * h, a * h * h + v])}
    return asknum(rng, fig, f"The graphs of f(x) = {eq['f']} and g(x) = {eq['g']} are shown. What is the area of the shaded "
                            f"region R, which the two graphs enclose?", val,
                  [(val * Fraction(3, 2), "That is a rectangle as wide and as tall as the region. The region is smaller."),
                   (val * Fraction(3, 4), "That is the triangle inside the region, with its top at the greatest height. The region is larger."),
                   *under, (val / 2, f"That is only half of the region. It runs from x = {n_(p)} to x = {n_(q)}."),
                   (Fraction(abs(a) * (q - p) ** 2, 4), "That is the greatest height of the region, not its area."),
                   (val * 2, "The region is counted once, not twice.")],
                  sub="area", tags=["integration", "area-between"], est=150,
                  why=f"The graphs cross at x = {n_(p)} and x = {n_(q)}, with {top} on top. The integral of {top}(x) − {bot}(x) = "
                      f"{n_(abs(a)) if abs(a) != 1 else ''}{factor(-p)}({n_(q)} − x) from {n_(p)} to {n_(q)} is {f'{n_(abs(a))}·' if abs(a) != 1 else ''}{n_(q - p)}³/6 = {n_(val)}.")


# --------------------------------------------------------------------------- slope fields

def slope_field(slope, caption="Slope field"):
    """A slope field at the whole-number points −3..3 by −3..3, as a diagram."""
    cx = lambda x: 46 + 36 * (x + 3)
    cy = lambda y: 22 + 36 * (3 - y)
    els = [G.segment((28, cy(0)), (282, cy(0)), stroke="muted", line_width=1), G.segment((cx(0), 6), (cx(0), 254), stroke="muted", line_width=1),
           G.text(291, cy(0) - 9, "x", size="s"), G.text(cx(0) + 11, 6, "y", size="s")]
    for k in range(-3, 4):
        els.append(G.text(cx(k), 268, n_(k), size="xs", color="muted"))
        els.append(G.text(12, cy(k), n_(k), size="xs", color="muted"))
    rows = []
    for y in range(3, -4, -1):
        row = []
        for x in range(-3, 4):
            s = slope(x, y)
            t = math.atan(s)
            dx, dy = 12 * math.cos(t), 12 * math.sin(t)
            els.append(G.segment((round(cx(x) - dx, 1), round(cy(y) + dy, 1)), (round(cx(x) + dx, 1), round(cy(y) - dy, 1)),
                                 stroke="accent", line_width=1.8))
            row.append(n_(Fraction(s).limit_denominator(100)))
        rows.append(f"y = {n_(y)}: " + ", ".join(row))
    # the rows come first in the description: the duplicate check reads its start
    alt = "; ".join(rows) + ". These are the slopes of the short segments of a slope field, row by row, each row listed for x = −3, −2, −1, 0, 1, 2, 3."
    return G.diagram(els, alt=plain(alt), height=280, caption=caption)


def _shifts(make, texts):
    """One class of look-alike equations: (text, slope function) for shifts −1, 0, 1."""
    return [(t, make(k)) for t, k in zip(texts, (0, -1, 1))]


# Each inner list is a class of equations whose fields look alike; a question
# offers one equation from each of four classes, so the choices are easy to
# tell apart on the picture.
_ONE_VAR = [_shifts(lambda k: lambda x, y: x + k, ["x", "x − 1", "x + 1"]), _shifts(lambda k: lambda x, y: -(x + k), ["−x", "1 − x", "−x − 1"]),
            _shifts(lambda k: lambda x, y: y + k, ["y", "y − 1", "y + 1"]), _shifts(lambda k: lambda x, y: -(y + k), ["−y", "1 − y", "−y − 1"]),
            [("x²", lambda x, y: x * x)], [("y²", lambda x, y: y * y)], [("−x²", lambda x, y: -x * x)], [("−y²", lambda x, y: -y * y)]]
_TWO_VAR = [_shifts(lambda k: lambda x, y: x + y + k, ["x + y", "x + y − 1", "x + y + 1"]),
            _shifts(lambda k: lambda x, y: x - y + k, ["x − y", "x − y − 1", "x − y + 1"]),
            _shifts(lambda k: lambda x, y: y - x + k, ["y − x", "y − x − 1", "y − x + 1"]),
            _shifts(lambda k: lambda x, y: -x - y + k, ["−x − y", "−x − y − 1", "1 − x − y"]),
            _shifts(lambda k: lambda x, y: x * (y + k), ["xy", "x(y − 1)", "x(y + 1)"]),
            _shifts(lambda k: lambda x, y: -x * (y + k), ["−xy", "x(1 − y)", "−x(y + 1)"]),
            _shifts(lambda k: lambda x, y: (x + k) * y, ["xy", "(x − 1)y", "(x + 1)y"])[1:]]


@retrying
def gs_slope_field(rng, d):
    """Match a slope field to its differential equation; follow a solution."""
    if d == "hard":
        a = rng.randint(-2, 0)
        b = a + rng.choice([2, 3])
        if b > 2:
            raise Degenerate("off the field")
        stable_top = rng.random() < 0.5                      # dy/dx = (y − a)(b − y)/2, or its negative
        slope = lambda x, y: Fraction((y - a) * (b - y), 2) * (1 if stable_top else -1)
        unbounded = rng.random() < 0.5
        if unbounded:
            y0 = a - 1 if stable_top else b + 1
        else:
            y0 = rng.choice([y for y in range(-3, 4) if y not in (a, b) and (y > a if stable_top else y < b)])
        if not -3 <= y0 <= 3:
            raise Degenerate("off the field")
        s0 = slope(0, y0)
        if stable_top:
            right = f"y approaches {n_(b)}" if y0 > a else "y decreases without bound"
        else:
            right = f"y approaches {n_(a)}" if y0 < b else "y increases without bound"
        up = s0 > 0
        go = f"At (0, {n_(y0)}) the slope is {'positive' if up else 'negative'}, so y {'increases' if up else 'decreases'}"
        row = (min if up else max)([v for v in (a, b) if (v > y0) == up], default=None)      # the level row it is moving toward
        block = f"It would have to cross the row of level segments at y = {n_(row)}, and a solution does not." if row is not None else ""
        opts = {f"y approaches {n_(v)}": block if (v > y0) == up else f"{go}, away from {n_(v)}." for v in (a, b)}
        opts["y increases without bound"] = block if up else go + "."
        opts["y decreases without bound"] = go + "." if up else block
        return ask(rng, slope_field(slope), f"The slope field of a differential equation is shown; its slopes depend only on y. "
                                            f"A solution of the equation passes through the point (0, {n_(y0)}). As x increases, "
                                            f"what happens to y along that solution?", right,
                   [(o, note) for o, note in opts.items() if o != right],
                   sub="slope_fields", tags=["slope-field", "equilibrium"], est=110,
                   why=f"The segments are level along y = {n_(a)} and y = {n_(b)}, which are constant solutions. At (0, {n_(y0)}) "
                       f"the slope is {'positive' if s0 > 0 else 'negative'}, and it keeps that sign until the solution nears a "
                       f"level row or leaves the field: {right}.")
    if d == "easy":                                   # two equations in x and two in y, so that the kind alone does not decide
        xs_, ys_ = [c for c in _ONE_VAR if "x" in c[0][0]], [c for c in _ONE_VAR if "y" in c[0][0]]
        same, other = (xs_, ys_) if rng.random() < 0.5 else (ys_, xs_)
        classes = rng.sample(same, 2) + rng.sample(other, 2)
    else:
        classes = rng.sample(_TWO_VAR, 4)
    picks = [rng.choice(cls) for cls in classes]
    name, slope = picks[0]
    eq = lambda s: f"dy/dx = {s}"
    if d == "easy":
        var = "x" if "x" in name else "y"
        why = (f"The slopes are the same all along each {'vertical' if var == 'x' else 'horizontal'} line, so they depend only on "
               f"{var}. Checking a few points, for example the slope {n_(slope(1, 1))} at (1, 1) and {n_(slope(-2, -2))} at "
               f"(−2, −2), singles out {eq(name)}.")
        stem = ("The slope field shown belongs to one of these differential equations, each of which involves only x or only y. "
                "Which one?")
    else:
        why = (f"Test points: at (1, 1) the slope is {n_(slope(1, 1))}, at (−1, 1) it is {n_(slope(-1, 1))}, and at (2, −1) it is "
               f"{n_(slope(2, -1))}. Only {eq(name)} gives all three.")
        stem = "Which differential equation could have the slope field shown?"
    return ask(rng, slope_field(slope), stem, eq(name),
               [(eq(nm), f"That equation gives slope {n_(fn(1, 1))} at (1, 1), {n_(fn(-1, 1))} at (−1, 1) and {n_(fn(2, -1))} at (2, −1); "
                         f"compare with the segments drawn there.") for nm, fn in picks[1:]],
               sub="slope_fields", tags=["slope-field"], est=100, why=why)


# --------------------------------------------------------------------------- BC: logistic growth

@retrying
def gb_logistic(rng, d):
    """The graph of a logistic solution: carrying capacity, fastest growth, its equation."""
    L = rng.choice([40, 60, 80, 100, 200, 400, 600, 800])
    A = rng.choice([3, 7])
    ts = rng.choice([2, 3] if A == 3 else [2, 3, 4, 5])
    k = math.log(A) / ts
    T = math.ceil(ts * (1 + math.log(14) / math.log(A)))          # by then the curve is within 7% of its limit
    P = lambda t: L / (1 + A * math.exp(-k * t))
    p0 = Fraction(L, 1 + A)
    xr, yr = axes(0, T), axes(0, 5 * L // 4, L // 4)
    thing, unit = rng.choice([("fish in a lake", "fish"), ("deer in a forest", "deer"), ("bacteria in a dish, in thousands", "thousand bacteria"),
                              ("rabbits on an island", "rabbits"), ("trout in a pond", "trout")])
    alt = (f"S-shaped curve from {pt((0, p0))} through {pt((ts, L // 2))}, leveling off just below a dashed horizontal line at "
           f"{L}. It bends upward until {pt((ts, L // 2))}, where it is steepest, and bends downward after that. "
           + axis_words(xr, yr, "t (years)", "P"))
    fig = G.graph(f"Population of {thing.split(',')[0]}", "t (years)", "P", xr, yr,
                  lines=[G.fn("", P, 0, T, n=32, color="accent", label_at="none")], hlines=[{"y": L}], alt=plain(alt))
    intro = f"The graph shows the population P of {thing}, t years after counting began. The population grows logistically. "
    if d == "easy":
        return asknum(rng, fig, intro + "According to the graph, what is the carrying capacity?", L,
                      [(L // 2, "That is the population when growth is fastest, half the carrying capacity."), (p0, "That is the starting population."),
                       (5 * L // 4, "That is the top of the axis. The carrying capacity is the level the curve approaches."),
                       (3 * L // 4, "Read the height of the dashed line the curve levels off toward."), (2 * L, "Read the height of the dashed line."),
                       (L // 4, "Read the height of the dashed line the curve levels off toward."),
                       (3 * L // 2, "Read the height of the dashed line the curve levels off toward.")],
                      sub="logistic", tags=["logistic", "carrying-capacity"],
                      why=f"A logistic curve levels off at the carrying capacity. Here it approaches the dashed line at P = {L}.")
    if d == "medium":
        if rng.random() < 0.5:
            return asknum(rng, fig, intro + "At what time t, in years, is the population growing fastest?", ts,
                          [(0, "Growth is slow at the start, when the population is small."), (T, "By then the curve has nearly leveled off."),
                           (2 * ts, "Growth is fastest where the curve is steepest, at half the carrying capacity."),
                           (Fraction(ts, 2), "Find where the population is half the carrying capacity."), (ts + 1, "Find where the curve is steepest."),
                           (ts - 1, "Find where the curve is steepest."), (ts + 2, "Find where the curve is steepest.")],
                          sub="logistic", tags=["logistic", "inflection"],
                          why=f"Logistic growth is fastest when P is half the carrying capacity: P = {L // 2}, which the curve reaches at t = {ts}.")
        return asknum(rng, fig, intro + "What is the population at the moment it is growing fastest?", L // 2,
                      [(L, "At the carrying capacity the growth rate is 0."), (p0, "That is the starting population, when growth is still slow."),
                       (3 * L // 4, "Growth is fastest at half the carrying capacity."), (L // 4, "Growth is fastest at half the carrying capacity."),
                       (5 * L // 8, "Growth is fastest at half the carrying capacity."), (3 * L // 8, "Growth is fastest at half the carrying capacity.")],
                      sub="logistic", tags=["logistic", "inflection"],
                      why=f"The growth rate kP(L − P) is greatest when P = L/2. The carrying capacity is {L}, so P = {L // 2}.")
    eq = lambda body: f"dP/dt = {body}"
    wrong = [(eq(f"kP({L // 2} − P)"), f"That population would level off at {L // 2}, not {L}."),
             (eq(f"k({L} − P)"), "That solution would be concave down from the start; the graph bends upward first."),
             (eq(f"kP({L} + P)"), "With that equation the population would grow faster and faster and never level off."),
             (eq(f"kP(P − {L})"), f"With that equation a population below {L} would decrease."),
             (eq(f"kP({2 * L} − P)"), f"That population would level off at {2 * L}, not {L}.")]
    rng.shuffle(wrong)
    return ask(rng, fig, intro + "It satisfies a differential equation in which k is a positive constant. Which could be that equation?",
               eq(f"kP({L} − P)"), wrong, sub="logistic", tags=["logistic", "differential-equations"],
               why=f"The curve is S-shaped and levels off at {L}: logistic growth with carrying capacity {L}, for which "
                   f"dP/dt is proportional to P({L} − P).")


# --------------------------------------------------------------------------- curves in the plane (not graphs of functions)

class Plane:
    """An xy-plane drawn to scale as a diagram: one unit is the same length
    in both directions, so circles look like circles."""

    def __init__(self, half, size=300, margin=24):
        self.half, self.size = half, size
        self.c, self.u = size / 2, (size - 2 * margin) / (2 * half)

    def at(self, x, y):
        return (round(self.c + x * self.u, 1), round(self.c - y * self.u, 1))

    def base(self):
        h, els = self.half, []
        for k in range(-h, h + 1):
            if k:
                els.append(G.segment(self.at(k, -h), self.at(k, h), stroke="muted", line_width=0.5))
                els.append(G.segment(self.at(-h, k), self.at(h, k), stroke="muted", line_width=0.5))
        els += [G.arrow(self.at(-h - 0.4, 0), self.at(h + 0.5, 0), stroke="ink", line_width=1.2),
                G.arrow(self.at(0, -h - 0.4), self.at(0, h + 0.5), stroke="ink", line_width=1.2)]
        x, y = self.at(h + 0.5, 0)
        els.append(G.text(x - 4, y + 11, "x", size="s"))
        x, y = self.at(0, h + 0.5)
        els.append(G.text(x + 10, y + 5, "y", size="s"))
        for k in range(-h, h + 1):
            if k and (h <= 4 or k % 2 == 0):
                x, y = self.at(k, 0)
                els.append(G.text(x, y + 10, n_(k), size="xs", color="muted", halo=True))
                x, y = self.at(0, k)
                els.append(G.text(x - 10, y, n_(k), size="xs", color="muted", halo=True))
        return els

    def curve(self, pts, **style):
        return G.polyline([self.at(x, y) for x, y in pts], smooth=True, **{"stroke": "accent", "line_width": 2, **style})

    def heading(self, p, q):
        """A short arrow from p toward q, to show the direction of travel."""
        a, b = self.at(*p), self.at(*q)
        return G.arrow(a, b, stroke="accent", line_width=2)

    def dot(self, x, y, label="", dx=0, dy=0):
        cx, cy = self.at(x, y)
        els = [G.circle(cx, cy, 3.2, fill="ink", solid=True, stroke="ink")]
        if label:
            els.append(G.text(cx + dx, cy + dy, label, size="m", halo=True))
        return els

    def figure(self, els, alt, caption):
        return G.diagram(els, alt=plain(alt), height=self.size, width=self.size, caption=caption)


def _ellipse(rng, ccw, *, marks=(), start=None):
    """An ellipse x = a cos θ, y = b sin θ with arrows; ``marks`` are
    ``(name, angle in degrees)`` and ``start`` an angle to label "t = 0"."""
    a, b = rng.sample([2, 3, 4, 5], 2)
    pl = Plane(max(a, b) + 1)
    xy = lambda deg: (a * math.cos(math.radians(deg)), b * math.sin(math.radians(deg)))
    els = pl.base() + [pl.curve([xy(t) for t in range(0, 361, 10)])]
    used = {round(deg) % 360 for _, deg in marks} | ({start} if start is not None else set())
    for deg in (20, 110, 200, 290):
        deg = deg if deg not in used else deg + 10
        step = 9 if ccw else -9
        els.append(pl.heading(xy(deg), xy(deg + step)))
    said = []
    for name, deg in marks:
        x, y = xy(deg)
        out = 14 / pl.u
        norm = math.hypot(x, y) or 1
        els += pl.dot(x, y, name, dx=round(x / norm * out * pl.u, 1), dy=round(-y / norm * out * pl.u, 1))
        said.append(f"{name} at {pt((round(x, 2), round(y, 2)))}")
    if start is not None:
        x, y = xy(start)
        els += pl.dot(x, y, "t = 0", dx=26 if x > 0 else 0, dy=-12 if x > 0 else -13)
    alt = (f"Oval through ({a}, 0) and (0, {b}), arrowheads {'counterclockwise' if ccw else 'clockwise'}"
           + "".join(f", {name} at {pt(tuple(round(v, 2) for v in xy(deg)))}" for name, deg in marks)
           + (f", start at {pt(tuple(round(v) for v in xy(start)))}" if start is not None else "") + ". "
           f"Oval curve centered at the origin through ({a}, 0), (0, {b}), (−{a}, 0) and (0, −{b}), with arrowheads pointing "
           f"{'counterclockwise' if ccw else 'clockwise'} around it. "
           + (f"Marked points: {', '.join(said)}. " if said else "")
           + (f"The point labeled t = 0 is at {pt(tuple(round(v) for v in xy(start)))}. " if start is not None else "")
           + f"Grid lines every 1 unit, from −{pl.half} to {pl.half} on both axes.")
    return a, b, pl.figure(els, alt, "A curve traced by a moving particle"), xy


@retrying
def gp_parametric(rng, d):
    """A parametric curve with its direction: signs of dx/dt and dy/dt, tangents, equations."""
    ccw = rng.random() < 0.5
    intro = ("A particle moves around the curve shown, in the direction of the arrowheads, with position (x(t), y(t)) at time t. ")
    if d == "easy":
        deg = rng.choice([45, 135, 225, 315])
        a, b, fig, xy = _ellipse(rng, ccw, marks=[("P", deg)])
        s = 1 if ccw else -1
        dx, dy = -s * math.sin(math.radians(deg)), s * math.cos(math.radians(deg))
        say = lambda u, v: f"dx/dt is {'positive' if u > 0 else 'negative'} and dy/dt is {'positive' if v > 0 else 'negative'}"
        return ask(rng, fig, intro + "Which statement is true at the moment the particle passes through point P?", say(dx, dy),
                   [(say(u, v), "Follow the arrowheads through P: moving right makes dx/dt positive, and moving up makes dy/dt positive.")
                    for u in (1, -1) for v in (1, -1) if (u > 0, v > 0) != (dx > 0, dy > 0)],
                   sub="parametric_derivatives", tags=["parametric", "direction"],
                   why=f"At P the particle is moving {'right' if dx > 0 else 'left'} and {'up' if dy > 0 else 'down'}, so "
                       f"{say(dx, dy)}.")
    if d == "medium":
        degs = [rng.choice([0, 180]), rng.choice([90, 270]), *rng.sample([45, 135, 225, 315], 2)]
        degs.sort()
        marks = list(zip(_NAMES, degs))
        a, b, fig, xy = _ellipse(rng, ccw, marks=marks)
        want = rng.choice(["vertical", "horizontal"])
        hit = next(nm for nm, deg in marks if deg % 180 == (0 if want == "vertical" else 90))
        note = lambda deg: ("There the particle is moving straight up or down: the tangent is vertical." if deg % 180 == 0 else
                            "There the particle is moving straight left or right: the tangent is horizontal." if deg % 180 == 90 else
                            "There x and y are both changing, so the tangent is slanted.")
        return ask(rng, fig, intro + f"At which of the labeled points is the line tangent to the curve {want}?", hit,
                   [(nm, note(deg)) for nm, deg in marks if nm != hit],
                   sub="parametric_derivatives", tags=["parametric", "tangent"],
                   why=f"The tangent is {want} where {'dx/dt = 0 and dy/dt ≠ 0' if want == 'vertical' else 'dy/dt = 0 and dx/dt ≠ 0'}: "
                       f"at the {'leftmost or rightmost' if want == 'vertical' else 'highest or lowest'} point of the curve, which is {hit}.")
    start = rng.choice([0, 90])
    a, b, fig, xy = _ellipse(rng, ccw, start=start)
    eqs = {(0, True): "x = {a}cos t, y = {b}sin t", (0, False): "x = {a}cos t, y = −{b}sin t",
           (90, False): "x = {a}sin t, y = {b}cos t", (90, True): "x = −{a}sin t, y = {b}cos t"}
    right = eqs[(start, ccw)].format(a=a, b=b)
    wrong = [(e.format(a=a, b=b), "Check where that curve starts at t = 0 and which way it first moves.") for key, e in eqs.items() if key != (start, ccw)]
    wrong.append((eqs[(start, ccw)].format(a=b, b=a), f"The curve reaches {a} units left and right and {b} units up and down, not the reverse."))
    rng.shuffle(wrong)
    return ask(rng, fig, "A particle moves once around the curve shown, in the direction of the arrowheads, starting at the point "
                         "labeled t = 0. Which parametric equations, for 0 ≤ t ≤ 2π, describe its motion?", right, wrong,
               sub="parametric_derivatives", tags=["parametric", "equations"], est=110,
               why=f"At t = 0 the equations must give {pt(tuple(round(v) for v in xy(start)))}, and just after t = 0 the particle must move "
                   f"{'counterclockwise' if ccw else 'clockwise'}. The curve reaches x = ±{a} and y = ±{b}. Only {right} does all of this.")


# --------------------------------------------------------------------------- polar curves

def _pi(fr):
    from .ap_core import pi
    return pi(Fraction(fr))


class PolarCurve:
    """r = a (``circle0``), r = ±a cos θ or sin θ (``circle``), r = a cos nθ
    or sin nθ (``rose``), r = a ± b cos θ or sin θ (``limacon``)."""

    def __init__(self, kind, a, b=0, n=1, fn="cos", sign=1):
        self.kind, self.a, self.b, self.n, self.fn, self.sign = kind, a, b, n, fn, sign

    def trig(self, t):
        return math.cos(t) if self.fn == "cos" else math.sin(t)

    def r(self, t):
        if self.kind == "circle0":
            return self.a
        if self.kind == "circle":
            return self.sign * self.a * self.trig(t)
        if self.kind == "rose":
            return self.a * self.trig(self.n * t)
        return self.a + self.sign * self.b * self.trig(t)

    @property
    def text(self):
        if self.kind == "circle0":
            return f"r = {self.a}"
        if self.kind == "circle":
            return f"r = {'−' if self.sign < 0 else ''}{self.a}{self.fn} θ"
        if self.kind == "rose":
            return f"r = {self.a if self.a != 1 else ''}{self.fn}({self.n}θ)"
        return f"r = {self.a} {'+' if self.sign > 0 else '−'} {self.b if self.b != 1 else ''}{self.fn} θ"

    @property
    def expr(self):
        return self.text[4:]

    @property
    def rmax(self):
        return self.a + self.b if self.kind == "limacon" else self.a

    @property
    def period(self):
        """(numerator of π) for one full trace starting at θ = 0."""
        return 1 if self.kind == "circle" or (self.kind == "rose" and self.n % 2) else 2

    @property
    def axis(self):
        """The direction, as a fraction of π, in which the curve reaches farthest."""
        base = Fraction(0) if self.fn == "cos" else Fraction(1, 2)
        if self.kind == "rose":
            return Fraction(0) if self.fn == "cos" else Fraction(1, 2 * self.n)
        return base if self.sign > 0 else base + 1

    def words(self):
        if self.kind == "circle0":
            return f"Circle of radius {self.a} centered at the pole"
        if self.kind == "circle":
            return (f"Circle of diameter {self.a} that passes through the pole, with its center on the ray θ = {_pi(self.axis)}, "
                    f"{n_(Fraction(self.a, 2))} unit{'s' if self.a != 2 else ''} from the pole")
        if self.kind == "rose":
            petals = self.n if self.n % 2 else 2 * self.n
            return (f"Rose curve with {petals} petals, each {self.a} units long, one of them along the ray θ = {_pi(self.axis)} "
                    f"and the others evenly spaced around the pole")
        a, b = self.a, self.b
        unit = lambda v: f"{v} unit{'s' if v != 1 else ''}"
        far = f"Closed curve {unit(a + b)} from the pole along the ray θ = {_pi(self.axis)} and {unit(a)} along the two rays at right angles to it; "
        if a > b:
            return far + f"along the opposite ray it is {unit(a - b)} from the pole, and it does not pass through the pole"
        if a == b:
            return far + "on the opposite side it comes to a point at the pole (a heart shape)"
        return far + f"it passes through the pole twice and has a small inner loop that reaches {unit(b - a)} along the ray θ = {_pi(self.axis)}"

    def points(self, t0=0.0, t1=None, steps=None):
        t1 = self.period * math.pi if t1 is None else t1
        steps = steps or (96 if self.kind == "rose" else 72)
        return [(self.r(t0 + (t1 - t0) * i / steps), t0 + (t1 - t0) * i / steps) for i in range(steps + 1)]


def polar_plot(curves, *, shade=None, marks=(), caption="Polar graph", alt, rmax=None):
    """A polar grid (circles at whole-number radii, rays every π/6) with one
    or two curves; the second is dashed. ``shade`` is a list of (r, θ)."""
    rmax = rmax or max(cu.rmax for cu in curves)
    c, R = 150, 112
    u = R / rmax
    at = lambda r, t: (round(c + r * u * math.cos(t), 1), round(c - r * u * math.sin(t), 1))
    els = []
    if shade:
        els.append(G.polygon([at(r, t) for r, t in shade], fill="accent", stroke="none"))
    for k in range(1, rmax + 1):
        els.append(G.circle(c, c, round(k * u, 1), stroke="muted", line_width=0.6))
    for i in range(12):
        els.append(G.segment((c, c), at(rmax, i * math.pi / 6), stroke="muted", line_width=0.6))
    for frac, dx, dy in ((0, 14, 0), (Fraction(1, 2), 0, -11), (1, -13, 0), (Fraction(3, 2), 0, 12)):
        x, y = at(rmax, float(frac) * math.pi)
        els.append(G.text(x + dx, y + dy, _pi(frac), size="s", color="muted"))
    for k in range(1, rmax + 1):
        els.append(G.text(round(c + k * u, 1), c + 9, str(k), size="xs", color="muted", halo=True))
    for i, cu in enumerate(curves):
        style = {"stroke": "accent", "line_width": 2} if i == 0 else {"stroke": "ink", "line_width": 1.6, "dashed": True}
        els.append(G.polyline([at(r, t) for r, t in cu.points()], smooth=True, **style))
    for name, r, t in marks:
        x, y = at(r, t)
        els.append(G.circle(x, y, 3.2, fill="ink", solid=True, stroke="ink"))
        els.append(G.text(x + round(15 * math.cos(t), 1), y - round(15 * math.sin(t), 1), name, size="m", halo=True))
    alt += (f" The grid has circles at every whole-number distance from the pole up to {rmax} and rays every π/6; the rays "
            f"θ = 0, π/2, π and 3π/2 are labeled.")
    return G.diagram(els, alt=plain(alt), height=300, width=300, caption=caption)


def polar_family(rng, kinds=("circle", "rose", "limacon")):
    """A random curve of one of the kinds."""
    kind = rng.choice(list(kinds))
    fn = rng.choice(["cos", "sin"])
    if kind == "circle0":
        return PolarCurve(kind, rng.randint(2, 5))
    if kind == "circle":
        return PolarCurve(kind, rng.choice([2, 3, 4, 5, 6]), fn=fn, sign=rng.choice([1, -1]))
    if kind == "rose":
        return PolarCurve(kind, rng.choice([2, 3, 4, 5]), n=rng.choice([2, 3]), fn=fn)
    a, b = rng.choice([(1, 2), (1, 3), (2, 3), (2, 2), (3, 3), (3, 1), (3, 2), (4, 2), (4, 1), (2, 1), (2, 4), (1, 4)])
    return PolarCurve(kind, a, b, fn=fn, sign=rng.choice([1, -1]))


def polar_rivals(rng, cu):
    """Equations whose graphs differ visibly from ``cu`` in one respect each
    (orientation, size, number of petals, loop or no loop)."""
    other = "sin" if cu.fn == "cos" else "cos"
    P = PolarCurve
    if cu.kind == "circle":
        out = [(P("circle", cu.a, fn=other, sign=cu.sign), "That circle has its center on a different ray: check which axis the circle sits on."),
               (P("circle", cu.a, fn=cu.fn, sign=-cu.sign), "That circle lies on the opposite side of the pole."),
               (P("circle", cu.a * 2, fn=cu.fn, sign=cu.sign), f"That circle has diameter {cu.a * 2}; read the farthest point from the pole."),
               (P("circle0", cu.a), "That circle is centered at the pole; this one passes through it.")]
    elif cu.kind == "rose":
        out = [(P("rose", cu.a, n=cu.n, fn=other), "That rose is rotated: check whether a petal lies along the ray θ = 0."),
               (P("rose", cu.a, n=5 - cu.n, fn=cu.fn), "Count the petals: n petals when n is odd, 2n when n is even."),
               (P("rose", cu.a + 1, n=cu.n, fn=cu.fn), "Read the length of a petal from the grid circles."),
               (P("rose", cu.a - 1, n=cu.n, fn=cu.fn), "Read the length of a petal from the grid circles.")]
    else:
        out = [(P("limacon", cu.a, cu.b, fn=other, sign=cu.sign), "That curve is turned a quarter turn: check which ray the curve reaches farthest along."),
               (P("limacon", cu.a, cu.b, fn=cu.fn, sign=-cu.sign), "That curve is the mirror image: it reaches farthest in the opposite direction.")]
        if cu.a != cu.b:
            out.append((P("limacon", cu.b, cu.a, fn=cu.fn, sign=cu.sign), "Swapping the two numbers changes whether the curve has an inner loop."))
        out.append((P("limacon", cu.a + 1, cu.b + 1, fn=cu.fn, sign=cu.sign), "Read the farthest distance from the pole: it is the sum of the two numbers."))
    return [(o.text, note) for o, note in out]


def _quad(f, lo, hi, n=2000):
    """The integral of f(θ) from lo·π to hi·π (midpoint rule)."""
    a, b = float(lo) * math.pi, float(hi) * math.pi
    return sum(f(a + (b - a) * (i + 0.5) / n) for i in range(n)) * (b - a) / n


@retrying
def gp_polar_curve(rng, d):
    """A polar curve: its equation, and the integral for a shaded area."""
    integ = lambda lo, hi, body: f"The integral from {lo} to {hi} of {body} dθ"
    half = lambda lo, hi, body: integ(lo, hi, f"(1/2){body}")
    if d == "easy":
        cu = polar_family(rng)
        wrong = polar_rivals(rng, cu)
        rng.shuffle(wrong)
        return ask(rng, polar_plot([cu], alt=cu.words() + "."), "Which polar equation has the graph shown?", cu.text, wrong,
                   sub="polar_coordinates", tags=["polar", "graphs"],
                   why=f"{cu.words()}. That matches {cu.text}.")
    if d == "medium":
        cu = polar_family(rng, ("circle", "rose", "limacon", "limacon"))
        if cu.kind == "limacon" and cu.a < cu.b:
            raise Degenerate("inner loop")
        if cu.kind == "circle" and cu.sign < 0:
            raise Degenerate("negative r")
        if cu.kind == "rose":
            w = Fraction(1, 2 * cu.n)
            lo, hi = (-w, w) if cu.fn == "cos" else (Fraction(0), 2 * w)
            what = "one petal of the curve"
            bad = (2 * lo, 2 * hi)
            alt = cu.words() + f". The petal along the ray θ = {_pi(cu.axis)} is shaded; it lies between the rays θ = {_pi(lo)} and θ = {_pi(hi)}."
        else:
            lo, hi = Fraction(0), Fraction(cu.period)
            what = "the region enclosed by the curve"
            bad = (Fraction(0), 2 * hi)
            alt = cu.words() + ". The whole region inside the curve is shaded."
        shade = cu.points(float(lo) * math.pi, float(hi) * math.pi, 48)
        sq = f"({cu.expr})²"
        right = half(_pi(lo), _pi(hi), sq)
        dr = {"circle": f"{cu.a}{'sin' if cu.fn == 'cos' else 'cos'} θ",
              "rose": f"{cu.a * cu.n}{'sin' if cu.fn == 'cos' else 'cos'}({cu.n}θ)",
              "limacon": f"{cu.b if cu.b != 1 else ''}{'sin' if cu.fn == 'cos' else 'cos'} θ"}[cu.kind]
        h = 1e-5
        speed = lambda t: math.hypot(cu.r(t), (cu.r(t + h) - cu.r(t - h)) / (2 * h))
        area = _quad(lambda t: cu.r(t) ** 2 / 2, lo, hi)
        wrong = [(integ(_pi(lo), _pi(hi), sq), "Polar area is one half of the integral of r².", 2 * area),
                 (half(_pi(lo), _pi(hi), f"({cu.expr})"), "Square r: polar area is one half of the integral of r².", _quad(lambda t: cu.r(t) / 2, lo, hi)),
                 (half(_pi(bad[0]), _pi(bad[1]), sq), f"Those limits sweep twice the angle needed to trace {what} once.", _quad(lambda t: cu.r(t) ** 2 / 2, *bad)),
                 (integ(_pi(lo), _pi(hi), f"√({sq} + ({dr})²)"), "That is the length of the curve, not the area it encloses.", _quad(speed, lo, hi))]
        # a wrong expression must not happen to have the right value (the circle r = 4 sin θ has area 4π and length 4π)
        wrong = [(w, note) for w, note, value in wrong if abs(value - area) > 0.05 * area]
        rng.shuffle(wrong)
        fig = polar_plot([cu], shade=shade, alt=plain(alt))
        return ask(rng, fig, f"The graph of the polar curve {cu.text} is shown, with {what} shaded. Which expression gives the "
                             f"area of the shaded region?", right, wrong, sub="polar_area", tags=["polar", "area"], est=110,
                   why=f"Polar area is one half of the integral of r² over the angles that sweep the region once: here from "
                       f"θ = {_pi(lo)} to θ = {_pi(hi)}.")
    k = rng.choice([1, 2])
    fn = rng.choice(["cos", "sin"])
    case = rng.choice(["card", "circle", "rose"])
    if case == "card":
        outer, inner = PolarCurve("circle", 3 * k, fn=fn), PolarCurve("limacon", k, k, fn=fn)
        lo, hi = (Fraction(-1, 3), Fraction(1, 3)) if fn == "cos" else (Fraction(1, 6), Fraction(5, 6))
    elif case == "circle":
        outer, inner = PolarCurve("circle", 2 * k + 2, fn=fn), PolarCurve("circle0", k + 1)
        lo, hi = (Fraction(-1, 3), Fraction(1, 3)) if fn == "cos" else (Fraction(1, 6), Fraction(5, 6))
    else:
        outer, inner = PolarCurve("rose", 2 * k + 2, n=2, fn=fn), PolarCurve("circle0", k + 1)
        lo, hi = (Fraction(-1, 6), Fraction(1, 6)) if fn == "cos" else (Fraction(1, 12), Fraction(5, 12))
    for t in (float(lo) * math.pi, float(hi) * math.pi):
        assert abs(outer.r(t) - inner.r(t)) < 1e-9
    a0, a1 = float(lo) * math.pi, float(hi) * math.pi
    shade = outer.points(a0, a1, 36) + list(reversed(inner.points(a0, a1, 36)))
    alt = (f"Shaded region inside the solid curve and outside the dashed curve, between the rays θ = {_pi(lo)} and θ = {_pi(hi)}, "
           f"where the two curves cross. Solid curve: {outer.words()}. Dashed curve: {inner.words()}.")
    fig = polar_plot([outer, inner], shade=shade, alt=plain(alt), caption="Two polar curves")
    so, si = f"({outer.expr})²", f"({inner.expr})²"
    right = half(_pi(lo), _pi(hi), f"[{so} − {si}]")
    ro, ri = outer.r, inner.r
    area = _quad(lambda t: (ro(t) ** 2 - ri(t) ** 2) / 2, lo, hi)
    other = (2 * lo, 2 * hi) if lo < 0 else (lo / 2, hi / 2)
    wrong = [(half(_pi(lo), _pi(hi), f"[({outer.expr}) − ({inner.expr})]²"), "Subtract the squares of the two radii; do not square their difference.",
              _quad(lambda t: (ro(t) - ri(t)) ** 2 / 2, lo, hi)),
             (half(_pi(lo), _pi(hi), f"[{si} − {so}]"), "Subtract the inner curve's r² from the outer curve's.", -area),
             (integ(_pi(lo), _pi(hi), f"[{so} − {si}]"), "Polar area is one half of the integral of the difference of the squares.", 2 * area),
             (half(_pi(lo), _pi(hi), f"[{so} + {si}]"), "The region is what is left of the outer area after the inner area is taken away: subtract.",
              _quad(lambda t: (ro(t) ** 2 + ri(t) ** 2) / 2, lo, hi)),
             (half(_pi(other[0]), _pi(other[1]), f"[{so} − {si}]"), "The region lies exactly between the rays where the two curves cross.",
              _quad(lambda t: (ro(t) ** 2 - ri(t) ** 2) / 2, *other))]
    wrong = [(w, note) for w, note, value in wrong if abs(value - area) > 0.05 * area]
    rng.shuffle(wrong)
    return ask(rng, fig, f"The solid curve is {outer.text} and the dashed curve is {inner.text}. The shaded region lies inside the "
                         f"solid curve and outside the dashed curve. Which expression gives its area?", right, wrong,
               sub="polar_area", tags=["polar", "area"], est=130,
               why=f"The curves cross where {outer.expr} = {inner.expr}, at θ = {_pi(lo)} and θ = {_pi(hi)}. Between those rays the "
                   f"area is one half of the integral of (outer r)² − (inner r)².")


# --------------------------------------------------------------------------- the chain rule from graphs

def _zigzag(rng):
    """A function on 0 ≤ x ≤ 6 made of three straight pieces with corners at
    whole numbers: its corner points, and the slope of each piece (never 0,
    always a multiple of one half, and different on the two sides of a corner)."""
    for _ in range(400):
        c1, c2 = sorted(rng.sample([1, 2, 3, 4, 5], 2))
        if c2 - c1 < 2:
            continue
        xs = [0, c1, c2, 6]
        ys = [rng.randint(0, 6) for _ in xs]
        slopes = [Fraction(ys[i + 1] - ys[i], xs[i + 1] - xs[i]) for i in range(3)]
        if all(s != 0 and (2 * s).denominator == 1 for s in slopes) and slopes[0] != slopes[1] != slopes[2]:
            return list(zip(xs, ys)), slopes
    raise Degenerate("zigzag")


def _on(nodes, slopes, x):
    """(value, slope) of a zigzag at x, or None at a corner or outside 0 < x < 6."""
    x = Fraction(x)
    for (x0, y0), (x1, _), s in zip(nodes, nodes[1:], slopes):
        if x0 < x < x1:
            return y0 + s * (x - x0), s
    return None


def _near_slopes(val, slip):
    """Wrong answers on both sides of ``val``, used only where a family's own leave one side short."""
    note = "Read each slope as rise over run, from two points of its segment."
    return [(val - 1, note), (val + 1, note), (val + 2, note), (val - 2, note), (val * 3, slip), (val + 3, note), (val - 3, note)]


@retrying
def gd_chain_graphs(rng, d):
    """The chain rule with values and slopes read from graphs: f(kx + c); f(g(x)) from two graphs; [f(g(x))]²."""
    f, fs = _zigzag(rng)
    said = lambda name, nodes: f"The graph of {name} is made of straight segments through " + ", ".join(pt(q) for q in nodes) + "."
    slip = "Use the chain rule: the derivative of the outer function at the inner value, times the derivative of the inner function."
    if d == "easy":
        k, c = rng.choice([(2, 0), (3, 0), (2, 1), (2, -1), (3, -1), (2, -3), (3, -2), (Fraction(1, 2), 0), (Fraction(1, 2), 1)])
        a = rng.choice([1, 2, 3, 4, 5, 6, 8])
        inner = k * a + c
        at, at_a = _on(f, fs, inner), _on(f, fs, a)
        if at is None or inner == a:
            raise Degenerate("the inner value is at a corner")
        inside = (f"{n_(k)}x" if k != Fraction(1, 2) else "x/2") + (f" {'+' if c > 0 else '−'} {abs(c)}" if c else "")
        fig = G.graph("Graph of f", "x", "y", axes(0, 6), axes(0, 6), lines=[G.line("", f, color="accent", label_at="none")],
                      alt=plain(said("f", f) + " " + axis_words(axes(0, 6), axes(0, 6))))
        val = k * at[1]
        wrong = [(at[1], f"That is f′({n_(inner)}). The inner function {inside} has derivative {n_(k)}, which multiplies it."),
                 (at[0], f"That is f({n_(inner)}), the value of h, not its derivative."), (k * at[0], slip), (-val, "Check the sign of the slope of the segment."),
                 (val * 2, slip), (val / 2, slip), (at[1] + k, "The two derivatives are multiplied, not added.")]
        if at_a:
            wrong[2:2] = [(k * at_a[1], f"Find the slope of f at x = {n_(inner)}, the value of {inside}, not at x = {a}."),
                          (at_a[1], f"Find the slope of f at x = {n_(inner)}, then multiply by {n_(k)}.")]
        return asknum(rng, fig, f"The graph of the function f, which is made of straight segments, is shown. Let h(x) = f({inside}). "
                                f"What is h′({a})?", val, wrong + _near_slopes(val, slip), sub="chain_rule", tags=["chain-rule", "composite"], est=100,
                      why=f"h′(x) = {n_(k)}·f′({inside}), so h′({a}) = {n_(k)}·f′({n_(inner)}). At x = {n_(inner)} the graph of f has slope "
                          f"{n_(at[1])}, so h′({a}) = {n_(val)}.")
    g, gs = _zigzag(rng)
    if rng.random() < 0.5:
        (f, fs), (g, gs) = (g, gs), (f, fs)
    outer, inner_name = rng.choice([("f", "g"), ("g", "f")])
    out, outs, inn, inns = (f, fs, g, gs) if outer == "f" else (g, gs, f, fs)
    a = rng.choice([1, 2, 3, 4, 5])
    in_at = _on(inn, inns, a)
    out_at = _on(out, outs, in_at[0]) if in_at else None
    out_a = _on(out, outs, a)
    if not in_at or not out_at or in_at[0] == a or (d == "medium" and in_at[0].denominator != 1):
        raise Degenerate("a corner, or an inner value too hard to read")
    fig = G.graph("Graphs of f and g", "x", "y", axes(0, 6), axes(0, 6), legend=True,
                  lines=[G.line("f", f, color="accent"), G.line("g", g, dashed=True, color="ink")],
                  alt=plain(said("f", f) + " " + said("g", g) + " " + axis_words(axes(0, 6), axes(0, 6))))
    u, du = in_at
    v, dv = out_at
    intro = "The graphs of the functions f and g, each made of straight segments, are shown. "
    if d == "medium":
        val = dv * du
        wrong = [(dv, f"That is {outer}′({n_(u)}). Multiply it by {inner_name}′({a})."), (du, f"That is {inner_name}′({a}). Multiply it by {outer}′({n_(u)})."),
                 (v, f"That is {outer}({inner_name}({a})), the value of h, not its derivative."), (-val, "Check the sign of each slope."), (dv + du, "The two slopes are multiplied, not added."),
                 (val * 2, slip), (val / 2, slip)]
        if out_a:
            wrong.insert(0, (out_a[1] * du, f"Find the slope of {outer} at x = {inner_name}({a}) = {n_(u)}, not at x = {a}."))
        return asknum(rng, fig, intro + f"Let h(x) = {outer}({inner_name}(x)). What is h′({a})?", val, wrong + _near_slopes(val, slip), sub="chain_rule",
                      tags=["chain-rule", "composite", "two-graphs"], est=120,
                      why=f"h′({a}) = {outer}′({inner_name}({a}))·{inner_name}′({a}). From the graphs, {inner_name}({a}) = {n_(u)} and "
                          f"{inner_name}′({a}) = {n_(du)}; at x = {n_(u)} the graph of {outer} has slope {n_(dv)}. So h′({a}) = "
                          f"({n_(dv)})({n_(du)}) = {n_(val)}.")
    if v == 0:
        raise Degenerate("the outer value is zero")
    val = 2 * v * dv * du
    wrong = [(dv * du, f"That is the derivative of {outer}({inner_name}(x)). The square brings down a factor of 2·{outer}({inner_name}({a}))."),
             (2 * v, f"That is the derivative of the square alone. Multiply by {outer}′({n_(u)}) and by {inner_name}′({a})."),
             (2 * v * dv, f"Multiply by {inner_name}′({a}) as well: there are three layers."), (2 * dv * du, f"The power rule gives 2·{outer}({inner_name}({a})), not 2, as the first factor."),
             (v * v, "That is h itself, not its derivative."), (-val, "Check the sign of each slope."), (v * dv * du, "The power rule brings down a factor of 2."),
             (val * 2, slip), (val / 2, slip)]
    return asknum(rng, fig, intro + f"Let h(x) = [{outer}({inner_name}(x))]². What is h′({a})?", val, wrong + _near_slopes(val, slip), sub="chain_rule",
                  tags=["chain-rule", "composite", "two-graphs", "power"], est=140,
                  why=f"h′({a}) = 2·{outer}({inner_name}({a}))·{outer}′({inner_name}({a}))·{inner_name}′({a}). From the graphs, "
                      f"{inner_name}({a}) = {n_(u)} and {inner_name}′({a}) = {n_(du)}; at x = {n_(u)} the graph of {outer} has height "
                      f"{n_(v)} and slope {n_(dv)}. So h′({a}) = 2({n_(v)})({n_(dv)})({n_(du)}) = {n_(val)}.")


AB_FAMILIES = [gl_limits, gl_asymptotes, gc_continuity, gd_differentiable, gd_slope_signs, ga_fprime_extrema,
               ga_fprime_concavity, gt_mvt_graph, gi_accumulation, gi_ftc_area, gm_velocity_motion, gm_velocity_distance,
               gi_riemann_graph, gb_area_between, gs_slope_field, gd_chain_graphs]
BC_FAMILIES = [gb_logistic, gp_parametric, gp_polar_curve]
GRAPH_FAMILIES = AB_FAMILIES + BC_FAMILIES
