"""Answers of the types in suite_math.py, worked out from the prompt and the figure alone.

Adds to ``suite_math_solver.SOLVE``; see there. A figure is read as a student reads it: from its
points, bars, boxes and dots, not from the generator's numbers.
"""
from __future__ import annotations

import math
import re
import statistics
from fractions import Fraction as F

from tools.tests.suite_math_solver import ev, ns, pts, same, solve1, solves, table

_REL = {"≤": lambda a, b: a <= b, "≥": lambda a, b: a >= b, "<": lambda a, b: a < b, ">": lambda a, b: a > b}


def _near(a, b, room=0.06):
    return abs(float(a) - float(b)) <= room


def _fig(q):
    return q["stimulus"]["figure"]


def _marked(q):
    return [(F(str(p["x"])), F(str(p["y"]))) for p in _fig(q).get("points", [])]


def _straight(line):
    """Slope and y-intercept of a drawn line. Its ends are rounded to 2 places; both numbers are simple."""
    (x0, y0), (x1, y1) = line["points"][0], line["points"][-1]
    m = F((y1 - y0) / (x1 - x0)).limit_denominator(12)
    return m, F(y0 - float(m) * x0).limit_denominator(3)


def _on(line, x):
    """The height of a drawn curve at x."""
    ps = line["points"]
    for (a, u), (b, v) in zip(ps, ps[1:]):
        if a <= x <= b:
            return u + (v - u) * (x - a) / (b - a) if b > a else u
    return None


def _ints(text):
    return [int(v.replace("−", "-").replace(",", "")) for v in re.findall(r"(?<![\d)])[−-]?\d[\d,]*", text)]


def _rule(text):
    """The right side of an option such as 'f(x) = 2(x + 1)²' as something ev() reads."""
    return text.split("=", 1)[1].strip()


# ------------------------------------------------------------------ lines
@solves("sg_line_context")
def _(q, p):
    m, b = _straight(_fig(q)["lines"][0])
    if "y-intercept" in p:
        start = int(b)
        return lambda o: bool(re.search(rf"(?<!\d){start}(?!\d)", o)) and bool(re.search(r"at first|when ", o))
    if "x-intercept" in p:
        end = -b / m
        return lambda o: re.match(r"(?:After|At x =) (\S+)", o) is not None and re.match(r"(?:After|At x =) (\S+)", o).group(1) == str(end)
    if "What value does" in p or "what value does" in p:
        return m * ns(p.split("x = ")[-1])[0] + b
    return abs(m)


@solves("sg_line_rule")
def _(q, p):
    m, b = _straight(_fig(q)["lines"][0])
    if "perpendicular" in p or "parallel" in p:
        (x, y), slope = pts(p)[0], (-1 / m if "perpendicular" in p else m)
        return y - slope * x
    def fits(o):
        l, r = o.split("=")
        return all(abs(ev(l, x=x, y=m * x + b) - ev(r, x=x, y=m * x + b)) < 1e-9 for x in (F(0), F(1), F(5)))
    return fits


@solves("sg_budget_line")
def _(q, p):
    xi = next(x for x, y in _marked(q) if y == 0)
    yi = next(y for x, y in _marked(q) if x == 0)
    xs, ys = _fig(q)["x_label"].lower(), _fig(q)["y_label"].lower()
    if "What does the point" in p:
        x, y = pts(p)[-1]
        n, one, other = (x, xs, ys) if y == 0 else (y, ys, xs)
        return lambda o: bool(re.search(rf"\b{n} {one}\b", o)) and f"no {other}" in o
    if "Along the line" in p:
        more = ns(p.split("when there are")[1])[0]
        return lambda o: o == f"It goes down by {more * yi / xi}."
    total = {1: xi, 0: yi}
    known = ns(re.sub(r"x of|y of", "", p.split("graph shows")[1]))[0]
    # the thing with the known size is named in 'Each …'
    each = re.search(r"Each ([a-z ]+?) (?:costs|weighs|takes|lasts)", p).group(1).split()
    of_x = xs.split()[0].startswith(each[0][:4]) and (len(each) == 1 or each[0] == xs.split()[0])
    return known * total[1] / total[0] if of_x else known * total[0] / total[1]


@solves("le_meaning")
def _(q, p):
    eq = re.search(r"equation (.+? = [\d,]+)", p).group(1).replace(",", "")
    each, start, total = (int(v) for v in re.match(r"(\d+)x \+ (\d+) = (\d+)", eq).groups())
    asked = re.search(r"What does the (.+?),? stand for", p).group(1)
    if "solution" in asked:
        assert ns(asked)[-1] == F(total - start, each)
        want = "count"
    elif "x" in asked.replace("expression", ""):
        want = "part"
    else:
        want = {start: "start", total: "total"}.get(int(ns(asked)[0]), "each")
    # what a statement talks about, in the words of the four settings
    words = {"count": r"^the (number of|minutes that|days on which)", "each": r"one print|each minute|each of the x days|each day", "start": r"fee|before|on Sunday",
             "part": r"all the prints|in x minutes|days together", "total": r"whole|after x minutes|by the end"}
    def kind(o):
        hits = [k for k, w in words.items() if re.search(w, o)]
        assert len(hits) == 1, (o, hits)
        return hits[0]
    return lambda o: kind(o) == want


@solves("le_constraint")
def _(q, p):
    n = r"(\d[\d,]*)"
    num = lambda v: int(v.replace(",", ""))
    total = num(re.search(rf"exactly {n}", p).group(1))
    if "Which equation models" in p:
        a, b = (num(v) for v in re.findall(rf"(?:burns|takes|costs) {n}", p))
        spots = [(F(total, a), F(0)), (F(0), F(total, b)), (F(1), F(0)), (F(3), F(2))]
        def fits(o):
            l, r = o.replace(",", "").split("=")
            return all((ev(l, x=x, y=y) == ev(r)) == (a * x + b * y == total) for x, y in spots)
        return fits
    a, b, c = (num(v) for v in re.search(rf"{n}x \+ {n}y = {n}", p).groups())
    assert c == total
    xs, ys = re.search(r": x ([a-z ]+?) and y ([a-z ]+?)\.", p).groups()
    if "how many" in p:
        given, known = re.search(r"there were (\d+) ([a-z ]+),", p).groups()
        return F(total - a * int(given), b) if known == xs else F(total - b * int(given), a)
    if "best interpretation" in p:
        thing = ys if re.search(r"interpretation of [\d,]+y", p) else xs
        return lambda o: "together" in o and thing in o
    if "What does this mean" in p:
        (x, y), = pts(p.split("The point")[1])
        assert a * x + b * y == total
        return lambda o: o.startswith(f"With {x} {xs} and {y} {ys}, the total is {total:,} ")
    more = int(re.search(r"x grows by (\d+)", p).group(1))
    return lambda o: o == f"It must fall by {F(a * more, b)}."


@solves("le_solution_count")
def _(q, p):
    eq = next(l for l in p.split("\n") if "=" in l)
    left, right = eq.split("=")
    letter = next((v for v in ("c", "k") if re.search(rf"\b{v} is a constant", p)), None)
    if letter is None:
        f = lambda x: ev(left, x=F(x)) - ev(right, x=F(x))
        slope, at0 = f(1) - f(0), f(0)
        n = "Exactly one" if slope else "Infinitely many" if at0 == 0 else "Zero"
        return lambda o: o == n
    f = lambda x, v: ev(left, x=F(x), **{letter: F(v)}) - ev(right, x=F(x), **{letter: F(v)})
    if "infinitely many" in p or "can c NOT have" in p:
        hit = [F(v, 4) for v in range(-800, 801) if f(0, F(v, 4)) == 0 and f(1, F(v, 4)) == 0]
    else:
        hit = [F(v, 4) for v in range(-800, 801) if f(1, F(v, 4)) - f(0, F(v, 4)) == 0 and f(0, F(v, 4)) != 0]
    assert len(hit) == 1, (eq, hit)
    return hit[0]


@solves("sg_two_lines")
def _(q, p):
    lines = [_straight(line) for line in _fig(q)["lines"]]
    if "(solid line)" in p:
        a, b = lines
        def holds(o):
            n = ns(o)
            if "every number" in o:
                return a == b
            va, vb = a[0] * n[0] + a[1], b[0] * n[0] + b[1]
            if "the same" in o:
                return va == vb
            first, second = re.search(r"([AB]) costs less than \w+ ([AB])", o).groups()
            return (va < vb) if first == "A" else (vb < va)
        return holds
    if len(lines) == 2:
        (m, b), (n, c) = lines
        x = (c - b) / (m - n)
        return lambda o: pts(o) == [(x, m * x + b)]
    m, b = lines[0]
    other = re.search(r"other equation is (.+?)\.", p).group(1)
    l, r = other.split("=")
    f = lambda x: ev(l, x=x, y=m * x + b) - ev(r, x=x, y=m * x + b)
    x = -f(F(0)) / (f(F(1)) - f(F(0)))
    asked = re.search(r"value of ([xy+ ]+)\?", p).group(1).strip()
    return ev(asked, x=x, y=m * x + b)


# ------------------------------------------------------------------ inequalities
def _inside(poly, pt):
    x, y = (float(v) for v in pt)
    hit = False
    for (a, b), (c, d) in zip(poly, poly[1:] + poly[:1]):
        if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a:
            hit = not hit
    return hit


@solves("sg_region")
def _(q, p):
    fig = _fig(q)
    if "Which point is a solution to the system" in p:
        rules = re.findall(r"y ([<>≤≥]) ([^?]+?)(?= and |\?)", p.split("system")[1])
        where = {pt["label"]: (F(str(pt["x"])), F(str(pt["y"]))) for pt in fig["points"]}
        return lambda o: all(_REL[r](where[o][1], ev(e, x=where[o][0])) for r, e in rules)
    region, line = fig["regions"][0]["points"], fig["lines"][0]
    if "Which point is a solution" in p:
        return lambda o: _inside(region, pts(o)[0])
    solid = not line.get("dashed")
    grid = [(x + 0.3, y + 0.1) for x in range(-9, 9, 2) for y in range(-9, 9, 2)]
    m, b = _straight(line)
    def fits(o):
        rel, e = re.match(r"y ([<>≤≥]) (.+)", o).groups()
        on = all(ev(e, x=F(x)) == m * x + b for x in (0, 1, 2))
        return on and (rel in "≤≥") == solid and all(_REL[rel](y, float(ev(e, x=x))) == _inside(region, (x, y)) for x, y in grid if abs(y - float(m * F(x) + b)) > 0.3)
    return fits


@solves("li_table")
def _(q, p):
    if q.get("stimulus"):
        rel, e = re.search(r"y ([<>≤≥]) (.+?), where", p).groups()
        rows = [tuple(F(v.replace("−", "-")) for v in row) for row in table(q)]
        ok = [k for k in range(-400, 401) if all(_REL[rel](y, ev(e, x=x, k=F(k))) for x, y in rows)]
        return F(min(ok) if "least" in p else max(ok))
    left, rel, e = re.search(r"solutions to (.+?) ([<>≤≥]) (.+?)\?", p).groups()
    return lambda o: all(_REL[rel](ev(left, x=x, y=y), ev(e, x=x, y=y)) for x, y in pts(o))


# ------------------------------------------------------------------ parabolas
def _vertex(line):
    ps = line["points"]
    up = ps[0][1] > min(y for _, y in ps) + 1e-9 and ps[-1][1] > min(y for _, y in ps) + 1e-9
    x, y = (min if up else max)(ps, key=lambda t: t[1])
    x2, y2 = min(ps, key=lambda t: abs(t[0] - x - 1))
    return F(round(2 * x), 2), F(round(4 * y), 4), (y2 - y) / (x2 - x) ** 2


@solves("sg_parabola")
def _(q, p):
    h, k, a = _vertex(_fig(q)["lines"][0])
    a = F(round(2 * a), 2)
    f = lambda x: a * (x - h) ** 2 + k
    half = F(round(2 * math.sqrt(-k / a)), 2)
    zeros = [h - half, h + half]
    assert f(zeros[0]) == 0
    if "g(x) = f(x)" in p:
        return k + ev(re.search(r"g\(x\) = f\(x\)(.+?)\. ", p).group(1).replace(" ", ""))
    if "sum of the two values" in p:
        move = ev(re.search(r"g\(x\) = f\(x(.+?)\)\. ", p).group(1).replace(" ", ""))
        return sum(zeros) - 2 * move
    if "is f(x) = 0" in p:
        def says(o):
            n = [F(v) for v in _ints(o)]
            return sorted(n) == zeros and "only" not in o
        return says
    if "Which equation" in p:
        return lambda o: all(ev(_rule(o), x=F(x)) == f(F(x)) for x in range(-4, 5))
    return h if "For what value of x" in p else k


@solves("sg_height")
def _(q, p):
    ps = _marked(q)
    top = max(ps, key=lambda t: t[1])
    start = next(t for t in ps if t[0] == 0)
    land = next(t for t in ps if t[1] == 0)
    if "Which equation defines h" in p:
        return lambda o: all(ev(_rule(o), x=x) == y for x, y in ps)
    if "interpretation of the point" in p:
        x, y = pts(p)[-1]
        want = {start: f"It starts at a height of {y}", top: f"It is highest after {x} second", land: f"It reaches the ground after {x} second"}[(x, y)]
        return lambda o: o.startswith(want)
    c = lambda x: _on(_fig(q)["lines"][0], x)
    def holds(o):
        n = [float(v) for v in ns(o.replace("x = ", ""))]
        if "never again" in o:
            return float(2 * top[0]) > float(land[0])
        if "as high as at the start" in o:
            return _near(c(n[0]), start[1], 0.5)
        ys = [c(n[0] + (n[1] - n[0]) * i / 20) for i in range(21)]
        ups = all(b > a for a, b in zip(ys, ys[1:]))
        downs = all(b < a for a, b in zip(ys, ys[1:]))
        return ups if "rises" in o else downs
    return holds


@solves("sg_line_parabola")
def _(q, p):
    lines = _fig(q)["lines"]
    if len(lines) == 1:
        h, k, a = _vertex(lines[0])
        level = _ints(p.split("y = ")[-1])[0]
        n = 1 if level == k else 2 if (level > k) == (a > 0) else 0
        return lambda o: o == {0: "It has no solutions.", 1: "It has exactly one solution.", 2: "It has exactly two solutions."}[n]
    m, b = _straight(lines[1])
    meet = sorted({x for x in range(-9, 10) if _on(lines[0], x) is not None and _near(_on(lines[0], x), m * x + b)})
    assert len(meet) == 2, meet
    if "Which ordered pair" in p:
        return lambda o: pts(o)[0] in [(x, m * x + b) for x in meet]
    return F(sum(meet))


@solves("q_which_form")
def _(q, p):
    """Zeros, vertex and start are worked out from one form; the right option prints them."""
    rule = _rule(next(c["text"] for c in q["choices"]))
    f = lambda x: ev(rule.replace(",", ""), x=F(x))
    c, u, v = f(0), f(1), f(-1)
    a, b = (u + v) / 2 - c, (u - v) / 2
    h = -b / (2 * a)
    root = F(math.isqrt(int(b * b - 4 * a * c)))
    zeros = {(-b - root) / (2 * a), (-b + root) / (2 * a)}
    assert root * root == b * b - 4 * a * c and all(same(rule.replace(",", ""), _rule(x["text"]).replace(",", "")) for x in q["choices"])
    want = zeros if re.search(r"x-intercepts|prices at which", p) else {h, f(h)} if "price that brings" in p else {f(h)} if re.search(r"(minimum|maximum) value", p) else {c}
    want = {abs(w) for w in want}
    return lambda o: want <= {abs(n) for n in ns(_rule(o))}                # a second form that prints them would be right as well


# ------------------------------------------------------------------ polynomials, rational and exponential functions
@solves("sg_curve")
def _(q, p):
    fig = _fig(q)
    line = fig["lines"][0]
    if "rational function" in p:
        def fits(o):
            e = _rule(o)
            near = [(x, y) for piece in line["segments"] for x, y in piece if abs(y) < 9.9]
            for x, y in near:
                try:
                    if not _near(ev(e, x=x), y, 0.1 + abs(y) * 0.02):
                        return False
                except ZeroDivisionError:
                    return False
            return True
        return fits
    zero = lambda x: _on(line, x) is not None and _near(_on(line, x), 0, 0.15)
    if "must be a factor" in p:
        return lambda o: zero(solve1(o, "0"))
    return lambda o: all(_near(ev(_rule(o), x=x), _on(line, x), 0.05) for x in range(-5, 6) if _on(line, x) is not None)


@solves("sg_exponential")
def _(q, p):
    ps = sorted(_marked(q))
    b = ps[1][1] / ps[0][1]
    a = ps[0][1]
    if "interpretation of the point" in p:
        return lambda o: o == f"At the first measurement the value was {a}."
    if "Which function" in p:
        return lambda o: all(ev(_rule(o), x=x) == y for x, y in ps)
    return a * b ** int(ns(p.split("x = ")[-1])[0])


@solves("ex_which_form")
def _(q, p):
    rule = re.search(r"f\([xt]\) = (.+?)(?:\. [A-Z]|$)", p).group(1)
    letter = "t" if "f(t)" in p else "x"
    e = lambda text, v: float(ev(text, **{letter: v}))
    same_ = lambda o: all(abs(e(_rule(o), v) / e(rule, v) - 1) < 1e-9 for v in (0.0, 1.0, 2.5))
    if letter == "x":
        k = int(re.search(r"value of f\((\d)\)", p).group(1))
        want = ev(rule, x=F(k))
        return lambda o: same_(o) and want in ns(_rule(o))
    # the base is what stands under the exponent that holds t; the exponent must count the asked periods
    per = {"day": 7, "month": 12, "hour": 24, "week": 4, "quarter": 4}
    short = re.search(r"each (\w+)", p).group(1)
    if "in one " in p:
        return lambda o: same_(o) and re.search(r"\)\^t$", o) is not None
    n = int(ns(p.split("There are")[1])[0])
    assert short not in per or n
    return lambda o: same_(o) and o.endswith(f"^({n}t)")


# ------------------------------------------------------------------ data
@solves("sg_dot_plot")
def _(q, p):
    v = [F(x) for x, n in _fig(q)["dots"]["values"] for _ in range(n)]
    assert len(v) == ns(p)[0]
    if "One more" in p:
        n, goal = ns(p.split("mean of all")[1])[:2]
        assert n == len(v) + 1
        return goal * n - sum(v)
    return statistics.median(v) if "median" in p else max(v) - min(v) if "range" in p else sum(v) / len(v)


@solves("sg_histogram")
def _(q, p):
    h = _fig(q)["histogram"]
    edges, counts = h["edges"], h["counts"]
    if "at least" in p:
        low = ns(p.split("at least")[1])[0]
        return sum(c for e, c in zip(edges, counts) if e >= low)
    if "median" in p:
        n = sum(counts)
        middle = {(n + 1) // 2, n // 2 + 1}
        spots, seen = [], 0
        for i, c in enumerate(counts):
            if middle & set(range(seen + 1, seen + c + 1)):
                spots.append(i)
            seen += c
        assert len(spots) == 1
        return lambda o: o == f"{edges[spots[0]]} to {edges[spots[0] + 1]}"
    return F(sum(e * c for e, c in zip(edges, counts)), sum(counts))


@solves("sg_box_plot")
def _(q, p):
    boxes = _fig(q)["boxes"]
    size = lambda b: b["max"] - b["min"]
    if len(boxes) == 1:
        return boxes[0]["median"] if "What is the median" in p else size(boxes[0])
    by = {b["label"]: b for b in boxes}
    a, b = by["A"], by["B"]
    if "Which statement" in p:
        want = f"The median is greater for {'A' if a['median'] > b['median'] else 'B'}, and the range is greater for {'A' if size(a) > size(b) else 'B'}."
        return lambda o: o == want
    who, new, old = re.search(r"greatest value of ([AB]) was recorded wrongly\. It is (\d+), not (\d+)", p).groups()
    assert by[who]["max"] == int(old)
    by[who] = {**by[who], "max": int(new)}
    return abs(size(by["A"]) - size(by["B"]))


def _sd2(v):
    m = F(sum(v), len(v))
    return m, sum((x - m) ** 2 for x in v) / len(v)


@solves("sg_two_spreads")
def _(q, p):
    """Means and squares of the standard deviations, worked out in full; the student compares them by eye."""
    if q["stimulus"].get("table"):
        rows = [[int(c) for c in row] for row in table(q)]
        a, b = ([r[0] for r in rows for _ in range(r[k])] for k in (1, 2))
        assert len(a) == len(b) == ns(p)[0]
    else:
        a = [F(x) for x, n in _fig(q)["dots"]["values"] for _ in range(n)]
        if "Which data set has" in p:
            m, s = _sd2(a)
            def fits(o):
                m2, s2 = _sd2([F(v) for v in o.split(", ")])
                mean = m2 == m if "same mean" in p else m2 > m if "greater mean" in p else m2 < m
                return mean and (s2 == s if "same standard deviation" in p else s2 > s if "greater standard deviation" in p else s2 < s)
            return fits
        c = ns(p.split("data set B")[-1] if "Each value of data set B" in p else p.split("Data set B")[1])
        b = [x + c[0] for x in a] if "Each value of data set B" in p else [a[0] + c[0] * (-1 if "least value is " + str(c[0]) + " less" in p else 1), *a[1:-1], a[-1] + c[1] * (1 if "greatest value is " + str(c[1]) + " greater" in p else -1)]
    (ma, sa), (mb, sb) = _sd2(a), _sd2(b)
    more = lambda x, y: "A" if x > y else "B" if y > x else None
    def says(o):
        first, second = re.fullmatch(r"The (mean of set [AB] is greater|means are equal), and (.+)\.", o).groups()
        m = first[12] if "mean of" in first else None
        s = None if "equal" in second or "so are" in second else re.search(r"of set ([AB])", second).group(1) if "of set" in second else m
        return (m, s) == (more(ma, mb), more(sa, sb))
    return says


@solves("sg_journey")
def _(q, p):
    ps = _fig(q)["lines"][0]["points"]
    parts = {f"from {a} to {b} minutes": F(v - u, b - a) for (a, u), (b, v) in zip(ps, ps[1:])}
    if "stand still" in p:
        return lambda o: parts[o] == 0
    if "fastest" in p:
        return lambda o: parts[o] == max(parts.values())
    return F(ps[-1][1] * 60, ps[-1][0])


@solves("sg_scatter_fit")
def _(q, p):
    ps = [(float(x), float(y)) for x, y in _marked(q)]
    if "best describes" in p:
        mx, my = (statistics.fmean(v) for v in zip(*ps))
        r = sum((x - mx) * (y - my) for x, y in ps) / math.sqrt(sum((x - mx) ** 2 for x, _ in ps) * sum((y - my) ** 2 for _, y in ps))
        assert abs(r) < 0.25 or abs(r) > 0.85
        want = "There is no clear" if abs(r) < 0.25 else "y tends to increase" if r > 0 else "y tends to decrease"
        return lambda o: want in o
    miss = {c["text"]: sum((float(ev(_rule(c["text"]), x=x)) - y) ** 2 for x, y in ps) for c in q["choices"]}
    best = min(miss.values())
    assert all(v == best or v > 8 * best for v in miss.values()), miss     # the others are far off
    return lambda o: miss[o] == best


# ------------------------------------------------------------------ ratios
@solves("rp_derived")
def _(q, p):
    n = ns(p)
    if "What does it cost" in p:
        watts, hours, days, dollars = n[:4]
        return watts / 1000 * hours * days * dollars
    if "population density of" in p:
        return n[0] * n[1]
    return n[0] / n[1] if "What is its population density" in p else n[0] * n[1]


@solves("rp_growth_factor")
def _(q, p):
    n = ns(p)
    if "By what number" in p:
        return 1 + n[0] / 100 if "increases" in p else 1 - n[0] / 100
    if "was multiplied by" in p:
        value = abs(n[0] - 1) * 100
        return lambda o: ns(o)[0] == value
    f = (1 + n[0] / 100) * (1 - n[1] / 100)
    return lambda o: o == f"It {'increased' if f > 1 else 'decreased'} by {float(abs(f - 1) * 100):g}%."


@solves("pr_scaled")
def _(q, p):
    n = ns(p)
    if "If the value of x" in p:
        word, pct = re.search(r"value of x (increases|decreases) by (\d+)%", p).groups()
        return lambda o: o == f"It {word} by {pct}%."
    if "proportional to x" not in p:
        ask = p.split(". ")[-1]
        k = next((v for w, v in (("twice", 2), ("three times", 3), ("four times", 4), ("five times", 5), ("half", F(1, 2)), ("1.5 times", F(3, 2))) if w in ask))
        return n[0] * k
    up, down, then, s = n[0], n[1], n[2], n[3]
    return then * down / up * s


# ------------------------------------------------------------------ geometry and trigonometry
@solves("an_congruent")
def _(q, p):
    T, U = re.search(r"[Tt]riangles? ([A-Z]{3})(?: is congruent to triangle| and) ([A-Z]{3})", p).groups()
    to = dict(zip(U, T))
    if "What is the measure of angle" in p:
        a = {k: int(v) for k, v in re.findall(r"[Aa]ngle ([A-Z]) measures (\d+)°", p)}
        a[T[2]] = 180 - sum(a.values())
        return a[to[re.search(r"angle ([A-Z]), in degrees", p).group(1)]]
    sides = {frozenset(k): F(v.replace("−", "-")) for k, v in re.findall(r"([A-Z]{2}) = ([\d/.]+)", p)}
    if "What is the length of" in p:
        return sides[frozenset(to[c] for c in re.search(r"length of ([A-Z]{2})", p).group(1))]
    pair = lambda side: frozenset(to[c] for c in side)
    if "Which additional fact" in p:
        angle = re.search(r"angle ([A-Z]) is congruent", p, re.I).group(1)
        def enough(o):
            if m := re.fullmatch(r"([A-Z]{2}) = ([A-Z]{2})", o):
                if "congruent?" not in p or pair(m.group(2)) != frozenset(m.group(1)):
                    return False
                given = frozenset(re.search(r"([A-Z]{2}) = [A-Z]{2}", p).group(1))
                return angle in m.group(1) and frozenset(m.group(1)) != given       # side-angle-side
            m = re.fullmatch(r"Angle ([A-Z]) is congruent to angle ([A-Z])", o)
            return bool(m) and to.get(m.group(2)) == m.group(1) != angle
        return enough
    a, b = (sides[frozenset(s)] for s in (T[:2], T[0] + T[2]))
    c, d = (sides[frozenset(s)] for s in (U[:2], U[0] + U[2]))
    k = c / a
    assert d / b == k != 1
    return lambda o: o.startswith(f"{U[1:]} is {float(k):g} times as long as {T[1:]}") and f"angle {T[1]} is congruent to angle {U[1]}" in o


def _circle(eq):
    """Center and square of the radius from a printed equation."""
    left, right = eq.split("=")
    def shift(v):
        m = re.search(rf"\({v} ([+−]) (\d+)\)²", left)
        return 0 if not m else int(m.group(2)) * (-1 if m.group(1) == "+" else 1)
    assert "x" in left and "y" in left
    return F(shift("x")), F(shift("y")), F(right.strip().replace(",", ""))


@solves("ci_moved")
def _(q, p):
    if "ends of a diameter" in p:
        (a, b), (c, d) = pts(p)
        return lambda o: _circle(o) == ((a + c) / 2, (b + d) / 2, ((a - c) ** 2 + (b - d) ** 2) / 4)
    h, k, r2 = _circle(re.search(r"(\(x[^=]*= \d+)", p).group(1))
    if "Which point" in p:
        return lambda o: (pts(o)[0][0] - h) ** 2 + (pts(o)[0][1] - k) ** 2 == r2
    if "same center" in p:
        f = 2 if "twice" in p else 3
        return lambda o: _circle(o) == (h, k, r2 * f * f)
    way = {"right": (1, 0), "left": (-1, 0), "up": (0, 1), "down": (0, -1)}
    for n, w in re.findall(r"(\d+) units?(?: to the)? (right|left|up|down)", p):
        h, k = h + int(n) * way[w][0], k + int(n) * way[w][1]
    return lambda o: _circle(o) == (h, k, r2)


def _val(o):
    return float(ev(o))


@solves("tr_unit_circle")
def _(q, p):
    if "What are the coordinates" in p:
        a = math.radians(int(re.search(r"angle of (\d+)°", p).group(1)))
        return lambda o: all(_near(_val(t), w, 1e-6) for t, w in zip(o.strip("()").split(", "), (math.cos(a), math.sin(a))))
    if "for what value of x" in p:
        fn, a = re.search(r"= (sin|cos) (\d+)°", p).groups()
        f = {"sin": math.sin, "cos": math.cos}[fn]
        hit = [x for x in range(1, 360) if x != int(a) and _near(f(math.radians(x)), f(math.radians(int(a))), 1e-9)]
        assert len(hit) == 1
        return F(hit[0])
    fn, a = re.search(r"value of (sin|cos)\((.+?)\)\?", p).groups()
    want = {"sin": math.sin, "cos": math.cos}[fn](_val(a))
    return lambda o: _near(_val(o), want, 1e-6)


@solves("tr_similar")
def _(q, p):
    T, U = re.search(r"Triangle ([A-Z]{3}) is similar to triangle ([A-Z]{3})", p).groups()
    if m := re.search(r"If (sin|cos|tan) ([A-Z]) = (\d+)/(\d+), what is the value of (sin|cos|tan) ([A-Z])", p):
        assert m.group(1) == m.group(5) and (m.group(2), m.group(6)) == (T[0], U[0])
        return F(int(m.group(3)), int(m.group(4)))
    known = {frozenset(k): F(v) for k, v in re.findall(r"([A-Z]{2}) = (\d+)", p)}
    if len(known) == 3:
        opp, adj, hyp = (known[frozenset(s)] for s in (T[1:], T[0] + T[2], T[:2]))
        fn = re.search(r"value of (sin|cos|tan)", p).group(1)
        return {"sin": opp / hyp, "cos": adj / hyp, "tan": opp / adj}[fn]
    fn, n, d = re.search(r"(sin|cos|tan) [A-Z] = (\d+)/(\d+)", p).groups()
    n, d = int(n), int(d)
    third = math.isqrt(d * d - n * n) if fn != "tan" else math.isqrt(n * n + d * d)
    opp, adj, hyp = {"sin": (n, third, d), "cos": (third, n, d), "tan": (n, d, third)}[fn]
    assert opp * opp + adj * adj == hyp * hyp
    size = {frozenset(U[1:]): opp, frozenset(U[0] + U[2]): adj, frozenset(U[:2]): hyp}
    (side, length), = known.items()
    want = frozenset(re.search(r"length of ([A-Z]{2})", p).group(1))
    return length / size[side] * size[want]

