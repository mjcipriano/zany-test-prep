"""The hard-tier teaching screens of AP Calculus AB, BC and Precalculus (hard_lessons_calc.py,
hard_lessons_precalc.py).

Every number printed in a worked example is worked out again here. A check reads the givens and the
formulas from the example's own text, computes the answers another way (numerical derivatives and
integrals, sign changes on a grid, counting), and marks each piece of text it has checked. At the end
nothing with a digit, a root or a π in it may be left unmarked, so a new number cannot slip in
unchecked.
"""
from __future__ import annotations

import difflib
import json
import math
import re
import unittest

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from tools.tests.test_hard_calc import Expr, der, der2, ode, quad, solve
from content_gen import exam_plans, hard_lessons, hard_lessons_calc, hard_lessons_precalc

EXAMS = {"apcalcab": hard_lessons_calc, "apcalcbc": hard_lessons_calc, "apprecalc": hard_lessons_precalc}
HARD = {**hard_lessons_calc.HARD, **hard_lessons_precalc.HARD}
π = math.pi
NUM = r"[−-]?\d[\d,]*(?:\.\d+)?(?:/\d+)?"
NAME = re.compile(r"[A-Za-zθ]+[₀-₉′″‴⁻¹ⁿ₋]*(\(.*\))?(/\d!)?$")       # f(2), y₁, H⁻¹(160), f″(1)/2!
FAR = 1e7


def value(text):
    return Expr(text)()


def near(a, b, tol=1e-5):
    return math.isfinite(a) and math.isfinite(b) and abs(a - b) <= tol * max(1, abs(a), abs(b))


class Shown:
    """The text of a worked example and which parts of it have been checked."""

    def __init__(self, text):
        self.text, self.marked = text, [False] * len(text)
        for hit in re.finditer(r"^\d\. ", text, re.M):
            self._mark(*hit.span())

    def _mark(self, a, b):
        self.marked[a:b] = [True] * (b - a)

    def _find(self, seg):
        at = self.text.find(seg)
        while at >= 0 and all(self.marked[at:at + len(seg)]):
            at = self.text.find(seg, at + 1)
        assert at >= 0, f"{seg!r} is not in the example (or was checked before): {self.text!r}"
        self._mark(at, at + len(seg))

    def given(self, pattern):
        """The numbers of the problem at the places marked #."""
        rx = re.escape(pattern).replace(r"\#", f"({NUM})").replace("#", f"({NUM})")
        for hit in re.finditer(rx, self.text):
            if not all(self.marked[slice(*hit.span())]):
                self._mark(*hit.span())
                got = [value(g.replace("-", "−")) for g in hit.groups()]
                return got[0] if len(got) == 1 else got
        raise AssertionError(f"{pattern!r} is not in {self.text!r}")

    def formula(self, seg):
        """A formula of the problem, to be evaluated."""
        self._find(seg)
        return Expr(seg)

    def label(self, seg):
        """A name, a unit or a given repeated in the steps: there is nothing to work out."""
        self._find(seg)

    def says(self, seg, ok):
        """Words or an inequality that a calculation has shown to be true."""
        self._find(seg)
        assert ok, f"{seg!r} is not true"

    def eq(self, seg, want=None, **env):
        """a = b ≈ c: every side that is a number has the same value, and it is `want`."""
        self._find(seg)
        sides, first = re.split(r"\s*([=≈])\s*", seg), None
        numbers = []
        for i in range(0, len(sides), 2):
            part = sides[i].strip().rstrip(".,")
            try:
                got = Expr(part)(**env)
            except (KeyError, ValueError, IndexError):
                assert NAME.match(part) or not re.search(r"\d", part), f"cannot read {part!r} in {seg!r}"
                continue
            rough = i and sides[i - 1] == "≈"
            numbers.append((got, 0.51 * 10.0 ** -len(part.split(".")[1]) if rough and "." in part else 0.51 if rough else None))
        assert len(numbers) >= (2 if want is None else 1), f"nothing to compare in {seg!r}"
        first = numbers[0][0] if want is None else want
        for got, tol in numbers:
            assert abs(got - first) <= (tol or 1e-5 * max(1, abs(first))), f"{seg!r}: {got} is not {first}"

    def same(self, seg, f, at=(0.7, 1.3, 2.9), var="x", **env):
        """The formula (all sides of an equation that can be read) agrees with f at some points."""
        self._find(seg)
        read = 0
        for part in seg.split(" = "):
            try:
                e = Expr(part)
                [e(**{**env, var: x}) for x in at]
            except (KeyError, ValueError, IndexError):
                assert NAME.match(part) or not re.search(r"\d", part), f"cannot read {part!r} in {seg!r}"
                continue
            read += 1
            for x in at:
                assert near(e(**{**env, var: x}), f(x), 1e-4), f"{part!r} at {x}: {e(**{**env, var: x})} is not {f(x)}"
        assert read, f"nothing to compare in {seg!r}"

    def done(self):
        left = "".join(" " if m and c != "\n" else c for c, m in zip(self.text, self.marked))
        stray = [line.strip() for line in left.split("\n") if re.search(r"[\d²³⁴⁵⁶⁷⁸⁹⁰¹₁-₉π√∞]", line)]
        assert not stray, f"not checked: {stray}"


CHECK = {}


def example(skill, screen):
    """Registers the check of the worked example on screen `screen` (0, 1, 2) of a skill."""
    def keep(f):
        CHECK[skill, screen] = f
        return f
    return keep


def lim(f, a, side=0, h=1e-6):
    return f(a + side * h) if side else (f(a - h) + f(a + h)) / 2


def sign(x):
    return (x > 1e-9) - (x < -1e-9)


# =================================================================== Calculus: limits

@example("limits_estimating", 1)
def _(t):
    a = t.given("x = #")
    fl, gl = t.given("f(x) → # and g(x) → #")
    fr = t.given("f(x) → #")
    t.says("f(x) − 2g(x) as x → 3", a == 3)
    left = fl - 2 * gl
    t.eq("5 − 2(−2) = 9", left)
    t.same("1 − 2k", lambda k: fr - 2 * k, var="k")
    k = (fr - left) / 2
    t.says("1 − 2k = 9", near(fr - 2 * k, left))
    t.eq("k = −4", k)
    t.eq("1 − 2(−4) = 9", left)


@example("limits_estimating", 2)
def _(t):
    p, l = t.given("As x → #, f(x) → # from the left")
    r = t.given("f(x) → # from the right")
    at = t.given("f(4) = #")
    g = t.formula("4 − x²")
    t.label("x → 0")
    t.says("4 − x², approaches 4", near(lim(lambda x: g(x=x), 0), p))
    below = all(g(x=x) < p for x in (-.5, -.1, -.001, .001, .1, .5))
    t.says("x ≠ 0, x² > 0, so 4 − x² is always less than 4", below)
    f = lambda u: l if u < p else r if u > p else at
    t.eq("7", lim(lambda x: f(g(x=x)), 0, 1))
    assert f(g(x=-1e-4)) == f(g(x=1e-4))
    x = t.given("x = #")
    t.eq("3.99", g(x=x))
    t.says("4", g(x=x) < p)


@example("limits_algebraic", 1)
def _(t):
    top = t.formula("2x² + ax + b")
    bottom = t.formula("x − 3")
    a0, L = t.given("x → # is #")
    # two equations: top(3) = 0 and top′(3)/bottom′(3) = L, solved from two trial values
    f = lambda a, b: top(x=a0, a=a, b=b)
    slope = lambda a: der(lambda x: top(x=x, a=a, b=0.0), a0)
    a = (L - slope(0)) / (slope(1) - slope(0))
    b = -f(a, 0)
    t.says("bottom → 0", bottom(x=a0) == 0)
    t.says("0 at x = 3", near(f(a, b), 0))
    t.label("x − 3 is a factor")
    c = L - 2 * a0
    t.same("(x − 3)(2x + c)", lambda x: top(x=x, a=a, b=b), c=c)
    t.eq("2(3) + c = 10", L, c=c)
    t.eq("c = 4", c)
    t.same("(x − 3)(2x + 4) = 2x² − 2x − 12", lambda x: top(x=x, a=a, b=b))
    t.eq("a = −2", a)
    t.eq("b = −12", b)
    t.eq("2(9) − 2(3) − 12 = 0", f(a, b))
    t.label("step 1")


@example("limits_algebraic", 2)
def _(t):
    a = t.given("near #")
    lo = t.formula("4x − 3")
    hi = t.formula("x² + 1")
    q = t.formula("x + 8")
    t.says("x → 2", a == 2)
    assert all(lo(x=1 + i / 50) <= hi(x=1 + i / 50) for i in range(101))
    t.eq("4(2) − 3 = 5", lo(x=a))
    t.eq("2² + 1 = 5", hi(x=a))
    t.eq("5", lo(x=a))
    t.eq("5/(2 + 8) = 1/2", lo(x=a) / q(x=a))
    x = t.given("x = #")
    t.eq("5.4", lo(x=x))
    t.eq("5.41", hi(x=x))


@example("continuity", 1)
def _(t):
    left = t.formula("k²x")
    a = t.given("x ≤ #")
    right = t.formula("6x + 2k")
    t.says("x > 2", a == 2)
    t.label("x = 2")
    t.same("2k²", lambda k: left(x=a, k=k), var="k")
    t.says("f(2)", a == 2)
    t.label("x → 2")
    t.same("12 + 2k", lambda k: right(x=a, k=k), var="k")
    t.same("2k²", lambda k: left(x=a, k=k), var="k")
    t.same("12 + 2k", lambda k: right(x=a, k=k), var="k")
    t.same("k² − k − 6", lambda k: (left(x=a, k=k) - right(x=a, k=k)) / 2, var="k")
    t.label("= 0")
    t.same("(k − 3)(k + 2)", lambda k: (left(x=a, k=k) - right(x=a, k=k)) / 2, var="k")
    t.label("= 0")
    ks = solve(lambda k: left(x=a, k=k) - right(x=a, k=k), -50, 50)
    assert len(ks) == 2
    t.eq("k = 3", ks[1])
    t.eq("k = −2", ks[0])
    for k, v, text in ((ks[1], 18, "k = 3 gives 18 and 18"), (ks[0], 8, "k = −2 gives 8 and 8")):
        t.says(text, near(left(x=a, k=k), v) and near(right(x=a, k=k), v))


@example("continuity", 2)
def _(t):
    x = t.given("At x = #, #, #, #")
    f = t.given("f is #, #, #, #")
    g = t.given("g is #, #, #, #")
    t.says("[0, 8]", (x[0], x[-1]) == (0, 8))
    h = [a - b for a, b in zip(f, g)]
    assert h == t.given("Its values are #, #, #, #")
    changes = [(a, b) for a, b, p, q in zip(x, x[1:], h, h[1:]) if p * q < 0]
    t.says("signs +, −, +, −", [sign(v) for v in h] == [1, -1, 1, -1])
    t.eq("3", len(changes))
    t.eq("3", len(changes))
    t.says("one lies between 0 and 3, one between 3 and 5, one between 5 and 8", changes == [(0, 3), (3, 5), (5, 8)])


@example("limits_infinity", 1)
def _(t):
    f = t.formula("(ax + √(16x² + 5))/(x − 3)")
    y = t.given("y = #")
    t.label("x → ∞")
    t.label("x → −∞")
    t.says("x > 0, √(16x²) = 4x", all(near(math.sqrt(16 * x * x), 4 * x) for x in (1, 50.0)))
    t.same("a + 4", lambda a: f(x=FAR, a=a), var="a")
    a = y - f(x=FAR, a=0)
    t.says("a + 4 = 7", near(f(x=FAR, a=a), y))
    t.eq("a = 3", round(a, 5))
    a = round(a, 5)
    t.says("x < 0, √(16x²) = −4x", all(near(math.sqrt(16 * x * x), -4 * x) for x in (-1, -50.0)))
    t.eq("3 − 4 = −1", f(x=-FAR, a=a))
    t.eq("y = −1", f(x=-FAR, a=a))
    t.eq("f(−1000) ≈ −0.997", f(x=-1000, a=a))


@example("limits_infinity", 2)
def _(t):
    hole, va, ha, r = t.given("hole at x = #, a vertical asymptote at x = #, the horizontal asymptote y = # and the only x-intercept (#, 0)")
    t.says("x → 1", hole == 1)
    f = lambda x: ha * (x - r) * (x - hole) / ((x - va) * (x - hole))
    t.says("x − 1", hole == 1)
    t.same("f(x) = 3(x − 4)/(x + 2)", f)
    t.label("x ≠ 1")
    t.label("At x = 1")
    t.eq("3(−3)/3 = −3", lim(f, hole))
    t.says("0 at x = 4", near(f(4), 0))
    t.says("approaches 3", near(f(FAR), 3))


# =================================================================== Calculus: derivatives

@example("derivative_definition", 1)
def _(t):
    p = t.formula("ax² + bx")
    at = t.given("x ≤ #")
    q = t.formula("5x − 8")
    t.label("x > 2")
    t.label("x = 2")
    t.label("x = 2")
    val = lambda a, b: p(x=at, a=a, b=b)
    slope = lambda a, b: der(lambda x: p(x=x, a=a, b=b), at)
    v, s = q(x=at), der(lambda x: q(x=x), at)
    for a, b in ((1.5, -2.0), (0.3, 4.0)):
        assert near(Expr("4a + 2b")(a=a, b=b), val(a, b)) and near(Expr("4a + b")(a=a, b=b), slope(a, b), 1e-4)
    t.says("4a + 2b = 2", near(v, 2))
    t.label("x = 2")
    t.says("2ax + b becomes 4a + b, so 4a + b = 5", near(s, 5))
    b = v - s                                   # (4a + 2b) − (4a + b)
    a = (s - b) / 4
    t.eq("b = −3", b)
    t.says("4a = 8", near(4 * a, 8))
    t.eq("a = 2", a)
    t.same("2x² − 3x", lambda x: p(x=x, a=a, b=b))
    t.says("the value 2", near(val(a, b), 2) and near(v, 2))
    t.eq("4(2) − 3 = 5", slope(a, b))
    t.label("x = 2")


@example("derivative_definition", 2)
def _(t):
    t.label("[f(5 + 3h) − f(5 − h)]/(2h)")
    L = t.given("as h → 0 is #")
    t.label("f′(5)")
    gap = lambda h: (5 + 3 * h) - (5 - h)
    t.same("(5 + 3h) − (5 − h) = 4h", gap, var="h")
    t.label("4h, the quotient would approach f′(5)")
    # for f with slope m at 5 the limit is a multiple of m; find it from a curved function
    f = lambda x: math.exp(x - 5)
    k = (f(5 + 3e-6) - f(5 - 1e-6)) / 2e-6
    t.says("2h, half of that, so the limit is 2·f′(5)", near(k, 2, 1e-4) and near(gap(1) / 2, 2))
    m = L / round(k, 3)
    t.says("2·f′(5) = 14, so f′(5) = 7", near(2 * m, 14) and near(m, 7))
    t.says("f(x) = 7x", near(m, 7))
    t.same("28h/(2h) = 14", lambda h: (7 * (5 + 3 * h) - 7 * (5 - h)) / (2 * h), var="h")


@example("derivative_rules", 1)
def _(t):
    line = t.formula("3x − 4")
    a, g, dg = t.given("x = #. If g(2) = # and g′(2) = #")
    t.label("f′(2)")
    h, dh = line(x=a), der(lambda x: line(x=x), a)
    t.eq("h(2) = 2", h)
    t.eq("h′(2) = 3", dh)
    # f = h·g with the straight lines that have these values and slopes
    f = lambda x: (h + dh * (x - a)) * (g + dg * (x - a))
    t.eq("f′(2) = 3(5) + 2(1) = 17", der(f, a))
    t.eq("f(2) = 2(5) = 10", f(a))
    t.eq("(17·5 − 10·1)/5² = 75/25 = 3", der(lambda x: f(x) / (g + dg * (x - a)), a))


@example("derivative_rules", 2)
def _(t):
    p, q = t.given("(#, #)")
    f = t.formula("x²")
    t.says("(a, a²)", f(x=3) == 9)
    t.same("2a", lambda a: der(lambda x: f(x=x), a), var="a")
    t.label("(0, −9)")
    rise = lambda a: (f(x=a) - q) / (a - p)
    t.same("(a² + 9)/a", rise, var="a")
    t.same("2a", lambda a: der(lambda x: f(x=x), a), var="a")
    t.same("(a² + 9)/a", rise, var="a")
    gap = lambda a: der(lambda x: f(x=x), a) - rise(a)
    roots = solve(gap, -20.03, -0.5) + solve(gap, 0.5, 20.03)
    t.says("a² = 9", all(near(r * r, 9) for r in roots) and len(roots) == 2)
    t.eq("a = 3", roots[1])
    t.eq("a = −3", roots[0])
    t.says("6 and −6", near(rise(roots[1]), 6) and near(rise(roots[0]), -6))
    t.same("y = 6x − 9", lambda x: f(x=3) + 6 * (x - 3))
    t.eq("9", 6 * 3 - 9)
    t.label("x = 3")
    t.eq("3² = 9", f(x=3))


@example("chain_rule", 1)
def _(t):
    g2, dg2, f2, df2, f3, df3 = t.given("g(2) = #, g′(2) = #, f(2) = #, f′(2) = #, f(3) = #, f′(3) = #")
    t.label("h(x) = √(f(g(x)))")
    t.label("h′(2)")
    t.says("f′(g(x))·g′(x)/(2√(f(g(x))))", near(der(math.sqrt, 7.0), 1 / (2 * math.sqrt(7.0))))
    t.eq("g(2) = 3", g2)
    t.says("f(3) = 16 and f′(3) = 4", g2 == 3 and (f3, df3) == (16, 4))
    h = lambda x: math.sqrt(f3 + df3 * (g2 + dg2 * (x - 2) - 3))
    t.eq("h′(2) = 4(−6)/(2√16) = −24/8 = −3", der(h, 2))
    t.says("f rises at 3 while g falls at 2", df3 > 0 > dg2)


@example("chain_rule", 2)
def _(t):
    f6, df6 = t.given("f(6) = # and f′(6) = #")
    t.label("h(x) = x²·f(3x), find h′(2)")
    f = lambda u: f6 + df6 * (u - 6)
    h = lambda x: x ** 2 * f(3 * x)
    # 2x·f(3x) + x²·3f′(3x), tried on a function whose derivative is known
    s = lambda x: x ** 2 * math.sin(3 * x)
    t.says("2x·f(3x) + x²·3f′(3x)", all(near(der(s, x), 2 * x * math.sin(3 * x) + x ** 2 * 3 * math.cos(3 * x), 1e-4) for x in (.4, 1.9)))
    t.label("x = 2")
    t.eq("3(2) = 6", 6)
    t.eq("h′(2) = 4(5) + 4·3(−2) = 20 − 24 = −4", der(h, 2))
    t.label("the 3 from")
    t.eq("12", 2 * 2 * f6 + 2 ** 2 * df6)


@example("implicit_inverse", 1)
def _(t):
    F = t.formula("x² − xy + y²")
    c = t.given("= #")
    Fx = lambda x, y: der(lambda u: F(x=u, y=y), x)
    Fy = lambda x, y: der(lambda u: F(x=x, y=u), y)
    pts = ((1.2, 0.7), (-2.0, 3.1), (0.4, -1.6))
    t.says("2x − y − x(dy/dx) + 2y(dy/dx) = 0",
           all(near(2 * x - y, Fx(x, y), 1e-4) and near(-x + 2 * y, Fy(x, y), 1e-4) for x, y in pts))
    t.says("(y − 2x)/(2y − x)", all(near((y - 2 * x) / (2 * y - x), -Fx(x, y) / Fy(x, y), 1e-4) for x, y in pts))
    t.says("2y − x = 0, so x = 2y", all(near(Fy(2 * y, y), 0) for y in (1.0, 4.0)))
    t.says("4y² − 2y² + y² = 3y² = 27", c == 27 and all(near(F(x=2 * y, y=y), 3 * y * y) and near(4 * y * y - 2 * y * y + y * y, 3 * y * y) for y in (.6, 2.0)))
    ys = solve(lambda y: F(x=2 * y, y=y) - c, -20.01, 20.02)
    t.says("y = ±3", len(ys) == 2 and near(ys[1], 3) and near(ys[0], -3))
    t.says("(6, 3) and (−6, −3)", all(near(F(x=x, y=y), c) and near(Fy(x, y), 0) for x, y in ((6, 3), (-6, -3))))
    t.eq("36 − 18 + 9 = 27", F(x=6, y=3))
    t.eq("3 − 12 = −9", -Fx(6, 3))
    t.label("not 0")


@example("implicit_inverse", 2)
def _(t):
    f4, d4, f10, d10 = t.given("f(4) = #, f′(4) = #, f(10) = #, f′(10) = #")
    b = t.given("g at x = #")
    x = t.given("g(#)")
    assert b == f4
    t.eq("f(4) = 10", f4)
    t.eq("g(10) = 4", 4)
    t.eq("1/5", 1 / d4)
    t.label("g′(10) = 1/f′(4)")
    t.eq("4 + (1/5)(0.5) = 4.1", 4 + (x - b) / d4)
    t.label("g(10.5)")
    t.label("f(4.1)")
    t.eq("10 + 5(0.1) = 10.5", f4 + d4 * 0.1)


@example("motion_rates", 1)
def _(t):
    x = t.formula("t³ − 9t² + 24t")
    t.label("t ≥ 0")
    v = lambda s: der(lambda u: x(t=u), s)
    a = lambda s: der2(lambda u: x(t=u), s)
    t.same("3t² − 18t + 24 = 3(t − 2)(t − 4)", v, var="t")
    t.same("6t − 18 = 6(t − 3)", a, var="t")
    grid = [i / 20 + .01 for i in range(0, 200)]
    t.says("v is negative only for 2 < t < 4", all((v(s) < 0) == (2 < s < 4) for s in grid))
    t.says("before t = 3 and positive after", all((a(s) < 0) == (s < 3) for s in grid))
    t.says("2 < t < 3 and for t > 4", all((v(s) * a(s) > 0) == (2 < s < 3 or s > 4) for s in grid))
    ts = t.given("at t = #, #, #, #")
    speeds = t.given("are #, #, #, #")
    assert all(abs(abs(v(s)) - w) < 1e-5 for s, w in zip(ts, speeds))


@example("motion_rates", 2)
def _(t):
    w, d = t.given("(V⁻¹)′(#) = #")
    t.label("V⁻¹ takes")
    t.says("50 liters, one more liter takes about 0.25 minute", (w, d) == (50, .25))
    t.eq("1/0.25 = 4", 1 / d)


@example("related_rates", 1)
def _(t):
    H, R = t.given("# m tall and # m in radius")
    qin = t.given("at # m³/min")
    out = t.given("at # m³/min")
    h0 = t.given("h = # m")
    t.eq("dV/dt = 5 − 1 = 4", qin - out)
    t.eq("3/9", R / H)
    t.same("h/3", lambda h: h * R / H, var="h")
    V = lambda h: π / 3 * (h * R / H) ** 2 * h
    t.same("(1/3)π(h/3)²h = πh³/27", V, var="h")
    t.same("πh²/9", lambda h: der(V, h), var="h")
    t.says("h = 2: 4 = (4π/9)(dh/dt)", near(qin - out, 4) and near(der(V, h0), 4 * π / 9))
    rate = (qin - out) / der(V, h0)
    t.eq("9/π ≈ 2.9", rate)
    t.eq("π(2/3)² = 4π/9", π * (h0 * R / H) ** 2)
    t.label(" m²")
    t.says("4 ÷ (4π/9) = 9/π", near(4 / (4 * π / 9), rate))


@example("related_rates", 2)
def _(t):
    D, v = t.given("drone # m away along the ground from an observer comes straight down at # m/s")
    h0 = t.given("it is # m high")
    t.says("tan θ = h/30 and dh/dt = −5", (D, v) == (30, 5))
    t.says("sec²θ·(dθ/dt) = (1/30)(dh/dt) = −1/6", near(-v / D, -1 / 6))
    t.eq("√(30² + 40²) = 50", math.hypot(D, h0))
    t.says("cos θ = 3/5", near(D / math.hypot(D, h0), 3 / 5))
    rate = der(lambda s: math.atan((h0 - v * s) / D), 0)
    t.says("dθ/dt = (−1/6)(9/25) = −0.06", near(rate, -0.06) and near(-1 / 6 * 9 / 25, -0.06))


@example("linearization_lhopital", 1)
def _(t):
    top = t.formula("eˣ + e^(−x) − 2")
    bottom = t.formula("1 − cos(3x)")
    t.label("x → 0")
    t.eq("1 + 1 − 2 = 0", top(x=0))
    t.eq("1 − 1 = 0", bottom(x=0))
    T, B = (lambda x: top(x=x)), (lambda x: bottom(x=x))
    t.same("eˣ − e^(−x)", lambda x: der(T, x), at=(.1, .4, -.3))
    t.same("3 sin(3x)", lambda x: der(B, x), at=(.1, .4, -.3))
    t.says("go to 0", near(der(T, 0), 0) and near(der(B, 0), 0))
    t.same("eˣ + e^(−x)", lambda x: der2(T, x), at=(.1, .4, -.3))
    t.same("9 cos(3x)", lambda x: der2(B, x), at=(.1, .4, -.3))
    L = der2(T, 0) / der2(B, 0)
    t.eq("2/9", L)
    x = t.given("x = #")
    t.eq("0.224", round(T(x) / B(x), 3))
    t.eq("2/9 ≈ 0.222", L)


@example("linearization_lhopital", 2)
def _(t):
    f4 = t.given("f(4) = #")
    df = t.formula("6/√x")
    x = t.given("f(#)")
    m = df(x=4)
    t.eq("f′(4) = 6/2 = 3", m)
    t.eq("10 + 3(0.2) = 10.6", f4 + m * (x - 4))
    t.same("−3/x^(3/2)", lambda u: der(lambda s: df(x=s), u))
    t.says("x > 0", all(der(lambda s: df(x=s), u) < 0 for u in (.5, 4, 90)))
    true = f4 + quad(lambda s: df(x=s), 4, x)
    t.says("10.6 is too large", f4 + m * (x - 4) > true)
    f = t.formula("12√x − 14")
    assert near(f(x=4), f4) and all(near(der(lambda s: f(x=s), u), df(x=u)) for u in (2, 4, 7))
    t.eq("f(4.2) ≈ 10.593", true)


@example("mvt_extrema", 1)
def _(t):
    f2, lo, hi = t.given("f(2) = # and # ≤ f′(x) ≤ #")
    b = t.given("f(#)")
    t.says("[2, 7]", b == 7)
    w = b - 2
    t.says("f(7) − f(2) = 5·f′(c)", w == 5)
    t.says("−15 ≤ f(7) − 5 ≤ 20", (lo * w, hi * w, f2) == (-15, 20, 5))
    t.says("−10 ≤ f(7) ≤ 25", (f2 + lo * w, f2 + hi * w) == (-10, 25))
    t.says("slope 4 through (2, 5)", (hi, f2) == (4, 5))
    t.eq("5 + 4(5) = 25", f2 + hi * w)
    t.label("x = 7")


@example("mvt_extrema", 2)
def _(t):
    f0 = t.given("f(0) = #")
    end = t.given("[0, #]")
    p, A = t.given("on (0, #) with area #")
    p1, q, B = t.given("on (#, #) with area #")
    q1, r, C = t.given("on (#, #) with area #")
    assert p1 == p and q1 == q and r == end
    f = {0: f0, p: f0 + A, q: f0 + A - B, r: f0 + A - B + C}
    t.says("x = 0, 2, 6, 9", list(f) == [0, 2, 6, 9])
    t.eq("f(2) = 5 + 3 = 8", f[2])
    t.eq("f(6) = 8 − 8 = 0", f[6])
    t.eq("f(9) = 0 + 4 = 4", f[9])
    t.says("greatest value is 8, at x = 2", max(f, key=f.get) == 2 and f[2] == 8)
    t.says("least is 0, at x = 6", min(f, key=f.get) == 6 and f[6] == 0)
    t.eq("3 − 8 + 4 = −1", A - B + C)
    t.eq("4 − 5 = −1", f[9] - f[0])
    t.label("f(9) − f(0)")


@example("curve_analysis", 1)
def _(t):
    f = t.formula("x³ + ax² + bx")
    c, i = t.given("at x = # and a point of inflection at x = #")
    F = lambda a, b: lambda x: f(x=x, a=a, b=b)
    t.same("6(1) + 2a", lambda a: der2(F(a, 0), i), var="a")
    a = -der2(F(0, 0), i) / 2
    t.label("f″(1)")
    t.label("= 0")
    t.eq("a = −3", round(a, 4))
    a = round(a, 4)
    t.same("3(16) − 6(4) + b", lambda b: der(F(a, b), c), var="b")
    t.label("f′(4) =")
    t.label("= 0")
    b = round(-der(F(a, 0), c), 4)
    t.eq("b = −24", b)
    t.same("3x² − 6x − 24 = 3(x − 4)(x + 2)", lambda x: der(F(a, b), x))
    zeros = solve(lambda x: der(F(a, b), x), -10.01, 10.02)
    t.eq("x = −2", zeros[0])
    assert near(zeros[1], c) and der(F(a, b), -2.1) > 0 > der(F(a, b), -1.9)
    t.says("−2 and 4 are both 3 units from x = 1", near(i - zeros[0], 3) and near(zeros[1] - i, 3))


@example("curve_analysis", 2)
def _(t):
    V, pb, ps = t.given("hold # ft³. The base costs $# per ft² and the sides $# per ft²")
    t.says("6x² + 2(4xh)", (pb, ps) == (6, 2))
    t.says("x²h = 12, so h = 12/x²", V == 12)
    C = lambda x: pb * x * x + ps * 4 * x * (V / (x * x))
    t.same("6x² + 96/x", C)
    t.label("x > 0")
    t.same("12x − 96/x²", lambda x: der(C, x))
    x = solve(lambda s: der(C, s), .5, 20.01)
    assert len(x) == 1
    t.says("= 0 gives x³ = 8, x = 2", near(x[0], 2) and near(x[0] ** 3, 8))
    t.says("C′ < 0 before 2 and C′ > 0 after", der(C, 1.5) < 0 < der(C, 2.5))
    t.says("24 + 48 = $72", near(C(2), 72) and near(pb * 4, 24))
    lo, hi = t.given("x = # and x = #")
    t.says("$72.2", round(C(lo), 1) == 72.2 and round(C(hi), 1) == 72.2)


# =================================================================== Calculus: integrals

@example("riemann_accumulation", 1)
def _(t):
    R = dict(zip((0, 2, 5, 6), t.given("R(0) = #, R(2) = #, R(5) = #, R(6) = #")))
    t.label("t = 0 to t = 6")
    x = sorted(R)
    w = [b - a for a, b in zip(x, x[1:])]
    assert t.given("Widths: #, #, #") == w and t.given("right ends: #, #, #") == [R[b] for b in x[1:]]
    right, left = sum(a * R[b] for a, b in zip(w, x[1:])), sum(a * R[b] for a, b in zip(w, x))
    t.eq("2(14) + 3(9) + 1(8) = 63", right)
    t.says("63 is too small", right < left and [R[k] for k in x] == sorted(R.values(), reverse=True))
    t.eq("2(20) + 3(14) + 1(9) = 91", left)
    t.says("between 63 and 91", (right, left) == (63, 91))


@example("riemann_accumulation", 2)
def _(t):
    t.label("n → ∞")
    t.label("k = 1 to n")
    dx = t.formula("(4/n)")
    f = t.formula("√(2 + 4k/n)")
    n = 20000
    total = sum(dx(n=n) * f(k=k, n=n) for k in range(1, n + 1))
    t.says("4/n, so the interval has length 4", near(dx(n=1), 4))
    t.same("2 + 4k/n", lambda k: f(k=k, n=7) ** 2, var="k", n=7)
    t.says("a = 2", near(f(k=0, n=9) ** 2, 2))
    t.eq("b = 2 + 4 = 6", f(k=9, n=9) ** 2)
    t.says("√x: ∫ √x dx from 2 to 6", near(quad(math.sqrt, 2, 6), total, 1e-3))
    t.eq("2 + 4 = 6", f(k=9, n=9) ** 2)


@example("fundamental_theorem", 1)
def _(t):
    F = t.formula("x³ + 2x − 12")
    t.same("a³ + 2a − 12", lambda a: F(x=a), var="a")
    t.label("= 0")
    zeros = solve(lambda x: F(x=x), -50.01, 50.02)
    assert len(zeros) == 1
    t.eq("a = 2", zeros[0])
    t.says("x³ + 2x always increases", all(der(lambda x: F(x=x), s) > 0 for s in (-9, 0, .1, 9)))
    f = lambda x: der(lambda s: F(x=s), x)
    t.same("f(x) = 3x² + 2", f)
    t.eq("f(2) = 3(4) + 2 = 14", f(2))
    t.says("∫ (3t² + 2) dt from 2 to 3 is 21", near(quad(f, 2, 3), 21))
    t.eq("27 + 6 − 12 = 21", F(x=3))


@example("fundamental_theorem", 2)
def _(t):
    t.label("x = 0 to x = 4 the graph")
    t.label("(4, 0)")
    x1, y1 = t.given("(#, #)")
    f = lambda x: math.sqrt(max(0.0, 4 - (x - 2) ** 2)) if x <= 4 else y1 * (x - 4) / (x1 - 4)
    c = t.given("∫ (# − f(x)) dx")
    b = t.given("from 0 to #")
    semi, tri = quad(lambda u: 2 * math.sqrt(1 - math.sin(u) ** 2) * 2 * math.cos(u), -π / 2, π / 2), quad(f, 4, b)
    t.label("radius 2")
    t.eq("(1/2)π(2)² = 2π", semi)
    t.eq("−(1/2)(3)(2) = −3", tri)
    t.eq("2π − 3", semi + tri)
    ans = c * b - (semi + tri)
    t.eq("3(7) − (2π − 3) = 24 − 2π", ans)
    t.eq("24 − 2π ≈ 17.7", ans)
    t.says("below 21", ans < c * b == 21)
    t.eq("3.3", round(semi + tri, 1))


@example("substitution", 1)
def _(t):
    p, q, I = t.given("from # to # is #")
    t.label("[x·f(x²) + 5]")
    a, b = t.given("from # to #")
    t.label("∫ x·f(x²) dx and ∫ 5 dx")
    t.says("u = x², du = 2x dx, so x dx = (1/2) du", near(der(lambda x: x * x, 1.7), 3.4))
    t.says("x = 1 gives u = 1, and x = 3 gives u = 9", (a ** 2, b ** 2) == (p, q) == (1, 9))
    # two different functions with the given integral
    for f in (lambda u: I / (q - p), lambda u: I * 2 * (u - p) / (q - p) ** 2):
        assert near(quad(f, p, q), I)
        first, whole = quad(lambda x: x * f(x * x), a, b), quad(lambda x: x * f(x * x) + 5, a, b)
        assert near(first, 6) and near(whole, 16)
    t.eq("(1/2)(12) = 6", first)
    t.eq("5(3 − 1) = 10", whole - first)
    t.eq("16", whole)
    t.says("f = 3/2, whose integral from 1 to 9 is 12", near(I / (q - p), 1.5))
    t.says("∫ (1.5x + 5) dx from 1 to 3 is 6 + 10 = 16", near(quad(lambda x: 1.5 * x + 5, 1, 3), 16))


@example("substitution", 2)
def _(t):
    t.label("∫ 6/(")
    q = t.formula("x² − 4x + 13")
    t.same("x² − 4x + 13 = (x − 2)² + 9", lambda x: q(x=x))
    t.label("u = x − 2")
    t.same("6/(u² + 3²)", lambda u: 6 / q(x=u + 2), var="u")
    t.same("6·(1/3) arctan(u/3)", lambda u: quad(lambda s: 6 / q(x=s + 2), 0, u), var="u")
    F = t.formula("2 arctan((x − 2)/3)")
    assert all(near(der(lambda s: F(x=s), x), 6 / q(x=x)) for x in (-3, 0.5, 2, 8))
    t.label("x = 2")
    t.eq("2/3", der(lambda s: F(x=s), 2))
    t.eq("6/(4 − 8 + 13) = 6/9 = 2/3", 6 / q(x=2))


@example("slope_fields_modeling", 1)
def _(t):
    s, N0, d = t.given("# fish a month and loses fish at a rate proportional to their number N. At N = # the number is falling by # a month")
    t.says("40 − kN", s == 40)
    t.says("N = 500: 40 − 500k = −10", (N0, d) == (500, 10))
    k = (s + d) / N0
    t.eq("k = 0.1", k)
    rate = lambda n: s - k * n
    level = solve(rate, 1, 5000.5)[0]
    t.says("40 − 0.1N = 0", near(k, .1) and near(rate(400), 0))
    t.eq("N = 400", level)
    t.says("Above 400 the number falls; below 400 it rises", rate(410) < 0 < rate(390))
    t.says("at 500 it falls, toward 400", near(rate(500), -d))


@example("slope_fields_modeling", 2)
def _(t):
    rhs = t.formula("4x − 2y")
    t.says("4x − 2(mx + b) = (4 − 2m)x − 2b",
           all(near(rhs(x=x, y=m * x + b), (4 - 2 * m) * x - 2 * b) for x, m, b in ((1, 3, 2), (-2, .5, 7), (3, 1, -1))))
    c = {(m, b) for m in range(-10, 11) for b in range(-10, 11) if all(near(rhs(x=x, y=m * x + b), m) for x in (-1, 0, 2))}
    assert c == {(2, -1)}
    t.says("4 − 2m = 0 and m = 2", c == {(2, -1)})
    t.says("2 = −2b, so b = −1", c == {(2, -1)} and near(2, -2 * -1))
    x, y = t.given("(#, #)")
    line = t.formula("2x − 1")
    assert near(line(x=x), y)
    t.eq("4(3) − 2(5) = 2", rhs(x=x, y=y))


@example("separable_equations", 1)
def _(t):
    rhs = t.formula("(2x + 1)/y")
    y0, x0 = t.given("y = # when x = #")
    x1 = t.given("x = #")
    t.label("(2x + 1) dx")
    t.says("y²/2 = x² + x + C", near(der(lambda x: x * x + x, 1.4), 2 * 1.4 + 1))
    t.says("x = 0, y = −1", (x0, y0) == (0, -1))
    t.eq("C = 1/2", y0 ** 2 / 2)
    exact = lambda x: ode(lambda u, v: rhs(x=u, y=v), x0, y0, x)
    t.says("y² = 2x² + 2x + 1", all(near(exact(x) ** 2, 2 * x * x + 2 * x + 1) for x in (.5, 2)))
    t.same("−√(2x² + 2x + 1)", exact, at=(.5, 1, 2))
    t.says("x = 3", x1 == 3)
    t.eq("−√25 = −5", exact(x1))
    t.label("x = 0")
    t.eq("−√1 = −1", y0)


@example("separable_equations", 2)
def _(t):
    T0, R, m, T1 = t.given("Soup at #°C stands in a #°C room and cools at a rate proportional to the difference. After # minutes it is at #°C")
    m2 = t.given("after # minutes")
    k = math.log((T1 - R) / (T0 - R)) / m
    end = ode(lambda s, T: k * (T - R), 0, T0, m2)
    t.eq("90 − 20 = 70", T0 - R)
    t.eq("48 − 20 = 28", T1 - R)
    t.says("10 minutes", m == 10)
    t.eq("28/70 = 0.4", math.exp(k * m))
    t.says("30 minutes", m2 / m == 3)
    t.eq("70(0.4)³ = 4.48", end - R)
    t.eq("20 + 4.48 ≈ 24.5", end)
    t.says("above 20", end > R)
    t.says("90(48/90)³ would give 13.7", round(90 * (48 / 90) ** 3, 1) == 13.7)


@example("average_value_motion", 1)
def _(t):
    rin = t.formula("6t")
    out, end, A0 = t.given("at # gallons per hour, 0 ≤ t ≤ #. At t = 0 it holds # gallons")
    net = lambda s: rin(t=s) - out
    t.same("6t − 12", net, var="t")
    turn = solve(net, .01, end)
    t.says("zero at t = 2, negative before and positive after", len(turn) == 1 and near(turn[0], 2) and net(1) < 0 < net(3))
    A = lambda T: A0 + quad(net, 0, T)
    t.says("40 + ∫ (6t − 12) dt", A0 == 40)
    t.same("40 + 3T² − 12T", A, var="T")
    t.label("T = 2")
    t.eq("40 + 12 − 24 = 28", A(2))
    t.label("T = 6")
    t.eq("40 + 108 − 72 = 76", A(end))
    amounts = [A(i / 4) for i in range(25)]
    low, high = min(amounts), max(amounts)
    t.says("least is 28 gallons, the greatest 76", near(low, 28) and near(high, 76))
    t.says("40", low < A0 < high)


@example("average_value_motion", 2)
def _(t):
    v = t.formula("4 − 2t")
    x0 = t.given("x(0) = #")
    T = t.given("x(#)")
    t.says("0 ≤ t ≤ 6", T == 6)
    V = lambda s: v(t=s)
    t.says("t = 2", near(V(2), 0) and V(1) > 0 > V(3))
    t.says("4 from 0 to 2, and −16 from 2 to 6", near(quad(V, 0, 2), 4) and near(quad(V, 2, 6), -16))
    t.eq("x(6) = 3 + 4 − 16 = −9", x0 + quad(V, 0, 6))
    t.eq("4 + 16 = 20", quad(lambda s: abs(V(s)), 0, 2) + quad(lambda s: abs(V(s)), 2, 6))
    t.eq("−12/6 = −2", quad(V, 0, 6) / 6)
    t.eq("(4 + (−8))/2 = −2", (V(0) + V(6)) / 2)


@example("integral_area_volume", 1)
def _(t):
    g = t.formula("x²")
    c = t.given("line y = #")
    f = lambda x: x
    meet = solve(lambda x: f(x) - g(x=x), -5.01, 5.02)
    t.says("x = 0 and x = 1", len(meet) == 2 and near(meet[0], 0) and near(meet[1], 1) and f(.5) > g(x=.5))
    t.same("x + 2", lambda x: f(x) - c)
    t.same("x² + 2", lambda x: g(x=x) - c)
    slice_ = lambda x: (f(x) - c) ** 2 - (g(x=x) - c) ** 2
    t.same("(x + 2)² − (x² + 2)² = 4x − 3x² − x⁴", slice_)
    t.same("4x − 3x² − x⁴", slice_)
    t.label("V = π∫")
    t.label("from 0 to 1")
    V = π * quad(slice_, 0, 1)
    t.eq("π(2 − 1 − 1/5) = 4π/5", V)
    outer, hole = π * quad(lambda x: (f(x) - c) ** 2, 0, 1), π * quad(lambda x: (g(x=x) - c) ** 2, 0, 1)
    t.eq("19π/3", outer)
    t.eq("83π/15", hole)
    t.eq("4π/5", outer - hole)


@example("integral_area_volume", 2)
def _(t):
    end = t.given("x = #")
    t.label("k > 0")
    V = t.given("The volume is #") * π
    t.label("π")
    area = lambda x, k: π / 2 * (k * x / 2) ** 2
    t.says("(π/8)k²x²", all(near(area(x, k), π / 8 * k * k * x * x) for x, k in ((1, 2), (2.5, 3))))
    vol = lambda k: quad(lambda x: area(x, k), 0, end)
    t.says("(π/8)k²·∫ x² dx from 0 to 3 = (9π/8)k²", all(near(vol(k), 9 * π / 8 * k * k) for k in (1, 2.5)))
    k = solve(lambda s: vol(s) - V, .1, 30.01, 300)[0]
    t.says("(9π/8)k² = 18π gives k² = 16", near(V, 18 * π) and near(k * k, 16))
    t.eq("k = 4", k)
    t.says("radius 6 and area 18π", near(k * end / 2, 6) and near(area(end, k), 18 * π))
    t.eq("(1/3)(18π)(3) = 18π", vol(k))


# =================================================================== Calculus BC only

@example("integration_techniques", 1)
def _(t):
    f0, f2, I = t.given("f(0) = #, f(2) = # and ∫ f(x) dx from 0 to 2 is #")
    w = t.formula("(2x + 1)")
    t.label("from 0 to 2")
    # the quadratic f with these three facts
    c = (I - 2 * f0 - (f2 - f0)) / (8 / 3 - 4)
    b = (f2 - f0 - 4 * c) / 2
    f = lambda x: f0 + b * x + c * x * x
    assert near(quad(f, 0, 2), I) and near(f(2), f2)
    t.label("u = 2x + 1")
    t.says("du = 2 dx", near(der(lambda x: w(x=x), .8), 2))
    t.label("from 0 to 2")
    t.eq("5(5) − 1(1) = 24", w(x=2) * f(2) - w(x=0) * f(0))
    t.label("∫ 2f(x) dx")
    t.eq("2(3) = 6", quad(lambda x: 2 * f(x), 0, 2))
    ans = quad(lambda x: w(x=x) * der(f, x), 0, 2)
    t.eq("24 − 6 = 18", ans)
    two = 2 * quad(lambda x: x * der(f, x), 0, 2)
    t.label("2∫ x·f′(x) dx")
    t.eq("2(10 − 3) = 14", two)
    t.eq("5 − 1 = 4", quad(lambda x: der(f, x), 0, 2))
    t.eq("18", ans)


@example("integration_techniques", 2)
def _(t):
    f = t.formula("2/(x(x + 2))")
    t.label("from 1 to ∞")
    F = lambda x: f(x=x)
    t.same("2/(x(x + 2)) = 1/x − 1/(x + 2)", F)
    t.same("ln(b/(b + 2)) − ln(1/3)", lambda b: quad(F, 1, b), var="b", at=(2, 5, 9))
    t.says("b → ∞, b/(b + 2) → 1 and its logarithm → 0", near(FAR / (FAR + 2), 1))
    total = quad(lambda u: F(1 / u) / u ** 2 if u else 2.0, 0, 1)
    t.eq("−ln(1/3) = ln 3 ≈ 1.10", total)
    t.says("2/x²", near(F(FAR) * FAR ** 2, 2))


@example("euler_logistic_arc", 1)
def _(t):
    rhs = t.formula("2x + ky")
    y0 = t.given("f(0) = #")
    t.label("k > 0")
    h, goal = t.given("size # give f(1) ≈ #")
    t.same("4k", lambda k: rhs(x=0, y=y0, k=k), var="k")
    y1 = lambda k: y0 + h * rhs(x=0, y=y0, k=k)
    t.label("y₁ =")
    t.same("4 + (1/2)(4k) = 4 + 2k", y1, var="k")
    s2 = lambda k: rhs(x=h, y=y1(k), k=k)
    t.label("x = 1/2")
    t.same("1 + k(4 + 2k)", s2, var="k")
    y2 = lambda k: y1(k) + h * s2(k)
    t.label("y₂ =")
    t.same("4 + 2k + (1/2)(1 + 4k + 2k²) = k² + 4k + 4.5", y2, var="k")
    ks = solve(lambda k: y2(k) - goal, -50.01, 50.02)
    t.says("9.5", goal == 9.5)
    t.same("k² + 4k − 5", lambda k: y2(k) - goal, var="k")
    t.label("= 0")
    t.eq("k = 1", ks[1])
    t.eq("k = −5", ks[0])
    t.says("k = 1: 4, then 6, then 6 + (1/2)(7) = 9.5", (y0, y1(1), s2(1), y2(1)) == (4, 6, 7, 9.5))


@example("euler_logistic_arc", 2)
def _(t):
    rate = t.formula("0.4P − P²/800")
    P0 = t.given("P(0) = #")
    r = lambda P: rate(P=P)
    t.same("(P/800)(320 − P)", r, var="P", at=(50, 170, 400))
    cap = solve(r, 1, 2000.5)[0]
    t.eq("320", cap)
    t.says("from 100 toward 320", P0 == 100 and near(ode(lambda s, P: r(P), 0, P0, 60), 320, 1e-3))
    best = max(range(0, 801), key=r)
    t.eq("P = 160", best)
    t.eq("(160/800)(160) = 32", r(best))
    t.label("P = 320")
    t.eq("0.4(320) = 128", .4 * cap)
    t.eq("320²/800 = 128", cap ** 2 / 800)
    t.says("rate is 0", near(r(cap), 0))


@example("parametric_vector", 1)
def _(t):
    x, y = t.formula("3t²"), t.formula("2t³ + 6t")
    at = t.given("t = #")
    t.label("d²y/dx²")
    X, Y = (lambda s: der(lambda u: x(t=u), s)), (lambda s: der(lambda u: y(t=u), s))
    t.same("6t", X, var="t")
    t.same("6t² + 6", Y, var="t")
    slope = lambda s: Y(s) / X(s)
    t.same("(6t² + 6)/(6t) = t + 1/t", slope, var="t")
    t.same("1 − 1/t²", lambda s: der(slope, s, 1e-4), var="t")
    second = lambda s: der(slope, s, 1e-4) / X(s)
    t.same("(1 − 1/t²)/(6t)", second, var="t")
    t.says("t = 2", at == 2)
    # independently: slope of the slope against x
    direct = (slope(2.001) - slope(1.999)) / (x(t=2.001) - x(t=1.999))
    t.eq("(3/4)/12 = 1/16", direct)
    t.says("t = 1 to t = 2, x grows and the slope rises from 2 to 2.5", x(t=2) > x(t=1) and near(slope(1), 2) and near(slope(2), 2.5))


@example("parametric_vector", 2)
def _(t):
    vx, vy = t.formula("2t − 6"), t.formula("3t²")
    x0, y0, t0 = t.given("at (#, #) at t = #")
    T = solve(lambda s: vx(t=s), 0.01, 20.02)[0]
    t.label("2t − 6 = 0")
    t.eq("t = 3", T)
    dx, dy = quad(lambda s: vx(t=s), t0, T), quad(lambda s: vy(t=s), t0, T)
    t.says("x(3) = 4 + ∫ (2t − 6) dt from 1 to 3", (x0, t0) == (4, 1))
    t.eq("4 − 4 = 0", x0 + dx)
    t.says("y(3) = 0 + ∫ 3t² dt from 1 to 3 = 26", near(y0 + dy, 26))
    t.says("(0, 26)", near(x0 + dx, 0) and near(y0 + dy, 26))
    t.eq("√(0² + 27²) = 27", math.hypot(vx(t=T), vy(t=T)))
    t.says("dy/dt = 27 is not 0", near(vy(t=T), 27))


@example("polar_calculus", 1)
def _(t):
    outer = t.formula("2 sin θ")
    inner = t.given("outside r = #")
    f = lambda a: outer(θ=a)
    cross = solve(lambda a: f(a) - inner, 0, π)
    t.says("2 sin θ = 1", inner == 1)
    t.eq("θ = π/6", cross[0])
    t.eq("θ = 5π/6", cross[1])
    t.says("(1/2)∫ (4 sin²θ − 1) dθ from π/6 to 5π/6", all(near(f(a) ** 2 - inner, 4 * math.sin(a) ** 2 - 1) for a in (.3, 2)))
    t.says("4 sin²θ − 1 = 1 − 2 cos 2θ", all(near(4 * math.sin(a) ** 2 - 1, 1 - 2 * math.cos(2 * a)) for a in (.3, 2)))
    t.says("θ − sin 2θ", all(near(der(lambda s: s - math.sin(2 * s), a), 1 - 2 * math.cos(2 * a)) for a in (.3, 2)))
    A = .5 * quad(lambda a: f(a) ** 2 - inner ** 2, *cross)
    t.eq("(1/2)[2π/3 + √3] = π/3 + √3/2 ≈ 1.91", A)
    whole = .5 * quad(lambda a: f(a) ** 2, 0, π)
    t.label("2 sin θ")
    t.says("radius 1", near(whole, π))
    t.eq("π ≈ 3.14", whole)
    assert A < whole


@example("polar_calculus", 2)
def _(t):
    r = t.formula("2 + cos θ")
    R = lambda a: r(θ=a)
    a = π / 2
    t.label("θ = π/2")
    t.says("r = 2 and dr/dθ = −sin θ = −1", near(R(a), 2) and near(der(R, a), -1))
    X, Y = (lambda s: R(s) * math.cos(s)), (lambda s: R(s) * math.sin(s))
    t.eq("(−1)(0) − 2(1) = −2", der(X, a))
    t.eq("(−1)(1) + 2(0) = −1", der(Y, a))
    t.eq("(−1)/(−2) = 1/2", (Y(a + 1e-5) - Y(a - 1e-5)) / (X(a + 1e-5) - X(a - 1e-5)))
    assert X(a + .01) < X(a) and Y(a + .01) < Y(a) and R(a + .01) < R(a)


@example("series_convergence", 1)
def _(t):
    t.label("(−1)ⁿ·")
    a = t.formula("√n/(n + 3)")
    A = lambda n: a(n=n)
    t.says("√n/(n + 3) → 0", A(1e12) < 1e-5)
    t.says("1/√n. The quotient n/(n + 3) → 1", all(near(A(n) * math.sqrt(n), n / (n + 3)) for n in (5, 90)) and near(FAR / (FAR + 3), 1))
    t.says("∑ 1/√n diverges (p = 1/2)", near(1 / math.sqrt(9.0), 9.0 ** -.5))
    t.says("n = 3 on", all(A(n) > A(n + 1) for n in range(3, 3000)) and A(2) < A(3))
    t.says("go to 0", A(1e12) < 1e-5)
    ns, vals = t.given("n = #, #, #"), t.given("are #, #, #")
    assert all(round(A(n), 3) == v for n, v in zip(ns, vals))


@example("series_convergence", 2)
def _(t):
    t.label("(−1)ⁿ⁺¹/(n² + 1), n ≥ 1")
    a = lambda n: 1 / (n * n + 1)
    bound = t.given("less than #")
    t.says("1/(n² + 1) decreases to 0", all(a(n) > a(n + 1) for n in range(1, 500)))
    t.same("1/((N + 1)² + 1)", lambda n: a(n + 1), var="N")
    t.says("less than 1/100 when (N + 1)² > 99", bound == .01 and all((a(n + 1) < bound) == ((n + 1) ** 2 > 99) for n in range(1, 40)))
    N = next(n for n in range(1, 99) if a(n + 1) < bound)
    t.says("N + 1 = 10 and N = 9", N == 9)
    t.says("term 10 is 1/101", near(a(10), 1 / 101) and a(10) < bound)
    t.says("Term 9 is 1/82", near(a(9), 1 / 82) and a(9) > bound)


@example("power_series", 1)
def _(t):
    t.label("(x − 2)ⁿ/(√n·3ⁿ), n ≥ 1")
    log_term = lambda n, x: n * math.log(abs(x - 2) / 3) - .5 * math.log(n)
    term = lambda n, x: math.exp(log_term(n, x))
    ratio = lambda x: math.exp(log_term(400001, x) - log_term(400000, x))
    t.says("|x − 2|/3 < 1", all(near(ratio(x), abs(x - 2) / 3, 1e-4) for x in (0, 3.5, 7)))
    t.says("−1 < x < 5", ratio(-.99) < 1 < ratio(-1.01) and ratio(4.99) < 1 < ratio(5.01))
    t.says("x = 5: the terms are 1/√n", near(term(16, 5), 1 / 4))
    t.says("p = 1/2", near(term(16, 5), 16 ** -.5))
    t.says("x = −1: the terms are (−1)ⁿ/√n", near(term(16, -1), 1 / 4) and (-1 - 2) / 3 == -1)
    t.says("sizes decrease to 0", all(term(n, -1) > term(n + 1, -1) for n in range(1, 99)) and near(term(1e12, -1), 0))
    t.says("−1 ≤ x < 5", ratio(-1 + 1e-3) < 1 and ratio(5 - 1e-3) < 1 and sum(term(n, 5) for n in range(1, 5000)) > 100)
    t.says("2 is halfway between −1 and 5", (-1 + 5) / 2 == 2)


@example("power_series", 2)
def _(t):
    P = t.formula("4 − 3(x − 1) + 5(x − 1)²")
    M = t.given("x = 1, and |f‴(x)| ≤ #")
    b = t.given("[1, #]")
    t.label("f″(1)")
    x = t.given("P(#)")
    assert 1 <= x <= b
    p = lambda s: P(x=s)
    t.says("f″(1)/2! = 5, so f″(1) = 10", near(der2(p, 1) / 2, 5) and near(der2(p, 1), 10))
    t.eq("P(1.5) = 4 − 3(0.5) + 5(0.5)² = 3.75", p(x))
    err = quad(lambda s: M * (x - s) ** 2 / 2, 1, x)          # the integral form of the remainder, with |f‴| = M
    t.eq("12(0.5)³/3! = 0.25", err)
    t.says("f(1.5) lies between 3.5 and 4", near(p(x) - err, 3.5) and near(p(x) + err, 4))


# =================================================================== Precalculus

@example("rates_of_change", 1)
def _(t):
    xs, fs = t.given("At x = #, #, #, #"), t.given("f(x) is #, #, #, #")
    w = [b - a for a, b in zip(xs, xs[1:])]
    d = [b - a for a, b in zip(fs, fs[1:])]
    assert t.given("widths are #, #, #") == w and t.given("changes are #, #, #") == d and max(d) < 0
    t.eq("−12/2 = −6", d[0] / w[0])
    t.eq("−5/1 = −5", d[1] / w[1])
    t.eq("−8/4 = −2", d[2] / w[2])
    r = [a / b for a, b in zip(d, w)]
    t.says("−6 < −5 < −2", r == sorted(r) == [-6, -5, -2])


@example("rates_of_change", 2)
def _(t):
    a, Ma, b, Mb = t.given("M(#) = # and M(#) = #")
    x = t.given("M(#)")
    rate = (Mb - Ma) / (b - a)
    t.eq("(640 − 820)/(20 − 5) = −180/15 = −12", rate)
    t.says("t = 5 to t = 20 the mass fell by 12", rate == -12)
    t.says("t = 5 to t = 10 is 5 minutes", x - a == 5)
    t.eq("820 − 5(12) = 760", Ma + (x - a) * rate)
    t.says("760 lies between 640 and 820", Mb < 760 < Ma)


@example("polynomials", 1)
def _(t):
    c = t.given("at x = #")
    t.label("2 + i")
    zeros = [c, c, complex(2, 1)]
    from collections import Counter
    have = Counter(zeros)
    while True:                                 # conjugates and opposites, until nothing is missing
        more = Counter(have)
        for z, m in have.items():
            for other in (-z, complex(z).conjugate()):
                more[other] = max(more[other], m)
        more = Counter({complex(z) + 0: 0 for z in more}) | Counter({complex(z) + 0: m for z, m in more.items()})
        if more == Counter({complex(z) + 0: m for z, m in have.items()}):
            break
        have = more
    count = {}
    for z, m in have.items():
        count[round(complex(z).real, 6) + 0, round(complex(z).imag, 6) + 0] = m
    assert count == {(3, 0): 2, (-3, 0): 2, (2, 1): 1, (2, -1): 1, (-2, 1): 1, (-2, -1): 1}
    t.label("at 3: 3, 3")
    t.label("−3, −3")
    t.label("2 + i, 2 − i")
    t.label("−2 − i, −2 + i")
    t.says("8 zeros, so the degree is at least 8", sum(count.values()) == 8)
    q = lambda x: (x ** 2 - 9) ** 2 * (x ** 4 - 6 * x ** 2 + 25)
    t.says("(x² − 9)²(x⁴ − 6x² + 25)", all(abs(q(complex(*z))) < 1e-9 for z in count) and q(1.3) == q(-1.3)
           and abs(der(q, 3)) < 1e-6)
    t.says("degree 8", near(q(1e4) / 1e32, 1))


@example("polynomials", 2)
def _(t):
    xs = t.given("At x = #, #, #, #, #")
    ys = t.given("the values #, #, #, #, #")
    t.label("p(5)")
    diff = lambda v: [b - a for a, b in zip(v, v[1:])]
    assert xs == [0, 1, 2, 3, 4]
    d1, d2 = diff(ys), diff(diff(ys))
    d3 = diff(d2)
    assert t.given("First differences: #, #, #, #") == d1 and t.given("Second: #, #, #") == d2 and t.given("Third: #, #") == d3
    a = d3[0] / 6
    t.says("6a = 12", d3[0] == 12)
    t.eq("a = 2", a)
    t.eq("34 + 12 = 46", d2[-1] + d3[0])
    t.eq("67 + 46 = 113", d1[-1] + d2[-1] + d3[0])
    p5 = ys[-1] + d1[-1] + d2[-1] + d3[0]
    t.eq("115 + 113 = 228", p5)
    t.label("p(5)")
    p = t.formula("2x³ − x² + 3")
    assert [p(x=x) for x in xs] == ys
    t.eq("2(125) − 25 + 3 = 228", p(x=5))


@example("function_models", 1)
def _(t):
    lo, hi, r0, r1 = t.given("domain of f is # ≤ x ≤ # and its range is # ≤ y ≤ #")
    t.label("−2f(2x − 4) + 3")
    dom = [x / 100 for x in range(-2000, 2001) if lo <= 2 * x / 100 - 4 <= hi]
    out = [-2 * (r0 + (r1 - r0) * i / 200) + 3 for i in range(201)]
    t.says("−4 ≤ 2x − 4 ≤ 10", (lo, hi) == (-4, 10))
    t.says("Add 4 and halve: 0 ≤ x ≤ 7", (min(dom), max(dom)) == (0, 7))
    t.says("times −2: from −12 to −2", (-2 * r1, -2 * r0) == (-12, -2))
    t.says("Add 3: −9 ≤ y ≤ 1", (min(out), max(out)) == (-9, 1))
    t.label("x = 7")
    t.eq("2(7) − 4 = 10", hi)


@example("function_models", 2)
def _(t):
    a, L, b = t.given("$# an hour for the first # hours and $# for each hour after that")
    t.label("t > 3")
    T = t.given("What do # hours cost")
    C = lambda s: a * min(s, L) + b * max(0, s - L)
    t.label("first 3 hours")
    t.eq("4(3) = 12", C(L))
    t.label("t − 3 hours")
    t.same("2.5(t − 3)", lambda s: C(s) - C(L), var="t", at=(3.5, 6, 11))
    t.same("C(t) = 12 + 2.5(t − 3) = 2.5t + 4.5", C, var="t", at=(3.5, 6, 11))
    t.says("C(7) = 17.5 + 4.5 = $22", near(C(T), 22) and T == 7 and near(17.5 + 4.5, 22) and near(2.5 * 7, 17.5))
    t.label("t = 3")
    t.eq("7.5 + 4.5 = 12", C(3))


@example("rational_asymptotes", 1)
def _(t):
    f = t.formula("(2x² − 3x + 4)/(x − 2)")
    F = lambda x: f(x=x)
    t.says("2x² ÷ x = 2x. Subtract 2x(x − 2): x + 4 is left", all(near(2 * x * x - 3 * x + 4 - 2 * x * (x - 2), x + 4) for x in (1, 5.5)))
    t.says("x ÷ x = 1. Subtract x − 2: 6 is left", all(near(x + 4 - (x - 2), 6) for x in (1, 5.5)))
    t.same("f(x) = 2x + 1 + 6/(x − 2)", F)
    t.says("y = 2x + 1", abs(F(FAR) - (2 * FAR + 1)) < 1e-4)
    t.says("6/(x − 2) > 0", all(F(x) > 2 * x + 1 for x in (10, 1e3)))
    t.eq("f(12) = 256/10 = 25.6", F(12))
    t.eq("25", 2 * 12 + 1)


@example("rational_asymptotes", 2)
def _(t):
    p, q, r, x, y = t.given("hole at x = #, the asymptote x = # and the only x-intercept (#, 0), and it passes through (#, #)")
    g = lambda s: (s - r) * (s - p) / ((s - q) * (s - p))
    t.same("(x + 5)/(x − 3)", g)
    a = y / g(x)
    t.says("(4, 18): a(9)/1 = 18", (x, y) == (4, 18) and near(g(x), 9))
    t.eq("a = 2", a)
    t.says("x = −2", p == -2)
    t.eq("2(3)/(−5) = −6/5", a * lim(g, p))
    t.says("0 at x = −5", near(g(-5), 0))
    t.eq("2(9)/1 = 18", a * g(x))
    t.label("x = 4")


@example("rational_zeros", 1)
def _(t):
    f = t.formula("(x + 2)/(x − 3)")
    c = t.given("≥ #")
    F = lambda x: f(x=x)
    t.label("Subtract 2")
    t.same("(x + 2 − 2(x − 3))/(x − 3) = (8 − x)/(x − 3)", lambda x: F(x) - c)
    t.label("≥ 0")
    t.says("x = 8 (top, included) and x = 3 (bottom, left out)", near(F(8), c))
    t.says("negative at x = 0, positive at x = 4, negative at x = 9", F(0) - c < 0 < F(4) - c and F(9) - c < 0)
    t.says("3 < x ≤ 8", all((F(x) >= c - 1e-12) == (3 < x <= 8) for x in (i / 8 for i in range(-160, 161)) if x != 3))
    t.label("x = 8")
    t.eq("10/5 = 2", F(8))
    t.says("x = 0 it is −2/3, less than 2", near(F(0), -2 / 3))


@example("rational_zeros", 2)
def _(t):
    f = t.formula("(x² − x − 12)/(x − 4)")
    F = lambda x: f(x=x)
    t.same("(x − 4)(x + 3)/(x − 4)", F)
    t.label("x ≠ 4")
    t.same("x + 3", F)
    t.says("x + 3 = k gives x = k − 3. This fails only if k − 3 = 4", all(near(F(k - 3), k) for k in range(-9, 20) if k != 7))
    t.eq("k = 7", lim(F, 4))
    missing = [k for k in range(-60, 61) if not any(x != 4 and F(x) == k for x in range(-200, 200))]
    assert missing == [7]
    t.says("y = x + 3 with a hole at (4, 7)", near(lim(F, 4), 4 + 3))


@example("sequences", 1)
def _(t):
    i, u, j, v = t.given("share term #, which is #, and term #, which is #")
    n = t.given("term #")
    t.says("term 3 to term 6: 3", (i, j, j - i) == (3, 6, 3))
    d = (v - u) / (j - i)
    r = solve(lambda s: u * s ** (j - i) - v, .01, 9.02)[0]
    t.eq("(48 − 6)/3 = 14", d)
    t.eq("48/6 = 8", r ** 3)
    t.label("r³")
    t.eq("r = 2", r)
    t.eq("48 + 2(14) = 76", u + (n - i) * d)
    t.eq("48·2² = 192", u * r ** (n - i))
    t.eq("192 − 76 = 116", u * r ** (n - i) - u - (n - i) * d)
    t.says("6, 12, 24, 48 and 6, 20, 34, 48", [round(u * r ** k) for k in range(4)] == [6, 12, 24, 48] and [u + k * d for k in range(4)] == [6, 20, 34, 48])


@example("sequences", 2)
def _(t):
    i, j, k, u, v, w = t.given("Terms #, # and # of a sequence are #, # and #")
    n = t.given("What is term #")
    t.says("The gaps are 2 steps and 3 steps", (j - i, k - j) == (2, 3))
    slopes = (v - u) / (j - i), (w - v) / (k - j)
    t.eq("12/2 = 6", slopes[0])
    t.says("112/3 is about 37. Not arithmetic", w - v == 112 and round(slopes[1]) == 37 and not near(*slopes))
    r = solve(lambda s: u * s ** (j - i) - v, .01, 9.02)[0]
    t.eq("16/4 = 4", r ** 2)
    t.label("r²")
    t.eq("128/16 = 8", r ** 3)
    t.label("r³")
    t.says("Both give r = 2", near(r, 2) and near(v * r ** (k - j), w))
    t.says("From term 6 to term 8 there are 2 steps", (k, n, n - k) == (6, 8, 2))
    t.eq("128·2² = 512", w * r ** (n - k))
    t.says("4, 8, 16, 32, 64, 128, 256, 512", [round(u * r ** m) for m in range(int(n))] == [4, 8, 16, 32, 64, 128, 256, 512])


@example("exponential", 1)
def _(t):
    p, a = t.given("falls by #% every # hours")
    b = t.given("fall in # hours")
    k = math.log(1 - p / 100) / a
    t.label("4 hours")
    t.eq("1 − 0.36 = 0.64", math.exp(k * a))
    t.label("2 hours")
    t.eq("√0.64 = 0.8", math.exp(k * 2))
    t.label("6 hours")
    t.eq("0.8³ = 0.512", math.exp(k * b))
    t.says("51.2% remains and the amount falls by 48.8%", near(100 * math.exp(k * b), 51.2) and near(100 - 100 * math.exp(k * b), 48.8))
    t.says("36%", 48.8 > p)
    t.eq("1.5(36) = 54", 1.5 * p)


@example("exponential", 2)
def _(t):
    c, y0, x2, y2 = t.given("asymptote y = # and passes through (0, #) and (#, #)")
    t.label("f(x) = a·bˣ + c, b > 0")
    t.label("f(3)")
    t.eq("c = 3", c)
    a = y0 - c
    t.says("a + 3 = 11", (c, y0) == (3, 11))
    t.label("f(0) =")
    t.eq("a = 8", a)
    t.says("f(2) = 8b² + 3 = 5", (x2, y2) == (2, 5))
    b = solve(lambda s: a * s ** x2 + c - y2, .01, 5.02)[0]
    t.says("b² = 1/4", near(b * b, 1 / 4))
    t.eq("b = 1/2", b)
    f = lambda x: a * b ** x + c
    t.eq("f(3) = 8(1/8) + 3 = 4", f(3))
    t.says("11, 7, 5, 4 are 8, 4, 2, 1 above", all(near(f(x), v) and near(f(x) - c, w) for x, v, w in zip(range(4), (11, 7, 5, 4), (8, 4, 2, 1))))


@example("logarithms", 1)
def _(t):
    left, right = t.formula("2 log₃(x)"), t.formula("1 + log₃(x + 6)")
    t.same("log₃(x²)", lambda x: left(x=x))
    t.says("1 = log₃(3)", near(math.log(3, 3), 1))
    t.same("log₃(3(x + 6))", lambda x: right(x=x))
    t.says("x² = 3x + 18", all(near(3 * (x + 6), 3 * x + 18) for x in (1, 7)))
    t.same("(x − 6)(x + 3)", lambda x: x * x - 3 * x - 18)
    t.label("= 0")
    t.says("x = 6 or x = −3", all(near(x * x, 3 * (x + 6)) for x in (6, -3)))
    t.says("−3 is undefined", -3 < 0)
    roots = solve(lambda x: left(x=x) - right(x=x), .01, 200.02)
    assert len(roots) == 1
    t.eq("x = 6", roots[0])
    t.eq("6² = 36", 3 ** left(x=6))
    t.eq("3(6 + 6) = 36", 3 ** right(x=6))


@example("logarithms", 2)
def _(t):
    t.label("log_b(3) = p and log_b(5) = q")
    f = lambda b: math.log(b ** 3 / 75, b)
    p, q = (lambda b: math.log(3, b)), (lambda b: math.log(5, b))
    t.label("log_b(b³/75)")
    t.says("log_b(b³) − log_b(75)", all(near(math.log(b ** 3, b) - math.log(75, b), f(b)) for b in (2, 7)))
    t.says("is 3", near(math.log(7 ** 3, 7), 3))
    t.says("75 = 3·5², so log_b(75) = p + 2q", 3 * 25 == 75 and near(math.log(75, 7), p(7) + 2 * q(7)))
    t.says("3 − p − 2q", all(near(3 - p(b) - 2 * q(b), f(b)) for b in (2, 7, 15)))
    t.says("b = 15: p ≈ 0.406 and q ≈ 0.594 give 1.41", (round(p(15), 3), round(q(15), 3), round(3 - .406 - 2 * .594, 2)) == (.406, .594, 1.41))
    t.says("log₁₅(3375/75) = log₁₅(45) ≈ 1.41", 15 ** 3 == 3375 and 3375 / 75 == 45 and round(math.log(45, 15), 2) == 1.41)


@example("function_composition_inverses", 1)
def _(t):
    g, h = t.formula("2x + 1"), t.formula("4x² − 6x")
    c = t.given("f(#)")
    x = solve(lambda s: g(x=s) - c, -50.01, 50.02)[0]
    t.says("2x + 1 = 7", c == 7)
    t.eq("x = 3", x)
    t.label("f(7) = f(g(3))")
    t.eq("4(9) − 6(3) = 18", h(x=x))
    t.label("u = 2x + 1")
    inv = lambda u: solve(lambda s: g(x=s) - u, -50.01, 50.02)[0]
    t.same("(u − 1)/2", inv, var="u")
    t.same("(u − 1)² − 3(u − 1) = u² − 5u + 4", lambda u: h(x=inv(u)), var="u")
    t.eq("7² − 5(7) + 4 = 18", h(x=x))


@example("function_composition_inverses", 2)
def _(t):
    H = t.formula("40·2^(t/3)")
    inv = lambda y: solve(lambda s: H(t=s) - y, 0.001, 40.02)[0]
    t.label("H⁻¹(160) − H⁻¹(80)")
    t.says("H⁻¹(160): 2^(t/3) = 4", near(160 / 40, 4))
    t.eq("t = 6", inv(160))
    t.says("H⁻¹(80): 2^(t/3) = 2", near(80 / 40, 2))
    t.eq("t = 3", inv(80))
    t.eq("6 − 3 = 3", inv(160) - inv(80))
    t.says("3 weeks to grow from 80 to 160", near(inv(160) - inv(80), 3))
    t.says("every 3 weeks, and 160 is twice 80", all(near(H(t=s + 3), 2 * H(t=s)) for s in (0, 1.7)))


@example("exp_log_models", 1)
def _(t):
    t.label("log₃ y")
    x1, y1, x2, y2 = t.given("(#, #) and (#, #)")
    x = t.given("x = #")
    m = (y2 - y1) / (x2 - x1)
    t.eq("(7 − 3)/(3 − 1) = 2", m)
    line = lambda s: y1 + m * (s - x1)
    t.label("log₃ y =")
    t.same("2x + 1", line)
    t.same("3^(2x + 1) = 3·9ˣ", lambda s: 3 ** line(s))
    t.says("x = 2", x == 2)
    t.eq("3·81 = 243", 3 ** line(x))
    t.says("x = 2 is midway between the points, where log₃ y = 5", near(line(2), 5) and (x1 + x2) / 2 == 2)
    t.eq("3⁵ = 243", 3 ** line(2))


@example("exp_log_models", 2)
def _(t):
    A, B = t.formula("log₃(2x − 1)"), t.formula("log₃(x + 4)")
    t.says("2x − 1 > 0 gives x > 1/2, and x + 4 > 0 gives x > −4. Both hold for x > 1/2",
           all(((2 * x - 1 > 0) == (x > .5)) and ((x + 4 > 0) == (x > -4)) for x in (-5, -4, 0, .5, .6, 9)))
    t.says("2x − 1 < x + 4, so x < 5", all((2 * x - 1 < x + 4) == (x < 5) for x in (-9, 4.9, 5, 5.1)))

    def true(x):
        try:
            return A(x=x) < B(x=x) - 1e-12
        except ValueError:
            return False
    t.says("1/2 < x < 5", all(true(x) == (.5 < x < 5) for x in (i / 8 for i in range(-80, 81))))
    t.says("x = 1 gives log₃(1) = 0 < log₃(5)", near(A(x=1), 0) and near(B(x=1), math.log(5, 3)))
    t.says("x = 5 both sides are log₃(9)", near(A(x=5), 2) and near(B(x=5), 2))


@example("unit_circle_trig", 1)
def _(t):
    x, y, R = t.given("(#, #) and walks clockwise around the circle of radius #")
    s = t.given("distance of #") * π
    t.label("π")
    t.says("10π/12 = 5π/6", near(s / R, 5 * π / 6) and s == 10 * π)
    start = math.atan2(y, x)
    t.says("the angle π", near(start, π))
    t.eq("π − 5π/6 = π/6", start - s / R)
    # the walk itself, in small steps
    px, py, n = x, y, 2000
    for _k in range(n):
        a = -s / R / n
        px, py = px * math.cos(a) - py * math.sin(a), px * math.sin(a) + py * math.cos(a)
    t.says("(12 cos(π/6), 12 sin(π/6))", near(12 * math.cos(π / 6), px) and near(12 * math.sin(π / 6), py))
    t.says("(6√3, 6)", near(px, 6 * math.sqrt(3)) and near(py, 6))
    t.eq("(6√3)² + 6² = 108 + 36 = 144 = 12²", R ** 2)


@example("unit_circle_trig", 2)
def _(t):
    r, x, y = t.given("radius # centered at the origin at (#, #)")
    t.label("π − θ")
    R = t.given("radius #")
    assert near(math.hypot(x, y), r)
    th = math.atan2(y, x)
    t.says("cos θ = 6/10 = 3/5 and sin θ = −8/10 = −4/5", near(math.cos(th), .6) and near(math.sin(th), -.8) and (x, r, y) == (6, 10, -8))
    t.says("π − θ the cosine is −3/5 and the sine is −4/5", near(math.cos(π - th), -.6) and near(math.sin(π - th), -.8))
    t.says("Times 25: (−15, −20)", R == 25 and near(R * math.cos(π - th), -15) and near(R * math.sin(π - th), -20))
    t.eq("(−15)² + (−20)² = 225 + 400 = 625 = 25²", R ** 2)


@example("sinusoidal_functions", 1)
def _(t):
    lo, t0, hi, t1 = t.given("minimum # at t = #, and the next maximum, #, at t = #")
    T = t.given("at t = #")
    t.eq("(3 + 11)/2 = 7", (lo + hi) / 2)
    t.eq("(11 − 3)/2 = 4", (hi - lo) / 2)
    P = 2 * (t1 - t0)
    t.eq("2(7 − 2) = 10", P)
    t.eq("2π/10 = π/5", 2 * π / P)
    h = t.formula("4 cos((π/5)(t − 7)) + 7")
    H = lambda s: h(t=s)
    grid = [H(i / 50) for i in range(1001)]
    assert near(max(grid), hi) and near(min(grid), lo) and near(H(t0), lo) and near(H(t1), hi) and near(H(3 + P), H(3))
    t.says("t = 32 is 25 after the maximum: two periods and a half, so a minimum: 3", T - t1 == 25 == 2.5 * P and near(H(T), 3))
    t.eq("4 cos(−π) + 7 = −4 + 7 = 3", H(2))
    t.label("h(2)")


@example("sinusoidal_functions", 2)
def _(t):
    f = t.formula("5 sin(πx/6) − 1")
    t.label("x = 0 and x = 12")
    F = lambda x: f(x=x)
    P = next(p / 4 for p in range(1, 200) if all(near(F(x + p / 4), F(x)) for x in (.3, 1.9, 4.4)))
    t.says("2π ÷ (π/6) = 12. A quarter is 3", near(P, 12) and P / 4 == 3 and near(2 * π / (π / 6), 12))
    t.says("maximum at 3, midline at 6, minimum at 9, midline at 12",
           near(F(3), 4) and near(F(9), -6) and near(F(6), -1) and near(F(12), -1) and max(F(i / 9) for i in range(109)) <= F(3) + 1e-9)
    t.says("9 < x < 12", all((der(F, x) > 0 and der2(F, x) > 0) == (9 < x < 12) for x in (i / 8 + .01 for i in range(95))))
    t.eq("f(9) = −6", F(9))
    t.eq("f(10.5) ≈ −4.5", F(10.5))
    t.eq("f(12) = −1", F(12))
    assert F(12) - F(10.5) > F(10.5) - F(9)


@example("inverse_trig_equations", 1)
def _(t):
    f = t.formula("10 cos((π/6)t) + 20")
    level = t.given("greater than #")
    F = lambda s: f(t=s)
    t.says("10 cos((π/6)t) > 5", all((10 * math.cos(π / 6 * s) > 5) == (F(s) > level) for s in (.5, 1.9, 2.1, 7)))
    t.says("greater than 1/2", near(5 / 10, 1 / 2))
    t.says("cos u = 1/2 at u = ±π/3, and cos u > 1/2 between them: a width of 2π/3", near(math.cos(π / 3), .5) and math.cos(1) > .5 > math.cos(1.1))
    t.says("1/3 of a turn of 2π", near(2 * π / 3 / (2 * π), 1 / 3))
    t.says("2π ÷ (π/6) = 12", near(2 * π / (π / 6), 12) and near(F(1.3), F(13.3)))
    n = 24000
    hours = 12 * sum(F(12 * (i + .5) / n) > level for i in range(n)) / n
    t.says("12/3 = 4", abs(hours - 4) < 1e-3)
    t.label("t = 2")
    t.eq("10(1/2) + 20 = 25", F(2))
    t.says("t = −2 to t = 2 is 4", near(F(-2), level) and F(0) > level)


@example("inverse_trig_equations", 2)
def _(t):
    inner = t.given("sin(#π/3)") * π / 3
    s = math.sin(inner)
    t.says("4π/3 is in Quadrant III with reference angle π/3, so sin(4π/3) = −√3/2",
           π < inner < 3 * π / 2 and near(inner - π, π / 3) and near(s, -math.sqrt(3) / 2))
    th = solve(lambda a: math.cos(a) - s, 0, π)
    assert len(th) == 1
    t.says("arccos(−√3/2) is the angle from 0 to π whose cosine is −√3/2. That is 5π/6", near(th[0], 5 * π / 6))
    t.says("tan(5π/6) = −√3/3", near(math.tan(th[0]), -math.sqrt(3) / 3))
    t.says("cos(5π/6) = −√3/2, and 5π/6 is in the range of arccos. 4π/3 is not", near(math.cos(5 * π / 6), s) and 5 * π / 6 < π < inner)


@example("trig_identities", 1)
def _(t):
    t.label("sin 2x = √3 sin x for 0 ≤ x < 2π")
    gap = lambda x: math.sin(2 * x) - math.sqrt(3) * math.sin(x)
    t.says("2 sin x cos x = √3 sin x", near(math.sin(2.6), 2 * math.sin(1.3) * math.cos(1.3)))
    t.says("sin x(2 cos x − √3) = 0", all(near(gap(x), math.sin(x) * (2 * math.cos(x) - math.sqrt(3))) for x in (.4, 2, 5)))
    roots = solve(gap, -.1, 2 * π - .1, 4001)
    assert len(roots) == 4
    t.says("sin x = 0: x = 0 and x = π", near(roots[0], 0) and near(roots[2], π))
    t.says("cos x = √3/2: x = π/6 and x = 11π/6", near(roots[1], π / 6) and near(roots[3], 11 * π / 6))
    t.says("x = π/6: sin(π/3) = √3/2, and √3 sin(π/6) = √3/2", near(math.sin(π / 3), math.sqrt(3) / 2) and near(gap(π / 6), 0))


@example("trig_identities", 2)
def _(t):
    s, c = t.given("sin α = # with α in Quadrant II, and cos β = #")
    a, b = π - math.asin(s), 2 * π - math.acos(c)
    assert π / 2 < a < π < b < 3 * π / 2
    t.says("cos α = −4/5", near(math.cos(a), -4 / 5))
    t.says("sin β = −12/13", near(math.sin(b), -12 / 13))
    t.eq("(−4/5)(−5/13) + (3/5)(−12/13) = 20/65 − 36/65 = −16/65", math.cos(a - b))
    t.says("α ≈ 143.1° and β ≈ 247.4°, and cos(−104.3°) ≈ −0.25", round(math.degrees(a), 1) == 143.1 and round(math.degrees(b), 1) == 247.4
           and round(math.cos(math.radians(-104.3)), 2) == -.25)
    t.says("−16/65", round(-16 / 65, 2) == -.25)


@example("polar_functions", 1)
def _(t):
    r = t.formula("2 − 4 sin θ")
    R = lambda a: r(θ=a)
    t.label("π/6 to π/2")
    t.label("At π/6: r =")
    t.eq("2 − 4(1/2) = 0", R(π / 6))
    t.label("At π/2: r =")
    t.eq("2 − 4(1) = −2", R(π / 2))
    path = [R(π / 6 + π / 3 * i / 100) for i in range(101)]
    t.says("from 0 to −2", path == sorted(path, reverse=True) and [abs(v) for v in path[1:]] == sorted(abs(v) for v in path[1:]))
    t.eq("(−2 − 0)/(π/2 − π/6) = −2/(π/3) = −6/π", (R(π / 2) - R(π / 6)) / (π / 3))
    t.says("0 to 2", near(abs(path[0]), 0) and near(abs(path[-1]), 2))


@example("polar_functions", 2)
def _(t):
    t.label("−3 + 3√3·i")
    t.label("r < 0")
    x, y = -3, 3 * math.sqrt(3)
    r, th = math.hypot(x, y), math.atan2(y, x)
    t.eq("√(9 + 27) = 6", r)
    t.says("tan θ = −√3, and the point (−3, 3√3) is in Quadrant II, so θ = 2π/3", near(y / x, -math.sqrt(3)) and near(th, 2 * π / 3))
    t.says("6 cos(2π/3) + i·6 sin(2π/3)", near(6 * math.cos(2 * π / 3), x) and near(6 * math.sin(2 * π / 3), y))
    t.says("r < 0: (−6, 2π/3 + π) = (−6, 5π/3)", near(-6 * math.cos(5 * π / 3), x) and near(-6 * math.sin(5 * π / 3), y) and near(2 * π / 3 + π, 5 * π / 3))
    t.eq("6(−1/2) = −3", x)
    t.eq("6(√3/2) = 3√3", y)


# =================================================================== facts outside the examples

def everywhere(f, g, at=(0.4, 1.3, 2.2)):
    return all(near(f(x), g(x)) for x in at)


FACTS = [
    ("limits_algebraic", 0, "x³ − a³ = (x − a)(x² + ax + a²)", lambda: everywhere(lambda x: x ** 3 - 27, lambda x: (x - 3) * (x * x + 3 * x + 9))),
    ("limits_algebraic", 0, "(1 − cos u)/u² → 1/2", lambda: near((1 - math.cos(1e-3)) / 1e-6, .5)),
    ("limits_infinity", 0, "√(9x²) is 3x on the right but −3x on the left", lambda: math.sqrt(9 * 4) == 3 * 2 == -3 * -2),
    ("chain_rule", 1, "the derivative of √u is 1/(2√u)", lambda: everywhere(lambda u: der(math.sqrt, u), lambda u: .5 / math.sqrt(u))),
    ("linearization_lhopital", 1, "the bottom goes to 9", lambda: near(9 * math.cos(3e-6), 9)),
    ("mvt_extrema", 1, "giving 20, the greatest change", lambda: 4 * (7 - 2) == 20),
    ("substitution", 2, "(1/a) arctan(u/a)", lambda: everywhere(lambda u: der(lambda s: math.atan(s / 3) / 3, u), lambda u: 1 / (u * u + 9))),
    ("separable_equations", 0, "xy + 2y = y(x + 2)", lambda: 5 * 7 + 2 * 7 == 7 * (5 + 2)),
    ("integral_area_volume", 0, "semicircle with diameter s (π/8)s²", lambda: near(π / 2 * (3 / 2) ** 2, π / 8 * 9)),
    ("euler_logistic_arc", 0, "(y′)² = 9x⁴, so y′ could be 3x²", lambda: everywhere(lambda x: 9 * x ** 4, lambda x: (3 * x * x) ** 2)),
    ("implicit_inverse", 2, "(arctan u)′ = u′/(1 + u²) and (arcsin u)′ = u′/√(1 − u²)",
     lambda: everywhere(lambda x: der(lambda s: math.atan(3 * s), x), lambda x: 3 / (1 + 9 * x * x))
     and everywhere(lambda x: der(lambda s: math.asin(s / 3), x), lambda x: (1 / 3) / math.sqrt(1 - x * x / 9))),
    ("riemann_accumulation", 0, "g′(x) = f(3x)·3",
     lambda: everywhere(lambda x: der(lambda s: quad(math.sin, 0, 3 * s, 400), x), lambda x: 3 * math.sin(3 * x))),
    ("separable_equations", 2, "e^(−kT) = 1/3 gives k = (ln 3)/T", lambda: near(math.exp(-math.log(3) / 7 * 7), 1 / 3)),
    ("separable_equations", 2, "dy/dx = 8 − y levels off where dy/dx = 0, at y = 8", lambda: near(ode(lambda x, y: 8 - y, 0, 0, 30), 8)),
    ("parametric_vector", 1, "24/6 = 4", lambda: near(der2(lambda s: 2 * s ** 3 + 6 * s, 2), 24, 1e-4) and near(der2(lambda s: 3 * s * s, 2), 6, 1e-4)),
    ("polar_calculus", 0, "sin²θ = (1 − cos 2θ)/2 and cos²θ = (1 + cos 2θ)/2",
     lambda: everywhere(lambda a: math.sin(a) ** 2, lambda a: (1 - math.cos(2 * a)) / 2) and everywhere(lambda a: math.cos(a) ** 2, lambda a: (1 + math.cos(2 * a)) / 2)),
    ("polar_calculus", 2, "dx/dθ = (dr/dθ) cos θ − r sin θ and dy/dθ = (dr/dθ) sin θ + r cos θ",
     lambda: everywhere(lambda a: der(lambda s: (2 + s * s) * math.cos(s), a), lambda a: 2 * a * math.cos(a) - (2 + a * a) * math.sin(a), (.4, 2))
     and everywhere(lambda a: der(lambda s: (2 + s * s) * math.sin(s), a), lambda a: 2 * a * math.sin(a) + (2 + a * a) * math.cos(a), (.4, 2))),
    ("rates_of_change", 0, "−9, −5, −2 are increasing", lambda: -9 < -5 < -2),
    ("polynomials", 2, "2a for degree 2, 6a for degree 3", lambda: 4 - 2 * 1 + 0 == 2 and 27 - 3 * 8 + 3 * 1 - 0 == 6),
    ("polynomials", 2, "n!·a·2ⁿ", lambda: 6 ** 3 - 3 * 4 ** 3 + 3 * 2 ** 3 == 6 * 2 ** 3),
    ("rational_zeros", 1, "gives x ≤ 8. That wrongly includes x = 0", lambda: (0 + 2) / (0 - 3) < 2),
    ("exponential", 0, "1.22² is about 1.49, not 1.44", lambda: round(1.22 ** 2, 2) == 1.49),
    ("logarithms", 2, "log₁₀(1000x) = 3 + log₁₀(x)", lambda: everywhere(lambda x: math.log10(1000 * x), lambda x: 3 + math.log10(x))),
    ("function_composition_inverses", 1, "finds f(15), because g(7) = 15", lambda: 2 * 7 + 1 == 15),
    ("sequences", 2, "6, 18, 54 gives changes of 12 and 36", lambda: 18 - 6 == 12 and 54 - 18 == 36 and 36 / 12 == 18 / 6),
    ("sequences", 2, "the change per term doubles, but the ratio is squared", lambda: (5 + 6 * 3) - (5 + 4 * 3) == 2 * 3 and 5 * 3 ** 6 / (5 * 3 ** 4) == 3 ** 2),
    ("sinusoidal_functions", 0, "tan(bx) has the period π/b", lambda: everywhere(lambda x: math.tan(2 * x), lambda x: math.tan(2 * (x + π / 2)))),
    ("polar_functions", 1, "a < b has an inner loop, a = b is a cardioid, a > b has no loop",
     lambda: 2 + 4 * -1 < 0 and 3 + 3 * -1 == 0 and 6 + 4 * -1 > 0),
    ("polar_functions", 2, "r = 2 csc θ", lambda: everywhere(lambda a: 2 / math.sin(a) * math.sin(a), lambda a: 2)),
    ("exponential", 0, "is 1 + r/n, and t years have nt periods", lambda: near((1 + .06 / 2) ** (2 * 3), 1.03 ** 6)),
    ("exp_log_models", 0, "y = 10^c·(10^m)ˣ", lambda: everywhere(lambda x: 10 ** (.3 * x + 2), lambda x: 10 ** 2 * (10 ** .3) ** x)),
    ("exp_log_models", 1, "3^(2x + 1) = 3¹·(3²)ˣ", lambda: everywhere(lambda x: 3 ** (2 * x + 1), lambda x: 3 * 9 ** x)),
    ("trig_identities", 0, "cos²x − sin²x, 2cos²x − 1, 1 − 2sin²x",
     lambda: everywhere(lambda x: math.cos(2 * x), lambda x: 2 * math.cos(x) ** 2 - 1) and everywhere(lambda x: math.cos(2 * x), lambda x: 1 - 2 * math.sin(x) ** 2)),
]


# =================================================================== the tests

class WorkedExampleTests(unittest.TestCase):
    def test_every_number_is_worked_out_again(self):
        examples = {(s, i): sc["worked_example"] for s, screens in HARD.items()
                    for i, sc in enumerate(screens) if "worked_example" in sc}
        self.assertEqual(set(examples) - set(CHECK), set(), "examples without a check")
        self.assertEqual(set(CHECK) - set(examples), set(), "checks without an example")
        for key, text in examples.items():
            with self.subTest(example=key):
                shown = Shown(text)
                CHECK[key](shown)
                shown.done()

    def test_the_facts_in_the_other_text(self):
        for skill, i, text, truth in FACTS:
            with self.subTest(skill=skill, text=text):
                sc = HARD[skill][i]
                self.assertIn(text, " ".join([sc["body"], *sc["key_points"]]))
                self.assertTrue(truth())

    def test_the_answer_follows_from_the_givens(self):
        """Change one given of the problem at a time: the steps no longer fit, and the check has to say so."""
        spare = {("limits_estimating", 2): {1, 3}, ("chain_rule", 1): {9, 5}, ("implicit_inverse", 2): {13, 2},
                 ("power_series", 2): {2}}      # facts given on purpose that the answer does not need
        missed = []
        for key, check in CHECK.items():
            text = HARD[key[0]][key[1]]["worked_example"]
            for hit in re.finditer(r"\d+(?:\.\d+)?", text.split("\n")[0]):
                wrong = text[:hit.start()] + str(int(float(hit.group())) + 1) + text[hit.end():]
                try:
                    shown = Shown(wrong)
                    check(shown)
                    shown.done()
                except (AssertionError, KeyError, IndexError, ValueError, ZeroDivisionError, StopIteration, OverflowError, TypeError):
                    continue
                if int(hit.group()) not in spare.get(key, ()):
                    missed.append((key, wrong[max(0, hit.start() - 20):hit.end() + 20]))
        self.assertEqual(missed, [])


class ScreenTests(unittest.TestCase):
    def all(self):
        for skill, screens in HARD.items():
            for i, sc in enumerate(screens):
                yield skill, i, sc

    def test_every_skill_of_the_three_exams_has_screens(self):
        for exam, module in EXAMS.items():
            skills = {spec.skill for spec in exam_plans.PLANS[exam].skills}
            self.assertEqual(skills - set(hard_lessons.load(exam)), set(), exam)
            self.assertIn(exam, module.EXAMS)
        self.assertEqual(set(hard_lessons_calc.HARD), {s.skill for s in exam_plans.PLANS["apcalcbc"].skills})
        self.assertEqual(set(hard_lessons_precalc.HARD), {s.skill for s in exam_plans.PLANS["apprecalc"].skills})

    def test_no_other_exam_gets_them(self):
        self.assertIn("polynomials", hard_lessons.load("apprecalc"))
        for exam in ("sat", "psat", "psat89", "act"):
            theirs = hard_lessons.load(exam)
            for skill in ("polynomials", "exponential", "logarithms", "sequences"):
                self.assertNotEqual(theirs.get(skill), hard_lessons_precalc.HARD[skill], (exam, skill))

    def test_a_screen_fits_a_phone(self):
        for skill, i, sc in self.all():
            with self.subTest(skill=skill, screen=i):
                self.assertLessEqual(len(sc["title"]), 45)
                self.assertTrue(20 <= len(sc["body"]) <= 320, len(sc["body"]))
                self.assertTrue(2 <= len(sc["key_points"]) <= 4)
                self.assertLessEqual(max(map(len, sc["key_points"])), 130)
                self.assertLessEqual(len(sc.get("worked_example", "")), 520)

    def test_a_plan_first_then_numbered_steps_and_a_check(self):
        for skill, screens in HARD.items():
            with self.subTest(skill=skill):
                self.assertTrue(1 <= len(screens) <= 3)
                self.assertTrue(screens[0]["title"].startswith("Plan: "))
                self.assertTrue(any("worked_example" in s for s in screens))
                for sc in screens:
                    if "worked_example" not in sc:
                        continue
                    problem, *steps, check = sc["worked_example"].split("\n")
                    self.assertGreaterEqual(len(steps), 3)
                    self.assertEqual([s[:3] for s in steps], [f"{n}. " for n in range(1, len(steps) + 1)])
                    self.assertTrue(check.startswith("Check"), check)

    def test_nothing_is_said_twice(self):
        for field in ("title", "body"):
            texts = [sc[field] for _s, _i, sc in self.all()]
            self.assertEqual(len(texts), len(set(texts)), field)
        points = [p for _s, _i, sc in self.all() for p in sc["key_points"]]
        self.assertEqual(sorted(p for p in set(points) if points.count(p) > 1), [])

    def test_the_signs_of_the_questions(self):
        for skill, i, sc in self.all():
            text = " ".join([sc["title"], sc["body"], *sc["key_points"], sc.get("worked_example", "")])
            with self.subTest(skill=skill, screen=i):
                self.assertNotRegex(text, r"(?<![A-Za-z])-|-\d", "a hyphen where a minus sign belongs")
                self.assertNotRegex(text, r"[A-Za-z)]'(?!s\b|Hôpital)", "a straight quote for a prime")
                self.assertNotRegex(text, r"\*|\bsqrt|  |<=|>=|->")

    def test_no_example_is_a_question_of_the_bank(self):
        """An example resembles the hard questions, but none of them is the example: not in the same words, and
        not with the same numbers in much the same words."""
        def words(s):
            return re.findall(r"\d+|[a-zπθαβ′″]+|\S", s.lower())

        def numbers(ws):
            return sorted(w for w in ws if w.isdigit())          # ² and ³ are among them
        for exam in EXAMS:
            bundle = json.loads((helpers.ROOT / "assets" / "content" / f"{exam}.bundle.json").read_text())
            asked = {}
            for q in bundle["questions"]:
                asked.setdefault(q["skill"], set()).add(q["prompt"])
            everything = {tuple(words(p)) for ps in asked.values() for p in ps}
            for skill, screens in hard_lessons.load(exam).items():
                for sc in screens:
                    if "worked_example" not in sc:
                        continue
                    problem = sc["worked_example"].split("\n")[0]
                    mine = words(problem)
                    with self.subTest(exam=exam, skill=skill, problem=problem):
                        self.assertNotIn(tuple(mine), everything)
                        for prompt in asked.get(skill, ()):
                            theirs = words(prompt)
                            alike = difflib.SequenceMatcher(None, mine, theirs, autojunk=False).ratio()
                            self.assertLess(alike, 0.9, prompt)
                            if numbers(mine) == numbers(theirs):
                                self.assertLess(alike, 0.7, prompt)


if __name__ == "__main__":
    unittest.main()
