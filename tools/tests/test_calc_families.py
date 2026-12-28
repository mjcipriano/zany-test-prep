"""The calculus families of calc_gen.py, calc_topics.py and calc_bc.py, with the keys worked out
again from what the student sees: the prompt, the table and the options. The formula reader and
the numerical tools are those of test_hard_calc.py. Limits are taken from nearby values,
derivatives from differences, integrals by Simpson's rule, differential equations step by step
and sums by adding, so a wrong rule in a family cannot repeat itself here.

Families that ask for a reason, an interpretation or a set-up have no number to work out. The
ones that can be decided by a rule are decided by it; the rest are listed in READ_ONLY and were
read by hand (content/reviews/log/calc.jsonl).

Run from the repo root:  python3 -m unittest tools.tests.test_calc_families
"""
from __future__ import annotations

import collections
import math
import random
import re
import unittest

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from content_gen import calc_bc, calc_gen, calc_topics, util
from tools.tests.test_hard_calc import N, NUM, close, der, der2, ev, fn, improper, integral, nums, ode, quad, segment, solve, value, where
from tools.tests.test_topics_calc import POINTS, Q as Read, antiderivative, limit, same, trig

DRAWS = 25
FAMILIES, TIERS = {}, collections.defaultdict(list)
for _skill in calc_topics.FAMILIES.values():
    for _tier, _fams in _skill.items():
        for _f in _fams:
            if _f.__module__.rsplit(".", 1)[1] in ("calc_gen", "calc_topics", "calc_bc"):
                FAMILIES[_f.__name__] = _f
                TIERS[_f.__name__].append(_tier)
# questions about reasons, meanings and names, read by hand
READ_ONLY = {"ca_related_setup:hard", "de_model", "aa_mvt:hard", "ca_interpret:medium"}
SOLVE = {}
BIG = 1e7


class Q(Read):
    def __init__(self, body):
        super().__init__(body)
        self.heads = ((body.get("stimulus") or {}).get("table") or {}).get("headers", [])


def solver(*names):
    def keep(f):
        for name in names:
            SOLVE[name] = f
        return f
    return keep


def given(q, start, end):
    """The formula printed between two pieces of the prompt."""
    hit = re.search(re.escape(start) + r"(.*?)" + re.escape(end), q.p)
    assert hit, (start, end, q.p)
    return hit.group(1).strip()


def val(o):
    """The number an option stands for, or None for a sentence."""
    o = re.sub(r"^[a-z] = ", "", o)
    try:
        return N(trig(o))
    except (ValueError, KeyError, IndexError):
        return None


def equal(x, tol=1e-5):
    return where(lambda o: (v := val(o)) is not None and not isinstance(v, complex) and (v == x if math.isinf(x) else close(v, x, tol)))


def at_infinity(f, s=1):
    """The limit of f at ±∞, or ±∞ itself when f keeps growing."""
    a, b = f(s * BIG), f(s * BIG * 100)
    if abs(a) > 1e4 and abs(b) > 10 * abs(a):
        return math.copysign(math.inf, b)
    return 2 * b - a if abs(a - b) > 1e-9 else b


def near(L, tol=1e-3):
    return equal(L, tol) if not math.isinf(L) else equal(L)


def linear_root(g):
    """The zero of a function known to be linear."""
    k = -g(0.0) / (g(1.0) - g(0.0))
    assert abs(g(k)) < 1e-9
    return k


# ------------------------------------------------------------------- Unit 1

@solver("lim_table")
def _(q, d):
    xs, ys = [N(h) for h in q.heads[1:]], [N(c) for c in q.cells[0][1:]]
    left, right = ys[2] + (ys[2] - ys[1]) / 9, ys[3] + (ys[3] - ys[4]) / 9        # each step is a tenth of the one before
    return equal(left)(q) if close(left, right) else where(lambda o: "does not exist" in o)(q)


@solver("lim_piecewise")
def _(q, d):
    if d == "easy":
        a, b, c = re.search(r"f\(x\) = (.*?) for x < (\S+) and f\(x\) = (.*?) for x ≥", q.p).groups()
        return equal(ev(a if "from the left" in q.p else c, x=N(b)))(q)
    if d == "medium":
        a, b, c = re.search(r"f\(x\) = (.*?) for x < (\S+) and f\(x\) = (.*?) for x ≥", q.p).groups()
        x = N(b)
        return equal(linear_root(lambda k: ev(a, x=x, k=k) - ev(c, x=x)))(q)
    left, right, at = [N(v) for v in re.findall(rf"f\(x\) approaches ({NUM})", q.p)] + [N(re.search(r"f\([^)]*\) = (\S+)\. Which", q.p).group(1))]
    lim, cont = left == right, left == right == at
    return where(lambda o: ("does not exist" not in o) == lim and ("is not continuous" not in o) == cont)(q)


@solver("lim_algebraic", "lim_trig", "ca_lhopital", "ca_lhopital_forms")
def _(q, d):
    f, c = re.search(r"limit of (.*) as x approaches (\S+)\?", q.p).groups()
    f = fn(trig(f))
    a, b = f(N(c) + 1e-3), f(N(c) - 1e-3)
    return equal((a + b) / 2, 1e-3 if "x³" not in q.p or "sin" not in q.p else 2e-3)(q)


@solver("lim_discontinuity")
def _(q, d):
    f = fn(given(q, "f(x) = ", "."))
    top, bottom = given(q, "f(x) = ", ".").split(" / ")
    zeros = [c for c in range(-12, 13) if abs(ev(bottom, x=c)) < 1e-9]
    hole = [c for c in zeros if abs(ev(top, x=c)) < 1e-9]
    if d == "easy":
        return where(lambda o: N(o) in zeros and N(o) not in hole)(q)
    if d == "medium":
        return where(lambda o: N(o) in hole)(q)
    return equal(limit(f, hole[0]), 1e-4)(q)


@solver("lim_ivt")
def _(q, d):
    if d == "easy":
        a, b = [N(v) for v in re.findall(rf"f\({NUM}\) = ({NUM})", q.p)]
        return where(lambda o: min(a, b) < N(o) < max(a, b))(q)
    k, ys = N(re.search(r"f\(x\) = (\S+) in", q.p).group(1)), [N(c) for c in q.cells[0][1:]]
    return equal(sum((u - k) * (v - k) < 0 for u, v in zip(ys, ys[1:])))(q)


@solver("lim_infinity")
def _(q, d):
    f, s = re.search(r"limit of (.*) as x approaches (−?)∞\?", q.p).groups()
    return near(at_infinity(fn(f), -1 if s else 1))(q)


@solver("lim_growth")
def _(q, d):
    f, s = re.search(r"limit of (.*) as x approaches (−?)∞\?", q.p).groups()
    f = fn(trig(f))
    if d == "medium":
        a, b = (f(60.0), f(120.0)) if "ˣ" in q.p or "^(2x)" in q.p else (f(400.0), f(800.0)) if "0.1x" in q.p else (f(1e6), f(1e9))
        return equal(math.inf if b > a else 0.0)(q)
    return near(f(-60.0 if s else 60.0), 1e-6)(q)


@solver("lim_one_sided")
def _(q, d):
    if d == "easy":
        a, b = [N(v) for v in re.findall(rf"f\(x\) approaches ({NUM})", q.p)]
        return equal(a)(q) if a == b else where(lambda o: "does not exist" in o)(q)
    f, c = re.search(r"limit of (.*) as x approaches (\S+?)(?: from the \w+)?\?", q.p).groups()
    f, c = fn(f), N(c)
    left, right = limit(f, c, -1), limit(f, c, 1)
    if "from the" in q.p:
        return equal(left if "from the left" in q.p else right, 1e-4)(q)
    assert not close(left, right)
    return where(lambda o: "does not exist" in o)(q)


@solver("lim_laws")
def _(q, d):
    p, g = [N(v) for v in re.findall(rf"is ({NUM})(?: and|\.)", q.p)]
    body = re.search(r"What is the limit of (.*) as x approaches", q.p).group(1)
    return equal(ev(body.replace("f(x)", "A").replace("g(x)", "B"), A=p, B=g))(q)


@solver("lim_squeeze")
def _(q, d):
    if d == "medium":
        f = fn(trig(given(q, "limit of ", " as x")).replace("sin(", "sin(").replace("cos(", "cos("))
        return equal(sum(f(s * 1e-4 * k) for s in (1, -1) for k in (1.0, 1.37, 1.91)) / 6, 1e-4)(q)
    lo, hi = re.search(r"Suppose (.*?) ≤ f\(x\) ≤ (.*?) for all x", q.p).groups()
    c = N(re.search(r"approaches (\S+)\?", q.p).group(1))
    for x in (c - 1.3, c - 0.4, c + 0.7, c + 2.1):
        assert ev(lo, x=x) <= ev(hi, x=x), q.p
    assert close(ev(lo, x=c), ev(hi, x=c))
    return equal(ev(lo, x=c))(q)


@solver("lim_continuity_k")
def _(q, d):
    if d == "hard":
        f, c = re.search(r"f\(x\) = (.*?) for x ≠ (\S+),", q.p).groups()
        return equal(limit(fn(f), N(c)), 1e-4)(q)
    a, c, b = re.search(r"f\(x\) = (.*?) for x < (\S+) and f\(x\) = (.*?) for x ≥", q.p).groups()
    c = N(c)
    return equal(linear_root(lambda k: ev(a, x=c, k=k) - ev(b, x=c)))(q)


@solver("lim_vertical")
def _(q, d):
    if d == "medium":
        f, c, side = re.search(r"limit of (.*) as x approaches (\S+) from the (\w+)\?", q.p).groups()
        v = ev(f, x=N(c) + (1e-7 if side == "right" else -1e-7))
        assert abs(v) > 1e6
        return equal(math.copysign(math.inf, v))(q)
    f = fn(given(q, "f(x) = ", "?"))
    wild = lambda c: abs(f(c + 1e-7)) > 1e5
    if d == "easy":
        return where(lambda o: o.startswith("x") and wild(N(o[4:])))(q)

    def right(o):
        hole = re.search(r"hole at x = (\S+)", o)
        lines_ = [N(c) for c in re.findall(rf"x = ({NUM})", o.split("asymptote")[1])]
        if hole:
            h = N(hole.group(1))
            return not wild(h) and abs(ev(given(q, "f(x) = ", "?").split(" / ")[1], x=h)) < 1e-9 and all(wild(c) for c in lines_)
        return all(wild(c) for c in lines_)
    return where(right)(q)


# ------------------------------------------------------------------- Units 2 and 3

@solver("dv_power", "dv_transcendental", "ch_power", "ch_exp_log", "dv_product_quotient", "ch_inverse_trig")
def _(q, d):
    if "derivative of f(x)" in q.p:
        f = fn(trig(given(q, "f(x) = ", "?")))
        return where(lambda o: same(lambda x: der(f, x), fn(trig(o)), [0.11, 0.13, 0.17, 0.29, 0.8, 1.6]) if "arc" not in q.p else same(lambda x: der(f, x), fn(o), [0.01, 0.03, 0.05, 0.07, 0.09]))(q)
    f = fn(trig(re.search(r"f\(x\) = (.*?)(?:, what|\. What)", q.p).group(1)))
    a = N(re.search(r"(?:f′\(|x = )([^()?]+)\)?\?", q.p).group(1))
    return equal(der(f, a, 1e-5), 1e-6)(q)


@solver("dv_definition")
def _(q, d):
    if d == "easy":
        return equal(limit(fn(given(q, "limit of ", " as h"), "h"), 0), 1e-4)(q)
    f = fn(re.search(r"f\(x\) = (.*?)(?: on|,)", q.p).group(1))
    if d == "medium":
        a, b = q.need(r"\[#, #\]")
        return equal((f(b) - f(a)) / (b - a))(q)
    a = q.need(r"x = #\?")[0]

    def number(o):
        if "The limit" not in o:
            return ev(re.sub(r"f\((\d+)\)", lambda m: f"({f(float(m.group(1)))})", o))
        body, v, to = re.fullmatch(r"The limit of (.*) as ([hx]) approaches (\S+)", o).groups()
        g = lambda t: ev(re.sub(r"f\(([^()]*)\)", lambda m: "(" + format(f(ev(m.group(1), **{v: t})), ".12f") + ")", body), **{v: t})
        c = N(to)
        return (g(c + 1e-4) + g(c - 1e-4)) / 2
    return where(lambda o: close(number(o), der(f, a), 1e-3))(q)


@solver("dv_table_rules")
def _(q, d):
    f, fp, g, gp = [N(c) for c in q.cells[0]]
    F, G = (lambda x: f + fp * x), (lambda x: g + gp * x)                         # lines with these values and slopes at 0
    h = given(q, "h(x) = ", ", what")
    H = lambda x: ev(h.replace("f(x)", "A").replace("g(x)", "B"), A=F(x), B=G(x))
    return equal(der(H, 0), 1e-4)(q)


@solver("dv_estimate")
def _(q, d):
    if d == "hard":
        return where(lambda o: re.match(r"At t = \d+, .* is increasing at a rate of", o))(q)
    xs, ys = [N(h) for h in q.heads[1:]], [N(c) for c in q.cells[0][1:]]
    if d == "medium":
        a, b = q.need(r"\[#, #\]")
    else:
        t = q.need(r"f′\(#\)")[0]
        a, b = max(x for x in xs if x < t), min(x for x in xs if x > t)
    y = dict(zip(xs, ys))
    return equal((y[b] - y[a]) / (b - a))(q)


@solver("dv_tangent_line")
def _(q, d):
    f = fn(re.search(r"f\(x\) = (.*?)(?: at| have)", q.p).group(1))
    if d == "easy":
        return where(lambda o: abs(der(f, N(o))) < 1e-6)(q)
    a = q.need(r"x = #\?")[0]
    return where(lambda o: (g := fn(o[4:])) and close(g(a), f(a)) and close(der(g, a), der(f, a), 1e-4))(q)


@solver("dv_differentiable")
def _(q, d):
    if d == "easy":
        f = fn(given(q, "f(x) = ", " not"))
        return where(lambda o: abs((f(N(o) + 1e-4) + f(N(o) - 1e-4) - 2 * f(N(o))) / 1e-4) > 0.1)(q)
    f, c = re.search(r"f\(x\) = (.*?) for x ≤ (\S+) and", q.p).groups()
    f, c = fn(f), N(c)
    a = der(f, c)
    return equal(a if d == "medium" else f(c) - a * c, 1e-4)(q)


@solver("ch_table")
def _(q, d):
    T = {int(N(r[0])): [N(c) for c in r[1:]] for r in q.cells}                   # x: f, f′, g, g′
    a = int(q.need(r"h′\(#\)")[0])
    body = given(q, "h(x) = ", ", what")

    def F(x):
        k = min(T, key=lambda t: abs(t - x))
        return T[k][0] + T[k][1] * (x - k)

    def G(x):
        k = min(T, key=lambda t: abs(t - x))
        return T[k][2] + T[k][3] * (x - k)

    def h(x):
        t = body.replace("g(x)", f"({G(x):.12f})").replace("[", "(").replace("]", ")")
        t = re.sub(r"f\(\(([^()]*)\)\)", lambda m: f"({F(N(m.group(1))):.12f})", t)
        t = re.sub(r"f\((\d)x\)", lambda m: f"({F(float(m.group(1)) * x):.12f})", t)
        return ev(t.replace("-", "−"), x=x)
    return equal(der(h, a, 1e-4), 1e-4)(q)


@solver("ch_implicit")
def _(q, d):
    left, right, x, y = re.search(r"If (.*?) = (\S+), what is dy/dx at the point \((\S+), (\S+)\)", q.p).groups()
    H, x, y = (lambda u, v: ev(left, x=u, y=v)), N(x), N(y)
    assert close(H(x, y), N(right))
    return equal(-der(lambda u: H(u, y), x) / der(lambda v: H(x, v), y), 1e-4)(q)


@solver("ch_inverse")
def _(q, d):
    if d == "easy":
        (a, b), s = re.search(rf"f\(({NUM})\) = ({NUM}), f′\(\1\) = {NUM}", q.p).groups(), 0
        s = N(re.search(rf"f′\({re.escape(a)}\) = ({NUM})", q.p).group(1))
        assert re.search(rf"g′\({re.escape(b)}\)\?", q.p)
        return equal(1 / s)(q)
    f = fn(given(q, "Let f(x) = ", " and let"))
    b = q.need(r"g′\(#\)")[0]
    x = solve(lambda t: f(t) - b, -10.03, 10.07)
    assert len(x) == 1
    return equal(1 / der(f, x[0]), 1e-4)(q)


@solver("ch_higher")
def _(q, d):
    if d == "easy":
        f, a = re.search(r"f\(x\) = (.*?), what is f″\((\S+)\)", q.p).groups()
        return equal(der2(fn(f), N(a)), 1e-3)(q)
    f = fn(trig(given(q, "y = ", ", what")))
    pts = [0.21, 0.33, 0.47, 0.71]
    return where(lambda o: all(close(der2(f, x, 1e-4), ev(trig(o), x=x), 1e-3) for x in pts))(q)


# ------------------------------------------------------------------- Units 4 and 5

@solver("ca_motion")
def _(q, d):
    x = fn(given(q, "x(t) = ", " for" if "for t ≥" in q.p else "."), "t")
    if "velocity at time" in q.p:
        return equal(der(x, q.need(r"t = #\?")[0]), 1e-4)(q)
    if "acceleration at time" in q.p:
        return equal(der2(x, q.need(r"t = #\?")[0]), 1e-3)(q)
    rest = solve(lambda t: der(x, t), 0.003, 20.017)
    if "second time" in q.p:
        return equal(der2(x, rest[1]), 1e-3)(q)
    return where(lambda o: len(nums(o)) == len(rest) and all(close(a, b, 1e-3) for a, b in zip(nums(o), rest)))(q)


@solver("ca_rates_context")
def _(q, d):
    if d == "hard":
        rin, rout, T = q.need(r"constant # liters.*rate of #t")[0], None, None
        rout = N(re.search(r"rate of (\S*)t liters", q.p).group(1) or "1")
        T = N(re.search(r"t ≤ (\S+)\. At", q.p).group(1))
        amount = lambda t: rin * t - rout * t * t / 2
        return where(lambda o: 0 <= N(o) <= T and all(amount(N(o)) >= amount(T * i / 400) - 1e-9 for i in range(401)))(q)
    f = fn(re.search(r"N\(t\) = (.*?)(?:\.| for)", q.p).group(1), "t")
    if d == "easy":
        return equal(der(f, q.need(r"t = #\?")[0]), 1e-4)(q)
    T = N(re.search(r"t ≤ (\S+)\. At", q.p).group(1))
    return where(lambda o: 0 <= N(o) <= T and all(f(N(o)) >= f(T * i / 400) - 1e-9 for i in range(401)))(q)


UNIT = re.compile(r" cm[²³]/s$")


@solver("ca_related_rates")
def _(q, d):
    num_ = lambda o: N(UNIT.sub("", o))
    pick = lambda x: [o for o in q.o if close(num_(o), x, 1e-4)]
    if d == "easy":
        k, r = q.need(r"increases at # .*radius is #")
        return pick(der(lambda t: math.pi * (r + k * t) ** 2, 0))
    if d == "medium":
        L = q.need(r"A #-foot")[0]
        k, x = N(re.search(r"wall at (\S+) f", q.p).group(1)), q.need(r"is # feet from")[0]
        if "Its base slides" in q.p:
            return pick(der(lambda t: math.sqrt(L * L - (x + k * t) ** 2), 0))
        y = math.sqrt(L * L - x * x)
        return pick(der(lambda t: math.sqrt(L * L - (y - k * t) ** 2), 0))
    if "Air is blown" in q.p:
        dv, r = q.need(r"balloon at # .*radius is #")
        v = 4 / 3 * math.pi * r ** 3
        return pick(der(lambda t: (3 * (v + dv * t) / (4 * math.pi)) ** (1 / 3), 0))
    k, r = q.need(r"increases at # .*radius is #")
    return pick(der(lambda t: 4 / 3 * math.pi * (r + k * t) ** 3, 0))


@solver("ca_related_shapes")
def _(q, d):
    if d == "easy":
        k, s = q.need(r"grows at # .*side is #")
        return equal(der(lambda t: (s + k * t) ** 2, 0), 1e-4)(q)
    if d == "medium":
        if "Each edge" in q.p:
            k, s = q.need(r"grows at # .*edge is #")
            return equal(der(lambda t: (s + k * t) ** 3, 0), 1e-4)(q)
        dv, s = q.need(r"increases at # .*when it is #")
        return equal(der(lambda t: (s ** 3 + dv * t) ** (1 / 3), 0), 1e-4)(q)
    u, v = [N(c) for c in re.findall(r"at (\d+) miles per hour", q.p)]
    x, y = q.need(r"car A is # miles.*car B is # miles")
    if "toward the same" in q.p:
        v = -v
    return equal(der(lambda t: math.hypot(x + u * t, y + v * t), 0), 1e-4)(q)


@solver("ca_related_setup")
def _(q, d):
    """Each equation is tried on quantities that change with t."""
    eq = given(q, "linked by ", ". ")
    left, right = eq.split(" = ")
    letters = sorted(set(re.findall(r"[A-Za-z]", eq)))
    path = {c: (lambda i: lambda t: 1.3 + 0.21 * i + (0.7 + 0.31 * i) * t)(i) for i, c in enumerate(letters) if c not in "ACVSL"}
    if eq.startswith("x²"):
        path = {"x": lambda t: 3 + 0.7 * t, "y": lambda t: math.sqrt(25 - (3 + 0.7 * t) ** 2), "L": lambda t: 5.0}
    else:
        path[left] = lambda t: ev(right, **{c: path[c](t) for c in letters if c != left})
    env = {c: p(0) for c, p in path.items()}
    rate = {f"d{c}/dt": der(p, 0) for c, p in path.items()}

    def holds(o):
        a, b = [ev(re.sub(r"\(?(d[A-Za-z]/dt)\)?", lambda m: f"({rate[m.group(1)]:.12f})", side).replace("-", "−"), **env) for side in o.split(" = ")]
        return close(a, b, 1e-4)
    return where(holds)(q)


@solver("ca_linearization")
def _(q, d):
    if d == "easy":
        a, f, s = q.need(r"f\(#\) = # and")[0], q.need(r"f\(#\) = # and")[1], N(re.search(r"f′\([^)]*\) = (\S+)\. Using", q.p).group(1))
        x = N(re.search(r"f\((\S+)\)\?", q.p).group(1))
        return equal(f + s * (x - a))(q)
    if d == "medium":
        f = (lambda x: math.sqrt(x)) if "√x" in q.p else (lambda x: x ** (1 / 3))
        a, x = q.need(r"at x = #,")[0], N(re.search(r"for (?:√)?(\d+)", q.p).group(1))
        return equal(f(a) + der(f, a) * (x - a), 1e-6)(q)
    up = "concave up" in q.p
    return where(lambda o: o == f"It is {'less' if up else 'greater'}, because the tangent line lies {'below' if up else 'above'} the graph.")(q)


@solver("ca_interpret")
def _(q, d):
    if d == "easy":
        v = N(re.search(r"′\(\d+\) = (\S+) mean", q.p).group(1))
        return where(lambda o: ("is decreasing at a rate" if v < 0 else "is increasing at a rate") in o and o.startswith("At t") and str(abs(int(v))) in o)(q)
    first, second = re.search(r"′\(t\) is (\w+) and \w″\(t\) is (\w+)", q.p).groups()
    word = {"positive": "increasing", "negative": "decreasing"}
    return where(lambda o: o == f"It is {word[first]}, and its rate of change is {word[second]}")(q)


@solver("aa_mvt")
def _(q, d):
    if d == "medium":
        (a, fa), (b, fb) = [(N(u), N(v)) for u, v in re.findall(rf"f\(({NUM})\) = ({NUM})", q.p)]
        return equal((fb - fa) / (b - a))(q)
    f = fn(given(q, "f(x) = ", ". What"))
    a, b = q.need(r"in \(#, #\)")
    s = (f(b) - f(a)) / (b - a)
    return where(lambda o: a < N(o) < b and close(der(f, N(o)), s, 1e-4))(q)


def turning(f, x):
    """max, min or None for f at x."""
    a, m, b = f(x - 1e-3), f(x), f(x + 1e-3)
    return "maximum" if m > a and m > b else "minimum" if m < a and m < b else None


@solver("aa_extrema")
def _(q, d):
    if d == "easy":
        f, kind = re.search(r"does f\(x\) = (.*) have a relative (\w+)\?", q.p).groups()
        return where(lambda o: turning(fn(f), N(o)) == kind)(q)
    if d == "medium":
        f, way = re.search(r"is f\(x\) = (.*) (\w+)\?", q.p).groups()
        f, s = fn(f), 1 if way == "increasing" else -1
        xs = [i / 8 + 0.03 for i in range(-80, 81)]
        return where(lambda o: all(segment(o.replace(" only", "").replace(" and ", " or "))(x) == (s * der(f, x) > 0) for x in xs))(q)
    kind, f, a, b = re.search(r"absolute (\w+) value of f\(x\) = (.*) on the closed interval \[(\S+), (\S+)\]", q.p).groups()
    f, a, b = fn(f), N(a), N(b)
    ys = [f(a + (b - a) * i / 2520) for i in range(2521)]
    return equal(max(ys) if kind == "maximum" else min(ys), 1e-5)(q)


@solver("aa_concavity")
def _(q, d):
    f = fn(re.search(r"f\(x\) = (.*?)(?: have| concave)", q.p).group(1))
    bend = lambda x: der2(f, x)
    if "concave" in q.p.split("f(x)")[1]:
        s = 1 if "concave up" in q.p else -1
        xs = [i / 8 + 0.03 for i in range(-60, 61)]
        return where(lambda o: all(segment(o)(x) == (s * bend(x) > 0) for x in xs))(q)
    where_ = [c for c in (i / 2 for i in range(-20, 21)) if bend(c - 0.05) * bend(c + 0.05) < 0]
    return where(lambda o: nums(o.replace("x = ", "")) == where_)(q)


@solver("aa_sign_chart")
def _(q, d):
    ends = sorted({N(v) for r in q.cells for v in re.findall(NUM, r[0])})
    signs = [r[1] for r in q.cells]
    turns = [(x, u + v) for x, u, v in zip(ends, signs, signs[1:]) if u != v]
    if d == "easy":
        want = "+−" if "maximum" in q.p else "−+"
        return where(lambda o: [x for x, s in turns if s == want] == [N(o[4:])])(q)
    return equal(len(turns))(q)


@solver("aa_optimization")
def _(q, d):
    if "perimeter" in q.p:
        p = q.need(r"perimeter of #")[0]
        return equal(max(x * (p / 2 - x) for x in (p / 2 * i / 1000 for i in range(1001))))(q)
    if "river" in q.p:
        L = q.need(r"has # meters")[0]
        return equal(max(x * (L - 2 * x) for x in (L / 2 * i / 1200 for i in range(1201))))(q)
    if "add up to" in q.p:
        s = q.need(r"add up to #")[0]
        return equal(max(x * x * (s - x) for x in (s * i / 1200 for i in range(1201))))(q)
    if "closest" in q.p:
        c = q.need(r"\(#, 0\)")[0]
        xs = [i / 1000 for i in range(30001)]
        return equal(min(xs, key=lambda x: (x - c) ** 2 + x), 1e-3)(q)
    f = fn(given(q, "f(x) = ", "?"))
    return equal(min(f(i / 1000) for i in range(1, 20001)), 1e-5)(q)


@solver("aa_critical")
def _(q, d):
    if d == "hard":
        fp = fn(given(q, "f′(x) = ", ". At"))
        return equal(sum(fp(c - 0.01) * fp(c + 0.01) < 0 for c in range(-8, 9)))(q)
    f = fn(given(q, "does f(x) = ", " have"))
    flat = [c for c in range(-40, 41) if abs(der(f, c)) < 1e-4]
    return where(lambda o: nums(o.replace("x = ", "")) == flat)(q)


@solver("aa_second_test")
def _(q, d):
    if d == "easy":
        v = N(re.search(r"″\([^)]*\) = (\S+)\. What", q.p).group(1))
        return where(lambda o: o == ("A relative minimum" if v > 0 else "A relative maximum"))(q)
    if d == "medium":
        f = fn(given(q, "f(x) = ", " have"))
        return where(lambda o: abs(der2(f, N(o))) < 1e-3)(q)
    g = fn(given(q, "f″(x) = ", ". At"))
    turns = [c for c in range(-8, 9) if g(c - 0.01) * g(c + 0.01) < 0]
    return where(lambda o: nums(o.replace("x = ", "")) == turns)(q)


# ------------------------------------------------------------------- Unit 6

@solver("in_riemann")
def _(q, d):
    xs, ys = [N(h) for h in q.heads[1:]], [N(c) for c in q.cells[0][1:]]
    kind = re.search(r"Using a (\w+)", q.p).group(1)
    w = {"left": (1, 0), "right": (0, 1), "trapezoidal": (0.5, 0.5)}[kind]
    return equal(sum((b - a) * (w[0] * u + w[1] * v) for a, b, u, v in zip(xs, xs[1:], ys, ys[1:])))(q)


@solver("in_properties")
def _(q, d):
    known = [(N(a), N(b), N(v)) for a, b, v in re.findall(rf"from ({NUM}) to ({NUM}) is ({NUM})", q.p)]
    body, a, b = re.search(rf"What is the integral of (.*) from ({NUM}) to ({NUM})\?", q.p).groups()
    ends = sorted({x for u, v, _ in known for x in (u, v)})
    # a function that is constant between the ends and has the integrals that are given
    if len(known) == 1:
        height = [known[0][2] / (known[0][1] - known[0][0])]
    else:
        lo, mid, hi = ends
        part = {}
        for u, v, w in known:
            part[u, v] = w
        if (lo, hi) in part:
            part[lo, mid] = part[lo, hi] - part[mid, hi]
        height = [part[lo, mid] / (mid - lo), part[mid, hi] / (hi - mid)]
    f = lambda x: height[sum(x > c for c in ends[1:-1])]
    a, b = N(a), N(b)
    cuts = sorted({a, b, *[c for c in ends if min(a, b) < c < max(a, b)]})
    g = lambda x: ev(body.replace("f(x)", "A").replace("f", "A") if body != "f" else "A", A=f(x))
    total = sum((v - u) * g((u + v) / 2) for u, v in zip(cuts, cuts[1:]))
    return equal(total if a < b else -total)(q)


@solver("in_definite")
def _(q, d):
    f, a, b = re.search(r"integral of (.*) from x = (\S+) to x = (\S+)\?", q.p).groups()
    if "√" in f:
        k = ev(f, x=1.0)
        return equal(quad(lambda u: k * u * 2 * u, math.sqrt(N(a)), math.sqrt(N(b))))(q)          # x = u²
    return equal(quad(fn(f), N(a), N(b)))(q)


@solver("in_ftc")
def _(q, d):
    if "graph of f lies" in q.p:
        a, b, c = q.need(r"areas #, # and #")
        return equal({5: a - b, 7: a - b + c}[int(q.need(r"g\(#\)\?")[0])])(q)
    f, hi, c = re.search(r"integral of (.*) with respect to t from t = 0 to t = (\S+)\. What is g′\((\S+)\)", q.p).groups()
    g = lambda x: quad(fn(f, "t"), 0, ev(hi, x=x), 200)
    return equal(der(g, N(c)), 1e-4)(q)


@solver("in_accumulation")
def _(q, d):
    lo, hi, f, c = re.search(r"integral from (\S+) to (\S+) of \((.*)\) dt\. What is g′\((\S+)\)", q.p).groups()
    g = lambda x: quad(fn(f, "t"), ev(lo, x=x), ev(hi, x=x), 200)
    return equal(der(g, N(c), 1e-4), 1e-4)(q)


@solver("in_initial")
def _(q, d):
    if d == "hard":
        g, s, y, b = re.search(r"f″\(x\) = (.*?), f′\(0\) = (\S+) and f\(0\) = (\S+), what is f\((\S+)\)", q.p).groups()
        fp = lambda x: N(s) + quad(fn(g), 0, x, 20)
        return equal(N(y) + quad(fp, 0, N(b), 200))(q)
    g, a, y, b = re.search(r"f′\(x\) = (.*?) and f\((\S+)\) = (\S+), what is f\((\S+)\)", q.p).groups()
    return equal(N(y) + quad(fn(g), N(a), N(b)))(q)


@solver("in_substitution")
def _(q, d):
    if d == "easy":
        return antiderivative(q, given(q, "antiderivative of ", "?"))
    f, a, b = re.search(r"integral of (.*) from x = (\S+) to x = (\S+)\?", q.p).groups()
    return equal(quad(fn(f), N(a), N(b), 4000), 1e-6)(q)


@solver("in_usub_bounds")
def _(q, d):
    if d == "easy":
        a, b, f = re.search(r"integral from (\S+) to (\S+) of (.*) dx becomes", q.p).groups()
        x = quad(fn(f), N(a), N(b))
        return where(lambda o: close(quad(fn(re.search(r"of (.*) du", o).group(1), "u"), *[N(c) for c in re.search(r"from (\S+) to (\S+) of", o).groups()]), x, 1e-6))(q)
    if d == "medium":
        a, b, f = re.search(r"integral from (\S+) to (\S+) of (.*) dx\?", q.p).groups()
        return equal(quad(fn(trig(f)), N(a), N(b), 8000), 1e-4)(q)
    lo, hi, v = q.need(r"from # to # of f\(u\) du equals #")
    a, b, body = re.search(r"What is the integral from (\S+) to (\S+) of (.*) dx\?", q.p).groups()
    # f(u) = c·(1 + (u − lo)/3), scaled so that its integral is the one given
    raw = lambda u: 1 + (u - lo) / 3
    c = v / quad(raw, lo, hi)
    inner = re.search(r"f\((.*)\)", body).group(1)
    g = lambda x: ev(body.replace(f"f({inner})", "A"), x=x, A=c * raw(ev(inner, x=x)))
    return equal(quad(g, N(a), N(b)))(q)


@solver("in_antideriv_forms", "bi_parts:easy", "bi_partial:medium")
def _(q, d):
    f = re.search(r"indefinite integral of (.*?)(?: dx| with respect to x)(?:, for x > 0)?\?", q.p).group(1)
    pts = [0.11, 0.23, 0.37, 0.52, 0.68, 0.83] if "√(1 − x²)" in f else POINTS
    f = f.replace("sec²(", "sec²(")
    return antiderivative(q, f, pts)


# ------------------------------------------------------------------- Unit 7

@solver("de_slope")
def _(q, d):
    if "horizontal segments exactly" in q.p:
        w = given(q, "points on ", ". Which")
        a = re.fullmatch(r"the line ([xy]) = (\S+)", w).groups()
        on = [(t, ev(a[1], x=t)) if a[0] == "y" else (N(a[1]), t) for t in (-2.3, -1.2, 0.4, 1.7)]
        off = [(1.37, 2.91), (-2.2, 5.3), (0.6, -4.4), (7.7, 0.0), (0.0, 8.8)]
        return where(lambda o: all(abs(ev(o.split(" = ")[1], x=x, y=y)) < 1e-9 for x, y in on) and all(abs(ev(o.split(" = ")[1], x=x, y=y)) > 1e-6 for x, y in off))(q)
    f, x, y = re.search(r"dy/dx = (.*?)\. What is the slope of the segment at the point \((\S+), (\S+)\)", q.p).groups()
    return equal(ev(f, x=N(x), y=N(y)))(q)


def solves(y, f, points=(0.2, 0.5, 0.9, 1.4)):
    """dy/dx = f(x, y) at several points."""
    return all(close(der(y, x), f(x, y(x)), 1e-4) for x in points)


@solver("de_verify")
def _(q, d):
    if d == "easy":
        y = fn(given(q, "y = ", "?"))
        return where(lambda o: solves(y, lambda x, v: ev(o.split(" = ")[1], x=x, y=v)))(q)
    if d == "medium":
        v = re.search(r"proportional to (\w) itself", q.p).group(1)
        up = "is increasing" in q.p
        return where(lambda o: o == f"d{v}/dt = {'' if up else '−'}k{v}")(q)
    if "constant r" in q.p:
        left = given(q, "a solution of ", " = 0")
        return where(lambda o: abs(ev(left.replace("dy/dx", "A"), A=N(o) * math.exp(N(o) * 0.3), y=math.exp(N(o) * 0.3))) < 1e-9)(q)
    f = given(q, "dy/dx = ", "?")
    return where(lambda o: solves(fn(o[4:]), lambda x, y: ev(f, x=x, y=y)))(q)


@solver("de_separable")
def _(q, d):
    if d == "medium":
        f, y0 = re.search(r"dy/dx = (.*) with y\(0\) = (\S+)\?", q.p).groups()
        return where(lambda o: close(fn(o[4:])(0), N(y0)) and solves(fn(o[4:]), lambda x, y: ev(f, x=x, y=y)))(q)
    f, y0, x0, x1 = re.search(r"dy/dx = (.*?) and y = (\S+) when x = (\S+), what is y when x = (\S+)\?", q.p).groups()
    return equal(ode(lambda x, y: ev(f, x=x, y=y), N(x0), N(y0), N(x1), 300), 1e-4)(q)


@solver("de_exponential")
def _(q, d):
    if d == "easy":
        t, p, n = q.need(r"(?:every|half-life of) # (?:hours|days)\. If it starts at #.* after #")
        return equal(p * (2 if "doubles" in q.p else 0.5) ** (n / t))(q)
    if "What is k?" in q.p:
        if "remains" in q.p:
            t, f = q.need(r"After # days, # of")
            return where(lambda o: close(math.exp(-N(trig(o)) * t), f))(q)
        t, r = q.need(r"every # ")[0], 2 if "doubles" in q.p else 3
        return where(lambda o: close(math.exp(N(trig(o)) * t), r))(q)
    y0, a, ya, b = q.need(r"y = #, and at t = #, y = #\. What is y at t = #\?")
    k = math.log(ya / y0) / a
    return equal(y0 * math.exp(k * b))(q)


@solver("de_general")
def _(q, d):
    f = given(q, "dy/dx = ", {"easy": "?", "medium": ",", "hard": " with"}[d])
    if d == "easy":
        fam = lambda o, c: fn(o[4:].replace(" + C", f" + {c}"))
        good = [o for o in q.o if all(solves(fam(o, c), lambda x, y: ev(f, x=x)) for c in (0, 3))]
        return [o for o in good if "C" in o]
    if d == "medium":
        a = q.need(r"with y [<>] #\?")[0]
        s = ev(f, y=a + (1 if "y >" in q.p else -1))
        return where(lambda o: o == ("It rises, because dy/dx is positive there." if s > 0 else "It falls, because dy/dx is negative there."))(q)
    return equal(ode(lambda x, y: ev(f, y=y), 0, q.need(r"y\(0\) = #")[0], 12.0, 400), 1e-3)(q)


# ------------------------------------------------------------------- Unit 8

@solver("ia_average")
def _(q, d):
    f, a, b = re.search(r"f\(x\) = (.*) on the interval \[(\S+), (\S+)\]", q.p).groups()
    f, a, b = fn(trig(f)), N(a), N(b)
    if "√" in q.p:
        return equal(quad(lambda u: f(u * u) * 2 * u, 0, math.sqrt(b)) / b)(q)
    return equal(quad(f, a, b) / (b - a))(q)


@solver("ia_motion")
def _(q, d):
    v = fn(re.search(r"v\(t\) = (.*?)(?:\. What| and is)", q.p).group(1), "t")
    T = N(re.search(r"t = (\S+)\?", q.p).group(1))
    if d == "medium":
        turn = solve(v, 0, T)[0]
        return equal(abs(quad(v, 0, turn)) + abs(quad(v, turn, T)))(q)
    x0 = q.need(r"at x = #")[0] if d == "hard" else 0
    return equal(x0 + quad(v, 0, T))(q)


@solver("ia_accumulation")
def _(q, d):
    r = fn(re.search(r"r\(t\) = (.*?) (?:liters|tons|people)", q.p).group(1), "t")
    T = N(re.search(r"t = (\S+) hours\?", q.p).group(1))
    assert min(r(T * i / 100) for i in range(101)) >= -1e-9, q.p                   # nobody arrives at a negative rate
    if d == "easy":
        return equal(quad(r, 0, T))(q)
    out, start = q.need(r"while # .*There are # ")
    level = [start + quad(r, 0, T * i / 20, 20) - out * T * i / 20 for i in range(21)]
    assert min(level) >= -1e-9, q.p
    return equal(level[-1])(q)


@solver("ia_area")
def _(q, d):
    if d == "easy":
        f, b = re.search(r"y = (.*?), the x-axis, x = 0 and x = (\S+)\?", q.p).groups()
        return equal(quad(fn(f), 0, N(b)))(q)
    f, g = re.search(r"enclosed by y = (.*?) and (?:y = )?(.*)\?", q.p).groups()
    f, g = fn(f), fn("0" if "axis" in g else g)
    h = lambda x: f(x) - g(x)
    a, b = solve(h, -7.0, 7.0, 1400)[0], solve(h, -7.0, 7.0, 1400)[-1]
    return equal(abs(quad(h, a, b)), 1e-4)(q)


@solver("ia_volume")
def _(q, d):
    if "bounded by" in q.p:
        f, b = re.search(r"bounded by y = (.*?), the x-axis and x = (\S+?)[ .]", q.p).groups()
        f, b = fn(f), N(b)
        if "squares" in q.p:
            return equal(quad(lambda x: f(x) ** 2, 0, b))(q)
        # shells about the x-axis: at height y the strip runs from the curve to x = b
        inv = lambda y: solve(lambda x: f(x) - y, 0, b, 40)[0]
        top = f(b)
        return equal(quad(lambda y: 2 * math.pi * y * (b - inv(y)), 0, top, 300), 2e-3)(q)
    f, c = re.search(r"y = (.*) and y = (\S+)\. Cross", q.p).groups()
    c = N(c)
    return equal(quad(lambda x: (c - ev(f, x=x)) ** 2, -math.sqrt(c), math.sqrt(c)))(q)


@solver("ia_cross_section")
def _(q, d):
    if d == "easy":
        b, A = re.search(r"x = 0 and x = (\S+)\. .* A\(x\) = (.*?)\. What", q.p).groups()
        return equal(quad(fn(A), 0, N(b)))(q)
    if d == "medium":
        b = q.need(r"to x = #\.")[0]
        s = lambda x: math.sqrt(x)
        area = {"a square": lambda x: s(x) ** 2, "a semicircle": lambda x: math.pi * (s(x) / 2) ** 2 / 2, "a rectangle": lambda x: s(x) * 3 * s(x), "a right tri": lambda x: s(x) * s(x) / 2}
        return equal(quad(next(f for k, f in area.items() if f"is {k}" in q.p), 0, b))(q)
    f, g = re.search(r"enclosed by y = (.*?) and y = (.*?) is revolved", q.p).groups()
    f, g = fn(f), fn(g)
    # slices with the other variable would need inverses; here the solid is added up from thin rings instead
    end = solve(lambda x: f(x) - g(x), 0.05, 40.0, 4000)[0]
    n, total = 1500, 0.0
    for i in range(n):
        x = (i + 0.5) * end / n
        r1, r2 = sorted((f(x), g(x)))
        total += sum(2 * math.pi * (r1 + (r2 - r1) * (j + 0.5) / 4) * (r2 - r1) / 4 for j in range(4)) * end / n
    return equal(total, 1e-3)(q)


# ------------------------------------------------------------------- BC

@solver("bi_parts")
def _(q, d):
    if d == "easy":
        return SOLVE["bi_parts:easy"](q, d)
    if d == "medium":
        (x0, f0, g0), (a, fa, ga) = [[N(c) for c in r] for r in q.cells]
        I = q.need(r"is #, what")[0]
        return equal(fa * ga - f0 * g0 - I)(q)
    if "ln x" in q.p:
        f = given(q, "integral of ", " from")
        return equal(quad(fn(f), 1, math.e))(q)
    a, fa, I = q.need(r"f\(#\) = #, and the integral of f from 0 to # is"), None, None
    a, fa = a[0], a[1]
    I = q.need(r"from 0 to \d+ is #\.")[0]
    # f(x) = p + r·x with f(a) = fa and the integral I
    r = (fa - I / a) * 2 / a
    return equal(quad(lambda x: x * r, 0, a))(q)


@solver("bi_partial")
def _(q, d):
    if d == "easy":
        c, A = re.search(r"If (.*?) = A/(\(.*?\)) \+ B", q.p).groups()
        z = linear_root(lambda x: ev(A, x=x))
        f = lambda x: ev(c, x=x) * ev(A, x=x)
        return equal((f(z + 1e-4) + f(z - 1e-4)) / 2, 1e-4)(q)
    if d == "medium":
        return SOLVE["bi_partial:medium"](q, d)
    f, a, b = re.search(r"integral of (.*) from x = (\S+) to x = (\S+)\?", q.p).groups()
    return equal(quad(fn(f), N(a), N(b)))(q)


@solver("bi_improper")
def _(q, d):
    f, a, b = re.search(r"integral of (.*) from x = (\S+) to (?:x = )?(\S+)\?", q.p).groups()
    f, a = fn(f), N(a)
    diverges = where(lambda o: "diverges" in o)
    if b == "∞":
        parts = [quad(lambda t: f(math.exp(t)) * math.exp(t), math.log(max(a, 1) * 10.0 ** k), math.log(max(a, 1) * 10.0 ** (k + 1)), 400) for k in range(6)]
        if parts[-1] > 0.3 * parts[0]:
            return diverges(q)
        head = quad(f, 0, 1) if a == 0 else 0.0
        r = parts[-1] / parts[-2] if parts[-2] > 1e-12 else 0
        return equal(head + sum(parts) + (parts[-1] * r / (1 - r) if r else 0), 1e-3)(q)
    parts = [quad(lambda t: f(math.exp(-t)) * math.exp(-t), math.log(10.0) * k, math.log(10.0) * (k + 1), 400) for k in range(8)]
    if parts[-1] >= 0.99 * parts[0]:
        return diverges(q)
    r = parts[-1] / parts[-2]
    return equal(sum(parts) + parts[-1] * r / (1 - r), 1e-3)(q)


@solver("bi_euler")
def _(q, d):
    f, x, y = re.search(r"dy/dx = (.*) with f\((\S+)\) = (\S+)\. What", q.p).groups()
    n, h = q.need(r"with # steps? of (?:equal )?size #")
    x, y = N(x), N(y)
    for _ in range(int(n)):
        x, y = x + h, y + h * ev(f, x=x, y=y)
    assert close(x, q.need(r"for f\(#\)")[0])
    return equal(y)(q)


@solver("bi_logistic")
def _(q, d):
    f = given(q, "dP/dt = ", {"easy": " with", "medium": ". At", "hard": ". What"}[d])
    rate = lambda P: ev(f, P=P)
    if "growing fastest" in q.p:
        return where(lambda o: rate(N(o)) >= max(rate(5 * i) for i in range(601)) - 1e-6 and rate(N(o)) >= max(rate(N(o) + e) for e in (-0.01, 0.01)))(q)
    if d == "easy":
        P0 = q.need(r"P\(0\) = #")[0]
        k = N(f.split("P")[0])
        return equal(ode(lambda t, P: rate(P), 0, P0, 25 / k, 500), 1e-3)(q)
    return where(lambda o: N(o) > 0 and abs(rate(N(o))) < 1e-9)(q)


@solver("pp_slope")
def _(q, d):
    x, y = [fn(t, "t") for t in re.search(r"x\(t\) = (.*?) and y\(t\) = (.*?)\. ", q.p).groups()]
    if d != "hard":
        t = q.need(r"t = #\?")[0]
        return equal(der(y, t) / der(x, t), 1e-4)(q)
    a, b = (y, x) if "horizontal tangent" in q.p else (x, y)
    flat = [t for t in (i / 2 for i in range(-24, 25)) if abs(der(a, t)) < 1e-4 and abs(der(b, t)) > 1e-4]
    return where(lambda o: nums(o.replace("t = ", "")) == flat)(q)


def pair(text):
    return [N(c) for c in text.strip("⟨⟩()").split(", ")]


@solver("pp_speed")
def _(q, d):
    if d == "hard":
        u, v = re.search(r"⟨(.*?)t, (.*?)t⟩", q.p).groups()
        T = q.need(r"to t = #\?")[0]
        return equal(quad(lambda t: math.hypot(N(u) * t, N(v) * t), 0, T))(q)
    x, y = [fn(t, "t") for t in re.search(r"position \((.*), (.*)\) at time t", q.p).groups()]
    t = q.need(r"t = #\?")[0]
    vx, vy = der(x, t), der(y, t)
    if d == "easy":
        return where(lambda o: close(pair(o)[0], vx, 1e-4) and close(pair(o)[1], vy, 1e-4))(q)
    return equal(math.hypot(vx, vy), 1e-4)(q)


@solver("pp_position")
def _(q, d):
    T, c = q.need(r"t = #\?")[0], "xy".index(re.search(r"What is the ([xy])-coordinate", q.p).group(1))
    vec = [fn(t, "t") for t in re.search(r"⟨(.*?)⟩", q.p).group(1).split(", ")][c]
    if d == "hard":
        v0 = pair(re.search(r"velocity is ⟨(.*?)⟩", q.p).group(1))[c]
        p0 = pair(re.search(r"position is \((.*?)\)", q.p).group(1))[c]
        return equal(p0 + quad(lambda t: v0 + quad(vec, 0, t, 20), 0, T, 200))(q)
    p0 = pair(re.search(r"is at \((.*?)\)", q.p).group(1))[c]
    return equal(p0 + quad(vec, 0, T))(q)


@solver("pp_polar_area")
def _(q, d):
    r = fn(trig(re.search(r"r = (.*?)(?: between|\?)", q.p).group(1)), "θ")
    if d == "easy":
        lo, hi = 0.0, N(re.search(r"θ = 0 and θ = (.*)\?", q.p).group(1))
    elif "petal" in q.p:
        zeros = solve(r, -1.0001, 3.1, 4000)
        lo, hi = zeros[0], zeros[1]
    else:
        # once around: r ≥ 0 only
        r0 = r
        r = lambda t: max(r0(t), 0.0)
        lo, hi = 0.0, 2 * math.pi
    return equal(quad(lambda t: r(t) ** 2 / 2, lo, hi, 4000), 1e-3)(q)


@solver("pp_convert")
def _(q, d):
    if d == "hard":
        left, right = re.search(r"rectangular equation (.*) = (.*)\?", q.p).groups()

        def on(o):
            rr = fn(re.sub(r"(sin|cos|sec|csc) θ", r"\1(θ)", o[4:]), "θ")
            pts = [(rr(t) * math.cos(t), rr(t) * math.sin(t)) for t in (0.3, 0.7, 1.1, 1.3)]
            return all(close(ev(left, x=x, y=y), ev(right, x=x, y=y)) for x, y in pts)
        return where(on)(q)
    r, th = re.search(r"\(r, θ\) = \((.*), (.*)\)\?", q.p).groups()
    r, th = N(r), N(th)
    return where(lambda o: math.dist(pair(o), (r * math.cos(th), r * math.sin(th))) < 1e-6)(q)


@solver("pp_setup")
def _(q, d):
    def number(o):
        lead, body, v, a, b = re.fullmatch(r"(.*?)∫ (.*) d([xtθ]) from (\S+) to (\S+)", o).groups()
        return (N(lead) if lead else 1) * quad(fn(trig(body), v), N(a), N(b), 1000)
    if d == "easy":
        x, y, b = re.search(r"x\(t\) = (.*?), y\(t\) = (.*?) for 0 ≤ t ≤ (\S+)\?", q.p).groups()
        x, y, b = fn(x, "t"), fn(y, "t"), N(b)
        truth = sum(math.dist((x(b * i / 2000), y(b * i / 2000)), (x(b * (i + 1) / 2000), y(b * (i + 1) / 2000))) for i in range(2000))
    elif d == "medium":
        f, b = re.search(r"y = (.*?) from x = 0 to x = (\S+)\?", q.p).groups()
        f, b = fn(f), N(b)
        truth = sum(math.dist((b * i / 4000, f(b * i / 4000)), (b * (i + 1) / 4000, f(b * (i + 1) / 4000))) for i in range(4000))
    else:
        r = fn(trig(given(q, "r = ", "?")), "θ")
        pts = [(r(t) * math.cos(t), r(t) * math.sin(t)) for t in (2 * math.pi * i / 3000 for i in range(3001))]
        truth = abs(sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(pts, pts[1:]))) / 2                     # the area of the polygon
    return where(lambda o: close(number(o), truth, 1e-4))(q)


@solver("bi_arc_length")
def _(q, d):
    if d == "easy":
        f, a, b = re.search(r"y = (.*) from x = (\S+) to x = (\S+)\?", q.p).groups()
        f, a, b = fn(trig(f)), N(a), N(b)
        n = 3000
        truth = sum(math.dist((x, f(x)), (x + (b - a) / n, f(x + (b - a) / n))) for x in (a + (b - a) * i / n for i in range(n)))
        num_ = lambda o: quad(fn(trig(re.search(r"of (.*) dx", o).group(1))), a, b)
        return where(lambda o: close(num_(o), truth, 1e-4))(q)
    if d == "medium":
        f, a, b = re.search(r"y = (.*) from x = (\S+) to x = (\S+)\?", q.p).groups()
        f, a, b, n = fn(f), N(a), N(b), 4000
        return equal(sum(math.dist((x, f(x)), (x + (b - a) / n, f(x + (b - a) / n))) for x in (a + (b - a) * i / n for i in range(n))), 1e-3)(q)
    x, y, b = re.search(r"x = (.*?)(?: and|,) y = (.*?) for 0 ≤ t ≤ (\S+?)\. What", q.p).groups()
    x, y, b, n = fn(trig(x), "t"), fn(trig(y), "t"), N(b), 2000
    return equal(sum(math.dist((x(b * i / n), y(b * i / n)), (x(b * (i + 1) / n), y(b * (i + 1) / n))) for i in range(n)), 1e-3)(q)


def partial(term, n0, n1):
    return math.fsum(term(n) for n in range(n0, n1 + 1))


@solver("se_geometric")
def _(q, d):
    if d == "easy":
        a, r = q.need(r"first term # and common ratio #\?")
        return equal(partial(lambda n: a * r ** n, 0, 200))(q)
    if d == "medium":
        t = fn(given(q, "∑ ", ", taken"), "n")
        return equal(partial(t, 1, 200))(q)
    if "For what value" in q.p:
        k, S = q.need(r"\(x/#\) .*sum #\?")
        return where(lambda o: abs(N(o) / k) < 1 and close(partial(lambda n: (N(o) / k) ** n, 0, 400), S))(q)
    r = N(re.search(rf"each term is ({NUM}) times", q.p).group(1))
    a = N(re.search(r"the sum (\S+)", q.p).group(1))
    return equal(partial(lambda n: a * r ** n, 0, 300))(q)


TERM = re.compile(r"∑ (.*)")


def behavior(series):
    """'absolutely', 'conditionally' or 'diverges', from the sizes of the terms: how fast blocks
    of them shrink, and whether the terms go to 0 and change sign."""
    f = fn(trig(TERM.fullmatch(series).group(1)), "n")
    size = lambda n: abs(f(n))
    try:
        a, b = size(80.0), size(160.0)
    except (OverflowError, ValueError):
        a, b = size(20.0), size(40.0)
    if b >= a * 0.999:
        return "diverges"
    exact = math.log(size(160.0) / size(80.0)) / math.log(0.5) if size(160.0) > 0 else 9          # like 1/n^p
    if exact > 1.02:
        return "absolutely"
    alternating = f(6.0) * f(7.0) < 0
    return "conditionally" if alternating else "diverges"


@solver("se_tests")
def _(q, d):
    want = re.search(r"Which series (.*)\?", q.p).group(1)
    ok = {"converges": ("absolutely", "conditionally"), "diverges": ("diverges",), "converges conditionally": ("conditionally",), "converges absolutely": ("absolutely",)}[want]
    return where(lambda o: behavior(o) in ok)(q)


@solver("se_nth_term")
def _(q, d):
    how = behavior("∑ " + given(q, "nth term is ", ", for"))
    if d == "easy":
        assert how == "diverges"
        return where(lambda o: o == "It diverges, because its terms do not approach 0")(q)
    if d == "medium":
        return where(lambda o: o == ("It diverges, because p ≤ 1" if how == "diverges" else "It converges, because p > 1"))(q)
    return where(lambda o: o == ("It diverges" if how == "diverges" else f"It converges {how}"))(q)


def coefficient(f, n, r=0.4, m=64):
    """The coefficient of xⁿ of a power series, from its values on a circle."""
    import cmath
    return sum(f(r * cmath.exp(2j * math.pi * k / m)) * cmath.exp(-2j * math.pi * k * n / m) for k in range(m)).real / m / r ** n


@solver("se_taylor")
def _(q, d):
    import cmath
    if d == "easy":
        n = int(ev("x" + re.search(r"coefficient of x(\S)", q.p).group(1), x=10.0) and round(math.log10(ev("x" + re.search(r"coefficient of x(\S)", q.p).group(1), x=10.0))))
        ds = [N(c) for c in q.cells[0]]
        poly = lambda x: sum(c * x ** i / math.factorial(i) for i, c in enumerate(ds))        # a function with these derivatives
        return equal(coefficient(poly, n))(q)
    p = re.search(r"coefficient of x(\S)", q.p).group(1)
    n = round(math.log10(ev("x" + p, x=10.0)))
    body = given(q, "series for ", "?")
    k = ev(re.search(r"\((.*)\)", body).group(1), x=1.0)
    f = {"e": cmath.exp, "s": cmath.sin, "c": cmath.cos}[body[0]]
    return equal(coefficient(lambda z: f(k * z), n), 1e-4)(q)


def converges_at(term, x):
    """Whether ∑ term(n, x) converges, from the ratio of far terms and, at the edge, from their size."""
    a, b = abs(term(40, x)), abs(term(41, x))
    if a == 0:
        return True
    if b / a > 1.0005 or b / a < 0.94:
        return b < a
    kind = behavior_of(lambda n: term(n, x))
    return kind != "diverges"


def behavior_of(f):
    size = lambda n: abs(f(n))
    p = math.log(size(80) / size(40)) / math.log(0.5)
    if p <= 0.001:
        return "diverges"
    if p > 1.02:
        return "absolutely"
    return "conditionally" if f(6) * f(7) < 0 else "diverges"


@solver("se_radius")
def _(q, d):
    body = given(q, "power series ∑ ", ", n ≥ 1?" if d == "hard" else "?").replace("n!·xⁿ", "n!xⁿ")
    e = trig(body)
    t = lambda n, x: ev(e, n=n, x=x)
    if d == "hard":
        def right(o):
            lo, hi = nums(o)[0], nums(o)[-1]
            ends = segment(o)
            return all(converges_at(t, x) == ends(x) for x in (lo - 1.5, lo, (lo + hi) / 2 + 0.3, hi, hi + 1.5))
        return where(right)(q)
    if d == "easy":
        c = -N(re.search(r"\(x ([+−] \d+)\)", body).group(1).replace(" ", "").replace("+", "0+"))
        return where(lambda o: N(o) > 0 and converges_at(t, c + N(o) * 0.9) and not converges_at(t, c + N(o) * 1.1))(q)

    def fits(o):
        R = val(o)
        if R == math.inf:
            return abs(t(150, 5.0) / t(149, 5.0)) < 0.6 * abs(t(76, 5.0) / t(75, 5.0))              # the ratio itself keeps shrinking
        if R == 0:
            return t(149, 0.05) != 0 and abs(t(150, 0.05) / t(149, 0.05)) > 1.8 * abs(t(76, 0.05) / t(75, 0.05))        # the ratio itself keeps growing
        return abs(t(61, R * 0.9)) < abs(t(60, R * 0.9)) and abs(t(61, R * 1.1)) > abs(t(60, R * 1.1))
    return where(fits)(q)


@solver("se_error")
def _(q, d):
    if d == "hard":
        n, M = q.need(r"degree-# Taylor")[0], N(re.search(r"≤ (\S+) for all x", q.p).group(1))
        x = N(re.search(r"approximate f\((\S+)\)", q.p).group(1))
        return equal(M * x ** (n + 1) / math.gamma(n + 2), 1e-7)(q)
    e = given(q, "The series ∑ ", " (n ≥").replace("(−1)ⁿ⁺¹·", "").replace("(−1)ⁿ·", "").replace("(−1)ⁿ/", "1/")
    n = q.need(r"first # terms")[0] if d == "easy" else q.need(r"n = # term")[0]
    return where(lambda o: abs(N(o) - ev(e, n=n + 1)) < 1e-9)(q)


@solver("se_identify")
def _(q, d):
    """A series cut off after the terms shown is far closer to its own function than to another."""
    cut = lambda s: s.replace(" + …", "").replace(" − …", "")
    x = 0.02
    if d == "easy":
        here = ev(cut(given(q, "Maclaurin series ", "?")), x=x)
        off = {o: abs(ev(trig(o), x=x) - here) for o in q.o}
    else:
        here = ev(trig(given(q, "series for ", "?")), x=x)
        off = {o: abs(ev(cut(o), x=x) - here) for o in q.o}
    best = min(off.values())
    return [o for o, e in off.items() if e < 4 * best]


class KeysWorkedOutAgain(unittest.TestCase):
    def setUp(self):
        util.set_option_count(4)

    def test_every_family_at_every_tier(self):
        checked = collections.Counter()
        for name, family in FAMILIES.items():
            for tier in TIERS[name]:
                if name in READ_ONLY or f"{name}:{tier}" in READ_ONLY:
                    continue
                for i in range(DRAWS):
                    body = family(random.Random(f"{name}/{tier}/{i}"), tier)
                    q = Q(body)
                    self.assertEqual(len(set(q.o)), 4, f"{name} {tier}: {q.p} {q.o}")
                    self.assertEqual(SOLVE[name](q, tier), [q.key], f"{name} {tier}\n{q.p}\noptions {q.o}")
                    checked[name] += 1
        self.assertGreaterEqual(len(checked), 60)

    def test_no_generic_notes(self):
        """Every wrong option has a note of its own; none is a filler."""
        for name, family in FAMILIES.items():
            for tier in TIERS[name]:
                for i in range(15):
                    body = family(random.Random(f"notes/{name}/{tier}/{i}"), tier)
                    notes = [c["rationale"] for c in body["choices"] if c["id"] != body["correct_choice"]] if "rationale" in body["choices"][0] else list(body["distractor_rationales"].values())
                    for note in notes:
                        self.assertNotRegex(note, "small arithmetic slip|not what the calculation gives|Recheck the arithmetic", f"{name} {tier}: {body['prompt']}")


if __name__ == "__main__":
    unittest.main()
