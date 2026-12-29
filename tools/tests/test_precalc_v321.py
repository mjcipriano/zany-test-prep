"""AP Precalculus: every computed question type worked out again from what the student sees.

For each family a judge reads the prompt, the table or the figure's description and decides for every option whether it is
true. The test asks for exactly one true option, the key. Nothing here uses the generators' own answers: formulas are parsed
and evaluated (test_hard_calc.Expr), sets of numbers are compared point by point, extrema and solutions are found numerically.
The graph-reading families (pg_) have such a test in test_math_graphs.py, the hard tasks in test_hard_calc.py and the
sequences in test_precalc_sequences.py.

    python3 tools/dev/run_tests.py -j 1 test_precalc_v321
"""
from __future__ import annotations

import math
import random
import re
import unittest
import zlib
from fractions import Fraction as F

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from tools.tests.test_hard_calc import Expr, N, NUM, Q, close, ev, fn, solve

from content_gen import exam_plans, precalc_core, precalc_gen, precalc_sequences, precalc_topics, registry, topics_apprecalc, util
from content_gen.ap_core import retrying

DRAWS = 40
J = {}                                     # family name -> judge(question, tier) -> function of an option
PI = math.pi


def judge(*names):
    def put(f):
        for n in names:
            J[n] = f
        return f
    return put


# ------------------------------------------------------------------ reading options
def number(text):
    """A number as printed, with or without 'x =' and a unit."""
    t = re.sub(r"^[a-z] = ", "", text.strip())
    return N(t)


def same(v, tol=1e-6):
    def ok(o):
        try:
            return abs(number(o) - v) < tol * max(1, abs(v))
        except (ValueError, ZeroDivisionError, KeyError, TypeError):
            return False
    return ok


def formula(text):
    """'g(x) = 3·2ˣ' or '3·2ˣ' -> a function of its variable."""
    head, _, body = text.partition(" = ")
    if not body:
        head, body = "f(x)", text
    var = re.search(r"\((\w)\)", head)
    var = var.group(1) if var else "x"
    for up, v in (("ᵗ", "t"), ("ᵈ", "d"), ("ʸ", "y"), ("ᵐ", "m"), ("ʰ", "h")):
        body = body.replace(up, f"^({v})")
    e = Expr(body.replace("ˣ", "^(x)"))
    return lambda x: e(**{var: x, "θ": x, "x": x})


def value(f, x):
    try:
        y = f(x)
        return y if isinstance(y, (int, float)) and math.isfinite(y) else None
    except (ValueError, ZeroDivisionError, OverflowError):
        return None


def equal(f, points, tol=1e-7):
    """Options that are formulas equal to f at all the points; undefined values must agree as well."""
    def ok(o):
        g = formula(o)
        for x in points:
            u, v = value(f, x), value(g, x)
            if (u is None) != (v is None) or u is not None and abs(u - v) > tol * max(1, abs(u)):
                return False
        return True
    return ok


SPREAD = [-3.7, -2.2, -1.3, -0.6, 0.37, 0.9, 1.6, 2.8, 4.1, 5.3]
OPS = {"<": lambda a, b: a < b - 1e-9, "≤": lambda a, b: a <= b + 1e-9, ">": lambda a, b: a > b + 1e-9, "≥": lambda a, b: a >= b - 1e-9}


def members(text):
    """'x < −2 or 1 ≤ x < 5' -> a test for membership."""
    if text.startswith("All real numbers"):
        return lambda x: True
    parts = []
    for piece in re.split(r" or ", text.replace(" only", "").split(", x a ")[0].split(", n a ")[0]):
        toks = re.split(r"\s*([<≤>≥])\s*", piece.strip())
        parts.append([(N(a) if not re.fullmatch(r"[a-zA-Zθ]", a) else None, op, N(b) if not re.fullmatch(r"[a-zA-Zθ]", b) else None) for a, op, b in zip(toks[::2], toks[1::2], toks[2::2])])
    return lambda x: any(all(OPS[op](x if a is None else a, x if b is None else b) for a, op, b in p) for p in parts)


def holds(truth, points):
    """Options that are sets of numbers: the right one agrees with ``truth`` at every point."""
    return lambda o: all(members(o)(x) == bool(truth(x)) for x in points)


def grid(lo, hi, n=400, extra=()):
    """Points off the usual corners, and the corners themselves."""
    return [lo + (hi - lo) * (i + 0.37) / n for i in range(n)] + list(extra)


def listed(text):
    """'x = −3, x = 0 and x = 5' or '−3, 0 and 5' -> the numbers."""
    t = re.sub(r"\bx = ", "", text.replace(" only", ""))
    return sorted(N(v) for v in re.split(r", | and ", t) if v)


def table(q):
    return q.table["rows"]


class P(Q):
    """A question whose table may hold words."""

    def __init__(self, body):
        self.p = body["prompt"]
        self.o = [c["text"] for c in body["choices"]]
        self.key = next(c["text"] for c in body["choices"] if c["id"] == body["correct_choice"])
        s = body.get("stimulus") or {}
        self.table = s.get("table")
        self.fig = s.get("figure")

    def nums(self):
        return [[N(c) for c in r] for r in self.table["rows"]]

    def xy(self):
        """A table with the inputs in the first row or in the first column."""
        if len(self.table["rows"]) == 1 and len(self.table["headers"]) > 2:
            return [N(v.replace("x = ", "")) for v in self.table["headers"][1:]], [N(v) for v in self.table["rows"][0][1:]]
        rows = self.nums()
        return [r[0] for r in rows], [r[1] for r in rows]

    def f(self, name="f", var="x"):
        """The formula printed after 'f(x) = ', up to the end of the clause."""
        hit = re.search(rf"\b{name}\({var}\) = (.+?)(?=\?|\. |\.$| and |, | for | on the | is | written| below| has | in the| defined| \w+ approaches| models| have| behave| touch| positive)", self.p + " ")
        assert hit, (name, self.p)
        body = hit.group(1)
        return formula(f"{name}({var}) = {body}")


# ============================================================ polynomials (precalc_core)
def runs(rows, col):
    """The points where the entry of a column changes from one interval to the next."""
    cuts = [N(re.search(rf"({NUM})$", r[0]).group(1)) for r in rows[:-1]]
    return [(c, a[col], b[col]) for c, a, b in zip(cuts, rows, rows[1:]) if a[col] != b[col]]


def extrema(f, lo, hi, n=40001):
    """Sign changes of the slope, from values close together."""
    xs = [lo + (hi - lo) * i / (n - 1) for i in range(n)]
    ys = [f(x) for x in xs]
    out, last = [], 0
    for a, b, x in zip(ys, ys[1:], xs[1:]):
        s = (b > a) - (b < a)
        if s and last and s != last:
            out.append((x, "max" if last > 0 else "min"))
        last = s or last
    return out


@judge("pl_extrema")
def _(q, d):
    if d == "easy":
        want = "increasing" if "maximum" in q.p else "decreasing"
        truth = sorted(c for c, a, b in runs(table(q), 1) if a == want)
        return lambda o: listed(o) == truth
    if d == "medium":
        ys = [N(v) for v in re.findall(rf"p\({NUM}\) = ({NUM})", q.p)]
        up = ys[1] > ys[0] and ys[1] > ys[2]
        best = min(ys) if up else max(ys)
        return lambda o: o == (f"A global {'minimum' if up else 'maximum'} of {precalc_core.m(int(best))}, and no global {'maximum' if up else 'minimum'}")
    f = q.f("p")
    return same(len(extrema(f, -9, 9)))


@judge("pl_inflection")
def _(q, d):
    if d == "easy":
        (_, a, b), (_, r, s) = table(q)
        truth = "A point of inflection" if r != s else "A local maximum" if a == "increasing" else "A local minimum"
        assert (r != s) != (a != b)
        return lambda o: o == truth
    if d == "medium":
        rows = table(q)
        assert rows[0][1] != rows[0][2] and rows[-1][1] == rows[-1][2]                   # what a polynomial does at its ends
        truth = [c for c, *_ in runs(rows, 2)]
        return lambda o: not o.startswith("None") and listed(o) == truth
    xs, ys = q.xy()
    a = (ys[3] - 3 * ys[2] + 3 * ys[1] - ys[0]) / 6
    b2 = (ys[2] - 2 * ys[1] + ys[0]) / 2 - 3 * a * xs[1]                                 # y = ax³ + b2·x² + …
    x = -b2 / (3 * a)
    return lambda o: (lambda p: p[0] < x < p[1])([N(v) for v in re.findall(rf"x = ({NUM})", o)])


@judge("pl_even_odd")
def _(q, d):
    s = 1 if "even" in q.p else -1
    if d == "easy":
        a, b = q.need(r"through \(#, #\)")
        return lambda o: [N(v) for v in o.strip("()").split(", ")] == [-a, s * b]
    if d == "medium":
        def ok(o):
            f = formula(o)
            return all(abs(f(-x) - s * f(x)) < 1e-9 for x in (0, .7, 1.3, 2.1))
        return ok
    up, cup = " is increasing" in q.p, "concave up" in q.p
    f = lambda x: (1 if up else -1) * ((abs(x)) ** 2 if cup == up else math.sqrt(abs(x)))    # one with this shape for x > 0
    return lambda o: ("is increasing" in o) == (not up if s > 0 else up) and ("concave up" in o) == (cup if s > 0 else not cup) and f(1) != 0


@judge("pl_differences")
def _(q, d):
    if d == "easy":
        k, row = re.search(r"The (\w+) differences of the outputs are (.+?)\. What", q.p).groups()
        n, row = {"first": 1, "second": 2, "third": 3}[k], [N(v) for v in row.split(", ")]
        while len(set(row)) > 1:
            row, n = [b - a for a, b in zip(row, row[1:])], n + 1
        return same(n)
    xs, ys = q.xy()
    rows = [ys]
    while len(set(rows[-1])) > 1 and len(rows[-1]) > 1:
        rows.append([b - a for a, b in zip(rows[-1], rows[-1][1:])])
    if d == "medium":
        assert len(rows[-1]) > 1
        return lambda o: o == {1: "Linear", 2: "Quadratic", 3: "Cubic", 4: "Quartic"}[len(rows) - 1]
    at = N(re.search(rf"What is p\(({NUM})\)", q.p).group(1))                              # Lagrange's formula
    return same(sum(y * math.prod((at - u) / (x - u) for u in xs if u != x) for x, y in zip(xs, ys)))


@judge("pl_division")
def _(q, d):
    if d == "easy":
        f = q.f()
        if "remainder" not in q.p:
            return same(f(q.need(r"What is f\(#\)")[0]))
        g = formula("f(x) = " + re.search(r"divided by (.+?)\?", q.p).group(1))

        def ok(o):
            a, r = re.match(r"Quotient (.+), remainder (.+)", o).groups()
            return all(abs(g(x) * formula("f(x) = " + a)(x) + N(r) - f(x)) < 1e-9 for x in SPREAD)
        return ok
    if d == "medium":
        return equal(formula("f(x) = " + re.search(r"equivalent to (.+?) for", q.p).group(1)), SPREAD)
    f = q.f()
    return lambda o: all(abs(f(x) - formula("f(x) = " + o[4:])(x)) < 0.01 for x in (1e5, -1e5))


def expansion(base, n):
    """The coefficients of (ax + c)ⁿ, by multiplying it out."""
    a, c = base(1) - base(0), base(0)
    out = [1.0]
    for _ in range(n):
        out = [c * u + a * v for u, v in zip(out + [0], [0] + out)]
    return out


@judge("pl_binomial")
def _(q, d):
    up = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")
    if d == "easy":
        row = [int(v) for v in re.search(r"triangle is ([\d, ]+)\.", q.p).group(1).split(", ")]
        if "next row" in q.p:
            i = ["second", "third", "fourth", "fifth", "sixth"].index(re.search(r"the (\w+) number from", q.p).group(1)) + 2
            return same(([0] + row)[i - 1] + (row + [0])[i - 1])
        y = re.search(r"coefficient of .*y([²³⁴⁵⁶]?)\?", q.p).group(1)
        return same(row[int(y.translate(up) or 1)])
    j, base, n = re.search(r"coefficient of x([²³⁴⁵]?) in the expansion of \((.+?)\)([²³⁴⁵])", q.p).groups()
    return same(expansion(formula("f(x) = " + base), int(n.translate(up)))[int(j.translate(up) or 1)])


@judge("pl_zeros")
def _(q, d):
    if d == "easy":
        f = q.f("p")
        truth = [v for v in range(-9, 10) if abs(f(v)) < 1e-9]
        return lambda o: listed(o) == truth
    if d == "medium":
        deg = q.need(r"degree #")[0]
        return same(deg - sum(int(v) for v in re.findall(r"with multiplicity (\d)", q.p)))
    k, a = q.need(r"coefficient #\. Two of its zeros are #")
    b, c = re.search(rf"and ({NUM}) \+ (\d*)i", q.p).groups()
    z = complex(N(b), float(c or 1))
    return same((k * -a * (-z) * (-z.conjugate())).real)


# ============================================================ exponential functions
@judge("xf_points")
def _(q, d):
    pts = [(N(a), N(b)) for a, b in re.findall(rf"f\(({NUM})\) = ({NUM})", q.p)]
    (x0, y0), (x1, y1) = pts
    b = (y1 / y0) ** (1 / (x1 - x0))
    f = lambda x: y0 * b ** (x - x0)
    if d == "hard":
        return same(f(q.need(r"What is f\(#\)")[0]))
    return lambda o: "ˣ" in o and equal(f, SPREAD)(o)


@judge("xf_linear_or_exponential")
def _(q, d):
    if d == "easy":
        a, k, c = q.need(r"f\(0\) = #\. Each time x increases by #, f\(x\) (?:is multiplied|increases) by #")
        return equal((lambda x: a * c ** (x / k)) if "multiplied" in q.p else (lambda x: a + c * x / k), SPREAD)
    if d == "medium":
        p, u, r, v, t = q.need(r"f\(#\) = # and f\(#\) = #\. What is f\(#\) if")
        lin, ex = u + (v - u) * (t - p) / (r - p), u * (v / u) ** ((t - p) / (r - p))
        return lambda o: all(close(x, y) for x, y in zip([N(w) for w in re.findall(NUM, o)], (lin, ex)))
    u, p, v, r = q.need(r"same value # at x = # and the same value # at x = #")
    t = (p + r) / 2
    assert f"L({t:g})" in q.p
    return same((u + v) / 2 - u * (v / u) ** ((t - p) / (r - p)))


@judge("xf_features")
def _(q, d):
    f = q.f() if d != "medium" else formula("f(x) = " + re.search(r"f\(x\) = (.+)\?", q.p).group(1))
    if d == "easy":
        return lambda o: ("increasing" in o) == (f(2) > f(1)) and abs(f(-60 if "−∞" in o else 60)) < 1e-3
    if d == "medium":
        return lambda o: o.startswith("Increasing") == (f(2) > f(1)) and ("concave up" in o) == (f(0) + f(2) > 2 * f(1))

    def ok(o):
        lim, e, way, e2 = re.match(r"f\(x\) approaches (\S+) as x approaches (−?∞), and (increases|decreases) without bound as x approaches (−?∞)", o).groups()
        far = lambda s: f(-200.0 if s == "−∞" else 200.0)
        return abs(far(e) - N(lim)) < 1e-3 and (far(e2) > 1e6 if way == "increases" else far(e2) < -1e6)
    return ok


@judge("xf_rewrite")
def _(q, d):
    return equal(formula("f(x) = " + re.search(r"f\(x\) = (.+?) (?:for all|can be written)", q.p).group(1)), SPREAD)


@judge("xf_units")
def _(q, d):
    if d == "easy":
        g, k = q.need(r"\(#\)ᵗ.*any # ")
        return same(g ** k)
    if d == "medium":
        f = formula(re.search(r"(\w\(t\) = [^,]+), where", q.p).group(1))
        big, small = re.search(r"measured in (\w+)\..*gives it \w (\w+) after", q.p).groups()
        n = {("hours", "minutes"): 60, ("weeks", "days"): 7, ("years", "months"): 12, ("days", "hours"): 24}[big, small]
        return equal(lambda x: f(x / n), [1.0, 2.5, 7, 30])
    A = N(re.search(r"starts at (\d+)", q.p).group(1))
    b = 2 if "doubles" in q.p else 3 if "triples" in q.p else N(re.search(r"multiplied by (\d)", q.p).group(1))
    p, unit = re.search(r"every (\d+) (hours|months)", q.p).groups()
    n = {"hours": 24, "months": 12}[unit] / int(p)
    return equal(lambda x: A * b ** (n * x), [0.5, 1.0, 2, 3.5])


@judge("xf_shifted")
def _(q, d):
    if d == "easy":
        hot, room = q.need(r"at #°C is left in a room at #°C")
        r = q.need(r"multiplied by #\.")[0]
        return equal(lambda t: room + (hot - room) * r ** t, [0, 1, 2.5, 10, 60])
    xs, ys = q.xy()
    if d == "medium":
        def ok(o):
            w = [y - N(o) for y in ys]
            return 0 not in w and len({round(b / a, 9) for a, b in zip(w, w[1:])}) == 1
        return ok
    r = (ys[2] - ys[1]) / (ys[1] - ys[0])
    assert close(r, (ys[3] - ys[2]) / (ys[2] - ys[1])) and xs == [0, 1, 2, 3]
    return same(ys[3] + r * (ys[3] - ys[2]))


@judge("xf_natural")
def _(q, d):
    if d == "easy":
        A, k = q.need(r"Q\(t\) = #e\^\(#t\)")
        return lambda o: o == f"It starts at {A:g} and {'increases' if k > 0 else 'decreases'} as t grows."
    if d == "medium":
        return same(formula(re.search(r"(P\(t\) = .+?)\. What", q.p).group(1))(q.need(r"What is P\(#\)")[0]))
    f = formula(re.search(r"(f\(t\) = .+?) is written", q.p).group(1))
    return same(math.log(f(1) / f(0)))


# ============================================================ logarithms
@judge("lx_value")
def _(q, d):
    return same(N(re.search(r"value of (.+)\?", q.p).group(1)))


@judge("lx_estimate")
def _(q, d):
    if d == "easy":
        v = N(re.search(r"integers is (.+)\?", q.p).group(1))
        return lambda o: int(re.search(r"\d+", o).group()) == math.floor(v)
    if d == "medium":
        best = (max if "greatest" in q.p else min)(N(o) for o in q.o)
        return same(best)
    v = math.log10(N(re.search(r"closest to log ([\d.]+)\?", q.p).group(1)))
    return lambda o: abs(N(o) - v) == min(abs(N(w) - v) for w in q.o)


@judge("lx_scale")
def _(q, d):
    if d == "easy":
        b, k = q.need(r"with base #:.*lies # units")
        return same(b ** k)
    if d == "medium":
        a, b = q.need(r"have L = # and L = #")
        return same(10 ** (b - a))
    a, b = q.need(r"between # and #")
    return same(math.sqrt(a * b))


@judge("lx_features")
def _(q, d):
    if d == "medium":
        small = re.search(r"f\(x\) = (\d) log_b x, where b = 1/(\d+)", q.p)
        f = (lambda x: int(small.group(1)) * math.log(x) / math.log(1 / int(small.group(2)))) if small else q.f()
        return lambda o: o.startswith("Increasing") == (f(3) > f(2)) and ("concave up" in o) == (f(2) + f(4) > 2 * f(3))
    f = q.f()
    if d == "easy":
        edge = next(v for v in range(-9, 10) if value(f, v) is None and value(f, v + 1e-6) is not None)
        if "domain" in q.p:
            return holds(lambda x: value(f, x) is not None, grid(-12, 12, extra=range(-12, 13)))
        return same(edge)
    edge = N(re.search(rf"as x approaches ({NUM}) from", q.o[0]).group(1))
    near, far = f(edge + 1e-13), f(1e250)

    def ok(o):
        a, b = re.match(r"f\(x\) (increases|decreases) without bound as .+?, and f\(x\) (.+) as x grows", o).groups()
        return (near > f(edge + 1e-3) > f(edge + 1)) == (a == "increases") and (b.startswith("increases") if far > f(1e3) else b.startswith("decreases"))
    return ok


def dig(s):
    """The number written in subscript digits."""
    return int("".join(str("₀₁₂₃₄₅₆₇₈₉".index(c)) for c in s))


@judge("lx_rewrite")
def _(q, d):
    hit = re.search(r"equal to (.+?) for", q.p)
    if hit:
        e, letters = Expr(hit.group(1)), [v for v in "xyz" if re.search(rf"\b\d*{v}|{v}[²³⁴⁵/)]", hit.group(1))]
        pts = [{"x": a, "y": b, "z": c} for a, b, c in ((1.3, 2.1, .7), (4, .5, 3), (.2, 7, 1.9))]

        def ok(o):
            g = Expr(o)
            for p in pts:
                try:
                    if abs(e(**p) - g(**p)) > 1e-9:
                        return False
                except ValueError:
                    return False
            return bool(letters)
        return ok
    if "graph of g" in q.p:
        B, b = [dig(v) for v in re.findall(r"log([₀-₉]+) x", q.p)]
        k = math.log(5, B) / math.log(5, b)
        return lambda o: "vertical dilation" in o and close(N(o.split("factor of ")[1]), k)
    b, t, B = re.search(r"If log([₀-₉]+) x = (\d+), what is log([₀-₉]+) x", q.p).groups()
    return same(math.log(dig(b) ** int(t), dig(B)))


def roots_of(text):
    """The left side of a printed equation minus the right side."""
    left, right = text.split(" = ")
    a, b = Expr(left.replace("ˣ", "^(x)")), Expr(right.replace("ˣ", "^(x)"))

    def f(x):
        try:
            return a(x=x) - b(x=x)
        except OverflowError:
            return math.inf
        except (ValueError, ZeroDivisionError):
            return None
    return f


@judge("lx_solve")
def _(q, d):
    f = roots_of(re.search(r"solutions? of (.+)\?", q.p).group(1))
    good = lambda x: f(x) is not None and abs(f(x)) < 1e-6 * max(1, abs(f(x + 1e-3) or 1))
    if d != "hard":
        return lambda o: good(number(o))
    # every solution: whole numbers here; look at all of them in a wide range
    truth = [v for v in range(-1200, 1201) if f(v) is not None and abs(f(v)) < 1e-9]
    return lambda o: listed(o) == truth


@judge("lx_inequality")
def _(q, d):
    text_ = re.search(r"solutions of (.+)\?", q.p).group(1)
    a, op, b = re.match(r"(.+) ([<≤>≥]) (.+)", text_).groups()
    fa, fb = Expr(a.replace("ˣ", "^(x)")), Expr(b.replace("ˣ", "^(x)"))

    def at(f, x):
        try:
            return f(x=x)
        except OverflowError:
            return math.inf

    def truth(x):
        try:
            u, v = at(fa, x), at(fb, x)
            size = max(abs(u), abs(v)) or 1                            # 10^(−9) and 10^(−10) are not equal
            return OPS[op](u / size, v / size) if size < math.inf else OPS[op](u, v)
        except ValueError:                                             # a logarithm of 0 or less
            return False
    ends = sorted({number(m_) for o in q.o for m_ in re.findall(NUM, o)})
    pts = [e + s for e in ends for s in (-1e-3, 0, 1e-3)] + [(a_ + b_) / 2 for a_, b_ in zip(ends, ends[1:])] + [ends[0] - 1, ends[-1] + 1]
    return holds(truth, pts)


@judge("lx_model")
def _(q, d):
    if d == "easy":
        c, b, s = q.need(r"f\(1\) = #\. Each time x is multiplied by #, f\(x\) increases by #\.")
        return equal(lambda x: c + s * math.log(x) / math.log(b), [0.3, 1, 2.2, 9, 40])
    if d == "medium":
        rows = q.nums()
        xs, ys = [r[0] for r in rows], [r[1] for r in rows]
        eq = lambda v: len({round(w, 9) for w in v}) == 1
        ratio = lambda v: [b / a for a, b in zip(v, v[1:])]
        diff = lambda v: [b - a for a, b in zip(v, v[1:])]
        log_ = eq(ratio(xs)) and eq(diff(ys))
        assert log_ != (eq(diff(xs)) and eq(ratio(ys)))
        return lambda o: o == ("Logarithmic, because equal factors of x add equal amounts to y" if log_ else "Exponential, because equal steps in x multiply y by equal factors")
    pts = [(N(a), N(b)) for a, b in re.findall(rf"\w\(({NUM})\) = ({NUM})", q.p)]
    x = N(re.search(rf"give for \w\(({NUM})\)", q.p).group(1))
    (x0, y0), (x1, y1) = pts[-2:]
    return same(y0 + (y1 - y0) * math.log(x / x0) / math.log(x1 / x0))


# ============================================================ the older families of Unit 1
def slopes(xs, ys):
    return [(b - a) / (q - p) for p, q, a, b in zip(xs, xs[1:], ys, ys[1:])]


@judge("rc_average")
def _(q, d):
    f = q.f()
    a, b = q.need(r"interval \[#, #\]")
    return same((f(b) - f(a)) / (b - a))


@judge("rc_function_type", "pm_model_select")
def _(q, d):
    xs, ys = q.xy()
    first = [b - a for a, b in zip(ys, ys[1:])]
    second = [b - a for a, b in zip(first, first[1:])]
    ratio = [b / a for a, b in zip(ys, ys[1:])] if 0 not in ys[:-1] else [0, 1]
    one = lambda v: len({round(w, 9) for w in v}) == 1
    if "hat is f(5)" in q.p:
        return same(ys[-1] * ratio[0] if one(ratio) else ys[-1] + first[-1] + second[-1])
    if "constant value of the second" in q.p:
        assert one(second)
        return same(second[0])
    if "constant value of the ratios" in q.p:
        assert one(ratio)
        return same(ratio[0])
    kinds = {"Linear": one(first), "Quadratic": one(second) and not one(first), "Exponential": one(ratio) and not one(first)}
    return lambda o: kinds.get(o, False)


@judge("rc_concavity")
def _(q, d):
    ys = q.xy()[1]
    first = [b - a for a, b in zip(ys, ys[1:])]
    up, rise = first == sorted(first), first[0] > 0
    assert len(set(first)) == 4 and (up or first == sorted(first, reverse=True)) and (min(first) > 0 or max(first) < 0)
    if d == "easy":
        return lambda o: o == ("increasing" if up else "decreasing")
    return lambda o: o == f"{'Increasing' if rise else 'Decreasing'} and concave {'up' if up else 'down'}"


@judge("rc_compare")
def _(q, d):
    xs, ys = q.xy()
    rate = dict(zip(zip(xs, xs[1:]), slopes(xs, ys)))
    best = (max if "greatest" in q.p else min)(rate.values())
    return lambda o: rate[tuple(N(v) for v in re.findall(NUM, o))] == best


@judge("rc_context")
def _(q, d):
    if d == "hard":
        r = q.need(r"rate of change of P is # ")[0]
        return lambda o: "on average" in o and N(re.search(NUM, o).group()) == r
    y0, u, t0, y1, t1 = q.need(r"was # .+? at the end of (\w+) # and # .+? at the end of \w+ #")
    assert min(y0, y1) > 0
    r = (y1 - y0) / (t1 - t0)
    return same(r if d == "easy" else y1 + r * (N(re.search(r"at the end of \w+ (\d+)\?", q.p).group(1)) - t1))


def rational(q):
    """f(x) = (top) / (bottom) as printed."""
    return formula("f(x) = " + re.search(r"f\(x\) = (.+?)(?=\?| has a hole| ≤ 0|$)", q.p).group(1))


@judge("rf_asymptote")
def _(q, d):
    f = rational(q)
    if d == "easy":
        return lambda o: value(f, N(o)) is None and abs(f(N(o) + 1e-7)) > 1e5
    spots = [v for v in range(-9, 10) if value(f, v) is None]
    hole = next(v for v in spots if abs(f(v + 1e-7)) < 1e4)
    return same(hole) if d == "medium" else same(f(hole + 1e-7), 1e-4)


@judge("rf_end_behavior")
def _(q, d):
    f = rational(q)
    if d == "easy":
        def ok(o):
            l, r = re.match(r"f\(x\) → (−?∞) as x → −∞ and f\(x\) → (−?∞) as x → ∞", o).groups()
            return (f(-1e4) > 0) == (l == "∞") and (f(1e4) > 0) == (r == "∞")
        return ok
    if d == "medium":
        return lambda o: abs(f(1e8) - N(o)) < 1e-5 and abs(f(-1e8) - N(o)) < 1e-5
    flat = abs(f(1e8) - f(2e8)) < 1e-5
    slope = (f(2e8) - f(1e8)) / 1e8

    def ok(o):
        hit = re.match(r"The line y = (\S+) is a horizontal asymptote", o)
        if hit:
            return flat and abs(f(1e8) - N(hit.group(1))) < 1e-5
        gap = lambda x: f(x) - slope * x
        real = abs(f(-1e7) - f(1e7) + 2e7 * slope) < 1e-2 and abs(gap(3.3) - gap(1e8)) > 1e-6         # it is not the line itself
        return o.startswith("The graph has a slant") and not flat and abs(slope) > 1e-6 and real
    return ok


@judge("rf_zeros")
def _(q, d):
    if d == "easy":
        f = rational(q)
        truth = [v for v in range(-9, 10) if value(f, v) is not None and abs(f(v)) < 1e-9]
        return lambda o: listed(o) == truth
    if d == "medium":
        f = q.f("p")
        return lambda o: abs(f(N(o))) < 1e-9 and f(N(o) - 1e-3) * f(N(o) + 1e-3) > 0
    mult = sum(int(v) for v in re.findall(r"multiplicity (\d)", q.p))
    return same(mult + 2 * int(re.search(r"(\d) pairs? of non-real", q.p).group(1)))


@judge("rf_inequality")
def _(q, d):
    if d == "hard":
        f, op = q.f("p"), ">"
    else:
        a, op = re.search(r"solution of (.+) ([<>≤]) 0", q.p).groups()
        f = formula("f(x) = " + a)
    return holds(lambda x: value(f, x) is not None and OPS[op](f(x), 0), grid(-12, 12, extra=range(-12, 13)))


@judge("rf_domain_intercept")
def _(q, d):
    if d == "easy":
        return same(rational(q)(0))
    if d == "medium":
        f = rational(q)
        truth = [v for v in range(-9, 10) if value(f, v) is None]
        return lambda o: listed(o.replace("All real numbers except ", "")) == truth if "except" in o else not truth
    h, k = q.need(r"asymptotes are x = # and y = #")
    return equal(lambda x: 1 / (x - h) + k, SPREAD)


# ============================================================ composition and inverses, transformations
@judge("fc_compose")
def _(q, d):
    if d == "medium":
        rows = {r[0]: r for r in q.nums()}
        return same(rows[rows[q.need(r"f\(g\(#\)\)")[0]][2]][1])
    f = formula("f(x) = " + re.search(r"If f\(x\) = (.+?) and g", q.p).group(1))
    g = formula("g(x) = " + re.search(r"g\(x\) = (.+?), w", q.p).group(1))
    return same(f(g(q.need(r"f\(g\(#\)\)")[0]))) if d == "easy" else equal(lambda x: f(g(x)), SPREAD)


def undoes(f, points):
    """Options for f⁻¹: f(option(y)) = y wherever the option is defined, and the option undoes f."""
    def ok(o):
        g = formula(o if " = " in o else "f(x) = " + o)
        for x in points:
            y = value(f, x)
            if y is None:
                continue
            back = value(g, y)
            if back is None or abs(back - x) > 1e-6 * max(1, abs(x)):
                return False
        return True
    return ok


@judge("fc_inverse")
def _(q, d):
    f = formula("f(x) = " + re.search(r"If f\(x\) = (.+?), w", q.p).group(1))
    if d == "medium":
        y = q.need(r"f⁻¹\(#\)\?")[0]
        return lambda o: abs(f(N(o)) - y) < 1e-9
    return undoes(f, SPREAD)


@judge("fc_inverse_table")
def _(q, d):
    xs, ys = q.xy()
    back = dict(zip(ys, xs))
    if d == "easy":
        return same(back[q.need(r"f⁻¹\(#\)\?")[0]])
    if d == "medium":
        return same(back[back[q.need(r"f⁻¹\(f⁻¹\(#\)\)")[0]]])
    good = len(set(ys)) == len(ys)
    return lambda o: o == ("Yes, because each output comes from exactly one input." if good else "No, because two different inputs have the same output.")


@judge("fc_exp_log")
def _(q, d):
    if d == "hard":
        h = q.need(r"asymptote at x = #\.")[0]
        f = q.f()
        assert value(f, h) is None and value(f, h + 1e-6) is not None
        return lambda o: "horizontal" in o and N(re.search(NUM, o).group()) == h
    f = formula("f(x) = " + re.search(r"If f\(x\) = (.+?), w", q.p).group(1))
    if d == "easy":
        y = q.need(r"f⁻¹\(#\)\?")[0]
        return lambda o: value(f, N(o)) is not None and abs(f(N(o)) - y) < 1e-6
    return undoes(f, [-3, -1.2, .4, 1.7, 3])


@judge("fc_transform")
def _(q, d):
    p, r = q.need(r"The point \(#, #\)")
    g = re.search(r"g\(x\) = (.*)f\((.+?)\)(.*)\?", q.p)
    a = {"": 1, "−": -1}.get(g.group(1)) or N(g.group(1))
    inner = formula("f(x) = " + g.group(2))
    k = N("0" + g.group(3)) if g.group(3) else 0
    return lambda o: (lambda x, y: abs(inner(x) - p) < 1e-9 and abs(y - (a * r + k)) < 1e-9)(*[N(v) for v in o.strip("()").split(", ")])


@judge("pm_end_behavior")
def _(q, d):
    if "least possible degree" in q.p:
        reals = re.split(r", | and ", re.search(r"i(?:, | and )(.+?)\. What", q.p).group(1))
        return same(2 + len(set(reals)))
    f = q.f()
    if d == "easy":
        far = f(-1e4 if "approaches −∞" in q.p else 1e4)
        return lambda o: o == ("∞" if far > 0 else "−∞")
    if d == "medium":
        return lambda o: o == f"It {'rises' if f(-1e4) > 0 else 'falls'} to the left and {'rises' if f(1e4) > 0 else 'falls'} to the right"
    z = q.need(r"behave at x = #\?")[0]
    assert abs(f(z)) < 1e-9
    cross = f(z - .01) * f(z + .01) < 0
    flat = abs(f(z + 1e-4)) < 1e-6 * 50
    return lambda o: o.startswith("It crosses" if cross else "It touches") and (not cross or ("flattening as it does" in o) == flat)


# ============================================================ exponential and logarithmic models
@judge("xm_equations")
def _(q, d):
    f = roots_of(re.search(r"satisfies (.+)\?", q.p).group(1))
    return lambda o: (lambda y: y is not None and abs(y) < 1e-9)(f(N(o)))


@judge("xm_growth")
def _(q, d):
    if d == "easy":
        a, t, n = q.need(r"starts at # and (?:halves|doubles) every # hours\. What is its value after # hours")
        return same(a * (0.5 if "halves" in q.p else 2) ** (n / t))
    if d == "medium":
        b = q.need(r"\(#\)ᵗ")[0]
        return lambda o: "%" in o and o.startswith("It increases" if b > 1 else "It decreases") and close(N(re.search(NUM, o).group()), abs(b - 1) * 100)
    h, part = re.search(r"\(1/2\)\^\(t/(\d+)\).*is (1/\d+) of", q.p).groups()
    return lambda o: close(0.5 ** (N(o) / int(h)), N(part))


@judge("xm_semilog")
def _(q, d):
    if "log₁₀ y =" in q.p:
        line = formula("f(x) = " + re.search(r"log₁₀ y = (.+?)\. (?:What|By)", q.p).group(1))
        k = q.find(r"increases by #\?")
        return same(10 ** (line(k[0]) - line(0)) if k else 10 ** line(0))
    if "values of y are" in q.p:
        ys = [N(v) for v in re.search(r"y are (.+?)\. Which", q.p).group(1).split(", ")]
        shapes = {"log y against x": [math.log(y) for y in ys], "y against x": ys, "y² against x": [y * y for y in ys]}

        def ok(o):
            if o in shapes:
                v = shapes[o]
                return max(abs(a - 2 * b + c) for a, b, c in zip(v, v[1:], v[2:])) < 1e-9
            if o == "y against x²":
                return len({round(s, 9) for s in slopes([0, 1, 4, 9], ys)}) == 1
            return False                                                     # log x does not exist at x = 0
        return ok
    if "On which kind of plot" in q.p:
        return lambda o: o.startswith("A semi-log plot")
    return lambda o: o == ("Exponential" if "logarithm of y" in q.p else "Linear")


# ============================================================ trigonometry, the older families
@judge("tf_unit_circle")
def _(q, d):
    return same(N(re.search(r"value of (.+)\?", q.p).group(1)))


def highs(f, n=20000, span=80.0):
    ys = [f(span * i / n) for i in range(n + 1)]
    return max(ys), min(ys)


def least_period(f, candidates):
    return min(p for p in candidates if all((lambda u, v: u is not None and v is not None and abs(u - v) < 1e-6)(value(f, x), value(f, x + p)) for x in (.13, .57, 1.01, 1.9, 2.47)))


@judge("tf_sinusoid")
def _(q, d):
    f = q.f()
    if d == "easy":
        hi, lo = highs(f)
        return same({"amplitude": (hi - lo) / 2, "maximum value": hi, "minimum value": lo}[re.search(r"What is the (.+?) of", q.p).group(1)], 1e-4)
    return same(least_period(f, sorted({number(o) for o in q.o} | {number(o) / k for o in q.o for k in (2, 3)})))


@judge("tf_model")
def _(q, d):
    lo, hi = q.need(r"minimum of # .+? and a maximum of # ")
    if d == "easy":
        return same((hi - lo) / 2 if "amplitude" in q.p else (hi + lo) / 2)
    per = q.need(r"every # ")[0]
    if d == "medium":
        model = lambda t: (hi - lo) / 2 * math.sin(2 * PI * t / per) + (hi + lo) / 2
        return lambda o: (lambda g: all(close(g(t), model(t)) for t in (0, .7, 1.9, 3.1, 5.5)))(formula("f(t) = " + o))
    t = q.need(r"at t = # \w+\?")[0]
    return same((hi - lo) / 2 * math.cos(2 * PI * t / per) + (hi + lo) / 2)


@judge("tf_radians")
def _(q, d):
    if d == "easy":
        return same(math.radians(q.need(r"What is #°")[0]))
    if d == "medium":
        r, t = re.search(r"radius (\d+)\. .*angle of (.+?) radians", q.p).groups()
        return same(N(r) * N(t))
    t = N(re.search(r"coterminal with (.+)\?", q.p).group(1))
    return same(t % (2 * PI))


@judge("te_solve", "te_count")
def _(q, d):
    eq = re.search(r"(?:solutions of|solutions does) (.+?) (?:have |in )", q.p).group(1)
    f = roots_of(eq)
    good = lambda x: f(x) is not None and abs(f(x)) < 1e-9
    truth = sorted(v * PI / 12 for v in range(24) if good(v * PI / 12))
    if "How many" in q.p:                               # once round the circle: changes of sign, and places where the graph only touches
        n = 2399
        ys = [f(2 * PI * (i + .37) / n) for i in range(n)]
        around = [(ys[i - 1], ys[i], ys[(i + 1) % n]) for i in range(n)]
        return same(sum(a * b < 0 for a, b, _ in around) + sum(a * b > 0 and b * c > 0 and abs(b) < 1e-3 and abs(b) <= abs(a) and abs(b) < abs(c) for a, b, c in around))
    return lambda o: len(listed(o)) == len(truth) and all(close(a, b) for a, b in zip(listed(o), truth))


@judge("te_inverse")
def _(q, d):
    return same(N(re.search(r"value of (.+)\?", q.p).group(1)))


@judge("te_pythagorean")
def _(q, d):
    g, v, quad, want = re.search(rf"If (\w+) θ = ({NUM}) and θ is in Quadrant (\w+), what is (\w+) θ", q.p).groups()
    v = N(v)
    inside = {"I": (0, PI / 2), "II": (PI / 2, PI), "III": (PI, 3 * PI / 2), "IV": (3 * PI / 2, 2 * PI)}[quad]
    f = {"sin": math.sin, "cos": math.cos, "tan": math.tan}
    a = solve(lambda x: f[g](x) - v, inside[0] + 1e-9, inside[1] - 1e-9)[0]
    return same(f[want](a))


@judge("te_identities", "ti_rewrite", "te_sum")
def _(q, d):
    hit = re.search(r"equivalent to (.+?)(?:, wherever|\?)", q.p) or re.search(r"equal to (.+)\?", q.p) or re.search(r"exact value of (.+)\?", q.p)
    if hit:
        e = Expr(hit.group(1))
        pts = [{"x": a, "y": b, "α": a, "β": b, "θ": a} for a, b in ((.7, .4), (2.2, 1.1), (4.0, 2.9), (5.7, .8))]
        return lambda o: all(abs(e(**p) - Expr(o)(**p)) < 1e-9 for p in pts)
    g = {k: N(v) for k, v in re.findall(rf"(sin|cos) θ = ({NUM})", q.p)}
    s2 = g["sin"] ** 2 if "sin" in g else 1 - g["cos"] ** 2
    return same(1 - 2 * s2 if "cos(2θ)" in q.p else 2 * g["sin"] * g["cos"])


@judge("ts_tangent")
def _(q, d):
    if d == "hard":
        return same(N(re.search(r"value of (.+)\?", q.p).group(1)))
    f = q.f()
    if d == "easy":
        return same(least_period(f, sorted({number(o) for o in q.o} | {number(o) / k for o in q.o for k in (2, 3)})))
    wild = lambda x: abs(f(x)) > 1e10
    first = min(number(o) / k for o in q.o for k in (1, 2, 3, 4, 5, 6, 8, 10, 12) if wild(number(o) / k))
    return same(first)


@judge("uc_circle_point")
def _(q, d):
    if d == "hard":
        t, r = re.search(r"angle of (.+?) radians .*radius (\d+)", q.p).groups()
        p = N(r) * math.cos(N(t)), N(r) * math.sin(N(t))
        return lambda o: all(close(N(a), b) for a, b in zip(o[1:-1].split(", "), p))
    r, x, y = q.need(r"radius # .*point \(#, #\)")
    assert close(r, math.hypot(x, y))
    return same({"sin": y / r, "cos": x / r, "tan": y / x}[re.search(r"What is (\w+) θ", q.p).group(1)])


# ============================================================ polar, the older families
def polar(q):
    return formula("f(θ) = " + re.search(r"r = (.+?)(?=\?| have| for|, what| on)", q.p).group(1))


@judge("pf_rose")
def _(q, d):
    f = polar(q)
    rs = [f(2 * PI * i / 10080) for i in range(10080)]
    if d == "easy":
        return same(max(map(abs, rs)), 1e-4)
    if d == "medium":
        top = max(map(abs, rs))
        tips = [(r * math.cos(t), r * math.sin(t)) for i, r in enumerate(rs) for t in [2 * PI * i / 10080] if abs(r) > top - 1e-5]
        return same(sum(all(math.dist(p, w) > .3 for w in tips[:i]) for i, p in enumerate(tips)))
    low = min(rs)
    kind = "small loop" if low < -1e-6 else "reaches the pole once" if low < 1e-6 else "without reaching"
    return lambda o: kind in o


@judge("pf_value")
def _(q, d):
    if d == "hard":
        neg, down = "is negative" in q.p, "and decreasing" in q.p

        def ok(o):
            u, v = [N(w) for w in re.findall(rf"\) = ({NUM})", o)]
            return max(u, v) < 0 if neg and not (min(u, v) > 0) and (v < u) == down and ("away" in o) == (abs(v) > abs(u)) else (min(u, v) > 0) and not neg and (v < u) == down and ("away" in o) == (abs(v) > abs(u))
        return ok
    f = polar(q)
    if d == "easy":
        return same(f(N(re.search(r"when θ = (.+)\?", q.p).group(1))))
    return same((min if "least" in q.p else max)(abs(f(0)), abs(f(PI))))


def spot(text):
    """The place of a point given by polar coordinates."""
    r, t = [N(v) for v in text.strip("()").split(", ")]
    return r * math.cos(t), r * math.sin(t)


@judge("pf_points")
def _(q, d):
    if d == "hard":
        p = q.need(r"rectangular coordinates \(#, #\)")
    else:
        p = spot(re.search(r"same point as (\(.+\))\?", q.p).group(1))
    return lambda o: math.dist(spot(o), p) < 1e-6


# ============================================================ the topic families (topics_apprecalc): Unit 1
def pieces(fig):
    """The lines of a graph as lists of points."""
    return [[tuple(p) for p in line["points"]] for line in fig["lines"]]


def along(points, x):
    """The value of a graph made of straight segments."""
    for (a, p), (b, r) in zip(points, points[1:]):
        if a - 1e-12 <= x <= b + 1e-12:
            return p + (r - p) * (x - a) / (b - a)
    raise ValueError(x)


@judge("vt_story")
def _(q, d):
    said = []
    for pts in pieces(q.fig):
        s = slopes([x for x, _ in pts], [y for _, y in pts])
        if max(map(abs, s)) < 1e-9:
            said.append("stays the same")
            continue
        word = "rises" if s[0] + s[-1] > 0 else "falls"
        a, b = abs(s[0]), abs(s[-1])
        said.append(f"{word} " + ("at a constant rate" if abs(a - b) < 1e-6 * a + 1e-2 else "faster and faster" if b > a else "more and more slowly"))
    return lambda o: o == "It " + ", then ".join(said) + "."


@judge("rp_point")
def _(q, d):
    if d == "easy":
        x = q.need(r"rate of change of f at x = #")[0]
        xs, ys = q.xy()
        i = xs.index(x)
        return same((ys[i + 1] - ys[i - 1]) / (xs[i + 1] - xs[i - 1]))
    if d == "medium":
        (a, b, c, e), v = q.xy()
        r, s = (v[1] - v[0]) / (b - a), (v[3] - v[2]) / (e - c)

        def ok(o):
            w, u, u2, y = re.match(rf"It is greater at x = ({NUM}): about ({NUM}), compared with about ({NUM}) at x = ({NUM})\.", o).groups()
            hi, lo = (a, r), (c, s)
            if r < s:
                hi, lo = lo, hi
            return N(w) == hi[0] and close(N(u), hi[1]) and close(N(u2), lo[1]) and N(y) == lo[0]
        return ok
    x, y, t = q.need(r"f\(#\) = #\. .*value of f\(#\)")
    rate = round(q.nums()[-1][1])
    assert abs(rate - q.nums()[-1][1]) < .1
    return same(y + rate * (t - x))


@judge("rq_rates")
def _(q, d):
    if d == "easy":
        rates = [N(r[1]) for r in table(q)]
        diff = {round(b - a, 9) for a, b in zip(rates, rates[1:])}
        kind = "Linear" if diff == {0} else "Quadratic" if len(diff) == 1 else None
        if kind is None:
            assert len({round(b / a, 9) for a, b in zip(rates, rates[1:])}) == 1
            kind = "Exponential"
        return lambda o: o == kind
    if d == "medium":
        a, r, b, s, c = q.need(r"from x = # to \S+ is #, and from x = # to \S+ it is #\. .*from x = # to")
        return same(r + (s - r) / (b - a) * (c - a))
    y = q.need(r"f\(0\) = #\.")[0]
    rate = formula("f(k) = " + re.search(r"is r = (.+?)\. What", q.p).group(1))
    return same(y + sum(rate(k) for k in range(int(q.need(r"What is f\(#\)")[0]))))


@judge("mo_inverse")
def _(q, d):
    if d == "easy":
        a, b, c = [N(v) for v in re.findall(r"\d+", q.p)][:3]
        return same(a * b / c)
    if d == "medium":
        k = 2 if "doubled" in q.p else 3 if "tripled" in q.p else 0.5 if "halved" in q.p else N(re.search(r"multiplied by (\d+(?:/\d+)?)", q.p).group(1))
        assert "square of the distance" in q.p
        return same(1 / k ** 2)
    f = formula(re.search(r"(A\(n\) = .+?) dollars", q.p).group(1))
    a, b = q.need(r"grows from # to #")
    return same(f(a) - f(b))


@judge("mo_piecewise")
def _(q, d):
    if d == "medium":
        hit = q.find(r"\$# an hour for the first # hours.* and \$# for each hour")
        cost, free, more = (hit[0] * hit[1], hit[1], hit[2]) if hit else q.need(r"\$# a month and includes # .+? costs \$#\.")
        return equal(lambda x: cost + more * (x - free), [free + 1, free + 2.5, free + 11])
    f, op, cut, g = re.search(rf"f\(x\) = (.+?) for x ([<≤]) ({NUM}) and f\(x\) = (.+?) for x [>≥]", q.p).groups()
    x, cut = q.need(r"What is f\(#\)")[0], N(cut)
    f = formula("f(x) = " + f)
    if d == "hard":
        line = Expr(g)
        return same(line(x=x, b=f(cut) - line(x=cut, b=0)))
    return same(f(x) if OPS[op](x, cut) else formula("f(x) = " + g)(x))


@judge("mo_domain")
def _(q, d):
    f = formula(re.search(r"(\w\(\w\) = [^.,]+?)(?: square feet)?[.,]", q.p).group(1))
    if "open box" in q.p:                                                  # every length is positive
        w, l = q.need(r"cardboard # inches by # inches")
        return holds(lambda x: x > 0 and w - 2 * x > 0 and l - 2 * x > 0, grid(-9, 40, extra=[0, w / 2, l / 2, w, l]))
    ts = [i / 50 for i in range(0, 50 * 60)]
    if d == "hard":
        half = q.need(r"use # feet of fence")[0] / 2
        assert all(abs(f(t) - t * (2 * half - 2 * t)) < 1e-9 for t in (1, 2.5))
        vals = [f(half * i / 4000) for i in range(1, 4000)]
        top = max(vals)
        return lambda o: members(o)(top) and not members(o)(top + .01) and members(o)(min(vals)) and not members(o)(0)
    end = next(t for t in ts if f(t) <= 1e-9 and t > 0)
    return holds(lambda t: 0 <= t <= end, grid(-9, 60, extra=[0, end, -1e-3, end + 1e-3]))


# ------------------------------------------------------------ Unit 2
@judge("cp_graph")
def _(q, d):
    f, g = pieces(q.fig)
    F_, G = (lambda x: along(f, x)), (lambda x: along(g, x))
    if d != "hard":
        a, b, x = re.search(rf"What is (\w)\((\w)\(({NUM})\)\)", q.p).groups()
        pick = {"f": F_, "g": G}
        return same(pick[a](pick[b](N(x))))
    y = q.need(r"f\(g\(x\)\) = #")[0]
    hits = [x for x in (i / 100 for i in range(-400, 401)) if abs(F_(G(x)) - y) < 1e-9]
    assert len(hits) == 1, hits
    return same(hits[0])


@judge("cp_decompose")
def _(q, d):
    if d == "easy":
        h = formula(re.search(r"(h\(x\) = .+?)\. For", q.p).group(1))

        def ok(o):
            f, g = [formula(w) for w in o.split(" and ")]
            return all((value(h, x) is None) == (value(g, x) is None or value(f, g(x)) is None) and (value(h, x) is None or close(h(x), f(g(x)))) for x in SPREAD)
        return ok
    if d == "medium":
        moved = q.find(r"is translated # units? to the (left|right)")
        if moved:                                              # the new graph's value at x is the old one's at g(x)
            return equal(lambda x: x + (moved[0] if moved[1] == "left" else -moved[0]), SPREAD)
        k, u, way = q.need(r"factor of # and then translated # units? (\w+)")
        return equal(lambda y: k * y + (u if way == "up" else -u), SPREAD)
    g, h = [formula(w) for w in re.search(r"Let (.+?) and (h\(x\) = .+?)\. For", q.p).groups()]
    return lambda o: all(close(formula(o)(g(x)), h(x)) for x in SPREAD)


@judge("iv_restrict")
def _(q, d):
    f = q.f() if d != "easy" else formula("f(x) = " + re.search(r"f\(x\) = (.+?) have", q.p).group(1))
    if d == "easy":
        def ok(o):
            m_ = members(o)
            ys = [round(f(x), 9) for x in grid(-20, 20, 4000, extra=range(-20, 21)) if m_(x)]
            return len(set(ys)) == len(ys) and mirror(o)

        def mirror(o):                                       # one value on each side of the axis would spoil it
            m_ = members(o)
            axis = min(range(-20, 21), key=f)
            return not any(m_(axis + s) and m_(axis - s) for s in (i / 100 for i in range(1, 2500)))
        return ok
    op, a = re.search(rf"defined for x ([≥≤]) ({NUM})", q.p).groups()
    a, s = N(a), 1 if op == "≥" else -1
    pts = [a + s * t for t in (0, .5, 1.7, 3, 6.4)]
    if d == "medium":
        return lambda o: all(value(formula(o), f(x)) is not None and close(formula(o)(f(x)), x) for x in pts)
    if "domain and the range" in q.p:
        low = f(a)

        def ok(o):
            dom, ran = re.match(r"Domain (.+), range (.+)", o).groups()
            return holds(lambda y: y >= low, grid(-30, 30, extra=range(-30, 31)))(dom) and holds(lambda x: OPS[op](x, a), grid(-30, 30, extra=range(-30, 31)))(ran)
        return ok
    y = q.need(r"What is f⁻¹\(#\)")[0]
    return lambda o: abs(f(N(o)) - y) < 1e-9 and OPS[op](N(o), a)


@judge("iv_exp_log")
def _(q, d):
    return undoes(formula(re.search(r"(f\(x\) = .+)\?", q.p).group(1)), [-4.3, -.7, .2, 1.4, 3, 6.5])


@judge("mv_errors")
def _(q, d):
    rows = q.nums()
    if d == "easy":
        x = q.need(r"residual at x = #")[0]
        return same(next(a - p for v, a, p in rows if v == x))
    if d == "medium":
        def ok(o):
            u, v = re.match(r"It (under|over)estimates .+ and (under|over)estimates", o).groups()
            a, b, c, e = [N(w) for w in re.findall(r"x = (\d)", o)]
            return u != v and a == 1 and c == b + 1 and e == 5 and all((act > pre) == ((u if x <= b else v) == "under") and act != pre for x, act, pre in rows)
        return ok
    # a pattern: one sign at both ends and the other in between; without one the sign changes again and again
    names = q.table["headers"][1:]
    seen = [[r[i] for r in rows if r[i]] for i in (1, 2)]
    turns = [sum(a * b < 0 for a, b in zip(col, col[1:])) for col in seen]
    assert sorted(turns)[0] == 2 and sorted(turns)[1] >= 3, rows
    best = names[turns.index(max(turns))]
    return lambda o: o.startswith(f"The {best.lower()} model, because its residuals show no pattern")


# ------------------------------------------------------------ with a calculator
def fit(rows, funcs):
    """Least squares by the normal equations, solved exactly in fractions where the inputs allow it."""
    n = len(funcs)
    A = [[sum(F(f(x)) * F(g(x)) for x, _ in rows) for g in funcs] + [sum(F(f(x)) * F(y) for x, y in rows)] for f in funcs]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(A[r][i]))
        A[i], A[p] = A[p], A[i]
        for r in range(n):
            if r != i:
                k = A[r][i] / A[i][i]
                A[r] = [u - k * v for u, v in zip(A[r], A[i])]
    c = [float(A[i][n] / A[i][i]) for i in range(n)]
    return lambda x: sum(k * float(f(x)) for k, f in zip(c, funcs))


def third(v):
    """An answer given to three places, or to the places it is printed with."""
    def ok(o):
        places = len(o.partition(".")[2]) if re.fullmatch(NUM, o) else 3
        return abs(N(o) - v) <= .5001 * 10 ** -places
    return ok


@judge("cx_regression")
def _(q, d):
    rows = [tuple(r) for r in q.nums()]
    k = {"linear": 1, "quadratic": 2, "cubic": 3}[re.search(r"A (\w+) regression", q.p).group(1)]
    f = fit(rows, [lambda x, i=i: F(x) ** i for i in range(k + 1)])
    x = q.need(r"x = #\?")[0]
    return third(dict(rows)[x] - f(x) if "residual" in q.p else f(x))


@judge("cx_exp_log_regression")
def _(q, d):
    rows = [tuple(r) for r in q.nums()]
    if "logarithmic" in q.p:
        return third(fit(rows, [lambda x: 1, math.log])(q.need(r"after # weeks\?")[0]))
    g = fit([(x, math.log(y)) for x, y in rows], [lambda x: 1, lambda x: x])                    # what a calculator's ExpReg does
    if d == "easy":
        return third(math.exp(g(q.need(r"x = #\?")[0])))
    y = q.need(r"reach y = #\?")[0]
    return third((math.log(y) - g(0)) / (g(1) - g(0)))


@judge("cx_extrema")
def _(q, d):
    f = q.f("p")
    if "zero" in q.p:
        zeros = solve(f, -30, 30, 6001)
        return third(min(zeros) if "least" in q.p else max(zeros))
    if "interval" in q.p:
        a, b = q.need(r"interval # ≤ x ≤ #")
        ys = [f(a + (b - a) * i / 200000) for i in range(200001)]
        return third(max(ys) if "maximum" in q.p else min(ys))
    x = next(x for x, kind in extrema(f, -12, 12) if kind == ("max" if "maximum" in q.p else "min"))
    return third((max if "maximum" in q.p else min)(f(x + i / 1e5) for i in range(-200, 201)))


@judge("cx_solve")
def _(q, d):
    if d == "easy":
        f = roots_of(re.search(r"solution of (.+)\?", q.p).group(1))
        return third(solve(f, -60, 60)[0])
    if d == "medium":
        a, b = [formula("f(x) = " + w) for w in re.search(r"y = (.+?) and y = (.+?) intersect", q.p).groups()]
        hits = solve(lambda x: a(x) - b(x), -30, 30)
        assert len(hits) == 1, hits
        return third(hits[0])
    a, op, b = re.search(r"is (.+?) ([<>]) (.+)\?", q.p).groups()
    f = lambda x: (lambda u: -50 if u is None else u - formula("f(x) = " + b)(x))(value(formula("f(x) = " + a), x))
    lo, hi = solve(f, -9.9999, 30, 3000)

    def ok(o):
        inside = members(o)
        return all(inside(x) == (OPS[op](f(x), 0) and value(formula("f(x) = " + a), x) is not None) for x in (lo - .002, lo + .002, (lo + hi) / 2, hi - .002, hi + .002, hi + 5))
    return ok


@judge("cx_sinusoid")
def _(q, d):
    f = formula(re.search(r"(\w\(t\) = .+?), where t", q.p).group(1))
    if d == "easy":
        return third(f(q.need(r"t = #\?")[0]))
    per = float(re.search(r"2π/([\d.]+)", q.p).group(1))
    if d == "medium":
        y = q.need(r"model gives #\?")[0]
        return third(min(t for t in solve(lambda t: f(t) - y, 1e-9, per, 5000)))
    op, y = re.search(rf"(less|greater) than ({NUM})\?", q.p).groups()
    t = sorted(solve(lambda t: f(t) - N(y), 1e-9, per, 5000))
    assert len(t) == 2
    mid, gap = f((t[0] + t[1]) / 2) > N(y), t[1] - t[0]
    return third(gap if mid == (op == "greater") else per - gap)


@judge("cx_trig")
def _(q, d):
    f = roots_of(re.search(r"solutions? of (.+?)(?: in the|\?)", q.p).group(1))
    hits = solve(f, 0, 2 * PI, 8000) if "interval" in q.p else solve(f, -60, 60, 30000)
    if "smaller" in q.p:
        assert len(hits) == 2
    return third(min(hits) if "smaller" in q.p else max(hits))


# ------------------------------------------------------------ Unit 3
@judge("pd_period")
def _(q, d):
    if d == "easy":
        ts, ys = q.xy()
        return same((ts[1] - ts[0]) * next(p for p in range(1, len(ys)) if all(a == b for a, b in zip(ys, ys[p:])) and p <= len(ys) // 2 + 1))
    p = q.need(r"period #")[0]
    if d == "medium":
        parts = {w: (N(a), N(b)) for w, a, b in re.findall(rf"(increasing|decreasing) for ({NUM}) < x < ({NUM})", q.p)}
        want = parts[re.search(r"is f (\w+)\?", q.p).group(1)]
        assert abs(sum(b - a for a, b in parts.values()) - p) < 1e-9

        def ok(o):
            a, b = [N(v) for v in re.findall(NUM, o)]
            return (a - want[0]) % p <= want[1] - want[0] and b - a <= want[1] - want[0] - (a - want[0]) % p
        return ok
    f = {N(a) % p: N(b) for a, b in re.findall(rf"f\(({NUM})\) = ({NUM})", q.p)}
    e = re.search(r"What is (.+)\?", q.p).group(1)
    return same(N(re.sub(rf"f\(({NUM})\)", lambda h: f"({precalc_core.m(int(f[N(h.group(1)) % p]))})", e)))


@judge("sg_circle")
def _(q, d):
    fs = {"sin": math.sin, "cos": math.cos}
    if "rate of change" in q.p:
        g, u, v = re.search(r"= (sin|cos) θ (\w+) while its rate of change is (\w+)\?", q.p).groups()

        def ok(o):
            lo, hi = [N(w) for w in o.split(" < θ < ")]
            ys = [fs[g](lo + (hi - lo) * i / 50) for i in range(51)]
            step = [b - a for a, b in zip(ys, ys[1:])]
            return all((x > 0) == (u == "increasing") for x in step) and all((b > a) == (v == "increasing") for a, b in zip(step, step[1:]))
        return ok
    if d == "hard":
        a, u, b, v = re.search(r"is (sin|cos) θ (\w+) and (sin|cos) θ (\w+)\?", q.p).groups()

        def ok(o):
            lo, hi = [N(w) for w in o.split(" < θ < ")]
            pts = [lo + (hi - lo) * i / 50 for i in range(51)]
            return all((fs[g](y) > fs[g](x)) == (w == "increasing") for g, w in ((a, u), (b, v)) for x, y in zip(pts, pts[1:]))
        return ok
    if d == "medium":
        g, lo, hi = re.search(r"= (sin|cos) θ for (.+?) < θ < (.+?)\?", q.p).groups()
    else:
        lo, hi, g = re.search(r"from (.+?) to (.+?), .*does (sin|cos) θ", q.p).groups()
    f, lo, hi = fs[g], N(lo), N(hi)
    up = f(hi) > f(lo)
    if d == "easy":
        return lambda o: ("increases" in o) == up and all(close(N(w), y) for w, y in zip(re.search(r"from (\S+) to (\S+)\.", o).groups(), (f(lo), f(hi))))
    bend = f((lo + hi) / 2) < (f(lo) + f(hi)) / 2
    return lambda o: o == f"{'Increasing' if up else 'Decreasing'} and concave {'up' if bend else 'down'}"


@judge("sf_frequency")
def _(q, d):
    if d == "easy":
        hit = q.find(r"has the (?:period|frequency) #\.")
        if hit:
            return same(1 / hit[0])
        n, t = re.search(r"([\d,]+) (?:times|turns|beats|swings|cycles|full \w+).*? in (\d+) (\w+)", q.p).groups()[:2]
        per = N(t) / N(n)
        want = per if "What is the period" in q.p else 1 / per
        return lambda o: close(N(re.match(NUM, o).group()), want)
    if d == "medium":
        f = q.f()
        pers = sorted({1 / N(o) for o in q.o} | {1 / N(o) / k for o in q.o for k in (2, 3)})
        return same(1 / least_period(f, pers))
    lo, hi, fr = q.need(r"between # and # with a frequency of #")
    start = re.search(r"at its (\w+) at t = 0", q.p).group(1)
    g = {"maximum": lambda t: math.cos(2 * PI * fr * t), "minimum": lambda t: -math.cos(2 * PI * fr * t)}.get(start)
    return equal(lambda t: (hi - lo) / 2 * g(t) + (hi + lo) / 2, [0, .11, .23, .4, .77])


@judge("ss_shift")
def _(q, d):
    if "same graph" in q.p:
        return equal(formula(re.search(r"(f\(θ\) = .+)\?", q.p).group(1)), SPREAD)
    if "translated" in q.p:
        g, h, way = re.search(r"f\(θ\) = (sin|cos) θ translated (\S+) units to the (left|right)", q.p).groups()
        return equal(lambda x: {"sin": math.sin, "cos": math.cos}[g](x + N(h) * (1 if way == "left" else -1)), SPREAD)
    if d == "easy":
        g = formula(re.search(r"(g\(θ\) = .+?) is a", q.p).group(1))
        f = formula(re.search(r"(f\(θ\) = .+?)\. Which", q.p).group(1))

        def ok(o):
            moves = {way: N(v) for v, way in re.findall(r"(\S+)(?: units?)? (?:to the )?(left|right|up|down)", o)}
            assert len(moves) == 2
            h, k = moves.get("right", 0) - moves.get("left", 0), moves.get("up", 0) - moves.get("down", 0)
            return all(close(g(x), f(x - h) + k) for x in SPREAD)
        return ok
    f = formula(re.search(r"(f\(θ\) = .+?)(?:\?|, compared)", q.p).group(1))
    trig, inner = re.search(r"(sin|cos)\((.+)\)", re.search(r"f\(θ\) = (.+?)(?:\?|, compared)", q.p).group(1)).groups()
    arg = formula("f(θ) = " + inner)
    speed = arg(1) - arg(0)
    shift = -arg(0) / speed
    period = 2 * PI / speed
    same_graph = lambda v: close((v - shift) / period, round((v - shift) / period))      # a shift by whole periods more is as right
    if d == "hard":
        return lambda o: same_graph(N(o))
    hi, lo = highs(f)

    def ok(o):
        a, p, s, m_ = re.match(r"Amplitude (.+), period (.+), phase shift (.+), midline y = (.+)", o).groups()
        return abs(N(a) - (hi - lo) / 2) < 1e-3 and close(N(p), period) and same_graph(N(s)) and abs(N(m_) - (hi + lo) / 2) < 1e-3
    return ok


@judge("rc_reciprocal")
def _(q, d):
    if d == "easy":
        return same(N(re.search(r"value of (.+)\?", q.p).group(1)))
    if "Quadrant" in q.p:
        g, v, quad, want = re.search(rf"If (\w+) θ = ({NUM}) and θ is in Quadrant (\w+), what is (\w+) θ", q.p).groups()
        i = ["I", "II", "III", "IV"].index(quad)
        fs = {k: (lambda x, k=k: ev(f"{k}(x)", x=x)) for k in ("sin", "cos", "tan", "sec", "csc", "cot")}
        t = solve(lambda x: fs[g](x) - N(v), i * PI / 2 + 1e-7, (i + 1) * PI / 2 - 1e-7)
        assert len(t) == 1
        return same(fs[want](t[0]))
    if d == "hard":
        f = roots_of(re.search(r"solutions of (.+?) in", q.p).group(1))
        truth = [v * PI / 12 for v in range(24) if f(v * PI / 12) is not None and abs(f(v * PI / 12)) < 1e-9]
        return lambda o: len(listed(o)) == len(truth) and all(close(a, b) for a, b in zip(listed(o), truth))
    f = formula("f(x) = " + re.search(r"f\(x\) = (.+?)(?:\?| between)", q.p).group(1))
    if "Which is true" in q.p:
        lo, hi = [N(v) for v in re.search(r"asymptotes x = (\S+) and x = (\S+?)\?", q.p).groups()]
        ys = [f(lo + (hi - lo) * i / 200) for i in range(1, 200)]
        assert abs(f(lo + 1e-6)) > 1e5 and abs(f(hi - 1e-6)) > 1e5
        true = {"is increasing": ys == sorted(ys), "is decreasing": ys == sorted(ys, reverse=True), "has a minimum": min(ys) == ys[99], "has a maximum": max(ys) == ys[99],
                "no value between −1 and 1": all(abs(y) >= 1 for y in ys)}
        return lambda o: next(v for k, v in true.items() if k in o)
    if "range" in q.p:
        ys = sorted(f(.0123 + i * .00137) for i in range(9000))
        i = max((i for i in range(len(ys) - 1) if abs(ys[i]) < 60 and abs(ys[i + 1]) < 60), key=lambda i: ys[i + 1] - ys[i])
        lo, hi = ys[i], ys[i + 1]

        def ok(o):
            m_ = members(o)
            return m_(lo - 1e-2) and m_(hi + 1e-2) and not m_(lo + 1e-2) and not m_(hi - 1e-2) and m_(100) and m_(-100)
        return ok
    blow = {round(i * PI / 24, 6) for i in range(-48, 49) if value(f, i * PI / 24) is None or abs(f(i * PI / 24)) > 1e8}

    def ok(o):
        g = formula("f(k) = " + o.split(", for every")[0].replace("x = ", ""))
        return {round(g(k), 6) for k in range(-60, 61) if abs(g(k)) <= 2 * PI + 1e-9} == blow
    return ok


@judge("iv_trig")
def _(q, d):
    if d == "hard":
        return same(N(re.search(r"value of (.+)\?", q.p).group(1)))
    if d == "medium":
        f = q.f()
        pts = [-1.5, -.9, -.1, .4, 1.2] if "−π/2" in q.p else [.1, .7, 1.6, 2.4, 3.1]
        return lambda o: all(value(formula(o), f(x)) is not None and close(formula(o)(f(x)), x) for x in pts)
    name = re.search(r"arc(sin|cos|tan)", q.p).group(1)
    if "restricted" in q.p:                                    # the interval on which the inverse has its values
        inside = {"sin": [-PI / 2, 0, PI / 2], "cos": [0, 1, PI], "tan": [-PI / 2 + 1e-6, 0, PI / 2 - 1e-6]}[name]
        out = {"sin": [-PI / 2 - 1e-3, PI / 2 + 1e-3], "cos": [-1e-3, PI + 1e-3], "tan": [-PI / 2, PI / 2]}[name]
        return lambda o: all(members(o)(v) for v in inside) and not any(members(o)(v) for v in out)
    g = {"sin": math.asin, "cos": math.acos, "tan": math.atan}[name]
    out = [g(v) for v in ([-1, -.999, -.3, .2, .9, 1] if name != "tan" else [-1e6, -4, 0, 2, 1e6])]
    ends = min(out), max(out)
    return lambda o: not o.startswith("All") and all(members(o)(v) for v in out) and not members(o)(ends[0] - 1e-6) and not members(o)(ends[1] + 1e-6) and (name != "tan" or not members(o)(PI / 2))


@judge("ti_inequality")
def _(q, d):
    tests = re.findall(r"((?:\d ?)?(?:sin|cos|tan) x(?: [+−] \d+)?) ([<≤>≥]) (\S+?)(?=\?| |$)", q.p)
    assert len(tests) == (2 if d == "hard" else 1), q.p
    fs = [(formula("f(x) = " + a), op, N(b)) for a, op, b in tests]
    fs = [((lambda x, f=f: value(f, x) if value(f, x) is not None and abs(value(f, x)) < 1e9 else math.nan), op, b) for f, op, b in fs]
    corners = [i * PI / 12 for i in range(25)]
    strict = "0 < x < 2π" in q.p
    pts = [x for x in grid(0, 2 * PI, 480) + corners if x < 2 * PI - 1e-9 and (x > 0 or not strict)]
    return holds(lambda x: all(OPS[op](f(x), b) for f, op, b in fs), pts)


@judge("te_general")
def _(q, d):
    f = roots_of(re.search(r"solutions of (.+)\?", q.p).group(1))
    step = PI / 144
    truth = [v * step for v in range(-576, 577) if f(v * step) is not None and abs(f(v * step)) < 1e-9]

    def ok(o):
        body = o.split(", for every integer k")[0].replace(" only", "")
        got = set()
        for piece in re.split(r" (?:and|or) ", body):
            g = formula("f(k) = " + piece.replace("x = ", ""))
            got |= {round(g(k), 6) for k in range(-60, 61) if -4 * PI - 1e-9 <= g(k) <= 4 * PI + 1e-9} if "k" in piece else {round(g(0), 6)}
        return got == {round(v, 6) for v in truth}
    return ok


def complex_(text):
    e = Expr(text)
    return complex(e(i=0), e(i=1) - e(i=0))


@judge("pz_complex")
def _(q, d):
    if "has the polar coordinates" in q.p:
        z = complex(*spot(re.search(r"coordinates (\(.+\))\. Which", q.p).group(1)))
        return lambda o: abs(complex_(o) - z) < 1e-6
    z = complex_(re.search(r"complex number (.+?)(?:\?| is a)", q.p).group(1))
    if d == "hard":
        return lambda o: math.dist(spot(o), (z.real, z.imag)) < 1e-6
    if "quadrant" in q.p:
        quad = {(1, 1): "I", (0, 1): "II", (0, 0): "III", (1, 0): "IV"}[int(z.real > 0), int(z.imag > 0)]
        return lambda o: [N(v) for v in re.match(r"\((.+?), (.+?)\)", o).groups()] == [z.real, z.imag] and o.endswith(f"in Quadrant {quad}")
    return same(abs(z))


@judge("pr_rate")
def _(q, d):
    rows = q.nums()
    f = {round(a, 9): b for a, b in rows}
    if d == "medium":
        ys = [b for _, b in rows]
        inc = ys == sorted(ys)
        assert inc or ys == sorted(ys, reverse=True)
        away = [abs(b) for b in ys]
        out = away == sorted(away)
        assert out or away == sorted(away, reverse=True)
        return lambda o: ("r is increasing" in o) == inc and ("farther from" in o) == out and ("closer to" in o) != out
    if "increasing from" in q.p or "decreasing from" in q.p:
        a, b, c = [f[round(N(v), 9)] for v in re.search(r"from θ = (\S+) to θ = (\S+) and .+ to θ = (\S+?)\.", q.p).groups()]
        assert (b > a and b > c) or (b < a and b < c)
        far = abs(b) > max(abs(a), abs(c))
        assert far or abs(b) < min(abs(a), abs(c))
        return lambda o: ("maximum" in o) == (b > a) and ("minimum" in o) == (b < a) and ("farther" in o) == far and ("closer" in o) != far
    a, b = [N(v) for v in re.search(r"from θ = (\S+) to θ = (\S+?)(?=\?| to estimate)", q.p).groups()]
    r = (f[round(b, 9)] - f[round(a, 9)]) / (b - a)
    if d == "easy":
        return same(r)
    return same(f[round(a, 9)] + r * (N(re.search(r"estimate f\((.+?)\)", q.p).group(1)) - a))


@judge("pd_quadrant")
def _(q, d):
    if d == "hard":
        f = formula("f(θ) = " + re.search(r"r = (.+?) has an", q.p).group(1))
        return holds(lambda t: f(t) < -1e-9, [x for x in grid(0, 2 * PI, 480) + [i * PI / 12 for i in range(24)] if abs(f(x)) > 1e-9])
    if d == "easy":
        a, b, w = re.search(r"For (.+?) < θ < (.+?), .* is (positive|negative)", q.p).groups()
        f = lambda t: 1 if w == "positive" else -1
    else:
        a, b = re.search(r"for (.+?) < θ < (.+?)\?", q.p).groups()
        f = formula("f(θ) = " + re.search(r"r = (.+?) for", q.p).group(1))
    got = {(f(t) * math.cos(t) > 0, f(t) * math.sin(t) > 0) for t in [N(a) + (N(b) - N(a)) * (i + .5) / 40 for i in range(40)]}
    assert len(got) == 1
    quad = {(True, True): "I", (False, True): "II", (False, False): "III", (True, False): "IV"}[got.pop()]
    return lambda o: o == f"Quadrant {quad}"


@judge("uc_radian")
def _(q, d):
    if d == "easy":
        s, r = q.need(r"arc of length # on a circle of radius #")
        return same(s / r)
    if d == "medium":
        a = N(re.search(r"terminal ray as (.+)\?", q.p).group(1))
        return lambda o: abs(math.remainder(N(o) - a, 2 * PI)) < 1e-9
    r = q.need(r"circle of radius #")[0]
    s = N(re.search(r"distance of (\S+)\. Which", q.p).group(1))
    return same(s / r % (2 * PI))


@judge("uc_slope")
def _(q, d):
    if d == "easy":
        x, y = q.need(r"point \(#, #\)")
        return same(y / x)
    if d == "medium":
        quad, t = re.search(rf"in Quadrant (\w+), and tan θ = ({NUM})", q.p).groups()

        def ok(o):
            x, y = [N(v) for v in o.strip("()").split(", ")]
            return close(y / x, N(t)) and quad == {(True, True): "I", (False, True): "II", (False, False): "III", (True, False): "IV"}[x > 0, y > 0]
        return ok
    a, x = re.search(rf"angle (\S+) in standard .*point \(({NUM}), k\)", q.p).groups()
    return same(N(x) * math.tan(N(a)))


# ------------------------------------------------------------ families shared with Calculus
@judge("pp_convert")
def _(q, d):
    if d != "hard":
        p = spot(re.search(r"\(r, θ\) = (\(.+\))\?", q.p).group(1))
        return lambda o: all(abs(N(a) - b) < 1e-6 for a, b in zip(o.strip("()").split(", "), p))
    a, b = re.search(r"rectangular equation (.+?) = (.+)\?", q.p).groups()
    on = lambda x, y: abs(Expr(a)(x=x, y=y) - Expr(b)(x=x, y=y))

    def ok(o):
        f = formula("f(θ) = " + re.sub(r"(?<=\d)(sin|cos|sec|csc)", r"·\1", o.split(" = ")[1]))
        return all(on(f(t) * math.cos(t), f(t) * math.sin(t)) < 1e-6 for t in (.3, .8, 1.9, 2.6, 4.1) if value(f, t) is not None)
    return ok


@judge("lim_vertical")
def _(q, d):
    f = formula("f(x) = " + re.search(r"(?:f\(x\) =|limit of) (.+?)(?=\?| have a| as x)", q.p).group(1))
    if d == "medium":
        x, side = q.need(r"approaches # from the (left|right)")
        y = f(x + (1e-7 if side == "right" else -1e-7))
        assert abs(y) > 1e5
        return lambda o: o == ("∞" if y > 0 else "−∞")
    if d == "easy":
        return lambda o: o.startswith("x = ") and value(f, number(o)) is None and abs(f(number(o) + 1e-9)) > 1e5
    bad = [v for v in range(-15, 16) if value(f, v) is None]
    holes = [v for v in bad if abs(f(v + 1e-9)) < 1e5]
    walls = [v for v in bad if v not in holes]

    def ok(o):
        if o.startswith("It has vertical asymptotes"):
            return sorted(N(v) for v in re.findall(rf"x = ({NUM})", o)) == walls and not holes
        h, w = re.match(rf"It has a hole at x = ({NUM}) and a vertical asymptote at x = ({NUM})", o).groups()
        return [N(h)] == holes and [N(w)] == walls
    return ok


# ============================================================ the tests
ELSEWHERE = ("pg_", "sn_", "sq_")          # test_math_graphs.py and test_precalc_sequences.py


def families():
    """Every computed question type of the course; the hard tasks (hard_calc.py) have test_hard_calc.py."""
    keys = {spec.family_key for spec in exam_plans.PLANS["apprecalc"].skills}
    tables = {**precalc_core.FAMILIES, **precalc_gen.FAMILIES, **precalc_topics.FAMILIES, **precalc_sequences.FAMILIES}
    found = [f for key in sorted(keys) for fams in tables[key].values() for f in fams] + [row[1] for row in topics_apprecalc.COURSE["apprecalc"]]
    return {f.__name__: f for f in found}


ALL = families()


class KeysFromThePrintedText(unittest.TestCase):
    """One true option, and it is the key."""

    @classmethod
    def setUpClass(cls):
        util.set_option_count(4)

    def check(self, names, draws=DRAWS):
        for name in sorted(names):
            for tier in registry.DIFFICULTIES:
                rng = random.Random(zlib.crc32(f"{name}/{tier}/v321".encode()))
                for _ in range(draws):
                    q = P(registry.run_family(retrying(ALL[name]), rng, tier))
                    with self.subTest(family=name, tier=tier, prompt=q.p, options=q.o, key=q.key):
                        true = J[name](q, tier)
                        self.assertEqual([o for o in q.o if true(o)], [q.key])

    def test_every_family_is_worked_out_somewhere(self):
        self.assertEqual({n for n in ALL if not n.startswith(ELSEWHERE)} - set(J), set())

    def test_polynomials_exponentials_and_logarithms(self):
        self.check(n for n in J if n.startswith(("pl_", "xf_", "lx_")))

    def test_rates_and_rational_functions(self):
        self.check(n for n in J if n.startswith(("rc_", "rf_", "vt_", "rp_", "rq_", "lim_")))

    def test_models_composition_and_inverses(self):
        self.check(n for n in J if n.startswith(("fc_", "pm_", "xm_", "mo_", "cp_", "mv_", "iv_")))

    def test_trigonometry(self):
        self.check(n for n in J if n in ALL and n.startswith(("tf_", "te_", "ts_", "uc_", "ti_", "pd_", "sg_", "sf_", "ss_")))

    def test_polar(self):
        self.check(n for n in J if n.startswith(("pf_", "pz_", "pr_", "pp_")))

    def test_with_a_graphing_calculator(self):
        self.check((n for n in J if n.startswith("cx_")), 12)


class CalculatorQuestions(unittest.TestCase):
    """Part A of the exam is without a calculator, Part B with one. The practice test tells them apart by the tag."""

    def test_the_words_and_the_tag_go_together(self):
        util.set_option_count(4)
        for name, f in ALL.items():
            for tier in registry.DIFFICULTIES:
                body = registry.run_family(retrying(f), random.Random(7), tier)
                with self.subTest(family=name, tier=tier):
                    self.assertEqual("calculator" in body.get("tags", []), body["prompt"].startswith("Use a graphing calculator."))
                    self.assertEqual("calculator" in body.get("tags", []), name.startswith("cx_"))


class ReviewFinds(unittest.TestCase):
    """Faults that the review of December 2026 found in drawn questions; each came from a case the family did not think of."""

    def draws(self, f, tier, n=300):
        util.set_option_count(4)
        rng = random.Random(321)
        return [P(registry.run_family(retrying(f), rng, tier)) for _ in range(n)]

    def test_a_population_is_never_negative(self):
        for tier in ("easy", "medium"):
            for q in self.draws(precalc_gen.rc_context, tier):
                self.assertGreater(min(N(v) for v in re.findall(rf"was ({NUM})|and ({NUM}) .+? at the end", q.p) for v in v if v), 0, q.p)

    def test_a_quotient_that_is_a_line_with_a_hole_has_no_slant_asymptote(self):
        for q in self.draws(precalc_gen.rf_end_behavior, "hard"):
            f = rational(q)
            self.assertGreater(abs((f(2e3) - f(1e3)) - (f(3e3) - f(2e3))) + abs(f(3.3) - f(1e3) - (f(2e3) - f(1e3)) / 1e3 * (3.3 - 1e3)), 1e-6, q.p)

    def test_a_function_said_to_have_an_inverse_is_not_constant(self):
        for q in self.draws(precalc_gen.fc_inverse, "hard"):
            f = formula("f(x) = " + re.search(r"If f\(x\) = (.+?), w", q.p).group(1))
            self.assertNotAlmostEqual(f(1.7), f(4.3), msg=q.p)

    def test_no_fraction_is_left_uncanceled_in_a_multiple_of_pi(self):
        for f in (precalc_gen.tf_sinusoid, precalc_topics.ts_tangent, topics_apprecalc.ss_shift, topics_apprecalc.te_general):
            for tier in registry.DIFFICULTIES:
                for q in self.draws(f, tier, 80):
                    for a, b in re.findall(r"(\d+)π/(\d+)", " ".join([q.p, *q.o])):
                        self.assertEqual(math.gcd(int(a), int(b)), 1, (q.p, q.o))


if __name__ == "__main__":
    unittest.main()
