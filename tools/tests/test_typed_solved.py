"""Typed math questions solved from the prompt (and its table) alone.

``test_typed.py`` works out the keys of the new typed families again and only compares the converted
ones with the multiple-choice question they come from, so a wrong key there would pass. Here every
converted family is solved from what the student reads. The solvers are keyed on the wording: a stem
that no rule knows fails the test, so a new wording needs a rule. Where it can be done, an answer is
found by trying values in the question instead of by the formula of the explanation.

Run from the repo root:  python3 -m unittest tools.tests.test_typed_solved
"""
from __future__ import annotations

import collections
import math
import random
import re
import unittest
from fractions import Fraction as F
from statistics import median

from tools.tests import helpers, suite_math_solver  # noqa: F401  (helpers sets the path)
from content_gen import registry, typed_gen as t, util
from content_gen.math_gen import NAMES

DRAWS = 25
NUM = r"(-?\d+(?:\.\d+)?(?:/\d+)?)"
SUPER = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")


# ------------------------------------------------------------------ reading
def plain(text):
    text = re.sub(r"[²³⁴⁵]", lambda h: "^" + h.group().translate(SUPER), text.replace("−", "-"))
    return re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", text)


def root(v):
    v = F(v)
    if v < 0:
        raise ValueError("the root of a negative number")
    top, bottom = math.isqrt(v.numerator), math.isqrt(v.denominator)
    if top * top != v.numerator or bottom * bottom != v.denominator:
        raise ValueError(f"√{v} is not rational")
    return F(top, bottom)


def val(expression, **names):
    """The exact value of a printed expression, such as "3(x - 2)^2 + 5" or "|2x - 7| - 1"."""
    s = re.sub(r"\|([^|]+)\|", r"abs(\1)", plain(str(expression)))
    tokens = re.findall(r"abs|√|\d+(?:\.\d+)?|[a-zA-Zθ]|[-+*/^()·×÷]", s)
    out, before = [], None
    for tok in tokens:
        opens = tok in ("abs", "√", "(") or tok[0].isalnum()
        if opens and before is not None and (before == ")" or before[-1].isalnum() and before != "abs"):
            out.append("*")
        out.append({"·": "*", "×": "*", "÷": "/", "^": "**", "√": "root"}.get(tok, f"F('{tok}')" if tok[0].isdigit() else tok))
        before = tok
    code = re.sub(r"root(F\('\d+'\))", r"root(\1)", "".join(out))
    code = re.sub(r"\*\*F\('(\d+)'\)", r"**\1", code)
    return F(eval(code, {"__builtins__": {}, "F": F, "abs": abs, "root": root}, {k: F(v) for k, v in names.items()}))  # noqa: S307


def solves(left, right, x, var="x"):
    try:
        return val(left, **{var: x}) == val(right, **{var: x})
    except (ValueError, ZeroDivisionError):
        return False


def linear(left, right, var="x", **env):
    """The one solution of an equation of degree one, found from its values at 0, 1 and 2."""
    gap = lambda v: val(left, **{var: v}, **env) - val(right, **{var: v}, **env)
    a, b = gap(0), gap(1)
    assert gap(2) - b == b - a != 0, (left, right)
    return -a / (b - a)


def roots(left, right="0", var="x", span=range(-130, 131), parts=(1,)):
    """Every solution of an equation among the whole numbers (or halves, thirds, ...) of a span."""
    return sorted({F(n, d) for d in parts for n in span if solves(left, right, F(n, d), var)})


def fractions_too(left, right="0"):
    return roots(left, right, span=range(-400, 401), parts=(1, 2, 3, 4, 5, 6, 7, 8, 9))


def slope(expression, var="x", **env):
    a, b, c = (val(expression, **{var: v}, **env) for v in (0, 1, 2))
    assert b - a == c - b, expression
    return b - a


def the(values):
    values = list(values)
    assert len(values) == 1, values
    return values[0]


def both(values):
    assert len(values) == 2, values
    return values


def rows(q):
    return [[plain(str(c)) for c in r] for r in q["stimulus"]["table"]["rows"]]


def heads(q):
    return q["stimulus"]["table"]["headers"]


def cell(q, row, col):
    return next(r for r in rows(q) if r[0] == row)[heads(q).index(col)]


def less(a, b):
    return None if a is None or b is None else a - b


def body(q):
    """The four cells of a two-way table, blanks filled in from the totals: {(row, column): number}."""
    names, tops = [r[0] for r in rows(q)][:2], heads(q)[1:3]
    known = {(r[0], h): r[i + 1] for r in rows(q) for i, h in enumerate(heads(q)[1:])}
    show = lambda *k: None if known[k] == "?" else F(known[k])
    out = {}
    for i, r in enumerate(names):
        for j, c in enumerate(tops):
            got = {v for v in (show(r, c), less(show(r, "Total"), show(r, tops[1 - j])), less(show("Total", c), show(names[1 - i], c))) if v is not None}
            assert len(got) == 1, (known, r, c, got)
            out[r, c] = got.pop()
    assert sum(out.values()) == F(known["Total", "Total"])
    return out


def lin2(e1, e2, want):
    """The value of ``want`` at the solution of two linear equations in x and y."""
    (l1, r1), (l2, r2) = (e.split(" = ") for e in (e1, e2))
    (a, b), (c, d) = ((val(e, x=1, y=0), val(e, x=0, y=1)) for e in (l1, l2))
    det = a * d - b * c
    x, y = (F(r1) * d - b * F(r2)) / det, (a * F(r2) - F(r1) * c) / det
    assert val(l1, x=x, y=y) == F(r1) and val(l2, x=x, y=y) == F(r2)
    return val(want, x=x, y=y)


def listed(text):
    return [F(v) for v in re.findall(NUM, text)]


def fair(ok, value):
    """The value, once the question has been seen to agree with itself."""
    assert ok, "the question does not agree with itself"
    return value


# ------------------------------------------------------------------ rules: # a number, @ an expression or words
RULES = []


def rule(*patterns):
    """The function is called with the question and what # and @ stand for in the stem."""
    def add(fn):
        for pattern in patterns:
            parts = [NUM if p == "#" else "(.+?)" if p == "@" else re.escape(p) for p in re.split(r"([#@])", pattern)]
            RULES.append((re.compile("".join(parts) + r"\Z", re.S), fn))
        return fn
    return add


def answer(q):
    p = plain(re.sub(rf"\b(?:{'|'.join(NAMES)})\b", "Someone", q["prompt"]))
    p = re.sub(r"\b([Aa])n (?=\d)", r"\1 ", p)
    hits = [(fn, m) for regex, fn in RULES if (m := regex.match(p))]
    if not hits:
        raise AssertionError(f"no rule for: {p}")
    fn, m = hits[0]                              # the more particular wording is listed first
    return F(fn(q, *(F(g) if re.fullmatch(NUM, g) else g for g in m.groups())))


# ---- linear equations
rule("If @ = #, what is the value of @x @?")(lambda q, a, b, c, rest: val(f"{c}x {rest}", x=linear(a, b)))
rule("If @ = #, what is the value of x @?")(lambda q, a, b, rest: val(f"x {rest}", x=linear(a, b)))
rule("If √@ @ = #, what is the value of x?")(lambda q, e, k, c: the(roots(f"√{e} {k}", c, span=range(-900, 901))))
rule("If #^(@) = #, what is the value of x?", "What value of x satisfies #^(@) = #?")(lambda q, b, e, v: linear(e, the(n for n in range(1, 30) if b ** n == v)))
rule("#^x = #\nWhat is the value of x in the equation above?", "If #^x = #, what is the value of x?", "For what value of x is #^x equal to #?")(lambda q, b, v: the(n for n in range(1, 30) if b ** n == v))
rule("In the equation @ = @, what is the value of x?", "What value of x satisfies the equation @ = @?", "What is the solution to the equation @ = @?", "@ = @\nWhat value of x makes the equation true?",
     "@ = @\nWhat is the solution to the given equation?")(lambda q, a, b: linear(a, b))
rule("@ After # @ it has gone # miles, and after # hours it has gone # miles. What is the rate, in miles per hour?",
     "@ After # @ it has printed # pages, and after # minutes it has printed # pages. What is the rate, in pages per minute?",
     "@ After # @ it holds # liters, and after # minutes it holds # liters. What is the rate, in liters per minute?",
     "@ After # @ it is # centimeters tall, and after # weeks it is # centimeters tall. What is the rate, in centimeters per week?")(lambda q, _, a, u, m, b, n: (n - m) / (b - a))
rule("The graph of y = @ in the xy-plane crosses the x-axis at what value of x?")(lambda q, e: linear(e, 0))
rule("What is the y-coordinate of the y-intercept of the graph of y = @ in the xy-plane?", "The line y = @ is graphed in the xy-plane. At what y-value does it cross the y-axis?")(lambda q, e: val(e, x=0))
rule("The line @ = # is graphed in the xy-plane. What is the x-coordinate of its x-intercept?")(lambda q, e, c: linear(e, c, y=0))
rule("The line @ = # is graphed in the xy-plane. What is the y-coordinate of its y-intercept?")(lambda q, e, c: linear(e, c, var="y", x=0))


def line(x1, y1, x2, y2):
    """(slope, value at 0) of the line through two points."""
    m = (y2 - y1) / (x2 - x1)
    return m, y1 - m * x1


rule("Line k contains the points (#, #) and (#, #). What is the slope of line k?", "What is the slope of the line that passes through the points (#, #) and (#, #) in the xy-plane?",
     "In the xy-plane, a line passes through (#, #) and (#, #). What is the slope of the line?")(lambda q, *v: line(*v)[0])
rule("A line in the xy-plane passes through the points (#, #) and (#, #). What is the y-coordinate of the y-intercept of the line?")(lambda q, *v: line(*v)[1])
rule("A line in the xy-plane passes through the points (#, #) and (#, #). What is the x-coordinate of the x-intercept of the line?")(lambda q, *v: -line(*v)[1] / line(*v)[0])


def slant(how, lhs):
    m = -val(lhs, x=1, y=0) / val(lhs, x=0, y=1)
    return {"parallel": m, "perpendicular": -1 / m}[how]


rule("What is the slope of a line that is @ to the graph of @ = # in the xy-plane?", "In the xy-plane, line ℓ is @ to the line @ = #. What is the slope of line ℓ?")(lambda q, how, lhs, c: slant(how, lhs))
rule("The point (k, #) lies on the graph of @ = # in the xy-plane. What is the value of k?")(lambda q, y, lhs, c: linear(lhs, c, y=y))
rule("The point (#, k) lies on the graph of @ = # in the xy-plane. What is the value of k?")(lambda q, x, lhs, c: linear(lhs, c, var="y", x=x))

# ---- linear inequalities
HOLDS = {"<": lambda a, b: a < b, ">": lambda a, b: a > b, "≤": lambda a, b: a <= b, "≥": lambda a, b: a >= b}


def extreme(which, lhs, sign, c):
    good = [x for x in range(-400, 401) if HOLDS[sign](val(lhs, x=x), c)]
    pick = {"greatest": max, "least": min}[which](good)
    return fair(abs(pick) < 400, pick)


for _s in HOLDS:
    rule(f"What is the @ integer value of x that satisfies @ {_s} #?")(lambda q, which, lhs, c, s=_s: extreme(which, lhs, s, c))
    rule(f"If @ {_s} #, what is the @ possible integer value of x?")(lambda q, lhs, c, which, s=_s: extreme(which, lhs, s, c))
rule("How many integer values of x satisfy # ≤ @ ≤ #?")(lambda q, a, e, b: sum(a <= val(e, x=x) <= b for x in range(-300, 301)))
rule("How many integer values of x satisfy # < @ ≤ #?")(lambda q, a, e, b: sum(a < val(e, x=x) <= b for x in range(-300, 301)))
most = lambda ok: max(n for n in range(5000) if ok(n))
rule("Someone has $# and wants to buy as many @ as possible at $# each. What is the greatest number of @ Someone can buy?")(lambda q, have, a, each, b: fair(a == b, most(lambda n: n * each <= have)))
rule("A car rental costs $# plus $# per day. Someone can spend at most $#. What is the maximum number of whole days Someone can rent the car?")(lambda q, fee, day, have: most(lambda n: fee + n * day <= have))
rule("A club sells T-shirts for $# each. Each shirt costs $# to make, and the club paid $# for a printing setup. What is the least number of shirts the club must sell to make a profit of at least $#?")(
    lambda q, price, cost, setup, goal: next(n for n in range(9999) if n * (price - cost) - setup >= goal))


def modeled(var, fee, each, have, lhs, c):
    """The greatest count the words allow; the inequality printed with them must say the same."""
    return fair(c == have and all(val(lhs, **{var: n}) == fee + n * each for n in (0, 1, 7)), most(lambda n: fee + n * each <= have))


rule("A club pays $# to rent a hall and $# per attendee for food, with a total budget of at most $#. Based on the inequality @ ≤ #, what is the greatest number of attendees possible?")(lambda q, *v: modeled("n", *v))
rule("A caterer charges $# per guest and a setup fee of $#. Someone can spend at most $#. Based on the inequality @ ≤ #, what is the greatest number of guests possible?")(lambda q, each, fee, *v: modeled("g", fee, each, *v))
rule("A ride-share costs $# plus $# per mile. Someone has budgeted at most $# for the trip. Based on the inequality @ ≤ #, what is the greatest whole number of miles possible?")(lambda q, *v: modeled("m", *v))

# ---- systems and word problems
rule("In the xy-plane, the lines y = @ and y = @ intersect at a single point. What is the x-coordinate of that point?",
     "y = @\ny = @\nThe graphs of the equations above intersect at the point (x, y). What is the value of x?")(lambda q, a, b: linear(a, b))
bigger = lambda total, gap: the(a for a in (F(n, 2) for n in range(-2000, 2001)) if a - (total - a) == gap)
rule("The sum of two numbers is # and their difference is #. What is the larger number?",
     "Someone works two jobs. One week, Someone worked # hours in all, working # more hours at the first job than at the second. How many hours did Someone work at the first job?")(lambda q, s, d: bigger(s, d))
rule("The sum of two numbers is #, and their difference is #. What is the smaller number?")(lambda q, s, d: s - bigger(s, d))
rule("The system of equations @ = # and @ = # has solution (x, y). What is the value of @?", "@ = #\n@ = #\nIf (x, y) is the solution to the system of equations above, what is the value of @?",
     "@ = #\n@ = #\nWhat is the value of @ for the solution (x, y) of the system above?")(lambda q, a, m, b, n, want: lin2(f"{a} = {m}", f"{b} = {n}", want))
second = lambda n, low, high, total: the(k for k in range(int(n) + 1) if high * k + low * (n - k) == total)      # how many of the second kind
rule("A theater sold # tickets for a show. Adult tickets cost $# and child tickets cost $#, and the total collected was $#. How many adult tickets were sold?")(lambda q, n, adult, child, total: second(n, child, adult, total))
rule("A food truck sells drinks for $# and meals for $#. In one hour it sold # items for a total of $#. How much money, in dollars, came from meals?")(lambda q, drink, meal, n, total: meal * second(n, drink, meal, total))
rule("Someone packs # boxes for shipping. Small boxes weigh # kg each and large boxes weigh # kg each, and the whole shipment weighs # kg. How many large boxes are in the shipment?")(lambda q, *v: second(*v))
rule("A jar contains # coins, all quarters and dimes, worth $# in total. How many quarters are in the jar?")(lambda q, n, dollars: second(n, 10, 25, dollars * 100))
rule("Someone jogged at # miles per hour and then cycled at # miles per hour, covering # miles in # hours. How many miles did Someone cycle?")(
    lambda q, jog, ride, miles, hours: the(ride * h for h in (F(n, 60) for n in range(int(hours * 60) + 1)) if ride * h + jog * (hours - h) == miles))


def matched(a, m, b, n, letter, same):
    """The value of the constant for which the two equations are one line, or parallel and apart."""
    x, y = val(a, x=1, y=0), val(a, x=0, y=1)
    times = val(b, x=1, y=0, **{letter: 0}) / x
    return fair((n == times * m) == same, the(k for k in range(-300, 301) if val(b, x=0, y=1, **{letter: k}) == times * y))


rule("@ = #\n@ = #\nIn the system of equations above, k is a constant. If the system has infinitely many solutions, what is the value of k?")(lambda q, *v: matched(*v, "k", True))
rule("@ = #\n@ = #\nIn the system of equations above, p is a constant. For what value of p does the system have no solution?")(lambda q, *v: matched(*v, "p", False))
rule("@ = #\npx + qy = #\nIn the system of equations above, p and q are constants. If the system has infinitely many solutions, what is the value of p + q?")(lambda q, a, m, n: val(a, x=1, y=1) * n / m)
rule("Three consecutive integers have a sum of #. What is the greatest of them?", "The sum of three consecutive integers is #. What is the largest of the three integers?")(
    lambda q, s: the(n + 2 for n in range(-999, 999) if n + n + 1 + n + 2 == s))
rule("The sum of three consecutive even integers is #. What is the smallest of the integers?")(lambda q, s: the(n for n in range(-998, 999, 2) if n + n + 2 + n + 4 == s))
rule("The sum of the squares of two consecutive odd integers is #. What is the larger integer, if both are positive?")(lambda q, s: the(n + 2 for n in range(1, 999, 2) if n * n + (n + 2) ** 2 == s))
HOURS = [F(n, 60) for n in range(1, 3000)]
rule("A bus travels # miles at a constant speed of # miles per hour. How many hours does the trip take?")(lambda q, d, v: the(h for h in HOURS if v * h == d))
rule("A train travels at a constant speed of # miles per hour. How many miles does it travel in # hours?")(lambda q, v, h: v * h)
rule("A cyclist covers # kilometers in # hours at a constant speed. What is the speed, in kilometers per hour?")(lambda q, d, h: d / h)
rule("Someone buys # sandwiches at $# each and pays with a $# bill. How much change, in dollars, does Someone receive?")(lambda q, n, each, bill: bill - sum([each] * int(n)))
rule("Someone and Someone start # miles apart and drive toward each other, at # and # miles per hour. After how many hours do they meet?")(lambda q, d, u, v: the(h for h in HOURS if u * h == d - v * h))
rule("Two cars leave the same point at the same time and travel in opposite directions, one at # miles per hour and the other at # miles per hour. After how many hours will they be # miles apart?")(
    lambda q, u, v, d: the(h for h in HOURS if u * h + v * h == d))
rule("Two trains leave stations # miles apart at the same time and travel toward each other on parallel tracks at # and # miles per hour. How many miles from the first train's station do they pass each other?")(
    lambda q, d, u, v: the(x for x in range(1, int(d)) if F(x) / u == (d - x) / v))
rule("@ charges a flat fee of $# plus a fixed rate per @. A job of # @ cost $#. What is the rate per @, in dollars?")(lambda q, who, fee, one, n, many, total, again: the(r for r in range(1, 999) if fee + n * r == total))
rule("Two @ quote prices for the same job. The first charges $# plus $# per @; the second charges $# plus $# per @. For how many @ would the two quotes be equal?")(
    lambda q, who, f1, r1, u, f2, r2, w, many: the(h for h in range(1, 999) if f1 + r1 * h == f2 + r2 * h))


@rule("Someone is @ as old as Someone. The difference between their ages is # years. How old is Someone?")
def younger(q, times, d):
    old, young, asked = re.fullmatch(r"(\w+) is .* as old as (\w+)\. .* How old is (\w+)\?", q["prompt"]).groups()
    k = 2 if times == "twice" else int(times.split()[0])
    x = the(n for n in range(1, 200) if k * n - n == d)
    return {young: x, old: k * x}[asked]


@rule("Someone starts @ at # miles per hour. @ later, Someone starts cycling along the same route at # miles per hour. How many minutes after Someone starts does Someone catch up to Someone?")
def catch(q, how, slow, late, fast):
    first, then, a, b, c = re.search(r"^(\w+) starts .* later, (\w+) starts .* after (\w+) starts does (\w+) catch up to (\w+)\?", q["prompt"]).groups()
    hours = {"One hour": 1, "Two hours": 2}[late]
    return fair((a, b, c) == (then, then, first), the(m for m in (F(n, 2) for n in range(1, 4000)) if fast * m / 60 == slow * (m / 60 + hours)))


rule("Someone can paint a fence in # hours, and Someone can paint the same fence in # hours. Working together at these rates, how many hours would it take them to paint the fence?",
     "A large printer finishes a job in # minutes and a smaller printer finishes the same job in # minutes. If both printers work on the job together, how many minutes does it take?",
     "One pump can fill a pool in # hours, and a second pump can fill the same pool in # hours. Working together at these rates, how many hours would the two pumps take to fill the pool?")(
    lambda q, a, b: next(x for x in [a * b / (a + b)] if x / a + x / b == 1))


# ---- absolute value
def two(e, c, k=0):
    """Both solutions of |e| + k = c, from where the inside is 0 and how fast it changes."""
    mid, reach = linear(e, 0), (F(c) - F(k)) / abs(slope(e))
    out = [mid - reach, mid + reach]
    return fair(reach > 0 and all(val(f"|{e}|", x=x) + F(k) == F(c) for x in out), out)


rule("If |@| = #, what is the least possible value of x?")(lambda q, e, c: min(two(e, c)))
rule("If |@| = #, what is the greatest possible value of x?", "What is the larger solution to the equation |@| = #?")(lambda q, e, c: max(two(e, c)))
rule("If |@| = #, what is the sum of all possible values of x?")(lambda q, e, c: sum(two(e, c)))
rule("If |@| @ = #, what is the greater solution?")(lambda q, e, k, c: max(two(e, c, val(k))))
rule("If |@| @ = #, what is the sum of the solutions?")(lambda q, e, k, c: sum(two(e, c, val(k))))


def turn(e, which):
    """(x, value) where a function that turns once has its least or greatest value, among whole x."""
    pick = {"minimum": min, "maximum": max}[which]
    y, x = pick((val(e, x=x), F(x)) for x in range(-60, 61))
    return fair(abs(x) < 60 and sum(val(e, x=v) == y for v in range(-60, 61)) == 1, (x, y))


rule("The function f is defined by f(x) = @. What is the @ value of f(x)?", "The function f is defined by f(x) = @. What is the @ value of f?")(lambda q, e, w: turn(e, w)[1])
rule("What is the @ value of f(x) = @?")(lambda q, w, e: turn(e, w)[1])
rule("For what value of x does f(x) = @ reach its @ value?", "The function f is defined by f(x) = @. At what value of x does f reach its @?")(lambda q, e, w: turn(e, w)[0])
rule("The graph of y = @ in the xy-plane crosses the x-axis at two points. What is the sum of the x-coordinates of these points?")(lambda q, e: sum(both(roots(e, span=range(-200, 201)))))
rule("The temperature changed from #° to #°. By how many degrees did it change (as a positive number)?", "The temperature changed from #° to #°. By how many degrees did it change?",
     "On a number line, what is the distance between the points # and #?")(lambda q, a, b: max(a, b) - min(a, b))
rule("If x = #, what is the value of |@| @?")(lambda q, x, e, k: val(f"|{e}| {k}", x=x))
rule("If a = # and b = #, what is the value of @?")(lambda q, a, b, e: val(e, a=a, b=b))
rule("How many integer values of x satisfy |@| ≤ #?", "How many integers x satisfy the inequality |@| ≤ #?")(lambda q, e, c: sum(val(f"|{e}|", x=x) <= c for x in range(-300, 301)))
rule("@ within # @ of # @. What is the greatest acceptable @, in @?")(lambda q, lead, tol, u, mid, w, what, unit: fair(u == w == unit, mid + tol))

# ---- functions
rule("The table gives selected values of the function f. What is the value of f(#)?")(lambda q, x: the(F(r[1]) for r in rows(q) if F(r[0]) == x))
rule("The table gives selected values of the function f. For what value of x is f(x) = #?")(lambda q, y: the(F(r[0]) for r in rows(q) if F(r[1]) == y))


@rule("The table gives values of the linear function f. What is the value of f(#)?")
def along(q, x):
    pts = [tuple(map(F, r)) for r in rows(q)]
    m, b = line(*pts[0], *pts[1])
    return fair(all(m * u + b == v for u, v in pts) and x not in [u for u, _ in pts], m * x + b)


rule("The function f is defined by f(x) = @/@. For what value of x is f(x) undefined?")(lambda q, a, b: the(x for x in range(-99, 100) if val(b, x=x) == 0 != val(a, x=x)))
rule("The function f is defined by f(x) = @. For what value of x is f(x) = #?")(lambda q, e, c: the(roots(e, c)))
rule("The graph of f(x) = @ in the xy-plane passes through the point (#, #). What is the value of the constant k?")(lambda q, e, x, y: linear(e, y, var="k", x=x))
rule("The function f is defined by f(x) = @. If f(x) = #, what is the value of x?")(lambda q, e, c: linear(e, c))
rule("What is the zero of the function f(x) = @?")(lambda q, e: linear(e, 0))
rule("The function f is defined by f(x) = @. What is the greatest value of x for which f(x) = #?")(lambda q, e, c: max(both(roots(e, c))))
rule("The functions f and g are defined by f(x) = @ and g(x) = @. What is the value of f(g(#))?")(lambda q, f, g, x: val(f, x=val(g, x=x)))
rule("The function f is defined by f(x) = @, and the function g is defined by g(x) = f(@) @. What is the value of g(#)?")(lambda q, f, inner, k, x: val(f, x=val(inner, x=x)) + val(k))
rule("The function f is defined by f(x) = @. What is the average rate of change of f over the interval from x = # to x = #?",
     "If f(x) = @, what is the average rate of change of f between x = # and x = #?")(lambda q, e, a, b: (val(e, x=b) - val(e, x=a)) / (b - a))


@rule("The function f is defined by f(x) = ax^2 + bx + c, where a, b, and c are constants. If f(#) = #, f(#) = #, and f(#) = #, what is the value of @?")
def three_points(q, x0, y0, x1, y1, x2, y2, which):
    fits = [(a, b, y0 - a * x0 * x0 - b * x0) for a in range(-30, 31) for b in range(-60, 61)]
    return dict(zip("abc", the(v for v in fits if all(v[0] * x * x + v[1] * x + v[2] == y for x, y in ((x1, y1), (x2, y2))))))[which]


# ---- quadratics
rule("What is the positive solution to @ = 0?")(lambda q, e: the(x for x in roots(e) if x > 0))
rule("If x^2 = # and x > 0, what is the value of x?")(lambda q, c: the(x for x in roots("x^2", c) if x > 0))
rule("If x^2 = #, what is the greater of the two solutions?")(lambda q, c: max(both(roots("x^2", c))))
rule("The graph of y = @ in the xy-plane has x-intercepts at x = p and x = q. What is the value of p + q?")(lambda q, e: sum(both(roots(e))))
rule("The graph of y = @ in the xy-plane crosses the y-axis at (0, c). What is the value of c?")(lambda q, e: val(e, x=0))
ASKED = {"product of the solutions": lambda v: v[0] * v[1], "sum of the solutions": sum, "greater of the two solutions": max, "lesser of the two solutions": min}
rule("What is the @ to the equation @ = 0?", "What is the @ to @ = 0?")(lambda q, ask, e: ASKED[ask](both(fractions_too(e))))
rule("Two consecutive positive integers have a product of #. What is the greater of the two?", "The product of two consecutive positive integers is #. What is the larger integer?")(
    lambda q, p: the(n + 1 for n in range(1, 999) if n * (n + 1) == p))
rule("The sum of the squares of two consecutive positive integers is #. What is the smaller integer?", "If n and n + 1 are positive integers with n^2 + (n + 1)^2 = #, what is n?")(
    lambda q, s: the(n for n in range(1, 999) if n * n + (n + 1) ** 2 == s))
rule("If @^2 = #, what is the greatest possible value of x?")(lambda q, e, c: max(both(roots(f"{e}^2", c))))


def bends(e):
    """a, b and c of ax² + bx + c, from its values."""
    p, z, n = (val(e, x=v) for v in (1, 0, -1))
    a, b = (p + n) / 2 - z, (p - n) / 2
    return fair(val(e, x=5) == 25 * a + 5 * b + z, (a, b, z))


def how_many(q, e):
    a, b, c = bends(e)
    d = b * b - 4 * a * c
    return 1 + (d > 0) - (d < 0)


rule("In the equation x^2 + kx + # = 0, k is a positive constant. If the equation has exactly one real solution, what is the value of k?")(lambda q, c: the(k for k in range(1, 400) if k * k == 4 * c))
rule("How many distinct real solutions does @ = 0 have?", "@ = 0\nHow many distinct real solutions does the equation above have?")(how_many)
BALL = "A ball is thrown upward, and its height above the ground, in feet, t seconds after it is thrown is given by h(t) = @. "
rule(BALL + "What is the maximum height, in feet, the ball reaches?")(lambda q, e: max(val(e, t=F(n, 32)) for n in range(1000)))
rule(BALL + "After how many seconds does the ball hit the ground?")(lambda q, e: the(F(n, 32) for n in range(1, 1000) if val(e, t=F(n, 32)) == 0))
rule("The function f is defined by f(x) = @. When f(x) is written in the form a(x - h)^2 + k, what is the value of k?")(lambda q, e: val(e, x=-bends(e)[1] / 2 / bends(e)[0]))
rule("A rectangular garden measures # feet by # feet and is surrounded by a path of uniform width. If the garden and path together cover # square feet, what is the width of the path, in feet?")(
    lambda q, a, b, s: the(F(n, 2) for n in range(1, 200) if (a + n) * (b + n) == s))

# ---- exponents, radicals, polynomials, other equations
rule("What is the value of #^(@)/#^(@)?")(lambda q, b, e, c, f: the({b ** int(val(e, x=x)) / c ** int(val(f, x=x)) for x in (3, 4, 9)}))
rule("What is the value of √# × √#?", "What is the value of √# · √#?")(lambda q, a, b: root(a * b))
rule("In the expansion of @, what is the coefficient of x?", "If @ is written in the form px^2 + qx + r, what is the value of q?")(lambda q, e: bends(e)[1])
rule("In the expansion of @, what is the constant term?")(lambda q, e: bends(e)[2])
rule("What is the value of @ when x = #?")(lambda q, e, x: val(e, x=x))
rule("If x = #, what is the value of (@)^2?")(lambda q, x, e: val(e, x=x) ** 2)
zeros = lambda e: [x for x in range(-60, 61) if val(e, x=x) == 0]
rule("What is the sum of the zeros of the function f(x) = @?")(lambda q, e: fair(len(zeros(e)) == 3, sum(zeros(e))))
rule("How many distinct real zeros does the function f(x) = @ have?")(lambda q, e: len(zeros(e)))
rule("The polynomial p(x) = @, where k is a constant, has (x @) as a factor. What is the value of k?")(lambda q, e, r: linear(e, 0, var="k", x=-val(r)))


@rule("When @ is expanded and written in standard form, what is the @?")
def coefficient(q, e, which):
    """A coefficient of a cubic, from its values (differences)."""
    v = [val(e, x=x) for x in range(4)]
    third = (v[3] - 3 * v[2] + 3 * v[1] - v[0]) / 6
    square = (v[2] - 2 * v[1] + v[0] - 6 * third) / 2
    return {"coefficient of x^2": square, "coefficient of x": v[1] - v[0] - square - third, "constant term": v[0]}[which]


@rule("What is the remainder when @ is divided by (x @)?")
def remainder(q, e, r):
    a, b, c = bends(e)
    r = val(r)
    top = a, b - a * r                                   # e = (x + r)(first x + second) + what is left
    left = c - top[1] * r
    return fair(all(val(e, x=x) == (x + r) * (top[0] * x + top[1]) + left for x in (3, 7, -5)), left)


def quotient(q, top, under, c):
    """The one x, whole or a simple fraction, that makes top / under equal to c."""
    tries = {F(n, d) for d in (1, 2, 3, 5) for n in range(-99, 100)}
    return the(x for x in tries if val(under, x=x) and val(top, x=x) / val(under, x=x) == c)


rule("What value of x satisfies #/@ = #?", "What value of x satisfies @ / @ = #?")(quotient)
rule("What value of x satisfies √@ = #?")(lambda q, e, c: the(roots(f"√{e}", c, span=range(-500, 501))))
rule("The system y = @ and y = @ has two solutions (x, y). What is the value of y at the solution with the greater x-value?")(lambda q, a, b: val(b, x=max(both(roots(a, b)))))
rule("What is the solution of x^2/(x @) = @/(x @)?")(
    lambda q, r, e, s: the(x for x in range(-99, 100) if x + val(r) and x + val(s) and F(x * x) / (x + val(r)) == val(e, x=x) / (x + val(s))))
rule("What is the sum of the positive solutions of @ = 0?")(lambda q, e: fair(len(roots(e)) == 4, sum(x for x in roots(e) if x > 0)))

# ---- exponential change
STEP = {"doubles": F(2), "triples": F(3), "quadruples": F(4), "halves": F(1, 2), "is cut to one-third": F(1, 3), "is cut to one-quarter": F(1, 4)}


def steps(start, word, n):
    for _ in range(int(n)):
        start *= STEP[word]
    return start


rule("There are # @, and the number @ each @. How many @ are there after # @?")(lambda q, a, what, word, one, again, n, many: fair(many == one + "s", steps(a, word, n)))
for _w in STEP:
    rule(f"A population of # @ {_w} every @. How many will there be after # @?")(lambda q, a, what, one, n, many, w=_w: fair(many == one + "s", steps(a, w, n)))
rule("A count of # @ is multiplied by # every @. After how many @ will the count first reach #?")(lambda q, a, what, b, one, many, goal: next(n for n in range(60) if a * b ** n >= goal))
rule("A radioactive sample has a half-life of # @: every # @, half of it decays. If the sample starts at # grams, how many grams remain after # @?")(
    lambda q, h, u, h2, u2, a, n, u3: fair(h == h2 and u == u2 == u3 and (n / h).denominator == 1, steps(a, "halves", n / h)))

# ---- percents, ratios, units, proportions
for _w in STEP:
    rule(f"The number of @ is # and {_w} every @. How many will there be after # @?")(lambda q, what, a, one, n, many, w=_w: fair(many == one + "s", steps(a, w, n)))
rule("What is #% of #?")(lambda q, p, n: n * p / 100)
rule("A store has # items in stock, and #% of them are on sale. How many items are on sale?", "Of the # students at a school, #% ride the bus. How many students ride the bus?")(lambda q, n, p: n * p / 100)
rule("Among the @, the ratio of @ to @ is #:#. If there are # @, how many @ are there?")(lambda q, whole, x, y, a, b, n, known, asked: fair((known, asked) == (y, x), n * a / b))
rule("Among the @, the ratio of @ to @ is #:#, and there are # in all. How many @ are there?")(lambda q, whole, x, y, a, b, n, asked: fair(asked == x, the(k for k in range(1, int(n)) if F(k) / (n - k) == a / b)))
rule("There are # @ and # @ among the @. How many @ must be added so that the ratio of @ to @ becomes #:#?")(
    lambda q, m, x, n, y, whole, more, x2, y2, a, b: fair(more == x == x2 and y == y2, the(k for k in range(1, 2000) if (m + k) / n == a / b)))
SIZE = {"centimeters": ("metric", 1), "meters": ("metric", 100), "kilometers": ("metric", 100000), "millimeters": ("metric", F(1, 10)), "inches": ("length", 1), "feet": ("length", 12), "yards": ("length", 36), "miles": ("length", 63360),
        "ounces": ("weight", 1), "pounds": ("weight", 16), "tons": ("weight", 32000), "grams": ("mass", 1), "kilograms": ("mass", 1000), "milliliters": ("volume", 1), "liters": ("volume", 1000),
        "fluid ounces": ("room", F(1, 8)), "cups": ("room", 1), "pints": ("room", 2), "quarts": ("room", 4), "gallons": ("room", 16), "seconds": ("time", 1), "minutes": ("time", 60), "hours": ("time", 3600), "days": ("time", 86400), "weeks": ("time", 604800)}


def convert(n, have, want):
    have = have if have in SIZE else have + "s"
    return fair(SIZE[have][0] == SIZE[want][0], n * SIZE[have][1] / SIZE[want][1])


rule("How many @ are in # @? (@)", "How many @ are equal to # @? (@)")(lambda q, want, n, have, given: convert(n, have, want))
rule("How many @ are equal to # @?", "How many @ are in # @?")(lambda q, want, n, have: convert(n, have, want))
rule("Someone's purchase comes to $#. If Someone pays #% tax, what is the total amount paid, in dollars?", "Someone's restaurant bill comes to $#. If Someone leaves a #% tip, what is the total amount paid, in dollars?")(lambda q, a, p: a + a * p / 100)
rule("A #-@ package of @ costs $#. What is the price, in dollars, per @?")(lambda q, n, u, what, cost, w: fair(u == w, cost / n))
rule("A #-@ package of @ costs $# and a #-@ package costs $#. Per @, how many more dollars does the package with the higher unit price cost?")(lambda q, n, u, what, c, m, v, k, w: fair(u == v == w, abs(c / n - k / m)))
rule("A #-@ package of @ costs $# and a #-@ package costs $#. Per @, how much more, in dollars, does the package with the higher unit price cost?")(lambda q, n, u, what, c, m, v, k, w: fair(u == v == w, abs(c / n - k / m)))
rule("# is what percent of #?", "A team won # of its # games. What percent of its games did the team win?", "On a quiz, Someone answered # of # questions correctly. What percent of the questions were answered correctly?")(lambda q, a, b: 100 * a / b)
changed = lambda a, b, way: fair((b > a) == (way == "increase") and way in ("increase", "decrease"), 100 * abs(b - a) / a)
rule("A quantity changes from # to #. What is the percent @?", "Last year a shop sold # units; this year it sold #. By what percent did sales @?")(lambda q, a, b, way: changed(a, b, way))
rule("A laptop's price @ from $# to $#. What was the percent @ in price?")(lambda q, did, a, b, way: changed(a, b, way))


def undo(p, way, v):
    p = {"increase": p, "decrease": -p}[way]
    x = v / (1 + p / 100)
    return fair(x + x * p / 100 == v, x)


rule("After a #% sales tax was added, Someone paid $# for a jacket. What was the price of the jacket before tax, in dollars?")(lambda q, p, v: undo(p, "increase", v))
rule("After a #% @, a quantity is #. What was the original value?", "After a #% @, a farm stand's weekly sales are $#. What were the weekly sales before the increase, in dollars?")(lambda q, p, way, v: undo(p, way, v))
rule("A coat is on sale for $#, which is #% less than its original price. What was the original price, in dollars?")(lambda q, v, p: undo(p, "decrease", v))
rule("A jacket priced at $# is marked down #%, and a week later the sale price is reduced by an additional #%. What is the final price, in dollars?")(lambda q, a, p, r: (a - a * p / 100) * (1 - r / 100))
rule("A coat with a list price of $# is on sale for #% off, and a #% sales tax is applied to the sale price. What is the final cost, in dollars?")(lambda q, a, off, tax: (a - a * off / 100) * (1 + tax / 100))
rule("A recipe that serves # people calls for # @ of @. How many cups of @ are needed to serve # people?")(lambda q, a, c, cups, x, y, b: fair(x == y, c / a * b))
rule("At the same time of day, a #-meter pole casts a #-meter shadow and a tree casts a #-meter shadow. How tall is the tree, in meters?")(lambda q, h, s, far: h / s * far)
rule("A car travels # miles on each gallon of gasoline. How many miles can it travel on # gallons?", "On a map, 1 centimeter represents # kilometers. Two towns are # centimeters apart on the map. How many kilometers apart are they?")(lambda q, a, b: a * b)
rule("Two triangles are similar. The sides of the smaller triangle are #, #, and #. If the shortest side of the larger triangle is #, what is the length of the side that corresponds to the side of length # of the larger triangle?")(
    lambda q, a, b, c, big, side: fair(side in (a, b, c), side * big / min(a, b, c)))
rule("Two triangles are similar. The sides of the smaller triangle are #, #, and #. If the shortest side of the larger triangle is #, what is the length of the @ side of the larger triangle?")(
    lambda q, a, b, c, s, which: s / min(a, b, c) * {"middle": sorted((a, b, c))[1], "longest": max(a, b, c)}[which])
rule("It takes # painters # hours to paint a house. Working at the same rate, how many hours would it take # painters?")(lambda q, a, h, b: a * h / b)
rule("A ramp rises # feet over a horizontal distance of # feet. A longer ramp with the same slope covers a horizontal distance of # feet. How many feet does the longer ramp rise?")(lambda q, r, run, far: r / run * far)
rule("A car gets # miles per gallon. Gasoline costs $# per gallon. How much does the gasoline for a #-mile trip cost, in dollars?")(lambda q, mpg, cost, d: d / mpg * cost)
rule("The quantity y is directly proportional to x. When x = #, y = #. What is the value of y when x = #?")(lambda q, x, y, u: y / x * u)
rule("A trip takes # hours at an average speed of # miles per hour. How many hours would the same trip take at an average speed of # miles per hour?")(lambda q, h, v, w: h * v / w)
rule("A rectangular photo # inches wide and # inches tall is enlarged so that its width becomes # inches. What is the area, in square inches, of the enlarged photo?")(lambda q, w, h, new: new * (h * new / w))
rule("A #-liter solution is #% acid. How many liters of pure acid must be added to make the solution #% acid?")(lambda q, v, p, r: next(x for x in [v * (r - p) / (100 - r)] if (v * p / 100 + x) / (v + x) == r / 100))
rule("A person # feet tall stands # feet from the base of a streetlight and casts a shadow # feet long. How tall is the streetlight, in feet?")(lambda q, h, d, s: h / s * (d + s))
rule("A generator uses # gallons of fuel every # hours. It starts with a full #-gallon tank and runs for # hours. How many gallons of fuel remain?")(lambda q, used, h, tank, run: tank - used / h * run)


# ---- data and statistics
@rule("The table shows @ for # @, but the value for @ is missing. If the total for all # is #, what is the missing value?")
def gap_in(q, what, n, many, which, again, total):
    known = {r[0]: r[1] for r in rows(q)}
    return fair(known.pop(which) == "?" and len(known) + 1 == n == again, total - sum(F(v) for v in known.values()))


mean = lambda v: sum(v) / len(v)
rule("Based on the table, what is the mean @?")(lambda q, _: mean([F(r[1]) for r in rows(q)]))
rule("Based on the table, what is the ratio of @ for @ to @ for @?")(lambda q, what, a, same, b: fair(what == same, F(cell(q, a, heads(q)[1])) / F(cell(q, b, heads(q)[1]))))
rule("The scores on a quiz were @. What is the range of the scores?", "What is the range of the data set @?")(lambda q, data: max(listed(data)) - min(listed(data)))
rule("The mean of four numbers is #. Three of the numbers are @. What is the fourth number?")(lambda q, m, data: fair(len(listed(data)) == 3, 4 * m - sum(listed(data))))
rule("The mean of the data set @ is #. If # is added to every value, what is the new mean?")(lambda q, data, m, k: fair(mean(listed(data)) == m, mean([v + k for v in listed(data)])))
rule("Someone's scores on the first # quizzes were @. What score does Someone need on the @ quiz for the mean of all # scores to be exactly #?")(
    lambda q, n, data, nth, m, goal: fair(len(listed(data)) == n == m - 1 == {"fifth": 5, "sixth": 6}[nth] - 1, m * goal - sum(listed(data))))
rule("A data set of # values, @, is extended by one value x. For what value of x will the mean of the new data set equal #?")(lambda q, n, data, goal: fair(len(listed(data)) == n, (n + 1) * goal - sum(listed(data))))
rule("The data set @ has mean #. If the @ value is removed, what is the mean of the remaining values?")(
    lambda q, data, m, which: fair(mean(listed(data)) == m, mean(sorted(listed(data))[{"least": slice(1, None), "greatest": slice(None, -1)}[which]])))


@rule("The table summarizes data for # @. What is the median of the data?")
def middle(q, n, who):
    values = [F(v) for v, k in rows(q) for _ in range(int(k))]
    return fair(len(values) == n, median(values))


# ---- probability and two-way tables
def bag(q):
    return {c: F(n) for n, c in re.findall(r"(\d+) (\w+)", q["prompt"].split(". ")[0])}


def draw_one(q, _, kind, color):
    have = bag(q)
    wanted = [c for c in have if c != color[4:]] if color.startswith("not ") else color.split(" or ")
    return sum(have[c] for c in wanted) / sum(have.values())


def draw_two(q, first, then):
    balls = [c for c, n in bag(q).items() for _ in range(int(n))]
    pairs = [(a, b) for i, a in enumerate(balls) for j, b in enumerate(balls) if i != j]
    return F(sum(p == (first, then) for p in pairs), len(pairs))


rule("A bag contains @. If one of the @ is chosen at random, what is the probability that it is @?", "A bag contains @. If one of the @ is selected at random, what is the probability that it is @?")(draw_one)
rule("A bag contains @. Two @ are drawn at random without replacement. What is the probability that both are @?")(lambda q, _, kind, c: draw_two(q, c, c))
rule("A bag contains @. Two @ are drawn at random without replacement. What is the probability that the first is @ and the second is @?")(lambda q, _, kind, a, b: draw_two(q, a, b))
rule("A jar holds # tickets numbered # through #. If one ticket is drawn at random, what is the probability its number is at most #?",
     "A spinner has # equal sections numbered # through #. What is the probability that the spinner lands on a number less than or equal to #?")(
    lambda q, n, a, b, k: F(sum(v <= k for v in range(int(a), int(b) + 1)), int(n)))
die = lambda ok: F(sum(bool(ok(v)) for v in range(1, 7)), 6)
ROLL = "A fair six-sided die is rolled once. What is the probability of rolling "
rule(ROLL + "a number greater than #?")(lambda q, k: die(lambda v: v > k))
rule(ROLL + "a number less than #?")(lambda q, k: die(lambda v: v < k))
rule(ROLL + "a multiple of #?")(lambda q, k: die(lambda v: v % k == 0))
rule(ROLL + "a@ number?")(lambda q, what: die({"n even": lambda v: v % 2 == 0, "n odd": lambda v: v % 2, " prime": lambda v: v in (2, 3, 5)}[what]))
rule("Two events are independent. The probability that @ is #, and the probability that @ is #. What is the probability that both events occur?")(lambda q, a, p, b, r: p * r)
rule("The probability that a randomly chosen part from a production line is defective is #. If # parts are produced, how many are expected to be defective?")(lambda q, p, n: p * n)
rule("A point is chosen at random inside a rectangle that is # by #. A smaller rectangle # by # lies inside it. What is the probability that the point lies inside the smaller rectangle?")(
    lambda q, a, b, c, d: fair(max(c, d) <= max(a, b) and min(c, d) <= min(a, b), c * d / (a * b)))
rule("In a survey, #% of respondents own a bicycle, #% own a scooter, and #% own both. If a respondent is selected at random, what is the probability that the respondent owns a bicycle or a scooter (or both)?")(
    lambda q, a, b, c: fair(c <= min(a, b), ((a - c) + (b - c) + c) / 100))
within = lambda q, name: sum(v for k, v in body(q).items() if name in k)
rule("The table summarizes # responses. If one response is chosen at random, what is the probability that it is from the @ group?")(lambda q, n, r: within(q, r) / n)
rule("The table summarizes # responses. If one response is selected at random, what is the probability that it is from the @ group and in the @ category?")(lambda q, n, r, c: body(q)[r, c] / n)
rule("The table summarizes # responses. If a response in the @ category is selected at random, what is the probability that it is from the @ group?")(lambda q, n, c, r: body(q)[r, c] / within(q, c))
rule("The table shows # survey responses. Given that a response is “@”, what is the probability that it is also “@”?")(lambda q, n, c, r: body(q)[r, c] / within(q, c))
rule("According to the table of # responses, how many responses in all were “@”?", "According to the table of # responses, how many responses came from the “@” group?")(lambda q, n, a: within(q, a))
rule("According to the table of # responses, how many responses were “@” and “@”?")(lambda q, n, a, b: body(q)[a, b])
rule("In the table of # responses, one value is missing. How many responses were “@” and “@”?")(lambda q, n, a, b: fair(cell(q, a, b) == "?", body(q)[a, b]))
rule("Two values in the table of # responses are missing. How many more responses were “@” than “@” in the “@” column?")(lambda q, n, a, b, c: body(q)[a, c] - body(q)[b, c])
rule("The table shows relative frequencies for # responses. How many responses were “@” and “@”?")(lambda q, n, a, b: fair(sum(body(q).values()) == 1, body(q)[a, b] * n))
rule("The table shows relative frequencies for # responses. How many responses in total were “@”?")(lambda q, n, a: fair(sum(body(q).values()) == 1, within(q, a) * n))


# ---- scatterplots
def drawn(q):
    shown = q["stimulus"]["figure"]["line"]
    return F(str(shown["m"])), F(str(shown["b"]))


same_line = lambda q, e: drawn(q) == (slope(e), val(e, x=0))
rule("A line of best fit for the data shown is y = @. According to the model, what is the predicted value of y for x = #?",
     "The line of best fit for the scatterplot is y = @. Based on this model, what value of y is predicted when x = #?")(lambda q, e, x: fair(same_line(q, e), val(e, x=x)))
rule("The line of best fit for the scatterplot is y = @. According to the model, for what value of x is the predicted value of y equal to #?")(lambda q, e, y: fair(same_line(q, e), linear(e, y)))
rule("The line of best fit for the scatterplot passes through the points (#, #) and (#, #). What is the slope of the line?")(lambda q, *v: fair(line(*v) == drawn(q), line(*v)[0]))
rule("The line of best fit for the scatterplot passes through the points (#, #) and (#, #). Based on the line, what value of y is predicted when x = #?")(lambda q, *v: fair(line(*v[:4]) == drawn(q), line(*v[:4])[0] * v[4] + line(*v[:4])[1]))
rule("The line of best fit for the scatterplot is y = @. One data point is (#, #). What is the actual y-value of this point minus the value that the line predicts at x = #?")(
    lambda q, e, x, y, again: fair(x == again and same_line(q, e) and [x, y] in [[F(str(a)), F(str(b))] for a, b in q["stimulus"]["figure"]["points"]], y - val(e, x=x)))

rule("One city has a temperature of #°, and another has a temperature of #°. By how many degrees do the two temperatures differ?")(lambda q, a, b: abs(a - b))
rule("A straight #-foot pole leans against a wall with its foot # feet from the wall. The foot is then pulled out until it is # feet from the wall. By how many feet does the top of the pole slide down the wall?")(
    lambda q, long, near, far: root(long * long - near * near) - root(long * long - far * far))
rule("A rectangle has a diagonal of length # and one side of length #. What is the area of the rectangle?")(lambda q, d, a: a * root(d * d - a * a))
rule("A rectangle has a diagonal of length # and one side of length #. What is the perimeter of the rectangle?")(lambda q, d, a: 2 * (a + root(d * d - a * a)))
rule("A rectangular @ is # meters long and # meters wide. How many meters shorter is it to walk straight from one corner to the opposite corner than to walk along two sides?")(
    lambda q, what, a, b: a + b - root(a * a + b * b))
rule("A boat sails # miles due east, then # miles due north, and then straight back to its starting point. How many miles does it sail in all?")(lambda q, a, b: a + b + root(a * a + b * b))

# ---- area and volume; "kπ" questions give the number in front of π
K = " can be written as kπ, where k is a constant. What is the value of k?"
rule("A rectangle has a length of # and a width of #. What is its perimeter?", "The rectangle shown has width # and height #. What is the perimeter of the rectangle?")(lambda q, a, b: a + b + a + b)
rule("A square has a perimeter of # centimeters. What is its area, in square centimeters?")(lambda q, p: (p / 4) ** 2)
rule("A square has an area of # square inches. What is its perimeter, in inches?")(lambda q, a: 4 * root(a))
rule("The length of a rectangle is # more than # times its width. If the perimeter of the rectangle is #, what is its width?")(lambda q, m, k, p: linear(f"w + {k}w + {m}", p / 2, var="w"))
rule("The length of a rectangle is # times its width. If the perimeter of the rectangle is #, what is its area?")(lambda q, k, p: the(w * k * w for w in (F(n, 2) for n in range(1, 900)) if 2 * w + 2 * k * w == p))
rule("A storage cube measures # inches on each edge. What is its volume, in cubic inches?", "The box shown is a cube with edge length #. What is the volume of the cube?", "A cube has edges of length #. What is its volume?")(lambda q, e: e * e * e)
rule("A shipping crate is # feet long, # feet wide, and # feet tall. What is its volume, in cubic feet?", "The rectangular box shown has length #, width #, and height #. What is its volume?")(lambda q, a, b, c: a * b * c)
rule("The cylinder shown has radius # and height #. Its volume" + K, "A cylindrical tank has a radius of # meters and a height of # meters. Its volume, in cubic meters," + K)(lambda q, r, h: r * r * h)
rule("A rectangular sheet of paper # inches by # inches has a square of side # inches cut out of one corner. What is the area, in square inches, of the remaining paper?")(lambda q, a, b, s: fair(s < min(a, b), a * (b - s) + (a - s) * s))
rule("An L-shaped floor is formed by removing a #-foot by #-foot rectangle from one corner of a #-foot by #-foot rectangle. What is the area of the floor, in square feet?")(lambda q, a, b, c, d: fair(a < c and b < d, c * (d - b) + (c - a) * b))
rule("A closed rectangular box has dimensions # by # by #. What is its total surface area?")(lambda q, a, b, c: a * b + a * b + a * c + a * c + b * c + b * c)
rule("A rectangular picture frame has outer dimensions # by # and a uniform border # units wide. What is the area of the border?", "A rectangular picture frame has outer dimensions # by # and a uniform border # unit wide. What is the area of the border?")(
    lambda q, a, b, w: fair(2 * w < min(a, b), 2 * a * w + 2 * (b - 2 * w) * w))
rule("A pentagon-shaped sign is made from a rectangle # wide and # tall topped by a triangle with the same base # and height #. What is the area of the sign?")(lambda q, w, h, b, up: fair(w == b, w * (h + up / 2)))
rule("A pyramid has a base of area # and a height of #. What is its volume?")(lambda q, a, h: a * h / 3)
rule("A prism has a base of area # and a height of #. What is its volume?")(lambda q, a, h: a * h)
rule("A cone has a radius of # and a height of #. Its volume" + K)(lambda q, r, h: r * r * h / 3)
rule("The volume of a sphere with radius #" + K)(lambda q, r: F(4, 3) * r ** 3)
rule("The surface area of a sphere with radius r is 4πr^2. A certain sphere has a surface area of #π. Its volume" + K)(lambda q, s: F(4, 3) * root(s / 4) ** 3)
rule("The surface area of a sphere with radius #" + K)(lambda q, r: 4 * r * r)
rule("A closed cylinder has radius # and height #. Its total surface area" + K)(lambda q, r, h: 2 * r * r + 2 * r * h)
rule("A cone with radius # and height # is carved out of a cylinder with the same radius and height. The volume of the remaining solid" + K)(lambda q, r, h: r * r * h - r * r * h / 3)
rule("A parallelogram has a base of #, a slanted side of length #, and a height of # measured perpendicular to the base. What is its area?")(lambda q, b, s, h: fair(h < s, b * h))
rule("A trapezoid has parallel sides of length # and # and a height of #. What is its area?")(lambda q, a, b, h: a * h / 2 + b * h / 2)

# ---- circles
rule("The circle shown has radius #. Its circumference" + K, "The circumference of a circle with radius #" + K, "The circle shown has radius #. What is its diameter?", "A circular pond has a radius of # feet. What is the diameter of the pond, in feet?")(lambda q, r: 2 * r)
rule("If the circumference of a circle is #π, what is the length of its radius?", "The circumference of a circular pond is #π meters. What is the radius of the pond, in meters?", "A circle has a circumference of #π. What is its radius?")(lambda q, c: c / 2)
rule("A pie chart is divided into # equal sectors. What is the central angle, in degrees, of one sector?")(lambda q, n: 360 / n)
rule("An arc of a circle has a length equal to # of the circle's circumference. What is the measure, in degrees, of the arc's central angle?",
     "A sector of a circle has an area equal to # of the area of the whole circle. What is the measure, in degrees, of the sector's central angle?")(lambda q, p: 360 * p)
rule("A line is tangent to a circle of radius # at point T. A point P on the tangent line is # units from T. How far is P from the center of the circle?",
     "Segment PT is tangent to a circle with center O at point T. If OT = # and PT = #, what is the length of OP?")(lambda q, r, d: root(r * r + d * d))
rule("The area of a circle is #π square units. What is the length of its diameter?", "A circle has an area of #π. What is its diameter?", "A circle has an area of #π. Its circumference" + K)(lambda q, a: 2 * root(a))
rule("A circle has radius #. The length of an arc with a central angle of #°" + K, "In the circle shown, the radius is # and the central angle of the highlighted arc is #°. The length of the arc" + K)(lambda q, r, d: 2 * r * d / 360)
rule("A circle has radius #. The area of a sector with central angle #°" + K, "In the circle shown, the radius is # and the shaded sector has a central angle of #°. The area of the sector" + K)(lambda q, r, d: r * r * d / 360)
rule("The equation (x @)^2 + (y @)^2 = # represents a circle in the xy-plane. What is the radius of the circle?")(lambda q, a, b, c: root(c))


@rule("The equation @ = 0 represents a circle in the xy-plane. What is the radius of the circle?")
def radius(q, e):
    """The left side is least at the center, and there it is −r²."""
    h = -(val(e, x=1, y=0) - val(e, x=-1, y=0)) / 4
    k = -(val(e, x=0, y=1) - val(e, x=0, y=-1)) / 4
    return root(-val(e, x=h, y=k))


leg = lambda c, a: root(c * c - a * a)
hyp = lambda a, b: root(a * a + b * b)
rule("PT is tangent to a circle with center O at T. If PT = # and OP = #, what is the radius of the circle?",
     "From a point P outside a circle, a tangent segment to the circle has length #. If P is # units from the center of the circle, what is the radius of the circle?")(lambda q, d, c: leg(c, d))
rule("Points A, B, and C lie on a circle, and arc AC (not containing B) measures #°. What is the measure, in degrees, of angle ABC?", "An inscribed angle in a circle intercepts an arc of #°. What is the measure, in degrees, of the inscribed angle?")(lambda q, a: a / 2)
rule("The circumference of a circle is #π. Its area" + K)(lambda q, c: c * c / 4)
rule("Two tangent segments from a point P to a circle with center O each have length #, and the circle's radius is #. What is the perimeter of the kite with vertices P, O, and the two points of tangency?",
     "A circle has radius #. From an external point P, the two tangent segments to the circle each have length #. What is the perimeter of the quadrilateral formed by P, the two points of tangency, and the center of the circle?")(lambda q, a, r: a + a + r + r)

# ---- right triangles
rule("A right triangle has legs of length # and #. What is the length of its hypotenuse?", "The right triangle shown has legs of length # and #. What is the length of the hypotenuse?", "A rectangle is # by #. What is the length of its diagonal?",
     "A rectangular field measures # meters by # meters. How long, in meters, is a straight path from one corner to the opposite corner?", "A wire runs from the top of a #-meter pole to a point on the ground # meters from the base. How long, in meters, is the wire?",
     "A boat travels # km due east and then # km due north. How far, in km, is the boat from its starting point?", "A rectangular field is # meters by # meters. What is the length, in meters, of a diagonal path across the field?")(lambda q, a, b: hyp(a, b))
rule("A #-foot wire is stretched from a hook on a wall to a point on the ground # feet from the wall. How high up the wall, in feet, is the hook?", "A #-foot ladder leans against a wall with its base # feet from the wall. How high up the wall, in feet, does the ladder reach?",
     "In a right triangle, the hypotenuse has length # and one leg has length #. What is the length of the other leg?")(lambda q, c, a: leg(c, a))
rule("The right triangle shown has one leg of length # and a hypotenuse of length #. What is the length of the other leg?")(lambda q, a, c: leg(c, a))
rule("A right triangle has legs # and # and hypotenuse #. What is its perimeter?")(lambda q, a, b, c: fair(hyp(a, b) == c, a + b + c))
rule("A right triangle has legs of length # and #. What is its area?")(lambda q, a, b: a * b / 2)
rule("The right triangle shown has legs of length # and #. What is its perimeter?")(lambda q, a, b: a + b + hyp(a, b))
rule("The right triangle shown has a hypotenuse of length # and one leg of length #. What is its area?")(lambda q, c, a: a * leg(c, a) / 2)
rule("Two right triangles are similar. The smaller has legs # and #. If the longer leg of the larger triangle is #, what is the length of its hypotenuse?")(lambda q, a, b, n: hyp(a, b) * n / max(a, b))
rule("Right triangle PQR is similar to a right triangle with sides #, #, and #. If the hypotenuse of PQR is #, what is the perimeter of PQR?")(lambda q, a, b, c, h: fair(hyp(a, b) == c, (a + b + c) * h / c))
rule("A square tile has a diagonal of #√2 centimeters. What is the area of the tile, in square centimeters?", "A square has a diagonal of length #√2. What is the area of the square?")(lambda q, n: 2 * n * n / 2)
rule("The diagonal of a square is #√2 units long. What is the perimeter of the square?")(lambda q, n: the(4 * s for s in range(1, 999) if 2 * s * s == 2 * n * n))
rule("A right triangle has legs of length # and #. What is the distance from the right-angle vertex to the hypotenuse?")(lambda q, a, b: a * b / hyp(a, b))
rule("The legs of a right triangle are # and #, and its hypotenuse is #. What is the height of the triangle when the hypotenuse is taken as the base?",
     "In a right triangle with legs # and # and hypotenuse #, an altitude is drawn to the hypotenuse. What is the length of the altitude?")(lambda q, a, b, c: fair(hyp(a, b) == c, a * b / c))
rule("A rectangular box has length #, width #, and height #. What is the length of the longest straight rod that fits inside the box (its space diagonal)?",
     "What is the length of the diagonal connecting opposite corners of a # by # by # rectangular box?")(lambda q, a, b, c: root(a * a + b * b + c * c))


# ---- trigonometry
def ratio(fn, opposite, adjacent, hypotenuse):
    return {"sin": opposite / hypotenuse, "cos": adjacent / hypotenuse, "tan": opposite / adjacent}[fn]


def triangle(fn, r):
    """(opposite, adjacent, hypotenuse) of a right triangle with this ratio."""
    a, b = F(r.numerator), F(r.denominator)
    return {"sin": lambda: (a, leg(b, a), b), "cos": lambda: (leg(b, a), a, b), "tan": lambda: (a, b, hyp(a, b))}[fn]()


rule("In the right triangle shown, the side opposite angle θ has length #, the side adjacent to θ has length #, and the hypotenuse has length #. What is the value of @ θ?")(lambda q, o, a, h, fn: fair(hyp(o, a) == h, ratio(fn, o, a, h)))
rule("If sin #° = cos y°, and 0 < y < 90, what is the value of y?", "For what value of y, with 0 < y < 90, is cos #° equal to sin y°?", "If sin(#°) = cos(y°) for an acute angle y°, what is y?")(lambda q, a: 90 - a)
rule("If sin(@)° = cos(@)°, where both angles are acute, what is the value of x?")(
    lambda q, a, b: the(x for x in range(1, 90) if 0 < val(a, x=x) < 90 and abs(math.sin(math.radians(val(a, x=x))) - math.cos(math.radians(val(b, x=x)))) < 1e-9))
rule("A kite string of length # meters makes an angle θ with the ground; the kite is # meters above the ground. What is sin θ?")(lambda q, h, o: o / h)
rule("A #-foot cable runs from the top of a #-foot pole to the ground, # feet from the pole. If θ is the angle the cable makes with the ground, what is tan θ?")(lambda q, h, o, a: fair(hyp(o, a) == h, o / a))
rule("A #-foot @ # feet from the wall, making an angle θ with the ground. What is cos θ?")(lambda q, h, words, a: fair(a < h, a / h))
rule("A ramp rises # feet over a horizontal distance of # feet, so its length is # feet. If θ is the angle the ramp makes with the ground, what is tan θ?")(lambda q, o, a, h: fair(hyp(o, a) == h, o / a))


@rule("In a right triangle, @ θ = #. If the @ has length #, what is the length of the side @ θ?")
def scaled(q, fn, r, given, n, want):
    side = dict(zip(("side opposite θ", "side adjacent to θ", "hypotenuse"), triangle(fn, r)))
    return n * side[f"side {want} θ"] / side[given]


rule("In a right triangle, @ θ = #. What is the value of @ θ?")(lambda q, fn, r, other: ratio(other, *triangle(fn, r)))
rule("If cos θ = # and θ is acute, what is the value of tan θ?")(lambda q, r: ratio("tan", *triangle("cos", r)))
rule("A cable # feet long runs from the ground to the top of a #-foot pole. If θ is the angle the cable makes with the ground, what is tan θ?",
     "A ramp # feet long reaches a platform # feet above the ground. If θ is the angle the ramp makes with the ground, what is tan θ?")(lambda q, h, o: o / leg(h, o))
rule("A #-foot wire is stretched from a wall to a point on the ground # feet from the wall. If β is the angle the wire makes with the wall, what is sin β?",
     "A #-foot ladder leans against a wall with its base # feet from the wall. If β is the angle the ladder makes with the wall, what is sin β?")(lambda q, h, far: far / h)

# ---- angles
WHOLE = {"supplementary": 180, "complementary": 90, "supplement": 180, "complement": 90}
FIRST = "What is the measure, in degrees, of "


def share(total, parts):
    return [F(total) * part / sum(parts) for part in parts]


def angles(total, *parts):
    """The measures of angles that are given as expressions in x and add up to a total."""
    x = linear(" + ".join(map(str, parts)), total)
    out = [val(e, x=x) for e in parts]
    return fair(min(out) > 0, out)


def end(which, values):
    return {"largest": max, "larger": max, "smallest": min, "smaller": min}[which](values)


rule("Two angles of a triangle measure #° and #°. " + FIRST + "the third angle?", "In triangle ABC, the measure of angle A is #° and the measure of angle B is #°. " + FIRST + "angle C?",
     "Three angles share a vertex and together form a straight angle. Two of them measure #° and #°. " + FIRST + "the third?",
     "From a point on a line, two rays are drawn on the same side of the line, making three angles. Two of the angles measure #° and #°. " + FIRST + "the third?")(lambda q, a, b: 180 - a - b)
rule("Two angles are @, and one of them measures #°. " + FIRST + "the other?", FIRST + "the @ of an angle that measures #°?")(lambda q, kind, a: WHOLE[kind] - a)
rule("Two parallel lines are cut by a transversal. Two @ angles measure (@)° and #°. What is the value of x?")(
    lambda q, kind, e, a: linear(e, {"alternate interior": a, "corresponding": a, "same-side interior": 180 - a}[kind]))
rule("An isosceles triangle has two angles that each measure #°. " + FIRST + "the third angle?")(lambda q, a: 180 - 2 * a)
rule("In an isosceles triangle, the angle between the two sides of equal length measures #°. " + FIRST + "each of the other two angles?")(lambda q, a: (180 - a) / 2)
rule("Two interior angles of a triangle measure #° and #°. " + FIRST + "the exterior angle at the third vertex?")(lambda q, a, b: 180 - (180 - a - b))
rule("Two lines cross. Two vertical angles at the crossing measure (@)° and (@)°. What is the value of x?")(lambda q, a, b: linear(a, b))
rule("Two @ angles measure (@)° and (@)°. What is the value of x?")(lambda q, kind, a, b: linear(f"{a} + {b}", WHOLE[kind]))
rule("Three angles share a vertex and fill the full turn around it. Their measures are in the ratio #:#:#. " + FIRST + "the @ angle?",
     "Three rays from one point divide the full turn around it into three angles with measures in the ratio #:#:#. " + FIRST + "the @ angle?")(lambda q, a, b, c, which: end(which, share(360, (a, b, c))))
rule("The measures of the three angles of a triangle are in the ratio #:#:#. " + FIRST + "the @ angle?")(lambda q, a, b, c, which: end(which, share(180, (a, b, c))))
rule("Two parallel lines are cut by a transversal. A pair of same-side interior angles measure (@)° and (@)°. " + FIRST + "the @ of the two angles?")(lambda q, a, b, which: end(which, angles(180, a, b)))
rule("The angles of a triangle measure (@)°, (@)°, and #°. " + FIRST + "the @ angle?")(lambda q, a, b, c, which: end(which, angles(180, a, b, c)))
rule("The four angles of a quadrilateral measure x°, (@)°, (@)°, and (@)°. " + FIRST + "the @ angle?")(lambda q, a, b, c, which: end(which, angles(360, "x", a, b, c)))
rule("Ray OB lies inside angle AOC, which measures #°. If angle AOB measures (@)° and angle BOC measures x°, what is the measure, in degrees, of angle @?")(
    lambda q, whole, e, which: angles(whole, e, "x")[["AOB", "BOC"].index(which)])
rule("The interior angles of a convex polygon add up to #°. How many sides does the polygon have?")(lambda q, s: the(n for n in range(3, 200) if 180 * n - 360 == s))
rule("Each interior angle of a regular polygon measures #°. How many sides does the polygon have?")(lambda q, a: the(n for n in range(3, 400) if 180 * n - 360 == a * n))
rule("In a regular polygon, each interior angle is # times as large as each exterior angle. How many sides does the polygon have?")(lambda q, k: the(n for n in range(3, 400) if 180 * n - 360 == k * 360))


@rule("The measure of an angle is #° @ than @ the measure of its @. " + FIRST + "the @ of the two angles?")
def an_angle_and_its_partner(q, by, way, times, kind, which):
    k = {"twice": 2}.get(times) or F(times.removesuffix(" times"))
    partner = the(F(n, 10) for n in range(1, 1800) if k * F(n, 10) + (by if way == "more" else -by) == WHOLE[kind] - F(n, 10))
    return end(which, fair(way in ("more", "less"), [partner, WHOLE[kind] - partner]))


rule("If @ = @, what is the value of x?")(lambda q, a, b: linear(a, b))        # the plainest wording, tried last


# ------------------------------------------------------------------ the tests
def every(kind=lambda fn: True):
    seen = set()
    for tiers in t.FAMILIES.values():
        for d, fns in tiers.items():
            for fn in fns:
                if kind(fn) and (fn.__name__, d) not in seen:
                    seen.add((fn.__name__, d))
                    yield d, fn


def credited(text, key):
    """What the test's own directions give credit for (docs/fact-checks/v320-typed.md): an equal
    value, or a decimal that fills the field, cut off or rounded at its last digit."""
    v = F(text)
    if v == key:
        return True
    if "." not in text or len(text.lstrip("-").lstrip("0")) != util.TYPED_ROOM:
        return False
    power = 10 ** len(text.partition(".")[2])
    return v == F(math.trunc(key * power), power) or abs(v - key) <= F(1, 2 * power)


def second_reader(q, family):
    """The same question by the solver of the multiple-choice family (suite_math_solver.py), which was
    written apart from the rules above; None where it does not read the typed wording."""
    if family not in suite_math_solver.SOLVE or "kπ" in q["prompt"]:
        return None
    try:
        want = suite_math_solver.SOLVE[family](q, re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", q["prompt"]))
        return None if callable(want) else float(want)
    except Exception:                                       # noqa: BLE001  (any way of not reading it)
        return None


class SolvedFromThePrompt(unittest.TestCase):
    def test_every_converted_family(self):
        used, twice = collections.Counter(), 0
        for d, fn in every(lambda fn: hasattr(fn, "base")):
            rng = random.Random(f"solved/{fn.__name__}/{d}")
            for _ in range(DRAWS):
                q = registry.run_family(fn, rng, d)
                key = F(q["answer"]["accepted"][0])
                self.assertEqual(key, answer(q), f"{fn.__name__}/{d}: {q['prompt']}")
                again = second_reader(q, fn.base.__name__)
                if again is not None:
                    self.assertAlmostEqual(float(key), again, 6, f"{fn.__name__}/{d}: {q['prompt']}")
                    twice += 1
                used[fn.__name__] += 1
        self.assertGreater(len(used), 100)
        self.assertGreater(twice, sum(used.values()) // 2)

    def test_every_listed_form_gets_credit(self):
        """No listed form is a different number, and every form fits the answer field."""
        for d, fn in every():
            rng = random.Random(f"forms/{fn.__name__}/{d}")
            for _ in range(25):
                q = registry.run_family(fn, rng, d)
                forms = q["answer"]["accepted"]
                self.assertEqual(len(forms), len(set(forms)))
                self.assertFalse(q["answer"]["tolerance"])
                for form in forms:
                    self.assertRegex(form, r"\A-?(\d+(\.\d+)?|\d+/\d+)\Z")
                    self.assertTrue(util.fits_field(form), form)
                    if "several-answers" not in q["tags"]:
                        self.assertTrue(credited(form, F(forms[0])), f"{q['prompt']} {forms}")


if __name__ == "__main__":
    unittest.main()
