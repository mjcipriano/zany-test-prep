"""Graph-reading families for AP Precalculus.

Same conventions as ``calc_graphs`` (whose helpers and figure classes are
reused): the figure is built with ``figures.py``, the answer comes from the
numbers the figure is drawn from, the three tiers ask different things, and
every description starts with its data. The families are registered in
``precalc_topics.FAMILIES`` and ``precalc_gen.FAMILIES``.
"""
from __future__ import annotations

import math
from fractions import Fraction

from . import figures as G
from .ap_core import Degenerate, poly, retrying, sg, sub as subscript
from .calc_graphs import (Cubic, Features, Pi, PolarCurve, Wave, _pi, ask, asknum, axes, axis_words, n_, par, plain,
                          polar_family, polar_plot, polar_rivals, pt)

INF = {True: "∞", False: "−∞"}


def _factor(r, m=1):
    base = "x" if r == 0 else f"(x {sg(-r)})"
    return base + ("²" if m == 2 else "³" if m == 3 else "")


# --------------------------------------------------------------------------- Unit 1: polynomials

@retrying
def pg_poly_zeros(rng, d):
    """Zeros with multiplicity, end behavior and the leading coefficient, from a polynomial's graph."""
    k = rng.choice([2, 3])
    roots = sorted(rng.sample(range(-4, 5), k))
    mult = [rng.choice([1, 1, 2]) for _ in roots]
    if d != "easy" and 2 not in mult:
        mult[rng.randrange(k)] = 2
    deg = sum(mult)
    if not 3 <= deg <= 5 or (d == "hard" and 0 in roots):
        raise Degenerate("degree")
    prod = lambda x: math.prod((x - r) ** m for r, m in zip(roots, mult))
    peak = max(abs(prod(roots[0] + (roots[-1] - roots[0]) * i / 200)) for i in range(201))
    sizes = [s for s in (2, 1, Fraction(1, 2), Fraction(1, 3), Fraction(1, 4), Fraction(1, 6), Fraction(1, 8), Fraction(1, 12),
                         Fraction(1, 16), Fraction(1, 24)) if 2 <= s * peak <= 5.5]
    if not sizes:
        raise Degenerate("scale")
    # one size for each set of zeros at the first two tiers (two heights of one curve would be the same question twice)
    a = (rng.choice(sizes) if d == "hard" else sizes[0]) * rng.choice([1, -1])
    f = lambda x: float(a) * prod(x)
    # between neighboring zeros the curve must clearly leave the axis, or crossing and touching cannot be told apart
    if any(max(abs(f(r1 + (r2 - r1) * i / 40)) for i in range(41)) < 0.7 for r1, r2 in zip(roots, roots[1:])):
        raise Degenerate("a bump too small to see")
    f0 = a * math.prod((-r) ** m for r, m in zip(roots, mult))
    if d == "hard" and (f0.denominator != 1 or not 1 <= abs(f0) <= 5):
        raise Degenerate("intercept off the grid")
    xr, yr = axes(max(-6, roots[0] - 2), min(6, roots[-1] + 2)), axes(-6, 6)
    up_right = a > 0
    up_left = up_right if deg % 2 == 0 else not up_right
    how = lambda m: "touches the axis and turns back" if m == 2 else "crosses"
    alt = ("Curve " + (f"through (0, {n_(float(f0))}) " if abs(f0) <= 6 else "") + "meeting the x-axis at " + ", ".join(f"x = {r} ({how(m)})" for r, m in zip(roots, mult))
           + f"; it enters from the {'upper' if up_left else 'lower'} left and leaves through the {'upper' if up_right else 'lower'} right, "
           f"with arrowheads on both ends" + (f"; it crosses the y-axis at the marked point (0, {n_(f0)})" if d == "hard" else "") + ". "
           + axis_words(xr, yr))
    fig = G.graph("Graph of f", "x", "y", xr, yr,
                  lines=[G.fn("", f, xr[0], xr[1], n=64, color="accent", arrows="both", label_at="none")],
                  points=[G.point(0, int(f0), color="accent")] if d == "hard" else [], alt=plain(alt))
    factors = lambda ms: "".join(_factor(r, m) for r, m in zip(roots, ms))
    if d == "easy":
        say = lambda lf, rt: f"f(x) approaches {INF[lf]} as x approaches −∞, and f(x) approaches {INF[rt]} as x approaches ∞"
        return ask(rng, fig, "The graph of the polynomial function f is shown; the arrowheads show that the graph continues. "
                             "Which statement describes the end behavior of f?", say(up_left, up_right),
                   [(say(lf, rt), " ".join(w for w in (f"The arrowhead on the left points {'up' if up_left else 'down'}." if lf != up_left else "",
                                                       f"The arrowhead on the right points {'up' if up_right else 'down'}." if rt != up_right else "") if w))
                    for lf in (True, False) for rt in (True, False) if (lf, rt) != (up_left, up_right)],
                   sub="end_behavior", tags=["polynomials", "end-behavior"],
                   why=f"On the left the graph heads {'up' if up_left else 'down'}; on the right it heads {'up' if up_right else 'down'}.")
    if d == "medium":
        other = list(mult)
        i = other.index(2)
        j = next((t for t, m in enumerate(other) if m == 1), None)
        if j is None:
            other[i] = 1
        else:
            other[i], other[j] = 1, 2
        eq = lambda ms, pos: f"f(x) = a{factors(ms)}, with a {'>' if pos else '<'} 0"
        return ask(rng, fig, "The graph of the polynomial function f is shown. Which could be an equation for f, where a is a constant?",
                   eq(mult, a > 0),
                   [(eq(mult, a < 0), f"With that sign of a the graph would head {'down' if up_right else 'up'} on the right."),
                    (eq(other, a > 0), "A squared factor makes the graph touch the axis and turn back; an unsquared one makes it cross. Check each zero."),
                    (eq(other, a < 0), "Check which zero the graph touches, and which way the graph heads on the right."),
                    (eq([1] * k, a > 0), "The graph touches the axis at one zero without crossing, so that factor is squared.")],
                   sub="multiplicity", tags=["polynomials", "zeros", "multiplicity"],
                   why="The graph " + " and ".join(f"{how(m)} at x = {n_(r)}" for r, m in zip(roots, mult))
                       + f", and it heads {'up' if up_right else 'down'} on the right, so a is {'positive' if a > 0 else 'negative'}.")
    base = math.prod((-r) ** m for r, m in zip(roots, mult))
    return asknum(rng, fig, f"The graph of f(x) = a{factors(mult)} is shown, where a is a constant. What is the value of a?", a,
                  [(-a, "Check the sign: substitute x = 0 and compare with the y-intercept."), (f0, "That is the y-intercept. Divide it by the product of the factors at x = 0."),
                   (Fraction(f0, math.prod(-r for r in roots)), "Raise each factor to its power when you substitute x = 0."),
                   (1 / a, "Solve a·(product of the factors at 0) = y-intercept for a."), (a * 2, "Substitute x = 0 into every factor."),
                   (a / 2, "Substitute x = 0 into every factor."), (Fraction(base, f0), "Divide the y-intercept by the product, not the other way around."),
                   (a * 3, "Substitute x = 0 into every factor."), (a / 3, "Substitute x = 0 into every factor."), (a * 4, "Substitute x = 0 into every factor.")],
                  sub="multiplicity", tags=["polynomials", "zeros", "leading-coefficient"], est=120,
                  why=f"The graph passes through (0, {n_(f0)}). Substituting x = 0: a·({n_(base)}) = {n_(f0)}, so a = {n_(a)}.")


# --------------------------------------------------------------------------- Unit 1: rational functions

class Rational:
    """f(x) = k(x − z)/(x − v): vertical asymptote x = v, horizontal
    asymptote y = k, zero at z; with ``hole`` a common factor (x − h) is
    added, which leaves an open circle on the curve at x = h."""

    def __init__(self, rng, hole=False):
        self.k = rng.choice([-2, -1, 1, 2])
        self.v = rng.choice([-3, -2, -1, 1, 2, 3])
        self.z = self.v - rng.choice([-3, -2, -1, 1, 2, 3])
        self.h = self.yh = None
        if hole:
            spots = [h for h in range(-5, 6) if h not in (self.v, self.z)
                     and (2 * self.k * (h - self.z)) % (h - self.v) == 0 and abs(self.f(h)) <= 5]
            if not spots:
                raise Degenerate("no place for a hole")
            self.h = rng.choice(spots)
            self.yh = Fraction(self.k * (self.h - self.z), self.h - self.v)
        self.xr, self.yr = axes(-6, 6), axes(-6, 6)
        self.up_right = self.k * (self.v - self.z) > 0            # the branch just right of the asymptote
        k, v, z = self.k, self.v, self.z
        alt = (f"Curve with dashed lines x = {v} and y = {k}, crossing the x-axis at ({z}, 0)"
               + (f", with an open circle on it at {pt((self.h, self.yh))}" if hole else "")
               + f". It has two branches: left of x = {v} it {'falls' if self.up_right else 'rises'} without bound as x nears {v}, "
                 f"right of x = {v} it {'rises' if self.up_right else 'falls'} without bound as x nears {v}, and both branches level off "
                 f"toward y = {k} far from x = {v}. " + axis_words(self.xr, self.yr))
        self.fig = G.graph("Graph of f", "x", "y", self.xr, self.yr,
                           lines=[G.fn("", self.f, -6, 6, n=64, color="accent", arrows="both", label_at="none")],
                           points=[G.point(self.h, float(self.yh), open=True, color="accent")] if hole else [],
                           vlines=[{"x": v}], hlines=[{"y": k}], alt=plain(alt))

    def f(self, x):
        return self.k * (x - self.z) / (x - self.v)


def _ratio(top, bottom):
    return f"f(x) = ({top}) / ({bottom})"


@retrying
def pg_rational_asym(rng, d):
    """Asymptotes of a rational function from its graph, and its equation."""
    r = Rational(rng)
    k, v, z = r.k, r.v, r.z
    intro = "The graph of the rational function f is shown, with its asymptotes dashed. "
    if d == "easy":
        return ask(rng, r.fig, intro + "Which line is the horizontal asymptote of the graph?", f"y = {n_(k)}",
                   [(f"x = {n_(v)}", "That is the vertical asymptote."), (f"y = {n_(v)}", "Read the height of the dashed horizontal line."),
                    (f"x = {n_(k)}", "A horizontal line has an equation of the form y = a number."), (f"y = {n_(-k)}", "Check the sign of the height."),
                    (f"y = {n_(z)}", "That number is where the graph crosses the x-axis.")],
                   sub="asymptotes_holes", tags=["rational", "asymptotes"],
                   why=f"Far to the left and right the graph levels off along the dashed horizontal line, y = {n_(k)}.")
    if d == "medium":
        right = _ratio(poly([k, -k * z]), poly([1, -v]))
        return ask(rng, r.fig, intro + "Which function has this graph?", right,
                   [(_ratio(poly([k, -k * z]), poly([1, v])), f"That function has its vertical asymptote at x = {n_(-v)}."),
                    (_ratio(poly([-k, k * z]), poly([1, -v])), f"That function has the horizontal asymptote y = {n_(-k)}."),
                    (_ratio(poly([k, -k * v]), poly([1, -z])), f"That function has its vertical asymptote at x = {n_(z)} and its zero at x = {n_(v)}."),
                    # with the top and bottom exchanged; when k is 1 or −1 that is the same function, so it is left out
                    (_ratio(poly([1, -z]), poly([k, -k * v])), f"That function has the horizontal asymptote y = {n_(Fraction(1, k))}.")][:3 if abs(k) == 1 else 4],
                   sub="graph_features", tags=["rational", "asymptotes", "equation"], est=110,
                   why=f"The vertical asymptote x = {n_(v)} is a zero of the denominator, the x-intercept {n_(z)} is a zero of the numerator, and "
                       f"the horizontal asymptote y = {n_(k)} is the ratio of the leading coefficients.")
    word = {True: "increases", False: "decreases"}
    say = lambda lf, rt: (f"As x approaches {n_(v)} from the left, f(x) {word[lf]} without bound; as x approaches {n_(v)} from the right, "
                          f"f(x) {word[rt]} without bound")
    return ask(rng, r.fig, intro + f"Which statement describes f near x = {n_(v)}?", say(not r.up_right, r.up_right),
               [(say(lf, rt), " ".join(w for w in (f"The branch on the left heads {'down' if r.up_right else 'up'} beside the dashed line." if lf == r.up_right else "",
                                                   f"The branch on the right heads {'up' if r.up_right else 'down'} beside it." if rt != r.up_right else "") if w))
                for lf in (True, False) for rt in (True, False) if (lf, rt) != (not r.up_right, r.up_right)],
               sub="end_behavior", tags=["rational", "asymptotes", "one-sided"],
               why=f"Left of x = {n_(v)} the graph heads {'down' if r.up_right else 'up'}; right of it the graph heads "
                   f"{'up' if r.up_right else 'down'}.")


@retrying
def pg_rational_holes(rng, d):
    """A hole, a zero and an asymptote on one graph; where the function is positive."""
    r = Rational(rng, hole=True)
    k, v, z, h = r.k, r.v, r.z, r.h
    intro = "The graph of the rational function f is shown, with its asymptotes dashed and an open circle where f is not defined. "
    if d == "easy":
        return asknum(rng, r.fig, intro + "At what value of x does the graph have a hole?", h,
                      [(v, "That is the vertical asymptote, where the graph is unbounded."), (z, "That is the x-intercept, where f(x) = 0."),
                       (r.yh, "That is the height of the hole, not its x-value."), (k, "That is the height of the horizontal asymptote."),
                       (-h, "Check the sign of the x-value."), *[(h + j, "Read the x-value under the open circle.") for j in (1, -1, 2, -2, 3, -3)]],
                      sub="zeros", tags=["rational", "holes"],
                      why=f"The open circle is at {pt((h, r.yh))}: the graph has a hole at x = {n_(h)}.")
    if d == "medium":
        lead = {1: "", -1: "−"}.get(k, n_(k))
        eq = lambda top, bottom: f"f(x) = {lead}{''.join(_factor(t) for t in top)} / ({''.join(_factor(t) for t in bottom)})"
        return ask(rng, r.fig, intro + "Which could be an equation for f?", eq((z, h), (v, h)),
                   [(eq((z, v), (h, v)), f"That function has its hole at x = {n_(v)} and its vertical asymptote at x = {n_(h)}."),
                    (eq((h, z), (v, z)), f"That function has its hole at x = {n_(z)} and its zero at x = {n_(h)}."),
                    (eq((z, h), (v, v)).replace(f"{_factor(v)}{_factor(v)}", _factor(v, 2)), "No factor cancels there, so that graph has no hole."),
                    (eq((v, h), (z, h)), f"That function has its vertical asymptote at x = {n_(z)} and its zero at x = {n_(v)}.")],
                   sub="vertical_asymptotes", tags=["rational", "holes", "equation"], est=120,
                   why=f"A factor common to top and bottom gives the hole (x = {n_(h)}); the other zero of the denominator gives the "
                       f"vertical asymptote (x = {n_(v)}); the other zero of the numerator gives the x-intercept (x = {n_(z)}).")
    lo, hi = sorted([z, v])
    between_negative = k > 0                              # between the zero and the asymptote f has the sign of −k
    hole_between = lo < h < hi
    if hole_between != (rng.random() < 0.5):              # half the questions of each kind, whichever is commoner
        raise Degenerate("balance")
    ask_between = not hole_between                        # ask for the region that does not hold the hole
    want_negative = between_negative if ask_between else not between_negative
    inside = lambda a, b: f"{n_(min(a, b))} < x < {n_(max(a, b))}"
    outside = lambda a, b: f"x < {n_(min(a, b))} or x > {n_(max(a, b))}"
    right = (inside if ask_between else outside)(z, v)
    wrong = [((outside if ask_between else inside)(z, v), f"There the graph is {'above' if want_negative else 'below'} the x-axis.")]
    for a, b in ((z, h), (h, v)):
        wrong += [(inside(a, b), "The sign of f changes at the x-intercept and at the vertical asymptote, not at the hole."),
                  (outside(a, b), "The sign of f changes at the x-intercept and at the vertical asymptote, not at the hole.")]
    pair = rng.sample([1, 3], 2)                          # one "between" and one "outside" from the pairs with the hole
    wrong = [wrong[0], wrong[pair[0]], wrong[pair[1] + 1]]
    return ask(rng, r.fig, intro + f"Which describes all the values of x for which f(x) {'<' if want_negative else '>'} 0?", right, wrong,
               sub="inequalities", tags=["rational", "inequalities"], est=110,
               why=f"f changes sign at its x-intercept, x = {n_(z)}, and at its vertical asymptote, x = {n_(v)}. The graph is "
                   f"{'below' if want_negative else 'above'} the x-axis exactly for {right}.")


# --------------------------------------------------------------------------- Unit 1: transformations

def _tf(h, k):
    inner = "x" if not h else f"x {sg(-h)}"
    return f"g(x) = f({inner})" + (f" {sg(k)}" if k else "")


@retrying
def pg_transform(rng, d):
    """A graph and its image under a transformation; or a value of the transformed function."""
    xs = [-2, 0, 1, 3]
    ys = [rng.randint(-2, 2) for _ in xs]
    if any(a == b for a, b in zip(ys, ys[1:])) or ys == ys[::-1] or 0 not in ys and False:
        raise Degenerate("flat")
    f_pts = list(zip(xs, ys))
    xr, yr = axes(-6, 6), axes(-6, 6)

    def draw(g_pts=None, caption="Graphs of f and g"):
        lines = [G.line("f", f_pts, color="accent")]
        alt = "Graph f joins " + ", ".join(pt(p) for p in f_pts) + " with straight segments"
        if g_pts:
            lines.append(G.line("g", g_pts, dashed=True, color="ink"))
            alt += "; graph g, dashed, joins " + ", ".join(pt(p) for p in g_pts)
        return G.graph(caption if g_pts else "Graph of f", "x", "y", xr, yr, lines=lines, alt=plain(alt + ". " + axis_words(xr, yr)))
    if d == "easy":
        mode = rng.choice(["h", "k", "both", "both"])
        h = rng.choice([-3, -2, -1, 1, 2, 3]) if mode != "k" else 0
        k = rng.choice([-3, -2, -1, 1, 2, 3]) if mode != "h" else 0
        g_pts = [(x + h, y + k) for x, y in f_pts]
        if mode == "both":
            wrong = [(_tf(-h, k), "Replacing x with x − h moves the graph h units to the right."), (_tf(h, -k), "Adding k outside the function moves the graph up k units."),
                     (_tf(-h, -k), "Check the direction of both shifts.")]
        elif mode == "h":
            wrong = [(_tf(-h, 0), "Replacing x with x − h moves the graph h units to the right."), (_tf(0, h), "The graph moved sideways, not up or down."),
                     (_tf(0, -h), "The graph moved sideways, not up or down.")]
        else:
            wrong = [(_tf(0, -k), "Adding k outside the function moves the graph up k units."), (_tf(k, 0), "The graph moved up or down, not sideways."),
                     (_tf(-k, 0), "The graph moved up or down, not sideways.")]
        moved = " and ".join(([f"{abs(h)} unit{'s' if abs(h) > 1 else ''} {'right' if h > 0 else 'left'}"] if h else [])
                             + ([f"{abs(k)} unit{'s' if abs(k) > 1 else ''} {'up' if k > 0 else 'down'}"] if k else []))
        return ask(rng, draw(g_pts), "The graphs of the functions f and g are shown; g is a translation of f. Which equation relates them?",
                   _tf(h, k), wrong, sub="transformations", tags=["transformations", "translation"],
                   why=f"Each point of f moves {moved} to give g, for example {pt(f_pts[0])} to {pt(g_pts[0])}. That is {_tf(h, k)}.")
    if d == "medium":
        maps = {"g(x) = −f(x)": lambda x, y: (x, -y), "g(x) = f(−x)": lambda x, y: (-x, y), "g(x) = −f(−x)": lambda x, y: (-x, -y),
                "g(x) = 2f(x)": lambda x, y: (x, 2 * y), "g(x) = f(2x)": lambda x, y: (Fraction(x, 2), y),
                "g(x) = (1/2)f(x)": lambda x, y: (x, Fraction(y, 2)), "g(x) = f(x/2)": lambda x, y: (2 * x, y)}
        image = {name: sorted(fn(x, y) for x, y in f_pts) for name, fn in maps.items()}
        name = rng.choice(list(maps))
        notes = {"g(x) = −f(x)": "That reflects the graph across the x-axis.", "g(x) = f(−x)": "That reflects the graph across the y-axis.",
                 "g(x) = −f(−x)": "That reflects the graph across both axes.", "g(x) = 2f(x)": "That stretches the graph vertically by a factor of 2.",
                 "g(x) = f(2x)": "That squeezes the graph horizontally to half its width.", "g(x) = (1/2)f(x)": "That squeezes the graph vertically to half its height.",
                 "g(x) = f(x/2)": "That stretches the graph horizontally to twice its width."}
        wrong = [(o, notes[o]) for o in maps if image[o] != image[name] and image[o] != sorted(f_pts)]
        rng.shuffle(wrong)
        g_pts = [(float(x), float(y)) for x, y in image[name]]
        return ask(rng, draw(g_pts), "The graphs of the functions f and g are shown. Which equation relates them?", name, wrong,
                   sub="transformations", tags=["transformations", "reflection", "dilation"],
                   why=f"{notes[name].replace('That', 'The transformation ' + name.split('= ')[1])} "
                       f"For example {pt(f_pts[0])} on f goes to {pt(tuple(maps[name](*f_pts[0])))} on g.")
    A, h, k = rng.choice([2, 3, -1, -2]), rng.choice([-3, -2, -1, 1, 2, 3]), rng.choice([-3, -2, -1, 1, 2, 3])
    x0, y0 = rng.choice(f_pts)
    c = x0 + h
    val = A * y0 + k
    at = lambda x: next((Fraction(ya) + Fraction(yb - ya, xb - xa) * (x - xa) for (xa, ya), (xb, yb) in zip(f_pts, f_pts[1:]) if xa <= x <= xb), None)
    wrong = [(y0 + k, f"Multiply f({n_(x0)}) by {n_(A)} before adding."), (A * (y0 + k), "Multiply first, then add."),
             (A * y0, f"Then add the constant, {n_(k)}."), (A * y0 - k, "Check the sign of the constant."),
             *[(val + j, "Read the value of f from the grid.") for j in (1, -1, 2, -2, 3, -3)]]
    for x, note in ((c + h, f"g({n_(c)}) uses f at x = {n_(c)} {sg(-h)}."), (c, f"g({n_(c)}) uses f at x = {n_(c)} {sg(-h)}, not at x = {n_(c)}.")):
        if at(x) is not None:
            wrong.insert(0, (A * at(x) + k, note))
    lead = {-1: "−"}.get(A, n_(A))
    return asknum(rng, draw(), f"The graph of the function f is shown. Let g(x) = {lead}f(x {sg(-h)}) {sg(k)}. What is g({n_(c)})?", val, wrong,
                  sub="transformations", tags=["transformations", "evaluate"], est=110,
                  why=f"g({n_(c)}) = {lead}f({n_(c)} {sg(-h)}) {sg(k)} = {lead}f({n_(x0)}) {sg(k)}. The graph gives f({n_(x0)}) = {n_(y0)}, so "
                      f"g({n_(c)}) = {n_(A)}({n_(y0)}) {sg(k)} = {n_(val)}.")


# --------------------------------------------------------------------------- Unit 1: rates of change

@retrying
def pg_avg_rate(rng, d):
    """Average rate of change from a graph; where a function rises at a falling rate."""
    if d == "hard":
        cu = Cubic(rng)
        marks = [cu.x(-1), cu.mid, cu.x(1)]
        pts = [G.point(x, round(cu.f(x), 3), color="accent") for x in marks]
        up = cu.A > 0
        alt = (f"Curve with marked points at {', '.join(pt((x, round(cu.f(x), 2))) for x in marks)}: a {'high' if up else 'low'} point, the "
               f"point where the curve changes the way it bends, and a {'low' if up else 'high'} point. It {'rises' if up else 'falls'} to the "
               f"first, {'falls' if up else 'rises'} to the third and {'rises' if up else 'falls'} after it; it bends "
               f"{'downward' if up else 'upward'} before the middle point and {'upward' if up else 'downward'} after it. " + axis_words(cu.xr, cu.yr))
        fig = G.graph("Graph of f", "x", "y", cu.xr, cu.yr,
                      lines=[G.fn("", cu.f, cu.xr[0], cu.xr[1], n=40, color="accent", label_at="none")], points=pts, alt=plain(alt))
        edges = [cu.x(-2), cu.x(-1), cu.mid, cu.x(1), cu.x(2)]
        props = [(up, False), (not up, False), (not up, True), (up, True)] if up else [(False, True), (True, True), (True, False), (False, False)]
        # (f increasing?, rate of change increasing?) on the four stretches, left to right
        props = [(cu.d1((a + b) / 2) > 0, cu.d2((a + b) / 2) > 0) for a, b in zip(edges, edges[1:])]
        i = rng.randrange(4)
        inc, rate = props[i]
        iv = lambda j: f"{n_(edges[j])} < x < {n_(edges[j + 1])}"
        word = lambda v: "increasing" if v else "decreasing"
        return ask(rng, fig, f"The graph of the function f is shown, with its turning points and the point where its concavity changes "
                             f"marked. On which interval is f {word(inc)} while the rate of change of f is {word(rate)}?", iv(i),
                   [(iv(j), f"There f is {word(props[j][0])} and the graph is concave {'up' if props[j][1] else 'down'}, so its rate of change "
                            f"is {word(props[j][1])}.") for j in range(4) if j != i],
                   sub="concavity", tags=["rate-of-change", "concavity"], est=100,
                   why=f"On {iv(i)} the graph {'rises' if inc else 'falls'} and is concave {'up' if rate else 'down'}: f is {word(inc)} and "
                       f"its rate of change is {word(rate)}.")
    w = Wave(rng, 1 if d == "easy" else 3, min_cross=0, ymax=3)
    fig = w.fig("Graph of f", "f")
    nodes = w.nodes
    if d == "easy":
        (a, fa), (b, fb) = sorted(rng.sample(nodes, 2))
        if fa == fb or b - a < 2:
            raise Degenerate("flat or short")
        val = Fraction(fb - fa, b - a)
        return asknum(rng, fig, f"The graph of the function f is shown. What is the average rate of change of f on the interval "
                                f"[{n_(a)}, {n_(b)}]?", val,
                      [(fb - fa, "That is the change in f. Divide by the change in x."), (-val, "Subtract in the same order on top and bottom."),
                       (Fraction(b - a, fb - fa), "Divide the change in f by the change in x, not the other way around."),
                       (Fraction(fa + fb, 2), "That averages the two outputs; a rate of change is a slope."),
                       (Fraction(fb - fa, b - a + 1), f"From {n_(a)} to {n_(b)} there are {b - a} units."),
                       (Fraction(fb - fa, b - a - 1), f"From {n_(a)} to {n_(b)} there are {b - a} units."),
                       (Fraction(fa - fb, b - a + 1), f"The interval is {b - a} units long, and the change in f is {n_(fb)} − {par(fa)}."),
                       (val * 2, f"The interval is {b - a} units long."), (val / 2, f"The interval is {b - a} units long.")],
                      sub="average_rate", tags=["rate-of-change", "graph"],
                      why=f"f({n_(a)}) = {n_(fa)} and f({n_(b)}) = {n_(fb)}: ({n_(fb)} − {par(fa)})/({n_(b)} − {par(a)}) = {n_(val)}.")
    spans = list(zip(nodes, nodes[1:]))
    rates = [Fraction(yb - ya, xb - xa) for (xa, ya), (xb, yb) in spans]
    want = rng.choice(["greatest", "least"])
    best = max(rates) if want == "greatest" else min(rates)
    if rates.count(best) != 1 or len(spans) < 4:
        raise Degenerate("tie")
    i = rates.index(best)
    box = lambda j: f"[{n_(spans[j][0][0])}, {n_(spans[j][1][0])}]"
    others = [j for j in range(len(spans)) if j != i]
    rng.shuffle(others)
    return ask(rng, fig, f"The graph of the function f is shown. On which of these intervals is the average rate of change of f {want}?",
               box(i), [(box(j), f"There the average rate of change is {n_(rates[j])}.") for j in others],
               sub="average_rate", tags=["rate-of-change", "graph", "compare"], est=110,
               why="Average rates of change: " + ", ".join(f"{box(j)}: {n_(rates[j])}" for j in range(len(spans)))
                   + f". The {want} is on {box(i)}." + (" A negative rate is less than a positive one." if want == "least" else ""))


@retrying
def pg_piecewise(rng, d):
    """A function drawn in pieces: a value at a break, solutions of f(x) = k, a rate across a break."""
    g = Features(rng, rng.sample(["jump", rng.choice(["jump", "hole"]), rng.choice(["corner", "jump"])], 3))
    intro = f"The graph of the function f is shown for {g.span()}. "
    broken = [nd for nd in g.nodes if nd["kind"] in ("jump", "hole")]
    if d == "easy":
        nd = rng.choice(broken)
        x, val = nd["x"], nd["value"]
        open_y = nd["left"] if nd["kind"] == "hole" or nd["value"] != nd["left"] else nd["right"]
        return asknum(rng, g.fig, intro + f"What is f({n_(x)})?", val,
                      [(open_y, "That is the height of the open circle, which is not a value of f. The filled dot gives the value."),
                       (Fraction(val + open_y, 2), "f has one value at each x: the height of the filled dot."), (x, "That is the input, not the output."),
                       *[(val + k, f"The filled dot at x = {n_(x)} is at height {n_(val)}.") for k in (1, -1, 2, -2, 3, -3)]],
                      sub="function_types", tags=["piecewise", "evaluate"],
                      why=f"At x = {n_(x)} the filled dot is at height {n_(val)} (the open circle at height {n_(open_y)} is not part of the graph), "
                          f"so f({n_(x)}) = {n_(val)}.")
    if d == "medium":
        ends = [(g.stops[i][2], g.stops[i + 1][1]) for i in range(len(g.stops) - 1)]
        levels = [Fraction(2 * j + 1, 2) for j in range(-4, 4)]
        counts = {k: sum(1 for a, b in ends if min(a, b) < k < max(a, b)) for k in levels}
        k = rng.choice([k for k in levels if counts[k] >= 1])
        fig = dict(g.fig)
        fig["hlines"] = [{"y": float(k)}]
        fig["alt"] = fig["alt"] + f" A dashed horizontal line is drawn at y = {plain(n_(k))}."
        if G.validate(fig):
            raise Degenerate("line off the grid")
        return asknum(rng, fig, intro + f"The dashed line is y = {n_(k)}. How many solutions does the equation f(x) = {n_(k)} have "
                                        f"in that interval?", counts[k],
                      [(v, "Each piece of the graph can meet the dashed line once at most, and " + (f"only {counts[k]} of the {len(ends)} pieces {'does' if counts[k] == 1 else 'do'}." if counts[k] < len(ends) else f"all {len(ends)} pieces do."))
                       for v in (counts[k] + 1, counts[k] - 1, len(ends), counts[k] + 2, 0, 5)],
                      sub="function_types", tags=["piecewise", "solutions"], slips="step",
                      why=f"The graph meets the line y = {n_(k)} on {counts[k]} of its {len(ends)} pieces, once on each, so there "
                          f"{'is 1 solution' if counts[k] == 1 else f'are {counts[k]} solutions'}.")
    value = {g.lo: g.stops[0][1], g.hi: g.stops[-1][1], **{nd["x"]: nd["value"] for nd in g.nodes}}
    limit = {g.lo: g.stops[0][1], g.hi: g.stops[-1][1], **{nd["x"]: nd["left"] if nd["value"] != nd["left"] else nd["right"] for nd in g.nodes}}
    nd = rng.choice(broken)
    other = rng.choice([x for x in value if x != nd["x"]])
    a, b = sorted([nd["x"], other])
    if value[a] == value[b]:
        raise Degenerate("flat")
    val = Fraction(value[b] - value[a], b - a)
    return asknum(rng, g.fig, intro + f"What is the average rate of change of f from x = {n_(a)} to x = {n_(b)}?", val,
                  [(Fraction(limit[b] - limit[a], b - a), "Use the values of f: at a break, the filled dot, not the open circle."),
                   (value[b] - value[a], "Divide the change in f by the change in x."), (-val, "Subtract in the same order on top and bottom."),
                   (Fraction(b - a, value[b] - value[a]), "Divide the change in f by the change in x, not the other way around."),
                   (Fraction(value[b] - value[a], b - a + 1), f"From {n_(a)} to {n_(b)} there are {b - a} units."),
                   (Fraction(value[b] - value[a], b - a - 1) if b - a > 1 else val * 2, f"From {n_(a)} to {n_(b)} there are {b - a} units."),
                   (val / 2, f"The interval is {b - a} units long.")],
                  sub="average_rate", tags=["piecewise", "rate-of-change"], est=110,
                  why=f"f({n_(a)}) = {n_(value[a])} and f({n_(b)}) = {n_(value[b])} (filled dots give the values at a break): "
                      f"({n_(value[b])} − {par(value[a])})/({n_(b)} − {par(a)}) = {n_(val)}.")


# --------------------------------------------------------------------------- Unit 2: exponential and logarithmic graphs

def _logb(b, x):
    return math.log(x) / math.log(b) if x > 0 else None


@retrying
def pg_exp_log(rng, d):
    """Exponential and logarithmic graphs and their inverses."""
    b = rng.choice([2, 3]) if d != "hard" else rng.choice([2, 3, 4])
    lg = f"log{subscript(b)}"
    if d == "easy":
        c, way = rng.randint(-2, 2), rng.choice([1, -1])           # f(x) = b^(±x) + c
        f = lambda x: b ** (way * x) + c
        xr, yr = axes(-3, 3), axes(min(-1, c - 1), max(9, b * b + c + 1) if b == 3 else 8)
        marks = [(way * t, b ** t + c) for t in (0, 1, 2)]
        if any(not yr[0] <= y <= yr[1] for _, y in marks) or yr[1] - yr[0] > 13:
            raise Degenerate("off the grid")
        alt = ("Curve through the marked points " + ", ".join(pt(p) for p in marks) + f"; it {'rises' if way > 0 else 'falls'} from left to right, "
               f"ever more steeply on the {'right' if way > 0 else 'left'}, and flattens toward the level y = {c} on the {'left' if way > 0 else 'right'}. "
               + axis_words(xr, yr))
        fig = G.graph("Graph of f", "x", "y", xr, yr, lines=[G.fn("", f, -3, 3, n=40, color="accent", label_at="none")],
                      points=[G.point(x, y, color="accent") for x, y in marks], alt=plain(alt))
        x0, y0 = rng.choice([p for p in marks if p[0] != p[1]])       # (1, 1) would be on both graphs
        right = (y0, x0)
        on_inverse = lambda p: abs(f(p[1]) - p[0]) < 1e-9
        cands = [((x1, y1), "That point is on the graph of f itself. The inverse swaps the two coordinates.") for x1, y1 in marks]
        cands += [((y1 + 1, x1), f"That needs the point {pt((x1, y1 + 1))} on the graph of f. The graph has {pt((x1, y1))}.") for x1, y1 in marks]
        cands += [((y1, x1 + 1), f"That needs the point {pt((x1 + 1, y1))} on the graph of f. The graph has {pt((x1, y1))}.") for x1, y1 in marks]
        cands += [((y0, -x0), "Swap the coordinates; do not change a sign."), ((-y0, x0), "Swap the coordinates; do not change a sign.")]
        wrong = [(pt(p), note) for p, note in cands if not on_inverse(p) and p != right]
        rng.shuffle(wrong)
        return ask(rng, fig, "The graph of the exponential function f is shown, with three of its points marked. Which point lies on the "
                             "graph of the inverse function of f?", pt(right), wrong, sub="inverses", tags=["inverse", "exponential", "graph"],
                   why=f"{pt((x0, y0))} is on the graph of f, so the point with its coordinates swapped, {pt(right)}, is on the graph of the inverse.")
    if d == "medium":
        c = rng.choice([-2, -1, 0, 0, 1, 2])
        tail = f" {sg(c)}" if c else ""
        forms = {"exp": (f"y = {b}ˣ{tail}", lambda x: b ** x + c, (1, b + c)), "decay": (f"y = (1/{b})ˣ{tail}", lambda x: b ** -x + c, (-1, b + c)),
                 "log": (f"y = {lg} x{tail}", lambda x: _logb(b, x) + c, (b, 1 + c)),
                 "nlog": (f"y = −{lg} x{tail}", lambda x: -_logb(b, x) + c if x > 0 else None, (b, -1 + c))}
        kind = rng.choice(list(forms))
        text_, fn, mark = forms[kind]
        other = 5 - b
        rival = {"exp": f"y = {other}ˣ", "decay": f"y = (1/{other})ˣ", "log": f"y = log{subscript(other)} x", "nlog": f"y = −log{subscript(other)} x"}[kind] + tail
        if kind in ("exp", "decay"):
            xr, yr = axes(-3, 3), axes(-1, 9)
            shape = (f"Curve through the marked points (0, {1 + c}) and {pt(mark)}; it {'rises' if kind == 'exp' else 'falls'} from left to right, steep on the "
                     f"{'right' if kind == 'exp' else 'left'} and flattening toward the level y = {c} on the {'left' if kind == 'exp' else 'right'}.")
            line = G.fn("", fn, -3, 3, n=40, color="accent", label_at="none")
        else:
            xr, yr = axes(-1, 9), axes(-4, 4)
            shape = (f"Curve through the marked points (1, {c}) and {pt(mark)}; it lies to the right of the y-axis, runs steeply "
                     f"{'up from far below' if kind == 'log' else 'down from far above'} near the y-axis, and then "
                     f"{'rises' if kind == 'log' else 'falls'} ever more slowly to the right.")
            line = G.fn("", fn, 0.02, 9, n=48, color="accent", label_at="none")
        anchor = (0, 1 + c) if kind in ("exp", "decay") else (1, c)
        fig = G.graph("Graph of a function", "x", "y", xr, yr, lines=[line], points=[G.point(*mark, color="accent"), G.point(*anchor, color="accent")],
                      alt=plain(shape + " " + axis_words(xr, yr)))
        notes = {"exp": f"That graph rises to the right and passes through (0, {1 + c}).", "decay": f"That graph falls to the right and passes through (0, {1 + c}).",
                 "log": f"That graph rises to the right and passes through (1, {c}).", "nlog": f"That graph falls to the right and passes through (1, {c})."}
        wrong = [(forms[o][0], notes[o]) for o in forms if o != kind] + [(rival, f"Use the marked point {pt(mark)} to find the base.")]
        rng.shuffle(wrong)
        return ask(rng, fig, "Which equation has the graph shown?", text_, wrong, sub="inverses", tags=["exponential", "logarithm", "graph"],
                   why=f"{notes[kind].replace('That graph', 'The graph')} The marked point {pt(mark)} fixes the base at {b}: {text_}.")
    k = rng.choice({2: [4, 5, 6], 3: [3, 4, 5], 4: [2, 3, 4]}[b])
    N = b ** k
    xr, yr = axes(-2, 9), axes(-2, 9)
    alt = (f"Curve f through (0, 1), (1, {b}) and (2, {b * b}), rising steeply; curve g through (1, 0), ({b}, 1) and ({b * b}, 2), rising slowly; "
           f"each is the mirror image of the other in the dashed line y = x. The points (1, {b}) on f and ({b}, 1) on g are marked. "
           + axis_words(xr, yr))
    fig = G.graph("Graphs of f and g", "x", "y", xr, yr,
                  lines=[G.fn("f", lambda x: b ** x, -2, 9, n=40, color="accent"), G.fn("g", lambda x: _logb(b, x), 0.05, 9, n=48, color="ink"),
                         G.line("", [(-2, -2), (9, 9)], dashed=True, color="teal", label_at="none")],
                  points=[G.point(1, b, color="accent"), G.point(b, 1, color="ink")], alt=plain(alt))
    intro = "The graphs of the exponential function f and its inverse function g are shown, with the dashed line y = x. "
    if rng.random() < 0.5:
        return asknum(rng, fig, intro + f"For what value of x is g(x) = {k}?", N,
                      [(b * k, f"g(x) = {k} means x = f({k}), a power of {b}, not a product."), (k ** b, f"x = f({k}): {b} raised to the power {k}."),
                       (N // b, f"x = f({k}): {b} raised to the power {k}."), (N * b, f"x = f({k}): {b} raised to the power {k}."),
                       (N + b, f"x = f({k}): {b} raised to the power {k}."), (N - b, f"x = f({k}): {b} raised to the power {k}."),
                       (2 * N, f"x = f({k}): {b} raised to the power {k}."), (N + b * b, f"x = f({k}): {b} raised to the power {k}."),
                       (N // (b * b), f"x = f({k}): {b} raised to the power {k}.")],
                      sub="inverses", tags=["inverse", "logarithm", "graph"], est=110,
                      why=f"The marked point (1, {b}) shows f(x) = {b}ˣ. Since g undoes f, g(x) = {k} exactly when x = f({k}) = {N}.")
    return asknum(rng, fig, intro + f"What is g({N})?", k,
                  [(N // b, f"g undoes f: find the exponent that gives {N}."), (k + 1, f"Check: {b} to that power is not {N}."),
                   (k - 1, f"Check: {b} to that power is not {N}."), (2 * k, f"g({N}) is the power of {b} that equals {N}."),
                   (Fraction(N, 2 * b), f"g undoes f: find the exponent that gives {N}."), (k + 2, f"Check: {b} to that power is not {N}."),
                   *[(k - j, f"Check: {b} to that power is not {N}.") for j in (2, 3) if k - j > 0]],
                  sub="inverses", tags=["inverse", "logarithm", "graph"], est=110,
                  why=f"The marked point (1, {b}) shows f(x) = {b}ˣ, so its inverse is g(x) = {lg} x. Since {b} to the power {k} is {N}, g({N}) = {k}.")


# --------------------------------------------------------------------------- Unit 3: sinusoids

def _bx(B):
    return {Fraction(2): "2x", Fraction(1): "x", Fraction(1, 2): "x/2"}[B]


@retrying
def pg_sinusoid(rng, d):
    """Amplitude, midline, period and phase shift of a sinusoid whose axis is marked in multiples of π."""
    p = rng.choice([1, 2, 4])                                  # the period is pπ
    A, D, q = rng.choice([1, 2, 3]), rng.randint(-2, 2), rng.randrange(4)
    P, B = p * math.pi, Fraction(2, p)
    f = lambda x: D + A * math.cos(2 * math.pi * (x / P - q / 4))
    ticks = [0] + [(i * P / 4, _pi(Fraction(p * i, 4))) for i in range(1, 7)]
    xa, yr = G.axis(0, math.ceil(1500 * P) / 1000, ticks=ticks), axes(D - A - 1, D + A + 1)
    heights = [round(f(i * P / 4)) for i in range(7)]
    alt = ("Wave with heights " + ", ".join(f"{h} at x = {_pi(Fraction(p * i, 4))}" for i, h in enumerate(heights))
           + f"; it is a smooth sinusoid whose high and low points are among these. Horizontal axis: x, 0 to {_pi(Fraction(3 * p, 2))}, marked "
           f"every {_pi(Fraction(p, 4))}. Vertical axis: y, {D - A - 1} to {D + A + 1}, grid lines every 1.")
    fig = G.graph("Graph of f", "x", "y", xa, yr, lines=[G.fn("", f, 0, 1.5 * P, n=48, color="accent", label_at="none")], alt=plain(alt))
    intro = "The graph of the sinusoidal function f is shown. "
    hi, lo = D + A, D - A
    if d == "easy":
        if rng.random() < 0.5:
            return asknum(rng, fig, intro + "What is the amplitude of f?", A,
                          [(2 * A, "That is the distance from the lowest point to the highest. The amplitude is half of it."),
                           (hi, "That is the maximum value. The amplitude is measured from the midline."), (abs(lo), "The amplitude is half the distance between the maximum and the minimum."),
                           (abs(D), "That is the height of the midline."), (A + 1, "Take half of maximum minus minimum."), (Fraction(A, 2), "Take half of maximum minus minimum."),
                           *[(A + j, "Take half of maximum minus minimum.") for j in (2, 3, 4, 5)]],
                          sub="sinusoidal", tags=["trig", "sinusoid", "amplitude"],
                          why=f"The maximum is {n_(hi)} and the minimum is {n_(lo)}. The amplitude is half their difference: ({n_(hi)} − {par(lo)})/2 = {A}.")
        return ask(rng, fig, intro + "Which line is the midline of the graph?", f"y = {n_(D)}",
                   [(f"y = {n_(hi)}", "That is the maximum value. The midline is halfway between the maximum and the minimum."),
                    (f"y = {n_(lo)}", "That is the minimum value. The midline is halfway between the maximum and the minimum."),
                    (f"y = {n_(A)}", "That is the amplitude."), (f"y = {n_(D + 1)}", "Average the maximum and the minimum."),
                    (f"y = {n_(-D)}" if D else "y = −1", "Average the maximum and the minimum.")],
                   sub="sinusoidal", tags=["trig", "sinusoid", "midline"],
                   why=f"The midline is halfway between the maximum {n_(hi)} and the minimum {n_(lo)}: y = {n_(D)}.")
    if d == "medium":
        return asknum(rng, fig, intro + "What is the period of f?", Pi(0, p),
                      [(Pi(0, Fraction(p, 2)), "That is the distance from a high point to the next low point: half a period."),
                       (Pi(0, 2 * p), "One period runs from a high point to the next high point."), (Pi(0, Fraction(3 * p, 2)), "That is the width of the part of the graph shown."),
                       (Pi(0, Fraction(p, 4)), "That is one quarter of a period: the distance from the midline to the next high or low point."),
                       (Pi(0, Fraction(3 * p, 4)), "That is three quarters of a period: from a point on the midline to the second turning point after it, for example.")],
                      sub="sinusoidal", tags=["trig", "sinusoid", "period"],
                      why=f"One full cycle, for example from one high point to the next, has width {_pi(p)}.")
    if rng.random() < 0.5:
        forms = [f"{A if A > 1 else ''}cos({{}})", f"{A if A > 1 else ''}sin({{}})", f"−{A if A > 1 else ''}cos({{}})", f"−{A if A > 1 else ''}sin({{}})"]
        tail = f" {sg(D)}" if D else ""
        eq = lambda i, Bv: f"f(x) = {forms[i].format(_bx(Bv))}{tail}"
        wrongB = {Fraction(2): Fraction(1, 2), Fraction(1): Fraction(2), Fraction(1, 2): Fraction(2)}[B]
        wrong = [(eq(i, B), "Check the value at x = 0 and whether the graph first rises or falls.") for i in range(4) if i != q]
        wrong.append((eq(q, wrongB), f"The period is 2π divided by the coefficient of x, and the graph's period is {_pi(p)}."))
        rng.shuffle(wrong)
        return ask(rng, fig, intro + "Which equation defines f?", eq(q, B), wrong, sub="sinusoidal", tags=["trig", "sinusoid", "equation"], est=120,
                   why=f"Amplitude {A}, midline y = {n_(D)}, period {_pi(p)} (so the coefficient of x is 2π/{_pi(p)} = {n_(B)}). At x = 0 the graph is "
                       f"{'at its maximum' if q == 0 else 'on the midline, rising' if q == 1 else 'at its minimum' if q == 2 else 'on the midline, falling'}"
                       f", which fits {eq(q, B)}.")
    shift = Fraction(p * q, 4) if q else Fraction(p)
    lead = f"{A if A > 1 else ''}cos"
    inner = {Fraction(2): "2(x − c)", Fraction(1): "x − c", Fraction(1, 2): "(x − c)/2"}[B]
    return asknum(rng, fig, intro + f"It can be written as f(x) = {lead}({inner}){' ' + sg(D) if D else ''}, where c is the least positive number "
                                    f"for which this is true. What is c?", Pi(0, shift),
                  [(Pi(0, Fraction(p * i, 4)), f"At x = {_pi(Fraction(p * i, 4))} the graph is {'at a high point too, but not at the first one' if (Fraction(p * i, 4) - shift) % p == 0 else 'at a low point' if (Fraction(p * i, 4) - shift) % p == Fraction(p) / 2 else 'on its midline'}. A cosine starts at a high point.") for i in range(1, 7)
                   if Fraction(p * i, 4) != shift],
                  sub="sinusoidal", tags=["trig", "sinusoid", "phase-shift"], est=120,
                  why=f"A cosine graph has a maximum where its angle is 0, so c is the x-value of a high point. The first high point with x > 0 "
                      f"is at x = {_pi(shift)}.")


# --------------------------------------------------------------------------- Unit 3: polar graphs

def _same_reach(rng, cu):
    """One curve of each other kind that reaches about as far from the pole."""
    reach = cu.rmax
    fn = rng.choice(["cos", "sin"])
    makers = {"circle0": lambda: PolarCurve("circle0", reach), "circle": lambda: PolarCurve("circle", reach, fn=fn, sign=1),
              "rose": lambda: PolarCurve("rose", reach, n=rng.choice([2, 3]), fn=fn),
              "limacon": lambda: PolarCurve("limacon", *rng.choice([(a, reach - a) for a in range(1, reach)]), fn=fn, sign=1)}
    return [makers[k]() for k in makers if k != cu.kind and (k != "limacon" or reach >= 2)]


@retrying
def pg_polar(rng, d):
    """Polar graphs: the kind of equation, its numbers, and where the point moves away from the pole."""
    if d == "easy":
        cu = polar_family(rng, ("circle", "rose", "limacon", "circle0"))
        if cu.rmax > 6:
            raise Degenerate("too large")
        notes = {"circle0": "That is a circle centered at the pole.", "circle": "That is a circle that passes through the pole.",
                 "rose": "That is a rose curve, with petals that meet at the pole.", "limacon": "That is a limaçon: a single closed curve around or through the pole."}
        return ask(rng, polar_plot([cu], alt=cu.words() + "."), "Which of these polar equations has the graph shown?", cu.text,
                   [(o.text, notes[o.kind]) for o in _same_reach(rng, cu)], sub="polar_graphs", tags=["polar", "graphs"],
                   why=f"{cu.words()}. {notes[cu.kind].replace('That is', 'The graph is')} Its equation is {cu.text}.")
    if d == "medium":
        cu = polar_family(rng)
        wrong = polar_rivals(rng, cu)
        rng.shuffle(wrong)
        return ask(rng, polar_plot([cu], alt=cu.words() + "."), "The graph of a polar function r = f(θ) is shown. Which equation defines f?",
                   cu.text, wrong, sub="polar_graphs", tags=["polar", "graphs"], est=100,
                   why=f"{cu.words()}. That matches {cu.text}.")
    cu = polar_family(rng)
    if cu.kind == "limacon" and cu.a < cu.b:
        raise Degenerate("inner loop")
    if cu.kind == "circle" and cu.sign < 0:
        raise Degenerate("negative r")
    step = Fraction(1, 2 * cu.n) if cu.kind == "rose" else Fraction(1, 2)
    total = Fraction(cu.period)
    pieces = [(i * step, (i + 1) * step) for i in range(int(total / step))]
    pieces += [(a, b + step) for a, b in pieces if b + step <= total]

    def trend(a, b):
        vals = [abs(cu.r(float(a + (b - a) * Fraction(i, 60)) * math.pi)) for i in range(61)]
        ups = [v2 - v1 for v1, v2 in zip(vals, vals[1:])]
        return "away" if all(u > 1e-9 for u in ups) else "toward" if all(u < -1e-9 for u in ups) else "both"
    want = rng.choice(["away", "toward"])
    good = [iv for iv in pieces if trend(*iv) == want]
    bad = [iv for iv in pieces if trend(*iv) != want]
    if not good or len(bad) < 3:
        raise Degenerate("intervals")
    right = rng.choice(good)
    rng.shuffle(bad)
    bad.sort(key=lambda iv: trend(*iv) == "both")
    iv = lambda a, b: f"{_pi(a)} < θ < {_pi(b)}"
    words = {"away": "away from the pole", "toward": "toward the pole", "both": "toward the pole for part of the interval and away from it for the rest"}
    return ask(rng, polar_plot([cu], alt=cu.words() + "."),
               f"The graph of the polar function r = f(θ), where f(θ) = {cu.expr}, is shown for 0 ≤ θ ≤ {_pi(total)}. As θ increases, on which of these "
               f"intervals is the point on the graph moving {words[want]} throughout?", iv(*right),
               [(iv(a, b), f"On that interval the point moves {words[trend(a, b)]}.") for a, b in bad[:2] + bad[-2:]],
               sub="polar_graphs", tags=["polar", "rates"], est=120,
               why=f"The distance from the pole is |r|. On {iv(*right)}, |r| goes from {n_(round(abs(cu.r(float(right[0]) * math.pi)), 2))} to "
                   f"{n_(round(abs(cu.r(float(right[1]) * math.pi)), 2))} without turning back, so the point moves {words[want]}.")


# --------------------------------------------------------------------------- Unit 2: is the model a good one

@retrying
def pg_model_fit(rng, d):
    """A scatterplot with a line of fit, and a residual plot: residuals and what they show."""
    xs = list(range(1, 9))
    if d == "medium":
        curved = rng.random() < 0.6
        if curved:
            flip, mid = rng.choice([1, -1]), rng.choice([4, 4.5, 5])
            res = [flip * round(2 * (0.22 * (x - mid) ** 2 - 1.2)) / 2 for x in xs]
            for j in rng.sample(range(8), 2):
                res[j] += rng.choice([0.5, -0.5])
            if any(abs(v) > 3 for v in res):
                raise Degenerate("off the grid")
        else:
            res = rng.sample([-2, -1.5, -1, -0.5, 0.5, 1, 1.5, 2], 8)
            changes = sum(1 for a, b in zip(res, res[1:]) if a * b < 0)
            bend = sum((x - 4.5) ** 2 * r for x, r in zip(xs, res))
            tilt = sum((x - 4.5) * r for x, r in zip(xs, res))
            if changes < 4 or abs(bend) > 8 or abs(tilt) > 8:
                raise Degenerate("not patternless")
        pts = list(zip(xs, res))
        fig = G.scatter_plot("Residuals of a linear model", "x", "Residual", axes(0, 9), axes(-3, 3), pts,
                             hlines=[{"y": 0}],
                             alt=plain("Residual plot with points " + ", ".join(pt(p) for p in pts) + " and a dashed line at residual 0. "
                                       + axis_words(axes(0, 9), axes(-3, 3), "x", "residual")))
        # Three right answers (no pattern, and a curve either way up), so that the answer is not one of two.
        # Each statement has a shorter and a longer wording, so that length says nothing about which is right.
        tail = lambda words: words if rng.random() < 0.5 else ""
        opts = {"yes": "Yes: the residuals fall above and below 0 with no pattern from left to right" + tail(", as a suitable model leaves them"),
                "cup": "No: the residuals are positive at both ends and negative in the middle" + tail(", so the data curve away from the line"),
                "cap": "No: the residuals are negative at both ends and positive in the middle" + tail(", so the data curve away from the line"),
                "sum": "Yes: the residuals add up to about 0" + tail(", which is all that a good linear model needs") + (", so the line fits" if rng.random() < 0.5 else ""),
                "neg": "No: some of the residuals are negative, so the line sits too high" + tail(" for these data and should be lowered")}
        notes = {"yes": "Look again: the residuals at the two ends have one sign and those in the middle the other, a clear pattern.",
                 "cup": "It is the other way around: these are negative at both ends and positive in the middle." if curved else "The signs change again and again from left to right. The ends and the middle do not differ.",
                 "cap": "It is the other way around: these are positive at both ends and negative in the middle." if curved else "The signs change again and again from left to right. The ends and the middle do not differ.",
                 "sum": "Residuals of a least-squares line always add up to about 0; what matters is whether they show a pattern.",
                 "neg": "Any line of fit has points above it and below it, so some residuals are always negative."}
        right = ("cup" if flip > 0 else "cap") if curved else "yes"
        return ask(rng, fig, "A linear model was fitted to a set of data, and the residuals are plotted against x. Is a linear model appropriate "
                             "for these data?", opts[right], [(opts[o], notes[o]) for o in rng.sample(sorted(opts), 5) if o != right],
                   sub="model_validation", tags=["models", "residuals"], est=100,
                   why=("The residuals are " + ("positive at both ends and negative in the middle" if flip > 0 else
                                               "negative at both ends and positive in the middle") + ": a curved pattern, which means "
                        "the data bend away from the line and a linear model is not appropriate.") if curved else
                       "The residuals fall above and below 0 with no pattern, which is what a suitable model leaves behind.")
    m_ = rng.choice([1, -1])
    c = rng.randint(1, 3) if m_ > 0 else rng.randint(11, 13)
    line = lambda x: m_ * x + c
    res = [rng.choice([-2, -1, -1, 0, 1, 1, 2]) for _ in xs]
    if sum(res) not in (-1, 0, 1) or res.count(0) > 2 or len(set(res)) < 4:
        raise Degenerate("residuals")
    pts = [(x, line(x) + r) for x, r in zip(xs, res)]
    xr, yr = axes(0, 9), axes(0, 16, 2) if False else axes(0, 15)
    fig = G.scatter_plot("Data and a line of fit", "x", "y", xr, yr, pts, fit=("", [(0, line(0)), (9, line(9))]),
                         alt=plain("Scatterplot of the points " + ", ".join(pt(p) for p in pts) + f", with a line of fit through {pt((0, line(0)))} "
                                   f"and {pt((9, line(9)))}. " + axis_words(xr, yr)))
    i = rng.choice([j for j, r in enumerate(res) if r != 0])
    x, r = xs[i], res[i]
    actual, pred = line(x) + r, line(x)
    intro = "The scatterplot shows a set of data and a line of fit. "
    if d == "easy":
        return asknum(rng, fig, intro + f"What is the residual for the data point at x = {x}?", r,
                      [(-r, "A residual is the actual value minus the predicted value, in that order."), (actual, "That is the actual value. Subtract the value the line predicts."),
                       (pred, "That is the value the line predicts. Subtract it from the actual value."), (r + 1, f"The data point is at height {actual} and the line at height {pred}."),
                       *[(r + j, f"The data point is at height {actual} and the line at height {pred}.") for j in (-1, 2, -2, 3, -3, -4)]],
                      sub="model_validation", tags=["models", "residuals"],
                      why=f"At x = {x} the data point is at height {actual} and the line is at height {pred}. Residual = actual − predicted = "
                          f"{actual} − {pred} = {n_(r)}.")
    say = lambda over, size: f"The line {'over' if over else 'under'}estimates the actual value by {size}"
    size = abs(r)
    other = size + 1 if size == 1 else size - 1
    return ask(rng, fig, intro + f"For the data point at x = {x}, how does the value predicted by the line compare with the actual value?",
               say(r < 0, size),
               [(say(r > 0, size), "A point below the line means the line's prediction is too high: an overestimate. A point above it means an underestimate."),
                (say(r < 0, other), f"The line is at height {pred} and the data point at height {actual}."), (say(r > 0, other), f"The line is at height {pred} and the data point at height {actual}, so the prediction is too {'high' if r < 0 else 'low'}.")],
               sub="model_validation", tags=["models", "residuals", "prediction"], est=100,
               why=f"At x = {x} the line predicts {pred} and the actual value is {actual}. The prediction is {size} too "
                   f"{'high' if r < 0 else 'low'}: the line {'over' if r < 0 else 'under'}estimates.")


# --------------------------------------------------------------------------- Unit 2: semi-log plots

_POWERS = ["1", "10", "100", "1,000", "10,000", "100,000", "1,000,000", "10,000,000", "100,000,000"]
# (log₁₀ y at x = 0, how far log₁₀ y moves for each 1 in x, the last x shown)
_SEMILOG = [(0, Fraction(1), 4), (0, Fraction(1, 2), 8), (1, Fraction(1, 2), 6), (2, Fraction(1, 2), 4), (0, Fraction(1, 3), 9),
            (1, Fraction(1, 3), 9), (4, Fraction(-1), 4), (4, Fraction(-1, 2), 8), (3, Fraction(-1, 2), 6), (4, Fraction(-1, 3), 9),
            (3, Fraction(-1, 3), 9), (1, Fraction(1), 3), (3, Fraction(-1), 3)]
_MEASURED = ["the number of bacteria in a culture", "the value of an investment, in dollars", "the number of visits to a website",
             "the mass of a radioactive sample, in milligrams", "the number of trees infected by a blight",
             "the brightness of a cooling ember, in arbitrary units"]


@retrying
def pg_semilog(rng, d):
    """A semi-log plot of exponential data: read a value; describe the model; carry the line beyond the graph."""
    c, s, top = rng.choice(_SEMILOG)
    rising = s > 0
    k = s.denominator                                      # y changes tenfold for every k units of x
    what = rng.choice([w for w in _MEASURED if ("radioactive" in w or "cooling" in w) != rising])
    pts = [(x, float(c + s * x)) for x in range(top + 1)]
    on_grid = [x for x in range(top + 1) if x % k == 0]
    alt = ("Points on a straight line: " + ", ".join(f"y = {_POWERS[int(c + s * x)]} at x = {x}" for x in on_grid)
           + f". The vertical scale is logarithmic: its grid lines are at 1, 10, 100, 1,000 and 10,000. Horizontal axis: x, 0 to {top}.")
    fig = G.graph("A semi-log plot", "x", "y", axes(0, top), G.axis(0, 4, ticks=[(i, _POWERS[i]) for i in range(5)]),
                  lines=[G.line("", [pts[0], pts[-1]], color="ink", label_at="none")],
                  points=[G.point(x, y, color="accent") for x, y in pts], alt=plain(alt))
    intro = (f"The semi-log plot shows {what}, y, against time x. The vertical scale is logarithmic, and the points lie on a straight line. ")
    start, factor = _POWERS[c], "multiplied" if rising else "divided"
    if d == "easy":
        x = rng.choice(on_grid)
        e = int(c + s * x)
        wrong = [(_POWERS[j], next((f"That is the value of y at x = {t}." for t in on_grid if int(c + s * t) == j), f"The point at x = {x} is on another grid line, the one for {_POWERS[e]}.")) for j in range(5) if j != e]
        linear = round(10000 * (e / 4)) if e not in (0, 4) else None                 # reading the scale as if it were evenly spaced
        if linear:
            wrong.insert(1, (f"{linear:,}", "The scale is not evenly spaced: each grid line is ten times the one below it."))
        return ask(rng, fig, intro + f"What is the value of y when x = {x}?", _POWERS[e], wrong, sub="semi_log",
                   tags=["exponential", "semi-log", "reading"], why=f"At x = {x} the point is on the grid line for {_POWERS[e]}.")
    say = lambda a, verb, by, every: f"y starts at {a} and is {verb} by {by} each time x increases by {every}"
    if d == "medium":
        other = "divided" if rising else "multiplied"
        wrong = [(say(start, factor, 10, k + 1 if k < 3 else 1), f"Count how far x moves between one grid line of the vertical scale and the next: {k}."),
                 (say(start, other, 10, k), f"The line {'rises' if rising else 'falls'} from left to right, so y is {factor}."),
                 (say(c if c else 1, factor, 10, k), f"The line meets the vertical axis at the grid line for {start}; {c} is its logarithm.") if c > 1 else
                 (say(_POWERS[c + 1], factor, 10, k), f"Read where the line meets the vertical axis: at {start}."),
                 (f"y starts at {start} and {'rises' if rising else 'falls'} by 10 each time x increases by {k}",
                  "On a logarithmic scale, equal steps up mean equal factors, not equal amounts."),
                 (say(start, factor, 2, k), "Each grid line of the vertical scale is 10 times the one below it, not 2 times."),
                 (say(start, factor, 10 * k if k > 1 else 100, 1), f"y changes tenfold over {k} unit{'s' if k > 1 else ''} of x.")]
        return ask(rng, fig, intro + "Which statement describes how y depends on x?", say(start, factor, 10, k), wrong, sub="semi_log",
                   tags=["exponential", "semi-log", "model"], est=110,
                   why=f"The line meets the vertical axis at {start}. It {'rises' if rising else 'falls'} from one grid line to the next "
                       f"each time x increases by {k}, and each grid line is 10 times the one below: y is {factor} by 10 every {k} "
                       f"unit{'s' if k > 1 else ''}. A straight line on a semi-log plot always means an exponential model.")
    target = rng.choice([5, 6, 7, 8]) if rising else rng.choice([-1, -2, -3])
    x = (target - c) / s
    if x.denominator != 1 or x <= top:
        raise Degenerate("not beyond the graph")
    goal = _POWERS[target] if target >= 0 else {-1: "0.1", -2: "0.01", -3: "0.001"}[target]
    steps = abs(target - (4 if rising else 0))
    wrong = [(x - k, "Count one more tenfold step."), (x + k, "That is one tenfold step too many."), (abs(target - c), f"Each tenfold step takes {k} units of x, not 1.") if k > 1 else
             (x + 2, "Count the tenfold steps from the last grid line."), (x * 2, "Count the tenfold steps from the start, each of them the same width."),
             (Fraction(top) + steps, f"Each tenfold step takes {k} units of x.") if k > 1 else (x - 2, "Count the tenfold steps from the last grid line."),
             (x - 2 * k, "Count the tenfold steps again."), (x + 2 * k, "Count the tenfold steps again."), (Fraction(top), "That is the end of the graph; the line must be carried further.")]
    return asknum(rng, fig, intro + f"If the pattern continues beyond the graph, at what value of x does y equal {goal}?", x,
                  [(v, note) for v, note in wrong if v > 0], sub="semi_log", tags=["exponential", "semi-log", "extrapolation"], est=120,
                  why=f"y is {factor} by 10 each time x increases by {k}. From y = {start} at x = 0 to y = {goal} takes "
                      f"{abs(target - c)} tenfold step{'s' if abs(target - c) > 1 else ''}, so x = {abs(target - c)} × {k} = {n_(x)}.")


# --------------------------------------------------------------------------- Unit 3: the tangent function

def _tan_text(A, B, D):
    lead = {1: "", -1: "−"}.get(A, n_(A))
    inner = {Fraction(2): "2x", Fraction(1): "x", Fraction(1, 2): "x/2"}[B]
    return f"{lead}tan({inner})" + (f" {sg(D)}" if D else "")


@retrying
def pg_tangent(rng, d):
    """A tangent graph with its asymptotes: the period; the equation; where a value recurs."""
    B = rng.choice([Fraction(1, 2), Fraction(1), Fraction(2)])
    A, D = rng.choice([1, 1, 2, -1, -2]), rng.choice([0, 0, 1, -1])
    p = 1 / B                                                 # the period is pπ
    P = float(p) * math.pi
    f = lambda x: D + A * math.tan(float(B) * x) if abs(math.cos(float(B) * x)) > 1e-9 else None
    # Three quarters of a period each way: seven labels fit under the axis, where nine ran into each other.
    ticks = [(i * P / 4, _pi(p * Fraction(i, 4)) if i else "0") for i in range(-3, 4)]
    edge = math.ceil(750 * P) / 1000                          # points are rounded to three places: keep them inside the axis
    xa, yr = G.axis(-edge, edge, ticks=ticks), axes(-5, 5)
    mark = (P / 4, D + A)
    alt = (f"Tangent-shaped curve through (0, {n_(D)}) and ({_pi(p / 4)}, {n_(D + A)}), {'rising' if A > 0 else 'falling'} from left to right "
           f"in each branch, with dashed vertical asymptotes at x = −{_pi(p / 2)} and x = {_pi(p / 2)}. The point ({_pi(p / 4)}, {n_(D + A)}) is marked. "
           f"Horizontal axis: x, −{_pi(p * Fraction(3, 4))} to {_pi(p * Fraction(3, 4))}, marked every {_pi(p / 4)}. Vertical axis: y, −5 to 5.")
    fig = G.graph("Graph of f", "x", "y", xa, yr, lines=[G.fn("", f, -0.75 * P, 0.75 * P, n=96, color="accent", label_at="none")],
                  vlines=[{"x": -P / 2, "label": ""}, {"x": P / 2, "label": ""}], points=[G.point(mark[0], mark[1], color="ink")], alt=plain(alt))
    intro = "The graph of f, a transformation of the tangent function, is shown with its vertical asymptotes dashed. "
    if d == "easy":
        return asknum(rng, fig, intro + "What is the period of f?", Pi(0, p),
                      [(Pi(0, 2 * p), "The tangent function repeats once between each pair of neighboring asymptotes, not once every two."),
                       (Pi(0, p / 2), "That is the distance from a zero of the basic shape to the next asymptote: half a period."),
                       (Pi(0, p / 4), f"One period runs from the asymptote at x = −{_pi(p / 2)} to the one at x = {_pi(p / 2)}."), (Pi(0, 4 * p), f"One period runs from the asymptote at x = −{_pi(p / 2)} to the one at x = {_pi(p / 2)}."),
                       (Pi(0, p * Fraction(3, 2)), "That is the width of the part of the graph shown.")],
                      sub="tangent_function", tags=["trig", "tangent", "period", "graph"],
                      why=f"Neighboring asymptotes are at x = −{_pi(p / 2)} and x = {_pi(p / 2)}, a distance of {_pi(p)} apart: one period.")
    if d == "medium":
        eq = lambda a, b, dd: f"f(x) = {_tan_text(a, b, dd)}"
        otherB = [b for b in (Fraction(1, 2), Fraction(1), Fraction(2)) if b != B]
        wrong = [(eq(A, otherB[0], D), f"The period is π divided by the coefficient of x, and the graph's period is {_pi(p)}."),
                 (eq(A, otherB[1], D), f"The period is π divided by the coefficient of x, and the graph's period is {_pi(p)}."),
                 (eq(-A, B, D), f"Check whether each branch rises or falls from left to right."),
                 (eq(A, B, D + 1 if D < 1 else D - 1), f"The graph passes through (0, {n_(D)})."),
                 (eq(2 * A if abs(A) == 1 else A // 2, B, D), f"A quarter of a period to the right of the center, the graph is {abs(A)} above or below it.")]
        return ask(rng, fig, intro + "Which equation defines f?", eq(A, B, D), wrong, sub="tangent_function",
                   tags=["trig", "tangent", "equation", "graph"], est=120,
                   why=f"The period is {_pi(p)}, so the coefficient of x is π ÷ {_pi(p)} = {n_(B)}. The center of the middle branch is (0, {n_(D)}), "
                       f"and the marked point ({_pi(p / 4)}, {n_(D + A)}) is {abs(A)} {'above' if A > 0 else 'below'} it, which fits {eq(A, B, D)}.")
    j = rng.choice([1, 2, 3, -2, -3])                        # −1 would land inside the part of the graph shown
    x = p * Fraction(1, 4) + j * p
    wrong = [(p * Fraction(1, 4) + (2 * j + 1) * p / 2, "Half a period away the function has a different value; it repeats only after a whole period."),
             (-p * Fraction(1, 4) + j * p, "That is the mirror-image point, where the offset from the center has the other sign."),
             (p * Fraction(1, 4) + (2 * j - 1) * p / 2, "Half a period away the function has a different value."),
             (-p * Fraction(1, 4) + (j + 1) * p, "That is the mirror-image point, where the offset from the center has the other sign."),
             (p * Fraction(1, 2) + j * p, "That is an asymptote: f is not defined there."),
             (j * p, "At whole periods from 0 the function equals its value at 0.")]
    return asknum(rng, fig, intro + f"The marked point shows that f({_pi(p / 4)}) = {n_(D + A)}. At which of these values of x, outside the "
                                    f"part shown, does f also equal {n_(D + A)}?", Pi(0, x),
                  [(Pi(0, v), note) for v, note in wrong if v != x], sub="tangent_function", tags=["trig", "tangent", "periodicity", "graph"], est=120,
                  why=f"The period is {_pi(p)}, so f takes the same value at {_pi(p / 4)} plus any whole number of periods: "
                      f"{_pi(p / 4)} {'+' if j > 0 else '−'} {abs(j) if abs(j) > 1 else ''}{'·' if abs(j) > 1 else ''}{_pi(p)} = {_pi(x)}.")


GRAPH_FAMILIES = [pg_avg_rate, pg_piecewise, pg_poly_zeros, pg_transform, pg_rational_asym, pg_rational_holes, pg_exp_log,
                  pg_model_fit, pg_sinusoid, pg_polar, pg_semilog, pg_tangent]
