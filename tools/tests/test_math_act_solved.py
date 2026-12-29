"""ACT Math families of math_act.py, the matrices and vectors of gaps_gen.py and the laws of triangles, solved from the prompt alone.

Each check reads what a student sees and finds the answer by another route than the generator: by counting,
by simulation, from coordinates, or by putting every option back into the question. Exactly one option must
then fit, and it must be the keyed one.

Run from the repo root:  python3 -m unittest tools.tests.test_math_act_solved
"""
from __future__ import annotations

import cmath
import collections
import itertools
import math
import random
import re
import unittest
import zlib
from fractions import Fraction as F

from tools.tests import helpers  # noqa: F401  (sets sys.path)
from content_gen import gaps_gen, math_act, precalc_gen, registry, topics_act, util
from tools.audit import twins

DRAWS = 60

# ------------------------------------------------------------------- reading mathematics
_SUPER = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻ˣⁿᵗʸ", "0123456789-xnty")
_SUB = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
_TOKEN = re.compile(r"\s*(?:(\d+(?:\.\d+)?)|(log_\w|log[₀-₉]*|ln)|([⁰¹²³⁴⁵⁶⁷⁸⁹⁻ˣⁿᵗʸ]+)|([√∛])|([a-zA-Zπ]̄?)|([()+\-*/^|]))")


def LOG(base, v):
    return cmath.log(v) / cmath.log(base) if isinstance(v, complex) else math.log(v) / math.log(base)


def code(text):
    """Python for a printed expression."""
    s = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", text.strip().rstrip("."))
    s = s.replace("−", "-").replace("·", "*").replace("×", "*").replace("÷", "/").replace("⟨", "(").replace("⟩", ")")
    out, at, bars, ready = [], 0, 0, False
    while at < len(s):
        m = _TOKEN.match(s, at)
        if not m:
            raise ValueError(f"cannot read {text!r} at {s[at:]!r}")
        at = m.end()
        num, log, sup, rt, name, op = m.groups()
        opens = op == "(" or (op == "|" and not ready)
        if ready and (num or log or rt or name or opens):
            out.append("*")
        if num:
            out.append(f"F('{num}')")
        elif log:
            base = {"ln": "math.e", "log": "10"}.get(log) or (log[4:] if log[3] == "_" else log[3:].translate(_SUB))
            if s[at] != "(":
                raise ValueError(text)
            at += 1
            depth, start = 1, at
            while depth:
                depth += {"(": 1, ")": -1}.get(s[at], 0)
                at += 1
            out.append(f"LOG({base},{code(s[start:at - 1])})")
        elif sup:
            out.append(f"**({code(sup.translate(_SUPER))})")
        elif rt:
            m2 = re.match(r"\d+(?:\.\d+)?|[a-z]", s[at:])
            if m2:
                at += m2.end()
                out.append(f"root({code(m2.group())},{2 if rt == '√' else 3})")
            else:
                at += 1
                depth, start = 1, at
                while depth:
                    depth += {"(": 1, ")": -1}.get(s[at], 0)
                    at += 1
                out.append(f"root({code(s[start:at - 1])},{2 if rt == '√' else 3})")
        elif name:
            out.append({"π": "math.pi", "i": "1j", "e": "math.e"}.get(name, name))
        elif op == "|":
            out.append("abs(" if opens else ")")
            bars += 1
        else:
            out.append("**" if op == "^" else op)
        ready = bool(num or log or sup or rt or name) or op == ")" or (op == "|" and not opens)
    return "".join(out)


def root(v, k):
    v = complex(v) if isinstance(v, complex) else v
    if isinstance(v, complex) or v < 0:
        return cmath.sqrt(v)
    return float(v) ** (1 / k)


def E(text, **values):
    return eval(code(text), {"F": F, "math": math, "LOG": LOG, "root": root, "abs": abs, "__builtins__": {}, **values})


def near(a, b):
    return cmath.isclose(complex(a), complex(b), rel_tol=1e-7, abs_tol=1e-7)


def number(text):
    """The number that an option states."""
    t = text.removesuffix("%").removeprefix("$")
    return E(t)


def ints(text):
    return [int(v.replace("−", "-").replace(",", "")) for v in re.findall(r"(?<![\d.])[−]?\d[\d,]*\d|(?<![\d.])[−]?\d", text)]


def points(text):
    return [(F(a.replace("−", "-")), F(b.replace("−", "-"))) for a, b in re.findall(r"\((−?\d+(?:/\d+)?), (−?\d+(?:/\d+)?)\)", text)]


def gap(p, q):
    return math.dist([float(v) for v in p], [float(v) for v in q])


def sides(equation):
    left, right = equation.split(" = ")
    return lambda x, y: F(E(left, x=F(x), y=F(y))) - F(E(right, x=F(x), y=F(y)))


def slope(line):
    g = sides(line)
    return -(g(1, 0) - g(0, 0)) / (g(0, 1) - g(0, 0))


def circle(equation):
    """Center and square of the radius, from values of the two sides."""
    g = sides(equation)
    k = (g(1, 0) + g(-1, 0)) / 2 - g(0, 0)
    d, e = (g(1, 0) - g(-1, 0)) / 2 / k, (g(0, 1) - g(0, -1)) / 2 / k
    return -d / 2, -e / 2, d * d / 4 + e * e / 4 - g(0, 0) / k


RULES = []


def rule(*patterns):
    def add(fn):
        for p in patterns:
            RULES.append((re.compile(p, re.S), fn))
        return fn
    return add


NUM = r"(−?\d[\d,]*(?:\.\d+)?(?:/\d+)?)"


def I(s):
    return int(s.replace("−", "-").replace(",", ""))


# ------------------------------------------------------------------- expressions with one value
@rule(r"^What is the value of (?!i|.*where|.*…)(.+)\?(?: \(log means.*)?$", r"^If (log.+|y = ln\(e.+|y = e\^.+), what is the value of [ky]\?(?: \(log means.*)?$")
def _(g, q):
    return E(re.sub(r"^y = | = k$", "", g[0]))


@rule(r"^What is the value of (.+), where i = √\(−1\)\?$", r"^For i = √\(−1\), which of the following is equal to (.+)\?$", r"^What is the (?:sum|difference|product) (.+), where i = √\(−1\)\?$",
      r"^What is (?!the )(.+), where i = √\(−1\)\?$", r"^For i = √\(−1\), what is the value of (.+)\?$", r"^Which of the following is equal to (.+/.+), where i = √\(−1\)\?$")
def _(g, q):
    return lambda o: near(E(o), E(g[0]))


# ------------------------------------------------------------------- number properties
@rule(r"What is the greatest common factor of (\d+) and (\d+)\?")
def _(g, q):
    return max(k for k in range(1, 200) if int(g[0]) % k == int(g[1]) % k == 0)


@rule(r"What is the least common multiple of (\d+) and (\d+)\?", r"every (\d+) (?:minutes|seconds),.* every (\d+) (?:minutes|seconds)\. They have just", r"again every (\d+) minutes, and the other every (\d+) minutes\. In how many", r"track every (\d+) minutes, and another circles it every (\d+) minutes")
def _(g, q):
    return next(t for t in range(1, 10 ** 5) if t % int(g[0]) == t % int(g[1]) == 0)


@rule(r"has (\d+) \w+ and (\d+) \w+ and wants to use all of them to make identical")
def _(g, q):
    return max(k for k in range(1, 300) if int(g[0]) % k == int(g[1]) % k == 0)


@rule(r"The greatest common factor of two positive integers is (\d+), and their least common multiple is (\d+)\. If one of the integers is (\d+)")
def _(g, q):
    a = int(g[2])
    return next(b for b in range(1, 2000) if math.gcd(a, b) == int(g[0]) and math.lcm(a, b) == int(g[1]))


@rule(r"every (\d+) seconds and the other every (\d+) seconds\. In the (\d+) minutes that follow")
def _(g, q):
    a, b, m = map(int, g)
    return sum(t % a == t % b == 0 for t in range(1, 60 * m + 1))


@rule(r"least positive integer that is a multiple of (\d+), (\d+), and (\d+)\?")
def _(g, q):
    return next(t for t in range(1, 10 ** 5) if all(t % int(v) == 0 for v in g))


def is_prime(n):
    return n > 1 and all(n % k for k in range(2, int(n ** 0.5) + 1))


@rule(r"What is the greatest prime factor of (\d+)\?")
def _(g, q):
    return max(k for k in range(2, int(g[0]) + 1) if int(g[0]) % k == 0 and is_prime(k))


@rule(r"Which of the following is the prime factorization of (\d+)\?")
def _(g, q):
    return lambda o: E(o) == int(g[0]) and all(is_prime(int(re.match(r"\d+", part).group())) for part in o.split(" · "))


@rule(r"How many positive (?:integers are factors of|factors does) ([\d,]+)")
def _(g, q):
    return sum(I(g[0]) % k == 0 for k in range(1, I(g[0]) + 1))


def divisors(n):
    small = [k for k in range(1, int(n ** 0.5) + 1) if n % k == 0]
    return sorted({*small, *(n // k for k in small)})


@rule(r"If n = (.+), how many positive factors does n have\?", r"If n = (.+), how many of the positive factors of n are multiples of (\d+)\?")
def _(g, q):
    return sum(k % int(g[1] if len(g) > 1 else 1) == 0 for k in divisors(int(E(g[0]))))


@rule(r"If n is an (even|odd) integer, which of the following must be an (even|odd) integer\?")
def _(g, q):
    return lambda o: all(E(o, n=F(n)) % 2 == (g[1] == "odd") for n in range(2 if g[0] == "even" else 1, 12, 2))


@rule(r"If n is a positive integer, which of the following must be (an even integer|a multiple of (\d))\?")
def _(g, q):
    return lambda o: all(E(o, n=F(n)) % int(g[1] or 2) == 0 for n in range(1, 40))


CLAIMS = {"x is even": lambda x, y: x % 2 == 0, "x is odd": lambda x, y: x % 2, "y is even": lambda x, y: y % 2 == 0, "y is odd": lambda x, y: y % 2, "x and y are both odd": lambda x, y: x % 2 and y % 2,
          "x and y are both even": lambda x, y: x % 2 == y % 2 == 0, "Exactly one of x and y is odd": lambda x, y: x % 2 != y % 2, "x and y are both even or both odd": lambda x, y: x % 2 == y % 2}


@rule(r"If x and y are integers and (.+) is (even|odd), which of the following must be true\?")
def _(g, q):
    cases = [(x, y) for x in range(-3, 4) for y in range(-3, 4) if E(g[0], x=x, y=y) % 2 == (g[1] == "odd")]
    return lambda o: all(CLAIMS[o](*c) for c in cases)


@rule(r"Which of the following is (.+) written in scientific notation\?", r"Which of the following is equal to (.+ × 10.+)\?", r"^What is (.+) (times|divided by) (.+), written in scientific notation\?")
def _(g, q):
    want = E(g[0]) if len(g) == 1 else E(g[0]) * E(g[2]) if g[1] == "times" else E(g[0]) / E(g[2])
    science = "scientific" in q["prompt"] or "×" in q["prompt"].split("equal to")[-1] and "×" in q["choices"][0]["text"]
    return lambda o: near(E(o) / F(want) if want else 0, 1) and (not science or 1 <= E(o.split(" × ")[0]) < 10)


@rule(r"(?:produces|holds) (\S+ × 10\S+) .*(?:population of|evenly among) (\S+ × 10[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+)", r"star is (\S+ × 10\S+) .* about (\S+ × 10\S+) kilometers per second")
def _(g, q):
    return lambda o: near(E(o) / (F(E(g[0])) / F(E(g[1]))), 1)


@rule(r"What is (\d+/\d+) written as a (decimal|percent)\?")
def _(g, q):
    return lambda o: near(number(o), E(g[0]) * (100 if g[1] == "percent" else 1))


@rule(r"Which of the following fractions is equal to ([\d.]+)(%?)\?")
def _(g, q):
    return lambda o: near(E(o), E(g[0]) / (100 if g[1] else 1))


@rule(r"Which of the following numbers is the (greatest|least)\?")
def _(g, q):
    size = {c["text"]: float(number(c["text"])) / (100 if c["text"].endswith("%") else 1) for c in q["choices"]}
    return (max if g[0] == "greatest" else min)(size, key=size.get)


@rule(r"which fraction is exactly halfway between (\S+) and (\S+)\?")
def _(g, q):
    return lambda o: E(o) - E(g[0]) == E(g[1]) - E(o)


@rule(r"repeating decimal (0\.\d+)…")
def _(g, q):
    return lambda o: str(int(E(o) * 10 ** (len(g[0]) - 2))).zfill(len(g[0]) - 2) == g[0][2:] and E(o) * 10 ** (len(g[0]) - 2) % 1 != 0


@rule(r"What is the remainder when (\d+) is divided by (\d+)\?")
def _(g, q):
    n = int(g[0])
    while n >= int(g[1]):
        n -= int(g[1])
    return n


@rule(r"Which of the following numbers is divisible by (\d+)\?")
def _(g, q):
    return lambda o: int(o) % int(g[0]) == 0


@rule(r"integer n is divided by (\d+), the remainder is (\d+)\. What is the remainder when (\S+(?: \+ \d+)?) is divided by (\d+)\?")
def _(g, q):
    got = {E(g[2], n=F(int(g[0]) * k + int(g[1]))) % int(g[3]) for k in range(12)}
    assert len(got) == 1, q["prompt"]
    return got.pop()


@rule(r"four-digit number (\w+), in which A stands for one digit, is divisible by (\d)")
def _(g, q):
    fits = [v for v in range(10) if int(g[0].replace("A", str(v))) % int(g[1]) == 0]
    assert len(fits) == 1
    return fits[0]


@rule(r"How many multiples of (\d+) are there from (\d+) to (\d+)", r"How many of the integers from (\d+) to (\d+), including both ends, are divisible by (\d+)")
def _(g, q):
    k, lo, hi = map(int, g) if q["prompt"].startswith("How many multiples") else (int(g[2]), int(g[0]), int(g[1]))
    return sum(v % k == 0 for v in range(lo, hi + 1))


@rule(r"sum of the integers from 1 to (\d+)", r"^What is the value of 1 \+ 2 \+ 3 \+ … \+ (\d+)\?")
def _(g, q):
    return sum(range(1, int(g[0]) + 1))


@rule(r"sum of all the multiples of (\d+) from (\d+) to (\d+)")
def _(g, q):
    return sum(v for v in range(int(g[1]), int(g[2]) + 1) if v % int(g[0]) == 0)


@rule(r"has (\d+) stickers and gives away (\d+)/(\d+)", r"hold (\d+) gallons of water is (\d+)/(\d+) full", r"^()(\d+)/(\d+) of the (\d+) seats")
def _(g, q):
    n, p, k = (int(g[3]), int(g[1]), int(g[2])) if len(g) == 4 else map(int, g)
    return sum(v % k < p for v in range(n))


@rule(r"Of the (\d+) students at a camp, (\S+) are in .* swimmers, (\S+) are beginners")
def _(g, q):
    return int(g[0]) * F(g[1]) * F(g[2])


@rule(r"spent (\d+/\d+) of a paycheck on rent and then \$(\d+) on groceries, which left \$([\d,]+)")
def _(g, q):
    return lambda o: number(o) * (1 - F(g[0])) - int(g[1]) == I(g[2])


# ------------------------------------------------------------------- the coordinate plane
@rule(r"what is the distance between (?:the points )?(\(.+?\)) and (\(.+?\))\?", r"how long is the line segment with endpoints (\(.+?\)) and (\(.+?\))\?")
def _(g, q):
    a, b = points(q["prompt"])
    return gap(a, b)


@rule(r"distance between the points (\(.+?\)) and \((−?\d+), k\) is (\d+)\. If k is (greater|less) than (−?\d+)")
def _(g, q):
    a = points(g[0])[0]
    return lambda o: near(gap(a, (I(g[1]), number(o))), int(g[2])) and (number(o) > I(g[4])) == (g[3] == "greater")


@rule(r"what is the midpoint of the line segment")
def _(g, q):
    a, b = points(q["prompt"])
    return lambda o: all(p - s == t - p for p, s, t in zip(points(o)[0], a, b))


@rule(r"point M(\(.+?\)) is the midpoint of the line segment with endpoints A(\(.+?\)) and B")
def _(g, q):
    m, a = points(g[0])[0], points(g[1])[0]
    return lambda o: all(v - s == s - r for v, s, r in zip(points(o)[0], m, a))


@rule(r"segment from A(\(.+?\)) to B(\(.+?\)), and the distance from A to P is (\d/\d) of")
def _(g, q):
    a, b = points(g[0])[0], points(g[1])[0]
    return lambda o: near(gap(a, points(o)[0]), float(F(g[2])) * gap(a, b)) and near(gap(a, points(o)[0]) + gap(points(o)[0], b), gap(a, b))


@rule(r"what is the (center|radius) of the circle with equation (.+)\?")
def _(g, q):
    h, k, r2 = circle(g[1])
    return (lambda o: points(o)[0] == (h, k)) if g[0] == "center" else math.sqrt(r2)


@rule(r"equation of the circle with center (\(.+?\)) and radius (\d+)\?", r"equation of the circle with center (\(.+?\)) that passes through the point (\(.+?\))\?")
def _(g, q):
    c = points(g[0])[0]
    want = int(g[1]) ** 2 if "radius" in q["prompt"] else round(gap(c, points(g[1])[0]) ** 2)
    return lambda o: circle(o) == (*c, want)


@rule(r"what is the slope of any line that is (parallel|perpendicular) to the line (.+)\?")
def _(g, q):
    m = slope(g[1])
    return m if g[0] == "parallel" else -1 / m


@rule(r"equation of the line through (\(.+?\)) that is (parallel|perpendicular) to the line (.+)\?")
def _(g, q):
    p, m = points(g[0])[0], slope(g[2])
    return lambda o: sides(o)(*p) == 0 and (slope(o) == m if g[1] == "parallel" else slope(o) * m == -1)


@rule(r"which of the following points lies on the line (.+)\?")
def _(g, q):
    return lambda o: sides(g[0])(*points(o)[0]) == 0


@rule(r"the point \((k|−?\d+), (k|−?\d+)\) lies on the line (.+)\. What is the value of k")
def _(g, q):
    return lambda o: sides(g[2])(*(number(o) if v == "k" else I(v) for v in g[:2])) == 0


@rule(r"the points (\(.+?\)), (\(.+?\)), and \((−?\d+), k\) lie on one line")
def _(g, q):
    a, b = points(g[0])[0], points(g[1])[0]
    return lambda o: (b[0] - a[0]) * (number(o) - a[1]) == (b[1] - a[1]) * (I(g[2]) - a[0])


@rule(r"what is the distance between the lines [xy] = (−?\d+) and [xy] = (−?\d+)\?")
def _(g, q):
    return max(map(I, g)) - min(map(I, g))


@rule(r"the lines (y = .+?) and (y = .+?) are parallel\. How many units apart are the points where the two lines cross the x-axis")
def _(g, q):
    zero = [-sides(line)(0, 0) / (sides(line)(1, 0) - sides(line)(0, 0)) for line in g]
    return abs(zero[0] - zero[1])


@rule(r"shortest distance between the parallel lines (y = .+?) and (y = .+?)\?")
def _(g, q):
    f = [lambda x, line=line: float(E(line[4:], x=F(x))) for line in g]
    m = f[1](1) - f[1](0)
    x = (f[0](0) - f[1](0)) * m / (1 + m * m)               # the foot of the perpendicular from (0, b)
    return math.hypot(x, f[0](0) - f[1](x))


@rule(r"(?:a rectangle has vertices|triangle with vertices) .*")
def _(g, q):
    p = points(q["prompt"])
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))) / 2


MOVES = {"reflected across the x-axis": lambda z: z.conjugate(), "reflected across the y-axis": lambda z: -z.conjugate(), "rotated 90° counterclockwise about the origin": lambda z: z * 1j,
         "rotated 90° clockwise about the origin": lambda z: z / 1j, "rotated 180° about the origin": lambda z: -z, "reflected across the line y = x": lambda z: 1j * z.conjugate()}


def shift(text):
    m = re.search(r"(\d+) units? to the (right|left) and (\d+) units? (up|down)", text)
    return complex(int(m[1]) * (1 if m[2] == "right" else -1), int(m[3]) * (1 if m[4] == "up" else -1))


@rule(r"What are the coordinates of (?:its|the final) image\?$", r"what is the image of the point (\(.+?\)) after a (reflection) across the (.-axis)\?", r"the image of point P after a translation")
def _(g, q):
    p = q["prompt"].replace("the image of the point", "").replace("after a reflection", "reflected")
    z = complex(*map(float, points(p)[0]))
    if "image of point P" in p:
        return lambda o: near(complex(*map(float, points(o)[0])) + shift(p), z)
    for name, move in MOVES.items():
        if name in p:
            z = move(z)
    if "translated" in p:
        z += shift(p)
    return lambda o: near(complex(*map(float, points(o)[0])), z)


# ------------------------------------------------------------------- angles
def cut(name, a):
    """The other angle of a pair at two parallel lines cut by a transversal that rises at a degrees:
    each angle is a pair of directions, measured from coordinates."""
    t = math.radians(a)
    along, back, up, down = (1, 0), (-1, 0), (math.cos(t), math.sin(t)), (-math.cos(t), -math.sin(t))
    spot = {"corresponding": ((along, up), (along, up)), "alternate interior": ((along, up), (back, down)), "alternate exterior": ((along, up), (back, down)), "same-side interior": ((along, up), (along, down)), "same-side exterior": ((back, down), (back, up))}[name]
    size = lambda p, r: math.degrees(math.acos(max(-1, min(1, p[0] * r[0] + p[1] * r[1]))))
    first, second = (size(*pair) for pair in spot)
    return second if near(first, a) else 180 - second


@rule(r"One of a pair of ([\w-]+(?: \w+)?) angles measures (\d+)°", r"one angle measures (\d+)°, what is the measure, in degrees, of its ([\w-]+(?: \w+)?) angle\?")
def _(g, q):
    name, a = (g[0], int(g[1])) if g[1].isdigit() else (g[1], int(g[0]))
    return cut(name, a)


@rule(r"Two ([\w-]+(?: \w+)?) angles measure \((.+?)\)° and (\d+)°\. What is the value of x\?")
def _(g, q):
    return lambda o: near(cut(g[0], int(g[2])), E(g[1], x=number(o)))


def solve(f, lo=F(-400), hi=F(400)):
    """x with f(x) = 0 for a linear f."""
    return -f(F(0)) / (f(F(1)) - f(F(0)))


@rule(r"same-side interior angles measure \((.+?)\)° and \((.+?)\)°\. What is the measure, in degrees, of the (smaller|larger)")
def _(g, q):
    x = solve(lambda v: E(g[0], x=v) + E(g[1], x=v) - 180)
    return (min if g[2] == "smaller" else max)(E(g[0], x=x), E(g[1], x=x))


@rule(r"Two angles of a triangle measure (\d+)° and (\d+)°", r"angle A is (\d+)° and the measure of angle B is (\d+)°", r"Three angles share a vertex and together form a straight angle\. Two of them measure (\d+)° and (\d+)°", r"making three angles\. Two of the angles measure (\d+)° and (\d+)°")
def _(g, q):
    return next(c for c in range(1, 180) if int(g[0]) + int(g[1]) + c == 180)


@rule(r"angle between the two sides of equal length measures (\d+)°")
def _(g, q):
    t = math.radians(int(g[0]))
    return math.degrees(math.atan2(math.sin(t), 1 - math.cos(t)))        # two sides of length 1 from the origin


@rule(r"isosceles triangle has two angles that each measure (\d+)°")
def _(g, q):
    return next(c for c in range(1, 180) if 2 * int(g[0]) + c == 180)


@rule(r"Two interior angles of a triangle measure (\d+)° and (\d+)°\. What is the measure, in degrees, of the exterior angle at the third")
def _(g, q):
    return 180 - next(c for c in range(1, 180) if int(g[0]) + int(g[1]) + c == 180)


@rule(r"three angles of a triangle are in the ratio (\d+):(\d+):(\d+)\. .* the (largest|smallest) angle", r"are in the ratio (\d+):(\d+):(\d+)\. .* the (largest) angle", r"measures in the ratio (\d+):(\d+):(\d+)\. .* the (largest) angle")
def _(g, q):
    total = 180 if "triangle" in q["prompt"] else 360
    parts = [F(total * int(v), sum(map(int, g[:3]))) for v in g[:3]]
    return max(parts) if g[3] == "largest" else min(parts)


@rule(r"angles of a triangle measure \((.+?)\)°, \((.+?)\)°, and (\d+)°", r"angles of a quadrilateral measure (x)°, \((.+?)\)°, \((.+?)\)°, and \((.+?)\)°")
def _(g, q):
    total = 180 if "triangle" in q["prompt"] else 360
    x = solve(lambda v: sum(E(t, x=v) for t in g) - total)
    return max(E(t, x=x) for t in g)


SHAPES = {"quadrilateral": 4, "pentagon": 5, "hexagon": 6, "heptagon": 7, "octagon": 8, "nonagon": 9, "decagon": 10, "dodecagon": 12}


def corners(prompt):
    m = re.search(r"(\d+) sides", prompt)
    return int(m[1]) if m else next(v for k, v in SHAPES.items() if re.search(rf"\b{k}\b", prompt))


def interior(n):
    """Each interior angle of a regular polygon, from its corners on a circle."""
    p = [cmath.rect(1, 2 * math.pi * k / n) for k in range(3)]
    return math.degrees(abs(cmath.phase((p[0] - p[1]) / (p[2] - p[1]))))


@rule(r"sum, in degrees, of the interior angles of", r"each (interior|exterior) angle of a regular")
def _(g, q):
    n = corners(q["prompt"])
    return n * interior(n) if not g else interior(n) if g[0] == "interior" else 180 - interior(n)


@rule(r"Each interior angle of a regular polygon measures (\d+)°", r"interior angles of a convex polygon add up to ([\d,]+)°", r"each interior angle is (\d+) times as large as each exterior angle")
def _(g, q):
    p, v = q["prompt"], I(g[0])
    return next(n for n in range(3, 100) if near(interior(n) if "measures" in p else n * interior(n) if "add up" in p else interior(n) / (180 - interior(n)), v))


@rule(r"of the (complement|supplement) of an angle that measures (\d+)°", r"Two angles are (complement|supplement)ary, and one of them measures (\d+)°")
def _(g, q):
    return {"complement": 90, "supplement": 180}[g[0]] - int(g[1])


@rule(r"Two (vertical) angles at the crossing measure \((.+?)\)° and \((.+?)\)°", r"Two (supplementary|complementary) angles measure \((.+?)\)° and \((.+?)\)°")
def _(g, q):
    x = lambda o: [E(t, x=number(o)) for t in g[1:]]
    return lambda o: x(o)[0] == x(o)[1] if g[0] == "vertical" else sum(x(o)) == (180 if g[0] == "supplementary" else 90)


@rule(r"measure of an angle is (\d+)° (more|less) than (twice|\d times) the measure of its (complement|supplement)\. .* the (larger|smaller)")
def _(g, q):
    k = 2 if g[2] == "twice" else int(g[2][0])
    total = 90 if g[3] == "complement" else 180
    x = next(v for v in range(1, total) if k * v + int(g[0]) * (1 if g[1] == "more" else -1) == total - v)
    return max(x, total - x) if g[4] == "larger" else min(x, total - x)


@rule(r"[Hh]ow many diagonals (?:does|can be drawn in) (?!.*exactly)")
def _(g, q):
    n = corners(q["prompt"])
    return sum(1 for a in range(n) for b in range(a + 1, n) if (b - a) % n not in (1, n - 1))


@rule(r"has exactly (\d+) diagonals")
def _(g, q):
    return next(n for n in range(3, 60) if sum(1 for a in range(n) for b in range(a + 1, n) if (b - a) % n not in (1, n - 1)) == int(g[0]))


@rule(r"angle AOC, which measures (\d+)°\. If angle AOB measures \((.+?)\)° and angle BOC measures x°, what is the measure, in degrees, of angle (\w+)")
def _(g, q):
    x = solve(lambda v: E(g[1], x=v) + v - int(g[0]))
    return x if g[2] == "BOC" else E(g[1], x=x)


# ------------------------------------------------------------------- sequences
def nth(text):
    return int(re.search(r"(\d+)(?:st|nd|rd|th)", text)[1])


def shown(text):
    """The terms listed in the prompt."""
    m = re.search(r"((?:−?\d[\d,]*\d|−?\d)(?:, (?:−?\d[\d,]*\d(?!, …)|−?\d+))+)(?:, …|\.)", text)
    return [F(v.replace("−", "-").replace(",", "")) for v in m[1].split(", ")]


@rule(r"terms of an (arithmetic) sequence are|(?:An|A) (arithmetic|geometric) sequence begins|terms of a (geometric) sequence are")
def _(g, q):
    s = shown(q["prompt"])
    arith = "arithmetic" in g
    if "common ratio" in q["prompt"]:
        return s[1] / s[0]
    n = len(s) + 1 if "next term" in q["prompt"] else nth(q["prompt"].split("What is")[1])
    step = (lambda v: v + s[1] - s[0]) if arith else (lambda v: v * s[1] / s[0])
    assert step(s[1]) == s[2]
    while len(s) < n:
        s.append(step(s[-1]))
    return s[n - 1]


@rule(r"An arithmetic sequence has first term (−?\d+) and common difference (−?\d+)\. What is the (?:(\d+)\w+ term|sum of its first (\d+) terms)")
def _(g, q):
    s = [I(g[0])]
    while len(s) < int(g[2] or g[3]):
        s.append(s[-1] + I(g[1]))
    return s[-1] if g[2] else sum(s)


@rule(r"In an arithmetic sequence, the (\d+)\w+ term is (\S+) and the (\d+)\w+ term is (\S+)\. What is the (?:(\d+)\w+ term|common difference)")
def _(g, q):
    p, r = int(g[0]), int(g[2])
    step = F(I(g[3].rstrip(".")) - I(g[1]), r - p)
    return step if not g[4] else I(g[1]) + step * (int(g[4]) - p)


@rule(r"In a geometric sequence( whose terms are all positive| with a negative common ratio|), the (\d+)\w+ term is (\S+) and the (\d+)\w+ term is (\S+?)\. What is the (\d+)\w+ term")
def _(g, q):
    p, a, r, b, n = int(g[1]), I(g[2]), int(g[3]), I(g[4]), int(g[5])
    ratios = [F(s * u, v) for u in range(1, 11) for v in range(1, 5) for s in (1, -1) if a * F(s * u, v) ** (r - p) == b]
    ratios = {x for x in ratios if not g[0] or (x > 0) == ("positive" in g[0])}
    assert len(ratios) == 1, (q["prompt"], ratios)
    return a * ratios.pop() ** (n - p)


@rule(r"sum of the first (\w+) terms of the (arithmetic|geometric) sequence")
def _(g, q):
    words = dict(zip("three four five six seven eight nine".split(), range(3, 10)))
    n = int(g[0]) if g[0].isdigit() else words[g[0]]
    s = shown(q["prompt"])
    while len(s) < n:
        s.append(s[-1] + s[1] - s[0] if g[1] == "arithmetic" else s[-1] * s[1] / s[0])
    return sum(s[:n])


@rule(r"The first term of an arithmetic sequence is (\S+), and the (\d+)\w+ term is (\S+)\. What is the sum of the first (\d+) terms")
def _(g, q):
    n = int(g[1])
    step = F(I(g[2]) - I(g[0]), n - 1)
    return sum(I(g[0]) + step * k for k in range(n))


def reads(rule_text):
    """A function of the terms so far, from "3aₙ₋₁ − 2"."""
    t = rule_text.replace("aₙ₋₁", "P").replace("aₙ₋₂", "Q")
    return lambda s, **kw: E(t, P=F(s[-1]), Q=F(s[-2]) if len(s) > 1 else 0, **kw)


@rule(r"defined by a₁ = (\S+?),? (?:a₂ = (\S+), )?and aₙ = (.+?) for every integer n greater than \d\. What is the value of a([₀-₉]+)")
def _(g, q):
    s = [F(I(g[0]))] + ([F(I(g[1]))] if g[1] else [])
    while len(s) < int(g[3].translate(_SUB)):
        s.append(reads(g[2])(s))
    return s[-1]


@rule(r"defined by a₁ = (\S+) and aₙ = (.+?) for every .* c is a constant\. If a₂ = (\S+), what is the value of a₃")
def _(g, q):
    f, a2 = reads(g[1]), F(I(g[2]))
    c = solve(lambda v: f([F(I(g[0]))], c=v) - a2)
    return f([a2], c=c)


@rule(r"gives the sequence")
def _(g, q):
    s = shown(q["prompt"])

    def fits(o):
        first, step = o.split("; aₙ = ")
        return I(first[5:]) == s[0] and all(reads(step)([s[i]]) == s[i + 1] for i in range(len(s) - 1))
    return fits


@rule(r"If (−?[\d,]+) is the nth term of the arithmetic sequence")
def _(g, q):
    s = shown(q["prompt"].split("sequence")[1])
    while s[-1] < I(g[0]):
        s.append(s[-1] + s[1] - s[0])
    assert s[-1] == I(g[0])
    return len(s)


@rule(r"same number of seats more than the row in front.* [Rr]ow (\d+) has (\d+) seats, and row (\d+) has (\d+) seats\.", r"always by the same amount\. \w+ saves \$(\d+) in week (\d+) and \$(\d+) in week (\d+)\.",
      r"always by the same number\. The runner covers (\d+) miles in week (\d+) and (\d+) miles in week (\d+)\.")
def _(g, q):
    a, b, c, d = map(int, g)
    (p, u), (r, v) = ((a, b), (c, d)) if "theater" in q["prompt"] else ((b, a), (d, c))
    row = next({i + 1: x + i * s for i in range(60)} for s in range(1, 40) for x in range(1, 200) if x + (p - 1) * s == u and x + (r - 1) * s == v)
    ask = q["prompt"].split(". ")[-1]
    end = re.search(r"Which row has (\d+) seats|save \$(\d+)|cover (\d+) miles\?", ask)
    if end:
        return next(i for i, x in row.items() if x == int(next(w for w in end.groups() if w)))
    return row[int(re.search(r"(?:row|week) (\d+)\?", ask)[1])]


@rule(r"viewed (\d+) times\..* views is (\w+)(?: times)? .* on day (\d+)", r"colony has (\d+) bacteria .* the number (\w+)(?: (\d))?.* start of the (\d+)\w+ hour")
def _(g, q):
    v, day = int(g[0]), int(g[-1])
    k = {"doubles": 2, "triples": 3, "twice": 2, "becomes": 4}.get(g[1]) or int(g[1])
    for _ in range(day - 1):
        v *= k
    return v


@rule(r"saves \$(\d+) in the first week and (twice|3 times) as much each week .* after (\d+) weeks", r"first row has (\d+) dots?, and each row after it has (twice|3 times) .* first (\d+) rows")
def _(g, q):
    v, total = int(g[0]), 0
    for _ in range(int(g[2])):
        total += v
        v *= 2 if g[1] == "twice" else 3
    return total


@rule(r"(?:travels|first hour,) (\d+) (?:centimeters|gallons).* (\d/\d) (?:of|as much)")
def _(g, q):
    v, total = float(g[0]), 0.0
    for _ in range(400):
        total += v
        v *= float(F(g[1]))
    return total


@rule(r"In a pattern, figure 1 (?:has|uses) (\d+) .*?(?:Each|each) (?:figure|later)[^.]*? (\d+) more (?!.*Which expression)")
def _(g, q):
    p, s = q["prompt"], [int(g[0])]
    grow = lambda: s.append(s[-1] + int(g[1]))
    if "complete figures" in p:
        have = I(re.search(r"With ([\d,]+)", p)[1])
        while sum(s) <= have:
            grow()
        return len(s) - 1
    n = int(re.search(r"does figure (\d+) have|figures 1 through (\d+) all", p)[1] or re.search(r"through (\d+)", p)[1])
    while len(s) < n:
        grow()
    return s[-1] if "does figure" in p else sum(s)


@rule(r"figure 1 has (\d+) .* has (\d+) more .* Which expression gives the number")
def _(g, q):
    return lambda o: all(E(o, n=F(k)) == int(g[0]) + (k - 1) * int(g[1]) for k in range(1, 9))


# ------------------------------------------------------------------- logarithms
def true(equation, **values):
    """Whether an equation without a letter holds (compared by logarithms where a power is too long)."""
    left, right = equation.split(" = ")
    m = re.fullmatch(r"(\d[\d,]*)([⁰¹²³⁴⁵⁶⁷⁸⁹]+)", left)
    if m:
        return near(math.log(I(m[1])) * int(m[2].translate(_SUPER)), math.log(E(right)))
    return near(E(left), E(right))


@rule(r"(?:equations?|way) .*(?:equivalent to|to write) (.+)\?$")
def _(g, q):
    """The same base, exponent and result in the other form."""
    def parts(t):
        t = t.replace(",", "")
        m = re.fullmatch(r"log([₀-₉]+)\((\S+?)\) = (\S+)", t)
        if m:
            return int(m[1].translate(_SUB)), F(m[3]), F(m[2])
        m = re.fullmatch(r"(\d+)(?:([⁰¹²³⁴⁵⁶⁷⁸⁹]+)|\^\((\S+)\)) = (\d+)", t)
        return (int(m[1]), F(m[2].translate(_SUPER)) if m[2] else F(m[3]), F(m[4])) if m else None
    return lambda o: parts(o) == parts(g[0]) and true(o)


@rule(r"If log([₀-₉]+)\((\w)\) = (\d+), which of the following gives the value of")
def _(g, q):
    return lambda o: near(E(o), int(g[0].translate(_SUB)) ** int(g[2]))


@rule(r"If (\w)\^\((\d)(\w)\) = (\w), which of the following gives")
def _(g, q):
    p, k, r, w = g
    return lambda o: all(near(E(o.split(" = ")[1], **{p: a, w: a ** (int(k) * t)}), t) for a, t in ((2.3, 0.7), (1.9, 1.4), (5.1, 0.3)))


@rule(r"[Ff]or (?:positive numbers|a positive number) .* is equal to (.+)\?")
def _(g, q):
    at = [{c: random.Random(f"{c}{k}").uniform(1.2, 4) for c in "xyamnw"} for k in range(4)]
    def same(o):
        try:
            return all(near(E(o, **v), E(g[0], **v)) for v in at)
        except ValueError:
            return False
    return same


@rule(r"^If (log\(.+), which of the following is closest to log\((.+?)\)\?")
def _(g, q):
    want = math.log10(E(g[1]))
    return lambda o: abs(float(number(o)) - want) == min(abs(float(number(c["text"])) - want) for c in q["choices"])


@rule(r"If (\d+)ˣ = (\S+), what is the value of x", r"For what value of x is (\d+)ˣ equal to (\S+)\?")
def _(g, q):
    return next(k for k in range(1, 30) if int(g[0]) ** k == I(g[1]))


@rule(r"solution to the equation (.+)\?", r"satisfies the equation (.+)\?", r"^If (log_x\(.+), what is the value of x")
def _(g, q):
    left, right = g[0].replace(" and x is positive", "").split(" = ")

    def fits(o):
        try:
            x = E(o.removeprefix("x = "))
            return near(E(left, x=x), E(right, x=x))
        except (ValueError, ZeroDivisionError, OverflowError):
            return False
    return fits


@rule(r"What is the pH|What is its loudness|decibels, of a sound for which")
def _(g, q):
    k = int(re.search(r"10(⁻?[⁰¹²³⁴⁵⁶⁷⁸⁹]+)", q["prompt"])[1].translate(_SUPER))
    return -k if "pH" in q["prompt"] else 10 * k


@rule(r"pH of (\d+), and solution B has a pH of (\d+)", r"magnitude (\d+) is how many times .* magnitude (\d+)", r"sound of (\d+) decibels is how many times .* (\d+) decibels")
def _(g, q):
    a, b = int(g[0]), int(g[1])
    if "pH" in q["prompt"]:
        return F(10) ** -a / F(10) ** -b
    return F(10) ** a / F(10) ** b if "magnitude" in q["prompt"] else round(10 ** (a / 10 - b / 10))


@rule(r"(?:holds|has) (\d+)\((1\.\d+)\)ᵗ .* (?:holds \$|herd has )([\d,]+)")
def _(g, q):
    return lambda o: near(int(g[0]) * float(g[1]) ** E(o), I(g[2]))


# ------------------------------------------------------------------- complex numbers
@rule(r"complex conjugate of (.+), where", r"If z = (.+), where i = √\(−1\), what is the result when the complex conjugate of z is (added to|subtracted from) z")
def _(g, q):
    z = complex(E(g[0]))
    return z.conjugate() if len(g) == 1 else z + z.conjugate() if g[1] == "added to" else z - z.conjugate()


@rule(r"modulus, or absolute value, of the complex number (.+), where", r"how far from 0 is the point that represents (.+), where")
def _(g, q):
    return abs(complex(E(g[0])))


@rule(r"^The product (.+?), where .* What is the value of (p|q|p [+−] q)\?")
def _(g, q):
    z = complex(E(g[0]))
    return E(g[1], p=z.real, q=z.imag)


@rule(r"If z = (.+), what is the value of (.+), where i")
def _(g, q):
    z = complex(E(g[0]))
    return {"z·z̄ + |z|²": z * z.conjugate() + abs(z) ** 2, "z·z̄ + (z + z̄)": z * z.conjugate() + z + z.conjugate(), "z·z̄ − (z + z̄)": z * z.conjugate() - z - z.conjugate()}[g[1]]


@rule(r"what are the solutions to the equation (.+)\?")
def _(g, q):
    left, right = g[0].split(" = ")

    def fits(o):
        body = o.removeprefix("x = ")
        values = {complex(E(body.replace("±", s, 1).lstrip("+ ") if "±" in body else body)) for s in "+−"}
        return len(values) == 2 and all(near(E(left, x=v), E(right)) for v in values)
    return fits


# ------------------------------------------------------------------- the topics of the official list
def rational(v):
    f = F(float(v)).limit_denominator(200)
    return abs(float(v) - float(f)) < 1e-9


@rule(r"Which of the following numbers is (rational|irrational)\?", r"which of the following is an (irrational) number between (\d+) and (\d+)\?", r"Which of the following is an (irrational) number between (\d+) and (\d+)\?")
def _(g, q):
    value = lambda o: E(re.sub(r"0\.(\d)\1\1…", r"\1/9", o))
    return lambda o: rational(value(o)) == (g[0] == "rational") and (len(g) == 1 or int(g[1]) < value(o) < int(g[2]))


@rule(r"which of the following values of n is √(\d+) · √n a rational number")
def _(g, q):
    return lambda o: rational(math.sqrt(int(g[0]) * number(o)))


@rule(r"numbers s and t are irrational\. Which of the following (must be irrational|could be a rational number)")
def _(g, q):
    s2, s3 = math.sqrt(2), math.sqrt(3)
    tries = [(r, s, t) for r in (1, 2, F(1, 2)) for s, t in ((s2, -s2), (s2, 2 * s2), (s2, s3), (1 + s2, s2), (s3, s3))]
    found = lambda o: any(rational(E(o, r=F(r), s=s, t=t)) for r, s, t in tries)
    return lambda o: found(o) != g[0].startswith("must")


@rule(r"In triangles (\w+) and (\w+), (.+), (.+), and (.+)\. Which rule")
def _(g, q):
    angles = {f[6] for f in g[2:] if f.startswith("angle")}
    lines = [set(f[:2]) for f in g[2:] if not f.startswith("angle")]
    kind = "SSS" if len(lines) == 3 else "SAS" if len(lines) == 2 and lines[0] & lines[1] == angles else "ASA" if len(lines) == 1 and lines[0] == angles else "AAS" if len(lines) == 1 else "?"
    return lambda o: o.endswith(f"({kind})")


@rule(r"In triangles (\w+) and (\w+), (\w\w) = (\w\w) and angle (\w) = angle (\w)\. Which of the following additional facts is (NOT enough|enough)")
def _(g, q):
    match = dict(zip(g[0], g[1]))
    side, corner = set(g[2]), g[4]

    def enough(o):
        a, b = o.replace("angle ", "").split(" = ")
        if {match[v] for v in a} != set(b):
            return False                                    # parts that do not match prove nothing by the four rules
        return "angle" in o or corner in set(a) and corner in side          # an angle more, or SAS
    return lambda o: enough(o) == (g[6] == "enough")


@rule(r"Triangle (\w+) is congruent to triangle (\w+), .* are (.+)\. What is the perimeter of")
def _(g, q):
    match = dict(zip(g[1], g[0]))
    have = collections.defaultdict(list)
    for part in re.split(r", (?:and )?", g[2]):
        name, value = part.split(" = ")
        have[frozenset(match.get(v, v) for v in name)].append(value)
    x = next(solve(lambda v, p=p: E(p[0], x=v) - E(p[1], x=v)) for p in have.values() if len(p) == 2)
    assert len(have) == 3 and all(E(p[0], x=x) > 0 for p in have.values())
    a = sorted(E(p[0], x=x) for p in have.values())
    assert a[0] + a[1] > a[2]
    return sum(a)


@rule(r"quadrilateral ABCD has vertices")
def _(g, q):
    p = [complex(*map(float, v)) for v in points(q["prompt"])]
    s = [p[(k + 1) % 4] - p[k] for k in range(4)]
    cross = lambda a, b: a.real * b.imag - a.imag * b.real
    both, one = near(cross(s[0], s[2]), 0) and near(cross(s[1], s[3]), 0), near(cross(s[0], s[2]), 0) or near(cross(s[1], s[3]), 0)
    right, equal = near((s[0] * s[1].conjugate()).real, 0), all(near(abs(v), abs(s[0])) for v in s)
    want = "square" if both and right and equal else "rectangle" if both and right else "rhombus" if both and equal else "parallelogram" if both else "trapezoid" if one else "?"
    return lambda o: re.match(rf"A {want}\b", o)


@rule(r"what kind of curve is the graph of the equation (.+)\?")
def _(g, q):
    f = sides(g[0])
    a, b = ((f(1, 0) + f(-1, 0)) / 2 - f(0, 0)), ((f(0, 1) + f(0, -1)) / 2 - f(0, 0))
    want = "parabola" if a * b == 0 else "circle" if a == b else "ellipse" if a * b > 0 else "hyperbola"
    return lambda o: want in o.split(" that is not")[0]


@rule(r"An ellipse .* has the equation (.+)\. How long is the (longer|shorter) axis")
def _(g, q):
    f = sides(g[0])
    m = [(-1 if s == "+" else 1) * int(v) for s, v in re.findall(r"[xy] ([+−]) (\d+)\)", g[0])]
    reach = [next(t for t in range(1, 40) if f(m[0] + dx * t, m[1] + dy * t) == 0) for dx, dy in ((1, 0), (0, 1))]
    return 2 * (max if g[1] == "longer" else min)(reach)


@rule(r"a parabola has the equation (.+)\. What are the coordinates of its vertex")
def _(g, q):
    f = sides(g[0])
    side = g[0].startswith("x")

    def fits(o):
        x, y = points(o)[0]
        near_by = [f(x, y + t) if side else f(x + t, y) for t in (-1, 1)]
        return f(x, y) == 0 and near_by[0] == near_by[1]
    return fits


@rule(r"axes of an ellipse are the segment from")
def _(g, q):
    ends = points(q["prompt"])
    mid = ((ends[0][0] + ends[1][0]) / 2, (ends[0][1] + ends[1][1]) / 2)
    return lambda o: all(sides(o)(*p) == 0 for p in ends) and " + (y" in o and sides(o)(*mid) == -1


@rule(r"the hyperbola (.+) comes closer and closer")
def _(g, q):
    f = sides(g[0])
    x = 10 ** 6
    lo, hi = 0.0, 1e8
    up = f(0, 10 ** 9) > 0
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if (f(x, F(mid)) > 0) == up else (mid, hi)
    return lambda o: o.startswith("y") and "x" in o and abs(float(E(o[5:].replace("±", ""), x=F(1))) - lo / x) < 1e-5


@rule(r"solutions to the inequality (.+) ([<>≤≥]) 0\?")
def _(g, q):
    good = lambda v: {"<": v < 0, ">": v > 0, "≤": v <= 0, "≥": v >= 0}[g[1]]

    def says(o, x):
        compare = {"<": lambda a, b: a < b, ">": lambda a, b: a > b, "≤": lambda a, b: a <= b, "≥": lambda a, b: a >= b}
        def one(t):
            w = re.findall(r"[−\d]+|x|[<>≤≥]", t)
            v = [x if u == "x" else u if u in compare else I(u) for u in w]
            return all(compare[v[k + 1]](v[k], v[k + 2]) for k in range(0, len(v) - 2, 2))
        return any(one(t) for t in o.split(" or "))
    return lambda o: all(says(o, F(x, 2)) == good(E(g[0], x=F(x, 2))) for x in range(-40, 41))


@rule(r"How many integers x satisfy the inequality (.+) ([<≤]) (\d+)\?")
def _(g, q):
    return sum(E(g[0], x=F(x)) < int(g[2]) or g[1] == "≤" and E(g[0], x=F(x)) == int(g[2]) for x in range(-200, 200))


@rule(r"its height, in feet, is (.+)\. For how many seconds is the ball more than (\d+) feet high")
def _(g, q):
    step = F(1, 1024)
    return sum(E(g[0], t=step * k + step / 2) > int(g[1]) for k in range(1024 * 8)) * step


@rule(r"f\(x\) = (.+) for x < (−?\d+) and f\(x\) = (.+) for x ≥ (−?\d+)\. What is the value of f\((−?\d+)\)")
def _(g, q):
    x = I(g[4])
    return E(g[0] if x < I(g[1]) else g[2], x=F(x))


@rule(r"If f\(x\) = (.+), which of the following is f⁻¹\(x\)")
def _(g, q):
    return lambda o: all(near(E(o, x=E(g[0], x=F(v))), v) for v in (2, 5, -3))


@rule(r"If f\(x\) = (.+), what is the value of f⁻¹\((−?\d+)\)")
def _(g, q):
    return lambda o: E(g[0], x=F(number(o))) == I(g[1])


@rule(r"g\(x\) = (.+), which of the following is the domain of f\(g\(x\)\)")
def _(g, q):
    def says(o, x):
        if o == "All real numbers":
            return True
        m = re.fullmatch(r"x ([≥≤<>]) (−?\d+)", o)
        return {"≥": x >= I(m[2]), "≤": x <= I(m[2]), "<": x < I(m[2]), ">": x > I(m[2])}[m[1]]
    return lambda o: all(says(o, F(x, 2)) == (E(g[0], x=F(x, 2)) >= 0) for x in range(-40, 41))


@rule(r"graph of y = (.+) has one vertical asymptote", r"graph of y = (.+) has a horizontal asymptote")
def _(g, q):
    if "horizontal" in q["prompt"]:
        return lambda o: abs(float(E(g[0], x=F(10) ** 9)) - float(number(o))) < 1e-6
    return lambda o: abs(E(g[0], x=F(number(o)) + F(1, 10 ** 7))) > 10 ** 4


@rule(r"is modeled by (.+)\. For which values of t does the model make sense")
def _(g, q):
    end = next(k for k in range(1, 400) if E(g[0], t=F(k)) == 0)
    assert E(g[0], t=F(end) - 1) > 0 > E(g[0], t=F(end) + 1)
    return f"0 ≤ t ≤ {end}"


@rule(r"(?:best model for the data|improved model that fits)")
def _(g, q):
    rows = q["stimulus"]["table"]["rows"]
    off = {c["text"]: sum(abs(float(E(c["text"][4:], x=F(int(r[0])))) - float(r[-1])) for r in rows) for c in q["choices"]}
    if "improved" in q["prompt"]:
        return lambda o: off[o] < 1e-9
    best = sorted(off, key=off.get)
    assert off[best[0]] * 3 < off[best[1]]
    return best[0]


# ------------------------------------------------------------------- matrices and vectors
def matrix(text):
    """"[4 2; −1 x]" as rows of texts."""
    return [r.split(", ") if ", " in r else r.split(" ") for r in text.strip("[]").split("; ")]


def grid(text):
    return [[F(I(v)) for v in r] for r in matrix(text)]


def times(A, B):
    return [[sum(a * b for a, b in zip(row, col)) for col in zip(*B)] for row in A]


@rule(r"If A = (\[.+?\]) and B = (\[.+?\]), what is the entry in row (\d), column (\d) of (the product AB|.+)\? \(")
def _(g, q):
    A, B, i, j = grid(g[0]), grid(g[1]), int(g[2]) - 1, int(g[3]) - 1
    return times(A, B)[i][j] if "product" in g[4] else E(g[4], A=A[i][j], B=B[i][j])


@rule(r"If A = (\[.+?\]), B = (\[.+?\]), and (\d)A \+ B = (\[.+?\]), what is the value of x")
def _(g, q):
    A, B, C = matrix(g[0]), grid(g[1]), grid(g[3])
    return lambda o: all(int(g[2]) * (number(o) if a == "x" else I(a)) + b == c for ra, rb, rc in zip(A, B, C) for a, b, c in zip(ra, rb, rc))


@rule(r"The matrices (\[.+?\]) and (\[.+?\]) are equal\. What is the value of (x|y)")
def _(g, q):
    pairs = [(a, F(I(b))) for r, s in zip(matrix(g[0]), matrix(g[1])) for a, b in zip(r, s)]
    fits = [(x, y) for x in range(-12, 13) for y in range(-12, 13) if all(E(a, x=x, y=y) == b for a, b in pairs)]
    assert len(fits) == 1
    return fits[0]["xy".index(g[2])]


@rule(r"Matrix A has (\d) rows? and (\d) columns?, and matrix B has (\d) rows? and (\d) columns?")
def _(g, q):
    r, c, r2, c2 = map(int, g)
    P = times([[1] * c for _ in range(r)], [[1] * c2 for _ in range(r2)])
    return f"{len(P)} × {len(P[0])}"


@rule(r"If A = (\[.+?\]) and v = (\[.+?\]), what is the product Av")
def _(g, q):
    return lambda o: grid(o) == times(grid(g[0]), grid(g[1]))


@rule(r"If A = (\[.+?\]), what is the entry in row (\d), column (\d) of A²")
def _(g, q):
    return times(grid(g[0]), grid(g[0]))[int(g[1]) - 1][int(g[2]) - 1]


def det(M):
    return M[0][0] * M[1][1] - M[0][1] * M[1][0]


@rule(r"What is the determinant of the matrix (\[.+?\])\?")
def _(g, q):
    return det(grid(g[0]))


@rule(r"The determinant of the matrix (\[.+?\]) is (−?\d+)\. What is the value of x", r"value of k does the matrix (\[.+?\]) have (no) inverse")
def _(g, q):
    return lambda o: det([[number(o) if v in "xk" else F(I(v)) for v in r] for r in matrix(g[0])]) == (0 if g[1] == "no" else I(g[1]))


@rule(r"value of k does the system of equations (.+) = (−?\d+) and (.+) = (−?\d+) have no solution")
def _(g, q):
    def fits(o):
        a = [E(g[0], x=F(1), y=F(0)), E(g[0], x=F(0), y=F(1)), I(g[1])]
        b = [E(g[2], x=F(1), y=F(0), k=number(o)), E(g[2], x=F(0), y=F(1), k=number(o)), I(g[3])]
        return a[0] * b[1] == a[1] * b[0] and a[0] * b[2] != a[2] * b[0]
    return fits


@rule(r"determinant of a 2 × 2 matrix A is (−?\d+)\. What is the determinant of (\d)A")
def _(g, q):
    k = int(g[1])
    return det([[k * I(g[0]), k * 7], [0, k]])


def vectors(text):
    return [(F(I(a)), F(I(b))) for a, b in re.findall(r"⟨(−?\d+), (−?\d+)⟩", text)]


@rule(r"If u = ⟨.+⟩ and v = ⟨.+⟩, what is (the magnitude of the vector )?(.+)\?")
def _(g, q):
    u, v = vectors(q["prompt"])
    w = tuple(E(g[1], u=a, v=b) for a, b in zip(u, v))
    return math.hypot(*w) if g[0] else lambda o: vectors(o)[0] == w


@rule(r"row matrix \[(.+?)\] and the column matrix \[(.+?)\]")
def _(g, q):
    return sum(int(a) * int(b) for a, b in zip(g[0].split(), g[1].split("; ")))


@rule(r"starts at the point (\(.+?\)) and moves with the constant velocity (⟨.+?⟩).* after (\d+) seconds")
def _(g, q):
    at, v = list(points(g[0])[0]), vectors(g[1])[0]
    for _ in range(int(g[2])):
        at = [a + b for a, b in zip(at, v)]
    return lambda o: list(points(o)[0]) == at


@rule(r"at the point (\(.+?\)) after (\d+) seconds? and at the point (\(.+?\)) after (\d+) seconds\. At what point is it after (\d+) seconds")
def _(g, q):
    a, b, t1, t2, t3 = points(g[0])[0], points(g[2])[0], int(g[1]), int(g[3]), int(g[4])
    return lambda o: all((r - p) * (t2 - t1) == (s - p) * (t3 - t1) for p, s, r in zip(a, b, points(o)[0]))


# ------------------------------------------------------------------- using them
READ_BY_HAND = {"ge_reasoning/easy", "ge_reasoning/medium", "ge_construct/easy", "ge_construct/medium", "ge_construct/hard"}     # written questions
OWN = [fn for _skill, fn, _n in topics_act.COURSE["act"] if fn.__module__.endswith("math_act")]
FAMILIES = [fn for fns in math_act._ALL.values() for fn in fns] + OWN + gaps_gen.FAMILIES["matrices_vectors"]["easy"] + [precalc_gen.tf_triangle_laws]


def answers(q):
    """The options that fit, or None if no check reads this question."""
    for pattern, fn in RULES:
        m = pattern.search(q["prompt"])
        if m:
            want = fn([v for v in m.groups()], q)
            texts = [c["text"] for c in q["choices"]]
            if callable(want):
                return [t for t in texts if want(t)]
            if isinstance(want, str):
                return [t for t in texts if t == want]
            return [t for t in texts if near(number(t), want)]
    return None


@rule(r"In triangle ABC, angle A measures (\d+)° and angle B measures (\d+)°\. The side across from angle A is (\d+) units long")
def _(g, q):                                # the height above side c, measured from both ends
    a, b = (math.radians(int(v)) for v in g[:2])
    return int(g[2]) * math.sin(b) / math.sin(a)


@rule(r"Two sides of a triangle are (\d+) and (\d+) units long, and the angle between them measures (\d+)°")
def _(g, q):                                # corners on a grid
    return abs(int(g[0]) - cmath.rect(int(g[1]), math.radians(int(g[2]))))


@rule(r"The sides of a triangle are (\d+), (\d+), and (\d+) units long\. What is the measure of the angle across from the side that is (\d+) units long")
def _(g, q):
    z = int(g[3])
    x, y = sorted(map(int, g[:3]), key=lambda v: v == z)[:2]
    return lambda o: near(abs(x - cmath.rect(y, math.radians(int(o[:-1])))), z)


class SolvedTests(unittest.TestCase):
    def test_no_two_options_say_the_same(self):
        """Two wrong options that are one expression in two orders would rule each other out."""
        util.set_option_count(4)
        for fn in FAMILIES:
            for tier in registry.DIFFICULTIES:
                rng = random.Random(zlib.crc32(f"twins/{fn.__name__}/{tier}".encode()))
                for _ in range(20):
                    q = registry.run_family(fn, rng, tier)
                    if not twins.ASKS_FOR_FORM.search(q["prompt"]):
                        for a, b in itertools.combinations([c["text"] for c in q["choices"]], 2):
                            self.assertFalse(twins.same_answer(a, b), (fn.__name__, tier, q["prompt"], a, b))

    def test_one_option_fits_and_it_is_the_key(self):
        util.set_option_count(4)
        unread = collections.Counter()
        for fn in FAMILIES:
            for tier in registry.DIFFICULTIES:
                rng = random.Random(zlib.crc32(f"solved/{fn.__name__}/{tier}".encode()))
                for _ in range(DRAWS):
                    q = registry.run_family(fn, rng, tier)
                    try:
                        found = answers(q)
                    except Exception as e:                  # the text could not be read: say which
                        raise AssertionError(f"{fn.__name__}/{tier}: {e!r}\n{q['prompt']}\n{[c['text'] for c in q['choices']]}") from e
                    if found is None:
                        unread[f"{fn.__name__}/{tier}"] += 1
                        continue
                    key = next(c["text"] for c in q["choices"] if c["id"] == q["correct_choice"])
                    self.assertEqual(found, [key], f"{fn.__name__}/{tier}: {q['prompt']}\n{[c['text'] for c in q['choices']]}")
        self.assertEqual(set(unread) - READ_BY_HAND, set(), unread)

    def test_every_wrong_option_has_a_note_of_its_own_kind(self):
        """No note says only that something went wrong."""
        empty = re.compile(r"^(?:arithmetic slip|sign slip|recheck|check (?:the|your) (?:sign|arithmetic|work))|this comes from a small arithmetic slip", re.I)
        for fn in FAMILIES:
            for tier in registry.DIFFICULTIES:
                rng = random.Random(7)
                for _ in range(25):
                    q = registry.run_family(fn, rng, tier)
                    for c in q["choices"]:
                        if c["id"] != q["correct_choice"]:
                            self.assertGreaterEqual(len(c["rationale"].split()), 3, (fn.__name__, tier, c))
                            self.assertNotRegex(c["rationale"], empty, (fn.__name__, tier))
                            self.assertNotIn("None", c["rationale"])


if __name__ == "__main__":
    unittest.main()
