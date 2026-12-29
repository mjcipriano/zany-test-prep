"""Answers of the SAT suite's computed math types, worked out from the question alone.

``SOLVE[family]`` reads the prompt (and the table or figure) of a question and gives its answer:
a number, or a test that is true of the right option and false of the others. Nothing here uses
the generators. ``test_suite_math_keys.py`` compares the answers with the keys. The families that
``tools/audit/solvers.py`` already solves at every tier are not repeated here.
"""
from __future__ import annotations

import functools
import itertools
import math
import re
import statistics
from fractions import Fraction as F

SOLVE = {}


def solves(*names):
    def deco(fn):
        for n in names:
            SOLVE[n] = fn
        return fn
    return deco


# ------------------------------------------------------------------ reading text
_SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")
_NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")
_TOKEN = re.compile(r"\d+(?:\.\d+)?|sqrt|abs|pi|[a-zA-Zθ]|\*\*|[-+*/()]|\s+")


def plain(t):
    t = t.replace("−", "-").replace("–", "-").replace("×", "*").replace("·", "*").replace("÷", "/").replace("π", "pi")
    t = re.sub(r"(?<=\d),(?=\d{3})", "", t).replace("$", "").replace("%", "").replace("½", "(1/2)")
    t = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹]+", lambda m: "**" + m.group().translate(_SUP), t)
    t = re.sub(r"√(\d+)", r"sqrt(\1)", t).replace("√(", "sqrt(").replace("^", "**")
    while "|" in t:
        t = t.replace("|", " abs(", 1).replace("|", ")", 1)
    return t


@functools.lru_cache(maxsize=20000)
def _code(text):
    out, end = [], False
    s = plain(text)
    at = 0
    while at < len(s):
        m = _TOKEN.match(s, at)
        if not m:
            raise ValueError(f"cannot read {text!r} at {s[at:]!r}")
        at = m.end()
        t = m.group()
        if t.isspace():
            continue
        value = t[0].isalnum() or t == "θ"
        if end and (value or t == "("):
            out.append("*")
        if value and t not in ("sqrt", "abs", "pi") and not t[0].isdigit():
            t = f"v[{t!r}]"
        elif t[0].isdigit() and "." not in t:
            t = f"F({t})"
        elif t[0].isdigit():
            t = f"F('{t}')"
        end = (value and t not in ("sqrt", "abs")) or t == ")"
        out.append(t)
    return compile("".join(out), text, "eval")


def ev(text, **v):
    """The value of an expression as printed: '3x² − 4(x + 1)', '√3/2', '2(5)^3', '12π'."""
    return eval(_code(text), {"v": v, "F": F, "sqrt": math.sqrt, "abs": abs, "pi": math.pi})  # noqa: S307 (only the tokens above)


def ns(text):
    """The unsigned numbers of a text, in order."""
    return [F(m.replace(",", "").rstrip(".")) for m in _NUM.findall(text)]


def pts(text):
    return [tuple(F(c.replace("−", "-")) for c in m) for m in re.findall(r"\(([−-]?[\d./]+), ([−-]?[\d./]+)\)", text)]


def signed(text):
    return [F(m.replace("−", "-")) for m in re.findall(r"(?<![\d)])[−-]?\d+(?:\.\d+)?", text)]


def eqs(text):
    """The pairs of sides of the equations in a text of one equation a line, or joined by 'and'."""
    return [tuple(s.strip() for s in e.split("=")) for e in re.findall(r"[^\n=]*=[^\n=]*", text)]


def same(f, g, names="x", pts_=(F(-3), F(-1), F(2), F(5), F(7, 2))):
    """Whether two expressions agree at many values of their letters."""
    for combo in itertools.islice(itertools.product(pts_, repeat=len(names)), 60):
        v = dict(zip(names, combo))
        try:
            if abs(float(ev(f, **v)) - float(ev(g, **v))) > 1e-7 * max(1, abs(float(ev(f, **v)))):
                return False
        except ZeroDivisionError:
            continue
    return True


def rhs(option):
    return option.split("=", 1)[1]


def linsolve(e1, e2, a="x", b="y"):
    """The solution of two linear equations given as strings 'left = right'."""
    def co(e):
        l, r = e.split("=")
        f = lambda x, y: ev(l, **{a: F(x), b: F(y)}) - ev(r, **{a: F(x), b: F(y)})
        c = f(0, 0)
        return f(1, 0) - c, f(0, 1) - c, -c
    (p, q, r), (s, t, u) = co(e1), co(e2)
    det = p * t - q * s
    return ((r * t - q * u) / det, (p * u - r * s) / det) if det else (det, (p, q, r), (s, t, u))


def solve1(left, right, var="x"):
    """The solution of an equation linear in ``var``."""
    f = lambda x: ev(left, **{var: F(x)}) - ev(right, **{var: F(x)})
    c, m = f(0), f(1) - f(0)
    return -c / m


def table(q):
    return q["stimulus"]["table"]["rows"]


def number(c):
    return F(str(c).replace("−", "-"))


def interval(q):
    """The integers from −300 to 300 for which an inequality of one letter holds."""
    parts = re.split(r"([≤≥<>])", q)
    test = {"≤": lambda a, b: a <= b, "≥": lambda a, b: a >= b, "<": lambda a, b: a < b, ">": lambda a, b: a > b}
    sides, signs = parts[::2], parts[1::2]
    return [x for x in range(-300, 301) if all(test[s](ev(l, x=F(x)), ev(r, x=F(x))) for l, s, r in zip(sides, signs, sides[1:]))]


# ------------------------------------------------------------------ algebra
@solves("le_intercepts")
def _(q, p):
    if "passes through" in p or "contains" in p:
        (a, b), (c, d) = pts(p)[:2]
        m = (d - b) / (c - a)
        return b - m * a if "y-intercept" in p else a - b / m
    e = re.search(r"line (.+?) is graphed|y = (.+?)(?: in the| is graphed| crosses)", p)
    line = e.group(1) or "y = " + e.group(2)
    l, r = line.split("=")
    if "y-intercept" in p or "y-axis" in p or "y-value" in p:
        f = lambda y: ev(l, x=F(0), y=F(y)) - ev(r, x=F(0), y=F(y))
    else:
        f = lambda x: ev(l, x=F(x), y=F(0)) - ev(r, x=F(x), y=F(0))
    return -f(0) / (f(1) - f(0))


@solves("le_line_equation", "le_table_equation")
def _(q, p):
    points = [tuple(map(number, r)) for r in table(q)] if q.get("stimulus") else pts(p)
    if "slope" in p:
        m = signed(p)[0]
        x, y = points[0]
        points = [(x, y), (x + 1, y + m)]
    return lambda o: all(ev(rhs(o), x=x) == y for x, y in points)


@solves("le_parallel_perp")
def _(q, p):
    line = re.search(r"to the (?:line|graph of) (.+?)(?:\. What| in the)", p).group(1)
    l, r = line.split("=")
    f = lambda x, y: ev(l, x=F(x), y=F(y)) - ev(r, x=F(x), y=F(y))
    m = -(f(1, 0) - f(0, 0)) / (f(0, 1) - f(0, 0))
    return m if "parallel" in p else -1 / m


@solves("le_point_on_line")
def _(q, p):
    line = re.search(r"(?:graph of|equation) (.+?)(?: in the xy-plane|\?)", p).group(1)
    l, r = line.split("=")
    on = lambda x, y: ev(l, x=x, y=y) == ev(r, x=x, y=y)
    if "value of k" in p:
        spot = re.search(r"\((.+?), (.+?)\)", p)
        x, y = spot.groups()
        f = (lambda k: ev(l, x=F(k), y=ev(y)) - ev(r, x=F(k), y=ev(y))) if x == "k" else (lambda k: ev(l, x=ev(x), y=F(k)) - ev(r, x=ev(x), y=F(k)))
        return -f(0) / (f(1) - f(0))
    return lambda o: on(*pts(o)[0]) != ("NOT" in p)


@solves("le_model_equation")
def _(q, p):
    n = ns(p)
    if "After" in p or "For" in p.split(". ")[1][:4]:
        t1, h1, t2, h2 = n[:4]
        return lambda o: ev(rhs(o), t=t1, n=t1) == h1 and ev(rhs(o), t=t2, n=t2) == h2
    if any(w in p for w in ("drains", "lays", "is spent", "walks toward")):
        return lambda o: all(ev(rhs(o), t=F(t)) == n[0] - n[1] * t for t in (0, 1, 3, 10))
    fee, rate = n[:2]
    return lambda o: all(ev(rhs(o), t=F(t)) == fee + rate * t for t in (0, 1, 3, 10))


@solves("le_interpret")
def _(q, p):
    model = re.search(r"([A-Z]) = (.+?)\. Which", p).group(2)
    asked = re.search(r"number ([\d.]+) in", p).group(1)
    var = re.search(r"[a-z]", model).group()
    slope = abs(ev(model, **{var: F(1)}) - ev(model, **{var: F(0)}))
    first = ev(model, **{var: F(0)})
    if F(asked) == slope:
        return lambda o: bool(re.search(r"\bper\b|one jar|hourly|each hour|one coffee", o))
    assert F(asked) == first
    return lambda o: bool(re.search(r"fixed|base charge|empty crate|flat|no mass|before|tank was full|total length of the trip", o))


@solves("le_rate_word")
def _(q, p):
    t1, v1, t2, v2 = ns(p)[:4]
    rate = (v2 - v1) / (t2 - t1)
    return rate if "What is the rate" in p else v1 - rate * t1


@solves("le_expression_value")
def _(q, p):
    eq, target = re.match(r"If (.+?), what is the value of (.+?)\?", p).groups()
    return ev(target, x=solve1(*eq.split("=")))


# inequalities
@solves("li_extreme_integer", "li_gridin", "li_compound")
def _(q, p):
    if "NOT a solution" in p:
        a, b = re.search(r"inequality (.+?) or (.+?)\?", p).groups()
        bad = set(range(-40, 41)) - set(interval(a)) - set(interval(b))
        return lambda o: ev(o) in bad
    if "describes all values" in p:
        ok = interval(re.search(r"satisfy (.+?)\?", p).group(1))
        probe = [F(k, 2) for k in range(-60, 61)]
        true = lambda t: [x for x in probe if _holds(t, x)]
        return lambda o: true(o) == true(re.search(r"satisfy (.+?)\?", p).group(1)) and ok
    e = re.search(r"(?:satisfy|satisfies|for which|If) (.+?)(?:\?|, what)", p).group(1)
    got = interval(e)
    return len(got) if "How many" in p else max(got) if "greatest" in p else min(got)


def _holds(chain, x, **v):
    parts = re.split(r"([≤≥<>])", chain)
    test = {"≤": lambda a, b: a <= b, "≥": lambda a, b: a >= b, "<": lambda a, b: a < b, ">": lambda a, b: a > b}
    return all(test[s](ev(l, x=x, **v), ev(r, x=x, **v)) for l, s, r in zip(parts[::2], parts[1::2], parts[2::2]))


@solves("li_must_be_true")
def _(q, p):
    given = re.search(r"If (.+?),", p).group(1)
    probe = [F(k, 10) for k in range(-300, 301)]
    ok = [x for x in probe if _holds(given, x)]
    return lambda o: all(_holds(o, x) for x in ok)


@solves("li_ordered_pair")
def _(q, p):
    lines = re.findall(r"y [≤≥<>] [^\n?]+", p)
    return lambda o: all(_holds(l, pts(o)[0][0], y=pts(o)[0][1]) for l in lines)


@solves("li_model")
def _(q, p):
    n = ns(p)
    if "truck" in p:
        most, first, each = n[:3]
        return lambda o: all(_holds2(o, c=F(k)) == (first + each * k <= most) for k in range(60))
    if "muffin" in p:
        a, b, minutes, count = n[:4]
        def ok(o):
            one, two = o.split(";")
            return all((_holds2(one, m=F(i), s=F(j)) and _holds2(two, m=F(i), s=F(j))) == (a * i + b * j <= minutes and i + j >= count) for i in range(40) for j in range(40))
        return ok
    money, fee, each = n[:3]
    return lambda o: all(_holds2(o, n=F(k)) == (fee + each * k <= money) for k in range(80))


def _holds2(t, **v):
    l, s, r = re.split(r"([≤≥<>])", t)
    a, b = ev(l, **v), ev(r, **v)
    return {"≤": a <= b, "≥": a >= b, "<": a < b, ">": a > b}[s]


@solves("li_word_max")
def _(q, p):
    n = ns(p)
    if "as many" in p:
        return n[0] // n[1]
    if "rental" in p:
        return (n[2] - n[0]) // n[1]
    price, cost, setup, goal = n
    return next(k for k in range(10000) if (price - cost) * k - setup >= goal)


@solves("li_interpret")
def _(q, p):
    model = re.search(r"inequality (.+?)(?: models|,)", p).group(1)
    var = re.search(r"[a-z]", model).group()
    if "variable" in p:
        return lambda o: o in ("the number of guests", "the number of miles", "the number of attendees")
    if "interpretation of the number" in p:
        return lambda o: "regardless" in o
    return max(k for k in range(2000) if _holds2(model, **{var: F(k)}))


# systems
@solves("sys_solve", "sys_gridin")
def _(q, p):
    e = re.findall(r"[^\n=.]*?\d*[xy][^\n=]*= [−-]?\d+", p.replace("The system of equations ", "").replace(" and ", "\n"))
    x, y = linsolve(*e[:2])
    want = re.search(r"value of (\S+(?: [+−] \S+)?)(?=\?| for the)", p).group(1)
    return ev(want, x=x, y=y)


@solves("sys_intersection_point", "sys_substitution")
def _(q, p):
    e = p.split("\n")[:2] if "\n" in p else re.search(r"(?:graphs of|lines) (.+?) and (.+?) intersect", p).groups()
    x, y = linsolve(*e)
    if "What is the value of x" in p or "x-coordinate" in p:
        return x
    if "What is the value of y" in p or "y-coordinate" in p:
        return y
    return lambda o: pts(o)[0] == (x, y)


@solves("sys_word")
def _(q, p):
    n = ns(p)
    if "larger number" in p:
        return (n[0] + n[1]) / 2
    if "theater" in p:
        count, adult, child, money = n
        return (money - child * count) / (adult - child)
    count, small, large, weight = n
    return (weight - small * count) / (large - small)


@solves("sys_which_system")
def _(q, p):
    n = ns(p)
    if "shop" in p:
        count, a, b, money = n[:4]
        u, w = "p", "h"
    else:
        count, a, b, money = n[:4]
        u, w = "f", "c"
    x = (money - b * count) / (a - b)
    good = {u: x, w: count - x}
    def ok(o):
        def holds(v):
            return all(ev(e.split("=")[0], **v) == ev(e.split("=")[1], **v) for e in o.split(";"))
        return holds(good) and not holds({u: x + 1, w: count - x}) and not holds({u: count - x, w: x} if x != count - x else {u: x, w: x + 1})
    return ok


@solves("sys_solution_count", "sys_dependent")
def _(q, p):
    if "Which of the following equations" in p:
        base, want = re.search(r"together with (.+?), forms a system that has (.+?)\?", p).groups()
        return lambda o: _count(base, o) == want
    e = p.split("\n")[:2]
    if "How many solutions" in p:
        return lambda o: o == _count(*e)
    (a, b), (c, d) = (e[0].split("="), e[1].split("="))
    f = lambda t, x, y, **v: ev(t, x=F(x), y=F(y), **v)
    ax, by, c1 = f(a, 1, 0), f(a, 0, 1), ev(b)
    c2 = ev(d)
    if "p + q" in p:
        k = c2 / c1
        return k * (ax + by)
    letter = "k" if "ky" in e[1] else "p"
    kx = f(c, 1, 0, **{letter: F(0)})
    k = kx / ax
    assert ("infinitely" in p) == (c2 == k * c1)
    return k * by


def _count(e1, e2):
    got = linsolve(e1, e2)
    if len(got) == 2:
        return "exactly one solution"
    _, (p, q_, r), (s, t, u) = got
    return "infinitely many solutions" if p * u == r * s and q_ * u == r * t else "no solution"


@solves("sys_rate_word")
def _(q, p):
    n = ns(p)
    if "two jobs" in p:
        return (n[0] + n[1]) / 2
    if "food truck" in p:
        drink, meal, count, money = n
        return meal * (money - drink * count) / (meal - drink)
    jog, cycle, miles, hours = n
    return cycle * (miles - jog * hours) / (cycle - jog)


# functions
def _defs(p):
    found = re.findall(r"\b([fg])\(x\) = ([^.,?]+?)(?=\.|,|\?| and |$| in the)", p)
    return dict(reversed(found))                                  # the first definition of a letter counts


@solves("fn_solve_input", "fn_gridin", "fn_evaluate")
def _(q, p):
    rule = _defs(p)["f"].strip()
    at = re.search(r"f\(([−-]?\d+)\)\??", p)
    if at:
        return ev(rule, x=ev(at.group(1)))
    want = ev(re.findall(r"f\(x\) = ([−-]?\d+)(?![\dx(])", p)[-1]) if "zero" not in p else F(0)
    roots = [x for x in range(-60, 61) if ev(rule, x=F(x)) == want]
    return max(roots) if roots else solve1(rule, str(want))


@solves("fn_table")
def _(q, p):
    rows = [tuple(map(number, r)) for r in table(q)]
    if "Which equation" in p:
        return lambda o: all(ev(rhs(o), x=x) == y for x, y in rows)
    back = re.search(r"f\(x\) = ([−-]?\d+)", p)
    if back:
        return next(x for x, y in rows if y == ev(back.group(1)))
    at = ev(re.search(r"f\(([−-]?\d+)\)", p).group(1))
    if "linear" not in p:
        return dict(rows)[at]
    (a, b), (c, d) = rows[:2]
    return b + (d - b) / (c - a) * (at - a)


@solves("fn_interpret")
def _(q, p):
    if "best interpretation of" in p:
        return lambda o: bool(re.search(r"when the valve opens|before any posters|at first|starting cost|when it was planted|at the start", o))
    return lambda o: bool(re.search(r"each (minute|week)|per poster|each additional", o)) and "total" not in o


@solves("fn_graph_point")
def _(q, p):
    if "points lies on" in p:
        rule = re.search(r"y = (.+?) in the", p).group(1)
        return lambda o: ev(rule, x=pts(o)[0][0]) == pts(o)[0][1]
    if "constant k" in p:
        rule = re.search(r"f\(x\) = (.+?) in the", p).group(1)
        x, y = pts(p)[0]
        return y - ev(rule, x=x, k=F(0))
    f0, f1, f2 = (ev(v) for v in re.findall(r"f\([012]\) = ([−-]?\d+)", p))
    a = (f2 - 2 * f1 + f0) / 2
    return a if "value of a" in p else f1 - f0 - a


# quadratics and polynomials
def _roots(rule, lo=-60, hi=60, dens=(1, 2, 3, 4, 5, 6)):
    return sorted({F(n, d) for d in dens for n in range(lo * d, hi * d + 1) if ev(rule, x=F(n, d)) == 0})


@solves("q_roots", "q_gridin", "q_square_root")
def _(q, p):
    e = re.search(r"(?:.*equation |solutions to |If |solution to )([^=]*=[^,?]*?)(?=\?|,| and )", p).group(1)
    l, r = e.split("=")
    r = r.replace(" has", "")
    got = _roots(f"{l} − ({r})", -70, 70)
    if "x > 0" in p or "positive solution" in p:
        got = [x for x in got if x > 0]
    if "sum" in p:
        return sum(got) if len(got) > 1 else 2 * got[0]
    if "product" in p:
        return got[0] * got[-1]
    return min(got) if "lesser" in p else max(got)


@solves("q_vertex", "q_complete_square")
def _(q, p):
    if "equivalent" in p:
        e = re.search(r"equivalent to (.+?)\?", p).group(1)
        return lambda o: same(e, o)
    rule = re.search(r"(?:f\(x\)|y) = (.+?)(?:\. |, | in the)", p).group(1)
    f = lambda x: ev(rule, x=F(x))
    a = (f(1) + f(-1) - 2 * f(0)) / 2
    h = -(f(1) - f(-1)) / 2 / (2 * a)
    return h if re.search(r"x-coordinate|what value of x", p) else f(h)


@solves("q_equivalent_form")
def _(q, p):
    if "equivalent" in p:
        e = re.search(r"equivalent to (.+?)\?", p).group(1)
        return lambda o: same(e, o)
    r = [ev(v) for v in re.findall(r"x = ([−-]?\d+)", p)]
    return lambda o: all(ev(o.split("=")[0], x=v) == 0 for v in r)


@solves("q_word")
def _(q, p):
    n = ns(p)
    if "length of a rectangle" in p:
        return next(w for w in range(1, 400) if w * (w + n[0]) == n[1])
    if "consecutive" in p and "product" in p:
        return next(k for k in range(1, 400) if k * (k + 1) == n[0]) + 1
    if "squares" in p or "n²" in p:
        total = max(n)
        return next(k for k in range(1, 400) if k * k + (k + 1) ** 2 == total)
    L, W, area = n
    return next(F(x, 2) for x in range(1, 40) if (L + x) * (W + x) == area)


@solves("q_intercepts")
def _(q, p):
    if "axis of symmetry" in p:
        a, b = (ev(v) for v in re.findall(r"x = ([−-]?\d+)", p))
        return lambda o: o.startswith("x") and ev(rhs(o)) == (a + b) / 2
    rule = re.search(r"y = (.+?) (?:in the|have)", p).group(1)
    f = lambda x: ev(rule, x=F(x))
    if "c)" in p:
        return f(0)
    a = (f(1) + f(-1) - 2 * f(0)) / 2
    b = (f(1) - f(-1)) / 2
    h = -b / (2 * a)
    if "How many" in p:
        d = b * b - 4 * a * f(0)
        return 0 if d < 0 else 1 if d == 0 else 2
    return f(h) if "vertex" in p else -b / a


@solves("poly_expand", "poly_product_coeff")
def _(q, p):
    if "equivalent" in p:
        e = re.search(r"equivalent to (.+?)\?", p).group(1)
        return lambda o: same(e, o)
    e = re.search(r"(?:expansion of|If|When) (.+?)(?:, what| is )", p).group(1)
    f = [ev(e, x=F(k)) for k in range(-2, 3)]                       # up to degree 3: finite differences
    c0 = f[2]
    c3 = (f[4] - 2 * f[3] + 2 * f[1] - f[0]) / 12
    c2 = (f[3] + f[1] - 2 * f[2]) / 2
    c1 = (f[3] - f[1]) / 2 - c3
    return c0 if "constant term" in p else c2 if "of x²" in p else c1


@solves("poly_factor")
def _(q, p):
    if "completely factored" in p:
        e = re.search(r"form of (.+?)\?", p).group(1)
        def ok(o):
            g, a, b = re.match(r"(\d*x?)\((\d*)x [+−] (\d+)\)", o).groups()
            return same(e, o) and "x" in g and math.gcd(int(a or 1), int(b)) == 1
        return ok
    e = re.search(r"factor of (.+?)\?", p).group(1)
    def zero(o):
        if "x²" in o or o.endswith("²"):
            return False
        root = solve1(o, "0")
        return ev(e, x=root) == 0
    return zero


@solves("poly_evaluate")
def _(q, p):
    if "as a factor" in p:
        rule = re.search(r"p\(x\) = (.+?), where", p).group(1)
        root = solve1(re.search(r"has \((.+?)\) as", p).group(1), "0")
        return -ev(rule, x=root, k=F(0))
    m = re.search(r"value of (.+?) when x = ([−-]?\d+)", p) 
    if m:
        return ev(m.group(1), x=ev(m.group(2)))
    x, e = re.search(r"If x = ([−-]?\d+), what is the value of (.+?)\?", p).groups()
    return ev(e, x=ev(x))


@solves("poly_divide")
def _(q, p):
    if "remainder" in p:
        e, by = re.search(r"when (.+?) is divided by (.+?)\?", p).groups()
        return ev(e, x=solve1(by, "0"))
    e, by = re.search(r"\((.+?)\) ÷ (.+?)(?: for|\?)", p).groups()
    return lambda o: same(f"({e})/({by})", o, pts_=(F(11), F(13, 2), F(-17), F(23)))


@solves("poly_zeros")
def _(q, p):
    rule = re.search(r"f\(x\) = (.+?)(?:\?| have|\. How)", p).group(1)
    if "x² +" in rule:
        got = _roots(rule.split("(x² ")[0], dens=(1, 2, 3, 4, 5))
        return lambda o: o.startswith(f"{len(got)} real") and F(re.search(r"sum (.+)$", o).group(1).replace("−", "-")) == sum(got)
    got = _roots(rule, -12, 12, (1,))
    if "What are the zeros" in p:
        return lambda o: "only" not in o and sorted(ev(v) for v in re.findall(r"x = ([−-]?\d+)", o)) == got
    return len(got) if "distinct" in p else sum(got)


# ------------------------------------------------------------------ exponents and radicals
@solves("ex_solve_exponential", "ex_gridin")
def _(q, p):
    if "k√" in p:
        n, r = re.search(r"√(\d+) = k√(\d+)", p).groups()
        return math.sqrt(int(n)) / math.sqrt(int(r))
    if "^x" not in p and "x" not in p.split("?")[0].replace("What is the value of", ""):
        return float(ev(re.search(r"value of (.+?)\?", p).group(1)))
    l, r = (re.search(r"(?:If|satisfies|is|^) ?(\d+\^(?:x|\([^)]*\))) (?:=|equal to) (\d+(?:\^\d+)?)", p)).groups()
    base = float(ev(l.split("^")[0]))
    power = math.log(float(ev(r))) / math.log(base)
    e = l.split("^")[1]
    return round(float(solve1(e, repr(round(power, 9)))), 7)


@solves("ex_radical_ops", "ex_radicals")
def _(q, p):
    if "value of x" in p:
        a, c, t = re.search(r"√\(x \+ (\d+)\) ([+−] \d+) = (\d+)", p).groups()
        return (int(t) - ev(c)) ** 2 - int(a)
    e = re.search(r"(?:equal to|equivalent to|value of) (.+?)\?", p).group(1)
    want = float(ev(e))
    return lambda o: abs(float(ev(o)) - want) < 1e-9


@solves("ex_rewrite_radical")
def _(q, p):
    sample = [2.0, 3.0, 5.0]
    def val(t, x):
        for sign, n in (("∛", 3), ("∜", 4), ("⁵√", 5), ("√", 2)):
            m = re.fullmatch(rf"(\d*){sign}(x|\(x\^\d+\))", t)
            if m:
                return float(m.group(1) or 1) * float(ev(m.group(2), x=x)) ** (1 / n)
        return float(ev(t, x=x))
    e = re.search(r"equivalent to (.+?) for x", p).group(1)
    return lambda o: all(abs(val(e, x) - val(o, x)) < 1e-9 for x in sample)


@solves("ex_exp_expressions")
def _(q, p):
    if "in terms of y" in p:
        b, e = re.search(r"If (\d+)\^x = y, which of the following is equivalent to (.+?) in terms", p).groups()
        return lambda o: all(abs(float(ev(e, x=x)) - float(ev(o, y=float(b) ** x))) < 1e-6 * float(b) ** (x + 4) for x in (1, 2, 3))
    e = re.search(r"(?:equivalent to|value of|real x,) (.+?)(?:\?| for every| is equal)", p).group(1)
    if "x" not in e:
        return ev(e)
    return lambda o: all(abs(float(ev(e, x=x)) - float(ev(o, x=x))) < 1e-9 * max(1, float(ev(e, x=x))) for x in (F(1), F(2), F(4)))


@solves("ex_value", "exp_gridin")
def _(q, p):
    n = ns(p)
    start = n[0]
    if "%" in p:
        rate, years = n[1], n[2]
        got = start * (1 + (rate if re.search(r"increases|grows", p) else -rate) / 100) ** int(years)
        return got
    if "is divided by" in p:
        return start / n[1] ** int(n[2])
    by = next(v for w, v in (("doubles", F(2)), ("triples", F(3)), ("halves", F(1, 2)), ("one-third", F(1, 3)), ("one-quarter", F(1, 4))) if w in p)
    return start * by ** int(n[-1])


def _model_values(p):
    """f(t) described by a percent or a factor each period."""
    n = ns(p)
    if "%" in p:
        up = re.search(r"increases|grows|gains", p)
        return lambda t: float(n[0]) * (1 + (1 if up else -1) * float(n[1]) / 100) ** t
    by = next(v for w, v in (("doubles", 2), ("triples", 3), ("quadruples", 4)) if w in p)
    every = float(n[1]) if len(n) > 1 else 1
    return lambda t: float(n[0]) * by ** (t / every)


@solves("ex_model")
def _(q, p):
    f = _model_values(p)
    return lambda o: all(abs(float(ev(re.sub(r"^[PV]\(t\) = ", "", o), t=t)) - f(t)) < 1e-6 * f(t) for t in (1.0, 2.0, 5.0))


@solves("ex_compound")
def _(q, p):
    n = ns(p)
    P, r = n[0], n[1] / 100
    per = {"semiannually": 2, "quarterly": 4, "monthly": 12}
    k = next((v for w, v in per.items() if w in p), 1)
    years = n[2]
    got = P * (1 + r / k) ** int(k * years)
    return got if "What is the balance" in p else lambda o: abs(float(ev(o)) - float(got)) < 1e-6 * float(got)


@solves("ex_interpret")
def _(q, p):
    a, b = re.search(r"f\(t\) = ([\d,]+)\(([\d.]+)\)\^t", p).groups()
    if "initial value" in p:
        return F(a.replace(",", ""))
    if "what percent" in p:
        return abs(F(b) - 1) * 100
    return lambda o: "times what it was" in o


@solves("ex_periods")
def _(q, p):
    if q.get("stimulus"):
        y = [number(r[1]) for r in table(q)]
        d = {y[i + 1] - y[i] for i in range(3)}
        r = {y[i + 1] / y[i] for i in range(3)}
        want = f"each output is {next(iter(d))} more than" if len(d) == 1 else f"each output is {next(iter(r))} times"
        kind = "f is linear" if len(d) == 1 else "f is exponential"
        return lambda o: o.startswith(kind) and want in o
    n = ns(p)
    if "half-life" in p:
        half, _again, grams, time = n
        return grams / 2 ** int(time / half)
    start, by, goal = n
    k = 0
    while start < goal:
        start, k = start * by, k + 1
    return k


@solves("ex_identify_type")
def _(q, p):
    if "functions models" in p:
        def kind(o):
            m = re.fullmatch(r"f\(t\) = [\d,]+\(([\d.]+)\)\^t", o)
            return m and ("exponential growth" if F(m.group(1)) > 1 else "exponential decay")
        return lambda o: kind(o) == re.search(r"models (.+?)\?", p).group(1)
    if "takes the values" in p:
        y = [number(v) for v in re.search(r"values (.+?)\. Which", p).group(1).split(", ")]
        return lambda o: all(abs(float(ev(rhs(o), t=F(t))) - float(v)) < 1e-9 for t, v in enumerate(y))
    f = _model_values(p)
    return lambda o: o.startswith("It changes exponentially: it is multiplied by") and abs(float(ns(o)[0]) - f(1) / f(0)) < 1e-9


# ------------------------------------------------------------------ percents, ratios, rates
@solves("rp_percent_of", "rp_gridin")
def _(q, p):
    n = ns(p)
    if "jacket" in p:
        return n[0] * (100 - n[1]) * (100 - n[2]) / 10000
    if "increases from" in p:
        return (n[1] - n[0]) / n[0] * 100
    if "discount" in p:
        return n[1] / (1 - n[0] / 100)
    if "% of" in p.split("?")[0] and p.startswith("What is"):
        return n[0] * n[1] / 100
    if "are on sale" in p or "ride the bus" in p:
        return n[0] * n[1] / 100
    return n[0] / n[1] * 100


@solves("rp_percent_change")
def _(q, p):
    n = ns(p)
    if "What is the new value" in p:
        return n[0] * (100 + (n[1] if "increased" in p else -n[1])) / 100
    if "percent" in p and "%" not in p:
        return abs(n[1] - n[0]) / n[0] * 100
    pct, new = (n[0], n[1]) if p.startswith("After") else (n[1], n[0])
    return new / (1 + (pct if "increase" in p else -pct) / 100)


@solves("rp_ratio")
def _(q, p):
    if "must be added" in p:
        a, b, u, w = ns(p)
        return b * u / w - a
    u, w, n = ns(p)
    return n * u / (u + w) if "in all" in p else n * u / w


@solves("rp_units")
def _(q, p):
    n = ns(p.split("(")[0])
    if "bottles" in p:
        return n[0] * (n[1] * 60 + n[2])
    if "one second" in p:
        return ns(p)[0] * 5280 / 3600
    size = {"feet": F(12), "yards": F(36), "inches": F(1), "hours": F(3600), "minutes": F(60), "seconds": F(1), "days": F(86400), "weeks": F(604800),
            "meters": F(100), "kilometers": F(100000), "centimeters": F(1), "pounds": F(16), "ounces": F(1), "gallons": F(16), "quarts": F(4), "cups": F(1),
            "fluid ounces": F(1, 8), "liters": F(1000), "milliliters": F(1), "kilograms": F(1000), "grams": F(1)}
    m = re.search(r"How many (.+?) are (?:in|equal to) (\S+) (.+?)\?", p)
    into, amount, unit = m.groups()
    many = lambda u: next(size[k] for k in size if u in (k, k.rstrip("s"), {"feet": "foot", "inches": "inch"}.get(k, k)))
    return ev(amount) * many(unit) / many(into)


@solves("rp_tax_tip")
def _(q, p):
    n = ns(p)
    if "list price" in p:
        return n[0] * (100 - n[1]) * (100 + n[2]) / 10000
    if "before tax" in p:
        return n[1] / (1 + n[0] / 100)
    return n[0] * (100 + n[1]) / 100


@solves("rp_best_deal")
def _(q, p):
    if "lowest price" in p:
        deals = [tuple(ns(d)) for d in re.search(r"follows: (.+?)\. Which", p).group(1).split("; ")]
        best = min(deals, key=lambda d: d[1] / d[0])
        return lambda o: tuple(ns(o)) == best
    n = ns(p)
    return n[1] / n[0] if len(n) == 2 else abs(n[1] / n[0] - n[3] / n[2])


@solves("pr_direct", "pr_gridin", "pr_solve", "pr_inverse")
def _(q, p):
    if "directly proportional" in p:
        x, y, z = re.search(r"When x = (\S+), y = (\S+)\. What is the value of y when x = (\S+)\?", p).groups()
        return ev(y) / ev(x) * ev(z)
    m = re.search(r"(\S+)/(\S+) = (\S+)/(\S+), what", p) or re.search(r"makes (\S+)/(\S+) and (\S+)/(\S+) equal", p)
    if "(x" in p:
        top, bottom, r, s = re.search(r"\((.+?)\)/(\d+) = (\d+)/(\d+)", p).groups()
        return solve1(top, f"{r}*{bottom}/{s}")
    if m:
        a, b, c, d = m.groups()
        return ev(a) * ev(d) / ev(b) if c == "x" else ev(b) * ev(c) / ev(a)
    n = ns(p)
    if "speed" in p:
        return n[0] * n[1] / n[2]
    if "hours" in p and ("painters" in p or "workers" in p):
        return n[0] * n[1] / n[2]
    if "cost" in p:
        return n[1] / n[0] * n[2]
    return n[0] * n[2] / n[1]


@solves("pr_similar")
def _(q, p):
    n = ns(p)
    if "map" in p:
        return n[1] * n[2] if n[0] == 1 else None
    if "photo" in p:
        w, h, w2 = n
        return w2 * h * w2 / w
    a, b, c, big = n[:4]
    k = big / min(a, b, c)
    return max(a, b, c) * k if "longest" in p else n[4] * k


@solves("pr_recipe")
def _(q, p):
    if "acid" in p:
        v, c0, c1 = ns(p)
        return v * (c1 - c0) / (100 - c1)
    m = re.search(r"serves (\d+) people calls for (\S+) cup.*serve (\d+) ", p)
    s, c, t = m.groups()
    return ev(c) * F(t) / F(s)


@solves("pr_shadow")
def _(q, p):
    n = ns(p)
    if "pole" in p:
        return n[0] / n[1] * n[2]
    if "ramp" in p:
        return n[0] / n[1] * n[2]
    tall, away, shadow = n
    return tall * (away + shadow) / shadow


@solves("pr_fuel")
def _(q, p):
    n = ns(p)
    if "generator" in p:
        use, per, tank, time = n
        return tank - use / per * time
    return n[0] * n[1] if len(n) == 2 else n[2] / n[0] * n[1]


# ------------------------------------------------------------------ data
def _col(q, i=1):
    return [number(r[i]) for r in table(q)]


@solves("da_read")
def _(q, p):
    rows = {r[0]: number(r[1]) for r in table(q)}
    v = list(rows.values())
    if "total number" in p:
        return sum(v)
    if "greatest number" in p:
        return max(v)
    if "how many more" in p:
        return max(v) - min(v)
    named = [k for k in rows if re.search(rf"\b{k}\b", p)]
    if "combined" in p:
        return sum(rows[k] for k in named)
    if "percent" in p:
        return 100 * rows[named[0]] / sum(v)
    a, b = re.search(r" for (\w+) to .+ for (\w+)\?", p).groups()
    return rows[a] / rows[b]


@solves("da_mean_from_table")
def _(q, p):
    if "missing" in p:
        return ns(p)[-1] - sum(number(r[1]) for r in table(q) if r[1] != "?")
    v = _col(q)
    if "must it have" in p:
        return ns(p)[-1] * (len(v) + 1) - sum(v)
    mean = sum(v) / len(v)
    return max(v) - mean if "how many more" in p else mean


@solves("da_two_year")
def _(q, p):
    ch = {r[0]: (number(r[2]) - number(r[1])) for r in table(q)}
    if "percent" in p:
        ch = {r[0]: ch[r[0]] / number(r[1]) for r in table(q)}
    best = (min if "decrease" in p else max)(ch.values())
    assert list(ch.values()).count(best) == 1 and (best < 0 if "decrease" in p else best > 0), "no single largest change"
    return lambda o: ch[o] == best


@solves("da_rate_table")
def _(q, p):
    r = [tuple(map(number, row)) for row in table(q)]
    if "Which equation" in p:
        return lambda o: all(ev(rhs(o), x=x) == y for x, y in r)
    rate = r[0][1] / r[0][0]
    assert all(y == rate * x for x, y in r)
    return rate if "What is the rate" in p else rate * ns(p)[-1]


@solves("da_statement")
def _(q, p):
    rows = {r[0]: number(r[1]) for r in table(q)}
    v = sorted(rows.values())
    mean = sum(v) / len(v)
    def true(o):
        named = [k for k in re.findall(r"\b[A-Z][a-z]+\b", o) if k in rows]
        n = ns(o)
        if "than any other" in o or "greatest number" in o:
            return rows[named[0]] == v[-1] and v.count(v[-1]) == 1
        if "fewer" in o:
            return rows[named[0]] < rows[named[1]]
        if o.startswith("The total"):
            return sum(v) == n[-1]
        if "twice" in o:
            return rows[named[0]] == 2 * rows[named[1]]
        if " more " in o and "Exactly" not in o and "half" not in o:
            return rows[named[0]] - rows[named[1]] == n[0]
        if o.startswith("The mean"):
            return mean == n[-1]
        if o.startswith("Exactly"):
            return sum(x > mean for x in v) == n[0]
        if "median" in o:
            return statistics.median(v) == mean
        if "half" in o:
            return 2 * rows[named[0]] > sum(v)
        assert "range" in o, o
        return v[-1] - v[0] == n[0]
    return true


@solves("da_interval_table")
def _(q, p):
    rows = [(tuple(map(int, r[0].split("–"))), int(r[1])) for r in table(q)]
    N = sum(f for _, f in rows)
    if "at least" in p:
        cut = ns(p.split("at least")[1])[0]
        return sum(f for (lo, _), f in rows if lo >= cut)
    if "median" in p:
        allv = [i for i, (_, f) in enumerate(rows) for _ in range(f)]
        a, b = allv[(N - 1) // 2], allv[N // 2]
        assert a == b, "the median falls between two intervals"
        lo, hi = rows[a][0]
        return lambda o: o == f"{lo}–{hi}"
    name = re.search(r"interval (\d+–\d+)", p).group(1)
    return F(100 * next(f for (lo, hi), f in rows if f"{lo}–{hi}" == name), N)


@solves("da_two_series")
def _(q, p):
    rows = {r[0]: (number(r[1]), number(r[2])) for r in table(q)}
    if "total of the two parts" in p:
        return sum(rows[re.search(r"for (\w+)\?", p).group(1)])
    if "greatest amount" in p:
        best = max(a - b for a, b in rows.values())
        assert best > 0
        return lambda o: rows[o][0] - rows[o][1] == best
    s, t = (sum(r[i] for r in rows.values()) for i in (0, 1))
    return (s - t) / len(rows) if "mean" in p else 100 * s / (s + t)


# ------------------------------------------------------------------ statistics
def _sd(v):
    return statistics.pstdev([float(x) for x in v])


@solves("st_spread")
def _(q, p):
    if "range" in p:
        v = ns(p)
        return max(v) - min(v)
    if "Data set A" in p:
        a, b = (_sd(ns(x)) for x in re.findall(r"Data set [AB]: (.+)", p))
        want = "A is greater than that of data set B" if a > b else "B is greater than that of data set A"
        return lambda o: want in o
    v = ns(re.search(r"values (.+?)\. If", p).group(1))
    new = v + [ns(p.split("If the value")[1])[0]]
    m = statistics.fmean(map(float, new)) - statistics.fmean(map(float, v))
    s = _sd(new) - _sd(v)
    word = lambda x: "increases" if x > 1e-9 else "decreases" if x < -1e-9 else "stays the same"
    return lambda o: o == f"The mean {word(m)} and the standard deviation {word(s)}."


@solves("st_missing_value", "st_gridin")
def _(q, p):
    n = ns(p)
    if "four numbers is" in p:
        return n[0] * 4 - sum(n[1:4])
    if "quizzes" in p:
        known = ns(re.search(r"were (.+?)\. What", p).group(1))
        return n[-1] * (len(known) + 1) - sum(known)
    if "class" in p:
        a, m, b, k = n[:4]
        return (a * m + b * k) / (a + b)
    if "data set" in p:
        return sum(n) / len(n) if "mean" in p else statistics.median(n)
    count, mean = n[0], n[1]
    return mean * count - sum(n[3:])


@solves("st_frequency_table")
def _(q, p):
    rows = [tuple(map(number, r)) for r in table(q)]
    if "in total" in p:
        return sum(f for _, f in rows)
    if "mode" in p:
        return max(rows, key=lambda r: r[1])[0]
    allv = [v for v, f in rows for _ in range(int(f))]
    return statistics.median(allv) if "median" in p else F(sum(allv), len(allv))


@solves("st_change_effect")
def _(q, p):
    n = ns(re.search(r"(?:data set|consists of) (.+?)(?: is | has |\. If)", p).group(1))
    if "to every value" in p:
        return sum(n) / len(n) + ns(p.split("If")[1])[0]
    if "added" in p:
        new = n + [ns(p.split("If the value")[1])[0]]
        return sum(new) / len(new)
    n.remove(min(n) if "least" in p else max(n))
    return sum(n) / len(n)


@solves("st_compare_tables")
def _(q, p):
    A, B = ([number(r[0]) for r in table(q) for _ in range(int(r[i]))] for i in (1, 2))
    wide = "A" if _sd(A) > _sd(B) else "B"
    if "which group" in p.lower() and "statement" not in p:
        return lambda o: o.startswith(f"Group {wide}") and "spread farther" in o
    if "every value" in p:
        g, how, c = re.search(r"Group ([AB]) were (increased|multiplied) by (\d+)", p).groups()
        v = A if g == "A" else B
        new = [x + int(c) if how == "increased" else x * int(c) for x in v]
        dm, ds = sum(new) / len(new) - sum(v) / len(v), _sd(new) - _sd(v)
        by = f"be {how} by {c}"
        def ok(o):
            mean = o.startswith("Both") or o.startswith("The mean would be")
            sd = o.startswith("Both") or "deviation would be" in o
            return mean == bool(dm) and sd == (abs(ds) > 1e-9) and (by in o or not mean)
        return ok
    a, b = sum(A) / len(A), sum(B) / len(B)
    rel = "greater than" if a > b else "less than" if a < b else "equal to"
    return lambda o: o == f"The mean of Group A is {rel} the mean of Group B, and Group {wide} has the larger standard deviation."


@solves("st_outlier_effect")
def _(q, p):
    if "extended" in p:
        v = ns(re.search(r"values, (.+?), is", p).group(1))
        return ns(p)[-1] * (len(v) + 1) - sum(v)
    v = ns(re.search(r"data set (.+?) has", p).group(1))
    new = v + [ns(p.split("If the value")[1])[0]]
    dm, dd = sum(new) / F(len(new)) - sum(v) / F(len(v)), statistics.median(new) - statistics.median(v)
    if "how much" in p:
        return dm
    assert dm != dd
    if dm > dd:
        return lambda o: o.startswith("The mean")
    return lambda o: o.startswith("The median") and ns(o)[1] == statistics.median(new)


@solves("st_quartiles")
def _(q, p):
    v = sorted(ns(re.search(r"data set (.+?)[?,](?! \d)", p).group(1)))
    h = len(v) // 2
    q1, q3 = statistics.median(v[:h]), statistics.median(v[h:])
    if "first quartile" in p:
        return q1
    if "outlier" in p:
        cut = q3 + F(3, 2) * (q3 - q1)
        return math.floor(cut) + 1
    return q3 if "third quartile of" in p else q3 - q1


@solves("st_center_list")
def _(q, p):
    v = ns(re.search(r"(?:data set|were|are|of) (\d[\d, ]*\d)", p).group(1))
    if "Which of the following is true" in p:
        assert sum(v) / len(v) > statistics.median(v)
        return lambda o: o.startswith("The mean is greater")
    return statistics.median(v) if "median" in p else statistics.mode(v) if "mode" in p else sum(v) / len(v)


# ------------------------------------------------------------------ probability
def _bag(p):
    return {c: F(n) for n, c in re.findall(r"(\d+) (red|blue|green|yellow|white|black|orange|purple)", p.split(".")[0])}


@solves("pb_single", "pb_gridin")
def _(q, p):
    n = ns(p)
    if "bicycle" in p:
        return (n[0] + n[1] - n[2]) / 100
    if "coupon" in p:
        return n[0] * n[1] / 100
    b = _bag(p)
    N = sum(b.values())
    ask = p.split("probability")[1]
    named = [c for c in b if re.search(rf"\b{c}\b", ask)]
    got = sum(b[c] for c in named) / N
    return 1 - got if "not" in ask else got


@solves("pb_compound")
def _(q, p):
    if "die" in p and "rolled once" in p:
        test = {"an even number": lambda k: k % 2 == 0, "a number greater than 4": lambda k: k > 4, "a number less than 3": lambda k: k < 3, "a multiple of 3": lambda k: k % 3 == 0,
                "a number greater than 1": lambda k: k > 1, "a prime number": lambda k: k in (2, 3, 5)}[re.search(r"rolling (.+?)\?", p).group(1)]
        return F(sum(map(test, range(1, 7))), 6)
    if "spinner has" in p or "tickets numbered" in p:
        n = ns(p)
        return n[-1] / n[0]
    if "independent" in p:
        a, b = re.findall(r"is (\d+/\d+)", p)
        return F(a) * F(b)
    b = _bag(p)
    N = sum(b.values())
    both = re.search(r"both are (\w+)", p)
    if both:
        k = b[both.group(1)]
        return k * (k - 1) / (N * (N - 1))
    one, two = re.search(r"first is (\w+) and the second is (\w+)", p).groups()
    return b[one] * b[two] / (N * (N - 1))


@solves("pb_expected")
def _(q, p):
    n = ns(p)
    if "%" in p:
        return n[0] * n[1] / 100
    if "/" in p:
        return n[0] / n[1] * n[2]
    return n[1] / n[0] * n[2]


def _cells(q):
    t = q["stimulus"]["table"]
    return t["headers"][1:3], {r[0]: [number(c) if c != "?" else None for c in r[1:]] for r in t["rows"]}


def _named(p, q):
    """The rows and columns that a question names, in order."""
    cols, rows = _cells(q)
    return [w for w in re.findall(r"“(.+?)”", p)], cols, rows


@solves("pb_table")
def _(q, p):
    cols, rows = _cells(q)
    N = rows["Total"][2]
    row = next(r for r in rows if f"the {r} group" in p)
    col = next((i for i, c in enumerate(cols) if f"the {c} category" in p), None)
    if col is None:
        return rows[row][2] / N
    return rows[row][col] / (rows["Total"][col] if "If a response in" in p else N)


@solves("tw_probability", "tw_gridin", "tw_count", "tw_fraction_percent")
def _(q, p):
    said, cols, rows = _named(p, q)
    names = list(rows)[:2]
    N = rows["Total"][2]
    r = next((s for s in said if s in rows), None)
    c = next((cols.index(s) for s in said if s in cols), None)
    if "How many more" in p:
        cell = {k: rows[k][c] if rows[k][c] is not None else rows[k][2] - rows[k][1 - c] for k in names}
        return cell[said[0]] - cell[said[1]]
    if "one value is missing" in p:
        return rows["Total"][c] - next(rows[k][c] for k in names if k != r)
    if "population" in p:
        return ns(p.split("population of")[1])[0] * rows["Total"][c] / N
    if "fraction of the" in p:
        return rows[r][c] / rows[r][2]
    if "percent of the" in p:
        return 100 * rows[r][c] / rows["Total"][c]
    cell = rows["Total" if r is None else r][2 if c is None else c]
    if "How many" in p or "how many" in p:
        return cell
    given = re.search(r"Given that a response is “(.+?)”|If a “(.+?)” response", p)
    return cell / (rows["Total"][c] if given else N)


@solves("tw_compare")
def _(q, p):
    cols, rows = _cells(q)
    a, b = list(rows)[:2]
    def share(col):
        return rows[a][cols.index(col)] / rows["Total"][cols.index(col)]
    def true(o):
        said = re.findall(r"“(.+?)”", o)
        if "because" in o:                                            # a false reason: size does not decide
            return False
        if o.startswith("There are more") and "from" in o:
            r, x, y = said
            return rows[r][cols.index(x)] > rows[r][cols.index(y)]
        if o.startswith("There are more"):
            return rows[said[0]][2] > rows[said[1]][2]
        if "more likely" in o or "is higher among" in o:
            x, y = (said[0], said[1]) if "likely" in o else (said[1], said[2])
            return share(x) > share(y)
        if "equally" in o:
            return share(cols[0]) == share(cols[1])
        if o.startswith("Every"):
            return False
        if "than half" in o:                                          # of a column, or of all responses
            col = cols.index(said.pop(0)) if "from" in o else 2
            half = 2 * rows[said[0]][col] - rows["Total"][col]
            return half > 0 if o.startswith("More") else half < 0
        if o.startswith("Exactly"):
            return rows[said[1]][cols.index(said[0])] == ns(o)[0]
        raise ValueError(o)
    return true


@solves("tw_build")
def _(q, p):
    N, g0, a, c = ns(p)[:4]
    b, e = g0 - a, N - g0 - c
    if "How many" in p:
        return e
    return b / (b + e) if "not" in p.split("If one")[1].split("chosen")[0] else c / N


@solves("tw_relative_freq")
def _(q, p):
    said, cols, rows = _named(p, q)
    if "Given that" in p:
        return rows[said[0]][cols.index(said[1])] / rows[said[0]][2]
    n = ns(p)[0]
    return n * (rows["Total"][cols.index(said[0])] if len(said) == 1 else rows[said[0]][cols.index(said[1])])


@solves("pb_conditional_words")
def _(q, p):
    N, a, b, both = ns(p)
    if "neither" in p:
        return (N - (a + b - both)) / N
    who = p.split("If one of the")[1].split("chosen")[0]
    return (b - both) / (N - a) if "not" in who else both / a


@solves("pb_geometric")
def _(q, p):
    n = ns(p)
    if "spinner" in p:
        return n[1] / n[0]
    if "smaller rectangle" in p:
        W, H, w, h = n
        return w * h / (W * H)
    if "A circle of radius" in p and "inside a rectangle" in p:
        r, W, H = n
        return math.pi * float(r * r / (W * H))
    if "inscribed in a square" in p or "semicircle" in p:
        return math.pi / 4
    return 2 / math.pi


@solves("pb_counting")
def _(q, p):
    n = ns(p)
    if "combinations" in p:
        return n[0] * n[1]
    if "meal" in p:
        return 1 / (n[0] * n[2])
    if "coin" in p:
        return F(sum(sum(t) == n[1] for t in itertools.product((0, 1), repeat=int(n[0]))), 2 ** int(n[0]))
    return F(sum(i + j == n[-1] for i in range(1, 7) for j in range(1, 7)), 36)


# ------------------------------------------------------------------ geometry
def _tri(a=None, b=None, c=None):
    return math.sqrt(a * a + b * b) if c is None else math.sqrt(c * c - (a or b) ** 2)


@solves("av_rect_tri", "av_perimeter", "av_gridin")
def _(q, p):
    n = [float(x) for x in ns(p)]
    if "trapezoid" in p:
        return (n[0] + n[1]) / 2 * n[2]
    if "parallelogram" in p:
        return n[0] * n[2]
    if "A square has an area" in p:
        return 4 * math.sqrt(n[0])
    if "A square has a perimeter" in p:
        return (n[0] / 4) ** 2
    if "times its width" in p:
        more, k, P = n if "more than" in p else (0, *n)
        w = (P / 2 - more) / (k + 1)
        return w if "what is its width" in p else w * (k * w + more)
    if "volume of" in p:
        return n[0] / n[1] / n[2]
    if "perimeter" in p:
        return 2 * (n[0] + n[1])
    return n[0] * n[1] / (2 if "triang" in p else 1)


@solves("av_volume", "av_solids")
def _(q, p):
    n = [float(x) for x in ns(p)]
    pi = math.pi
    if "cube" in p:
        return n[0] ** 3
    if "surface area of a sphere" in p:
        return 4 / 3 * pi * math.sqrt(n[-1] / 4) ** 3
    if "carved" in p:
        return 2 / 3 * pi * n[0] ** 2 * n[1]
    if "total surface area" in p:
        return 2 * pi * n[0] * (n[0] + n[1])
    if "cylind" in p:
        return pi * n[0] ** 2 * n[1]
    if "sphere" in p:
        return 4 / 3 * pi * n[0] ** 3
    if "cone" in p:
        return pi * n[0] ** 2 * n[1] / 3
    if "pyramid" in p:
        return n[0] * n[1] / 3
    return n[0] * n[1] if "prism" in p else n[0] * n[1] * n[2]


@solves("av_composite", "av_composite_shapes")
def _(q, p):
    n = [float(x) for x in ns(p)]
    if "cut out of one corner" in p:
        return n[0] * n[1] - n[2] ** 2
    if "surface area" in p:
        return 2 * (n[0] * n[1] + n[0] * n[2] + n[1] * n[2])
    if "how many times" in p:
        return n[0] ** (3 if "volume" in p else 2)
    if "L-shaped" in p:
        return n[2] * n[3] - n[0] * n[1]
    if "frame" in p:
        W, H, t = n
        return W * H - (W - 2 * t) * (H - 2 * t)
    base, tall, _, h = n
    return base * tall + base * h / 2


@solves("av_inscribed", "ci_ring")
def _(q, p):
    n = [float(x) for x in ns(p)]
    pi = math.pi
    if "inscribed in a square" in p or "square board" in p:
        return 4 * n[0] ** 2 - pi * n[0] ** 2
    if "square" in p and "circle of radius" in p and "semicircle" not in p:
        return pi * n[0] ** 2 - 2 * n[0] ** 2
    if "semicircle" in p:
        return n[0] * n[1] + pi * (n[0] / 2) ** 2 / 2
    if "concentric" in p:
        ring = pi * (n[1] ** 2 - n[0] ** 2)
        return ring * n[2] / 360 if "sector" in p else ring
    return pi * n[0] ** 2 / 4 - n[0] ** 2 / 2


@solves("ci_basic", "ci_reverse", "ci_arc_sector")
def _(q, p):
    n = [float(x) for x in ns(p)]
    pi = math.pi
    if "semicircle" in p:
        r = n[0] / 2
        return pi * r + 2 * r if "perimeter" in p else pi * r * r / 2
    if "equal to 1/" in p:
        return 360 / n[1]
    if "pie chart" in p:
        return 360 / n[0]
    if "arc" in p and "length" in p:
        return 2 * pi * n[0] * n[1] / 360
    if "sector" in p:
        return pi * n[0] ** 2 * n[1] / 360
    if "area of a circle is" in p or "has an area of" in p:
        r = math.sqrt(n[0])
        return 2 * pi * r if "circumference" in p else 2 * r
    if re.search(r"circumference (?:of|is)[^?]*?\dπ", p):
        r = n[0] / 2
        return pi * r * r if "its area" in p else r
    r = n[0]
    return 2 * r if "diameter" in p else pi * r * r if "area" in p else 2 * pi * r


@solves("ci_equation")
def _(q, p):
    if "Which equation" in p:
        (h, k), r = pts(p)[0], ns(p)[-1]
        def ok(o):
            l, rr = o.split("=")
            on = lambda x, y: ev(l, x=x, y=y) == ev(rr)
            return on(h + r, k) and on(h - r, k) and on(h, k + r) and on(h, k - r) and not on(h, k)
        return ok
    l, r = re.search(r"equation (.+?) represents", p).group(1).split("=")
    f = lambda x, y: ev(l, x=F(x), y=F(y)) - ev(r)
    h, k = -(f(1, 0) - f(-1, 0)) / 4, -(f(0, 1) - f(0, -1)) / 4
    if "radius" in p:
        return math.sqrt(-f(h, k))
    return lambda o: pts(o)[0] == (h, k)


@solves("ci_tangent")
def _(q, p):
    n = [float(x) for x in ns(p)]
    if "perimeter" in p:
        return 2 * (n[0] + n[1])
    return _tri(n[0], n[1]) if "How far" in p or "length of OP" in p else _tri(n[0], c=n[1])


@solves("ci_inscribed_angle")
def _(q, p):
    n = ns(p)[0]
    if "arc it intercepts" in p or "minor arc AB" in p:
        return n
    return 2 * n if "angle AOB" in p or "central angle that" in p else n / 2


@solves("rt_pythagorean", "rt_diagonal", "rt_area_perimeter")
def _(q, p):
    n = [float(x) for x in ns(p)]
    if "shorter is it" in p:
        return n[0] + n[1] - _tri(n[0], n[1])
    if "sail in all" in p:
        return n[0] + n[1] + _tri(n[0], n[1])
    if "slide down" in p:
        return _tri(n[1], c=n[0]) - _tri(n[2], c=n[0])
    if "rectangle has a diagonal" in p:
        o = _tri(n[1], c=n[0])
        return 2 * (n[1] + o) if "perimeter" in p else n[1] * o
    if "√2" in p:
        return n[0] ** 2 if "area" in p else 4 * n[0]
    if "box" in p:
        return math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2)
    if "hypotenuse of length" in p and "one leg" in p and "area" in p:
        o = _tri(n[1], c=n[0])
        return n[1] * o / 2
    if "length of the other leg" in p:
        big, small = max(n), min(n)
        return _tri(small, c=big)
    a, b = n[:2]
    return a * b / 2 if "area" in p else a + b + _tri(a, b) if "perimeter" in p else _tri(a, b)


@solves("rt_special")
def _(q, p):
    n = float(ns(p)[-1] if "√2" not in p else ns(p)[-2])
    if "45°" in p:
        return n if "√2" in p else n * math.sqrt(2)
    if "hypotenuse has length" in p:
        return n / 2 * math.sqrt(3)
    return 2 * n if "length of the hypotenuse" in p else n * math.sqrt(3)


@solves("rt_is_right")
def _(q, p):
    def ok(o):
        a, b, c = sorted(ns(o))
        return a * a + b * b == c * c
    return ok


@solves("rt_similar")
def _(q, p):
    n = [ev(x) for x in re.findall(r"\d+(?:/\d+)?", p)]
    if "smaller has legs" in p:
        a, b, big = n
        return _tri(float(a), float(b)) * float(big / max(a, b))
    if "PQR" in p:
        a, b, c, h = n
        return (a + b + c) * h / c
    A, B = float(n[0]), float(n[1])
    return A * B / _tri(A, B)


def _sides(p):
    """opposite, adjacent and hypotenuse of θ from a given ratio."""
    fn, a, b = re.search(r"(sin|cos|tan) (?:θ|A) = (\d+)/(\d+)", p).groups()
    a, b = float(a), float(b)
    if fn == "tan":
        return a, b, _tri(a, b)
    return (a, _tri(a, c=b), b) if fn == "sin" else (_tri(a, c=b), a, b)


@solves("tr_ratio", "tr_find_side", "tr_word", "tr_inverse_word")
def _(q, p):
    ratio = {"sin": lambda o, a, h: o / h, "cos": lambda o, a, h: a / h, "tan": lambda o, a, h: o / a}
    if "side opposite angle θ has length" in p:
        o, a, h = map(float, ns(p))
        return ratio[re.search(r"value of (\w+) θ", p).group(1)](o, a, h)
    if re.search(r"(sin|cos|tan) θ = ", p):
        o, a, h = _sides(p)
        if "If the" in p:
            size = float(ns(p)[-1])
            return size * (o / h if "opposite θ?" in p and "hypotenuse has" in p else a / h if "hypotenuse has" in p else o / a)
        return ratio[re.search(r"value of (\w+) θ", p).group(1)](o, a, h)
    n = [float(x) for x in ns(p)]
    if "β" in p:
        return n[1] / n[0]
    if "rises" in p:
        return n[0] / n[1]
    if "pole to the ground" in p:
        return n[1] / n[2]
    if "feet long" in p:
        return n[1] / _tri(n[1], c=n[0])
    return n[1] / n[0]                                             # the kite (sin) and the ladder or wire (cos)


@solves("tr_complementary")
def _(q, p):
    if "acute" in p and "x +" in p:
        a, b, e = ns(p)[:3]
        return (90 - b - e) / (a + 1)
    if m := re.search(r"(?:sin|cos) A = (\d+)/(\d+)", p):       # the sine of one is the cosine of the other
        return F(int(m.group(1)), int(m.group(2)))
    n = ns(p)
    return 90 - next(v for v in n if v not in (0, 90))


@solves("tr_radians")
def _(q, p):
    if "in radians" in p:
        return float(ns(p)[0]) * math.pi / 180
    return float(ev(re.search(r"What is (.+?) radians", p).group(1))) * 180 / math.pi


@solves("tr_special_values", "tr_identity")
def _(q, p):
    fn = {"sin": math.sin, "cos": math.cos, "tan": math.tan}
    m = re.search(r"([\d]+)sin²θ \+", p)
    if m:
        return float(m.group(1))
    m = re.search(r"If (sin|cos)²θ = (\d+)/(\d+), what is the value of (sin|cos)²θ", p)
    if m:
        return 1 - float(m.group(2)) / float(m.group(3))
    m = re.search(r"If (sin|cos) θ = (\S+) and .*value of (sin|cos|tan)(²?) ?θ", p)
    if m:
        a = {"sin": math.asin, "cos": math.acos}[m.group(1)](float(ev(m.group(2))))
        return fn[m.group(3)](a) ** (2 if m.group(4) else 1)
    parts = re.findall(r"\((sin|cos|tan) (\d+)°\)²", p)
    if parts:
        x, y = (fn[f](math.radians(int(a))) ** 2 for f, a in parts)
        return x + y if "² + (" in p else x * y
    f, a = re.search(r"(sin|cos|tan) (\d+)°", p).groups()
    return fn[f](math.radians(int(a)))


# ------------------------------------------------------------------ words, absolute value, scatterplots
@solves("wp_fee_rate", "wp_gridin", "wp_two_numbers")
def _(q, p):
    n = ns(p)
    if "two quotes" in p or "quote prices" in p:
        b1, r1, b2, r2 = n
        return (b2 - b1) / (r1 - r2)
    if "fixed rate" in p:
        fee, h, total = n
        return (total - fee) / h
    if "flat fee" in p:
        fee, rate, total = n
        return (total - fee) / rate
    s, k = n[:2]
    if "times the smaller" in p:
        extra = F(0) if len(n) == 2 else n[1]
        mult = n[-1]
        small = (s - extra) / (mult + 1)
        return s - small
    return (s - k) / 2 if "smaller number" in p else (s + k) / 2


@solves("wp_consecutive")
def _(q, p):
    s = ns(p)[-1]
    if "squares" in p:
        return next(k for k in range(1, 999, 2) if k * k + (k + 2) ** 2 == s) + 2
    if "even" in p:
        return (s - 6) / 3
    return (s - 3) / 3 + 2


@solves("wp_expression")
def _(q, p):
    n = ns(p)
    if "x " in p and "y " in p and "each" in p:
        a, b = n
        return lambda o: all(ev(o, x=F(i), y=F(j)) == a * i + b * j for i in (1, 2, 5) for j in (1, 3, 4))
    if "tank" in p:
        v, t = n[0], n[1]
        return lambda o: all(ev(rhs(o), m=F(k)) == v - v / t * k for k in (0, 1, 3))
    if "car rental" in p:
        return lambda o: all(ev(rhs(o), d=F(i), x=F(j)) == n[0] * i + n[1] * j for i in (1, 2, 5) for j in (1, 3, 40))
    if "saves" in p:
        rate, start = n
    elif "spends" in p:
        start, rate = n[0], -n[1]
    else:
        start, rate = n[1], -n[0]
    var = re.search(r"after ([wvt]) ", p).group(1)
    return lambda o: all(ev(o, **{var: F(k)}) == start + rate * k for k in (0, 1, 4))


@solves("wp_rate_time")
def _(q, p):
    n = ns(p)
    if "together" in p or "both printers" in p:
        return 1 / (1 / n[0] + 1 / n[1])
    if "opposite directions" in p:
        return n[2] / (n[0] + n[1])
    if "How many miles does it travel" in p:
        return n[0] * n[1]
    return n[0] / n[1]


@solves("wp_age_money")
def _(q, p):
    n = ns(p)
    if "change" in p:
        return n[2] - n[0] * n[1]
    if "coins" in p:
        count, worth = n
        return (worth * 100 - 10 * count) / 15
    k, diff = (F(2), n[0]) if "twice" in p else n
    return diff / (k - 1)


@solves("wp_interest")
def _(q, p):
    n = ns(p)
    if "How much interest" in p:
        return n[0] * n[1] * n[2] / 100
    if "What was the annual" in p:
        return n[1] / (n[0] * n[2]) * 100
    years, P, r, r2 = n
    return P * r / r2


@solves("wp_meeting")
def _(q, p):
    n = ns(p)
    if "catch up" in p:
        head = 2 if "Two hours later" in p else 1
        return 60 * n[0] * head / (n[1] - n[0])
    D, a, b = n
    return a * D / (a + b) if "How many miles" in p else D / (a + b)


def _abs_solutions(eq):
    l, r = eq.split("=")
    f = lambda x: ev(l, x=x) - ev(r, x=x)
    inner = re.search(r"\|(.+?)\|", l).group(1)
    mid = solve1(inner, "0")
    m, c = f(mid + 1) - f(mid), f(mid)
    if m == 0 or -c / m < 0:
        return []
    return sorted({mid - c / m, mid + c / m})


@solves("ab_solve", "ab_gridin", "ab_model", "ab_distance_form")
def _(q, p):
    if "distance between" in p or "temperatures differ" in p:
        a, b = signed(p)[:2]
        return abs(a - b)
    if "within" in p:
        t, c = ns(p)[:2]
        if "Which equation" in p:
            return lambda o: "|" in o and _abs_solutions(re.sub(r"[LwTv]", "x", o)) == [c - t, c + t]
        return c + t if "greatest acceptable" in p else lambda o: ns(o) == [c - t, c + t]
    if "Which equation has" in p or "solutions of an equation" in p:
        got = sorted(ev(v) for v in re.findall(r"x = ([−-]?\d+)", p))
        return lambda o: _abs_solutions(o) == got
    s = _abs_solutions(re.search(r"(?:If|equation) ([^=]*= [−-]?\d+)", p).group(1))
    if "How many" in p:
        return len(s)
    if "sum" in p:
        return s[0] + s[-1]
    return s[0] if "least" in p else s[-1]


@solves("ab_evaluate")
def _(q, p):
    v = {k: ev(x) for k, x in re.findall(r"\b([xab]) = ([−-]?\d+)", p)}
    return ev(re.search(r"value of (.+?)\?", p).group(1), **v)


@solves("ab_inequality")
def _(q, p):
    e = re.search(r"(?:satisfy|inequality) (\|.+?)\?", p).group(1)
    probe = [F(k, 2) for k in range(-120, 121)]
    sols = [x for x in probe if _holds(e, x)]
    if "How many" in p:
        return sum(x.denominator == 1 for x in sols)
    def of(o):
        if " or " in o:
            return [x for x in probe if any(_holds(part, x) for part in o.split(" or "))]
        if " and " in o:
            return [x for x in probe if all(_holds(part, x) for part in o.split(" and "))]
        return [x for x in probe if _holds(o, x)]
    return lambda o: of(o) == sols


@solves("ab_vertex")
def _(q, p):
    rule = re.search(r"(?:f\(x\)|y) = (.+?)(?:\. What| reach|\?| in the)", p).group(1)
    f = lambda x: ev(rule, x=F(x))
    h = solve1(re.search(r"\|(.+?)\|", rule).group(1), "0")
    if "For what value of x" in p:
        return h
    if "crosses the x-axis" in p:
        return 2 * h
    return f(h)


def _line(p):
    return re.search(r"y = ([^.,?]*?)(?=[.,?] |\?|$|, )", p).group(1)


@solves("sp_interpret")
def _(q, p):
    rule = _line(p)
    b = ev(rule, x=F(0))
    m = ev(rule, x=F(1)) - b
    word, size = "increases" if m > 0 else "decreases", abs(m)
    if "y-intercept" in p:
        return lambda o: o.startswith("When x is 0") and signed(o)[-1] == b
    if "slope of this model" in p:
        return lambda o: o.startswith("For each increase of 1 in x") and word in o and ns(o)[-1] == size
    return lambda o: o.startswith("For each additional") and word in o and ns(o)[-1] == size


@solves("sp_predict", "sp_gridin", "sp_residual")
def _(q, p):
    rule = _line(p)
    f = lambda x: ev(rule, x=x)
    if "when x increases by" in p:
        return abs(f(F(1)) - f(F(0))) * ns(p.split("when x increases by")[1])[0]
    if "data points and the line" in p:
        return sum(F(y) > f(F(x)) for x, y in q["stimulus"]["figure"]["points"])
    if pts(p):
        x, y = pts(p)[0]
        gap = y - f(x)
        if "Which of the following" in p:
            return lambda o: o == f"The actual y-value is {abs(gap)} {'greater' if gap > 0 else 'less'} than the value predicted by the line."
        return gap
    if re.search(r"what value of x", p):
        y = signed(re.search(r"(?:equal to|predict y =) ([−-]?\d+)", p).group(1))[0]
        return solve1(rule, str(y))
    return f(ns(re.search(r"x = (\d+)\?", p).group(1))[0])


@solves("sp_association")
def _(q, p):
    P = [(F(x), F(y)) for x, y in q["stimulus"]["figure"]["points"]]
    if "association" in p:
        mx, my = sum(x for x, _ in P) / len(P), sum(y for _, y in P) / len(P)
        up = sum((x - mx) * (y - my) for x, y in P) > 0
        return lambda o: o.startswith(f"There is a {'positive' if up else 'negative'} linear association")
    if "A student uses" in p:
        k = ns(p)[-1]
        inside = min(x for x, _ in P) <= k <= max(x for x, _ in P)
        return lambda o: o.startswith("It stays within" if inside else "It goes beyond")
    two = pts(p)
    return lambda o: all(ev(rhs(o), x=x) == y for x, y in two)


@solves("sp_line_from_points")
def _(q, p):
    (a, b), (c, d) = pts(p)[:2]
    m = (d - b) / (c - a)
    if "slope of the line" in p:
        return m
    if "Which equation" in p:
        return lambda o: ev(rhs(o), x=a) == b and ev(rhs(o), x=c) == d
    return b + m * (ns(p)[-1] - a)


@solves("sp_outlier_point")
def _(q, p):
    P = [(F(str(x)), F(str(y))) for x, y in q["stimulus"]["figure"]["points"]]
    if "refit" in p:
        slope = lambda v: (sum(x * y for x, y in v) - sum(x for x, _ in v) * sum(y for _, y in v) / len(v)) / (sum(x * x for x, _ in v) - sum(x for x, _ in v) ** 2 / F(len(v)))
        gone = pts(p)[0]
        a, b = slope(P), slope([v for v in P if v != gone])
        assert a * b > 0, "the slope also changes its sign"
        return lambda o: o == ("The slope would increase." if b > a else "The slope would decrease.")
    rule = _line(p)
    gap = {v: abs(v[1] - ev(rule, x=v[0])) for v in P}
    best = (max if "farthest" in p else min)(gap.values())
    assert list(gap.values()).count(best) == 1
    return lambda o: gap[pts(o)[0]] == best


@solves("le_slope_points")
def _(q, p):
    (a, b), (c, d) = pts(p)[:2]
    return (d - b) / (c - a)


@solves("le_literal")
def _(q, p):
    given = re.search(r"(?:If|formula) ([^,]*?=[^,]*?)(?:,| relates)", p).group(1)
    want = "x" if "expresses x" in p else "W" if "gives W" in p else "y"
    letters = sorted(set(re.findall(r"[a-zA-Z]", given)) - {want})
    if want in "xyW" and given.startswith("y = ") and want == "x":
        letters = ["y"]
        def back(o, y):                                              # put the option's x into the given formula
            return ev(given.split("=")[1], x=ev(o.split("=")[1], y=y, x=F(3)))
        return lambda o: o.startswith("x =") and all(back(o, y) == y for y in (F(1, 2), F(1, 3), F(3, 4)))
    l, r = given.split("=")
    def ok(o):
        for combo in ((F(2), F(5)), (F(7), F(1)), (F(3), F(11))):
            v = dict(zip(letters, combo))
            v[want] = ev(o.split("=")[1], **v)
            if ev(l, **v) != ev(r, **v):
                return False
        return True
    return ok


@solves("fn_undefined")
def _(q, p):
    top, bottom = re.search(r"f\(x\) = (\(.+?\))/(\(.+?\))", p).groups()
    return solve1(bottom if "undefined" in p else top, "0")


@solves("fn_rate_of_change")
def _(q, p):
    rule = _defs(p)["f"]
    a, b = (ev(v) for v in re.findall(r"x = ([−-]?\d+)", p))
    return (ev(rule, x=b) - ev(rule, x=a)) / (b - a)


@solves("q_discriminant")
def _(q, p):
    if "exactly one real solution" in p:
        c = ns(p.split("kx")[1])[0]
        return 2 * math.sqrt(c)
    e = re.search(r"(?:does )?([^\n]*?x²[^\n]*?) = 0", p.replace("How many distinct real solutions does ", "")).group(1)
    f = lambda x: ev(e, x=F(x))
    c = f(0)
    a, b = (f(1) + f(-1) - 2 * c) / 2, (f(1) - f(-1)) / 2
    d = b * b - 4 * a * c
    return 0 if d < 0 else 1 if d == 0 else 2


@solves("ex_algebraic")
def _(q, p):
    e = re.search(r"equivalent to (.+?)\?", p).group(1)
    return lambda o: same(e, o, pts_=(F(2), F(3), F(-2), F(1, 2)))


# ------------------------------------------------------------------ comparing with the key
_ROUNDED = re.compile(r"nearest|approximately|about how many|\babout\b", re.I)


def close(option, value, places=None):
    """Whether an option shows this number, or this number rounded to some places (a half goes up)."""
    try:
        got = float(ev(re.sub(r"[°]", "", str(option))))
    except (ValueError, SyntaxError, KeyError, NameError, TypeError, ZeroDivisionError):
        return False
    room = 1e-7 * max(1.0, abs(float(value)))
    if places is not None:
        value = math.floor(float(value) * 10 ** places + 0.5 + 1e-9) / 10 ** places
    return abs(got - float(value)) <= room


def fault(q):
    """None when the key is the one right answer; otherwise what is wrong."""
    family = next(t[7:] for t in q["tags"] if t.startswith("family:"))
    p = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", q["prompt"])
    want = SOLVE[family](q, p)
    rounded = bool(_ROUNDED.search(p)) or "$" in p and not callable(want)
    if q.get("choices"):
        key = next(c["text"] for c in q["choices"] if c["id"] == q["correct_choice"])
        texts = [c["text"] for c in q["choices"]]
        right = [t for t in texts if (want(t) if callable(want) else close(t, want))]
        if not right and rounded and not callable(want):
            said = re.search(r"nearest (whole|tenth|hundredth)", p)
            places = {"whole": 0, "tenth": 1, "hundredth": 2}[said.group(1)] if said else \
                max(len(m) for t in texts for m in re.findall(r"\.(\d+)", t) + [""])
            right = [t for t in texts if close(t, want, places)]
        return None if right == [key] else f"worked out {want if not callable(want) else right!r}, key {key!r}, options {texts}"
    got = q["answer"]["value"]
    return None if abs(float(want) - float(got)) < 1e-6 * max(1, abs(float(got))) else f"worked out {want}, key {got}"
