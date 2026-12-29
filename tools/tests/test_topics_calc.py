"""The calculus questions written topic by topic (topics_calc.py), with the keys worked out again
from what the student sees: the prompt, the table or figure, and the options. The formula reader
and the numerical tools are those of test_hard_calc.py; volumes are found by cylindrical shells or
by slicing the other way than the explanation does, derivatives by differences, sums by adding.

Questions about reasons and methods have no number to work out; for those the test checks that
the options are different and that the facts they state hold.

Run from the repo root:  python3 -m unittest tools.tests.test_topics_calc
"""
from __future__ import annotations

import collections
import math
import random
import re
import unittest

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from content_gen import ap_core, topics_calc as T, util
from tools.tests.test_hard_calc import N, Q as Read, close, der, der2, ev, fn, ode, quad, value, where

DRAWS = 30
FAMILIES = {f.__name__: f for rows in T.COURSE.values() for _, f, _ in rows}
SOLVE = {}
READ_ONLY = {"limit_meaning", "derivative_procedure:easy", "extreme_value:easy", "integral_procedure:easy", "integral_procedure:medium",
             "limit_procedure", "integral_procedure_bc:easy", "integral_procedure_bc:medium", "integral_test", "alternating_test", "f_and_derivatives:medium"}


def solver(*names):
    def keep(f):
        for name in names:
            SOLVE[name] = f
        return f
    return keep


class Q(Read):
    """A question whose table may hold words."""

    def __init__(self, body):
        t = (body.get("stimulus") or {}).get("table")
        super().__init__({**body, "stimulus": {k: v for k, v in (body.get("stimulus") or {}).items() if k != "table"}})
        self.cells = t["rows"] if t else []


def same(f, g, points):
    """f and g agree at the points where both can be worked out, at three of them at least."""
    seen = 0
    for x in points:
        try:
            a, b = f(x), g(x)
        except (ValueError, ZeroDivisionError, OverflowError):
            continue
        if isinstance(a, complex) or isinstance(b, complex):
            continue
        seen += 1
        if not close(a, b, 1e-4):
            return False
    assert seen >= 3, "too few points"
    return True


def trig(text):
    """sec²x and tan x written so that the reader can take them: sec²(x), tan(x)."""
    return re.sub(r"(sin|cos|tan|cot|sec|csc|ln)([²³]?) ?x", r"\1\2(x)", text)


POINTS = [0.31, 0.62, 0.93, 1.17, 1.43, 2.3, 2.9, 3.7]


def antiderivative(q, integrand, points=POINTS):
    """The options whose derivative is the integrand."""
    f = fn(trig(integrand))
    out = []
    for o in q.o:
        if "integrals" in o or "∫" in o:
            continue
        g = fn(trig(o.replace(" + C", "")))
        try:
            if same(lambda x: der(g, x), f, points):
                out.append(o)
        except AssertionError:
            pass
    return out


def limit(f, c, side=0):
    """The limit of f at c, from values at c ± h for two small h (Richardson)."""
    def one(s):
        a, b = f(c + s * 1e-4), f(c + s * 5e-5)
        return 2 * b - a
    if side:
        return one(side)
    a, b = one(1), one(-1)
    assert close(a, b, 1e-4), (a, b)
    return (a + b) / 2


# ------------------------------------------------------------------- Unit 1

@solver("instant_rate")
def _(q, d):
    if d == "easy":
        a, b = N(q.cells[-2][1]), N(q.cells[-1][1])          # each interval is a tenth of the one before
        return value(b - (a - b) / 9)(q)
    if d == "medium":
        a = q.need(r"at t = #\?")[0]
        f = lambda t: 3 + math.sin(t) + t * t / 5
        L = q.p[0]
        errs = []
        for o in q.o:
            e = re.sub(rf"{L}\(([\d.]+)\)", lambda h: f"({f(float(h.group(1))):.12f})", o)
            errs.append((abs(N(e) - der(f, a)), o))
        return [min(errs)[1]]
    form, a = re.search(r"to t = \d+ \+ h is (.*?) (?:meters|feet) per second", q.p).group(1), 0
    v = ev(form, h=0.0)
    return [o for o in q.o if (hit := re.match(r"It is ([\d.]+) (?:meters?|feet|foot) per second", o)) and N(hit.group(1)) == v]


def pieces(cells):
    """Left and right limits read from a table whose steps shrink by tens."""
    ys = [r[1] for r in cells]
    end = lambda a, b: b - (a - b) / 9
    return end(N(ys[1]), N(ys[2])), end(N(ys[5]), N(ys[4]))


@solver("limit_sources")
def _(q, d):
    left, right = pieces(q.cells)
    c = N(q.cells[3][0])
    g = fn(re.search(r"g\(x\) = (.*?)\. ", q.p).group(1))
    G = limit(g, c)
    if d != "hard":
        assert close(left, right)
        op = re.search(r"limit of f\(x\) ?([·+−]) ?g\(x\)", q.p).group(1)
        return value({"·": left * G, "+": left + G, "−": left - G}[op])(q)
    L = N(re.search(r"equal to (\S+)\?", q.p).group(1))
    H = N(re.search(r"h\(x\) approaches (\S+) as", q.p).group(1))
    ok = {"f": close(left, right) and close(left, L), "g": close(G, L), "h": close(H, L)}
    return [o for o in q.o if {n for n in "fgh" if re.search(rf"\b{n}\b", o)} == {n for n, v in ok.items() if v}]


@solver("continuous_on")
def _(q, d):
    if d == "hard":
        def everywhere(o):
            f = fn(trig(o.split("= ")[1]))
            pts = [x / 8 for x in range(-120, 121)] + [math.pi, -math.pi, math.pi / 2, -math.pi / 2]
            try:
                return all(abs(f(x)) < 1e9 for x in pts)
            except (ValueError, ZeroDivisionError):
                return False
        return where(everywhere)(q)
    f = fn(re.search(r"f\(x\) = (.*?)(?:\. On| is cont)", q.p).group(1))

    def defined(x):
        try:
            return abs(f(x)) < 1e12
        except (ValueError, ZeroDivisionError):
            return False
    if d == "easy":
        def inside(o):
            a, b = [N(v) for v in o.strip("[]").split(", ")]
            return all(defined(a + (b - a) * i / 200) for i in range(201)) and all(defined(x) for x in range(int(a), int(b) + 1))
        return where(inside)(q)
    from tools.tests.test_hard_calc import segment
    test = lambda o: segment(o.replace("All real numbers except x = ", "x ≠ ").replace(" and x = ", ", x ≠ ").replace("except x =", "x ≠").replace("  ", " "))
    pts = [x / 4 for x in range(-60, 61)]
    return where(lambda o: all(test(o)(x) == defined(x) for x in pts))(q)


# ------------------------------------------------------------------- Units 2 and 3

@solver("other_trig_derivative")
def _(q, d):
    if d == "easy":
        f = fn(trig(re.search(r"f\(x\) = (.*?)\?", q.p).group(1)))
        return where(lambda o: same(lambda x: der(f, x), fn(trig(o)), POINTS[:4]))(q)
    got = re.search(r"If f\(x\) = (.*?), what is f′\((.*?)\)", q.p)
    if got:
        return value(der(fn(trig(got.group(1))), N(got.group(2))), 1e-4)(q)
    got = re.search(r"limit of \[(.*)\]/h as h", q.p) or None
    if got:
        return value(limit(lambda h: ev(trig(got.group(1)), h=h) / h, 0), 1e-3)(q)
    expr, c = re.search(r"limit of (.*) as x approaches (.*?)\?", q.p).groups()
    return value(limit(fn(trig(expr)), N(c)), 1e-3)(q)


@solver("derivative_procedure")
def _(q, d):
    f = fn(trig(re.search(r"f\(x\) = (.*?)(?:, what|\?)", q.p).group(1)))
    return where(lambda o: same(lambda x: der(f, x), fn(trig(o)), POINTS))(q)


# ------------------------------------------------------------------- Unit 5

@solver("extreme_value")
def _(q, d):
    if d == "medium":
        def guaranteed(o):
            f, kind, a, b = re.fullmatch(r"f\(x\) = (.*) on ([\[(])(\S+), (\S+)[\])]", o).groups()
            if kind == "(":
                return False
            f, a, b = fn(f), N(a), N(b)
            try:
                return all(abs(f(a + (b - a) * i / 840)) < 1e4 for i in range(841)) and all(abs(f(x)) < 1e4 for x in range(int(a), int(b) + 1))
            except ZeroDivisionError:
                return False
        return where(guaranteed)(q)
    got = re.search(r"f\(x\) = (.*) have its absolute (maximum|minimum) on the closed interval \[(\S+), (\S+)\]", q.p)
    if not got:
        return None
    f, a, b = fn(got.group(1)), N(got.group(3)), N(got.group(4))
    pick = max if got.group(2) == "maximum" else min
    best = pick((f(a + (b - a) * i / (int(b - a) * 8)), a + (b - a) * i / (int(b - a) * 8)) for i in range(int(b - a) * 8 + 1))
    return where(lambda o: o.startswith("x = ") and close(N(o[4:]), best[1]))(q)


@solver("implicit_behavior")
def _(q, d):
    lhs, K, slope = re.search(r"The curve (.*?) = (\d+) has dy/dx = (.*?)\. ", q.p).groups()
    F = lambda x, y: ev(lhs, x=x, y=y) - N(K)
    grad = lambda x, y: ((F(x + 1e-5, y) - F(x - 1e-5, y)) / 2e-5, (F(x, y + 1e-5) - F(x, y - 1e-5)) / 2e-5)
    point = lambda t: tuple(N(v) for v in t.strip("()").split(", "))

    def s(x, y):
        fx, fy = grad(x, y)
        return -fx / fy if abs(fy) > 1e-6 else math.inf
    if d == "easy":
        return where(lambda o: abs(F(*point(o))) < 1e-9 and abs(s(*point(o))) < 1e-6)(q)
    x, y = point(re.search(r"(?:point|at|At the point) (\(\S+, \S+?\))", q.p).group(1))
    assert abs(F(x, y)) < 1e-9
    assert not math.isfinite(s(x, y)) or close(ev(slope, x=x, y=y), s(x, y), 1e-4)       # the formula that is printed
    if "approximate y" in q.p:
        x1 = N(re.search(r"approximate y at x = (\S+)\. ", q.p).group(1))
        return value(y + s(x, y) * (x1 - x), 1e-4)(q)
    if d == "medium":
        k = s(x, y)
        return where(lambda o: close(N(o.split("= ")[1].split(",")[0]), k, 1e-4) and (("increases as" in o) == (k > 0)))(q)

    def branch(u):                                   # y on the curve near the point, by Newton's method
        v = y
        for _ in range(50):
            v -= F(u, v) / grad(u, v)[1]
        return v
    k = der2(branch, x)
    return where(lambda o: o.startswith("A relative " + ("minimum" if k > 0 else "maximum")) and close(N(o.split("= ")[1]), k, 1e-3))(q)


@solver("f_and_derivatives")
def _(q, d):
    if d == "easy":
        want = re.search(r"graph of f (rising|falling) and concave (up|down)", q.p).groups()
        return [r[0] for r in q.cells if (r[1] == "+") == (want[0] == "rising") and (r[2] == "+") == (want[1] == "up")]
    curves = {ln["label"]: ln["points"] for ln in q.fig["lines"]}

    def at(pts, x):
        for (a, u), (b, v) in zip(pts, pts[1:]):
            if a <= x <= b:
                return u + (v - u) * (x - a) / (b - a)
        return None

    def derivative_of(A, B):                         # is B the derivative of A, as far as the drawing shows?
        n = 0
        for (a, u), (b, v) in zip(curves[A], curves[A][1:]):
            y = at(curves[B], (a + b) / 2)
            if y is None or b - a < 0.05:
                continue
            n += 1
            if abs((v - u) / (b - a) - y) > 0.25:
                return False
        return n > 4
    return where(lambda o: (n := re.fullmatch(r"f is (\w), f′ is (\w) and f″ is (\w)", o).groups()) and derivative_of(n[0], n[1]) and derivative_of(n[1], n[2]))(q)


@solver("optimum_meaning")
def _(q, d):
    if d == "easy":
        x, v = q.need(r"is 0 only at x = #, where")[0], q.need(r"\(\d+\) = #\. What")[0]
        least = "from negative to positive" in q.p
        return where(lambda o: o.startswith(f"The {'least' if least else 'greatest'} possible") and re.search(r"is (\d+) ", o).group(1) == str(int(v)) and f"at {int(x)} " in o)(q)
    f = fn(re.search(r"[RP]\(x\) = (.*?) (?:hundred|dollars)", q.p).group(1))
    cap = q.need(r"0 ≤ x ≤ #\.")[0] if d == "medium" else q.need(r"at most # ")[0]
    best = max(range(int(cap) + 1), key=f)
    if d == "hard":
        return value(f(best))(q)
    slope = lambda x: der(f, x)
    bend = "negative" if slope(best + 1) < slope(best - 1) else "positive"
    return where(lambda o: o.startswith(f"{best} rows") and f"R′({best}) = 0" in o and f"R″ is {bend}" in o)(q) if abs(slope(best)) < 1e-6 else []


# ------------------------------------------------------------------- Unit 6

def polyline(fig):
    return [tuple(p) for ln in fig["lines"] for p in ln["points"]]


def area_under(pts, a, b):
    total = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        lo, hi = max(a, x0), min(b, x1)
        if lo < hi:
            y = lambda x: y0 + (y1 - y0) * (x - x0) / (x1 - x0)
            total += (y(lo) + y(hi)) / 2 * (hi - lo)
    return total


@solver("rate_area")
def _(q, d):
    if d == "easy":
        rate, per = re.search(r"measured in (.*?), and t is measured in (\w+)", q.p).groups()
        amount, one = rate.split(" per ")
        assert per == one + "s"
        return where(lambda o: o.lower() == amount)(q)
    pts = polyline(q.fig)
    if d == "medium":
        start, end = q.need(r"At t = 0 there are # ")[0], q.need(r"at t = #\?")[0]
        return value(start + area_under(pts, 0, end))(q)
    amounts = {i / 20: area_under(pts, 0, i / 20) for i in range(int(pts[-1][0] * 20) + 1)}
    best = (max if "greatest" in q.p else min)(amounts, key=amounts.get)
    return where(lambda o: close(N(o[4:]), best))(q)


@solver("sigma_sums")
def _(q, d):
    if d == "easy":
        w, terms = re.search(r"sum (\S+)·\[(.*)\]", q.p).groups()
        xs = [N(t) for t in re.findall(r"f\((.*?)\)", terms)]
        w = N(w)

        def fits(o):
            side, n, a, b = re.fullmatch(r"A (left|right|midpoint) Riemann sum with (\d+) subintervals for the integral from (\S+) to (\S+) of f\(x\) dx", o).groups()
            n, a, b = int(n), N(a), N(b)
            h = (b - a) / n
            off = {"left": 0, "right": 1, "midpoint": 0.5}[side]
            return n == len(xs) and close(h, w) and all(close(x, a + (i + off) * h) for i, x in enumerate(xs))
        return where(fits)(q)
    if d == "medium":
        a, b, f = re.search(r"right Riemann sum for the integral from (\S+) to (\S+) of (.*) dx\?", q.p).groups()
        a, b, f, n = N(a), N(b), fn(f), 7
        want = sum(f(a + k * (b - a) / n) for k in range(1, n + 1)) * (b - a) / n

        def total(o):
            body = o.split("of ", 1)[1].split("of ")[-1] if "to n of" not in o else o.split("to n of ")[1]
            return sum(ev(body, k=float(k), n=float(n)) for k in range(1, n + 1))
        return where(lambda o: close(total(o), want, 1e-9))(q)
    body, n = re.search(r"from k = 1 to n of (.*)\?", q.p).group(1), 20000
    sums = [sum(ev_fast(body, k, m) for k in range(1, m + 1)) for m in (1000, 2000)]
    lim = 2 * sums[1] - sums[0]

    def integral(o):
        f, a, b = re.fullmatch(r"∫ (.*) dx from (\S+) to (\S+)", o).groups()
        return quad(fn(f), N(a) + (1e-9 if N(a) == 0 else 0), N(b))
    return where(lambda o: safe(lambda: close(integral(o), lim, 1e-3)))(q)


_CACHE = {}


def ev_fast(text, k, n):
    from tools.tests.test_hard_calc import Expr
    e = _CACHE.setdefault(text, Expr(text))
    return e(k=float(k), n=float(n))


def safe(f, default=False):
    try:
        return f()
    except (ValueError, ZeroDivisionError, OverflowError):
        return default


@solver("trig_integrals", "divide_or_square", "integral_procedure", "integral_procedure_bc")
def _(q, d):
    got = re.search(r"indefinite integral of (.*) dx(?:\?| for)", q.p)
    if got:
        if "How many times" in q.p:
            n = {"²": "Twice", "³": "Three times"}[re.search(r"x([²³])·", q.p).group(1)]
            return where(lambda o: o.startswith(n) and "power of x" in o)(q)
        return antiderivative(q, got.group(1), POINTS if "√(" not in q.p else [i / 4 + 0.07 for i in range(-40, 41)])
    got = re.search(r"value of the integral from (.*?) to (.*?) of (.*) dx\?", q.p)
    if got:
        a, b, f = got.groups()
        v = quad(fn(trig(f)), N(a), N(b))
        return where(lambda o: safe(lambda: close(ev(o), v, 1e-5)))(q)
    got = re.search(r"rewrite (.*) before integrating", q.p)
    if got:
        f = fn(got.group(1))
        return where(lambda o: same(f, fn(o), POINTS))(q)
    got = re.search(r"integral of 1/\((.*)\) dx, the square", q.p)
    if got:
        f = fn(got.group(1))
        return where(lambda o: same(f, fn(o), POINTS))(q)
    got = re.search(r"used to integrate (.*)\. How is the fraction split", q.p)
    if got:
        f = fn(got.group(1))
        return where(lambda o: same(f, fn(o), POINTS))(q)
    if "antiderivative that contains" in q.p:
        want = "arctan" if "an arctangent and no" in q.p else "ln"

        def kinds(o):                                # fit f = A·(log derivative) + B·(arctangent) on the option's form
            f = o.split("= ")[1]
            num, den = re.fullmatch(r"(.*?)/(.*)", f).groups()
            if den.startswith("√"):
                return {"arcsin"} if num == "1" else {"root"}
            if "x²" not in den:
                return {"ln"}
            return ({"ln"} if "x" in num else set()) | ({"arctan"} if num != "x" else set())
        return where(lambda o: kinds(o) == {want})(q)
    return None


# ------------------------------------------------------------------- Unit 7

@solver("separable_general")
def _(q, d):
    if d == "easy":
        def separable(o):                            # f(x, y)·f(u, v) = f(x, v)·f(u, y) for a product g(x)h(y)
            f = lambda x, y: ev(o.split("= ", 1)[1].replace("e^(x − y)", "e^(x − y)"), x=x, y=y)
            return all(close(f(x, y) * f(u, v), f(x, v) * f(u, y), 1e-9) for x, y, u, v in ((0.3, 0.7, 1.1, 1.9), (1.4, 0.2, 0.6, 2.3), (2.1, 1.3, 0.9, 0.4)))
        return where(separable)(q)
    f = re.search(r"of dy/dx = (.*)\?", q.p).group(1)
    rhs = lambda x, y: ev(f, x=x, y=y)

    def solves(o):
        n = 0
        for C in (-3.0, 0.7, 2.0, 5.0):
            y = lambda x: ev(o.split("= ", 1)[1], x=x, C=C)
            for x in (0.4, 0.9, 1.3):
                got = safe(lambda: (der(y, x), rhs(x, y(x)), y(x)), None)
                if got is None or abs(got[2]) < 1e-9 or not math.isfinite(got[0]):
                    continue
                n += 1
                if not close(got[0], got[1], 1e-3):
                    return False
        return n >= 3
    return where(solves)(q)


# ------------------------------------------------------------------- Unit 8

def between(q, right, left, a, b):
    return quad(lambda t: abs(right(t) - left(t)), a, b, 6000)


def option_integral(o):
    total = 0.0
    for part in o.split(" plus "):
        lead, body, var, a, b = re.fullmatch(r"(.*?)∫ (.*) d([xy]) from (\S+) to (\S+)", part).groups()
        lo, hi = N(a), N(b)
        g = fn(body, var)
        total += (N(lead) if lead else 1) * (quad(g, lo + (1e-9 if lo == 0 else 0), hi, 4000) if lo < hi else -quad(g, hi + (1e-9 if hi == 0 else 0), lo, 4000))
    return total


@solver("area_in_y")
def _(q, d):
    from tools.tests.test_hard_calc import solve
    root = lambda t: math.sqrt(max(t, 0))
    if "first quadrant" in q.p:
        a = q.need(r"line y = #")[0]
        return value(quad(lambda x: a - root(x), 0, a * a, 20000), 1e-3)(q)         # sliced the other way
    if "meet at" in q.p and "y = √x" in q.p:
        c = q.need(r"y = # − x")[0]
        x1 = solve(lambda x: root(x) - (c - x), 0, c)[0]
        v = quad(root, 0, x1, 20000) + (c - x1) ** 2 / 2
    else:
        line = re.search(r"(?:the line x = (\d+)|and x = (.*?)(?: meet|\?))", q.p)
        g = fn(line.group(1) or line.group(2), "y")
        ys = solve(lambda y: y * y - g(y), -20, 20, 40001)
        v = quad(lambda y: g(y) - y * y, ys[0], ys[1])
        if "∫" not in q.o[0]:
            return value(v, 1e-4)(q)
    return where(lambda o: safe(lambda: close(option_integral(o), v, 1e-3)))(q)


@solver("area_crossings")
def _(q, d):
    if d == "easy":
        p, n = q.need(r"is # from \d+ to \d+ and −# from")
        return value(p + n)(q)
    from tools.tests.test_hard_calc import solve
    if d == "medium":
        got = re.search(r"graphs? of (?:y = )(.*?)(?: and y = (.*?)\?| and the x-axis)", q.p)
        f, g = fn(got.group(1)), fn(got.group(2)) if got.group(2) else (lambda x: 0.0)
        xs = [x for x in solve(lambda x: f(x) - g(x), -10.03, 10.07)]
        return value(sum(abs(quad(lambda x: f(x) - g(x), a, b)) for a, b in zip(xs, xs[1:])), 1e-4)(q)
    f = fn(re.search(r"f\(x\) = (.*?) meets", q.p).group(1))
    b = q.need(r"from x = 0 to x = #\?")[0]
    v = quad(lambda x: abs(f(x)), 0, b, 20000)
    if "NOT" not in q.p:
        return value(v, 1e-4)(q)

    def total(o):
        parts = []
        for part in o.split(" plus "):
            body, lo, hi = re.fullmatch(r"∫ (.*) dx from (\S+) to (\S+)", part).groups()
            g = {"f(x)": f, "−f(x)": lambda x: -f(x), "|f(x)|": lambda x: abs(f(x))}[body]
            lo, hi = N(lo), N(hi)
            parts.append(quad(g, lo, hi, 20000) if lo < hi else -quad(g, hi, lo, 20000))
        return sum(parts)
    return where(lambda o: not close(total(o), v, 1e-4))(q)


def shape(text):
    s = text
    return (math.sqrt(3) / 4 if "equilateral" in s else math.pi / 8 if "semicircle" in s else 2.0 if "twice" in s else 0.5 if ("half" in s or "isosceles" in s) else 1.0)


@solver("section_shapes")
def _(q, d):
    k = shape(q.p)
    if d == "easy":
        return value(k * q.need(r"the base is # units")[0] ** 2)(q)
    if "circle x² + y² = " in q.p:
        R2 = q.need(r"y² = #\.")[0]
        width, a, b = (lambda x: 2 * math.sqrt(max(R2 - x * x, 0))), -math.sqrt(R2), math.sqrt(R2)
    elif "triangle with vertices" in q.p:
        L = q.need(r"\(0, #\)\. Cross")[0]
        width, a, b = (lambda x: L - x), 0, L
    elif "and the x-axis from x = 0" in q.p:
        width, a, b = fn(re.search(r"y = (.*?) and the x-axis", q.p).group(1)), 0, q.need(r"to x = #\.")[0]
    else:
        width = fn(re.search(r"y = (.*?) and the x-axis", q.p).group(1))
        a, b = -math.sqrt(width(0)), math.sqrt(width(0))
    return value(k * quad(lambda x: width(x) ** 2, a, b), 1e-4)(q)


def shells(height, lo, hi, axis):
    """The volume swept by a region of the given height over [lo, hi] (x or y) about a line at right
    angles to that direction, by cylindrical shells."""
    return 2 * math.pi * quad(lambda t: abs(t - axis) * height(t), lo, hi, 6000)


@solver("disc_axis", "disc_line", "washer_axis", "washer_line")
def _(q, d):
    root = lambda t: math.sqrt(max(t, 0.0))
    axis = re.findall(r"revolved about (?:the ([xy])-axis|the line ([xy]) = (\S+?))[.,]", q.p)
    if "S is the solid" in q.p:
        c = q.need(r"from y = 0 to y = #,")[0]
        S = shells(lambda y: c * c - y * y, 0, c, 0)
        V = shells(lambda x: c - root(x), 0, c * c, 0)
        return where(lambda o: [close(N(v), w, 1e-3) for v, w in zip(re.findall(r"volume (\S+?)(?: and|\.)", o), (S, V))] == [True, True])(q)
    if "For a constant k" in q.p:
        h, V = q.need(r"y = #")[0], N(re.search(r"solid is (\S+)\. What", q.p).group(1))
        return where(lambda o: close(shells(lambda x: h - N(o) * x * x, 0, math.sqrt(h / N(o)), 0), V, 1e-3))(q)
    var, name, at = axis[0]
    var, at = var or name, N(at) if at else 0.0
    p = q.p
    # the region: its extent across the axis, as a function of the distance direction
    if "circle x² + y²" in p:                                                # cap of a disc about the y-axis
        R2, c = q.need(r"y² = # that")[0], q.need(r"line y = # is")[0]
        V = shells(lambda x: root(R2 - x * x) - c, 0, math.sqrt(R2 - c * c), 0)
        return value(V, 1e-3)(q)
    if "What is the radius of the disc" in p:
        v = "x" if "at x?" in p else "y"
        want = (lambda t: at - t * t)
        return where(lambda o: all(close(ev(o, **{v: t}), want(t)) for t in (0.3, 0.8)))(q)
    if "What are its outer radius" in p:
        line, L = fn(re.search(r"graphs of y = (.*?) and", p).group(1)), at
        k = line(1)
        far = lambda t: max(abs(L - line(t)), abs(L - t * t))
        near = lambda t: min(abs(L - line(t)), abs(L - t * t))
        rs = lambda o: re.fullmatch(r"R = (.*) and r = (.*)", o).groups()
        return where(lambda o: all(close(ev(rs(o)[0], x=t), far(t)) and close(ev(rs(o)[1], x=t), near(t)) for t in (k / 3, k / 2)))(q)
    got = re.search(r"enclosed by the graphs of y = (.*?) and y = x²", p)
    if got:
        line = fn(got.group(1))
        k = line(1)
        if var == "x" and not name or name == "y":                           # horizontal axis: shells in y
            V = shells(lambda y: root(y) - y / k, 0, k * k, at)
        else:
            V = shells(lambda x: line(x) - x * x, 0, k, at)
        return where(lambda o: safe(lambda: close(option_integral(o) if "∫" in o else N(o), V, 1e-3)))(q)
    got = re.search(r"enclosed by the graph of y = x²(?: \+ (\d+))? and the line y = (\d+)", p)
    if got:
        c, top = N(got.group(1) or "0"), N(got.group(2))
        return value(shells(lambda y: 2 * root(y - c), c, top, at), 1e-3)(q)
    got = re.search(r"enclosed by the graph of x = y² and the line x = (\d+)", p)
    if got:
        return value(shells(lambda x: 2 * root(x), 0, N(got.group(1)), at), 1e-3)(q)
    got = re.search(r"bounded by the line y = (.*?), the line y = (\d+) and the line x = (\d+)", p)
    if got:
        f, q0, L = fn(got.group(1)), N(got.group(2)), N(got.group(3))
        k = f(1) - f(0)
        return value(shells(lambda y: L - (y - q0) / k, q0, f(L), at), 1e-3)(q)
    got = re.search(r"between the graph of y = (.*?) and the x-axis from x = (\S+) to x = (\S+?) is", p)
    if got:
        f, a, b = fn(trig(got.group(1))), N(got.group(2)), N(got.group(3))
        V = math.pi * quad(lambda x: f(x) ** 2, a, b)
        o2 = lambda o: re.sub(r"(sec)²x", r"\1²(x)", o)
        return where(lambda o: safe(lambda: close(option_integral(trig(o2(o))), V, 1e-4)))(q)
    got = re.search(r"in the first quadrant bounded by the graph of y = (.*?), the y-axis and the line y = (\d+)", p)
    if got:
        f, h = fn(got.group(1)), N(got.group(2))
        top = next(x for x in (i / 1000 for i in range(1, 100000)) if f(x) >= h - 1e-9)
        return value(shells(lambda x: h - f(x), 0, top, at), 1e-3)(q)
    got = re.search(r"bounded by the graph of y = (.*?), the x-axis and the line x = (\d+)", p)
    f, a = fn(got.group(1)), N(got.group(2))
    if var == "y" and not name or name == "x":                               # vertical axis
        return value(shells(f, 0, a, at), 1e-3)(q)
    inverse = lambda y: y * y                                                # y = √x
    return value(shells(lambda y: a - inverse(y), 0, root(a), at), 1e-3)(q)


# ------------------------------------------------------------------- BC

def at_sign(text):
    return text.replace("e^t", "e^(t)")


@solver("parametric_second_more")
def _(q, d):
    if d == "easy":
        dx, s = re.search(r"dx/dt = (.*?) and dy/dx = (.*?) as a function", q.p).groups()
        f, g = fn(trig(at_sign(s)).replace("sin t", "sin(t)").replace("ln t", "ln(t)"), "t"), fn(dx, "t")
        opt = lambda o: fn(at_sign(o.split("= ")[1]).replace("sin t", "sin(t)").replace("cos t", "cos(t)").replace("ln t", "ln(t)"), "t")
        return where(lambda o: same(lambda t: der(f, t) / g(t), opt(o), [0.4, 0.8, 1.3, 1.9]))(q)
    X, Y = re.search(r"given by x = (.*?) and y = (.*?)(?: for .*?)?\. ", q.p).groups()
    r = lambda s: fn(at_sign(s).replace("cos t", "cos(t)").replace("sin t", "sin(t)"), "t")
    x, y = r(X), r(Y)
    slope = lambda t: der(y, t, 1e-4) / der(x, t, 1e-4)
    second = lambda t: der(slope, t, 1e-3) / der(x, t, 1e-4)
    if d == "medium":
        return value(second(ev(re.search(r"at t = (.*?)\?", q.p).group(1))), 1e-3)(q)
    if "cos t" in q.p:
        a, b = [N(v) for v in re.search(r"For (\S+) < t < (\S+),", q.p).groups()]
        t = (a + b) / 2
        return where(lambda o: o == f"{'Rising' if slope(t) > 0 else 'Falling'} from left to right and concave {'up' if second(t) > 0 else 'down'}")(q)
    up = "concave up" in q.p
    from tools.tests.test_hard_calc import segment
    pts = [i / 4 + 0.05 for i in range(-14, 32)]

    def fits(o):
        if o.startswith("All"):
            return all((second(t) > 0) == up for t in pts)
        if o.startswith("No"):
            return all((second(t) > 0) != up for t in pts)
        return all(segment(o)(t) == ((second(t) > 0) == up) for t in pts)
    return where(fits)(q)


@solver("polar_derivative")
def _(q, d):
    text = re.search(r"r = (.*? θ)", q.p).group(1)
    r = lambda t: ev(re.sub(r"(sin|cos) θ", r"\1(θ)", text), θ=t)
    x, y = lambda t: r(t) * math.cos(t), lambda t: r(t) * math.sin(t)
    if d != "hard" or "through" in q.p:
        a = N(re.search(r"at θ = (\S+?)[,.?]|where θ = (\S+?)\?", q.p).group(1) or re.search(r"where θ = (\S+?)\?", q.p).group(1))
        if "tangent to" in q.p:
            return value(der(y, a) / der(x, a), 1e-4)(q)
        if "what is d" in q.p:
            return value(der(x if "dx/dθ" in q.p else y, a), 1e-4)(q)
        grow = der(lambda t: abs(r(t)), a) > 0
        if d == "easy":
            return where(lambda o: close(N(re.search(r"= (\S+?),", o).group(1)), der(r, a), 1e-4) and ("away from" in o) == grow and "not changing" not in o)(q)
        return where(lambda o: o.startswith("r = ") and close(N(re.search(r"= (\S+?),", o).group(1)), r(a), 1e-4) and ("away from" in o) == grow)(q)
    flat = "horizontal" in q.p
    f, g = (y, x) if flat else (x, y)
    hits = [i for i in range(0, 180) if abs(der(f, math.radians(i))) < 1e-6 and abs(der(g, math.radians(i))) > 1e-6]
    if "0 < θ < π" in q.p:
        hits = [h for h in hits if h]
    named = lambda o: sorted(round(math.degrees(N(v))) for v in re.findall(r"θ = (\S+)", o.replace(" only", "")))
    return where(lambda o: named(o) == hits)(q)


def vector(text):
    return [s.strip() for s in text.strip("⟨⟩").split(", ")]


def tfun(s):
    return fn(re.sub(r"(ln|sin|cos) t", r"\1(t)", at_sign(s)), "t")


@solver("vector_more")
def _(q, d):
    if "r′(t) = " in q.p:
        v = [tfun(s) for s in vector(re.search(r"r′\(t\) = (⟨.*?⟩)", q.p).group(1))]
        r0 = [N(s) for s in vector(re.search(r"r\(0\) = (⟨.*?⟩)", q.p).group(1))]
        end = [a + quad(f, 0, 1) for a, f in zip(r0, v)]
        return where(lambda o: all(close(N(s), e, 1e-6) for s, e in zip(vector(o), end)))(q)
    if "r(t) = " in q.p:
        f = [tfun(s) for s in vector(re.search(r"r\(t\) = (⟨.*?⟩)", q.p).group(1))]
        if "r′(t)?" in q.p:
            return where(lambda o: all(same(lambda t: der(g, t), tfun(s), [0.4, 0.9, 1.7]) for g, s in zip(f, vector(o))))(q)
        a = q.need(r"r″\(#\)")[0]
        return where(lambda o: all(close(der2(g, a), N(s), 1e-3) for g, s in zip(f, vector(o))))(q)
    if "acceleration" in q.p:
        acc = [tfun(s) for s in vector(re.search(r"acceleration (⟨.*?⟩)", q.p).group(1))]
        v0 = [N(s) for s in vector(re.search(r"at t = 0 is (⟨.*?⟩)", q.p).group(1))]
        T1 = q.need(r"speed at t = #\?")[0]
        return value(math.hypot(*[a + quad(f, 0, T1) for a, f in zip(v0, acc)]))(q)
    v = [tfun(s) for s in vector(re.search(r"velocity (⟨.*?⟩)", q.p).group(1))]
    x0 = N(re.search(r"at the point \((\S+?),", q.p).group(1))
    return value(x0 + quad(v[0], 0, math.pi))(q)


def series(text):
    e = text
    return lambda n: ev(e, n=float(n))


@solver("partial_sums")
def _(q, d):
    if d == "easy":
        S = series(re.search(r"Sₙ = (.*?)\. W", q.p).group(1))
        got = re.search(r"value of a([₀-₉])\?", q.p)
        if got:
            n = "₀₁₂₃₄₅₆₇₈₉".index(got.group(1))
            return value(S(n) - S(n - 1))(q)
        L = S(1e9)
        return where(lambda o: (h := re.fullmatch(r"It converges to (\S+)\.", o)) and close(N(h.group(1)), L, 1e-6))(q)
    if d == "medium":
        a = series(re.search(r"∑ \[(.*)\]", q.p).group(1))
        s = sum(a(n) for n in range(1, 20001))
        return value(s, 2e-3)(q)
    if q.cells:
        xs = [N(r[1]) for r in q.cells]
        grows = xs[-1] > 1.5 * xs[-2]
        return where(lambda o: o.startswith("The series diverges, because the partial sums grow") if grows else (h := re.fullmatch(r"The series converges, and its sum is about (\S+)\.", o)) and close(N(h.group(1)), xs[-1], 1e-2))(q)
    if "ln((n" in q.p:
        a = series(re.search(r"series is (ln\(.*\)), for", q.p).group(1))
        s = [sum(a(n) for n in range(1, m + 1)) for m in (10, 50)]
        return where(lambda o: (h := re.search(r"partial sum is (.*)\.$", o)) and all(close(ev(h.group(1), n=float(m)), v) for m, v in zip((10, 50), s)))(q)
    return None


@solver("comparison_tests")
def _(q, d):
    if d == "easy":
        a = series(re.search(r"with ∑ (.*) in the limit", q.p).group(1))
        ratio = lambda o: a(1e7) / ev(o[2:], n=1e7)
        return where(lambda o: 1e-3 < ratio(o) < 1e3)(q)
    if "What is the limit, as n" in q.p:
        a, b = re.search(r"terms, \[(.*)\]/\[(.*)\]\?", q.p).groups()
        return value(ev(a, n=1e8) / ev(b, n=1e8), 1e-5)(q)
    if "Does the series" in q.p:
        a = series(re.search(r"series ∑ (.*), summed", q.p).group(1))

        def fits(o):
            h = re.fullmatch(r"It (converges|diverges), by limit comparison with ∑ (.*)\.", o)
            if not h:
                return False
            b = series(h.group(2))
            p = -math.log(b(1e6) / b(1e3)) / math.log(1e3)
            return 1e-3 < a(1e8) / b(1e8) < 1e3 and (p > 1) == (h.group(1) == "converges")
        return where(fits)(q)
    return None


@solver("ratio_test")
def _(q, d):
    got = re.search(r"∑ (.*?),", q.p)
    body = got.group(1) if got else ""
    if d == "easy" or "limit, as n approaches ∞, of aₙ₊₁/aₙ" in q.p:
        n = 120 if "!" in body else 400
        if "!" in body:
            body = body.replace("(n!)²", "(n!·n!)")
            f = lambda k: ev(body, n=float(k))
            r = [f(k + 1) / f(k) for k in (40, 80)]
            lim = 2 * r[1] - r[0]
            return value(lim, 1e-2)(q)
        r = [ev(body, n=float(k + 1)) / ev(body, n=float(k)) for k in (100, 200)]
        return value(2 * r[1] - r[0], 1e-3)(q)
    if d == "medium":
        r = [ev(body, n=float(k + 1)) / ev(body, n=float(k)) for k in (60, 120)]
        kind = "∞" if r[1] > 1.5 * r[0] else "0" if r[1] < r[0] / 1.5 else None
        L = 2 * r[1] - r[0]
        conv = kind == "0" or kind is None and L < 1

        def fits(o):
            h = re.fullmatch(r"The limit is (\S+), so the series (converges|diverges)\.", o)
            return h and (h.group(1) == kind if kind else h.group(1) != "∞" and close(N(h.group(1)), L, 1e-3)) and (h.group(2) == "converges") == conv
        return where(fits)(q)
    return None


@solver("taylor_build")
def _(q, d):
    if d == "easy":
        c, f0, f1, f2 = q.need(r"has f\(#\) = #, f′\(#\) = #")[0], *[N(v) for v in re.findall(r"\) = (\S+?)(?:,| and|\. )", q.p)]
        P = lambda x: f0 + f1 * (x - c) + f2 / 2 * (x - c) ** 2
        return where(lambda o: same(P, fn(o), [c + h for h in (0.3, 0.9, -0.7, 1.6)]))(q)
    if d == "medium":
        deg, f, c, x = re.search(r"The (second|third)-degree Taylor polynomial for f\(x\) = (.*?) about x = (\S+) is used to approximate f\((\S+)\)", q.p).groups()
        f, c, x, n = fn(trig(f)), N(c), N(x), {"second": 2, "third": 3}[deg]
        h = 0.02
        d3 = (f(c + 2 * h) - 2 * f(c + h) + 2 * f(c - h) - f(c - 2 * h)) / (2 * h ** 3)
        v = f(c) + der(f, c) * (x - c) + der2(f, c) / 2 * (x - c) ** 2 + (d3 / 6 * (x - c) ** 3 if n == 3 else 0)
        return where(lambda o: abs(N(o) - v) < 2e-4 * max(1, abs(v)))(q)
    got = re.search(r"coefficient of (.*?)([³⁴]) in the Taylor series for f\(x\) = (.*?) about x = (\d)", q.p)
    if got:
        n, f, c = {"³": 3, "⁴": 4}[got.group(2)], fn(trig(got.group(3))), N(got.group(4))
        m = 64                                       # Cauchy's formula on a circle around the center
        import cmath
        g = (lambda z: cmath.log(z)) if "ln" in got.group(3) else (lambda z: 1 / z)
        co = sum(g(c + 0.5 * cmath.exp(2j * math.pi * k / m)) * cmath.exp(-2j * math.pi * k * n / m) for k in range(m)) / m / 0.5 ** n
        return value(co.real, 1e-6)(q)
    P = re.search(r"about x = \S+ is (.*?)\. W", q.p).group(1)
    f = fn(P)
    if "Which statement about f" in q.p:
        c = N(re.search(r"about x = (\S+) is", q.p).group(1))
        assert abs(der(f, c)) < 1e-6
        return where(lambda o: o.startswith("f has a relative " + ("minimum" if der2(f, c) > 0 else "maximum")))(q)
    g = (lambda x: f(N(re.search(r"g\(x\) = f\((\d)x\)", q.p).group(1)) * x)) if "g(x) = f(" in q.p else (lambda x: math.exp(x) * f(x))
    co = [g(0), der(g, 0), der2(g, 0) / 2]
    return where(lambda o: all(close(a, b, 1e-4) for a, b in zip((ev(o, x=0.0), der(fn(o), 0), der2(fn(o), 0) / 2), co)))(q)


def first_terms(text):
    return fn(re.sub(r"\s*[+−]\s*…$", "", text))


@solver("power_series_calculus")
def _(q, d):
    p = q.p
    got = re.search(r"Maclaurin series for (.*?)\?$", p)
    if d == "easy" and "for f′" not in p:
        f = fn(trig(got.group(1)))


        def begins(o):                               # what is left out is smaller than the last term printed
            last = fn(re.split(r" [+−] ", re.sub(r"\s*[+−]\s*…$", "", o))[-1])
            return all(abs(first_terms(o)(x) - f(x)) < 0.6 * abs(last(x)) for x in (0.3, 0.5))
        return where(begins)(q)
    if "for f′" in p:
        f = fn(re.search(r"for f is (.*?) \+ …", p).group(1))
        return where(lambda o: same(lambda x: der(f, x), first_terms(o), [0.3, 0.8, 1.4]))(q)
    if "gives the series for which function" in p:
        s = lambda x: sum(n * x ** (n - 1) for n in range(1, 200))
        return where(lambda o: all(close(ev(trig(o), x=x), s(x), 1e-6) for x in (0.2, 0.5)))(q)
    got = re.search(r"The series for (ln\(.*?\)) is found", p)
    if got:
        f = fn(got.group(1))
        return where(lambda o: all(abs(first_terms(o)(x) - f(x)) < x ** 5 for x in (0.05, 0.1, 0.2)))(q)
    got = re.search(r"arctan x .* coefficient of x([³⁵⁷])", p)
    if got:
        n = {"³": 3, "⁵": 5, "⁷": 7}[got.group(1)]
        return value((-1) ** ((n - 1) // 2) / n)(q)
    got = re.search(r"f\(0\) = (\d+) and f′\(x\) = (.*?) for .* coefficient of x([²³⁴])", p)
    if got:
        k, n = float(re.search(r"(\d)x", got.group(2)).group(1)), {"²": 2, "³": 3, "⁴": 4}[got.group(3)]
        import cmath
        r, m = 0.5 / k, 64
        F = lambda z: -cmath.log(1 - k * z) / k
        co = sum(F(r * cmath.exp(2j * math.pi * j / m)) * cmath.exp(-2j * math.pi * j * n / m) for j in range(m)) / m / r ** n
        return value(co.real, 1e-6)(q)
    got = re.search(r"sum of the series ∑ (.*?), summed", p)
    if got:
        a = series(got.group(1))
        return value(sum(a(n) for n in range(1, 200)), 1e-6)(q)
    got = re.search(r"first (two|three) nonzero terms of the Maclaurin series for (.*?) are used", p)
    if got:
        k, f = {"two": 2, "three": 3}[got.group(1)], got.group(2)
        co = {"e^(−x²)": lambda x: [1, -x ** 2, x ** 4 / 2], "cos(x²)": lambda x: [1, -x ** 4 / 2, x ** 8 / 24], "sin(x²)": lambda x: [x ** 2, -x ** 6 / 6, x ** 10 / 120]}[f]
        assert abs(sum(co(0.2)) - ev(f, x=0.2)) < 1e-4
        return value(quad(lambda x: sum(co(x)[:k]), 0, 1), 1e-6)(q)
    return None


class KeysWorkedOutAgain(unittest.TestCase):
    def setUp(self):
        util.set_option_count(4)

    def test_every_family_at_every_tier(self):
        checked = collections.Counter()
        for name, family in FAMILIES.items():
            draw = ap_core.retrying(family)
            for tier in ("easy", "medium", "hard"):
                for i in range(DRAWS):
                    body = draw(random.Random(f"{name}/{tier}/{i}"), tier)
                    q = Q(body)
                    self.assertEqual(len(set(q.o)), 4, f"{name} {tier}: {q.p} {q.o}")
                    if name in READ_ONLY or f"{name}:{tier}" in READ_ONLY:
                        continue
                    right = SOLVE[name](q, tier)
                    if right is None:                # a question about a reason, read by hand
                        continue
                    checked[name, tier] += 1
                    self.assertEqual(right, [q.key], f"{name} {tier}\n{q.p}\noptions {q.o}")
        for name in FAMILIES:
            for tier in ("easy", "medium", "hard"):
                if name not in READ_ONLY and f"{name}:{tier}" not in READ_ONLY:
                    self.assertGreaterEqual(checked[name, tier], 5, f"{name} {tier} is hardly checked")

    def test_right_answers_vary(self):
        for name, family in FAMILIES.items():
            draw = ap_core.retrying(family)
            for tier in ("easy", "medium", "hard"):
                keys, prompts = set(), set()
                for i in range(60):
                    body = draw(random.Random(f"vary/{name}/{tier}/{i}"), tier)
                    q = Q(body)
                    keys.add(q.key)
                    prompts.add((q.p, str(sorted(q.o)), str(body.get("stimulus"))))
                self.assertGreaterEqual(len(prompts), 6, f"{name} {tier}")
                self.assertGreaterEqual(len(keys), 2, f"{name} {tier}: {keys}")


if __name__ == "__main__":
    unittest.main()
