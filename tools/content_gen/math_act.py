"""ACT Math skills beyond the SAT's: number properties, coordinate geometry, angles and
polygons, sequences, logarithms and complex numbers, and a few topics of ACT's own list
(docs/fact-checks/v321-act-math.md) that no other module asks.

Same ``FAMILIES`` contract as math_gen.py. The ACT has no typed answers, so every family here
is multiple choice. ``_nums`` and ``_texts`` pick three wrong answers from those a family lists
and spread the place of the right one, by size or by length. Every wrong answer is the result
of a mistake that its note names; none is a filler, and a draw with fewer than three is made
again. The angle families are also drawn by the SAT and the PSATs, the sequence and logarithm
families by AP Precalculus.
"""
from __future__ import annotations

import itertools
import math
import random
from fractions import Fraction

from . import util
from .ap_core import Degenerate, retrying, sub, sup
from .math_gen import NAMES, _dispatch, _lin, _m, _pm, _poly_str, _pyth_triple, _radical_value, _table
from .util import (bracket as _br, count as _count, joined as _joined, mc, num_str, ordinal as _ordinal,
                   pad_numeric_distractors, plugged as _plugged, shifted as _sh, shuffle_with_correct, term as _t)

F = Fraction

SUBSKILLS = {
    "number_properties": ["factors_multiples", "primes", "integer_reasoning",
                          "order_of_operations", "scientific_notation", "fraction_decimal_percent"],
    "coordinate_geometry": ["distance_midpoint", "circle_equation", "parallel_perpendicular", "points_on_lines"],
    "angles_polygons": ["parallel_lines", "triangle_angles", "polygon_angles"],
    "sequences": ["arithmetic", "geometric", "series", "recursive"],
    "logarithms": ["evaluate", "convert_forms", "properties", "solve_exponential"],
    "complex_numbers": ["powers_of_i", "arithmetic", "conjugate_modulus"],
}

_PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]


# --------------------------------------------------------------------------- #
# Building a question
# --------------------------------------------------------------------------- #
def _need(*conditions):
    """Draw again unless every condition holds."""
    if not all(conditions):
        raise Degenerate("draw again")


def _n(v):
    """A number as an option prints it: "1,250", "−3/4", "0.45"."""
    if isinstance(v, float):
        v = F(str(round(v, 6)))
        s = f"{float(v):,.6f}".rstrip("0").rstrip(".")
        return s.replace("-", "−")
    v = F(v)
    return (f"{v.numerator:,}" if v.denominator == 1 else f"{v.numerator}/{v.denominator}").replace("-", "−")


def _spread(rng, right, wrong, key, count):
    """``count`` of ``wrong``, best first, with the place of the right answer (by ``key``) spread
    evenly. Ties count for either side."""
    below = [w for w in wrong if key(w) < right]
    above = [w for w in wrong if key(w) > right]
    level = [w for w in wrong if key(w) == right]
    target = rng.randrange(count + 1)
    ways = [(b, a) for b in range(count + 1) for a in range(count + 1) if b <= len(below) and a <= len(above) and 0 <= count - a - b <= len(level)]
    b, a = min(ways, key=lambda w: (abs(w[0] - target) + abs(w[1] - count + target), w))
    return below[:b] + above[:a] + level[:count - a - b]


def _item(rng, prompt, right, picked, why, *, sub, tags, est, qtype, verify, stim=None):
    options, place, notes = shuffle_with_correct(rng, (right, "Correct."), picked)
    return mc(prompt, options, place, notes, subskill=sub, explanation=why, qtype=qtype, est=est, tags=list(tags),
              stimulus=stim, verify=verify or right)


def _nums(rng, prompt, val, wrong, why, *, sub, tags, est=75, fmt=_n, signed=False, zero=False, qtype="multiple_choice",
          verify=None, stim=None):
    """A question whose options are numbers. ``wrong`` holds ``(value, note)`` pairs. Left out are values that
    repeat another or rule themselves out: below zero, unless ``signed``; zero, unless ``zero``; with an unwieldy
    denominator; and a second fraction beside a whole answer."""
    kept, taken, shown = [], [val], {fmt(val)}
    whole, broken = F(val).denominator == 1, 0
    for v, note in wrong:
        if v is None or note is None or (not signed and v < 0) or (v == 0 and not (zero or signed)):
            continue
        if isinstance(v, F) and v.denominator > 1:
            if v.denominator > max(12, 2 * F(val).denominator) or (whole and broken):
                continue
        if fmt(v) in shown or any(abs(float(v) - float(t)) < 1e-9 for t in taken):
            continue
        broken += F(v).denominator > 1
        taken.append(v)
        shown.add(fmt(v))
        kept.append((v, note))
    need = util.OPTION_COUNT - 1
    if len(kept) < 3:
        raise Degenerate("too few different wrong answers")
    picked = [(fmt(v), note) for v, note in _spread(rng, val, kept, lambda w: w[0], min(need, len(kept)))]
    if need == 4 and len(picked) < 4:                 # five options are no longer used by any exam
        picked = pad_numeric_distractors(rng, val, picked, need, fmt)
    return _item(rng, prompt, fmt(val), picked, why, sub=sub, tags=tags, est=est, qtype=qtype, verify=verify, stim=stim)


def _texts(rng, prompt, right, wrong, why, *, sub, tags, est=75, qtype="multiple_choice", verify=None, stim=None):
    """A question whose options are expressions or statements; the length of the right one is spread."""
    kept, seen = [], {right, _radical_value(right)} - {None}
    for w, note in wrong:
        if w is None or note is None or w in seen or _radical_value(w) in seen:
            continue
        seen |= {w, _radical_value(w)} - {None}
        kept.append((w, note))
    if len(kept) < 3:
        raise Degenerate("too few different wrong answers")
    picked = _spread(rng, len(right), kept, lambda w: len(w[0]), min(util.OPTION_COUNT - 1, len(kept)))
    return _item(rng, prompt, right, picked, why, sub=sub, tags=tags, est=est, qtype=qtype, verify=verify, stim=stim)


def _always(rng, prompt, pool, cases, ok, say, why, *, names="n", sub, tags, est=80):
    """"Which must be ...?" ``pool`` holds ``(text, function, reason)``. The right answer meets ``ok`` in every
    case. The note of a wrong one shows the first case in which it fails, worked out here."""
    names = names.split()
    kept, seen = [], set()
    for text, f, reason in pool:
        if text not in seen:
            seen.add(text)
            kept.append((text, f, reason))
    fits = [p for p in kept if all(ok(p[1](*c)) for c in cases)]
    right, _f, reason = rng.choice(fits)
    wrong = []
    for text, f, _r in kept:
        bad = next((c for c in cases if not ok(f(*c))), None)
        if bad is not None:
            at = " and ".join(f"{name} = {_m(v)}" for name, v in zip(names, bad))
            wrong.append((text, f"For {at} this is {_n(f(*bad))}, which is {say(f(*bad))}."))
    rng.shuffle(wrong)
    return _texts(rng, prompt, right, wrong, why.format(right=right, reason=reason), sub=sub, tags=tags, est=est)


def _nz(rng, lo, hi, *but):
    """An integer from lo to hi, not zero and none of ``but``."""
    return rng.choice([v for v in range(lo, hi + 1) if v and v not in but])


def _pt(x, y):
    return f"({_m(x)}, {_m(y)})"


def _index(n):
    """The index of a term: "₁₂"."""
    return sub(n)


def _ln(base):
    """"log₂", and "log" for base 10."""
    return "log" if base == 10 else f"log{sub(base)}"


def _root(square):
    """√square in simplest form: "5", "√13", "2√5"."""
    k = max(d for d in range(1, math.isqrt(square) + 1) if square % (d * d) == 0)
    rest = square // (k * k)
    return str(k) if rest == 1 else f"{k if k > 1 else ''}√{rest}"


def _factors(n):
    return [k for k in range(1, n + 1) if n % k == 0]


def _prime_factors(n):
    out, p = [], 2
    while p * p <= n:
        while n % p == 0:
            out.append(p)
            n //= p
        p += 1
    if n > 1:
        out.append(n)
    return out


def _powered(primes):
    """"2³ · 5" from [2, 2, 2, 5]."""
    return " · ".join(f"{p}{sup(k) if (k := primes.count(p)) > 1 else ''}" for p in sorted(set(primes)))


def _and(items):
    items = [str(i) for i in items]
    return items[0] if len(items) == 1 else " and ".join(items) if len(items) == 2 else ", ".join(items[:-1]) + ", and " + items[-1]


# --------------------------------------------------------------------------- #
# number_properties
# --------------------------------------------------------------------------- #
@retrying
def np_gcf_lcm(rng, d):
    """Greatest common factor and least common multiple: of two numbers, in a situation, and from each other."""
    tags, sub = ["number", "gcf-lcm"], "factors_multiples"
    if d == "easy":
        g = rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 12])
        p, q = rng.sample([2, 3, 4, 5, 7, 9, 11], 2)
        _need(math.gcd(p, q) == 1)
        a, b = sorted((g * p, g * q))
        if rng.random() < 0.5:
            less = max(k for k in _factors(g) if k < g)
            return _nums(rng, f"What is the greatest common factor of {a} and {b}?", g, [
                (less if less > 1 else None, f"{less} divides both numbers, but {g} does too, and it is greater."),
                (g * p * q, f"That is the least common multiple of {a} and {b}."),
                (a, f"{a} divides itself but does not divide {b}."),
                (a // g, f"That is {a} ÷ {g}. It does not divide {b}." if b % (a // g) else None),
                (2 * g, f"{2 * g} does not divide both numbers."),
                (b - a, f"The difference of the numbers, {b - a}, does not divide both of them." if a % (b - a) else None)],
                f"{a} = {g} · {a // g} and {b} = {g} · {b // g}. {a // g} and {b // g} have no common factor greater than 1, so the greatest common factor is {g}.", sub=sub, tags=tags, est=65)
        val = g * p * q
        return _nums(rng, f"What is the least common multiple of {a} and {b}?", val, [
            (a * b, f"The product is a common multiple, but {_n(val)} is a smaller one."),
            (g, f"That is the greatest common factor of {a} and {b}."),
            (2 * val, f"That is a common multiple, but {_n(val)} is a smaller one."),
            (b, f"{b} is a multiple of itself but not of {a}."),
            (a + b, "The sum of two numbers is not, in general, a multiple of both."),
            (val - b if (val - b) % a else None, f"That is a multiple of {b} but not of {a}.")],
            f"{a} = {g} · {a // g} and {b} = {g} · {b // g}. A common multiple needs the factors {g}, {a // g}, and {b // g}, so the least one is {g} · {a // g} · {b // g} = {_n(val)}.", sub=sub, tags=tags, est=70)
    if d == "medium":
        if rng.random() < 0.5:
            pool, prompt, unit = rng.choice([
                (range(8, 31), "Two buses leave a station at the same time. One comes back and leaves again every {a} minutes, and the other every {b} minutes. In how many minutes will the two buses next leave together?", "minutes"),
                (range(4, 21), "A red light blinks every {a} seconds, and a blue light blinks every {b} seconds. They have just blinked together. In how many seconds will they next blink together?", "seconds"),
                (range(4, 16), "One runner circles a small track every {a} minutes, and another circles it every {b} minutes. They start together at the same line. In how many minutes will they next cross that line together?", "minutes")])
            a, b = sorted(rng.sample(list(pool), 2))
            val = math.lcm(a, b)
            _need(val not in (a * b, b), val <= 240)
            return _nums(rng, prompt.format(a=a, b=b), val, [
                (a * b, f"They are together then, but not for the first time: {val} is a smaller multiple of both {a} and {b}."),
                (math.gcd(a, b), "That is the greatest common factor. The time has to be a multiple of both numbers."),
                (a + b, "The sum of the two times is not a multiple of either one."),
                (b, f"After {b} {unit} only one of the two is back at its start."),
                (2 * val, f"That is the second time they are together."),
                (b - a, "That is only how far apart the two are after one round.")],
                f"The time must be a multiple of both {a} and {b}. The least common multiple is {val}, since {val} = {a} · {val // a} = {b} · {val // b}.", sub=sub, tags=tags, est=85)
        g = rng.choice([4, 6, 8, 9, 10, 12, 14, 15, 16, 18])
        p, q = sorted(rng.sample(range(2, 9), 2))
        _need(math.gcd(p, q) == 1)
        a, b = g * p, g * q
        one, two, group = rng.choice([("roses", "tulips", "bouquets"), ("oranges", "apples", "gift baskets"), ("pencils", "erasers", "supply bags"), ("cookies", "brownies", "plates")])
        less = max(k for k in _factors(g) if k < g)
        maker = {"bouquets": "A florist", "gift baskets": "A shop", "supply bags": "A teacher", "plates": "A baker"}[group]
        return _nums(rng, f"{maker} has {a} {one} and {b} {two} and wants to use all of them to make identical {group}. What is the greatest number of {group} that can be made?", g, [
            (less, f"{less} identical {group} are possible, but {g} are possible too."),
            (p + q, f"That is the number of items in each of the {g} {group}."),
            (math.lcm(a, b), f"That is the least common multiple. The number of {group} must divide both {a} and {b}."),
            (a, f"With {a} {group} the {b} {two} could not be shared equally." if b % a else None),
            (b - a, f"The difference of the two numbers does not divide both of them." if a % (b - a) else None),
            (q, f"That is the number of {two} in each of the {g} {group}." if q != g else None)],
            f"The number of {group} must divide both {a} and {b}. The greatest common factor of {a} and {b} is {g}, so there can be {g} {group}, each with {_count(p, one)} and {_count(q, two)}.", sub=sub, tags=tags, est=85)
    form = rng.randrange(3)
    if form == 0:
        g, (p, q) = rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 12]), rng.choice([(2, 3), (2, 5), (3, 4), (3, 5), (4, 5), (2, 7), (3, 7), (5, 6), (4, 7), (5, 7), (5, 8)])
        a, b = (g * p, g * q) if rng.random() < 0.5 else (g * q, g * p)
        big = g * p * q
        return _nums(rng, f"The greatest common factor of two positive integers is {g}, and their least common multiple is {big}. If one of the integers is {a}, what is the other?", b, [
            (F(big, a), f"That is {big} ÷ {a}. The other integer also contains the common factor {g}."),
            (F(big, g), f"That is {big} ÷ {g}. It does not have to be one of the two integers."),
            (big - a, f"The product of the integers equals {g} · {big}. Their sum is not {big}."),
            (g * a if g * a != big else None, f"The other integer divides {big}, and {g * a} does not." if big % (g * a) else f"With {g * a} the least common multiple would not be {big}."),
            (big, f"With {big} as the other integer, the greatest common factor would be {a}.")],
            f"For two positive integers, the greatest common factor times the least common multiple equals the product of the integers: {g} · {big} = {_n(g * big)}. The other integer is {_n(g * big)} ÷ {a} = {b}.", sub=sub, tags=tags, est=100, qtype="multi_step_math")
    if form == 1:
        a, b = sorted(rng.sample([4, 6, 8, 9, 10, 12, 14, 15, 16, 18, 20, 24], 2))
        l = math.lcm(a, b)
        _need(l not in (a * b, b), l <= 144)
        minutes = rng.choice([v for v in (5, 6, 8, 10, 12, 15, 20) if 4 <= 60 * v // l])
        val = 60 * minutes // l
        thing = rng.choice([("Two warning lights", "flash", "flashes"), ("Two machines", "beep", "beeps")])
        return _nums(rng, f"{thing[0]} start with a {thing[1]} at the same moment. After that, one {thing[2]} every {a} seconds and the other every {b} seconds. In the {minutes} minutes that follow the start, how many times do both {thing[1]} together?", val, [
            (60 * minutes // (a * b), f"They are together every {l} seconds, not only every {a} · {b} = {a * b} seconds."),
            (60 * minutes // b, f"That is how often the slower one {thing[2]}. The other does not {thing[1]} each of those times."),
            (60 * minutes // a, f"That is how often the faster one {thing[2]}. The other does not {thing[1]} each of those times."),
            (60 // l if 60 // l else None, "That is the number for the first minute only."),
            (val + 1, "The question counts the time after the start, so the start itself is left out."),
            (60 * minutes // (a + b), "Adding the two times does not give a time at which both happen.")],
            f"The two are together every {l} seconds, the least common multiple of {a} and {b}. {minutes} minutes are {60 * minutes} seconds, and {f'{60 * minutes} ÷ {l} = {val}' if (60 * minutes) % l == 0 else f'{l} goes into {60 * minutes} {val} times, with some seconds left over'}. So it happens {val} times.", sub=sub, tags=tags, est=100, qtype="multi_step_math")
    x, y, z = sorted(rng.sample([6, 8, 9, 10, 12, 14, 15, 16, 18, 20, 21, 24, 25, 28, 30, 36, 40, 45], 3))
    val = math.lcm(x, y, z)
    _need(val <= 720, val != math.lcm(y, z), val != z)
    pairs = [(math.lcm(y, z), x), (math.lcm(x, z), y), (math.lcm(x, y), z)]
    return _nums(rng, f"What is the least positive integer that is a multiple of {x}, {y}, and {z}?", val, [
        *((v, f"That is a multiple of the other two numbers, but not of {w}.") for v, w in pairs),
        (2 * val, f"That is a common multiple, but {_n(val)} is a smaller one."),
        (x * y * z, f"The product is a common multiple, but {_n(val)} is a smaller one."),
        (math.gcd(x, y, z), "That is the greatest common factor of the three numbers."),
        (x + y + z, "The sum of the numbers is not a multiple of all of them." if any((x + y + z) % v for v in (x, y, z)) else None)],
        f"Write each number as a product of primes: {x} = {_powered(_prime_factors(x))}, {y} = {_powered(_prime_factors(y))}, {z} = {_powered(_prime_factors(z))}. Take the highest power of each prime: {_powered(_prime_factors(val))} = {_n(val)}.", sub=sub, tags=tags, est=95)


@retrying
def np_primes_factors(rng, d):
    """Prime factorization and largest prime factor (easy), counting factors (medium: by listing; hard: from the
    exponents, all of them or only some)."""
    tags = ["number", "factors"]
    if d == "easy":
        n = rng.choice([v for v in range(12, 200) if len(_prime_factors(v)) >= 2 and max(_prime_factors(v)) <= 23 and len(set(_prime_factors(v))) >= 2])
        pf = _prime_factors(n)
        if rng.random() < 0.5:
            top, second = max(pf), max(_factors(n)[:-1])
            other = next(p for p in _PRIMES if p > top and n % p)
            return _nums(rng, f"What is the greatest prime factor of {n}?", top, [
                (second if second not in _PRIMES else None, f"{second} is a factor of {n}, but it is not prime."),
                (min(pf), f"{min(pf)} is a prime factor of {n}, but {top} is greater."),
                (n // min(set(pf) - {top}) if n // min(set(pf) - {top}) not in _PRIMES else None, f"{n // min(set(pf) - {top})} is a factor of {n}, but it is not prime."),
                (other, f"{other} is prime, but it is not a factor of {n}."),
                (n, f"{n} is a factor of itself, but it is not prime."),
                (sorted(set(pf))[-2] if len(set(pf)) > 2 else None, f"That is a prime factor of {n}, but {top} is greater."),
                (sum(pf), f"That is the sum of the prime factors.")],
                f"{n} = {_powered(pf)}. The greatest prime in this product is {top}.", sub="primes", tags=["number", "primes"], est=60)
        right = _powered(pf)
        single = [p for p in sorted(set(pf)) if pf.count(p) > 1]
        a = next(k for k in _factors(n) if 1 < k and (n // k) not in _PRIMES or 1 < k < n)
        wrong = [(f"{a} · {n // a}", f"The product is {n}, but {_and(v for v in (a, n // a) if v not in _PRIMES)} {'is' if sum(v not in _PRIMES for v in {a, n // a}) == 1 else 'are'} not prime.") if not (a in _PRIMES and n // a in _PRIMES) else (None, ""),
                 (_powered(sorted(set(pf))) if single else None, f"That product is {math.prod(set(pf))}, not {n}: {'one prime is' if len(single) == 1 else 'some primes are'} used more than once."),
                 (f"1 · {n}", f"The product is {n}, but neither 1 nor {n} is prime.")]
        for p in sorted(set(pf)):
            swapped = sorted([*pf[:pf.index(p)], next(v for v in _PRIMES if v > p), *pf[pf.index(p) + 1:]])
            wrong.append((_powered(swapped), f"That product is {_n(math.prod(swapped))}, not {n}."))
            more = sorted([*pf, p])
            wrong.append((_powered(more), f"That product is {_n(math.prod(more))}, not {n}: there is one factor {p} too many."))
        return _texts(rng, f"Which of the following is the prime factorization of {n}?", right, wrong,
                      f"Divide by primes until only primes are left: {' · '.join(map(str, pf))} = {n}" + (f", which is written {right}." if right != " · ".join(map(str, pf)) else "."), sub="primes", tags=["number", "primes"], est=65)
    if d == "medium":
        n = rng.choice([v for v in range(12, 160) if 6 <= len(_factors(v)) <= 12])
        fs = _factors(n)
        prompt = rng.choice([f"How many positive integers are factors of {n}?", f"How many positive factors does {n} have?"])
        return _nums(rng, prompt, len(fs), [
            (len(fs) - 1, f"That leaves out one factor. Both 1 and {n} count."),
            (len(fs) - 2, f"That leaves out 1 and {n}, which are factors too."),
            (len(_prime_factors(n)), f"That is the number of primes in {n} = {_powered(_prime_factors(n))}. Products of those primes are factors too."),
            (len(set(_prime_factors(n))), "That counts only the different prime factors."),
            (2 * len(fs), "Each pair of factors has been counted twice."),
            (len(fs) + 1, f"The square root of {n} is a whole number, so it pairs with itself and counts once." if math.isqrt(n) ** 2 == n else None),
            (len(fs) + 2, f"The complete list has {len(fs)} numbers: {', '.join(map(str, fs))}.")],
            f"The factors of {n} are {_and(fs)}. There are {len(fs)}.", sub="factors_multiples", tags=tags, est=80)
    p, q = sorted(rng.sample(_PRIMES[:6], 2))
    a, b = rng.randint(2, 6), rng.randint(1, 5)
    n = f"{p}{sup(a)} · {q}{sup(b) if b > 1 else ''}"
    total = (a + 1) * (b + 1)
    if rng.random() < 0.5:
        return _nums(rng, f"If n = {n}, how many positive factors does n have?", total, [
            (a * b if a * b > 1 else None, "The exponent of a prime in a factor can also be 0, so each exponent gives one more choice."),
            (a + b, "That is the number of primes in the product, not the number of factors."),
            (total - 1, "1 is a factor too, and so is n itself."),
            (total - 2, "1 and n itself are factors too."),
            (a + b + 2, f"Multiply the numbers of choices, {a + 1} and {b + 1}; do not add them."),
            (4, "Each prime can be used more than once, so there are more than two choices for it."),
            ((a + 1) * b if b > 1 else None, f"The exponent of {q} can also be 0.")],
            f"A factor of n is {p}ˣ · {q}ʸ. The exponent of {p} can be 0 to {a}, which is {a + 1} choices, and that of {q} can be 0 to {b}, which is {b + 1}. There are {a + 1} · {b + 1} = {total} factors.", sub="primes", tags=tags, est=95)
    which = rng.choice([p, q])
    k, other = (a, b) if which == p else (b, a)
    val = k * (other + 1)
    return _nums(rng, f"If n = {n}, how many of the positive factors of n are multiples of {which}?", val, [
        (total, "That is the number of all the positive factors of n."),
        (other + 1, f"That is the number of factors that are not multiples of {which}."),
        (k, f"The other prime, {q if which == p else p}, can be part of the factor too."),
        ((k + 1) * other, f"In a multiple of {which} the exponent of {which} is at least 1; the other exponent may be 0."),
        (k * other, "The exponent of the other prime may be 0 as well."),
        (val - 1, "n itself is one of its factors.")],
        f"In a multiple of {which} the exponent of {which} is at least 1, so it can be 1 to {k}: {_count(k, 'choices')}. The other exponent can be 0 to {other}: {other + 1} choices. That makes {k} · {other + 1} = {val} factors.", sub="primes", tags=tags, est=105, qtype="multi_step_math")


def _parity(v):
    return "even" if v % 2 == 0 else "odd"


@retrying
def np_parity(rng, d):
    """Even and odd numbers, and what always divides an expression."""
    tags, sub = ["number", "parity"], "integer_reasoning"
    if d == "easy":
        given, want = rng.choice(["even", "odd"]), rng.choice(["even", "odd"])
        cases = [(v,) for v in ((2, 4, 6, 8) if given == "even" else (1, 3, 5, 7))]
        pool = []
        for k, square, c in itertools.product((1, 2, 3, 4, 5), (False, True), range(0, 10)):
            if k == 1 and not square and c == 0 or square and k > 2:
                continue
            body = _t(k, "n²" if square else "n")
            text = _joined(body, c)
            part = "even" if given == "even" or k % 2 == 0 else "odd"
            pool.append((text, (lambda n, k=k, s=square, c=c: k * (n * n if s else n) + c),
                         (f"n is {given}." if body == "n" else f"When n is {given}, {body} is {part}.") + (f" Adding {c}, an {_parity(c)} number, gives an {'even' if (part == 'odd') == bool(c % 2) else 'odd'} number." if c else "")))
        pool = rng.sample(pool, 26)
        return _always(rng, f"If n is an {given} integer, which of the following must be an {want} integer?", pool, cases,
                       lambda v: _parity(v) == want, _parity, "{reason} So {right} is always " + want + ".", sub=sub, tags=tags, est=65)
    if d == "medium":
        a, b = rng.randint(2, 9), rng.randint(2, 9)
        _need(a % 2 or b % 2)
        odd = rng.random() < 0.5
        word = "odd" if odd else "even"
        lead = f"If x and y are integers and {a}x + {b}y is {word}, which of the following must be true?"
        cases = [(x, y) for x in range(4) for y in range(4) if (a * x + b * y) % 2 == odd]
        claims = [("x is even", lambda x, y: x % 2 == 0), ("x is odd", lambda x, y: x % 2 == 1), ("y is even", lambda x, y: y % 2 == 0), ("y is odd", lambda x, y: y % 2 == 1),
                  ("x and y are both odd", lambda x, y: x % 2 and y % 2), ("x and y are both even", lambda x, y: not (x % 2 or y % 2)),
                  ("Exactly one of x and y is odd", lambda x, y: (x + y) % 2 == 1), ("x and y are both even or both odd", lambda x, y: (x + y) % 2 == 0)]
        claims = [(t[0].upper() + t[1:] if t[0] == "E" else t, f) for t, f in claims]
        true = [c for c in claims if all(c[1](*k) for k in cases)]
        right = true[0][0]
        wrong = []
        for text, f in claims:
            bad = next((c for c in cases if not f(*c)), None)
            if bad:
                wrong.append((text, f"It can fail: with x = {bad[0]} and y = {bad[1]}, {a}x + {b}y = {a * bad[0] + b * bad[1]}, which is {word}."))
        rng.shuffle(wrong)
        if a % 2 and b % 2:
            why = f"{a} and {b} are odd, so {a}x is odd exactly when x is odd, and {b}y is odd exactly when y is odd. The sum is {word} when " + ("one of the two is odd and the other is even." if odd else "both are odd or both are even.")
        else:
            free, tied, k, j = ("x", "y", a, b) if a % 2 == 0 else ("y", "x", b, a)
            why = f"{k}{free} is even for every integer {free}, so {j}{tied} must be {word} to make the sum {word}. Since {j} is odd, {tied} must be {word}. {free} can be even or odd."
        return _texts(rng, lead, right, wrong, why, sub=sub, tags=tags, est=80)
    n1, n2, n3 = (lambda n: n), (lambda n: n + 1), (lambda n: n + 2)
    k = rng.choice([2, 3, 4, 6])
    pool = [("n(n + 1)", lambda n: n * (n + 1), {2}), ("n² + n", lambda n: n * n + n, {2}), ("n² − n", lambda n: n * n - n, {2}), ("n² + 3n", lambda n: n * n + 3 * n, {2}),
            ("(n + 1)(n + 2)", lambda n: (n + 1) * (n + 2), {2}), ("n² + n + 2", lambda n: n * n + n + 2, {2}),
            ("n(n + 1)(n + 2)", lambda n: n * (n + 1) * (n + 2), {2, 3, 6}), ("n³ − n", lambda n: n ** 3 - n, {2, 3, 6}), ("(n − 1)n(n + 1)", lambda n: (n - 1) * n * (n + 1), {2, 3, 6}), ("n³ + 2n", lambda n: n ** 3 + 2 * n, {3}), ("n³ + 5n", lambda n: n ** 3 + 5 * n, {2, 3, 6}),
            ("(n + 1)² − (n − 1)²", lambda n: 4 * n, {2, 4}), ("2n(n + 1)", lambda n: 2 * n * (n + 1), {2, 4}), ("(2n)(2n + 2)", lambda n: 2 * n * (2 * n + 2), {2, 4}), ("(2n + 1)² − 1", lambda n: (2 * n + 1) ** 2 - 1, {2, 4}), ("(2n + 1)² + 3", lambda n: (2 * n + 1) ** 2 + 3, {2, 4}), ("(3n + 1) + (3n + 2)", lambda n: 6 * n + 3, {3}), ("3n(n + 1)", lambda n: 3 * n * (n + 1), {2, 3, 6}),
            ("n(n + 2)", lambda n: n * (n + 2), set()), ("n² + n + 1", lambda n: n * n + n + 1, set()), ("(n + 1)(n + 3)", lambda n: (n + 1) * (n + 3), set()), ("n² + 1", lambda n: n * n + 1, set()), ("2n(n + 2)", lambda n: 2 * n * (n + 2), {2}), ("n² + 4n + 4", lambda n: (n + 2) ** 2, set()), ("n³ + 1", lambda n: n ** 3 + 1, set()), ("(2n + 1)(2n + 3)", lambda n: (2 * n + 1) * (2 * n + 3), set()), ("3n² + 2", lambda n: 3 * n * n + 2, set()), ("6n + 2", lambda n: 6 * n + 2, {2})]
    say = {"n(n + 1)": "It is the product of two consecutive integers, and one of them is even.", "n² + n": "It factors as n(n + 1), the product of two consecutive integers, and one of them is even.",
           "n² − n": "It factors as n(n − 1), the product of two consecutive integers, and one of them is even.", "n² + 3n": "It factors as n(n + 3). One of n and n + 3 is even, because they are 3 apart.",
           "(n + 1)(n + 2)": "It is the product of two consecutive integers, and one of them is even.", "n² + n + 2": "n² + n = n(n + 1) is the product of two consecutive integers, so it is even, and adding 2 leaves it even.",
           "n(n + 1)(n + 2)": "Among three consecutive integers, one is a multiple of 3 and at least one is even.", "n³ − n": "It factors as (n − 1)n(n + 1). Among three consecutive integers, one is a multiple of 3 and at least one is even.",
           "(n − 1)n(n + 1)": "Among three consecutive integers, one is a multiple of 3 and at least one is even.", "n³ + 2n": "It equals (n³ − n) + 3n. n³ − n = (n − 1)n(n + 1) is a multiple of 3, and so is 3n.", "n³ + 5n": "It equals (n³ − n) + 6n. n³ − n = (n − 1)n(n + 1) is a multiple of both 2 and 3, and so is 6n.",
           "(n + 1)² − (n − 1)²": "Multiplied out, it is (n² + 2n + 1) − (n² − 2n + 1) = 4n.", "2n(n + 1)": "n(n + 1) is the product of two consecutive integers, so it is even, and 2 times an even number is a multiple of 4.",
           "(2n)(2n + 2)": "It is the product of two even numbers, 4n(n + 1).", "(2n + 1)² − 1": "Multiplied out, it is 4n² + 4n = 4n(n + 1).", "(2n + 1)² + 3": "Multiplied out, it is 4n² + 4n + 4 = 4(n² + n + 1).", "(3n + 1) + (3n + 2)": "It equals 6n + 3 = 3(2n + 1).", "3n(n + 1)": "It has the factor 3, and one of the consecutive integers n and n + 1 is even.", "2n(n + 2)": "It has the factor 2.", "6n + 2": "It equals 2(3n + 1)."}
    if k == 2:
        trivial = ("2n(n + 1)", "(2n)(2n + 2)", "2n(n + 2)", "6n + 2", "(n + 1)² − (n − 1)²")
        pool = [p for p in pool if p[0] not in trivial]
    if k == 3:
        pool = [p for p in pool if p[0] != "3n(n + 1)"]
    if k == 4:
        pool = [p for p in pool if p[0] != "(2n)(2n + 2)"]
    pool = [(t, f, say.get(t, "")) for t, f, _s in rng.sample(pool, len(pool)) if t in say or not _s]
    prompt = f"If n is a positive integer, which of the following must be {'an even integer' if k == 2 else f'a multiple of {k}'}?"
    return _always(rng, prompt, pool, [(v,) for v in range(1, 13)], lambda v: v % k == 0, lambda v: "odd" if k == 2 else f"not a multiple of {k}",
                   "{reason} So {right} is always " + ("even." if k == 2 else f"a multiple of {k}."), sub=sub, tags=tags, est=95)


np_parity.small_space = True


@retrying
def np_order_ops(rng, d):
    """Order of operations; hard: a power with a minus sign in front, or absolute values."""
    tags, sub = ["number", "order-of-operations"], "order_of_operations"
    if d == "easy":
        a, b, c, e = rng.randint(2, 20), rng.randint(2, 9), rng.randint(2, 9), rng.randint(2, 12)
        val = a + b * c - e
        _need(val > 0, c != e)
        return _nums(rng, f"What is the value of {a} + {b} · {c} − {e}?", val, [
            ((a + b) * c - e, f"That adds {a} and {b} first. The multiplication comes before the addition."),
            (a + b * (c - e), f"That subtracts {e} from {c} first. The multiplication comes before the subtraction."),
            (val + 2 * e, f"That adds {e} at the end; it has to be subtracted."),
            ((a + b) * (c - e), "That adds and subtracts first. The multiplication comes before both."),
            (a + b + c - e, f"{b} · {c} is {b * c}, not {b + c}."),
            (a + b * c, f"The {e} still has to be subtracted.")],
            f"Multiply first: {b} · {c} = {b * c}. Then add and subtract from left to right: {a} + {b * c} − {e} = {val}.", sub=sub, tags=tags, est=55, signed=True)
    if d == "medium":
        a, b, c, e = rng.randint(2, 9), rng.randint(2, 9), rng.randint(2, 9), rng.randint(3, 8)
        val = a * (b + c) - e * e
        _need(b != c, val)
        return _nums(rng, f"What is the value of {a}({b} + {c}) − {e}²?", val, [
            (a * b + c - e * e, f"{a} multiplies both numbers in the parentheses, not only {b}."),
            (a * (b + c) - 2 * e, f"{e}² is {e} · {e} = {e * e}, not 2 · {e}."),
            ((a * (b + c) - e) ** 2 if a * (b + c) - e < 30 else None, f"The exponent belongs to {e} only, not to the whole expression."),
            (a * (b + c) + e * e, f"That adds {e}²; it has to be subtracted."),
            (a * b * c - e * e, f"The numbers in the parentheses are added, not multiplied.")],
            f"Work inside the parentheses and take the power first: {b} + {c} = {b + c} and {e}² = {e * e}. Then {a} · {b + c} − {e * e} = {a * (b + c)} − {e * e} = {_m(val)}.", sub=sub, tags=tags, est=70, signed=True)
    if rng.random() < 0.5:
        a, b, c, e = rng.randint(2, 7), rng.randint(2, 5), rng.randint(1, 8), rng.randint(3, 9)
        _need(c < e)
        val = -a * a + b * (c - e) ** 2
        return _nums(rng, f"What is the value of −{a}² + {b}({c} − {e})²?", val, [
            (a * a + b * (c - e) ** 2, f"−{a}² is the opposite of {a}², or −{a * a}. It would be {a * a} only if it were written (−{a})²."),
            (-a * a + (b * (c - e)) ** 2, f"The square belongs to the parentheses only. Square first, then multiply by {b}."),
            (-a * a - b * (c - e) ** 2, f"({c} − {e})² = (−{e - c})² is positive."),
            (-a * a + b * (c * c - e * e), f"Subtract inside the parentheses before squaring."),
            (-a * a + 2 * b * (c - e), f"(−{e - c})² is {(e - c) ** 2}, not 2 · (−{e - c})."),
            ((b - a * a) * (c - e) ** 2, f"The multiplication {b} · {(c - e) ** 2} comes before the addition.")],
            f"The exponent in −{a}² belongs to {a} alone, so −{a}² = −{a * a}. In the parentheses, {c} − {e} = −{e - c}, and its square is {(e - c) ** 2}. So the value is −{a * a} + {b} · {(e - c) ** 2} = {_m(val)}.", sub=sub, tags=tags, est=80, signed=True)
    a, b, c, e, f = rng.randint(2, 12), rng.randint(2, 12), rng.randint(2, 9), rng.randint(2, 6), rng.randint(2, 6)
    left, right = -a - b, c - e * f
    _need(right < 0, abs(left) != abs(right))
    val = abs(left) - abs(right)
    return _nums(rng, f"What is the value of |−{a} − {b}| − |{c} − {e} · {f}|?", val, [
        (left - right, "Neither absolute value has been taken."),
        (abs(left) + abs(right), "The second absolute value is subtracted, not added."),
        (abs(b - a) - abs(right), f"−{a} − {b} is −{a + b}, not {_m(b - a)}."),
        (abs(left) - abs((c - e) * f), f"In the second absolute value, multiply {e} · {f} before subtracting."),
        (-val, "The two absolute values are subtracted in the wrong order."),
        (abs(left) - right if right > 0 else left + abs(right), "The first absolute value has not been taken.")],
        f"The first is |−{a + b}| = {a + b}. In the second, multiply first: {c} − {e * f} = −{-right}, and |−{-right}| = {-right}. So the value is {a + b} − {-right} = {_m(val)}.", sub=sub, tags=tags, est=80, signed=True)


def _sci(m, e):
    return f"{_n(float(m) if isinstance(m, float) else m)} × 10{sup(e)}"


@retrying
def np_scientific(rng, d):
    """Scientific notation: convert (easy), multiply and divide (medium), use in a situation (hard)."""
    tags, sub = ["number", "scientific-notation"], "scientific_notation"
    if d == "easy":
        m, e = rng.choice([1.2, 2.5, 3.4, 4.1, 5.6, 6.3, 7.8, 8.2, 9.5, 1.05, 2.75, 4.02, 6.5, 3.9, 7.1, 8.64]), rng.choice([-6, -5, -4, -3, 3, 4, 5, 6, 7])
        plain = lambda k: _n(F(str(m)) * F(10) ** k) if k >= 3 else f"{float(m) * 10 ** k:.{max(0, -k) + 2}f}".rstrip("0").rstrip(".")
        way = "right" if e > 0 else "left"
        if rng.random() < 0.5:
            return _texts(rng, f"Which of the following is {plain(e)} written in scientific notation?", _sci(m, e), [
                (_sci(m, -e), f"The exponent has the wrong sign: 10{sup(-e)} makes a number {'smaller' if e > 0 else 'larger'}."),
                (_sci(m, e + 1), f"The decimal point moves {abs(e)} places, not {abs(e + 1)}."),
                (_sci(m, e - 1), f"The decimal point moves {abs(e)} places, not {abs(e - 1)}."),
                (_sci(m * 10 if m * 10 != int(m * 10) else int(m * 10), e), "The first number must be at least 1 and less than 10, and this product is 10 times too large.")],
                f"{plain(e)} is {m:g} with its decimal point moved {abs(e)} places to the {way}, so it is {_sci(m, e)}.", sub=sub, tags=tags, est=60)
        return _texts(rng, f"Which of the following is equal to {_sci(m, e)}?", plain(e), [
            (plain(e + 1), f"The decimal point moves {abs(e)} places, not {abs(e + 1)}."),
            (plain(e - 1), f"The decimal point moves {abs(e)} places, not {abs(e - 1)}."),
            (plain(-e), f"A {'positive' if e > 0 else 'negative'} exponent moves the decimal point to the {way}."),
            (plain(e + 2) if e != -2 else None, f"The decimal point moves {abs(e)} places, not {abs(e + 2)}.")],
            f"The exponent {_m(e)} moves the decimal point {abs(e)} places to the {way}: {plain(e)}.", sub=sub, tags=tags, est=60)
    if d == "medium":
        m1, m2 = rng.choice([2, 3, 4, 1.5, 2.5, 5, 6, 8]), rng.choice([2, 3, 4, 1.5, 2.5, 5, 6, 8])
        e1, e2 = rng.randint(3, 9), _nz(rng, -6, 6)
        times = rng.random() < 0.5
        raw = F(str(m1)) * F(str(m2)) if times else F(str(m1)) / F(str(m2))
        exp = e1 + e2 if times else e1 - e2
        _need(raw.denominator in (1, 2, 4, 5, 8, 20, 40), raw not in (1, 10), exp not in (0, 1, -1), m1 != m2)
        shift = 1 if raw >= 10 else -1 if raw < 1 else 0
        lead, right = float(raw / F(10) ** shift), exp + shift
        show = lambda v: _n(float(v))
        wrong = [(f"{show(lead)} × 10{sup(exp)}" if shift else None, f"{show(raw)} was changed to {show(lead)}, so the exponent has to change by 1 too."),
                 (f"{show(lead)} × 10{sup(exp - shift)}" if shift else None, f"Changing {show(raw)} to {show(lead)} makes the first number {'smaller, so the exponent goes up' if shift > 0 else 'larger, so the exponent goes down'} by 1."),
                 (f"{show(lead)} × 10{sup(e1 * e2)}" if times and abs(e1 * e2) <= 40 else None, f"When powers of 10 are multiplied, their exponents are added: {e1} + {_br(e2)}."),
                 (f"{show(lead)} × 10{sup(e1 - e2 if times else e1 + e2)}", f"When powers of 10 are {'multiplied' if times else 'divided'}, their exponents are {'added' if times else 'subtracted'}: {e1} {'+' if times else '−'} {_br(e2)}."),
                 (f"{show(m1 + m2 if times else m1 - m2)} × 10{sup(exp)}" if times and m1 + m2 < 10 or not times and m1 - m2 >= 1 else None, f"The first numbers are {'multiplied, not added' if times else 'divided, not subtracted'}."),
                 (f"{show(lead)} × 10{sup(exp + 1)}" if not shift else None, f"{show(raw)} is already between 1 and 10, so the exponent stays {_m(exp)}."),
                 (f"{show(lead)} × 10{sup(exp - 1)}" if not shift else None, f"{show(raw)} is already between 1 and 10, so the exponent stays {_m(exp)}.")]
        op = "times" if times else "divided by"
        return _texts(rng, rng.choice([f"Which of the following is equal to ({_sci(m1, e1)}) {'·' if times else '÷'} ({_sci(m2, e2)})?", f"What is ({_sci(m1, e1)}) {op} ({_sci(m2, e2)}), written in scientific notation?"]), f"{show(lead)} × 10{sup(right)}", wrong,
                      f"{'Multiply' if times else 'Divide'} the first numbers: {show(m1)} {'·' if times else '÷'} {show(m2)} = {show(raw)}. {'Add' if times else 'Subtract'} the exponents: {e1} {'+' if times else '−'} {_br(e2)} = {_m(exp)}." + (f" {show(raw)} is not between 1 and 10, so write {show(raw)} × 10{sup(exp)} as {show(lead)} × 10{sup(right)}." if shift else f" The result is {show(lead)} × 10{sup(right)}."),
                      sub=sub, tags=tags, est=80)
    # a country's grain, a data center, a star: each with the powers of ten that it can have
    kind = rng.randrange(3)
    m1 = rng.choice([1.2, 2.4, 3.6, 4.8, 6.0, 7.2, 8.4, 9.6, 1.5, 3.0, 4.5, 2.1])
    e1 = rng.randint(*((7, 10), (15, 18), (14, 16))[kind])
    if kind == 0:
        e2 = rng.randint(5, 6)
        m2 = rng.choice([1.2, 1.5, 2.0, 2.4, 3.0, 4.0, 5.0, 6.0, 8.0])
        q, exp = F(str(m1)) / F(str(m2)), e1 - e2
        _need(50 <= q * F(10) ** exp <= 1500)
        lead = f"A country produces {_sci(m1, e1)} kilograms of grain in a year and has a population of {_sci(m2, e2)}. How many kilograms of grain is that per person?"
        over, how = _sci(m2, e2), "Divide by the number of people"
    elif kind == 1:
        e2 = rng.randint(3, 5)
        m2 = rng.choice([1.2, 1.5, 2.0, 2.4, 3.0, 4.0, 5.0, 6.0, 8.0])
        q, exp = F(str(m1)) / F(str(m2)), e1 - e2
        lead = f"A data center holds {_sci(m1, e1)} bytes, split evenly among {_sci(m2, e2)} drives. How many bytes does each drive hold?"
        over, how = _sci(m2, e2), "Divide by the number of drives"
        _need(10 ** 12 <= q * F(10) ** exp <= 3 * 10 ** 13)
    else:
        m2, e2 = 3.0, 5
        q, exp = F(str(m1)) / 3, e1 - e2
        lead = f"A star is {_sci(m1, e1)} kilometers from Earth. Light travels about 3 × 10⁵ kilometers per second. About how many seconds does light from the star take to reach Earth?"
        over, how = _sci(m2, e2), "Divide the distance by the speed"
        _need(m1 * 10 ** e1 > 4e13)
    _need(q.denominator in (1, 2, 4, 5, 8, 20, 40), q != 1)
    shift = -1 if q < 1 else 0
    first = float(q / F(10) ** shift)
    right = exp + shift
    _need(first < 10)
    product = F(str(m1)) * F(str(m2))
    up = 1 if product >= 10 else 0
    wrong = [(f"{_n(first)} × 10{sup(exp)}" if shift else None, f"{_n(float(q))} was changed to {_n(first)}, so the exponent goes down by 1."),
             (f"{_n(first)} × 10{sup(exp + 1)}", f"{e1} − {e2} is {exp}" + (f", and changing {_n(float(q))} to {_n(first)} lowers the exponent once more." if shift else ".")),
             (f"{_n(first)} × 10{sup(right - 1)}", f"{e1} − {e2} is {exp}" + (f", and changing {_n(float(q))} to {_n(first)} lowers the exponent by 1, not by 2." if shift else ".")),
             (f"{_n(float(product / F(10) ** up))} × 10{sup(e1 + e2 + up)}", "That multiplies the two numbers. They have to be divided."),
             (f"{_n(first)} × 10{sup(e1 + e2)}", "The powers of 10 are divided, so their exponents are subtracted, not added.")]
    return _texts(rng, lead, f"{_n(first)} × 10{sup(right)}", wrong,
                  f"{how}: {_n(m1)} ÷ {_n(m2)} = {_n(float(q))} and 10{sup(e1)} ÷ 10{sup(e2)} = 10{sup(exp)}." + (f" Written with a first number between 1 and 10, {_n(float(q))} × 10{sup(exp)} is {_n(first)} × 10{sup(right)}." if shift else f" The result is {_n(first)} × 10{sup(right)}."),
                  sub=sub, tags=[*tags, "word-problem"], est=95, qtype="multi_step_math")


_FRACTIONS = [F(p, q) for q in (2, 4, 5, 8, 10, 16, 20, 25, 40, 50) for p in range(1, q) if math.gcd(p, q) == 1]


@retrying
def np_fdp(rng, d):
    """Fractions, decimals and percents: change one into another (easy), compare them (medium), fraction arithmetic and
    repeating decimals (hard)."""
    tags, sub = ["number", "fdp"], "fraction_decimal_percent"
    if d == "easy":
        v = rng.choice(_FRACTIONS)
        p, q = v.numerator, v.denominator
        dec, pct = _n(float(v)), _n(float(v * 100))
        form = rng.randrange(4)
        if form == 0:
            return _nums(rng, f"What is {p}/{q} written as a decimal?", float(v), [
                (float(v * 10), "The decimal point is one place too far to the right."), (float(v / 10), "The decimal point is one place too far to the left."),
                (float(round(F(q, p), 3)) if F(q, p) <= 20 and len(str(float(F(q, p)))) <= 6 else None, f"That is {q} ÷ {p}. Divide the top number by the bottom one."),
                (float(F(f"0.{p}{q}")), "The digits of the fraction do not become the digits of the decimal. Divide."),
                (float(1 - v), f"That is 1 − {p}/{q}."), (float(F(q, 100)), f"That is {q}/100, not {p}/{q}.")],
                f"Divide the top number by the bottom one: {p} ÷ {q} = {dec}.", sub=sub, tags=tags, est=55)
        if form == 1:
            return _nums(rng, f"What is {p}/{q} written as a percent?", float(v * 100), [
                (float(v), f"That is the decimal. Multiply it by 100 to get a percent."), (float(v * 10), "The decimal point moves two places, not one."),
                (float(v * 1000), "The decimal point moves two places, not three."), (float(q), f"The bottom number of a fraction is not its percent. Find how many hundredths {p}/{q} is."),
                (float(p * 10), f"A percent counts hundredths, so {p}/{q} has to be changed to hundredths first."), (float(100 - v * 100), f"That is the percent that is left after {p}/{q} is taken away.")],
                f"{p} ÷ {q} = {dec}, and {dec} is {pct} hundredths, or {pct}%.", sub=sub, tags=tags, est=55, fmt=lambda x: f"{_n(x)}%")
        places = len(dec.split(".")[1])
        given = f"{dec}" if form == 2 else f"{pct}%"
        other = [w for w in _FRACTIONS if w != v and w.denominator == q]
        near = min(other, key=lambda w: abs(w - v)) if other else None
        wrong = [(f"{q}/{p}" if p > 1 else None, f"That is upside down. {given} is less than {'1' if form == 2 else '100%'}, so the top number is the smaller one."),
                 (f"{p}/{q * 10}", f"That is one tenth as large as {given}."),
                 (f"{near.numerator}/{q}" if near else None, f"That is {_n(float(near)) if near and form == 2 else _n(float(near * 100)) + '%' if near else ''}."),
                 (f"{1 - v}", f"That is {_n(float(1 - v)) if form == 2 else _n(float(100 - 100 * v)) + '%'}, what is left when {given} is taken from {'1' if form == 2 else '100%'}."),
                 (f"{q - p}/{p}" if q - p < p and p > 1 else f"{p}/{q - p}" if q - p > 1 and q - p != p else None, f"The bottom number has to be the whole, {q}, not the rest, {q - p}.")]
        hundredths = F(v * 10 ** places)
        why = (f"{dec} is {hundredths}/{_n(10 ** places)}, which is {p}/{q} in lowest terms." if form == 2 else
               f"{pct}% is {pct}/100" + (f", which is {p}/{q} in lowest terms." if F(v * 100).denominator == 1 else f" = {_n(int(v * 10 ** places))}/{_n(10 ** places)}, which is {p}/{q} in lowest terms."))
        return _texts(rng, f"Which of the following fractions is equal to {given}?", f"{p}/{q}", wrong, why, sub=sub, tags=tags, est=60)
    if d == "medium":
        vals = rng.sample([F(1, 2), F(2, 3), F(3, 5), F(5, 8), F(7, 10), F(3, 4), F(4, 7), F(5, 9), F(9, 16), F(11, 20), F(13, 20), F(7, 12), F(17, 25), F(5, 6), F(3, 8), F(4, 9), F(2, 5), F(9, 20)], min(5, max(4, util.OPTION_COUNT)))
        _need(max(vals) - min(vals) <= F(1, 4))
        forms = []
        for v in vals:
            kind = rng.choice(["f", "f", "d", "p"])
            if kind == "f" or (v * 1000).denominator > 1:
                forms.append((f"{v.numerator}/{v.denominator}", v))
            else:
                forms.append((_n(float(v)), v) if kind == "d" else (f"{_n(float(v * 100))}%", v))
        _need(2 <= sum("/" in t for t, _v in forms) <= 3)
        want = rng.choice(["greatest", "least"])
        right = (max if want == "greatest" else min)(forms, key=lambda t: t[1])
        exact = lambda v: (v * 1000).denominator == 1
        dec = lambda v: _n(float(v)) if exact(v) else f"{float(v):.3f}"
        show = lambda t, v: t if t == dec(v) else f"{t} {'=' if exact(v) else '≈'} {dec(v)}"
        word = "less" if want == "greatest" else "greater"
        return _item(rng, f"Which of the following numbers is the {want}?", right[0],
                     [(t, f"{t} is {word}: " + (f"{show(t, v)}, and " if t != dec(v) else "") + f"{show(*right)}." if t != dec(v) or right[0] != dec(right[1]) else f"{t} is {word} than {right[0]}.") for t, v in forms if v != right[1]],
                     "Compare the numbers as decimals: " + ", ".join(show(t, v) for t, v in forms) + f". The {want} is {right[0]}.", sub=sub, tags=[*tags, "compare"], est=80, qtype="multiple_choice", verify=None)
    form = rng.randrange(3)
    if form == 0:
        a, b = rng.sample([F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(1, 5), F(2, 5), F(3, 5), F(4, 5), F(1, 6), F(5, 6), F(3, 8), F(5, 8)], 2)
        a, b = sorted((a, b))
        val = (a + b) / 2
        _need(val.denominator <= 40, a.denominator != b.denominator)
        return _nums(rng, f"On the number line, which fraction is exactly halfway between {a} and {b}?", val, [
            (a + b, "That is the sum of the two fractions. Halve it."),
            (F(a.numerator + b.numerator, a.denominator + b.denominator), "Adding the top numbers and the bottom numbers gives a fraction between the two, but not the one halfway."),
            (b - a, "That is the distance between the two fractions."),
            ((b - a) / 2, f"That is half the distance between them. Add it to {a}."),
            (a * b, "That is the product of the two fractions.")],
            f"The number halfway is the average: ({a} + {b}) ÷ 2 = {a + b} ÷ 2 = {val}.", sub=sub, tags=["number", "fractions"], est=85)
    if form == 1:
        a, b, c, e = (rng.choice([F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(1, 6), F(5, 6)]) for _ in range(4))
        _need(len({a, b, c, e}) == 4, a.denominator != b.denominator, c.denominator != e.denominator, c > e)
        top, low = a + b, c - e
        val = top / low
        _need(val.denominator <= 12, val.numerator <= 40)
        return _nums(rng, f"What is the value of ({a} + {b}) ÷ ({c} − {e})?", val, [
            (top * low, f"Dividing by {low} means multiplying by {1 / low}, not by {low}."),
            (low / top, "The division is the wrong way round."),
            (top / (c + e), f"The second pair of fractions is subtracted, not added."),
            (F(a.numerator + b.numerator, a.denominator + b.denominator) / low, "Fractions are added over a common denominator, not by adding top and bottom numbers."),
            (top - low, "The two results are divided, not subtracted."),
            (a + b / c - e, "Work out both pairs of parentheses before dividing.")],
            f"{a} + {b} = {top} and {c} − {e} = {low}. Dividing by {low} is multiplying by {1 / low}: {top} · {1 / low} = {val}.", sub=sub, tags=["number", "fractions"], est=95, qtype="multi_step_math")
    two = rng.random() < 0.6
    digits = rng.choice([k for k in range(12, 99) if k % 11]) if two else rng.randint(1, 8)
    nines = 99 if two else 9
    val = F(digits, nines)
    shown = f"0.{str(digits) * (3 if two else 4)}…"
    tens = 10 ** len(str(digits))
    return _nums(rng, f"Which fraction is equal to the repeating decimal {shown}, in which the digit{'s' if two else ''} {digits} repeat{'' if two else 's'} without end?", val, [
        (F(digits, tens), f"That is 0.{digits}, which stops after {'two digits' if two else 'one digit'}."),
        (F(digits, tens * 10 - 1), f"Multiply by {tens}, not by {tens * 10}, to move one block of repeating digits in front of the decimal point."),
        (F(digits, 90) if two else F(digits, 11), f"The bottom number is {nines}, one less than {tens}."),
        (F(digits + 1, tens), f"That is {_n(float(F(digits + 1, tens)))}, a rounded value."),
        (F(digits, nines + tens // 10 * 2), "Subtracting the decimal from its multiple leaves one less than the multiple, not one more."),
        (F(digits, tens // 10 * 9) if two else None, f"Both digits repeat, so multiply by {tens}.")],
        f"Let x = {shown}. Then {tens}x = {digits}.{str(digits) * (2 if two else 3)}…, and subtracting x leaves {tens - 1}x = {digits}. So x = {digits}/{nines}" + (f" = {val}." if val.denominator != nines else "."), sub=sub, tags=["number", "fractions"], est=95)


@retrying
def np_divisibility(rng, d):
    """Remainders and tests for divisibility."""
    tags, sub = ["number", "remainder"], "integer_reasoning"
    if d == "easy":
        if rng.random() < 0.5:
            k = rng.choice([4, 5, 6, 7, 8, 9])
            n = rng.randint(50, 300)
            q, val = divmod(n, k)
            return _nums(rng, f"What is the remainder when {n} is divided by {k}?", val, [
                (q, f"That is the quotient: {k} goes into {n} that many times." if q < 60 else None),
                (k - val, f"That is how far {n} is below the next multiple of {k}." if val else None),
                (n % 10, f"The last digit is not the remainder." if n % 10 < k else None),
                (val + k, f"The remainder must be less than {k}: take away {k} once more."),
                (n % (k + 1), f"That is the remainder on division by {k + 1}."),
                (n % (k - 1), f"That is the remainder on division by {k - 1}."),
                (0, f"{k} does not divide {n} evenly: {k} · {q} = {k * q}." if val else None)],
                f"The greatest multiple of {k} that is not more than {n} is {k} · {q} = {k * q}, and {n} − {k * q} = {val}.", sub=sub, tags=tags, est=60, zero=True)
        k = rng.choice([3, 4, 6, 8, 9])
        base = rng.randint(100, 900)
        good = [n for n in range(base, base + 60) if n % k == 0]
        half = {4: 2, 6: rng.choice([2, 3]), 8: 4, 9: 3, 3: 2}[k]
        traps = [n for n in range(base, base + 60) if n % k and n % half == 0]
        g, bads = rng.choice(good), rng.sample(traps, max(3, util.OPTION_COUNT - 1))
        say = {3: "the sum of its digits is a multiple of 3", 4: "its last two digits form a multiple of 4", 6: "it is even and the sum of its digits is a multiple of 3",
               8: "its last three digits form a multiple of 8", 9: "the sum of its digits is a multiple of 9"}[k]
        return _texts(rng, f"Which of the following numbers is divisible by {k}?", str(g), [(str(n), f"{n} = {k} · {n // k} + {n % k}, so there is a remainder of {n % k}.") for n in bads],
                      f"A number is divisible by {k} when {say}. This is true of {g}, and {g} = {k} · {g // k}.", sub=sub, tags=["number", "divisibility"], est=65)
    if d == "medium":
        k = rng.choice([5, 6, 7, 8, 9, 11])
        r, m, c = rng.randint(2, k - 1), rng.randint(2, 6), rng.choice([0, 0, 1, 2, 3, 4])
        total = m * r + c
        val = total % k
        _need(total >= k, val != r)
        ask = f"{m}n + {c}" if c else f"{m}n"
        return _nums(rng, f"When the positive integer n is divided by {k}, the remainder is {r}. What is the remainder when {ask} is divided by {k}?", val, [
            (total, f"A remainder on division by {k} must be less than {k}. Divide {total} by {k} once more."),
            (r, f"That is the remainder for n itself, not for {ask}."),
            ((r + m + c) % k, f"n is multiplied by {m}, so its remainder is multiplied by {m} too, not increased by {m}."),
            (m * r % k if c else None, f"That leaves out the {c} that is added."),
            (k - val if val else None, f"That is how far the number is below the next multiple of {k}."),
            (m % k, f"That would be the remainder if n left a remainder of 1."),
            (total // k, f"That is how many times {k} goes into {total}, not what is left.")],
            f"Only the remainder of n matters. Put {r} in for n: {m} · {r}{f' + {c}' if c else ''} = {total}, and {total} = {k} · {total // k} + {val}. The remainder is {val}.", sub=sub, tags=tags, est=85, zero=True)
    if rng.random() < 0.5:
        k = rng.choice([9, 9, 6, 4, 8])
        digits = [rng.randint(2, 9)] + [rng.randint(0, 9) for _ in range(3)]
        place = {9: rng.randint(1, 3), 6: 3, 4: 2, 8: 2}[k]
        ok = [v for v in range(10) if int("".join(map(str, digits[:place] + [v] + digits[place + 1:]))) % k == 0]
        _need(len(ok) == 1)
        val = ok[0]
        shown = "".join(map(str, digits[:place])) + "A" + "".join(map(str, digits[place + 1:]))
        fill = lambda v: int(shown.replace("A", str(v)))
        smaller = {9: 3, 6: 2, 4: 2, 8: 4}[k]
        others = [v for v in range(10) if v != val]
        rng.shuffle(others)
        others.sort(key=lambda v: fill(v) % smaller != 0)
        why = {9: f"The sum of the digits must be a multiple of 9. The digits shown add up to {sum(int(c) for c in shown if c != 'A')}, so A must be {val}.",
               6: f"The number must be even and its digits must add up to a multiple of 3. The digits shown add up to {sum(int(c) for c in shown if c != 'A')}, and {val} is the only even digit that works.",
               4: f"The last two digits, A{shown[-1]}, must form a multiple of 4, and only {val}{shown[-1]} does.",
               8: f"The last three digits, {shown[1:]}, must form a multiple of 8, and only {str(fill(val))[1:]} does."}[k]
        return _nums(rng, f"The four-digit number {shown}, in which A stands for one digit, is divisible by {k}. What digit does A stand for?", val,
                     [(v, f"{fill(v)} ÷ {k} leaves a remainder of {fill(v) % k}" + (f", although {fill(v)} is divisible by {smaller}." if fill(v) % smaller == 0 else ".")) for v in others[:6]],
                     why + f" As a check, {_n(fill(val))} = {k} · {_n(fill(val) // k)}.", sub=sub, tags=["number", "divisibility"], est=95, zero=True)
    small, t = rng.choice([3, 4, 5, 6, 7, 8, 9]), rng.choice([2, 3, 4, 5])
    big = small * t
    r = rng.randint(small + 1, big - 1)
    val = r % small
    _need(big <= 40, val)
    return _nums(rng, f"When the positive integer n is divided by {big}, the remainder is {r}. What is the remainder when n is divided by {small}?", val, [
        (r, f"A remainder on division by {small} must be less than {small}."),
        (r // small, f"That is how many times {small} goes into {r}, not what is left."),
        (small - val, f"That is how far {r} is below the next multiple of {small}."),
        (0, f"{big} is a multiple of {small}, but the remainder {r} is not."),
        (F(r, t) if r % t == 0 and r // t < small else None, f"Dividing the remainder by {t} does not give the new remainder."),
        (big % r if big % r < small else None, f"Divide {r} by {small}, not {big} by {r}."),
        (r - small if r - small >= small else None, f"Take away {small} once more: a remainder must be less than {small}.")],
        f"n = {big}q + {r} for some whole number q. {big}q is a multiple of {small}, so only {r} matters: {r} = {small} · {r // small} + {val}. The remainder is {val}.", sub=sub, tags=tags, est=95, zero=True)


@retrying
def np_counting(rng, d):
    """Multiples in a range (easy), the sum 1 + 2 + … + n (medium), the sum of the multiples in a range (hard)."""
    tags, sub = ["number", "counting"], "integer_reasoning"
    if d == "easy":
        k, lo, hi = rng.choice([3, 4, 5, 6, 7, 8, 9, 11, 12, 15]), rng.randint(20, 90), rng.randint(100, 300)
        first, last = -(-lo // k) * k, hi // k * k
        val = (last - first) // k + 1
        prompt = rng.choice([f"How many multiples of {k} are there from {lo} to {hi}, including both ends?", f"How many of the integers from {lo} to {hi}, including both ends, are divisible by {k}?"])
        return _nums(rng, prompt, val, [
            (val - 1, f"The multiples run from {first} to {last}. Both of them count, so add 1 to {last // k} − {first // k}."),
            (hi // k, f"That counts the multiples of {k} from 1 to {hi}. Those below {lo} have to be left out."),
            (val + 1, f"That counts one multiple too many: {k} · {first // k - 1} = {first - k} is less than {lo}."),
            (hi - lo + 1, "That is the number of all the integers in the range."),
            (lo // k, f"That is the number of multiples of {k} up to {lo}."),
            (hi // k + lo // k, f"Subtract the multiples below {lo}; do not add them.")],
            f"The first multiple is {k} · {first // k} = {first} and the last is {k} · {last // k} = {last}. From {first // k} to {last // k} there are {last // k} − {first // k} + 1 = {val} integers.", sub=sub, tags=tags, est=75)
    if d == "medium":
        n = rng.randint(12, 80)
        val = n * (n + 1) // 2
        prompt = rng.choice([f"What is the sum of the integers from 1 to {n}, including both ends?", f"What is the value of 1 + 2 + 3 + … + {n}?"])
        return _nums(rng, prompt, val, [
            (n * (n + 1), f"That is {n} · {n + 1}, which counts every pair twice. Divide by 2."),
            (n * (n - 1) // 2, f"That is the sum of the integers from 1 to {n - 1}. {n} has been left out."),
            (n * n, f"That is {n}². The average of the integers is {_n(F(n + 1, 2)) if (n + 1) % 2 == 0 else _n((n + 1) / 2)}, not {n}."),
            (F(n * n, 2) if n % 2 == 0 else None, f"The average of the integers from 1 to {n} is ({n} + 1)/2, not {n}/2."),
            ((n + 1) * (n + 2) // 2, f"That is the sum of the integers from 1 to {n + 1}.")],
            f"Pair the first with the last: 1 + {n} = {n + 1}, 2 + {n - 1} = {n + 1}, and so on. The average is {n + 1}/2, so the sum is {n} · {n + 1}/2 = {_n(val)}.", sub=sub, tags=tags, est=80)
    k, lo, hi = rng.choice([3, 4, 6, 7, 8, 9]), rng.randint(10, 40), rng.randint(60, 120)
    mults = [x for x in range(lo, hi + 1) if x % k == 0]
    c, val = len(mults), sum(mults)
    return _nums(rng, f"What is the sum of all the multiples of {k} from {lo} to {hi}, including both ends?", val, [
        (c * (mults[0] + mults[-1]), f"Each pair adds up to {mults[0] + mults[-1]}, but there are only {_n(F(c, 2)) if c % 2 == 0 else _n(c / 2)} pairs. Divide by 2."),
        (val - mults[-1], f"That leaves out the last multiple, {mults[-1]}."),
        (val - mults[0], f"That leaves out the first multiple, {mults[0]}."),
        (val + mults[-1] + k, f"{mults[-1] + k} is greater than {hi}, so it does not count."),
        (sum(range(k, hi + 1, k)), f"That starts from {k}. Multiples below {lo} do not count."),
        (F(c * (lo + hi), 2), f"Use the first and the last multiple, {mults[0]} and {mults[-1]}, not the ends of the range."),
        ((hi - lo + 1) * (lo + hi) // 2, f"That is the sum of all the integers from {lo} to {hi}.")],
        f"The multiples are {mults[0]}, {mults[1]}, …, {mults[-1]}. There are {mults[-1] // k} − {mults[0] // k} + 1 = {c} of them, and their average is ({mults[0]} + {mults[-1]})/2. The sum is {c} · {mults[0] + mults[-1]}/2 = {_n(val)}.", sub=sub, tags=tags, est=105, qtype="multi_step_math")


@retrying
def np_fraction_word(rng, d):
    """A fraction of a number (easy), a fraction of a fraction (medium), and back from what is left (hard)."""
    tags, sub, name = ["number", "fractions", "word-problem"], "fraction_decimal_percent", rng.choice(NAMES)
    if d == "easy":
        p, q = rng.choice([(2, 3), (3, 4), (2, 5), (3, 5), (5, 6), (3, 8), (5, 8), (4, 5), (3, 7)])
        n = p * q * rng.randint(2, 12)
        _need(24 <= n <= 240)
        val = p * n // q
        prompt, gone = rng.choice([(f"{name} has {n} stickers and gives away {p}/{q} of them. How many stickers does {name} give away?", "stickers that are left"),
                                   (f"A tank that can hold {n} gallons of water is {p}/{q} full. How many gallons of water are in the tank?", "gallons that would still fit in"),
                                   (f"{p}/{q} of the {n} seats in a theater are taken. How many seats are taken?", "seats that are empty")])
        return _nums(rng, prompt, val, [
            (n - val, f"That is the number of {gone}."),
            (F(n, q), f"That is 1/{q} of {n}. There are {p} such parts."),
            (F(n * q, p), f"That divides {n} by {p}/{q}. A part of {n} has to be less than {n}."),
            (F(n, p), f"Divide by {q} and multiply by {p}, not the other way round.")],
            f"1/{q} of {n} is {n // q}, and {p} times that is {val}.", sub=sub, tags=tags, est=65)
    if d == "medium":
        p1, q1 = rng.choice([(1, 2), (2, 3), (3, 4), (1, 3), (3, 5), (2, 5)])
        p2, q2 = rng.choice([(1, 2), (1, 3), (2, 5), (1, 4), (3, 4), (2, 3)])
        n = q1 * q2 * rng.randint(4, 14)
        _need(40 <= n <= 240, (p1, q1) != (p2, q2))
        first = p1 * n // q1
        val = p2 * first // q2
        return _nums(rng, f"Of the {n} students at a camp, {p1}/{q1} are in the swimming program. Of those swimmers, {p2}/{q2} are beginners. How many of the students are beginner swimmers?", val, [
            (first, "That is all the swimmers, not only the beginners."),
            (F(p2 * n, q2), f"The {p2}/{q2} is a part of the swimmers, not of all {n} students."),
            (first - val, "That is the number of swimmers who are not beginners."),
            ((F(p1, q1) + F(p2, q2)) * n if F(p1, q1) + F(p2, q2) < 1 else None, "The second fraction is a part of the first group, so the fractions are multiplied, not added."),
            (abs(F(p1, q1) - F(p2, q2)) * n, "The second fraction is a part of the first group, so the fractions are multiplied, not subtracted."),
            (n - first, "That is the number of students who are not in the swimming program.")],
            f"The swimmers are {p1}/{q1} of {n}, which is {first}. The beginners are {p2}/{q2} of {first}, which is {val}.", sub=sub, tags=tags, est=80, qtype="multi_step_math")
    p, q = rng.choice([(1, 3), (2, 5), (1, 4), (3, 8), (3, 10), (2, 7)])
    total = q * rng.choice([90, 120, 150, 180, 200, 210, 240, 250, 300])
    _need(700 <= total <= 2400)
    rest = 1 - F(p, q)
    left = total * (q - p) // q
    m = 5 * rng.randint(12, 50)
    _need(left - m >= 100, (left - m) * q % (q - p) == 0, left * q % p == 0)
    return _nums(rng, f"{name} spent {p}/{q} of a paycheck on rent and then ${m} on groceries, which left ${_n(left - m)}. How many dollars was the paycheck?", total, [
        (left, f"That is what was left after the rent. It is {rest} of the paycheck."),
        (F((left - m) * q, q - p), f"The ${m} for groceries has to be put back before dividing by {rest}."),
        (F(left * q, p), f"After the rent, {rest} of the paycheck is left, not {p}/{q}."),
        (F(left * (q + p), q), f"The rent is {p}/{q} of the whole paycheck, not of what was left after it."),
        (F((left - 2 * m) * q, q - p), f"The ${m} was spent before the ${_n(left - m)} was left, so add it back.")],
        f"Before the groceries there were ${_n(left - m)} + ${m} = ${_n(left)}. That is 1 − {p}/{q} = {rest} of the paycheck, so the paycheck was {_n(left)} ÷ {rest} = {_n(total)} dollars.", sub=sub, tags=tags, est=100, qtype="multi_step_math", fmt=_n)


# --------------------------------------------------------------------------- #
# coordinate_geometry
# --------------------------------------------------------------------------- #
_IN = "In the standard (x, y) coordinate plane, "


def _gap(a, b):
    """The difference b − a as it is written: "5 − (−2)", "5 − 2"."""
    return f"{_m(b)} − {_br(a)}"


@retrying
def cg_distance(rng, d):
    """Distance between two points: whole (easy), a root (medium), and back from a distance (hard)."""
    tags, sub = ["coordinate", "distance"], "distance_midpoint"
    if d == "easy":
        a, b, c = _pyth_triple(rng, 26)
        if rng.random() < 0.5:
            a, b = b, a
        x1, y1 = rng.randint(-9, 9), rng.randint(-9, 9)
        x2, y2 = x1 + rng.choice([-1, 1]) * a, y1 + rng.choice([-1, 1]) * b
        prompt = rng.choice([f"{_IN}what is the distance between the points {_pt(x1, y1)} and {_pt(x2, y2)}?",
                             f"{_IN}how long is the line segment with endpoints {_pt(x1, y1)} and {_pt(x2, y2)}?"])
        return _nums(rng, prompt, c, [
            (a + b, "That is the distance along the two directions, across and then up or down. The straight distance is shorter."),
            (c * c, "That is the square of the distance. Take its square root."),
            (max(a, b), f"That is only the {'horizontal' if a > b else 'vertical'} distance."),
            (min(a, b), f"That is only the {'horizontal' if a < b else 'vertical'} distance."),
            (abs(a - b), "The squares of the two distances are added, and then the square root is taken."),
            (F(a + b, 2), "The straight distance is not the average of the two distances.")],
            f"The horizontal distance is {a} and the vertical distance is {b}. By the Pythagorean theorem the distance is √({a}² + {b}²) = √{_n(c * c)} = {c}.", sub=sub, tags=tags, est=70)
    if d == "medium":
        dx, dy = rng.randint(1, 9), rng.randint(1, 9)
        square = dx * dx + dy * dy
        _need(math.isqrt(square) ** 2 != square, dx + dy > 2)
        x1, y1 = rng.randint(-8, 8), rng.randint(-8, 8)
        x2, y2 = x1 + rng.choice([-1, 1]) * dx, y1 + rng.choice([-1, 1]) * dy
        right = _root(square)
        return _texts(rng, f"{_IN}what is the distance between {_pt(x1, y1)} and {_pt(x2, y2)}?", right, [
            (_root(dx + dy), "Square the horizontal and the vertical distance before adding them."),
            (str(dx + dy), "That adds the horizontal and the vertical distance. The straight distance is shorter."),
            (_root(abs(dx * dx - dy * dy)) if dx != dy else None, "Add the squares; do not subtract them."),
            (_root(2 * square), "The sum of the squares has been doubled."),
            (str(square), "That is the square of the distance. Take its square root."),
            (_root((x1 + x2) ** 2 + (y1 + y2) ** 2) if (x1 + x2) or (y1 + y2) else None, "Subtract the coordinates to find the two distances; do not add them.")],
            f"The horizontal distance is {dx} and the vertical distance is {dy}. The distance is √({dx}² + {dy}²) = √{square}" + (f" = {right}." if right != f"√{square}" else "."), sub=sub, tags=[*tags, "radical"], est=80)
    a, b, c = _pyth_triple(rng, 17)
    x1, y1 = rng.randint(-6, 6), rng.randint(-6, 6)
    x2, side = x1 + rng.choice([-1, 1]) * a, rng.choice([-1, 1])
    val = y1 + side * b
    _need(val)
    return _nums(rng, f"{_IN}the distance between the points {_pt(x1, y1)} and ({_m(x2)}, k) is {c}. If k is {'greater' if side > 0 else 'less'} than {_m(y1)}, what is the value of k?", val, [
        (y1 - side * b, f"That point is {c} units away too, but there k is {'less' if side > 0 else 'greater'} than {_m(y1)}."),
        (side * b, f"That is how far k is from {_m(y1)}. {'Add it to' if side > 0 else 'Take it away from'} {_m(y1)}."),
        (y1 + side * c, f"That moves {c} units straight {'up' if side > 0 else 'down'}, but the second point also lies {a} units to the {'right' if x2 > x1 else 'left'} or left".replace(" or left", "") + "."),
        (y1 + side * (c - a), f"The distances {a} and {b} are the legs of a right triangle with hypotenuse {c}. They do not add up to {c}."),
        (y1 + side * a if a != b else None, f"{a} is the horizontal distance. The vertical distance is {b}.")],
        f"The horizontal distance is |{_gap(x1, x2)}| = {a}. If the vertical distance is v, then {a}² + v² = {c}², so v² = {c * c} − {a * a} = {b * b} and v = {b}. So k = {_m(y1)} {'+' if side > 0 else '−'} {b} = {_m(val)}.", sub=sub, tags=tags, est=100, qtype="multi_step_math", signed=True)


@retrying
def cg_midpoint(rng, d):
    """The midpoint (easy), an endpoint from the midpoint (medium), a point part of the way along (hard)."""
    tags, sub = ["coordinate", "midpoint"], "distance_midpoint"
    if d == "easy":
        x1, y1 = _nz(rng, -9, 9), _nz(rng, -9, 9)
        x2, y2 = x1 + _nz(rng, -12, 12), y1 + _nz(rng, -12, 12)
        mx, my = F(x1 + x2, 2), F(y1 + y2, 2)
        _need(x2, y2, (mx.denominator, my.denominator) != (2, 2), mx != my)
        half = lambda a, b: _m(F(a, 2)) if a % 2 else _m(a // 2)
        point = lambda x, y: f"({_m(F(x))}, {_m(F(y))})"
        return _texts(rng, f"{_IN}what is the midpoint of the line segment with endpoints {_pt(x1, y1)} and {_pt(x2, y2)}?", point(mx, my), [
            (point(F(x2 - x1, 2), F(y2 - y1, 2)), "That halves the differences of the coordinates. Halve their sums."),
            (point(x1 + x2, y1 + y2), "Those are the sums of the coordinates. Divide each by 2."),
            (point(my, mx), "The x-coordinate comes from the two x-values. These two have changed places."),
            (point(F(x1 + y1, 2), F(x2 + y2, 2)), "That averages the two coordinates of each point. Average the x-values, and then the y-values."),
            (point(x2 - x1, y2 - y1), "Those are the differences of the coordinates, not their averages."),
            (point(mx, F(y2 - y1, 2)), "The y-values have been subtracted. Add them before halving.")],
            f"Average the x-values and then the y-values: ({_joined(_m(x1), _m(x2))})/2 = {_m(mx)} and ({_joined(_m(y1), _m(y2))})/2 = {_m(my)}. The midpoint is {point(mx, my)}.", sub=sub, tags=tags, est=65)
    if d == "medium":
        x1, y1 = rng.randint(-9, 9), rng.randint(-9, 9)
        mx, my = x1 + _nz(rng, -6, 6), y1 + _nz(rng, -6, 6)
        x2, y2 = 2 * mx - x1, 2 * my - y1
        half = lambda a, b: F(a + b, 2)
        point = lambda x, y: f"({_m(F(x))}, {_m(F(y))})"
        _need((x1 + mx) % 2 == 0 or (y1 + my) % 2 == 0, (x2, y2) != (0, 0))
        return _texts(rng, f"{_IN}point M{_pt(mx, my)} is the midpoint of the line segment with endpoints A{_pt(x1, y1)} and B. What are the coordinates of B?", point(x2, y2), [
            (point(half(x1, mx), half(y1, my)), "That is the midpoint of A and M. M lies between A and B."),
            (point(mx - x1, my - y1), "That is how far M is from A in each direction. Go the same way again, starting from M."),
            (point(x1 + mx, y1 + my), "That adds the coordinates of A and M. Add the step from A to M to the coordinates of M."),
            (point(2 * x1 - mx, 2 * y1 - my), "That goes from M through A and beyond it. B is on the other side of M."),
            (point(2 * mx, 2 * my) if (x1, y1) != (0, 0) else None, "Those are the sums of the coordinates of A and B. Subtract the coordinates of A.")],
            f"From A to M the x-value changes by {_m(mx - x1)} and the y-value by {_m(my - y1)}. The same step from M leads to B: ({_joined(_m(mx), _m(mx - x1))}, {_joined(_m(my), _m(my - y1))}) = {point(x2, y2)}.", sub=sub, tags=tags, est=80)
    q = rng.choice([3, 4, 5])
    p = rng.choice([v for v in range(1, q) if math.gcd(v, q) == 1])
    ux, uy = _nz(rng, -4, 4), _nz(rng, -4, 4)
    x1, y1 = rng.randint(-8, 8), rng.randint(-8, 8)
    x2, y2 = x1 + q * ux, y1 + q * uy
    _need(abs(x2) <= 15, abs(y2) <= 15, (x1, y1) != (0, 0), (x2, y2) != (0, 0))
    point = lambda x, y: f"({_m(F(x))}, {_m(F(y))})"
    return _texts(rng, f"{_IN}point P lies on the line segment from A{_pt(x1, y1)} to B{_pt(x2, y2)}, and the distance from A to P is {p}/{q} of the distance from A to B. What are the coordinates of P?", point(x1 + p * ux, y1 + p * uy), [
        (point(x2 - p * ux, y2 - p * uy), f"That point is {p}/{q} of the way from B to A."),
        (point(F(x1 + x2, 2), F(y1 + y2, 2)), "That is the midpoint of the segment."),
        (point(p * ux, p * uy), f"That is how far P is from A in each direction. Add it to the coordinates of A."),
        (point(F(p * x2, q), F(p * y2, q)), f"That is {p}/{q} of the coordinates of B. Take {p}/{q} of the change from A to B, and add it to A."),
        (point(x1 + ux * (p + 1), y1 + uy * (p + 1)) if p + 1 < q else point(x1 + ux * (p - 1), y1 + uy * (p - 1)) if p > 1 else None, f"That point is {p + 1 if p + 1 < q else p - 1}/{q} of the way from A to B.")],
        f"From A to B the x-value changes by {_m(x2 - x1)} and the y-value by {_m(y2 - y1)}. {p}/{q} of these changes is {_m(p * ux)} and {_m(p * uy)}. So P is ({_joined(_m(x1), _m(p * ux))}, {_joined(_m(y1), _m(p * uy))}) = {point(x1 + p * ux, y1 + p * uy)}.", sub=sub, tags=tags, est=100, qtype="multi_step_math")


def _circle(h, k, square):
    part = lambda v, c: f"({_sh(-c, v)})²" if c else f"{v}²"
    return f"{part('x', h)} + {part('y', k)} = {_n(square)}"


@retrying
def cg_circle(rng, d):
    """Circle equation: center and radius (easy), write the equation (medium), the general form (hard)."""
    tags, sub = ["coordinate", "circle"], "circle_equation"
    h, k = _nz(rng, -9, 9), _nz(rng, -9, 9)
    r = rng.randint(2, 12)
    eq = _circle(h, k, r * r)
    if d == "easy":
        _need(abs(h) != abs(k))
        if rng.random() < 0.5:
            return _texts(rng, f"{_IN}what is the center of the circle with equation {eq}?", _pt(h, k), [
                (_pt(-h, -k), f"Both signs are reversed. {_sh(-h)} is 0 at x = {_m(h)}, not at x = {_m(-h)}."),
                (_pt(k, h), "The x-coordinate of the center comes from the part with x. These two have changed places."),
                (_pt(h, -k), f"The sign of the y-coordinate is reversed: {_sh(-k, 'y')} is 0 at y = {_m(k)}."),
                (_pt(-h, k), f"The sign of the x-coordinate is reversed: {_sh(-h)} is 0 at x = {_m(h)}.")],
                f"A circle with center (h, k) and radius r has the equation (x − h)² + (y − k)² = r². Here x − h is {_sh(-h)} and y − k is {_sh(-k, 'y')}, so the center is {_pt(h, k)}.", sub=sub, tags=tags, est=60)
        return _nums(rng, f"{_IN}what is the radius of the circle with equation {eq}?", r, [
            (r * r, "That is the square of the radius."),
            (2 * r, "That is the diameter."),
            (F(r * r, 2), f"The radius is the square root of {r * r}, not half of it."),
            (abs(h), f"That comes from the center, {_pt(h, k)}."), (abs(k), f"That comes from the center, {_pt(h, k)}.")],
            f"In (x − h)² + (y − k)² = r² the right side is the square of the radius: r² = {r * r}, so r = {r}.", sub=sub, tags=tags, est=60)
    if d == "medium":
        if rng.random() < 0.5:
            lead, square = f"center {_pt(h, k)} and radius {r}", r * r
            start = f"The center gives {_circle(h, k, r * r).split(' = ')[0]}, and the right side is the square of the radius, {r}² = {r * r}."
            wrong_square = [(r, "The right side is the square of the radius, not the radius."), (2 * r, "The right side is the square of the radius, not its double.")]
        else:
            a, b = _nz(rng, -7, 7), _nz(rng, -7, 7)
            square = a * a + b * b
            _need(abs(a) != abs(b))
            lead = f"center {_pt(h, k)} that passes through the point {_pt(h + a, k + b)}"
            start = f"The square of the radius is the square of the distance from the center to the point: {_br(a)}² + {_br(b)}² = {square}."
            wrong_square = [((h + a) ** 2 + (k + b) ** 2 or None, "That uses the distance from the origin to the point. Measure from the center."), (abs(a) + abs(b), "Square the horizontal and the vertical distance before adding them.")]
        same = lambda c: _circle(h, k, c)
        return _texts(rng, f"{_IN}which of the following is an equation of the circle with {lead}?", same(square), [
            (_circle(-h, -k, square), f"The signs are reversed: that circle has its center at {_pt(-h, -k)}."),
            *((same(c) if c and c != square else None, note) for c, note in wrong_square),
            (_circle(k, h, square) if h != k else None, f"That circle has its center at {_pt(k, h)}: the two coordinates have changed places."),
            (_circle(h, -k, square), f"That circle has its center at {_pt(h, -k)}.")],
            f"A circle with center (h, k) and radius r has the equation (x − h)² + (y − k)² = r². {start} The equation is {same(square)}.", sub=sub, tags=tags, est=80)
    c = h * h + k * k - r * r
    general = f"x² + y² {_pm(-2 * h)}x {_pm(-2 * k)}y {_pm(c)} = 0" if c else f"x² + y² {_pm(-2 * h)}x {_pm(-2 * k)}y = 0"
    why = f"Complete both squares. Half of {_m(-2 * h)} is {_m(-h)} and half of {_m(-2 * k)} is {_m(-k)}, so the equation becomes ({_sh(-h)})² + ({_sh(-k, 'y')})² = {_joined(h * h, k * k, _m(-c))} = {r * r}."
    if rng.random() < 0.5:
        return _nums(rng, f"{_IN}what is the radius of the circle with equation {general}?", r, [
            (r * r, "That is the square of the radius."),
            (abs(c), "The constant in this form is not the radius. Complete both squares first."),
            (h * h + k * k, f"That leaves out the constant, {_m(c)}, when both squares are completed." if c else None),
            (2 * r, "That is the diameter."),
            (abs(h) + abs(k), "That adds the coordinates of the center."),
            (math.isqrt(abs(c)) if math.isqrt(abs(c)) ** 2 == abs(c) else None, "The constant in this form is not the square of the radius. Complete both squares first.")],
            f"{why} The radius is √{r * r} = {r}.", sub=sub, tags=tags, est=100, qtype="multi_step_math")
    _need(abs(h) != abs(k))
    return _texts(rng, f"{_IN}what is the center of the circle with equation {general}?", _pt(h, k), [
        (_pt(-h, -k), f"Both signs are reversed: {_sh(-h)} is 0 at x = {_m(h)}."),
        (_pt(-2 * h, -2 * k), "Those are the coefficients of x and y. Halve them and reverse their signs."),
        (_pt(2 * h, 2 * k), "The coefficients of x and y still have to be halved."),
        (_pt(k, h), "The x-coordinate comes from the terms with x. These two have changed places.")],
        f"{why} The center is {_pt(h, k)}.", sub=sub, tags=tags, est=100, qtype="multi_step_math")


def _in(v):
    """A number after an operation sign: "5", "(−5)", "(2/3)"."""
    return f"({_m(v)})" if v < 0 or F(v).denominator > 1 else _m(v)


def _slope_line(m, b):
    """The line "y = (−1/2)x + 3" or "y = 3x"."""
    return "y = " + _joined(_t(F(m), "x") if F(m).denominator == 1 else f"{'−' if m < 0 else ''}({_m(abs(F(m)))})x", _m(b))


@retrying
def cg_lines(rng, d):
    """Parallel and perpendicular lines: slope from y = mx + b (easy), from Ax + By = C (medium), the equation (hard)."""
    rel = rng.choice(["parallel", "perpendicular"])
    tags, sub = ["coordinate", "slope", rel], "parallel_perpendicular"
    parallel = rel == "parallel"
    rule = "Parallel lines have equal slopes" if parallel else "The slopes of perpendicular lines multiply to −1"
    if d == "easy":
        m, b = rng.choice([F(v) for v in range(-7, 8) if v not in (0, 1, -1)] + [F(1, 2), F(-1, 3), F(2, 3), F(-3, 4), F(5, 2), F(-4, 5)]), _nz(rng, -10, 10)
        val = m if parallel else -1 / m
        return _nums(rng, f"{_IN}what is the slope of any line that is {rel} to the line {_slope_line(m, b)}?", val, [
            (-1 / m if parallel else m, f"That is the slope of a line {'perpendicular' if parallel else 'parallel'} to the given one."),
            (-m, "Parallel lines rise or fall in the same direction, so the sign stays the same." if parallel else "The slope has to be turned upside down as well as change its sign."),
            (1 / m, "Parallel lines have the same slope, not the reciprocal." if parallel else "The sign has to change too: one line rises and the other falls."),
            (F(b), "That is the y-intercept of the given line, not a slope.")],
            f"The slope of the given line is {_m(m)}. {rule}" + (f", so the slope is {_m(val)}." if parallel else f", so the other slope is −1 ÷ {_in(m)} = {_m(val)}."), sub=sub, tags=tags, est=60, signed=True)
    if d == "medium":
        A, B, C = _nz(rng, -7, 7), _nz(rng, -7, 7), rng.randint(-12, 12)
        _need(abs(A) != abs(B))
        m = F(-A, B)
        val = m if parallel else -1 / m
        line = f"{_joined(_t(A, 'x'), _t(B, 'y'))} = {_m(C)}"
        b = F(C, B)
        solved = f"{_t(B, 'y')} = {_joined(_t(-A, 'x'), _m(C))}"
        return _nums(rng, f"{_IN}what is the slope of any line that is {rel} to the line {line}?", val, [
            (-1 / m if parallel else m, f"That is the slope of a line {'perpendicular' if parallel else 'parallel'} to the given one."),
            (-val, "The x-term changes its sign when it is moved to the other side." if parallel else "The two slopes have opposite signs. One of the signs has been lost."),
            (F(-A) if parallel else F(1, A), f"The coefficient of y is {_m(B)}, not 1. Divide by it."),
            (F(A), "That is the coefficient of x. Solve for y to find the slope."),
            (b if b else None, "That is the y-intercept of the given line, not a slope.")],
            f"Solve for y: {solved}, so the slope of the given line is {_m(m)}. {rule}" + (f", so the slope is {_m(val)}." if parallel else f", so the other slope is −1 ÷ {_in(m)} = {_m(val)}."), sub=sub, tags=tags, est=80, signed=True)
    m, b = _nz(rng, -6, 6, 1, -1), _nz(rng, -9, 9)
    if parallel:
        s, x1 = F(m), _nz(rng, -6, 6)
    else:
        s, x1 = F(-1, m), m * _nz(rng, -3, 3)
    y1 = _nz(rng, -9, 9)
    bb = y1 - s * x1
    _need(bb, abs(bb) <= 40, bb != b, bb != y1, b != y1)
    wrong_s = F(-1, m) if parallel else F(m)
    cut = lambda sl: y1 - sl * x1
    return _texts(rng, f"{_IN}which of the following is an equation of the line through {_pt(x1, y1)} that is {rel} to the line {_slope_line(m, b)}?", _slope_line(s, bb), [
        (_slope_line(wrong_s, cut(wrong_s)) if cut(wrong_s).denominator <= 6 else None, f"That line is {'perpendicular' if parallel else 'parallel'} to the given one."),
        (_slope_line(-s, cut(-s)), f"That line passes through the point, but the sign of its slope is wrong. {rule}."),
        (_slope_line(s, b), f"The slope is right, but that line does not pass through {_pt(x1, y1)}: at x = {_m(x1)} it gives y = {_m(s * x1 + b)}."),
        (_slope_line(s, y1), f"{_m(y1)} is the value of y at x = {_m(x1)}, not at x = 0."),
        (_slope_line(s, y1 + s * x1), f"The product {_m(s)} · {_br(x1)} has to be subtracted from {_m(y1)}, not added.")],
        f"{rule}, so the slope is {_m(s)}. Put the point into {_slope_line(s, 0)} + b: {_m(y1)} = {_m(s * x1)} + b, so b = {_m(bb)}. The line is {_slope_line(s, bb)}.", sub=sub, tags=["coordinate", "line", rel], est=100, qtype="multi_step_math")


@retrying
def cg_point_on_line(rng, d):
    """A point that lies on a line (easy), a missing coordinate (medium), three points on one line (hard)."""
    tags, sub = ["coordinate", "line"], "points_on_lines"
    m, b = _nz(rng, -6, 6), _nz(rng, -10, 10)
    if d == "easy":
        x = _nz(rng, -5, 5)
        y = m * x + b
        slips = [(x, m * x - b), (x, -m * x + b), (y, x), (x, m * (x + b)), (-x, y), (x, y + m), (x + 1, y)]
        wrong = []
        for px, py in slips:
            if py != m * px + b and (px, py) != (x, y) and abs(py) <= 60:
                wrong.append((_pt(px, py), f"At x = {_m(px)} the line has y = {_plugged([m, b], px)} = {_m(m * px + b)}, not {_m(py)}."))
        return _texts(rng, f"{_IN}which of the following points lies on the line y = {_lin(m, b)}?", _pt(x, y), wrong,
                      f"Put x = {_m(x)} into the equation: y = {_plugged([m, b], x)} = {_m(y)}. So {_pt(x, y)} is on the line.", sub=sub, tags=tags, est=65)
    if d == "medium":
        x = _nz(rng, -8, 8)
        y = m * x + b
        if rng.random() < 0.4:
            return _nums(rng, f"{_IN}the point ({_m(x)}, k) lies on the line y = {_lin(m, b)}. What is the value of k?", y, [
                (m * x - b, f"The {_m(b)} has the wrong sign."),
                (m * x, f"That leaves out the {_m(b)}."),
                (m * (x + b), f"Multiply {_m(x)} by {_m(m)} before adding {_m(b)}." if m != 1 else None),
                (m + x + b, f"{_t(m, 'x')} means {_m(m)} times x, not {_m(m)} plus x."),
                (F(x - b, m), f"That is the x-value where y is {_m(x)}. Here {_m(x)} is the x-value."),
                (-m * x + b, f"{_m(m)} · {_br(x)} is {_m(m * x)}, not {_m(-m * x)}.")],
                f"Put x = {_m(x)} into the equation: k = {_plugged([m, b], x)} = {_m(y)}.", sub=sub, tags=tags, est=70, signed=True)
        _need(abs(m) > 1)
        return _nums(rng, f"{_IN}the point (k, {_m(y)}) lies on the line y = {_lin(m, b)}. What is the value of k?", x, [
            (y - b, f"That is {_t(m, 'k')}. Divide by {_m(m)}."),
            (F(y + b, m), f"{_m(b)} is part of the right side. Moving it to the other side changes its sign."),
            (m * y + b, f"{_m(y)} is the y-value. That puts it in for x."),
            (-x, f"{_m(y - b)} divided by {_m(m)} is {_m(x)}, not {_m(-x)}."),
            (F(y, m) - b if y % m == 0 else None, f"Take {_m(b)} from both sides before dividing by {_m(m)}."),
            (y - b - m, f"{_t(m, 'k')} means {_m(m)} times k, so divide by {_m(m)}; do not subtract it.")],
            f"Put y = {_m(y)} into the equation: {_m(y)} = {_lin(m, b, 'k')}. So {_t(m, 'k')} = {_m(y - b)} and k = {_m(x)}.", sub=sub, tags=tags, est=80, signed=True)
    m = rng.choice([F(v) for v in range(-5, 6) if v] + [F(1, 2), F(-1, 2), F(3, 2), F(-3, 2), F(2, 3), F(-2, 3)])
    q = m.denominator
    x1 = rng.randint(-6, 6)
    x2 = x1 + q * _nz(rng, -4, 4)
    x3 = x2 + q * _nz(rng, -4, 4)
    _need(x3 != x1, abs(x3) <= 12)
    y1 = rng.randint(-9, 9)
    y2, y3 = int(y1 + m * (x2 - x1)), int(y1 + m * (x3 - x1))
    _need(max(abs(y2), abs(y3)) <= 30, y3)
    return _nums(rng, f"{_IN}the points {_pt(x1, y1)}, {_pt(x2, y2)}, and ({_m(x3)}, k) lie on one line. What is the value of k?", y3, [
        (y2 + (y2 - y1), f"That is right only if x changes by the same amount each time. From {_m(x2)} to {_m(x3)} it changes by {_m(x3 - x2)}, not {_m(x2 - x1)}." if x3 - x2 != x2 - x1 else None),
        (y2 + (x3 - x2), f"The slope is {_m(m)}, not 1." if m != 1 else None),
        (y2 - m * (x3 - x2), "The sign of the slope is reversed."),
        (y1 + m * (x3 - x2), f"That starts from the first point. {_m(x3 - x2)} is the change in x from the second point."),
        (m * x3, "That leaves out where the line crosses the y-axis." if y1 != m * x1 else None),
        (y2 + F(x3 - x2) / m, f"The slope is the change in y divided by the change in x, {_m(m)}, not the other way round." if abs(m) != 1 else None)],
        f"The slope is ({_gap(y1, y2)})/({_gap(x1, x2)}) = {_m(m)}. From {_m(x2)} to {_m(x3)}, x changes by {_m(x3 - x2)}, so y changes by {_br(m)} · {_br(x3 - x2)} = {_m(m * (x3 - x2))}, and k = {_joined(_m(y2), _m(m * (x3 - x2)))} = {_m(y3)}.", sub=sub, tags=["coordinate", "collinear"], est=95, qtype="multi_step_math", signed=True)


@retrying
def cg_parallel_distance(rng, d):
    """Parallel lines: how far apart horizontal and vertical ones are (easy), where slanted ones cross an axis (medium),
    how far apart slanted ones are (hard)."""
    tags, sub = ["coordinate", "distance", "parallel"], "parallel_perpendicular"
    if d == "easy":
        b1, b2, v = _nz(rng, -20, 20), _nz(rng, -20, 20), rng.choice(["x", "y"])
        val = abs(b1 - b2)
        _need(b1 != b2, b1 != -b2)
        return _nums(rng, f"{_IN}what is the distance between the lines {v} = {_m(b1)} and {v} = {_m(b2)}?", val, [
            (abs(b1 + b2), "The distance is the difference of the two numbers, not their sum." if b1 * b2 > 0 else f"One line is on each side of the {'y' if v == 'x' else 'x'}-axis, so the two distances from it are added."),
            (abs(abs(b1) - 0), f"That is the distance of the first line from the {'y' if v == 'x' else 'x'}-axis."),
            (abs(b2), f"That is the distance of the second line from the {'y' if v == 'x' else 'x'}-axis."),
            (F(val, 2), "That is the distance from either line to the line halfway between them."),
            (val + 1, "That counts both ends. The distance is the difference of the two numbers.")],
            f"Both lines are {'vertical' if v == 'x' else 'horizontal'}, so the distance between them is |{_m(b1)} − {_br(b2)}| = {val}.", sub=sub, tags=tags, est=55)
    if d == "medium":
        m, b1, b2 = rng.choice([F(v) for v in (-6, -5, -4, -3, -2, 2, 3, 4, 5, 6)] + [F(1, 2), F(1, 3), F(3, 2), F(2, 3), F(-1, 2), F(-3, 4)]), _nz(rng, -18, 18), _nz(rng, -18, 18)
        gap = abs(b1 - b2)
        val = F(gap) / abs(m)
        _need(gap, val.denominator == 1, val != gap, F(b1) / m % 1 == 0)
        z1, z2 = F(-b1) / m, F(-b2) / m
        return _nums(rng, f"{_IN}the lines {_slope_line(m, b1)} and {_slope_line(m, b2)} are parallel. How many units apart are the points where the two lines cross the x-axis?", val, [
            (gap, "That is how far apart they cross the y-axis."),
            (gap * abs(m), f"The horizontal gap is the vertical gap divided by {_m(abs(m))}, not multiplied by it."),
            (abs(z1 + z2), "Subtract the two x-values to find how far apart they are; do not add them." if z1 * z2 > 0 else None),
            (abs(z1), "That is how far the first crossing point is from the origin."),
            (abs(z2), "That is how far the second crossing point is from the origin."),
            (F(abs(b1 + b2)) / abs(m), "One of the two constants has the wrong sign.")],
            f"Put y = 0. The first line crosses the x-axis at x = {_m(z1)} and the second at x = {_m(z2)}. The points are |{_m(z1)} − {_br(z2)}| = {_n(val)} units apart.", sub=sub, tags=tags, est=90)
    p, q, c = rng.choice([(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 15, 17), (15, 8, 17)])
    s, k = rng.choice([-1, 1]), rng.randint(1, 5)
    m, gap, val = F(s * p, q), k * c, k * q
    b1 = rng.randint(-12, 12)
    b2 = b1 + rng.choice([-1, 1]) * gap
    _need(b1, b2)
    return _nums(rng, f"{_IN}what is the shortest distance between the parallel lines {_slope_line(m, b1)} and {_slope_line(m, b2)}?", val, [
        (gap, "That is the vertical distance between the lines. The shortest distance is measured at a right angle to them."),
        (k * p, f"That is the other leg of the right triangle: use the part of the slope that goes across, {q}, not the part that goes up, {p}."),
        (F(gap * q, p), "That is the horizontal distance between the lines. The shortest distance is measured at a right angle to them."),
        (gap - k, f"The shortest distance is {q}/{c} of the vertical distance, not {c - 1}/{c}."),
        (F(gap * c, q), f"The shortest distance is less than the vertical distance: multiply by {q}/{c}, not by {c}/{q}.")],
        f"The vertical distance is |{_m(b1)} − {_br(b2)}| = {gap}. A line with slope {_m(m)} goes {q} across for every {p} {'up' if s > 0 else 'down'}, along a length of √({p}² + {q}²) = {c}. The vertical segment and the shortest segment form a right triangle of the same shape, so the shortest distance is {gap} · {q}/{c} = {val}.", sub=sub, tags=tags, est=115, qtype="multi_step_math")


@retrying
def cg_area_coords(rng, d):
    """Area of a figure from vertex coordinates."""
    tags, sub = ["coordinate", "area"], "distance_midpoint"
    if d == "easy":
        x1, y1, w, h = rng.randint(-8, 4), rng.randint(-8, 4), rng.randint(3, 12), rng.randint(3, 12)
        _need(w != h, x1, y1)
        return _nums(rng, f"{_IN}a rectangle has vertices {_pt(x1, y1)}, {_pt(x1 + w, y1)}, {_pt(x1 + w, y1 + h)}, and {_pt(x1, y1 + h)}. What is its area, in square units?", w * h, [
            (2 * (w + h), "That is the perimeter of the rectangle."),
            (w + h, "That adds the two side lengths. Multiply them."),
            (F(w * h, 2), "That is the area of half the rectangle, a triangle."),
            (abs((x1 + w) * (y1 + h)), "The side lengths are differences of coordinates, not the coordinates themselves."),
            (w * w, f"The sides are {w} and {h} units long. That takes both to be {w}.")],
            f"The sides are |{_gap(x1, x1 + w)}| = {w} and |{_gap(y1, y1 + h)}| = {h} units long, so the area is {w} · {h} = {w * h}.", sub=sub, tags=tags, est=70)
    if d == "medium":
        x1, y1, base, h, off = rng.randint(-8, 4), rng.randint(-6, 4), rng.randint(4, 14), rng.randint(3, 12), rng.randint(-3, 16)
        up = rng.choice([-1, 1])
        _need(base * h % 2 == 0, off not in (0, base), y1, y1 + up * h)
        apex = (x1 + off, y1 + up * h)
        return _nums(rng, f"{_IN}what is the area, in square units, of the triangle with vertices {_pt(x1, y1)}, {_pt(x1 + base, y1)}, and {_pt(*apex)}?", base * h // 2, [
            (base * h, "That is base times height. A triangle has half of that area."),
            (F(base * abs(apex[1]), 2), f"The height is measured from the base, at y = {_m(y1)}, not from the x-axis."),
            (F(abs(off) * h, 2), f"The base runs from x = {_m(x1)} to x = {_m(x1 + base)}, a length of {base}."),
            (base + h, "Multiply base and height, and halve the product."),
            (F(abs(x1 + base) * h, 2) if x1 + base else None, f"The base is {base} units long: the difference of the x-values, not one of them.")],
            f"The first two vertices have the same y-value, so they are the ends of a horizontal base of length |{_gap(x1, x1 + base)}| = {base}. The height is the vertical distance to the third vertex, |{_gap(y1, apex[1])}| = {h}. The area is ½ · {base} · {h} = {base * h // 2}.", sub=sub, tags=tags, est=85)
    x1, y1 = rng.randint(-6, 4), rng.randint(-6, 4)
    ax, ay, bx, by = rng.randint(3, 9), rng.randint(1, 6), rng.randint(1, 6), rng.randint(3, 9)
    _need(ax > bx, by > ay)
    twice = ax * by - ay * bx
    _need(twice % 2 == 0)
    val, W, H = twice // 2, ax, by
    corner = [(F(ax * ay, 2)), F(bx * by, 2), F((ax - bx) * (by - ay), 2)]
    side = lambda x, y: x * x + y * y
    return _nums(rng, f"{_IN}what is the area, in square units, of the triangle with vertices {_pt(x1, y1)}, {_pt(x1 + ax, y1 + ay)}, and {_pt(x1 + bx, y1 + by)}?", val, [
        (W * H, f"That is the area of the rectangle, {W} by {H}, that just holds the triangle."),
        (F(W * H, 2), f"The triangle is not half of the {W}-by-{H} rectangle that just holds it: none of its sides runs along the whole length of one."),
        (twice, "That is twice the area."),
        (sum(corner), "That is the area of the three corners to be cut off, not of the triangle that is left."),
        (W * H - corner[0] - corner[1], "A third corner still has to be cut off."),
        (F(ax * ay + bx * by, 2), "Those are two of the corners outside the triangle.")],
        f"Draw the rectangle that just holds the triangle: {W} by {H}, with area {W * H}. Outside the triangle there are three right triangles with areas {_n(float(corner[0]))}, {_n(float(corner[1]))}, and {_n(float(corner[2]))}. The area is {W * H} − {_n(float(sum(corner)))} = {val}.", sub=sub, tags=tags, est=115, qtype="multi_step_math")


@retrying
def cg_transform(rng, d):
    """Images of points: reflections in the axes and shifts (easy, medium), and two moves in a row or a turn (hard)."""
    tags, sub = ["coordinate", "transformation"], "points_on_lines"
    x, y = _nz(rng, -9, 9), _nz(rng, -9, 9)
    _need(abs(x) != abs(y))
    if d == "easy":
        axis = rng.choice(["x-axis", "y-axis"])
        over_x = axis == "x-axis"
        image = (x, -y) if over_x else (-x, y)
        ask = rng.choice([f"{_IN}the point {_pt(x, y)} is reflected across the {axis}. What are the coordinates of its image?",
                          f"{_IN}what is the image of the point {_pt(x, y)} after a reflection across the {axis}?"])
        return _texts(rng, ask, _pt(*image), [
            (_pt(-image[0], -image[1]), f"That is the reflection across the {'y' if over_x else 'x'}-axis."),
            (_pt(-x, -y), "That is what two reflections give, one across each axis."),
            (_pt(y, x), "Swapping the coordinates is a reflection across the line y = x."),
            (_pt(-y, -x), "A reflection across an axis does not swap the coordinates."),
            (_pt(*image[::-1]), "The sign is right, but the coordinates have changed places.")],
            f"The image is as far from the {axis} as the point, on the other side. The {'x' if over_x else 'y'}-coordinate stays the same and the {'y' if over_x else 'x'}-coordinate changes its sign: {_pt(*image)}.", sub=sub, tags=tags, est=60)
    if d == "medium":
        dx, dy = _nz(rng, -8, 8), _nz(rng, -8, 8)
        _need(abs(dx) != abs(dy))
        move = lambda n, plus, minus: f"{_count(abs(n), 'units')} {plus if n > 0 else minus}"
        shift = f"{move(dx, 'to the right', 'to the left')} and {move(dy, 'up', 'down')}"
        if rng.random() < 0.5:
            return _texts(rng, f"{_IN}the point {_pt(x, y)} is translated {shift}. What are the coordinates of its image?", _pt(x + dx, y + dy), [
                (_pt(x - dx, y - dy), "Both moves go the wrong way."),
                (_pt(x + dy, y + dx), "A move to the side changes x, and a move up or down changes y. The two have been exchanged."),
                (_pt(x + dx, y - dy), "The move up or down goes the wrong way."),
                (_pt(x - dx, y + dy), "The move to the side goes the wrong way.")],
                f"The move to the side changes x by {_m(dx)} and the move {'up' if dy > 0 else 'down'} changes y by {_m(dy)}: ({_joined(_m(x), _m(dx))}, {_joined(_m(y), _m(dy))}) = {_pt(x + dx, y + dy)}.", sub=sub, tags=tags, est=65)
        return _texts(rng, f"{_IN}the image of point P after a translation {shift} is {_pt(x, y)}. What are the coordinates of P?", _pt(x - dx, y - dy), [
            (_pt(x + dx, y + dy), "That moves the image once more in the same way. Go back from the image to find P."),
            (_pt(x - dy, y - dx), "A move to the side changes x, and a move up or down changes y. The two have been exchanged."),
            (_pt(x - dx, y + dy), "The move up or down has not been undone."),
            (_pt(x + dx, y - dy), "The move to the side has not been undone.")],
            f"Undo the translation. The x-coordinate of P is {_gap(dx, x)} = {_m(x - dx)}, and the y-coordinate is {_gap(dy, y)} = {_m(y - dy)}. So P is {_pt(x - dx, y - dy)}.", sub=sub, tags=tags, est=75)
    turns = {"rotated 90° counterclockwise about the origin": (lambda a, b: (-b, a), "A 90° counterclockwise turn about the origin takes (x, y) to (−y, x)"),
             "rotated 90° clockwise about the origin": (lambda a, b: (b, -a), "A 90° clockwise turn about the origin takes (x, y) to (y, −x)"),
             "rotated 180° about the origin": (lambda a, b: (-a, -b), "A 180° turn about the origin takes (x, y) to (−x, −y)"),
             "reflected across the line y = x": (lambda a, b: (b, a), "A reflection across the line y = x takes (x, y) to (y, x)")}
    name, (f, rule) = rng.choice(list(turns.items()))
    others = {k: g for k, (g, _r) in turns.items() if k != name}
    if "90°" in name and rng.random() < 0.5:
        return _texts(rng, f"{_IN}the point {_pt(x, y)} is {name}. What are the coordinates of its image?", _pt(*f(x, y)), [
            *((_pt(*g(x, y)), f"That is the image when the point is {k}.") for k, g in others.items()),
            (_pt(x, -y), "That is the image after a reflection across the x-axis."),
            (_pt(-x, y), "That is the image after a reflection across the y-axis.")],
            f"{rule}. Here x = {_m(x)} and y = {_m(y)}, so the image is {_pt(*f(x, y))}.", sub=sub, tags=tags, est=80)
    dx, dy = _nz(rng, -7, 7), _nz(rng, -7, 7)
    move = f"{_count(abs(dx), 'units')} to the {'right' if dx > 0 else 'left'} and {_count(abs(dy), 'units')} {'up' if dy > 0 else 'down'}"
    ix, iy = f(x, y)
    ox, oy = f(x + dx, y + dy)
    return _texts(rng, f"{_IN}the point {_pt(x, y)} is {name}, and the image is then translated {move}. What are the coordinates of the final image?", _pt(ix + dx, iy + dy), [
        (_pt(ox, oy), "That does the two moves in the wrong order."),
        (_pt(ix, iy), "That is the image after the first move only."),
        (_pt(ix - dx, iy - dy), "The translation goes the wrong way."),
        *((_pt(g(x, y)[0] + dx, g(x, y)[1] + dy), f"That is the result when the point is first {k}.") for k, g in others.items())],
        f"{rule}, so {_pt(x, y)} goes to {_pt(ix, iy)}. The translation then adds {_m(dx)} to x and {_m(dy)} to y: {_pt(ix + dx, iy + dy)}.", sub=sub, tags=tags, est=100, qtype="multi_step_math")


# --------------------------------------------------------------------------- #
# angles_polygons (also drawn by the SAT and the PSATs, and typed there: typed_gen.py)
# --------------------------------------------------------------------------- #
@retrying
def ap_transversal(rng, d):
    """Angle pairs formed by parallel lines and a transversal."""
    if d == "easy":
        a = _nz(rng, 31, 149, 90, 60, 120)
        name, equal = rng.choice([("corresponding", True), ("alternate interior", True), ("alternate exterior", True), ("same-side interior", False), ("same-side exterior", False)])
        val = a if equal else 180 - a
        prompt = rng.choice([f"Two parallel lines are cut by a transversal. One of a pair of {name} angles measures {a}°. What is the measure, in degrees, of the other angle of the pair?",
                             f"A transversal crosses two parallel lines. If one angle measures {a}°, what is the measure, in degrees, of its {name} angle?"])
        why = (f"When the lines are parallel, {name} angles have equal measures, so the other angle is {a}° too." if equal else
               f"When the lines are parallel, {name} angles are supplementary: 180° − {a}° = {val}°.")
        return _nums(rng, prompt, val, [
            (180 - val, f"The two angles are {'equal, not supplementary' if equal else 'supplementary, not equal'}: they lie {'at matching places' if name == 'corresponding' else 'on opposite sides of the transversal' if equal else 'on the same side of the transversal'}."),
            (abs(90 - a), "That measures from a right angle. No right angle is given."),
            (360 - a, "That is what is left of a full turn around one point. These angles are at two different points."),
            (F(val, 2), "Nothing here cuts an angle in half.")], why, sub="parallel_lines", tags=["geometry", "angles", "parallel"], est=60)
    if d == "medium":
        k, c, x = rng.randint(2, 6), rng.randint(3, 40), rng.randint(8, 32)
        angle = k * x + c
        _need(20 <= angle <= 160, angle != 90)
        name, equal = rng.choice([("alternate interior", True), ("corresponding", True), ("same-side interior", False)])
        other = angle if equal else 180 - angle
        why = (f"The angles are equal: {k}x + {c} = {other}. So {k}x = {other - c} and x = {x}." if equal else
               f"The angles are supplementary: ({k}x + {c}) + {other} = 180. So {k}x = {180 - other - c} and x = {x}.")
        return _nums(rng, f"Two parallel lines are cut by a transversal. Two {name} angles measure ({k}x + {c})° and {other}°. What is the value of x?", x, [
            (F((180 - other if equal else other) - c, k), f"{name.capitalize()} angles are {'equal; they do not have to add up to 180°' if equal else 'supplementary; they are not equal'}."),
            (angle, f"That is the measure of the angle ({k}x + {c})°, not x."),
            (F(other if equal else 180 - other, k), f"Take {c} away before dividing by {k}."),
            (k * x, f"That is {k}x. Divide by {k}."),
            (F((other if equal else 180 - other) + c, k), f"{c} is added to {k}x, so subtract it from the other side.")],
            why, sub="parallel_lines", tags=["geometry", "angles", "parallel"], est=80)
    k1, k2, x, c1 = rng.randint(2, 6), rng.randint(2, 6), rng.randint(8, 32), _nz(rng, -20, 40)
    a1 = k1 * x + c1
    c2 = 180 - a1 - k2 * x
    _need(k1 != k2, c2, abs(c2) <= 60, 25 <= a1 <= 155, a1 != 90)
    small, large = sorted((a1, 180 - a1))
    ask, val = rng.choice([("smaller", small), ("larger", large)])
    even = F(c2 - c1, k1 - k2)                      # the x that makes the two expressions equal
    total = _joined(f"{k1 + k2}x", c1 + c2)
    return _nums(rng, f"Two parallel lines are cut by a transversal. A pair of same-side interior angles measure ({_joined(f'{k1}x', c1)})° and ({_joined(f'{k2}x', c2)})°. What is the measure, in degrees, of the {ask} of the two angles?", val, [
        (x, "That is the value of x, not the measure of an angle."),
        (large if ask == "smaller" else small, f"That is the {'larger' if ask == 'smaller' else 'smaller'} of the two angles."),
        (k1 * even + c1 if 0 < k1 * even + c1 < 180 else None, "Same-side interior angles are supplementary. That sets the two expressions equal."),
        (large - small, "That is the difference of the two angles."),
        (90, "The two angles add up to 180°, but they are not equal.")],
        f"Same-side interior angles are supplementary, so {total} = 180 and x = {x}. The angles measure {a1}° and {180 - a1}°, and the {ask} is {val}°.",
        sub="parallel_lines", tags=["geometry", "angles", "parallel"], est=95, qtype="multi_step_math")


@retrying
def ap_triangle(rng, d):
    """Triangle angle sum, isosceles, exterior angles."""
    tags = ["geometry", "angles", "triangle"]
    if d == "easy":
        a, b = rng.randint(20, 95), rng.randint(20, 80)
        c = 180 - a - b
        _need(c >= 15, a != b)
        prompt = rng.choice([f"Two angles of a triangle measure {a}° and {b}°. What is the measure, in degrees, of the third angle?",
                             f"In triangle ABC, the measure of angle A is {a}° and the measure of angle B is {b}°. What is the measure, in degrees, of angle C?"])
        return _nums(rng, prompt, c, [
            (a + b, "That is the sum of the two given angles. Subtract it from 180°."),
            (360 - a - b, "The angles of a triangle add up to 180°, not 360°."),
            (180 - max(a, b), f"Subtract both given angles, not only the {max(a, b)}° angle."),
            (90 - min(a, b), "That treats the triangle as a right triangle, which is not given."),
            (abs(a - b), "Subtract both angles from 180°, not one from the other.")],
            f"The angles of a triangle add up to 180°, so the third one is 180° − {a}° − {b}° = {c}°.", sub="triangle_angles", tags=tags, est=60)
    if d == "medium":
        kind = rng.choice(["base", "vertex", "exterior"])
        if kind == "base":
            v = _nz(rng, 20, 140, 60)
            _need(v % 2 == 0)
            base = (180 - v) // 2
            return _nums(rng, f"In an isosceles triangle, the angle between the two sides of equal length measures {v}°. What is the measure, in degrees, of each of the other two angles?", base, [
                (180 - v, "That is both base angles together. Halve it."),
                (v, "The two equal angles are the ones across from the equal sides, not the one between them."),
                (F(v, 2), f"Subtract {v}° from 180° before halving."),
                (F(360 - v, 2), "The angles of a triangle add up to 180°, not 360°."),
                (90 - v if v < 90 else None, "That makes the angles add up to 90°, as the two acute angles of a right triangle do.")],
                f"The other two angles are equal, and they add up to 180° − {v}° = {180 - v}°. Each is {180 - v}° ÷ 2 = {base}°.", sub="triangle_angles", tags=tags, est=75)
        if kind == "vertex":
            b = _nz(rng, 20, 85, 45, 60)
            return _nums(rng, f"An isosceles triangle has two angles that each measure {b}°. What is the measure, in degrees, of the third angle?", 180 - 2 * b, [
                (180 - b, f"There are two angles of {b}°. Subtract both."),
                (2 * b, f"That is the sum of the two {b}° angles. Subtract it from 180°."),
                (F(180 - b, 2), f"That would be the size of two equal angles if only one angle were {b}°."),
                (b, "Three equal angles would each measure 60°."),
                (360 - 2 * b, "The angles of a triangle add up to 180°, not 360°.")],
                f"The angles add up to 180°, so the third one is 180° − 2 · {b}° = {180 - 2 * b}°.", sub="triangle_angles", tags=tags, est=70)
        a, b = rng.randint(25, 80), rng.randint(25, 80)
        _need(a != b, a + b != 90)
        return _nums(rng, f"Two interior angles of a triangle measure {a}° and {b}°. What is the measure, in degrees, of the exterior angle at the third vertex?", a + b, [
            (180 - a - b, "That is the interior angle at the third vertex. The exterior angle and it add up to 180°."),
            (360 - a - b, "That is what is left of a full turn, not of a straight line."),
            (180 - a, f"That is the exterior angle at the {a}° vertex."),
            (180 - b, f"That is the exterior angle at the {b}° vertex.")],
            f"The third interior angle is 180° − {a}° − {b}° = {180 - a - b}°. The exterior angle makes a straight line with it: 180° − {180 - a - b}° = {a + b}°, which is the sum of the other two interior angles.",
            sub="triangle_angles", tags=tags, est=80)
    if rng.random() < 0.5:
        p, q, r = rng.choice([(1, 2, 3), (2, 3, 4), (3, 4, 5), (2, 2, 5), (1, 3, 5), (3, 5, 7), (4, 5, 6), (2, 7, 9), (1, 4, 7), (1, 3, 8), (3, 7, 10), (2, 5, 8), (1, 5, 6), (4, 7, 9), (2, 3, 5)])
        k = 180 // (p + q + r)
        ask, val = rng.choice([("largest", r * k), ("smallest", p * k)])
        return _nums(rng, f"The measures of the three angles of a triangle are in the ratio {p}:{q}:{r}. What is the measure, in degrees, of the {ask} angle?", val, [
            (k, f"That is one part of the ratio. The {ask} angle has {r if ask == 'largest' else p} parts."),
            (p * k if ask == "largest" else r * k, f"That is the {'smallest' if ask == 'largest' else 'largest'} angle."),
            (q * k, "That is one of the other angles."),
            (2 * val if 2 * val < 180 else None, "The angles of a triangle add up to 180°, not 360°."),
            (F(180, 3), "The angles are in a ratio, so they are not all equal.")],
            f"Let the angles be {_t(p, 'x')}, {_t(q, 'x')}, and {_t(r, 'x')} degrees. They add up to {p + q + r}x = 180, so x = {k}. The {ask} is {r if ask == 'largest' else p} · {k} = {val}°.",
            sub="triangle_angles", tags=tags, est=90, qtype="multi_step_math")
    x, k1, k2 = rng.randint(10, 40), rng.randint(1, 5), rng.randint(1, 5)
    c1, c2 = _nz(rng, -20, 30), _nz(rng, -20, 30)
    angles = [k1 * x + c1, k2 * x + c2]
    third = 180 - sum(angles)
    _need(third >= 15, min(angles) >= 15, len({*angles, third}) == 3, k1 + k2 >= 3)
    angles.append(third)
    val = max(angles)
    return _nums(rng, f"The angles of a triangle measure ({_joined(_t(k1, 'x'), c1)})°, ({_joined(_t(k2, 'x'), c2)})°, and {third}°. What is the measure, in degrees, of the largest angle?", val, [
        (x, "That is the value of x, not the measure of an angle."),
        (min(angles), "That is the smallest angle."),
        (sorted(angles)[1], "That is the angle in the middle."),
        (third if val != third else angles[0], "Work out all three angles before choosing the largest."),
        (180 - third, f"That is the other two angles together.")],
        f"The angles add up to 180°: {_joined(f'{k1 + k2}x', c1 + c2)} + {third} = 180, so x = {x}. They measure {angles[0]}°, {angles[1]}°, and {third}°, and the largest is {val}°.",
        sub="triangle_angles", tags=tags, est=95, qtype="multi_step_math")


_POLYGON = {4: "quadrilateral", 5: "pentagon", 6: "hexagon", 7: "heptagon", 8: "octagon", 9: "nonagon", 10: "decagon", 12: "dodecagon"}


def _a_polygon(n):
    return f"{'an' if n == 8 else 'a'} {_POLYGON[n]}"


@retrying
def ap_polygon(rng, d):
    """Polygon interior-angle sums, regular polygon angles, sides from an angle."""
    tags = ["geometry", "angles", "polygon"]
    if d == "easy":
        n = rng.choice([4, 5, 6, 7, 8, 9, 10, 12])
        val = 180 * (n - 2)
        prompt = rng.choice([f"What is the sum, in degrees, of the interior angles of {_a_polygon(n)}?",
                             f"What is the sum, in degrees, of the interior angles of a convex polygon with {n} sides?"])
        return _nums(rng, prompt, val, [
            (180 * n, f"Diagonals from one vertex cut the polygon into {n - 2} triangles, not {n}."),
            (360, "That is the sum of the exterior angles, one at each vertex, of any convex polygon."),
            (180 * (n - 1), f"Diagonals from one vertex cut the polygon into {n - 2} triangles, not {n - 1}."),
            (180 * (n - 3), f"{n - 3} is the number of diagonals from one vertex. They make {_count(n - 2, 'triangles')}."),
            (90 * n, "That would be right if every angle were a right angle.")],
            f"Diagonals from one vertex cut the polygon into {n} − 2 = {_count(n - 2, 'triangles')}, each with an angle sum of 180°: 180° · {n - 2} = {_n(val)}°.", sub="polygon_angles", tags=tags, est=65)
    if d == "medium":
        n = rng.choice([5, 6, 8, 9, 10, 12, 15, 18, 20])
        inside, outside = 180 - 360 // n, 360 // n
        shape = f"regular {_POLYGON[n]}" if n in _POLYGON and rng.random() < 0.7 else f"regular polygon with {n} sides"
        if rng.random() < 0.5:
            return _nums(rng, f"What is the measure, in degrees, of each interior angle of a {shape}?", inside, [
                (outside, "That is each exterior angle."),
                (180 * (n - 2), f"That is the sum of all {n} interior angles. Divide by {n}."),
                (F(180 * (n - 2), n - 2), f"The angles are shared by {n} vertices, not by {n - 2} triangles."),
                (F(180 * (n - 1), n), f"The sum of the angles is 180° · ({n} − 2), not 180° · ({n} − 1)."),
                (F(180, n), "An angle sum of 180° belongs to a triangle.")],
                f"The interior angles add up to 180° · ({n} − 2) = {_n(180 * (n - 2))}°. The {n} angles are equal, so each is {_n(180 * (n - 2))}° ÷ {n} = {inside}°.", sub="polygon_angles", tags=tags, est=80)
        return _nums(rng, f"What is the measure, in degrees, of each exterior angle of a {shape}?", outside, [
            (inside, "That is each interior angle."),
            (F(180, n), "The exterior angles, one at each vertex, add up to 360°, not 180°."),
            (F(360, n - 2), f"There are {n} exterior angles, not {n - 2}."),
            (360 - inside, "The exterior angle makes a straight line, not a full turn, with the interior angle."),
            (2 * outside, "Count one exterior angle at each vertex, not two.")],
            f"The exterior angles, one at each vertex, add up to 360°. The {n} of them are equal, so each is 360° ÷ {n} = {outside}°.", sub="polygon_angles", tags=tags, est=75)
    n = rng.choice([5, 6, 8, 9, 10, 12, 15, 18, 20, 24, 30, 36])
    form = rng.randrange(3)
    if form == 0:
        out = 360 // n
        return _nums(rng, f"Each interior angle of a regular polygon measures {180 - out}°. How many sides does the polygon have?", n, [
            (out, "That is the measure of each exterior angle, not the number of sides."),
            (n - 2, f"360 ÷ {out} is the number of sides already. Do not subtract 2."),
            (n + 2, f"360 ÷ {out} is the number of sides already. Do not add 2."),
            (F(180, out), "The exterior angles add up to 360°, not 180°."),
            (F(360, 180 - out), "Divide 360° by an exterior angle, not by an interior angle.")],
            f"Each exterior angle is 180° − {180 - out}° = {out}°. The exterior angles add up to 360°, so there are 360 ÷ {out} = {n} sides.", sub="polygon_angles", tags=tags, est=90, qtype="multi_step_math")
    if form == 1:
        total = 180 * (n - 2)
        return _nums(rng, f"The interior angles of a convex polygon add up to {_n(total)}°. How many sides does the polygon have?", n, [
            (n - 2, f"That is the number of triangles, {_n(total)} ÷ 180. The polygon has 2 more sides."),
            (n - 1, "The number of sides is 2 more than the number of triangles, not 1 more."),
            (n - 4, "Add 2 to the number of triangles; do not subtract it."),
            (F(total, 360), "Each triangle in the polygon has an angle sum of 180°, not 360°."),
            (n + 2, "Add 2 to the number of triangles only once.")],
            f"If the polygon has n sides, 180(n − 2) = {_n(total)}. So n − 2 = {n - 2} and n = {n}.", sub="polygon_angles", tags=tags, est=85, qtype="multi_step_math")
    n = rng.choice([5, 6, 8, 9, 10, 12, 15, 18, 20, 24, 30, 36])
    out = 360 // n
    ratio = F(180 - out, out)
    _need(ratio.denominator == 1, ratio > 1)
    return _nums(rng, f"In a regular polygon, each interior angle is {_n(ratio)} times as large as each exterior angle. How many sides does the polygon have?", n, [
        (out, "That is the measure of each exterior angle, not the number of sides."),
        (2 * ratio, f"An interior angle and its exterior angle make {ratio + 1} equal parts of 180°, not {ratio}."),
        (ratio + 1, "That is the number of equal parts in 180°. The exterior angles add up to 360°."),
        (180 - out, "That is the measure of each interior angle."),
        (n + 2, f"360 ÷ {out} is the number of sides already. Do not add 2.")],
        f"The two angles add up to 180°. If the exterior angle measures x°, then {_n(ratio)}x + x = 180 and x = {out}. The exterior angles add up to 360°, so there are 360 ÷ {out} = {n} sides.", sub="polygon_angles", tags=tags, est=95, qtype="multi_step_math")


ap_polygon.small_space = True


@retrying
def ap_pairs(rng, d):
    """Complementary, supplementary and vertical angles (hard: from a description, or in a quadrilateral)."""
    tags = ["geometry", "angles", "pairs"]
    if d == "easy":
        kind, total, other = rng.choice([("complement", 90, 180), ("supplement", 180, 90)])
        a = _nz(rng, 8, 82, 45) if total == 90 else _nz(rng, 12, 168, 90)
        val = total - a
        prompt = rng.choice([f"What is the measure, in degrees, of the {kind} of an angle that measures {a}°?",
                             f"Two angles are {kind}ary, and one of them measures {a}°. What is the measure, in degrees, of the other?"])
        return _nums(rng, prompt, val, [
            (other - a, f"That makes the two angles add up to {other}°. {kind.capitalize()}ary angles add up to {total}°."),
            (a - 90 if a > 90 else None, "That takes 90° away from the angle. Take the angle away from 180°."),
            (a, f"{kind.capitalize()}ary angles have a fixed sum. They are not equal."),
            (360 - a, "That is what is left of a full turn."),
            (total + a, f"Subtract the given angle from {total}°; do not add it."),
            (F(val, 2), f"The other angle is all of what is left of {total}°, not half of it.")],
            f"{kind.capitalize()}ary angles add up to {total}°: {total}° − {a}° = {val}°.", sub="parallel_lines", tags=tags, est=55)
    if d == "medium":
        x, k1, k2 = rng.randint(5, 40), rng.randint(1, 6), rng.randint(1, 6)
        c1 = _nz(rng, -15, 30)
        kind = rng.choice(["supplementary", "complementary", "vertical"])
        _need(k1 != k2, k1 * x + c1 >= 10)
        one = f"({_joined(_t(k1, 'x'), c1)})°"
        if kind == "vertical":
            c2 = (k1 - k2) * x + c1
            _need(c2, abs(c2) <= 90, k1 * x + c1 <= 170)
            return _nums(rng, f"Two lines cross. Two vertical angles at the crossing measure {one} and ({_joined(_t(k2, 'x'), c2)})°. What is the value of x?", x, [
                (F(180 - c1 - c2, k1 + k2), "Vertical angles are equal. They do not have to add up to 180°."),
                (k1 * x + c1, "That is the measure of each angle, not x."),
                (F(c2 - c1, k1 + k2), "Subtract one x-term from the other to bring them together; do not add them."),
                (F(c2 + c1, k1 - k2), "Subtract the constants to bring them together; do not add them."),
                (abs(c2 - c1), f"That is {abs(k1 - k2)}x. Divide by {abs(k1 - k2)}." if abs(k1 - k2) > 1 else None)],
                f"Vertical angles are equal: {_joined(_t(k1, 'x'), c1)} = {_joined(_t(k2, 'x'), c2)}. So {_t(abs(k1 - k2), 'x')} = {abs(c2 - c1)}" + (f" and x = {x}." if abs(k1 - k2) > 1 else "."), sub="parallel_lines", tags=tags, est=80)
        total = 180 if kind == "supplementary" else 90
        c2 = total - (k1 + k2) * x - c1
        _need(c2, -30 <= c2 <= 80, k2 * x + c2 >= 10)
        return _nums(rng, f"Two {kind} angles measure {one} and ({_joined(_t(k2, 'x'), c2)})°. What is the value of x?", x, [
            (F(c2 - c1, k1 - k2), f"{kind.capitalize()} angles add up to {total}°. They do not have to be equal."),
            (k1 * x + c1, "That is the measure of one of the angles, not x."),
            (F(270 - total - c1 - c2, k1 + k2), f"{kind.capitalize()} angles add up to {total}°, not {270 - total}°."),
            (F(total + c1 + c2, k1 + k2) if c1 + c2 else None, f"Moving {_m(c1 + c2)} to the other side changes its sign."),
            (k2 * x + c2, "That is the measure of the other angle, not x."),
            (F(total, k1 + k2) if c1 + c2 else None, "The constants count too.")],
            f"{kind.capitalize()} angles add up to {total}°: {_joined(f'{k1 + k2}x', c1 + c2)} = {total}. So {k1 + k2}x = {total - c1 - c2} and x = {x}.", sub="parallel_lines", tags=tags, est=80)
    if rng.random() < 0.5:
        kind, total = rng.choice([("complement", 90), ("supplement", 180)])
        k, small = rng.choice([2, 3, 4, 5]), rng.randint(10, 60)
        big = total - small
        c = big - k * small
        _need(c, abs(c) <= 40, big > small)
        ask, val = rng.choice([("larger", big), ("smaller", small)])
        rule = f"{abs(c)}° {'more' if c > 0 else 'less'} than {'twice' if k == 2 else f'{k} times'}"
        return _nums(rng, f"The measure of an angle is {rule} the measure of its {kind}. What is the measure, in degrees, of the {ask} of the two angles?", val, [
            (small if ask == "larger" else big, f"That is the {'smaller' if ask == 'larger' else 'larger'} of the two angles."),
            (F(total, k + 1) if ask == "smaller" else total - F(total, k + 1), f"That leaves out the {abs(c)}°."),
            (F(total + c, k + 1) if ask == "smaller" else total - F(total + c, k + 1), f"The {abs(c)}° is on the wrong side of the equation."),
            (F(270 - total - c, k + 1) if ask == "smaller" else k * F(270 - total - c, k + 1) + c, f"An angle and its {kind} add up to {total}°, not {270 - total}°."),
            (F(total - c, k), f"The two angles together are {k + 1}x, not {k}x.")],
            f"Let the {kind} measure x°. Then x + ({_joined(f'{k}x', c)}) = {total}, so {k + 1}x = {total - c} and x = {small}. The angles measure {small}° and {big}°, and the {ask} is {val}°.",
            sub="triangle_angles", tags=tags, est=95, qtype="multi_step_math")
    ks = [1, *(rng.randint(1, 4) for _ in range(3))]
    x = rng.randint(18, 80)
    cs = [0, _nz(rng, -20, 40), _nz(rng, -20, 40)]
    cs.append(360 - sum(ks) * x - sum(cs))
    angles = [k * x + c for k, c in zip(ks, cs)]
    _need(all(25 <= a <= 170 for a in angles), len(set(angles)) == 4, abs(cs[3]) <= 60, cs[3], sum(ks) > 4)
    val = max(angles)
    shown = _and(f"({_joined(_t(k, 'x'), c)})°" if c else f"{_t(k, 'x')}°" for k, c in zip(ks, cs))
    return _nums(rng, f"The four angles of a quadrilateral measure {shown}. What is the measure, in degrees, of the largest angle?", val, [
        (x, "That is the value of x, which is also the first angle, not the largest."),
        (sorted(angles)[2], "That is the second largest angle."),
        (F(180 - sum(cs), sum(ks)) if sum(cs) < 180 else None, "The angles of a quadrilateral add up to 360°, not 180°, and that is x, not an angle."),
        (max(k * F(360, sum(ks)) + c for k, c in zip(ks, cs)) if sum(cs) else None, "The constants count when the four measures are added."),
        (180 - val if val != 90 else None, "The largest angle does not have to have a supplement among the others.")],
        f"The angles of a quadrilateral add up to 360°: {_joined(f'{sum(ks)}x', sum(cs))} = 360, so x = {x}. The angles measure {_and(f'{a}°' for a in angles)}, and the largest is {val}°.",
        sub="triangle_angles", tags=tags, est=100, qtype="multi_step_math")


@retrying
def ap_diagonals(rng, d):
    """Number of diagonals of a polygon and related counting."""
    tags = ["geometry", "polygon", "diagonals"]
    count = lambda n: n * (n - 3) // 2
    if d == "hard":
        n = rng.choice([6, 7, 8, 9, 10, 11, 12, 13, 14, 15])
        return _nums(rng, f"A convex polygon has exactly {count(n)} diagonals. How many sides does it have?", n, [
            (n - 3, "That is the number of diagonals from one vertex."),
            (n + 1, f"A polygon with {n + 1} sides has {n + 1} · {n - 2} ÷ 2 = {count(n + 1)} diagonals."),
            (n - 1, f"A polygon with {n - 1} sides has {n - 1} · {n - 4} ÷ 2 = {count(n - 1)} diagonals."),
            (n - 2, "That is the number of triangles that the diagonals from one vertex make."),
            (count(n) - n, "Counting the sides twice does not give the number of sides."),
            (count(n) // 2 if count(n) % 2 == 0 else None, "Each diagonal joins two vertices, but halving the number of diagonals does not give the number of vertices.")],
            f"A polygon with n sides has n(n − 3)/2 diagonals. So n(n − 3) = {2 * count(n)}, or n² − 3n − {2 * count(n)} = 0, which factors as (n − {n})(n + {n - 3}) = 0. The number of sides is {n}.",
            sub="polygon_angles", tags=tags, est=95, qtype="multi_step_math")
    n = rng.choice([5, 6, 7, 8]) if d == "easy" else rng.choice([9, 10, 11, 12, 14, 15, 16, 18, 20])
    shape = _a_polygon(n) if n in _POLYGON and rng.random() < 0.6 else f"a convex polygon with {n} sides"
    prompt = rng.choice([f"How many diagonals does {shape} have?", f"A diagonal joins two vertices that are not next to each other. How many diagonals can be drawn in {shape}?"])
    return _nums(rng, prompt, count(n), [
        (n * (n - 3), "That counts each diagonal twice, once from each end."),
        (n - 3, "That is the number of diagonals from one vertex only."),
        (n * (n - 1) // 2, f"That counts the {n} sides as well as the diagonals."),
        (n * (n - 2) // 2 if n % 2 == 0 else n * (n - 2), f"A vertex has no diagonal to itself or to either neighbor, so each one has {n - 3} diagonals, not {n - 2}."),
        (count(n - 1), f"That is the number for a polygon with {n - 1} sides."),
        (n, "That is the number of sides.")],
        f"From each of the {n} vertices, diagonals go to {n} − 3 = {n - 3} others. That counts every diagonal twice: {n} · {n - 3} ÷ 2 = {count(n)}.", sub="polygon_angles", tags=tags, est=70 if d == "easy" else 80)


ap_diagonals.small_space = True


@retrying
def ap_angle_chase(rng, d):
    """Angles on a line (easy), around a point in a ratio (medium), split by a ray (hard)."""
    tags = ["geometry", "angles", "chase"]
    if d == "easy":
        a, b = rng.randint(20, 120), rng.randint(20, 120)
        c = 180 - a - b
        _need(c >= 12, a != b)
        prompt = rng.choice([f"Three angles share a vertex and together form a straight angle. Two of them measure {a}° and {b}°. What is the measure, in degrees, of the third?",
                             f"From a point on a line, two rays are drawn on the same side of the line, making three angles. Two of the angles measure {a}° and {b}°. What is the measure, in degrees, of the third?"])
        return _nums(rng, prompt, c, [
            (360 - a - b, "Angles that make up a straight line add up to 180°, not 360°."),
            (a + b, "That is the two given angles together. Subtract that from 180°."),
            (180 - max(a, b), f"Subtract both given angles, not only the {max(a, b)}° angle."),
            (abs(a - b), "Subtract both angles from 180°, not one from the other."),
            (180 - min(a, b), f"Subtract both given angles, not only the {min(a, b)}° angle.")],
            f"The three angles add up to 180°, so the third is 180° − {a}° − {b}° = {c}°.", sub="parallel_lines", tags=tags, est=60)
    if d == "medium":
        ratios = [(p, q, r) for p in range(1, 12) for q in range(p, 14) for r in range(q + 1, 20)
                  if 360 % (p + q + r) == 0 and math.gcd(p, q, r) == 1 and 6 <= p + q + r <= 36 and r * 360 // (p + q + r) < 180]
        p, q, r = rng.choice(ratios)
        k = 360 // (p + q + r)
        prompt = rng.choice([f"Three angles share a vertex and fill the full turn around it. Their measures are in the ratio {p}:{q}:{r}. What is the measure, in degrees, of the largest angle?",
                             f"Three rays from one point divide the full turn around it into three angles with measures in the ratio {p}:{q}:{r}. What is the measure, in degrees, of the largest angle?"])
        return _nums(rng, prompt, r * k, [
            (F(r * k, 2), "Angles around a point add up to 360°, not 180°."),
            (p * k, "That is the smallest angle." if p != q else "That is one of the two smaller angles."),
            (q * k, "That is the angle in the middle."),
            (k, f"That is one part of the ratio. The largest angle has {r} parts."),
            (120, "The angles are in a ratio, so they are not all equal."),
            (360 - r * k, "That is the other two angles together.")],
            f"The ratio has {p} + {q} + {r} = {p + q + r} parts, which make 360°, so one part is 360° ÷ {p + q + r} = {k}°. The largest angle is {r} · {k}° = {r * k}°.", sub="parallel_lines", tags=tags, est=80)
    a, x, k = rng.randint(50, 160), rng.randint(10, 40), rng.randint(2, 5)
    c = a - (k + 1) * x
    _need(2 <= c <= 50, a != 90)
    ask, val = rng.choice([("BOC", x), ("AOB", a - x)])
    return _nums(rng, f"Ray OB lies inside angle AOC, which measures {a}°. If angle AOB measures ({k}x + {c})° and angle BOC measures x°, what is the measure, in degrees, of angle {ask}?", val, [
        (a - val, f"That is angle {'AOB' if ask == 'BOC' else 'BOC'}, the other part."),
        (F(a - c, k) if ask == "BOC" else a - F(a - c, k), f"Angle BOC adds another x, so the two angles together contain {k + 1}x."),
        (a - c if ask == "BOC" else k * x, f"That is {k + 1}x. Divide by {k + 1}." if ask == "BOC" else f"That is {k}x. Angle AOB is {c}° more."),
        (F(a + c, k + 1) if ask == "BOC" else a - F(a + c, k + 1), f"The {c} has to be subtracted from {a}, not added."),
        (F(a, 2), "Ray OB does not have to cut the angle in half.")],
        f"The two parts add up to the whole angle: ({k}x + {c}) + x = {a}. So {k + 1}x = {a - c} and x = {x}." + (f" Angle BOC measures {x}°." if ask == "BOC" else f" Angle AOB measures {k} · {x} + {c} = {a - x}°."),
        sub="triangle_angles", tags=tags, est=90, qtype="multi_step_math")


# --------------------------------------------------------------------------- #
# sequences (AP Precalculus draws some of these too)
# --------------------------------------------------------------------------- #
def _list(values):
    return ", ".join(_n(v) for v in values) + ", …"


@retrying
def sq_arithmetic_term(rng, d):
    """A term of an arithmetic sequence: from its first terms, from a₁ and d, from two terms."""
    tags, sub = ["sequences", "arithmetic"], "arithmetic"
    a1, s = _nz(rng, -20, 30), _nz(rng, -9, 12, 1, -1)
    if d == "easy":
        n = rng.randint(7, 15)
        val = a1 + (n - 1) * s
        _need(val)
        prompt = rng.choice([f"The first four terms of an arithmetic sequence are {_list(a1 + k * s for k in range(4))[:-3]}. What is the {_ordinal(n)} term?",
                             f"An arithmetic sequence begins {_list(a1 + k * s for k in range(4))} What is the {_ordinal(n)} term of the sequence?"])
        return _nums(rng, prompt, val, [
            (a1 + n * s, f"From the 1st term to the {_ordinal(n)} there are {n - 1} steps, not {n}."),
            (a1 + (n - 2) * s, f"That is the {_ordinal(n - 1)} term."),
            ((n - 1) * s, f"That is only the change from the 1st term. Add it to {_m(a1)}."),
            (a1 + 3 * s + n * s, f"The {_ordinal(n)} term is {n} − 4 = {n - 4} steps after the 4th term, not {n} steps."),
            (a1 - (n - 1) * s, f"The terms {'rise' if s > 0 else 'fall'} by {abs(s)} each time, so the change is {'added' if s > 0 else 'subtracted'}."),
            (a1 + 3 * s + s, "That is the 5th term, the next one after those given.")],
            f"Each term is {abs(s)} {'more' if s > 0 else 'less'} than the one before. The {_ordinal(n)} term is {n - 1} steps after the 1st: {_m(a1)} {'+' if s > 0 else '−'} {n - 1} · {abs(s)} = {_m(val)}.", sub=sub, tags=tags, est=70, signed=True)
    if d == "medium":
        n = rng.randint(12, 40)
        val = a1 + (n - 1) * s
        _need(val)
        return _nums(rng, f"An arithmetic sequence has first term {_m(a1)} and common difference {_m(s)}. What is the {_ordinal(n)} term?", val, [
            (a1 + n * s, f"From the 1st term to the {_ordinal(n)} there are {n - 1} steps, not {n}."),
            (a1 + (n - 2) * s, f"That is the {_ordinal(n - 1)} term."),
            ((n - 1) * s, f"That is only the change from the 1st term. Add it to {_m(a1)}."),
            (s + (n - 1) * a1, "The first term and the common difference have changed places."),
            ((a1 + s) * (n - 1), f"Only the common difference is multiplied by {n - 1}, not the first term."),
            (a1 - (n - 1) * s, "The sign of the common difference has been lost." if s < 0 else "The common difference is added, not subtracted.")],
            f"The {_ordinal(n)} term is {n - 1} steps after the 1st: {_m(a1)} + {n - 1} · {_br(s)} = {_m(a1)} {'+' if s > 0 else '−'} {(n - 1) * abs(s)} = {_m(val)}.", sub=sub, tags=tags, est=80, signed=True)
    p = rng.randint(3, 12)
    q = p + rng.randint(3, 9)
    n = rng.choice([rng.randint(q + 2, q + 15), 1, 2])
    ap, aq, val = a1 + (p - 1) * s, a1 + (q - 1) * s, a1 + (n - 1) * s
    _need(val, ap, aq)
    return _nums(rng, f"In an arithmetic sequence, the {_ordinal(p)} term is {_m(ap)} and the {_ordinal(q)} term is {_m(aq)}. What is the {_ordinal(n)} term?", val, [
        (aq + (n - q) * (aq - ap), f"{_m(aq - ap)} is the change over {q - p} steps. Divide by {q - p} to find the change over one step."),
        (val + s, f"That is the {_ordinal(n + 1)} term."),
        (val - s if n > 1 else None, f"That is the {_ordinal(n - 1)} term."),
        (ap + n * s, f"The {_ordinal(n)} term is {_count(abs(n - p), 'steps')} {'after' if n > p else 'before'} the {_ordinal(p)}, not {_count(n, 'steps')} after it."),
        (aq + (aq - ap) if n != 2 * q - p else None, f"That is the {_ordinal(2 * q - p)} term, as far after the {_ordinal(q)} as the {_ordinal(q)} is after the {_ordinal(p)}."),
        (ap - (n - p) * s, "The sign of the common difference has been lost.")],
        f"From the {_ordinal(p)} term to the {_ordinal(q)} there are {q - p} steps, and the change is {_gap(ap, aq)} = {_m(aq - ap)}, so the common difference is {_m(s)}. The {_ordinal(n)} term is {abs(n - q)} steps {'after' if n > q else 'before'} the {_ordinal(q)}: {_m(aq)} {'+' if n > q else '−'} {abs(n - q)} · {_br(s)} = {_m(val)}.", sub=sub, tags=tags, est=100, qtype="multi_step_math", signed=True)


@retrying
def sq_geometric_term(rng, d):
    """Geometric sequences: a later term (easy), the ratio or the next term (medium), a term from two others (hard)."""
    tags, sub = ["sequences", "geometric"], "geometric"
    if d == "easy":
        r, a1 = rng.choice([2, 3, 4, 5, 10, -2, -3]), rng.randint(1, 12)
        n = rng.randint(6, 8) if abs(r) == 2 else 6 if abs(r) == 3 else 5
        terms = [a1 * r ** k for k in range(4 if n > 5 else 3)]
        val = a1 * r ** (n - 1)
        _need(abs(val) <= 60000, abs(terms[-1]) < 1000)
        given = len(terms)
        return _nums(rng, f"The first {'four' if given == 4 else 'three'} terms of a geometric sequence are {_list(terms)[:-3]}. What is the {_ordinal(n)} term?", val, [
            (val * r, f"That is the {_ordinal(n + 1)} term."),
            (F(val, r), f"That is the {_ordinal(n - 1)} term."),
            (terms[-1] + (n - given) * (terms[-1] - terms[-2]), "That keeps adding the last difference. In a geometric sequence each term is multiplied by the same number."),
            (a1 * r * (n - 1), f"The ratio is used {n - 1} times as a factor, so take a power of {_br(r)}; do not multiply by {n - 1}."),
            (-val if r < 0 else None, "A negative number to an odd power is negative, and to an even power it is positive."),
            (a1 + (n - 1) * r, "The ratio multiplies each term; it is not added.")],
            f"Each term is {_m(r)} times the one before. From the 1st term to the {_ordinal(n)} there are {n - 1} steps: {a1} · {_br(r)}{sup(n - 1)} = {_n(val)}.", sub=sub, tags=tags, est=75, signed=r < 0)
    if d == "medium":
        r = rng.choice([F(1, 2), F(1, 3), F(2, 3), F(3, 2), F(-1, 2), F(1, 4), F(3, 4), F(2, 5), F(5, 2), F(-2), F(4, 3)])
        a1 = rng.choice([16, 24, 27, 32, 36, 48, 54, 64, 72, 80, 81, 96, 108, 125, 128, 160, 200, 216, 250, 320, 500, 625])
        terms = [a1 * r ** k for k in range(3)]
        _need(all(t.denominator == 1 and abs(t) < 1000 for t in terms))
        shown = _list(terms)
        if rng.random() < 0.5:
            return _nums(rng, f"A geometric sequence begins {shown} What is the common ratio of the sequence?", r, [
                (1 / r, "That divides a term by the one after it. Divide a term by the one before it."),
                (terms[1] - terms[0], "That is the difference of the first two terms. The ratio is a quotient."),
                (terms[2] / terms[0], "That is the third term divided by the first, which covers two steps."),
                (-r, f"The terms {'all have the same sign, so the ratio is positive' if r > 0 else 'change sign, so the ratio is negative'}."),
                (1 - r if 0 < r < 1 and r != F(1, 2) else r - 1 if r > 1 else None, "That is the part by which each term changes, not the number it is multiplied by.")],
                f"Divide any term by the one before it: {_n(terms[1])} ÷ {_n(terms[0])} = {_n(r)}. The next pair gives the same: {_n(terms[2])} ÷ {_br(terms[1])} = {_n(r)}.", sub=sub, tags=tags, est=65, signed=True)
        val = a1 * r ** 3
        _need(val.denominator <= 8)
        return _nums(rng, f"A geometric sequence begins {shown} What is the next term?", val, [
            (2 * terms[2] - terms[1], "That adds the last difference again. In a geometric sequence each term is multiplied by the same number."),
            (terms[2] * r * r, "That is one term further on."),
            (terms[2] / r if terms[2] / r != terms[1] else terms[1], "That goes back to the term before."),
            (-val, f"The ratio is {_n(r)}, so the terms {'keep the same sign' if r > 0 else 'change sign each time'}."),
            (terms[2] * (terms[1] / terms[0] + 1) if r > 0 else None, "Multiply by the ratio, not by 1 more than the ratio.")],
            f"The ratio is {_n(terms[1])} ÷ {_n(terms[0])} = {_n(r)}. The next term is {_n(terms[2])} · {_in(r)} = {_n(val)}.", sub=sub, tags=tags, est=75, signed=r < 0)
    r = rng.choice([F(2), F(3), F(1, 2), F(1, 3), F(3, 2), F(2, 3), F(4), F(5), F(-2), F(-3), F(-1, 2)])
    a1 = rng.choice([1, 2, 3, 4, 5, 6, 8, 12, 16, 24, 32, 48, 54, 64, 81, 96, 128, 162, 243])
    p = rng.randint(2, 3)
    q = p + rng.choice([2, 3])
    n = rng.choice([v for v in (1, q + 1, q + 2) if v != q])
    ap, aq, val = a1 * r ** (p - 1), a1 * r ** (q - 1), a1 * r ** (n - 1)
    _need(ap.denominator == 1 == aq.denominator, val.denominator <= 4, abs(ap) < 1000, abs(aq) < 5000, abs(val) <= 20000)
    steps = q - p
    kind = "" if steps == 3 else " whose terms are all positive" if r > 0 else " with a negative common ratio"
    wide = aq / ap
    linear = ap + F(aq - ap, steps) * (n - p)
    return _nums(rng, f"In a geometric sequence{kind}, the {_ordinal(p)} term is {_n(ap)} and the {_ordinal(q)} term is {_n(aq)}. What is the {_ordinal(n)} term?", val, [
        (linear, "That spreads the difference evenly, as in an arithmetic sequence. Here each term is multiplied by the same number."),
        (aq * wide ** 1 if n > q else ap / wide, f"{_n(wide)} is the change over {steps} steps, not over one step."),
        (val * r, f"That is the {_ordinal(n + 1)} term."),
        (val / r if n > 1 else None, f"That is the {_ordinal(n - 1)} term."),
        (-val, f"The ratio is {_n(r)}, so the terms {'all have the same sign' if r > 0 else 'change sign each time'}."),
        (ap / wide * steps if n == 1 else aq * wide / steps, f"The ratio over one step is {'the square root' if steps == 2 else 'the cube root'} of {_n(wide)}, not {_n(wide)} divided by {steps}.")],
        f"From the {_ordinal(p)} term to the {_ordinal(q)} there are {steps} steps, so r{sup(steps)} = {_n(aq)} ÷ {_br(ap)} = {_n(wide)} and r = {_n(r)}. " +
        (f"The {_ordinal(n)} term is {_count(n - q, 'steps')} after the {_ordinal(q)}: {_n(aq)} · {_in(r)}{sup(n - q) if n - q > 1 else ''} = {_n(val)}." if n > q else f"The 1st term is {_count(p - 1, 'steps')} before the {_ordinal(p)}: {_n(ap)} ÷ {_in(r)}{sup(p - 1) if p > 2 else ''} = {_n(val)}."),
        sub=sub, tags=tags, est=110, qtype="multi_step_math", signed=r < 0)


@retrying
def sq_sum(rng, d):
    """Sums: of the first terms of an arithmetic sequence (easy, medium), of a geometric one (hard)."""
    tags, sub = ["sequences", "series"], "series"
    if d != "hard":
        a1 = rng.randint(1, 20) if d == "easy" else _nz(rng, -12, 30)
        s = rng.randint(2, 9) if d == "easy" else _nz(rng, -8, 11)
        n = rng.randint(6, 12) if d == "easy" else rng.randint(12, 40)
        an = a1 + (n - 1) * s
        total = n * (a1 + an) // 2
        _need(total, an, a1 + an)
        form = 0 if d == "easy" else rng.randint(1, 2)
        prompt = (f"What is the sum of the first {n} terms of the arithmetic sequence {_list([a1, a1 + s, a1 + 2 * s])[:-3]}, …?",
                  f"An arithmetic sequence has first term {_m(a1)} and common difference {_m(s)}. What is the sum of its first {n} terms?",
                  f"The first term of an arithmetic sequence is {_m(a1)}, and the {_ordinal(n)} term is {_m(an)}. What is the sum of the first {n} terms?")[form]
        start = "" if form == 2 else f"The {_ordinal(n)} term is {_m(a1)} + {n - 1} · {_br(s)} = {_m(an)}. "
        return _nums(rng, prompt, total, [
            (n * (a1 + an), f"That multiplies {n} by the sum of the first and the last term. Multiply by their average."),
            (an if form != 2 else None, f"That is the {_ordinal(n)} term itself, not the sum."),
            (n * an, "The terms are not all as large as the last one." if s > 0 else "The terms are not all as small as the last one."),
            (n * a1, "The terms are not all equal to the first one."),
            (F(n * (2 * a1 + n * s), 2), f"The last term is {n - 1} steps after the first, not {n}." if form != 2 else None),
            (F((n - 1) * (a1 + an), 2), f"There are {n} terms, not {n - 1}."),
            (a1 + an, "That adds only the first and the last term.")],
            f"{start}The terms of an arithmetic sequence average ({_joined(_m(a1), _m(an))})/2 = {_n(F(a1 + an, 2)) if (a1 + an) % 2 == 0 else _n((a1 + an) / 2)}, so the {n} terms add up to {n} · {_br(F(a1 + an, 2)) if (a1 + an) % 2 == 0 else (_n((a1 + an) / 2) if a1 + an > 0 else f'({_n((a1 + an) / 2)})')} = {_n(total)}.",
            sub=sub, tags=tags, est=85 if d == "easy" else 95, signed=total < 0 or d == "medium")
    r = rng.choice([F(2), F(3), F(4), F(5), F(-2), F(1, 2), F(1, 3), F(2, 3)])
    n = {2: 8, 3: 6, 4: 5, 5: 5}.get(abs(r), 5) - rng.randint(0, 2)
    n = max(n, 4)
    a1 = rng.randint(1, 10) if r.denominator == 1 else r.denominator ** (n - 1) * rng.randint(1, 3)
    terms = [a1 * r ** k for k in range(n)]
    total = sum(terms)
    _need(abs(total) <= 20000, len(set(terms)) == n)
    _need(abs(terms[2]) < 1000)
    size = f"S = a₁(1 − r{sup(n)})/(1 − r)"
    return _nums(rng, f"What is the sum of the first {_WORDS[n]} terms of the geometric sequence {_list(terms[:3])[:-3]}, …?", total, [
        (terms[-1], f"That is the {_ordinal(n)} term itself, not the sum."),
        (total - terms[-1], f"That is the sum of the first {_WORDS[n - 1]} terms."),
        (total + terms[-1] * r if terms[-1] * r % 1 == 0 else None, f"That is the sum of the first {_WORDS[n + 1]} terms."),
        (F(n * (terms[0] + terms[-1]), 2), "Averaging the first and the last term works for an arithmetic sequence, not for a geometric one."),
        (sum(abs(t) for t in terms) if r < 0 else None, "Every other term is negative, so it is subtracted."),
        (n * terms[0] * r, "The terms are not all equal.")],
        f"The common ratio is {_n(r)}. Use the formula {size} with a₁ = {_n(a1)} and r = {_n(r)}, or write the terms out: {_and(_n(t) for t in terms)}. They add up to {_n(total)}.", sub=sub, tags=[*tags, "geometric"], est=105, qtype="multi_step_math", signed=r < 0)


_WORDS = {3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine"}


def _rule(k, c, before="aₙ₋₁"):
    """"3aₙ₋₁ − 2" """
    return _joined(_t(k, before) if F(k).denominator == 1 else f"({_n(k)}){before}", _m(c))


@retrying
def sq_recursive(rng, d):
    """Recursive rules: one step back (easy), two steps back or a missing number (medium), which rule fits (hard)."""
    tags, sub = ["sequences", "recursive"], "recursive"
    if d == "easy":
        a1, k, c, n = _nz(rng, -5, 12), rng.choice([2, 3, 4, 5, -2]), _nz(rng, -9, 9), rng.choice([3, 4])
        terms = [a1]
        for _ in range(4):
            terms.append(k * terms[-1] + c)
        val = terms[n - 1]
        _need(len(set(terms)) == 5, abs(val) <= 900)
        steps = ", ".join(f"a{_index(i + 1)} = {_plugged([k, c], terms[i - 1])} = {_m(terms[i])}" for i in range(1, n))
        only = [a1]
        for _ in range(4):
            only.append(k * (only[-1] + c))
        return _nums(rng, f"A sequence is defined by a₁ = {_m(a1)} and aₙ = {_rule(k, c)} for every integer n greater than 1. What is the value of a{_index(n)}?", val, [
            (terms[n], f"That is a{_index(n + 1)}. The rule has been used once too often."),
            (terms[n - 2], f"That is a{_index(n - 1)}. Use the rule once more."),
            (only[n - 1], f"Multiply by {_m(k)} first, and then {'add' if c > 0 else 'subtract'} {abs(c)}."),
            (k * a1 * (n - 1) + c, f"The rule has to be used {n - 1} times, each time on the term just found."),
            (a1 + (n - 1) * c, f"Each term is also multiplied by {_m(k)}.")],
            f"Find the terms one after another: {steps}.", sub=sub, tags=tags, est=75, signed=True)
    if d == "medium":
        if rng.random() < 0.5:
            a, b = rng.randint(1, 9), rng.randint(1, 12)
            kind, step = rng.choice([("aₙ₋₁ + aₙ₋₂", lambda p, q: q + p), ("aₙ₋₁ − aₙ₋₂", lambda p, q: q - p), ("2aₙ₋₁ − aₙ₋₂", lambda p, q: 2 * q - p), ("aₙ₋₁ + 2aₙ₋₂", lambda p, q: q + 2 * p), ("3aₙ₋₁ − 2aₙ₋₂", lambda p, q: 3 * q - 2 * p)])
            terms = [a, b]
            for _ in range(5):
                terms.append(step(*terms[-2:]))
            n = rng.choice([5, 6])
            val = terms[n - 1]
            _need(a != b, abs(val) <= 900)
            back = [a, b]
            for _ in range(5):
                back.append(step(back[-1], back[-2]))
            return _nums(rng, f"A sequence is defined by a₁ = {a}, a₂ = {b}, and aₙ = {kind} for every integer n greater than 2. What is the value of a{_index(n)}?", val, [
                (terms[n], f"That is a{_index(n + 1)}. The rule has been used once too often."),
                (terms[n - 2], f"That is a{_index(n - 1)}. Use the rule once more."),
                (back[n - 1] if abs(back[n - 1]) <= 900 else None, "The two terms before have changed places: aₙ₋₁ is the one just before aₙ."),
                (terms[2], "That is a₃. The rule has to be used on each new pair of terms.")],
                "Use the two terms before each new one: " + ", ".join(f"a{_index(i)} = {_m(terms[i - 1])}" for i in range(3, n + 1)) + ".", sub=sub, tags=tags, est=85, signed=True)
        a1, k, c = _nz(rng, -4, 9), rng.choice([2, 3, 4, 5]), _nz(rng, -12, 12)
        a2 = k * a1 + c
        a3 = k * a2 + c
        _need(a2 != a1, a3 != a2)
        return _nums(rng, f"A sequence is defined by a₁ = {_m(a1)} and aₙ = {_rule(k, 0)} + c for every integer n greater than 1, where c is a constant. If a₂ = {_m(a2)}, what is the value of a₃?", a3, [
            (c, "That is the value of c."),
            (k * a2, f"That leaves out c = {_m(c)}."),
            (2 * a2 - a1, "That adds the same difference again, but the rule also multiplies."),
            (k * a2 - c, "The sign of c is reversed."),
            (a2 + c, f"The rule also multiplies the term before by {k}."),
            (k * a3 + c, "That is a₄.")],
            f"Put in a₁ and a₂: {_m(a2)} = {k} · {_br(a1)} + c, so c = {_m(c)}. Then a₃ = {k} · {_br(a2)} {'+' if c > 0 else '−'} {abs(c)} = {_m(a3)}.", sub=sub, tags=tags, est=90, signed=True)
    a1, k, c = _nz(rng, -6, 12), rng.choice([F(1), F(1), F(2), F(3), F(-1), F(-2), F(1, 2)]), _nz(rng, -9, 9)
    if rng.random() < 0.35:
        c = 0 if k not in (1, -1) else c
    if k == F(1, 2):
        a1 = 16 * _nz(rng, -3, 6)
        c = rng.choice([0, 0, 4, -4, 8])
    terms = [F(a1)]
    for _ in range(3):
        terms.append(k * terms[-1] + c)
    _need(len(set(terms)) == 4, all(t.denominator == 1 for t in terms))
    first = f"a₁ = {_m(a1)}"
    rule = lambda k, c: f"{first}; aₙ = {_rule(k, c)}"
    ok = lambda k, c: all(k * terms[i] + c == terms[i + 1] for i in range(3))
    wrong = []
    diff, ratio = terms[1] - terms[0], F(terms[1], 1) / terms[0]
    options = [(F(1), diff), (ratio if ratio.denominator <= 3 else None, 0), (k, -c), (F(2), terms[1] - 2 * terms[0]), (F(3), terms[1] - 3 * terms[0]), (F(-1), terms[1] + terms[0]), (1 / k if k not in (1, -1) else None, c), (k, c + 1)]
    for kk, cc in options:
        if kk is None or ok(kk, cc) or (kk == 1 and cc == 0):
            continue
        i = next(i for i in range(3) if kk * terms[i] + cc != terms[i + 1])
        wrong.append((rule(kk, cc), f"That gives {_n(kk * terms[i] + cc)} after {_n(terms[i])}, but the next term is {_n(terms[i + 1])}." if i else f"That gives {_n(kk * terms[0] + cc)} as the second term, not {_n(terms[1])}."))
    return _texts(rng, f"Which of the following rules, used for every integer n greater than 1, gives the sequence {_list(terms)[:-3]}, …?", rule(k, c), wrong,
                  "Test each rule on every pair of neighbors, not only on the first pair. The right one gives " + ", ".join(f"{_n(terms[i + 1])} from {_n(terms[i])}" for i in range(3)) + ".", sub=sub, tags=tags, est=95, qtype="multi_step_math")


@retrying
def sq_which_term(rng, d):
    """The place of a term (easy), the common difference from two terms (medium), a situation with two terms known (hard)."""
    tags, sub_ = ["sequences", "arithmetic"], "arithmetic"
    if d == "easy":
        a1, s, n = _nz(rng, -10, 40), rng.randint(2, 11), rng.randint(9, 30)
        target = a1 + (n - 1) * s
        return _nums(rng, f"If {_n(target)} is the nth term of the arithmetic sequence {_list([a1, a1 + s, a1 + 2 * s])[:-3]}, …, what is the value of n?", n, [
            (n - 1, f"That is the number of steps from the 1st term. The {_ordinal(n)} term is {n - 1} steps after it."),
            (n + 1, f"The {_ordinal(n + 1)} term is {_n(target + s)}."),
            (F(target, s), f"Subtract the first term, {_m(a1)}, before dividing by {s}."),
            (n - 2, "Add 1 to the number of steps from the 1st term; do not subtract it."),
            (target - a1, f"That is the change from the 1st term. Divide it by {s}, the change over one step."),
            (F(target + a1, s) if a1 > 0 else None, f"Subtract the first term, {_m(a1)}; do not add it.")],
            f"From {_m(a1)} to {_n(target)} the change is {_n(target - a1)}. That is {_n(target - a1)} ÷ {s} = {n - 1} steps, so it is the {_ordinal(n)} term and n = {n}.", sub=sub_, tags=tags, est=75)
    if d == "medium":
        s, p, k = _nz(rng, -12, 12, 1, -1), rng.randint(2, 12), rng.randint(4, 12)
        q = p + k
        a1 = rng.randint(-20, 40)
        ap, aq = a1 + (p - 1) * s, a1 + (q - 1) * s
        _need(ap, aq)
        return _nums(rng, f"In an arithmetic sequence, the {_ordinal(p)} term is {_m(ap)} and the {_ordinal(q)} term is {_m(aq)}. What is the common difference?", s, [
            (aq - ap, f"That is the change over {k} steps. Divide it by {k}."),
            (F(aq - ap, q), f"There are {q} − {p} = {k} steps between the two terms, not {q}."),
            (F(aq - ap, k + 1), f"There are {k} steps from the {_ordinal(p)} term to the {_ordinal(q)}, not {k + 1}."),
            (F(aq - ap, k - 1), f"There are {k} steps from the {_ordinal(p)} term to the {_ordinal(q)}, not {k - 1}."),
            (-s, f"The terms {'rise' if s > 0 else 'fall'} from the {_ordinal(p)} to the {_ordinal(q)}, so the common difference is {'positive' if s > 0 else 'negative'}."),
            (F(aq, q) if aq % q == 0 else None, f"The first term does not have to be equal to the common difference."),
            (s + 1, f"With that difference the terms would change by {_m(k * (s + 1))} over {k} steps, not by {_m(aq - ap)}."), (s - 1, f"With that difference the terms would change by {_m(k * (s - 1))} over {k} steps, not by {_m(aq - ap)}.")],
            f"The change is {_gap(ap, aq)} = {_m(aq - ap)}, over {q} − {p} = {k} steps. Each step is {_m(aq - ap)} ÷ {k} = {_m(s)}.", sub=sub_, tags=tags, est=75, signed=True)
    kind, name = rng.randrange(3), rng.choice(NAMES)
    if kind == 0:
        a1, s, n, unit = rng.randint(12, 30), rng.randint(2, 4), rng.randint(12, 30), "row"
    elif kind == 1:
        a1, s, n, unit = 5 * rng.randint(2, 8), rng.choice([2, 3, 5]), rng.randint(12, 30), "week"
    else:
        a1, s, n, unit = rng.randint(10, 20), rng.randint(2, 3), rng.randint(9, 14), "week"
    p = rng.randint(2, 4)
    k = rng.randint(3, 4 if kind == 2 else 6)
    q = p + k
    at = lambda i: a1 + (i - 1) * s
    val, far = at(n), n - p
    _need(n - q >= 2, n - q != k)
    say = (lambda v: f"${v}") if kind == 1 else (lambda v: str(v))
    lead = (f"In a theater, each row has the same number of seats more than the row in front of it. Row {p} has {at(p)} seats, and row {q} has {at(q)} seats." if kind == 0 else
            f"{name} saves more each week than the week before, always by the same amount. {name} saves ${at(p)} in week {p} and ${at(q)} in week {q}." if kind == 1 else
            f"A runner in training covers more miles each week than the week before, always by the same number. The runner covers {at(p)} miles in week {p} and {at(q)} miles in week {q}.")
    step = f"From {unit} {p} to {unit} {q} the change is {say(at(q))} − {say(at(p))} = {say(k * s)} over {k} steps, so each step adds {say(s)}."
    if rng.random() < 0.4:
        ask = (f"Which row has {val} seats?" if kind == 0 else f"In which week does {name} save ${val}?" if kind == 1 else f"In which week does the runner cover {val} miles?")
        return _nums(rng, f"{lead} {ask}", n, [
            (far, f"That is the number of steps after {unit} {p}. Add {p}."),
            (n - q, f"That is the number of steps after {unit} {q}. Add {q}."),
            (far + 1, f"Start from {unit} {p}, not from {unit} 1: only {unit} {p} has {say(at(p))}."),
            (n - k, f"The steps were counted from {unit} {q}, so add {q}, not {p}."),
            (n + 1, f"That {unit} has {say(val + s)}."), (n - 1, f"That {unit} has {say(val - s)}."),
            (F(val, s), f"Take away {say(at(p))} before dividing by {s}, and then count on from {unit} {p}.")],
            f"{step} From {say(at(p))} to {say(val)} is {say(far * s)}, or {far} steps, so it is {unit} {p} + {far} = {n}.", sub=sub_, tags=tags, est=110, qtype="multi_step_math")
    ask = (f"How many seats are in row {n}?" if kind == 0 else f"How many dollars does {name} save in week {n}?" if kind == 1 else f"How many miles does the runner cover in week {n}?")
    return _nums(rng, f"{lead} {ask}", val, [
        (at(p) + n * s, f"{unit.capitalize()} {n} is {far} steps after {unit} {p}, not {n}."),
        (at(q) + far * s, f"The steps from {unit} {p} have been added to the number for {unit} {q}."),
        (far * s, f"That is only what is added after {unit} {p}. Add the {say(at(p))} of {unit} {p}."),
        (val - s, f"That is the number for {unit} {n - 1}."),
        (at(p) + (n - q) * s, f"{unit.capitalize()} {n} is {n - q} steps after {unit} {q}, but {far} steps after {unit} {p}."),
        (at(q) + k * s, f"That is the number for {unit} {q + k}, as far after {unit} {q} as {unit} {q} is after {unit} {p}."),
        (F(at(p) * n, p) if at(p) * n % p == 0 else None, f"The numbers grow by adding. They are not proportional to the number of the {unit}.")],
        f"{step} {unit.capitalize()} {n} is {far} steps after {unit} {p}: {at(p)} + {far} · {s} = {val}.", sub=sub_, tags=tags, est=110, qtype="multi_step_math")


@retrying
def sq_geometric_word(rng, d):
    """Geometric sequences in a situation: one term (easy), a sum (medium), a sum without end (hard)."""
    tags, name = ["sequences", "geometric", "word-problem"], rng.choice(NAMES)
    if d == "easy":
        r = rng.choice([2, 3, 4])
        a1, n = rng.choice([2, 3, 4, 5, 6, 8, 10, 12, 20, 25]), rng.randint(4, 7 if r == 2 else 6 if r == 3 else 5)
        word = {2: "doubles", 3: "triples", 4: "is 4 times as large"}[r]
        prompt = rng.choice([f"On day 1, a video is viewed {a1} times. On each day after that, the number of views is {'twice' if r == 2 else f'{r} times'} the number on the day before. How many times is it viewed on day {n}?",
                             f"A colony has {a1} bacteria at the start of the first hour, and the number {word if r != 4 else 'becomes 4 times as large'} every hour. How many bacteria are there at the start of the {_ordinal(n)} hour?"])
        _need(a1 != r)
        val = a1 * r ** (n - 1)
        return _nums(rng, prompt, val, [
            (val * r, f"By then the number has been multiplied {n - 1} times, not {n}."),
            (val // r, f"By then the number has been multiplied {n - 1} times, not {n - 2}."),
            (a1 * r * (n - 1), f"The number is multiplied by {r} again and again, so {r} is raised to a power."),
            (a1 * (r ** n - 1) // (r - 1) if "viewed" in prompt else None, f"That is the total for days 1 to {n}, not the number on day {n}."),
            (a1 + (n - 1) * r, f"The number is multiplied by {r} each time; {r} is not added."),
            (a1 ** 2 * r if a1 > 1 else None, f"The starting number is used once. {r} is the number that is used again and again.")],
            f"The number is multiplied by {r} once for each step from 1 to {n}, which is {n - 1} times: {a1} · {r}{sup(n - 1)} = {_n(val)}.", sub="geometric", tags=tags, est=80)
    if d == "medium":
        r, a1, n = rng.choice([2, 3]), rng.choice([1, 2, 3, 4, 5]), rng.randint(5, 8)
        n = n if r == 2 else min(n, 6)
        total = a1 * (r ** n - 1) // (r - 1)
        prompt, last = rng.choice([(f"{name} saves ${a1} in the first week and {'twice' if r == 2 else '3 times'} as much each week as the week before. How many dollars has {name} saved in all after {n} weeks?", f"week {n} alone"),
                                   (f"In a pattern of dots, the first row has {_count(a1, 'dots')}, and each row after it has {'twice' if r == 2 else '3 times'} as many dots as the row above. How many dots are in the first {n} rows together?", f"row {n} alone")])
        _need(total <= 2000)
        return _nums(rng, prompt, total, [
            (a1 * r ** (n - 1), f"That is the number for {last}."),
            (a1 * (r ** (n - 1) - 1) // (r - 1), f"That adds up only the first {n - 1}."),
            (a1 * r ** n, f"That is the number for the one after that, not the sum."),
            (n * a1 * r, f"The numbers are not all the same: each is {r} times the one before."),
            (n * (a1 + a1 * r ** (n - 1)) // 2, "Averaging the first and the last number works only when they grow by adding.")],
            f"The amounts are {_and(_n(a1 * r ** k) for k in range(n))}. They add up to {_n(total)}. The formula a₁(r{sup(n)} − 1)/(r − 1) gives the same: {a1}({r}{sup(n)} − 1)/{r - 1}.", sub="series", tags=tags, est=95)
    r = rng.choice([F(1, 2), F(1, 3), F(2, 3), F(3, 4), F(1, 4), F(3, 5), F(4, 5)])
    a1 = rng.choice([v for v in (8, 10, 12, 16, 18, 20, 24, 30, 36, 40, 48, 60, 72, 80, 90) if (v / (1 - r)).denominator == 1])
    total = a1 / (1 - r)
    prompt = rng.choice([f"On its first swing, a pendulum travels {a1} centimeters. On each later swing it travels {r} of the distance of the swing before. In the limit, as the number of swings grows without end, what is the total distance, in centimeters, that it travels?",
                         f"In the first hour, {a1} gallons of water drain from a pond. In each later hour, {r} as much drains as in the hour before. In the limit, as the number of hours grows without end, how many gallons drain in all?"])
    return _nums(rng, prompt, total, [
        (a1 / r, f"Divide by 1 − {r}, not by {r}."),
        (a1 * (1 - r), f"Divide by 1 − {r}; do not multiply by it."),
        (a1 * (1 + r), "That is the first two amounts only."),
        (total - a1, "That leaves out the first amount."),
        (total + a1, "That counts the first amount twice."),
        (2 * a1, f"The later amounts add up to {_n(total - a1)}, not to the same as the first." if total != 2 * a1 else None)],
        f"The amounts form a geometric sequence with first term {a1} and ratio {r}. Since the ratio is between −1 and 1, the sum approaches {a1}/(1 − {r}) = {a1} ÷ {1 - r} = {_n(total)}.", sub="series", tags=tags, est=100, qtype="multi_step_math")


@retrying
def sq_pattern(rng, d):
    """Growing patterns: one figure (easy), an expression for figure n (medium), all figures together (hard)."""
    a, s = rng.randint(3, 12), rng.randint(2, 7)
    _need(a != s)
    obj = rng.choice(["toothpicks", "tiles", "dots", "blocks"])
    if d == "easy":
        n = rng.randint(7, 15)
        val = a + (n - 1) * s
        return _nums(rng, f"In a pattern, figure 1 has {a} {obj}, figure 2 has {a + s}, and figure 3 has {a + 2 * s}. Each figure has {s} more {obj} than the one before. How many {obj} does figure {n} have?", val, [
            (a + n * s, f"Figure 1 already has {a}, so {s} is added {n - 1} times, not {n} times."),
            (n * s, f"Start from the {a} {obj} of figure 1."),
            (val - s, f"That is figure {n - 1}."),
            (n * a, f"Each figure adds {s} {obj}, not {a}."),
            (a + 2 * s + n * s, f"Figure {n} is {n - 3} figures after figure 3, not {n}.")],
            f"From figure 1 to figure {n}, {s} {obj} are added {n - 1} times: {a} + {n - 1} · {s} = {val}.", sub="arithmetic", tags=["sequences", "pattern"], est=70)
    if d == "medium":
        f = lambda k, c: _joined(_t(k, "n"), c)
        return _texts(rng, f"In a pattern, figure 1 has {a} {obj}, and each figure after it has {s} more {obj} than the one before. Which expression gives the number of {obj} in figure n?", f(s, a - s), [
            (f(s, a), f"For n = 1 this gives {s + a}, but figure 1 has {a}: figure n has had {s} added n − 1 times."),
            (f(a, s), f"The number that is added each time, {s}, multiplies n."),
            (f(a, s - a), f"For n = 1 this gives {s}, but figure 1 has {a}."),
            (f(s, s - a), f"For n = 1 this gives {_m(2 * s - a)}, but figure 1 has {a}."),
            (f(s, -s), f"That leaves out the {a} {obj} of figure 1."),
            (f"{a} · {s}ⁿ⁻¹", "The number grows by adding, not by multiplying.")],
            f"Figure n is n − 1 steps after figure 1, so it has {a} + {s}(n − 1) = {f(s, a - s)} {obj}. For n = 1 this is {a}, and for n = 2 it is {a + s}.", sub="arithmetic", tags=["sequences", "pattern"], est=85)
    n = rng.randint(8, 20)
    last = a + (n - 1) * s
    total = n * (a + last) // 2
    if rng.random() < 0.4:
        have = total + rng.randint(0, last - 1)
        return _nums(rng, f"In a pattern, figure 1 uses {a} {obj}, and each figure after it uses {s} more than the one before. With {_n(have)} {obj} in all, figures 1, 2, 3, and so on are built in order. How many complete figures can be built?", n, [
            ((have - a) // s + 1, f"That is the number of one figure that would use nearly {_n(have)} {obj} by itself. All the figures before it need {obj} too."),
            (have // a, f"The later figures use more than {a} {obj} each."),
            (n + 1, f"{n + 1} figures need {_n(total + last + s)} {obj} together."),
            (n - 1, f"{n - 1} figures need only {_n(total - last)} {obj}, and figure {n} needs {last} more."),
            (n + 2, f"{n + 2} figures need {_n(total + 2 * last + 3 * s)} {obj} together.")],
            f"Figure {n} uses {a} + {n - 1} · {s} = {last}. The first {n} figures use {n} · ({a} + {last})/2 = {_n(total)} {obj} together, and figure {n + 1} would need {last + s} more. {_n(have)} {obj} are enough for {n} figures but not for {n + 1}.", sub="series", tags=["sequences", "pattern"], est=120, qtype="multi_step_math")
    return _nums(rng, f"In a pattern, figure 1 uses {a} {obj}, and each figure after it uses {s} more than the one before. How many {obj} are needed to build figures 1 through {n} all together?", total, [
        (last, f"That is figure {n} alone."),
        (n * last, f"The other figures use fewer {obj} than figure {n}."),
        (n * (a + last), "Multiply the number of figures by the average of the first and the last, not by their sum."),
        (total - last, f"That is figures 1 through {n - 1}."),
        (n * a + n * s, f"Figure 2 uses {s} more than figure 1, but figure 3 uses {2 * s} more, and so on.")],
        f"Figure {n} uses {a} + {n - 1} · {s} = {last}. The average of the figures is ({a} + {last})/2, so together they use {n} · {a + last}/2 = {_n(total)} {obj}.", sub="series", tags=["sequences", "pattern"], est=100, qtype="multi_step_math")


# --------------------------------------------------------------------------- #
# logarithms (AP Precalculus draws these too)
# --------------------------------------------------------------------------- #
_POWERS = [(b, e) for b in (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12) for e in range(2, 9) if b ** e <= (4096 if b <= 4 else 1300 if b < 10 else 1000000 if b == 10 else 1800)]
# (base, number, exponent) where both are powers of one smaller number
_MIXED = [(4, 8, F(3, 2)), (8, 4, F(2, 3)), (9, 27, F(3, 2)), (27, 9, F(2, 3)), (4, 2, F(1, 2)), (9, 3, F(1, 2)), (16, 8, F(3, 4)), (8, 16, F(4, 3)), (25, 5, F(1, 2)), (16, 2, F(1, 4)),
          (32, 8, F(3, 5)), (4, 32, F(5, 2)), (100, 10, F(1, 2)), (1000, 100, F(2, 3)), (27, 3, F(1, 3)), (81, 27, F(3, 4)), (8, 32, F(5, 3)), (32, 4, F(2, 5)), (125, 25, F(2, 3)), (25, 125, F(3, 2)), (49, 7, F(1, 2)), (64, 16, F(2, 3)), (16, 64, F(3, 2))]
_ROOT_BASE = {4: 2, 8: 2, 16: 2, 32: 2, 64: 2, 2: 2, 9: 3, 27: 3, 81: 3, 3: 3, 25: 5, 125: 5, 5: 5, 100: 10, 1000: 10, 10: 10, 49: 7, 7: 7}


def _expo(base, number):
    """The exponent that makes ``number`` from ``base``."""
    return next(k for k in range(0, 12) if base ** k == number)


def _raise(base, v):
    """"2⁵", "2", "4^(3/2)", "2⁻³"."""
    return str(base) if v == 1 else f"{base}{sup(v)}" if F(v).denominator == 1 else f"{base}^({_m(v)})"


@retrying
def lg_evaluate(rng, d):
    """The value of a logarithm: whole (easy), negative or a fraction (medium), of sums and differences (hard)."""
    tags, sub_ = ["logarithms", "evaluate"], "evaluate"
    if d == "easy":
        b, e = rng.choice(_POWERS)
        x = b ** e
        tail = " (log means the logarithm with base 10.)" if b == 10 else ""
        prompt = rng.choice([f"What is the value of {_ln(b)}({_n(x)})?", f"If {_ln(b)}({_n(x)}) = k, what is the value of k?"]) + tail
        return _nums(rng, prompt, e, [
            (x // b, f"That is {_n(x)} ÷ {b}. A logarithm is an exponent, not a quotient."),
            (e + 1, f"{_raise(b, e + 1)} is {_n(b ** (e + 1))}, not {_n(x)}."),
            (e - 1, f"{b}{sup(e - 1)} is {_n(b ** (e - 1))}, not {_n(x)}."),
            (b, "That is the base. The logarithm is the exponent."),
            (b * e, f"{b} is raised to a power, not multiplied by {e}.")],
            f"The logarithm is the exponent that turns {b} into {_n(x)}. Since {b}{sup(e)} = {_n(x)}, it is {e}.", sub=sub_, tags=tags, est=60)
    if d == "medium":
        kind = rng.choice(["neg", "neg", "frac", "frac", "undo"])
        if kind == "neg":
            b, e = rng.choice([(2, k) for k in range(1, 8)] + [(3, k) for k in range(1, 5)] + [(b, k) for b in (4, 5, 6, 10) for k in (1, 2, 3)])
            x = b ** e
            return _nums(rng, f"What is the value of {_ln(b)}(1/{_n(x)})?", -e, [
                (e, f"{_raise(b, e)} is {_n(x)}, not 1/{_n(x)}. The exponent has to be negative."),
                (F(1, e) if e > 1 else None, f"{b}^(1/{e}) is a root of {b}, which is greater than 1."),
                (F(-1, e) if e > 1 else None, f"The exponent is −{e}, not its reciprocal."),
                (-e - 1, f"{b}{sup(-e - 1)} is 1/{_n(b ** (e + 1))}."),
                (-e + 1 if e > 1 else None, f"{b}{sup(1 - e)} is 1/{_n(b ** (e - 1))}."),
                (-(x // b) if e > 1 else None, "A logarithm is an exponent, not a quotient."),
                (0 if e == 1 else None, f"{b}⁰ is 1, not 1/{b}."), (-b if e == 1 else None, "That is the opposite of the base. The logarithm is the exponent.")],
                f"1/{_n(x)} = {'' if e == 1 else f'1/{b}{sup(e)} = '}{b}{sup(-e)}, so the logarithm is −{e}.", sub=sub_, tags=tags, est=70, signed=True)
        if kind == "frac":
            b, x, v = rng.choice(_MIXED)
            c = _ROOT_BASE[b]
            p, q = _expo(c, x), _expo(c, b)
            return _nums(rng, f"What is the value of {_ln(b)}({_n(x)})?", v, [
                (1 / v, f"That is upside down: it is the logarithm of {_n(b)} with base {_n(x)}."),
                (F(x, b), f"That is {_n(x)} ÷ {_n(b)}. A logarithm is an exponent, not a quotient."),
                (p, f"{_n(x)} is {_raise(c, p)}, but the base of the logarithm is {_n(b)}, not {c}."),
                (q, f"{_n(b)} is {_raise(c, q)}. That exponent has to be compared with the one of {_n(x)}."),
                (abs(p - q), "The two exponents are divided, not subtracted."),
                (-v, "Both numbers are greater than 1, so the exponent is positive.")],
                f"Write both numbers as powers of {c}: {_n(b)} = {_raise(c, q)} and {_n(x)} = {c}{sup(p)}. If {_n(b)}ʸ = {_n(x)}, then {q}y = {p} and y = {v}.", sub=sub_, tags=tags, est=85)
        b, k, m = rng.choice([2, 3, 5, 7]), rng.randint(3, 20), rng.randint(2, 4)
        _need(k != b, k != m)
        return _nums(rng, f"What is the value of {b}^({m} · {_ln(b)}({k}))?", k ** m, [
            (k, f"That leaves out the factor {m} in the exponent."),
            (k * m, f"The factor {m} in the exponent makes a power of {k}, not a multiple."),
            (b ** m, f"That is a power of the base. What is left is a power of {k}."),
            (b * k * m, "The numbers are not multiplied together: the logarithm is an exponent."),
            (m ** k if m ** k < 100000 else None, f"The exponent and the base have changed places: it is {k}{sup(m)}, not {m}{sup(k)}.")],
            f"{m} · {_ln(b)}({k}) = {_ln(b)}({k}{sup(m)}) = {_ln(b)}({_n(k ** m)}). Raising {b} to a logarithm with base {b} undoes the logarithm, which leaves {_n(k ** m)}.", sub=sub_, tags=tags, est=85)
    b = rng.choice([2, 3, 4, 5, 6, 10])
    total = rng.choice([v for v in range(1, 9) if b ** v <= 1500])
    inside = lambda v: f"{_raise(b, v)} is {_n(b ** v)}"
    if rng.random() < 0.5:                          # two logarithms, neither of them whole
        whole = {b ** k for k in range(0, 9)}
        parts = [(p, b ** total // p) for p in _factors(b ** total) if p not in whole and b ** total // p not in whole]
        _need(parts)
        p, q = rng.choice(parts)
        prompt = f"What is the value of {_ln(b)}({_n(p)}) + {_ln(b)}({_n(q)})?"
        wrong = [(p + q, "That adds the numbers inside. The sum of the logarithms is the logarithm of their product."),
                 (p * q, f"That is the product of the numbers inside. Find the exponent that turns {b} into it."),
                 (2 * total, f"Together the two logarithms make {_ln(b)}({_n(p * q)}), which counts once."),
                 (F(p * q, b), "A logarithm is an exponent, not a quotient.")]
        found, why = p * q, f"Adding logarithms with the same base multiplies the numbers inside: {_ln(b)}({_n(p)} · {_n(q)}) = {_ln(b)}({_n(p * q)})."
    else:
        c = rng.choice([k for k in range(2, 13) if math.gcd(k, b) == 1] if b != 6 else [5, 7, 11])
        big = c * b ** total
        _need(big <= 5000)
        prompt = f"What is the value of {_ln(b)}({_n(big)}) − {_ln(b)}({c})?"
        wrong = [(big - c, "That subtracts the numbers inside. The difference of the logarithms is the logarithm of their quotient."),
                 (big // c, f"That is the quotient of the numbers inside. Find the exponent that turns {b} into it."),
                 (c, "That is the number inside the second logarithm."),
                 (F(big // c, b) if total > 1 else None, "A logarithm is an exponent, not a quotient.")]
        found, why = big // c, f"Subtracting logarithms with the same base divides the numbers inside: {_ln(b)}({_n(big)} ÷ {c}) = {_ln(b)}({_n(big // c)})."
    wrong += [(total + 1, f"{inside(total + 1)}, not {_n(found)}."), (total - 1 if total > 1 else None, f"{inside(total - 1)}, not {_n(found)}.")]
    return _nums(rng, prompt, total, wrong, f"{why} Since {_raise(b, total)} = {_n(found)}, the value is {total}." if total > 1 else f"{why} That is the logarithm of the base itself, which is 1.", sub=sub_, tags=tags, est=90, qtype="multi_step_math")


@retrying
def lg_convert(rng, d):
    """From a power to a logarithm (easy), back (medium), with letters or a fraction as the exponent (hard)."""
    tags, sub_ = ["logarithms", "convert"], "convert_forms"
    b, e = rng.choice([(b, e) for b, e in _POWERS if b ** e != e ** b and b != 10])      # 2⁴ = 4²
    x = b ** e
    log = lambda base, number, value: f"{_ln(base)}({_n(number)}) = {_n(value)}"
    if d == "easy":
        lead = f"{b}{sup(e)} = {_n(x)}"
        prompt = rng.choice([f"Which of the following equations is equivalent to {lead}?", f"Which of the following is another way to write {lead}?"])
        return _texts(rng, prompt, log(b, x, e), [
            (log(e, x, b), f"That says that {e} to the power {b} is {_n(x)}. The base of the power, {b}, is the base of the logarithm."),
            (log(b, e, x), f"That says that {b} to the power {_n(x)} is {e}. The logarithm is equal to the exponent."),
            (log(x, b, e) if x <= 999 else None, f"That says that {_n(x)} to the power {e} is {b}. The base is {b}."),
            (log(x, e, b) if x <= 999 else None, f"That says that {_n(x)} to the power {b} is {e}. The base is {b}."),
            (log(e, b, x), f"That says that {e} to the power {_n(x)} is {b}. The base is {b}.")],
            f"A logarithm is an exponent. In {lead} the base is {b} and the exponent is {e}, so the logarithm of {_n(x)} with base {b} is {e}: {log(b, x, e)}.", sub=sub_, tags=tags, est=60)
    if d == "medium":
        if rng.random() < 0.5:
            lead = log(b, x, e)
            return _texts(rng, rng.choice([f"Which of the following equations is equivalent to {lead}?", f"Which of the following is another way to write {lead}?"]), f"{b}{sup(e)} = {_n(x)}", [
                (f"{e}{sup(b)} = {_n(x)}", f"The base of the logarithm, {b}, is the base of the power."),
                (f"{b}{sup(x)} = {e}", "The value of the logarithm is the exponent, not the result of the power."),
                (f"{x}{sup(e)} = {b}", f"{_n(x)} is the result of the power, not its base."),
                (f"{b} · {e} = {_n(x)}", "A logarithm is an exponent, not a factor.")],
                f"A logarithm is an exponent: {lead} says that {b} to the power {e} is {_n(x)}.", sub=sub_, tags=tags, est=65)
        y, k = rng.choice(["x", "y", "m", "p"]), rng.randint(2, 6)
        base = rng.choice([v for v in (2, 3, 4, 5, 6, 7, 8, 9) if v != k and v ** k != k ** v])
        return _texts(rng, f"If {_ln(base)}({y}) = {k}, which of the following gives the value of {y}?", f"{base}{sup(k)}", [
            (f"{k}{sup(base)}", f"The base of the logarithm, {base}, is the base of the power."),
            (f"{base} · {k}", "A logarithm is an exponent, not a factor."),
            (f"{base}^(1/{k})", f"The exponent is {k}, not 1/{k}."),
            (f"{base}{sup(-k)}", f"The exponent is {k}, which is positive."),
            (f"{k}/{base}", "A logarithm is an exponent, not a quotient.")],
            f"A logarithm is an exponent: {_ln(base)}({y}) = {k} says that {base} to the power {k} is {y}. So {y} = {base}{sup(k)}, or {_n(base ** k)}.", sub=sub_, tags=tags, est=65)
    if rng.random() < 0.5:
        b, x, v = rng.choice(_MIXED)
        return _texts(rng, f"Which of the following equations is equivalent to {b}^({v}) = {_n(x)}?", log(b, x, v), [
            (log(b, x, 1 / v), f"The logarithm is equal to the exponent, {v}, not to its reciprocal."),
            (log(x, b, v), f"That says that {_n(x)} to the power {v} is {_n(b)}. The base is {_n(b)}."),
            (f"{_ln(b)}({v}) = {_n(x)}", f"That says that {_n(b)} to the power {_n(x)} is {v}. The number inside the logarithm is the result of the power."),
            (f"{_ln(x)}({v}) = {_n(b)}", f"That says that {_n(x)} to the power {_n(b)} is {v}. The base is {_n(b)}.")],
            f"The logarithm with base {_n(b)} is the exponent that is put on {_n(b)}. That exponent is {v} and the result is {_n(x)}, so {log(b, x, v)}.", sub=sub_, tags=tags, est=80)
    p, q, r = rng.choice([("a", "c", "t"), ("p", "q", "r"), ("m", "n", "k"), ("w", "v", "t")])
    k = rng.choice([2, 3, 4, 5])
    return _texts(rng, f"The letters {p}, {q}, and {r} stand for positive numbers, and {p} is not equal to 1. If {p}^({k}{r}) = {q}, which of the following gives {r} in terms of {p} and {q}?", f"{r} = log_{p}({q})/{k}", [
        (f"{r} = {k} · log_{p}({q})", f"log_{p}({q}) is equal to {k}{r}. Divide by {k}; do not multiply."),
        (f"{r} = log_{q}({p})/{k}", f"The base of the power, {p}, is the base of the logarithm."),
        (f"{r} = log_{p}({q}/{k})", f"The logarithm is divided by {k}, not the number inside it."),
        (f"{r} = {q}/({k}{p})", f"{k}{r} is an exponent, not a factor, so a logarithm is needed."),
        (f"{r} = log_{p}({q}) − {k}", f"{k} multiplies {r}, so divide by it; do not subtract it.")],
        f"Write the power as a logarithm: log_{p}({q}) = {k}{r}. Divide by {k}: {r} = log_{p}({q})/{k}.", sub=sub_, tags=tags, est=90, qtype="multi_step_math")


@retrying
def lg_properties(rng, d):
    """Products, quotients and powers inside a logarithm: one rule (easy), with values (medium), several rules (hard)."""
    tags, sub_ = ["logarithms", "properties"], "properties"
    b = rng.choice([2, 3, 5, 7, 10])
    L = _ln(b)
    p, q = rng.sample(["x", "y", "a", "m", "n", "w"], 2)
    if d == "easy":
        kind = rng.choice(["prod", "quot", "pow"])
        if kind == "prod":
            return _texts(rng, f"For positive numbers {p} and {q}, which of the following is equal to {L}({p}{q})?", f"{L}({p}) + {L}({q})", [
                (f"{L}({p}) · {L}({q})", "The logarithm of a product is the sum of the logarithms, not their product."),
                (f"{L}({p}) − {L}({q})", "That is the logarithm of a quotient."),
                (f"{L}({p} + {q})", f"{p} and {q} are multiplied inside the logarithm. The logarithms are what is added."),
                (f"{p} · {L}({q})", f"That is the logarithm of {q} to the power {p}."),
                (f"{L}({p})/{L}({q})", "The logarithm of a product is the sum of the logarithms, not their quotient.")],
                f"A logarithm is an exponent, and exponents are added when powers are multiplied. So {L}({p}{q}) = {L}({p}) + {L}({q}).", sub=sub_, tags=tags, est=55)
        if kind == "quot":
            return _texts(rng, f"For positive numbers {p} and {q}, which of the following is equal to {L}({p}/{q})?", f"{L}({p}) − {L}({q})", [
                (f"{L}({p})/{L}({q})", "The logarithm of a quotient is the difference of the logarithms, not their quotient."),
                (f"{L}({p}) + {L}({q})", "That is the logarithm of a product."),
                (f"{L}({p} − {q})", f"{p} and {q} are divided inside the logarithm. The logarithms are what is subtracted."),
                (f"{L}({q}) − {L}({p})", f"The order matters: that is {L}({q}/{p})."),
                (f"−{L}({p}{q})", "That is the logarithm of 1 divided by the product.")],
                f"A logarithm is an exponent, and exponents are subtracted when powers are divided. So {L}({p}/{q}) = {L}({p}) − {L}({q}).", sub=sub_, tags=tags, est=55)
        k = rng.randint(2, 8)
        return _texts(rng, f"For a positive number {p}, which of the following is equal to {L}({p}{sup(k)})?", f"{k} · {L}({p})", [
            (f"({L}({p})){sup(k)}", f"Only {p} is raised to the power {k}, not the logarithm."),
            (f"{L}({k}{p})", f"The {k} is an exponent. It comes out in front of the logarithm; it does not become a factor inside."),
            (f"{L}({p}) + {k}", "The exponent multiplies the logarithm; it is not added."),
            (f"{L}({p})/{k}", f"That is the logarithm of {p} to the power 1/{k}."),
            (f"{L}({k}) · {L}({p})", f"The exponent {k} itself multiplies the logarithm, not the logarithm of {k}.")],
            f"{p}{sup(k)} is {p} used {k} times as a factor, so its logarithm is {L}({p}) added {k} times: {k} · {L}({p}).", sub=sub_, tags=tags, est=55)
    if d == "medium":
        logs = {2: "0.301", 3: "0.477", 5: "0.699", 7: "0.845", 11: "1.041", 13: "1.114"}
        x, y = sorted(rng.sample(list(logs), 2))
        u, v = F(logs[x]), F(logs[y])
        put = lambda t: _n(float(t))
        kind = rng.choice(["prod", "quot", "pow", "ten", "mixed"])
        one, two = f"log({x}) ≈ {logs[x]}", f"log({y}) ≈ {logs[y]}"
        ask = lambda number, given: f"If {given}, which of the following is closest to log({number})? (log means the logarithm with base 10.)"
        if kind == "prod":
            _need((x, y) != (2, 5))
            val, lead = u + v, ask(x * y, f"{one} and {two}")
            wrong = [(u * v, "The logarithm of a product is the sum of the logarithms, not their product."), (v - u, f"That is the logarithm of {y}/{x}."), ((u + v) / 2, "Add the two logarithms; do not average them."), (u + 2 * v, f"That is the logarithm of {x} · {y}² = {_n(x * y * y)}."), (2 * u + v, f"That is the logarithm of {x}² · {y} = {_n(x * x * y)}.")]
            why = f"{x * y} = {x} · {y}, so log({x * y}) = log({x}) + log({y}) ≈ {put(u)} + {put(v)} = {put(val)}."
        elif kind == "quot":
            val, lead = v - u, ask(f"{y}/{x}", f"{one} and {two}")
            wrong = [(v / u, "The logarithm of a quotient is the difference of the logarithms, not their quotient."), (u + v, f"That is the logarithm of {x * y}."), (u - v, f"That is the logarithm of {x}/{y}."), (v, f"That is the logarithm of {y}. Subtract the logarithm of {x}."), (v - 2 * u, f"That is the logarithm of {y}/{x * x}.")]
            why = f"log({y}/{x}) = log({y}) − log({x}) ≈ {put(v)} − {put(u)} = {put(val)}."
        elif kind == "pow":
            k = rng.randint(2, 5)
            val, lead = k * u, ask(_n(x ** k), one)
            wrong = [(u ** k, "The exponent multiplies the logarithm. The logarithm is not raised to that power."), (u + k, f"The exponent {k} multiplies the logarithm; it is not added."), ((k + 1) * u, f"{_n(x ** k)} is {x}{sup(k)}, not {x}{sup(k + 1)}."), ((k - 1) * u, f"{_n(x ** k)} is {x}{sup(k)}, not {_raise(x, k - 1)}."), (x ** (k - 1) * u if k > 2 else None, f"{_n(x ** k)} is {_n(x ** (k - 1))} times {x}, but its logarithm is not {_n(x ** (k - 1))} times as large.")]
            why = f"{_n(x ** k)} = {x}{sup(k)}, so log({_n(x ** k)}) = {k} · log({x}) ≈ {k} · {put(u)} = {put(val)}."
        elif kind == "ten":
            z = rng.choice([1, 2, 3])
            ten = _n(10 ** z)
            val, lead = u + z, ask(_n(x * 10 ** z), one)
            wrong = [(u * 10 ** z, f"Multiplying a number by {ten} adds {z} to its logarithm. It does not multiply the logarithm by {ten}."), (u + z + 1, f"That is the logarithm of {_n(x * 10 ** (z + 1))}."), (u + z - 1, f"That is the logarithm of {_n(x * 10 ** (z - 1))}."), (u * z if z > 1 else None, f"{_n(x * 10 ** z)} is {x} · 10{sup(z)}. Its logarithm is a sum, not a product."), (u + 10 ** z, f"The logarithm of {ten} is {z}, not {ten}.")]
            why = f"{_n(x * 10 ** z)} = {x} · {ten}, so its logarithm is log({x}) + log({ten}) ≈ {put(u)} + {z} = {put(val)}."
        else:
            n = x * x * y
            _need(n <= 700)
            val, lead = 2 * u + v, ask(n, f"{one} and {two}")
            wrong = [(u + v, f"That is the logarithm of {x} · {y} = {x * y}."), (u * u + v, f"The exponent 2 multiplies log({x}). The logarithm is not squared."), (u + 2 * v, f"That is the logarithm of {x} · {y}² = {_n(x * y * y)}."), (2 * u * v, "The logarithm of a product is a sum, not a product."), (2 * (u + v), f"That is the logarithm of ({x} · {y})² = {_n((x * y) ** 2)}.")]
            why = f"{n} = {x}² · {y}, so log({n}) = 2 · log({x}) + log({y}) ≈ 2 · {put(u)} + {put(v)} = {put(val)}."
        rounded = [(round(float(t), 3), note) for t, note in wrong if t is not None and abs(t - val) > F(1, 20)]
        return _nums(rng, lead, float(val), rounded, why, sub=sub_, tags=tags, est=85, signed=kind == "quot")
    k, j = rng.randint(2, 5), rng.randint(2, 5)
    _need(k != j)
    P, Q = f"{L}({p})", f"{L}({q})"
    kind = rng.choice(["expand", "root", "condense", "number"])
    if kind == "expand":
        return _texts(rng, f"For positive numbers {p} and {q}, which of the following is equal to {L}({p}{sup(k)}/{q}{sup(j)})?", f"{k} · {P} − {j} · {Q}", [
            (f"{k} · {P} + {j} · {Q}", "A quotient inside the logarithm gives a difference, not a sum."),
            (f"({k}/{j}) · {L}({p}/{q})", "Each exponent belongs to its own letter. They cannot be divided and put in front."),
            (f"({k} · {P})/({j} · {Q})", "A quotient inside the logarithm gives a difference of logarithms, not a quotient."),
            (f"{j} · {P} − {k} · {Q}", "The two exponents have changed places."),
            (f"{L}({k}{p}) − {L}({j}{q})", "An exponent comes out in front of the logarithm. It does not become a factor inside.")],
            f"The logarithm of a quotient is a difference: {L}({p}{sup(k)}) − {L}({q}{sup(j)}). Each exponent comes out in front: {k} · {P} − {j} · {Q}.", sub=sub_, tags=tags, est=85)
    if kind == "root":
        return _texts(rng, f"For positive numbers {p} and {q}, which of the following is equal to {L}({p}{sup(k)} · √{q})?", f"{k} · {P} + (1/2) · {Q}", [
            (f"{k} · {P} · (1/2) · {Q}", "The logarithm of a product is a sum, not a product."),
            (f"{k} · {P} + 2 · {Q}", "A square root is the power 1/2, not the power 2."),
            (f"({k}/2) · {L}({p}{q})", f"The root covers {q} only, and the exponent {k} belongs to {p} only."),
            (f"{k} · {P} − (1/2) · {Q}", f"√{q} is a factor, so its logarithm is added."),
            (f"{k} · {P} + √({Q})", "The root of a logarithm is not the logarithm of a root.")],
            f"√{q} is {q} to the power 1/2. The logarithm of the product is {L}({p}{sup(k)}) + {L}({q}^(1/2)) = {k} · {P} + (1/2) · {Q}.", sub=sub_, tags=tags, est=95)
    if kind == "condense":
        return _texts(rng, f"For positive numbers {p} and {q}, which of the following is equal to {k} · {P} − {j} · {Q}?", f"{L}({p}{sup(k)}/{q}{sup(j)})", [
            (f"{L}({p}{sup(k)} − {q}{sup(j)})", "A difference of logarithms is the logarithm of a quotient, not of a difference."),
            (f"{L}({k}{p}/({j}{q}))", "A factor in front of a logarithm becomes an exponent inside it, not a factor."),
            (f"{L}({p}{sup(k)})/{L}({q}{sup(j)})", "A difference of logarithms is one logarithm of a quotient, not a quotient of two logarithms."),
            (f"{L}({p}{sup(k)}{q}{sup(j)})", "The second logarithm is subtracted, so its number divides."),
            (f"{L}({p}{sup(j)}/{q}{sup(k)})", "The two factors have changed places.")],
            f"The factors become exponents: {L}({p}{sup(k)}) − {L}({q}{sup(j)}). The difference is the logarithm of the quotient: {L}({p}{sup(k)}/{q}{sup(j)}).", sub=sub_, tags=tags, est=90)
    base, c = rng.choice([2, 3, 5]), rng.randint(1, 3)
    L = _ln(base)
    P = f"{L}({p})"
    return _texts(rng, f"For a positive number {p}, which of the following is equal to {L}({base ** c}{p}{sup(k)})?", f"{c} + {k} · {P}", [
        (f"{c * k} · {P}" if c > 1 else f"{k + 1} · {P}", f"{L}({base ** c}) is the number {c}. It is added; it does not join the other factor."),
        (f"{base ** c} + {k} · {P}", f"{L}({base ** c}) is {c}, not {base ** c}."),
        (f"{k} · ({c} + {P})", f"The exponent {k} belongs to {p} only, not to {base ** c}."),
        (f"{base ** c * k} · {P}", f"The factor {base ** c} is inside the logarithm. It does not multiply the logarithm.")],
        f"The logarithm of the product is {L}({base ** c}) + {L}({p}{sup(k)}). The first is {c}, because {base}{sup(c)} = {base ** c}, and the second is {k} · {P}.", sub=sub_, tags=tags, est=95)


@retrying
def lg_solve(rng, d):
    """Exponential and logarithmic equations."""
    tags, sub_ = ["logarithms", "solve"], "solve_exponential"
    if d == "easy":
        b, e = rng.choice(_POWERS)
        x = b ** e
        prompt = rng.choice([f"If {b}ˣ = {_n(x)}, what is the value of x?", f"For what value of x is {b}ˣ equal to {_n(x)}?"])
        return _nums(rng, prompt, e, [
            (x // b, f"That is {_n(x)} ÷ {b}. x is an exponent, not a factor."),
            (e + 1, f"{b}{sup(e + 1)} is {_n(b ** (e + 1))}."),
            (e - 1, f"{b}{sup(e - 1)} is {_n(b ** (e - 1))}."),
            (b * e, f"That multiplies the base by the exponent. Only the exponent is asked for."),
            (x - b, "x is an exponent. Subtracting does not find it.")],
            f"{_n(x)} is a power of {b}: {b}{sup(e)} = {_n(x)}. So x = {e}.", sub=sub_, tags=tags, est=55)
    if d == "medium":
        kind = rng.choice(["log", "log", "shift", "coef", "base"])
        if kind == "log":
            b, k = rng.choice([(2, 3), (2, 4), (2, 5), (3, 2), (3, 3), (3, 4), (4, 2), (4, 3), (5, 2), (5, 3), (6, 2), (7, 2), (8, 2), (9, 2), (10, 2), (2, 6)])
            m, c = rng.choice([1, 1, 2, 3, 4, 5]), _nz(rng, -12, 12)
            x = F(b ** k - c, m)
            _need(x.denominator == 1, x)
            return _nums(rng, f"What is the solution to the equation {_ln(b)}({_lin(m, c)}) = {k}?", x, [
                (F(b * k - c, m), f"{b}{sup(k)} means {b} to the power {k}, not {b} · {k}."),
                (F(b ** k + c, m), f"Moving {_m(c)} to the other side changes its sign."),
                (b ** k, f"That is the value of {_lin(m, c)}, not of x."),
                (F(k ** b - c, m) if k ** b < 5000 else None, f"The base of the logarithm, {b}, is the base of the power: {b}{sup(k)}, not {k}{sup(b)}."),
                (F(k - c, m), f"That leaves out the logarithm. First write {_lin(m, c)} = {b}{sup(k)}."),
                (b ** k - c if m > 1 else None, f"That is {m}x. Divide by {m}.")],
                f"The equation says that {_lin(m, c)} = {b}{sup(k)} = {_n(b ** k)}. So {_t(m, 'x')} = {_n(b ** k - c)}" + (f" and x = {_n(x)}." if m > 1 else "."), sub=sub_, tags=tags, est=80, signed=True)
        if kind == "base":
            b, k = rng.randint(2, 12), rng.choice([2, 2, 3])
            _need(b ** k <= 1000, b != k)
            return _nums(rng, f"If log_x({_n(b ** k)}) = {k} and x is positive, what is the value of x?", b, [
                (F(b ** k, k), f"The equation says x{sup(k)} = {_n(b ** k)}, not {k}x = {_n(b ** k)}."),
                (b ** (2 * k) if b ** (2 * k) < 100000 else None, f"That squares {_n(b ** k)}. The equation says x{sup(k)} = {_n(b ** k)}, so a root is needed."),
                (b * k, f"The equation says that x to the power {k}, not x divided by {k}, gives a result."),
                (b ** k - k, f"{k} is an exponent. Subtracting it does not find x."),
                (b * b if k == 3 else None, "That is x². The question asks for x.")],
                f"The equation says that x{sup(k)} = {_n(b ** k)}. Since {b}{sup(k)} = {_n(b ** k)}, x = {b}.", sub=sub_, tags=tags, est=70)
        b, e = rng.choice([p for p in _POWERS if p[0] != 10])
        if kind == "shift":
            c = _nz(rng, -6, 6)
            x = e - c
            _need(x)
            return _nums(rng, f"What is the solution to the equation {b}^({_sh(c)}) = {_n(b ** e)}?", x, [
                (e, f"That is the value of {_sh(c)}, not of x."),
                (e + c, f"Moving {_m(c)} to the other side changes its sign."),
                (b ** e - c if b ** e < 1000 else None, f"Compare the exponents, not {_n(b ** e)} itself: {_n(b ** e)} = {b}{sup(e)}."),
                (F(b ** e, b) - c, f"{_n(b ** e)} is {b}{sup(e)}, not {b} times the exponent."),
                (-x, "The sign is reversed.")],
                f"{_n(b ** e)} = {b}{sup(e)}, so the exponents are equal: {_sh(c)} = {e} and x = {_m(x)}.", sub=sub_, tags=tags, est=75, signed=True)
        m = rng.choice([2, 3, 4, 5])
        c = rng.choice([0, 0, _nz(rng, -5, 5)])
        x = F(e - c, m)
        _need(x)
        return _nums(rng, f"What is the solution to the equation {b}^({_lin(m, c)}) = {_n(b ** e)}?", x, [
            (e - c, f"That is {m}x. Divide by {m}."),
            (F(e + c, m) if c else None, f"Moving {_m(c)} to the other side changes its sign."),
            (m * (e - c), f"Divide by {m}; do not multiply by it."),
            (F(b ** e, b * m) if not c else None, f"{_n(b ** e)} is {b}{sup(e)}. Compare exponents; do not divide by {b}."),
            (e - c - m, f"{m} multiplies x, so divide by it; do not subtract it."),
            (1 / x if x > 0 else None, "That is upside down.")],
            f"{_n(b ** e)} = {b}{sup(e)}, so the exponents are equal: {_lin(m, c)} = {e}." + (f" So {m}x = {_m(e - c)} and x = {_m(x)}." if c else f" So x = {_m(x)}."), sub=sub_, tags=tags, est=80, signed=x < 0)
    kind = rng.choice(["change", "expression", "product", "product"])
    if kind == "change":
        b1, b2 = rng.sample([4, 8, 16, 32, 9, 27, 25, 125, 81], 2)
        _need(_ROOT_BASE[b1] == _ROOT_BASE[b2])
        c = _ROOT_BASE[b1]
        p, q, s = _expo(c, b1), _expo(c, b2), _nz(rng, -3, 5)
        x = F(q * s, p - q)                             # b1^x = b2^(x + s)
        _need(x.denominator <= 3, abs(x) <= 30)
        return _nums(rng, f"What is the solution to the equation {b1}ˣ = {b2}^({_sh(s)})?", x, [
            (F(s, p - q), f"{b2} is {_raise(c, q)}, and its exponent {q} multiplies the whole of {_sh(s)}, not only x."),
            (-x, "A sign has been lost when the terms with x were brought to one side."),
            (F(q * s, p + q), "Subtract the terms with x from each other; do not add them."),
            (F(p * s, q - p), f"The two powers have changed places: {b1} = {_raise(c, p)} and {b2} = {_raise(c, q)}."),
            (q * s, f"That is {_t(p - q, 'x')}. One step is left." if abs(p - q) != 1 else None),
            (s, "The exponents can be compared only when the bases are the same.")],
            f"Write both sides as powers of {c}: {c}^({p}x) = {c}^({q}({_sh(s)})). So {p}x = {_joined(f'{q}x', q * s)}, which gives {_t(p - q, 'x')} = {_m(q * s)}" + (f" and x = {_m(x)}." if p - q != 1 else "."), sub=sub_, tags=tags, est=100, qtype="multi_step_math", signed=True)
    if kind == "expression":
        b, c, k = rng.choice([2, 3, 5, 6, 7]), rng.randint(3, 60), rng.choice([1, 2, 3, 4])
        _need(all(b ** i != c for i in range(1, 8)))
        lead = f"{b}ˣ = {c}" if k == 1 else f"{b}^({k}x) = {c}"
        lb, lc = f"log({b})", f"log({c})"
        right = f"x = {lc}/{lb}" if k == 1 else f"x = {lc}/({k} · {lb})"
        return _texts(rng, f"Which of the following is the solution to the equation {lead}?", right, [
            (f"x = {lb}/{lc}" if k == 1 else f"x = {lb}/({k} · {lc})", f"That is upside down. Taking logarithms gives {_t(k, 'x')} · {lb} = {lc}."),
            (f"x = {lc} − {lb}" if k == 1 else f"x = ({lc} − {lb})/{k}", f"{lb} multiplies {_t(k, 'x')}, so divide by it; do not subtract it."),
            (f"x = log({c}/{k * b})" if k > 1 else None, "The logarithm of a quotient is a difference of logarithms, not their quotient."),
            (f"x = {c}/{k * b}", "x is in the exponent. It is found with a logarithm, not by dividing."),
            (f"x = {lc} + {lb}" if k == 1 else None, f"{lb} multiplies x, so divide by it; do not add it."),
            (f"x = ({k} · {lc})/{lb}" if k > 1 else None, f"{k} multiplies x, so divide by {k}; do not multiply.")],
            f"Take the logarithm of both sides: {_t(k, 'x')} · {lb} = {lc}. Divide by {lb if k == 1 else f'{k} · {lb}'}: {right}.", sub=sub_, tags=tags, est=85)
    b, k, j = rng.choice([2, 3, 5, 6, 10]), rng.randint(2, 4), rng.choice([2, 3, 4, 5, 8, 9])
    plus = rng.random() < 0.5
    big = b ** k
    x = F(big, j) if plus else F(big * j)
    _need(x.denominator == 1, x <= 5000, x > 1)
    L = _ln(b)
    whole = f"{j}x" if plus else f"x/{j}"
    return _nums(rng, f"What value of x satisfies the equation {L}(x) {'+' if plus else '−'} {L}({j}) = {k}?", x, [
        (big * j if plus else F(big, j), f"{'Adding' if plus else 'Subtracting'} the logarithms {'multiplies' if plus else 'divides'} the numbers inside: {L}({whole}) = {k}."),
        (big - j if plus else big + j, f"{'Adding' if plus else 'Subtracting'} logarithms does not {'add' if plus else 'subtract'} the numbers inside; it {'multiplies' if plus else 'divides'} them."),
        (big, f"That leaves out {L}({j})."),
        (F(b * k, j) if plus else b * k * j, f"{b}{sup(k)} is {_n(big)}, not {b} · {k}."),
        (big + k, f"The {k} is an exponent. It is not added to {_n(big)}.")],
        f"Put the two logarithms together: {L}({whole}) = {k}. So {whole} = {b}{sup(k)} = {_n(big)} and x = {_n(x)}.", sub=sub_, tags=tags, est=95, qtype="multi_step_math")


@retrying
def lg_word(rng, d):
    """Logarithms in a situation: a formula to use (easy), a ratio from a difference (medium), time to grow (hard)."""
    tags = ["logarithms", "word-problem"]
    if d == "easy":
        if rng.random() < 0.5:
            k = rng.randint(2, 12)
            return _nums(rng, rng.choice([f"The pH of a solution is −log[H⁺], where [H⁺] is the concentration of hydrogen ions in moles per liter and the logarithm has base 10. What is the pH of a solution in which [H⁺] is 10{sup(-k)}?",
                                          f"A chemist measures a hydrogen ion concentration of 10{sup(-k)} mole per liter. The pH is the opposite of the base-10 logarithm of this number. What is the pH?"]), k, [
                (-k, f"That is the logarithm itself, log(10{sup(-k)}). The pH is its opposite."),
                (10 * k, "The logarithm is the exponent. It is not multiplied by 10."),
                (F(1, k), "The logarithm is the exponent, not its reciprocal."),
                (10 - k if 10 - k > 0 else None, "The logarithm is the exponent. It is not subtracted from the base."),
                (k + 1, f"A pH of {k + 1} belongs to a concentration of 10{sup(-k - 1)}.")],
                f"log(10{sup(-k)}) = −{k}, and the opposite of −{k} is {k}.", sub="evaluate", tags=tags, est=75, signed=True)
        k = rng.randint(2, 12)
        return _nums(rng, rng.choice([f"The loudness of a sound, in decibels, is 10 · log(I/c), where I is the intensity of the sound, c is a constant, and the logarithm has base 10. What is the loudness, in decibels, of a sound for which I/c is 10{sup(k)}?",
                                      f"A sound is 10{sup(k)} times as intense as a certain very quiet sound. Its loudness, in decibels, is 10 times the base-10 logarithm of this number. What is its loudness, in decibels?"]), 10 * k, [
            (k, "That is the logarithm. The loudness is 10 times the logarithm."),
            (100 * k, "The logarithm is multiplied by 10 once, not twice."),
            (10 + k, "The logarithm is multiplied by 10; 10 is not added to it."),
            (10 * k + 10, f"That is the loudness for 10{sup(k + 1)}."),
            (10 * k - 10, f"That is the loudness for {_raise(10, k - 1)}.")],
            f"log(10{sup(k)}) = {k}, and 10 · {k} = {10 * k}.", sub="evaluate", tags=tags, est=75)
    if d == "medium":
        a, gap = rng.randint(2, 6), rng.randint(2, 5)
        b = a + gap
        kind = rng.choice(["ph", "quake", "sound"])
        low, high = a, b
        if kind == "ph":
            _need(b <= 10)
            prompt = f"The pH of a solution is −log[H⁺], where [H⁺] is the concentration of hydrogen ions and the logarithm has base 10. Solution A has a pH of {a}, and solution B has a pH of {b}. The concentration of hydrogen ions in A is how many times the concentration in B?"
            why = f"The concentrations are 10{sup(-a)} and 10{sup(-b)}. Their ratio is 10{sup(-a)} ÷ 10{sup(-b)} = 10{sup(gap)} = {_n(10 ** gap)}."
        elif kind == "quake":
            _need(b <= 9)
            prompt = f"On one scale, the magnitude of an earthquake is log(A/c), where A is the height of the largest wave on a recording, c is a constant, and the logarithm has base 10. The largest wave of an earthquake of magnitude {b} is how many times as high as that of an earthquake of magnitude {a}?"
            why = f"The heights are c · 10{sup(b)} and c · 10{sup(a)}. Their ratio is 10{sup(b)} ÷ 10{sup(a)} = 10{sup(gap)} = {_n(10 ** gap)}."
        else:
            low, high = 10 * a, 10 * b
            _need(high <= 110)
            prompt = f"The loudness of a sound, in decibels, is 10 · log(I/c), where I is the intensity of the sound, c is a constant, and the logarithm has base 10. The intensity of a sound of {high} decibels is how many times the intensity of a sound of {low} decibels?"
            why = f"The difference, {high} − {low} = {high - low} decibels, is 10 times the logarithm of the ratio of the intensities. So the logarithm is {gap}, and the ratio is 10{sup(gap)} = {_n(10 ** gap)}."
        return _nums(rng, prompt, 10 ** gap, [
            (gap, f"That is the difference of the logarithms. A difference of {gap} means a factor of 10{sup(gap)}."),
            (10 * gap, f"Each step of 1 in the logarithm is a factor of 10, so {gap} steps are a factor of 10{sup(gap)}, not of 10 · {gap}."),
            (F(high, low), "The two readings are logarithms. Their quotient is not the ratio asked for."),
            (10 ** (gap - 1), f"The difference of the logarithms is {gap}, not {gap - 1}."),
            (10 ** (gap + 1), f"The difference of the logarithms is {gap}, not {gap + 1}."),
            (2 ** gap, "The logarithm has base 10, so each step of 1 is a factor of 10, not of 2.")],
            why, sub="evaluate", tags=tags, est=95)
    r, times = rng.choice([2, 3, 4, 5, 6, 7, 8]), rng.choice([2, 3, 4, 5])
    grow = f"1.{r:02d}"
    if rng.random() < 0.5:
        P = rng.choice([400, 500, 800, 1000, 1200, 1500, 2000, 2500, 4000, 5000])
        lead = f"An account starts with ${_n(P)} and earns {r}% interest once a year, so after t years it holds {P}({grow})ᵗ dollars. Which expression gives the value of t at which the account holds ${_n(P * times)}?"
    else:
        P = rng.choice([200, 300, 400, 600, 800, 1200, 1500, 3000])
        lead = f"A herd of {_n(P)} deer grows by {r}% a year, so after t years it has {P}({grow})ᵗ deer. Which expression gives the value of t at which the herd has {_n(P * times)} deer?"
    end = P * times
    return _texts(rng, lead, f"log({times})/log({grow})", [
        (f"log({grow})/log({times})", f"That is upside down. Taking logarithms of ({grow})ᵗ = {times} gives t · log({grow}) = log({times})."),
        (f"log({end})/log({grow})", f"Divide both sides by {_n(P)} before taking logarithms."),
        (f"{times}/{grow}", "t is an exponent. It is found with a logarithm, not by dividing."),
        (f"log({times}/{grow})", "The logarithm of a quotient is a difference of logarithms, not their quotient."),
        (f"log({times}) + log({grow})", f"log({grow}) multiplies t, so divide by it; do not add it."),
        (f"log({end - P})/log({grow})", f"Divide by {_n(P)}; do not subtract it.")],
        f"Solve {P}({grow})ᵗ = {end}. Divide by {P}: ({grow})ᵗ = {times}. Take logarithms: t · log({grow}) = log({times}). So t = log({times})/log({grow}).", sub="solve_exponential", tags=tags, est=105, qtype="multi_step_math")


@retrying
def lg_natural(rng, d):
    """Natural logarithms and e: undoing each other (easy), solving eˣ = c (medium), with more steps (hard)."""
    tags = ["logarithms", "natural"]
    if d == "easy":
        k, form = rng.randint(2, 40), rng.randrange(3)
        if form == 0:
            return _nums(rng, rng.choice([f"What is the value of ln(e{sup(k)})?", f"If y = ln(e{sup(k)}), what is the value of y?"]), k, [
                (1, "That is ln(e). Here e has an exponent."), (k + 1, f"ln(e) is 1, but it is not added to the exponent {k}."), (0, "That is ln(1)."),
                (2 * k, "The logarithm gives the exponent itself, not twice the exponent."), (F(1, k), "The logarithm gives the exponent, not its reciprocal."), (k * k, "The logarithm gives the exponent, not its square.")],
                f"ln(x) is the exponent that turns e into x. The exponent that turns e into e{sup(k)} is {k}.", sub="evaluate", tags=tags, est=50, zero=True)
        if form == 1:
            return _nums(rng, rng.choice([f"What is the value of e^(ln({k}))?", f"If y = e^(ln({k})), what is the value of y?"]), k, [
                (1, f"That is e to the power 0, and ln({k}) is not 0."), (k * k, f"The power and the logarithm undo each other and leave {k}, not its square."), (k + 1, f"The power and the logarithm undo each other. Nothing is added to {k}."),
                (2 * k, f"The power and the logarithm undo each other and leave {k}, not its double."), (F(1, k), f"That is e to the power −ln({k})."), (0, "A power of e is never 0.")],
                f"ln({k}) is the exponent that turns e into {k}. Putting that exponent on e gives {k}.", sub="evaluate", tags=tags, est=50, zero=True)
        j, k = rng.randint(2, 12), rng.randint(2, 15)
        _need(j != k)
        return _nums(rng, f"What is the value of ln(e{sup(k)}) + ln(e{sup(j)})?", k + j, [
            (k * j, f"The two logarithms, {k} and {j}, are added, not multiplied."), (abs(k - j), f"The two logarithms, {k} and {j}, are added, not subtracted."), (2, "Each logarithm gives an exponent. Only ln(e) is 1."), (max(k, j), "Both logarithms count.")],
            f"ln(e{sup(k)}) = {k} and ln(e{sup(j)}) = {j}, so the sum is {k + j}.", sub="evaluate", tags=tags, est=60)
    if d == "medium":
        k, a = rng.choice([1, 1, 2, 3, 4, 5]), rng.choice([1, 1, 2, 3])
        q = rng.randint(3, 40)
        c = a * q
        lead = f"{'' if a == 1 else a}e{'ˣ' if k == 1 else f'^({k}x)'} = {c}"
        by = "" if k == 1 else f"/{k}"
        right = f"x = ln({q}){by}"
        return _texts(rng, f"Which of the following is the solution to the equation {lead}?", right, [
            (f"x = e{sup(q)}{by}", "Undo the power of e with a logarithm, not with another power."),
            (f"x = {k} · ln({q})" if k > 1 else None, f"{k} multiplies x, so divide by {k}; do not multiply."),
            (f"x = {q}/e" if k == 1 else f"x = {q}/({k}e)", "x is an exponent. It is found with a logarithm, not by dividing."),
            (f"x = ln({c}){by}" if a > 1 else None, f"Divide both sides by {a} before taking the logarithm."),
            (f"x = log({q}){by}", "The base of the power is e, so it takes the natural logarithm, ln, not the logarithm with base 10."),
            (f"x = ln({q}/{k})" if k > 1 else f"x = 1/ln({q})", f"The logarithm is divided by {k}, not the number inside it." if k > 1 else "Taking ln of both sides gives x itself, not its reciprocal."),
            (f"x = ln({q}) − {k}" if k > 1 else None, f"{k} multiplies x, so divide by it; do not subtract it.")],
            (f"Divide by {a}: {lead.split(' = ')[0][1:]} = {q}. " if a > 1 else "") + (f"Take ln of both sides. ln(eˣ) is x, so {right}." if k == 1 else f"Take ln of both sides: {k}x = ln({q}). Divide by {k}: {right}."), sub="solve_exponential", tags=tags, est=75)
    a, b, c = rng.randint(2, 9), _nz(rng, -9, 9), rng.randint(2, 50)
    if rng.random() < 0.5:
        inside = _lin(a, b)
        return _texts(rng, f"Which of the following is the solution to the equation e^({inside}) = {c}?", f"x = (ln({c}) {_pm(-b)})/{a}", [
            (f"x = (ln({c}) {_pm(b)})/{a}", f"Moving {_m(b)} to the other side changes its sign."),
            (f"x = ln({c} {_pm(-b)})/{a}" if c - b > 0 else None, f"ln belongs to {c} alone. The {abs(b)} is {'subtracted' if b > 0 else 'added'} afterward."),
            (f"x = ln({c})/{a} {_pm(-b)}", f"Both terms are divided by {a}, not only ln({c})."),
            (f"x = {a} · ln({c}) {_pm(-b)}", f"{a} multiplies x, so divide by it; do not multiply."),
            (f"x = (log({c}) {_pm(-b)})/{a}", "The base of the power is e, so it takes the natural logarithm, ln.")],
            f"Take ln of both sides: {inside} = ln({c}). So {a}x = ln({c}) {_pm(-b)}, and x = (ln({c}) {_pm(-b)})/{a}.", sub="solve_exponential", tags=tags, est=95, qtype="multi_step_math")
    k = rng.randint(2, 6)
    return _texts(rng, f"Which of the following is the solution to the equation ln({_lin(a, b)}) = {k}?", f"x = (e{sup(k)} {_pm(-b)})/{a}", [
        (f"x = (e{sup(k)} {_pm(b)})/{a}", f"Moving {_m(b)} to the other side changes its sign."),
        (f"x = e{sup(k)}/{a} {_pm(-b)}", f"Both terms are divided by {a}, not only e{sup(k)}."),
        (f"x = (ln({k}) {_pm(-b)})/{a}", f"To undo ln, raise e to the power {k}; do not take another logarithm."),
        (f"x = ({k}e {_pm(-b)})/{a}", f"{k} is the exponent of e, not a factor."),
        (f"x = (10{sup(k)} {_pm(-b)})/{a}", "The natural logarithm has base e, not base 10.")],
        f"The equation says that {_lin(a, b)} = e{sup(k)}. So {a}x = e{sup(k)} {_pm(-b)}, and x = (e{sup(k)} {_pm(-b)})/{a}.", sub="solve_exponential", tags=tags, est=95, qtype="multi_step_math")


# --------------------------------------------------------------------------- #
# complex_numbers
# --------------------------------------------------------------------------- #
_I = "where i = √(−1)"
_CYCLE = {0: "1", 1: "i", 2: "−1", 3: "−i"}


def _cx(a, b):
    """a + bi as it is written: "3 − 2i", "−i", "0"."""
    return _joined(_m(a), _t(b, "i"))


def _sq(v):
    """(−1)², not −1² (which is −1)."""
    return f"{_br(v)}²"


@retrying
def cx_powers(rng, d):
    """Powers of i: one (easy, medium: with a factor), a sum of two (hard)."""
    tags, sub_ = ["complex", "powers-of-i"], "powers_of_i"
    val = lambda n: ((1, 0), (0, 1), (-1, 0), (0, -1))[n % 4]
    if d == "hard":
        n, m, k, s = rng.randint(20, 200), rng.randint(20, 200), rng.choice([1, 1, 2, 3]), rng.choice([1, -1])
        _need(n % 4 != m % 4)
        def total(dn, dm):
            p, q = val(n + dn), val(m + dm)
            return _cx(k * p[0] + s * q[0], k * p[1] + s * q[1])
        rest = lambda e: f"{e} = 4 · {e // 4}" + (f" + {e % 4}" if e % 4 else "")
        is_ = lambda e: f"i{sup(e)} = " + (f"i{sup(e % 4)} = {_CYCLE[e % 4]}" if e % 4 > 1 else _CYCLE[e % 4])
        return _texts(rng, f"What is the value of {k if k > 1 else ''}i{sup(n)} {'+' if s > 0 else '−'} i{sup(m)}, {_I}?", total(0, 0), [
            *((total(j, 0), f"i{sup(n)} is {_CYCLE[n % 4]}, not {_CYCLE[(n + j) % 4]}: {rest(n)}.") for j in (1, 2)),
            *((total(0, j), f"i{sup(m)} is {_CYCLE[m % 4]}, not {_CYCLE[(m + j) % 4]}: {rest(m)}.") for j in (1, 2)),
            (total(3, 0), f"i{sup(n)} is {_CYCLE[n % 4]}, not {_CYCLE[(n + 3) % 4]}: {rest(n)}.")],
            f"The powers of i repeat every 4: i, −1, −i, 1. {rest(n)}, so {is_(n)}. {rest(m)}, so {is_(m)}. The value is {total(0, 0)}.",
            sub=sub_, tags=tags, est=90, qtype="multi_step_math")
    n = rng.randint(5, 40) if d == "easy" else rng.randint(41, 400)
    q, r = divmod(n, 4)
    split = f"{n} = 4 · {q}" + (f" + {r}" if r else "")
    if d == "easy":
        prompt = rng.choice([f"What is the value of i{sup(n)}, {_I}?", f"For i = √(−1), which of the following is equal to i{sup(n)}?"])
        note = lambda k: (f"i⁴ is 1, and so is every power whose exponent is a multiple of 4. {n} leaves a remainder of {r}." if k == 4 else
                          f"i{sup(k)} is {_CYCLE[k]}, and so is every power whose exponent leaves a remainder of {k} on division by 4. {n} leaves {r}.")
        return _item(rng, prompt, _CYCLE[r], [(_CYCLE[k % 4], note(k)) for k in (1, 2, 3, 4) if k % 4 != r],
                     f"The powers of i repeat every 4: i¹ = i, i² = −1, i³ = −i, i⁴ = 1. Divide the exponent by 4: {split}. So i{sup(n)} = " + (f"i{sup(r)} = {_CYCLE[r]}." if r else "1."), sub=sub_, tags=tags, est=60, qtype="multiple_choice", verify=None)
    s = _nz(rng, -9, 9)
    show = lambda e: _cx(s * val(e)[0], s * val(e)[1])
    factor = "" if s == 1 else f", and {_m(s)} · {_CYCLE[r] if r < 2 else f'({_CYCLE[r]})'} = {show(n)}"
    return _item(rng, f"What is the value of {_t(s, f'i{sup(n)}')}, {_I}?", show(n), [(show(n + j), f"That takes i{sup(n)} to be {_CYCLE[(n + j) % 4]}. The exponent {n} leaves a remainder of {r} on division by 4, so i{sup(n)} is {_CYCLE[r]}.") for j in (1, 2, 3)],
                 f"The powers of i repeat every 4: i, −1, −i, 1. Since {split}, i{sup(n)} = {_CYCLE[r]}{factor}.", sub=sub_, tags=tags, est=70, qtype="multiple_choice", verify=None)


@retrying
def cx_add_sub(rng, d):
    """Add and subtract (easy; medium: with factors), roots of negative numbers (hard)."""
    tags, sub_ = ["complex", "add-subtract"], "arithmetic"
    a, b, c, e = (_nz(rng, -9, 9) for _ in range(4))
    if d == "easy":
        plus = rng.random() < 0.5
        s = 1 if plus else -1
        re, im = a + s * c, b + s * e
        _need(re or im)
        return _texts(rng, f"What is the {'sum' if plus else 'difference'} ({_cx(a, b)}) {'+' if plus else '−'} ({_cx(c, e)}), {_I}?", _cx(re, im), [
            (_cx(a - s * c, b - s * e), f"That {'subtracts' if plus else 'adds'} the two numbers."),
            (_cx(re, b - s * e), "The real part is right. " + ("The imaginary parts have been subtracted." if plus else f"The minus sign belongs to {_t(e, 'i')} as well as to {_m(c)}.")),
            (_cx(a - s * c, im), "The imaginary part is right. " + ("The real parts have been subtracted." if plus else f"{_m(c)} has to be subtracted from {_m(a)}.")),
            (_cx(re + im, 0), "A real part and an imaginary part cannot be put together into one number."),
            (_cx(im, re), "The real and the imaginary part have changed places."),
            (_cx(0, re + im), "Only the terms with i keep the i.")],
            f"Combine the real parts: {_joined(_m(a), _m(s * c))} = {_m(re)}. Combine the imaginary parts: {_joined(_t(b, 'i'), _t(s * e, 'i'))} = {_t(im, 'i')}. The result is {_cx(re, im)}.", sub=sub_, tags=tags, est=60)
    if d == "medium":
        k, j = rng.randint(2, 5), rng.choice([-4, -3, -2, 2, 3, 4])
        re, im = k * a + j * c, k * b + j * e
        _need(re, im)
        return _texts(rng, f"What is {k}({_cx(a, b)}) {_pm(j)}({_cx(c, e)}), {_I}?", _cx(re, im), [
            (_cx(re, b + e if j > 0 else b - e), f"The factors {k} and {abs(j)} multiply the imaginary parts too."),
            (_cx(k * a + abs(j) * c, k * b + abs(j) * e) if j < 0 else None, "The second product is subtracted, not added."),
            (_cx(re, k * b - j * e), f"{_m(j)} · {_br(e)} is {_m(j * e)}. Its sign has been reversed."),
            (_cx(k * a + (c if j > 0 else -c), k * b + (e if j > 0 else -e)), f"The factor {abs(j)} multiplies both parts of {_cx(c, e)}."),
            (_cx(k * a - j * c, im), f"{_m(j)} · {_br(c)} is {_m(j * c)}. Its sign has been reversed."),
            (_cx(re + im, 0), "A real part and an imaginary part cannot be put together into one number.")],
            f"Multiply out: {_cx(k * a, k * b)} and {_cx(j * c, j * e)}. Combine the real parts, {_joined(_m(k * a), _m(j * c))} = {_m(re)}, and the imaginary parts, {_joined(_t(k * b, 'i'), _t(j * e, 'i'))} = {_t(im, 'i')}. The result is {_cx(re, im)}.", sub=sub_, tags=tags, est=80)
    if rng.random() < 0.5:
        r, k, j = rng.choice([2, 3, 5, 6, 7, 10, 11, 13]), rng.randint(2, 9), rng.randint(1, 6)
        plus = rng.random() < 0.5
        s = 1 if plus else -1
        _need(k != j)
        big, small, out = k * k * r, j * j * r, k + s * j
        val = _t(out, f"i√{r}")
        return _texts(rng, f"For i = √(−1), which of the following is equal to √(−{big}) {'+' if plus else '−'} √(−{small})?", val, [
            (_t(out, f"√{r}"), "The root of a negative number contains the factor i."),
            (f"i√{big + small if plus else abs(big - small)}", "Roots cannot be added or subtracted by adding or subtracting the numbers inside them."),
            (_t(k - s * j, f"i√{r}"), f"That {'subtracts' if plus else 'adds'} the second root."),
            (_t(-out, f"√{r}"), "i is a factor of the result. It does not turn into a minus sign."),
            (_t(k * k + s * j * j, f"i√{r}"), f"√{k * k} is {k}, not {k * k}. Only the root of the square factor comes out in front.")],
            f"√(−{big}) = i√{big} = {k}i√{r}, and √(−{small}) = i√{small}{f' = {j}i√{r}' if j > 1 else ''}. Their {'sum' if plus else 'difference'} is {val}.", sub=sub_, tags=["complex", "radicals"], est=95, qtype="multi_step_math")
    m, n = rng.sample([2, 3, 5, 6, 7, 8, 10, 12, 15, 18, 20, 24, 27, 28, 32, 45, 50], 2)      # none is a square
    square = m * n
    root = math.isqrt(square)
    _need(root * root == square)
    return _nums(rng, f"For i = √(−1), what is the value of √(−{m}) · √(−{n})?", -root, [
        (root, f"√(−{m}) · √(−{n}) is i√{m} · i√{n}, and i · i is −1. The rule √a · √b = √(ab) does not hold for two negative numbers."),
        (-square, f"The product of the roots is −√{_n(square)}, not −{_n(square)}."),
        (square, f"Take the root of {m} · {n}, and count the factor i · i = −1."),
        (-(m + n), "The numbers inside the roots are multiplied, not added."),
        (F(-square, 2), f"The square root of {_n(square)} is not half of {_n(square)}.")],
        f"√(−{m}) = i√{m} and √(−{n}) = i√{n}. Their product is i² · √{square} = −1 · {root} = −{root}.", sub=sub_, tags=["complex", "radicals"], est=90, qtype="multi_step_math", signed=True)


@retrying
def cx_multiply(rng, d):
    """Multiply complex numbers: by ki (easy), two binomials (medium), a square or p + q (hard)."""
    tags, sub_ = ["complex", "multiply"], "arithmetic"
    a, b, c, e = (_nz(rng, -7, 7) for _ in range(4))
    if d == "easy":
        k = _nz(rng, -6, 6, 1, -1)
        _need(abs(a) != abs(b))
        inner = _t(b, "i") if b > 0 else f"({_t(b, 'i')})"
        return _texts(rng, f"What is the product {_t(k, 'i')}({_cx(a, b)}), {_I}?", _cx(-k * b, k * a), [
            (_cx(k * b, k * a), f"{_t(k, 'i')} · {inner} is {_t(k * b, 'i²')}, and i² is −1. The sign of the real part is reversed."),
            (_cx(k * a, k * b), f"That is {_m(k)} times the number, not {_t(k, 'i')} times it."),
            (_cx(-k * b, a), f"{_t(k, 'i')} multiplies both terms, so {_m(a)} becomes {_t(k * a, 'i')}."),
            (_cx(-k * b, -k * a), "The sign of the imaginary part is reversed."),
            (_cx(0, k * a + k * b), f"{_t(k, 'i')} · {inner} contains i², which is −1, so it is a real number.")],
            f"Multiply both terms: {_t(k, 'i')} · {_br(a)} = {_t(k * a, 'i')}, and {_t(k, 'i')} · {inner} = {_t(k * b, 'i²')} = {_m(-k * b)}, because i² = −1. The product is {_cx(-k * b, k * a)}.", sub=sub_, tags=tags, est=70)
    re, im = a * c - b * e, a * e + b * c
    four = _joined(_m(a * c), _t(a * e, "i"), _t(b * c, "i"), _t(b * e, "i²"))
    if d == "medium":
        _need(re, im, (a, b) != (c, e))
        return _texts(rng, f"What is the product ({_cx(a, b)})({_cx(c, e)}), {_I}?", _cx(re, im), [
            (_cx(a * c + b * e, im), f"The last term is {_t(b * e, 'i²')}, and i² is −1, so it is {_m(-b * e)}, not {_m(b * e)}."),
            (_cx(a * c, b * e), "That multiplies only the real parts and only the imaginary parts. Each term multiplies both terms of the other number."),
            (_cx(re, a * e - b * c), f"The two middle terms, {_t(a * e, 'i')} and {_t(b * c, 'i')}, are added, not subtracted."),
            (_cx(a * c, im), f"That leaves out the last term, {_t(b * e, 'i²')} = {_m(-b * e)}."),
            (_cx(re, -im), "The sign of the imaginary part is reversed."),
            (_cx(re + im, 0), "A real part and an imaginary part cannot be put together into one number.")],
            f"Multiply each term by each: {four}. Since i² = −1, the last term is {_m(-b * e)}. The product is {_cx(re, im)}.", sub=sub_, tags=tags, est=85)
    if rng.random() < 0.6:
        re, im = a * a - b * b, 2 * a * b
        _need(re)
        return _texts(rng, f"What is ({_cx(a, b)})², {_I}?", _cx(re, im), [
            (_cx(a * a + b * b, im), f"The last term is {_t(b * b, 'i²')}, which is −{b * b}, not {b * b}."),
            (_cx(re, 0), f"The square has a middle term, 2 · {_br(a)} · {_t(b, 'i') if b > 0 else '(' + _t(b, 'i') + ')'} = {_t(im, 'i')}."),
            (_cx(a * a, b * b), "That squares the two parts separately. Multiply the whole number by itself."),
            (_cx(re, a * b), f"The middle term {_t(a * b, 'i')} occurs twice."),
            (_cx(a * a + b * b, 0), "That is the number times its conjugate, not times itself."),
            (_cx(re, -im), "The sign of the imaginary part is reversed.")],
            f"Multiply the number by itself: {_joined(_m(a * a), _t(2 * a * b, 'i'), _t(b * b, 'i²'))}. Since i² = −1, this is {_joined(_m(a * a), _m(-b * b), _t(im, 'i'))} = {_cx(re, im)}.", sub=sub_, tags=tags, est=95, qtype="multi_step_math")
    _need(re, im)
    k = rng.choice([1, -1])
    return _nums(rng, f"The product ({_cx(a, b)})({_cx(c, e)}), {_I}, is written in the form p + qi, where p and q are real numbers. What is the value of p {'+' if k > 0 else '−'} q?", re + k * im, [
        (re - k * im, f"That is p {'−' if k > 0 else '+'} q."),
        (a * c + b * e + k * im, f"i² is −1, so the term {_t(b * e, 'i²')} is {_m(-b * e)}, not {_m(b * e)}."),
        (re, "That is p alone."), (im, "That is q alone."),
        (a * c + k * b * e, "Each term of the first number multiplies both terms of the second.")],
        f"Multiply each term by each: {four} = {_cx(re, im)}, because i² = −1. So p = {_m(re)}, q = {_m(im)}, and p {'+' if k > 0 else '−'} q = {_m(re + k * im)}.", sub=sub_, tags=tags, est=100, qtype="multi_step_math", signed=True)


@retrying
def cx_conjugate_modulus(rng, d):
    """Conjugates (easy), the modulus (medium), division (hard)."""
    sub_ = "conjugate_modulus"
    if d == "easy":
        a, b = _nz(rng, -9, 9), _nz(rng, -9, 9)
        _need(abs(a) != abs(b))
        if rng.random() < 0.5:
            return _texts(rng, f"What is the complex conjugate of {_cx(a, b)}, {_I}?", _cx(a, -b), [
                (_cx(-a, b), "Only the imaginary part changes its sign, not the real part."),
                (_cx(-a, -b), "Only the imaginary part changes its sign. That is the opposite of the number."),
                (_cx(b, a), "The real and the imaginary part do not change places."),
                (_cx(-b, a), "The real and the imaginary part do not change places. That is i times the number.")],
                f"The conjugate has the same real part and the opposite imaginary part. The conjugate of {_cx(a, b)} is {_cx(a, -b)}.", sub=sub_, tags=["complex", "conjugate"], est=50)
        plus = rng.random() < 0.6
        right = _cx(2 * a, 0) if plus else _cx(0, 2 * b)
        parts = _joined(_m(a), _m(a)) if plus else f"{_t(b, 'i')} − {'(' + _t(-b, 'i') + ')' if b > 0 else _t(-b, 'i')}"
        return _texts(rng, f"If z = {_cx(a, b)}, {_I}, what is the result when the complex conjugate of z is {'added to' if plus else 'subtracted from'} z?", right, [
            (_cx(0, 2 * b) if plus else _cx(2 * a, 0), f"That is z {'minus' if plus else 'plus'} its conjugate."),
            (_cx(2 * a, 2 * b), "That is z added to itself. The conjugate has the opposite imaginary part."),
            (_cx(a, 0) if plus else _cx(0, b), f"The {'real' if plus else 'imaginary'} part counts twice, once from each number."),
            ("0", f"The {'imaginary' if plus else 'real'} parts cancel, but the {'real' if plus else 'imaginary'} parts do not."),
            (_cx(a * a + b * b, 0), "That is z multiplied by its conjugate.")],
            f"The conjugate of z is {_cx(a, -b)}. The {'imaginary' if plus else 'real'} parts cancel, and the {'real' if plus else 'imaginary'} parts give {parts} = {right}.", sub=sub_, tags=["complex", "conjugate"], est=65)
    if d == "medium":
        p, q, r = _pyth_triple(rng, 41)
        a, b = rng.choice([(p, q), (q, p), (-p, q), (p, -q), (-q, p), (-p, -q)])
        prompt = rng.choice([f"What is the modulus, or absolute value, of the complex number {_cx(a, b)}, {_I}?", f"In the complex plane, how far from 0 is the point that represents {_cx(a, b)}, {_I}?"])
        return _nums(rng, prompt, r, [
            (abs(a) + abs(b), "The parts themselves are not added. Add their squares and take the square root."),
            (r * r, "That is the sum of the squares. Take its square root."),
            (abs(abs(a) - abs(b)), "The squares of the two parts are added, and then the square root is taken. The parts are not subtracted."),
            (max(abs(a), abs(b)), "Both parts count, not only the larger one."),
            (abs(a * a - b * b), "The square of the modulus is the sum of the squares, not their difference.")],
            f"The modulus of a + bi is √(a² + b²). Here it is √({_sq(a)} + {_sq(b)}) = √{_n(r * r)} = {r}.", sub=sub_, tags=["complex", "modulus"], est=75, verify=f"|{a}+{b}i|={r}")
    c, e = rng.choice([(1, 1), (1, -1), (2, 1), (1, 2), (2, -1), (3, 1), (1, 3), (1, -3), (3, -1), (2, 3), (3, -2), (1, -2), (3, 4), (4, -3), (-1, 2), (-2, 1)])
    den = c * c + e * e
    p, q = _nz(rng, -6, 6), _nz(rng, -6, 6)
    a, b = (p * c - q * e, p * e + q * c) if rng.random() < 0.6 else (p, q)      # a whole quotient, or one over den
    top_re, top_im = a * c + b * e, b * c - a * e
    _need(a, b, top_re, top_im, abs(a) <= 40, abs(b) <= 40, F(a, c) != F(top_re, den))
    def show(x, y):                                  # x/den + (y/den)i
        g = math.gcd(den, x, y)
        return _cx(x // g, y // g) if g == den else f"({_cx(x // g, y // g)})/{den // g}"
    right = show(top_re, top_im)
    apart = _cx(a // c, b // e) if a % c == 0 and b % e == 0 else None
    return _texts(rng, f"Which of the following is equal to ({_cx(a, b)})/({_cx(c, e)}), {_I}?", right, [
        (show(a * c - b * e, a * e + b * c), f"That multiplies the top by {_cx(c, e)}. Multiply top and bottom by the conjugate, {_cx(c, -e)}."),
        (apart, "The real and the imaginary parts cannot be divided separately."),
        (_cx(top_re, top_im), f"The bottom becomes {_sq(c)} + {_sq(e)} = {den}. Divide by it."),
        (show(top_re, -top_im), "The sign of the imaginary part is reversed."),
        (show(-top_re, top_im), "The sign of the real part is reversed.")],
        f"Multiply top and bottom by the conjugate of the bottom, {_cx(c, -e)}. The top becomes ({_cx(a, b)})({_cx(c, -e)}) = {_cx(top_re, top_im)}, and the bottom becomes {_sq(c)} + {_sq(e)} = {den}. The quotient is {right}.",
        sub=sub_, tags=["complex", "divide"], est=110, qtype="multi_step_math")


@retrying
def cx_conj_product(rng, d):
    """A number times its conjugate (easy), one part of a product (medium), z·z̄ with |z| or z + z̄ (hard)."""
    tags, sub_ = ["complex", "conjugate"], "conjugate_modulus"
    a, b = _nz(rng, -9, 9), _nz(rng, -9, 9)
    last = f"−{b * b}i²" if abs(b) > 1 else "−i²"
    if d == "easy":
        _need(abs(a) != abs(b))
        val = a * a + b * b
        return _nums(rng, f"What is the product ({_cx(a, b)})({_cx(a, -b)}), {_I}?", val, [
            (a * a - b * b, f"The last term is {last}, and i² is −1, so {b * b} is added."),
            (b * b - a * a, f"Both squares are added: {_sq(a)} is {a * a}, and {last} is {b * b}."),
            (-val, f"{_sq(a)} is positive, and so is {last}."),
            (a * a, f"That leaves out the last term, {last} = {b * b}."),
            (2 * a, "That is the sum of the two numbers, not their product."),
            ((abs(a) + abs(b)) ** 2, "The two middle terms cancel, because they have opposite signs.")],
            f"Multiply each term by each. The middle terms, {_t(-a * b, 'i')} and {_t(a * b, 'i')}, cancel. What is left is {a * a} {last.replace('−', '− ', 1)} = {a * a} + {b * b} = {val}.", sub=sub_, tags=tags, est=70, signed=True, verify=f"a={a},b={b},val={val}")
    if d == "medium":
        c, e = _nz(rng, -7, 7), _nz(rng, -7, 7)
        real = rng.random() < 0.5
        re, im = a * c - b * e, a * e + b * c
        _need(re, im, re != im)
        val, other = (re, im) if real else (im, re)
        wrong = ([(a * c + b * e, f"The last term is {_t(b * e, 'i²')}, and i² is −1, so it is {_m(-b * e)}."), (a * c, f"That leaves out the last term, {_t(b * e, 'i²')} = {_m(-b * e)}."), (-b * e, f"That leaves out the first term, {_br(a)} · {_br(c)} = {_m(a * c)}.")]
                 if real else
                 [(a * e - b * c, f"The two terms with i, {_t(a * e, 'i')} and {_t(b * c, 'i')}, are added."), (a * e, f"That leaves out the other term with i, {_t(b * c, 'i')}."), (b * c, f"That leaves out the other term with i, {_t(a * e, 'i')}."), (b * e, "Each imaginary part is multiplied by the real part of the other number, not by the other imaginary part.")])
        return _nums(rng, f"The product ({_cx(a, b)})({_cx(c, e)}), {_I}, is written in the form p + qi, where p and q are real numbers. What is the value of {'p' if real else 'q'}?", val, [
            (other, f"That is {'q, the number that multiplies i' if real else 'p, the real part'}."), *wrong, (-val, "The sign is reversed.")],
            f"Multiply each term by each: {_joined(_m(a * c), _t(a * e, 'i'), _t(b * c, 'i'), _t(b * e, 'i²'))}. Since i² = −1, this is {_cx(re, im)}, so {'p' if real else 'q'} = {_m(val)}.", sub=sub_, tags=tags, est=90, signed=True, verify=f"a={a},b={b},val={val}")
    n = a * a + b * b
    squares = f"z·z̄ = {a * a} + {b * b} = {n}"
    form = rng.choice(["+", "−", "||"])
    if form == "||":
        asked, val = "z·z̄ + |z|²", 2 * n
        why = f"{squares}, and |z|² is the same number, {n}. The sum is {val}."
        wrong = [(n, "Both terms are equal to this number. Add them."), (0, "The two terms are added, not subtracted."), (2 * (a * a - b * b), f"In z·z̄ the last term is {last}, and i² is −1, so {b * b} is added."), (n * n if n < 100 else None, "Add the two terms; do not multiply them."), (n + (abs(a) + abs(b)) ** 2, "|z|² is the sum of the squares of the two parts, not the square of their sum.")]
    else:
        s = 1 if form == "+" else -1
        asked, val = f"z·z̄ {form} (z + z̄)", n + s * 2 * a
        why = f"{squares}. In z + z̄ the imaginary parts cancel, which leaves {_joined(_m(a), _m(a))} = {_m(2 * a)}. So the value is {n} {form} {_br(2 * a)} = {_m(val)}."
        wrong = [(n, f"This is z·z̄ alone. Include z + z̄, which is {_m(2 * a)}."), (n - s * 2 * a, f"z + z̄ is {_m(2 * a)}, and it is {'added' if s > 0 else 'subtracted'}."), (n + s * a, "z + z̄ is twice the real part."),
                 (a * a - b * b + s * 2 * a, f"In z·z̄ the last term is {last}, and i² is −1, so {b * b} is added."), (n + s * 2 * b, "The imaginary parts of z and z̄ cancel; the real parts add.")]
    return _nums(rng, f"If z = {_cx(a, b)}, what is the value of {asked}, where i = √(−1) and z̄ is the complex conjugate of z?", val, wrong, why, sub=sub_, tags=tags, est=95, qtype="multi_step_math", signed=True, verify=f"a={a},b={b},val={val}")


@retrying
def cx_quadratic(rng, d):
    """Complex solutions of quadratic equations."""
    tags, sub_ = ["complex", "quadratic"], "arithmetic"
    if d == "easy":
        s, m = rng.randint(2, 20), rng.choice([1, 1, 1, 2, 3])
        k = s * s
        _need(m == 1 or s <= 9)
        whole = rng.random() < 0.5
        lead = f"{_t(m, 'x²')} + {m * k} = 0" if whole else f"{_t(m, 'x²')} = −{m * k}"
        return _texts(rng, f"For i = √(−1), what are the solutions to the equation {lead}?", f"x = ±{s}i", [
            (f"x = ±{s}", f"The square of {s} and of −{s} is {k}, not −{k}."),
            (f"x = ±{k}i", f"Take the square root of {k}."),
            (f"x = {s}i", f"−{s}i is a solution too: (−{s}i)² = {k}i² = −{k}."),
            (f"x = ±{m * k}i" if m > 1 else None, f"Divide by {m}, and then take the square root."),
            (f"x = ±i√{s}" if math.isqrt(s) ** 2 != s else None, f"The square of i√{s} is −{s}, not −{k}.")],
            (f"The equation gives x² = −{k}. " if m > 1 or whole else "") + f"The square roots of −{k} are √{k} · i and its opposite, so x = ±{s}i. As a check, ({s}i)² = {k}i² = −{k}.", sub=sub_, tags=tags, est=60)
    if d == "medium":
        k, r = rng.randint(2, 9), rng.choice([2, 3, 5, 6, 7, 10, 11, 13])
        n = k * k * r
        _need(k != r)
        return _texts(rng, rng.choice([f"For i = √(−1), what are the solutions to the equation x² + {n} = 0?", f"For i = √(−1), what are the solutions to the equation x² = −{n}?"]), f"x = ±{k}i√{r}", [
            (f"x = ±{k}√{r}", f"The squares of these numbers are {n}, not −{n}: the factor i is missing."),
            (f"x = ±{k * k}i√{r}", f"{k * k} comes out of the root as {k}."),
            (f"x = ±{r}i√{k}" if k not in (4, 9) else None, f"{n} is {k}² · {r}. The {k} comes out of the root, and the {r} stays inside."),
            (f"x = ±{n}i", f"Take the square root of {n}."),
            (f"x = {k}i√{r}", f"The opposite, −{k}i√{r}, is a solution too.")],
            f"x² = −{n}, so x = ±i√{n}. Since {n} = {k * k} · {r}, √{n} = {k}√{r}, and x = ±{k}i√{r}.", sub=sub_, tags=tags, est=80)
    p, q = _nz(rng, -6, 6), rng.randint(1, 7)
    b, c = -2 * p, p * p + q * q
    pair = lambda re, im: f"x = {_m(re)} ± {im}"
    qi = "i" if q == 1 else f"{q}i"
    return _texts(rng, f"For i = √(−1), what are the solutions to the equation {_poly_str([1, b, c])} = 0?", pair(p, qi), [
        (pair(-p, qi), f"The real part is half of {_m(b)} with its sign changed: {_m(p)}."),
        (pair(p, q), f"The number under the root is negative, −{4 * q * q}, so the solutions contain i."),
        (pair(p, f"{2 * q}i"), f"√(−{4 * q * q}) = {2 * q}i also has to be divided by 2."),
        (pair(2 * p, qi), f"The real part has to be divided by 2 as well."),
        (pair(p, f"{q * q}i") if q > 1 else None, f"The square of x {_pm(-p)} is −{q * q}, so take the square root of {q * q}.")],
        f"Complete the square: (x {_pm(-p)})² = {p * p} − {c} = −{q * q}. So x {_pm(-p)} = ±{qi}, and {pair(p, qi)}.", sub=sub_, tags=tags, est=105, qtype="multi_step_math")


# --------------------------------------------------------------------------- #
# Topics of ACT's own list that no other module asks. They are dealt to the ACT only
# (topics_act.py), not through FAMILIES.
# --------------------------------------------------------------------------- #
def _square_free(n):
    return all(n % (k * k) for k in range(2, math.isqrt(n) + 1))


@retrying
def rn_irrational(rng, d):
    """Rational and irrational numbers: tell them apart (easy), find one between two integers (medium), what
    sums and products can be (hard)."""
    tags, sub_ = ["number", "irrational"], "rational_irrational"
    root = lambda n: f"√{n}"
    if d == "easy":
        k, j = rng.randint(4, 13), rng.randint(2, 9)
        _need(k != j)
        p, q = rng.choice([(1, 3), (2, 3), (5, 6), (7, 9), (4, 11), (22, 7), (13, 7), (8, 3), (17, 9)])
        n = rng.choice([v for v in range(5, 120) if math.isqrt(v) ** 2 != v])
        whole = lambda t: f"{t} is {{v}}, which can be written as a fraction of two integers."
        a, b = rng.choice([(4, 9), (9, 16), (1, 25), (25, 36), (16, 49), (9, 64), (4, 81)])
        rational = [(root(k * k), whole(root(k * k)).format(v=k)), (f"{p}/{q}", "That is a fraction of two integers, so it is rational, although its decimal never ends."),
                    (f"√({a}/{b})", whole(f"√({a}/{b})").format(v=f"{math.isqrt(a)}/{math.isqrt(b)}")), (f"−{j}.{rng.randint(1, 9)}", "A decimal that ends can be written as a fraction of two integers."),
                    (f"0.{j}{j}{j}…", f"A decimal that repeats can be written as a fraction. This one is {F(j, 9)}."), (f"∛{j ** 3}", whole(f"∛{j ** 3}").format(v=j)), (f"−{root(j * j)}", whole(f"−{root(j * j)}").format(v=f"−{j}"))]
        irrational = [(root(n), n), (f"√{n}/{j}", n), (f"{j} + √{n}", n), ("π", 0), (f"{j}π", 0), (f"−√{n}", n)]
        if rng.random() < 0.6:
            text, m_ = rng.choice(irrational)
            why = (f"{m_} is not the square of a whole number or of a fraction, so √{m_} is irrational" + ("." if text in (root(m_), f"−√{m_}") else f", and so is {text}.")) if m_ else "π cannot be written as a fraction of two integers" + ("." if text == "π" else f", and {j} times π cannot either.")
            return _texts(rng, "Which of the following numbers is irrational?", text, rng.sample(rational, 5), why + " The other three numbers can all be written as fractions of two integers.", sub=sub_, tags=tags, est=55)
        text, why = rng.choice(rational)
        return _texts(rng, "Which of the following numbers is rational?", text, [(t, (f"{v} is not the square of a whole number or of a fraction, so √{v} is irrational" + ("." if t in (root(v), f"−√{v}") else f", and so is {t}.")) if v else "π is irrational, and so is every product of π and a whole number other than 0.") for t, v in irrational if t != "π"],
                      why.replace("That is", f"{text} is") if why.startswith("That is") else why.replace("This one is", f"{text} is"), sub=sub_, tags=tags, est=60)
    if d == "medium":
        k = rng.randint(3, 12)
        inside = [v for v in range(k * k + 1, (k + 1) ** 2)]
        n = rng.choice(inside)
        low, high = rng.choice([v for v in range(k * k - 2 * k, k * k)]), rng.choice([v for v in range((k + 1) ** 2 + 1, (k + 1) ** 2 + 2 * k + 4)])
        _need(low > 3, math.isqrt(low) ** 2 != low, math.isqrt(high) ** 2 != high)
        side = lambda v: f"{v} is {'less than' if v < k * k else 'greater than'} {k * k if v < k * k else (k + 1) ** 2}, so √{v} is {'less than ' + str(k) if v < k * k else 'greater than ' + str(k + 1)}."
        frac = rng.choice([F(1, 3), F(2, 3), F(1, 7), F(5, 9)])
        return _texts(rng, f"Which of the following is an irrational number between {k} and {k + 1}?", root(n), [
            (root(low), side(low)), (root(high), side(high)), (f"{k}.{rng.randint(1, 9)}", f"That number lies between {k} and {k + 1}, but a decimal that ends is rational."),
            (f"{k * frac.denominator + frac.numerator}/{frac.denominator}", f"That number lies between {k} and {k + 1}, but a fraction of two integers is rational."),
            (f"√{4 * k * k + 4 * k + 1}/2" if k <= 9 else None, f"√{4 * k * k + 4 * k + 1} is {2 * k + 1}, so this is {2 * k + 1}/2, a rational number.")],
            f"{k} = √{k * k} and {k + 1} = √{(k + 1) ** 2}. {n} lies between {k * k} and {(k + 1) ** 2}, so √{n} lies between {k} and {k + 1}. {n} is not a square, so √{n} is irrational.", sub=sub_, tags=tags, est=75)
    if rng.random() < 0.4:
        s = rng.choice([2, 3, 5, 6, 7, 10])
        k, j = rng.randint(1, 4), rng.randint(2, 6)
        a, n = s * k * k, s * j * j
        _need(a != n, a > 1, n <= 200)
        near = [v for v in range(2, n + 30) if v != n and math.isqrt(a * v) ** 2 != a * v]
        trap = [v for v in (a + 1, 2 * n, n + a, j * j, n - 1, n + 1, 2 * a, k * k * 4) if v in near and v > 1]
        _need(len(set(trap)) >= 3)
        return _nums(rng, f"For which of the following values of n is √{a} · √n a rational number?", n, [(v, f"√{a} · √{v} = √{a * v}, and {a * v} is not a square.") for v in dict.fromkeys(trap)],
                     f"√{a} · √{n} = √{_n(a * n)} = {math.isqrt(a * n)}, a whole number. The product is rational only when {a} · n is a square.", sub=sub_, tags=tags, est=90, qtype="multi_step_math")
    always = [("r + s", "Subtracting r from it"), ("rs", "Dividing it by r"), ("s − r", "Adding r to it"), ("s/r", "Multiplying it by r"), ("r/s", "Dividing r by it")]      # how s comes back
    never = [("s + t", "With s = √2 and t = −√2 this is 0."), ("st", "With s = √2 and t = √8 this is √16 = 4."), ("s²", "With s = √3 this is 3."), ("s/t", "With s = √8 and t = √2 this is √4 = 2."), ("s² + t²", "With s = √2 and t = √3 this is 5."), ("s − t", "With s = 1 + √2 and t = √2 this is 1."), ("r²", "The square of a rational number is always rational.")]
    must = rng.random() < 0.5
    pool, other = (always, never) if must else (never[:-1], always)
    right = rng.choice(pool)
    lead = "The number r is rational and not 0, and the numbers s and t are irrational. Which of the following "
    if must:
        return _texts(rng, lead + "must be irrational?", right[0], [(t, f"That can be rational. {why}" if t != "r²" else why) for t, why in never],
                      f"{right[1]} gives s back. If {right[0]} were rational, that would make s rational, because sums, differences, products, and quotients of rational numbers are rational. But s is irrational, so {right[0]} must be irrational.", sub=sub_, tags=tags, est=90, qtype="multi_step_math")
    return _texts(rng, lead + "could be a rational number?", right[0], [(t, f"{back} gives s back, so if {t} were rational, s would be rational too. It is always irrational.") for t, back in always],
                  f"One example is enough. {right[1]} In each of the other three, one irrational number is combined with one rational number other than 0, and the result is always irrational.", sub=sub_, tags=tags, est=90, qtype="multi_step_math")


_CONGRUENT = {"SSS": "side-side-side", "SAS": "side-angle-side", "ASA": "angle-side-angle", "AAS": "angle-angle-side"}


@retrying
def ge_congruent(rng, d):
    """Congruent triangles: the reason (easy), what is enough (medium), corresponding parts with an unknown (hard)."""
    tags, sub_ = ["geometry", "congruence"], "proof_reasoning"
    names = rng.choice([("ABC", "DEF"), ("PQR", "XYZ"), ("JKL", "MNO"), ("GHK", "RST")])
    one, two = names
    mate = dict(zip(one, two))
    a, b, c = rng.sample(one, 3)
    side = lambda p, q, f=lambda v: v: "".join(sorted((p, q), key=one.index)) + " = " + "".join(mate[v] for v in sorted((p, q), key=one.index))
    ang = lambda p: f"angle {p} = angle {mate[p]}"
    if d == "easy":
        rule = rng.choice(list(_CONGRUENT))
        facts = {"SSS": [side(a, b), side(b, c), side(a, c)], "SAS": [side(a, b), ang(b), side(b, c)], "ASA": [ang(a), side(a, b), ang(b)], "AAS": [ang(a), ang(b), side(b, c)]}[rule]
        rng.shuffle(facts)
        count = {"SSS": "three pairs of equal sides", "SAS": "two pairs of equal sides and the pair of equal angles between them", "ASA": "two pairs of equal angles and the pair of equal sides between them", "AAS": "two pairs of equal angles and a pair of equal sides that is not between them"}
        option = lambda r: f"{_CONGRUENT[r].capitalize()} ({r})"
        return _texts(rng, f"In triangles {one} and {two}, {facts[0]}, {facts[1]}, and {facts[2]}. Which rule shows directly from these facts that the two triangles are congruent?", option(rule),
                      [(option(r), f"That rule needs {count[r]}. The facts give {count[rule]}.") for r in _CONGRUENT if r != rule],
                      f"The facts give {count[rule]}. That is the {_CONGRUENT[rule]} rule.", sub=sub_, tags=tags, est=60)
    if d == "medium":
        lead = f"In triangles {one} and {two}, {side(a, b)} and {ang(a)}."
        enough = [(side(a, c), "Then two pairs of sides and the angles between them are equal (SAS)."), (ang(b), "Then two pairs of angles and the sides between them are equal (ASA)."), (ang(c), "Then two pairs of angles and one pair of sides are equal (AAS).")]
        swap = lambda p, q, r, s: "".join(sorted((p, q), key=one.index)) + " = " + "".join(sorted((mate[r], mate[s]), key=two.index))
        ssa = side(b, c)
        if rng.random() < 0.5:
            return _texts(rng, f"{lead} Which of the following additional facts is NOT enough to prove that the triangles are congruent?", ssa, [(t, "This is enough. " + w) for t, w in enough],
                          f"With {ssa}, two pairs of sides are equal, but the equal angles are not between them. Two triangles of different shapes can have these three parts, so the fact is not enough.", sub=sub_, tags=tags, est=90)
        right, why = rng.choice(enough)
        return _texts(rng, f"{lead} Which of the following additional facts is enough to prove that the triangles are congruent?", right, [
            (ssa, "Then the equal angles are not between the two pairs of equal sides. Two triangles of different shapes can have these parts."),
            (swap(a, c, b, c), "These two sides are not in matching places, so the fact does not fit any of the rules."),
            (f"angle {b} = angle {mate[c]}", "These two angles are not in matching places, so the fact does not fit any of the rules."),
            (swap(b, c, a, c), "These two sides are not in matching places, so the fact does not fit any of the rules.")],
            f"{why} So the triangles are congruent.", sub=sub_, tags=tags, est=90)
    sides = rng.choice([(9, 10, 11), (8, 11, 13), (12, 14, 17), (7, 9, 12), (10, 13, 15), (11, 15, 18), (13, 14, 20), (16, 18, 21)])
    x = rng.randint(3, 9)
    order = [(0, 1), (1, 2), (0, 2)]
    rng.shuffle(order)
    length = dict(zip(order, sides))
    k, j = rng.randint(1, 3), rng.randint(1, 3)
    label = lambda tri, pq: "".join(tri[i] for i in pq)
    first, second, third = order
    c1 = length[first] - k * x
    c2 = length[second] - j * x
    _need(c1, c2, abs(c1) <= 15, abs(c2) <= 15, (k, c1) != (j, c2))
    e1, e2 = _joined(_t(k, "x"), c1), _joined(_t(j, "x"), c2)
    total = sum(sides)
    given = f"{label(two, first)} = {length[first]}"
    wrong_x = F(length[first] - c2, j)
    return _nums(rng, f"Triangle {one} is congruent to triangle {two}, with the vertices named in matching order. The side lengths are {label(one, first)} = {e1}, {label(one, second)} = {e2}, {given}, and {label(two, third)} = {length[third]}. What is the perimeter of triangle {one}?", total, [
        (length[first] + length[second], f"That leaves out {label(one, third)}, which is equal to {label(two, third)}."), (x, "That is the value of x."), (length[second], f"That is {label(one, second)} alone."),
        (k * wrong_x + c1 + length[first] + length[third] if wrong_x > 0 and k * wrong_x + c1 > 0 else None, f"{label(one, second)} and {label(two, first)} are not matching sides. {label(two, first)} matches {label(one, first)}."), (2 * total, "That is the perimeter of both triangles together."),
        (length[first] + length[second] + 2 * length[third], f"{label(one, third)} and {label(two, third)} are the same length, but only one of them belongs to this triangle."), (total - length[first] + x if total - length[first] + x != total else None, f"The side {label(one, first)} is {e1}, not x.")],
        f"Matching sides are equal, so {e1} = {length[first]} and x = {x}. Then {label(one, second)} = {_joined(f'{j} · {x}' if j > 1 else str(x), c2)} = {length[second]}, and {label(one, third)} = {label(two, third)} = {length[third]}. The perimeter is {length[first]} + {length[second]} + {length[third]} = {total}.", sub=sub_, tags=tags, est=115, qtype="multi_step_math")


# statement, its counterexample, and things that are not counterexamples (note)
_COUNTER = [
    ("Every quadrilateral with four equal sides is a square.", "A rhombus with angles of 60°, 120°, 60°, and 120°", [("A rectangle with sides of 3, 5, 3, and 5", "Its four sides are not equal, so the statement says nothing about it."), ("A square with sides of length 4", "It is a square, so it agrees with the statement."), ("A trapezoid with sides of 4, 4, 4, and 8", "Its four sides are not equal, so the statement says nothing about it."), ("An equilateral triangle with sides of length 4", "It is not a quadrilateral, so the statement says nothing about it.")],
     "It has four equal sides, because it is a rhombus, but its angles are not right angles, so it is not a square."),
    ("If two rectangles have the same area, then they are congruent.", "A 2-by-6 rectangle and a 3-by-4 rectangle", [("A 2-by-5 rectangle and a 5-by-2 rectangle", "Their areas are equal, but they are congruent too, so they agree with the statement."), ("A 2-by-6 rectangle and a 2-by-7 rectangle", "Their areas, 12 and 14, are different, so the statement says nothing about them."), ("A 3-by-5 rectangle and a 4-by-4 square", "Their areas, 15 and 16, are different, so the statement says nothing about them."), ("Two 3-by-4 rectangles", "They have the same area and are congruent, so they agree with the statement.")],
     "Both have an area of 12, but one cannot be placed exactly on the other."),
    ("If two triangles have three pairs of equal angles, then they are congruent.", "Equilateral triangles with sides of 3 and 5", [("Two equilateral triangles with sides of 5", "They are congruent, so they agree with the statement."), ("A right triangle and an equilateral triangle", "Their angles are not equal in pairs, so the statement says nothing about them."), ("Triangles with sides of 3, 4, 5 and 5, 12, 13", "Their acute angles are different, so the statement says nothing about them."), ("Two triangles with sides of 3, 4, and 5", "They are congruent, so they agree with the statement.")],
     "All six angles measure 60°, so there are three pairs of equal angles, but the triangles have different sizes."),
    ("If the diagonals of a quadrilateral are equal in length, then it is a rectangle.", "An isosceles trapezoid with one pair of parallel sides", [("A square with diagonals of length 6", "A square is a rectangle, so it agrees with the statement."), ("A rhombus with diagonals of lengths 6 and 8", "Its diagonals are not equal, so the statement says nothing about it."), ("A 3-by-4 rectangle, with diagonals of length 5", "It is a rectangle, so it agrees with the statement."), ("A parallelogram with diagonals of lengths 5 and 9", "Its diagonals are not equal, so the statement says nothing about it.")],
     "The diagonals of an isosceles trapezoid are equal in length, but it is not a rectangle, because it has only one pair of parallel sides."),
    ("If an integer is divisible by 2 and by 4, then it is divisible by 8.", "12", [("16", "16 is divisible by 2, by 4, and by 8, so it agrees with the statement."), ("6", "6 is not divisible by 4, so the statement says nothing about it."), ("24", "24 is divisible by 2, by 4, and by 8, so it agrees with the statement."), ("10", "10 is not divisible by 4, so the statement says nothing about it.")],
     "12 is divisible by 2 and by 4, but 12 ÷ 8 is not a whole number."),
    ("If two angles are supplementary, then one of them is obtuse.", "Two right angles", [("Angles of 100° and 80°", "They are supplementary, and one is obtuse, so they agree with the statement."), ("Angles of 40° and 50°", "They add up to 90°, not 180°, so the statement says nothing about them."), ("Angles of 91° and 89°", "They are supplementary, and one is obtuse, so they agree with the statement."), ("Angles of 60° and 100°", "They add up to 160°, not 180°, so the statement says nothing about them.")],
     "Two angles of 90° add up to 180°, and neither is greater than 90°."),
    ("For every real number x, x² is greater than x.", "x = 1/2", [("x = 2", "Here x² is 4, which is greater than 2, so it agrees with the statement."), ("x = −1", "Here x² is 1, which is greater than −1, so it agrees with the statement."), ("x = −1/2", "Here x² is 1/4, which is greater than −1/2, so it agrees with the statement."), ("x = 3/2", "Here x² is 9/4, which is greater than 3/2, so it agrees with the statement.")],
     "The square of 1/2 is 1/4, which is less than 1/2."),
    ("If two sides of a triangle measure 5 and 8, then the third side is longer than 5.", "A triangle with sides of 4, 5, and 8", [("A triangle with sides of 5, 8, and 10", "Its third side, 10, is longer than 5, so it agrees with the statement."), ("Sides of 2, 5, and 8", "2 + 5 is less than 8, so there is no such triangle."), ("A triangle with sides of 5, 6, and 8", "Its third side, 6, is longer than 5, so it agrees with the statement."), ("A triangle with sides of 4, 5, and 7", "It has no side of 8, so the statement says nothing about it.")],
     "4 + 5 is greater than 8, so this triangle exists, and its third side, 4, is not longer than 5."),
]
# true conditionals: (if, not-if, then, not-then, why the converse fails)
_IF_THEN = [
    ("a quadrilateral is a square", "a quadrilateral is not a square", "it is a rectangle", "it is not a rectangle", "a 3-by-5 rectangle", ("a quadrilateral is a rectangle", "a quadrilateral is not a rectangle", "it is a square", "it is not a square")),
    ("a quadrilateral is a rhombus", "a quadrilateral is not a rhombus", "it is a parallelogram", "it is not a parallelogram", "a 3-by-5 rectangle", ("a quadrilateral is a parallelogram", "a quadrilateral is not a parallelogram", "it is a rhombus", "it is not a rhombus")),
    ("a triangle is equilateral", "a triangle is not equilateral", "it is isosceles", "it is not isosceles", "a triangle with sides of 5, 5, and 8", ("a triangle is isosceles", "a triangle is not isosceles", "it is equilateral", "it is not equilateral")),
    ("two triangles are congruent", "two triangles are not congruent", "they have the same area", "they do not have the same area", "a right triangle with legs of 3 and 4 and one with legs of 2 and 6", ("two triangles have the same area", "two triangles do not have the same area", "they are congruent", "they are not congruent")),
    ("an integer is a multiple of 6", "an integer is not a multiple of 6", "it is even", "it is odd", "the integer 8", ("an integer is even", "an integer is odd", "it is a multiple of 6", "it is not a multiple of 6")),
    ("an integer ends in 0", "an integer does not end in 0", "it is a multiple of 5", "it is not a multiple of 5", "the integer 15", ("an integer is a multiple of 5", "an integer is not a multiple of 5", "it ends in 0", "it does not end in 0")),
    ("a triangle has a right angle", "a triangle has no right angle", "it has no obtuse angle", "it has an obtuse angle", "an equilateral triangle", ("a triangle has no obtuse angle", "a triangle has an obtuse angle", "it has a right angle", "it has no right angle")),
    ("a real number is greater than 3", "a real number is not greater than 3", "its square is greater than 9", "its square is not greater than 9", "the number −4", ("the square of a real number is greater than 9", "the square of a real number is not greater than 9", "the number is greater than 3", "the number is not greater than 3")),
]


@retrying
def ge_reasoning(rng, d):
    """Counterexamples (easy), what follows from a conditional (medium), naming a figure from its coordinates (hard)."""
    tags, sub_ = ["geometry", "reasoning"], "proof_reasoning"
    if d == "easy":
        claim, right, wrong, why = rng.choice(_COUNTER)
        return _texts(rng, f"Consider the statement “{claim}” Which of the following shows that the statement is false?", right, wrong, f"A counterexample meets the condition of the statement but not its conclusion. {why}", sub=sub_, tags=tags, est=70)
    if d == "medium":
        p, not_p, q, not_q, example, turned = rng.choice(_IF_THEN)
        q_first, not_q_first, p_then, not_p_then = turned
        return _texts(rng, f"This statement is true: “If {p}, then {q}.” Which of the following statements must therefore be true?", f"If {not_q_first}, then {not_p_then}.", [
            (f"If {q_first}, then {p_then}.", f"That turns the statement around. It fails for {example}."), (f"If {not_p}, then {not_q}.", f"The statement says nothing about that case. This one fails for {example}."),
            (f"If {p}, then {not_q}.", "That contradicts the statement."), (f"If {not_q_first}, then {p_then}.", "That contradicts the statement: everything that meets its condition meets its conclusion.")],
            f"Whatever meets the condition must meet the conclusion. So if the conclusion is false for something, the condition must be false for it too. A statement cannot simply be turned around: “If {q_first}, then {p_then}” fails for {example}.", sub=sub_, tags=tags, est=85)
    x, y = rng.randint(-5, 3), rng.randint(-5, 3)
    kind = rng.choice(["square", "rectangle", "rhombus", "parallelogram", "trapezoid"])
    u = (_nz(rng, 1, 5), _nz(rng, 1, 5))
    if kind == "square":
        v = (-u[1], u[0])
    elif kind == "rectangle":
        k = rng.choice([2, 3])
        u = (rng.randint(1, 3), rng.randint(1, 3))
        v = (-k * u[1], k * u[0])
    elif kind == "rhombus":
        a, b = rng.sample([1, 2, 3, 4, 5, 6], 2)
        u, v = (a, b), (-a, b)
        if rng.random() < 0.5:
            u, v = (b, a), (b, -a)
    else:
        v = (_nz(rng, -5, 5), _nz(rng, 1, 5))
        dot, cross = u[0] * v[0] + u[1] * v[1], u[0] * v[1] - u[1] * v[0]
        _need(cross > 0, dot, u[0] ** 2 + u[1] ** 2 != v[0] ** 2 + v[1] ** 2)
    A, B = (x, y), (x + u[0], y + u[1])
    D = (x + v[0], y + v[1])
    C = (B[0] + v[0], B[1] + v[1])
    if kind == "trapezoid":
        k = rng.choice([2, 3])
        B = (x + k * u[0], y + k * u[1])
        side = (C[0] - B[0], C[1] - B[1])
        _need(side[0] * v[1] != side[1] * v[0], side[0] ** 2 + side[1] ** 2 != v[0] ** 2 + v[1] ** 2)
    _need(max(abs(t) for q in (A, B, C, D) for t in q) <= 12)
    vec = lambda p, q: (q[0] - p[0], q[1] - p[1])
    size = lambda w: _root(w[0] ** 2 + w[1] ** 2)
    slope = lambda w: "no slope (vertical)" if w[0] == 0 else _m(F(w[1], w[0]))
    names = {"square": "A square", "rectangle": "A rectangle that is not a square", "rhombus": "A rhombus that is not a square", "parallelogram": "A parallelogram that is neither a rectangle nor a rhombus", "trapezoid": "A trapezoid with only one pair of parallel sides"}
    sides = [vec(A, B), vec(B, C), vec(C, D), vec(D, A)]
    fact = f"The sides AB, BC, CD, and DA have slopes {_and(slope(w) for w in sides)}, and their lengths are {_and(size(w) for w in sides)}."
    both = kind != "trapezoid"
    equal = kind in ("square", "rhombus")
    right_angle = kind in ("square", "rectangle")
    note = {"square": "A square has four equal sides and right angles. " + ("Here AB and BC have different lengths." if not equal else "Here AB and BC are not perpendicular."),
            "rectangle": ("AB and BC are not perpendicular: their slopes do not multiply to −1." if not right_angle else "All four sides are equal, so the rectangle is a square.") if both else "Only one pair of opposite sides is parallel.",
            "rhombus": ("AB and BC have different lengths." if not equal else "AB and BC are perpendicular, so the rhombus is a square.") if both else "Only one pair of opposite sides is parallel.",
            "parallelogram": ("AB and BC are perpendicular, so it is a rectangle too." if right_angle else "All four sides are equal, so it is a rhombus too.") if both else "Only one pair of opposite sides is parallel.",
            "trapezoid": "Both pairs of opposite sides are parallel."}
    if kind == "trapezoid":
        note.update({k: f"A {k} has two pairs of parallel sides. Here BC and DA are not parallel." for k in ("square", "rectangle", "rhombus", "parallelogram")})
    end = {"square": "Neighboring sides are perpendicular, and all four sides are equal.", "rectangle": "Neighboring sides are perpendicular, but they have different lengths.", "rhombus": "All four sides are equal, but neighboring sides are not perpendicular.",
           "parallelogram": "Opposite sides are parallel, but neighboring sides are neither perpendicular nor equal.", "trapezoid": "Only AB and CD are parallel."}[kind]
    return _texts(rng, f"In the standard (x, y) coordinate plane, quadrilateral ABCD has vertices A{_pt(*A)}, B{_pt(*B)}, C{_pt(*C)}, and D{_pt(*D)}. Which of the following describes ABCD best?", names[kind], [(names[k], note[k]) for k in names if k != kind],
                  f"{fact} {end}", sub=sub_, tags=tags, est=125, qtype="multi_step_math")


# what is built, the steps, why it works, the fact that must hold
_BUILD = {
    "bisector": ("the perpendicular bisector of segment {A}{B}", "With the compass open to more than half the length of segment {A}{B}, arcs with the same radius are drawn from {A} and from {B}. They cross at two points, {P} and {Q}, one on each side of the segment. Line {P}{Q} is drawn.",
                 "{P} and {Q} are each the same distance from {A} as from {B}.", "Line {P}{Q} crosses segment {A}{B} at its midpoint."),
    "angle": ("the bisector of angle {A}", "An angle has its vertex at {A}. An arc drawn from {A} crosses the two sides of the angle at {P} and {Q}. Then the compass is opened a little wider, and arcs with this new radius drawn from {P} and from {Q} cross at a point {B} inside the angle. Ray {A}{B} is drawn.",
              "Triangles {A}{P}{B} and {A}{Q}{B} have three pairs of equal sides.", "Point {B} is the same distance from both sides of angle {A}."),
    "equilateral": ("an equilateral triangle with side {A}{B}", "With the compass open to exactly the length of segment {A}{B}, one arc is drawn from {A} and one from {B}. They cross at {P}. Segments {A}{P} and {B}{P} are drawn.",
                    "{A}{P} and {B}{P} are radii of arcs whose radius is {A}{B}.", "Angle {A}{P}{B} measures 60°."),
    "perpendicular": ("the line through {A} perpendicular to the given line", "Point {A} is on a line. An arc drawn from {A} crosses the line at {P} and {Q}, on both sides of {A}. Arcs with the same, larger radius drawn from {P} and from {Q} cross at {B}. Line {A}{B} is drawn.",
                      "{A} and {B} are each the same distance from {P} as from {Q}.", "Angle {P}{A}{B} is a right angle."),
}


@retrying
def ge_construct(rng, d):
    """Compass and straightedge: what is built (easy), what must be true (medium), why it works (hard)."""
    tags, sub_ = ["geometry", "construction"], "proof_reasoning"
    letters = dict(zip("ABPQ", rng.choice(["ABPQ", "JKMN", "RSTV", "CDEF", "GHXY"])))
    say = lambda t: t.format(**letters)
    kind = rng.choice(list(_BUILD))
    what, steps, why, fact = map(say, _BUILD[kind])
    lead = f"A student uses a compass and a straightedge. {steps}"
    L = letters
    if d == "easy":
        extra = {"bisector": say("a line parallel to segment {A}{B}"), "angle": say("a ray that makes a right angle with one side of angle {A}"), "equilateral": say("a right triangle with side {A}{B}"), "perpendicular": say("a line through {A} parallel to the given line")}
        others = {k: say(v[0]) for k, v in _BUILD.items() if k != kind and not (kind == "bisector" and k == "perpendicular")}
        notes = {"bisector": say("That line crosses a segment at a right angle in its middle. It is found with equal arcs from the two ends of the segment."), "angle": "That needs an angle to start from: the first arc is drawn from its vertex.", "equilateral": say("For that, the compass is opened to the length of one side, and two arcs are enough."), "perpendicular": "That needs a line and a point on it to start from."}
        wrong = [(t[0].upper() + t[1:], notes[k]) for k, t in others.items()] + [(extra[kind][0].upper() + extra[kind][1:], {"bisector": say("Points {P} and {Q} are on opposite sides of the segment, so line {P}{Q} crosses it."), "angle": "Nothing in the steps depends on a right angle. They work the same way for both sides of the angle.", "equilateral": "The three sides are radii of the same length, so the triangle has three equal angles, not a right angle.", "perpendicular": say("Point {B} is not on the given line, and {A} is, so the new line crosses it.")}[kind])]
        return _texts(rng, f"{lead} What has been constructed?", what[0].upper() + what[1:], wrong, f"{why} That makes the result {what}.", sub=sub_, tags=tags, est=80)
    must = {"bisector": [(say("Segment {A}{P} is equal in length to segment {A}{B}."), "That is true only if the compass was opened to exactly the length of the segment."), (say("Segment {P}{Q} is equal in length to segment {A}{B}."), "The length of {P}{Q} depends on how far the compass was opened.".format(**L)), (say("Triangle {A}{B}{P} is a right triangle."), "Its angle at {P} depends on how far the compass was opened.".format(**L)), (say("Segment {A}{B} crosses segment {P}{Q} at an angle of 60°."), "They are perpendicular.")],
            "angle": [(say("Segment {A}{P} is equal in length to segment {P}{B}."), say("{A}{P} is the first radius, and {P}{B} is the second, which is larger.")), (say("Angle {P}{A}{Q} is a right angle."), "The steps work for an angle of any size."), (say("Triangle {A}{P}{Q} is equilateral."), say("{A}{P} and {A}{Q} are equal, but {P}{Q} depends on the size of the angle.")), (say("Segment {P}{Q} is parallel to ray {A}{B}."), say("Ray {A}{B} crosses segment {P}{Q} at its midpoint."))],
            "equilateral": [(say("Angle {A}{P}{B} is a right angle."), "All three sides are equal, so all three angles are equal, and 180° ÷ 3 is 60°."), (say("Point {P} is the midpoint of segment {A}{B}."), say("{P} is not on the segment at all.")), (say("Segment {A}{P} is longer than segment {A}{B}."), "They are radii of the same length."), (say("Angle {A}{P}{B} measures 45°."), "All three sides are equal, so all three angles are equal, and 180° ÷ 3 is 60°.")],
            "perpendicular": [(say("Segment {A}{P} is equal in length to segment {A}{B}."), say("The length of {A}{B} depends on the radius of the arcs that cross at {B}.")), (say("Triangle {P}{Q}{B} is a right triangle."), say("The right angles are at {A}. The angles of this triangle depend on the two radii that were chosen.")), (say("Triangle {P}{Q}{B} is equilateral."), say("{P}{B} and {Q}{B} are equal, but {P}{Q} depends on the radius of the first arc.")), (say("Angle {P}{B}{Q} is a right angle."), "That angle depends on the two radii that were chosen.")]}[kind]
    if d == "medium":
        return _texts(rng, f"{lead} Which of the following must be true?", fact, must, f"{why} That makes the result {what}. {fact}", sub=sub_, tags=tags, est=100)
    reasons = {k: say(v[2]) for k, v in _BUILD.items()}
    false = {"bisector": [(say("{P}{Q} and {A}{B} have the same length."), "They do not have to be equal, and equal lengths would not prove it."), (say("{A} and {B} are each the same distance from {P} as from {A}."), say("{A} is at distance 0 from itself. Compare the distances from {A} and from {B}."))],
             "angle": [(say("{A}{P} and {P}{B} have the same length."), say("{A}{P} is the first radius, and {P}{B} is the second, which is larger.")), (say("Triangles {A}{P}{B} and {A}{Q}{B} have three pairs of equal angles."), "That is true, but equal angles alone do not show that triangles are congruent, and the angles are what has to be proved.")],
             "equilateral": [(say("{A}{P} and {B}{P} are equal, whatever the radius of the arcs is."), "That shows only that two sides are equal. The third side matters too."), (say("Angles {A} and {B} are the base angles of an isosceles triangle."), "That shows only that two angles are equal.")],
             "perpendicular": [(say("{A}{P} and {A}{B} have the same length."), "They do not have to be equal, and it would not prove the claim."), (say("{A} is on the given line and {B} is not."), "That is true of many lines through the point. It does not show a right angle.")]}[kind]
    drawn = {"bisector": say("Line {P}{Q} was drawn with a straightedge."), "angle": say("Ray {A}{B} was drawn with a straightedge."), "equilateral": say("The three sides were drawn with a straightedge."), "perpendicular": say("Line {A}{B} was drawn with a straightedge.")}[kind]
    long = {"bisector": say("The compass was opened to more than half the length of {A}{B}."), "angle": say("{B} was chosen inside the angle and not on one of its sides."), "equilateral": say("The arcs from {A} and from {B} cross above the segment."), "perpendicular": say("The second radius is larger than the first one.")}[kind]
    return _texts(rng, f"{lead} Which fact is the reason that the result is {what}?", reasons[kind], [*false, (drawn, "Any two points can be joined by a straight line. That does not show where the line goes."), (long, "That only makes sure that the arcs cross where they are needed. It does not give the result.")],
                  {"bisector": say("Every point that is the same distance from {A} as from {B} lies on the perpendicular bisector of {A}{B}, and two points fix a line."), "angle": say("Triangles with three pairs of equal sides are congruent, so angles {P}{A}{B} and {Q}{A}{B} are equal."), "equilateral": say("So {A}{P}, {B}{P}, and {A}{B} all have the same length, which makes the triangle equilateral."), "perpendicular": say("Every point that is the same distance from {P} as from {Q} lies on the perpendicular bisector of {P}{Q}, and two points fix a line.")}[kind], sub=sub_, tags=tags, est=110, qtype="multi_step_math")


ge_reasoning.small_space = ge_construct.small_space = True


@retrying
def cg_conics(rng, d):
    """Ellipses, parabolas and hyperbolas: which curve (easy), axes and turning points (medium), equations (hard)."""
    tags, sub_ = ["coordinate", "conics"], "conics"
    a, b = rng.sample([2, 3, 4, 5, 6, 7, 8, 9], 2)
    if d == "easy":
        kind = rng.choice(["circle", "ellipse", "parabola", "hyperbola"])
        r2, k = rng.choice([4, 9, 16, 25, 36, 49]), rng.randint(2, 9)
        h = _nz(rng, -6, 6)
        x = f"({_sh(-h)})²" if rng.random() < 0.5 else "x²"
        eq = {"circle": rng.choice([f"{x} + y² = {r2}", f"{k}x² + {k}y² = {k * r2}"]), "ellipse": rng.choice([f"{x}/{a * a} + y²/{b * b} = 1", f"{b}x² + {a}y² = {a * b}"]),
              "parabola": rng.choice([f"{x} + y = {r2}", f"y² = {4 * k}x", f"x² − {k}y = 0"]), "hyperbola": rng.choice([f"{x}/{a * a} − y²/{b * b} = 1", f"y² − {k}x² = {r2}"])}[kind]
        name = {"circle": "A circle", "ellipse": "An ellipse that is not a circle", "parabola": "A parabola", "hyperbola": "A hyperbola"}
        why = {"circle": "x² and y² both occur, with the same positive coefficient", "ellipse": "x² and y² both occur, with different coefficients of the same sign", "parabola": "only one of the two letters is squared", "hyperbola": "x² and y² both occur, with coefficients of opposite signs"}
        return _texts(rng, f"{_IN}what kind of curve is the graph of the equation {eq}?", name[kind], [(name[k_], f"In the equation of {'an' if k_ == 'ellipse' else 'a'} {k_}, {why[k_]}. Here {why[kind]}.") for k_ in name if k_ != kind],
                      f"Look at the squared letters: {why[kind]}. That makes the curve {'an' if kind == 'ellipse' else 'a'} {kind}.", sub=sub_, tags=tags, est=60)
    h, k = _nz(rng, -7, 7), _nz(rng, -7, 7)
    X, Y = f"({_sh(-h)})²", f"({_sh(-k, 'y')})²"
    if d == "medium":
        if rng.random() < 0.55:
            long = 2 * max(a, b)
            ask, val = rng.choice([("longer", long), ("shorter", 2 * min(a, b))])
            return _nums(rng, f"An ellipse in the standard (x, y) coordinate plane has the equation {X}/{a * a} + {Y}/{b * b} = 1. How long is the {ask} axis of the ellipse?", val, [
                (F(val, 2), "That is the distance from the center to an end of the axis. The axis goes that far in both directions."), (2 * (a + b) - val, f"That is the {'shorter' if ask == 'longer' else 'longer'} axis."),
                ((val // 2) ** 2, f"That is the number under a square. The distance from the center is its square root, {val // 2}."), (2 * (val // 2) ** 2, f"The distance from the center is √{(val // 2) ** 2} = {val // 2}, not {(val // 2) ** 2}."), (a + b, "That adds half of each axis.")],
                f"From the center the ellipse reaches √{a * a} = {a} units to the left and right, and √{b * b} = {b} units up and down. The axes are {2 * a} and {2 * b} units long, and the {ask} one is {val}.", sub=sub_, tags=tags, est=85)
        c = rng.choice([1, 2, 3, -1, -2, -3])
        side = rng.random() < 0.5                      # opens to the side: x = c(y − k)² + h
        eq = f"x = {_t(c, Y)} {_pm(h)}" if side else f"y = {_t(c, X)} {_pm(k)}"
        _need(abs(h) != abs(k))
        return _texts(rng, f"{_IN}a parabola has the equation {eq}. What are the coordinates of its vertex?", _pt(h, k), [
            (_pt(k, h), "The two coordinates have changed places." + (f" The number added at the end, {_m(h)}, is the x-coordinate, because the equation gives x." if side else f" The number added at the end, {_m(k)}, is the y-coordinate, because the equation gives y.")),
            (_pt(h, -k) if side else _pt(-h, k), f"The square is 0 at {f'y = {_m(k)}, not at y = {_m(-k)}' if side else f'x = {_m(h)}, not at x = {_m(-h)}'}."), (_pt(-h, -k), "Both signs are reversed."), (_pt(-h, k) if side else _pt(h, -k), f"The number added at the end is {_m(h if side else k)}, with its own sign.")],
            f"The square is never less than 0, and it is 0 when {f'y = {_m(k)}' if side else f'x = {_m(h)}'}. There {f'x = {_m(h)}' if side else f'y = {_m(k)}'}, so the vertex is {_pt(h, k)}." + (" The parabola opens to the " + ("right" if c > 0 else "left") + "." if side else f" The parabola opens {'up' if c > 0 else 'down'}ward."), sub=sub_, tags=tags, est=80)
    if rng.random() < 0.55:
        ends = [(h - a, k), (h + a, k)], [(h, k - b), (h, k + b)]
        eq = lambda H, K, p, q, s="+": f"({_sh(-H)})²/{p} {s} ({_sh(-K, 'y')})²/{q} = 1"
        return _texts(rng, f"{_IN}the axes of an ellipse are the segment from {_pt(*ends[0][0])} to {_pt(*ends[0][1])} and the segment from {_pt(*ends[1][0])} to {_pt(*ends[1][1])}. Which of the following is an equation of the ellipse?", eq(h, k, a * a, b * b), [
            (eq(h, k, b * b, a * a), "The two numbers under the squares have changed places. Under the x-part goes the square of the horizontal distance from the center."), (eq(-h, -k, a * a, b * b), f"The signs are reversed: that ellipse has its center at {_pt(-h, -k)}."),
            (eq(h, k, 4 * a * a, 4 * b * b), "Use half of each axis, the distance from the center, not the whole axis."), (eq(h, k, a, b), "The distances from the center have to be squared."), (eq(h, k, a * a, b * b, "−"), "With a minus sign the curve is a hyperbola, not an ellipse.")],
            f"The axes meet at their midpoints, so the center is {_pt(h, k)}. From there the ellipse reaches {a} units horizontally and {b} units vertically, so the equation is {eq(h, k, a * a, b * b)}.", sub=sub_, tags=tags, est=110, qtype="multi_step_math")
    upright = rng.random() < 0.5                       # y²/b² − x²/a² = 1
    eq = f"y²/{b * b} − x²/{a * a} = 1" if upright else f"x²/{a * a} − y²/{b * b} = 1"
    s = F(b, a)
    line = lambda v: f"y = ±{_m(v)}x" if v.denominator == 1 else f"y = ±({_m(v)})x"
    return _texts(rng, f"{_IN}the hyperbola {eq} comes closer and closer to two lines as it moves away from the origin. Which of the following gives the two lines?", line(s), [
        (line(1 / s), f"That is upside down. y² = ({b * b}/{a * a})x² gives y = ±({b}/{a})x."), (line(s * s) if s * s != 1 / s else None, f"Take the square root of {b * b}/{a * a}."), (line(1 / (s * s)), f"That is upside down, and the square root has not been taken."), (f"x = ±{a}" if not upright else f"y = ±{b}", f"The curve touches those lines at its two turning points. It does not come closer to them farther out.")],
        f"Far from the origin the 1 hardly matters, so the curve is close to y²/{b * b} = x²/{a * a}. That gives y = ±({b}/{a})x" + (f", or {line(s)}." if math.gcd(a, b) > 1 or s.denominator == 1 else "."), sub=sub_, tags=tags, est=110, qtype="multi_step_math")


@retrying
def q_inequality(rng, d):
    """Quadratic inequalities: from the factors (easy), from the standard form (medium), in a situation or counted (hard)."""
    tags, sub_ = ["quadratics", "inequality"], "quadratic_inequalities"
    p, q = sorted(rng.sample([v for v in range(-9, 10) if v], 2))
    _need(p + q, q - p >= 2)
    between = lambda lo, hi, eq: f"{_m(lo)} {'≤' if eq else '<'} x {'≤' if eq else '<'} {_m(hi)}"
    outside = lambda lo, hi, eq: f"x {'≤' if eq else '<'} {_m(lo)} or x {'≥' if eq else '>'} {_m(hi)}"
    eq, less = rng.random() < 0.4, rng.random() < 0.5
    sign = {(True, True): "≤", (True, False): "<", (False, True): "≥", (False, False): ">"}[(less, eq)]
    form = (between if less else outside), (outside if less else between)
    if d != "hard":
        quad = f"({_sh(-p)})({_sh(-q)})" if d == "easy" else _poly_str([1, -(p + q), p * q])
        test = (p + q) // 2 if p < (p + q) // 2 < q else p + 1
        at = (test - p) * (test - q)
        lo, hi = sorted((-p, -q))
        return _texts(rng, f"Which of the following gives all the solutions to the inequality {quad} {sign} 0?", form[0](p, q, eq), [
            (form[1](p, q, eq), f"Test a number between {_m(p)} and {_m(q)}: at x = {_m(test)} the left side is {_m(at)}, which is {'less' if at < 0 else 'greater'} than 0."), (form[0](lo, hi, eq) if (lo, hi) != (p, q) else None, f"The signs are reversed. The left side is 0 at x = {_m(p)} and at x = {_m(q)}."),
            (f"x {sign} {_m(p)}", "The product changes its sign at two values of x, so one end is not enough."), (f"x {sign} {_m(q)}", "The product changes its sign at two values of x, so one end is not enough."), (form[1](lo, hi, eq) if (lo, hi) != (p, q) else None, "The signs of the two ends are reversed, and the wrong side of them has been chosen.")],
            (f"Factor the left side: ({_sh(-p)})({_sh(-q)}). " if d == "medium" else "") + f"The left side is 0 at x = {_m(p)} and at x = {_m(q)}. Between them one factor is positive and the other negative, so the product is less than 0; outside them it is greater than 0. The solutions are {form[0](p, q, eq)}.", sub=sub_, tags=tags, est=75 if d == "easy" else 95)
    if rng.random() < 0.5:
        r = rng.choice([v for v in range(5, 90) if math.isqrt(v) ** 2 != v]) if rng.random() < 0.6 else rng.randint(3, 9) ** 2
        h = _nz(rng, -6, 6)
        square = math.isqrt(r) ** 2 == r
        top = math.isqrt(r)
        val = 2 * top + 1 - (2 if square and not eq else 0)
        return _nums(rng, f"How many integers x satisfy the inequality ({_sh(-h)})² {'≤' if eq else '<'} {r}?", val, [
            (top - (1 if square and not eq else 0), f"{_sh(-h)} can also be negative or 0."), (val - 1, f"{_sh(-h)} can also be 0."), (val + 2 if square and not eq else val - 2, f"At {_sh(-h)} = {top} and −{top} the square is {top * top}, which is {'not less than' if square and not eq else 'equal to' if square else 'less than'} {r}." ),
            (r, f"The square is compared with {r}, so {_sh(-h)} is compared with √{r}."), (2 * r + 1 if eq else 2 * r - 1, f"The square is compared with {r}, so {_sh(-h)} is compared with √{r}."), (2 * top + 2 if val != 2 * top + 2 else None, "Count the integers from the lower end to the upper end again: 0 is counted once.")],
            f"The square is {'at most' if eq else 'less than'} {r} when {_sh(-h)} is an integer from −{(val - 1) // 2} to {(val - 1) // 2}. That is {val} integers, and each gives one value of x.", sub=sub_, tags=tags, est=100, qtype="multi_step_math")
    t1, t2 = rng.choice([(1, 2), (1, 3), (1, 4), (2, 3), (F(1, 2), F(5, 2)), (F(1, 2), F(3, 2)), (F(1, 2), F(7, 2)), (F(1, 4), F(5, 4)), (F(1, 2), 3)])
    start = rng.choice([0, 2, 4, 5, 6])
    speed, level = 16 * (t1 + t2), 16 * t1 * t2 + start
    _need(F(speed).denominator == 1, F(level).denominator == 1)
    val = F(t2 - t1)
    peak = F(speed) / 32
    end = 2 * peak
    return _nums(rng, f"A ball is thrown straight up. After t seconds its height, in feet, is −16t² + {speed}t{f' + {start}' if start else ''}. For how many seconds is the ball more than {level} feet high?", val, [
        (F(t2), f"That is the time at which it comes back down to {level} feet. It is not that high from the start."), (F(t1), f"That is the time it takes to reach {level} feet on the way up."), (peak, "That is the time it takes to reach its greatest height."), (F(t1 + t2), "Subtract the two times to find how long it is above that height; do not add them."), (val / 2, "That counts only the way up or only the way down."), (end - val if end - val != val else None, "That is how long it is below that height, from the throw until it is back where it started.")],
        f"Set the height equal to {level}: −16t² + {speed}t{f' + {start}' if start else ''} = {level}, or t² − {_t(F(speed, 16), 't') if F(speed, 16).denominator == 1 else f'({F(speed, 16)})t'} + {F(t1) * t2} = 0. The solutions are t = {F(t1)} and t = {F(t2)}. Between these times the ball is higher, for {F(t2)} − {F(t1)} = {_count(val, 'seconds')}.", sub=sub_, tags=[*tags, "word-problem"], est=120, qtype="multi_step_math")


@retrying
def fn_domain_inverse(rng, d):
    """A function in two pieces (easy), inverses (medium), domains of compositions and vertical asymptotes (hard)."""
    tags = ["functions"]
    if d == "easy":
        cut, m1, m2 = rng.randint(-3, 5), _nz(rng, -5, 6), _nz(rng, -5, 6)
        b1, b2 = _nz(rng, -9, 9), _nz(rng, -9, 9)
        _need(m1 != m2, b1 != b2)
        x = cut + rng.choice([-3, -2, -1, 0, 0, 1, 2, 3])
        low = lambda t: m1 * t + b1
        high = lambda t: m2 * t + b2
        mine, other = (low, high) if x < cut else (high, low)
        val = mine(x)
        _need(val != other(x))
        rule = _lin(m1, b1) if x < cut else _lin(m2, b2)
        coeffs = [m1, b1] if x < cut else [m2, b2]
        return _nums(rng, f"The function f is defined by f(x) = {_lin(m1, b1)} for x < {_m(cut)} and f(x) = {_lin(m2, b2)} for x ≥ {_m(cut)}. What is the value of f({_m(x)})?", val, [
            (other(x), f"{_m(x)} is {'less than' if x < cut else 'equal to' if x == cut else 'greater than'} {_m(cut)}, so the {'first' if x < cut else 'second'} rule applies."), (low(x) + high(x), "Only one of the two rules applies to each x. They are not added."), (mine(cut) if x != cut else None, f"That puts {_m(cut)} in for x. Use x = {_m(x)}."),
            (coeffs[0] * x - coeffs[1], f"The {_m(coeffs[1])} has the wrong sign."), (coeffs[0] * x, f"That leaves out the {_m(coeffs[1])}."), (coeffs[0] * (x + coeffs[1]), f"Multiply before adding {_m(coeffs[1])}.")],
            f"{_m(x)} {'<' if x < cut else '≥'} {_m(cut)}, so the {'first' if x < cut else 'second'} rule applies: f({_m(x)}) = {_plugged(coeffs, x)} = {_m(val)}.", sub="piecewise", tags=[*tags, "piecewise"], est=65, signed=True)
    if d == "medium":
        a, b, c = rng.randint(2, 9), _nz(rng, -9, 9), rng.choice([1, 1, 2, 3, 4, 5])
        _need(math.gcd(a, c) == 1)
        f_ = _lin(a, b) if c == 1 else f"({_lin(a, b)})/{c}"
        top = "x" if c == 1 else f"{c}x"
        right = f"({_joined(top, -b)})/{a}"
        if rng.random() < 0.6:
            return _texts(rng, f"If f(x) = {f_}, which of the following is f⁻¹(x), the inverse of f?", right, [
                (f"({_joined(top, b)})/{a}", f"To undo {'adding' if b > 0 else 'subtracting'} {abs(b)}, {'subtract' if b > 0 else 'add'} {abs(b)}."), (f"{c}/({_lin(a, b)})" if c > 1 else f"1/({_lin(a, b)})", "That is 1 divided by f(x). The inverse undoes f; it is not the reciprocal of f."),
                (f"{_joined(top + f'/{a}', -b)}" if c == 1 else f"{c}x/{a} {_pm(-b)}", f"The {abs(b)} has to be {'subtracted' if b > 0 else 'added'} before dividing by {a}."), (f"{_joined(_t(-a, 'x'), -b)}" + ("" if c == 1 else f", divided by {c}") if c == 1 else None, "That is the opposite of f(x). The inverse undoes f."), (f"{a}({_joined(top, -b)})", f"To undo multiplying by {a}, divide by {a}.")],
                f"Write y = {f_} and solve for x. " + (f"Multiply by {c}: {c}y = {_lin(a, b)}. " if c > 1 else "") + f"{'Subtract' if b > 0 else 'Add'} {abs(b)} and divide by {a}: x = ({_joined('y' if c == 1 else f'{c}y', -b)})/{a}. So f⁻¹(x) = {right}.", sub="inverse_functions", tags=[*tags, "inverse"], est=85)
        x = _nz(rng, -6, 9)
        y = F(a * x + b, c)
        _need(y.denominator == 1, y != x)
        y = int(y)
        return _nums(rng, f"If f(x) = {f_}, what is the value of f⁻¹({_m(y)})?", x, [
            (F(a * y + b, c), f"That is f({_m(y)}). The inverse goes the other way: which input gives {_m(y)}?"), (F(c * y + b, a), f"To undo {'adding' if b > 0 else 'subtracting'} {abs(b)}, {'subtract' if b > 0 else 'add'} {abs(b)}."), (F(1, y) if y else None, "The inverse of a function is not the reciprocal."), (c * y - b, f"One step is left: divide by {a}."), (-x, "The sign is reversed."), (F(c, a * y + b) if a * y + b else None, "The inverse of a function is not the reciprocal.")],
            f"f⁻¹({_m(y)}) is the input that f takes to {_m(y)}. Solve {f_} = {_m(y)}: " + (f"{_lin(a, b)} = {_m(c * y)}, " if c > 1 else "") + f"{_t(a, 'x')} = {_m(c * y - b)}, so x = {_m(x)}.", sub="inverse_functions", tags=[*tags, "inverse"], est=80, signed=True)
    if rng.random() < 0.5:
        a, x0 = rng.choice([-5, -4, -3, -2, 2, 3, 4, 5]), _nz(rng, -8, 8)
        b = -a * x0
        ok = f"x {'≥' if a > 0 else '≤'} {_m(x0)}"
        flip = f"x {'≤' if a > 0 else '≥'} {_m(x0)}"
        inner = _lin(a, b) if a > 0 else _joined(_m(b), _t(a, "x"))
        return _texts(rng, f"If f(x) = √x and g(x) = {inner}, which of the following is the domain of f(g(x))?", ok, [
            (flip, f"There {inner} is less than 0, and a negative number has no real square root."), ("x ≥ 0", f"That is the domain of f alone. Here the number under the root is {inner}."), (f"x {'≥' if a > 0 else '≤'} {_m(-x0)}", f"{inner} is 0 at x = {_m(x0)}, not at x = {_m(-x0)}."), ("All real numbers", "That is the domain of g alone. The square root needs a number that is not negative."), (f"x {'>' if a > 0 else '<'} {_m(x0)}", f"At x = {_m(x0)} the root is √0 = 0, so that value is allowed.")],
            f"f(g(x)) = √({inner}). The number under the root must not be negative: {inner} ≥ 0. " + (f"So {_t(a, 'x')} ≥ {_m(-b)} and {ok}." if a > 0 else f"So {_m(b)} ≥ {_t(-a, 'x')} and {ok}."), sub="domain_range", tags=[*tags, "domain"], est=95, qtype="multi_step_math")
    p, q, r = rng.sample([v for v in range(-7, 8) if v], 3)
    if rng.random() < 0.5:                             # one factor cancels
        top, low = f"({_sh(-p)})({_sh(-r)})", _poly_str([1, -(p + q), p * q])
        val, hole = q, p
        why = f"{low} = ({_sh(-p)})({_sh(-q)}). The factor {_sh(-p)} is on the top and on the bottom, so at x = {_m(p)} the graph has only a gap. The bottom is also 0 at x = {_m(q)}, where the top is not 0, so x = {_m(q)} is the asymptote."
        wrong = [(p, f"The factor {_sh(-p)} is on the top too, so the graph has only a gap at x = {_m(p)}."), (r, "There the top is 0, so the graph crosses the x-axis."), (-q, f"The bottom is 0 at x = {_m(q)}, not at x = {_m(-q)}."), (1, "That is the height that the graph comes close to far from the origin, y = 1."), (-p, f"The bottom is 0 at x = {_m(p)} and at x = {_m(q)}.")]
        return _nums(rng, f"{_IN}the graph of y = ({top})/({low}) has one vertical asymptote, the line x = c. What is the value of c?", val, wrong, why, sub="asymptotes", tags=[*tags, "asymptote"], est=110, qtype="multi_step_math", signed=True)
    k, a, b = rng.randint(2, 6), _nz(rng, -9, 9), _nz(rng, -9, 9)
    m_ = rng.choice([1, 1, 2, 3])
    val = F(k, m_)
    _need(k * b != -a * m_ and F(-b, m_) != F(-a, k), val.denominator == 1)
    line = f"({_lin(k, a)})/({_lin(m_, b)})"
    return _nums(rng, f"{_IN}the graph of y = {line} has a horizontal asymptote, the line y = c. What is the value of c?", val, [
        (F(-b, m_), "That is the vertical asymptote: there the bottom is 0."), (F(a, b), "That is the value of y at x = 0."), (0, "That would be right if x were only on the bottom."), (F(-a, k), "That is where the graph crosses the x-axis."), (F(m_, k), "That is upside down."), (k if m_ > 1 else None, f"Divide by the coefficient of x on the bottom, {m_}, too.")],
        f"When x is very large, the {_m(a)} and the {_m(b)} hardly matter, and y is close to {_t(k, 'x')}/{_t(m_, 'x')} = {val}. So the graph comes closer and closer to the line y = {val}.", sub="asymptotes", tags=[*tags, "asymptote"], est=95, qtype="multi_step_math", signed=True)


@retrying
def md_model(rng, d):
    """Mathematical models: where one makes sense (easy), which one fits best (medium), how to improve one (hard)."""
    tags, sub_ = ["modeling"], "modeling"
    if d == "easy":
        kind = rng.randrange(3)
        if kind == 0:
            start, rate = rng.choice([(12, F(1, 2)), (10, F(1, 2)), (9, F(3, 4)), (8, F(1, 2)), (15, F(3, 4)), (12, F(3, 4)), (6, F(1, 2)), (10, F(5, 4))])
            x, lead = "hours", f"A candle is {start} inches tall when it is lit. Its height, in inches, after t hours is modeled by {start} − {_n(float(rate))}t."
        elif kind == 1:
            rate, n = rng.choice([4, 5, 6, 8, 10, 12, 15]), rng.randint(8, 30)
            start, lead = rate * n, f"A tank holds {rate * n} gallons of water when its drain is opened. The amount of water, in gallons, after t minutes is modeled by {rate * n} − {rate}t."
            x = "minutes"
        else:
            rate, n = rng.choice([2, 3, 4, 5]), rng.randint(10, 30)
            start, lead = rate * n, f"A phone has {rate * n}% of its charge left at noon. The charge, in percent, t hours later is modeled by {rate * n} − {rate}t."
            x = "hours"
            _need(40 <= start <= 100)
        end = F(start) / rate
        _need(end.denominator == 1, end != start)
        e = _n(end)
        return _texts(rng, f"{lead} For which values of t does the model make sense?", f"0 ≤ t ≤ {e}", [
            ("All real numbers t", f"For t greater than {e} the model gives a number below 0, and t cannot be negative either."), (f"0 ≤ t ≤ {_n(start)}", f"That is the starting amount. The model reaches 0 at t = {e}."), (f"t ≥ 0", f"After {e} {x} the model gives a number below 0."), (f"t ≤ {e}", f"A negative t would be a time before the start."), (f"0 ≤ t ≤ {_n(float(rate))}", f"That is the change in one {x[:-1]}, not the time at which nothing is left.")],
            f"Time starts at t = 0. The amount cannot be less than 0, and {_n(start)} − {_n(float(rate))}t is 0 at t = {_n(start)} ÷ {_n(float(rate))} = {e}. So the model makes sense for 0 ≤ t ≤ {e}.", sub=sub_, tags=tags, est=75)
    if d == "medium":
        x = [0, 1, 2, 3]
        if rng.random() < 0.5:
            a, b = rng.randint(8, 40), rng.randint(4, 12)
            true, kind = (lambda t: a + b * t), "linear"
        else:
            a, b = rng.choice([5, 10, 20, 30, 40]), rng.choice([2, 3, F(3, 2)])
            true, kind = (lambda t: a * b ** t), "growing"
        wiggle = [0, *(rng.choice([-1, 0, 1]) for _ in range(3))]
        data = [round(float(true(t))) + w for t, w in zip(x, wiggle)]
        step, ratio = data[1] - data[0], F(data[1], data[0])
        near = lambda v: _n(float(round(v, 1)))
        options = {f"y = {_joined(_t(b, 'x'), a)}" if kind == "linear" else f"y = {a}({_n(float(b))})ˣ": true}
        add = lambda text, f: options.setdefault(text, f)
        if kind == "linear":
            r = round(float((a + b) / a), 1)
            _need(r > 1)
            add(f"y = {a}({_n(r)})ˣ", lambda t: a * r ** t)
            add(f"y = {_joined(_t(a, 'x'), b)}", lambda t: a * t + b)
            add(f"y = {_joined(_t(b, 'x²'), a)}", lambda t: b * t * t + a)
        else:
            s = int(a * (b - 1))
            _need(s)
            add(f"y = {_joined(_t(s, 'x'), a)}", lambda t: s * t + a)
            add(f"y = {_n(float(b))}({a})ˣ" if a < 15 else f"y = {a}({_n(float(b + 1))})ˣ", (lambda t: b * a ** t) if a < 15 else (lambda t: a * (b + 1) ** t))
            add(f"y = {_joined(_t(s, 'x²'), a)}", lambda t: s * t * t + a)
        off = {k: sum(abs(float(f(t)) - v) for t, v in zip(x, data)) for k, f in options.items()}
        right = next(iter(options))
        _need(len(options) == 4, all(v > off[right] + 6 for k, v in off.items() if k != right), len(set(data)) == 4)
        things = rng.choice(["fish in a pond", "members of a club", "visitors to a website, in thousands,"])
        worst = lambda f: max(x, key=lambda t: abs(float(f(t)) - data[t]))
        return _texts(rng, f"The table shows the number y of {things} x years after a count began. Which of the following equations is the best model for the data?", right,
                      [(k, f"At x = {worst(f)} this gives {_n(float(round(float(f(worst(f))), 1)))}, but the table has {data[worst(f)]}.") for k, f in options.items() if k != right],
                      f"Compare each equation with every row. {right} gives {_and(_n(float(round(float(true(t)), 1))) for t in x)}, close to {_and(data)} in the table." + (" The numbers grow by about the same amount each year, so a line fits." if kind == "linear" else f" Each number is about {_n(float(b))} times the one before, so the growth is exponential."),
                      sub=sub_, tags=tags, est=100, stim=_table("Counts, year by year", ["Year x", "Number y"], list(zip(x, data))))
    m1, c = rng.randint(3, 12), rng.randint(10, 60)
    x = [2, 4, 6, 8]
    form = rng.choice(["level", "slope", "slope"])
    e = rng.choice([-3, -2, 2, 3, 4]) if form == "slope" else rng.choice([-9, -8, -6, -5, 5, 6, 8, 9])
    _need(form == "level" or m1 + e > 0, m1 + e != m1 - e)
    seen = [m1 * t + c + (e if form == "level" else e * t) for t in x]
    _need(min(seen) > 0)
    model = lambda m, k: f"y = {_joined(_t(m, 'x'), k)}"
    fix = model(m1, c + e) if form == "level" else model(m1 + e, c)
    gives = [m1 * t + c for t in x]
    wrong = [(model(m1, c + e) if form == "slope" else model(m1 + e, c), f"That {'moves every prediction by the same amount' if form == 'slope' else 'changes the predictions by more and more'}, but the errors {'grow with x' if form == 'slope' else 'are all the same size'}."),
             (model(m1 - e, c) if form == "slope" else model(m1, c - e), "That moves the predictions the wrong way."),
             (model(m1 + e * 2, c) if form == "slope" else model(m1, c + 2 * e), f"At x = {x[0]} that gives {(m1 + 2 * e) * x[0] + c if form == 'slope' else m1 * x[0] + c + 2 * e}, but {seen[0]} was measured."),
             (model(m1, c + e * x[0]), f"That fits only the first row: at x = {x[-1]} it gives {m1 * x[-1] + c + e * x[0]}, not {seen[-1]}." if form == "slope" else None)]
    kept = [(t, note) for t, note in wrong if note]
    kept.append((model(c, m1), "The two numbers in the equation have changed places."))
    return _texts(rng, f"A gardener models the height y of a vine, in centimeters, after x weeks by {model(m1, c)}. The table compares the model with the heights that were measured. Which equation is an improved model that fits all four measurements?", fix, kept,
                  f"The measured heights differ from the model by {_and(_m(s - g) for s, g in zip(seen, gives))}. " + (f"The difference is always {_m(e)}, so the constant has to {'rise' if e > 0 else 'fall'} by {abs(e)}: {fix}." if form == "level" else f"The difference is {_m(e)} times x, so the coefficient of x has to {'rise' if e > 0 else 'fall'} by {abs(e)}: {fix}."),
                  sub=sub_, tags=tags, est=115, qtype="multi_step_math", stim=_table("Height of a vine (cm)", ["Week", "Model", "Measured"], list(zip(x, gives, seen))))


# --------------------------------------------------------------------------- #
# Family registry
# --------------------------------------------------------------------------- #
_ALL = {
    "number_properties": [np_gcf_lcm, np_primes_factors, np_parity, np_order_ops, np_scientific, np_fdp, np_divisibility, np_counting, np_fraction_word],
    "coordinate_geometry": [cg_distance, cg_midpoint, cg_circle, cg_lines, cg_point_on_line, cg_parallel_distance, cg_area_coords, cg_transform],
    "angles_polygons": [ap_transversal, ap_triangle, ap_polygon, ap_pairs, ap_diagonals, ap_angle_chase],
    "sequences": [sq_arithmetic_term, sq_geometric_term, sq_sum, sq_recursive, sq_which_term, sq_geometric_word, sq_pattern],
    "logarithms": [lg_evaluate, lg_convert, lg_properties, lg_solve, lg_word, lg_natural],
    "complex_numbers": [cx_powers, cx_add_sub, cx_multiply, cx_conjugate_modulus, cx_conj_product, cx_quadratic],
}
FAMILIES = {skill: {d: list(fns) for d in ("easy", "medium", "hard")} for skill, fns in _ALL.items()}

# One question of a skill, from any of its families (as in math_gen.py).
number_properties = _dispatch(FAMILIES, "number_properties")
coordinate_geometry = _dispatch(FAMILIES, "coordinate_geometry")
angles_polygons = _dispatch(FAMILIES, "angles_polygons")
sequences = _dispatch(FAMILIES, "sequences")
logarithms = _dispatch(FAMILIES, "logarithms")
complex_numbers = _dispatch(FAMILIES, "complex_numbers")
