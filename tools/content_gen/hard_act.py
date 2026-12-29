"""ACT Math questions of the kind that end the real section (docs/gaps/act.md, G4).

Each function below is one structure: a question that joins two ideas, runs backward from a
result, or leaves the method to the student. ``SKILLS``, at the end of the file, lists the
structures of each skill, and ``EACH`` questions are drawn from every one of them, so that no
two questions of a skill are alike. Formulas that ACT does not expect students to recall (the laws
of sines and cosines, the volume of a sphere or a cone) are given in a note.

``nums`` and ``texts`` choose three of the wrong answers a structure lists so that the right
answer is no likelier to be the smallest, the largest, the shortest or the longest option.
Every wrong answer is the result of a named mistake; none is a filler.
"""
from __future__ import annotations

import itertools
import math
import re
from fractions import Fraction as F

from . import figures as fig
from .ap_core import Degenerate, m, pi, poly, root, sg, sub, sup, table
from .hard_tasks import ask, hard
from .util import bracket, count as counted, factor, grouped, joined, ordinal, term as cterm, units

EACH = 2
NAMES = ["Amara", "Ben", "Carla", "Deshawn", "Elena", "Farid", "Grace", "Hugo", "Imani", "Jonah", "Keiko", "Luis"]


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def need(*conditions):
    """Draw again unless every condition holds."""
    if not all(conditions):
        raise Degenerate("draw again")


def n(v):
    """A number as the options print it: "1,250", "−3/4", "2.5"."""
    if isinstance(v, float):
        v = F(str(round(v, 4)))
        s = f"{float(v):,.4f}".rstrip("0").rstrip(".")
        return s.replace("-", "−")
    v = F(v)
    if v.denominator == 1:
        return f"{v.numerator:,}".replace("-", "−")
    return m(v)


def usd(v):
    v = F(v)
    return f"${v.numerator:,}" if v.denominator == 1 else f"${float(v):,.2f}"


def fc(v):
    """A coefficient in front of a letter: "3", "", "−", "(3/2)"."""
    v = F(v)
    return {1: "", -1: "−"}.get(v, m(v) if v.denominator == 1 else f"{'−' if v < 0 else ''}({m(abs(v))})")


def same(a, b):
    """"12/20 = 3/5", or only the fraction when it is in lowest terms."""
    return f"{a}/{b}" + ("" if math.gcd(int(a), int(b)) == 1 else f" = {n(F(int(a), int(b)))}")


def cents(v):
    """An amount rounded to the cent, a half cent up."""
    return F(math.floor(v * 100 + F(1, 2)), 100)


def price(v):
    """An amount among others that have cents: "$10.00"."""
    return f"${float(v):,.2f}"


def hrs(k):
    return counted(k, "hours")


def _spread(rng, right_key, wrong, key):
    """Three of ``wrong`` with the right answer's rank (by ``key``) spread over the four places.
    Ties count for either side."""
    below = [w for w in wrong if key(w) < right_key]
    above = [w for w in wrong if key(w) > right_key]
    same = [w for w in wrong if key(w) == right_key]
    target = rng.randrange(4)
    ways = [(b, a) for b in range(4) for a in range(4) if b <= len(below) and a <= len(above) and 0 <= 3 - a - b <= len(same)]
    b, a = min(ways, key=lambda w: (abs(w[0] - target) + abs(w[1] - 3 + target), w))
    return below[:b] + above[:a] + same[:3 - a - b]


def nums(rng, prompt, val, wrong, why, *, fmt=n, stim=None, pos=True, whole=None, est=120, cap=None):
    """A question whose options are numbers. ``wrong`` holds ``(value, note)`` pairs, best first.
    A value is dropped if it equals another, is not positive though the answer is (``pos``), is a
    fraction where the answer must be whole (``whole``), or has an unwieldy denominator."""
    if whole is None:
        whole = False
    kept, taken = [], [val]
    for v, note in wrong:
        if v is None or (pos and val > 0 and v <= 0) or (cap is not None and v > cap):
            continue
        if isinstance(v, F) and v.denominator > 1 and (whole or v.denominator > 40 and v.denominator > 3 * F(val).denominator):
            continue
        if any(abs(float(v) - float(t)) < 1e-9 for t in taken) or fmt(v) in {fmt(t) for t in taken}:
            continue
        taken.append(v)
        kept.append((v, note))
    need(len(kept) >= 3)
    chosen = _spread(rng, val, kept, lambda w: w[0])
    c = _commas(prompt)
    return ask(rng, c(prompt), c(fmt(val)), [(c(fmt(v)), c(note)) for v, note in chosen], c(why), stim, rank=False, est=est)


def _commas(prompt):
    """Commas in the numbers of 1,000 and more, but not in the years of a question that counts from one."""
    keep = {str(y) for y in range(1950, 2100)} if re.search(r"years after \d{4}", prompt) else ()
    return lambda text: grouped(text, keep)


def texts(rng, prompt, right, wrong, why, *, stim=None, est=120):
    """A question whose options are expressions or statements; the length of the right one is
    spread as ``nums`` spreads its size."""
    kept, seen = [], {right}
    for w, note in wrong:
        if w not in seen:
            seen.add(w)
            kept.append((w, note))
    need(len(kept) >= 3)
    rng.shuffle(kept)
    c = _commas(prompt)
    return ask(rng, c(prompt), c(right), [(c(w), c(note)) for w, note in _spread(rng, len(right), kept, lambda w: len(w[0]))], c(why), stim, rank=False, est=est)


def must_be_true(rng, prompt, names, cases, claims, why):
    """"Which must be true?" over a table of claims. ``cases`` are the values that meet the
    condition; each claim is ``(text, test)``. The right claim holds in every case, each wrong one
    fails in at least one, and the note of a wrong one shows a case where it fails."""
    cases = sorted(cases, key=lambda c: (sum(F(abs(v)).denominator > 2 for v in c), sum(map(abs, c)), sum(v < 0 for v in c)))
    true = [t for t, f in claims if all(f(*c) for c in cases)]
    right = rng.choice(true)
    wrong = []
    for t, f in claims:
        bad = next((c for c in cases if not f(*c)), None)
        if bad is not None:
            wrong.append((t, "It can fail: try " + ", ".join(f"{name} = {n(v)}" for name, v in zip(names, bad)) + "."))
    return texts(rng, prompt, right, wrong, why.get(right) or why[""], est=100)


# --------------------------------------------------------------------------- #
# Number and quantity
# --------------------------------------------------------------------------- #
def np_remainder(rng, d):
    k, a, b = rng.choice([7, 8, 9, 11, 12, 13]), rng.choice([1, 2, 3, 5]), rng.randint(1, 9)
    r = rng.randrange(3, k)
    total = a * r * r + b
    need(total >= k, r != 1)
    val = total % k
    expr = f"{'' if a == 1 else a}n² + {b}"
    return nums(rng, f"When the positive integer n is divided by {k}, the remainder is {r}. What is the remainder when {expr} is divided by {k}?", val,
                [((a * r + b) % k, "That uses n where the expression has n²."), (a * r * r % k, f"That leaves out the {b} that is added."),
                 ((r * r + b) % k, f"That leaves out the multiplication by {a}."), ((a * a * r * r + b) % k, f"Only n is squared, not {a}n."),
                 ((2 * a * r + b) % k, f"{r}² is {r} · {r}, not 2 · {r}."), ((r * r - b) % k, f"The {b} is added, not subtracted."), (r, "That is the remainder for n itself; squaring changes it.")],
                f"Only the remainder of n matters, so put {r} in for n: {'' if a == 1 else f'{a} · '}{r}² + {b} = {total}, and {total} = {k} · {total // k} + {val}. The remainder is {val}.", pos=False)


def np_common_remainder(rng, d):
    trio = rng.choice([(4, 5, 6), (6, 8, 9), (4, 6, 10), (5, 6, 9), (6, 10, 15), (8, 10, 12), (4, 6, 9), (6, 8, 10)])
    r, lcm, k = rng.randint(1, min(trio) - 1), math.lcm(*trio), rng.randint(2, 4)
    val, prod = k * lcm + r, math.prod(trio)
    low = (k * lcm - r - 1) // 10 * 10
    need(low >= (k - 1) * lcm + r)
    j = low // prod + 1
    return nums(rng, f"What is the least integer greater than {low} that leaves a remainder of {r} when it is divided by {trio[0]}, by {trio[1]}, and by {trio[2]}?", val,
                [(k * lcm, f"That number is divisible by all three, so its remainder is 0, not {r}."), (k * lcm - r, f"Go {r} past a common multiple, not {r} short of one."),
                 ((k + 1) * lcm + r, "That number works, but a smaller one works too."), (j * prod + r, f"{prod} is a common multiple of the three, but not the least one."),
                 (k * lcm + 3 * r, f"Add the remainder {r} once, not once for each divisor.")],
                f"Taking {r} away must leave a common multiple of {trio[0]}, {trio[1]}, and {trio[2]}. Their least common multiple is {lcm}, so the numbers are {r}, {lcm + r}, {2 * lcm + r}, and so on. The first one above {low} is {k} · {lcm} + {r} = {val}.")


def np_perfect_cube(rng, d):
    primes = rng.choice([(2, 3), (2, 5), (3, 5), (2, 7), (2, 3, 5), (2, 3, 7)])
    e = [rng.randint(1, 5) for _ in primes]
    big = math.prod(p ** x for p, x in zip(primes, e))
    need(100 <= big <= 999, sum(x % 3 != 0 for x in e) >= 2)
    fact = " · ".join(f"{p}{sup(x) if x > 1 else ''}" for p, x in zip(primes, e))
    if rng.random() < 0.5:
        up = [-x % 3 for x in e]
        val, square = math.prod(p ** x for p, x in zip(primes, up)), math.prod(p ** (x % 2) for p, x in zip(primes, e))
        ds = [(square, f"That makes {big}k a perfect square."), (big ** 2, f"{big}³ is a cube, but a much smaller k works."), (val // max(p for p, u in zip(primes, up) if u), "One of the primes still has an exponent that is not a multiple of 3."),
              (math.prod(p for p, u in zip(primes, up) if u), "One factor of each prime is not enough: check each exponent."), (val * 8, "That works, but a smaller k works too."), (math.prod(p ** (x % 3) for p, x in zip(primes, e)), f"Dividing {big} by that number leaves a cube; the question multiplies.")]
        return nums(rng, f"What is the least positive integer k for which {big}k is the cube of an integer?", val, ds,
                    f"{big} = {fact}. In a cube every exponent is a multiple of 3, so k supplies what is missing: k = {' · '.join(f'{p}{sup(u) if u > 1 else str()}' for p, u in zip(primes, up) if u)} = {val}.")
    down = [x % 3 for x in e]
    need(max(e) >= 3)                           # something larger than 1 is left
    val = math.prod(p ** x for p, x in zip(primes, down))
    ds = [(math.prod(p ** (-x % 3) for p, x in zip(primes, e)), f"Multiplying {big} by that number gives a cube; the question divides."), (math.prod(p ** (x % 2) for p, x in zip(primes, e)), "That leaves a perfect square."),
          (big // val, "That is the cube that is left, not k."), (big, "Dividing by that leaves 1, which is a cube, but a smaller k works."), (math.prod(p for p, u in zip(primes, down) if u), "One factor of each prime is not enough: check each exponent."),
          (val // max(p for p, u in zip(primes, down) if u), "One of the primes still has an exponent that is not a multiple of 3.")]
    return nums(rng, f"What is the least positive integer k for which {big}/k is the cube of an integer?", val, ds,
                f"{big} = {fact}. In a cube every exponent is a multiple of 3, so k takes away what is left over: k = {' · '.join(f'{p}{sup(u) if u > 1 else str()}' for p, u in zip(primes, down) if u)} = {val}, and {big}/{val} = {big // val} = {round((big // val) ** (1 / 3))}³.")


def np_units_digit(rng, d):
    a, b = rng.sample([2, 3, 7, 8], 2)
    p, q = rng.randint(21, 99), rng.randint(21, 99)
    need(p % 4, q % 4)
    x, y = pow(a, p, 10), pow(b, q, 10)
    val = (x + y) % 10
    return nums(rng, f"What is the units digit of {a}{sup(p)} + {b}{sup(q)}?", val,
                [((pow(a, p + 1, 10) + y) % 10, f"That takes one factor of {a} too many: the remainder of {p} ÷ 4 is {p % 4}."), ((x + pow(b, q + 1, 10)) % 10, f"That takes one factor of {b} too many: the remainder of {q} ÷ 4 is {q % 4}."),
                 ((a * p + b * q) % 10, "An exponent means repeated multiplication, not multiplication by the exponent."), ((a + b) % 10, "The units digit of a power is not always the units digit of the base."), (x, f"That is the units digit of {a}{sup(p)} alone."),
                 (y, f"That is the units digit of {b}{sup(q)} alone."), (x * y % 10, "The powers are added, not multiplied.")],
                f"The units digits of powers of {a} repeat every 4: {', '.join(str(pow(a, i, 10)) for i in range(1, 5))}. Since {p} = 4 · {p // 4} + {p % 4}, {a}{sup(p)} ends in {x}. The units digits of powers of {b} repeat {', '.join(str(pow(b, i, 10)) for i in range(1, 5))}, and {q} = 4 · {q // 4} + {q % 4}, so {b}{sup(q)} ends in {y}. The sum ends in {val}.", pos=False)


_INTEGER_CLAIMS = [
    ("If x and y are odd integers, which of the following must be true?", ("x", "y"), [(x, y) for x in range(-7, 12, 2) for y in range(-7, 12, 2)],
     [("x² − y² is a multiple of 8", lambda x, y: (x * x - y * y) % 8 == 0), ("x² + y² is not a multiple of 4", lambda x, y: (x * x + y * y) % 4 != 0), ("(x + 1)(y + 1) is a multiple of 4", lambda x, y: (x + 1) * (y + 1) % 4 == 0),
      ("x + y is a multiple of 4", lambda x, y: (x + y) % 4 == 0), ("x − y is a multiple of 4", lambda x, y: (x - y) % 4 == 0), ("xy + 1 is a multiple of 4", lambda x, y: (x * y + 1) % 4 == 0), ("x² + y² is a multiple of 10", lambda x, y: (x * x + y * y) % 10 == 0), ("xy + x + y is an even integer", lambda x, y: (x * y + x + y) % 2 == 0)],
     {"x² − y² is a multiple of 8": "x² − y² = (x − y)(x + y). Both factors are even, and they differ by 2y, which is not a multiple of 4, so one of them is a multiple of 4. The product is a multiple of 8.",
      "x² + y² is not a multiple of 4": "The square of an odd integer leaves a remainder of 1 when it is divided by 4, so x² + y² leaves a remainder of 2.", "(x + 1)(y + 1) is a multiple of 4": "x + 1 and y + 1 are both even, so their product has two factors of 2."}),
    ("If p is a prime number greater than 3, which of the following must be true?", ("p",), [(p,) for p in (5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47)],
     [("p² − 1 is a multiple of 24", lambda p: (p * p - 1) % 24 == 0), ("p² + 2 is a multiple of 3", lambda p: (p * p + 2) % 3 == 0), ("(p − 1)(p + 1) is a multiple of 6", lambda p: (p * p - 1) % 6 == 0),
      ("p + 2 is also a prime number", lambda p: p + 2 in (7, 13, 19, 31, 43)), ("p + 1 is a multiple of 6", lambda p: (p + 1) % 6 == 0), ("p² + 1 is a multiple of 10", lambda p: (p * p + 1) % 10 == 0), ("p² − 1 is a multiple of 48", lambda p: (p * p - 1) % 48 == 0), ("p − 1 is a multiple of 4", lambda p: (p - 1) % 4 == 0)],
     {"": "p is odd and not a multiple of 3. So p − 1 and p + 1 are both even, one of them is a multiple of 4, and one of them is a multiple of 3. Their product, p² − 1, is a multiple of 2 · 4 · 3 = 24; it follows that it is a multiple of 6 and that p² + 2 = (p² − 1) + 3 is a multiple of 3."}),
    ("The positive integer n is a multiple of 6 but not a multiple of 4. Which of the following must be true?", ("n",), [(k,) for k in range(6, 200, 6) if k % 4],
     [("n/2 is an odd integer", lambda k: k // 2 % 2 == 1), ("n + 6 is a multiple of 12", lambda k: (k + 6) % 12 == 0), ("n² is a multiple of 36", lambda k: k * k % 36 == 0),
      ("n/3 is an odd integer", lambda k: k // 3 % 2 == 1), ("n + 3 is a multiple of 6", lambda k: (k + 3) % 6 == 0), ("n² is a multiple of 8", lambda k: k * k % 8 == 0), ("n is a multiple of 9", lambda k: k % 9 == 0), ("n + 2 is not a multiple of 8", lambda k: (k + 2) % 8 != 0)],
     {"": "n = 6j, and j must be odd, or n would be a multiple of 12 and so of 4. Then n/2 = 3j is odd, n + 6 = 6(j + 1) is a multiple of 12 because j + 1 is even, and n² = 36j²."}),
    ("If a and b are integers and a + b is odd, which of the following must be true?", ("a", "b"), [(a, b) for a in range(-5, 8) for b in range(-5, 8) if (a + b) % 2],
     [("a² + b² is odd", lambda a, b: (a * a + b * b) % 2 == 1), ("ab(a + b) is even", lambda a, b: a * b * (a + b) % 2 == 0), ("a² − b² is odd", lambda a, b: (a * a - b * b) % 2 == 1),
      ("ab(a + b) is odd", lambda a, b: a * b * (a + b) % 2 == 1), ("a² + b is even", lambda a, b: (a * a + b) % 2 == 0), ("2a + b is odd", lambda a, b: (2 * a + b) % 2 == 1), ("a + 2b is even", lambda a, b: (a + 2 * b) % 2 == 0), ("ab + 1 is even", lambda a, b: (a * b + 1) % 2 == 0)],
     {"": "One of a and b is even and the other is odd. Their squares are also one even and one odd, so both the sum and the difference of the squares are odd, and any product with ab as a factor is even."}),
]


def np_must_be_true(rng, d):
    prompt, names, cases, claims, why = rng.choice(_INTEGER_CLAIMS)
    return must_be_true(rng, prompt, names, cases, claims, why)


def ex_same_base(rng, d):
    b = rng.choice([2, 3, 5])
    p, q = rng.sample([1, 2, 3, 4], 2)
    need(b ** max(p, q) <= 125, abs(p - q) >= 1, p < q)
    s, t = rng.randint(1, 7), rng.randint(1, 7)
    recip = rng.random() < 0.4
    one = lambda e: e if p == 1 else f"{p}({e})"
    if recip:                                   # (1/B)^(x − s) = C^(x + t):  −p(x − s) = q(x + t)
        val = F(p * s - q * t, p + q)
        left, right = f"(1/{b ** p})^(x − {s})", f"{b ** q}^(x + {t})"
        ds = [(F(p * s + q * t, q - p), f"1/{b ** p} is {b} to the power −{p}, not {p}."), (F(s - t, 2), "The exponents can be set equal only when the bases are the same."), (F(-p * s - q * t, p + q), f"{cterm(-p, f'(x − {s})')} is {cterm(-p, 'x')} + {p * s}: watch the signs."), (F(s - t, p + q), f"Multiply the whole exponent, {s} and {t} included."), (F(q * s - p * t, p + q), f"The powers of {b} are the wrong way round: {b ** p} = {b}{sup(p) if p > 1 else ''}.")]
        why = f"Write both sides as powers of {b}: {b}^(−{p if p > 1 else ''}(x − {s})) = {b}^({cterm(q, f'(x + {t})')}). So −{p if p > 1 else ''}(x − {s}) = {cterm(q, f'(x + {t})')}, which gives {p * s} − {q * t} = {p + q}x and x = {n(val)}."
    else:
        val = F(p * s + q * t, q - p)
        left, right = f"{b ** p}^(x + {s})", f"{b ** q}^(x − {t})"
        ds = [(F(s + t, q - p), f"Multiply the whole exponent, {s} and {t} included."), (F(p * s - q * t, q - p), f"{cterm(q, f'(x − {t})')} is {cterm(q, 'x')} − {q * t}; adding {q * t} to both sides leaves a plus sign."), (F(p * s + q * t, q + p), f"Subtract {p if p > 1 else ''}x from {cterm(q, 'x')}; do not add them."), (F(q * s + p * t, q - p), f"The powers of {b} are the wrong way round: check which base is {b}{sup(q)}."), (F(s + t, 1), "The exponents can be set equal only when the bases are the same."), (F(p * s + q * t, 1), f"One step is left: divide by {q - p}.")]
        why = f"Write both sides as powers of {b}: {b}^({one(f'x + {s}')}) = {b}^({cterm(q, f'(x − {t})')}). So {one(f'x + {s}')} = {cterm(q, f'(x − {t})')}, which gives {p * s} + {q * t} = {q - p if q - p > 1 else ''}x and x = {n(val)}."
    return nums(rng, f"If {left} = {right}, what is the value of x?", val, ds, why, pos=False)


_ROOTS = {2: "√", 3: "∛", 4: "∜"}


def ex_root_unknown(rng, d):
    r1, r2 = rng.sample([2, 3, 4], 2)
    e, big = rng.choice([1, 2, 3]), rng.choice([2, 3, 4])
    need(e % r2, math.gcd(e, r2) == 1)
    val = r1 * (big - F(e, r2))
    inner = "x" if e == 1 else f"x{sup(e)}"
    f2 = f"{_ROOTS[r2]}{'x' if e == 1 else f'({inner})'}"
    return nums(rng, f"For all positive values of x, {_ROOTS[r1]}(x^k) · {f2} = x{sup(big)}, where k is a constant. What is the value of k?", val,
                [(big - F(e, r2), f"That is the exponent of the first root, k/{r1}; multiply by {r1} to find k."), ((big - F(e, r2)) / r1, f"To undo a division by {r1}, multiply by {r1}."), (r1 * (big + F(e, r2)), "Exponents are added when powers are multiplied, so subtract the known one."),
                 (r1 * (big - F(r2, e)), f"{f2} is x^({e}/{r2}): the root goes in the denominator."), (F(r1 * big * r2, e), "The exponents add up; they do not multiply."), (F(big * r1 - e), f"Give the second root its own denominator, {r2}.")],
                f"Write the roots as powers: x^(k/{r1}) · x^({e}/{r2}) = x{sup(big)}, so k/{r1} + {e}/{r2} = {big}. Then k/{r1} = {n(big - F(e, r2))} and k = {n(val)}.", pos=False)


def ex_nested_root(rng, d):
    b, a = sorted(rng.sample(range(2, 16), 2))
    s, p = a + b, a * b
    need(math.isqrt(p) ** 2 != p, a - b >= 2)
    return nums(rng, f"The integers m and n are positive, m > n, and (√m + √n)² = {s} + 2√{p}. What is the value of m − n?", a - b,
                [(a, "That is m."), (b, "That is n."), (s, "That is m + n."), (p - s, "That is mn − (m + n)."), (p, "That is mn."), (s - 2 * b + 1, "One of the two factors is off by one: check that they multiply to " + str(p) + ".")],
                f"(√m + √n)² = m + n + 2√(mn), so m + n = {s} and mn = {p}. The two numbers with that sum and product are {a} and {b}, and {a} − {b} = {a - b}.", est=100)


_POWER_SETS = [[(2, 5), (3, 3), (5, 2), (6, 2)], [(2, 7), (5, 3), (11, 2), (3, 4)], [(2, 8), (3, 5), (6, 3), (15, 2)], [(2, 9), (3, 6), (5, 4), (7, 3)], [(2, 10), (3, 6), (10, 3), (31, 2)]]


def ex_compare_powers(rng, d):
    group, k = rng.choice(_POWER_SETS), rng.randint(11, 30)
    most = rng.random() < 0.5
    ranked = sorted(group, key=lambda g: g[0] ** g[1], reverse=most)
    show = lambda g: f"{g[0]}{sup(g[1] * k)}"
    best = ranked[0]
    return ask(rng, f"Which of the following numbers is the {'greatest' if most else 'least'}?", show(best),
               [(show(g), f"This is ({g[0]}{sup(g[1])}){sup(k)} = {g[0] ** g[1]}{sup(k)}, which is {'less' if most else 'greater'} than {best[0] ** best[1]}{sup(k)}.") for g in ranked[1:]],
               f"Every exponent is a multiple of {k}, so write each number as a power with exponent {k}: " + ", ".join(f"{show(g)} = {g[0] ** g[1]}{sup(k)}" for g in group) + f". The {'greatest' if most else 'least'} base is {best[0] ** best[1]}.", rank=False, est=110)


def _ci(a, b):
    """a + bi as it is written."""
    im = {1: "i", -1: "i"}.get(b, f"{m(abs(F(b)))}i")
    return (m(a) if b == 0 else ("−" if b < 0 else "") + im if a == 0 else f"{m(a)} {'−' if b < 0 else '+'} {im}")


def cx_real_product(rng, d):
    a, b, c = rng.randint(2, 7), rng.choice([-5, -4, -3, -2, 2, 3, 4, 5]), rng.choice([2, 3, 4, 5, 6, 7])
    real = rng.random() < 0.5
    other, val = F(a * c, b), F(-b * c, a)
    if not real:
        other, val = val, other
    need(abs(val) != abs(other))
    kind = "a real number" if real else "an imaginary number with real part 0"
    return nums(rng, f"For i = √(−1), the product ({_ci(a, b)})({c} + ki) is {kind}, where k is a real number. What is the value of k?", val,
                [(-val, "Check the sign: i² = −1, and the two terms must add to 0."), (other, f"That makes the {'real' if real else 'imaginary'} part 0 instead of the {'imaginary' if real else 'real'} part."), (-other, f"That comes from the {'real' if real else 'imaginary'} part, and with a sign error."), (F(-b if real else a * c), f"That would be right if the second factor began with {a}." if real else f"One step is left: divide by {m(b)}."), (1 / val, "The fraction is upside down.")],
                f"The product is ({m(a * c)} {'−' if b > 0 else '+'} {abs(b) if abs(b) > 1 else ''}k) + ({a}k {'+' if b > 0 else '−'} {abs(b * c)})i. " + (f"It is real when {a}k {'+' if b > 0 else '−'} {abs(b * c)} = 0" if real else f"Its real part is 0 when {a * c} {'−' if b > 0 else '+'} {abs(b) if abs(b) > 1 else ''}k = 0") + f", so k = {n(val)}.", pos=False)


def cx_solve_division(rng, d):
    p, q, c, e = rng.randint(-6, 6), rng.randint(-6, 6), rng.randint(1, 5), rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
    need(p, q, abs(p) != abs(q))
    re, im = p * c - q * e, p * e + q * c
    need(re, im)
    norm = c * c + e * e
    return nums(rng, f"For i = √(−1), real numbers p and q satisfy (p + qi)({_ci(c, e)}) = {_ci(re, im)}. What is the value of p + q?", F(p + q),
                [(F(p - q), "That is p − q."), (F(re, c) + F(im, e), "Real and imaginary parts cannot be divided separately: multiply by the conjugate."), (F(re * c - im * e + re * e + im * c, norm), f"That multiplies by {_ci(c, e)} instead of its conjugate."), (F(p), "That is p alone."), (F(q), "That is q alone."), (F((p + q) * norm), f"Divide by {c}² + {abs(e)}² = {norm}.")],
                f"Divide, using the conjugate: p + qi = ({_ci(re, im)})({_ci(c, -e)})/({c}² + {abs(e)}²) = ({_ci(p * norm, q * norm)})/{norm} = {_ci(p, q)}. So p + q = {n(p + q)}.", pos=False)


def cx_root_coefficients(rng, d):
    a, b = rng.choice([-5, -4, -3, -2, 2, 3, 4, 5]), rng.randint(1, 6)
    c = a * a + b * b
    if rng.random() < 0.5:
        return nums(rng, f"The equation x² + bx + c = 0 has real coefficients b and c, and one of its solutions is {_ci(a, b)}, where i = √(−1). What is the value of b + c?", c - 2 * a,
                    [(c + 2 * a, "b is the opposite of the sum of the solutions."), (a * a - b * b - 2 * a, f"({_ci(0, b)})² is negative, so the product of the solutions is {abs(a)}² + {b}²."), (c, "That is c alone."), (c - a, "The two solutions add up to twice their real part."), (a * a - b * b + 2 * a, "Both the sign of b and the product of the solutions need another look.")],
                    f"With real coefficients the other solution is {_ci(a, -b)}. The solutions add up to {n(2 * a)}, so b = {n(-2 * a)}, and their product is {abs(a)}² + {b}² = {c}, so c = {c}. The sum is {n(c - 2 * a)}.", pos=False)
    r = rng.choice([-4, -3, -2, 2, 3, 4])
    return nums(rng, f"The polynomial x³ + px² + qx + s has real coefficients. Two of its zeros are {m(r)} and {_ci(a, b)}, where i = √(−1). What is the value of s?", -r * c,
                [(r * c, "At x = 0 every factor (x − zero) turns negative: three of them give a minus sign."), (-r * (a * a - b * b), f"({_ci(0, b)})² is negative, so the product of the two complex zeros is {abs(a)}² + {b}²."), (c, f"That leaves out the zero at {m(r)}."), (-r * a, "Use both complex zeros, not just the real part of one."), (-(r + 2 * a), "That is p, the opposite of the sum of the zeros.")],
                f"With real coefficients {_ci(a, -b)} is a zero too. The polynomial is (x {sg(-r)})(x² {sg(-2 * a)}x + {c}), and its constant term is {m(-r)} · {c} = {n(-r * c)}.", pos=False)


def cx_power_sums(rng, d):
    if rng.random() < 0.5:
        k, s = rng.choice([4, 6, 8, 10, 12, 14]), rng.choice([1, -1])
        z = complex(0, 2 * s) ** (k // 2)
        size = 2 ** (k // 2)
        val = _ci(round(z.real), round(z.imag))
        units = {_ci(size, 0): "1", _ci(-size, 0): "−1", _ci(0, size): "i", _ci(0, -size): "−i"}
        power = f"{'i' if s > 0 else '(−i)'}{sup(k // 2)}"
        ds = [(o, f"The size is right, but that takes {power} to be {u}; it is {units[val]}, because the powers of {'i' if s > 0 else '−i'} repeat every 4.") for o, u in units.items() if o != val]
        return ask(rng, f"For i = √(−1), what is the value of (1 {'+' if s > 0 else '−'} i){sup(k)}?", val, ds, f"(1 {'+' if s > 0 else '−'} i)² = 1 {'+' if s > 0 else '−'} 2i − 1 = {'' if s > 0 else '−'}2i. So the power is ({'' if s > 0 else '−'}2i){sup(k // 2)}, and {size} · {f'i{sup(k // 2)}' if s > 0 else f'(−i){sup(k // 2)}'} = {val}.", rank=False, est=100)
    k = rng.randint(41, 99)
    sums = {0: "0", 1: "i", 2: "−1 + i", 3: "−1"}
    return ask(rng, f"For i = √(−1), what is the value of the sum i + i² + i³ + … + i{sup(k)}, in which the exponents are the integers from 1 to {k}?", sums[k % 4],
               [(sums[j], f"That is the sum when the number of terms leaves a remainder of {j} on division by 4; {k} leaves {k % 4}." if j else f"That would be right if {k} were a multiple of 4.") for j in range(4) if j != k % 4],
               f"i + i² + i³ + i⁴ = i − 1 − i + 1 = 0, so every full group of 4 terms adds up to 0. {k} = 4 · {k // 4}{f' + {k % 4}' if k % 4 else ''}, " + ("so nothing is left over." if k % 4 == 0 else f"so the sum of the last {k % 4} {'term' if k % 4 == 1 else 'terms'} remains: {sums[k % 4]}."), rank=False, est=100)


def _mat(rows):
    return "[" + "; ".join(" ".join(m(x) if not isinstance(x, str) else x for x in r) for r in rows) + "]"


ROWS = "(Rows are separated by semicolons.)"


def mv_commute(rng, d):
    a, b, c, e = [rng.randint(1, 6) for _ in range(4)]
    u, v = rng.choice([2, 3]), rng.randint(-3, 5)
    need(a != e, b != c)
    k, low = u * a + v, u * e + v
    return nums(rng, f"Let A = {_mat([[a, b], [c, e]])} and B = {_mat([['k', u * b], [u * c, low]])}. {ROWS} For what value of k does AB = BA?", k,
                [(u * a, f"The off-diagonal entries of B are {u} times those of A, but the diagonal entries need not be."), (low, "That makes B's two diagonal entries equal, and then AB = BA would need equal diagonal entries in A as well."), (low + a - e, f"The difference of B's diagonal entries must be {u} times the difference of A's."), (low - u * (a - e), "The difference is taken in the wrong order."), (a, "B need not share an entry with A.")],
                f"Compare the entries in row 1, column 2. In AB it is {a} · {u * b} + {b} · {bracket(low)} = {n(a * u * b + b * low)}; in BA it is {'' if b == 1 else b}k + {u * b} · {e} = {'' if b == 1 else b}k + {u * b * e}. These are equal when k = {n(k)}, and the other entries then agree too.", pos=False)


def mv_singular_twice(rng, d):
    p, s, q, r = rng.randint(1, 8), rng.randint(-6, 8), rng.randint(1, 6), rng.randint(1, 6)
    disc = (p - s) ** 2 + 4 * q * r
    w = math.isqrt(disc)
    need(w * w == disc, (p + s + w) % 2 == 0, p != s, s != 0)
    hi, lo = (p + s + w) // 2, (p + s - w) // 2
    need(lo != 0, abs(hi) != abs(lo))
    which = rng.random() < 0.6
    val = hi if which else lo
    return nums(rng, f"The matrix [x − {p}, {q}; {r}, x {sg(-s)}] has a determinant of 0 for two values of x. {ROWS} What is the {'greater' if which else 'lesser'} of the two values?", val,
                [(lo if which else hi, "That is the other value."), (max(p, s) if which else min(p, s), f"That ignores the product {q} · {r}, which has to be subtracted."), (-lo if which else -hi, "The signs of the solutions are reversed."), (p + s, "That is the sum of the two values."), (hi * lo, "That is the product of the two values."), (w, "That is the difference of the two values.")],
                f"The determinant is (x − {p})(x {sg(-s)}) − {q} · {r} = {poly([1, -(p + s), p * s - q * r])}, which factors as (x {sg(-hi)})(x {sg(-lo)}). It is 0 at x = {n(hi)} and x = {n(lo)}.", pos=False)


def mv_product_size(rng, d):
    a, b, c = rng.sample([2, 3, 4, 5], 3)
    names = rng.sample(["P", "Q", "R"], 3)
    size = {names[0]: (a, b), names[1]: (b, c), names[2]: (c, a)}
    want = rng.choice([a, b, c])

    def shape(word):
        cur = size[word[0]]
        for x in word[1:]:
            if cur[1] != size[x][0]:
                return None
            cur = (cur[0], size[x][1])
        return cur
    words = ["".join(w) for w in itertools.permutations(names)]
    right = next(w for w in words if shape(w) == (want, want))
    defined = [w for w in words if shape(w) and w != right]
    broken = [w for w in words if not shape(w)]
    ds = [(w, f"This product is defined, but it is a {shape(w)[0]} × {shape(w)[1]} matrix.") for w in defined] + [(w, "This product is not defined: at one step the columns of the left matrix do not match the rows of the right one.") for w in rng.sample(broken, 1)]
    listed = sorted(names)
    return ask(rng, f"Matrix {listed[0]} is {size[listed[0]][0]} × {size[listed[0]][1]}, matrix {listed[1]} is {size[listed[1]][0]} × {size[listed[1]][1]}, and matrix {listed[2]} is {size[listed[2]][0]} × {size[listed[2]][1]}, where the number of rows is given first. Which of the following products is a {want} × {want} matrix?",
               right, ds, f"The product must begin with the matrix that has {want} rows, {right[0]}, and end with the one that has {want} columns, {right[2]}. In {right} the inner sizes match: ({size[right[0]][0]} × {size[right[0]][1]})({size[right[1]][0]} × {size[right[1]][1]})({size[right[2]][0]} × {size[right[2]][1]}).", rank=False, est=100)


def _vec(*v):
    return "⟨" + ", ".join(m(x) for x in v) + "⟩"


def mv_combination(rng, d):
    u, w = [(rng.choice([-5, -4, -3, -2, 2, 3, 4, 5]), rng.choice([-5, -4, -3, -2, 1, 2, 3, 4, 5])) for _ in range(2)]
    k, j = rng.randint(-4, 5), rng.randint(-4, 5)
    det = u[0] * w[1] - u[1] * w[0]
    need(k, j, abs(k) != abs(j), det, u[0] != w[0], u[1] != w[1])     # equal coefficients would give a + b at once
    t = (k * u[0] + j * w[0], k * u[1] + j * w[1])
    return nums(rng, f"Let u = {_vec(*u)} and v = {_vec(*w)}. If au + bv = {_vec(*t)} for real numbers a and b, what is the value of a + b?", F(k + j),
                [(F(k - j), "That is a − b."), (F(k), "That is a alone."), (F(j), "That is b alone."), (F(k * j), "That is the product ab."), (F(-(k + j)), "Check the signs when you eliminate one of the unknowns."), (F(t[0] + t[1], u[0] + w[0] + u[1] + w[1]) if u[0] + w[0] + u[1] + w[1] else None, "Each component gives its own equation; they cannot be added up into one.")],
                f"The components give two equations: {joined(cterm(u[0], 'a'), cterm(w[0], 'b'))} = {m(t[0])} and {joined(cterm(u[1], 'a'), cterm(w[1], 'b'))} = {m(t[1])}. Their solution is a = {m(k)}, b = {m(j)}, so a + b = {n(k + j)}.", pos=False)


def mv_opposite(rng, d):
    x, y, h = rng.choice([(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 15, 17), (15, 8, 17)])
    x, y, k = x * rng.choice([1, -1]), y * rng.choice([1, -1]), rng.randint(2, 6)
    size = h * k
    need(size * max(abs(x), abs(y)) < 1000)            # a comma inside a vector would read as one more part
    wrong = [(_vec(k * x, k * y), "That vector points the same way as the given one."), (_vec(-size * x, -size * y), f"The given vector already has length {h}: multiply by {size}/{h}, not by {size}."),
             (_vec(-k * y, -k * x), "The components have changed places, so the direction is different."), (_vec(-k * x, k * y), "Both components must change sign."), (_vec(k * x, -k * y), "Both components must change sign."), (_vec(-F(x, k), -F(y, k)), f"Multiply by {k}; do not divide by it.")]
    return texts(rng, f"Which of the following vectors has a magnitude of {size} and points in the direction opposite to {_vec(x, y)}?", _vec(-k * x, -k * y), wrong,
                 f"{_vec(x, y)} has magnitude √({abs(x)}² + {abs(y)}²) = {h}. A magnitude of {size} takes a factor of {k}, and the opposite direction takes a minus sign: −{k}{_vec(x, y)} = {_vec(-k * x, -k * y)}.", est=100)


# --------------------------------------------------------------------------- #
# Algebra
# --------------------------------------------------------------------------- #
def le_identity(rng, d):
    a, b, k = rng.choice([2, 3, 4, 5]), rng.choice([-7, -5, -4, -3, 2, 3, 4, 5, 7]), rng.choice([-4, -3, -2, 2, 3, 4, 5, 6])
    need(math.gcd(a, abs(b)) == 1)
    if rng.random() < 0.5:
        val = k * b
        return nums(rng, f"The equation k({poly([a, b])}) = {poly([k * a, 0])} + c, where k and c are constants, is true for every value of x. What is the value of c?", val,
                    [(b, f"That would be c if k were 1; here k = {m(k)}."), (k, "That is k."), (k * a * b, f"The coefficient {m(k * a)} equals {a}k, so divide by {a} to find k."), (-val, "Check the sign when k is distributed."), (k + b, "k multiplies both terms in the parentheses; it is not added.")],
                    f"For the two sides to agree for every x, the coefficients of x must match: {a}k = {m(k * a)}, so k = {m(k)}. The constants must match too: c = k · ({m(b)}) = {n(val)}.", pos=False)
    e, f = rng.choice([1, 2, 3, 5, 7]), rng.choice([2, 4, 6, 8, 9])
    # k(ax + b) + ex = gx + f has no solution when ka + e = g
    g = k * a + e
    need(g, k * b != f)
    return nums(rng, f"For what value of k does the equation k({poly([a, b])}) + {'' if e == 1 else e}x = {poly([g, f])} have no solution?", k,
                [(F(g, a), f"The {'' if e == 1 else e}x on the left counts too."), (F(g + e, a), f"Subtract {e} from {m(g)}; do not add it."), (F(f, b), "That makes the constants equal; for no solution the coefficients of x must be equal."), (g - e, f"One step is left: divide by {a}."), (-k, f"{a}k is {m(g)} − {e} = {m(g - e)}, so k has the same sign as {m(g - e)}.")],
                f"Collect the x-terms: the left side is ({a}k + {e})x {sg(b)}k. There is no solution when the coefficients of x are equal and the constants are not: {a}k + {e} = {m(g)}, so k = {m(k)}, and then the constants are {m(k * b)} and {f}.", pos=False)


def le_axis_triangle(rng, d):
    p, q = rng.choice([(1, 2), (2, 1), (2, 3), (3, 2), (3, 4), (4, 3), (1, 3), (3, 1)])
    t = rng.randint(3, 7)
    X, Y = q * t, p * t                               # slope −p/q
    j = rng.randint(1, t - 1)
    x0, y0 = q * j, p * (t - j)
    area = F(X * Y, 2)
    slope = f"−{n(F(p, q))}"
    if rng.random() < 0.5:
        return nums(rng, f"A line with slope {slope} passes through the point ({x0}, {y0}) in the standard (x, y) coordinate plane. What is the area, in square units, of the triangle bounded by this line, the x-axis, and the y-axis?", area,
                    [(F(X * Y), "That is the area of a rectangle; a triangle is half of it."), (F(x0 * y0), f"That uses the point ({x0}, {y0}) in place of the intercepts."), (F(Y * Y, 2), "Both legs are not equal to the y-intercept: find the x-intercept too."), (F(X * X, 2), "Both legs are not equal to the x-intercept: find the y-intercept too."), (F(X + Y), "That adds the legs."), (F(x0 * y0, 2), f"That uses the point ({x0}, {y0}) in place of the intercepts.")],
                    f"The y-intercept is {y0} + {n(F(p, q))} · {x0} = {Y}, so the line is y = {fc(F(-p, q))}x + {Y}, which crosses the x-axis at x = {X}. The legs of the right triangle are {X} and {Y}, and its area is ½ · {X} · {Y} = {n(area)}.")
    return nums(rng, f"A line with slope {slope} and a positive y-intercept forms a triangle with the x-axis and the y-axis in the standard (x, y) coordinate plane. The area of the triangle is {n(area)} square units. What is the y-intercept of the line?", Y,
                [(X, "That is the x-intercept."), (F(Y, 2), "The area is half of base times height, not twice base times height."), (X + Y, "That adds the two intercepts."), (Y * Y, "That is the square of the y-intercept."), (abs(X - Y), "That is the difference of the intercepts.")],
                f"If the y-intercept is b, the x-intercept is {fc(F(q, p))}b. The area is ½ · b · {fc(F(q, p))}b = {n(area)}, so b² = {Y * Y} and b = {Y}.")


def le_candles(rng, d):
    a, b = sorted(rng.sample([3, 4, 5, 6, 8, 9, 10, 12], 2))
    k = rng.choice([2, 3, 4])
    val = F(a * b * (k - 1), k * b - a)
    need(val.denominator <= 5, b < 3 * a)
    word = {2: "twice", 3: "3 times", 4: "4 times"}[k]
    return nums(rng, f"Two candles have the same height. One burns down completely in {a} hours and the other in {b} hours, each at a steady rate. If both are lit at the same time, after how many hours will one candle be {word} as tall as the other?", val,
                [(F(a * b * (k - 1), k * a - b) if k * a > b else None, "The faster candle is the shorter one, so its height is the one that is multiplied."), (F(a * (k - 1), k), f"That is when the faster candle is 1/{k} of its starting height, but the other candle has burned down too."),
                 (F(b * (k - 1), k), f"That is when the slower candle is 1/{k} of its starting height."), (F(a * b, a + b), "That combines the rates as if the candles were doing one job together."), (F(a, k), f"That divides the shorter time by {k}."), (F(b - a), "That is the difference of the two times.")],
                f"After t hours the heights are 1 − t/{a} and 1 − t/{b} of the start. Set 1 − t/{b} = {k}(1 − t/{a}). Multiplying by {a * b} gives {a * b} − {a}t = {k * a * b} − {k * b}t, so {k * b - a}t = {(k - 1) * a * b} and t = {n(val)}.")


_G = [F(1, 10), F(1, 3), F(1, 2), F(9, 10), F(1), F(11, 10), F(3, 2), F(2), F(3), F(7), F(10)]
_ALL = [-g for g in reversed(_G)] + _G
_ORDER_CLAIMS = [
    ("If a, b, and c are real numbers such that a < b < 0 < c, which of the following must be true?", ("a", "b", "c"), [(-2, -1, 1)] + [(a, b, c) for a in _ALL for b in _ALL for c in _G if a < b < 0],
     [("ac < bc", lambda a, b, c: a * c < b * c), ("ab > bc", lambda a, b, c: a * b > b * c), ("1/a > 1/b", lambda a, b, c: 1 / F(a) > 1 / F(b)), ("a² > b²", lambda a, b, c: a * a > b * b), ("a² < b²", lambda a, b, c: a * a < b * b), ("a + c > 0", lambda a, b, c: a + c > 0),
      ("ab < c²", lambda a, b, c: a * b < c * c), ("a/b < 1", lambda a, b, c: F(a) / b < 1), ("b + c > c", lambda a, b, c: b + c > c), ("|a| < c", lambda a, b, c: abs(a) < c)],
     {"": "Multiplying a < b by the positive number c keeps the order. Multiplying or dividing by a negative number reverses it, so a² > ab > b² and 1/a > 1/b. A product of two negative numbers is positive, and a product of one negative and one positive number is negative."}),
    ("If 0 < x < 1 < y, which of the following must be true?", ("x", "y"), [(F(1, 2), F(2))] + [(x, y) for x in _G for y in _G if x < 1 < y],
     [("x² < y", lambda x, y: x * x < y), ("x/y < x", lambda x, y: x / y < x), ("1/x > 1/y", lambda x, y: 1 / x > 1 / y), ("xy > x", lambda x, y: x * y > x), ("xy > 1", lambda x, y: x * y > 1), ("xy < 1", lambda x, y: x * y < 1), ("y − x > 1", lambda x, y: y - x > 1),
      ("x + y > 2", lambda x, y: x + y > 2), ("x² > x", lambda x, y: x * x > x), ("1/x < y", lambda x, y: 1 / x < y)],
     {"": "Multiplying a positive number by x makes it smaller, and multiplying it by y makes it larger. So x² < x < 1 < y, x/y < x < xy, and 1/x > 1 > 1/y. The size of xy, x + y or y − x depends on the numbers chosen."}),
    ("If x and y are nonzero real numbers and x < y, which of the following must be true?", ("x", "y"), [(-2, 1), (1, 2), (-2, -1)] + [(x, y) for x in _ALL for y in _ALL if x < y],
     [("x − y < 0", lambda x, y: x - y < 0), ("x³ < y³", lambda x, y: x ** 3 < y ** 3), ("−y < −x", lambda x, y: -y < -x), ("x² < y²", lambda x, y: x * x < y * y), ("1/x > 1/y", lambda x, y: 1 / F(x) > 1 / F(y)), ("|x| < |y|", lambda x, y: abs(x) < abs(y)), ("xy < y²", lambda x, y: x * y < y * y), ("x/y < 1", lambda x, y: F(x) / y < 1)],
     {"": "Subtracting y from both sides, multiplying both by −1 (which reverses the sign), or cubing both keeps a true statement. Squaring, taking reciprocals, or multiplying by y does not, because x or y may be negative."}),
]


def li_which_order(rng, d):
    prompt, names, cases, claims, why = rng.choice(_ORDER_CLAIMS)
    return must_be_true(rng, prompt, names, cases, claims, why)


_RANGE_EXPRS = [("xy", lambda x, y: x * y), ("x² − y", lambda x, y: x * x - y), ("y² − x", lambda x, y: y * y - x), ("(x − y)²", lambda x, y: (x - y) ** 2), ("x² + y²", lambda x, y: x * x + y * y), ("x² − xy", lambda x, y: x * x - x * y)]


def li_extreme_value(rng, d):
    a, b, c, e = -rng.randint(2, 7), rng.randint(1, 6), -rng.randint(2, 7), rng.randint(1, 6)
    text, f = rng.choice(_RANGE_EXPRS)
    most = rng.random() < 0.65 or text in ("(x − y)²", "x² + y²", "x² − xy")
    grid = {(x, y): f(x, y) for x in range(a, b + 1) for y in range(c, e + 1)}
    val = (max if most else min)(grid.values())
    need(val != f(b, e) if most else val != f(a, c))
    at = next(p for p, v in grid.items() if v == val)
    word = "greatest" if most else "least"
    ds = [(f(x, y), f"That is the value at x = {m(x)}, y = {m(y)}; another pair gives a {'greater' if most else 'lesser'} value.") for x, y in ((b, e), (a, c), (a, e), (b, c), (0, 0))]
    return nums(rng, f"If {m(a)} ≤ x ≤ {b} and {m(c)} ≤ y ≤ {e}, what is the {word} possible value of {text}?", val, ds,
                f"Test the ends of both ranges{' and 0' if '²' in text and not most else ''}, and watch the signs: a negative number squared, or times another negative, is positive. The {word} value comes at x = {m(at[0])}, y = {m(at[1])}, where {text} = {n(val)}.", pos=False)


def li_count_pairs(rng, d):
    a, b = rng.choice([(2, 3), (3, 4), (2, 5), (3, 5), (1, 3), (1, 4), (4, 5)])
    top = rng.randint(11, 24)
    strict = rng.random() < 0.5
    ok = (lambda x, y: a * x + b * y < top) if strict else (lambda x, y: a * x + b * y <= top)
    count = lambda lo, test: sum(test(x, y) for x in range(lo, top + 1) for y in range(lo, top + 1))
    val = count(1, ok)
    other = count(1, lambda x, y: a * x + b * y <= top) if strict else count(1, lambda x, y: a * x + b * y < top)
    need(6 <= val <= 30, val != other)
    ys = [sum(ok(x, y) for x in range(1, top + 1)) for y in range(1, top) if ok(1, y)]
    lhs = f"{'' if a == 1 else a}x + {b}y"
    return nums(rng, f"How many ordered pairs (x, y) of positive integers satisfy {lhs} {'<' if strict else '≤'} {top}?", val,
                [(count(0, ok), "That counts pairs with x = 0 or y = 0, but 0 is not a positive integer."), (other, f"Pairs with {lhs} = {top} are {'not ' if strict else ''}allowed here."), (val - ys[-1], "The largest possible value of y has been left out."), (val - ys[0], "The pairs with y = 1 have been left out."), (len(ys), "That is the number of possible values of y; most of them go with several values of x."), (F(top * top, 2 * a * b), "The area of the region is not the number of integer points in it.")],
                f"Take each value of y in turn and count the possible x: " + ", ".join(f"y = {i} gives {c}" for i, c in enumerate(ys, 1)) + f". The total is {val}.", whole=True)


def li_best_mix(rng, d):
    a1, b1, a2, b2 = rng.randint(1, 4), rng.randint(1, 4), rng.randint(1, 4), rng.randint(1, 4)
    x, y = rng.randint(3, 9), rng.randint(3, 9)
    H1, H2 = a1 * x + b1 * y, a2 * x + b2 * y
    p, q = 5 * rng.randint(4, 20), 5 * rng.randint(4, 20)       # dollars for several hours of work
    need(a1 * b2 != a2 * b1, a1 > b1, b2 > a2)
    points = [(i, j) for i in range(H1 + H2) for j in range(H1 + H2) if a1 * i + b1 * j <= H1 and a2 * i + b2 * j <= H2]
    val = max(p * i + q * j for i, j in points)
    best = [(i, j) for i, j in points if p * i + q * j == val]
    need(best == [(x, y)])
    xmax, ymax = min(H1 // a1, H2 // a2), min(H1 // b1, H2 // b2)
    one, two, s1, s2, who = rng.choice([("bowl", "plate", "shaping", "glazing", "A potter"), ("bracelet", "necklace", "cutting", "stringing", "A jeweler"), ("bench", "shelf", "sawing", "sanding", "A carpenter"), ("cake", "pie", "baking", "decorating", "A baker")])
    s = lambda w: {"bench": "benches", "shelf": "shelves"}.get(w, w + "s")
    return nums(rng, f"{who} makes {s(one)} and {s(two)}. Each {one} takes {hrs(a1)} of {s1} and {hrs(a2)} of {s2}, and each {two} takes {hrs(b1)} of {s1} and {hrs(b2)} of {s2}. There are {H1} hours for {s1} and {H2} hours for {s2}. The profit is ${p} on each {one} and ${q} on each {two}. What is the greatest possible total profit?", val,
                [(p * xmax, f"That is the profit from {xmax} {s(one)} alone."), (q * ymax, f"That is the profit from {ymax} {s(two)} alone."), (p * xmax + q * ymax, f"There is not enough time to make {xmax} {s(one)} and {ymax} {s(two)} together."), (p * (x - 1) + q * y, "One more " + one + " can still be made, for a greater profit."), ((p + q) * min(x, y), f"The numbers of {s(one)} and {s(two)} do not have to be equal."), (p * (x + 1) + q * y, f"That takes one more {one} than the hours allow.")],
                f"With x {s(one)} and y {s(two)}, {a1 if a1 > 1 else ''}x + {b1 if b1 > 1 else ''}y ≤ {H1} and {a2 if a2 > 1 else ''}x + {b2 if b2 > 1 else ''}y ≤ {H2}. The greatest profit is at a corner of this region. The corners on the axes allow {xmax} {s(one)} (${p * xmax:,}) or {ymax} {s(two)} (${q * ymax:,}). The lines meet at ({x}, {y}), where the profit is {p} · {x} + {q} · {y} = ${val:,}, the greatest of the three.", fmt=usd, est=150)


def _eq(a, b, c):
    """ax + by = c"""
    lead = {1: "x", -1: "−x"}.get(a, f"{m(a)}x")
    return f"{lead} {'+' if b > 0 else '−'} {'' if abs(b) == 1 else abs(b)}y = {m(c)}"


def sys_concurrent(rng, d):
    x, y = rng.choice([-5, -4, -3, -2, 2, 3, 4, 5, 6]), rng.choice([-5, -4, -3, -2, 2, 3, 4, 5, 6])
    (a, b), (c, e) = [(rng.randint(1, 4), rng.choice([-3, -2, -1, 1, 2, 3])) for _ in range(2)]
    f, k = rng.choice([1, 2, 3, 5]), rng.choice([-4, -3, -2, 2, 3, 4, 5])
    need(a * e != b * c, abs(x) != abs(y))
    g = k * x + f * y
    return nums(rng, f"The lines {_eq(a, b, a * x + b * y)}, {_eq(c, e, c * x + e * y)}, and kx + {'' if f == 1 else f}y = {m(g)} all pass through one point. What is the value of k?", F(k),
                [(F(g - f * x, y), "The coordinates of the common point have changed places."), (F(g + f * y, x), f"Subtract {'' if f == 1 else f}y from both sides; do not add it."), (F(-k), "Check the sign when you divide by x."), (F(x), "That is the x-coordinate of the common point."), (F(y), "That is the y-coordinate of the common point."), (F(g, x), f"The term {'' if f == 1 else f}y has been left out.")],
                f"The first two equations give the common point ({m(x)}, {m(y)}). Put it in the third: {m(x)}k {sg(f * y)} = {m(g)}, so {m(x)}k = {m(k * x)} and k = {m(k)}.", pos=False)


def sys_pairs(rng, d):
    p, q, r = sorted(rng.sample(range(11, 60), 3))
    a, b, c = p + q, p + r, q + r
    thing, unit, verb = rng.choice([("dogs", "pounds", "weigh"), ("crates", "kilograms", "weigh"), ("suitcases", "pounds", "weigh"), ("pumpkins", "pounds", "weigh")])
    most = rng.random() < 0.5
    val = r if most else p
    return nums(rng, f"Three {thing} are weighed two at a time. The three pairs {verb} {a}, {b}, and {c} {unit}. How many {unit} does the {'heaviest' if most else 'lightest'} of the three weigh?", val,
                [(q, "That is the one in the middle."), (p if most else r, f"That is the {'lightest' if most else 'heaviest'} one."), (F(a + b + c, 2), "That is the weight of all three together."), (F(c if most else a, 2), f"The two in the {'heaviest' if most else 'lightest'} pair do not weigh the same."), (F(a + b + c, 6), "That is the average weight of the three."), (F(a + b + c, 3), "That is the average weight of a pair."), (c - a, "That is a difference between two pairs.")],
                f"Adding the three results counts each of the {thing} twice, so all three together weigh ({a} + {b} + {c})/2 = {p + q + r}. The {'heaviest' if most else 'lightest'} is the one missing from the {'lightest' if most else 'heaviest'} pair: {p + q + r} − {a if most else c} = {val}.")


def sys_digits(rng, d):
    t, u = rng.randint(1, 8), rng.randint(1, 9)
    need(u > t, t + u >= 6, u - t >= 2)
    val, rev, s, gap = 10 * t + u, 10 * u + t, t + u, 9 * (u - t)
    same_sum = [10 * x + (s - x) for x in range(1, 10) if 0 <= s - x <= 9 and x not in (t, u)]
    same_gap = [10 * x + (x + u - t) for x in range(1, 10) if x + u - t <= 9 and x != t]
    return nums(rng, f"The digits of a two-digit positive integer add up to {s}. Reversing the digits gives an integer that is {gap} greater than the original. What is the original integer?", val,
                [(rev, "That is the integer with its digits reversed.")] + [(v, f"Its digits add up to {s}, but reversing them changes it by {abs(v - (v % 10 * 10 + v // 10))}, not {gap}.") for v in rng.sample(same_sum, min(2, len(same_sum)))] + [(v, f"Reversing it adds {gap}, but its digits add up to {v // 10 + v % 10}.") for v in rng.sample(same_gap, min(3, len(same_gap)))],
                f"Let the digits be t and u. Then t + u = {s}, and (10u + t) − (10t + u) = 9(u − t) = {gap}, so u − t = {u - t}. Adding the equations gives 2u = {2 * u}, so u = {u}, t = {t}, and the integer is {val}.")


def sys_three_prices(rng, d):
    a, b, c = rng.choice([(2, 3, 1), (3, 2, 1), (2, 4, 1), (3, 4, 1), (4, 3, 1), (2, 3, 2)])
    x, y, z = [F(rng.randint(2, 24), 4) for _ in range(3)]
    need(len({x, y, z}) == 3)
    e1 = a * x + b * y + c * z
    e2 = (2 * a - 1) * x + (2 * b - 1) * y + (2 * c - 1) * z
    val = x + y + z
    A, B, C = rng.choice([("muffin", "coffee", "juice"), ("pen", "notebook", "folder"), ("taco", "drink", "salad"), ("ticket", "snack", "poster")])
    q = lambda k, w: f"{k} {w}{'' if k == 1 or w == 'juice' else 's'}" if w != "juice" else f"{k} juice{'' if k == 1 else 's'}"
    total = 3 * a + 3 * b + 3 * c - 3
    return nums(rng, f"At one stand, {q(a, A)}, {q(b, B)}, and {q(c, C)} cost {price(e1)} in all. At the same prices, {q(2 * a - 1, A)}, {q(2 * b - 1, B)}, and {q(2 * c - 1, C)} cost {price(e2)}. What is the total cost of 1 {A}, 1 {B}, and 1 {C}?", val,
                [(e2 - e1, "That is the cost of " + (f"{q(a - 1, A)} and {q(b - 1, B)}." if c == 1 else f"{q(a - 1, A)}, {q(b - 1, B)}, and {q(c - 1, C)}.")), (cents((e1 + e2) / total * 3), "The three prices are not equal, so an average price does not work."), (cents(e1 / 3), "Dividing the first total by 3 does not leave one of each."), (cents(e1 / 2), "Halving the first total does not leave one of each."), (val + x, f"That is the cost with one more {A}."), (val + min(y, z), "Check how many of each item are left after subtracting.")],
                f"Twice the first purchase is {q(2 * a, A)}, {q(2 * b, B)}, and {q(2 * c, C)} for {price(2 * e1)}. That is one more of each item than the second purchase, so one of each costs {price(2 * e1)} − {price(e2)} = {price(val)}. The separate prices are not needed.", fmt=price)


def wp_pump_stops(rng, d):
    a, b = rng.sample([4, 5, 6, 8, 9, 10, 12, 15], 2)
    t = rng.randint(1, 4)
    left = 1 - F(t, a) - F(t, b)
    need(left > 0)
    val = a * left
    need(val.denominator <= 5)
    tank = rng.choice(["tank", "pool", "cistern"])
    return nums(rng, f"Pump A alone fills an empty {tank} in {a} hours, and pump B alone fills it in {b} hours. Both pumps start on the empty {tank} and run together for {hrs(t)}. Then pump B stops. How many more hours does pump A need to finish filling the {tank}?", val,
                [(F(a - t), f"That ignores what pump B put in during the first {'hour' if t == 1 else hrs(t)}."), (val + t, "That is the total time pump A runs; the question asks for the time after pump B stops."), (b * left, "That is how long pump B would need to finish."), (left / (F(1, a) + F(1, b)), "That is the time both pumps together would need to finish."), (left * 10 if left * 10 == int(left * 10) else None, "Divide what is left by pump A's rate."), (a * (1 - left), f"That is how long pump A would need for the part already filled.")],
                f"In {hrs(t)} the pumps fill {n(F(t, a))} + {n(F(t, b))} = {n(1 - left)} of the {tank}, so {n(left)} is left. Pump A fills 1/{a} each hour and needs {n(left)} · {a} = {n(val)} {units(val, 'hours')}.")


def wp_current(rng, d):
    t1, t2 = rng.choice([(2, 3), (3, 4), (3, 5), (4, 5), (2, 4), (4, 6), (5, 7), (1, 2), (3, 6)])
    c = rng.choice([1, 2, 3, 4, 5])
    v = F(c * (t1 + t2), t2 - t1)
    need(v.denominator == 1, v <= 30)
    dist = (v + c) * t1
    boat = "A canoe" if v <= 5 else rng.choice(["A motorboat", "A ferry", "A barge"]) if v <= 15 else "A motorboat"
    speed = rng.random() < 0.5
    ds = [(v, "That is the speed in still water, not the distance.") if not speed else (dist, "That is the distance one way, not the speed."), (2 * dist, "That is the distance there and back."), (v + c, "That is the speed going downstream."), (v - c, "That is the speed going upstream."), (v * t1, "The current changes the speed in each direction."), (v * t2, "The current changes the speed in each direction."), (F(c * (t1 + t2)), f"One step is left: divide by {t2 - t1}."), (F(c * t2, t2 - t1), "The current helps one way and hurts the other, so it counts twice.")]
    return nums(rng, f"{boat} takes {hrs(t1)} to travel downstream from one dock to another and {hrs(t2)} to return upstream. Its speed in still water is the same both ways, and the current flows at {c} mile{'' if c == 1 else 's'} per hour. " + ("What is the speed of the boat, in miles per hour, in still water?" if speed else "How many miles apart are the two docks?"), v if speed else dist, ds,
                f"If the boat goes v miles per hour in still water, {'' if t1 == 1 else t1}(v + {c}) = {t2}(v − {c}), because both trips cover the same distance. So " + (f"{t2 - t1}v = {c * (t1 + t2)} and " if t2 - t1 > 1 else "") + f"v = {n(v)}." + ("" if speed else f" The distance is {t1} · ({n(v)} + {c}) = {n(dist)} miles."))


def wp_replace(rng, d):
    V, p, q = rng.choice([10, 12, 15, 16, 18, 20, 24, 30, 40]), rng.choice([10, 20, 25, 30, 40, 50]), rng.choice([30, 40, 50, 60, 70, 75])
    need(q > p)
    val = F(V * (q - p), 100 - p)
    need(val.denominator <= 3)
    what, place = rng.choice([("antifreeze", "radiator"), ("bleach", "vat"), ("orange juice", "punch bowl"), ("vinegar", "crock")])
    unit = rng.choice(["quarts", "liters"])
    return nums(rng, f"A {place} holds {V} {unit} of a mixture that is {p}% {what}. Some of the mixture is drained and replaced with the same amount of pure {what}, so that the {place} again holds {V} {unit}, now {q}% {what}. How many {unit} were drained?", val,
                [(F(V * (q - p), 100), f"The drained mixture takes some {what} with it, so more has to be replaced."), (F(V * (q - p), 100 - q), f"That is the amount of pure {what} to add if nothing is drained."), (F(V * q, 100), f"That is all the {what} in the final mixture."), (F(V * p, 100), f"That is the {what} in the original mixture."), (F(V * (q - p), q), f"Pure {what} is 100% {what}: compare it with the {p}% that is drained."), (V - val, "That is the amount that stays in.")],
                f"Draining x {unit} removes {p / 100:g}x of {what} and the refill adds x, a gain of {1 - p / 100:g}x. The {what} must rise from {n(V * p / 100)} to {n(V * q / 100)} {unit}, so {1 - p / 100:g}x = {n(V * (q - p) / 100)} and x = {n(val)}.")


def wp_shared_cost(rng, d):
    k, less, first = rng.randint(1, 6), rng.choice([2, 3, 4, 5, 6, 8, 10, 12]), rng.randint(4, 24)
    cost = F(less * first * (first + k), k)
    need(cost.denominator == 1, 60 <= cost <= 1200, cost % 10 == 0)
    who, what = rng.choice([("friends", "rent a cabin"), ("neighbors", "buy a snowblower"), ("students", "charter a van"), ("cousins", "buy a gift")])
    later = rng.random() < 0.4
    val = F(first + k) if later else F(first)
    return nums(rng, f"A group of {who} agreed to {what} for ${cost} and to share the cost equally. Then {k} more {'person' if k == 1 else 'people'} joined, and each share fell by ${less}. How many people " + ("were in the group after that?" if later else "were in the group at first?"), val,
                [(F(first) if later else F(first + k), f"That is the number {'at first' if later else 'after the others joined'}."), (cost / first, "That is the share, in dollars, at first."), (cost / (first + k), "That is the share, in dollars, after the others joined."), (cost / less / k if (cost / less / k).denominator == 1 else None, "The drop in the share is a difference of two quotients, not the cost divided by the drop."), (F(k * less), "That multiplies the number of new people by the drop in each share."), (val + k if later else F(first + 2 * k), f"That adds {k} {'person' if k == 1 else 'people'} twice.")],
                f"With x people at first, {cost}/x − {cost}/(x + {k}) = {less}. Multiplying by x(x + {k}) gives {n(cost * k)} = {less}x(x + {k}), so x(x + {k}) = {n(cost * k / less)} and x = {first}." + (f" After {k} more joined there were {first + k}." if later else ""), whole=True)


def _abs(a, b):
    """|ax + b|"""
    return f"|{poly([a, b])}|"


def ab_two_distances(rng, d):
    a, b = sorted(rng.sample(range(-9, 13), 2))
    k = rng.randint(b - a + 2, b - a + 14)
    need((a + b + k) % 2 == 0, a, b)
    hi, lo = (a + b + k) // 2, (a + b - k) // 2
    most = rng.random() < 0.6
    val = hi if most else lo
    return nums(rng, f"What is the {'greatest' if most else 'least'} value of x for which {_abs(1, -a)} + {_abs(1, -b)} = {k}?", val,
                [(lo if most else hi, f"That is the {'least' if most else 'greatest'} solution."), (b + k if most else a - k, "At that point one distance alone already uses up the whole sum."), (a + k if most else b - k, "Both distances count, not only one of them."), (F(k, 2) if k % 2 == 0 else None, "The sum is not split evenly around 0."), (b if most else a, "That is where one of the two terms is 0."), (-val, "Check the signs inside the absolute values.")],
                f"The left side is the distance from x to {m(a)} plus the distance from x to {m(b)}. {'Beyond ' + m(b) if most else 'Below ' + m(a)} both expressions {'are positive' if most else 'are negative'}: " + (f"(x {sg(-a)}) + (x {sg(-b)}) = {k}, so 2x = {m(k + a + b)}" if most else f"−(x {sg(-a)}) − (x {sg(-b)}) = {k}, so 2x = {m(a + b - k)}") + f" and x = {m(val)}. Between {m(a)} and {m(b)} the sum is only {b - a}.", pos=False)


def ab_extraneous(rng, d):
    b, k, c = rng.randint(1, 12), rng.choice([2, 3, 4]), rng.randint(-12, 20)
    need(c != k * b, c)
    x1, x2 = F(c - b, k - 1), F(b + c, k + 1)
    good = [x for x in (x1, x2) if k * x - c >= 0]
    need(len(good) == 1, x1 != x2)
    val, bad = good[0], x2 if good[0] == x1 else x1
    need(val.denominator <= 3, bad.denominator <= 5, val)
    return nums(rng, f"What is the sum of all real values of x for which {_abs(1, -b)} = {poly([k, -c])}?", val,
                [(x1 + x2, f"One of the two candidates, {n(bad)}, makes the right side negative, so it is not a solution."), (bad, f"At x = {n(bad)} the right side is {n(k * bad - c)}, and an absolute value is never negative."), (-val, f"At x = {n(-val)} the left side is {n(abs(-val - b))}, and the right side is {n(k * -val - c)}."), (F(c, k), "That is where the right side is 0."), (F(b), "That is where the left side is 0."), (F(b + c, k - 1), f"In x − {b} = −({poly([k, -c])}) the term {k}x moves to the left side, which makes {k + 1}x, not {cterm(k - 1, "x")}.")],
                f"x − {b} = {poly([k, -c])} gives x = {n(x1)}, and x − {b} = −({poly([k, -c])}) gives x = {n(x2)}. The right side must not be negative. At x = {n(bad)} it is {n(k * bad - c)}, so that value is rejected. The only solution is {n(val)}.", pos=False)


def ab_fahrenheit(rng, d):
    c0, t = rng.choice([-20, -15, -10, 5, 15, 20, 25, 30, 40, 60]), rng.choice([5, 10])
    f0, u = 9 * c0 // 5 + 32, 9 * t // 5
    w0 = 9 * c0 // 5
    show = lambda c, e: f"|F {sg(-c)}| ≤ {e}"
    need(c0 != 5 or t == 5)
    place = rng.choice(["A laboratory keeps a freezer", "A shipping company keeps a frozen load"] if c0 < 0 else ["A drying room is kept", "A tank of warm water is kept"] if c0 >= 30 else ["The inside of a refrigerated truck is kept"] if c0 == 5 else ["A museum keeps a storage room", "A greenhouse is kept"])
    note_mid, note_tol = f"The middle of the range is {m(c0)}°C, which is {m(f0)}°F: the 32 has to be added.", f"A difference of {t} Celsius degrees is a difference of {u} Fahrenheit degrees: the 32 does not apply to a difference."
    return ask(rng, f"{place} at a temperature of C degrees Celsius, where |C {sg(-c0)}| ≤ {t}. The Fahrenheit temperature is F = (9/5)C + 32. Which of the following inequalities describes the same range in degrees Fahrenheit?", show(f0, u),
               [(show(f0, u + 32), note_tol), (show(w0, u), note_mid), (show(w0, u + 32), note_mid + " " + note_tol)],
               f"The range in Celsius runs from {m(c0 - t)} to {m(c0 + t)}. In Fahrenheit that is {m(f0 - u)} to {m(f0 + u)}, with its middle at {m(f0)} and its ends {u} degrees away: {show(f0, u)}.", rank=False)


def ab_ring(rng, d):
    c, lo, hi = rng.randint(-6, 9), rng.randint(1, 5), rng.randint(6, 14)
    need(c)
    a = rng.choice([1, 2])
    hits = [x for x in range(-60, 61) if lo < abs(a * x - c) <= hi]
    val = len(hits)
    closed = sum(lo <= abs(a * x - c) <= hi for x in range(-60, 61))
    opened = sum(lo < abs(a * x - c) < hi for x in range(-60, 61))
    inside = sum(abs(a * x - c) <= hi for x in range(-60, 61))
    right = [x for x in hits if a * x > c]
    need(len(right) >= 2, val - len(right) >= 2)
    return nums(rng, f"How many integers x satisfy {lo} < {_abs(a, -c)} ≤ {hi}?", val,
                [(len(right), "The expression inside the absolute value can also be negative."), (closed, f"Values that make the absolute value exactly {lo} are not allowed."), (opened, f"Values that make the absolute value exactly {hi} are allowed."), (inside, f"That leaves out the condition that the absolute value is greater than {lo}."), (2 * (hi - lo) if a == 2 else None, "x must be an integer: only every second value of the expression inside works."), (hi - lo + 1, "Count both sides, and only one end of each.")],
                f"Either {lo} < {poly([a, -c])} ≤ {hi} or −{hi} ≤ {poly([a, -c])} < −{lo}. The first gives the integers {m(right[0])} to {m(right[-1])} ({len(right)} of them), and the second gives {m(hits[0])} to {m(hits[val - len(right) - 1])} ({val - len(right)}). In all there are {val}.")


def po_two_factors(rng, d):
    r, s, t = [rng.choice([-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6]) for _ in range(3)]
    need(len({r, s, t}) == 3, r + s + t, abs(r + s + t) > 1)
    c = -r * s * t
    val = -(r + s + t)
    return nums(rng, f"The polynomial x³ + ax² + bx {sg(c)}, where a and b are constants, is divisible by both (x {sg(-r)}) and (x {sg(-s)}). What is the value of a?", val,
                [(-val, "a is the opposite of the sum of the zeros."), (t, "That is the third zero."), (r * s + r * t + s * t, "That is b, the coefficient of x."), (-(r + s), "The third zero counts too."), (-(r + s - t), "The product of the zeros is the opposite of the constant term: check the sign of the third zero."), (c, "That is the constant term.")],
                f"The zeros {m(r)}, {m(s)}, and a third zero t multiply to the opposite of the constant term: {fc(r * s)}t = {m(-c)}, so t = {m(t)}. The coefficient of x² is the opposite of the sum of the zeros: a = −({m(r)} {sg(s)} {sg(t)}) = {m(val)}.", pos=False)


def po_middle_term(rng, d):
    u, v = rng.sample([2, 3, 4, 5, 6, 7, 8, 9], 2)
    N = rng.choice([4, 6, 8, 9, 10, 12, 15, 16, 18, 20, 24])
    pairs = [(p, N // p) for p in range(1, N + 1) if N % p == 0]
    values = sorted({p * v + q * u for p, q in pairs}, reverse=True)
    need(len(values) >= 3)
    most = rng.random() < 0.6
    val = values[0] if most else values[-1]
    p, q = next((p, q) for p, q in pairs if p * v + q * u == val)
    ds = [(w, f"That value of k is possible, but it is not the {'greatest' if most else 'least'}.") for w in (values[1], values[-1], values[-2])] if most else [(w, "That value of k is possible, but it is not the least.") for w in (values[-2], values[0], values[1])]
    ds += [(N + u * v, "k is a sum of two products, not the sum of the outer coefficients."), (u + v, "That is k only when p and q are both 1."), (p * u + q * v, f"p multiplies {v} and q multiplies {u}: check which terms go together.")]
    return nums(rng, f"For all values of x, (px + {u})(qx + {v}) = {N}x² + kx + {u * v}, where p and q are positive integers. What is the {'greatest' if most else 'least'} possible value of k?", val, ds,
                f"Multiplying out gives pq = {N} and k = {v}p + {u}q. The pairs (p, q) are " + ", ".join(f"({a}, {b})" for a, b in pairs) + f", which give k = {', '.join(str(a * v + b * u) for a, b in pairs)}. The {'greatest' if most else 'least'} is {val}.")


def po_sum_product(rng, d):
    s, p = rng.randint(3, 12), rng.randint(-10, 20)
    need(p, s * s > 4 * p)
    need(math.isqrt(s * s - 4 * p) ** 2 != s * s - 4 * p)
    ask_for = rng.choice(["squares", "gap", "cubes"])
    sq, gap, cu = s * s - 2 * p, s * s - 4 * p, s ** 3 - 3 * s * p
    if ask_for == "squares":
        val, text, why = sq, "x² + y²", f"(x + y)² = x² + 2xy + y², so x² + y² = {s}² − 2({m(p)}) = {sq}."
        ds = [(s * s, "The square of a sum has a middle term, 2xy."), (s * s - p, "The middle term is 2xy, not xy."), (s * s + 2 * p, "Subtract 2xy; do not add it."), (gap, "That is (x − y)²."), (2 * s, "x² + y² is not 2(x + y).")]
    elif ask_for == "gap":
        val, text, why = gap, "(x − y)²", f"(x − y)² = (x + y)² − 4xy = {s}² − 4({m(p)}) = {gap}."
        ds = [(sq, "That is x² + y²; subtract another 2xy."), (s * s, "That is (x + y)²."), (s * s + 4 * p, "Subtract 4xy; do not add it."), (s * s - p, "The two squares differ by 4xy, not xy."), (s - p, "That is x + y − xy.")]
    else:
        val, text, why = cu, "x³ + y³", f"x² + y² = {s}² − 2({m(p)}) = {sq}, and x³ + y³ = (x + y)(x² − xy + y²) = {s}({sq} {sg(-p)}) = {n(cu)}."
        ds = [(s ** 3, "The cube of a sum has middle terms, 3xy(x + y)."), (s * sq, "That is (x + y)(x² + y²), which has extra terms."), (s ** 3 - 3 * p, "The middle terms are 3xy(x + y), not 3xy."), (s ** 3 + 3 * s * p, "Subtract 3xy(x + y); do not add it."), (s ** 3 - s * p, "The middle terms are 3xy(x + y).")]
    return nums(rng, f"The real numbers x and y satisfy x + y = {s} and xy = {m(p)}. What is the value of {text}?", val, ds, why + " There is no need to find x and y, which are not integers.", pos=False)


def po_double_zero(rng, d):
    r, s = rng.sample([-4, -3, -2, -1, 1, 2, 3, 4], 2)
    a, x = rng.choice([-3, -2, 2, 3, F(1, 2)]), rng.choice([-3, -2, -1, 1, 2, 3, 5])
    need(x not in (r, s), r != -s)
    c, val = a * r * r * -s, F(a * (x - r) ** 2 * (x - s))
    need(F(c).denominator == 1, val.denominator == 1)
    return nums(rng, f"A polynomial function f of degree 3 has exactly two different zeros: {m(r)}, which is a zero of multiplicity 2, and {m(s)}. If f(0) = {m(c)}, what is the value of f({m(x)})?", val,
                [(F((x - r) ** 2 * (x - s)), f"That takes the leading coefficient to be 1; f(0) = {m(c)} makes it {n(a)}."), (F(c, s * s * -r) * (x - s) ** 2 * (x - r), f"The factor that is squared belongs to {m(r)}, not to {m(s)}."), (-val, "Check the signs of the factors."), (F(a * (x - r) * (x - s)), f"The factor (x {sg(-r)}) counts twice."), (F(c) * (x - r) ** 2 * (x - s), f"f(0) is not the leading coefficient: it is the leading coefficient times {m(r * r * -s)}.")],
                f"f(x) = a(x {sg(-r)})²(x {sg(-s)}). At x = 0 this is {m(r * r * -s)}a = {m(c)}, so a = {n(a)}. Then f({m(x)}) = {n(a)} · {(x - r) ** 2} · {bracket(x - s)} = {n(val)}.", pos=False)


def ne_solve_for(rng, d):
    a, b, c, e = rng.randint(2, 9), rng.randint(1, 9), rng.randint(1, 9), rng.randint(1, 9)
    need(a * e + b * c, a != c, math.gcd(a, b) == 1, math.gcd(c, e) == 1, c > 1)
    show = lambda s1, s2: f"x = ({'' if e == 1 else e}y {s1} {b})/({c}y {s2} {a})"
    n1 = f"Moving {'' if e == 1 else e}y to the other side of {c}xy = {a}x + {'' if e == 1 else e}y + {b} leaves {b} with a plus sign."
    n2 = f"Collecting the x-terms on one side gives {c}xy − {a}x, so {a} is subtracted."
    return ask(rng, f"If y = ({a}x + {b})/({c}x − {e}) and {c}x ≠ {e}, which of the following gives x in terms of y?", show("+", "−"),
               [(show("−", "−"), n1), (show("+", "+"), n2), (show("−", "+"), n1 + " " + n2)],
               f"Multiply by the denominator: {c}xy − {'' if e == 1 else e}y = {a}x + {b}. Put the x-terms on one side: {c}xy − {a}x = {'' if e == 1 else e}y + {b}. Factor out x: x({c}y − {a}) = {'' if e == 1 else e}y + {b}, and divide.", rank=False)


def ne_chord(rng, d):
    x1, x2 = sorted(rng.sample(range(-5, 7), 2))
    k, b, p = rng.choice([-3, -2, -1, 1, 2, 3]), rng.randint(-6, 8), rng.randint(-4, 4)
    dx = x2 - x1
    # x² + px + q = kx + b has the roots x1, x2
    p = k - (x1 + x2)
    q = b + x1 * x2
    need(b, q, p)
    val = dx * dx * (1 + k * k)
    ds = [(dx * dx * (2 + k * k), "Check the vertical distance: it is the slope of the line times the horizontal distance."), (dx * (1 + k * k), "Square the horizontal distance as well."), (dx * dx * abs(k * k - 1) or None, "In the distance formula the squares are added, not subtracted."), ((x1 + x2) ** 2 + (k * x1 + 2 * b + k * x2) ** 2, "Subtract the coordinates of the two points; do not add them."),
          (dx * dx + abs(k * dx), "Square the vertical distance as well."), (dx * dx, "That is only the horizontal distance."), (k * k * dx * dx, "That is only the vertical distance."), ((dx * (1 + abs(k))) ** 2, "The horizontal and vertical distances are the legs of a right triangle; do not add them.")]
    ds = rng.sample(ds[:5], 5) + ds[5:]
    return nums(rng, f"In the standard (x, y) coordinate plane, the graphs of y = {poly([1, p, q])} and y = {poly([k, b])} intersect at two points. What is the distance between the two points?", val, ds,
                f"Setting the expressions equal gives {poly([1, -(x1 + x2), x1 * x2])} = 0, so x = {m(x1)} and x = {m(x2)}. The points are ({m(x1)}, {m(k * x1 + b)}) and ({m(x2)}, {m(k * x2 + b)}). Their distance is √({dx}² + {abs(k * dx)}²) = √{val}{'' if root(val) == f'√{val}' else ' = ' + root(val)}.", fmt=root)


def ne_two_radicals(rng, d):
    v = rng.randint(1, 8)
    c = rng.randint(1, 5)
    u = v + c
    x = rng.randint(-5, 30)
    a, b = u * u - x, v * v - x
    need(a != b, a, b, x, abs(a) <= 40, abs(b) <= 40)
    inside = lambda k: f"√(x {sg(k)})"
    return nums(rng, f"What value of x satisfies {inside(a)} − {inside(b)} = {c}?", x,
                [(v * v, f"That is x {sg(b)}, not x."), (u * u, f"That is x {sg(a)}, not x."), (u * u - b, "The two radicands have been mixed up in the last step."), (F(c * c - a - b, 2), "Squaring a difference leaves a middle term: the square of √A − √B is not A + B."), (v, f"That is the value of {inside(b)}."), (-x, f"x {sg(b)} = {v * v} gives x = {m(x)}, not {m(-x)}."), (v * v + b, f"Subtract {m(b)} in the last step." )],
                f"Write {inside(a)} = {inside(b)} + {c} and square: x {sg(a)} = x {sg(b)} + {2 * c}{inside(b)} + {c * c}. So {2 * c}{inside(b)} = {a - b - c * c} and {inside(b)} = {v}. Then x {sg(b)} = {v * v} and x = {m(x)}, which checks: {u} − {v} = {c}.", pos=False)


def ne_reciprocal(rng, d):
    k = rng.randint(3, 9)
    form = rng.choice(["plus2", "minus2", "plus3", "plus4"])
    if form == "minus2":
        val, given, text = k * k + 2, f"x − 1/x = {k}", "x² + 1/x²"
        ds = [(k * k, "The square of a difference has a middle term, −2 · x · (1/x) = −2."), (k * k - 2, "The middle term is −2, so 2 is added to both sides."), (k * k + 1, "The middle term is −2, not −1."), (2 * k, "Squaring is not doubling."), (k * k + 4, "The middle term is −2, not −4.")]
        why = f"Square both sides: x² − 2 + 1/x² = {k * k}. So x² + 1/x² = {val}."
    elif form == "plus2":
        val, given, text = k * k - 2, f"x + 1/x = {k}", "x² + 1/x²"
        ds = [(k * k, "The square of a sum has a middle term, 2 · x · (1/x) = 2."), (k * k + 2, "The middle term is 2, so subtract 2 from both sides."), (k * k - 1, "The middle term is 2, not 1."), (2 * k, "Squaring is not doubling."), (k * k - 4, "That is (x − 1/x)².")]
        why = f"Square both sides: x² + 2 + 1/x² = {k * k}. So x² + 1/x² = {val}."
    elif form == "plus3":
        val, given, text = k ** 3 - 3 * k, f"x + 1/x = {k}", "x³ + 1/x³"
        ds = [(k ** 3, "The cube of a sum has middle terms, 3(x + 1/x)."), (k ** 3 - 3, "The middle terms are 3(x + 1/x), not 3."), (k ** 3 + 3 * k, "Subtract the middle terms; do not add them."), (k * (k * k - 2), "That is (x + 1/x)(x² + 1/x²), which has an extra x + 1/x."), (3 * k, "Those are the middle terms alone.")]
        why = f"Cube both sides: x³ + 3x + 3/x + 1/x³ = {k ** 3}. The middle terms are 3(x + 1/x) = {3 * k}, so x³ + 1/x³ = {k ** 3} − {3 * k} = {val}."
    else:
        need(k <= 6)
        s = k * k - 2
        val, given, text = s * s - 2, f"x + 1/x = {k}", "x⁴ + 1/x⁴"
        ds = [(k ** 4, "Each squaring produces a middle term, 2."), (k ** 4 - 2, "The middle term has to be taken off at each of the two squarings."), (s * s, "The second squaring has a middle term too."), (s * s + 2, "Subtract the middle term, 2; do not add it."), (2 * s, "Squaring is not doubling."), (s, "That is x² + 1/x².")]
        why = f"Square twice. First x² + 1/x² = {k * k} − 2 = {s}; then x⁴ + 1/x⁴ = {s * s} − 2 = {val}."
    return nums(rng, f"If x is a nonzero real number and {given}, what is the value of {text}?", val, ds, why)


# --------------------------------------------------------------------------- #
# Functions
# --------------------------------------------------------------------------- #
def fn_piecewise(rng, d):
    cut, a, b, c = rng.randint(-1, 4), rng.randint(1, 9), rng.randint(2, 4), rng.randint(3, 15)
    s = rng.choice([1, -1])
    low, high = (lambda x: x * x - a), (lambda x: s * b * x + c)
    f = lambda x: low(x) if x < cut else high(x)
    t = rng.randint(-5, 8)
    y = f(t)
    need((t < cut) != (y < cut), y)
    val = f(y)
    first, second = (low, high) if t < cut else (high, low)
    hi_text = f"{poly([s * b, c])}" if s > 0 else f"{c} − {b}x"
    return nums(rng, f"The function f is defined by f(x) = x² − {a} for x < {m(cut)} and f(x) = {hi_text} for x ≥ {m(cut)}. What is the value of f(f({m(t)}))?", val,
                [(first(first(t)), f"f({m(t)}) = {m(y)} falls in the other part of the domain, so the other rule applies the second time."), (y, f"That is f({m(t)}); apply f once more."), (first(second(t)), f"The rules are used in the wrong order: {m(t)} belongs to the {'first' if t < cut else 'second'} part of the domain."), (second(second(t)) if abs(second(second(t))) <= 150 else None, f"{m(t)} belongs to the {'first' if t < cut else 'second'} part of the domain."), (y * y, "f(f(x)) means to apply f twice, not to square f(x)."), (2 * y, "f(f(x)) means to apply f twice, not to double f(x).")],
                f"{m(t)} {'<' if t < cut else '≥'} {m(cut)}, so f({m(t)}) = {m(y)}. {m(y)} {'<' if y < cut else '≥'} {m(cut)}, so the {'first' if y < cut else 'second'} rule applies now: f({m(y)}) = {m(val)}.", pos=False)


def fn_inner_input(rng, d):
    a, b, c, t = rng.choice([2, 3, 4]), rng.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5]), rng.choice([-4, -3, -2, -1, 1, 2, 3, 4, 5]), rng.choice([-4, -3, -2, 2, 3, 4, 5])
    big = a * t + b
    f = lambda x: x * x + c * x
    val = f(t)
    need(big not in (0, 1, t), val)
    return nums(rng, f"If f({poly([a, b])}) = {poly([1, c, 0])} for all real values of x, what is the value of f({m(big)})?", val,
                [(f(big), f"{m(big)} is the value of {poly([a, b])}, not of x."), (f(a * big + b) if abs(f(a * big + b)) <= 250 else None, f"Solve {poly([a, b])} = {m(big)}; do not put {m(big)} in for x on both sides."), (t, "That is the value of x to use; now evaluate the right side."), (t * t - c * t, "Check the sign of the second term."), (a * f(t) + b, f"The expression {poly([a, b])} is the input of f, not something to apply to the output."), (f(F(big, a)) if F(big, a).denominator == 1 else None, f"Solving {poly([a, b])} = {m(big)} takes two steps.")],
                f"Find the x that makes the input {m(big)}: {poly([a, b])} = {m(big)} gives x = {m(t)}. Then f({m(big)}) = ({m(t)})² {sg(c) if abs(c) > 1 else sg(c)[:2]}({m(t)}) = {m(val)}.", pos=False)


def fn_table_inverse(rng, d):
    xs = [1, 2, 3, 4, 5, 6]
    f, g = dict(zip(xs, rng.sample(xs, 6))), dict(zip(xs, rng.sample(xs, 6)))
    inv = lambda h: {v: k for k, v in h.items()}
    a = rng.choice(xs)
    form = rng.choice(["f⁻¹(g(a))", "g(f⁻¹(a))", "f(g⁻¹(a))"])
    fi, gi = inv(f), inv(g)
    val, why = {"f⁻¹(g(a))": (fi[g[a]], f"g({a}) = {g[a]}. f⁻¹({g[a]}) is the input at which f equals {g[a]}, which is {fi[g[a]]}."),
                "g(f⁻¹(a))": (g[fi[a]], f"f⁻¹({a}) is the input at which f equals {a}, which is {fi[a]}. Then g({fi[a]}) = {g[fi[a]]}."),
                "f(g⁻¹(a))": (f[gi[a]], f"g⁻¹({a}) is the input at which g equals {a}, which is {gi[a]}. Then f({gi[a]}) = {f[gi[a]]}.")}[form]
    ds = {"f⁻¹(g(a))": [(f[g[a]], "That is f(g(" + str(a) + ")): for the inverse, read the f column from output to input."), (gi[f[a]], "The roles of f and g are exchanged."), (g[a], "That is only g(" + str(a) + ")."), (g[fi[a]], "The two functions are applied in the wrong order."), (fi[a], f"That is f⁻¹({a}).")],
          "g(f⁻¹(a))": [(g[f[a]], "That is g(f(" + str(a) + ")): for the inverse, read the f column from output to input."), (fi[g[a]], "The two functions are applied in the wrong order."), (fi[a], f"That is only f⁻¹({a})."), (f[gi[a]], "The roles of f and g are exchanged."), (gi[fi[a]], "Only f is inverted, not g.")],
          "f(g⁻¹(a))": [(f[g[a]], "That is f(g(" + str(a) + ")): for the inverse, read the g column from output to input."), (gi[f[a]], "The two functions are applied in the wrong order."), (gi[a], f"That is only g⁻¹({a})."), (g[fi[a]], "The roles of f and g are exchanged."), (fi[gi[a]], "Only g is inverted, not f.")]}[form]
    return nums(rng, f"The table gives all the values of the functions f and g, each of which has an inverse. What is the value of {form.replace('a', str(a))}?", val, ds, why,
                stim=table("Values of f and g", ["x", "f(x)", "g(x)"], [[x, f[x], g[x]] for x in xs]))


def fn_domain_count(rng, d):
    N, k = rng.choice([16, 20, 25, 30, 36, 40, 49, 55, 64, 70, 81, 90, 100]), rng.randint(1, 5)
    r = math.isqrt(N)
    need(k < r)
    square = r * r == N
    val = 2 * r + 1 - 2
    return nums(rng, f"The function f is defined by f(x) = √({N} − x²)/(x² − {k * k}). How many integers are in the domain of f?", val,
                [(2 * r + 1, f"The denominator is 0 at x = {k} and at x = −{k}, so both must be left out."), (2 * r, f"x = −{k} makes the denominator 0 as well as x = {k}."), (val - 2 if square else val + 2, f"√0 is defined, so x = {r} and x = −{r} are allowed." if square else f"√{N} is less than {r + 1}, so {r + 1} is not in the domain."), (r - 1, "Negative integers and 0 belong to the domain too."), (r, "Negative integers and 0 belong to the domain too."), (2 * r - 2, "0 is in the domain: the denominator is not 0 there.")],
                f"The square root needs x² ≤ {N}, which allows the integers from −{r} to {r}, {2 * r + 1} in all. The denominator is 0 at x = {k} and x = −{k}, so 2 are removed: {val}.")


def fn_range_transform(rng, d):
    lo, hi = rng.randint(-6, 0), rng.randint(2, 8)
    a, b, c = rng.choice([2, 3]), rng.choice([-4, -3, -2, 1, 2, 3, 4]), rng.choice([-7, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 7])
    need(lo != -hi)
    show = lambda p, q: f"{m(min(p, q))} ≤ y ≤ {m(max(p, q))}"
    g = lambda y: -a * y + c
    wrong = [(show(a * lo + c, a * hi + c), "The minus sign reflects the graph, so the greatest value of f gives the least value of g."), (show(g(lo) - c, g(hi) - c), f"The graph is also shifted {'up' if c > 0 else 'down'} by {abs(c)}."), (show(-a * lo - c, -a * hi - c), f"The shift is by {m(c)}, not by {m(-c)}."),
             (show(g(lo) + a * b, g(hi) + a * b), f"The change from x to x {sg(b)} moves the graph sideways and does not change the range."), (show(-lo + c, -hi + c), f"The outputs are also multiplied by {a}."), (show(lo, hi), "A change to the outputs changes the range.")]
    return texts(rng, f"The domain of the function f is all real numbers, and its range is {show(lo, hi)}. What is the range of the function g defined by g(x) = −{a}f(x {sg(b)}) {sg(c)}?", show(g(lo), g(hi)), wrong,
                 f"Replacing x by x {sg(b)} moves the graph sideways and leaves the range alone. Multiplying by −{a} turns {m(lo)} into {m(-a * lo)} and {m(hi)} into {m(-a * hi)}, and the shift gives {m(g(lo))} and {m(g(hi))}. In order: {show(g(lo), g(hi))}.")


def fn_graph_composition(rng, d):
    xs = [-4, -2, 0, 2, 4]
    ys = [rng.choice(range(-4, 5, 2) if even else range(-3, 4, 2)) for even in [rng.random() < 0.6] for _ in xs]
    need(all(a != b for a, b in zip(ys, ys[1:])), len(set(ys)) >= 3)

    def f(x):
        i = min((x + 4) // 2, 3)
        return ys[i] + (ys[i + 1] - ys[i]) // 2 * (x - xs[i])
    stim = fig.stimulus(fig.graph("The graph of y = f(x)", "x", "y", (-5, 5, 1), (-5, 5, 1), lines=[fig.line("f", list(zip(xs, ys)))]))
    if rng.random() < 0.5:
        a = rng.randint(-4, 4)
        val = f(f(a))
        need(f(a) != a, val != f(a))
        ds = [(f(a), f"That is f({m(a)}); apply f once more."), (f(a) ** 2, "f(f(x)) means to apply f twice, not to square f(x)."), (f(-f(a)), f"f({m(a)}) is {m(f(a))}: check its sign."), (2 * f(a), "f(f(x)) means to apply f twice, not to double f(x)."), (a, f"That is the input, not the output."), (-val, "Check the sign of the last reading.")]
        return nums(rng, f"The complete graph of the function f is shown. What is the value of f(f({m(a)}))?", val, ds, f"The graph passes through ({m(a)}, {m(f(a))}), so f({m(a)}) = {m(f(a))}. It also passes through ({m(f(a))}, {m(val)}), so f({m(f(a))}) = {m(val)}.", stim=stim, pos=False)
    k, h, c = rng.choice([-3, -2, 2, 3]), rng.choice([-3, -2, -1, 1, 2, 3]), rng.choice([-5, -4, -3, -1, 1, 2, 4, 5])
    x = rng.randint(-4, 4)
    need(-4 <= x + h <= 4, x)
    val = k * f(x + h) + c
    ds = [(k * f(x - h) + c if -4 <= x - h <= 4 else None, f"The input of f is {m(x)} {sg(h)} = {m(x + h)}."), (k * f(x) + c, f"The input of f is {m(x + h)}, not {m(x)}."), (k * (f(x + h) + c), f"Multiply by {m(k)} first; the {sg(c)} is outside."), (f(x + h), f"That is f({m(x + h)}) alone."), (k * f(x + h) - c, "Check the sign of the last term."), (k * (f(x) + h) + c, "The shift belongs inside f, with x.")]
    return nums(rng, f"The complete graph of the function f is shown. If g(x) = {m(k)}f(x {sg(h)}) {sg(c)}, what is the value of g({m(x)})?", val, ds, f"g({m(x)}) = {m(k)}f({m(x + h)}) {sg(c)}. On the graph f({m(x + h)}) = {m(f(x + h))}, so g({m(x)}) = {m(k)}({m(f(x + h))}) {sg(c)} = {m(val)}.", stim=stim, pos=False)


def qu_best_price(rng, d):
    p0, k, up = rng.choice([6, 8, 10, 12, 15, 20, 24, 30]), rng.choice([2, 3, 4, 5, 6, 10]), rng.randint(2, 9)
    n0 = k * (p0 + 2 * up)
    price, sold = p0 + up, n0 - k * up
    best = price * sold
    what, who = rng.choice([("tickets", "A theater"), ("lunches", "A food truck"), ("lamps", "A workshop"), ("tours", "A guide company")])
    lead = f"{who} sells {n0} {what} a week at ${p0} each. For every $1 increase in the price, it sells {k} fewer {what} a week."
    why = f"After x increases the revenue is ({p0} + x)({n0} − {k}x). This is 0 at x = −{p0} and x = {n0 // k}, and its greatest value is halfway between, at x = {up}. The price is then ${price}, and the revenue is {price} · {sold} = ${best:,}."
    if rng.random() < 0.5:
        return nums(rng, f"{lead} What price gives the greatest weekly revenue?", price,
                    [(up, "That is the increase, not the price."), (F(n0, k), "At that increase nothing is sold."), (F(n0, 2 * k), "Halfway between 0 and the last zero is not the vertex: the other zero is negative."), (p0 + 2 * up, "At that increase the revenue is back to what it was at the start."), (p0 + F(n0, 2 * k), "The vertex is halfway between the two zeros of the revenue, and one of them is negative."), (price - 1, "One more increase still raises the revenue.")], why, fmt=usd)
    return nums(rng, f"{lead} What is the greatest weekly revenue it can earn?", best,
                [(p0 * n0, "That is the revenue before any increase."), (price * n0, f"At ${price} it sells fewer than {n0}."), (p0 * sold, f"The {sold} {what} are sold at the new price."), (up * sold, "Use the new price, not the increase."), (best - k, "Try the price $1 closer to the vertex."), ((price + up) * (sold - k * up) if sold > k * up else None, "The increases have been counted twice.")], why, fmt=usd)


def qu_symmetry(rng, d):
    h, w, a, k = rng.randint(-2, 6), rng.randint(1, 4), rng.choice([1, 2, 3, F(1, 2)]), rng.randint(-9, 5)
    x = h + rng.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
    f = lambda t: a * (t - h) ** 2 + k
    need(abs(x - h) != w, F(f(x)).denominator == 1, F(f(h + w)).denominator == 1, k)
    y = f(h + w)
    val = f(x)
    return nums(rng, f"The quadratic function f has a least value of {m(k)}. If f({m(h - w)}) = f({m(h + w)}) = {m(y)}, what is the value of f({m(x)})?", F(val),
                [(F((x - h) ** 2 + k), f"The coefficient of the square is not 1: use f({m(h + w)}) = {m(y)} to find it."), (F(a * (x - h) ** 2), f"The least value, {m(k)}, has to be added."), (F(a * x * x + k), f"The vertex is at x = {m(h)}, not at x = 0."), (F(y + (y - k)), "f is not linear: the values do not rise in equal steps."), (F(a * abs(x - h) + k), f"The distance from x = {m(h)} has to be squared."), (F(a * (x - h) ** 2 - k), "Check the sign of the least value.")],
                f"Equal values lie at equal distances from the axis of symmetry, so the vertex is at x = {m(h)}, and f(x) = a{factor(-h)}² {sg(k)}. From f({m(h + w)}) = {m(y)}, " + ("" if w == 1 else f"{w * w}a = {m(F(y - k))} and ") + f"a = {n(a)}. Then f({m(x)}) = {n(a)} · {(x - h) ** 2} {sg(k)} = {n(val)}.", pos=False)


def qu_discriminant_range(rng, d):
    s, a = rng.randint(2, 9), rng.choice([1, 1, 4, 9])
    r = math.isqrt(a)
    bound = 2 * r * s
    real = rng.random() < 0.5
    wrong_bound = rng.choice([b for b in (a * s * s, 4 * a * s * s, r * s) if b != bound])
    out, inn = (lambda b: f"k < −{b} or k > {b}"), (lambda b: f"−{b} < k < {b}")
    note_b = f"k² is compared with {4 * a * s * s}, so k is compared with its square root, {bound}."
    note_s = f"There are {'two real solutions when k² is greater than' if real else 'no real solutions when k² is less than'} {4 * a * s * s}."
    lead = "x²" if a == 1 else f"{a}x²"
    right, other = (out, inn) if real else (inn, out)
    return ask(rng, f"For which values of k does the equation {lead} + kx + {s * s} = 0 have {'two different real solutions' if real else 'no real solutions'}?", right(bound),
               [(right(wrong_bound), note_b), (other(bound), note_s), (other(wrong_bound), note_b + " " + note_s)],
               f"The discriminant is k² − 4 · {a} · {s * s} = k² − {4 * a * s * s}. It must be {'positive' if real else 'negative'}, so k² {'>' if real else '<'} {4 * a * s * s}, which means {right(bound)}.", rank=False)


def qu_root_ratio(rng, d):
    r, k = rng.randint(2, 7), rng.choice([2, 3, 4, 5])
    b, c = r * (k + 1), k * r * r
    word = {2: "twice", 3: "3 times", 4: "4 times", 5: "5 times"}[k]
    if rng.random() < 0.5:
        return nums(rng, f"One solution of the equation x² − {b}x + c = 0 is {word} the other solution. What is the value of c?", c,
                    [(r * r, "That is the square of the smaller solution."), (k * r, "That is the greater solution."), (F(b * b, 4), "That would make the two solutions equal."), (k * r * r * k, "That is the square of the greater solution."), (F(b * b * k, 1), "The solutions add up to the coefficient; neither one is equal to it."), (b, "That is the sum of the solutions, not their product.")],
                    f"If the solutions are r and {k}r, their sum is {k + 1}r = {b}, so r = {r}. Their product is c = {r} · {k * r} = {c}.")
    return nums(rng, f"One solution of the equation x² − bx + {c} = 0 is {word} the other solution, and b is positive. What is the value of b?", b,
                [(k * r, "That is the greater solution."), (r, "That is the smaller solution."), (2 * k * r, "The two solutions are not equal."), (F(c, k), f"r² = {c}/{k}; take the square root."), ((k - 1) * r if k > 2 else None, "That is the difference of the solutions."), (c, "That is the product of the solutions.")],
                f"If the solutions are r and {k}r, their product is {k}r² = {c}, so r² = {r * r} and r = {r}. Their sum is b = {r} + {k * r} = {b}.")


def ep_catch_up(rng, d):
    h1, h2 = sorted(rng.sample([2, 3, 4, 5, 6, 8, 9, 10, 12], 2))
    j = rng.randint(1, 4)
    val = F(j * h1 * h2, h2 - h1)
    need(val.denominator == 1, val <= 72)
    start = rng.choice([50, 100, 150, 200, 300, 500])
    return nums(rng, f"Culture A starts with {start} cells and doubles every {h1} hours. Culture B starts with {start * 2 ** j:,} cells and doubles every {h2} hours. After how many hours will the two cultures have the same number of cells?", val,
                [(F(j * h1), f"By then culture A has reached {start * 2 ** j:,}, but culture B has grown too."), (F(j * h1 * h2, h2 + h1), "Subtract the two rates of doubling; do not add them."), (F(j * (h2 - h1)), "That multiplies the difference of the doubling times by the number of doublings."), (F(h1 * h2, h2 - h1), f"Culture B starts {2 ** j} times as large, which is {j} doublings, not 1."), (F(math.lcm(h1, h2)), "That is a common multiple of the doubling times, not the time when the numbers are equal."), (F(2 ** j * h1 * h2, h2 - h1) if j > 1 else None, f"A factor of {2 ** j} is {j} doublings, not {2 ** j}."), (F(j * h2), "That is the time for culture B alone to double that often.")],
                f"Set {start} · 2^(t/{h1}) = {start * 2 ** j:,} · 2^(t/{h2}). Since {start * 2 ** j:,} = {start} · 2{sup(j) if j > 1 else ''}, the exponents satisfy t/{h1} = {j} + t/{h2}. Then t({h2} − {h1})/{h1 * h2} = {j} and t = {n(val)}.")


def ep_rescale(rng, d):
    p, y, start = rng.choice([6, 8, 12, 15, 18, 20, 24, 35, 40]), rng.choice([2, 3, 4, 5, 6, 10]), rng.choice([250, 400, 800, 1200, 1500, 2400, 5000])
    grow = rng.random() < 0.6
    b = f"{1 + p / 100:.2f}" if grow else f"{1 - p / 100:.2f}"
    b = b.rstrip("0")
    S = f"{start:,}" if start >= 10000 else str(start)
    what = rng.choice(["The population of a town", "The number of trees in an orchard", "The value of a painting, in dollars,"]) if grow else rng.choice(["The number of bats in a cave", "The value of a tractor, in dollars,", "The population of a village"])
    if what.startswith(("The population of a town", "The value")):
        start = rng.choice([2400, 3600, 4800, 5000, 7500, 8000])
        S = str(start)
    month = rng.random() < 0.6
    per = 12 * y if month else y
    unit, var = ("months", "m") if month else ("decades", "d")
    right = f"{S}({b})^({var}/{per})" if month else f"{S}({b})^({'' if 10 % y == 0 and 10 // y == 1 else n(F(10, y))}{var})"
    if month:
        wrong = [(f"{S}({b})^({var}/{y})", f"The {'growth' if grow else 'decrease'} takes {y} years, which is {per} months."), (f"{S}({b})^({per}{var})", f"The exponent counts periods of {per} months, so divide by {per}."), (f"{S}(1 {'+' if grow else '−'} {p / 100:g}/{per})^{var}", f"Dividing {p}% by {per} gives a slightly different factor after {per} months."), (f"{S}({b})^({y}{var}/12)", f"{var}/12 is the number of years; divide that by {y}."), (f"{S}({p / 100:g})^({var}/{per})", f"The factor is {'1 plus' if grow else '1 minus'} the rate.")]
        why = f"Every {y} years, or {per} months, the amount is multiplied by {b}. In m months there are m/{per} such periods, so the amount is {right}."
    else:
        need(y in (2, 5), grow or F(10, y) * p < 100)
        wrong = [(f"{S}({b})^({var}/{y})", f"A decade is 10 years, not 1."), (f"{S}({b})^({n(F(y, 10))}{var})", f"One decade holds {n(F(10, y))} periods of {y} years, so multiply by {n(F(10, y))}."), (f"{S}({b})^({10 * y}{var})", f"The exponent counts periods of {y} years: 10 ÷ {y}, not 10 · {y}."), (f"{S}(1 {'+' if grow else '−'} {n(F(10, y))} · {p / 100:g})^{var}", "Percent changes multiply from one period to the next; they do not add."), (f"{S}({p / 100:g})^({n(F(10, y))}{var})", f"The factor is {'1 plus' if grow else '1 minus'} the rate.")]
        why = f"Every {y} years the amount is multiplied by {b}. In d decades there are 10d years, or {n(F(10, y))}d such periods, so the amount is {right}."
    return texts(rng, f"{what} is now {start:,} and {'increases' if grow else 'decreases'} by {p}% every {y} years. Which expression gives this amount {var} {unit} from now?", right, wrong, why)


def ep_two_points(rng, d):
    a, b = rng.choice([1, 2, 3, 4, 5, 6, 8, F(1, 2), F(3, 2)]), rng.choice([2, 3, F(1, 2), F(3, 2), F(2, 3)])
    p, gap, r = rng.randint(1, 3), rng.choice([2, 3]), rng.randint(0, 7)
    q = p + gap
    f = lambda x: F(a) * F(b) ** x
    need(r not in (p, q), f(p).denominator == 1 or f(q).denominator == 1, all(f(x).denominator <= 9 and f(x).numerator <= 2000 for x in (p, q, r)))
    lin = f(p) + (f(q) - f(p)) / gap * (r - p)
    return nums(rng, f"The function f is defined by f(x) = a · b^x, where a and b are positive constants. If f({p}) = {n(f(p))} and f({q}) = {n(f(q))}, what is the value of f({r})?", f(r),
                [(lin, "That assumes a constant difference; an exponential function has a constant ratio."), (f(r) * b if b > 1 else f(r) / b, f"Count the steps from {p} to {r} again: one factor too {'many' if b > 1 else 'few'}."), (f(r) / b if b > 1 else f(r) * b, f"Count the steps from {p} to {r} again: one factor too {'few' if b > 1 else 'many'}."), (F(b) ** r, "The constant a has been left out."), (f(p) * (f(q) / f(p)) * (r - p) if r > p else None, "The ratio is raised to a power, not multiplied by the number of steps."), (F(a), "That is a, the value at x = 0.") if r else (F(b), "That is b, the ratio.")],
                f"From x = {p} to x = {q} the value is multiplied by b{sup(gap)} = {n(f(q))}/{n(f(p))} = {n(F(b) ** gap)}, so b = {n(b)}. From x = {p} to x = {r} there {'is' if abs(r - p) == 1 else 'are'} {abs(r - p)} step{'' if abs(r - p) == 1 else 's'} {'up' if r > p else 'down'}: f({r}) = {n(f(p))} {'·' if r > p else '÷'} {n(F(b) ** abs(r - p))} = {n(f(r))}.")


def ep_half_life(rng, d):
    j, k, half = rng.randint(2, 5), rng.randint(3, 8), rng.choice([3, 4, 5, 6, 8, 12, 14])
    need(k > j)
    T = j * half
    unit = rng.choice(["days", "hours", "years"])
    if rng.random() < 0.5:
        return nums(rng, f"A radioactive sample decays exponentially. After {T} {unit}, 1/{2 ** j} of the original amount remains. How many more {unit} must pass until 1/{2 ** k} of the original amount remains?", (k - j) * half,
                    [(k * half, f"That is the time from the start; {T} {unit} have already passed."), (F(T * (2 ** (k - j) - 1)), f"1/{2 ** k} is 1/{2 ** (k - j)} of 1/{2 ** j}, but it does not take {2 ** (k - j)} times as long: every halving takes the same time."), (half, "That is one half-life."), (T, f"From 1/{2 ** j} to 1/{2 ** k} takes {k - j} half-li{'fe' if k - j == 1 else 'ves'}, and {T} {unit} are {j}."), (F(T, k - j), f"First divide {T} by {j} to find one half-life.")],
                    f"1/{2 ** j} = (1/2){sup(j)}, so {T} {unit} are {j} half-lives of {half} {unit}. From 1/{2 ** j} to 1/{2 ** k} takes {k} − {j} = {k - j} more: {k - j} · {half} = {(k - j) * half}.")
    amount = 2 ** k * rng.choice([1, 2, 3, 5])
    need(amount <= 1600)
    end = amount // 2 ** k
    return nums(rng, f"A radioactive sample decays exponentially. It has a mass of {amount} grams now and will have a mass of {amount // 2 ** j} grams {T} {unit} from now. What will its mass be, in grams, {k * half} {unit} from now?", end,
                [(F(amount // 2 ** j * T, k * half), "The mass is not inversely proportional to the time."), (F(amount, 2 ** (k - 1)), f"There are {k} half-lives in {k * half} {unit}, not {k - 1}."), (F(amount, 2 ** (k + 1)), f"There are {k} half-lives in {k * half} {unit}, not {k + 1}."), (F(amount, k), f"Each half-life divides the mass by 2; dividing once by {k} is not the same."), (F(amount // 2 ** j, 2 ** k), f"Count the {k} half-lives from now, not from {T} {unit} from now."), (F(amount // 2 ** j, 2), f"That is the mass one half-life after {T} {unit}.") ],
                f"{amount} ÷ {amount // 2 ** j} = {2 ** j} = 2{sup(j)}, so {T} {unit} are {j} half-lives of {half} {unit}. In {k * half} {unit} there are {k}: {amount} ÷ 2{sup(k)} = {end}.")


def sq_sum_formula(rng, d):
    a, b, k = rng.randint(1, 5), rng.choice([-4, -3, -2, -1, 1, 2, 3, 4, 5, 6]), rng.randint(6, 20)
    S = lambda i: a * i * i + b * i
    val = S(k) - S(k - 1)
    need(a + b > 0)
    return nums(rng, f"For every positive integer n, the sum of the first n terms of a sequence is {joined(cterm(a, 'n²'), cterm(b, 'n'))}. What is the {ordinal(k)} term of the sequence?", val,
                [(S(k), f"That is the sum of the first {k} terms, not the {ordinal(k)} term."), (2 * a * k + b, f"The {ordinal(k)} term is the sum of {k} terms minus the sum of {k - 1} terms."), (S(k + 1) - S(k), f"That is the {ordinal(k + 1)} term."), (F(S(k), k), "That is the average of the terms."), (S(1) * k, f"The terms are not all equal to the first one, {S(1)}."), (S(k - 1) - S(k - 2), f"That is the {ordinal(k - 1)} term.")],
                f"The {ordinal(k)} term is the sum of the first {k} terms minus the sum of the first {k - 1}: {S(k):,} − {S(k - 1):,} = {val}.")


def sq_make_geometric(rng, d):
    p = rng.randint(1, 12)
    x = rng.choice([v for v in range(1, p * p + 1) if p * p % v == 0 and v <= 60])
    q = 2 * p + p * p // x
    ratio = F(x + p, x)
    need(ratio.denominator <= 4)
    which = rng.random() < 0.5
    fourth = F(x + q) * ratio
    val = F(x) if not which else fourth
    ds = [(F(q - 2 * p), "Check the equation: the x² terms cancel, and a number is left on the other side."), (ratio, "That is the common ratio."), (F(p * p, q), "Squaring x + " + str(p) + f" also gives the term {2 * p}x."), (F(p * p, q + 2 * p), f"Subtract {2 * p}x from {q}x; do not add it."), (F(x + p), "That is the second term."), (F(x + q), "That is the third term.")]
    if which:
        ds = [(F(x + q + q - p), "That adds the last difference again; a geometric sequence multiplies by a constant ratio."), (F(x + q), "That is the third term."), (F(x), "That is the first term."), (fourth * ratio, "That is the fifth term."), (F(x + q + p), "The terms of a geometric sequence are not equally spaced."), (F((x + q) * 2) if ratio != 2 else None, "Find the ratio from the terms; it is not 2.")]
    return nums(rng, f"The first three terms of a geometric sequence are x, x + {p}, and x + {q}, in that order. What is the {'fourth term of the sequence' if which else 'value of x'}?", val, ds,
                f"The ratios must be equal: (x + {p})/x = (x + {q})/(x + {p}). So (x + {p})² = x(x + {q}), which gives {2 * p}x + {p * p} = {q}x and x = {x}. The terms are {x}, {x + p}, and {x + q}, with ratio {n(ratio)}" + (f", so the fourth term is {x + q} · {n(ratio)} = {n(fourth)}." if which else "."))


def sq_bounce(rng, d):
    r = rng.choice([F(1, 2), F(2, 3), F(3, 4), F(3, 5), F(4, 5), F(2, 5), F(1, 3)])
    h = r.denominator * rng.choice([2, 3, 4, 5, 6, 8, 10])
    val = h * (1 + r) / (1 - r)
    need(val.denominator == 1)
    unit = rng.choice(["feet", "meters"]) if h <= 20 else "feet"
    return nums(rng, f"A ball is dropped from a height of {h} {unit}. After each bounce it rises to {n(r)} of the height from which it last fell. In the limit, as the number of bounces grows without end, what is the total distance, in {unit}, that the ball travels?", val,
                [(h / (1 - r), "That counts only the falls; after the first fall the ball also travels each height going up."), (2 * h / (1 - r), "The first height is traveled only once, going down."), (h * r / (1 - r), "That counts only the trips up."), (F(h) + 2 * h * r, "That stops after the first bounce."), (h * (1 + r), "That stops at the top of the first bounce."), (2 * h * r / (1 - r), f"The first fall of {h} {unit} is missing.")],
                f"The falls add up to {h}/(1 − {n(r)}) = {n(h / (1 - r))} {unit}. The rises are the same heights without the first one: {n(h / (1 - r))} − {h} = {n(h / (1 - r) - h)}. The total is {n(val)}.")


def sq_cycle(rng, d):
    k = rng.randint(50, 200)
    if rng.random() < 0.5:
        a = rng.choice([F(2), F(3), F(4), F(5), F(-1), F(-2), F(-3), F(1, 3), F(2, 3), F(3, 2), F(1, 4)])
        seq = [a]
        for _ in range(4):
            seq.append(1 / (1 - seq[-1]))
        cyc = seq[:3]
        val = cyc[(k - 1) % 3]
        ds = [(v, f"That is the value at positions with the same remainder as {i + 1} on division by 3; {k} leaves {k % 3}.") for i, v in enumerate(cyc) if v != val] + [(-val, f"The value of 1 − aₙ is {n(1 / val)}, so its reciprocal has the opposite sign."), (1 - val, "The rule takes the reciprocal of the difference."), (1 / (1 + a) if a != -1 else None, "The rule subtracts the term from 1.")]
        return nums(rng, f"A sequence is defined by a₁ = {n(a)} and aₙ₊₁ = 1/(1 − aₙ) for every positive integer n. What is the value of the {ordinal(k)} term?", val, ds,
                    f"The first terms are {n(cyc[0])}, {n(cyc[1])}, {n(cyc[2])}, {n(cyc[0])}, so the sequence repeats every 3 terms. {k} = 3 · {(k - 1) // 3} + {(k - 1) % 3 + 1}, so the {ordinal(k)} term equals term {(k - 1) % 3 + 1}, which is {n(val)}.", pos=False)
    a, b = rng.randint(2, 9), rng.randint(2, 12)
    need(a != b)
    seq = [a, b]
    while len(seq) < 200:
        seq.append(seq[-1] - seq[-2])
    val = seq[k - 1]
    need(val)
    ds = [(v, f"That is term {i + 1} of the cycle; {k} leaves a remainder of {k % 6} on division by 6.") for i, v in enumerate(seq[:6]) if v != val]
    rng.shuffle(ds)
    return nums(rng, f"In a sequence, the first term is {a}, the second term is {b}, and every later term is the term before it minus the term before that. What is the {ordinal(k)} term?", val, ds,
                f"The terms are {', '.join(n(v) for v in seq[:6])}, and then {seq[6]} and {seq[7]} again: the sequence repeats every 6 terms. {k} = 6 · {(k - 1) // 6} + {(k - 1) % 6 + 1}, so the {ordinal(k)} term equals term {(k - 1) % 6 + 1}, which is {n(val)}.", pos=False)


def lg_in_terms(rng, d):
    (x, y), (p, q) = rng.choice([(2, 3), (2, 5), (3, 5), (2, 7), (3, 7)]), rng.choice([("m", "n"), ("p", "q"), ("u", "v")])
    i, j = rng.randint(1, 4), rng.choice([-3, -2, 1, 2, 3])
    need(i != abs(j), x ** i * y ** abs(j) <= 700)
    N = n(F(x) ** i * F(y) ** j)
    lin = lambda s, t: f"{'' if s == 1 else s}{p} {'+' if t > 0 else '−'} {'' if abs(t) == 1 else abs(t)}{q}"
    pw = lambda v, s: v if s == 1 else f"{v}{sup(s)}"
    right = lin(i, j)
    mul = (pw(p, i) + pw(q, j)) if j > 0 else f"{pw(p, i)}/{pw(q, -j)}"
    wrong = [(lin(i, -j), f"The logarithm of a {'product is a sum' if j > 0 else 'quotient is a difference'}."), (lin(abs(j), i if j > 0 else -i), f"The exponents have changed places: {x if i > 1 else ''}{'' if i == 1 else sup(i)} goes with {p}." if i > 1 else f"The exponents have changed places: {y}{sup(abs(j))} goes with {q}."),
             (mul, f"The logarithm of a {'product' if j > 0 else 'quotient'} is a {'sum' if j > 0 else 'difference'}, and exponents become factors."), (f"{pw(p, i)} {'+' if j > 0 else '−'} {pw(q, abs(j))}", "An exponent inside a logarithm becomes a factor, not an exponent."), (f"{i * abs(j) if i * abs(j) > 1 else ''}{p}{q}", "The two logarithms are added, not multiplied." if j > 0 else "The two logarithms are subtracted, not multiplied.")]
    shown = f"{x}{sup(i) if i > 1 else ''} · {y}{sup(j) if j > 1 else ''}" if j > 0 else f"{x}{sup(i) if i > 1 else ''}/{y}{sup(-j) if j < -1 else ''}"
    return texts(rng, f"If log_b({x}) = {p} and log_b({y}) = {q}, which of the following equals log_b({N})?", right, wrong, f"{N} = {shown}. So log_b({N}) = {i if i > 1 else ''}{' · ' if i > 1 else ''}log_b({x}) {'+' if j > 0 else '−'} {abs(j) if abs(j) > 1 else ''}{' · ' if abs(j) > 1 else ''}log_b({y}) = {right}.")


def lg_extraneous(rng, d):
    b, k = rng.choice([(2, 3), (2, 4), (2, 5), (2, 6), (3, 3), (3, 4), (6, 2), (10, 2), (12, 2), (5, 2), (4, 3), (6, 3)])
    big = b ** k
    y = rng.choice([v for v in range(1, big) if big % v == 0 and v * v < big])
    x = big // y
    a, log = x - y, f"log{sub(b)}"
    return nums(rng, f"What value of x satisfies {log}(x) + {log}(x − {a}) = {k}?", x,
                [(y, f"The other solution of the quadratic equation is −{y}, and neither {y} nor −{y} keeps x − {a} positive."), (F(big + a, 2), "A sum of logarithms is the logarithm of a product, not of a sum."), (big + a, f"That solves {log}(x − {a}) = {k} alone."), (big, f"That solves {log}(x) = {k} alone."), (F(k * b + a, 2), f"{log} of a number is {k} when the number is {b}{sup(k)}, not {b} · {k}."), (a, f"At x = {a} the second logarithm is not defined.")],
                f"The sum is {log}(x(x − {a})) = {k}, so x² − {a}x = {b}{sup(k)} = {big}. This factors as (x − {x})(x + {y}) = 0. A logarithm needs a positive input, so x = {x}.")


def lg_two_bases(rng, d):
    p, q = rng.sample([2, 3, 4, 5, 6, 8, 10, 12], 2)
    minus = q > p and rng.random() < 0.5
    val = F(p * q, q - p) if minus else F(p * q, p + q)
    inner = "a/b" if minus else "ab"
    return nums(rng, f"The numbers a, b, and x are positive, and none of them is 1. If log_a(x) = {p} and log_b(x) = {q}, what is the value of log_({inner})(x)?", val,
                [(F(p + q) if not minus else F(q - p), f"The logarithms themselves cannot be {'subtracted' if minus else 'added'}: the bases are what is {'divided' if minus else 'multiplied'}."), (1 / val, "That is log_x(" + inner + "), the reciprocal."), (F(p * q), f"Divide this by {q - p if minus else p + q}."), (F(p, q), "That is log_a(b)."), (F(p + q, 2), "Averaging the logarithms does not work."), (F(p * q, p + q) if minus else (F(p * q, q - p) if q > p else None), "That is the logarithm to the base " + ("ab" if minus else "a/b") + ".")],
                f"Since x = a{sup(p)} = b{sup(q)}, a = x^(1/{p}) and b = x^(1/{q}). So {inner} = x^(1/{p} {'−' if minus else '+'} 1/{q}) = x^({n(1 / val)}), and x is {inner} to the power {n(val)}.")


def lg_scale(rng, d):
    if rng.random() < 0.6:
        hi, lo = rng.choice([(90, 60), (75, 55), (110, 70), (85, 65), (100, 70), (95, 55), (80, 60), (72, 52), (105, 75), (120, 70), (68, 38), (94, 54)])
        k = (hi - lo) // 10
        return nums(rng, f"The loudness L of a sound, in decibels, is L = 10 log(I/c), where I is the intensity of the sound, c is a constant, and the logarithm has base 10. The loudness of one sound is {hi} decibels, and that of a second sound is {lo} decibels. The intensity of the first sound is how many times the intensity of the second?", 10 ** k,
                    [(hi - lo, "That is the difference in decibels; the intensities differ by a power of 10."), (F(hi, lo), "The loudnesses are logarithms, so their ratio is not the ratio of the intensities."), (k, f"That is the exponent: the factor is 10{sup(k) if k > 1 else ''}."), (10 * k, f"The factor is 10 to the power {k}, not 10 times {k}."), (10 ** (k + 1), f"Divide the {hi - lo} decibels by 10 before using the difference as an exponent."), (10 ** (k - 1) if k > 1 else None, "The exponent is one too small.")],
                    f"The difference, {hi} − {lo}, is 10 log(I₁/I₂), so log(I₁/I₂) = {k} and I₁/I₂ = 10{sup(k)} = {n(10 ** k)}. The constant c cancels.")
    k, c = rng.choice([(2, 3), (3, 2), (2, 5), (3, 4), (2, 4), (4, 2), (3, 5)])
    first = rng.randint(20, 60)
    return nums(rng, f"On a certain scale, a signal of strength S has a rating of R = {c} log(S), where the logarithm has base 10. One signal has a rating of {first}. What is the rating of a signal {10 ** k:,} times as strong?", first + c * k,
                [(first + k, f"The logarithm rises by {k}, and it is multiplied by {c}."), (first * k, "Multiplying the strength adds to the logarithm."), (first * c * k, "Multiplying the strength adds to the logarithm."), (first + 10 ** k, f"The logarithm of {10 ** k:,} is {k}."), (first + c, f"The logarithm of {10 ** k:,} is {k}, not 1."), (first + c * 10 * k, f"The logarithm of {10 ** k:,} is {k}.")],
                f"{c} log({10 ** k:,}S) = {c} log({10 ** k:,}) + {c} log(S) = {c} · {k} + {first} = {first + c * k}.")


# --------------------------------------------------------------------------- #
# Geometry
# --------------------------------------------------------------------------- #
CONE = "(Note: The volume of a cone with radius r and height h is (1/3)πr²h.)"
SPHERE = "(Note: The volume of a sphere with radius r is (4/3)πr³.)"


def av_cone_water(rng, d):
    r, h = rng.choice([(3, 6), (4, 8), (5, 10), (6, 9), (4, 12), (6, 12), (8, 12), (9, 12), (6, 18), (10, 15), (6, 8)])
    depth = rng.randint(2, h - 1)
    s = F(r * depth, h)
    val = s * s * depth / 3
    full = F(r * r * h, 3)
    need(s.denominator == 1, val.denominator == 1)
    unit = rng.choice(["feet", "meters"])
    return nums(rng, f"A tank in the shape of a cone stands with its point down. The top of the tank is a circle with a radius of {r} {unit}, and the tank is {h} {unit} deep. Water in the tank is {depth} {unit} deep at the center. What is the volume of the water, in cubic {unit}? {CONE}", val,
                [(F(r * r * depth, 3), f"The surface of the water is a smaller circle: its radius is {n(s)}, not {r}."), (full * depth / h, "The volume does not fall in proportion to the depth, because the radius falls too."), (3 * val, "That is the volume of a cylinder: take one third."), (full, "That is the volume of the full tank."), (full - val, "That is the volume of the empty part."), (s * depth / 3, "The radius has to be squared.")],
                f"By similar triangles the radius of the water's surface is {r} · {depth}/{h} = {n(s)}. The volume is (1/3)π({n(s)})²({depth}) = {pi(val)}.", fmt=pi, est=130)


def av_similar_solids(rng, d):
    a, b = rng.choice([(2, 3), (3, 4), (2, 5), (3, 5), (4, 5), (1, 2), (1, 3), (5, 6)])
    k, j = rng.randint(2, 6), rng.randint(1, 5)
    s1, s2, v1, v2 = k * a * a, k * b * b, j * a ** 3, j * b ** 3
    what = rng.choice(["cans", "statues", "boxes", "candles", "bottles"])
    up = rng.random() < 0.5
    given, val, r = (v1, v2, F(b, a)) if up else (v2, v1, F(a, b))
    need(v1 >= 8)
    return nums(rng, f"Two {what} are similar solids. Their surface areas are {s1} square inches and {s2} square inches. The volume of the {'smaller' if up else 'larger'} one is {given} cubic inches. What is the volume, in cubic inches, of the {'larger' if up else 'smaller'} one?", val,
                [(given * r * r, "That is the ratio of the surface areas; volumes go with the cube of the ratio of the lengths."), (given * r, "That is the ratio of the lengths; volumes go with its cube."), (given * r ** 4, "The surface areas have the square of the ratio of the lengths, so take a square root before cubing."), (F(given + s2 - s1) if up else F(given - s2 + s1), "Similar solids have proportional measurements; the differences are not equal."), (given * r ** 6, f"{s2}/{s1} is the square of the ratio of the lengths: take its square root before cubing.")],
                f"The surface areas have the ratio {s1}:{s2} = {a * a}:{b * b}, so the lengths have the ratio {a}:{b} and the volumes {a ** 3}:{b ** 3}. The volume is {given} · {n(r ** 3)} = {val}.")


def av_walkway(rng, d):
    L, W, x = rng.randint(8, 30), rng.randint(6, 24), rng.randint(1, 5)
    need(L > W)
    area = (L + 2 * x) * (W + 2 * x) - L * W
    unit = rng.choice(["feet", "meters"])
    place = rng.choice(["garden", "pool", "lawn"])
    alone = F(area, L + W)
    return nums(rng, f"A rectangular {place} is {L} {unit} long and {W} {unit} wide. A path of the same width on all four sides surrounds it. The area of the path alone is {area} square {unit}. How wide is the path, in {unit}?", x,
                [(2 * x, "The path adds its width at both ends of each side, so this is twice the width."), (F(area, 2 * (L + W)), "The four corners of the path have to be counted too."), (alone, "The path runs along two lengths and two widths, and it has corners."), (F(x, 2), "The width is added at both ends of each side, which has been allowed for already."), (x + 1, f"A path that wide would have an area of {(L + 2 * x + 2) * (W + 2 * x + 2) - L * W}."), (x + 2, f"A path that wide would have an area of {(L + 2 * x + 4) * (W + 2 * x + 4) - L * W}.")],
                f"With a path of width x the outer rectangle is {L} + 2x by {W} + 2x. So ({L} + 2x)({W} + 2x) − {L * W} = {area}, which gives 4x² + {2 * (L + W)}x = {area}, or 2x² + {L + W}x − {area // 2} = 0. The positive solution is x = {x}.", est=130)


def av_inside(rng, d):
    r = rng.choice([2, 3, 4, 5, 6, 9])
    form = rng.choice(["sphere", "cylinder"])
    if form == "sphere":
        need(r % 3 == 0 or r == 2)
        val = F(2 * r ** 3, 3)
        return nums(rng, f"A ball with a radius of {r} inches just fits in a closed cylinder: it touches the top, the bottom, and the side all the way around. What is the volume, in cubic inches, of the space in the cylinder that the ball does not fill? {SPHERE}", val,
                    [(F(4 * r ** 3, 3), "That is the volume of the ball."), (F(2 * r ** 3), "That is the volume of the whole cylinder."), (F(r ** 3, 3), "The height of the cylinder is the diameter of the ball, not its radius."), (F(10 * r ** 3, 3), "Subtract the volume of the ball; do not add it."), (F(8 * r ** 3, 3), "The height of the cylinder is the diameter of the ball, not twice its diameter.")],
                    f"The cylinder has radius {r} and height {2 * r}, so its volume is π · {r}² · {2 * r} = {2 * r ** 3}π. The ball takes (4/3)π · {r}³ = {pi(F(4 * r ** 3, 3))}. The rest is {pi(val)}.", fmt=pi)
    s = 2 * r
    right = f"{s ** 3} − {2 * r ** 3}π"
    return texts(rng, f"The largest possible cylinder is cut from a wooden cube with edges {s} inches long. The bases of the cylinder lie in two opposite faces of the cube. What is the volume, in cubic inches, of the wood that is cut away?", right,
                 [(f"{s ** 3} − {r ** 3}π", f"The height of the cylinder is the whole edge, {s}, not {r}."), (f"{2 * r ** 3}π", "That is the volume of the cylinder that is left."), (f"{s ** 3} − {2 * s * r}π", "That subtracts the area of the cylinder's side, not its volume."),
                  (f"{s ** 3} − {r * r}π", "That subtracts the area of the cylinder's base, not its volume."), (f"{s ** 3} − {pi(F(2 * r ** 3, 3))}", "The factor 1/3 belongs to a cone, not to a cylinder."), (f"{s ** 3} − {pi(F(4 * r ** 3, 3))}", "That takes out a ball, not a cylinder.")],
                 f"The cube has a volume of {s}³ = {s ** 3}. The cylinder has radius {r} and height {s}, so its volume is π · {r}² · {s} = {2 * r ** 3}π. The difference is {right}.")


def av_faces(rng, d):
    x, y, z = sorted(rng.sample(range(2, 13), 3))
    a, b, c = x * y, x * z, y * z
    vol = x * y * z
    edge = rng.random() < 0.4
    val = z if edge else vol
    ds = ([(y, "That is the length of the middle edge."), (x, "That is the length of the shortest edge."), (F(c, 2) if c % 2 == 0 else None, "The other edge of that face need not be 2."), (F(a + b + c, x + y + z) if (a + b + c) % (x + y + z) == 0 else None, "Areas and lengths do not divide this way."), (c - b if c - b != z else None, "Two areas have to be multiplied or divided, not subtracted."), (b - a, "Two areas have to be multiplied or divided, not subtracted.")] if edge else
          [(vol * vol, "The product of the three areas is the square of the volume."), (a + b + c, "That adds three of the faces."), (2 * (a + b + c), "That is the surface area."), (F(vol * vol, 2), "Take the square root of the product of the areas, not half of it."), (F(vol * vol, 3), "Take the square root of the product of the areas, not a third of it."), (F(a * b, 1), "The product of two of the areas uses one of the edges twice.")])
    areas = rng.sample([a, b, c], 3)
    return nums(rng, f"Three faces of a rectangular box that meet at one corner have areas of {areas[0]}, {areas[1]}, and {areas[2]} square centimeters. " + ("What is the length, in centimeters, of the longest edge of the box?" if edge else "What is the volume of the box, in cubic centimeters?"), val, ds,
                f"If the edges are p, q, and r, the areas are pq, pr, and qr, and their product is (pqr)². So the volume is √({a} · {b} · {c}) = {vol}." + (f" The longest edge is the volume divided by the smallest face: {vol}/{a} = {z}." if edge else f" (The edges are {x}, {y}, and {z}.)"), est=130)


def ci_three_tangent(rng, d):
    r = sorted(rng.sample(range(2, 15), 3))
    a, b, c = r[0] + r[1], r[0] + r[2], r[1] + r[2]
    area = rng.random() < 0.5
    s = a + b + c
    f = (lambda v: F(v) * v) if area else F
    ds = [(f(r[1]), "That belongs to the middle circle."), (f(r[0]), "That belongs to the smallest circle."), (f(F(c, 2)) if c % 2 == 0 else None, f"The two radii that add up to {c} are not equal."), (f(F(s, 2)), "Half the sum of the distances is all three radii together."), (f(F(s, 6)) if s % 6 == 0 else None, "The three radii are not equal."), (f(c), "That distance is two radii together."), (f(b), "That distance is two radii together."), (F(2 * r[2]) if area else None, "That is the circumference of the circle, not its area.")]
    return nums(rng, f"Each of three circles is tangent to the other two, and no circle lies inside another. The distances between their centers are {a}, {b}, and {c} inches. What is the {'area, in square inches,' if area else 'radius, in inches,'} of the largest circle?", f(r[2]), ds,
                f"The distance between the centers of two tangent circles is the sum of their radii. Adding the three distances counts each radius twice, so the radii add up to {s}/2 = {s // 2}. The largest is {s // 2} − {a} = {r[2]}" + (f", and its area is π · {r[2]}² = {r[2] ** 2}π." if area else "."), fmt=pi if area else n)


_SAME_HYP = {25: [(7, 24), (15, 20)], 50: [(14, 48), (30, 40)], 65: [(16, 63), (25, 60), (33, 56), (39, 52)], 85: [(13, 84), (36, 77), (40, 75), (51, 68)]}


def ci_parallel_chords(rng, d):
    R = rng.choice([25, 50, 65, 85])
    p, q = rng.sample([v for pair in _SAME_HYP[R] for v in (pair, pair[::-1])], 2)
    need(p[0] != q[0], p[1] != q[1], p[0] != q[1])
    (d1, h1), (d2, h2) = p, q
    need(h1 > h2)
    same = rng.random() < 0.4
    gap = abs(d2 - d1) if same else d1 + d2
    c1, c2 = 2 * h1, 2 * h2
    return nums(rng, f"Two parallel chords of a circle are on {'the same side' if same else 'opposite sides'} of the center and are {gap} units apart. The longer chord is {c1} units long and lies {d1} units from the center. What is the length of the shorter chord?", c2,
                [(h2, "That is half the chord: the perpendicular from the center bisects it."), (2 * d2, "That is twice its distance from the center."), (R, "That is the radius of the circle."), (2 * R, "That is the diameter, the longest chord of all."), (c1 - gap, "Chords do not shorten by the distance between them."), (d2, "That is its distance from the center."), (2 * gap, f"The shorter chord is {d2} units from the center, not {gap}.")],
                f"Half the longer chord, its distance from the center, and the radius form a right triangle: r = √({h1}² + {d1}²) = {R}. The shorter chord is {gap} {'+' if same else '−'} {d1} = {d2} units from the center, so half of it is √({R}² − {d2}²) = {h2} and its length is {c2}.", est=140)


def ci_cone(rng, d):
    R, deg = rng.choice([(6, 120), (6, 240), (9, 120), (9, 240), (12, 120), (12, 240), (8, 180), (10, 180), (12, 180), (10, 216), (15, 216), (20, 216), (10, 288), (15, 288), (8, 90), (12, 90), (12, 270), (8, 270), (16, 90)])
    r = F(R * deg, 360)
    need(r.denominator == 1)
    r = int(r)
    h2 = R * R - r * r
    return nums(rng, f"A sector with a central angle of {deg}° is cut from a paper circle with a radius of {R} inches. The two straight edges of the sector are joined, without overlap, to form a cone. What is the height of the cone, in inches?", h2,
                [(R * R, "That is the slant height of the cone, not its height."), (r * r, "That is the radius of the cone's base."), (R * R + r * r, f"The slant height, {R}, is the hypotenuse, so subtract the squares."), (R * R - F((R - r) ** 2) if (R - r) != r else None, f"The part of the circle that is kept has a {deg}° angle, not {360 - deg}°."), ((R - r) ** 2, "That is the difference of the slant height and the radius of the base."), (F(h2, 4) if h2 % 4 == 0 else None, "That is half the height.")],
                f"The arc of the sector, {deg}/360 of 2π · {R}, becomes the circumference of the base, so the base has radius {deg}/360 · {R} = {r}. The slant height is {R}. The height is √({R}² − {r}²) = √{h2}{'' if root(h2) == f'√{h2}' else ' = ' + root(h2)}.", fmt=root, est=140)


def ci_leftover(rng, d):
    if rng.random() < 0.5:
        k = rng.randint(2, 10)
        r2 = k * k
        side2 = 2 * r2                          # an inscribed square has side² = 2r²
        right = f"{r2}π − {side2}"
        return texts(rng, f"A square with an area of {side2} square units is inscribed in a circle. What is the area, in square units, of the region inside the circle and outside the square?", right,
                     [(f"{side2}π − {side2}", "The radius is half the diagonal of the square, not its side."), (f"{2 * side2}π − {side2}", "The diagonal of the square is the diameter of the circle, not its radius."), (f"{r2}π − {r2}", f"The area of the square is {side2}; {r2} is the square of the radius."), (f"{r2}π", "That is the area of the whole circle."),
                      (f"{side2}π", f"That is a circle with the side of the square as its radius, and the square has not been subtracted.")],
                     f"The diagonal of the square is the diameter of the circle. The side squared is {side2}, so the diagonal squared is {2 * side2}, and the radius squared is a quarter of that, {r2}. The region has area {right}.")
    r = 2 * rng.randint(1, 6)
    tri = F(6 * r * r, 4)
    r3 = lambda k: f"{fc(k)}√3"
    right = f"{r * r}π − {tri}√3"
    return texts(rng, f"A regular hexagon with sides {r} units long is inscribed in a circle. What is the area, in square units, of the region inside the circle and outside the hexagon?", right,
                 [(f"{r * r}π − {r3(F(r * r, 4))}", "The hexagon is made of six equilateral triangles, not one."), (f"{r * r}π − {r3(F(3 * r * r, 4))}", "The hexagon is made of six equilateral triangles, not three."), (f"{4 * r * r}π − {tri}√3", f"The radius is {r}; {2 * r} is the diameter."), (f"{r * r}π − {3 * r * r}", f"The height of each equilateral triangle is {r3(F(r, 2))}, not {r}."), (f"{r * r}π", "That is the area of the whole circle.")],
                 f"The hexagon splits into six equilateral triangles whose sides are {r}, the radius of the circle. Each has area ½ · {r} · {r3(F(r, 2))} = {r3(F(r * r, 4))}, and six of them have {tri}√3. The circle has area {r * r}π. The difference is {right}.")


def ci_arc_triangle(rng, d):
    p = sorted(rng.sample(range(1, 11), 3))
    s = sum(p)
    need(360 % s == 0, s >= 6)
    k = 360 // s
    most = rng.random() < 0.6
    want, name = (p[2], "largest") if most else (p[0], "smallest")
    val = F(want * k, 2)
    need(val.denominator == 1, p[2] * k < 360)
    return nums(rng, f"Points A, B, and C divide a circle into three arcs whose lengths are in the ratio {p[0]}:{p[1]}:{p[2]}. What is the measure, in degrees, of the {name} angle of triangle ABC?", val,
                [(F(want * k), "That is the measure of the arc; an inscribed angle is half of its arc."), (F(p[1] * k, 2), "That is the angle in the middle."), (F(p[0] * k, 2) if most else F(p[2] * k, 2), f"That is the {'smallest' if most else 'largest'} angle."), (180 - val, "That is the sum of the other two angles."), (F(k * want, 4), "An inscribed angle is half of its arc, not a quarter."), (F(k), f"That is the measure of one of the {s} equal parts of the circle.")],
                f"The arcs measure {p[0] * k}°, {p[1] * k}°, and {p[2] * k}°, because {s} equal parts make 360°. Each angle of the triangle is inscribed and is half of the arc across from it. The {name} is half of {want * k}°, or {n(val)}°.", cap=179)


def rt_unknown_sides(rng, d):
    x, y, z = rng.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (9, 40, 41), (6, 8, 10), (9, 12, 15), (12, 16, 20), (12, 35, 37), (10, 24, 26), (15, 20, 25)])
    if rng.random() < 0.5 and y - x < 12:
        first, leg, hyp = x, y, z
    else:
        first, leg, hyp = y, x, z
    a, b = leg - first, hyp - first
    other = -2 * (a - b) - first                    # the second solution of the equation
    need(a, abs(a) <= 20, other <= 0 or other + a <= 0)
    which = rng.choice(["area", "perimeter"])
    val = F(x * y, 2) if which == "area" else F(x + y + z)
    ds = ([(F(x * y), "The area of a right triangle is half the product of its legs."), (F(first * z, 2), "Use the two legs, not a leg and the hypotenuse."), (F(leg * z, 2), "Use the two legs, not a leg and the hypotenuse."), (F(x + y + z), "That is the perimeter."), (F(z * z, 2), "Use the two legs, not the hypotenuse twice.")] if which == "area" else
          [(F(x + y), "That leaves out the hypotenuse."), (F(x * y, 2), "That is the area."), (F(first), "That is the value of x."), (F(z), "That is the hypotenuse alone."), (F(x + y + 2 * z), "The hypotenuse has been counted twice."), (F(2 * (x + y)), "That is the perimeter of a rectangle with those legs.")])
    return nums(rng, f"The legs of a right triangle are x and x {sg(a)} units long, and its hypotenuse is x {sg(b)} units long. What is the {which} of the triangle, in {'square ' if which == 'area' else ''}units?", val, ds,
                f"x² + (x {sg(a)})² = (x {sg(b)})² simplifies to {poly([1, 2 * (a - b), a * a - b * b])} = 0, so x = {first} or x = {m(other)}. " + (f"With x = {m(other)} the leg x {sg(a)} would not be positive, so x = {first}" if other > 0 else f"A length is positive, so x = {first}") + f". The sides are {first}, {leg}, and {hyp}, so the {which} is {n(val)}.", est=130)


def rt_altitude_special(rng, d):
    h = rng.choice([3, 6, 9, 12, 15, 18])
    form = rng.choice(["45-30", "45-60", "30-60"])
    # AD = h; the two acute base angles
    parts = {45: (h, 0), 30: (0, h), 60: (0, h // 3)}         # BD as whole + √3 part
    b, c = (int(v) for v in form.split("-"))
    side = {45: f"{h}√2", 30: f"{2 * h}", 60: f"{2 * h // 3}√3"}
    whole, rad = parts[b][0] + parts[c][0], parts[b][1] + parts[c][1]
    show = lambda w, r: (f"{w} + " if w else "") + f"{'' if r == 1 else r}√3"
    right = show(whole, rad)
    if form == "30-60":
        wrong = [(f"{2 * h + 2 * h // 3}√3", "Those are the two slanted sides, not the parts of BC."), (show(0, h), "That is BD alone."), (show(h, h // 3), f"In triangle ABD the leg next to the 30° angle is √3 times {h}."), (f"{2 * h}√3", "The two parts of BC are not equal."), (show(h, h), f"In triangle ACD the leg next to the 60° angle is {h}/√3."), (f"{2 * h}", "The parts of BC are not equal to the altitude.")]
    else:
        swap = {30: h // 3, 60: h}[c]
        wrong = [(show(h, swap), f"The leg next to the {c}° angle is {'√3 times' if c == 30 else ''} {h}{'/√3' if c == 60 else ''}: the ratios for 30° and 60° have changed places.".replace("  ", " ")), (show(h, 2 * rad), f"That uses the hypotenuse AC of triangle ACD, not the leg." if c == 60 else f"Only one part of BC contains √3, and it is {h}√3."), (f"{h}√2 + {'' if rad == 1 else rad}√3", "BD is a leg of the 45° triangle and equals the altitude; AB is the side with √2."), (show(2 * h, rad), "BD equals the altitude, not twice the altitude."), (f"{2 * h}", "The two parts of BC are not equal."), (show(0, h + rad), "Only one of the two parts of BC contains √3.")]
    return texts(rng, f"In triangle ABC, the measure of angle B is {b}° and the measure of angle C is {c}°. The altitude from A meets side BC at D, and AB is {side[b]} units long. How long is side BC, in units?", right, wrong,
                 f"In right triangle ABD, AB = {side[b]} and angle B = {b}°, so AD = {h} and BD = {h if b == 45 else str(h) + '√3'}. In right triangle ACD, angle C = {c}°, so CD = {show(*parts[c])}. BC = BD + CD = {right}.", est=130)


def rt_ladder(rng, d):
    L = rng.choice([25, 50, 65, 85])
    pairs = sorted(v for pair in _SAME_HYP[L] for v in (pair, pair[::-1]) if v[0] < v[1] or L == 25 or v[0] <= 60)
    (a, h), (b, k) = sorted(rng.sample(pairs, 2))
    need(h - k >= 2, b - a >= 2, k >= 20 or L == 25, h - k != b - a)
    scale = 1 if L <= 25 else 10
    unit = "foot" if scale == 1 else "meter"
    f = lambda v: F(v, scale)
    show = lambda v: n(float(v)) if scale > 1 else n(v)
    val = f(b - a)
    plural = {"foot": "feet", "meter": "meters"}[unit]
    return nums(rng, f"A {show(f(L))}-{unit} ladder leans against a vertical wall with its base {show(f(a))} {plural} from the wall. The top of the ladder then slides {show(f(h - k))} {plural} down the wall. How many {plural} does the base slide away from the wall?", val,
                [(f(h - k), "The base and the top do not slide the same distance."), (f(b), "That is the new distance from the wall; subtract the old one."), (f(k), "That is the new height of the top."), (f(h), "That is the old height of the top."), (f(L - k), "The ladder and the new height are the hypotenuse and a leg: use the squares of the lengths."), (f(abs(h - b)), "Subtract the two distances from the wall, not a distance from a height.")],
                f"At first the top is √({show(f(L))}² − {show(f(a))}²) = {show(f(h))} {plural} up. After sliding it is {show(f(k))} up, so the base is √({show(f(L))}² − {show(f(k))}²) = {show(f(b))} {plural} from the wall. It has moved {show(f(b))} − {show(f(a))} = {show(val)}.", fmt=lambda v: show(v), est=130)


def rt_altitude_parts(rng, d):
    p, q = rng.choice([(4, 9), (9, 16), (1, 4), (2, 8), (3, 12), (4, 16), (5, 20), (8, 18), (1, 9), (2, 18), (4, 25), (9, 25), (6, 24), (3, 27)])
    h = math.isqrt(p * q)
    p1, q1 = rng.sample([p, q], 2)
    val = F((p + q) * h, 2)
    if rng.random() < 0.55:
        return nums(rng, f"In a right triangle, the altitude to the hypotenuse divides the hypotenuse into segments that are {p1} and {counted(q1, 'units')} long. What is the area of the triangle, in square units?", val,
                    [(F((p + q) * h), "The area of a triangle is half of base times height."), (F(p * q, 2), "The segments are not the legs of the triangle."), (F((p + q) * F(p + q, 2), 2), "The altitude is the square root of the product of the segments, not their average."), (F(p * q * (p + q), 2), f"The altitude is √({p} · {q}), not {p} · {q}."), (F(h * q, 2), "That is the area of only one of the two parts."), (F(h * p, 2), "That is the area of only one of the two parts.")],
                    f"The altitude forms two triangles similar to each other, so {p}/h = h/{q} and h = √({p * q}) = {h}. The hypotenuse is {p} + {q} = {p + q}. The area is ½ · {p + q} · {h} = {n(val)}.", est=130)
    long = rng.random() < 0.5
    v2 = (q if long else p) * (p + q)
    return nums(rng, f"In a right triangle, the altitude to the hypotenuse divides the hypotenuse into segments that are {p1} and {counted(q1, 'units')} long. How long is the {'longer' if long else 'shorter'} leg of the triangle, in units?", v2,
                [(p * q, "That is the altitude."), ((p if long else q) * (p + q), f"That is the {'shorter' if long else 'longer'} leg."), ((p + q) ** 2, "That is the hypotenuse."), (abs((q if long else p) ** 2 - p * q) or None, "The segment and the altitude are the legs of a small right triangle, so add their squares."), (q * q + p * p, "The two segments lie on one line; they are not the legs of a right triangle."), ((q if long else p) ** 2, "That is only the segment next to this leg.")],
                f"The altitude squared is {p} · {q} = {p * q}. The {'longer' if long else 'shorter'} leg is the hypotenuse of a small right triangle whose legs are the altitude and the segment {q if long else p}: √({p * q} + {(q if long else p) ** 2}) = √{v2}{'' if root(v2) == f'√{v2}' else ' = ' + root(v2)}.", fmt=root, est=130)


def tr_two_elevations(rng, d):
    a, b = rng.randint(18, 40), rng.randint(46, 70)
    need(a + b != 90)                           # tan a · tan b = 1 would make two options equal, as would tan 45°
    dist = rng.choice([40, 50, 60, 80, 90, 100, 120, 150, 200])
    ta, tb, closer = math.tan(math.radians(a)), math.tan(math.radians(b)), rng.random() < 0.5
    height = dist * ta * tb / (tb - ta if closer else tb + ta)
    fits = [w for w, low, high in (("a flagpole", 20, 80), ("a lighthouse", 40, 200), ("a tower", 40, 500), ("a wind turbine", 150, 500), ("a cliff", 40, 500)) if low <= height <= high and (closer or w != "a cliff")]
    need(fits)
    what = rng.choice(fits)
    A, B = f"tan {a}°", f"tan {b}°"
    if closer:
        right = f"({dist} · {A} · {B})/({B} − {A})"
        wrong = [(f"({dist} · {A} · {B})/({B} + {A})", f"The distances from the two points to the base differ by {dist}; they do not add up to {dist}."), (f"{dist}/({B} − {A})", "The distance to the base is the height divided by the tangent, not times it."), (f"{dist} · ({B} − {A})", "The distance to the base is the height divided by the tangent."), (f"({dist} · ({B} − {A}))/({A} · {B})", "The fraction is upside down."), (f"({dist} · {A})/({B} − {A})", "That is the distance from the nearer point to the base, not the height."), (f"({dist} · {B})/({B} − {A})", "That is the distance from the farther point to the base, not the height.")]
        return texts(rng, f"From a point on level ground, the angle of elevation to the top of {what} is {a}°. From a point {dist} feet closer to its base, the angle is {b}°. Which expression gives the height, in feet?", right, wrong,
                     f"If the height is h, the distances to the base are h/{A} and h/{B}, and they differ by {dist}: h/{A} − h/{B} = {dist}. Combining the fractions gives h({B} − {A})/({A} · {B}) = {dist}, so h = {right}.", est=140)
    right = f"({dist} · {A} · {B})/({A} + {B})"
    wrong = [(f"({dist} · {A} · {B})/({B} − {A})", f"The points are on opposite sides, so the two distances to the base add up to {dist}."), (f"{dist}/({A} + {B})", "The distance to the base is the height divided by the tangent, not times it."), (f"({dist} · ({A} + {B}))/({A} · {B})", "The fraction is upside down."), (f"{dist} · ({A} + {B})", "The distance to the base is the height divided by the tangent."), (f"({dist} · {B})/({A} + {B})", "That is the distance from the first point to the base, not the height."), (f"({dist} · {A})/({A} + {B})", "That is the distance from the second point to the base, not the height.")]
    return texts(rng, f"Two points on level ground are {dist} feet apart, on opposite sides of {what} and in line with its base. From the first point the angle of elevation to the top is {a}°, and from the second it is {b}°. Which expression gives the height, in feet?", right, wrong,
                 f"If the height is h, the distances to the base are h/{A} and h/{B}, and they add up to {dist}. Combining the fractions gives h({A} + {B})/({A} · {B}) = {dist}, so h = {right}.", est=140)


def tr_sum_square(rng, d):
    k = rng.choice([F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(1, 5), F(2, 5), F(3, 5), F(4, 5), F(6, 5), F(4, 3), F(5, 4), F(7, 5)])
    plus = rng.random() < 0.5
    val = (k * k - 1) / 2 if plus else (1 - k * k) / 2
    need(val)
    ds = [(2 * val, "The middle term of the square is 2 sin θ cos θ: divide by 2."), (-val, "Check the sign: subtract 1 from the square of the sum." if plus else "Check the sign: the middle term is −2 sin θ cos θ."), (k * k / 2, "sin²θ + cos²θ is 1, not 0."), ((k * k + 1) / 2, "Subtract the 1; do not add it." if plus else "Subtract the square from 1; do not add them."), (k * k, "Squaring gives three terms, not only the product."), ((k - 1) / 2 if k != 1 else None, "Square both sides of the equation first.")]
    return nums(rng, f"If sin θ {'+' if plus else '−'} cos θ = {n(k)}, what is the value of (sin θ)(cos θ)?", val, ds,
                f"Square both sides: sin²θ {'+' if plus else '−'} 2 sin θ cos θ + cos²θ = {n(k * k)}. Since sin²θ + cos²θ = 1, {'' if plus else '−'}2 sin θ cos θ = {n(k * k)} − 1 = {n(k * k - 1)}, so (sin θ)(cos θ) = {n(val)}.", pos=False)


def tr_area_angle(rng, d):
    s, c, h = rng.choice([(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 15, 17), (7, 24, 25), (24, 7, 25), (15, 8, 17)])
    p, q = rng.randint(4, 20), rng.randint(4, 20)
    area = F(p * q * s, 2 * h)
    need(area.denominator == 1, p != q)
    obtuse = rng.random() < 0.6
    sign = -1 if obtuse else 1
    val = F(sign * c, h)
    note_sign = f"The angle is {'obtuse, so its cosine is negative' if obtuse else 'acute, so its cosine is positive'}."
    return ask(rng, f"Two sides of a triangle are {p} and {q} units long, and the angle θ between them is {'obtuse' if obtuse else 'acute'}. The area of the triangle is {n(area)} square units. What is cos θ? (Note: The area of a triangle is ½ab sin C, where C is the angle between sides a and b.)", n(val),
               [(n(-val), note_sign), (n(sign * F(s, h)), "That is sin θ." if sign > 0 else "That is sin θ with its sign changed: use sin²θ + cos²θ = 1."), (n(sign * F(h - s, h)), "The squares of sin θ and cos θ add up to 1, not the sine and the cosine themselves.")],
               f"½ · {p} · {q} · sin θ = {n(area)} gives sin θ = {s}/{h}. Then cos²θ = 1 − {s * s}/{h * h} = {c * c}/{h * h}. The angle is {'obtuse' if obtuse else 'acute'}, so cos θ = {n(val)}.", rank=False, est=130)


def tr_tangent_area(rng, d):
    p, q, h = rng.choice([(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 15, 17), (15, 8, 17), (7, 24, 25), (24, 7, 25)])
    k = rng.randint(2, 8)
    area = F(p * q * k * k, 2)
    need(area.denominator == 1, area <= 1500)
    per = rng.random() < 0.4
    val = (p + q + h) * k if per else h * k
    ds = [(h, "Those are the sides of a triangle with the same shape; scale it to the given area."), (h * k * k, "The area grows with the square of the scale factor: take the square root."), (p * k, "That is the leg across from angle A."), (q * k, "That is the leg next to angle A."), ((p + q) * k, "The hypotenuse is not the sum of the legs."), ((p + q + h) * k, "That is the perimeter.")]
    if per:
        ds = [(p + q + h, "That is the perimeter of a triangle with the same shape; scale it to the given area."), ((p + q + h) * k * k, "The area grows with the square of the scale factor: take the square root."), ((p + q) * k, "That leaves out the hypotenuse."), (h * k, "That is the hypotenuse alone."), (2 * (p + q) * k, "That is the perimeter of a rectangle with the same legs.")]
    return nums(rng, f"In right triangle ABC, angle C is the right angle and tan A = {p}/{q}. The area of the triangle is {n(area)} square units. What is the {'perimeter' if per else 'length of the hypotenuse'}, in units?", val, ds,
                f"The legs are {p}k and {q}k, so the area is ½ · {p}k · {q}k = {n(F(p * q, 2))}k² = {n(area)}. Then k² = {k * k} and k = {k}. The legs are {p * k} and {q * k}, and the hypotenuse is {h * k}" + (f", so the perimeter is {val}." if per else "."), est=130)


COSINES = "(Note: In a triangle with sides a, b, and c, where C is the angle opposite side c, c² = a² + b² − 2ab cos C.)"
SINES = "(Note: In a triangle, the ratio of the length of a side to the sine of the angle opposite it is the same for all three sides.)"


def tf_law_of_cosines(rng, d):
    a, b = rng.sample(range(5, 25), 2)
    turn = rng.randint(20, 80)
    who, unit = rng.choice([("A ship sails", "miles"), ("A hiker walks", "kilometers"), ("A small plane flies", "miles")])
    k = 10 if "plane" in who else 1
    a, b = a * k, b * k
    ang = 180 - turn
    base = f"{a}² + {b}²"
    right = f"√({base} − 2({a})({b}) cos {ang}°)"
    wrong = [(f"√({base} − 2({a})({b}) cos {turn}°)", f"{turn}° is the change of direction; the angle inside the triangle is {ang}°."), (f"√({base})", "That holds only if the turn makes a right angle."), (f"√({base} − ({a})({b}) cos {ang}°)", "The product of the sides is taken twice."), (f"√({base} − 2({a} + {b}) cos {ang}°)", "The law takes twice the product of the two sides, not twice their sum."), (f"√({base} − 2({a})({b}) sin {ang}°)", "The law uses the cosine of the angle between the two known sides."), (f"{a} + {b} cos {ang}°", "The law of cosines gives the square of the third side: take a square root at the end."), (f"√({base}) − 2({a})({b}) cos {ang}°", "The last term belongs under the square root.")]
    return texts(rng, f"{who} {a} {unit} due {rng.choice(['east', 'west'])}, turns {turn}° toward the north, and then goes {b} {unit} in a straight line. Which expression gives the distance, in {unit}, from the starting point? {COSINES}", right, wrong,
                 f"Turning by {turn}° leaves an angle of 180° − {turn}° = {ang}° between the two legs of the trip. The distance from the start is the side across from that angle: {right}.")


def tf_law_of_sines(rng, d):
    a, b, dist = rng.randint(35, 80), rng.randint(35, 80), rng.randint(4, 30)
    g = 180 - a - b
    need(a != b, g >= 30, g not in (a, b), g != 90, len({a, b, g, 180 - g}) == 4)
    who = rng.choice([("Two ranger stations, A and B,", "a fire at point P"), ("Two radar posts, A and B,", "a balloon at point P"), ("Two lighthouses, A and B,", "a boat at point P")])
    wantA = rng.random() < 0.5
    opp, other, seg = (b, a, "A") if wantA else (a, b, "B")
    e = lambda x, y: f"({dist} sin {x}°)/(sin {y}°)"
    return texts(rng, f"{who[0]} are {dist} miles apart. An observer at each of them measures the angle between the line AB and the line to {who[1]}. Angle PAB is {a}° and angle PBA is {b}°. Which expression gives the distance, in miles, from {seg} to P? {SINES}", e(opp, g),
                 [(e(other, g), f"That is the distance from {'B' if wantA else 'A'}: the side {seg}P is across from the angle at {'B' if wantA else 'A'}."), (e(g, opp), "The fraction is upside down."), (e(opp, other), f"The {dist}-mile side is across from angle P, which is {g}°."), (e(g, other), f"The {dist}-mile side is across from angle P, so sin {g}° goes in the denominator.")],
                 f"Angle P is 180° − {a}° − {b}° = {g}°, and it is across from the {dist}-mile side. Side {seg}P is across from the {opp}° angle. So {seg}P/sin {opp}° = {dist}/sin {g}°, and {seg}P = {e(opp, g)}.")


def tf_sinusoid_fit(rng, d):
    what, unit = rng.choice([("the depth of the water at a dock", "feet"), ("the height of a seat on a Ferris wheel", "meters"), ("the height of a weight on a spring", "inches")])
    wheel = "wheel" in what
    lo, amp, t0 = rng.randint(2, 5 if wheel else 9), rng.choice([8, 10, 12, 15, 20, 25]) if wheel else rng.randint(2, 9), rng.randint(1, 6)
    half = 6 if "dock" in what else rng.choice([2, 3, 4, 5, 6, 8, 10] if wheel else [2, 3, 4, 5])
    hi, mid = lo + 2 * amp, lo + amp
    need(mid != 2 * amp, mid != hi)
    tu = "hours" if "dock" in what else "seconds" if "spring" in what else "minutes"
    rate = lambda B: f"({pi(F(B))})" if "/" in pi(F(B)) else pi(F(B))
    f = lambda A, B, D: f"y = {A} cos({rate(B)}(t − {t0})) + {D}"
    b = F(1, half)
    wrong = [(f(amp, 2 * b, mid), f"From a greatest value to the next least value is half a cycle, so a full cycle takes {2 * half} {tu}, not {half}."), (f(2 * amp, b, lo), f"The amplitude is half the difference between {hi} and {lo}, and the midline is halfway between them."), (f(amp, b / 2, mid), f"A full cycle takes {2 * half} {tu}, not {4 * half}."), (f(amp, b, lo), f"The midline is halfway between {lo} and {hi}, not at the least value."), (f(2 * amp, b, mid), f"The amplitude is half the difference between {hi} and {lo}.")]       # at most two have the wrong midline, so the right one never stands alone
    return texts(rng, f"Over time, {what} rises and falls like a cosine curve. It reaches its greatest value, {hi} {unit}, at t = {counted(t0, tu)}, and it next reaches its least value, {lo} {unit}, at t = {t0 + half} {tu}. Which equation gives the value y, in {unit}, at time t?", f(amp, b, mid), wrong,
                 f"The midline is ({hi} + {lo})/2 = {mid} and the amplitude is ({hi} − {lo})/2 = {amp}. Half a cycle takes {half} {tu}, so the period is {2 * half} and the coefficient of t is 2π/{2 * half} = {pi(b)}. The cosine starts at its greatest value, at t = {t0}.")


def tf_count_solutions(rng, d):
    func = rng.choice(["sin", "cos"])
    r1, r2 = rng.sample([F(1, 2), F(-1, 2), F(1), F(-1), F(0), F(2), F(-3), F(3, 2), F(1, 3), F(-2, 3)], 2)
    per = lambda r: 0 if abs(r) > 1 else 1 if abs(r) == 1 else 2
    val = per(r1) + per(r2)
    need(1 <= val <= 4)
    k = r1.denominator * r2.denominator
    a, b, c = k, -k * (r1 + r2), k * r1 * r2
    g = math.gcd(math.gcd(int(a), int(b)), int(c))
    a, b, c = int(a) // g, int(b) // g, int(c) // g
    need(b)
    expr = f"{'' if a == 1 else a}{func}²x {'+' if b > 0 else '−'} {'' if abs(b) == 1 else abs(b)}{'' if abs(b) == 1 else ' '}{func} x" + ("" if c == 0 else f" {sg(c)}")
    say = lambda r: f"{func} x = {n(r)} has {['no solutions, because it is outside the range from −1 to 1', 'one solution', 'two solutions'][per(r)]}"
    notes = {1: "Look at each factor again: how often does each value occur in one full turn?", 2: "A quadratic equation has at most two values of " + func + " x, but each value can occur at two angles, at one, or at none.", 3: "Count the angles for each value separately: two for a value strictly between −1 and 1, one for 1 or −1, none beyond.", 4: f"Each value of {func} x does not have to give two angles."}
    return ask(rng, f"How many values of x with 0 ≤ x < 2π satisfy the equation {expr} = 0?", str(val), [(str(j), notes[j]) for j in (1, 2, 3, 4) if j != val],
               f"The equation factors, with {func} x = {n(r1)} or {func} x = {n(r2)}. For 0 ≤ x < 2π, {say(r1)}, and {say(r2)}. The total is {val}.", rank=False, est=130)


def an_two_polygons(rng, d):
    a, b = sorted(rng.sample([3, 4, 5, 6, 8, 9, 10, 12], 2))
    names = {3: "equilateral triangle", 4: "square", 5: "regular pentagon", 6: "regular hexagon", 8: "regular octagon", 9: "regular nonagon", 10: "regular decagon", 12: "regular 12-sided polygon"}
    ang = lambda k: F(180 * (k - 2), k)
    A, B = ang(a), ang(b)
    val = 360 - A - B
    need(0 < val < 180, val.denominator == 1, A.denominator == 1, B.denominator == 1)
    base = rng.random() < 0.5
    if base:                                  # the isosceles triangle in the gap
        out = (180 - val) / 2
        need(out > 0, out.denominator == 1)
        return nums(rng, f"A {names[a]} and a {names[b]} lie on opposite sides of a common side PQ. Point R is the vertex of the first figure next to P (other than Q), and point S is the vertex of the second figure next to P (other than Q). What is the measure, in degrees, of angle PRS?".replace("A equilateral", "An equilateral"), out,
                    [(val, "That is angle RPS, the angle between the two figures."), (180 - val, "That is the sum of the two equal angles of triangle PRS."), (val / 2, "The angles of a triangle add up to 180°, so subtract angle RPS before halving."), (B - A, "That is the difference of the interior angles of the two figures."), (A, f"That is the interior angle of the {names[a]}."), (F(360, b), f"That is an exterior angle of the {names[b]}.")],
                    f"The interior angles at P are {n(A)}° and {n(B)}°, so angle RPS is 360° − {n(A)}° − {n(B)}° = {n(val)}°. All sides of the two figures are equal, because they share PQ, so PR = PS and triangle PRS is isosceles. Angle PRS is (180° − {n(val)}°)/2 = {n(out)}°.", cap=179)
    return nums(rng, f"A {names[a]} and a {names[b]} lie on opposite sides of a common side PQ. What is the measure, in degrees, of the angle at P that is outside both figures and less than 180°?".replace("A equilateral", "An equilateral"), val,
                [(B, f"That is the interior angle of the {names[b]}."), (A, f"That is the interior angle of the {names[a]}."), (180 - A, f"That is the exterior angle of the {names[a]} alone."), (180 - B, f"That is the exterior angle of the {names[b]} alone."), (B - A, "That is the difference of the two interior angles."), (180 - val, "The angles around a point add up to 360°, not 180°.")],
                f"The interior angles are 180°({a} − 2)/{a} = {n(A)}° and 180°({b} − 2)/{b} = {n(B)}°. The three angles around P add up to 360°, so the third is 360° − {n(A)}° − {n(B)}° = {n(val)}°.", cap=179)


def an_isosceles_chain(rng, d):
    A = rng.choice(range(20, 60, 2))
    C = (180 - A) // 2
    DBC = 180 - 2 * C
    val = C - DBC
    need(val > 0, val != A)
    if rng.random() < 0.5:
        return nums(rng, f"In triangle ABC, AB = AC and the measure of angle A is {A}°. Point D is on side AC, and BD = BC. What is the measure, in degrees, of angle ABD?", val,
                    [(C, "That is angle ABC, which angle ABD is only part of."), (DBC, "That is angle DBC, the other part of angle ABC."), (F(C, 2), "BD does not have to bisect angle ABC."), (180 - C, "That is angle ADB."), (F(180 - A, 4) if (180 - A) % 4 == 0 else None, "BD does not have to bisect angle ABC."), (90 - A if 90 - A > 0 else None, "BD is not an altitude.")],
                    f"Since AB = AC, angles ABC and C are each (180° − {A}°)/2 = {C}°. Since BD = BC, angle BDC is also {C}°, so angle DBC = 180° − 2 · {C}° = {DBC}°. Angle ABD = {C}° − {DBC}° = {val}°.", est=130, cap=179)
    return nums(rng, f"In triangle ABC, AB = AC. Point D is on side AC, BD = BC, and the measure of angle ABD is {val}°. What is the measure, in degrees, of angle A?", A,
                [(C, "That is angle C."), (val, f"Angles A and ABD are equal only if AD = BD, which is not given."), (180 - C, "That is angle ADB."), (F(180 - val, 2), "Triangle ABD does not have to be isosceles."), (2 * val, "The angle at D outside a triangle is the sum of two angles, not twice one of them."), (F(180 - val, 3) if (180 - val) % 3 == 0 and (180 - val) // 3 != A else None, "Set up the angles of triangle ABC in terms of angle A.")],
                f"Let angle A be a. Angles ABC and C are each (180 − a)/2. In isosceles triangle BDC, angle DBC = 180 − 2C = a. So {val} = (180 − a)/2 − a, which gives 3a = 180 − {2 * val} and a = {A}.", est=130, cap=179)


def an_bisectors(rng, d):
    A = rng.choice(range(24, 150, 2))
    I = 90 + A // 2
    if rng.random() < 0.5:
        return nums(rng, f"In triangle ABC, the bisectors of angles B and C meet at point P. The measure of angle A is {A}°. What is the measure, in degrees, of angle BPC?", I,
                    [(180 - A, "That is angles B and C together; the bisectors use half of each."), (F(180 - A, 2), "That is the sum of the two half-angles; subtract it from 180°."), (180 - A // 2, "Angles B and C together are 180° − A; take half of that sum from 180°."), (2 * A if 2 * A < 180 else None, "That would be a central angle; P is where the bisectors meet."), (90 + A if A < 90 else None, "Half of angle A is added to 90°, not all of it."), (A, "Angle BPC is always larger than angle A.")],
                    f"Angles B and C add up to 180° − {A}° = {180 - A}°, so their halves add up to {(180 - A) // 2}°. In triangle BPC the third angle is 180° − {(180 - A) // 2}° = {I}°.", cap=179)
    return nums(rng, f"In triangle ABC, the bisectors of angles B and C meet at point P, and the measure of angle BPC is {I}°. What is the measure, in degrees, of angle A?", A,
                [(180 - I, "That is the sum of half of angle B and half of angle C."), (2 * (180 - I), "That is angles B and C together."), (F(I, 2), "That would be an inscribed angle; P is where the bisectors meet."), (I - 90, "That is half of angle A."), (F(180 - I, 2), "Double the two half-angles; do not halve them again."), (2 * I - 90 if 2 * I - 90 < 180 else None, "Subtract 180° from twice the angle at P.")],
                f"In triangle BPC the two half-angles add up to 180° − {I}° = {180 - I}°, so angles B and C add up to {2 * (180 - I)}°. Angle A is 180° − {2 * (180 - I)}° = {A}°.", cap=179)


def an_missing_angle(rng, d):
    k, x = rng.randint(6, 16), rng.randint(20, 170)
    total = 180 * (k - 2)
    given = total - x
    angle = rng.random() < 0.5
    if angle:
        return nums(rng, f"All but one of the interior angles of a convex polygon add up to {given}°. What is the measure, in degrees, of the remaining angle?", x,
                    [(180 - x, "That is how far the given sum is past the last multiple of 180°; the remaining angle completes the next one."), (F(given, k - 1) if given % (k - 1) == 0 else None, "The remaining angle does not have to equal the average of the others."), (360 - x, "The sum of the interior angles is a multiple of 180°, but not always of 360°."), (F(x, 2) if x % 2 == 0 else None, "The whole gap to the next multiple of 180° is one angle."), (k, "That is the number of sides."), (360 - 2 * x if 0 < 360 - 2 * x < 180 else None, "The gap to the next multiple of 180° is the angle itself."), (abs(90 - x) or None, "Measure from a multiple of 180°, not of 90°."), (x + 10 if x < 165 else x - 10, f"The full sum has to be a multiple of 180°: {given} + {x} = {total}.")],
                    f"The interior angles of a polygon with k sides add up to 180°(k − 2), a multiple of 180°. The missing angle is between 0° and 180°, so the sum must be the next multiple of 180° after {given}, which is 180 · {k - 2} = {total}. The angle is {total}° − {given}° = {x}°.", cap=179, whole=True)
    return nums(rng, f"All but one of the interior angles of a convex polygon add up to {given}°. How many sides does the polygon have?", k,
                [(k - 2, "That is the number of triangles the polygon divides into; there are 2 more sides."), (k - 1, "That is the number of angles that were added."), (k + 1, f"With one more side the remaining angle would be {x + 180}°, too large for a convex polygon."), (k + 2, "Add 2 to the number of triangles only once."), (k - 3, "That is the number of diagonals from one vertex."), (2 * k, f"With {2 * k} sides the angles would add up to {180 * (2 * k - 2)}°.")],
                f"The interior angles of a polygon with k sides add up to 180°(k − 2). The missing angle is between 0° and 180°, so the sum is the first multiple of 180° after {given}: 180 · {k - 2} = {total}. So k − 2 = {k - 2} and k = {k}.")


def cg_ellipse(rng, d):
    h, k = rng.choice([-6, -5, -4, -3, 3, 4, 5, 6]), rng.choice([-7, -5, -4, -3, -2, 2, 3, 4, 5, 7])
    need(abs(h) != abs(k))
    a, b = abs(h), abs(k)
    f = lambda p, q, u, v: f"(x {sg(-p)})²/{u} + (y {sg(-q)})²/{v} = 1"
    q = "first" if h > 0 and k > 0 else "second" if h < 0 < k else "third" if h < 0 and k < 0 else "fourth"
    wrong = [(f(h, k, b * b, a * a), "The two distances have changed places: under (x …)² goes the square of the horizontal distance from the center."), (f(-h, -k, a * a, b * b), "The signs are reversed: that ellipse has its center at " + f"({m(-h)}, {m(-k)})."), (f(h, k, a, b), "The denominators are the squares of the distances from the center."), (f(h, k, 4 * a * a, 4 * b * b), "The denominators are the squares of half the width and half the height, not of the whole."), (f(-h, -k, b * b, a * a), "The signs are reversed, and the two distances have changed places.")]
    return texts(rng, f"In the standard (x, y) coordinate plane, an ellipse has its center at ({m(h)}, {m(k)}) and its axes parallel to the coordinate axes. It is tangent to both the x-axis and the y-axis. Which of the following is an equation of the ellipse?", f(h, k, a * a, b * b), wrong,
                 f"The ellipse just reaches the y-axis, so it extends {a} units horizontally from its center, and it just reaches the x-axis, so it extends {b} units vertically. Its equation is (x {sg(-h)})²/{a}² + (y {sg(-k)})²/{b}² = 1.")


def cg_equidistant(rng, d):
    x1, y1, x2, y2 = [rng.randint(-7, 9) for _ in range(4)]
    on_x = rng.random() < 0.5
    if on_x:
        need(x1 != x2)
        val = F(x2 * x2 + y2 * y2 - x1 * x1 - y1 * y1, 2 * (x2 - x1))
        need(y1 != y2)
        mid, other = F(x1 + x2, 2), F(y1 + y2, 2)
    else:
        need(y1 != y2, x1 != x2)
        val = F(x2 * x2 + y2 * y2 - x1 * x1 - y1 * y1, 2 * (y2 - y1))
        mid, other = F(y1 + y2, 2), F(x1 + x2, 2)
    need(val.denominator <= 2, abs(val) <= 20, val, val != mid)
    dx, dy = x2 - x1, y2 - y1
    line_hit = (x1 - F(y1 * dx, dy) if on_x else y1 - F(x1 * dy, dx))
    slip = F(x2 * x2 - y2 * y2 - x1 * x1 + y1 * y1, 2 * dx) if on_x else F(y2 * y2 - x2 * x2 - y1 * y1 + x1 * x1, 2 * dy)
    P = "(p, 0)" if on_x else "(0, p)"
    lhs = f"{factor(-x1, 'p')}² + ({m(y1)})²" if on_x else f"({m(x1)})² + {factor(-y1, 'p')}²"
    rhs = f"{factor(-x2, 'p')}² + ({m(y2)})²" if on_x else f"({m(x2)})² + {factor(-y2, 'p')}²"
    return nums(rng, f"In the standard (x, y) coordinate plane, the point {P} is the same distance from A({m(x1)}, {m(y1)}) as it is from B({m(x2)}, {m(y2)}). What is the value of p?", val,
                [(mid, f"The midpoint of AB is the same distance from A and B, but it is not on the {'x' if on_x else 'y'}-axis."), (line_hit if line_hit.denominator <= 4 else None, f"That is where the line through A and B crosses the {'x' if on_x else 'y'}-axis."), (2 * val, "One step is left: divide by 2."), (-val, "Check the signs when you expand the squares."), (other, "That is the other coordinate of the midpoint."), (slip if slip.denominator <= 4 else None, f"The squares of the {'y' if on_x else 'x'}-coordinates are added on both sides, not subtracted.")],
                f"Set the squares of the distances equal: {lhs} = {rhs}. The p² terms cancel, which leaves {m(2 * ((x2 - x1) if on_x else (y2 - y1)))}p = {m(x2 * x2 + y2 * y2 - x1 * x1 - y1 * y1)}, so p = {n(val)}.", pos=False, est=130)


def cg_shortest_path(rng, d):
    x1, y1, x2, y2 = rng.randint(-6, 2), rng.randint(1, 8), rng.randint(3, 12), rng.randint(1, 8)
    need(y1 != y2)
    val = (x2 - x1) ** 2 + (y1 + y2) ** 2
    direct = (x2 - x1) ** 2 + (y1 - y2) ** 2
    return nums(rng, f"In the standard (x, y) coordinate plane, a path goes in a straight line from A({m(x1)}, {y1}) to a point on the x-axis, and then in a straight line to B({x2}, {y2}). What is the length, in coordinate units, of the shortest such path?", val,
                [(direct, "That is the straight distance from A to B, which does not touch the x-axis.")] + rng.sample([((x1 + x2) ** 2 + (y1 + y2) ** 2, "The horizontal distance is the difference of the x-coordinates, not their sum."), ((x2 - x1) ** 2 + y1 + y2, "The vertical distance has to be squared too."), ((x2 - x1) ** 2 + y1 * y1 + y2 * y2, "Add the two heights before squaring."), ((x2 - x1) ** 2 + max(y1, y2) ** 2, "Both heights above the axis count."), ((x2 - x1 + y1 + y2) ** 2, "Going straight down, along the axis, and straight up is longer than it needs to be.")], 5) + [((x2 - x1) ** 2, "That is only the horizontal distance.")],
                f"Reflect B in the x-axis to B′({x2}, {m(-y2)}). Any path from A to the axis to B has the same length as the path from A to the axis to B′, and the shortest of these is the straight segment AB′. Its length is √({x2 - x1}² + {y1 + y2}²) = √{val}{'' if root(val) == f'√{val}' else ' = ' + root(val)}.", fmt=root, est=130)


def cg_circle_chord(rng, d):
    a, b, r = rng.choice([(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (6, 8, 10), (8, 6, 10), (8, 15, 17), (15, 8, 17), (9, 12, 15), (12, 9, 15)])
    h = rng.choice([-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6])
    k = b * rng.choice([1, -1])
    on_x = rng.random() < 0.5
    if not on_x:
        h, k = k, h
    const = h * h + k * k - r * r
    need(const)
    eq = f"x² + y² {sg(-2 * h)}x {sg(-2 * k)}y {sg(const)} = 0"
    axis = "x" if on_x else "y"
    return nums(rng, f"In the standard (x, y) coordinate plane, the circle {eq} crosses the {axis}-axis at two points. How far apart, in coordinate units, are the two points?", 2 * a,
                [(a, "That is half the distance: the center is above or below the middle of the chord." if on_x else "That is half the distance: the center is level with the middle of the chord."), (2 * r, f"That is the diameter; the {axis}-axis does not pass through the center."), (r, "That is the radius."), (b, f"That is the distance from the center to the {axis}-axis."), (2 * b, f"That is twice the distance from the center to the {axis}-axis."), (2 * abs(h if on_x else k), "Those two points are on opposite sides of the center; subtract their coordinates, do not add them.")],
                f"Completing the squares gives (x {sg(-h)})² + (y {sg(-k)})² = {r * r}, a circle with radius {r}. Its center is {b} units from the {axis}-axis. Half the chord is √({r}² − {b}²) = {a}, so the points are {2 * a} units apart.", est=130)


def cg_fourth_vertex(rng, d):
    pts = [(rng.randint(-6, 7), rng.randint(-6, 7)) for _ in range(3)]
    (ax, ay), (bx, by), (cx, cy) = pts
    need((bx - ax) * (cy - ay) != (by - ay) * (cx - ax))
    good = [(bx + cx - ax, by + cy - ay), (ax + cx - bx, ay + cy - by), (ax + bx - cx, ay + by - cy)]
    show = lambda p: f"({m(p[0])}, {m(p[1])})"
    bad = [(ax + bx + cx, ay + by + cy), (good[0][0], good[1][1]), (good[1][0], good[2][1]), (good[2][0], good[0][1]), (good[0][0], -good[0][1]), (good[1][1], good[1][0])]
    bad = [p for p in bad if p not in good and p not in pts]
    need(len(bad) >= 1, len(set(good)) == 3)
    right = rng.choice(bad)
    names = ["A", "B", "C"]
    why_not = [f"This works: with this vertex D, {names[i]} and D are opposite corners, and both diagonals have the same midpoint." for i in range(3)]
    return ask(rng, f"Three vertices of a parallelogram in the standard (x, y) coordinate plane are A({m(ax)}, {m(ay)}), B({m(bx)}, {m(by)}), and C({m(cx)}, {m(cy)}). The vertices are not listed in any particular order around the figure. Which of the following can NOT be the fourth vertex?", show(right),
               [(show(p), w) for p, w in zip(good, why_not)],
               f"The diagonals of a parallelogram have the same midpoint, so the fourth vertex is the sum of two of the given points minus the third. B + C − A = {show(good[0])}, A + C − B = {show(good[1])}, and A + B − C = {show(good[2])}. The point {show(right)} is none of these.", rank=False, est=130)


# --------------------------------------------------------------------------- #
# Statistics and probability, with rates and proportions
# --------------------------------------------------------------------------- #
def st_greatest_value(rng, d):
    med, mean, size = rng.randint(6, 20), rng.randint(6, 24), rng.choice([5, 7])
    half = size // 2
    distinct = rng.random() < 0.5
    total = mean * size
    if distinct:                                # 1, 2, …, then med, med+1, … and the greatest
        low, high = list(range(1, half + 1)), list(range(med, med + half))
        rule = f"A list contains {size} different positive integers."
    else:
        low, high = [1] * half, [med] * half
        rule = f"A list contains {size} positive integers, which need not all be different."
    val = total - sum(low) - sum(high)
    need(val > high[-1], half < med)
    other_low, other_high = ([1] * half, [med] * half) if distinct else (list(range(1, half + 1)), list(range(med, med + half)))
    alt = total - sum(other_low) - sum(other_high)
    return nums(rng, f"{rule} The mean of the list is {mean} and the median is {med}. What is the greatest possible value of an integer in the list?", val,
                [(alt, "The integers have to be different." if distinct else "The integers may repeat, which leaves more for the greatest one."), (total - sum(low) - med, f"The integers between the median and the greatest one are at least {med} too."), (total - sum(high), "The integers below the median are at least 1 each."), (total - med - (size - 2), f"Only the integers below the median can be 1: the others are at least {med}."), (F(total - med, size - 1), "That is the average of the other integers."), (total - half * med - med, "The integers below the median can be smaller than the median.")],
                f"The sum is {size} · {mean} = {total}. For one integer to be as great as possible the rest must be as small as possible: {', '.join(map(str, low))} below the median, then {', '.join(map(str, high))}. Their sum is {sum(low) + sum(high)}, so the greatest is {total} − {sum(low) + sum(high)} = {val}.", whole=True, est=130)


def st_removed(rng, d):
    k, out = rng.randint(8, 20), rng.randint(2, 4)
    m1, m2 = rng.randint(60, 90), rng.randint(60, 90)
    need(m1 != m2)
    val = F(k * m1 - (k - out) * m2, out)
    need(val.denominator == 1, 20 <= val <= 100, val != abs(k * (m1 - m2)))
    what = rng.choice(["quiz scores", "bowling scores", "exam scores", "daily temperatures, in degrees Fahrenheit,"])
    return nums(rng, f"The mean of {k} {what} is {m1}. When {out} of them are removed, the mean of the remaining {k - out} is {m2}. What is the mean of the {out} that were removed?", val,
                [(k * m1 - (k - out) * m2, f"That is the sum of the {out}; divide it by {out}."), (F(m1 + m2, 2), "The two groups have different sizes, so the means cannot simply be averaged."), (F(m1 - (m2 - m1)), "The groups have different sizes, so the differences from the mean are not equal."), (F(k * m1 - (k - out) * m2, k - out), f"The sum belongs to {out} values, so divide by {out}."), (F(k * m1 + (k - out) * m2, 2 * k - out), f"The {k - out} values are part of the {k}: subtract their sum, do not add it."), (F(abs(k * (m1 - m2)), out), f"That is how far their mean lies from {m2}, not the mean itself."), (F(m1) + (m1 - m2) * out, f"The difference between the means has to be weighted by {k} and {k - out}, not by {out}.")],
                f"All {k} add up to {k} · {m1} = {k * m1:,}, and the remaining {k - out} to {k - out} · {m2} = {(k - out) * m2:,}. The {out} removed add up to {k * m1 - (k - out) * m2}, so their mean is {k * m1 - (k - out) * m2} ÷ {out} = {n(val)}.", whole=True)


def st_missing_count(rng, d):
    vals = [0, 1, 2, 3, 4]
    i = rng.choice([0, 1, 3, 4])
    for _ in range(40):                         # a mean with a short decimal
        counts = [rng.randint(2, 12) for _ in vals]
        N, T = sum(counts), sum(v * c for v, c in zip(vals, counts))
        if 10 * T % N == 0 or 4 * T % N == 0:
            break
    mean = F(T, N)
    need(mean.denominator in (2, 4, 5, 10), mean != vals[i])
    N0, T0, x = N - counts[i], T - vals[i] * counts[i], counts[i]
    what = rng.choice([("Pets", "Students", "pets per student"), ("Goals", "Games", "goals per game"), ("Books", "Members", "books per member"), ("Calls", "Shifts", "calls per shift")])
    rows = [[v, "x" if j == i else c] for j, (v, c) in enumerate(zip(vals, counts))]
    return nums(rng, f"In the frequency table, one count is missing and is shown as x. The mean is {n(float(mean))} {what[2]}. What is the value of x?", x,
                [(F(N0, 4), "The missing count does not have to be the average of the others."), (F(mean * N0 - T0), f"Dividing the sum by {N0} leaves out the x that also belongs in the number of {what[1].lower()}."), (N, f"That is the total number of {what[1].lower()}."), (N0, f"That is the number of {what[1].lower()} without the missing count."), (vals[i] * x if vals[i] > 1 else None, f"That is what the missing row adds to the sum; divide by {vals[i]}."), (x + 1, f"With that count the mean would be {n(round(float(F(T + vals[i], N + 1)), 2))}."), (x - 1, f"With that count the mean would be {n(round(float(F(T - vals[i], N - 1)), 2))}."), (x + 2, f"With that count the mean would be {n(round(float(F(T + 2 * vals[i], N + 2)), 2))}.")],
                f"The sum of the values is {T0}{'' if vals[i] == 0 else ' + ' + ('' if vals[i] == 1 else str(vals[i])) + 'x'} and there are {N0} + x of them. Set {T0}{'' if vals[i] == 0 else ' + ' + ('' if vals[i] == 1 else str(vals[i])) + 'x'} = {n(float(mean))}({N0} + x). The solution is x = {x}; as a check, {T}/{N} = {n(float(mean))}.",
                stim=table(f"{what[0]} and how many {what[1].lower()} had that number", [what[0], what[1]], rows), whole=True, est=130)


def st_linear_change(rng, d):
    form = rng.choice(["temp", "pay", "score"])
    if form == "temp":
        mean, sd = rng.choice([10, 15, 20, 25, 30]), rng.choice([2.5, 3, 4, 5])
        a, b = F(9, 5), 32
        lead = f"The high temperatures in one month had a mean of {mean} degrees Celsius and a standard deviation of {n(sd)} degrees Celsius. Each one is changed to degrees Fahrenheit with F = (9/5)C + 32."
        what = "Fahrenheit temperatures"
    elif form == "pay":
        mean, sd, a, b = rng.choice([12, 14, 15, 16, 18, 20, 25]), rng.choice([2, 3, 4, 5]), F(rng.choice([2, 3, 4])), rng.choice([5, 10, 15, 20])
        lead = f"At a repair shop the lengths of the jobs in one week had a mean of {mean} minutes and a standard deviation of {sd} minutes. The charge for a job is ${b} plus ${a} per minute."
        what = "charges, in dollars"
    else:
        mean, sd, a, b = rng.choice([40, 45, 50, 55, 60]), rng.choice([4, 5, 6, 8, 10]), F(rng.choice([3, 5]), rng.choice([2, 4])), rng.choice([5, 10, 15, 20])
        need((a * mean).denominator == 1, (a * sd).denominator <= 2)
        lead = f"The scores on a test had a mean of {mean} and a standard deviation of {sd}. The teacher rescales every score by multiplying it by {n(float(a))} and then adding {b}."
        what = "rescaled scores"
    M, S = float(a * mean + b), float(a * F(str(sd)))
    M0 = float(a * mean)
    show = lambda x, y: f"Mean {n(x)}, standard deviation {n(y)}"
    note_s, note_m = f"Adding {b} moves every value by the same amount, so it does not change how spread out they are.", f"Adding {b} to every value adds {b} to the mean."
    return ask(rng, f"{lead} What are the mean and the standard deviation of the {what}?", show(M, S),
               [(show(M, S + b), note_s), (show(M0, S), note_m), (show(M0, S + b), note_m + " " + note_s)],
               f"Multiplying every value by {n(float(a))} multiplies both the mean and the standard deviation by {n(float(a))}. Adding {b} moves the mean but not the spread. The mean is {n(float(a))} · {mean} + {b} = {n(M)}, and the standard deviation is {n(float(a))} · {n(sd)} = {n(S)}.", rank=False)


def pr_committee(rng, d):
    a, b = rng.randint(3, 8), rng.randint(3, 8)
    k = rng.choice([3, 4])
    j = rng.randint(1, k - 1)
    A, B, body, group = rng.choice([("juniors", "seniors", "club", "committee"), ("nurses", "doctors", "clinic", "committee"), ("sopranos", "altos", "choir", "group"), ("pitchers", "catchers", "baseball camp", "group")])
    C = math.comb
    val = F(C(a, j) * C(b, k - j), C(a + b, k))
    alone = F(math.perm(a, j) * math.perm(b, k - j), math.perm(a + b, k))
    need(val.denominator <= 200, a != b)
    each = F(a, a + b) ** j * F(b, a + b) ** (k - j)
    at_least = sum(F(C(a, i) * C(b, k - i), C(a + b, k)) for i in range(j, k + 1))
    return nums(rng, f"A {body} has {a} {A} and {b} {B}. A {group} of {k} is chosen at random from all {a + b}. What is the probability that the {group} has exactly {j} of the {A}?", val,
                [(alone, "That is the probability for one particular order; the members can be drawn in several orders."), (F(j, k), f"That is the share of {A} in the {group}, not a probability."), (at_least, f"That is the probability of at least {j}, not exactly {j}."), (F(C(b, j) * C(a, k - j), C(a + b, k)), f"That is the probability for exactly {j} of the {B}."), (F(C(a, j), C(a + b, k)), f"The {k - j} other member{'s have' if k - j > 1 else ' has'} to be chosen too."), (F(a, a + b), f"That is the probability that one chosen person is one of the {A}."), (each, "The same person cannot be chosen twice, and the order does not matter.")],
                f"There {'is' if C(a, j) == 1 else 'are'} {counted(C(a, j), 'ways')} to choose {j} of the {a} {A} and {counted(C(b, k - j), 'ways')} to choose {k - j} of the {b} {B}, so {C(a, j) * C(b, k - j)} {group}s fit. There are {C(a + b, k)} {group}s in all. The probability is {same(C(a, j) * C(b, k - j), C(a + b, k))}.", cap=F(99, 100), est=130)


def pr_fair_game(rng, d):
    form = rng.choice(["spinner", "die", "bag"])
    if form == "spinner":
        N = rng.choice([8, 10, 12, 20])
        w = rng.randint(1, N // 2 - 1)
        lead = f"A spinner has {N} equal sections, and {w} of them {'is' if w == 1 else 'are'} red. A player pays a fixed price for one spin."
        win = "it lands on red"
    elif form == "die":
        N, t = 36, rng.choice([4, 5, 6, 8, 9, 10])
        w = 6 - abs(7 - t)
        lead = "A player pays a fixed price to roll two fair six-sided dice once."
        win = f"the sum of the two numbers is {t}"
    else:
        r, b = rng.randint(3, 6), rng.randint(3, 6)
        N, w = math.comb(r + b, 2), math.comb(r, 2)
        lead = f"A bag holds {r} red and {b} blue marbles. A player pays a fixed price to draw two marbles at random without replacement."
        win = "both marbles are red"
    price = rng.randint(1, 6)
    second = rng.choice([0, 0, 1])
    prize = F(price * N, w)
    need(prize.denominator == 1, prize <= 90, prize > price)
    ask_prize = rng.random() < 0.5
    if ask_prize:
        return nums(rng, f"{lead} The price is ${price}, and the player receives a prize only if {win}. For what value of the prize is the price equal to the average amount, in the long run, that is paid out per game?", prize,
                    [(F(price * (N - w), w), "That is the player's net gain when winning; the prize also gives back the price."), (F(price * N), "That is the total price of one round of equally likely results; divide by the number that win."), (F(price * N, N - w), "That uses the probability of losing."), (F(price * w), "Divide the price by the probability of winning; do not multiply by the number of ways to win."), (prize + price, "The prize already covers the price."), (F(price * N, 2 * w), "That counts each winning result twice.")],
                    f"The probability of winning is {n(F(w, N)) if F(w, N).denominator == N else f'{w}/{N} = {n(F(w, N))}'}. The average payout per game is the prize times this probability. Set {n(F(w, N))} · P = {price}: P = {price} · {n(F(N, w))} = ${n(prize)}.", fmt=usd)
    return nums(rng, f"{lead} The player receives ${n(prize)} if {win}, and nothing otherwise. What price makes the game fair, so that the price equals the expected amount received?", F(price),
                [(F(prize, 2), "The two results are not equally likely."), (F(prize * (N - w), N), "That uses the probability of losing."), (F(prize * w, N - w), "Divide by all the equally likely results, not only by the losing ones."), (F(price * 2), "Check the number of ways to win: each has been counted twice."), (F(prize, 6) if form == "die" else F(prize, w) if w > 1 else None, "Dividing the prize by " + ("6 leaves out the second die" if form == "die" else f"{w} is not the same as multiplying it by a probability") + "."), (prize - price, "That is the net gain when the player wins.")],
                f"The probability of winning is {n(F(w, N)) if F(w, N).denominator == N else f'{w}/{N} = {n(F(w, N))}'}. The expected amount received is {n(prize)} · {n(F(w, N))} = ${price}, and a fair price equals it.", fmt=lambda v: usd(v) if F(v).denominator == 1 else f"${float(v):.2f}")


def pr_seating(rng, d):
    k = rng.choice([4, 5, 6, 7])
    X, Y = rng.sample(NAMES, 2)
    form = rng.choice(["together", "apart", "ends"])
    f = math.factorial
    tog = 2 * f(k - 1)
    count = {"together": tog, "apart": f(k) - tog, "ends": 2 * f(k - 2)}[form]
    text = {"together": f"{X} and {Y} sit next to each other", "apart": f"{X} and {Y} do not sit next to each other", "ends": f"{X} and {Y} sit at the two ends of the row"}[form]
    who = f"{X}, {Y}, and {k - 2} other people"
    ds = {"together": [(f(k - 1), f"{X} and {Y} can sit in either order, so double this."), (f(k), "That is the number of ways with no condition."), (f(k) - tog, "That is the number of ways in which they do not sit together."), (2 * f(k - 2), "The pair can be anywhere in the row, not only in one place."), (f(k) // 2, f"That is the number of ways in which {X} is somewhere to the left of {Y}."), (2 * f(k), "Count the pair as one person: there are then fewer people to arrange.")],
          "apart": [(tog, "That is the number of ways in which they do sit together."), (f(k), "That is the number of ways with no condition."), (f(k) - f(k - 1), f"{X} and {Y} can sit together in either order, so twice as many ways are taken away."), (f(k) // 2, "Sitting apart is not as likely as sitting together."), (f(k) - 2 * f(k - 2), "The pair can sit together anywhere in the row, not only in one place."), (f(k - 1), "Count all the ways, then take away those in which the two sit together.")],
          "ends": [(f(k - 2), f"{X} and {Y} can take the ends in either order, so double this."), (tog, "That is the number of ways in which they sit next to each other."), (f(k), "That is the number of ways with no condition."), (f(k - 1), f"That fixes only one person."), (k * (k - 1), "That counts all the ways to seat the two of them, not only at the ends, and leaves out the others."), (4 * f(k - 2), "There are two orders for the ends, not four.")]}[form]
    why = {"together": f"Treat {X} and {Y} as one block. The block and the other {k - 2} people can be arranged in {k - 1}! = {f(k - 1)} ways, and the two can sit in 2 orders inside the block: {tog}.",
           "apart": f"There are {k}! = {n(f(k))} arrangements in all. With {X} and {Y} as one block there are 2 · {k - 1}! = {n(tog)} in which they sit together. The rest is {n(f(k))} − {n(tog)} = {n(f(k) - tog)}.",
           "ends": f"{X} and {Y} can take the ends in 2 ways, and the other {k - 2} people fill the seats between in {k - 2}! = {f(k - 2)} ways: {count}."}[form]
    return nums(rng, f"{who} sit in a row of {k} chairs. In how many different orders can they sit so that {text}?", count, ds, why)


def pr_digits(rng, d):
    digits = sorted(rng.sample(range(1, 10), rng.choice([4, 5])))
    cond = rng.choice(["even", "odd", "big", "multiple5"])
    nums3 = [100 * a + 10 * b + c for a, b, c in itertools.permutations(digits, 3)]
    N = len(nums3)
    cut = rng.choice(digits[1:-1]) * 100
    test, text = {"even": (lambda v: v % 2 == 0, "is even and greater than " + str(cut)), "odd": (lambda v: v % 2 == 1, "is odd and greater than " + str(cut)), "big": (lambda v: v % 2 == 0, "is even"), "multiple5": (lambda v: v % 5 == 0, "is a multiple of 5 or is less than " + str(cut))}[cond]
    if cond in ("even", "odd"):
        ok = [v for v in nums3 if test(v) and v > cut]
        parts = (sum(map(test, nums3)), sum(v > cut for v in nums3))
    elif cond == "multiple5":
        need(5 in digits)
        ok = [v for v in nums3 if test(v) or v < cut]
        parts = (sum(map(test, nums3)), sum(v < cut for v in nums3))
    else:
        raise Degenerate("one condition only")
    val = F(len(ok), N)
    need(0 < val < 1)
    p, q = F(parts[0], N), F(parts[1], N)
    need(p != q)
    both = sum(1 for v in nums3 if test(v) and v < cut)
    if cond == "multiple5":
        ds = [(p + q, "That counts the integers that meet both conditions twice."), (p, "That leaves out the second condition."), (q, "That leaves out the first condition."), (p * q, "“Or” takes in the integers that meet either condition; do not multiply."), (F(both, N), "That is the probability that both conditions hold."), (1 - val, "That is the probability that neither condition holds.")]
        why = f"Of the {N} integers, {parts[0]} are multiples of 5, {parts[1]} are less than {cut}, and {both} are both. So {parts[0]} + {parts[1]} − {both} = {len(ok)} meet at least one condition: {same(len(ok), N)}."
    else:
        ds = [(p * q, "The two conditions are not independent: the digit used last cannot also come first."), (p, "That leaves out the second condition."), (q, "That leaves out the first condition."), (p + q - val, "That is the probability that at least one of the conditions holds."), (1 - val, "That is the probability that the conditions do not both hold."), (F(both, N), f"Those integers are {cond} and less than {cut}.")]
        firsts = {}
        for v in ok:
            firsts[v // 100] = firsts.get(v // 100, 0) + 1
        why = f"There are {' · '.join(str(len(digits) - i) for i in range(3))} = {N} integers. Go by the first digit, which must be at least {cut // 100}, and choose the last digit among the {cond} ones that are left: " + ", ".join(f"first digit {k} gives {c}" for k, c in sorted(firsts.items())) + f". That is {len(ok)} in all, and {same(len(ok), N)}."
    return nums(rng, f"A three-digit integer is formed at random from the digits {', '.join(map(str, digits[:-1]))}, and {digits[-1]}, with no digit used more than once. What is the probability that the integer {text}?", val, ds, why, cap=F(99, 100), est=140)


def pr_at_least_one(rng, d):
    p, k = rng.choice([F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(1, 5), F(2, 5), F(3, 10), F(1, 10)]), rng.choice([3, 4])
    q = 1 - p
    val = 1 - q ** k
    if rng.random() < 0.4:
        # how many tries until the chance of at least one passes a bound
        bound = rng.choice([F(1, 2), F(3, 4), F(9, 10), F(4, 5)])
        t = next(i for i in range(1, 60) if 1 - q ** i > bound)
        need(3 <= t <= 12, 1 - q ** (t - 1) != bound)
        return nums(rng, f"A free-throw shooter makes each shot with probability {n(p)}, independently of the other shots. What is the least number of shots for which the probability of making at least one is greater than {n(bound)}?", t,
                    [(t - 1, f"With {t - 1} shots the probability is {n(round(float(1 - q ** (t - 1)), 3))}, which is not enough."), (t + 1, f"With {t + 1} shots the probability is greater than {n(bound)}, but fewer are enough."), (next(i for i in range(1, 200) if i * p > bound), "The probabilities for the separate shots cannot be added up."), (next(i for i in range(1, 200) if q ** i < 1 - bound) + 2, f"Fewer shots are enough: with {t} the probability is already {n(round(float(1 - q ** t), 3))}."), (F(1) / p if (F(1) / p).denominator == 1 else None, "That is the average number of shots up to the first one made.")],
                    f"The probability of missing k shots in a row is ({n(q)})^k, so the probability of making at least one is 1 − ({n(q)})^k. For k = {t - 1} this is {n(round(float(1 - q ** (t - 1)), 3))}, and for k = {t} it is {n(round(float(1 - q ** t), 3))}. The first to pass {n(bound)} is k = {t}.", whole=True, est=130)
    need(val.denominator <= 1000)
    what, met, res = rng.choice([("Each seed of a certain kind sprouts", "seeds are planted", "sprouts"), ("Each traffic light on a road is green on arrival", "lights are passed", "is green"), ("Each ticket of a certain kind wins a prize", "tickets are bought", "wins")])
    return nums(rng, f"{what} with probability {n(p)}, independently of the others. If {k} {met}, what is the probability that at least one {res}?", val,
                [(k * p, "The probabilities for the separate ones cannot be added up: some results would be counted more than once."), (q ** k, "That is the probability of none; subtract it from 1."), (p ** k, "That is the probability of all, not of at least one."), (1 - p ** k, "That takes the probability of all from 1; take away the probability of none."), (k * p * q ** (k - 1), "That is the probability of exactly one."), (p, "That is the probability for a single one.")],
                f"The probability of none is ({n(q)}){sup(k)} = {n(q ** k)}. The probability of at least one is 1 − {n(q ** k)} = {n(val)}.", cap=F(999, 1000))


def da_overall_percent(rng, d):
    names, unit, trait = rng.choice([(["North", "South", "East"], "Voters", "voted by mail"), (["Design", "Sales", "Support"], "Workers", "work from home"), (["Juniors", "Seniors", "Staff"], "People", "ride the bus")])
    for _ in range(60):                         # whole numbers of people and a whole percent overall
        size, pct = rng.sample([20, 40, 50, 60, 80, 100, 120, 150, 200, 250, 300], 3), rng.sample([10, 15, 20, 25, 30, 40, 45, 50, 60, 70, 75, 80], 3)
        if all(a * b % 100 == 0 for a, b in zip(size, pct)) and sum(a * b for a, b in zip(size, pct)) % sum(size) == 0:
            break
    N = sum(size)
    yes = [F(a * b, 100) for a, b in zip(size, pct)]
    need(all(y.denominator == 1 for y in yes))
    Y = sum(yes)
    overall = F(100 * Y, N)
    need(overall.denominator == 1, abs(overall - F(sum(pct), 3)) >= 3)
    stim = table(f"{unit} in three groups, and the percent who {trait}", ["Group", unit, "Percent"], [[a, b, f"{c}%"] for a, b, c in zip(names, size, pct)])
    pc = lambda v: f"{n(v)}%"
    if rng.random() < 0.5:
        i = max(range(3), key=lambda j: size[j])
        ds = [(F(round(sum(pct) / 3)), "The groups have different sizes, so their percents cannot simply be averaged."), (F(pct[i]), f"That is the percent for the largest group, {names[i]}, alone."), (F(sorted(pct)[1]), "That is the middle one of the three percents."), (100 - overall, "That is the percent of the others."), (F(max(pct) + min(pct), 2), "That is halfway between the greatest and the least percent."), (F(round(float(100 * max(yes) / N))), "That counts only one of the groups.")]
        return nums(rng, f"The table describes all {N} {unit.lower()} in a survey. What percent of all of them {trait}?", overall, ds,
                    "The numbers are " + ", ".join(f"{b}% of {a} = {y}" for a, b, y in zip(size, pct, yes)) + f". That is {Y} of {N}, or {n(overall)}%.", fmt=pc, stim=stim, cap=100, whole=True)
    i = rng.randrange(3)
    share = F(yes[i], Y)
    need(share.denominator <= 40)
    ds = [(F(pct[i], 100), f"That is the share of {names[i]} who do; the question starts from those who do."), (F(size[i], N), f"That is the share of all {unit.lower()} who are in {names[i]}."), (F(yes[i], N), f"Divide by the {Y} who do, not by all {N}."), (F(pct[i], sum(pct)), "The percents belong to groups of different sizes, so they cannot be added up."), (1 - share, f"That is the probability that the person is not from {names[i]}."), (F(1, 3), "The three groups are not equally represented.")]
    who = {"Voters": "voters", "Workers": "workers", "People": "people"}[unit]
    return nums(rng, f"The table describes all {N} {who} in a survey. One person is chosen at random from those who {trait}. What is the probability that this person belongs to the group {names[i]}?", share, ds,
                "The numbers are " + ", ".join(f"{b}% of {a} = {y}" for a, b, y in zip(size, pct, yes)) + f", which add up to {Y}. The probability is {yes[i]}/{Y} = {n(share)}.", stim=stim, cap=F(99, 100))


def da_trip_graph(rng, d):
    t1, stop, t2 = rng.choice([1, 2, 3]), rng.choice([1, 2]), rng.choice([1, 2, 3])
    v1, v2 = rng.sample([10, 20, 30, 40, 50, 60], 2)
    d1, d2 = v1 * t1, v1 * t1 + v2 * t2
    T = t1 + stop + t2
    need(d2 <= 180, d2 % 20 == 0, d1 % 20 == 0, T <= 7)
    top = d2 + 20
    stim = fig.stimulus(fig.line_graph("Distance from home during a drive", "Hours", "Miles", (0, T + 1, 1), (0, top, 20), [("Distance", [(0, 0), (t1, d1), (t1 + stop, d1), (T, d2)])]))
    avg = F(d2, T)
    moving = F(d2, t1 + t2)
    if rng.random() < 0.4:
        need(avg.denominator <= 2)
        return nums(rng, "The graph shows a driver's distance from home over time. What was the driver's average speed, in miles per hour, over the whole trip, including the stop?", avg,
                    [(moving, "That leaves out the time of the stop."), (F(v1 + v2, 2), "The two speeds cannot simply be averaged; divide the total distance by the total time."), (F(v1 + v2, 3), "The three parts of the trip do not take equal times."), (F(v1), "That is the speed of the first part."), (F(v2), "That is the speed of the last part."), (F(d2, 2), "Divide by all the hours of the trip.")],
                    f"The trip covers {d2} miles in {T} hours, stop included. {d2} ÷ {T} = {n(avg)} miles per hour.", stim=stim)
    back = rng.randint(1, 5)
    goal = F(2 * d2, T + back)
    need(goal.denominator == 1, goal != avg)
    val = F(d2, back)
    return nums(rng, f"The graph shows a driver's distance from home over time. The driver then goes straight home by the same road. For the average speed over the whole time, stop included, to be {n(goal)} miles per hour, at what speed, in miles per hour, must the driver return?", val,
                [(2 * goal - avg, "The two halves of the trip take different times, so their speeds do not average this way."), (goal, "The return must make up for the slower or faster trip out."), (avg, "That is the average speed of the trip out."), (2 * goal - moving, "Leave the stop in the total time, and work with distances and times instead of averaging speeds."), (F(d2, back + 1), f"Check the time that is left: {2 * d2} ÷ {n(goal)} = {T + back} hours in all, and {T} are used."), (F(2 * d2, T + back) + avg, "Speeds over different times cannot be added."), (F(2 * d2, back), "The return covers only the distance from home, not both ways.")],
                f"The whole trip is 2 · {d2} = {2 * d2} miles, and at {n(goal)} miles per hour it takes {2 * d2} ÷ {n(goal)} = {T + back} hours. The graph uses {T} of them, so {back} {'is' if back == 1 else 'are'} left for {d2} miles: {n(val)} miles per hour.", stim=stim, est=150)


def da_interval_median(rng, d):
    lo, w = rng.choice([0, 10, 20, 50]), rng.choice([5, 10, 20])
    counts = [rng.randint(3, 20) for _ in range(5)]
    N = sum(counts)
    need(N % 2 == 1)
    pos = (N + 1) // 2
    cum = list(itertools.accumulate(counts))
    i = next(j for j, c in enumerate(cum) if c >= pos)
    mode = counts.index(max(counts))
    need(mode != i or rng.random() < 0.3, len(set(counts)) == 5)
    e = [lo + w * j for j in range(6)]
    names = [f"{e[j]} to {e[j + 1] - 1}" for j in range(5)]
    what, who = rng.choice([("Minutes", f"the waiting times of {N} customers"), ("Points", f"the scores of {N} players"), ("Pages", f"the numbers of pages that {N} students read in a week")])
    order = [j for j in range(5) if j != i]
    note = lambda j: ("That is the interval with the most values, not the one with the middle value. " if j == mode else "That is the interval in the middle of the table; the median is the middle value in order. " if j == 2 else "") + (f"Only {cum[j]} values lie in this interval or below it." if j < i else f"The first {cum[j - 1]} values already lie below this interval.")
    pick = sorted(order, key=lambda j: (j != mode, j != 2, abs(j - i)))[:3]
    stim = table(who[0].upper() + who[1:], [what, "Count"], [[a, c] for a, c in zip(names, counts)])
    return ask(rng, f"The table groups {who} into intervals. In which interval is the median?", names[i], [(names[j], note(j)) for j in pick],
               f"With {N} values the median is value number {pos} in order. The running totals are {', '.join(map(str, cum))}. Value number {pos} is in the interval where the total first reaches {pos}: {names[i]}.", stim, rank=False, est=100)


def tw_independent(rng, d):
    a, b = rng.randint(6, 40), rng.randint(6, 40)
    k = rng.choice([F(1, 2), F(2, 3), F(3, 2), F(2), F(3), F(3, 4), F(4, 3), F(5, 2), F(5, 3)])
    c, e = a * k, b * k
    need(c.denominator == 1, e.denominator == 1, a != b, c != a, e <= 90, c <= 90)
    c, e = int(c), int(e)
    rows, cols, item, one = rng.choice([(["Morning", "Evening"], ["Coffee", "Tea"], "customers by the time of their visit and their drink", "customers"), (["Juniors", "Seniors"], ["Band", "Art"], "students by class and elective", "students"), (["Bus", "Car"], ["On time", "Late"], "arrivals by kind of travel and time", "arrivals")])
    hide = rng.randrange(4)
    cells = [a, b, c, e]
    x = cells[hide]
    A, B, C, E = [("x" if j == hide else str(v)) for j, v in enumerate(cells)]
    # x = product of its row and column neighbours over the diagonal one
    r, cl, dg = {0: (b, c, e), 1: (a, e, c), 2: (e, a, b), 3: (c, b, a)}[hide]
    stim = table(f"The table groups {item}", ["", *cols], [[rows[0], A, B], [rows[1], C, E]])
    return nums(rng, f"One count in the table is shown as x. One of the {one} is chosen at random. For what value of x are the events “{rows[0]}” and “{cols[0]}” independent?", x,
                [(r + cl - dg, "Independence needs equal ratios, not equal differences."), (F(r * dg, cl), "The proportion is set up with the wrong pairs."), (F(cl * dg, r), "The proportion is set up with the wrong pairs."), (r, "Independence does not need equal counts in a row; it needs equal proportions."), (cl, "Independence does not need equal counts in a column; it needs equal proportions."), (F(r + cl + dg, 3), "The count does not have to equal the average of the others.")],
                f"The events are independent when {cols[0]} makes up the same share of each row, so the counts in the two rows are proportional: {A}/{B} = {C}/{E}. Then x = {r} · {cl} ÷ {dg} = {x}.", stim=stim, whole=True)


def tw_reverse(rng, d):
    p, q, r = rng.choice([20, 25, 30, 40, 60, 70, 75, 80]), rng.choice([10, 20, 30, 40, 50, 60, 75, 80, 90]), rng.choice([5, 10, 20, 25, 30, 40, 50, 60])
    need(q != r)
    A, B, have, lead = rng.choice([("students", "working adults", "have a pass", "riders on a bus line"), ("members", "nonmembers", "used a coupon", "customers of a store"), ("beginners", "experienced players", "take lessons", "players at a tennis club")])
    hit, total = F(p * q, 10000), F(p * q + (100 - p) * r, 10000)
    val = hit / total
    need(val.denominator <= 40, val != F(q, 100))
    return nums(rng, f"Of the {lead}, {p}% are {A} and the rest are {B}. Of the {A}, {q}% {have}, and of the {B}, {r}% {have}. If one of the people who {have} is chosen at random, what is the probability that this person is one of the {A}?", val,
                [(F(q, 100), f"That is the probability in the other direction: that one of the {A} is among those who {have}."), (hit, f"That is the share of all the people who are {A} and {have}; divide by all those who {have}."), (F(p, 100), f"Being among those who {have} changes the probability."), (F(q, q + r), f"The two groups have different sizes, so weight the percents by {p}% and {100 - p}%." if p != 50 else "Check the sizes of the groups."), (total, f"That is the share of all the people who {have}."), (1 - val, f"That is the probability that the person is one of the {B}.")],
                f"Take 1,000 people. {p * 10} are {A}, and {n(F(p * q, 10))} of them {have}. {1000 - p * 10} are {B}, and {n(F((100 - p) * r, 10))} of them {have}. The probability is {n(F(p * q, 10))}/({n(F(p * q, 10))} + {n(F((100 - p) * r, 10))}) = {n(val)}.", cap=F(99, 100), est=140)


def tw_add_to_reach(rng, d):
    a, b, c, e = [rng.randint(8, 48) for _ in range(4)]
    goal = rng.choice([F(1, 2), F(3, 5), F(2, 3), F(3, 4), F(4, 5)])
    x = (goal * (a + b) - a) / (1 - goal)
    need(x.denominator == 1, 2 <= x <= 120, F(a, a + b) < goal)
    x = int(x)
    rows, cols, item, who = rng.choice([(["Grade 11", "Grade 12"], ["Yes", "No"], "students by grade and whether they plan to vote", "Grade 11 students who plan to vote"), (["Cats", "Dogs"], ["Adopted", "Waiting"], "animals at a shelter by kind and status", "adopted cats"), (["Day", "Night"], ["Trained", "New"], "workers by shift and training", "trained day workers")])
    verb = {"Yes": "plan to vote", "Adopted": "are adopted", "Trained": "are trained"}[cols[0]]
    pct = n(goal * 100) if (goal * 100).denominator == 1 else None
    want = f"{pct}%" if pct else n(goal)
    whole = {"Yes": "Grade 11 students", "Adopted": "cats", "Trained": "day workers"}[cols[0]]
    stim = table(f"The table groups {item}", ["", *cols], [[rows[0], a, b], [rows[1], c, e]])
    return nums(rng, f"If the other counts in the table stay the same, how many more {who} are needed so that exactly {want} of all the {whole} {verb}?", x,
                [(goal * (a + b) - a, f"The added ones also raise the total number of {whole}."), (goal * (a + b), f"That is {want} of the present total, and the total grows."), (a + x, "That is the new count, not the number added."), (F(goal * (a + b + c + e) - a), f"The total is the row of {whole} only, not the whole table."), (F(b * goal / (1 - goal)), "That is the new count, not the number added."), (abs(b - a) or None, "That would make the two counts in the row equal.")],
                f"Adding x gives {a} + x out of {a + b} + x. Set ({a} + x)/({a + b} + x) = {n(goal)}. Since the {b} others must be {n(1 - goal)} of the new total, the total is {n(b / (1 - goal))}, and x = {n(b / (1 - goal))} − {a + b} = {x}.", stim=stim, whole=True, est=130)


def sp_farthest(rng, d):
    s, c = rng.choice([1.5, 2, 2.5, 3, 4]), rng.randint(3, 20)
    xs = sorted(rng.sample(range(2, 20, 2), 4))
    res = [rng.choice([-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6]) for _ in xs]
    below = rng.random() < 0.5
    need(len(set(map(abs, res))) == 4, min(res) < 0 < max(res), sum((v < 0) == below for v in res) >= 2)      # two or more on the side asked about
    ys = [s * x + c + r for x, r in zip(xs, res)]
    need(all(float(y).is_integer() for y in ys))
    i = res.index(min(res) if below else max(res))
    far = max(range(4), key=lambda j: abs(res[j]))
    x_name, y_name, item = rng.choice([("Hours", "Score", "students"), ("Ads", "Sales", "stores"), ("Rain", "Height", "plots of corn")])
    labels = ["P", "Q", "R", "S"]
    stim = table(f"Data for four {item}", ["Point", x_name, y_name], [[l, x, int(y)] for l, x, y in zip(labels, xs, ys)])
    say = lambda r: f"{abs(r)} {'above' if r > 0 else 'below'}"
    return ask(rng, f"A line of best fit for a large set of data is y = {n(float(s))}x + {c}, where x is the number in the {x_name} column and y is the number in the {y_name} column. Which of the four points in the table is farthest {'below' if below else 'above'} the line?", f"Point {labels[i]}",
               [(f"Point {labels[j]}", f"The line gives {n(float(s * xs[j] + c))} at x = {xs[j]}, so this point is {say(res[j])} the line." + (" It is the farthest from the line, but on the other side." if j == far and j != i else "")) for j in range(4) if j != i],
               "Compare each y with the value on the line: " + "; ".join(f"{l}: {int(y)} − {n(float(s * x + c))} = {n(r)}" for l, x, y, r in zip(labels, xs, ys, res)) + f". The {'least' if below else 'greatest'} difference belongs to Point {labels[i]}.", stim, rank=False)


def sp_change_units(rng, d):
    y_what, y_small, y_big, ky, x_what, x_small, x_big, kx = rng.choice([
        ("the mass of a plant", "grams", "kilograms", 1000, "its age", "days", "weeks", 7), ("the length of a vine", "inches", "feet", 12, "the time", "days", "weeks", 7),
        ("the water used", "quarts", "gallons", 4, "the time", "minutes", "hours", 60), ("the cost of a repair", "cents", "dollars", 100, "the time", "minutes", "hours", 60), ("the weight of a pumpkin", "ounces", "pounds", 16, "its age", "days", "weeks", 7)])
    slope = F(5 * rng.randint(16, 60), 2) if y_small == "cents" else F(rng.randint(6, 30), 5) if y_small == "inches" else F(rng.randint(2, 40), rng.choice([1, 2, 5, 10]))       # $24 to $90 an hour
    val = slope * kx / ky
    fl = lambda v: n(float(v))
    art = "an" if x_big == "hours" else "a"
    need(slope > 1, abs(F(str(round(float(val), 4))) - val) == 0, val != slope, val < 1000)
    c = 100 * rng.randint(20, 60) if y_small == "cents" else rng.randint(3, 60)
    ds = [(slope / ky, f"{art.capitalize()} {x_big[:-1]} is {kx} {x_small}, so the change over {art} {x_big[:-1]} is {kx} times as large."), (slope * kx, f"The change is in {y_small}; divide by {ky:,} to get {y_big}."), (slope * ky / kx, f"The conversions are turned round: multiply by {kx} and divide by {ky:,}."), (slope / kx, f"Multiply by {kx}: the change over {art} {x_big[:-1]} is larger than the change over a {x_small[:-1]}."), (slope, "The slope depends on the units of both quantities."), (slope * kx * ky, f"Going from {y_small} to {y_big} gives a smaller number, so divide by {ky:,}.")]
    ds = [(v, note) for v, note in ds if abs(F(str(round(float(v), 4))) - v) == 0]
    return nums(rng, f"A line of best fit predicts {y_what}, in {y_small}, from {x_what}, in {x_small}. Its equation is y = {fl(slope)}x + {c:,}. If both quantities are measured in larger units, {y_big} and {x_big}, what is the slope of the line? (1 {y_big[:-1] if y_big != 'feet' else 'foot'} = {ky:,} {y_small}; 1 {x_big[:-1]} = {kx} {x_small})", val, ds,
                f"The slope is {fl(slope)} {y_small} per {x_small[:-1]}. Over {art} {x_big[:-1]} the change is {kx} · {fl(slope)} = {fl(slope * kx)} {y_small}, which is {fl(slope * kx)} ÷ {ky:,} = {fl(val)} {y_big}.", fmt=fl)


def sp_two_models(rng, d):
    x1, x2 = rng.randint(1, 4), rng.randint(6, 12)
    a, b = rng.sample([-6, -5, -4, -3, -2, 2, 3, 4, 5, 6], 2)
    c, t = rng.randint(20, 90), rng.randint(x2 + 1, 30)
    e = c + (a - b) * t
    need(all(v > 0 for v in (e, a * x2 + c, b * x2 + e, a * t + c)))
    val = a * t + c
    x3 = rng.randint(2, 5)
    A = [(x1, a * x1 + c), (x2, a * x2 + c)]
    B = [(x3, b * x3 + e), (x3 + 5, b * (x3 + 5) + e)]
    p = lambda q: f"({q[0]}, {q[1]})"
    who = rng.choice(["two towns, A and B. In each, x is the number of years after 2010 and y is the average commute, in minutes", "two lakes, A and B. In each, x is the number of years after 2010 and y is the depth, in feet", "two clubs, A and B. In each, x is the number of years after 2010 and y is the number of members"][0 if max(v for _x, v in A + B) <= 60 and val <= 60 else 1:])       # no commute of several hours
    year = rng.random() < 0.5
    ds = ([(2010 + t + 1, "By that time the two lines have already crossed."), (2010 + abs(e - c), "One step is left: divide the difference of the starting values by the difference of the slopes."), (2010 + x2, "That is the year of the last point given for A; the lines have not met yet."), (2010 + round(abs(e - c) / (abs(a) + abs(b))) if a * b > 0 else 2010 + round(abs(e - c) / abs(abs(a) - abs(b))) if abs(a) != abs(b) else None, "Subtract the slopes with their signs."), (2010 + t - 1, "At that time the two predictions still differ."), (2010 + t + 2, "The lines have crossed before that.")] if year else
          [(t, "That is the value of x at which the predictions agree, not the predicted value."), (F(c + e, 2), "That is halfway between the two starting values."), (a * t + e, "The slope of one line has been used with the starting value of the other."), (b * t + c, "The slope of one line has been used with the starting value of the other."), (a * x2 + c, "That is the last value given for A; the lines have not met yet."), (b * (x3 + 5) + e, "That is the last value given for B; the lines have not met yet.")])
    return nums(rng, f"Lines of best fit are drawn for {who}. The line for A passes through {p(A[0])} and {p(A[1])}, and the line for B passes through {p(B[0])} and {p(B[1])}. " + ("In what year do the two lines predict the same value?" if year else "What value do the two lines predict when their predictions are equal?"), 2010 + t if year else val, ds,
                f"The line for A has slope {m(a)} and equation y = {poly([a, c])}. The line for B has slope {m(b)} and equation y = {poly([b, e])}. They are equal when {poly([a, c])} = {poly([b, e])}, which gives x = {t}" + (f", the year {2010 + t}." if year else f", where y = {val}."), fmt=str if year else n, est=140)


def ra_area_rates(rng, d):
    form = rng.choice(["yards", "liters", "metric"])
    if form == "yards":
        rate, hours = rng.choice([3, 4, 5, 6, 8, 10, 12]), rng.choice([2, 3, 4, 5, 6])
        # square feet per minute -> square yards per hour count
        val = F(rate * 60 * hours, 9)
        need(val.denominator == 1)
        who = rng.choice(["A machine lays carpet", "A crew paves a path", "A roller paints a floor"])
        return nums(rng, f"{who} at a rate of {rate} square feet per minute. How many square yards does it cover in {hours} hours? (1 yard = 3 feet)", val,
                    [(F(rate * 60 * hours, 3), "A square yard is 3 feet by 3 feet, which is 9 square feet, not 3."), (F(rate * 60 * hours), "That is the number of square feet."), (F(rate * hours * 60 * 9), "A square yard is larger than a square foot, so divide by 9."), (F(rate * 60, 9), "That is the number for 1 hour."), (F(rate * hours, 9), "The rate is per minute, so change hours to minutes."), (F(rate * 60 * hours, 6), "A square yard is 3 · 3 square feet, not 3 + 3.")],
                    f"{hours} hours are {60 * hours} minutes, so the area is {rate} · {60 * hours} = {rate * 60 * hours:,} square feet. One square yard is 3² = 9 square feet: {rate * 60 * hours:,} ÷ 9 = {n(val)}.")
    if form == "liters":
        a, b, c = [rng.choice([20, 30, 40, 50, 60, 80, 100, 120]) for _ in range(3)]
        rate = rng.choice([2, 3, 4, 5, 6, 8, 10, 12])
        val = F(a * b * c, 1000 * rate)
        need(val.denominator == 1, 4 <= val <= 240)
        return nums(rng, f"A rectangular tank is {a} centimeters long, {b} centimeters wide, and {c} centimeters high inside. Water flows into the empty tank at {rate} liters per minute. How many minutes does it take to fill the tank? (1 liter is the volume of a cube with edges of 10 centimeters.)", val,
                    [(val * 10, "A liter is 10 · 10 · 10 = 1,000 cubic centimeters, not 100."), (F(a * b * c, 1000), "That is the volume in liters; divide by the rate."), (val / 10, "A liter is 1,000 cubic centimeters, not 10,000."), (val * rate * rate if rate * rate * val < 100000 else None, "Divide the volume by the rate; do not multiply."), (val * F(100, 3) if (val * F(100, 3)).denominator == 1 else None, "A liter is 10 · 10 · 10 cubic centimeters, not 10 + 10 + 10."), (F(2 * (a * b + b * c + a * c), 10 * rate) if (a * b + b * c + a * c) % (5 * rate) == 0 else None, "That uses the area of the tank's faces, not its volume.")],
                    f"The tank holds {a} · {b} · {c} = {a * b * c:,} cubic centimeters. A liter is 10³ = 1,000 cubic centimeters, so that is {n(F(a * b * c, 1000))} liters. At {rate} liters per minute it takes {n(val)} minutes.")
    dens, side = rng.choice([15, 20, 25, 30, 40, 50]), rng.choice([(20, 30), (30, 40), (40, 50), (25, 40), (20, 50), (30, 50), (50, 60)])
    L, W = side
    price = F(L * W * dens, 100)                # tiles of 10 cm edge
    tile = rng.choice([20, 25, 50])
    count = F(L * 100, tile) * F(W * 100, tile)
    cost = rng.choice([2, 3, 4])
    val = count * cost
    need(val.denominator == 1, tile in (20, 25, 50))
    L2, W2 = F(L, 10), F(W, 10)
    count = L2 * 100 / tile * W2 * 100 / tile
    need(count.denominator == 1, L2 * 100 % tile == 0, W2 * 100 % tile == 0)
    val = count * cost
    return nums(rng, f"A floor is {n(float(L2))} meters by {n(float(W2))} meters. It will be covered with square tiles whose sides are {tile} centimeters long. Each tile costs ${cost}. What is the total cost of the tiles?", val,
                [(L2 * W2 * F(100, tile) * cost, f"Along each meter there are {100 // tile} tiles, so a square meter takes {100 // tile} · {100 // tile} of them."), (count, "That is the number of tiles; multiply by the price of one."), (L2 * W2 * cost, "A tile is smaller than a square meter."), (L2 * W2 * 100 * cost, "A square meter is 100 · 100 square centimeters, not 100."), (2 * (L2 + W2) * F(100, tile) * cost, "That is the cost of a row of tiles around the edge.")],
                f"Along the sides there are {n(L2 * 100)} ÷ {tile} = {n(L2 * 100 / tile)} and {n(W2 * 100)} ÷ {tile} = {n(W2 * 100 / tile)} tiles, so {n(count)} in all. At ${cost} each they cost {usd(val)}.", fmt=usd)


def ra_wheel(rng, d):
    if rng.random() < 0.5:
        r1, r2, turns = rng.choice([4, 6, 8, 9, 10, 12]), rng.choice([2, 3, 4, 5, 6, 15, 16, 18]), rng.choice([30, 40, 45, 60, 80, 90, 120])
        need(r1 != r2)
        val = F(turns * r1, r2)
        need(val.denominator == 1)
        return nums(rng, f"A belt runs without slipping around two wheels. One wheel has a radius of {r1} inches and makes {turns} turns per minute. The other has a radius of {r2} inches. How many degrees does the second wheel turn each second?", val * 6,
                    [(F(turns * r2, r1) * 6, "The smaller wheel turns faster: the speeds are in the inverse ratio of the radii."), (F(turns * 6), "That is the first wheel."), (val, "That is the number of turns per minute; change turns to degrees and minutes to seconds."), (val * 360, "That is the number of degrees per minute; divide by 60."), (val * r1 / r2 * 6, "Points on the belt move at one speed; use the ratio of the radii only once, not the ratio of the areas."), (val * 3, "A full turn is 360°, not 180°.")],
                    f"The belt moves at one speed, so {r1} · {turns} = {r2} · t, and the second wheel makes t = {n(val)} turns per minute. That is {n(val)} · 360 ÷ 60 = {n(val * 6)} degrees per second.")
    dia, rpm = rng.choice([10, 12, 15, 16, 18, 20, 24, 30]), rng.choice([30, 40, 45, 60, 90, 120, 150, 180, 200, 240])
    val = F(dia * rpm, 12 * 60)
    need(val.denominator <= 4)
    return nums(rng, f"A wheel with a diameter of {dia} inches rolls without slipping and makes {rpm} full turns per minute. How fast is it rolling, in feet per second?", val,
                [(val * 60, "That is the speed in feet per minute."), (val * 12, "That is the speed in inches per second."), (val * 2, f"In one turn the wheel rolls π times its diameter; {dia} inches is the diameter, not the radius."), (val / 2, "In one turn the wheel rolls π times its diameter, not π times its radius."), (F(dia * dia * rpm, 4 * 12 * 60), "In one turn the wheel rolls its circumference, not its area."), (F(rpm * 12, dia * 60), "Multiply the turns by the distance rolled in one turn; do not divide.")],
                f"In one turn the wheel rolls {dia}π inches. In a minute it rolls {dia} · {rpm}π = {dia * rpm:,}π inches, which is {pi(F(dia * rpm, 12))} feet. In a second that is {pi(val)} feet.", fmt=pi)


def ra_percent_unknown(rng, d):
    form = rng.choice(["rect", "back", "chain"])
    pc = lambda v: f"{n(float(v))}%"
    if form == "rect":
        p = rng.choice([25, 60, 100, 150, 300, 400])
        val = F(100 * p, 100 + p)
        return nums(rng, f"The length of a rectangle is increased by {p}%. By what percent must the width be decreased so that the area does not change?", val,
                    [(F(p), "The same percent of a different amount does not undo the change."), (100 - val, "That is the percent of the width that remains."), (F(p, 2), "The two changes multiply; they do not have to be averaged."), (F(10000, p) if p in (400,) else None, "Divide 1 by the new length factor, then subtract the result from 1."), (val / 2, "Only the width changes, so all of the change must come from it."), (F(100 - p) if p < 100 else None, "Subtracting the percents does not work, because they are taken of different amounts.")],
                    f"The length is multiplied by {n(F(100 + p, 100))}, so the width must be multiplied by its reciprocal, {n(F(100, 100 + p))}. The decrease is 1 − {n(F(100, 100 + p))} = {n(F(p, 100 + p))}, or {pc(val)}.", fmt=pc)
    if form == "back":
        up, down, net = rng.choice([(50, 20, 20), (25, 20, 0), (60, 25, 20), (20, 25, -10), (50, 40, -10), (40, 25, 5), (25, 40, -25), (80, 30, 26), (30, 20, 4), (10, 20, -12), (60, 50, -20), (20, 10, 8)])
        need(net)
        return nums(rng, f"A store raises the price of a coat by {up}%. Later it lowers the new price by k%. The final price is {abs(net)}% {'higher' if net > 0 else 'lower'} than the original price. What is the value of k?", F(down),
                    [(F(up - net), "The two percents are taken of different prices, so they cannot be subtracted."), (F(100 * (up - net), 100), "The second percent is taken of the raised price, not of the original one."), (F(100 - down), "That is the percent of the raised price that remains."), (F(up), "Lowering by the same percent would bring the price below the original one."), (F(abs(net) + down), "Compare the final price with the raised price, not with the original one."), (F(100 * (up - net), 100 + net) if (100 + net) and F(100 * (up - net), 100 + net).denominator <= 3 else None, "Divide the drop by the raised price, not by the final one.")],
                    f"Take an original price of $100. After the increase it is ${100 + up}, and the final price is ${100 + net}. The drop of ${up - net} is {up - net}/{100 + up} = {down}% of the raised price.")
    p, q = rng.choice([10, 20, 25, 30, 40, 50]), rng.choice([10, 20, 25, 30, 40, 50])
    start = rng.choice([200, 400, 500, 800, 1000, 1200, 2000])
    end = F(start * (100 - p) * (100 - q), 10000)
    need(end.denominator == 1, p != q)
    return nums(rng, f"A tank is losing water. In the first week it loses {p}% of its water, and in the second week it loses {q}% of what is left. After the two weeks {n(end)} gallons remain. How many gallons were in the tank at the start?", start,
                [(F(end * 100, 100 - p - q) if p + q < 100 else None, "The second percent is taken of a smaller amount, so the two cannot be added."), (end * (100 + p) * (100 + q) / 10000, "Adding the percents back on takes them of the wrong amounts: divide instead."), (F(end * 100, 100 - q), "That is the amount after the first week."), (F(end * 100, 100 - p), "That undoes only the first week."), (end * 100 * 100 / (p * q), "Divide by the shares that remain, not by the shares that are lost."), (end + F((p + q) * end, 100), "The percents are taken of earlier, larger amounts.")],
                f"After two weeks the share left is {n(F(100 - p, 100))} · {n(F(100 - q, 100))} = {n(F((100 - p) * (100 - q), 10000))}. The start was {n(end)} ÷ {n(F((100 - p) * (100 - q), 10000))} = {n(start)} gallons.", whole=True)


def pp_joint(rng, d):
    x, y, z = rng.sample(["w", "p", "q", "r", "t"], 3)
    e = rng.choice([2, 3])
    f1, s = rng.choice([2, 3, F(1, 2)]), rng.choice([2, 3, F(1, 2)])
    root_law = rng.random() < 0.5
    f2 = s * s if root_law else s                  # how z changes
    y0 = rng.choice([4, 6, 8, 9, 12, 18, 24, 27, 36])
    b0, c0 = rng.randint(2, 6), rng.choice([4, 9, 16]) if root_law else rng.randint(2, 9)
    b1, c1 = b0 * F(f1), c0 * F(f2)
    val = y0 * F(f1) ** e / s
    need(b1.denominator == 1, c1.denominator == 1, val.denominator <= 4, val != y0)
    p, q = ("square", "cube")[e - 2], f"the square root of {z}" if root_law else z
    return nums(rng, f"The quantity {x} varies directly as the {p} of {y} and inversely as {q}. When {y} = {b0} and {z} = {c0}, {x} = {y0}. What is {x} when {y} = {n(b1)} and {z} = {n(c1)}?", val,
                [(y0 * F(f1) ** e * s, "Inversely means that the quantity is divided by that factor, not multiplied."), (y0 * F(f1) / s, f"{x} varies as the {p} of {y}, not as {y} itself."), (y0 * F(f1) ** e / f2 if root_law else y0 * F(f1) ** e / (s * s), f"{x} varies inversely as {q}, " + (f"not as {z} itself." if root_law else f"not as its square.")), (y0 * F(f1) ** e, f"The change in {z} matters too."), (F(y0) / s, f"The change in {y} matters too."), (y0 * F(f1) * e / s, f"The {p} of a factor of {n(f1)} is {n(F(f1) ** e)}, not {n(F(f1) * e)}.")],
                f"{y} is multiplied by {n(f1)}, so its {p} is multiplied by {n(F(f1) ** e)}. " + (f"{z} is multiplied by {n(f2)}, so its square root is multiplied by {n(s)}." if root_law else f"{z} is multiplied by {n(f2)}.") + f" So {x} becomes {y0} · {n(F(f1) ** e)} ÷ {n(s)} = {n(val)}.")


def pp_workers(rng, d):
    w1, d1, j1 = rng.choice([3, 4, 5, 6, 8, 10, 12]), rng.choice([4, 5, 6, 8, 9, 10, 12]), rng.choice([2, 3, 4, 5, 6])
    w2, j2 = rng.choice([2, 3, 4, 5, 6, 8, 9, 10, 12, 15]), rng.choice([3, 4, 5, 6, 7, 8, 9, 10, 12])
    need(w1 != w2, j1 != j2)
    back = rng.random() < 0.4
    who, job = rng.choice([("painters", "apartments"), ("mechanics", "buses"), ("tailors", "costumes"), ("gardeners", "parks"), ("carpenters", "decks")])
    need(*((lo <= F(w1 * d1, j1) <= hi) for name, lo, hi in (("painters", 3, 15), ("mechanics", 3, 12), ("tailors", 2, 10), ("gardeners", 4, 24), ("carpenters", 4, 20)) if name == who))
    days = F(d1 * w1 * j2, j1 * w2)
    need(days.denominator == 1, 2 <= days <= 60)
    lead = f"Working at the same steady rate, {w1} {who} need {d1} days to finish {j1} {job}."
    if back:
        need(days != d1)
        return nums(rng, f"{lead} How many {who} working at that rate are needed to finish {j2} {job} in {days} days?", w2,
                    [(F(w1 * j2, j1), "The number of days has changed too."), (F(w1 * days * j2, d1 * j1), "More days call for fewer people, not more."), (F(w1 * d1, days), f"The number of {job} has changed too."), (F(w1 * j1 * d1, j2 * days), f"More {job} call for more people, not fewer."), (w1 + j2 - j1, "The numbers change in proportion, not by equal differences."), (w2 + 1, f"{w2} are enough: {w2} · {days} = {w2 * int(days)} days of work.")],
                    f"{w1} · {d1} = {w1 * d1} days of work finish {j1} {job}, so {j2} take {w1 * d1} · {n(F(j2, j1))} = {n(F(w1 * d1 * j2, j1))} days of work. Spread over {days} days, that is {w2} {who}.", whole=True)
    return nums(rng, f"{lead} At that rate, how many days do {w2} {who} need to finish {j2} {job}?", days,
                [(F(d1 * j2, j1), f"The number of {who} has changed too."), (F(d1 * w2 * j2, w1 * j1), f"More {who} need fewer days, not more."), (F(d1 * w1, w2), f"The number of {job} has changed too."), (F(d1 * w1 * j1, w2 * j2), f"More {job} take more days, not fewer."), (F(d1 + j2 - j1), "The numbers change in proportion, not by equal differences."), (F(w1 * d1 * j2, j1), f"That is the work in days for one person; divide by {w2}.")],
                f"{w1} · {d1} = {w1 * d1} days of work finish {j1} {job}. {j2} {job} take {w1 * d1} · {n(F(j2, j1))} = {n(F(w1 * d1 * j2, j1))} days of work, and {w2} {who} share it: {n(F(w1 * d1 * j2, j1))} ÷ {w2} = {n(days)}.")


def pp_chain_ratio(rng, d):
    a, b, c, e = rng.randint(2, 7), rng.randint(2, 7), rng.randint(2, 9), rng.randint(2, 9)
    need(math.gcd(a, b) == 1, math.gcd(c, e) == 1, b != c)
    l = math.lcm(b, c)
    A, B, C = a * l // b, l, e * l // c
    k = rng.randint(2, 6)
    total = (A + B + C) * k
    need(total <= 600, len({A, B, C}) == 3, A + B + C <= 80)
    X, Y, Z, item = rng.choice([("oak", "maple", "pine", "trees in a park"), ("red", "blue", "green", "beads in a jar"), ("sedans", "trucks", "vans", "vehicles in a lot"), ("novels", "comics", "atlases", "books on a shelf")])
    one = {"sedans": "sedans", "oak": "oak trees", "red": "red beads", "novels": "novels"}[X]
    two = {"trucks": "trucks", "maple": "maple trees", "blue": "blue beads", "comics": "comics"}[Y]
    three = {"vans": "vans", "pine": "pine trees", "green": "green beads", "atlases": "atlases"}[Z]
    want, name = rng.choice([(C, three), (A, one)])
    naive = F(total * (e if want == C else a), a + b + e)
    return nums(rng, f"The {total} {item} are {one}, {two}, and {three}. The ratio of {one} to {two} is {a}:{b}, and the ratio of {two} to {three} is {c}:{e}. How many {name} are there?", want * k,
                [(naive if naive.denominator == 1 else round(naive), f"The {two} have the number {b} in one ratio and {c} in the other; write both ratios with the same number first."), (B * k, f"That is the number of {two}."), ((A if want == C else C) * k, f"That is the number of {one if want == C else three}."), (want * (k + 1), f"Divide {total} by {A + B + C}, the sum of the three parts."), (total - want * k, f"That is the number of all the others."), (F(total * want, A + B + C + want) if F(total * want, A + B + C + want).denominator == 1 else None, "Each kind counts once in the total."), (F(total, 3) if total % 3 == 0 else None, "The three kinds are not equally common.")],
                f"Write both ratios with the same number for the {two}: {a}:{b} = {A}:{B} and {c}:{e} = {B}:{C}. So the three are in the ratio {A}:{B}:{C}, {A + B + C} parts in all. One part is {total} ÷ {A + B + C} = {k}, and the {name} are {want} · {k} = {want * k}.", whole=True)


def pp_map_density(rng, d):
    s, area, dens = rng.choice([2, 3, 4, 5, 6, 8, 10, 12]), rng.choice([F(3, 2), F(5, 2), F(2), F(3), F(4), F(7, 2), F(5), F(6), F(9, 2)]), rng.choice([15, 20, 25, 30, 40, 50, 60, 80, 120])
    real = area * s * s
    people = real * dens
    need(people.denominator == 1, people <= 60000, people >= 500)
    back = rng.random() < 0.5
    town = rng.choice(["A county", "A forest district", "An island", "A valley"])
    if back:
        return nums(rng, f"On a map, 1 inch represents {s} miles. {town} has an area of {n(float(area))} square inches on the map, and {n(people)} people live there. On average, how many people live there per square mile?", dens,
                    [(people / (area * s), f"A square inch on the map is {s} miles by {s} miles, or {s * s} square miles."), (people / area, "That is the number of people per square inch of the map."), (F(people, s * s), "Divide by the area on the map as well."), (F(dens * s * s), f"Divide by {s * s} for the scale."), (F(dens * area), "The area on the map has been left out of the division.")],
                    f"Each square inch stands for {s}² = {s * s} square miles, so the area is {n(float(area))} · {s * s} = {n(float(real))} square miles. {n(people)} ÷ {n(float(real))} = {dens} people per square mile.", whole=True)
    return nums(rng, f"On a map, 1 inch represents {s} miles. {town} has an area of {n(float(area))} square inches on the map, and on average {dens} people live there per square mile. How many people live there?", people,
                [(area * s * dens, f"A square inch on the map is {s} miles by {s} miles, or {s * s} square miles."), (area * dens, "The area on the map has to be changed to square miles."), (area * area * s * s * dens, "The scale is squared, not the area on the map."), (real, "That is the number of square miles; multiply by the people per square mile."), (area * 2 * s * dens, f"The square of {s} is {s * s}, not {2 * s}."), (area * s * s * s * dens, f"An area uses the scale twice, not three times.")],
                f"Each square inch stands for {s}² = {s * s} square miles, so the area is {n(float(area))} · {s * s} = {n(float(real))} square miles. With {dens} people on each, {n(float(real))} · {dens} = {n(people)} people live there.", whole=True)


# --------------------------------------------------------------------------- #
# Which structures each skill asks
# --------------------------------------------------------------------------- #
SKILLS = {
    "number_properties": [np_remainder, np_common_remainder, np_perfect_cube, np_units_digit, np_must_be_true],
    "exponents_radicals": [ex_same_base, ex_root_unknown, ex_nested_root, ex_compare_powers],
    "complex_numbers": [cx_real_product, cx_solve_division, cx_root_coefficients, cx_power_sums],
    "matrices_vectors": [mv_commute, mv_singular_twice, mv_product_size, mv_combination, mv_opposite],
    "linear_equations": [le_identity, le_axis_triangle, le_candles],
    "linear_inequalities": [li_which_order, li_extreme_value, li_count_pairs, li_best_mix],
    "systems_of_equations": [sys_concurrent, sys_pairs, sys_digits, sys_three_prices],
    "word_problems": [wp_pump_stops, wp_current, wp_replace, wp_shared_cost],
    "absolute_value": [ab_two_distances, ab_extraneous, ab_fahrenheit, ab_ring],
    "polynomials": [po_two_factors, po_middle_term, po_sum_product, po_double_zero],
    "nonlinear_equations": [ne_solve_for, ne_chord, ne_two_radicals, ne_reciprocal],
    "functions": [fn_piecewise, fn_inner_input, fn_table_inverse, fn_domain_count, fn_range_transform, fn_graph_composition],
    "quadratics": [qu_best_price, qu_symmetry, qu_discriminant_range, qu_root_ratio],
    "exponential": [ep_catch_up, ep_rescale, ep_two_points, ep_half_life],
    "sequences": [sq_sum_formula, sq_make_geometric, sq_bounce, sq_cycle],
    "logarithms": [lg_in_terms, lg_extraneous, lg_two_bases, lg_scale],
    "area_volume": [av_cone_water, av_similar_solids, av_walkway, av_inside, av_faces],
    "circles": [ci_three_tangent, ci_parallel_chords, ci_cone, ci_leftover, ci_arc_triangle],
    "right_triangles": [rt_unknown_sides, rt_altitude_special, rt_ladder, rt_altitude_parts],
    "trigonometry": [tr_two_elevations, tr_sum_square, tr_area_angle, tr_tangent_area],
    "trig_functions": [tf_law_of_cosines, tf_law_of_sines, tf_sinusoid_fit, tf_count_solutions],
    "angles_polygons": [an_two_polygons, an_isosceles_chain, an_bisectors, an_missing_angle],
    "coordinate_geometry": [cg_ellipse, cg_equidistant, cg_shortest_path, cg_circle_chord, cg_fourth_vertex],
    "statistics": [st_greatest_value, st_removed, st_missing_count, st_linear_change],
    "probability": [pr_committee, pr_fair_game, pr_seating, pr_digits, pr_at_least_one],
    "data_analysis": [da_overall_percent, da_trip_graph, da_interval_median],
    "two_way_tables": [tw_independent, tw_reverse, tw_add_to_reach],
    "scatterplots": [sp_farthest, sp_change_units, sp_two_models],
    "ratios_percentages_units": [ra_area_rates, ra_wheel, ra_percent_unknown],
    "proportions": [pp_joint, pp_workers, pp_chain_ratio, pp_map_density],
}

hard("act", *((skill, fn, EACH) for skill, structures in SKILLS.items() for fn in structures))
