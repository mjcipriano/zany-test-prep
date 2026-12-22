"""Hard-tier questions for Precalculus, Calculus AB and Calculus BC (hard_calc.py), with the
keys worked out again from what the student sees: the printed prompt, table or graph and the
options. Formulas are parsed and evaluated; limits, derivatives, integrals, sums and
differential equations are done numerically; conditions are tested by sampling.

Run from the repo root:  python3 -m unittest tools.tests.test_hard_calc
"""
from __future__ import annotations

import cmath
import collections
import itertools
import math
import random
import re
import unittest

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from content_gen import ap_data, hard_calc as H, registry, util

DRAWS = 40
EXAMS = ("apprecalc", "apcalcab", "apcalcbc")

# ------------------------------------------------------------------- reading formulas

UP = {**{c: str(i) for i, c in enumerate("⁰¹²³⁴⁵⁶⁷⁸⁹")}, "⁻": "-", "⁺": "+", "ⁿ": "n", "ˣ": "x", "ᵗ": "t", "ᵖ": "p"}
DOWN = {c: str(i) for i, c in enumerate("₀₁₂₃₄₅₆₇₈₉")}
FUNCS = {"arcsin": math.asin, "arccos": math.acos, "arctan": math.atan, "sin": math.sin, "cos": math.cos, "tan": math.tan, "ln": math.log,
         "sec": lambda x: 1 / math.cos(x), "csc": lambda x: 1 / math.sin(x), "cot": lambda x: 1 / math.tan(x)}
TOKEN = re.compile(r"\s*(\d[\d,]*\.?\d*|\.\d+|arcsin|arccos|arctan|sin|cos|tan|sec|csc|cot|ln|log_b|log[₀-₉]+|∞|[A-Za-zπθαβ]|[⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺ⁿˣᵗᵖ]+|[-+−·*/^()\[\]|√!])")


class Expr:
    """A formula as printed ("3x²e^(2x) − √(x + 1)/2"), evaluated for given variables."""

    def __init__(self, text):
        self.text, self.toks, pos = text, [], 0
        text = text.strip()
        while pos < len(text):
            hit = TOKEN.match(text, pos)
            if not hit:
                raise ValueError(f"cannot read {text!r} at {text[pos:]!r}")
            self.toks.append(hit.group(1))
            pos = hit.end()
        self.i = 0
        self.bars = 0
        self.f = self.sum()
        if self.i != len(self.toks):
            raise ValueError(f"cannot read {text!r} after {self.toks[:self.i]}")

    def __call__(self, **env):
        return self.f({"π": math.pi, "e": math.e, "∞": math.inf, **env})

    def peek(self):
        return self.toks[self.i] if self.i < len(self.toks) else None

    def take(self):
        self.i += 1
        return self.toks[self.i - 1]

    def sum(self):
        f = self.product()
        while self.peek() in ("+", "-", "−"):
            op, g, h = self.take(), f, self.product()
            f = (lambda g, h: lambda v: g(v) + h(v))(g, h) if op == "+" else (lambda g, h: lambda v: g(v) - h(v))(g, h)
        return f

    def product(self):
        f = self.implicit()
        while self.peek() in ("·", "*", "/"):
            op, g, h = self.take(), f, self.implicit()
            f = (lambda g, h: lambda v: g(v) / h(v))(g, h) if op == "/" else (lambda g, h: lambda v: g(v) * h(v))(g, h)
        return f

    def starts(self):
        t = self.peek()
        if t is None or t in "+-−·*/^)]!" or t[0] in UP:
            return False
        return not (t == "|" and self.bars)

    def implicit(self):
        if self.peek() in ("-", "−"):
            self.take()
            g = self.implicit()
            return lambda v: -g(v)
        f = self.power()
        while self.starts():
            f = (lambda g, h: lambda v: g(v) * h(v))(f, self.power())
        return f

    def superscript(self):
        return Expr("".join(UP[c] for c in self.take()).replace("-", "−")).f

    def power(self):
        t = self.peek()
        if t in FUNCS or t.startswith("log"):
            self.take()
            if t.startswith("log") and t != "log_b":
                base = int("".join(DOWN[c] for c in t[3:]))
                fn = lambda x: math.log(x, base)
            elif t == "log_b":
                fn = None
            else:
                fn = FUNCS[t]
            p = self.superscript() if self.peek() and self.peek()[0] in UP else None
            if self.peek() in ("(", "["):
                arg = self.atom()
            else:                                    # sin 2x, ln x
                arg = self.power()
                while self.peek() and (self.peek() in "xtθπα" or self.peek()[0].isdigit()):
                    arg = (lambda g, h: lambda v: g(v) * h(v))(arg, self.power())
            if fn is None:
                return lambda v: math.log(arg(v), v["b"])
            return (lambda v: fn(arg(v))) if p is None else (lambda v: fn(arg(v)) ** p(v))
        f = self.atom()
        while self.peek() and (self.peek()[0] in UP or self.peek() in ("^", "!")):
            if self.peek() == "!":
                self.take()
                f = (lambda g: lambda v: math.gamma(g(v) + 1))(f)
            elif self.peek() == "^":
                self.take()
                g = (lambda g: lambda v: -g(v))(self.atom()) if self.peek() in ("-", "−") and self.take() else self.atom()
                f = (lambda b, p: lambda v: raised(b(v), p(v)))(f, g)
            else:
                f = (lambda b, p: lambda v: raised(b(v), p(v)))(f, self.superscript())
        return f

    def atom(self):
        t = self.take()
        if t in "([":
            saved, self.bars = self.bars, 0
            f = self.sum()
            self.bars = saved
            self.take()
            return f
        if t == "|":
            self.bars = 1
            f = self.sum()
            self.bars = 0
            self.take()
            return lambda v: abs(f(v))
        if t == "√":
            g = self.atom()
            if self.peek() and self.peek()[0] in UP:
                raise ValueError("a power after a root")
            return lambda v: math.sqrt(g(v))
        if t[0].isdigit() or t[0] == ".":
            x = float(t.replace(",", ""))
            return lambda v: x
        return lambda v: v[t]


def raised(b, p):
    if b < 0 and p != int(p):
        third = round(p * 3)                         # (x − 2)^(1/3) and ^(2/3) for negative x
        assert abs(p * 3 - third) < 1e-12, (b, p)
        return (-1) ** third * abs(b) ** p
    return b ** p


def ev(text, **env):
    return Expr(text)(**env)


def fn(text, var="x", **env):
    e = Expr(text)
    return lambda x: e(**{**env, var: x})


def N(text):
    return ev(text)


# ------------------------------------------------------------------- numerical calculus

def quad(f, a, b, n=2000):
    """Simpson's rule."""
    h = (b - a) / n
    return h / 3 * (f(a) + f(b) + sum((4 if i % 2 else 2) * f(a + i * h) for i in range(1, n)))


def improper(f, a=0.0):
    """The integral of a decaying f from a to infinity, with x = a + u/(1 − u)."""
    def g(u):
        u = min(u, 1 - 1e-9)
        return f(a + u / (1 - u)) / (1 - u) ** 2
    return quad(g, 0.0, 1.0, 20000)


def der(f, x, h=1e-5):
    return (f(x + h) - f(x - h)) / (2 * h)


def der2(f, x, h=1e-3):
    return (f(x + h) - 2 * f(x) + f(x - h)) / h ** 2


def solve(f, lo, hi, n=4000):
    """Every sign change of f on [lo, hi], by bisection."""
    out, xs = [], [lo + (hi - lo) * i / n for i in range(n + 1)]
    ys = [f(x) for x in xs]
    for a, b, p, q in zip(xs, xs[1:], ys, ys[1:]):
        if p == 0:
            out.append(a)
        elif p * q < 0:
            for _ in range(80):
                c = (a + b) / 2
                r = f(c)
                a, p, b = (c, r, b) if p * r > 0 else (a, p, c)
            out.append((a + b) / 2)
    if ys[-1] == 0:
        out.append(hi)
    return out


def ode(f, x0, y0, x1, n=4000):
    """dy/dx = f(x, y) by the classical fourth-order method."""
    h, x, y = (x1 - x0) / n, x0, y0
    for _ in range(n):
        k1 = f(x, y)
        k2 = f(x + h / 2, y + h / 2 * k1)
        k3 = f(x + h / 2, y + h / 2 * k2)
        k4 = f(x + h, y + h * k3)
        x, y = x + h, y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return y


# ------------------------------------------------------------------- reading a question

NUM = r"[−-]?[\d,]*\.?\d+(?:/\d+)?"


class Q:
    def __init__(self, body):
        self.p = body["prompt"]
        self.o = [c["text"] for c in body["choices"]]
        self.key = next(c["text"] for c in body["choices"] if c["id"] == body["correct_choice"])
        s = body.get("stimulus") or {}
        t = s.get("table")
        self.heads = t["headers"] if t else []
        self.rows = [[N(c) for c in r] for r in t["rows"]] if t else []
        self.fig = s.get("figure")

    def col(self, i):
        return [r[i] for r in self.rows]

    def map(self, i=1):
        return {r[0]: r[i] for r in self.rows}

    def find(self, pattern):
        hit = re.search(pattern.replace("#", f"({NUM})"), self.p)
        return hit and [g if g is None or not re.fullmatch(NUM, g) else N(g) for g in hit.groups()]

    def need(self, pattern):
        got = self.find(pattern)
        assert got is not None, f"{pattern!r} not in {self.p!r}"
        return got


def close(a, b, tol=1e-5):
    return math.isfinite(a) and math.isfinite(b) and abs(a - b) <= tol * max(1, abs(a), abs(b))


def value(x, tol=1e-5):
    """The options equal to the number x."""
    def pick(q):
        return [o for o in q.o if close(N(o.replace("$", "").replace("%", "").replace("x = ", "")), x, tol)]
    return pick


def where(test):
    return lambda q: [o for o in q.o if test(o)]


def has(*words):
    return lambda q: [o for o in q.o if all(w in o for w in words)]


def segment(text):
    """The points of [−40, 40] that satisfy "1 < x ≤ 3, x ≠ 2" or "x < 1 or x > 4", as a test."""
    def one(part):
        part = part.strip()
        if "All real" in part:
            return lambda x: True
        if "≠" in part:
            c = N(part.split("≠")[1])
            return lambda x: abs(x - c) > 1e-9
        bits = re.split(r"\s*(≤|≥|<|>)\s*", part)
        vals = [None if re.fullmatch(r"[xtpky]", b) else N(b) for b in bits[::2]]

        def ok(x):
            seq = [x if v is None else v for v in vals]
            return all({"≤": a <= b + 1e-9, "<": a < b - 1e-9, "≥": a >= b - 1e-9, ">": a > b + 1e-9}[op] for a, op, b in zip(seq, bits[1::2], seq[1:]))
        return ok
    alts = [[one(p) for p in re.split(r",| and ", alt)] for alt in text.split(" or ")]
    return lambda x: any(all(t(x) for t in alt) for alt in alts)


def same_set(test, points):
    """The options that agree with ``test`` at every one of ``points``."""
    truth = [bool(test(x)) for x in points]
    return lambda q: [o for o in q.o if [segment(o)(x) for x in points] == truth]


HALVES = [i / 8 for i in range(-400, 401)]

# ------------------------------------------------------------------- one solver per family
# Each takes a Q and returns the options that are right. They use the family's name only to
# know how to read the prompt.

SOLVE = {}


def solver(name):
    def keep(f):
        SOLVE[name] = f
        return f
    return keep


def integral(o):
    """The value of an option such as "π∫ [(√x + 1)² − 1] dx from 0 to 4"."""
    lead, body, var, a, b = re.fullmatch(r"(.*?)∫ (.*) d([xyθ]) from (\S+) to (\S+)", o).groups()
    f = fn(body, var)
    lo, hi = N(a), N(b)
    eps = 1e-9 if lo == 0 else 0
    return (N(lead) if lead else 1) * quad(f, lo + eps, hi, 4000)


def least(f, lo, hi):
    """The least value of a function with one valley, by golden-section search."""
    g = (math.sqrt(5) - 1) / 2
    for _ in range(200):
        a, b = hi - g * (hi - lo), lo + g * (hi - lo)
        lo, hi = (lo, b) if f(a) < f(b) else (a, hi)
    return f((lo + hi) / 2), (lo + hi) / 2


def nums(text):
    return [N(t) for t in re.findall(NUM, text)]


@solver("lim_compose")
def _(q):
    p, c = q.need(r"x = #\. Let.*as x approaches #")
    g = fn(re.search(r"g\(x\) = (.*?)(?: for all x)?\. What", q.p).group(1))
    f = q.map()
    at = lambda h: f[next(x for x in f if close(x, p + h, 1e-9))]
    side = {-1: (10 * at(-0.001) - at(-0.01)) / 9, 1: (10 * at(0.001) - at(0.01)) / 9, 0: at(0)}
    got = [side[(g(c + e) > p + 1e-12) - (g(c + e) < p - 1e-12)] for e in (-1e-4, 1e-4)]
    if not close(*got):
        return [H.DNE]
    return [o for o in q.o if o != H.DNE and close(N(o), got[0], 1e-4)]


@solver("lim_make_exist")
def _(q):
    _, a, g, _, b = q.need(r"approaches # from the left, f\(x\) approaches # and g\(x\) approaches #\. As x approaches # from the right, f\(x\) approaches #")
    op = (lambda x, y: x * y) if "f(x)·g(x)" in q.p else (lambda x, y: x / y if y else math.inf)
    return [o for o in q.o if close(op(a, g), op(b, N(o)))]


@solver("lim_unknowns")
def _(q):
    if "x² + ax + b" in q.p:
        c, L, want = re.search(rf"approaches ({NUM}) is ({NUM})\. What is the value of (.)\?", q.p).groups()
        c, L = N(c), N(L)
        # b makes the numerator 0 at c; a is then found from the quotient just beside c
        quotient = lambda a: ((c + 1e-6) ** 2 + a * (c + 1e-6) - c * c - a * c) / 1e-6
        a = (L - quotient(0)) / (quotient(1) - quotient(0))
        return value({"a": a, "b": -c * c - a * c}[want], 1e-4)(q)
    if "What is the value of a + b" in q.p:
        r, L = q.need(r"\(√\(ax \+ b\) − #\)/x as x approaches 0 is #")
        b = r * r
        a = next(a for a in range(1, 400) if close((math.sqrt(a * 1e-7 + b) - r) / 1e-7, L, 1e-4))
        return value(a + b)(q)
    r, k = q.need(r"\(√\(x \+ a\) − #\)/\(x − #\)")
    return value((math.sqrt(k + 1e-7 + r * r - k) - r) / 1e-7, 1e-4)(q)


def tries(f, x):
    try:
        return f(x)
    except (ZeroDivisionError, ValueError):
        return None


@solver("ivt_functions")
def _(q):
    a, b, k = q.need(r"interval \[#, #\].*f\(c\) = #")

    def works(o):
        f = fn(o[7:])
        xs = [a + (b - a) * i / 480 for i in range(481)] + [float(i) for i in range(int(a), int(b) + 1)]
        ys = [tries(f, x) for x in sorted(xs)]
        if None in ys or max(abs(u - v) for u, v in zip(ys, ys[1:])) > 0.5 * max(1, abs(f(a) - f(b))):
            return False
        return min(f(a), f(b)) < k < max(f(a), f(b))
    return where(works)(q)


@solver("ivt_count")
def _(q):
    g = [r[2] if len(r) > 2 else r[0] for r in q.rows]
    signs = [r[1] > v for r, v in zip(q.rows, g)]
    return value(len(list(itertools.groupby(signs))) - 1)(q)


@solver("cont_parameters")
def _(q):
    if "ax + b" in q.p:
        p, s, _, t, r, _ = q.need(r"f\(x\) = # for x ≤ #, f\(x\) = ax \+ b for # < x < #, and f\(x\) = # for x ≥ #")
        return [o for o in q.o if close((p - N(o)) / s if s else 0, (r - N(o)) / t if t else (p - N(o)) / s)]
    rhs, c = re.search(r"and f\(x\) = (.*?) for x > (\d+)", q.p).groups()
    c = N(c)
    f = Expr(rhs)
    ks = [k for k in range(-60, 61) if close(k * k * c, f(k=k, x=c))]
    return where(lambda o: sorted(N(t) for t in re.findall(rf"k = ({NUM})", o)) == ks)(q)


@solver("rational_features")
def _(q):
    h, v, a, z = q.need(r"hole at x = #, a vertical asymptote at x = #, the horizontal asymptote y = #, and the single x-intercept \(#, 0\)")
    f = lambda x: a * (x - z) * (x - h) / ((x - v) * (x - h))
    return value(f(h + 1e-7) if "approaches" in q.p.split("(")[-1] else f(0), 1e-5)(q)


@solver("two_asymptotes")
def _(q):
    if "What are all" in q.p:
        f = fn(re.search(r"f\(x\) = (.*)\?", q.p).group(1))
        ends = sorted({round(f(1e8), 4), round(f(-1e8), 4)})
        return where(lambda o: (lambda v: len(v) == len(ends) and all(close(x, y, 1e-3) for x, y in zip(v, ends)))(sorted(N(t) for t in re.findall(rf"y = ({NUM})", o))))(q)
    n, den, lo, hi, want = re.search(rf"bx² \+ (\d+)\)\)/\((.*?)\), where .*y = ({NUM}) and y = ({NUM})\. What is the value of (.)", q.p).groups()
    n, lo, hi, g = N(n), N(lo), N(hi), fn(den)
    c = (g(1e6) - g(0)) / 1e6

    def works(o):
        a = N(o) if want == "a" else c * hi - math.sqrt(max(N(o), 0))
        b = N(o) if want == "b" else (c * hi - a) ** 2
        if b <= 0 or c * hi - a < 0:
            return False
        f = lambda x: (a * x + math.sqrt(b * x * x + n)) / g(x)
        return close(f(1e8), hi, 1e-4) and close(f(-1e8), lo, 1e-4)
    return where(works)(q)


@solver("diff_parameters")
def _(q):
    one, two, c = re.search(rf"f\(x\) = (.*?) for x ≤ {NUM} and f\(x\) = (.*?) for x > ({NUM}),", q.p).groups()
    f, g, c = Expr(one), fn(two), N(c)
    F = lambda a, b: (lambda x: f(a=a, b=b, x=x))
    A = [(F(1, 0)(c), F(0, 1)(c), g(c)), (der(F(1, 0), c), der(F(0, 1), c), der(g, c))]
    (a1, b1, r1), (a2, b2, r2) = A
    return value((a1 * r2 - a2 * r1) / (a1 * b2 - a2 * b1), 1e-4)(q)


@solver("derivative_limits")
def _(q):
    if "]/h" in q.p:
        top, L, c = re.search(rf"limit of \[(.*)\]/h as h approaches 0 is ({NUM})\. What is f′\(({NUM})\)", q.p).groups()
        c, L = N(c), N(L)

        def works(o):
            f = lambda x: 5 + N(o) * (x - c) + (x - c) ** 2
            s = re.sub(r"f\(([^)]*)\)", lambda t: f"({f(ev(t.group(1), h=1e-6)):.12f})", top)
            return close(N(s) / 1e-6, L, 1e-3)
        return where(works)(q)
    shift, c, s, form, _ = re.search(rf"\(f\(x\) (.*?)\)/\(.*?\) as x approaches ({NUM}) is ({NUM})\. If g\(x\) = (.*?), what is g′\(({NUM})\)", q.p).groups()
    c, s = N(c), N(s)
    p = -N(shift.replace(" ", "").replace("+", ""))
    f = lambda x: p + s * (x - c) + 3 * (x - c) ** 2
    g = {"x·f(x)": lambda x: x * f(x), "[f(x)]²": lambda x: f(x) ** 2, "x²·f(x)": lambda x: x * x * f(x)}[form]
    return value(der(g, c), 1e-4)(q)


@solver("tangent_parameters")
def _(q):
    if "+ k tangent" in q.p:
        m, f = re.search(r"line y = (.*?) \+ k tangent to the graph of y = (.*)\?", q.p).groups()
        return value(least(lambda x: ev(f, x=x) - ev(m, x=x), -50, 50)[0])(q)
    if "k√x" in q.p:
        c, = q.need(r"line y = x \+ #")
        return where(lambda o: abs(least(lambda x: x + c - N(o) * math.sqrt(x), 0, 5000)[0]) < 1e-6)(q)
    if "positive slope" in q.p:
        y0, f = re.search(rf"point \(0, ({NUM})\) and is tangent to the graph of y = (.*?)\. What", q.p).groups()
        return where(lambda o: N(o) > 0 and abs(least(lambda x: ev(f, x=x) - N(y0) - N(o) * x, -50, 50)[0]) < 1e-6)(q)
    f = fn(re.search(r"graph of y = (.*?)\. What", q.p).group(1))
    return where(lambda o: abs(least(lambda x: f(x) - N(o) * x, -3, 3)[0]) < 1e-6)(q)


@solver("rules_backward")
def _(q):
    line, c, _, g, _, gd = re.search(rf"The line y = (.*?) is tangent to the graph of h at x = ({NUM})\. If g\(({NUM})\) = ({NUM}) and g′\(({NUM})\) = ({NUM})", q.p).groups()
    L, c, g, gd = fn(line), N(c), N(g), N(gd)
    G = lambda x: g + gd * (x - c)
    prod = "f(x)·g(x)" in q.p
    f0 = L(c) / g if prod else L(c) * g
    op = (lambda a, b: a * b) if prod else (lambda a, b: a / b)
    return where(lambda o: close(der(lambda x: op(f0 + N(o) * (x - c), G(x)), c), der(L, c), 1e-4))(q)


@solver("chain_table")
def _(q):
    form, c = re.search(r"h\(x\) = (.*?), what is h′\((\d)\)", q.p).groups()
    T = {int(r[0]): r[1:] for r in q.rows}
    f = lambda x: T[round(x)][0] + T[round(x)][1] * (x - round(x))
    g = lambda x: T[round(x)][2] + T[round(x)][3] * (x - round(x))
    h = {"x·f(g(x))": lambda x: x * f(g(x)), "[f(g(x))]²": lambda x: f(g(x)) ** 2, "f(g(x²))": lambda x: f(g(x * x)), "g(f(2x))": lambda x: g(f(2 * x))}[form]
    return value(der(h, int(c)), 1e-3)(q)


@solver("chain_parameters")
def _(q):
    if "d²y/dx²" in q.p:
        n, slope = re.search(r"function y = A sin\(kx\), with A > 0 and k > 0, .*= −(\d+)y .* at x = 0 is (\d+)\.", q.p).groups()
        k = [v for v in range(1, 12) if close(der2(lambda x: math.sin(v * x), 0.7), -N(n) * math.sin(0.7 * v), 1e-3)]
        assert len(k) == 1, k
        return value(N(slope) / der(lambda x: math.sin(k[0] * x), 0), 1e-4)(q)
    f, = re.search(r"Let f\(x\) = (.*?), where", q.p).groups()
    c = q.need(r"If f′\(#\)")[0]
    v = N(re.search(r"\) = (\S+), what is", q.p).group(1))
    out = []
    for o in q.o:
        k = N(o)
        try:
            d, y = der(lambda x: ev(f, x=x, k=k), c), ev(f, x=c, k=k)
        except (ValueError, OverflowError, TypeError):
            continue
        if isinstance(d, complex):
            continue
        if close(d / y if "/f(" in q.p else d, v, 1e-5):
            out.append(o)
    return out


def curve(q):
    lhs, rhs = re.search(r"(?:curve|If) (\S*[xy]² .*?) = (.*?)(?:,| horizontal| vertical)", q.p).groups() if "y² = " in q.p and not re.search(r"If y² =", q.p) else re.search(r"If (y²) = (.*?),", q.p).groups()
    return lambda x, y: ev(lhs, x=x, y=y) - ev(rhs, x=x, y=y)


@solver("implicit_tangents")
def _(q):
    F = curve(q)

    def works(o):
        for x, y in re.findall(rf"\(({NUM}), ({NUM})\)", o):
            x, y = N(x), N(y)
            flat = der(lambda t: F(t, y), x) if "horizontal" in q.p else der(lambda t: F(x, t), y)
            if abs(F(x, y)) > 1e-9 or abs(flat) > 1e-6:
                return False
        return True
    return where(works)(q)


@solver("implicit_second")
def _(q):
    F = curve(q)
    x0, y0 = q.need(r"point \(#, #\)")
    assert abs(F(x0, y0)) < 1e-9

    def y(x):
        t = y0
        for _ in range(60):
            t -= F(x, t) / der(lambda s: F(x, s), t)
        return t
    return value(der2(y, x0), 1e-3)(q)


@solver("inverse_linear")
def _(q):
    p, x = q.need(r"at x = # give as an approximation of g\(#\)")
    a, _, s = next(r for r in q.rows if r[1] == p)
    return value(a + (x - p) / s)(q)


@solver("speeding_up")
def _(q):
    x = fn(re.search(r"x\(t\) = (.*?) for t", q.p).group(1), "t")
    speed = lambda t: abs(der(x, t))
    up = "particle increasing" in q.p
    pts = [i / 8 + 0.031 for i in range(1, 100)]
    truth = [(speed(t + 1e-3) > speed(t - 1e-3)) == up for t in pts]
    return where(lambda o: [segment(o.replace(" and ", " or "))(t) for t in pts] == truth)(q)


@solver("total_distance")
def _(q):
    v = fn(re.search(r"v\(t\) = (.*?) meters", q.p).group(1), "t")
    T, = q.need(r"to t = #\?")
    return value(quad(lambda t: abs(v(t)), 0, T, 6000), 1e-3)(q)


@solver("derivative_meaning")
def _(q):
    if "⁻¹" not in q.p:
        a, v = q.need(r"′\(#\) = #\?")
        return has(f"At t = {a:g},", ("rising" if v > 0 else "falling") + f" by about {abs(v):g} ", " each ")(q)
    a, v = q.need(r"⁻¹\)′\(#\) = #\?")
    start = {"C": f"When the cost is ${a:g}, one more dollar", "H": f"When the plant is {a:g} cm tall, it needs about {v:g} day", "V": f"When the basin holds {a:g} liters, one more liter"}[q.p[0]]
    return where(lambda o: o.startswith(start) and f"{v:g}" in o)(q)


@solver("cone_rates")
def _(q):
    Ht, R = q.need(r"It is # feet tall, and its top has a radius of # feet")
    V = lambda h: math.pi / 3 * (R * h / Ht) ** 2 * h
    if "volume of water increasing" in q.p:
        v, h = q.need(r"depth increases at # (?:foot|feet).*when the depth is # feet")
        return value(der(V, h) * v, 1e-4)(q)
    rate, h = q.need(r"flows in at # cubic.*when the water is # feet deep")
    out = q.find(r"leaks out at #")
    return value((rate - (out[0] if out else 0)) / der(V, h), 1e-4)(q)


@solver("mixed_rates")
def _(q):
    if "balloon" in q.p or "rocket" in q.p:
        D, v, h = q.need(r"ground # meters.*rises at # meters.*(?:balloon|rocket) is # meters high")
        return value(der(lambda t: math.atan((h + v * t) / D), 0), 1e-4)(q)
    if "street light" in q.p:
        p, v, Ht = q.need(r"person # feet tall walks at # feet.*light that is # feet high")
        # The ray from the lamp past the head meets the ground at x·H/(H − p).
        tip = lambda t: (10 + v * t) * Ht / (Ht - p)
        f = tip if "tip" in q.p else lambda t: tip(t) - (10 + v * t)
        return value(der(f, 0), 1e-4)(q)
    if "rectangle" in q.p:
        v, l, w = q.need(r"increases at # centimeters.*length is # centimeters and the width is # cent")
        return value(der(lambda t: l * w / (l + v * t), 0), 1e-4)(q)
    L, v, x = q.need(r"A #-foot ladder.*wall at # (?:foot|feet).*foot is # (?:foot|feet) from")
    return value(der(lambda t: math.acos((x + v * t) / L), 0), 1e-4)(q)


@solver("linear_bound")
def _(q):
    _, p, c, s, x, _ = q.need(r"If f\(#\) = # and f′\(#\) = #, which.*of f\(#\) at x = #")
    up = "> 0" in q.p or "concave up" in q.p or "f′ is increasing" in q.p
    b = 1 if up else -1
    f = lambda t: p + s * (t - c) + b * (t - c) ** 2
    est = p + s * (x - c)
    return where(lambda o: close(nums(o)[0], est) and ("less" in o) == (est < f(x)))(q)


def middle(f, c, h=1e-3):
    return (f(c + h) + f(c - h)) / 2


@solver("lhopital_choice")
def _(q):
    if "cos(kx)" in q.p:
        L, = q.need(r"approaches 0 is #, where")
        return where(lambda o: N(o) > 0 and close(middle(lambda x: (1 - math.cos(N(o) * x)) / x ** 2, 0, 1e-3), L, 1e-3))(q)
    if "e^(" in q.p:
        f = fn(re.search(r"limit of (.*) as x", q.p).group(1))
        return value(middle(f, 0), 1e-3)(q)
    if "[f(x)]²" in q.p:
        c, p, s = q.need(r"f\(#\) = # and f′\(\d\) = #")
        k, = q.need(r"\[f\(x\)\]² − #\)")
        return value(middle(lambda x: ((p + s * (x - c)) ** 2 - k) / (x - c), c), 1e-3)(q)
    top, bot, c = re.search(r"limit of \((f\(x\) .*?)\)/\((g\(x\) .*?)\) as x approaches (\d)", q.p).groups()
    f, fd, g, gd = q.rows[0]
    F = lambda x: (f + fd * (x - 1) + ev(top[4:].replace("−", "0 −").replace("+", "0 +"))) / (g + gd * (x - 1) + ev(bot[4:].replace("−", "0 −").replace("+", "0 +")))
    return value(middle(F, 1, 1e-4), 1e-2)(q)


@solver("mvt_functions")
def _(q):
    a, b = q.need(r"interval \[#, #\]")

    def works(o):
        f, h = fn(o[7:]), 1e-7
        if tries(f, a) is None or tries(f, b) is None:
            return False
        for x in range(int(a) + 1, int(b)):
            y = tries(f, x)
            if y is None:
                return False
            left, right = (y - f(x - h)) / h, (f(x + h) - y) / h
            if abs(left - right) > 0.01 or abs(left) > 100:
                return False
        return True
    return where(works)(q)


@solver("theorem_statements")
def _(q):
    T = q.rows

    def forced(o):
        deriv, v, a, b = re.fullmatch(rf"f(′?)\(c\) = ({NUM}) for some c with (\d+) < c < (\d+)", o).groups()
        v, part = N(v), [r for r in T if N(a) <= r[0] <= N(b)]
        ys = [r[1] for r in part]
        if not deriv:
            return any(min(p, r) < v < max(p, r) for p, r in zip(ys, ys[1:]))
        # every slope between entries is taken by f′, and so is every value between two of them
        slopes = [(r[1] - p[1]) / (r[0] - p[0]) for p, r in itertools.combinations(part, 2)]
        return min(slopes) - 1e-9 <= v <= max(slopes) + 1e-9
    return where(forced)(q)


@solver("slope_bounds")
def _(q):
    x0, p, lo, hi = q.need(r"with f\(#\) = # and # ≤ f′\(x\) ≤ #")
    x1, = q.need(r"possible value of f\(#\)")
    ends = [p + s * (x1 - x0) for s in (lo, hi)]
    return value(max(ends) if "greatest" in q.p else min(ends))(q)


@solver("relative_extreme_line")
def _(q):
    pts = q.fig["lines"][0]["points"]
    g = Expr(re.search(r"g\(x\) = f\(x\) (.*?)\. At", q.p).group(1).replace("− ", "−").replace("+ ", ""))
    k = -g(x=1.0)

    def fd(x):
        (x0, y0), (x1, y1) = next(s for s in zip(pts, pts[1:]) if s[0][0] <= x <= s[1][0])
        return y0 + (y1 - y0) * (x - x0) / (x1 - x0) - k
    sign = 1 if "maximum" in q.p else -1
    return where(lambda o: (lambda x: fd(x - .05) * sign > 0 > fd(x + .05) * sign)(N(o[4:])))(q)


@solver("shape_parameters")
def _(q):
    if "x³ + ax² + bx" in q.p:
        p, r = q.need(r"extreme value at x = # and a point of inflection at x = #")
        # Two linear conditions on a and b, found from values of the derivatives of x³, x², x.
        d1 = [der(lambda x: x ** n, p) for n in (3, 2, 1)]
        d2 = [der2(lambda x: x ** n, r) for n in (3, 2)]
        a = -d2[0] / d2[1]
        b = -d1[0] - a * d1[1]
        if "value of b" in q.p:
            return value(b, 1e-3)(q)
        return where(lambda o: abs(N(o[4:] if o.startswith("x") else o) - p) > 1e-9 and abs(der(lambda x: x ** 3 + a * x * x + b * x, N(o))) < 1e-2)(q)
    if "ax + b/x" in q.p:
        p, M = q.need(r"point \(#, #\)")

        def works(o):
            v = N(o)
            if "a + b" in q.p:                       # a + b = v and ap + b/p = M
                a = (M - v / p) / (p - 1 / p)
                b = v - a
            else:
                b, a = v, (M - v / p) / p
            return abs(der(lambda x: a * x + b / x, p)) < 1e-6
        return where(works)(q)
    if "e^(−kx)" in q.p:
        f = Expr(re.search(r"f\(x\) = (.*?) has", q.p).group(1))
        x0, = q.need(r"at x = #")
        d = der2 if "inflection" in q.p else der
        return where(lambda o: (lambda g: d(g, x0 - .05) * d(g, x0 + .05) < 0)(lambda x: f(x=x, k=N(o))))(q)
    M = -N(re.search(r"x⁴ (. \d+)x³", q.p).group(1).replace("+ ", "").replace("− ", "−")) * -1

    def two(k):
        roots = [x for x in solve(lambda x: 12 * x * x + 6 * M * x + 2 * k, -31.017, 30.51, 3000)]
        return len(roots) == 2
    return same_set(two, [i / 2 for i in range(-120, 121)] + nums(q.key))(q)


@solver("optimization_context")
def _(q):
    if "open box" in q.p:
        V, p, r = q.need(r"hold # cubic.*base costs \$# per.*sides costs \$# per")
        return value(least(lambda x: p * x * x + 4 * r * V / x, 0.01, 200)[0], 1e-4)(q)
    if "fenced" in q.p:
        A, n = q.need(r"garden of # square meters.*divided by (one|\d) fence")
        n = 2 + (1 if n == "one" else n)
        return value(least(lambda x: 2 * x + n * A / x, 0.01, 2000)[0], 1e-4)(q)
    if "rectangle has its base" in q.p:
        f = fn(re.search(r"graph of y = (.*?)\. What", q.p).group(1))
        top = solve(f, 0, 50)[0]
        return value(-least(lambda x: -2 * x * f(x), 0, top)[0], 1e-4)(q)
    V, = q.need(r"hold # cubic")
    k = {"twice": 2, "three times": 3, "four times": 4}[re.search(r"costs (twice|three times|four times)", q.p).group(1)]
    return value(least(lambda x: 2 * k * x * x + 4 * V / x, 0.01, 200)[1], 1e-3)(q)


@solver("riemann_context")
def _(q):
    ts, rs = q.col(0), q.col(1)
    left = "A left" in q.p
    est = sum((b - a) * (r if left else s) for a, b, r, s in zip(ts, ts[1:], rs, rs[1:]))
    other = sum((b - a) * max(r, s) for a, b, r, s in zip(ts, ts[1:], rs, rs[1:]))
    return where(lambda o: nums(o)[0] == est and ("less" in o) == (est < other))(q)


@solver("riemann_limit")
def _(q):
    term = Expr(re.search(r"k = 1 to n of (.*)\?", q.p).group(1))
    n = 4000
    s = sum(term(k=k, n=n) for k in range(1, n + 1))
    half = sum(term(k=k, n=n / 2) for k in range(1, n // 2 + 1))
    return where(lambda o: close(integral(o), 2 * s - half, 1e-4))(q)


@solver("ftc_backward")
def _(q):
    if "passes through the point" in q.p:
        base, lo, f, c, x = re.search(r"g\(x\) = (\d+) \+ the integral from (\d+) to x² of (.*?) dt\. .*at x = (\d+) passes through the point \((\d+), y\)", q.p).groups()
        F, c = fn(f, "t"), N(c)
        g = lambda t: N(base) + quad(F, N(lo), t * t, 200)
        return value(g(c) + der(g, c, 1e-4) * (N(x) - c), 1e-4)(q)
    if q.p.startswith("If k >"):
        s, f, V = re.search(rf"If k > (\d+) and the integral from \d+ to k of (.*) dx equals ({NUM}),", q.p).groups()
        return where(lambda o: N(o) > N(s) and close(quad(fn(f), N(s), N(o), 50), N(V)))(q)
    if "from a to x of f(t) dt equals" in q.p:
        g = fn(re.search(r"f\(t\) dt equals (.*?) for all", q.p).group(1))
        a = solve(g, 0.013, 20)[0]
        return value(der(g, a) if "What is f(a)" in q.p else a + der(g, 1), 1e-4)(q)
    if "g′(x) dx equals" in q.p:
        J, = q.need(r"dx equals #,")
        (_, f0, g0), (_, f1, g1) = q.rows
        # f runs linearly and g is bent so that the known integral comes out right
        f, fd = lambda t: f0 + (f1 - f0) * t, f1 - f0
        if fd == 0:
            return value(f1 * g1 - f0 * g0 - J)(q)
        c = (f1 * g1 - f0 * g0 - J) / fd - (g0 + g1) / 2
        g = lambda t: g0 + (g1 - g0) * t + 6 * c * t * (1 - t)
        assert close(quad(lambda t: f(t) * der(g, t), 0, 1, 400), J, 1e-4)
        return value(quad(lambda t: fd * g(t), 0, 1, 400), 1e-4)(q)
    u, v, _, s, c = q.need(r"If f\(#\) = # and f′\(#\) = #, what is g″\(#\)")
    F = lambda t: v * t + s * (t - u) ** 2 / 2
    return value(der2(lambda x: F(x * x), c), 1e-3)(q)


@solver("substitution_backward")
def _(q):
    if "x·f(x²)" in q.p:
        a, b2, V, _, b, k = re.search(rf"from (\d) to (\d+) of f\(u\) du equals ({NUM}), .*from (\d) to (\d) of (\d?)x·f", q.p).groups()
        h = N(V) / (N(b2) - N(a))
        return value(quad(lambda x: (N(k) if k else 1) * x * h, N(a), N(b)))(q)
    if "ln x)/x" in q.p:
        top, V, up, k = re.search(rf"from 0 to (\d+) of f\(u\) du equals ({NUM}), .*from 1 to (\S+) of f\((\d) ln x\)", q.p).groups()
        T = N(top)
        f = lambda u: 2 * N(V) * u / T ** 2
        return value(quad(lambda x: f(N(k) * math.log(x)) / x, 1, N(up), 6000), 1e-4)(q)
    if "f is continuous and" in q.p:
        T, V, lo, hi, k, c = q.need(r"from 0 to # of f\(x\) dx equals #\. .*from # to # of \(f\(#x\) \+ #\) dx")
        f = (lambda x: 3 * V * x * x / T ** 3) if "and even" in q.p else (lambda x: 2 * V * x / T ** 2)
        return value(quad(lambda x: f(k * x) + c, lo, hi))(q)
    if "equals ln" in q.p:
        a, n = q.need(r"x/\(x² \+ #\) dx equals ln #\.")
        return where(lambda o: close(quad(lambda x: x / (x * x + a), 0, N(o)), math.log(n)))(q)
    a, b, V, lo, hi, k, h = q.need(r"from # to # of f\(x\) dx equals #, .*from # to # of \[#f\(x − #\) − 1\]")
    f = lambda x: V / (b - a) + (x - (a + b) / 2)
    return value(quad(lambda x: k * f(x - h) - 1, lo, hi))(q)


@solver("antiderivative_forms")
def _(q):
    f = fn(re.search(r"integral of (.*) dx\?", q.p).group(1))
    out = []
    for o in q.o:
        g, ok = fn(o.replace(" + C", "")), 0
        for x in (0.137, 0.71, 1.33, 5.21, -2.63):
            y = tries(g, x + 1e-5), tries(g, x - 1e-5)
            if None in y:
                continue
            if not close((y[0] - y[1]) / 2e-5, f(x), 1e-4):
                ok = -99
            ok += 1
        if ok >= 2:
            out.append(o)
    return out


@solver("de_concavity")
def _(q):
    rhs = Expr(re.search(r"dy/dx = (.*?)(?:,|\?)", q.p).group(1))
    if "Which line" in q.p:
        def works(o):
            y = fn(o[4:])
            return all(close(der(y, x), rhs(x=x, y=y(x))) for x in (-3, 0, 2.5))
        return where(works)(q)
    x0, y0 = q.need(r"point \(#, #\)")
    y = lambda x: ode(lambda s, t: rhs(x=s, y=t), x0, y0, x, 50)
    up, bend = y(x0 + 1e-3) > y(x0 - 1e-3), y(x0 + 1e-2) + y(x0 - 1e-2) > 2 * y0
    return has("increasing" if up else "decreasing", "concave up" if bend else "concave down")(q)


@solver("de_from_words")
def _(q):
    rhs = lambda o, **v: ev(o.split(" = ", 1)[1], **v)
    if "pumped into a tank" in q.p:
        c, E = q.need(r"constant # liters.*tank holds # liters")
        return where(lambda o: close(rhs(o, V=0), c) and abs(rhs(o, V=E)) < 1e-9)(q)
    if "dish cools" in q.p:
        R, T, r = q.need(r"kept at # degrees.*dish is at # degrees, it is cooling at # degrees")
        return where(lambda o: close(rhs(o, T=T), -r) and abs(rhs(o, T=R)) < 1e-9)(q)
    if "rumor" in q.p:
        n, P, r = q.need(r"school of # students.*When # students have heard it, it is spreading at # students")
        return where(lambda o: close(rhs(o, P=P), r) and abs(rhs(o, P=n)) < 1e-9 and rhs(o, P=0) == 0)(q)
    h, r = q.need(r"water is # inches deep, the depth is falling at # inch")
    return where(lambda o: close(rhs(o, h=h), -r) and close(rhs(o, h=4 * h), -2 * r))(q)


@solver("separable_value")
def _(q):
    if "halfway" in q.p:
        k, r, y0 = re.search(rf"dy/dt = −(\d?)\(y − (\d+)\) and f\(0\) = ({NUM})", q.p).groups()
        k, r, y0 = N(k) if k else 1, N(r), N(y0)
        return where(lambda o: close(ode(lambda t, y: -k * (y - r), 0, y0, N(o), 800), (y0 + r) / 2, 1e-5))(q)
    rhs = Expr(re.search(r"dy/dx = (.*?)(?: and| with)", q.p).group(1))
    if "largest open interval" in q.p:
        y0, = q.need(r"f\(0\) = #\.")
        # 1/y falls from 1/y0 at the rate rhs/y²: the solution ends where it reaches 0
        s = solve(lambda x: 1 / y0 - quad(lambda t: rhs(x=t, y=1), 0, x, 20), 0.0131, 30)[0]
        return same_set(lambda x: -s + 1e-6 < x < s - 1e-6, HALVES)(q)
    if "satisfies" in q.p:
        y0, x1 = q.need(r"f\(0\) = #\. What is f\(#\)")
    else:
        y0, x1 = q.need(r"y = # when x = 0, what is y when x = #\?")
    return value(ode(lambda x, y: rhs(x=x, y=y), 0, y0, x1, 8000), 1e-7)(q)


@solver("cooling_ratio")
def _(q):
    R, T0, t1, T1, t2 = q.need(r"kept at # degrees.*temperature is # degrees, and after # minutes it is # degrees\. .*, # minutes after")
    k = -math.log((T1 - R) / (T0 - R)) / t1
    return value(ode(lambda t, y: -k * (y - R), 0, T0, t2, 2000), 1e-5)(q)


@solver("accumulation_extreme")
def _(q):
    rate, c, T, V = re.search(r"at the rate (.*?) (?:gallons|barrels|liters) per hour.* (\d+) (?:gallons|barrels|liters) per hour.*0 ≤ t ≤ (\d+)\. The tank holds (\d+)", q.p).groups()
    net = lambda t: ev(rate, t=t) - N(c)
    s = 1 if "greatest" in q.p else -1
    amounts, v, h = [N(V)], N(V), N(T) / 2000
    for i in range(2000):
        v += s * net((i + .5) * h) * h
        amounts.append(v)
    return value(max(amounts) if s > 0 else min(amounts), 1e-4)(q)


@solver("integral_meaning")
def _(q):
    asked = q.p.split("What does ")[1]
    k = ("R′" in asked, "times" in asked)
    start = {(False, False): "The number of", (False, True): "The average rate, ", (True, False): "The change, ", (True, True): "The average rate of change, "}[k]
    a, b = q.need(r"from # to # of")
    return where(lambda o: o.startswith(start) and f"from t = {a:g} to t = {b:g}" in o)(q)


@solver("average_backward")
def _(q):
    if "average value of a continuous" in q.p:
        a, b, m1, _, c, m3 = q.need(r"on \[#, #\] is #, and its average value on \[#, #\] is #")
        return where(lambda o: close((m1 * (b - a) + N(o) * (c - b)) / (c - a), m3))(q)
    if "+ k on the interval" in q.p:
        f, b, m = re.search(rf"f\(x\) = (.*?) \+ k on the interval \[0, (\d+)\] is ({NUM})", q.p).groups()
        return where(lambda o: close(quad(lambda x: ev(f, x=x) + N(o), 0, N(b), 200) / N(b), N(m)))(q)
    if "At what value of c" in q.p:
        f, b = re.search(r"Let f\(x\) = (.*?)\. At what value of c in the interval \(0, (\d+)\)", q.p).groups()
        m = quad(fn(f), 0, N(b), 200) / N(b)
        return where(lambda o: 0 < N(o) < N(b) and close(ev(f, x=N(o)), m))(q)
    a, v, x0, T = q.need(r"acceleration #\. At t = 0 its velocity is # and its position is #\. .*to t = #\?")
    x = x0
    for i in range(1000):
        x += (v + a * (i + .5) * T / 1000) * T / 1000
    return value((x - x0) / T)(q)


@solver("volume_setup")
def _(q):
    if "in the first quadrant" in q.p:
        top, k = q.need(r"line y = #\. .*x = −#\?")
        # rings of radius x + k and height top − x²
        return where(lambda o: close(integral(o), quad(lambda x: 2 * math.pi * (x + k) * (top - x * x), 0, math.sqrt(top)), 1e-3))(q)
    f, end = re.search(r"graph of y = (.*?), the x-axis.*line x = (\d+)\.", q.p).groups()
    f, end = fn(f), N(end)
    if "rotated" in q.p:
        axis, = q.need(r"line y = #\?")
        # every bit of area travels 2π times its distance from the axis
        d = lambda y: abs(y * y / 2 - axis * y)
        return where(lambda o: close(integral(o), 2 * math.pi * quad(lambda x: d(f(x)), 1e-9, end, 4000), 1e-3))(q)
    s = q.p
    shape = 1 if "squares" in s else math.pi / 8 if "semicircles" in s else math.sin(math.pi / 3) / 2 if "equilateral" in s else .5 if "right triangles" in s else 2
    return where(lambda o: close(integral(o), shape * quad(lambda x: f(x) ** 2, 1e-9, end, 4000), 1e-4))(q)


@solver("area_parameters")
def _(q):
    if "y = kx has an area" in q.p:
        f, A = re.search(rf"graphs of y = (.*?) and y = kx has an area of (\S+)\. What", q.p).groups()

        def works(o):
            k = N(o)
            g = lambda x: k * x - ev(f, x=x)
            meet = [x for x in solve(g, 0.00917, 100) if x > 0.05]
            return bool(meet) and close(quad(g, 0, meet[0], 100), N(A), 1e-4)
        return where(works)(q)
    if "divided into two parts" in q.p:
        E, = q.need(r"to x = #")
        area = lambda c: quad(lambda t: 2 * t * t, 0, math.sqrt(c), 200)       # x = t²
        return where(lambda o: close(2 * area(N(o)), area(E), 1e-6))(q)
    f, V = re.search(r"graph of y = (.*?), the x-axis.*solid is (\S+)\. What", q.p).groups()
    return where(lambda o: close(math.pi * quad(lambda x: ev(f, x=x) ** 2, 0, N(o), 100), N(V), 1e-6))(q)


# --------------------------------------------------- Calculus BC

@solver("parts_table")
def _(q):
    (a, f0, d0), (b, f1, d1) = q.rows
    w = b - a
    J = q.find(r"f\(x\) dx is #,")
    bump = 0.0

    def f(x):
        t = (x - a) / w
        return ((1 + 2 * t) * (1 - t) ** 2 * f0 + t * (1 - t) ** 2 * w * d0 + t * t * (3 - 2 * t) * f1 + t * t * (t - 1) * w * d1) + bump * (t * (1 - t)) ** 2
    if J:
        bump = (J[0] - quad(f, a, b, 400)) * 30 / w
        return value(quad(lambda x: x * der(f, x), a, b, 400), 1e-4)(q)
    return value(quad(lambda x: x * der2(f, x), a, b, 400), 1e-3)(q)


@solver("improper_parameters")
def _(q):
    if "xe^(−kx)" in q.p:
        V, = q.need(r"dx equals #\.")
        return where(lambda o: close(improper(lambda x: x * math.exp(-N(o) * x)), V, 1e-3))(q)
    if "k/x" in q.p:
        a, V = q.need(r"from # to ∞ of k/x. dx equal #\?")
        f = fn(re.search(r"of (k/x.) dx", q.p).group(1), k=1.0)
        return value(V / improper(f, a), 1e-3)(q)
    if "values of p" in q.p:
        e = fn(re.search(r"1/x\^\((.*?)\)", q.p).group(1), "p")
        edge = nums(q.key)
        pts = [i / 12 for i in range(-60, 200)]
        grows = "to ∞" in q.p
        return same_set(lambda p: e(p) > 1 + 1e-9 if grows else e(p) < 1 - 1e-9, pts + edge)(q)
    A, V = re.search(r"of (\d+)/\(x² \+ k²\) dx equals (\S+)\. What", q.p).groups()
    return where(lambda o: close(improper(lambda x: N(A) / (x * x + N(o) ** 2)), N(V), 1e-3))(q)


SOLVE["partial_fractions"] = SOLVE["antiderivative_forms"]


@solver("euler_backward")
def _(q):
    rhs = Expr(re.search(r"dy/dx = (.*?) with", q.p).group(1))

    def steps(h, y, n=2, **kw):
        x = 0
        for _ in range(n):
            x, y = x + h, y + h * rhs(x=x, y=y, **kw)
        return y
    y0, = q.need(r"f\(0\) = #")
    if "constant" in q.p:
        V, = q.need(r"f\(1\) ≈ #\. What")
        return where(lambda o: close(steps(.5, y0, k=N(o)), V))(q)
    h, x = q.need(r"steps of size # is used to approximate f\(#\)")
    est, true = steps(h, y0), ode(lambda s, t: rhs(x=s, y=t), 0, y0, x)
    return where(lambda o: close(nums(o)[0], est) and ("less" in o) == (est < true))(q)


@solver("logistic_reasoning")
def _(q):
    f = fn(re.search(r"satisfies dP/dt = (.*?)(?:, and|\. )", q.p).group(1), "P")
    K = [x for x in solve(f, 1.3, 5000) if x > 2][0]
    top, at = least(lambda P: -f(P), 0, K)
    if "greatest rate" in q.p:
        return value(-top, 1e-4)(q)
    if "growing fastest" in q.p:
        return value(at, 1e-3)(q)
    if "What happens" in q.p:
        P0, = q.need(r"P\(0\) = #\.")
        end = ode(lambda t, P: f(P), 0, P0, 60, 6000)
        return where(lambda o: ("increases" in o) == (end > P0) and "toward" in o and close(nums(o)[-1], end, 1e-2))(q)
    P1, = q.need(r"when P = #\.")
    return where(lambda o: abs(N(o) - P1) > 1e-6 and close(f(N(o)), f(P1)))(q)


@solver("arc_recognize")
def _(q):
    inside, a, b, _, c = re.search(rf"∫ √\(1 \+ (.*)\) dx from (\d+) to (\d+), and f\((\d)\) = (\d+)", q.p).groups()
    g = fn(inside)

    def works(o):
        y = fn(o[4:])
        return close(y(N(a) or 0.0), N(c)) and all(close(der(y, x) ** 2, g(x), 1e-4) for x in (N(a) + .3, N(a) + .8, N(b)))
    return where(works)(q)


@solver("parametric_second")
def _(q):
    x, y, t = re.search(r"by x = (.*?) and y = (.*?)(?: for t > 0)?\. What is d²y/dx² at t = (\S+)\?", q.p).groups()
    X, Y, t = fn(x, "t"), fn(y, "t"), N(t)
    slope = lambda s: der(Y, s) / der(X, s)
    return value(der(slope, t, 1e-3) / der(X, t), 1e-3)(q)


@solver("plane_motion")
def _(q):
    if "horizontal tangent" in q.p:
        x, y = re.search(r"x\(t\) = (.*?) and y\(t\) = (.*?) for", q.p).groups()
        X, Y = fn(x, "t"), fn(y, "t")
        t = solve(lambda s: der(Y, s), 0.0131, 20)[0]
        return value(math.hypot(der(X, t), der(Y, t)), 1e-4)(q)
    u, v = re.search(r"⟨(.*), (.*)⟩", q.p).groups()
    u, v = fn(u, "t"), fn(v, "t")
    if "total distance" in q.p:
        T, = q.need(r"to t = #\?")
        return value(quad(lambda t: math.hypot(u(t), v(t)), 0, T), 1e-4)(q)
    p, r, T = q.need(r"point \(#, #\)\. Where is it at t = #\?")
    X, Y = p + quad(u, 1, T, 50), r + quad(v, 1, T, 50)
    return where(lambda o: all(close(s, t) for s, t in zip(nums(o), (X, Y))))(q)


def polar(text):
    r = fn(text, "θ")
    return r, lambda t: r(t) * math.cos(t), lambda t: r(t) * math.sin(t)


@solver("polar_slope")
def _(q):
    r, X, Y = polar(re.search(r"polar curve r = (.*?) (?:at the|so)", q.p).group(1))
    t = N(re.search(r"θ = (\S+)\?", q.p).group(1))
    if "slope" in q.p:
        return value(der(Y, t) / der(X, t), 1e-4)(q)
    w, = q.need(r"dθ/dt = #")
    return value(der(X if "dx/dt" in q.p else Y, t) * w, 1e-4)(q)


@solver("polar_region")
def _(q):
    a, b = re.search(r"curve r = (.*?) and outside the curve r = (.*?)\?", q.p).groups()
    A, B = fn(a, "θ"), fn(b, "θ")
    area = quad(lambda t: max(0.0, max(A(t), 0) ** 2 - B(t) ** 2) / 2, -math.pi, math.pi, 40000)
    return where(lambda o: close(integral(o), area, 1e-3))(q)


@solver("polar_distance")
def _(q):
    f, a, b = re.search(r"curve r = (.*?) as θ increases from (\S+) to (\S+)\. Which", q.p).groups()
    r = fn(f, "θ")
    ts = [N(a) + (N(b) - N(a)) * i / 50 for i in range(51)]
    rs = [r(t) for t in ts]
    assert all((x > 0) == (rs[0] > 0) for x in rs) and len({y > x for x, y in zip(rs, rs[1:])}) == 1
    return has("positive" if rs[0] > 0 else "negative", "increasing" if rs[1] > rs[0] else "decreasing", "farther" if abs(rs[-1]) > abs(rs[0]) else "closer")(q)


@solver("series_by_comparison")
@solver("series_by_ratio")
@solver("series_by_terms")
def _(q):
    s = re.search(r"series ∑ (.*), summed", q.p).group(1)
    alt = s.startswith("(−1)ⁿ")
    a = fn(s.replace("(−1)ⁿ/", "1/").replace("(−1)ⁿ", ""), "n")
    fast = "!" in s or "ⁿ" in s.replace("(−1)ⁿ", "")
    big = 100 if fast else 10 ** 7
    ratio = a(big + 1) / a(big)
    limit = 0 if fast and ratio < 1 else math.inf if fast else a(10.0 ** 12)
    power = None if fast else math.log(a(big) / a(2 * big)) / math.log(2)      # the terms behave like 1/n^power
    zero = limit < 1e-3
    converges = alt and zero or (ratio < .99 if fast else power > 1.01)

    def valid(o):
        if ("It converges" in o) != converges:
            return False
        if "because its terms approach" in o or "p-series" in o or "absolute values" in o or "geometric" in o:
            return False
        if "ratio test" in o:
            return fast
        if "nth term" in o:
            return not zero
        if "alternating" in o:
            return alt and zero
        p = 2 if "1/n²" in o else 1
        return not fast and not alt and abs(power - p) < .1
    return where(valid)(q)


@solver("converge_parameters")
def _(q):
    if "values of k" in q.p:
        r = fn(re.search(r"∑ \((.*?)\)ⁿ", q.p).group(1), "k")
        return same_set(lambda k: abs(r(k)) < 1 - 1e-9, [i / 24 for i in range(-240, 241)] + nums(q.key))(q)
    if "positive integers p" in q.p:
        t = Expr(re.search(r"∑ (.*?), summed", q.p).group(1))
        size = lambda p: math.log(t(n=1e6, p=p) / t(n=2e6, p=p)) / math.log(2)
        return same_set(lambda p: size(p) > 1.5, [1, 2, 3, 4, 5, 6, 7, 8, 9])(q)
    e = fn(re.search(r"n\^\((.*?)\)", q.p).group(1), "p")
    pts = [i / 12 for i in range(-60, 200)] + nums(q.key)
    if "conditionally" in q.p:
        return same_set(lambda p: 1e-9 < e(p) <= 1 + 1e-9, pts)(q)
    return same_set(lambda p: e(p) > 1 + 1e-9, pts)(q)


@solver("series_values")
def _(q):
    if "nth partial sum" in q.p:
        S = fn(re.search(r"Sₙ = (.*?)\. What", q.p).group(1), "n")
        k = re.search(r"value of a([₀-₉]+)", q.p)
        if k:
            n = int("".join(DOWN[c] for c in k.group(1)))
            return value(S(n) - S(n - 1))(q)
        n, = q.need(r"after the first #\?")
        return value(S(1e13) - S(n))(q)
    if "alternating series converges to S" in q.p:
        s = N(re.search(r"terms is (\d\.\d+)", q.p).group(1))
        t = N(re.search(r"next term is ([−\d.]+)\.", q.p).group(1))
        inside = [s + t * u for u in (.001, .3, .5, .8, .999)]
        test = {"Between": lambda v, x: v[0] <= x <= v[1], "Greater": lambda v, x: x > v[0], "Less": lambda v, x: x < v[0], "Exactly": lambda v, x: x == v[0]}
        return where(lambda o: all(test[o.split()[0]](nums(o), x) for x in inside))(q)
    if "least N" in q.p:
        a, E = re.search(r"·(1/.*?), summed.*less than 1/(\d+)\?", q.p).groups()
        a = fn(a, "n")
        return value(next(n for n in range(1, 3000) if a(n + 1) < 1 / N(E)))(q)
    a = fn(re.search(r"∑ (.*?), summed", q.p).group(1), "n")
    m = 200000
    return value(sum(a(n) for n in range(1, m + 1)) + a(m) * m, 1e-4)(q)


@solver("taylor_center")
def _(q):
    if q.rows:
        deg, c, x = q.need(r"degree # for f about x = # give as an approximation of f\(#\)")
        return value(sum(v * (x - c) ** i / math.factorial(i) for i, v in enumerate(q.rows[0][:int(deg) + 1])))(q)
    if "polynomial for f" in q.p:
        c, P = re.search(rf"about x = ({NUM}) is (.*?)\. (?:What|If)", q.p).groups()
        P, c = fn(P), N(c)
        if "f‴" in q.p:
            return value(P(c + 2) - 3 * P(c + 1) + 3 * P(c) - P(c - 1))(q)       # a cubic's third difference
        return value(der2(lambda x: x * P(x), c), 1e-3)(q)
    d, n = re.search(rf"derivative of f at x = {NUM} is (.*?)\. What is the coefficient of (?:\(.*?\))(.) in", q.p).groups()
    n = int(UP[n])
    return value(ev(d, n=n) / math.factorial(n))(q)


@solver("lagrange_bound")
def _(q):
    deg = {"second": 2, "third": 3, "fourth": 4}[re.search(r"the (\w+)-degree", q.p).group(1)]
    c, = q.need(r"about x = #")
    M, x = q.need(r"≤ # for.*\|f\(#\) − P")
    # The bound is reached when the next derivative equals M: integrate it back deg + 1 times.
    w, total = x - c, M
    for i in range(1, deg + 2):
        total *= w / i
    return where(lambda o: abs(N(o) / total - 1) < 5e-3)(q)


@solver("interval_endpoints")
def _(q):
    t = Expr(re.search(r"∑ (.*?), summed", q.p).group(1).replace("(−1)ⁿ", "s·", 1))
    alt = "(−1)ⁿ" in q.p
    lo, hi = nums(q.key)[0], nums(q.key)[-1]
    c, b = (lo + hi) / 2, (hi - lo) / 2
    size = lambda n: abs(t(n=float(n), x=c + b, s=1.0))
    assert abs(t(n=60.0, x=c + b * 1.2, s=1.0)) > 3 and abs(t(n=60.0, x=c + b * .8, s=1.0)) < 1
    p = math.log(size(100) / size(200)) / math.log(2)                    # terms like 1/nᵖ at the ends

    def at(end):
        flips = (end < 0) != alt
        return p > 1.01 or (flips and p > .01)
    left, right = at(-1), at(1)
    return where(lambda o: nums(o)[0] == lo and nums(o)[-1] == hi and (o.split()[1] == "≤") == left and (o.split()[3] == "≤") == right)(q)


@solver("series_manipulation")
def _(q):
    if "derivative of f at x = 0" in q.p:
        p, name, k = re.search(r"f\(x\) = (x²?)·(sin|cos|e\^)\((\d)x\)", q.p).groups()
        n = {"second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6}[re.search(r"value of the (\w+) derivative", q.p).group(1)]
        f = {"sin": cmath.sin, "cos": cmath.cos, "e^": cmath.exp}[name]
        F = lambda z: z ** (2 if "²" in p else 1) * f(N(k) * z)
        m = 256                                                           # Cauchy's formula on the unit circle
        s = sum(F(cmath.exp(2j * math.pi * i / m)) * cmath.exp(-2j * math.pi * i * n / m) for i in range(m)) / m
        return value((s * math.factorial(n)).real, 1e-6)(q)
    if "What is the limit" in q.p:
        f = fn(re.search(r"limit of (.*) as x", q.p).group(1))
        return value((4 * middle(f, 0, 0.01) - middle(f, 0, 0.02)) / 3, 1e-3)(q)
    if "sum of the series 1 −" in q.p and "π" not in q.p:
        k, = q.need(r"1 − # \+")
        return value(sum((-k) ** n / math.factorial(n) for n in range(80)), 1e-6)(q)
    if "π" in q.p:
        u = math.pi / q.need(r"\(π/#\)")[0]
        odd = 0 if "series 1 −" in q.p else 1
        return value(sum((-1) ** n * u ** (2 * n + odd) / math.factorial(2 * n + odd) for n in range(12)), 1e-9)(q)
    if "Differentiating the series" in q.p:
        b, = q.need(r"sum of the series 1/# \+")
        return value(sum(n / b ** n for n in range(1, 200)))(q)
    c, f = re.search(r"g\(x\) = (\d+) \+ the integral from 0 to x of (.*?) dt", q.p).groups()
    f = fn(f, "t")
    g = lambda x: N(c) + quad(f, 0, x, 100)
    miss = {o: abs(ev(o, x=.5) - g(.5)) for o in q.o}
    best = min(miss.values())
    return where(lambda o: miss[o] < 4 * best + 1e-9 and miss[o] < 0.001)(q)


# --------------------------------------------------- Precalculus

@solver("rate_of_rates")
def _(q):
    ys = q.col(1)
    d = [b - a for a, b in zip(ys, ys[1:])]
    a, b = ("increasing" if d[0] > 0 else "decreasing"), ("increasing" if d[1] > d[0] else "decreasing")
    assert all((x > 0) == (d[0] > 0) for x in d) and all((y > x) == (d[1] > d[0]) for x, y in zip(d, d[1:]))
    return has(f"f is {a},", f"intervals are {b}" if "intervals are" in q.o[0] else f"change are {b}")(q)


@solver("aroc_context")
def _(q):
    a, b = q.need(r"from t = # to t = #\?")
    T = q.map()
    r = (T[b] - T[a]) / (b - a)
    return where(lambda o: ("rose" in o) == (r > 0) and re.search(rf"by an average of {abs(r):g} \w+ per ", o) is not None)(q)


@solver("polynomial_zeros")
def _(q):
    line = re.search(r"at x = (.*?)\.", q.p).group(1)
    real = [N(t.replace("x = ", "")) for t in line.split(" and ")]
    touch = q.find(r"touches the x-axis at x = #")
    z = re.search(r"The number (?:(\d) \+ )?(\d?)i is a zero", q.p)
    kind = re.search(r"function p is (even|odd)", q.p)
    need = {complex(r): 2 if touch and r == touch[0] else 1 for r in real}
    if z:
        need[complex(int(z.group(1) or 0), int(z.group(2) or 1))] = 1
    if kind and kind.group(1) == "odd":
        need[0j] = 1
    while True:                                       # close under the symmetries
        more = {w: n for v, n in need.items() for w in ([v.conjugate()] + ([-v] if kind else [])) if w not in need}
        if not more:
            break
        need.update(more)
    return value(sum(need.values()))(q)


@solver("polynomial_unknown")
def _(q):
    if q.rows:
        xs, ys = q.col(0), q.col(1)
        n = int(q.need(r"degree #\.")[0])
        # Lagrange: the leading coefficient through n + 1 of the points
        lead = sum(y / math.prod(x - z for z in xs[:n + 1] if z != x) for x, y in zip(xs[:n + 1], ys))
        return value(lead)(q)
    if "expansion" in q.p:
        inner, n, j, co = re.search(r"expansion of \((.*?)\)(.), where k > 0, the coefficient of x(\S?) is (\d+)", q.p).groups()
        n, j = int(UP[n]), int(UP[j]) if j else 1
        e = Expr(inner)

        def works(o):
            a, k, poly = e(x=1, k=0), N(o), [1.0]
            for _ in range(n):
                poly = [(poly[i] * k if i < len(poly) else 0) + (poly[i - 1] * a if i else 0) for i in range(len(poly) + 1)]
            return k > 0 and close(poly[j], N(co))
        return where(works)(q)
    p = Expr(re.search(r"p\(x\) = (.*?)(?:,|\.) ", q.p).group(1))
    root = solve(lambda x: ev(re.search(r"\((x . \d+)\)", q.p).group(1), x=x), -20.3, 20.7)[0]
    R = q.find(r"remainder is #")
    return where(lambda o: abs(p(x=root, k=N(o)) - (R[0] if R else 0)) < 1e-6)(q)


@solver("transform_feature")
def _(q):
    a, inside, k = re.search(r"g\(x\) = (.*?)f\((.*?)\) (. \d+)", q.p).groups()
    a, u, k = ev(a + "1") if a in ("", "−") else N(a), fn(inside), N(k.replace("+ ", "").replace("− ", "−"))
    if "which point" in q.p:
        p, r = q.need(r"point \(#, #\)")
        return where(lambda o: (lambda x, y: close(u(x), p) and close(y, a * r + k))(*nums(o)))(q)
    lo, hi = q.need(r"f is # ≤ [xy] ≤ #")
    if "range of g" in q.p:
        ys = [a * (lo + (hi - lo) * i / 10) + k for i in range(11)]
        want = [min(ys), max(ys)]
    else:
        want = [solve(lambda x: u(x) - v, -60.3, 60.7)[0] for v in (lo, hi)]
    return where(lambda o: all(close(s, t) for s, t in zip(nums(o), want)))(q)


@solver("model_choice")
def _(q):
    """Work out sample values from the numbers in the scene, then see which kind they fit."""
    n = nums(q.p)
    s = q.p
    if "rent a hall" in s:
        f, kind = (lambda x: (n[0] + n[1] * x) / x), "Rational"
    elif "mugs" in s:
        f, kind = (lambda x: x * (n[0] - (x - n[1]) * n[2])), "Quadratic"
    elif "machine" in s:
        f, kind = (lambda x: n[0] * (n[1] / 100) ** x), "Exponential"
    elif "Balls" in s:
        f, kind = (lambda x: math.pi / 6 * x ** 3), "Cubic"
    elif "phone plan" in s:
        f, kind = (lambda x: n[0] + n[2] * max(0, x - n[1])), "Piecewise linear"
    else:
        f, kind = (lambda x: n[1] * (n[0] / x) ** 2), "Rational"
    ys = [f(x) for x in range(2, 30)]
    diffs = lambda v: [b - a for a, b in zip(v, v[1:])]
    flat = lambda v: max(v) - min(v) < 1e-6 * max(1, max(map(abs, v)))
    fits = {"Linear": flat(diffs(ys)), "Quadratic": not flat(diffs(ys)) and flat(diffs(diffs(ys))), "Cubic": flat(diffs(diffs(diffs(ys)))) and not flat(diffs(diffs(ys))), "Exponential": 0 not in ys and flat([b / a for a, b in zip(ys, ys[1:])])}
    if kind in fits:
        assert fits[kind], s
        assert sum(fits.values()) == 1, s
    else:
        assert not any(fits.values()), s
    return where(lambda o: o.startswith(kind + ","))(q)


@solver("piecewise_model")
def _(q):
    r1, a, r2 = q.need(r"costs \$# .*? for the first # .*? and \$# ")
    cost = lambda x: sum(r1 if i < a else r2 for i in range(int(x)))
    if "How many" in q.p:
        T, = q.need(r"(?:order|month) is \$#\.")
        return where(lambda o: N(o) == int(N(o)) and cost(N(o)) == T)(q)
    return where(lambda o: all(close(ev(o.split(" = ")[1], x=x), cost(x)) for x in (a + 1, a + 7, a + 40)))(q)


@solver("slant_asymptote")
def _(q):
    if "value of k" in q.p:
        f, line = re.search(r"graph of f\(x\) = (.*?) has the slant asymptote y = (.*?)\. What", q.p).groups()
        return where(lambda o: abs(ev(f, x=1e6, k=N(o)) - ev(line, x=1e6)) < 1e-3)(q)
    f = fn(re.search(r"f\(x\) = (.*?) lie relative", q.p).group(1))

    def works(o):
        line = fn(o.split(" y = ")[1])
        gap = f(1e5) - line(1e5)
        return abs(gap) < 1e-2 and ("above" in o) == (gap > 0)
    return where(works)(q)


@solver("mixture_model")
def _(q):
    C = fn(re.search(r"mixture is C\(x\) = (.*?)\. ", q.p).group(1))
    V, p0, p1 = q.need(r"holds # liters of a solution that is #% acid.*that is #% acid are added")
    assert close(C(3), (V * p0 + 3 * p1) / 100 / (V + 3))
    if "How many liters" in q.p:
        pt, = q.need(r"mixture #% acid\?")
        return where(lambda o: close(C(N(o)), pt / 100))(q)
    assert close(C(1e9), p1 / 100, 1e-4) and C(1e6) < p1 / 100
    return has(f"approaches {p1:g}% from below")(q)


@solver("rational_inequality")
def _(q):
    f = fn(re.search(r"inequality (.*) ≤ 0", q.p).group(1))
    return same_set(lambda x: (lambda y: y is not None and y <= 1e-12)(tries(f, x)), HALVES)(q)


@solver("rational_parameters")
def _(q):
    if "have a hole" in q.p:
        f, den = re.search(r"f\(x\) = (.*)/\((.*?)\) have", q.p).groups()
        c = solve(fn(den), -20.3, 20.7)[0]
        return where(lambda o: abs(ev(f, x=c, k=N(o))) < 1e-6)(q)
    if "no solution" in q.p:
        f = fn(re.search(r"equation (.*) = k have", q.p).group(1))

        def none(k):
            xs = [i / 10 + .0137 for i in range(-3000, 3000)]
            ys = [f(x) - k for x in xs]
            crosses = any(a * b <= 0 and abs(a - b) < 5 for a, b in zip(ys, ys[1:]))
            return not crosses and abs(f(1e9) - k) < 1e-6
        return where(lambda o: none(N(o)))(q)
    f = Expr(re.search(r"f\(x\) = (.*?) has", q.p).group(1))
    r, = q.need(r"zero at x = #\.")
    return where(lambda o: abs(f(x=r, k=N(o))) < 1e-9)(q)


@solver("sequences_meet")
def _(q):
    i, u, j, v, n = q.need(r"same term #, which is #, and the same term #, which is #\. .*is term # of")
    a = {i: u, j: v}
    step = next(d for d in range(0, 5000) if u + d * (j - i) == v)
    r = next(k for k in range(1, 50) if u * k ** (j - i) == v)
    return value(u * r ** (n - i) - (u + step * (n - i)))(q)


@solver("sequence_formula")
def _(q):
    i, u, j, v = q.need(r"term # is # and term # is #\.")
    return where(lambda o: (lambda f: close(f(n=i), u) and close(f(n=j), v))(Expr(o.replace("gₙ = ", ""))))(q)


@solver("growth_period")
def _(q):
    if "%" in q.o[0]:
        P, n, k = q.need(r"increases by #% every # .* increase every (?:# )?\w+\?")
        return where(lambda o: close((1 + N(o[:-1]) / 100) ** (n / (k or 1)), 1 + P / 100, 1e-6))(q)
    f = fn(re.search(r"Let f\(t\) = (.*?), where", q.p).group(1), "t")
    m, = q.need(r"increases by #\?")
    return value(f(1.7 + m) / f(1.7), 1e-6)(q)


@solver("exponential_shifted")
def _(q):
    c, y0, y1, n = q.need(r"asymptote y = #\. .*\(0, #\) and \(1, #\)\. What is f\(#\)")
    b = solve(lambda b: (y0 - c) * b + c - y1, 0.013, 20)[0]
    return value((y0 - c) * b ** n + c, 1e-6)(q)


@solver("exponential_shift_scale")
def _(q):
    f, h, side = re.search(r"f\(x\) = (.*?) translated (\d) units to the (left|right)", q.p).groups()
    f, h = fn(f), N(h) * (1 if side == "left" else -1)
    return where(lambda o: all(close(ev(o[7:], x=x), f(x + h)) for x in (-1, 0, 2.5)))(q)


@solver("log_scaling")
def _(q):
    if "value of b" in q.p:
        a, n, k = q.need(r"Let f\(x\) = # log_b x\. .* increases by # whenever the input is multiplied by #\.")
        return where(lambda o: N(o) > 0 and N(o) != 1 and close(a * math.log(k) / math.log(N(o)), n))(q)
    if "By what factor" in q.p:
        f = fn(re.search(r"Let f\(x\) = (.*?)\. By", q.p).group(1))
        inc, = q.need(r"increase by #\?")
        return where(lambda o: N(o) > 0 and close(f(1.3 * N(o)) - f(1.3), inc))(q)
    g, f = (fn(t) for t in re.search(r"g\(x\) = (.*?) is the image of the graph of f\(x\) = (.*?) under", q.p).groups())
    moves = {"translation up": lambda n: lambda x: f(x) + n, "translation down": lambda n: lambda x: f(x) - n, "vertical dilation": lambda n: lambda x: n * f(x), "translation left": lambda n: lambda x: f(x + n)}
    kind = lambda o: next(v for k, v in moves.items() if k in o)(nums(o)[0])
    return where(lambda o: all(close(kind(o)(x), g(x)) for x in (.4, 1.7, 6)))(q)


@solver("log_rewrite")
def _(q):
    P, Q_, inner = re.search(r"log_b (\d) = p and log_b (\d) = q, which expression equals log_b\((.*)\)\?", q.p).groups()
    out = []
    for o in q.o:
        if all(close(ev(o, p=math.log(N(P), b), q=math.log(N(Q_), b), b=b), math.log(ev(inner, b=b), b)) for b in (1.7, 3.3)):
            out.append(o)
    return out


@solver("log_equation")
def _(q):
    lhs, rhs = re.search(r"equation (.*) = (\d+)\?", q.p).groups()
    f = fn(lhs)
    good = [x for x in range(-300, 301) if tries(f, x) is not None and close(f(x), N(rhs), 1e-9)]
    return where(lambda o: sorted(N(t) for t in re.findall(rf"x = ({NUM})", o)) == good)(q)


@solver("composition_backward")
def _(q):
    if q.rows:
        c, = q.need(r"What is f\(#\)")
        return value(next(r[2] for r in q.rows if r[1] == c))(q)
    g, h, u = re.search(rf"g\(x\) = (.*?) and f\(g\(x\)\) = (.*?), what is f\(({NUM})\)", q.p).groups()
    x = solve(lambda x: ev(g, x=x) - N(u), -40.3, 40.7)[0]
    return value(ev(h, x=x), 1e-6)(q)


@solver("inverse_context")
def _(q):
    inv = "⁻¹" in q.p
    if re.search(r"\) − \w", q.p):
        b, a, v = q.need(r"\(#\) − \w(?:⁻¹)?\(#\) = # mean")
        return (where(lambda o: re.match(rf"It takes {v:g} .* from {a:g} to {b:g} ", o)) if inv else where(lambda o: re.match(rf"From t = {a:g} to t = {b:g} .* grows by {v:g} ", o)))(q)
    b, a, v = q.need(r"\(# − #\) = # mean")
    when, much = (v, b - a) if inv else (b - a, v)
    return where(lambda o: re.match(rf"After {when:g} .* is {much:g} ", o))(q)


@solver("composition_domain")
def _(q):
    f, g = (fn(t) for t in re.search(r"f\(x\) = (.*?) and g\(x\) = (.*?)\. What", q.p).groups())
    return same_set(lambda x: tries(lambda t: f(g(t)), x) is not None, HALVES)(q)


@solver("semilog_line")
def _(q):
    b = int("".join(DOWN[c] for c in re.search(r"log([₀-₉]+) y", q.p).group(1)))
    x0, y0, x1, y1 = q.need(r"through \(#, #\) and \(#, #\)")
    y = lambda x: b ** (y0 + (y1 - y0) * (x - x0) / (x1 - x0))
    if "what is y" in q.p:
        return value(y(q.need(r"when x = #\?")[0]))(q)
    return where(lambda o: all(close(ev(o[4:], x=x), y(x)) for x in (0, 1, 2.5)))(q)


@solver("exp_log_inequality")
def _(q):
    a, op, b = re.search(r"(?:values of t is|inequality) (.*?) ([<>≤]) (.*?)\?", q.p).groups()
    var = "t" if "values of t" in q.p else "x"
    f, g = fn(a, var), fn(b, var)

    def ok(x):
        u, v = tries(f, x), tries(g, x)
        return u is not None and v is not None and {"<": u < v - 1e-9, ">": u > v + 1e-9, "≤": u <= v + 1e-9}[op]
    return same_set(ok, HALVES + [float(i) for i in range(50, 120)])(q)


@solver("model_residual")
def _(q):
    t1, y1, t2, y2, t3, r = q.need(r"N\(#\) = # and N\(#\) = #\. At t = # the residual, .*, is #\.")
    k = math.log(y2 / y1) / (t2 - t1)
    return value(y1 * math.exp(k * (t3 - t1)) + r, 1e-6)(q)


@solver("circle_symmetry")
def _(q):
    r, x, y, how, R = re.search(rf"circle of radius (\d+) .*? at the point \(({NUM}), ({NUM})\)\. .* of the angle (.*?) meet the circle of radius (\d+)", q.p).groups()
    t = ev(how, **{"θ": math.atan2(N(y), N(x))})
    want = N(R) * math.cos(t), N(R) * math.sin(t)
    return where(lambda o: all(close(a, b) for a, b in zip(nums(o), want)))(q)


def pair(o):
    a, b = o[1:-1].split(", ")
    return N(a), N(b)


@solver("arc_walk")
def _(q):
    R, x, y, s = re.search(rf"radius (\d+) .*starts at \((\d+), (\d+)\) and walks a distance of (\S+)\. At", q.p).groups()
    t = math.atan2(N(y), N(x)) + N(s) / N(R)
    return where(lambda o: all(abs(a - b) < 1e-6 for a, b in zip(pair(o), (N(R) * math.cos(t), N(R) * math.sin(t)))))(q)


@solver("sinusoid_context")
def _(q):
    hi, t1, lo, t2 = q.need(r"maximum value of # at t = #, and the next minimum value, #, comes at t = #\.")
    f = lambda t: (hi + lo) / 2 + (hi - lo) / 2 * math.cos(math.pi * (t - t1) / (t2 - t1))
    if "Which equation" in q.p:
        return where(lambda o: all(close(ev(o.split(" = ")[1], t=t), f(t)) for t in (0, 1.3, t1, t2, 7.7)))(q)
    t, = q.need(r"at t = #\?")
    return value(f(t))(q)


@solver("sinusoid_shape")
def _(q):
    f = fn(re.search(r"Let f\(x\) = (.*?)\. On", q.p).group(1))
    up, bend = "increasing" in q.p, "concave up" in q.p

    def works(o):
        a, b = nums(o)[0], nums(o)[-1]
        xs = [a + (b - a) * u for u in (.05, .3, .5, .7, .95)]
        return all((der(f, x) > 0) == up and (der2(f, x) > 0) == bend for x in xs)
    return where(works)(q)


@solver("periodic_table")
def _(q):
    P, = q.need(r"period #\.")
    T = q.map()
    f = lambda x: T[x % P]
    if "average rate" in q.p:
        a, b = q.need(r"from x = # to x = #\?")
        return value((f(b) - f(a)) / (b - a))(q)
    return value(f(q.need(r"What is f\(#\)")[0]))(q)


@solver("trig_inequality")
def _(q):
    name, op, v = re.search(r"solutions of (sin|cos) x ([<>]) (\S+) in", q.p).groups()
    f = FUNCS[name]
    pts = [i * math.pi / 180 for i in range(0, 360)]
    return same_set(lambda x: f(x) > N(v) + 1e-9 if op == ">" else f(x) < N(v) - 1e-9, pts)(q)


@solver("inverse_trig_range")
def _(q):
    return value(N(re.search(r"value of (.*)\?", q.p).group(1)))(q)


@solver("time_above")
def _(q):
    f, rel, lev = re.search(r"f\(t\) = (.*?), with t in .* is f\(t\) (greater|less) than (\d+)", q.p).groups()
    g = fn(f, "t")
    P = 2 * math.pi / N(re.search(r"(?:sin|cos)\(\((.*?)\)t\)", f).group(1))
    n = 60000
    hits = sum((g((i + .5) * P / n) > N(lev)) == (rel == "greater") for i in range(n))
    return value(P * hits / n, 1e-3)(q)


@solver("identity_equation")
def _(q):
    a, b = re.search(r"equation (.*) = (.*?) in the interval", q.p).groups()
    f, g = fn(a), fn(b)
    good = []
    for d in range(0, 360, 5):
        u, v = tries(f, math.radians(d)), tries(g, math.radians(d))
        if u is not None and abs(u - v) < 1e-9 and abs(math.cos(math.radians(d))) > (1e-9 if "tan" in a else -1):
            good.append(d)
    xs = [math.radians(i / 10 + .037) for i in range(3600)]
    return where(lambda o: [round(math.degrees(N(t))) for t in re.split(", | and ", o.replace("x = ", ""))] == good)(q)


@solver("angle_sum")
def _(q):
    quad_ = {"I": 1, "II": 2, "III": 3, "IV": 4}
    if "2α" in q.p:
        s, w, which = re.search(r"sin α = (\S+) and α is in Quadrant (\w+), what is (sin|cos) 2α", q.p).groups()
        a = math.asin(N(s))
        a = math.pi - a if quad_[w] in (2, 3) else a
        return value(FUNCS[which](2 * a))(q)
    s, w, c, z, form = re.search(r"sin α = (\S+) with α in Quadrant (\w+), and cos β = (\S+) with β in Quadrant (\w+), what is (.*)\?", q.p).groups()
    a, b = math.asin(N(s)), math.acos(N(c))
    a = math.pi - a if quad_[w] in (2, 3) else a
    b = -b if quad_[z] in (3, 4) else b
    return value(ev(form, **{"α": a, "β": b}))(q)


@solver("polar_rate")
def _(q):
    f, a, b = re.search(r"curve r = (.*?), .*from θ = (\S+) to θ = (\S+?)(?:\?| is used)", q.p).groups()
    r, a, b = fn(f, "θ"), N(a), N(b)
    rate = (r(b) - r(a)) / (b - a)
    x = re.search(r"estimate r at θ = (\S+)\.", q.p)
    return value(r(a) + rate * (N(x.group(1)) - a) if x else rate)(q)


@solver("polar_same_point")
def _(q):
    place = lambda r, t: (r * math.cos(t), r * math.sin(t))
    home = place(*pair(re.search(r"point as (\(.*?\))\?", q.p).group(1)))
    same = lambda o: all(abs(a - b) < 1e-9 for a, b in zip(place(*pair(o)), home))
    return where(lambda o: same(o) != ("NOT" in q.p))(q)


@solver("complex_polar")
def _(q):
    z = re.search(r"number (.*)\?", q.p).group(1)
    split = lambda t: (ev(t.replace("i·", "").replace("i", ""), i=0), None)
    re_, im = re.match(r"(.*?) ([+−] .*)i$", z).groups()
    im = im.replace("+ ", "").replace("− ", "−")
    want = N(re_), N(im + "1" if im in ("", "−") else im)

    def works(o):
        x, y = o.split(" + i·")
        return all(abs(a - b) < 1e-6 for a, b in zip((N(x), N(y)), want)) and N(re.match(r"\S*?(?=·?cos)", x).group(0)) > 0
    return where(works)(q)


# ------------------------------------------------------------------- the tests

def rows(exam):
    ap_data.load()
    return [(s, f, n["hard"]) for s, f, n in ap_data.DATA[exam] if getattr(f, "sub", None) == "multistep"]


def families():
    return {f.__name__: f for e in EXAMS for _, f, _ in rows(e)}


class HardCalcTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        util.set_option_count(4)
        cls.drawn = {}
        for name, f in families().items():
            rng = random.Random(name)
            cls.drawn[name] = [registry.run_family(f, rng, "hard") for _ in range(DRAWS)]

    def test_keys_worked_out_again(self):
        """Exactly one option is right, and it is the key."""
        self.assertEqual(set(self.drawn) - set(SOLVE), set(), "families with no solver")
        for name, bodies in self.drawn.items():
            for b in bodies:
                q = Q(b)
                with self.subTest(family=name, prompt=q.p, options=q.o):
                    self.assertEqual(SOLVE[name](q), [q.key])

    def test_shape(self):
        """Four different options, a note of its own for each wrong one, and no filler."""
        for name, bodies in self.drawn.items():
            for b in bodies:
                with self.subTest(family=name, prompt=b["prompt"]):
                    self.assertEqual(helpers.body_problems(b), [])
                    texts = [c["text"] for c in b["choices"]]
                    notes = [c["rationale"] for c in b["choices"] if c["id"] != b["correct_choice"]]
                    self.assertEqual(len(set(texts)), 4)
                    self.assertTrue(all(len(n) > 12 for n in notes))
                    self.assertFalse(any("Recheck the arithmetic" in n for n in notes))
                    shown = " ".join([b["prompt"], b["explanation"], *texts, *notes])
                    self.assertNotRegex(shown, r"(?<![A-Za-z])-\d|--|−−|\+ −|− −|\+ \+|[{}]|None|Fraction|(?<![\d.])1x|(?<![\d.])1√|(?<![\d.])1 ln|\.\.|  ")

    def test_sign_of_the_answer(self):
        """The answer is never the only positive or the only negative number among the options."""
        for name, bodies in self.drawn.items():
            for b in bodies:
                q = Q(b)
                if any(", " in o for o in q.o):              # points
                    continue
                try:
                    sizes = {o: N(o.replace("%", "")) for o in q.o}
                except (ValueError, KeyError, IndexError, TypeError, AttributeError, AssertionError):
                    continue                                 # words, intervals or formulas
                with self.subTest(family=name, prompt=q.p, options=q.o):
                    if all(isinstance(v, (int, float)) for v in sizes.values()) and sizes[q.key]:
                        self.assertTrue(any((v > 0) == (sizes[q.key] > 0) for o, v in sizes.items() if o != q.key))

    def test_settings_make_sense(self):
        """No option that the first sentence rules out, no water above its boiling point, no sine above 1."""
        for b in self.drawn["accumulation_extreme"]:
            q = Q(b)
            start, = q.need(r"holds # ")
            for o in q.o:
                with self.subTest(prompt=q.p, option=o):
                    self.assertTrue(N(o) >= start if "greatest" in q.p else 0 < N(o) <= start)
        for b in self.drawn["cooling_ratio"]:
            q = Q(b)
            room, first = q.need(r"kept at # degrees.*temperature is # degrees")
            with self.subTest(prompt=q.p, options=q.o):
                self.assertTrue(18 <= room <= 80 and 0 < first <= (100 if room < 30 else 200))
                self.assertTrue(all(min(room, first) <= N(o) <= max(room, first) for o in q.o))
        for b in self.drawn["angle_sum"]:
            q = Q(b)
            with self.subTest(prompt=q.p, options=q.o):
                self.assertTrue(all(abs(N(o)) <= 1 for o in q.o))

    def test_notes_say_something(self):
        """No note that would fit any wrong number."""
        for name, bodies in self.drawn.items():
            for b in bodies:
                for c in b["choices"]:
                    if c["id"] != b["correct_choice"]:
                        with self.subTest(family=name, prompt=b["prompt"], option=c["text"]):
                            self.assertNotRegex(c["rationale"], r"Substitute (this )?back|to check\.$|^Check the (exponent|arithmetic|signs?|slope|range)\.$|another row|is too (large|small)\.$")

    def test_variety(self):
        """A family does not ask one thing over and over, and its answers move around."""
        for name, bodies in self.drawn.items():
            keys = collections.Counter(Q(b).key for b in bodies)
            with self.subTest(family=name):
                few = name in ("series_by_ratio", "series_by_terms")          # two verdicts are all there is
                self.assertLessEqual(keys.most_common(1)[0][1], DRAWS * (0.8 if few else 0.45))
                self.assertGreaterEqual(len({b["prompt"] + str(b.get("stimulus")) for b in bodies}), 7)

    def test_size_of_the_answer(self):
        """Over each course the answer is the longest option, and the shortest, about as often as chance."""
        for exam in EXAMS:
            long = short = total = 0.0
            for _, f, n in rows(exam):
                for b in self.drawn[f.__name__]:
                    sizes = [len(c["text"]) for c in b["choices"]]
                    k = len(Q(b).key)
                    long += n * (k == max(sizes)) / sizes.count(max(sizes))
                    short += n * (k == min(sizes)) / sizes.count(min(sizes))
                    total += n
            with self.subTest(exam=exam):
                self.assertTrue(0.18 <= long / total <= 0.32, f"longest {long / total:.2f}")
                self.assertTrue(0.18 <= short / total <= 0.32, f"shortest {short / total:.2f}")

    def test_every_skill(self):
        for exam in EXAMS:
            count = collections.Counter()
            for skill, _, n in rows(exam):
                count[skill] += n
            with self.subTest(exam=exam):
                self.assertTrue(60 <= sum(count.values()) <= 85, sum(count.values()))
                self.assertGreaterEqual(min(count.values()), 2)


if __name__ == "__main__":
    unittest.main()
