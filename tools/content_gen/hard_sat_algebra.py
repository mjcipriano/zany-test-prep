"""Shared parts of the hard SAT-suite questions, and the Algebra families. See hard_sat.py."""
from __future__ import annotations

import math
import re
from fractions import Fraction as F

from .ap_core import Degenerate, coef, m
from .hard_tasks import ask, typed
from .math_gen import NAMES, _lin as lin, _pm as pm
from .util import grouped

TYPED = 0.3        # share of the numeric questions that are typed
WORD = {2: "twice", 3: "three times", 4: "four times", 5: "five times"}


# ------------------------------------------------------------------- shared parts

def show(x):
    """A number as an option: 12,500, −7, 5/3."""
    x = F(x)
    return f"{x.numerator:,}".replace("-", "−") if x.denominator == 1 else m(x)


def dec(x):
    """A number that ends, as a decimal: 0.35, 12, 1,250.5."""
    s = f"{float(x):,.6f}".rstrip("0").rstrip(".")
    return s.replace("-", "−")


def cents(x):
    return dec(round(float(x), 2))


def tenth(x):
    return dec(round(float(x), 1))


def money(x):
    """An amount of dollars: 1,944 or 22.50."""
    return show(x) if F(x).denominator == 1 else f"{float(x):,.2f}"


def percent(x):
    return f"{tenth(x) if abs(float(x) * 100 % 1) > 1e-6 else dec(x)}%"


def par(x):
    """A number inside a product or after a minus: (−3), 5."""
    return f"({show(x)})" if x < 0 else show(x)


def over(x):
    """A number after a division sign: 5, (−5), (3/2)."""
    return f"({show(x)})" if x < 0 or F(x).denominator > 1 else show(x)


def nz(rng, lo, hi):
    return rng.choice([v for v in range(lo, hi + 1) if v])


def quad(a, b, c, var="x"):
    """ax² + bx + c without zero terms."""
    return coef(a, f"{var}²") + (f" {'+' if b > 0 else '−'} {coef(abs(b), var)}" if b else "") + (f" {pm(c)}" if c else "")


def two(a, b, x="x", y="y"):
    """ax + by with signs: two(3, -1) -> '3x − y'."""
    return f"{coef(a, x)} {'+' if b > 0 else '−'} {coef(abs(b), y)}"


def shift(h):
    """x moved by h: shift(3) -> 'x − 3'."""
    return lin(1, -h)


def need(ok):
    if not ok:
        raise Degenerate("these numbers do not serve")


def equal(top, bot):
    """'12/30 = 2/5', or '7/9' when that is already in lowest terms."""
    v = F(top, bot)
    return f"{top}/{bot}" + ("" if v.denominator == bot else f" = {show(v)}")


def number(rng, prompt, val, wrong, why, *, fmt=show, stim=None, pos=False, whole=False, below=None, kind=TYPED):
    """A numeric question. ``wrong`` holds ``(value, note)``; ``pos``, ``whole`` and ``below`` leave
    out values that the setting rules out. Three are chosen so that the right answer is as
    often the smallest option as the largest. ``kind`` is the chance of a typed answer."""
    val = F(val)
    if rng.random() < kind and len(m(val).lstrip("−")) <= 5 and fmt in (show, dec, cents, tenth, money):
        slips = {}
        for v, note in wrong:
            v = F(v)
            if v != val and not (pos and v <= 0 or whole and v.denominator > 1 or below is not None and v >= below):
                slips.setdefault(v, note)
        return typed(grouped(prompt), val, grouped(why), stim, mistakes=[(v, grouped(note)) for v, note in slips.items()][:4])
    seen, less, more, like = {fmt(val)}, [], [], {}
    for v, note in wrong:
        v = F(v)
        if fmt(v) in seen or (pos and v <= 0) or (whole and v.denominator > 1) or (below is not None and v >= below):
            continue
        seen.add(fmt(v))
        like[fmt(v)] = v * val > 0, (v.denominator == 1) == (val.denominator == 1)
        (less if v < val else more).append((fmt(v), note))
    need(len(less) + len(more) >= 3)
    target = rng.choice((0, 0, 1, 2, 3, 3))        # many draws have too few wrong values for an end, so the ends get more tries
    k = min((k for k in range(4) if k <= len(less) and 3 - k <= len(more)), key=lambda k: (abs(k - target), rng.random()))
    for _ in range(4):                              # the only option of its sign, or the only whole number, would stand out
        picked = _plain(rng, less, k, val) + _plain(rng, more, 3 - k, val)
        if (not val or any(like[o][0] for o, _ in picked)) and any(like[o][1] for o, _ in picked):
            break
    else:
        need(rng.random() < 0.2)
    right = fmt(val)
    if fmt is money and any("." in o for o in (right, *(o for o, _ in picked))):
        right, *shown = (o if "." in o else o + ".00" for o in (right, *(o for o, _ in picked)))
        picked = [(o, note) for o, (_, note) in zip(shown, picked)]
    return words(rng, prompt, right, picked, why, stim)


def _plain(rng, side, k, val):
    """``k`` wrong options from one side. A whole number among fractions would stand out, so when
    the answer is whole the whole ones come first."""
    whole = [o for o in side if not re.search(r"\d[./]\d", o[0])]
    if val.denominator > 1 or len(whole) >= k and rng.random() < 0.15:
        return rng.sample(side, k)
    rest = [o for o in side if o not in whole]
    return rng.sample(whole, k) if len(whole) >= k else whole + rng.sample(rest, k - len(whole))


def words(rng, prompt, right, wrong, why, stim=None):
    """A question whose options are expressions or statements."""
    return ask(rng, grouped(prompt), grouped(right), [(grouped(o), grouped(note)) for o, note in wrong], grouped(why), stim, rank=False)


# ------------------------------------------------------------------- linear equations

def le_constant(rng, d):
    form = rng.choice(("none", "every", "given"))
    if form == "none":
        a, b, c, e, r = rng.randint(2, 7), rng.randint(2, 9), nz(rng, -9, 9), rng.randint(2, 9), nz(rng, -20, 20)
        need(a * c != r and a * b != e)
        return number(rng, f"{a}({lin(b, c)}) − {e}x = kx {pm(r)}\nIn the given equation, k is a constant. The equation has no solution. What is the value of k?", a * b - e,
                      [(a * b, f"This leaves out the −{e}x on the left side."), (a * b + e, f"The term {e}x is subtracted, not added."), (b - e, f"Multiply {b}x by {a} before combining it with −{e}x."),
                       (e - a * b, "The two sides are matched with the wrong sign."), (a * c, "This is the constant on the left side. The coefficients of x are what must match.")],
                      f"The left side is {lin(a * b - e, a * c)}. There is no solution when the coefficients of x are equal and the constants, {show(a * c)} and {show(r)}, are not. So k = {a} × {b} − {e} = {show(a * b - e)}.")
    if form == "every":
        a, p, b = rng.randint(2, 7), rng.randint(2, 9), nz(rng, -9, 9)
        q = a * b
        need(p + q)
        return number(rng, f"{a}(px {pm(b)}) = {a * p}x + q\nIn the given equation, p and q are constants. The equation is true for every value of x. What is the value of p + q?", p + q,
                      [(a * p + q, f"The coefficient {a * p} equals {a}p, so divide it by {a}."), (p + b, f"The constant is multiplied by {a} as well."), (p - q, "This is p − q."), (p * q, "This is the product of p and q."), (a * p + b, f"Distribute the {a} to both terms first.")],
                      f"The two sides must be identical. The coefficients of x give {a}p = {a * p}, so p = {p}. The constants give q = {a} × {par(b)} = {show(q)}. Then p + q = {p} + {par(q)} = {show(p + q)}.")
    k, s, c, e = nz(rng, -8, 8), nz(rng, -6, 9), rng.randint(2, 6), nz(rng, -7, 7)
    top = c * (s - e)
    b = top - k * s
    need(b and s != e and abs(k) > 1 and abs(b) < 60 and abs(s) > 1)
    return number(rng, f"(kx {pm(b)})/{c} = {lin(1, -e)}\nIn the given equation, k is a constant. If x = {show(s)} is the solution, what is the value of k?", k,
                  [(F(top + b, s), f"The {show(abs(b))} changes sign when it moves to the other side."), (F(s - e - b, s), f"Multiply the right side by {c} first."), (k * s, f"This is {show(s)}k. Divide it by {show(s)}."), (-k, "Check the sign after dividing."), (F(top, s), f"This leaves out the {show(abs(b))}.")],
                  f"Put {show(s)} in for x: the right side is {show(s - e)}, so {show(s)}k {pm(b)} = {c} × {par(s - e)} = {show(top)}. Then {show(s)}k = {show(k * s)} and k = {show(k)}.")


def le_line(rng, d):
    form = rng.choice(("perpendicular", "multiple", "up", "across"))
    if form == "perpendicular":
        p, q = rng.sample([2, 3, 4, 5, 7], 2)
        need(math.gcd(p, q) == 1)
        q *= rng.choice((1, -1))
        t, x1, y1, r = nz(rng, -4, 4), nz(rng, -8, 8), nz(rng, -8, 8), rng.randint(1, 30)
        k, y2 = x1 + p * t, y1 + q * t
        need(k)
        return number(rng, f"In the xy-plane, line ℓ passes through the point ({show(x1)}, {show(y1)}) and is perpendicular to the line {two(p, q)} = {r}. The point (k, {show(y2)}) also lies on line ℓ. What is the value of k?", k,
                      [(x1 - p * t, "The slope has the wrong sign: the slopes of perpendicular lines multiply to −1."), (x1 + q * t, "This takes the change in y for the change in x."), (p * t, f"This is the change in x. Add it to {show(x1)}."), (x1 - q * t, "This takes the change in y for the change in x, with the opposite sign."), (x1 + 2 * p * t, "This moves twice as far along the line as the change in y allows.")],
                      f"The given line has slope {show(F(-p, q))}, so line ℓ has slope {show(F(q, p))}. From y = {show(y1)} to y = {show(y2)} the change is {show(q * t)}, so x changes by {show(q * t)} ÷ {over(F(q, p))} = {show(p * t)}. Then k = {show(x1)} + {par(p * t)} = {show(k)}.")
    if form == "multiple":
        k, slope, n, a = nz(rng, -9, 9), nz(rng, -6, 6), rng.choice((2, 3, 4, 5)), nz(rng, -6, 6)
        b = n * k - slope * (k - a)
        need(n not in (slope, -slope) and b and abs(b) < 60 and k != a and abs(k) > 1)
        return number(rng, f"In the xy-plane, a line with slope {show(slope)} passes through the points ({show(a)}, {show(b)}) and (k, {n}k), where k is a constant. What is the value of k?", k,
                      [(n * k, "This is the y-coordinate of the second point."), (F(b + slope * a, n - slope), f"The product of {show(slope)} and {show(-a)} has the wrong sign."), (F(b - slope * a, n + slope), "The terms with k are combined with the wrong sign."), (-k, "Check the sign when dividing."), (b - slope * a, "This is the y-intercept of the line.")],
                      f"The slope gives {n}k − {par(b)} = {coef(slope, f'(k − {par(a)})')}. Collecting terms, {coef(n - slope, 'k')} = {show(b - slope * a)}, so k = {show(k)}.")
    a, b, h, way = rng.randint(2, 7), nz(rng, -7, 7), rng.randint(2, 8), rng.choice((1, -1))
    need(abs(b) > 1 and a != abs(b))
    inside = lambda v: f"({v} {'−' if way > 0 else '+'} {h})"
    if form == "up":
        x0, move = nz(rng, -9, 9), "up" if way > 0 else "down"
        c = a * x0 - b * h * way
        need(c)
        return number(rng, f"In the xy-plane, the graph of {two(a, b)} = {show(c)} is translated {move} {h} units. What is the x-coordinate of the x-intercept of the resulting graph?", x0,
                      [(F(c - b * h * way, a), f"Moving {move} replaces y with y {'−' if way > 0 else '+'} {h}, not the reverse."), (F(c, a), "This is the x-intercept before the translation."), (F(c + h * way, a), f"The {h} is multiplied by the coefficient of y."), (F(c, a) + h * way, "This moves the graph sideways."), (F(c + b * h * way, b), "This is the y-intercept of the resulting graph.")],
                      f"Moving the graph {move} replaces y with y {'−' if way > 0 else '+'} {h}: {coef(a, 'x')} {'+' if b > 0 else '−'} {abs(b)}{inside('y')} = {show(c)}. At y = 0 this gives {a}x = {show(a * x0)}, so x = {show(x0)}.")
    y0, move = nz(rng, -9, 9), "right" if way > 0 else "left"
    c = b * y0 - a * h * way
    need(c)
    return number(rng, f"In the xy-plane, the graph of {two(a, b)} = {show(c)} is translated {h} units to the {move}. What is the y-coordinate of the y-intercept of the resulting graph?", y0,
                  [(F(c - a * h * way, b), f"Moving to the {move} replaces x with x {'−' if way > 0 else '+'} {h}, not the reverse."), (F(c, b), "This is the y-intercept before the translation."), (F(c + h * way, b), f"The {h} is multiplied by the coefficient of x."), (F(c, b) + h * way, "This moves the graph up or down."), (F(c + a * h * way, a), "This is the x-intercept of the resulting graph.")],
                  f"Moving the graph to the {move} replaces x with x {'−' if way > 0 else '+'} {h}: {a}{inside('x')} {'+' if b > 0 else '−'} {coef(abs(b), 'y')} = {show(c)}. At x = 0 this gives {show(b)}y = {show(b * y0)}, so y = {show(y0)}.")


# what is billed, its unit, a bill for {n} units, one unit; what the first price covers, that price in dollars, cents for each unit after it
_BILLS = [("an electric bill", "kilowatt-hours", "month in which {n} kilowatt-hours are used", "kilowatt-hour", (200, 900, 50), (30, 95), (8, 35)),
          ("a one-day van rental", "miles", "rental in which the van is driven {n} miles", "mile", (100, 350, 50), (45, 95), (15, 60)),
          ("a water bill", "gallons", "month in which {n} gallons are used", "gallon", (1000, 5000, 500), (18, 60), (1, 3)),
          ("a print order", "pages", "print order of {n} pages", "page", (100, 900, 50), (18, 90), (4, 16))]
_DRAINS = [("A tank drains", "gallons of water"), ("A pond is emptied", "cubic meters of water"), ("A hopper empties", "pounds of grain")]


def le_context(rng, d):
    form = rng.choice(("bill", "empty", "start", "scales"))
    if form == "bill":
        what, units, at, unit, size, price, cents = rng.choice(_BILLS)
        n0, base, rate = f"{rng.randrange(*size):,}", rng.randrange(*price), rng.randrange(*cents)
        prompt = f"For n ≥ {n0}, the equation C = {base} + 0.{rate:02d}(n − {n0}) gives the cost C, in dollars, of {what} for n {units}. What is the best interpretation of the number "
        at_base, each_after = f"The cost, in dollars, of a {at.format(n=n0)}", f"The cost, in dollars, of each {unit} after the first {n0}"
        each_first = f"The cost, in dollars, of each of the first {n0} {units}"
        if rng.random() < 0.6:
            return words(rng, prompt + f"{base} in this equation?", at_base,
                         [(f"The cost, in dollars, of a {at.format(n=0)}", f"The equation holds only for n ≥ {n0}, so it does not cover n = 0."), (each_after, f"That is the number 0.{rate:02d}."), (each_first, f"The {base} dollars is one amount for all of the first {n0}, not for each.")],
                         f"When n = {n0}, the part in parentheses is 0 and C = {base}. So ${base} is the cost at exactly {n0} {units}.")
        return words(rng, prompt + f"0.{rate:02d} in this equation?", each_after,
                     [(each_first, f"The rate multiplies n − {n0}, the number past the first {n0}."), (at_base, f"That is the number {base}."), (f"The cost, in dollars, of each {unit}, whatever the value of n", f"The first {n0} are covered by the ${base}. The rate starts after them.")],
                     f"The rate multiplies n − {n0}, which counts only the {units} after the first {n0}.")
    if form in ("empty", "start"):
        t1, gap, r, left = rng.randint(2, 6), rng.randint(2, 6), rng.randrange(20, 95, 5), rng.randint(3, 11)
        t2, v2 = t1 + gap, r * left
        v1 = v2 + r * gap
        thing, unit = rng.choice(_DRAINS)
        stem = f"{thing} at a constant rate. It holds {v1:,} {unit} after {t1} hours and {v2:,} {unit} after {t2} hours. "
        rate = f"The rate is ({v1:,} − {v2:,})/{gap} = {r} per hour. "
        if form == "empty":
            return number(rng, stem + "How many hours after the start will it be empty?", t2 + left,
                          [(left, f"This counts from the second reading. Add the {t2} hours before it."), (t1 + left, f"The last {left} hours start at the second reading, not the first."), (left + gap, "This counts from the first reading."), (t2 + left + gap, f"This adds the {gap} hours between the readings twice."), (2 * t2 + left, f"This counts the first {t2} hours twice.")],
                          rate + f"The remaining {v2:,} takes {v2:,}/{r} = {left} more hours, so it is empty after {t2} + {left} = {t2 + left} hours.", pos=True)
        return number(rng, stem + f"How many {unit} did it hold at the start?", v1 + r * t1,
                      [(v1 + r, "This goes back only one hour."), (v1 + r * gap, f"The first reading was {t1} hours after the start, not {gap}."), (v1 + r * t2, f"Go back {t1} hours from the first reading or {t2} from the second."), (v1 - r * t1, "The amount was larger at the start, not smaller."), (v1 + v2, "This adds the two readings."), (v2 + r * t1, f"Going back {t1} hours starts from the first reading, not the second.")],
                      rate + f"Going back {t1} hours from the first reading adds {r} × {t1} = {r * t1}, which gives {v1:,} + {r * t1} = {v1 + r * t1:,}.", pos=True)
    k = rng.choice((F(3, 2), F(5, 2), F(2), F(3), F(5, 4), F(7, 4), F(4, 3), F(8, 5)))
    x = k.denominator
    same = x * rng.randint(3, 14) * rng.choice((1, 2)) * rng.choice((1, -1))
    b = same * (1 - k)
    u = x * rng.randint(2, 9)
    v = u + x * rng.randint(2, 9)
    fu, fv = k * u + b, k * v + b
    need(same not in (u, v) and abs(fu) < 200)
    return number(rng, f"Two temperature scales, P and Q, are linearly related. A reading of {u} on scale P is {show(fu)} on scale Q, and {v} on scale P is {show(fv)} on scale Q. At what reading do the two scales show the same number?", same,
                  [(-same, "Check the sign when bringing the terms with P together."), (b, "This is the reading on scale Q when scale P shows 0."), (-b, "This has to be divided by the difference of the coefficients."), (F(-b, 1) / k, "This is the reading on scale P when scale Q shows 0."), (b / (1 + k), "The two readings are equal, so subtract the coefficients instead of adding them.")],
                  f"Scale Q rises {show(fv - fu)} for every {v - u} on scale P, so Q = {coef(k, 'P') if k.denominator == 1 else f'({show(k)})P'} {pm(b)}. Setting Q equal to P gives {show(1 - k)} × P = {show(b)}, and P = {show(same)}.")


# ------------------------------------------------------------------- linear inequalities

def li_region(rng, d):
    if rng.random() < 0.6:
        a, c, x0, e, up = rng.randint(2, 9), rng.randint(2, 8), rng.randint(2, 12), nz(rng, -20, 30), rng.choice((1, -1))
        b = e + (a + c) * x0
        y0 = c * x0 + e
        need(abs(y0) > 1 and a != c)
        s, extreme = ("≥", "least") if up > 0 else ("≤", "greatest")
        return number(rng, f"y {s} {lin(-a, b)}\ny {s} {lin(c, e)}\nThe point (x, y) is a solution to the system of inequalities in the xy-plane. What is the {extreme} possible value of y?", y0,
                      [(x0, "This is the x-coordinate of the point where the boundary lines meet."), (b, "This is the y-intercept of the first line, not the corner of the region."), (e, "This is the y-intercept of the second line, which is not in the solution region."), (-y0, "Check the sign when putting x back in."), (a * x0 + e, "This uses the slope of the wrong line."), (y0 - c * up, "One unit back along the second line is outside the region.")],
                      f"The {extreme} y is at the corner of the region, where the lines meet: {lin(-a, b)} = {lin(c, e)} gives {a + c}x = {b - e}, so x = {x0}. Then y = {c} × {x0} {pm(e)} = {show(y0)}.")
    s, c, a, e = rng.randint(2, 6), rng.randint(1, 5), rng.randint(1, 5), nz(rng, -9, 9)
    lo = c * s + e
    gap = rng.randint(5, 14)
    hi = lo + gap
    left, right = rng.choice(((">", "<"), ("≥", "<"), (">", "≤"), ("≥", "≤")))
    count = gap - 1 + (left == "≥") + (right == "≤")
    return number(rng, f"y {left} {lin(c, e)}\ny {right} {lin(-a, hi + a * s)}\nThe point ({s}, y) is a solution to the system of inequalities in the xy-plane, and y is an integer. How many values of y are possible?", count,
                  [(gap - 1, "At least one boundary value is allowed, because its inequality includes equality."), (gap + 1, "At least one boundary value is not allowed, because its inequality is strict."), (gap, "Subtracting the boundary values does not settle whether each one counts."), (gap - 2, "This leaves out a value that satisfies both inequalities."), (gap + 2, "This counts values outside the two boundaries."), (abs(hi), "This is the boundary value of the second inequality.")],
                  f"At x = {s} the inequalities are y {left} {show(lo)} and y {right} {show(hi)}. The integers run from {show(lo + (left == '>'))} to {show(hi - (right == '<'))}, so the number of values is {count}.", pos=True)


def li_constant(rng, d):
    if rng.random() < 0.5:
        k, s, b = nz(rng, -9, 9), nz(rng, -7, 9), nz(rng, -15, 15)
        c = b + k * s
        need(abs(k) > 1 and c and abs(s) > 1)
        given = rng.choice(("≤", "≥"))
        got = given if k > 0 else {"≤": "≥", "≥": "≤"}[given]
        return number(rng, f"In the inequality kx {pm(b)} {given} {show(c)}, k is a constant. The solutions to the inequality are all values of x such that x {got} {show(s)}. What is the value of k?", k,
                      [(-k, f"The inequality sign {'reverses, so k is negative' if k < 0 else 'does not reverse, so k is positive'}."), (F(c + b, s), f"The {show(abs(b))} changes sign when it moves to the other side."), (c - b, f"This is {show(s)}k. Divide it by {show(s)}."), (F(-c - b, s), "Both the constant and the sign of k have gone wrong."), (F(c, s), f"This leaves out the {show(abs(b))}.")],
                      f"The boundary x = {show(s)} makes the two sides equal: {show(s)}k {pm(b)} = {show(c)}, so {show(s)}k = {show(c - b)} and k = {show(k)}. The sign {'reverses because k is negative' if k < 0 else 'keeps its direction because k is positive'}.")
    p, s, q, t, u = rng.randint(2, 6), nz(rng, -5, 9), nz(rng, -12, 12), rng.randint(2, 7), nz(rng, -12, 12)
    k = t * s + u
    need(k and p != t)
    return number(rng, f"{lin(p, q)} > {show(p * s + q)}\n{lin(t, u)} < k\nIn the given system of inequalities, k is a constant. What is the greatest value of k for which the system has no solution?", k,
                  [(t * s - u, f"The {show(abs(u))} has the wrong sign."), (t * s, f"This leaves out the {show(abs(u))}."), (k - 1, "The system has no solution at this value, but a greater value works too."), (k + 1, "At this value the system has solutions."), (s, "This is the boundary for x, not the value of k."), (p * s + q, "This is the right side of the first inequality.")],
                  f"The first inequality gives x > {show(s)}. For every such x, {lin(t, u)} is greater than {t} × {par(s)} {pm(u)} = {show(k)}. So the second inequality can never hold when k ≤ {show(k)}, and the greatest such value is {show(k)}.")


_BUYS = [("A park plans to plant at least {n} trees and shrubs in all. Each shrub costs ${a} and each tree costs ${b}. The budget is ${B:,}.", "trees"),
         ("A school needs at least {n} chairs. Folding chairs cost ${a} each and padded chairs cost ${b} each. It can spend no more than ${B:,}.", "padded chairs"),
         ("A robotics club must order at least {n} sensors. A basic sensor costs ${a} and a precise one costs ${b}. The club has ${B:,} to spend.", "precise sensors"),
         ("A caterer will prepare at least {n} meals. A vegetable plate costs ${a} to make and a fish plate costs ${b}. The most the caterer can spend is ${B:,}.", "fish plates")]
_PLANS = [("A climbing gym", "visit"), ("A parking garage", "day"), ("A recording studio", "session"), ("A pottery workshop", "class")]


def li_context(rng, d):
    form = rng.choice(("mix", "plans", "mean"))
    if form == "mix":
        text, what = rng.choice(_BUYS)
        a, n = rng.randint(4, 18), rng.randint(20, 60)
        b = a + rng.randint(3, 12)
        y = rng.randint(4, n - 6)
        B = a * n + (b - a) * y + rng.randint(1, b - a - 1)
        return number(rng, text.format(n=n, a=a, b=b, B=B) + f" What is the greatest possible number of {what}?", y,
                      [(y + 1, f"Then the least total cost would be ${a * (n - y - 1) + b * (y + 1):,}, which is over the limit."), (n - y, "This is the number of the less expensive kind."), (B // b, f"This many would use up the money before there were {n} in all."), (y - 1, "One more still fits."), ((B - a * n) // b, f"Each change to the more expensive kind adds ${b - a}, not ${b}.")],
                      f"With y of the more expensive kind and {n} in all, {a}({n} − y) + {b}y ≤ {B}. This gives {b - a}y ≤ {B - a * n}, so y ≤ {cents((B - a * n) / (b - a))}. The greatest whole number is {y}.", pos=True)
    if form == "plans":
        place, unit = rng.choice(_PLANS)
        units = unit + ("es" if unit == "class" else "s")
        p, q, a, n = rng.randint(9, 24), rng.randint(3, 8), rng.randint(5, 30), rng.randint(6, 24)
        off = rng.choice((0, rng.randint(1, p - q - 1))) if p - q > 1 else 0
        b = a + (p - q) * (n - 1) + off           # equal at n − 1 when off is 0
        return number(rng, f"{place} offers two plans. Plan A costs ${a} to join and ${p} for each {unit}. Plan B costs ${b} to join and ${q} for each {unit}. What is the least number of {units} for which plan B costs less than plan A?", n,
                      [(n - 1, "At this number the plans cost the same, and plan B has to cost less." if off == 0 else "Plan A is still the cheaper one here."), (n + 1, "Plan B already costs less one sooner."), (math.ceil(F(b, p - q)), f"This leaves out the ${a} that plan A costs to join."), (math.ceil(F(b - a, p)), f"The gap closes by ${p - q} each time, not by ${p}."), (math.ceil(F(b - a, q)), f"Plan A costs ${p} each time as well, so plan B gains only ${p - q}.")],
                      f"Plan B costs less when {b} + {q}n < {a} + {p}n, so {coef(p - q, 'n')} > {b - a}{'' if p - q == 1 else f' and n > {cents((b - a) / (p - q))}'}. The least whole number is {n}.", pos=True)
    n, target = rng.choice((5, 6)), rng.randint(82, 93)
    scores = [rng.randint(68, 98) for _ in range(n - 2)]
    x = n * target - sum(scores) - 100
    need(55 < x < 97 and x != target)
    who = rng.choice(NAMES)
    return number(rng, f"{who} has scores of {', '.join(map(str, scores[:-1]))} and {scores[-1]} on the first {n - 2} of {n} tests. The highest possible score on a test is 100. To finish with a mean of at least {target} on the {n} tests, what is the least score {who} can get on the next test?", x,
                  [(math.ceil(F(n * target - sum(scores), 2)), "This is the mean needed on the last two tests, but the last test could be 100."), (target, "Scoring the target mean on the next test does not settle what the last test must be."), ((n - 1) * target - sum(scores), "This reaches the target one test early, which is not required."), (x + 1, "One point less is still enough."), (x - 1, "With this score, even 100 on the last test leaves the mean too low.")],
                  f"The {n} scores must add to at least {n} × {target} = {n * target}. The first {n - 2} add to {sum(scores)}, and the last test adds at most 100. So the next score is at least {n * target} − {sum(scores)} − 100 = {x}.", pos=True, below=101)


# ------------------------------------------------------------------- systems of linear equations

def sy_count(rng, d):
    if rng.random() < 0.5:
        r, b, c = rng.randint(2, 6) * rng.choice((1, -1)), rng.randint(1, 5), nz(rng, -9, 9)
        k, a = r * b, r * r * b
        none = rng.random() < 0.5
        val = -k if none else k
        return number(rng, f"kx + {a}y = {show(c * r)}\n{coef(b, 'x')} + ky = {show(c)}\nIn the given system of equations, k is a constant. For what value of k does the system have {'no solution' if none else 'infinitely many solutions'}?", val,
                      [(-val, "At this value the two equations describe the same line, so there are infinitely many solutions." if none else "At this value the lines are parallel and different, so there is no solution."), (a * b, "This is the value of k². Take the square root and test both signs."), (-a * b, f"Setting the ratios equal gives k² = {a * b}, which is positive."), (-r if none else r, "This compares only the constants."), (F(a, b), f"The products to compare are k · k and {a} · {b}."), (F(-a, b), f"Multiply {a} by {b}; do not divide.")],
                      f"The lines have the same slope when k · k = {a} · {b}, so k is {show(k)} or {show(-k)}. With {show(k)}, the first equation is {show(r)} times the second, so they are the same line. With {show(-k)}, they are parallel and different. So k = {show(val)}.")
    a, b = rng.sample(range(2, 10), 2)
    need(math.gcd(a, b) == 1)
    b *= rng.choice((1, -1))
    c, t = nz(rng, -30, 30), rng.choice((2, 3, 4, -2, -3))
    w = c * t + rng.choice((-3, -2, -1, 1, 2, 3)) * abs(t)
    need(w)
    std = lambda u, v, right: f"{two(u, v)} = {show(right)}"
    kind = rng.choice(("no solution", "infinitely many solutions", "exactly one solution"))
    opts = {"infinitely many solutions": (std(a * t, b * t, c * t), f"This is the first equation multiplied by {show(t)}, so the two have every solution in common."),
            "no solution": (std(a * t, b * t, w), f"The left side is {show(t)} times the first one but the right side is not, so the lines are parallel and never meet."),
            "exactly one solution": (std(a * t, -b * t, c * t), "This line has a different slope, so the two lines cross once.")}
    if kind == "exactly one solution":
        extra = (std(-a * t, -b * t, w), f"The left side is {show(-t)} times the first one but the right side is not, so the lines are parallel and never meet.")
        need(w + c * t)
    else:
        extra = (std(b * t, a * t, c * t), "Swapping the coefficients changes the slope, so the two lines cross once.")
    return words(rng, f"One of the two equations in a system of linear equations is {std(a, b, c)}. The system has {kind}. Which equation could be the other one?", opts[kind][0], [v for q, v in opts.items() if q != kind] + [extra],
                 {"no solution": f"The lines must be parallel and different. The coefficients in {opts[kind][0]} are {show(t)} times those in the first equation, but {show(w)} is not {show(t)} × {par(c)} = {show(c * t)}.",
                  "infinitely many solutions": f"The two equations must describe one line. Multiplying the first one by {show(t)} gives {opts[kind][0]}.",
                  "exactly one solution": f"The lines must have different slopes. The slope of the first line is {show(F(-a, b))}, and the slope of {opts[kind][0]} is {show(F(a, b))}."}[kind])


def sy_coefficients(rng, d):
    a, b, s, t = nz(rng, -7, 9), nz(rng, -7, 9), rng.randint(2, 6), nz(rng, -5, 6)
    m1, m2 = a * s + b * t, b * s - a * t
    need(a != b and a + b and s != abs(t) and m1 and m2 and abs(a) > 1 and abs(b) > 1)
    first = f"ax + by = {show(m1)}\nbx − ay = {show(m2)}\nThe solution to the given system of equations is ({s}, {show(t)}), where a and b are constants. "
    made = f"Put the solution in: {two(s, t, 'a', 'b')} = {show(m1)} and {two(s, -t, 'b', 'a')} = {show(m2)}. "
    if rng.random() < 0.5:
        return number(rng, first + "What is the value of a + b?", a + b,
                      [(a - b, "This is a − b."), (b - a, "This is b − a."), (a * b, "This is the product of a and b."), (a, "This is a alone."), (b, "This is b alone."), (m1 + m2, "This adds the two right sides before solving for a and b.")],
                      made + f"Solving this system gives a = {show(a)} and b = {show(b)}, so a + b = {show(a + b)}.")
    return number(rng, first + "What is the value of a?", a,
                  [(b, "This is the value of b."), (-a, "Check the signs when eliminating b."), (F(m1 + m2, s), "Adding the equations does not remove b."), (F(m1, s), "This leaves out the term with b."), (F(-m2, t), "This leaves out the term with b."), (a + b, "This is a + b.")],
                  made + f"Solving this system gives b = {show(b)} and a = {show(a)}.")


_GROUPS = [("Two choirs, North and South,", "singers", "the North choir", "North", "South"), ("Two farms, East and West,", "goats", "the East farm", "East", "West"),
           ("Two schools, Hill and River,", "students", "the Hill school", "Hill", "River"), ("Two running clubs, Harbor and Forest,", "members", "the Harbor club", "Harbor", "Forest")]
_PRICES = [("At a farm stand, {a} melons and {b} baskets of plums cost ${m}, while {c} melons and {e} baskets of plums cost ${n}.", "{u} melons and {v} baskets of plums"),
           ("A photo shop charges ${m} for {a} large prints and {b} small prints, and ${n} for {c} large prints and {e} small prints.", "{u} large prints and {v} small prints"),
           ("A family paid ${m} for {a} adult and {b} child tickets to a fair. Their neighbors paid ${n} for {c} adult and {e} child tickets.", "{u} adult and {v} child tickets")]


def sy_context(rng, d):
    if rng.random() < 0.5:
        text, unit, first, one, other = rng.choice(_GROUPS)
        p, q = rng.choice((10, 20, 25, 30, 40, 50)), rng.choice((10, 20, 25, 30, 40))
        A, B = rng.randrange(40, 320, 20), rng.randrange(40, 320, 20)
        up, down = F(A * (100 + p), 100), F(B * (100 - q), 100)
        need(A != B and up.denominator == down.denominator == 1 and up != B and A + B != up + down)
        return number(rng, f"{text} had {A + B} {unit} in all last year. This year {one} has {p}% more than last year and {other} has {q}% fewer, and together they have {up + down}. How many {unit} does {first} have this year?", up,
                      [(A, "This is last year's number."), (down, f"This is this year's number for {other}."), (B, f"This is last year's number for {other}."), (F((A + B) * (100 + p), 100), f"The {p}% applies to {first} alone, not to both together."), (A + F(p * B, 100), f"This takes {p}% of the number for {other}."), (F(A * (100 - q), 100), "This applies the percent that belongs to the other group.")],
                      f"Let x and y be last year's numbers. Then x + y = {A + B} and {dec(1 + p / 100)}x + {dec(1 - q / 100)}y = {up + down}. Substituting {A + B} − x for y gives x = {A}. This year's number is {dec(1 + p / 100)} × {A} = {up}.", pos=True, whole=True)
    text, wants = rng.choice(_PRICES)
    a, b, c, e = (rng.randint(2, 6) for _ in range(4))
    u, v, x, y = rng.randint(2, 7), rng.randint(2, 7), rng.randint(5, 18), rng.randint(2, 12)
    need(a * e != b * c and u * e != v * c and u * b != v * a and x != y and u != v and (u, v) != (a + c, b + e))
    M, n = a * x + b * y, c * x + e * y
    need(M != n)
    return number(rng, text.format(a=a, b=b, c=c, e=e, m=M, n=n) + f" At the same prices, how much, in dollars, do {wants.format(u=u, v=v)} cost?", u * x + v * y,
                  [(v * x + u * y, "This swaps the two prices."), (u * x, "This leaves out the second item."), (M + n, "This is the total of the two purchases."), ((u + v) * x, "This uses the first price for both items."), ((u + v) * y, "This uses the second price for both items."), (u * x + v * y + x, "This counts one too many of the first item."), (u * x + v * y - y, "This counts one too few of the second item.")],
                  f"Solving {a}x + {b}y = {M} and {c}x + {e}y = {n} gives x = {x} and y = {y}. Then {u} × {x} + {v} × {y} = {u * x + v * y}.", pos=True)


# ------------------------------------------------------------------- linear word problems

_PACE = ["{who} planned to read {a} pages of a novel each day. After {d} days {who} began to read {b} pages a day and finished {e} earlier than planned. How many pages long is the novel?",
         "A crew planned to lay {a} meters of pipe each day. After {d} days it began to lay {b} meters a day and finished {e} ahead of the plan. How many meters of pipe did the crew lay in all?",
         "A knitting mill planned to make {a} scarves each day for an order. After {d} days it began to make {b} a day and filled the order {e} early. How many scarves were in the order?"]
_CHASE = [("A freight train", "A passenger train"), ("A truck", "A car"), ("A bus", "A van")]


def wp_pace(rng, d):
    form = rng.choice(("early", "catch", "round"))
    who = rng.choice(NAMES)
    if form == "early":
        a = rng.randrange(10, 60, 2)
        b, days, e = a + rng.randrange(2, 30, 2), rng.randint(2, 9), rng.randint(1, 6)
        rest = F(b * e, b - a)
        need(rest.denominator == 1 and e + 1 < rest <= 30)
        total = a * (days + rest)
        return number(rng, rng.choice(_PACE).format(who=who, a=a, b=b, d=days, e=f"{e} day{'s' if e > 1 else ''}"), total,
                      [(a * rest, f"This leaves out what was done in the first {days} days."), (a * (days + rest - e), "This keeps the slower rate to the end."), (b * (days + rest - e), "This uses the faster rate for the whole time."), (a * days + b * rest, f"At the faster rate the rest did not take the full {show(rest)} days."), (b * (days + rest), "This uses the faster rate over the planned time.")],
                      f"Let n be the number of days planned for the rest. The rest is the same amount either way: {a}n = {b}(n − {e}), so {b - a}n = {b * e} and n = {show(rest)}. In all, {a} × ({days} + {show(rest)}) = {show(total)}.", pos=True)
    if form == "catch":
        slow, late = rng.randrange(30, 60, 5), rng.choice((1, 2, 3))
        fast = slow + rng.choice((5, 10, 15, 20, 25))
        t = F(slow * late, fast - slow)
        need(t.denominator == 1 and t > 1 and fast * t <= 600)
        a, b = rng.choice(_CHASE)
        return number(rng, f"{a} leaves a town at {slow} miles per hour. {b} leaves the same town {late} hour{'s' if late > 1 else ''} later at {fast} miles per hour and follows the same route. How many miles from the town does the second one catch up with the first?", fast * t,
                      [(t, "This is the number of hours that the second one travels."), (slow * t, f"The first one travels {late} more hour{'s' if late > 1 else ''} than this counts."), (slow * late, "This is the first one's lead when the second one leaves."), (fast * (t + late), "The second one travels for less time than the first."), (F(slow + fast, 2) * t, "Each one keeps its own speed; the mean of the speeds is not needed."), ((slow + fast) * late, "Both go the same way, so the gap closes at the difference of the speeds, not at their sum."), (fast * F(fast * late, fast - slow), f"The first one gets its lead at {slow} miles per hour, not at {fast}.")],
                      f"When the second one leaves, the first is {slow * late} miles ahead. The gap closes at {fast} − {slow} = {fast - slow} miles per hour, so it takes {slow * late}/{fast - slow} = {show(t)} hours. The distance is {fast} × {show(t)} = {show(fast * t)}.", pos=True)
    u, v = rng.sample(range(20, 81, 4), 2)
    T = rng.randint(2, 9)
    D = F(T * u * v, u + v)
    need(D.denominator == 1)
    return number(rng, f"{who} drives from a warehouse to a dock at {u} kilometers per hour and returns by the same route at {v} kilometers per hour. The two trips take {T} hours in all. How many kilometers is it from the warehouse to the dock?", D,
                  [(2 * D, "This is the distance there and back."), (F(D, 2), "The equation already counts the two trips one by one, so nothing is halved."), (F(T * (u + v), 4), "The two trips take different times, so the mean of the speeds does not apply."), (F(T * (u + v), 2), "This uses the mean of the speeds and counts both trips."), (F(T * max(u, v), 2), "This gives half of the time to the faster trip."), (F(T * min(u, v), 2), "This gives half of the time to the slower trip.")],
                  f"If the distance is x, then x/{u} + x/{v} = {T}. Multiplying by {u * v} gives {u + v}x = {T * u * v}, so x = {show(D)}.", pos=True)


_THINGS = [("trading cards", "cards"), ("marbles", "marbles"), ("seed packets", "packets"), ("raffle tickets", "tickets"), ("postcards", "postcards")]


def wp_parts(rng, d):
    x, y, z = rng.sample(NAMES, 3)
    thing, short = rng.choice(_THINGS)
    if rng.random() < 0.5:
        k, u, g = rng.choice((2, 3, 4, 5)), rng.randint(9, 48), rng.randint(3, 25)
        A, B = u + g, k * u - g
        need(B > 5 and A != B)
        return number(rng, f"{x} and {y} have {A + B} {thing} altogether. If {x} gives {g} of them to {y}, then {y} will have {WORD[k]} as many as {x} has left. How many {short} does {x} have now, before giving any away?", A,
                      [(u, f"This is what {x} has left after giving {g} away."), (u - g, f"Add the {g} back to what {x} has left; do not subtract it again."), (B, f"This is the number that {y} has."), (k * u, f"This is what {y} would have afterward."), (F(A + B, k) + g, f"The total is split into {k + 1} equal parts, not {k}.")],
                      f"Afterward the {A + B} {short} split into {k + 1} equal parts, 1 for {x} and {k} for {y}. Each part is {A + B}/{k + 1} = {u}. Before giving {g} away, {x} has {u} + {g} = {A}.", pos=True, whole=True)
    k, b, p, way = rng.choice((2, 3, 4)), rng.randint(8, 45), rng.randint(2, 15), rng.choice((1, -1))
    a = k * b + way * p
    c = F(a + b, 2)
    need(c.denominator == 1 and a > b)
    total, rest = a + b + c, a + b
    return number(rng, f"{x}, {y} and {z} collected {total} {thing} in all. {x} collected {p} {'more' if way > 0 else 'fewer'} than {WORD[k]} as many as {y}. The number that {z} collected is the mean of the other two numbers. How many {short} did {x} collect?", a,
                  [(b, f"This is the number for {y}."), (c, f"This is the number for {z}."), (k * b, f"This leaves out the {p} {'more' if way > 0 else 'fewer'}."), (k * b - way * p, f"The {p} is on the wrong side."), (F(total, 3) + p, "The three numbers are not nearly equal; write an equation for them."), (F(k * total, k + 2), f"This leaves the {p} and part of {z}'s share out of the equation.")],
                  f"The mean of the other two is a third of the total, {show(c)}, so {x} and {y} have {rest} together. If {y} has n, then n + {k}n {pm(way * p)} = {rest}, so n is {b}. {x} has {k} × {b} {pm(way * p)} = {a}.", pos=True, whole=True)


_TIERS = [("A phone plan charges ${F} a month for up to {n} gigabytes of data and ${c} for each gigabyte beyond that. In March {who} paid ${X}. In April {who} used {w} as many gigabytes as in March.", "gigabytes", "for April"),
          ("A courier charges ${F} to deliver a load of up to {n} pounds and ${c} for each pound beyond that. The cost of {who}'s first delivery was ${X}. The second delivery was {w} as many pounds.", "pounds", "of the second delivery"),
          ("A museum charges ${F} for a party of up to {n} guests and ${c} for each guest beyond that. The cost of {who}'s first party was ${X}. The second party had {w} as many guests.", "guests", "of the second party")]


def wp_tiers(rng, d):
    text, unit, which = rng.choice(_TIERS)
    n0, c, over, w, fee = rng.randrange(10, 60, 5), rng.randint(2, 6), rng.randint(3, 20), rng.choice((2, 3)), rng.randrange(20, 80, 5)
    u, X = n0 + over, fee + c * over
    val = fee + c * (w * u - n0)
    need(unit != "gigabytes" or val <= 250)                                   # a phone bill
    return number(rng, text.format(F=fee, n=n0, c=c, X=X, who=rng.choice(NAMES), w=WORD[w]) + f" What was the cost, in dollars, {which}?", val,
                  [(w * X, f"The number of {unit} is multiplied, not the cost."), (fee + c * w * over, f"This multiplies only the {unit} past the first {n0}."), (fee + c * w * u, f"The first {n0} are covered by the ${fee}."), (c * (w * u - n0), f"This leaves out the ${fee}."), (w * fee + c * (w * u - n0), f"The ${fee} is charged only once.")],
                  f"The first time, ({X} − {fee})/{c} = {over} {unit} were extra, so there were {n0} + {over} = {u}. The second time there were {w} × {u} = {w * u}, and {w * u} − {n0} = {w * u - n0} were extra. The cost was {fee} + {c} × {w * u - n0} = {val}.", pos=True)


# ------------------------------------------------------------------- absolute value

def ab_constants(rng, d):
    a = rng.choice((1, 2, 3, 4, 5))
    s1, s2 = sorted(rng.sample([v for v in range(-12, 16) if v], 2))
    p, q = F(a * (s1 + s2), 2), F(a * (s2 - s1), 2)
    need(p.denominator == 1 and q.denominator == 1 and p and q > 1 and p + q)
    ax = coef(a, "x")
    if rng.random() < 0.5:
        return number(rng, f"The solutions to the equation |{ax} − p| = q, where p and q are constants, are {show(s1)} and {show(s2)}. What is the value of p + q?", p + q,
                      [(p - q, "This is p − q."), (s2 if a > 1 else s2 - s1, f"This is the greater value of x. Multiply it by {a}." if a > 1 else "This is the distance between the solutions."), (p + 2 * q, "The two solutions lie on opposite sides of the middle, so q goes with half of the distance between them."), (s1 + s2, "This is the sum of the solutions."), (2 * p + q, "The middle is half the sum of the solutions."), (q - p, "The sign of p is wrong: the expression inside is zero midway between the solutions.")],
                      f"The solutions make {ax} equal to p − q and p + q. The greater solution, {show(s2)}, goes with p + q. So p + q = {show(p + q)}." if a == 1 else f"The solutions make {ax} equal to p − q and p + q. The greater solution, {show(s2)}, goes with p + q. So p + q = {a} × {par(s2)} = {show(p + q)}.")
    return number(rng, f"In the equation |{ax} − p| = q, p and q are constants. The solutions to the equation are {show(s1)} and {show(s2)}. What is the value of p?", p,
                  [(q, "This is the value of q."), (a * (s1 + s2), "The middle is half the sum of the solutions."), (-p, "The expression inside is zero midway between the solutions, so p has the sign of the middle value."), (F(s1 + s2, 2), f"This is midway between the solutions. Multiply it by {a}."), (a * s2, "This is p + q."), (a * s1, "This is p − q.")],
                  f"The expression inside is 0 midway between the solutions, at x = {show(F(s1 + s2, 2))}. So p = {show(p)}." if a == 1 else f"The expression inside is 0 midway between the solutions, at x = {show(F(s1 + s2, 2))}. So p = {a} × {par(F(s1 + s2, 2))} = {show(p)}.")


def ab_check(rng, d):
    """|px + b| = rx + c. With p > r = 1 both cases give a solution or neither does; with p = 1 < r
    exactly one does; the first kind is tried twice as often because half of its draws fail."""
    a, x1, x2 = rng.choice((2, 3, 4, 5)), nz(rng, -12, 14), nz(rng, -12, 14)
    p, r = rng.choice(((a, 1), (a, 1), (1, a)))
    c = F(p * (x1 - x2) - r * (x1 + x2), 2)
    b = r * x1 + c - p * x1
    need(abs(x1) != abs(x2) and c.denominator == 1 and b and c and max(abs(b), abs(c)) < 50)
    side = lambda x: r * x + c
    ok = [x for x in (x1, x2) if side(x) > 0]
    need(ok)
    one = lambda x: f"x = {show(x)} only"
    both = lambda x, y: f"x = {show(min(x, y))} and x = {show(max(x, y))}"

    def alone(x, other):
        return f"x = {show(other)} is a solution too." if len(ok) == 2 else f"At x = {show(x)} the right side is {show(side(x))}, and an absolute value cannot be negative."
    right = both(x1, x2) if len(ok) == 2 else one(ok[0])
    options = [(one(x1), alone(x1, x2)), (one(x2), alone(x2, x1)), (both(x1, x2), "One of these makes the right side negative, so it is not a solution."), (both(-x1, -x2), "These have the wrong signs.")]
    checks = " and ".join(f"{show(side(x))} at x = {show(x)}" for x in sorted((x1, x2)))
    left, rhs = lin(p, b), lin(r, c)
    return words(rng, f"Which choice gives all the solutions to the equation |{left}| = {rhs}?", right, [o for o in options if o[0] != right],
                 f"The case {left} = {rhs} gives x = {show(x1)}, and the case {left} = −({rhs}) gives x = {show(x2)}. An absolute value is never negative. The right side is {checks}, so {'both values work' if len(ok) == 2 else 'only one of the values works'}.")


# a place, then what its middle temperature and the distance from it to the ends may be (°F)
_ROOMS = [("a greenhouse", (68, 77, 86), (9, 18)), ("a reptile tank", (77, 86, 95), (9, 18)), ("an attic", (59, 68, 77, 86), (9, 18, 27)), ("a garage", (41, 50, 59, 68, 77), (9, 18, 27)),
          ("a hayloft", (41, 50, 59, 68, 77), (9, 18, 27)), ("a parked car", (59, 68, 77, 86), (18, 27, 36)), ("a desert camp", (59, 68, 77, 86), (18, 27, 36))]


def ab_graph(rng, d):
    if rng.random() < 0.6:
        a, h, k, r, side = rng.choice((-4, -3, -2, 2, 3, 4)), nz(rng, -7, 9), nz(rng, -12, 12), rng.randint(1, 5), rng.choice((1, -1))
        s, u = h + side * r, h - side * rng.randint(1, 8)
        v, val = k + a * r, k + a * abs(u - h)
        need(abs(u - h) != r and val)
        return number(rng, f"The function f is defined by f(x) = a|x − h| + k, where a, h and k are constants. In the xy-plane, the graph of y = f(x) has its vertex at ({show(h)}, {show(k)}) and passes through the point ({show(s)}, {show(v)}). What is the value of f({show(u)})?", val,
                      [(k - a * abs(u - h), f"The point ({show(s)}, {show(v)}) shows that the graph opens {'upward' if a > 0 else 'downward'}."), (a * abs(u - h), f"This leaves out the {show(k)} from the vertex."), (k + abs(u - h), f"This leaves out the {show(a)} that multiplies the absolute value."), (k + a * abs(u + h), f"The distance is measured from x = {show(h)}."), (v + (v - k) // r * side * (u - s), "The graph turns at the vertex. This follows a straight line through it.")],
                      f"Between the vertex and ({show(s)}, {show(v)}) the graph changes by {show(a * r)} over a distance of {r}, so a = {show(a)}. The distance from {show(h)} to {show(u)} is {abs(u - h)}, so f({show(u)}) = {show(a)} × {abs(u - h)} {pm(k)} = {show(val)}.")
    what, mids, spreads = rng.choice(_ROOMS)
    f0, e = rng.choice(mids), rng.choice(spreads)
    C, t = 5 * (f0 - 32) // 9, 5 * e // 9
    low = rng.random() < 0.5
    sign, end = (-1, "lowest") if low else (1, "highest")
    val = C + sign * t
    return number(rng, f"In one day the lowest and highest temperatures in {what}, in degrees Fahrenheit, were the two solutions to |F − {f0}| = {e}. A temperature of F degrees Fahrenheit is (5/9)(F − 32) degrees Celsius. What was the {end} temperature, in degrees Celsius?", val,
                  [(f0 + sign * e, "This is still in degrees Fahrenheit."), (C, f"This is the temperature midway between the two, {f0} degrees Fahrenheit."), (C - sign * t, f"This is the {'highest' if low else 'lowest'} temperature."), (C + 2 * sign * t, f"The temperatures lie {t} Celsius degrees from the middle one."), (C + sign * e, f"A difference of {e} Fahrenheit degrees is only {t} Celsius degrees.")],
                  f"The {'lesser' if low else 'greater'} solution is F = {f0} {'−' if low else '+'} {e} = {f0 + sign * e}. In Celsius it is (5/9)({f0 + sign * e} − 32) = {show(val)}.")
