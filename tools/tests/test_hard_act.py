"""ACT Math multi-step questions (hard_act.py): every key worked out again by another route.

The checks read only what a student sees: the prompt, the options and the table or graph. They
find the answer by brute force, by simulation, by building the figure from coordinates or by
putting each option back into the question, and then exactly one option must fit.

Run from the repo root:  python3 -m unittest tools.tests.test_hard_act
"""
from __future__ import annotations

import cmath
import collections
import itertools
import json
import math
import random
import re
import statistics
import unittest
from fractions import Fraction as F

from tools.tests import helpers
from content_gen import ap_data, hard_act, util
from content_gen.ap_core import retrying

EXAM = helpers.ROOT / "content" / "exams" / "act"
DRAWS = 40          # draws of each structure whose keys are recomputed
STRESS = 300        # draws of each structure that must build


# ------------------------------------------------------------------- reading mathematics

SUPER = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")
TOKEN = re.compile(r"\s*(?:(\d[\d,]*\d(?:\.\d+)?|\d+(?:\.\d+)?)|([⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)|(sin|cos|tan|log_b|log)|([√∛∜])|([a-zA-Zπ])|([()+\-*/^°|½]))")


def python(text):
    """A Python expression for mathematics as the questions print it."""
    s = text.replace("−", "-").replace("·", "*").replace("$", "").replace("%", "").strip()
    toks, pos = [], 0
    while pos < len(s):
        t = TOKEN.match(s, pos)
        if not t:
            raise ValueError(f"cannot read {text!r} at {s[pos:]!r}")
        pos = t.end()
        toks.append(next((k, g) for k, g in zip(("num", "sup", "fn", "root", "var", "op"), t.groups()) if g))
    out, prev, bars = [], None, 0
    i = 0
    while i < len(toks):
        kind, v = toks[i]
        opening = v == "|" and bars % 2 == 0
        starts = kind in ("num", "var", "root", "fn") or v in ("(", "½") or opening
        if starts and prev:
            out.append("*")
        if kind == "num":
            out.append(f"F('{v.replace(',', '')}')")
        elif kind == "sup":
            out.append(f"**({v.translate(SUPER)})")
        elif kind == "root":
            nxt = toks[i + 1]
            name = {"√": "root2", "∛": "root3", "∜": "root4"}[v]
            out.append(name if nxt[1] == "(" else f"{name}({nxt[1].replace(',', '')})")
            if nxt[1] != "(":
                i += 1
        elif kind == "fn":
            if toks[i + 1][0] == "num":
                degrees = i + 2 < len(toks) and toks[i + 2][1] == "°"
                out.append(f"{v}({'rad' if degrees else ''}({toks[i + 1][1]}))")
                i += 2 if degrees else 1
            else:
                out.append(v)
        elif kind == "var":
            out.append({"π": "pi", "i": "1j"}.get(v, v))
        elif v == "½":
            out.append("0.5")
        elif v == "|":
            out.append("abs(" if opening else ")")
            bars += 1
        else:
            out.append("**" if v == "^" else v)
        prev = kind in ("num", "sup", "var") or (kind == "root" and out[-1].endswith(")")) or v in (")", "½") or (v == "|" and not opening) or (kind == "fn" and out[-1].endswith(")"))
        i += 1
    return "".join(out)


ENV = {"F": F, "pi": math.pi, "rad": math.radians, "sin": math.sin, "cos": math.cos, "tan": math.tan, "log": math.log10,
       "root2": lambda v: v ** 0.5, "root3": lambda v: v ** (1 / 3), "root4": lambda v: v ** 0.25, "abs": abs, "__builtins__": {}}


def ev(text, **values):
    return eval(python(text), {**ENV, **values})


def N(s):
    """A number from the prompt, exactly."""
    s = s.replace("−", "-").replace(",", "").replace("$", "").replace("%", "").rstrip(".")
    return F(s)


def near(a, b):
    return cmath.isclose(complex(a), complex(b), rel_tol=1e-7, abs_tol=1e-7)


NUM = r"(−?\$?\d[\d,]*(?:\.\d+)?(?:/\d+)?)"


def shape(template):
    """A regular expression for a prompt: # is a number, @ is any text, ~ is any text or none,
    and the rest is literal."""
    return re.compile("".join({"#": NUM, "@": "(.+?)", "~": "(.*?)"}.get(c, re.escape(c)) for c in template), re.S)


RULES = []


def rule(*templates):
    """Register a check for prompts of these shapes. It is given the matched parts and the question
    and returns the answer as a number or a text, or a test that an option must pass."""
    def add(fn):
        for t in templates:
            RULES.append((shape(t), fn, t))
        return fn
    return add


def table(q):
    return [[c for c in row] for row in q["stimulus"]["table"]["rows"]]


def roots(a, b, c):
    a, b, c = float(a), float(b), float(c)
    d = cmath.sqrt(b * b - 4 * a * c)
    return (-b - d) / (2 * a), (-b + d) / (2 * a)


def coefficients(text, var="x", degree=2):
    """The coefficients of a polynomial of degree 1 or 2, from its values."""
    f = lambda v: F(ev(text, **{var: v}))
    c = f(0)
    if degree == 1:
        return f(1) - c, c
    a = (f(1) + f(-1)) / 2 - c
    return a, f(1) - a - c, c


def dist(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


def angle(p, at, q):
    a, b = complex(p[0] - at[0], p[1] - at[1]), complex(q[0] - at[0], q[1] - at[1])
    return abs(math.degrees(cmath.phase(a / b)))


# ------------------------------------------------------------------- number and quantity

@rule("When the positive integer n is divided by #, the remainder is #. What is the remainder when @ is divided by #?")
def _(g, q):
    k, r = int(N(g[0])), int(N(g[1]))
    found = {ev(g[2], n=j) % k for j in range(1, 400) if j % k == r}
    assert len(found) == 1
    return found.pop()


@rule("What is the least integer greater than # that leaves a remainder of # when it is divided by #, by #, and by #?")
def _(g, q):
    low, r, a, b, c = (int(N(x)) for x in g)
    return next(v for v in itertools.count(low + 1) if v % a == v % b == v % c == r)


@rule("What is the least positive integer k for which #k is the cube of an integer?")
def _(g, q):
    big = int(N(g[0]))
    return next(c ** 3 // big for c in itertools.count(1) if c ** 3 % big == 0)


@rule("What is the least positive integer k for which #/k is the cube of an integer?")
def _(g, q):
    big = int(N(g[0]))
    return big // max(c ** 3 for c in range(1, 11) if big % c ** 3 == 0)


@rule("What is the units digit of @ + @?")
def _(g, q):
    return (ev(g[0]) + ev(g[1])) % 10


def says(claim, **values):
    """Whether a claim about integers or real numbers holds for these values."""
    prime = lambda v: v > 1 and all(v % k for k in range(2, int(v ** 0.5) + 1))
    for pattern, test in ((r"(.+) is not a multiple of (\d+)", lambda v, k: v % k != 0), (r"(.+) is a multiple of (\d+)", lambda v, k: v % k == 0)):
        m = re.fullmatch(pattern, claim)
        if m:
            return test(ev(m[1], **values), int(m[2]))
    for ending, test in ((" is an odd integer", lambda v: v % 2 == 1), (" is odd", lambda v: v % 2 == 1), (" is an even integer", lambda v: v % 2 == 0), (" is even", lambda v: v % 2 == 0), (" is also a prime number", prime)):
        if claim.endswith(ending):
            return test(ev(claim[:-len(ending)], **values))
    left, op, right = re.fullmatch(r"(.+) ([<>]) (.+)", claim).groups()
    a, b = ev(left, **values), ev(right, **values)
    return a < b if op == "<" else a > b


@rule("If x and y are odd integers, which of the following must be true?")
def _(g, q):
    return lambda o: all(says(o, x=x, y=y) for x in range(-21, 22, 2) for y in range(-21, 22, 2))


@rule("If p is a prime number greater than 3, which of the following must be true?")
def _(g, q):
    primes = [v for v in range(5, 300) if all(v % k for k in range(2, v))]
    return lambda o: all(says(o, p=p) for p in primes)


@rule("The positive integer n is a multiple of 6 but not a multiple of 4. Which of the following must be true?")
def _(g, q):
    return lambda o: all(says(o.replace("n/2", "h").replace("n/3", "t"), n=v, h=v // 2, t=v // 3) for v in range(1, 1000) if v % 6 == 0 and v % 4)


@rule("If a and b are integers and a + b is odd, which of the following must be true?")
def _(g, q):
    return lambda o: all(says(o, a=a, b=b) for a in range(-12, 13) for b in range(-12, 13) if (a + b) % 2)


REALS = [F(k, 7) for k in (-90, -30, -15, -9, -8, -7, -6, -4, -2, -1, 1, 2, 4, 6, 7, 8, 9, 15, 30, 90)]


@rule("If a, b, and c are real numbers such that a < b < 0 < c, which of the following must be true?")
def _(g, q):
    return lambda o: all(says(o, a=a, b=b, c=c) for a in REALS for b in REALS for c in REALS if a < b < 0 < c)


@rule("If 0 < x < 1 < y, which of the following must be true?")
def _(g, q):
    return lambda o: all(says(o, x=x, y=y) for x in REALS for y in REALS if 0 < x < 1 < y)


@rule("If x and y are nonzero real numbers and x < y, which of the following must be true?")
def _(g, q):
    return lambda o: all(says(o, x=x, y=y) for x in REALS for y in REALS if x < y)


@rule("If @ = @, what is the value of x?")
def _(g, q):
    return lambda o: near(math.log(ev(g[0], x=float(ev(o)))), math.log(ev(g[1], x=float(ev(o)))))


@rule("For all positive values of x, @ = x@, where k is a constant. What is the value of k?")
def _(g, q):
    return lambda o: near(ev(g[0], x=3.0, k=float(ev(o))), 3.0 ** int(g[1].translate(SUPER)))


@rule("The integers m and n are positive, m > n, and (√m + √n)² = # + 2√#. What is the value of m − n?")
def _(g, q):
    target = float(N(g[0])) + 2 * math.sqrt(N(g[1]))
    found = {a - b for a in range(1, 60) for b in range(1, a) if near((a ** 0.5 + b ** 0.5) ** 2, target)}
    assert len(found) == 1
    return found.pop()


@rule("Which of the following numbers is the @?")
def _(g, q):
    pick = {"greatest": max, "least": min}[g[0]]
    best = pick(int(ev(c["text"])) for c in q["choices"])
    return lambda o: ev(o) == best


@rule("For i = √(−1), the product @ is a real number, where k is a real number. What is the value of k?")
def _(g, q):
    return lambda o: near(complex(ev(g[0], k=float(ev(o)))).imag, 0)


@rule("For i = √(−1), the product @ is an imaginary number with real part 0, where k is a real number. What is the value of k?")
def _(g, q):
    return lambda o: near(complex(ev(g[0], k=float(ev(o)))).real, 0)


@rule("For i = √(−1), real numbers p and q satisfy (p + qi)(@) = @. What is the value of p + q?")
def _(g, q):
    z = complex(ev(g[1])) / complex(ev(g[0]))
    return z.real + z.imag


@rule("The equation x² + bx + c = 0 has real coefficients b and c, and one of its solutions is @, where i = √(−1). What is the value of b + c?")
def _(g, q):                                # x² + bx + c at x = 1, less 1
    z = complex(ev(g[0]))
    return ((1 - z) * (1 - z.conjugate())).real - 1


@rule("The polynomial x³ + px² + qx + s has real coefficients. Two of its zeros are # and @, where i = √(−1). What is the value of s?")
def _(g, q):
    z = complex(ev(g[1]))
    return ((0 - float(N(g[0]))) * (0 - z) * (0 - z.conjugate())).real


@rule("For i = √(−1), what is the value of (1 @ i)@?")
def _(g, q):
    z = 1 + (1j if g[0] == "+" else -1j)
    return math.prod([z] * int(g[1].translate(SUPER)))


@rule("For i = √(−1), what is the value of the sum i + i² + i³ + … + i@, in which the exponents are the integers from 1 to #?")
def _(g, q):
    total, power = 0, 1
    for _k in range(int(N(g[1]))):
        power *= 1j
        total += power
    return total


def matrix(text, **values):
    return [[ev(x, **values) for x in (row.split(",") if "," in row else row.split())] for row in text.strip("[]").split(";")]


def times(a, b):
    return [[sum(x * y for x, y in zip(row, col)) for col in zip(*b)] for row in a]


@rule("Let A = @ and B = @. (Rows are separated by semicolons.) For what value of k does AB = BA?")
def _(g, q):
    def fits(o):
        a, b = matrix(g[0]), matrix(g[1], k=ev(o))
        return times(a, b) == times(b, a)
    return fits


@rule("The matrix @ has a determinant of 0 for two values of x. (Rows are separated by semicolons.) What is the @ of the two values?")
def _(g, q):
    zero = []
    for x in range(-60, 61):
        (a, b), (c, d) = matrix(g[0], x=x)
        if a * d == b * c:
            zero.append(x)
    assert len(zero) == 2
    return max(zero) if g[1] == "greater" else min(zero)


@rule("Matrix @ is # × #, matrix @ is # × #, and matrix @ is # × #, where the number of rows is given first. Which of the following products is a # × # matrix?")
def _(g, q):
    zeros = {g[i]: [[0] * int(g[i + 2]) for _r in range(int(g[i + 1]))] for i in (0, 3, 6)}

    def fits(o):
        a = zeros[o[0]]
        for name in o[1:]:
            b = zeros[name]
            if len(a[0]) != len(b):
                return False
            a = times(a, b)
        return (len(a), len(a[0])) == (int(g[9]), int(g[10]))
    return fits


def vector(text):
    return [N(x) for x in text.strip("⟨⟩() ").split(", ")]


@rule("Let u = @ and v = @. If au + bv = @ for real numbers a and b, what is the value of a + b?")
def _(g, q):
    u, v, t = map(vector, g)
    found = [a + b for a in range(-6, 7) for b in range(-6, 7) if [a * x + b * y for x, y in zip(u, v)] == t]
    assert len(found) == 1
    return found[0]


@rule("Which of the following vectors has a magnitude of # and points in the direction opposite to @?")
def _(g, q):
    u = vector(g[1])

    def fits(o):
        w = vector(o)
        return w[0] ** 2 + w[1] ** 2 == N(g[0]) ** 2 and u[0] * w[1] == u[1] * w[0] and u[0] * w[0] < 0
    return fits


# ------------------------------------------------------------------- algebra

@rule("The equation k(@) = @ + c, where k and c are constants, is true for every value of x. What is the value of c?")
def _(g, q):
    (a, b), (right, _z) = coefficients(g[0], degree=1), coefficients(g[1], degree=1)
    return lambda o: all(right / a * (a * x + b) == right * x + ev(o) for x in range(-5, 6))


@rule("For what value of k does the equation k(@) + @ = @ have no solution?")
def _(g, q):
    def fits(o):
        gap = [ev(o) * F(ev(g[0], x=x)) + ev(g[1], x=x) - ev(g[2], x=x) for x in range(3)]
        return gap[0] == gap[1] == gap[2] != 0
    return fits


@rule("A line with slope # passes through the point (#, #) in the standard (x, y) coordinate plane. What is the area, in square units, of the triangle bounded by this line, the x-axis, and the y-axis?")
def _(g, q):
    s, x, y = map(N, g)
    up, across = y - s * x, x - y / s
    return abs(up * across) / 2


@rule("A line with slope # and a positive y-intercept forms a triangle with the x-axis and the y-axis in the standard (x, y) coordinate plane. The area of the triangle is # square units. What is the y-intercept of the line?")
def _(g, q):
    s, area = map(N, g)
    return lambda o: ev(o) * (ev(o) / -s) / 2 == area


@rule("Two candles have the same height. One burns down completely in # hours and the other in # hours, each at a steady rate. If both are lit at the same time, after how many hours will one candle be @ as tall as the other?")
def _(g, q):
    a, b = N(g[0]), N(g[1])
    k = {"twice": 2, "3 times": 3, "4 times": 4}[g[2]]
    return lambda o: ev(o) < min(a, b) and 1 - ev(o) / max(a, b) == k * (1 - ev(o) / min(a, b))


@rule("If # ≤ x ≤ # and # ≤ y ≤ #, what is the @ possible value of @?")
def _(g, q):
    a, b, c, d = (int(N(x)) for x in g[:4])
    values = [ev(g[5], x=F(x, 4), y=F(y, 4)) for x in range(4 * a, 4 * b + 1) for y in range(4 * c, 4 * d + 1)]
    return max(values) if g[4] == "greatest" else min(values)


@rule("How many ordered pairs (x, y) of positive integers satisfy @ < #?", "How many ordered pairs (x, y) of positive integers satisfy @ ≤ #?")
def _(g, q):
    strict, top = "<" in q["prompt"], N(g[1])
    return sum(v < top or (v == top and not strict) for x in range(1, 40) for y in range(1, 40) for v in [ev(g[0], x=x, y=y)])


@rule("A @ makes @ and @. Each @ takes # hour~ of @ and # hour~ of @, and each @ takes # hour~ of @ and # hour~ of @. There are # hours for @ and # hours for @. The profit is # on each @ and # on each @. What is the greatest possible total profit?")
def _(g, q):
    v = [int(N(x)) for x in re.findall(r"\d+", q["prompt"])]
    a1, a2, b1, b2, h1, h2, p, r = v
    return max(p * x + r * y for x in range(80) for y in range(80) if a1 * x + b1 * y <= h1 and a2 * x + b2 * y <= h2)


@rule("The lines @ = #, @ = #, and kx + @ = # all pass through one point. What is the value of k?")
def _(g, q):
    meet = [(x, y) for x in range(-12, 13) for y in range(-12, 13) if ev(g[0], x=x, y=y) == N(g[1]) and ev(g[2], x=x, y=y) == N(g[3])]
    assert len(meet) == 1
    x, y = meet[0]
    return lambda o: ev(o) * x + ev(g[4], y=y) == N(g[5])


@rule("Three @ are weighed two at a time. The three pairs weigh #, #, and # @. How many @ does the @ of the three weigh?")
def _(g, q):
    pairs = sorted(int(N(x)) for x in g[1:4])
    found = [t for a in range(1, 100) for t in [(a, pairs[0] - a, pairs[1] - a)] if sorted((t[0] + t[1], t[0] + t[2], t[1] + t[2])) == pairs]
    return max(found[0]) if g[6] == "heaviest" else min(found[0])


@rule("The digits of a two-digit positive integer add up to #. Reversing the digits gives an integer that is # greater than the original. What is the original integer?")
def _(g, q):
    found = [v for v in range(10, 100) if sum(map(int, str(v))) == N(g[0]) and int(str(v)[::-1]) - v == N(g[1])]
    assert len(found) == 1
    return found[0]


@rule("At one stand, # @, # @, and # @ cost # in all. At the same prices, # @, # @, and # @ cost #. What is the total cost of 1 @, 1 @, and 1 @?")
def _(g, q):
    one, two = [N(g[i]) for i in (0, 2, 4)], [N(g[i]) for i in (7, 9, 11)]
    found = {s * N(g[6]) + t * N(g[13]) for s in range(-5, 6) for t in range(-5, 6) if all(s * a + t * b == 1 for a, b in zip(one, two))}
    assert len(found) == 1
    return found.pop()


@rule("Pump A alone fills an empty @ in # hours, and pump B alone fills it in # hours. Both pumps start on the empty @ and run together for # hour~. Then pump B stops. How many more hours does pump A need to finish filling the @?")
def _(g, q):
    a, b, t = N(g[1]), N(g[2]), N(g[4])
    return lambda o: (t + ev(o)) / a + t / b == 1


@rule("@ takes # hour~ to travel downstream from one dock to another and # hour~ to return upstream. Its speed in still water is the same both ways, and the current flows at # mile~ per hour. What is the speed of the boat, in miles per hour, in still water?")
def _(g, q):
    down, up, c = N(g[1]), N(g[3]), N(g[5])
    return lambda o: ev(o) > c and (ev(o) + c) * down == (ev(o) - c) * up


@rule("@ takes # hour~ to travel downstream from one dock to another and # hour~ to return upstream. Its speed in still water is the same both ways, and the current flows at # mile~ per hour. How many miles apart are the two docks?")
def _(g, q):
    down, up, c = N(g[1]), N(g[3]), N(g[5])
    return lambda o: ev(o) / down - ev(o) / up == 2 * c


@rule("A @ holds # @ of a mixture that is #% @. Some of the mixture is drained and replaced with the same amount of pure @, so that the @ again holds # @, now #% @. How many @ were drained?")
def _(g, q):
    v, p, r = N(g[1]), N(g[3]) / 100, N(g[9]) / 100
    return lambda o: (v - ev(o)) * p + ev(o) == r * v


@rule("A group of @ agreed to @ for # and to share the cost equally. Then # more @ joined, and each share fell by #. How many people were in the group @?")
def _(g, q):
    cost, k, less = N(g[2]), N(g[3]), N(g[5])
    found = [x for x in range(1, 400) if cost / x - cost / (x + k) == less]
    assert len(found) == 1
    return found[0] + (k if g[6] == "after that" else 0)


def solutions(left, right, den=60, reach=60):
    """Every solution of an equation among the fractions with a small denominator."""
    return [x for k in range(-reach * den, reach * den + 1) for x in [F(k, den)] if ev(left, x=x) == ev(right, x=x)]


@rule("What is the @ value of x for which @ = #?")
def _(g, q):
    xs = solutions(g[1], g[2], den=2)
    return max(xs) if g[0] == "greatest" else min(xs)


@rule("What is the sum of all real values of x for which |x @| = @?")
def _(g, q):
    f = compile(python(f"|x {g[0]}|") + "-(" + python(g[1]) + ")", "p", "eval")
    return sum(x for k in range(-60 * 60, 60 * 60 + 1) for x in [F(k, 60)] if eval(f, {**ENV, "x": x}) == 0)


@rule("@ at a temperature of C degrees Celsius, where |C @| ≤ #. The Fahrenheit temperature is F = (9/5)C + 32. Which of the following inequalities describes the same range in degrees Fahrenheit?")
def _(g, q):
    def fits(o):
        inside, tol = re.fullmatch(r"\|(F .+)\| ≤ (\d+)", o).groups()
        inside = inside.replace("F", "t")
        return all((abs(ev(f"c {g[1]}", c=c)) <= N(g[2])) == (abs(ev(inside, t=F(9, 5) * c + 32)) <= int(tol)) for k in range(-200, 201) for c in [F(k, 2)])
    return fits


@rule("How many integers x satisfy # < @ ≤ #?")
def _(g, q):
    return sum(N(g[0]) < ev(g[1], x=x) <= N(g[2]) for x in range(-90, 91))


@rule("The polynomial x³ + ax² + bx @, where a and b are constants, is divisible by both (@) and (@). What is the value of a?")
def _(g, q):
    c = int(N(g[0].replace("+ ", "").replace("− ", "−")))
    r, s = (next(x for x in range(-9, 10) if ev(f, x=x) == 0) for f in g[1:])
    return next(a for a in range(-40, 41) for b in range(-150, 151) if all(x ** 3 + a * x * x + b * x + c == 0 for x in (r, s)))


@rule("For all values of x, (px @)(qx @) = #x² + kx + #, where p and q are positive integers. What is the @ possible value of k?")
def _(g, q):
    big = int(N(g[2]))
    ks = [ev(f"(px {g[0]})(qx {g[1]})", p=p, q=r, x=1) - big - N(g[3]) for p in range(1, big + 1) for r in range(1, big + 1) if p * r == big]
    return max(ks) if g[4] == "greatest" else min(ks)


@rule("The real numbers x and y satisfy x + y = # and xy = #. What is the value of @?")
def _(g, q):
    x, y = roots(1, -N(g[0]), N(g[1]))
    assert abs(x.imag) < 1e-9
    return ev(g[2], x=x.real, y=y.real)


@rule("A polynomial function f of degree 3 has exactly two different zeros: #, which is a zero of multiplicity 2, and #. If f(0) = #, what is the value of f(#)?")
def _(g, q):
    r, s, c, x = map(N, g)
    return c * ((x - r) / r) ** 2 * (x - s) / -s


@rule("If y = @ and @ ≠ @, which of the following gives x in terms of y?")
def _(g, q):
    def fits(o):
        xs = [ev(o.replace("x = ", ""), y=F(k, 7) + 31) for k in range(1, 6)]
        return all(ev(g[0], x=x) == F(k, 7) + 31 for k, x in zip(range(1, 6), xs))
    return fits


@rule("In the standard (x, y) coordinate plane, the graphs of y = @ and y = @ intersect at two points. What is the distance between the two points?")
def _(g, q):
    pts = [(x, ev(g[1], x=x)) for x in range(-30, 31) if ev(g[0], x=x) == ev(g[1], x=x)]
    assert len(pts) == 2
    return dist(*pts)


@rule("What value of x satisfies √(@) − √(@) = #?")
def _(g, q):
    def fits(o):
        a, b = ev(g[0], x=ev(o)), ev(g[1], x=ev(o))
        return a >= 0 and b >= 0 and near(math.sqrt(a) - math.sqrt(b), N(g[2]))
    return fits


@rule("If x is a nonzero real number and x @ 1/x = #, what is the value of @?")
def _(g, q):
    x = roots(1, -N(g[1]), 1 if g[0] == "+" else -1)[1].real
    return ev(g[2], x=x)


# ------------------------------------------------------------------- functions

@rule("The function f is defined by f(x) = @ for x < # and f(x) = @ for x ≥ #. What is the value of f(f(#))?")
def _(g, q):
    f = lambda x: ev(g[0] if x < N(g[1]) else g[2], x=x)
    return f(f(int(N(g[4]))))


@rule("If f(@) = @ for all real values of x, what is the value of f(#)?")
def _(g, q):
    found = [ev(g[1], x=x) for x in range(-60, 61) if ev(g[0], x=x) == N(g[2])]
    assert len(found) == 1
    return found[0]


@rule("The table gives all the values of the functions f and g, each of which has an inverse. What is the value of @?")
def _(g, q):
    rows = [[int(c) for c in r] for r in table(q)]
    look = {"f": {r[0]: r[1] for r in rows}, "g": {r[0]: r[2] for r in rows}}
    look.update({k + "⁻¹": {v: x for x, v in look[k].items()} for k in "fg"})
    outer, inner, a = re.fullmatch(r"([fg](?:⁻¹)?)\(([fg](?:⁻¹)?)\((\d)\)\)", g[0]).groups()
    return look[outer][look[inner][int(a)]]


@rule("The function f is defined by f(x) = √(@)/(@). How many integers are in the domain of f?")
def _(g, q):
    return sum(ev(g[0], x=x) >= 0 and ev(g[1], x=x) != 0 for x in range(-50, 51))


@rule("The domain of the function f is all real numbers, and its range is # ≤ y ≤ #. What is the range of the function g defined by g(x) = @f(@) @?")
def _(g, q):
    lo, hi = int(N(g[0])), int(N(g[1]))
    ys = [ev(f"{g[2]}v {g[4]}", v=F(k, 4)) for k in range(4 * lo, 4 * hi + 1)]
    return lambda o: [N(o.split(" ≤ y ≤ ")[0]), N(o.split(" ≤ y ≤ ")[1])] == [min(ys), max(ys)]


def drawn(q):
    pts = q["stimulus"]["figure"]["lines"][0]["points"]

    def f(x):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if x0 <= x <= x1:
                return F(y0) + F(y1 - y0) * (x - x0) / (x1 - x0)
    return f


@rule("The complete graph of the function f is shown. What is the value of f(f(#))?")
def _(g, q):
    f = drawn(q)
    return f(f(N(g[0])))


@rule("The complete graph of the function f is shown. If g(x) = @f(@) @, what is the value of g(#)?")
def _(g, q):
    return ev(f"({g[0]})v {g[2]}", v=drawn(q)(ev(g[1], x=N(g[3]))))


@rule("@ sells # @ a week at # each. For every $1 increase in the price, it sells # fewer @ a week. What price gives the greatest weekly revenue?",
      "@ sells # @ a week at # each. For every $1 increase in the price, it sells # fewer @ a week. What is the greatest weekly revenue it can earn?")
def _(g, q):
    sold, price, k = N(g[1]), N(g[3]), N(g[4])
    best = max(((price + F(x, 2)) * (sold - k * F(x, 2)), price + F(x, 2)) for x in range(400))
    return best["What price" in q["prompt"]]


@rule("The quadratic function f has a least value of #. If f(#) = f(#) = #, what is the value of f(#)?")
def _(g, q):                                # Lagrange through the two points and the vertex
    k, a, b, y, x = map(N, g)
    pts = [(a, y), (b, y), ((a + b) / 2, k)]
    return sum(v * math.prod((x - u) / (t - u) for u, _w in pts if u != t) for t, v in pts)


@rule("For which values of k does the equation @ = 0 have two different real solutions?", "For which values of k does the equation @ = 0 have no real solutions?")
def _(g, q):
    real = "two different" in q["prompt"]
    a, c = ev(g[0].replace("kx", "0"), x=1) - ev(g[0].replace("kx", "0"), x=0), ev(g[0].replace("kx", "0"), x=0)

    def inside(o, k):
        nums = [N(v) for v in re.findall(r"−?\d+", o)]
        return k < nums[0] or k > nums[1] if " or " in o else nums[0] < k < nums[1]
    # the least value of ax² + kx + c, at x = −k/(2a), is negative, or positive
    low = lambda k: a * (-k / (2 * a)) ** 2 + k * (-k / (2 * a)) + c
    return lambda o: all(inside(o, k) == (low(k) < 0 if real else low(k) > 0) for j in range(-2000, 2001) for k in [F(j, 3)])


MANY = {"twice": 2, "3 times": 3, "4 times": 4, "5 times": 5}


@rule("One solution of the equation x² − #x + c = 0 is @ the other solution. What is the value of c?")
def _(g, q):
    return next(r * s for r in range(1, 200) for s in [r * MANY[g[1]]] if r + s == N(g[0]))


@rule("One solution of the equation x² − bx + # = 0 is @ the other solution, and b is positive. What is the value of b?")
def _(g, q):
    return next(r + s for r in range(1, 200) for s in [r * MANY[g[1]]] if r * s == N(g[0]))


@rule("Culture A starts with # cells and doubles every # hours. Culture B starts with # cells and doubles every # hours. After how many hours will the two cultures have the same number of cells?")
def _(g, q):
    a, h, b, k = (float(N(x)) for x in g)
    return lambda o: near(math.log2(a) + float(ev(o)) / h, math.log2(b) + float(ev(o)) / k)


@rule("@ is now # and @ by #% every # years. Which expression gives this amount @ @ from now?")
def _(g, q):
    start, rate, years = float(N(g[1])), float(N(g[3])) / 100, float(N(g[4]))
    factor = 1 + rate if g[2] == "increases" else 1 - rate
    per_year = {"months": 1 / 12, "decades": 10}[g[6]]
    return lambda o: all(near(ev(o, **{g[5]: t}), start * factor ** (t * per_year / years)) for t in (1.0, 7.0, 30.0))


@rule("The function f is defined by f(x) = a · b^x, where a and b are positive constants. If f(#) = # and f(#) = #, what is the value of f(#)?")
def _(g, q):
    p, y, r, z, x = (float(N(v)) for v in g)
    slope = (math.log(z) - math.log(y)) / (r - p)
    return math.exp(math.log(y) + slope * (x - p))


@rule("A radioactive sample decays exponentially. After # @, # of the original amount remains. How many more @ must pass until # of the original amount remains?")
def _(g, q):
    t, a, b = N(g[0]), N(g[2]), N(g[4])
    return float(t) * math.log(b) / math.log(a) - float(t)


@rule("A radioactive sample decays exponentially. It has a mass of # grams now and will have a mass of # grams # @ from now. What will its mass be, in grams, # @ from now?")
def _(g, q):
    m0, m1, t, u = float(N(g[0])), float(N(g[1])), float(N(g[2])), float(N(g[4]))
    return m0 * math.exp(math.log(m1 / m0) / t * u)


@rule("For every positive integer n, the sum of the first n terms of a sequence is @. What is the #@ term of the sequence?")
def _(g, q):
    terms = []
    for k in range(1, int(N(g[1])) + 1):
        terms.append(ev(g[0], n=k) - sum(terms))
    return terms[-1]


@rule("The first three terms of a geometric sequence are x, x + #, and x + #, in that order. What is the value of x?",
      "The first three terms of a geometric sequence are x, x + #, and x + #, in that order. What is the fourth term of the sequence?")
def _(g, q):
    p, r = N(g[0]), N(g[1])
    found = [x for x in range(1, 400) if F(x + p, x) == F(x + r, x + p)]
    assert len(found) == 1
    x = found[0]
    return x if "value of x" in q["prompt"] else (x + r) ** 2 / (x + p)


@rule("A ball is dropped from a height of # @. After each bounce it rises to # of the height from which it last fell. In the limit, as the number of bounces grows without end, what is the total distance, in @, that the ball travels?")
def _(g, q):
    h, r, total = float(N(g[0])), float(N(g[2])), 0.0
    for _k in range(400):
        total += h + h * r
        h *= r
    return total


@rule("A sequence is defined by a₁ = # and aₙ₊₁ = 1/(1 − aₙ) for every positive integer n. What is the value of the #@ term?")
def _(g, q):
    a = N(g[0])
    for _k in range(int(N(g[1])) - 1):
        a = 1 / (1 - a)
    return a


@rule("In a sequence, the first term is #, the second term is #, and every later term is the term before it minus the term before that. What is the #@ term?")
def _(g, q):
    a, b = N(g[0]), N(g[1])
    for _k in range(int(N(g[2])) - 1):
        a, b = b, b - a
    return a


@rule("If log_b(#) = @ and log_b(#) = @, which of the following equals log_b(#)?")
def _(g, q):
    log = lambda v: math.log(v) / math.log(7.3)
    return lambda o: near(ev(o, **{g[1]: log(N(g[0])), g[3]: log(N(g[2]))}), log(N(g[4])))


@rule("What value of x satisfies log@(x) + log@(x − #) = #?")
def _(g, q):
    b, a, k = float(g[0].translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789"))), N(g[2]), N(g[3])
    return lambda o: ev(o) > a and near(math.log(ev(o), b) + math.log(ev(o) - a, b), k)


@rule("The numbers a, b, and x are positive, and none of them is 1. If log_a(x) = # and log_b(x) = #, what is the value of log_(@)(x)?")
def _(g, q):
    x = 1000.0
    a, b = x ** (1 / N(g[0])), x ** (1 / N(g[1]))
    return math.log(x) / math.log(ev(g[2], a=a, b=b))


@rule("The loudness L of a sound, in decibels, is L = 10 log(I/c), where I is the intensity of the sound, c is a constant, and the logarithm has base 10. The loudness of one sound is # decibels, and that of a second sound is # decibels. The intensity of the first sound is how many times the intensity of the second?")
def _(g, q):
    return 10 ** (float(N(g[0])) / 10) / 10 ** (float(N(g[1])) / 10)


@rule("On a certain scale, a signal of strength S has a rating of R = # log(S), where the logarithm has base 10. One signal has a rating of #. What is the rating of a signal # times as strong?")
def _(g, q):
    c, r, k = (float(N(x)) for x in g)
    return c * math.log10(10 ** (r / c) * k)


# ------------------------------------------------------------------- geometry

@rule("A tank in the shape of a cone stands with its point down. The top of the tank is a circle with a radius of # @, and the tank is # @ deep. Water in the tank is # @ deep at the center. What is the volume of the water, in cubic @?")
def _(g, q):                                # the water is the whole tank scaled down in all three directions
    r, h, d = float(N(g[0])), float(N(g[2])), float(N(g[4]))
    return math.pi * r * r * h / 3 * (d / h) ** 3


@rule("Two @ are similar solids. Their surface areas are # square inches and # square inches. The volume of the @ one is # cubic inches. What is the volume, in cubic inches, of the @ one?")
def _(g, q):
    small, large, v = (float(N(g[i])) for i in (1, 2, 4))
    return v * (large / small) ** (1.5 if g[3] == "smaller" else -1.5)


@rule("A rectangular @ is # @ long and # @ wide. A path of the same width on all four sides surrounds it. The area of the path alone is # square @. How wide is the path, in @?")
def _(g, q):
    a, b, area = N(g[1]), N(g[3]), N(g[5])
    return lambda o: 2 * ev(o) * a + 2 * ev(o) * b + 4 * ev(o) ** 2 == area


@rule("A ball with a radius of # inches just fits in a closed cylinder: it touches the top, the bottom, and the side all the way around. What is the volume, in cubic inches, of the space in the cylinder that the ball does not fill?")
def _(g, q):                                # add up thin slices
    r, k = float(N(g[0])), 20000
    return sum(math.pi * r * r - math.pi * (r * r - z * z) for j in range(k) for z in [-r + (j + 0.5) * 2 * r / k]) * 2 * r / k


@rule("The largest possible cylinder is cut from a wooden cube with edges # inches long. The bases of the cylinder lie in two opposite faces of the cube. What is the volume, in cubic inches, of the wood that is cut away?")
def _(g, q):
    s = float(N(g[0]))
    return s * (s * s - math.pi * s * s / 4)


@rule("Three faces of a rectangular box that meet at one corner have areas of #, #, and # square centimeters. What is the length, in centimeters, of the longest edge of the box?",
      "Three faces of a rectangular box that meet at one corner have areas of #, #, and # square centimeters. What is the volume of the box, in cubic centimeters?")
def _(g, q):
    areas = sorted(int(N(x)) for x in g)
    x, y, z = next((x, y, z) for x in range(1, 40) for y in range(x, 40) for z in range(y, 40) if sorted((x * y, x * z, y * z)) == areas)
    return z if "longest" in q["prompt"] else x * y * z


@rule("Each of three circles is tangent to the other two, and no circle lies inside another. The distances between their centers are #, #, and # inches. What is the @, in @ inches, of the largest circle?",
      "Each of three circles is tangent to the other two, and no circle lies inside another. The distances between their centers are #, #, and # inches. What is the @, in inches, of the largest circle?")
def _(g, q):
    a, b, c = (N(x) for x in g[:3])
    r = max((x, a - x, b - x) for k in range(1, 100) for x in [F(k, 2)] if (a - x) + (b - x) == c)
    return math.pi * float(max(r)) ** 2 if g[3] == "area" else max(r)


@rule("Two parallel chords of a circle are on @ of the center and are # units apart. The longer chord is # units long and lies # units from the center. What is the length of the shorter chord?")
def _(g, q):
    gap, long, d = (float(N(x)) for x in g[1:])
    y = d + gap if g[0] == "the same side" else d - gap        # heights of the chords above the center
    r = dist((0, 0), (long / 2, d))
    return 2 * math.sqrt(r * r - y * y)


@rule("A sector with a central angle of #° is cut from a paper circle with a radius of # inches. The two straight edges of the sector are joined, without overlap, to form a cone. What is the height of the cone, in inches?")
def _(g, q):
    arc = math.radians(N(g[0])) * float(N(g[1]))
    return math.sqrt(float(N(g[1])) ** 2 - (arc / (2 * math.pi)) ** 2)


def polygon_area(pts):
    return abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))) / 2


@rule("A square with an area of # square units is inscribed in a circle. What is the area, in square units, of the region inside the circle and outside the square?")
def _(g, q):
    s = math.sqrt(N(g[0]))
    return math.pi * dist((0, 0), (s / 2, s / 2)) ** 2 - s * s


@rule("A regular hexagon with sides # units long is inscribed in a circle. What is the area, in square units, of the region inside the circle and outside the hexagon?")
def _(g, q):
    r = float(N(g[0]))
    pts = [(r * math.cos(math.radians(60 * k)), r * math.sin(math.radians(60 * k))) for k in range(6)]
    assert near(dist(pts[0], pts[1]), r)
    return math.pi * r * r - polygon_area(pts)


@rule("Points A, B, and C divide a circle into three arcs whose lengths are in the ratio #:#:#. What is the measure, in degrees, of the @ angle of triangle ABC?")
def _(g, q):
    p = [float(N(x)) for x in g[:3]]
    turn = [0, p[0] / sum(p), (p[0] + p[1]) / sum(p)]
    A, B, C = [(math.cos(2 * math.pi * t), math.sin(2 * math.pi * t)) for t in turn]
    angles = (angle(B, A, C), angle(A, B, C), angle(A, C, B))
    return max(angles) if g[3] == "largest" else min(angles)


@rule("The legs of a right triangle are x and x @ units long, and its hypotenuse is x @ units long. What is the @ of the triangle, in ~units?")
def _(g, q):
    sides = next((x, y, z) for x in range(1, 200) for y, z in [(ev(f"x {g[0]}", x=x), ev(f"x {g[1]}", x=x))] if y > 0 and x * x + y * y == z * z)
    return F(sides[0] * sides[1], 2) if g[2] == "area" else sum(sides)


@rule("In triangle ABC, the measure of angle B is #° and the measure of angle C is #°. The altitude from A meets side BC at D, and AB is @ units long. How long is side BC, in units?")
def _(g, q):                                # law of sines
    b, c, ab = float(N(g[0])), float(N(g[1])), float(ev(g[2]))
    return ab * math.sin(math.radians(180 - b - c)) / math.sin(math.radians(c))


@rule("@ #-@ ladder leans against a vertical wall with its base # @ from the wall. The top of the ladder then slides # @ down the wall. How many @ does the base slide away from the wall?")
def _(g, q):
    L, a, down = float(N(g[1])), float(N(g[3])), float(N(g[5]))
    top = math.sqrt(L * L - a * a) - down
    return math.sqrt(L * L - top * top) - a


@rule("In a right triangle, the altitude to the hypotenuse divides the hypotenuse into segments that are # and # units long. What is the area of the triangle, in square units?",
      "In a right triangle, the altitude to the hypotenuse divides the hypotenuse into segments that are # and # units long. How long is the @ leg of the triangle, in units?",
      "In a right triangle, the altitude to the hypotenuse divides the hypotenuse into segments that are # and # unit long. What is the area of the triangle, in square units?",
      "In a right triangle, the altitude to the hypotenuse divides the hypotenuse into segments that are # and # unit long. How long is the @ leg of the triangle, in units?")
def _(g, q):                                # the right angle lies on the circle whose diameter is the hypotenuse
    p, r = float(N(g[0])), float(N(g[1]))
    rad = (p + r) / 2
    top = (p, math.sqrt(rad ** 2 - (p - rad) ** 2))
    legs = sorted((dist((0, 0), top), dist((p + r, 0), top)))
    if len(g) == 2:
        return legs[0] * legs[1] / 2
    return legs[1] if g[2] == "longer" else legs[0]


@rule("From a point on level ground, the angle of elevation to the top of @ is #°. From a point # feet closer to its base, the angle is #°. Which expression gives the height, in feet?")
def _(g, q):
    a, d, b = (math.radians(N(g[1])), float(N(g[2])), math.radians(N(g[3])))
    return lambda o: near(ev(o) / math.tan(a) - ev(o) / math.tan(b), d) and ev(o) > 0


@rule("Two points on level ground are # feet apart, on opposite sides of @ and in line with its base. From the first point the angle of elevation to the top is #°, and from the second it is #°. Which expression gives the height, in feet?")
def _(g, q):
    d, a, b = float(N(g[0])), math.radians(N(g[2])), math.radians(N(g[3]))
    return lambda o: near(ev(o) / math.tan(a) + ev(o) / math.tan(b), d)


@rule("If sin θ @ cos θ = #, what is the value of (sin θ)(cos θ)?")
def _(g, q):
    s = 1 if g[0] == "+" else -1
    f = lambda t: math.sin(t) + s * math.cos(t) - float(N(g[1]))
    grid = [k * 2 * math.pi / 5000 for k in range(5001)]
    lo, hi = next((a, b) for a, b in zip(grid, grid[1:]) if f(a) * f(b) <= 0)
    for _k in range(80):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if f(lo) * f(mid) <= 0 else (mid, hi)
    return math.sin(lo) * math.cos(lo)


@rule("Two sides of a triangle are # and # units long, and the angle θ between them is @. The area of the triangle is # square units. What is cos θ?")
def _(g, q):
    a, b, area = float(N(g[0])), float(N(g[1])), float(N(g[3]))
    t = math.asin(2 * area / (a * b))
    return math.cos(math.pi - t if g[2] == "obtuse" else t)


@rule("In right triangle ABC, angle C is the right angle and tan A = #. The area of the triangle is # square units. What is the @, in units?")
def _(g, q):
    near_leg = math.sqrt(2 * N(g[1]) / N(g[0]))
    far = near_leg * float(N(g[0]))
    hyp = math.hypot(near_leg, far)
    return hyp if "hypotenuse" in g[2] else near_leg + far + hyp


@rule("@ # @ due @, turns #° toward the north, and then goes # @ in a straight line. Which expression gives the distance, in @, from the starting point?")
def _(g, q):
    a, turn, b = float(N(g[1])), math.radians(N(g[4])), float(N(g[5]))
    end = (a + b * math.cos(turn), b * math.sin(turn))
    return lambda o: near(ev(o), dist((0, 0), end))


@rule("@ are # miles apart. An observer at each of them measures the angle between the line AB and the line to @. Angle PAB is #° and angle PBA is #°. Which expression gives the distance, in miles, from @ to P?")
def _(g, q):
    d, a, b = float(N(g[1])), math.radians(N(g[3])), math.radians(N(g[4]))
    x = d * math.tan(b) / (math.tan(a) + math.tan(b))          # P = (x, x tan a) with A at 0 and B at d
    P = (x, x * math.tan(a))
    return lambda o: near(ev(o), dist(P, (0, 0) if g[5] == "A" else (d, 0)))


@rule("Over time, @ rises and falls like a cosine curve. It reaches its greatest value, # @, at t = # @, and it next reaches its least value, # @, at t = # @. Which equation gives the value y, in @, at time t?")
def _(g, q):
    hi, t0, lo, t1 = (float(N(g[i])) for i in (1, 3, 5, 7))

    def fits(o):
        f = lambda t: ev(o.replace("y = ", ""), t=t)
        between = [f(t0 + (t1 - t0) * k / 50) for k in range(51)]
        return near(f(t0), hi) and near(f(t1), lo) and all(a > b for a, b in zip(between, between[1:]))
    return fits


@rule("How many values of x with 0 ≤ x < 2π satisfy the equation @ = 0?")
def _(g, q):
    text = re.sub(r"(sin|cos)²x", "s²", g[0])
    text = re.sub(r"(sin|cos) x", "s", text)
    func = math.sin if "sin" in g[0] else math.cos
    a, b, c = coefficients(text, "s")
    hits = 0
    for r in roots(a, b, c):
        assert abs(r.imag) < 1e-9
        hits += sum(near(func(math.radians(k)), r.real) for k in range(360)) if near(r.real * 2, round(r.real * 2)) else 0
        if not near(r.real * 2, round(r.real * 2)) and abs(r.real) < 1:
            values = [func(math.radians(k)) - r.real for k in range(361)]
            hits += sum(x * y < 0 for x, y in zip(values, values[1:]))
    return hits


def regular(sides, up):
    """A regular polygon on the side from P = (0, 0) to Q = (1, 0): the vertex next to P."""
    t = math.radians(180 * (sides - 2) / sides)
    return (math.cos(t), math.sin(t) if up else -math.sin(t))


SIDES = {"equilateral triangle": 3, "square": 4, "regular pentagon": 5, "regular hexagon": 6, "regular octagon": 8, "regular nonagon": 9, "regular decagon": 10, "regular 12-sided polygon": 12}


@rule("A@ and a @ lie on opposite sides of a common side PQ. What is the measure, in degrees, of the angle at P that is outside both figures and less than 180°?",
      "A@ and a @ lie on opposite sides of a common side PQ. Point R is the vertex of the first figure next to P (other than Q), and point S is the vertex of the second figure next to P (other than Q). What is the measure, in degrees, of angle PRS?")
def _(g, q):
    R, S = regular(SIDES[re.sub("^n? ", "", g[0])], True), regular(SIDES[g[1]], False)
    return angle((0, 0), R, S) if "PRS" in q["prompt"] else angle(R, (0, 0), S)


def isosceles(A):
    """Angle ABD for AB = AC = 1, with D on AC and BD = BC."""
    t = math.radians(A)
    B, C = (0.0, 0.0), None
    Apt = (math.cos(math.radians((180 - A) / 2)), math.sin(math.radians((180 - A) / 2)))
    C = (2 * Apt[0], 0.0)
    u = ((Apt[0] - C[0]), (Apt[1] - C[1]))
    s = -2 * ((C[0] - B[0]) * u[0] + (C[1] - B[1]) * u[1])     # |C + s·u − B| = |C − B|, s ≠ 0
    D = (C[0] + s * u[0], C[1] + s * u[1])
    assert 0 < s < 1 and t > 0
    return angle(Apt, B, D)


@rule("In triangle ABC, AB = AC and the measure of angle A is #°. Point D is on side AC, and BD = BC. What is the measure, in degrees, of angle ABD?")
def _(g, q):
    return isosceles(float(N(g[0])))


@rule("In triangle ABC, AB = AC. Point D is on side AC, BD = BC, and the measure of angle ABD is #°. What is the measure, in degrees, of angle A?")
def _(g, q):
    return next(A for A in range(1, 60) if near(isosceles(A), N(g[0])))


def bisectors(A, B):
    """Angle BPC where the bisectors of angles B and C meet, from the coordinates of the triangle."""
    C = 180 - A - B
    a, b, c = (math.sin(math.radians(v)) for v in (A, B, C))
    pB, pC, pA = (0.0, 0.0), (a, 0.0), (c * math.cos(math.radians(B)), c * math.sin(math.radians(B)))
    P = tuple((a * x + b * y + c * z) / (a + b + c) for x, y, z in zip(pA, pB, pC))
    return angle(pB, P, pC)


@rule("In triangle ABC, the bisectors of angles B and C meet at point P. The measure of angle A is #°. What is the measure, in degrees, of angle BPC?")
def _(g, q):
    A = float(N(g[0]))
    assert near(bisectors(A, (180 - A) * 0.3), bisectors(A, (180 - A) * 0.6))
    return bisectors(A, (180 - A) * 0.3)


@rule("In triangle ABC, the bisectors of angles B and C meet at point P, and the measure of angle BPC is #°. What is the measure, in degrees, of angle A?")
def _(g, q):
    return next(A for A in range(1, 179) if near(bisectors(A, (180 - A) * 0.4), N(g[0])))


@rule("All but one of the interior angles of a convex polygon add up to #°. What is the measure, in degrees, of the remaining angle?",
      "All but one of the interior angles of a convex polygon add up to #°. How many sides does the polygon have?")
def _(g, q):
    found = [(k, 180 * (k - 2) - N(g[0])) for k in range(3, 60) if 0 < 180 * (k - 2) - N(g[0]) < 180]
    assert len(found) == 1
    return found[0]["remaining" in q["prompt"]]


@rule("In the standard (x, y) coordinate plane, an ellipse has its center at (#, #) and its axes parallel to the coordinate axes. It is tangent to both the x-axis and the y-axis. Which of the following is an equation of the ellipse?")
def _(g, q):
    h, k = N(g[0]), N(g[1])

    def fits(o):
        f = lambda x, y: ev(o.removesuffix(" = 1"), x=F(x), y=F(y))
        return f(h, k) == 0 and f(0, k) == 1 and f(h, 0) == 1
    return fits


@rule("In the standard (x, y) coordinate plane, the point (@) is the same distance from A(@) as it is from B(@). What is the value of p?")
def _(g, q):
    a, b = vector(g[1]), vector(g[2])

    def fits(o):
        P = [ev(t, p=ev(o)) for t in g[0].split(", ")]
        return (P[0] - a[0]) ** 2 + (P[1] - a[1]) ** 2 == (P[0] - b[0]) ** 2 + (P[1] - b[1]) ** 2
    return fits


@rule("In the standard (x, y) coordinate plane, a path goes in a straight line from A(@) to a point on the x-axis, and then in a straight line to B(@). What is the length, in coordinate units, of the shortest such path?")
def _(g, q):
    a, b = ([float(v) for v in vector(t)] for t in g)
    f = lambda x: dist(a, (x, 0)) + dist((x, 0), b)
    lo, hi = min(a[0], b[0]), max(a[0], b[0])
    for _k in range(200):
        s, t = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        lo, hi = (lo, t) if f(s) < f(t) else (s, hi)
    return f(lo)


@rule("In the standard (x, y) coordinate plane, the circle @ = 0 crosses the @-axis at two points. How far apart, in coordinate units, are the two points?")
def _(g, q):
    hits = roots(*coefficients(g[0].replace("y" if g[1] == "x" else "x", "(0)"), g[1]))
    return (hits[1] - hits[0]).real


@rule("Three vertices of a parallelogram in the standard (x, y) coordinate plane are A(@), B(@), and C(@). The vertices are not listed in any particular order around the figure. Which of the following can NOT be the fourth vertex?")
def _(g, q):
    pts = [vector(t) for t in g]

    def closes(d):                          # opposite sides are equal as vectors, in some order around the figure
        return any([b[0] - a[0], b[1] - a[1]] == [c[0] - d[0], c[1] - d[1]] for a, b, c in itertools.permutations(pts))
    return lambda o: not closes(vector(o))


# ------------------------------------------------------------------- statistics, probability, rates

@rule("A list contains # different positive integers. The mean of the list is # and the median is #. What is the greatest possible value of an integer in the list?",
      "A list contains # positive integers, which need not all be different. The mean of the list is # and the median is #. What is the greatest possible value of an integer in the list?")
def _(g, q):
    size, mean, med = (int(N(x)) for x in g)
    step = 1 if "different positive" in q["prompt"] else 0
    half = size // 2
    # for each possible greatest value, the least and the greatest sum of a list that has it
    ok = []
    for top in range(med, size * mean):
        if top < med + half * step:
            continue
        low = sum(1 + i * step for i in range(half)) + sum(med + i * step for i in range(half)) + top
        high = sum(med - i * step for i in range(half + 1)) + sum(top - i * step for i in range(half))
        if low <= size * mean <= high:
            ok.append(top)
    return max(ok)


@rule("The mean of # @ is #. When # of them are removed, the mean of the remaining # is #. What is the mean of the # that were removed?")
def _(g, q):
    k, m1, out, left, m2 = (N(g[i]) for i in (0, 2, 3, 4, 5))
    return lambda o: (left * m2 + out * ev(o)) / k == m1


@rule("In the frequency table, one count is missing and is shown as x. The mean is # @ per @. What is the value of x?")
def _(g, q):
    def fits(o):
        data = [int(v) for v, c in table(q) for _k in range(int(ev(o)) if c == "x" else int(c))]
        return statistics.mean(map(F, data)) == N(g[0])
    return fits


@rule("The high temperatures in one month had a mean of # degrees Celsius and a standard deviation of # degrees Celsius. Each one is changed to degrees Fahrenheit with F = (9/5)C + 32. What are the mean and the standard deviation of the Fahrenheit temperatures?",
      "At a repair shop the lengths of the jobs in one week had a mean of # minutes and a standard deviation of # minutes. The charge for a job is # plus # per minute. What are the mean and the standard deviation of the charges, in dollars?",
      "The scores on a test had a mean of # and a standard deviation of #. The teacher rescales every score by multiplying it by # and then adding #. What are the mean and the standard deviation of the rescaled scores?")
def _(g, q):
    mean, sd = N(g[0]), N(g[1])
    p = q["prompt"]
    f = (lambda v: v * F(9, 5) + 32) if "Celsius" in p else (lambda v: N(g[2]) + N(g[3]) * v) if "charge" in p else (lambda v: v * N(g[2]) + N(g[3]))
    data = [float(f(mean + sd)), float(f(mean - sd))] * 6
    want = (statistics.fmean(data), statistics.pstdev(data))
    return lambda o: all(near(N(a), b) for a, b in zip(re.fullmatch(r"Mean (.+), standard deviation (.+)", o).groups(), want))


@rule("A @ has # @ and # @. A @ of # is chosen at random from all #. What is the probability that the @ has exactly # of the @?")
def _(g, q):
    people = [0] * int(N(g[1])) + [1] * int(N(g[3]))
    all_of = list(itertools.combinations(people, int(N(g[6]))))
    return F(sum(c.count(0) == N(g[9]) for c in all_of), len(all_of))


def chance(prompt):
    """The probability of winning, by listing every equally likely result."""
    s = re.search(r"A spinner has (\d+) equal sections, and (\d+) of them", prompt)
    if s:
        return F(int(s[2]), int(s[1]))
    s = re.search(r"the sum of the two numbers is (\d+)", prompt)
    if s:
        return F(sum(a + b == int(s[1]) for a in range(1, 7) for b in range(1, 7)), 36)
    s = re.search(r"A bag holds (\d+) red and (\d+) blue", prompt)
    draws = list(itertools.permutations("r" * int(s[1]) + "b" * int(s[2]), 2))
    return F(draws.count(("r", "r")), len(draws))


@rule("The price is #, and the player receives a prize only if @. For what value of the prize is the price equal to the average amount, in the long run, that is paid out per game?")
def _(g, q):
    return lambda o: near(N(o) * chance(q["prompt"]), N(g[0]))


@rule("The player receives # if @, and nothing otherwise. What price makes the game fair, so that the price equals the expected amount received?")
def _(g, q):
    return N(g[0]) * chance(q["prompt"])


@rule("@, @, and # other people sit in a row of # chairs. In how many different orders can they sit so that @ and @ @?")
def _(g, q):
    k = int(N(g[3]))
    test = {"sit next to each other": lambda a, b: abs(a - b) == 1, "do not sit next to each other": lambda a, b: abs(a - b) != 1, "sit at the two ends of the row": lambda a, b: {a, b} == {0, k - 1}}[g[6]]
    return sum(test(p.index(0), p.index(1)) for p in itertools.permutations(range(k)))


@rule("A three-digit integer is formed at random from the digits @, and #, with no digit used more than once. What is the probability that the integer @?")
def _(g, q):
    digits = re.findall(r"\d", g[0]) + [g[1]]
    values = [int("".join(p)) for p in itertools.permutations(digits, 3)]
    m = re.fullmatch(r"is (even|odd) and greater than (\d+)", g[2])
    if m:
        good = [v for v in values if v % 2 == (m[1] == "odd") and v > int(m[2])]
    else:
        cut = int(re.fullmatch(r"is a multiple of 5 or is less than (\d+)", g[2])[1])
        good = [v for v in values if v % 5 == 0 or v < cut]
    return F(len(good), len(values))


@rule("A free-throw shooter makes each shot with probability #, independently of the other shots. What is the least number of shots for which the probability of making at least one is greater than #?")
def _(g, q):
    p, bound, none, k = N(g[0]), N(g[1]), F(1), 0
    while 1 - none <= bound:
        none *= 1 - p
        k += 1
    return k


@rule("@ with probability #, independently of the others. If # @, what is the probability that at least one @?")
def _(g, q):
    p, k = N(g[1]), int(N(g[2]))
    return sum(math.prod(p if hit else 1 - p for hit in run) for run in itertools.product((0, 1), repeat=k) if any(run))


@rule("The table describes all # @ in a survey. What percent of all of them @?")
def _(g, q):
    rows = [(N(a), N(b)) for _n, a, b in table(q)]
    assert sum(a for a, _b in rows) == N(g[0])
    return sum(a * b for a, b in rows) / N(g[0])


@rule("The table describes all # @ in a survey. One person is chosen at random from those who @. What is the probability that this person belongs to the group @?")
def _(g, q):
    yes = {name: N(a) * N(b) for name, a, b in table(q)}
    return yes[g[3]] / sum(yes.values())


@rule("The graph shows a driver's distance from home over time. What was the driver's average speed, in miles per hour, over the whole trip, including the stop?")
def _(g, q):
    x, y = q["stimulus"]["figure"]["lines"][0]["points"][-1]
    return F(y) / x


@rule("The graph shows a driver's distance from home over time. The driver then goes straight home by the same road. For the average speed over the whole time, stop included, to be # miles per hour, at what speed, in miles per hour, must the driver return?")
def _(g, q):
    x, y = q["stimulus"]["figure"]["lines"][0]["points"][-1]
    return lambda o: near(2 * y / (x + y / float(ev(o))), N(g[0]))


@rule("The table groups @ into intervals. In which interval is the median?")
def _(g, q):
    data = sorted(name for i, (name, c) in enumerate(table(q)) for _k in range(int(c)))
    order = [name for name, _c in table(q)]
    data.sort(key=order.index)
    return data[len(data) // 2]


@rule("One count in the table is shown as x. One of the @ is chosen at random. For what value of x are the events “@” and “@” independent?")
def _(g, q):
    def fits(o):
        (a, b), (c, d) = [[ev(o) if v == "x" else int(v) for v in row[1:]] for row in table(q)]
        total = a + b + c + d
        return F(a, total) == F(a + b, total) * F(a + c, total)
    return fits


@rule("Of the @, #% are @ and the rest are @. Of the @, #% @, and of the @, #% @. If one of the people who @ is chosen at random, what is the probability that this person is one of the @?")
def _(g, q):
    p, a, b = (int(N(g[i])) for i in (1, 5, 8))
    crowd = [(first, yes) for first, size, rate in ((True, p, a), (False, 100 - p, b)) for yes, k in ((True, rate), (False, 100 - rate)) for _k in range(size * k)]
    chosen = [first for first, yes in crowd if yes]
    return F(sum(chosen), len(chosen))


@rule("If the other counts in the table stay the same, how many more @ are needed so that exactly #~ of all the @?")
def _(g, q):
    a, b = (int(v) for v in table(q)[0][1:])
    share = N(g[1]) / (100 if g[2] == "%" else 1)
    return next(x for x in range(1, 2000) if F(a + x, a + b + x) == share)


@rule("A line of best fit for a large set of data is y = @, where x is the number in the @ column and y is the number in the @ column. Which of the four points in the table is farthest @ the line?")
def _(g, q):
    gap = {name: N(y) - F(ev(g[0], x=N(x))) for name, x, y in table(q)}
    return "Point " + (min if g[3] == "below" else max)(gap, key=gap.get)


@rule("Its equation is y = @. If both quantities are measured in larger units, @ and @, what is the slope of the line? (1 @ = # @; 1 @ = # @)")
def _(g, q):                                # convert two points of the line and join them
    ky, kx = N(g[4]), N(g[7])
    p, r = [(F(x) / kx, F(ev(g[0], x=x)) / ky) for x in (0, 210)]
    return (r[1] - p[1]) / (r[0] - p[0])


@rule("The line for A passes through (@) and (@), and the line for B passes through (@) and (@). In what year do the two lines predict the same value?",
      "The line for A passes through (@) and (@), and the line for B passes through (@) and (@). What value do the two lines predict when their predictions are equal?")
def _(g, q):
    pts = [vector(t) for t in g]
    line = lambda p, r: (lambda x: p[1] + (r[1] - p[1]) / (r[0] - p[0]) * (x - p[0]))
    A, B = line(*pts[:2]), line(*pts[2:])
    x = next(x for x in range(0, 200) if A(x) == B(x))
    return 2010 + x if "what year" in q["prompt"] else A(x)


@rule("@ at a rate of # square feet per minute. How many square yards does it cover in # hours? (1 yard = 3 feet)")
def _(g, q):                                # a square yard is a 3-by-3 square of feet
    return sum(N(g[1]) for _minute in range(60 * int(N(g[2])))) / 3 / 3


@rule("A rectangular tank is # centimeters long, # centimeters wide, and # centimeters high inside. Water flows into the empty tank at # liters per minute. How many minutes does it take to fill the tank?")
def _(g, q):                                # count the 10-centimeter cubes
    a, b, c, rate = (N(x) for x in g)
    return (a / 10) * (b / 10) * (c / 10) / rate


@rule("A floor is # meters by # meters. It will be covered with square tiles whose sides are # centimeters long. Each tile costs #. What is the total cost of the tiles?")
def _(g, q):
    a, b, side, cost = (N(x) for x in g)
    return a * b * 10000 / side ** 2 * cost


@rule("A belt runs without slipping around two wheels. One wheel has a radius of # inches and makes # turns per minute. The other has a radius of # inches. How many degrees does the second wheel turn each second?")
def _(g, q):
    r, turns, s = (float(N(x)) for x in g)
    belt = turns / 60 * 2 * math.pi * r                         # inches per second
    return math.degrees(belt / s)


@rule("A wheel with a diameter of # inches rolls without slipping and makes # full turns per minute. How fast is it rolling, in feet per second?")
def _(g, q):
    return math.pi * float(N(g[0])) / 12 * float(N(g[1])) / 60


@rule("The length of a rectangle is increased by #%. By what percent must the width be decreased so that the area does not change?")
def _(g, q):
    return lambda o: near((100 + N(g[0])) * (100 - N(o)), 10000)


@rule("A store raises the price of a coat by #%. Later it lowers the new price by k%. The final price is #% @ than the original price. What is the value of k?")
def _(g, q):
    end = 100 + N(g[1]) * (1 if g[2] == "higher" else -1)
    return lambda o: (100 + N(g[0])) * (100 - ev(o)) / 100 == end


@rule("A tank is losing water. In the first week it loses #% of its water, and in the second week it loses #% of what is left. After the two weeks # gallons remain. How many gallons were in the tank at the start?")
def _(g, q):
    p, r, end = map(N, g)

    def fits(o):
        left = ev(o) - ev(o) * p / 100
        return left - left * r / 100 == end
    return fits


@rule("The quantity @ varies directly as the @ of @ and inversely as @. When @ = # and @ = #, @ = #. What is @ when @ = # and @ = #?")
def _(g, q):
    e = {"square": 2, "cube": 3}[g[1]]
    law = lambda y, z: float(y) ** e / (math.sqrt(z) if "square root" in g[3] else float(z))
    return float(N(g[9])) * law(N(g[12]), N(g[14])) / law(N(g[5]), N(g[7]))


@rule("Working at the same steady rate, # @ need # days to finish # @. How many @ working at that rate are needed to finish # @ in # days?")
def _(g, q):
    w, d, j, k, t = (N(g[i]) for i in (0, 2, 3, 6, 8))
    return lambda o: j / (w * d) * ev(o) * t == k


@rule("Working at the same steady rate, # @ need # days to finish # @. At that rate, how many days do # @ need to finish # @?")
def _(g, q):
    w, d, j, v, k = (N(g[i]) for i in (0, 2, 3, 5, 7))
    return lambda o: j / (w * d) * v * ev(o) == k


@rule("The # @ are @, @, and @. The ratio of @ to @ is #:#, and the ratio of @ to @ is #:#. How many @ are there?")
def _(g, q):
    total, a, b, c, e = (N(g[i]) for i in (0, 7, 8, 11, 12))
    first, second, third = next((x, y, total - x - y) for y in range(1, int(total)) for x in [y * a / b] if x + y < total and y * e == c * (total - x - y))
    return {g[2]: first, g[3]: second, g[4]: third}[g[13]]


@rule("On a map, 1 inch represents # miles. @ has an area of # square inches on the map, and on average # people live there per square mile. How many people live there?")
def _(g, q):
    s, area, people = N(g[0]), N(g[2]), N(g[3])
    return (area * s) * (1 * s) * people                        # a strip 1 inch wide and as long as the area


@rule("On a map, 1 inch represents # miles. @ has an area of # square inches on the map, and # people live there. On average, how many people live there per square mile?")
def _(g, q):
    s, area, people = N(g[0]), N(g[2]), N(g[3])
    return people / ((area * s) * (1 * s))


# ------------------------------------------------------------------- using them

def key(q):
    return next(c["text"] for c in q["choices"] if c["id"] == q["correct_choice"])


def options(q):
    return [c["text"] for c in q["choices"]]


def find(q):
    for pattern, fn, _t in RULES:
        m = pattern.search(q["prompt"])
        if m and (m.end() == len(q["prompt"]) or q["prompt"][m.end():].startswith((" (Note", " (1 liter"))):
            return m.groups(), fn
    return None, None


def fitting(q):
    """The options that the check accepts, or None if no check reads this question."""
    parts, fn = find(q)
    if fn is None:
        return None
    want = fn(parts, q)
    if callable(want):
        return [o for o in options(q) if want(o)]
    if isinstance(want, str):
        return [o for o in options(q) if o == want]
    return [o for o in options(q) if near(ev(o), want)]


def structures():
    return [(skill, fn) for skill, fns in hard_act.SKILLS.items() for fn in fns]


def draws(fn, count, start=0):
    util.set_option_count(4)
    family = retrying(fn)
    return [family(random.Random(seed), "hard") for seed in range(start, start + count)]


def generated():
    """The questions of this module in the built ACT, if it has been built with them."""
    for path in sorted((EXAM / "questions").rglob("*-data.json")):
        for q in json.loads(path.read_text(encoding="utf-8")):
            if "multistep" in q.get("tags", []):
                yield q


class Keys(unittest.TestCase):
    def check(self, q, where):
        found = fitting(q)
        if found is None:
            return False
        self.assertEqual(found, [key(q)], f"{where}: {q['prompt']}\n{options(q)}")
        return True

    def test_every_key_is_the_only_option_that_fits(self):
        read = collections.Counter()
        for _skill, fn in structures():
            for q in draws(fn, DRAWS):
                read[self.check(q, fn.__name__)] += 1
        self.assertGreaterEqual(read[True] / sum(read.values()), 0.85, read)

    def test_the_built_questions(self):
        qs = list(generated())
        if not qs:
            self.skipTest("the ACT content has not been generated with these questions")
        self.assertEqual(len(qs), hard_act.EACH * len(structures()))
        read = sum(self.check(q, q["question_id"]) for q in qs)
        self.assertGreaterEqual(read / len(qs), 0.85)


class Shape(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bodies = {fn.__name__: draws(fn, STRESS) for _s, fn in structures()}

    def test_bodies_are_valid(self):
        for name, bodies in self.bodies.items():
            for q in bodies[:25]:
                self.assertEqual(helpers.body_problems(q), [], name)
                self.assertEqual((q["subskill"], len(q["choices"])), ("multistep", 4), name)
                self.assertIn("multistep", q["tags"])

    def test_four_options_with_four_values(self):
        letters = {v: 1.3 + 0.37 * k for k, v in enumerate("kmnpqtuvxyd")}
        for name, bodies in self.bodies.items():
            for q in bodies:
                self.assertEqual(len(set(options(q))), 4, name)
                self.assertTrue(all(c["rationale"].strip() for c in q["choices"]), name)
                try:
                    values = [complex(ev(re.sub("^[xy] = |^Point ", "", o), **letters)) for o in options(q)]
                except (ValueError, NameError, SyntaxError, TypeError):
                    continue                # statements, intervals, vectors: read by the checks above
                for a, b in itertools.combinations(values, 2):
                    self.assertFalse(near(a, b), f"{name}: {options(q)}")

    def test_answers_vary(self):
        few = {"fn_table_inverse": 6, "tf_count_solutions": 4, "sp_farthest": 4, "mv_product_size": 6, "av_walkway": 5, "sys_concurrent": 7, "fn_domain_count": 6, "cg_circle_chord": 7, "pr_seating": 7, "lg_scale": 8, "ra_percent_unknown": 12}
        for name, bodies in self.bodies.items():
            answers = collections.Counter(map(key, bodies))
            self.assertGreaterEqual(len(answers), few.get(name, 9), f"{name}: {answers}")
            self.assertLess(max(answers.values()) / len(bodies), 0.45, f"{name}: {answers.most_common(3)}")

    def test_the_right_answer_does_not_stand_out(self):
        """Longest and shortest about a quarter of the time over the batch, and its size among
        numeric options spread over the four ranks."""
        long = short = count = 0
        ranks = collections.Counter()
        for bodies in self.bodies.values():
            for q in bodies:
                sizes, k = list(map(len, options(q))), len(key(q))
                long += (k == max(sizes)) / sizes.count(k)
                short += (k == min(sizes)) / sizes.count(k)
                count += 1
                try:
                    values = [float(ev(o)) for o in options(q)]
                except (ValueError, NameError, SyntaxError, TypeError):
                    continue
                ranks[sorted(values).index(float(ev(key(q))))] += 1
        self.assertTrue(0.2 <= long / count <= 0.3 and 0.2 <= short / count <= 0.3, (long / count, short / count))
        for r in range(4):
            self.assertTrue(0.12 <= ranks[r] / sum(ranks.values()) <= 0.4, ranks)

    def test_no_negative_length_area_volume_or_price(self):
        """A negative option is no choice at all where the quantity is positive (blind reading)."""
        for skill in ("area_volume", "circles", "right_triangles", "angles_polygons", "word_problems", "proportions"):
            for fn in hard_act.SKILLS[skill]:
                for q in self.bodies[fn.__name__]:
                    self.assertTrue(all(float(ev(o)) > 0 for o in options(q)), f"{fn.__name__}: {options(q)}")

    def test_what_the_blind_reading_found(self):
        for q in self.bodies["mv_combination"]:     # equal coefficients in one component give a + b at once
            u, v = [re.findall(r"−?\d+", t) for t in re.findall(r"= ⟨(.+?)⟩", q["prompt"])[:2]]
            self.assertTrue(u[0] != v[0] and u[1] != v[1], q["prompt"])
        for q in self.bodies["sp_farthest"]:        # at least two points lie on the side asked about
            (line, _x, _y, side), _fn = find(q)
            gaps = [N(y) - F(ev(line, x=N(x))) for _name, x, y in table(q)]
            self.assertGreaterEqual(sum((g < 0) == (side == "below") for g in gaps), 2, q["prompt"])
        for q in self.bodies["tr_two_elevations"]:  # nobody stands on both sides of a cliff
            self.assertFalse("opposite sides of a cliff" in q["prompt"])
        for q in self.bodies["tf_sinusoid_fit"]:    # the right midline is not the odd one out
            ends = [o.rsplit(" + ", 1)[1] for o in options(q)]
            self.assertGreaterEqual(ends.count(key(q).rsplit(" + ", 1)[1]), 2, options(q))
        for q in self.bodies["tr_area_angle"]:      # the sign alone rules out one option, not two
            right = key(q).startswith("−")
            self.assertEqual(sum(o.startswith("−") == right for o in options(q)), 3, options(q))

    def test_every_wrong_option_has_its_own_note(self):
        shared = total = 0
        for bodies in self.bodies.values():
            for q in bodies[:60]:
                notes = [c["rationale"] for c in q["choices"] if c["id"] != q["correct_choice"]]
                total += 1
                shared += len(set(notes)) < 3
        self.assertLess(shared / total, 0.05)


class Registered(unittest.TestCase):
    def test_every_math_skill_of_the_act_has_three_or_more_structures(self):
        import yaml
        data = yaml.safe_load((EXAM / "skills.yaml").read_text(encoding="utf-8"))
        math_skills = {s["id"] for d in data["domains"] if d["id"] == "math" for sec in d["sections"] for s in sec["skills"]}
        self.assertEqual(set(hard_act.SKILLS), math_skills)
        self.assertTrue(all(len(v) >= 3 for v in hard_act.SKILLS.values()))
        rows = [r for r in ap_data.load()["act"] if getattr(r[1], "__module__", "") == hard_act.__name__]
        self.assertEqual(len(rows), len(structures()))
        self.assertTrue(all(list(counts) == ["hard"] for _s, _f, counts in rows))


if __name__ == "__main__":
    unittest.main()
