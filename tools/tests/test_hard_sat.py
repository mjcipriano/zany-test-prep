"""The hard math questions of the SAT, the PSAT and the PSAT 8/9 (hard_sat*.py): every key is
tried again from the stored prompt and table alone. Each check below takes one value (an option,
or a typed answer) and says whether it satisfies the question, by putting it back, by counting
or by measuring a drawn figure, so exactly one option must pass.

Run from the repo root:  python3 -m unittest tools.tests.test_hard_sat
"""
from __future__ import annotations

import collections
import json
import math
import random
import re
import unittest
import zlib
from fractions import Fraction as F
from statistics import median

from tools.tests import helpers
from tools.audit import automated_checks
from content_gen import ap_data, hard_sat, util
from content_gen.ap_core import Degenerate

EXAMS = {"sat": 192, "psat": 138, "psat89": 80}
NUM = r"−?\d[\d,]*(?:\.\d+)?(?:/\d+)?"
NAMES = {"twice": 2, "three times": 3, "four times": 4, "five times": 5}


def generated(exam):
    """The exam's questions as stored; where the content has not been generated yet, drawn as the
    generator draws them (generate_content.build_data_bank)."""
    if exam not in _CACHE:
        files = sorted((helpers.ROOT / "content" / "exams" / exam / "questions" / "bank" / "math").glob("*-hard-data.json"))
        stored = [dict(q, family=next(t[7:] for t in q["tags"] if t.startswith("family:"))) for f in files for q in json.loads(f.read_text(encoding="utf-8")) if "multistep" in q["tags"]]
        if stored:
            _CACHE[exam] = stored
            return stored
        from tools import generate_content
        plan = generate_content.PLANS[exam]
        rng, out = random.Random(plan.seed ^ zlib.crc32(b"data")), []
        for skill, fn, counts in ap_data.load()[exam]:
            util.set_option_count(4)
            out += [dict(fn(rng, "hard"), skill=skill, family=fn.__name__) for _ in range(counts["hard"])]
        _CACHE[exam] = out
    return _CACHE[exam]


_CACHE = {}


# ------------------------------------------------------------------- reading what is written

def n(s):
    return F(str(s).replace("−", "-").replace(",", "").replace("$", "").rstrip("%."))


def nums(s):
    return [n(v) for v in re.findall(NUM, s)]


def get(pattern, s):
    m = re.search(pattern.replace("#", f"({NUM})"), s)
    assert m, (pattern, s)
    return [n(g) if re.fullmatch(NUM, g) else g for g in m.groups()]


def ev(expr, **env):
    """The value of a written expression such as "3(x − 2)² + 5" or "|2x − 7|"."""
    s = re.sub(r"\|([^|]+)\|", r"abs(\1)", expr)
    s = s.replace("−", "-").replace("²", "**2").replace("³", "**3").replace("^", "**").replace("√", "sqrt").replace(",", "")
    s = re.sub(r"sqrt(\d+|[a-z](?![a-z(]))", r"sqrt(\1)", s)
    toks = re.findall(r"abs|sqrt|\*\*|\d+\.?\d*|[A-Za-zπ]|[()+\-*/·]", s)
    out, prev = [], None
    for t in toks:
        opens = t in ("abs", "sqrt", "(") or t[0].isalnum() or t == "π"
        closes = prev is not None and (prev == ")" or prev == "π" or (prev[-1].isalnum() and prev not in ("abs", "sqrt")))
        if opens and closes:
            out.append("*")
        out.append(f"F({t!r})" if t[0].isdigit() else "*" if t == "·" else t)
        prev = t
    text = re.sub(r"(\*\*)(F\('\d+'\))", r"\1\2", "".join(out))
    return eval(text, {"F": F, "sqrt": lambda v: math.sqrt(v), "abs": abs, "π": math.pi}, {k: F(v) if isinstance(v, int) else v for k, v in env.items()})


def value(text):
    """A number, a multiple of π (as its coefficient) or a number with a root, or None."""
    t = str(text).strip().rstrip("%")
    if re.fullmatch(NUM, t):
        return n(t)
    if re.fullmatch(r"−?(\d[\d,]*)?π(/\d+)?", t):
        a, _, b = t.replace("−", "-").replace(",", "").partition("π")
        return F({"": "1", "-": "-1"}.get(a, a)) / F(b[1:] or 1)
    if re.fullmatch(r"[\d +√]+", t):
        return ev(t)
    return None


close = lambda a, b, tol=1e-9: a is not None and abs(float(a) - float(b)) <= tol * max(1, abs(float(b)))
is_ = lambda want: lambda v: close(value(v), want)
rounded = lambda want, places: lambda v: value(v) is not None and abs(float(value(v)) - float(want)) <= 0.5 * 10 ** -places + 1e-9
poly_line = lambda text: [ev(text, x=F(v)) for v in (0, 1, 2)]


def straight(expr, var="x", **env):
    """(slope, value at 0) of a linear expression, after checking that it is linear."""
    a, b, c = (ev(expr, **{var: v}, **env) for v in (0, 1, 2))
    assert c - b == b - a, expr
    return b - a, a


def cross(e1, e2):
    (m1, b1), (m2, b2) = straight(e1), straight(e2)
    x = (b2 - b1) / (m1 - m2)
    return x, m1 * x + b1


def equation(line):
    a, b = line.split(" = ")
    return a, b


def table_of(q):
    return [list(r) for r in q["stimulus"]["table"]["rows"]]


def lines(p):
    return p.split("\n")


# ------------------------------------------------------------------- one check for each family

def le_constant(p, q):
    lhs, rhs = equation(lines(p)[0])
    if "no solution" in p:
        gap = lambda v, x: ev(lhs, x=x) - ev(rhs, x=x, k=v)
        return lambda v: gap(value(v), 0) == gap(value(v), 5) != 0
    if "every value" in p:      # q is the left side at 0 with any p; p is what makes the two agree at 1
        c = ev(lhs, x=0, p=1)
        slope = next(s for s in range(1, 60) if ev(lhs, x=1, p=s) == ev(rhs, x=1, q=c))
        return is_(slope + c)
    s = get("If x = #", p)[0]
    return lambda v: ev(lhs, x=s, k=value(v)) == ev(rhs, x=s)


def le_line(p, q):
    if "perpendicular" in p:
        x1, y1 = get(r"point \(#, #\)", p)
        eq = get(r"line ([^.ℓ]+ = −?\d+)\.", p)[0].split(" = ")[0]
        y2 = get(r"\(k, #\)", p)[0]
        a, b = ev(eq, x=1, y=0), ev(eq, x=0, y=1)
        # along line ℓ the direction (dx, dy) is parallel to (a, b)
        return lambda v: (value(v) - x1) * b == (y2 - y1) * a
    if "slope" in p:
        m, a, b, t = get(r"slope # passes through the points \(#, #\) and \(k, #k\)", p)
        return lambda v: t * value(v) - b == m * (value(v) - a)
    lhs, c = get(r"graph of (.+?) = # is", p)
    up, across = 0, 0
    h = get(r"translated (?:up |down )?# units", p)[0]
    if "translated up" in p or "translated down" in p:
        up = h if "translated up" in p else -h
    else:
        across = h if "to the right" in p else -h
    if "x-coordinate of the x-intercept" in p:
        return lambda v: ev(lhs, x=value(v) - across, y=0 - up) == c
    return lambda v: ev(lhs, x=0 - across, y=value(v) - up) == c


def le_context(p, q):
    if p.startswith("For n"):
        n0, base, rate = get(r"C = # \+ #\(n − #\)", p)[2], *get(r"C = # \+ #\(", p)
        n0 = f"{int(n0):,}"
        asked = get("of the number # in", p)[0]
        words = f"after the first {n0}" if asked == rate else None
        return lambda v: (words in v) if words else (f"{n0} " in v and "each" not in v)
    if "scale P" in p:
        u, fu, v0, fv = get("reading of # on scale P is # on scale Q, and # on scale P is # on scale Q", p)
        return lambda v: (value(v) - fu) * (v0 - u) == (fv - fu) * (value(v) - u)
    v1, t1, v2, t2 = get(r"holds # [a-z ]+ after # hours and # [a-z ]+ after # hours", p)
    at = lambda t: v1 + (v2 - v1) * (t - t1) / (t2 - t1)
    return (lambda v: at(value(v)) == 0) if "empty?" in p else is_(at(F(0)))


def li_region(p, q):
    (s1, e1), (s2, e2) = (re.fullmatch(r"y ([<>≤≥]) (.+)", l).groups() for l in lines(p)[:2])
    ok = {"<": lambda a, b: a < b, ">": lambda a, b: a > b, "≤": lambda a, b: a <= b, "≥": lambda a, b: a >= b}
    if "How many" in p:
        x = get(r"point \(#, y\)", p)[0]
        return is_(sum(ok[s1](y, ev(e1, x=x)) and ok[s2](y, ev(e2, x=x)) for y in range(-300, 300)))
    pick, inner = (min, max) if "least" in p else (max, min)
    return is_(pick(inner(ev(e1, x=F(t, 4)), ev(e2, x=F(t, 4))) for t in range(-200, 200)))


def li_constant(p, q):
    if "In the inequality" in p:
        lhs, s, c = get(r"inequality (.+?) ([≤≥]) #,", p)
        got, edge = get(r"x ([≤≥]) #\. What", p)
        def ok(v):
            holds = lambda x: (ev(lhs, x=x, k=value(v)) <= c) if s == "≤" else (ev(lhs, x=x, k=value(v)) >= c)
            return all(holds(edge + t) == ((t <= 0) if got == "≤" else (t >= 0)) for t in (F(-3), F(-1, 9), 0, F(1, 9), F(3)))
        return ok
    e1, c = re.fullmatch(r"(.+) > (.+)", lines(p)[0]).groups()
    e2 = lines(p)[1].split(" < ")[0]
    grid = [F(t, 10) for t in range(-300, 300)]
    solves = lambda k: any(ev(e1, x=x) > n(c) and ev(e2, x=x) < k for x in grid)
    return lambda v: not solves(value(v)) and solves(value(v) + 1)


def li_context(p, q):
    if "two plans" in p:
        a, x = get(r"Plan A costs \$# to join and \$# for", p)
        b, y = get(r"Plan B costs \$# to join and \$# for", p)
        return is_(next(t for t in range(200) if b + y * t < a + x * t))
    if "scores of" in p:
        got = nums(re.search(r"scores of (.+?) on", p)[1])
        tests, mean = get(r"of # tests", p)[0], get(r"at least # on", p)[0]
        return is_(next(s for s in range(101) if F(sum(got) + s + 100 * (tests - len(got) - 1), tests) >= mean))
    least = get(r"at least # ", p)[0]
    a, b, B = (n(v) for v in re.findall(r"\$([\d,]+)", p))
    return is_(max(t for t in range(200) if b * t + a * max(least - t, 0) <= B))


def sy_count(p, q):
    kind = re.search(r"no solution|infinitely many solutions|exactly one solution", p)[0]
    def count(e1, e2, **env):
        (l1, r1), (l2, r2) = equation(e1), equation(e2)
        a, b, c = ev(l1, x=1, y=0, **env), ev(l1, x=0, y=1, **env), n(r1)
        d, e, f = ev(l2, x=1, y=0, **env), ev(l2, x=0, y=1, **env), n(r2)
        if a * e != b * d:
            return "exactly one solution"
        return "infinitely many solutions" if a * f == c * d and b * f == c * e else "no solution"
    if p.startswith("One of"):
        first = get(r"equations is (.+? = −?\d+)\.", p)[0]
        return lambda v: count(first, v) == kind
    e1, e2 = lines(p)[:2]
    return lambda v: count(e1, e2, k=value(v)) == kind


def sy_coefficients(p, q):
    m1, m2 = (n(equation(l)[1]) for l in lines(p)[:2])
    s, t = get(r"is \(#, #\)", p)
    a, b = next((a, b) for a in range(-12, 13) for b in range(-12, 13) if a * s + b * t == m1 and b * s - a * t == m2)
    return is_(a + b if "a + b" in p else a)


def sy_context(p, q):
    if "last year" in p:
        N, up, down, M = get(r"had # .+?has #% more .+?has #% fewer, and together they have #", p)
        return is_(next(F(x) * (100 + up) / 100 for x in range(int(N)) if F(x) * (100 + up) / 100 + (N - x) * (100 - down) / 100 == M))
    vals = nums(p)
    if p.startswith("At a farm"):
        a, b, m1, c, e, m2, u, v = vals
    elif p.startswith("A photo"):
        m1, a, b, m2, c, e, u, v = vals
    else:
        m1, a, b, m2, c, e, u, v = vals
    x, y = next((x, y) for x in range(1, 40) for y in range(1, 40) if a * x + b * y == m1 and c * x + e * y == m2)
    return is_(u * x + v * y)


def wp_pace(p, q):
    if "leaves a town" in p:
        slow, late, fast = get(r"at # miles per hour\. .+? # hours? later at # miles", p)
        return lambda v: value(v) > 0 and value(v) / slow == value(v) / fast + late
    if "returns by" in p:
        u, w, T = get(r"at # kilometers per hour and .+? at # kilometers per hour\. The two trips take # hours", p)
        return lambda v: value(v) / u + value(v) / w == T
    a, days, b, e = get(r"# [a-z ]+? each day.*?After # days .+? # (?:pages|meters)? ?a day and .+? # days? ", p)
    return lambda v: days + (value(v) - a * days) / b == value(v) / a - e and value(v) > a * days


def wp_parts(p, q):
    if "altogether" in p:
        T, g = get(r"have # .+? gives # of", p)
        k = NAMES[re.search(r"will have (.+?) as many", p)[1]]
        return lambda v: T - value(v) + g == k * (value(v) - g)
    T, d = get(r"collected # .+? collected # (?:more|fewer)", p)
    k, s = NAMES[re.search(r"than (.+?) as many", p)[1]], 1 if " more than" in p else -1
    def ok(v):
        a = value(v)
        b = (a - s * d) / k
        return a + b + (a + b) / 2 == T
    return ok


def wp_tiers(p, q):
    if p.startswith("A phone"):
        fee, n0, c, X = get(r"\$# a month for up to # .+?\$# for .+?paid \$#", p)
    elif p.startswith("A courier"):
        fee, n0, c, X = get(r"\$# to deliver a load of up to # pounds and \$# for .+?was \$#", p)
    else:
        fee, n0, c, X = get(r"\$# for a party of up to # guests and \$# for .+?was \$#", p)
    k = next(NAMES[w] for w in NAMES if f" {w} as many" in p)
    bill = lambda u: fee + c * max(0, u - n0)
    u = next(u for u in range(1, 400) if bill(u) == X and u > n0)
    return is_(bill(k * u))


def ab_constants(p, q):
    lhs = get(r"equation \|(.+?) − p\|", p)[0]
    s1, s2 = get(r"are # and #\.", p)
    a = ev(lhs, x=1)
    pq = next((F(u, 2), abs(a * s1 - F(u, 2))) for u in range(-400, 400) if abs(a * s1 - F(u, 2)) == abs(a * s2 - F(u, 2)))
    return is_(sum(pq) if "p + q?" in p else pq[0])


def _same_set(p, lhs, rhs):
    sols = {x for x in range(-60, 61) if (lambda a, b: b >= 0 and close(a, b))(*_sides(lhs, rhs, x))}
    return lambda v: (set(nums(v)) if "No solution" not in v else set()) == sols


def _sides(lhs, rhs, x):
    try:
        return ev(lhs, x=x), ev(rhs, x=x)
    except ValueError:              # the root of a negative number
        return -1, 0


def ab_check(p, q):
    return _same_set(p, *get(r"equation (\|.+?\|) = (.+?)\?", p))


def ne_radical(p, q):
    return _same_set(p, *equation(lines(p)[0]))


def ab_graph(p, q):
    if "Fahrenheit" in p:
        c, e = get(r"\|F − #\| = #", p)
        return is_(F(5, 9) * (c + (-e if "What was the lowest" in p else e) - 32))
    h, k, s, v0 = get(r"vertex at \(#, #\) and passes through the point \(#, #\)", p)
    u = get(r"value of f\(#\)", p)[0]
    return lambda v: (value(v) - k) * abs(s - h) == (v0 - k) * abs(u - h)


def fn_moved(p, q):
    if "Which point" in p:
        a, b = get(r"the point \(#, #\)", p)
        rule = re.search(r"y = (−?\d+)f\((.+?)\) ([+−] \d+)\?", p)
        def ok(v):
            x, y = nums(v)
            return ev(rule[2], x=x) == a and y == ev(f"{n(rule[1])}·t {rule[3]}".replace("-", "−"), t=b)
        return ok
    if "Which equation" in p:
        f = re.search(r"defined by f\(x\) = (.+?)\. In", p)[1]
        right = get(r"translated # units? to the (left|right) and # units? (up|down)", p)
        h, k = right[0] * (1 if right[1] == "right" else -1), right[2] * (1 if right[3] == "up" else -1)
        return lambda v: all(ev(v.split(" = ")[1], x=x) == ev(f, x=x - h) + k for x in (F(-2), F(0), F(3), F(7)))
    zeros = get(r"where x = # and x = #\.", p)
    inside = re.search(r"g\(x\) = f\((.+?)\)", p)[1]
    return is_(sum(x for x in range(-40, 41) if ev(inside, x=x) in zeros))


def fn_rule(p, q):
    inside, rule = re.search(r"f\((.+?)\) = (.+?) for all", p).groups()
    at = get(r"value of f\(#\)", p)[0]
    return is_(next(ev(rule, x=F(t)) for t in range(-80, 81) if ev(inside, x=F(t)) == at))


def fn_twice(p, q):
    rule, at = re.search(r"f\(f\(x\)\) = (.+?)\. What", p)[1], get(r"value of f\(#\)", p)[0]
    a, b = next((a, b) for a in range(1, 10) for b in range(-20, 21) if all(a * (a * x + b) + b == ev(rule, x=x) for x in (0, 1)))
    return is_(a * at + b)


def fn_linear(p, q):
    if "h(" in p:
        a, b, c, u, v0 = get(r"h\(#\) − h\(#\) = #\. .+?h\(#\) − h\(#\)", p)
        return lambda v: value(v) * (a - b) == c * (u - v0)
    (_, y1), (k2, y2) = table_of(q)
    step, z = nums(k2.replace("+ ", ""))[0], get(r"f\(k ([+−] \d+)\)", p)[0]
    z = n(z.replace(" ", "").replace("+", ""))
    return lambda v: (value(v) - n(y1)) * step == (n(y2) - n(y1)) * z


def _roots(a, b, c):
    d = b * b - 4 * a * c
    return 2 if d > 0 else 1 if d == 0 else 0


def _coeffs(expr, var="x", **env):
    f = lambda x: ev(expr, **{var: F(x)}, **env)
    c = f(0)
    a = (f(1) + f(-1) - 2 * c) / 2
    return a, f(1) - a - c, c


def qu_solutions(p, q):
    if "the line y = k" in p:
        a, b, c = _coeffs(re.search(r"graph of y = (.+?) at", p)[1])
        return lambda v: _roots(a, b, c - value(v)) == 1
    lhs = (lines(p)[0] if "\n" in p else re.search(r"equation (.+?) = 0,", p)[1]).split(" = ")[0]
    roots = lambda k: _roots(*_coeffs(lhs, k=k))
    if "exactly one" in p:
        return lambda v: value(v) > 0 and roots(value(v)) == 1
    if "least possible" in p:
        return lambda v: value(v).denominator == 1 and roots(value(v)) == 0 < roots(value(v) - 1)
    return lambda v: value(v) > 0 and roots(value(v)) == 2 > roots(value(v) + 1)


def qu_form(p, q):
    f = re.search(r"defined by f\(x\) = (.+?)\. Each", p)[1]
    a, b, c = _coeffs(f)
    for o in q["choices"]:              # all four are equivalent
        assert _coeffs(o["text"].split(" = ")[1]) == (a, b, c), o
    form = {"mum value": r"f\(x\) = −?\d*\(x [+−] \d+\)² [+−] \d+", "x-intercepts": r"f\(x\) = −?\d*(\(x [+−] \d+\)){2}", "y-intercept": r"f\(x\) = −?\d*x\(x [+−] \d+\) [+−] \d+"}
    want = next(form[k] for k in form if k in p)
    return lambda v: re.fullmatch(want, v) is not None


def qu_roots(p, q):
    lhs = re.search(r"equation (.+?) = 0", p)[1]
    s = get(r"is x = #\.", p)[0]
    if "+ k" in lhs:
        k = -ev(lhs, x=s, k=0)
        return lambda v: value(v) != s and ev(lhs, x=value(v), k=k) == 0
    return lambda v: ev(lhs, x=s, b=value(v)) == 0


def qu_formula(p, q):
    lhs = re.search(r"equation (.+?) = 0", p)[1]
    top, bot = get(r"\(# ± √k\)/#,", p)
    return lambda v: value(v) >= 0 and close(ev(lhs, x=(float(top) + math.sqrt(value(v))) / float(bot)), 0, 1e-6)


def qu_symmetry(p, q):
    if "parabola" in p:
        h, k, s = get(r"vertex at \(#, #\) and crosses the x-axis at x = #\.", p)
        return lambda v: value(v) * (s - h) ** 2 == k * ((s - h) ** 2 - h ** 2)
    a, b, y, k, u = get(r"f\(#\) = f\(#\) = #\. The .+? value of f is #\. What is the value of f\(#\)", p)
    h = (a + b) / 2
    return lambda v: (value(v) - k) * (b - h) ** 2 == (y - k) * (u - h) ** 2


def ex_linked(p, q):
    rel, c, expr = re.search(r"If (.+?) = (\d+), what is the value of (.+?)\?", p).groups()
    a, b = ev(rel, a=1, b=0), ev(rel, a=0, b=1)
    got = set()
    for t in (0.0, 1.0, 2.0):
        s = (float(c) - float(a) * t) / float(b)
        P, op, Q = re.fullmatch(r"(\d+)\^a( · |/)(\d+)\^b", expr).groups()
        got.add(round(float(P) ** t * float(Q) ** (s if "·" in op else -s), 6))
    assert len(got) == 1
    return is_(got.pop())


def ex_solve(p, q):
    m = re.fullmatch(r"If (\d+)\^\((.+?)\) = (\d+)\^\((.+?)\), what is the value of x\?", p)
    if m:
        return lambda v: close(ev(m[2], x=value(v)) * F(math.log(int(m[1]))), float(ev(m[4], x=value(v))) * math.log(int(m[3])))
    lhs, B, e = re.fullmatch(r"If (.+) = (\d+)\^(\d+), what is the value of x\?", p).groups()
    terms = lhs.split(" + ")
    base = int(terms[0].split("^")[0])
    return lambda v: value(v).denominator == 1 and value(v) > 0 and len(terms) * base ** int(value(v)) == int(B) ** int(e)


def ex_rational(p, q):
    roots = {"√": 2, "∛": 3, "∜": 4}
    if "x^k" in p:
        expr = re.search(r"expression (.+?) is equivalent", p)[1]
        parts = [(roots[r], int(e or 1)) for r, e in re.findall(r"([√∛∜])\(?x(?:\^(\d+))?", expr)]
        got = 2.0 ** (parts[0][1] / parts[0][0]) * 2.0 ** ((1 if "·" in expr else -1) * parts[1][1] / parts[1][0])
        return lambda v: close(2.0 ** float(value(v)), got)
    c, e, a, b = get(r"\(#x\^#\)\^\((\d+)/(\d+)\)", p)
    f = lambda x: (float(c) * x ** float(e)) ** (float(a) / float(b))
    A = f(1.0)
    return is_(round(A, 6) + round(math.log(f(2.0) / A, 2), 6))


def ex_radical(p, q):
    if "k√" in p:
        expr, r = re.search(r"expression (.+?) is equivalent to k√(\d+)", p).groups()
        return is_(round(ev(expr) / math.sqrt(int(r)), 6))
    a, op, b = re.search(r"\(√(\d+) ([+−]) √(\d+)\)²", p).groups()
    return is_(round((math.sqrt(int(a)) + (1 if op == "+" else -1) * math.sqrt(int(b))) ** 2, 6))


def _cubic(f):
    """Coefficients x³, x², x, 1 of a polynomial of degree 3 from four values."""
    y = [f(F(x)) for x in (-1, 0, 1, 2)]
    d = y[1]
    b = (y[0] + y[2] - 2 * d) / 2
    a = (y[3] - d - 4 * b - (y[2] - y[0])) / 6
    return a, b, (y[2] - y[0]) / 2 - a, d


def po_match(p, q):
    if "ax +" in p:
        P, Q, M = get(r"\(ax \+ #\)\(bx \+ #\) = #x²", p)
        S = get(r"a \+ b = #", p)[0]
        ab = [(a, S - a) for a in range(1, int(S)) if a * (S - a) == M]
        return lambda v: value(v) in {a * Q + b * P for a, b in ab}
    expr, zero, asked = re.search(r"When (.+?) is expanded, .+?coefficient of (x²|x) is 0\. What is the coefficient of (x²|x)\?", p).groups()
    at = {"x²": 1, "x": 2}
    k = next(k for k in range(-150, 151) if _cubic(lambda x: ev(expr, x=x, k=k))[at[zero]] == 0)
    return is_(_cubic(lambda x: ev(expr, x=x, k=k))[at[asked]])


def po_factors(p, q):
    if "table shows" in p:
        rows = {n(x): n(y) for x, y in table_of(q)}
        off = re.search(r"factor of p\(x\) ([+−] \d+)\?", p)[1]
        zero = [x for x, y in rows.items() if ev(f"t {off}", t=y) == 0]
        return lambda v: any(ev(v, x=x) == 0 for x in zero)
    d = n(re.search(r"bx ([+−] \d+)$", lines(p)[0])[1].replace(" ", "").replace("+", ""))
    r1, r2 = (next(x for x in range(-20, 21) if ev(e, x=x) == 0) for e in re.search(r"Both (.+?) and (.+?) are factors", p).groups())
    third = next(F(r) for r in range(-200, 201) if -r1 * r2 * r == d)
    a = _cubic(lambda x: (x - r1) * (x - r2) * (x - third))[1]
    return is_(a if "value of a?" in p else third)


def po_identity(p, q):
    if "\n" in p:
        (l1, r1), (l2, r2) = (equation(l) for l in lines(p)[:2])
        return lambda v: (lambda y: ev(l1, x=value(v), y=y) == n(r1))(n(r2) - ev(l2, x=value(v), y=0))
    if "x + y" in p:
        s, t = get(r"x \+ y = # and xy = #,", p)
        x, y = next((F(a), s - a) for a in range(-60, 61) if a * (s - a) == t)
        return is_((x - y) ** 2 if "(x − y)²" in p else x * x + y * y)
    left, inside = re.search(r"of x, (.+?) = a\((.+?)\)²", p).groups()
    a, h = _coeffs(left)[0], next(x for x in range(-20, 21) if ev(inside, x=x) == 0)
    # left − a(x − h)² is a line whose slope is b
    return is_((ev(left, x=h + 1) - a) - ev(left, x=h))


def ne_touch(p, q):
    e1, e2 = (l.split(" = ")[1] for l in lines(p)[:2])
    if "k is a constant" in p:
        a, b, c = _coeffs(e1)
        m = ev(e2, x=1, k=0)
        return lambda v: _roots(a, b - m, c - value(v)) == 1
    x = next(F(x) for x in range(-30, 31) if ev(e1, x=x) == ev(e2, x=x))
    return is_(ev(e2, x=x))


def ne_meet(p, q):
    e1, e2 = (l.split(" = ")[1] for l in lines(p)[:2])
    xs = [F(x) for x in range(-30, 31) if ev(e1, x=x) == ev(e2, x=x)]
    assert len(xs) == 2
    return is_(sum(ev(e1, x=x) for x in xs) if "y₁ + y₂" in p else max(xs))


def ne_shared(p, q):
    if "drove" in p:
        D, u, h = get(r"drove # miles .+? speed # miles per hour faster, .+? taken # hours? less", p)
        return lambda v: value(v) > 0 and D / value(v) - D / (value(v) + u) == h
    C, k, cut = get(r"\$# .+? # (?:more|new) .+?\$#", p)
    return lambda v: value(v) > 0 and value(v).denominator == 1 and C / value(v) - C / (value(v) + k) == cut


def ne_formula(p, q):
    lhs, rhs = re.search(r"(?:formula|equation) (\S+) = (.+?) relates", p).groups()
    want = re.search(r"correctly gives (\w) in", p)[1]
    letters = sorted(set(re.findall(r"[A-Za-z]", lhs + rhs)))
    def ok(v):
        for seed in range(6):
            env = {c: random.Random(f"{seed}{c}").uniform(12, 20) for c in letters}
            try:
                env[want] = ev(v.split(" = ")[1], **{c: x for c, x in env.items() if c != want})
                if not close(ev(lhs, **env), ev(rhs, **env), 1e-7):
                    return False
            except (ValueError, ZeroDivisionError):
                return False
        return True
    return ok


def ne_dimension(p, q):
    if "area of" in p:
        A, c = get(r"area of # .+? length is # ", p)
        k, s = NAMES[re.search(r"than (.+?) its width", p)[1]], 1 if " more than" in p else -1
        w = next(w for w in range(1, 200) if w * (k * w + s * c) == A)
        return is_(2 * (w + A / w))
    g, m = get(r"is # greater than .+? numbers is #\.", p)
    a = next(a for a in range(1, 200) if a * (a + g) == m)
    return is_(2 * a + g)


def ex_units(p, q):
    if "By what percent" in p:
        b, h, t = get(r"\(#\)\^\(t/#\) .+? every # (?:hours|days|months|years)\?", p)
        return rounded((float(b) ** float(t / h) - 1) * 100, 1)
    rate, start = get(r"by #% every", p)[0], get(r"It is # at the start", p)[0]
    unit, small = re.search(r"every (\w+)\. .+? \w (\w+) after the start", p).groups()
    per = {("year", "months"): 12, ("day", "hours"): 24, ("hour", "minutes"): 60, ("week", "days"): 7, ("decade", "years"): 10}[unit, small]
    f = lambda t: float(start) * (1 + (1 if "increases" in p else -1) * float(rate) / 100) ** (t / per)
    return lambda v: all(close(ev(v.split(" = ")[1], **{v[2]: float(t)}), f(t), 1e-7) for t in (1, per, 2.5 * per))


def ex_points(p, q):
    if "a · b^x" in p:
        s, A, t, B = get(r"f\(#\) = # and f\(#\) = #,", p)
        b = next(b for b in range(2, 9) if A * b ** int(t - s) == B)
        return lambda v: value(v) * b ** int(s) == A
    if "g(x)" in p:
        a, b, op, k = get(r"f\(x\) = #\(#\)\^x, and g\(x\) = f\(x ([+−]) #\)", p)
        return is_(a * b ** int(k if op == "+" else -k))
    A, B, T, late = get(r"(?:are|has) # .+? and # .+? after # hours\. .+? # hours after the start", p)
    return is_(round(float(A) * float(B / A) ** float(late / T), 6))


def ex_meaning(p, q):
    b, h = get(r"\(#\)\^\(t/#\)", p)
    grown = "doubles" if b == 2 else "triples" if b == 3 else f"increases by {int((b - 1) * 100)}%"
    if "interpretation" in p:
        return lambda v: v.startswith(f"Every {h} ") and v.endswith(f"{grown}.")
    end = get(r"to t = # is", p)[0]
    return lambda v: "multiplied by" in v and nums(v) == [b, end / h]


def rp_chain(p, q):
    if "is what percent" in p:
        x, y = get(r"a is #% .+? b is #%", p)
        return is_(x * (100 + (y if "greater" in p else -y)) / 100)
    if "raised the price" in p:
        up, down, end = get(r"by #%\. .+? by #%, .+? cost \$(\d+(?:\.\d+)?)", p)
        return lambda v: value(v) * (100 + up) * (100 - down) == end * 10000
    up, off, gain = get(r"at #% above .+? takes #% off .+? profit of \$#", p)
    return lambda v: value(v) * (100 + up) * (100 - off) / 10000 - value(v) == gain


def rp_units(p, q):
    if "square yards" in p:
        yd, cover, lb, c = get(r"of # square yards\. Covering # square feet takes # pounds .+?\$# per", p)
        return is_(yd * 9 / cover * lb * c)
    if "gallon" in p:
        v0, mpg, price, H = get(r"constant # miles .+? every # miles\. Fuel costs \$# per gallon\. .+? in # hours", p)
        return is_(v0 * H / mpg * price)
    a, b, h, rate = get(r"measures # meters by # meters and is # meters deep\. .+? at # liters", p)
    return lambda v: value(v) * 60 * rate == a * b * h * 1000


def rp_groups(p, q):
    if p.startswith("Of the"):
        a, b, k = get(r", #% .+? these, #% .+? other # ", p)
        return lambda v: value(v) * a / 100 * (100 - b) / 100 == k
    n1, p1, n2, p2 = nums(p)
    return is_((n1 * p1 + n2 * p2) / (n1 + n2))


def pr_joint(p, q):
    if "worker" in p:
        w, days, x, k = get(r"of # workers .+? in # days\. .+? for # days, # more", p)
        return lambda v: w * x + (w + k) * value(v) == w * days
    m1, n1, h1, m2, n2 = get(r"rate, # .+? make # \w+ in # hours\. How many hours do # of them need to make # ", p)
    return lambda v: m2 * value(v) * n1 == n2 * m1 * h1


def pr_scale(p, q):
    if "map" in p:
        k, s, A = get(r"map, # centimeters stands for # kilometers\. .+? covers # square", p)
        return is_(A * (s / k) ** 2)
    if "model" in p:
        k, given = get(r"is 1/# of .+? (?:volume|area) of # ", p)
        d = 3 if "cubic" in p else 2
        return (lambda v: value(v) * k ** d == given) if "The actual" in p.split("length. ")[1][:12] else is_(given * k ** d)
    a1, a2, P = get(r"areas are # and # square inches\. The perimeter of the \w+ one is # ", p)
    small = min(a1, a2)
    given = small if "of the smaller one is" in p else max(a1, a2)
    assert P ** 2 >= 16 * given and P ** 2 < 20 * given, "no photograph has this area and perimeter"
    return lambda v: value(v) ** 2 * given == P ** 2 * (a1 + a2 - given)


def pr_chain(p, q):
    if "ratio of" in p:
        a, b, c, e, T = get(r"is # to #, and .+? is # to #\. .+? weighs # grams", p)
        return lambda v: value(v) + value(v) * c / e + value(v) * c / e * a / b == T
    a, u, b = get(r"x = k, y = #, and when x = k \+ #, y = #\.", p)
    return lambda v: value(v) != 0 and a / value(v) == b / (value(v) + u)


def da_weighted(p, q):
    rows = {g: (n(a), n(b)) for g, a, b in table_of(q)}
    if "What percent" in p:
        return is_(sum(a * b for a, b in rows.values()) / sum(a for a, _ in rows.values()))
    g, h = re.search(r"in the (\w+) group than in the (\w+) group", p).groups()
    return is_((rows[g][0] * rows[g][1] - rows[h][0] * rows[h][1]) / 100)


def da_budget(p, q):
    T1, T2 = get(r"spent \$# in year 1 and \$# in year 2", p)
    what, way = re.search(r"spent on (\w+) (increase|decrease)", p).groups()
    a, b = next((n(a), n(b)) for k, a, b in table_of(q) if k.lower() == what)
    return is_((T2 * b - T1 * a) / 100 * (1 if way == "increase" else -1))


def _points(q):
    return {F(x): F(str(y)) for x, y in q["stimulus"]["figure"]["lines"][0]["points"]}


def da_line(p, q):
    pts = _points(q)
    if "average rate" in p:
        a, b = get(r"from \w+ # to \w+ #\?", p)
        return lambda v: value(v) * (b - a) == pts[b] - pts[a]
    a, b = get(r"from \w+ # to \w+ #\.", p)
    return lambda v: (value(v) - pts[b]) * (b - a) == (pts[b] - pts[a]) * (10 - b)


def st_mean(p, q):
    if "removed" in p:
        N, M, k, M2 = get(r"mean of # numbers is #\. When # of .+? is #\.", p)
        return lambda v: (N * M - k * value(v)) / (N - k) == M2
    if "skills test" in p:
        N, a, b, c = get(r"of the # people .+? was #, .+? was #\. .+? was #\.", p)
        return lambda v: value(v) > 0 and (N * a + value(v) * b) / (N + value(v)) == c
    N, M, bad, good = get(r"# people and gave their mean as #\. .+? as # instead of #\.", p)
    return rounded((N * M - bad + good) / N, 1)


def st_change(p, q):
    data, said = nums(lines(p)[0]), lines(p)[1].split("Which")[0]
    new = list(data)
    if "each value" in said:
        new = [x + get("by #", said)[0] for x in data]
    elif "removed" in said:
        new.remove(get("value, #, is removed", said)[0])
    else:
        a, b = nums(said)
        new[new.index(a)] = b
    stats = lambda v: {"mean": F(sum(v), len(v)), "median": F(median(v)), "range": max(v) - min(v)}
    a, b = stats(data), stats(new)
    changed = {s for s in a if a[s] != b[s]}
    return lambda v: {s for s in a if s in v} == changed


def st_frequency(p, q):
    at = get(r"number of \w+ is #\.", p)[0]
    def ok(N):
        flat = [n(v) for v, c in table_of(q) for _ in range(int(N) if c == "n" else int(c))]
        return median(flat) == at
    return lambda v: value(v) > 0 and ok(value(v)) and not any(ok(value(v) + t) for t in range(1, 30))


def st_spread(p, q):
    cols = list(zip(*[[n(c) for c in r] for r in table_of(q)]))
    flat = [[v for v, c in zip(cols[0], col) for _ in range(int(c))] for col in cols[1:]]
    m = [sum(f) / len(f) for f in flat]
    s = [sum((v - a) ** 2 for v in f) / len(f) for f, a in zip(flat, m)]
    mean = "The means are equal" if m[0] == m[1] else f"The mean of group {'A' if m[0] > m[1] else 'B'} is greater"
    return lambda v: v.startswith(mean) and f"deviation of group {'A' if s[0] > s[1] else 'B'} is greater" in v


def st_center(p, q):
    known = nums(re.search(r"numbers (.+?) and one more", p)[1])
    N, M = get(r"mean of all # numbers is #\.", p)
    x = next(x for x in range(500) if sum(known) + x == N * M)
    data = known + [x]
    return is_(median(data) if "the median" in p else max(data) - min(data))


def pb_unknown(p, q):
    if "must be added" in p:
        x, y, P = get(r"holds # \w+ \w+ and # .+? is #\?", p)
        return lambda v: (x + value(v)) / (x + y + value(v)) == P
    P, k, Q = get(r"at random is #\. After # .+? is #\.", p)
    return lambda v: value(v) > k and P * value(v) == Q * (value(v) - k)


def pb_groups(p, q):
    N, share, a, b = nums(p)[0], *[n(v) for v in re.findall(r"(\d+)%", p)]
    A = N * share / 100
    x, y = A * a / 100, (N - A) * b / 100
    if re.search(r"If a \w+ (?:that|who) (?:does|did|was) not", p):
        x, y = A - x, N - A - y
    return is_(x / (x + y))


def pb_overlap(p, q):
    N, A, B, none = [v for v in nums(p) if v not in ()][:1] + [n(v) for v in re.findall(r"(?:, |and )(\d+) (?:take|entered|bought)", p)]
    both = next(b for b in range(200) if A + B - b + none == N)
    return is_((B - both) / (N - A) if re.search(r"(?:does|did) not", p) else both / A)


def tw_missing(p, q):
    rows = table_of(q)
    heads = q["stimulus"]["table"]["headers"][1:]
    r, c = next((i, j) for i, row in enumerate(rows) for j, v in enumerate(row[1:]) if v == "n")
    P = get(r"is #\.", p)[0]
    pool = re.search(r"If one of the (.+?) is chosen", p)[1].lower()
    own = {"children": "child"}.get(pool, pool)
    by_row = own.split(" ")[0].rstrip("s") == rows[r][0].lower().split(" ")[0].rstrip("s")
    if not by_row:
        assert own.split(" ")[0].rstrip("s") == heads[c].lower().split(" ")[0].rstrip("s"), (pool, heads[c])
    mate = n(rows[r][2 - c]) if by_row else n(rows[1 - r][1 + c])
    N = next(F(t) for t in range(1, 3000) if F(t) / (t + mate) == P)
    known = sum(n(v) for row in rows for v in row[1:] if v != "n")
    return is_(N if "value of n" in p else known + N)


_IN = {"in grade 9": 0, "in grade 10": 1, "in grade 11": 2, "under 30": 0, "from 30 to 59": 1, "over 59": 2, "in economy": 0, "in standard": 1, "in first": 2}
_DID = {"bus": 0, "car": 1, "walk": 2, "news": 0, "sports": 1, "music": 2, "tea": 0, "coffee": 1, "water": 2}


def tw_union(p, q):
    g = [[n(v) for v in r[1:]] for r in table_of(q)]
    given, asked = re.search(r"If one of the (.+?) is chosen .+? probability that (.+)\?", p).groups()
    row = lambda s: next(i for w, i in _IN.items() if w in s)
    col = lambda s: next(i for w, i in _DID.items() if re.search(rf"\b{w}", s))
    cells = [(i, j) for i in range(3) for j in range(3)]
    if "are not" in given:
        pool, hit = [c for c in cells if c[0] != row(given)], lambda c: c[1] == col(asked)
    else:
        pool, hit = [c for c in cells if c[1] != col(given)], lambda c: c[0] == row(asked)
    return is_(sum(g[i][j] for i, j in pool if hit((i, j))) / sum(g[i][j] for i, j in pool))


def tw_rates(p, q):
    (_, a, x), (_, b, y) = table_of(q)
    a, x, b, y = map(n, (a, x, b, y))
    return lambda v: (b + value(v)) * (a + x) == a * (b + y)


def sp_units(p, q):
    old = re.search(r"scatterplot is y = (.+?), where", p)[1]
    big, small = re.search(r"time in (\w+)\. .+? time in (\w+),", p).groups()
    per = {"weeks": 10080, "days": 1440, "hours": 60, "minutes": 1, "years": 518400, "months": 43200}
    per = {**per, "weeks": 7 * 1440}
    letter = re.search(r"when (\w), the time", p)[1]
    var = re.search(r"and (\w) is the time", p)[1]
    return lambda v: all(ev(v.split(" = ")[1], **{letter: F(t)}) == ev(old, **{var: F(t) * F(per[small], per[big])}) for t in (0, 1, 5))


def sp_residual(p, q):
    x1, y1, x2, y2, x3, r = get(r"points \(#, #\) and \(#, #\)\. .+? x-coordinate #, .+? is # (?:greater|less)", p)
    s = 1 if " greater than the value" in p else -1
    return lambda v: (value(v) - s * r - y1) * (x2 - x1) == (y2 - y1) * (x3 - x1)


def sp_points(p, q):
    fig = q["stimulus"]["figure"]
    (x0, y0), (x1, y1) = fig["lines"][0]["points"]
    gap = {F(pt["x"]): float(pt["y"]) - (y0 + (y1 - y0) * (pt["x"] - x0) / (x1 - x0)) for pt in fig["points"]}
    assert len(gap) == 9 and min(map(abs, gap.values())) > 1
    if "For how many" in p:
        return is_(sum((g > 0) == ("greater than" in p) for g in gap.values()))
    return is_(max(gap, key=lambda x: abs(gap[x])))


def sp_model(p, q):
    rows = [(float(a), float(b)) for a, b in table_of(q)]
    err = lambda v: sum((float(ev(v.split(" = ")[1], x=x)) - y) ** 2 for x, y in rows)
    best = min(err(c["text"]) for c in q["choices"])
    return lambda v: err(v) == best


def si_poll(p, q):
    share, e = get(r"random, #% .+? was # percentage", p)
    want = "more than half" if share - e > 50 else "fewer than half" if share + e < 50 else "does not settle"
    return lambda v: want in v and (want == "does not settle" or v.startswith("It is likely"))


def si_scope(p, q):
    first, rest = p.split(". ", 1)
    sampled, assigned = "chosen at random" in first, "picked by chance, " in rest
    return lambda v: (" caused " in v) == assigned and ("extends to all" in v) == sampled


def si_samples(p, q):
    rows = {f"Sample {a}": n(m) for a, _, m in table_of(q)}
    return is_text((min if "greatest number" in p else max)(rows, key=rows.get))


def is_text(want):
    return lambda v: v == want


def si_bounds(p, q):
    k, N, yes, e = get(r"sample of # of the # .+?, # said .+? is # percentage", p)
    assert abs(float(e) - 196 * math.sqrt(yes / k * (1 - yes / k) / k)) <= 0.5
    s = -1 if "least plausible" in p else 1
    return is_((yes / k + s * e / 100) * N)


def si_estimate(p, q):
    if "not sure" in p:
        k, N, a, b = get(r"sample of # of the # .+?, # said .+?, # said", p)
        return is_(N / k * a - N / k * b)
    if "warehouse" in p:
        N, k, t = get(r"holds # .+? opened # of .+? found # ", p)
        return lambda v: value(v) / N == t / k
    N1, N2, n1, a, n2, b = nums(p)
    return is_(N1 / n1 * a + N2 / n2 * b)


def av_equal(p, q):
    if "Two right circular" in p:
        r, h, R = get(r"radius of # .+? height of # .+? radius of # ", p)
        return lambda v: R * R * value(v) == r * r * h
    if "cone" in p:
        r, h, R = get(r"radius of # inches and a height of # .+? radius of # ", p)
        return lambda v: 3 * R * R * value(v) == r * r * h
    R, r = get(r"radius of # centimeters is partly .+? radius of # ", p)
    return lambda v: 3 * R * R * value(v) == 4 * r ** 3


def av_scaled(p, q):
    if "increased by" in p:
        a, b = get(r"increased by #%, .+? decreased by #%", p)
        change = (1 + a / 100) * (1 - b / 100) * 100 - 100
        return is_(change if "increase?" in p else -change)
    given, k = nums(p)[0], next(NAMES[w] for w in NAMES if f" {w} as long" in p)
    e = k * next(e for e in range(1, 60) if (6 * e * e if "total surface area of cube A is" in p else e ** 3) == given)
    return is_(e ** 3 if "volume of cube B, in" in p else 6 * e * e)


def av_border(p, q):
    if "cut from" in p:
        x, L, W = get(r"sides of # inches .+? measures # inches by # inches", p)
        return is_((L - 2 * x) * (W - 2 * x) * x)
    l, w = get(r"is # \w+ long and # \w+ wide", p)
    if "together cover" in p:
        B = get("cover # square", p)[0]
        return lambda v: value(v) > 0 and (l + 2 * value(v)) * (w + 2 * value(v)) == B
    x = get(r"that is # \w+ wide", p)[0]
    return is_(2 * x * (l + 2 * x) + 2 * x * w)              # two long strips and two short ones


def _on(eq, x, y):
    lhs, rhs = eq.split(" = ")
    return close(ev(lhs, x=float(x), y=float(y)), float(n(rhs)), 1e-7)


def ci_plane(p, q):
    if "any point" in p:
        eq = re.search(r"graph of (.+?) in the", p)[1]
        lhs, c = eq.split(" = ")
        (h, k) = (-F(ev(lhs, x=1, y=0) - 1, 2), -F(ev(lhs, x=0, y=1) - 1, 2))
        r = math.sqrt(n(c) + h * h + k * k)
        pts = [(float(h) + r * math.cos(t * math.pi / 180), float(k) + r * math.sin(t * math.pi / 180)) for t in range(360)]
        assert all(_on(eq, *pt) for pt in pts)
        return is_(round((max if "greatest" in p else min)(pt["x-c" not in p] for pt in pts), 6))
    if "diameter" in p:
        a, b, c, d = get(r"points \(#, #\) and \(#, #\)", p)
        m = ((a + c) / 2, (b + d) / 2)
        turn = [(m[0] - (b - m[1]), m[1] + (a - m[0])), (a, b), (c, d)]       # a quarter turn from one end
        return lambda v: all(_on(v, *pt) for pt in turn)
    if "slope" in p:
        h, k, a, b = get(r"center at \(#, #\)\. .+? point \(#, #\)", p)
        return lambda v: (a - h) + (b - k) * value(v) == 0                    # perpendicular to the radius
    eq = re.search(r"graph of (.+?) in the", p)[1]
    a, x, b, y = get(r"translated # units? to the (\w+) and # units? (\w+)\.", p)
    dx, dy = float(a) * (1 if x == "right" else -1), float(b) * (1 if y == "up" else -1)
    h, k = (next(t for t in range(-20, 21) if s == t) for s in (_center(eq, "x"), _center(eq, "y")))
    r = math.sqrt(float(n(eq.split(" = ")[1])))
    return lambda v: all(_on(v, h + r * math.cos(t) + dx, k + r * math.sin(t) + dy) for t in (0, 1, 2, 4))


def _center(eq, v):
    m = re.search(rf"\({v} ([+−]) (\d+)\)²", eq)
    return int(m[2]) * (1 if m[1] == "−" else -1) if m else 0


def _pi(s):
    return float(value(s)) * math.pi


def ci_radians(p, q):
    t, L = (_pi(v) for v in re.search(r"angle of (\S+) radians .+? length of (\S+) cent", p).groups())
    r = L / t
    return is_(round((L * r / 2 if "area" in p else 2 * math.pi * r) / math.pi, 6))


def ci_sector(p, q):
    deg = get("angle of #°", p)[0]
    given = _pi(re.search(r"(?:area|length) of (\S*π\S*) ", p)[1])
    if "length, in" in p:
        r = math.sqrt(given * 360 / float(deg) / math.pi)
        return is_(round(2 * given / r / math.pi, 6))
    r = given * 180 / math.pi / float(deg)
    return is_(round(given * r / 2 / math.pi, 6))


def ci_chord(p, q):
    if "chord" in p:
        c, d = get(r"is # centimeters long and lies # ", p)
        return is_((c / 2) ** 2 + d ** 2)
    if "tangent" in p:
        a, b = get(r"PA is # inches long, and PO is # ", p)
        return lambda v: (value(v) / 2) ** 2 + a * a == b * b
    a, b = get(r"AC is # feet long and BC is # ", p)
    return lambda v: 4 * value(v) == a * a + b * b


def rt_theorem(p, q):
    if "diagonal" in p:
        P, d = get(r"is # \w+, and its diagonal is # ", p)
        return is_(next(F(a) * (P / 2 - a) for a in range(1, 200) if a * a + (P / 2 - a) ** 2 == d * d))
    if "One leg" in p:
        g, c = get(r"is # \w+ longer .+? is # ", p)
        a = next(a for a in range(1, 200) if a * a + (a + g) ** 2 == c * c)
        return is_(2 * a + g + c)
    x, y, y2, D, side, _ = get(r"points \(#, #\) and \(k, #\) is #, .+? k ([<>]) #\.", p)
    return lambda v: (value(v) - x) ** 2 + (y2 - y) ** 2 == D * D and (value(v) > x) == (side == ">")


def rt_special(p, q):
    if "altitude" in p.lower() and "An altitude" in p:
        h = float(get(r"is #√3", p)[0]) * math.sqrt(3)
        return is_(round(3 * h / math.sin(math.pi / 3), 6))
    if "equilateral" in p:
        s = float(get(r"is # inches", p)[0]) / 3
        return is_(0.5 * s * s * math.sin(math.pi / 3))
    if "rectangle" in p:                    # a trial width of 1, then scaled to the diagonal
        d, k = float(ev(re.search(r"is (\S+) meters", p)[1])), next(NAMES[w] for w in NAMES if f" {w} its width" in p)
        return is_(round(2 * (1 + k) * d / math.hypot(1, k), 6))
    if "square" in p and "diagonal" in p:
        d = float(ev(re.search(r"is (\S+) meters", p)[1]))
        return is_(d * d / 2)
    if "longer leg" in p:
        b = float(ev(re.search(r"is (\S+) cent", p)[1]))
        return is_(b + b * math.tan(math.pi / 6) + b / math.cos(math.pi / 6))
    c = float(get(r"hypotenuse is # ", p)[0])
    return is_(c * c * math.sin(math.pi / 3) * math.cos(math.pi / 3) / 2)


def rt_altitude(p, q):
    if "AC =" in p:
        a, c = get(r"AC = # and AB = #\.", p)
        cos = float(a / c)
        return is_(round(float(a) * cos, 6))
    a, b = get(r"AD = # and DB = #\.", p)
    h = lambda v: value(v) ** 2
    if "length of AC" in p:                 # AC² + BC² = AB², where AC² − BC² = AD² − DB²
        return lambda v: value(v) > 0 and 2 * h(v) == (a + b) ** 2 + a * a - b * b
    return lambda v: value(v) > 0 and 2 * h(v) + a * a + b * b == (a + b) ** 2


def tr_cofunction(p, q):
    if "\n" in p:
        e1, e2 = re.fullmatch(r"sin\((.+?)\)° = cos\((.+?)\)°", lines(p)[0]).groups()
    else:
        e1, e2 = re.search(r"P measures \((.+?)\)°, and sin P = cos\((.+?)\)°", p).groups()
    f = lambda x: math.sin(math.radians(ev(e1, x=x))) - math.cos(math.radians(ev(e2, x=x)))
    fits = lambda x: abs(f(x)) < 1e-9 and 0 < ev(e1, x=x) < 90 and 0 < ev(e2, x=x) < 90
    if "\n" in p:
        return lambda v: fits(value(v))
    x = next(F(t) for t in range(1, 90) if fits(F(t)))
    return is_(90 - ev(e1, x=x))


def tr_ratio(p, q):
    fn, r = re.search(r"(sin|cos|tan) A = (\d+/\d+)", p).groups()
    A = {"sin": math.asin, "cos": math.acos, "tan": math.atan}[fn](float(F(r)))
    if "similar" in p:
        f, at = re.search(r"value of (sin|cos|tan) ([DE])\?", p).groups()
        return lambda v: close(value(v), getattr(math, f)(A if at == "D" else math.pi / 2 - A), 1e-6)
    side, length = re.search(r"(AB|BC|AC) = (\d+)\.", p).groups()
    c = int(length) / {"AB": 1, "BC": math.sin(A), "AC": math.cos(A)}[side]
    a, b = c * math.sin(A), c * math.cos(A)
    return lambda v: close(value(v), a * b / 2 if "area" in p else a + b + c, 1e-6)


def tr_height(p, q):
    a, b = get(r"tan A = # and tan B = #,", p)
    if "cliff" in p:
        d = get(r"standing # feet", p)[0]
        return lambda v: d * a == (d + value(v)) * b
    d = get(r"ground # feet", p)[0]
    return is_(d * a - d * b)


def tr_radian(p, q):
    if "Which angle" in p:
        f, t = re.search(r"same (sine|cosine) as (\S+)\?", p).groups()
        g = math.sin if f == "sine" else math.cos
        return lambda v: abs(g(_pi(v)) - g(_pi(t))) < 1e-9
    a = get(r"P measures #°", p)[0]
    return is_(round(float(a) + math.degrees(_pi(re.search(r"is (\S+) radians", p)[1])), 6))


def an_parallel(p, q):
    e1, e2 = re.search(r"measure \((.+?)\)° and \((.+?)\)°", p).groups()
    whole = [F(t) for t in range(0, 91)]
    if "corresponding" in p:
        x = next(x for x in whole if ev(e1, x=x) == ev(e2, x=x))
        return is_(180 - ev(e1, x=x))
    x = next(x for x in whole if ev(e1, x=x) + ev(e2, x=x) == 180)
    k = get(r"measures #y°", p)[0]
    return lambda v: k * value(v) + ev(e1, x=x) == 180


def _angle(p, a, b):
    """The angle apb, in degrees."""
    u, w = (a[0] - p[0], a[1] - p[1]), (b[0] - p[0], b[1] - p[1])
    return math.degrees(math.acos((u[0] * w[0] + u[1] * w[1]) / math.hypot(*u) / math.hypot(*w)))


def an_triangle(p, q):
    if "ratio" in p:
        r = get(r"ratio # to # to #\.", p)
        part = (max if "greatest" in p else min)(r) * 180 / sum(r)
        return is_(180 - part)
    if "extended" in p:
        a, b, d = re.findall(r"\(([^()]*x[^()]*)\)°", p)
        x = next(F(t) for t in range(1, 100) if ev(a, x=t) + ev(b, x=t) == ev(d, x=t))
        return is_(180 - ev(d, x=x))
    A = math.radians(float(get(r"angle A measures #°", p)[0]))
    if "AB = AC" in p:                      # drawn: A at the origin, C on the x-axis, D where BD = BC
        B, C = (math.cos(A), math.sin(A)), (1.0, 0.0)
        D = (2 * B[0] - 1, 0.0)
        assert D[0] > 0
        return is_(round(_angle(B, (0, 0), D), 6))
    found = set()                           # drawn for two different shapes: the angle is the same
    for share in (0.35, 0.6):
        rest = math.pi - A
        b, c = rest * share, rest * (1 - share)
        x = math.sin(c / 2) / math.sin((b + c) / 2)     # P from B, with BC = 1
        P = (x * math.cos(b / 2), x * math.sin(b / 2))
        found.add(round(_angle(P, (0, 0), (1, 0)), 6))
    assert len(found) == 1
    return is_(found.pop())


def an_similar(p, q):
    if "cross" in p:
        a, d, c = get(r"AE = #, ED = # and BC = #\.", p)
        return lambda v: value(v) * d == (c - value(v)) * a
    if "area" in p:
        a, d, s = get(r"AD = # and DB = #\. .+? is #\.", p)
        return lambda v: (value(v) + s) * a * a == s * (a + d) ** 2
    a, d, e = get(r"AD = #, DB = # and DE = #\.", p)
    return lambda v: value(v) * a == e * (a + d)


def an_polygon(p, q):
    if "times as large" in p:
        k = get(r"is # times", p)[0]
        return lambda v: value(v).denominator == 1 and value(v) > 2 and 180 * (value(v) - 2) / value(v) == k * 360 / value(v)
    d = get(r"measures #° more", p)[0]
    return lambda v: value(v).denominator == 1 and value(v) > 2 and 180 * (value(v) - 2) / value(v) == d + 360 / value(v)


CHECKS = {f.__name__: globals().get(f.__name__) for rows in hard_sat.PLAN.values() for f, *_ in rows}


def passes(q):
    """What the check says of each option (or of the typed answer and two values beside it)."""
    util.set_option_count(4)
    ok = CHECKS[q["family"]](q["prompt"], q)
    if q["question_type"] == "student_produced":
        a = F(q["answer"]["accepted"][0])
        show = lambda v: str(v).replace("-", "−")
        return [bool(ok(show(a)))], [bool(ok(show(a + 1))), bool(ok(show(a - 1)))]
    return [bool(ok(c["text"])) for c in q["choices"] if c["id"] == q["correct_choice"]], [bool(ok(c["text"])) for c in q["choices"] if c["id"] != q["correct_choice"]]


class HardSat(unittest.TestCase):
    def test_every_family_has_a_check(self):
        self.assertEqual([k for k, v in CHECKS.items() if v is None], [])

    def test_counts(self):
        for exam, total in EXAMS.items():
            self.assertEqual(len(generated(exam)), total, exam)

    def test_keys_worked_out_again(self):
        for exam in EXAMS:
            for q in generated(exam):
                right, wrong = passes(q)
                self.assertEqual((right, any(wrong)), ([True], False), (exam, q["family"], q["prompt"], q.get("choices") or q["answer"]))

    def test_many_draws(self):
        """Three hundred draws of every family: they can be built, have four different options,
        pass the audit, and the key holds up."""
        for fn in {f for rows in hard_sat.PLAN.values() for f, *_ in rows}:
            rng, got, tries = random.Random(11), [], 0
            while len(got) < 300:
                tries += 1
                self.assertLess(tries, 3000, f"{fn.__name__} is redrawn too often")
                try:
                    q = fn(rng, "hard")
                except Degenerate:
                    continue
                got.append(dict(q, family=fn.__name__))
            for i, q in enumerate(got):
                self.assertEqual(helpers.body_problems({k: v for k, v in q.items() if k != "family"}), [], q["prompt"])
                bad = {k: v for k, v in automated_checks.run_checks(q).items() if v not in ("pass", "skip")}
                self.assertEqual(bad, {}, q["prompt"])
                if q.get("choices"):
                    texts = [c["text"] for c in q["choices"]]
                    self.assertEqual(len(set(texts)), 4, texts)
                    values = [value(t) for t in texts]
                    if None not in values:
                        self.assertEqual(len({round(float(v), 9) for v in values}), 4, texts)
                if i % 4 == 0:
                    right, wrong = passes(q)
                    self.assertEqual((right, any(wrong)), ([True], False), (fn.__name__, q["prompt"], q.get("choices") or q["answer"]))
            answers = collections.Counter(q["answer"]["value"] if "answer" in q else next(c["text"] for c in q["choices"] if c["id"] == q["correct_choice"]) for q in got)
            self.assertLess(max(answers.values()), 120, fn.__name__)

    def test_shares(self):
        """Typed answers, length and rank of the right answer over the three exams."""
        qs = [q for exam in EXAMS for q in generated(exam)]
        typed = sum(q["question_type"] == "student_produced" for q in qs) / len(qs)
        self.assertTrue(0.17 < typed < 0.33, typed)
        long = short = 0
        rank, mc = collections.Counter(), [q for q in qs if q.get("choices")]
        for q in mc:
            right = next(c["text"] for c in q["choices"] if c["id"] == q["correct_choice"])
            sizes = [len(c["text"]) for c in q["choices"]]
            long += (len(right) == max(sizes)) / sizes.count(max(sizes))
            short += (len(right) == min(sizes)) / sizes.count(min(sizes))
            values = [value(c["text"]) for c in q["choices"]]
            if None not in values:
                rank[sum(v < value(right) for v in values)] += 1
        self.assertTrue(0.15 < long / len(mc) < 0.32 and 0.18 < short / len(mc) < 0.32, (long / len(mc), short / len(mc)))
        self.assertTrue(all(0.15 < rank[i] / sum(rank.values()) < 0.36 for i in range(4)), rank)

    def test_no_question_twice(self):
        """The three exams share families, not questions."""
        seen = collections.Counter((q["prompt"], json.dumps(q.get("stimulus"), sort_keys=True)) for exam in EXAMS for q in generated(exam))
        self.assertEqual([p for (p, _), k in seen.items() if k > 1], [])

    def test_scope(self):
        """What each test leaves out (docs/gaps/psat89.md, docs/gaps/psat.md)."""
        young = " ".join(q["prompt"] for q in generated("psat89"))
        for word in ("radian", "standard deviation", "margin of error", "circle", "sin ", "cos ", "tan ", "no solution", "infinitely", "translated", "parallel", "similar", "sample", "real solution"):
            self.assertNotIn(word, young)
        self.assertNotRegex(young, r"(?<!± )√")          # a root only as a quadratic leaves it: "3 ± √k"
        psat = " ".join(q["prompt"] for q in generated("psat"))
        for word in ("radian", "margin of error", "study"):
            self.assertNotIn(word, psat)
        self.assertNotRegex(psat, r"(sin|cos)\([^)]*\)° = (sin|cos)|\^\(\d+/\d+\)|factors? of")   # the SAT's alone


if __name__ == "__main__":
    unittest.main()
