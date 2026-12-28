"""Families that fill gaps in the SAT and ACT blueprints.

* ``nonlinear_equations`` — rational and radical equations, line–parabola
  systems, rational expressions (SAT Advanced Math; ACT algebra).
* ``statistical_inference`` — margin of error, estimating from a sample, what a
  study's design lets you conclude (SAT Problem-Solving & Data Analysis).
* ``matrices_vectors`` — matrix arithmetic, determinants and vectors (ACT
  Number & Quantity).

Text families bring four distractors so they work with the ACT's five choices.
"""
from __future__ import annotations

from math import gcd, lcm

from .ap_core import Degenerate, F, coef, m, nz, num, pick, poly, retrying, sg, table_of, text
from .rw_gen import by_length
from .util import bracket, count, factor, plugged, shifted


# --------------------------------------------------------------------------- #
# nonlinear_equations
# --------------------------------------------------------------------------- #
def _num(rng, prompt, val, wrong, **kw):
    """ap_core.num with only the family's own wrong answers: numbers that leave fewer than the
    four that the ACT needs are drawn again, so none is filled in with a chance number."""
    if len({F(v) for v, _ in wrong} - {F(val)}) < 4:
        raise Degenerate("too few different wrong answers")
    return num(rng, prompt, val, wrong, **kw)


@retrying
def ne_rational(rng, d):
    """Solve rational equations (watching for extraneous roots)."""
    b = nz(rng, -6, 6)
    sub, tags = "rational_equations", ["rational-equation"]
    if d == "easy":
        c, q = rng.choice([v for v in range(-5, 6) if abs(v) > 1]), nz(rng, -6, 6)
        a, val = c * q, b + q
        return _num(rng, f"What value of x satisfies {m(a)}/{factor(-b)} = {m(c)}?", val,
                   [(q, f"This is the value of {shifted(-b)}, not of x."), (q - b, f"{shifted(-b)} = {m(q)} is right, but the last step went the wrong way: {'add' if b > 0 else 'subtract'} {abs(b)}."),
                    (F(a + b, c), f"The {m(c)} multiplies the whole denominator, not only x."), (a * c + b, f"To undo the division, divide {m(a)} by {m(c)}; do not multiply."),
                    (b, "This value makes the denominator zero.")],
                   sub=sub, tags=tags, why=f"Multiply by the denominator and divide by {m(c)}: {shifted(-b)} = {m(a)}/{bracket(c)} = {m(q)}, so x = {m(val)}.")
    if d == "medium":
        c = rng.choice([2, 3, 4, -2, -3])
        x = rng.choice([v for v in range(-8, 9) if v not in (b, 0)])
        a = c * (x - b) - x
        left, right = coef(c - 1, "x"), a + c * b
        return _num(rng, f"What value of x satisfies {factor(a)} / {factor(-b)} = {m(c)}?", x,
                   [(F(a + b, c - 1), f"The {m(c)} multiplies both terms of {shifted(-b)}, not only x."), (-x, f"A sign was lost on the way to {left} = {m(right)}."),
                    (right, f"This is the value of {left}. Divide by {m(c - 1)} as well."), (F(right, c + 1), f"Take x away from {coef(c, 'x')}; do not add it."),
                    (b, "This value makes the denominator zero.")],
                   sub=sub, tags=tags,
                   why=f"{shifted(a)} = {coef(c, factor(-b))} gives {left} = {m(right)}{'' if c == 2 else f', so x = {m(x)}'}.")
    a = nz(rng, -7, 7)
    r = rng.choice([v for v in range(-6, 7) if v not in (a, -a, 0)])
    # x²/(x − a) = (px + q)/(x − a) with roots a (extraneous) and r
    p, q = a + r, -a * r
    if abs(a) == 1:
        raise Degenerate("one of the wrong answers is the right one")
    return _num(rng, f"What is the solution of x²/{factor(-a)} = ({poly([p, q])})/{factor(-a)}?", r,
               [(a, "This solves the equation without its denominators, but it makes both denominators zero."), (-r, f"The factor {factor(-r)} is zero at {m(r)}, not at {m(-r)}."),
                (p, f"This is {m(a)} + {bracket(r)}, the sum of the two candidates. Only one of them is a solution."),
                (q, "This is the constant term on the right side, not a solution."), (-a, f"This does not solve x² = {poly([p, q])}. Check the signs of the factors.")],
               sub=sub, tags=[*tags, "extraneous"],
               why=f"The numerators must be equal: {poly([1, -p, -q])} = 0, or {factor(-a)}{factor(-r)} = 0. But x = {m(a)} makes "
                   f"the denominators zero, so the only solution is x = {m(r)}.")


@retrying
def ne_radical(rng, d):
    """Solve radical equations."""
    sub, tags = "radical_equations", ["radical-equation"]
    if d == "easy":
        b, a = rng.randint(3, 9), nz(rng, -9, 12)
        val, undo = b * b - a, f"{'subtract' if a > 0 else 'add'} {abs(a)}"
        return _num(rng, f"What value of x satisfies √{factor(a)} = {b}?", val,
                   [(b - a, f"Square both sides before you {undo}."), (b * b + a, f"{shifted(a)} = {b * b} is right, but the last step went the wrong way: {undo}."),
                    (b * b, f"This is the value of {shifted(a)}, not of x."), (2 * b - a, f"The square of {b} is {b * b}, not {2 * b}."),
                    ((b - a) ** 2, f"The {abs(a)} is under the root too, so square both sides before you {undo}.")],
                   sub=sub, tags=tags, why=f"Squaring gives {shifted(a)} = {b * b}, so x = {m(val)}.")
    if d == "medium":
        # √(x + k) = x − c with roots r (valid, r ≥ c) and s (extraneous, s < c). r is at least two
        # above c: one above would make s = c, and x = c is a real solution (both sides are 0).
        c, over = nz(rng, -6, 8), rng.randint(2, 6)
        # (x − c)² = x + k must hold at r and s: sum of roots = 2c + 1 -> s = 2c + 1 − r
        r, s, k = c + over, c + 1 - over, over * over - c - over
        side = shifted(-c)
        return _num(rng, f"What is the solution of √{factor(k)} = {side}?", r,
                    [(s, f"Squaring gives this candidate too, but it makes the right side {m(s - c)}, and a square root is never negative."),
                     (c, f"At x = {m(c)} the right side is 0, but the left side is √{c + k}."), (r + s, f"This is {m(s)} + {bracket(r)}, the sum of the two candidates. Only one of them is a solution."),
                     (r * s, "This is the constant term of the quadratic, not a solution."), (-r, f"The factor {factor(-r)} is zero at {m(r)}, not at {m(-r)}.")],
                    sub=sub, tags=[*tags, "extraneous"],
                    why=f"Squaring gives {poly([1, -(2 * c + 1), c * c - k])} = 0, with candidates {m(s)} and {m(r)}. Only x = {m(r)} "
                        f"makes the right side positive, and it checks: √{over * over} = {over}.")
    # √(ax + b) = x − c: squared, x² − (2c + a)x + (c² − b) = 0, with candidates lo and hi. How many
    # solutions there are is drawn first; the numbers are drawn again until they give that many.
    right = rng.choice(["Zero", "Exactly one", "Exactly two"])
    if right == "Zero" and rng.random() < 0.5:              # the quadratic has no real roots
        gap = 0
        while not 0 < gap <= 60:
            a, b, c = rng.randint(1, 6), nz(rng, -40, 12), rng.randint(-5, 6)
            gap = 4 * (c * c - b) - (2 * c + a) ** 2
        squared = poly([1, -(2 * c + a), c * c - b])
        none = f"Squaring gives {squared} = 0, whose discriminant is negative, so there are no candidates."
        notes = {"Exactly one": none, "Exactly two": none}
        why = f"Squaring gives {squared} = 0. Its discriminant, {(2 * c + a) ** 2} − {4 * (c * c - b)}, is negative, so no real value of x works."
    else:
        a = b = above = 0
        while not (1 <= abs(a) <= 6 and b and above == ["Zero", "Exactly one", "Exactly two"].index(right)):
            c = rng.randint(-5, 6)
            lo, hi = sorted(rng.sample([v for v in range(c - 6, c + 8) if v != c], 2))
            a, b, above = lo + hi - 2 * c, c * c - lo * hi, (lo > c) + (hi > c)
        side = lambda x: f"x = {m(x)} makes the right side {m(x - c)}"
        checks = lambda x: f"x = {m(x)} checks: √{(x - c) ** 2} = {x - c}"
        start = f"Squaring gives {poly([1, -(lo + hi), lo * hi])} = 0, with candidates {m(lo)} and {m(hi)}."
        notes, end = {
            "Zero": ({"Exactly one": f"Both candidates, {m(lo)} and {m(hi)}, make the right side negative.",
                      "Exactly two": f"Squaring gives two candidates, {m(lo)} and {m(hi)}, but both make the right side negative."},
                     f"But {side(lo)} and {side(hi).replace(' the right side', ' it')}, and a square root is never negative."),
            "Exactly one": ({"Zero": f"One candidate does check: with x = {m(hi)}, √{(hi - c) ** 2} = {hi - c}.",
                             "Exactly two": f"Squaring gives two candidates, but {side(lo)}, and a square root is never negative."},
                            f"But {side(lo)}, which a square root cannot equal. Only {checks(hi)}."),
            "Exactly two": ({"Zero": f"Both candidates, {m(lo)} and {m(hi)}, check.",
                             "Exactly one": f"Both candidates, {m(lo)} and {m(hi)}, make the right side positive, so neither is ruled out."},
                            f"Both work: x = {m(lo)} gives √{(lo - c) ** 2} = {lo - c}, and x = {m(hi)} gives √{(hi - c) ** 2} = {hi - c}.")}[right]
        why = f"{start} {end}"
    inside = poly([a, b]) if a > 0 or b < 0 else f"{m(b)} − {coef(-a, 'x')}"
    wrong = [(t, notes[t]) for t in ("Zero", "Exactly one", "Exactly two") if t != right]
    return text(rng, f"How many real solutions does √({inside}) = {shifted(-c)} have?", right,
                [*wrong, ("Infinitely many", "Squaring gives a quadratic equation, so at most two values of x can work."),
                 ("Exactly three", "Squaring gives a quadratic equation, which has at most two solutions.")],
                sub=sub, tags=[*tags, "extraneous"], why=why)


@retrying
def ne_system(rng, d):
    """Line–parabola systems."""
    r1, r2 = sorted(rng.sample(range(-5, 7), 2))
    mm, k = nz(rng, -4, 4), rng.randint(-6, 6)
    b, c = mm - (r1 + r2), r1 * r2 + k          # x² + bx + c = mx + k at r1, r2
    quad, line = poly([1, b, c]), poly([mm, k])
    sub, tags = "nonlinear_systems", ["systems", "quadratic"]
    if d == "easy":
        pair = lambda u, v: " and ".join(m(n) for n in sorted((u, v)))
        if not r1 * r2 or r1 + r2 == 0:
            raise Degenerate("a wrong pair would be the right one")
        found, out = {frozenset((r1, r2))}, []
        for (u, v), note in (((-r1, -r2), f"The factors are {factor(-r1)} and {factor(-r2)}. The first is zero at {m(r1)}, not at {m(-r1)}."),
                             ((mm * r1 + k, mm * r2 + k), "These are the y-coordinates of the two points."),
                             ((r1 + r2, r1 * r2), "These are the sum and the product of the two x-coordinates."),
                             ((r1, -r2), f"The factor {factor(-r2)} is zero at {m(r2)}, not at {m(-r2)}."),
                             ((-r1, r2), f"The factor {factor(-r1)} is zero at {m(r1)}, not at {m(-r1)}.")):
            if u != v and frozenset((u, v)) not in found:
                found.add(frozenset((u, v)))
                out.append((pair(u, v), note))
        if len(out) < 4:
            raise Degenerate("two wrong pairs are the same")
        return text(rng, f"The graphs of y = {quad} and y = {line} intersect at two points. What are the "
                         f"x-coordinates of those points?", pair(r1, r2), out, sub=sub, tags=tags,
                    why=f"Setting them equal gives {poly([1, -(r1 + r2), r1 * r2])} = 0, or {factor(-r1)}{factor(-r2)} = 0, so x = {m(r1)} or x = {m(r2)}.")
    if d == "medium":
        y = mm * r2 + k
        return _num(rng, f"The system y = {quad} and y = {line} has two solutions (x, y). What is the value of y "
                        f"at the solution with the greater x-value?", y,
                   [(mm * r1 + k, f"This is y at the other solution, where x = {m(r1)}."), (r2, "This is the x-value. The question asks for y."),
                    (-mm * r2 + k, f"This is y at x = {m(-r2)}. The factor {factor(-r2)} is zero at {m(r2)}."),
                    (mm * r2, f"This is {coef(mm, 'x')} at x = {m(r2)}, without the {m(k)}."), (r1, "This is the smaller x-value. The question asks for y at the greater one."),
                    *([(mm + r2 + k, f"The {m(mm)} multiplies x; it is not added.")] if mm != 1 else [])],
                   sub=sub, tags=tags,
                   why=f"Setting them equal gives {poly([1, -(r1 + r2), r1 * r2])} = 0, so x = {m(r1)} or x = {m(r2)}. "
                       f"At x = {m(r2)}, y = {m(y) if (mm, k) == (1, 0) else f'{plugged([mm, k], r2)} = {m(y)}'}.")
    # y = x² + bx + c and y = mm·x + k meet once when (b − mm)² = 4(c − k)
    t, b, c = nz(rng, -5, 5), rng.choice([0, nz(rng, -6, 6)]), rng.choice([0, nz(rng, -9, 9)])
    mm = b - 2 * t
    if not mm:
        raise Degenerate("the line is horizontal")
    val, square = c - t * t, 4 * t * t
    moved, test = poly([1, 2 * t, 0]), f"{square} − 4({m(c)} − k)" if c else f"{square} + 4k"
    return _num(rng, f"For what value of k does the line y = {coef(mm, 'x')} + k intersect the parabola y = {poly([1, b, c])} at "
                    f"exactly one point?", val,
               [(c + t * t, f"The discriminant, {test}, is not zero for this k. Check the sign of k."),
                (-t, "This is the x-coordinate of the point where they meet, not k."), (c - square, f"Divide {square} by 4 as well."),
                (c - F(b * b, 4), "This is the y-coordinate of the vertex. Only a horizontal line meets the parabola once there."),
                (c, f"With this k the equation is {moved} = 0, which has two solutions."), (c - abs(t), f"The square of {2 * abs(t)} is {square}, not {4 * abs(t)}.")],
               sub=sub, tags=["systems", "discriminant"],
               why=f"Setting them equal gives {moved} {f'+ ({m(c)} − k)' if c else '− k'} = 0. It has one solution when the discriminant "
                   f"is zero: {test} = 0, so k = {m(val)}.")


def ne_expressions(rng, d):
    """Equivalent rational expressions. The wrong answers come in shorter and longer forms
    than the right one (rw_gen.by_length), so the right one is not picked by its size."""
    sub, tags = "rational_expressions", ["rational-expression"]
    if d == "easy":
        a, lead = rng.choice([v for v in range(-9, 10) if abs(v) > 1]), rng.choice([1, 1, 2, 3, 4])
        while gcd(a, lead) > 1:
            a = rng.choice([v for v in range(-9, 10) if abs(v) > 1])
        x, x2, size = coef(lead, "x"), coef(lead * lead, "x²"), abs(a)
        right = f"{x} {sg(a)}"
        gone, left = f"({x} {sg(-a)})", f"({x} {sg(a)})"
        wrong = [(f"{x} {sg(-a)}", f"This is the factor that cancels. The factor {left} is left."),
                 (f"{x} − {a * a}", f"Factor the numerator first: {x2} − {a * a} = {gone}{left}."),
                 (f"{x2} {sg(a)}", "The numerator has two factors with an x in each. One cancels, so no x² is left."),
                 (f"{x} {sg(a * a)}", f"The factors of {x2} − {a * a} hold {size}, the square root of {a * a}."),
                 (x, f"Only {gone} cancels. The {size} in the other factor stays."),
                 (f"{lead * size}x", "The factor that is left is a sum or a difference, not a product.")]
        return text(rng, f"Which expression is equivalent to ({x2} − {a * a}) / {gone} for x ≠ {m(F(a, lead))}?", right,
                    by_length(rng, right, [], wrong), sub=sub, tags=tags,
                    why=f"{x2} − {a * a} = {gone}{left}; canceling {gone} leaves {right}.")
    a, b = rng.sample([v for v in range(-7, 8) if v], 2)
    while a + b == 0:
        a, b = rng.sample([v for v in range(-7, 8) if v], 2)
    if d == "medium":
        den = f"{factor(a)}{factor(b)}"
        right = f"({poly([2, a + b])}) / ({den})"
        wrong = [(f"2 / ({poly([2, a + b])})", "Fractions are not added by adding their numerators and denominators."),
                 (f"2 / ({den})", f"With the common denominator, the first numerator is {shifted(b)} and the second is {shifted(a)}, not 1 and 1."),
                 (f"({poly([1, a + b])}) / ({den})", "Each fraction brings an x to the numerator, so there are two."),
                 (f"1 / ({poly([2, a + b])})", "The denominators cannot be added. Use a common denominator."),
                 (f"({poly([2, a + b])}) / (({shifted(a)}) + ({shifted(b)}))", "The common denominator is the product of the "
                                                                               "denominators, not their sum."),
                 (f"({poly([1, a + b, a * b])}) / ({den})", "This multiplies the two denominators to make the numerator. "
                                                            "Add the two cross products instead."),
                 (f"({poly([2, a + b])}) / (2{den})", "The denominator is the same for both fractions, so it is not doubled.")]
        return text(rng, f"Which expression is equivalent to 1/{factor(a)} + 1/{factor(b)}?", right,
                    by_length(rng, right, [], wrong), sub=sub, tags=tags,
                    why=f"With the common denominator, the numerator is {factor(b)} + {factor(a)} = {poly([2, a + b])}.")
    c = nz(rng, -6, 6)
    while c in (a, b, -a, -b):
        c = nz(rng, -9, 9)
    right = f"(x {sg(b)}) / (x {sg(c)})"
    wrong = [(f"(x {sg(a)}) / (x {sg(c)})", f"{factor(a)} is the factor that cancels, so it cannot be left in the answer."),
             (f"(x {sg(b)}) / (x {sg(a)})", f"{factor(a)} is in the numerator too, so it cancels. The denominator keeps {factor(c)}."),
             (f"{m(F(b, c))}", "Only a common factor cancels. The x in a sum does not."),
             (f"(x {sg(-b)}) / (x {sg(-c)})", f"The signs are turned around: the factors are {factor(b)} and {factor(c)}."),
             (f"({poly([1, a + b])}) / ({poly([1, a + c])})", "Factor first. The x² in a sum does not cancel.")]
    return text(rng, f"Which expression is equivalent to ({poly([1, a + b, a * b])}) / ({poly([1, a + c, a * c])}) for x > {max(0, -a, -c)}?",
                right, by_length(rng, right, [], wrong), sub=sub, tags=[*tags, "factoring"],
                why=f"The numerator is {factor(a)}{factor(b)} and the denominator is {factor(a)}{factor(c)}. Cancel {factor(a)}.")


@retrying
def ne_quartic(rng, d):
    """Equations in quadratic form and absolute-value quadratics."""
    p, q = rng.choice([(u, v) for v in range(2, 10) for u in range(1, v) if u * v <= 42])
    sub, tags = "quadratic_form", ["nonlinear", "quadratic-form"]
    if d == "easy" and rng.random() < 0.6:
        k, h = rng.randint(2, 12), nz(rng, -9, 9)
        way = f"{'add' if h > 0 else 'subtract'} {abs(h)}"
        return _num(rng, f"What is the greater solution of {factor(-h)}² = {k * k}?", h + k, rng.sample(
                   [(h - k, f"This is the smaller solution, from {shifted(-h)} = −{k}."), (k, f"This is the value of {shifted(-h)}, not of x."),
                    (k - h, f"{shifted(-h)} = {k} is right, but the last step went the wrong way: {way}."), (k * k + h, f"Take the square root of {k * k} before you {way}.")], 4),
                   sub=sub, tags=["nonlinear"], why=f"{shifted(-h)} = {k} or {shifted(-h)} = −{k}, so x = {m(h + k)} or x = {m(h - k)}. The greater solution is {m(h + k)}.")
    if d == "easy":
        k, c = rng.randint(3, 12), nz(rng, -15, 15)
        val = k * k + c
        if min(val, val + c) <= 0:
            raise Degenerate("no positive number on the right, or a wrong answer that is not positive")
        undo = f"{'subtract' if c > 0 else 'add'} {abs(c)}"
        return _num(rng, f"What is the positive solution of x² {sg(c)} = {val}?", k, rng.sample(
                   [(k * k, "This is the value of x². Take its square root."), (F(k * k, 2), f"The square root of {k * k} is not half of {k * k}."),
                    (val + c, f"To undo the {sg(c)}, {undo}. Then take the square root."), (-k, "This is the other solution. The question asks for the positive one."),
                    (val, f"This is the value of x² {sg(c)}, not of x.")], 5),
                   sub=sub, tags=["nonlinear"], why=f"x² = {k * k}, so x = {k} or x = −{k}. The positive solution is {k}.")
    show = lambda s, t: f"{poly([1, -s, t], 'w')} = 0".replace("w²", "x⁴").replace("w", "x²")
    if d == "medium":
        n = rng.choice([4, 4, 2, 2, 0, 3])
        u, v = {4: (p * p, q * q), 2: (-rng.randint(1, 9), q * q), 0: (-p, -q), 3: (0, q * q)}[n]
        never, twice = "because a square is never negative", "gives two values of x"
        both = {4: f"x² = {u} and x² = {v} give two values of x each.", 2: f"x² = {v} {twice}, but x² = {m(u)} gives none, {never}.",
                0: f"Neither x² = {m(u)} nor x² = {m(v)} gives a real value of x, {never}.", 3: f"x² = {v} {twice}, and x² = 0 gives one more, x = 0."}[n]
        notes = {w: both for w in range(5)}
        if n == 4:
            notes[2] = "There are two values of x², and each gives two values of x."
        if n == 0:
            notes[2] = f"These would be the values of x², {m(u)} and {m(v)}, but a square is never negative."
        found = {4: f"The solutions are ±{p} and ±{q}, four in all.", 2: f"Only x² = {v} can hold, so x = ±{q}: two solutions.",
                 0: "A square is never negative, so there are no real solutions.", 3: f"The solutions are 0, {q} and −{q}, three in all."}[n]
        return _num(rng, f"How many real solutions does {show(u + v, u * v)} have?", n,
                   [(w, notes[w]) for w in rng.sample([w for w in range(5) if w != n], 4)],
                   sub=sub, tags=tags, why=f"With u = x², {factor(-u, 'u')}{factor(-v, 'u')} = 0, so x² = {m(u)} or x² = {m(v)}. {found}")
    return _num(rng, f"What is the sum of the positive solutions of {show(p * p + q * q, p * p * q * q)}?", p + q,
               [(p * p + q * q, f"This adds the values of x², {p * p} and {q * q}. Take their square roots first."), (0, "This is the sum of all four solutions."),
                (p * q, "This is the product of the positive solutions, not their sum."), (2 * (p + q), "This counts each positive solution twice."),
                (q - p, "Both square roots are added, not one taken away from the other.")],
               sub=sub, tags=tags,
               why=f"With u = x²: u = {p * p} or u = {q * q}, so the positive solutions are {p} and {q}, and their sum is {p + q}.")


# --------------------------------------------------------------------------- #
# statistical_inference
# --------------------------------------------------------------------------- #
# who was asked, in general and as "all the ..."; one of them; how many thousands there are; the same
# people far beyond the population; where a handy sample would come from; a part of the population, in
# general, as "all the ..." and far beyond; what they do
_SURVEYS = [
    ("students at a large university", "university's students", "student", (8, 40), "All university students in the country", "in the library on a Friday evening",
     ("first-year students at a large university", "first-year students at the university", "first-year university students in the country"),
     ["support longer library hours", "work part time", "live off campus", "cycle to class"]),
    ("registered voters in a city", "city's registered voters", "voter", (20, 90), "All registered voters in the country", "at a city council meeting",
     ("registered voters under 30 in a city", "registered voters under 30 in the city", "registered voters under 30 in the country"),
     ["support a new bus line", "support a tax for parks", "follow the local news", "voted in the last election"]),
    ("adults in a county", "county's adults", "adult", (30, 100), "All adults in the country", "at a county fair",
     ("adults in a county who own a home", "adults in the county who own a home", "adults in the country who own a home"),
     ["exercise at least three times a week", "read at least one book a month", "have a library card", "plan to buy an electric car"]),
    ("customers of a streaming service", "service's customers", "customer", (20, 100), "All people who use a streaming service", "who had written to complain",
     ("customers of a streaming service who joined this year", "customers of the service who joined this year", "people in the country who joined a streaming service this year"),
     ["prefer the new home page", "watch mostly on a phone", "watch something every day", "are satisfied with the service"]),
    ("employees of a hospital system", "hospital system's employees", "employee", (3, 20), "All people who work in hospitals", "in the cafeteria at noon",
     ("nurses at a hospital", "nurses at the hospital", "nurses in the country"),
     ["favor a later start time", "drive to work alone", "prefer to work nights", "bring lunch from home"]),
    ("residents of a town", "town's residents", "resident", (4, 30), "All people in the country", "on one street",
     ("residents of a town who have children", "residents of the town who have children", "people in the country who have children"),
     ["own a dog", "have a vegetable garden", "compost their food scraps", "own a bicycle"]),
    ("members of a gym chain", "chain's members", "member", (4, 30), "All people who belong to a gym", "in a class at six in the morning",
     ("members of a gym chain who are over 50", "members of the chain who are over 50", "people over 50 who belong to a gym"),
     ["prefer the new logo", "swim at least once a week", "take group classes", "come mostly on weekends"]),
    ("licensed drivers in a state", "state's licensed drivers", "driver", (900, 6000), "All licensed drivers in the country", "at a car show",
     ("licensed drivers under 25 in a state", "licensed drivers under 25 in the state", "licensed drivers under 25 in the country"),
     ["drive to work every day", "own an electric car", "have taken a safe-driving course", "use a toll road every week"])]


def si_margin(rng, d):
    """Interpret a margin of error."""
    pop, poss, *_, topics = rng.choice(_SURVEYS)
    topic = rng.choice(topics)
    p, me = rng.randint(22, 78), rng.randint(2, 6)
    lo, hi = p - me, p + me
    sub, tags = "margin_of_error", ["inference", "margin-of-error"]
    base = (f"In a random sample of {pop}, {p}% {topic}. The margin of error for the estimate is {me} "
            f"percentage points.")
    if d == "easy":
        return text(rng, f"{base} Which is the most plausible range for the percentage of all the {poss} who "
                         f"{topic}?", f"Between {lo}% and {hi}%",
                    rng.sample([(f"Between {p}% and {hi}%", "The margin of error goes to both sides of the estimate."),
                                (f"Between {lo}% and {p}%", "The margin of error goes to both sides of the estimate."),
                                (f"Between {p - 2 * me}% and {p}%", "The estimate is in the middle of the range, not at its end."),
                                (f"Between {p}% and {p + 2 * me}%", "The estimate is in the middle of the range, not at its end.")], 4),
                    sub=sub, tags=tags,
                    why=f"Take the margin of error from the estimate and add it to the estimate: {p} − {me} = {lo} and {p} + {me} = {hi}.")
    if d == "medium":
        side, inner = rng.choice([-1, 1]), rng.choice([-1, 1]) * rng.randint(1, me - 1)
        out = p + side * (me + rng.randint(2, 8))
        claim = lambda how, v: f"{how} {v}% of all the {poss} {topic}."
        return text(rng, f"{base} Which conclusion is best supported?", claim("It is unlikely that", out),
                    [(claim("It is unlikely that", p + inner), f"{p + inner}% is between {lo}% and {hi}%, so it is a plausible value."),
                     (claim("It is certain that", p), "The percentage in a sample is an estimate. The true value can differ from it."),
                     (claim("It is likely that more than", hi + 1) if side > 0 else claim("It is likely that fewer than", lo - 1),
                      f"The plausible values run from {lo}% to {hi}%, so this is unlikely."),
                     (claim("It is certain that at least", p), f"The true percentage can also be below {p}%. Values down to {lo}% are plausible.")],
                    sub=sub, tags=tags,
                    why=f"Plausible values lie between {lo}% and {hi}%, and {out}% is outside that range.")
    size, more = rng.choice([("twice as large", True), ("three times as large", True), ("four times as large", True), ("half as large", False), ("one fourth as large", False)])
    small = ("smaller, because larger samples are more precise", "larger, because more people are included",
             "More people make the estimate more precise, so the margin of error gets smaller.")
    large = ("larger, because smaller samples are less precise", "smaller, because fewer people are included",
             "Fewer people make the estimate less precise, so the margin of error gets larger.")
    right, turned, note = small if more else large
    now, then = ("larger", "smaller") if more else ("smaller", "larger")
    return text(rng, f"{base} A second random sample from the same population will be {size}. "
                     f"Compared with the margin of error of the first sample, that of the second will most likely be", right,
                [(turned, note), ("the same, because the population has not changed", "The margin of error depends on the size of the sample, and that has changed."),
                 (f"{size}, because the sample is {size}", f"A {now} sample gives a {then} margin of error, not a {now} one."),
                 ("zero, because both samples are random", "A random sample still gives an estimate. Only asking everyone would leave no margin of error.")],
                sub=sub, tags=["inference", "sample-size"],
                why="Estimates from larger random samples vary less from one sample to the next, so a larger sample has a smaller margin of error.")


def _members(rng, n, sizes):
    """How many there are in the whole population: a multiple of the sample, in round hundreds."""
    lo, hi = (v * 1000 for v in sizes)
    step = lcm(n, 100)
    least, most = -(-max(lo, 10 * n) // step), hi // step
    if least > most:
        raise Degenerate("the sample is a large part of the population")
    return step * rng.randint(least, most)


@retrying
def si_estimate(rng, d):
    """Estimate a population count from a sample."""
    pop, poss, one_, sizes, *_, topics = rng.choice([s for s in _SURVEYS if s[3][1] <= 100])
    topic = rng.choice(topics)
    sub, tags = "sample_estimates", ["inference", "estimate"]
    if d == "hard":
        n = rng.choice([400, 500, 600, 800, 900, 1000, 1200])
        pct = rng.randint(12, 88)
        me = round(196 * (pct * (100 - pct) / 10000 / n) ** 0.5)               # the usual margin, in whole points
        N, k = _members(rng, n, sizes), F(n * pct, 100)
        val, off = N * pct // 100, N * me // 100
        if k.denominator != 1:
            raise Degenerate("a part of a person")
        slip = round(F(val * me, 100))
        between = lambda lo, hi: f"Between {lo:,} and {hi:,}"
        return text(rng, f"In a random sample of {n:,} {pop}, {k} {topic}. The margin of error is {me} percentage "
                         f"points, and the population has {N:,} members. Which is the most plausible range for the "
                         f"number in the population who {topic}?", between(val - off, val + off),
                    [(between(val - slip, val + slip), f"This takes {me}% of the estimate. The margin is {me} percentage points, which is {me}% of all {N:,}."),
                     (between(val - me, val + me), f"The margin is {me}% of the {N:,} in the population, not {me} of them."),
                     *rng.sample([(between(val, val + off), "The margin of error goes to both sides of the estimate."),
                                  (between(val - off, val), "The margin of error goes to both sides of the estimate.")], 2)],
                    sub=sub, tags=tags,
                    why=f"In the sample, {k}/{n:,} = {pct}%. The plausible values run from {pct - me}% to {pct + me}%, and those percents of {N:,} are {val - off:,} and {val + off:,}.")
    n = rng.choice([50, 80, 100, 120, 150, 200, 250])
    k = rng.choice([v for v in range(8, n - 7) if (v * 100 % n == 0) == (d == "easy") and 2 * v != n] or [0])
    N = _members(rng, n, sizes)
    val = N * k // n
    if not k or N > 60000:
        raise Degenerate("no such count, or larger numbers than the question needs")
    return _num(rng, f"In a random sample of {n} {pop}, {k} {topic}. The population has {N:,} members. Based on the "
                    f"sample, about how many members of the population {topic}?", val,
               [*([(N * k // 100, f"This takes {k}% of the population. But {k} is a count out of {n}, not out of 100.")] if n != 100 and k < 100 else []),
                (N - val, "This is the estimate for those who do not."), (k, "This is the count in the sample. Scale it up to the population."),
                (N // n, f"This is how many times larger the population is than the sample. Multiply it by {k}."),
                (N - k, "This only takes the count in the sample away from the population.")],
               sub=sub, tags=tags, fmt=lambda v: f"{int(v):,}",
               why=f"The population is {N:,} ÷ {n} = {N // n:,} times as large as the sample, and {k} × {N // n:,} = {val:,}.")


def si_generalize(rng, d):
    """To whom do a sample's results apply?"""
    pop, poss, one_, _, beyond, where, (part, the_part, part_beyond), topics = rng.choice(_SURVEYS)
    topic = rng.choice(topics)
    sub, tags = "generalization", ["inference", "sampling"]
    if d == "easy" and rng.random() < 0.5:
        return text(rng, f"A researcher surveys a random sample of {pop} and finds that most of them {topic}. To "
                         f"which group can the result most reasonably be generalized?", f"All the {poss}",
                    [(f"Only the {one_}s surveyed", "A random sample lets the result extend to the whole population it was drawn from."),
                     (beyond, "The sample was drawn from a smaller group, so it says nothing about the rest."),
                     (f"Only the {poss} who {topic}", "The population is the group that the sample was drawn from, whatever its members answered."),
                     ("No group, because not everyone was asked", "A random sample supports a conclusion about its population. Not everyone has to be asked.")],
                    sub=sub, tags=tags,
                    why="Results from a random sample generalize to the population from which the sample was drawn.")
    if d == "easy":
        return text(rng, f"A researcher wants to estimate the percentage of {pop} who {topic}. Which sampling method "
                         f"is most likely to give a representative sample?",
                    f"Choosing {one_}s at random from a complete list",
                    [(f"Asking {one_}s to answer an advertisement for the survey", "Volunteers choose themselves and may differ from the rest."),
                     (f"Asking {one_}s {where}", "A group that is easy to reach may differ from the rest."),
                     (f"Asking only {one_}s who are known to have a strong opinion", "Those with a strong opinion may differ from the rest."),
                     (f"Asking a few {one_}s, who then name others to be asked", "People tend to name others who are like themselves.")],
                    sub=sub, tags=tags,
                    why="Choosing at random from the whole population gives every member the same chance of being chosen.")
    if d == "medium":
        n = rng.choice([40, 50, 60, 75, 90])
        how, right, note = rng.choice([
            (f"posts a survey online and uses the first {n} answers", f"The {one_}s who choose to answer may differ from the ones who do not.", "it holds only those who chose to answer"),
            (f"surveys {n} {one_}s {where}", f"The {one_}s {where} may differ from the others.", "it comes from one group that was easy to reach")])
        return text(rng, f"To estimate the percentage of {pop} who {topic}, a researcher {how}. Which is the main reason that the result might "
                         f"not represent all the {poss}?", right,
                    [(f"A sample of {n} {one_}s is too small to support an estimate of any kind.", "A small random sample still gives an estimate, with a larger margin of error. The flaw is how this sample was chosen."),
                     (f"The researcher should have asked every one of the {poss}.", "A random sample is enough for an estimate. Nobody has to ask everyone."),
                     ("A survey cannot be used to estimate a percentage.", "Surveys of random samples are the usual way to estimate a percentage."),
                     (f"The {one_}s were chosen at random, so the result depends on chance.", f"The sample was not chosen at random: {note}.")],
                    sub=sub, tags=["inference", "bias"],
                    why=f"The sample is not random: {note}. Such a group can differ from the rest of the population.")
    n = rng.choice([80, 120, 150, 200, 250])
    return text(rng, f"From a list of all the {the_part}, a researcher chose {n} at random and asked whether they {topic}. "
                     f"What is the largest population to which the results can be generalized?", f"All the {the_part}",
                [(f"All the {poss}", "The list left some of them out, so not all of them could be chosen."),
                 (f"The {n} who were asked, and no one else", "They were chosen at random from the list, so the results extend to everyone on it."),
                 (f"All the {part_beyond}", "The list held only a small part of this group."),
                 (f"All the {the_part} who {topic}", "The population is everyone on the list, whatever the answer.")],
                sub=sub, tags=tags,
                why=f"The sample was drawn at random from the list of {the_part}, so the results extend to all of them, but not to anyone who was not on the list.")


# those who take part; what one group does; the same as a noun; what is measured; a good result; where the population is
_TREAT = [("students", "use a new study app", "using the study app", "quiz scores", "higher quiz scores", "at a school"),
          ("students", "meet with a tutor every week", "meeting with a tutor", "test scores", "higher test scores", "at a school"),
          ("adults", "walk for 30 minutes a day", "walking for 30 minutes a day", "resting heart rates", "lower resting heart rates", "in a town"),
          ("adults", "avoid screens for an hour before bed", "avoiding screens before bed", "hours of sleep", "more hours of sleep", "in a town"),
          ("runners", "follow a new training plan", "following the training plan", "race times", "faster race times", "in a running club"),
          ("children", "read aloud for 15 minutes a day", "reading aloud every day", "reading speeds", "faster reading speeds", "at a school"),
          ("office workers", "take a walk at noon", "taking a walk at noon", "scores on a memory test", "higher scores on a memory test", "at a company"),
          ("teenagers", "keep a list of tasks", "keeping a list of tasks", "stress ratings", "lower stress ratings", "at a summer camp"),
          ("drivers", "take a short course on saving fuel", "taking the course", "fuel use", "lower fuel use", "at a delivery company"),
          ("gardeners", "water their tomatoes in the morning", "watering in the morning", "tomato harvests", "larger tomato harvests", "in a garden club"),
          ("swimmers", "stretch before each practice", "stretching before practice", "lap times", "faster lap times", "on a swim team"),
          ("students", "review their notes before bed", "reviewing notes before bed", "vocabulary scores", "higher vocabulary scores", "at a school"),
          ("adults", "do a crossword every morning", "doing a daily crossword", "word recall scores", "higher word recall scores", "in a town"),
          ("cooks", "use a new recipe card", "using the recipe card", "cooking times", "shorter cooking times", "at a restaurant chain"),
          ("teachers", "take a ten-minute break outdoors", "taking a break outdoors", "tiredness ratings", "lower tiredness ratings", "at a school"),
          ("pianists", "practice with a metronome", "practicing with a metronome", "scores for keeping time", "higher scores for keeping time", "at a music school")]


def si_design(rng, d):
    """Observational studies vs experiments."""
    who, do, doing, what, better, place = rng.choice(_TREAT)
    Doing, there = doing[0].upper() + doing[1:], place.replace(" a ", " the ")
    sub = "study_design"
    if d == "easy":
        n, right = rng.choice([60, 80, 120, 200]), f"Concluding that {doing} caused a difference in {what}"
        beyond, alike, against, each = (f"That would need a random sample of all {who}. These were volunteers.", "Random assignment makes the groups alike at the start. It does not fix how they end.",
                                        "The effect is found by comparing the two groups.", "A study compares groups. It does not predict what happens to each person.")
        pool = [(f"Applying the result to all {who}", beyond, "all"), (f"Applying the result about {doing} to all {who}, not only to these volunteers", beyond, "all"),
                ("Making the two groups end the study alike", alike, "same"), (f"Making sure that both groups of {who} end the study with the same {what}", alike, "same"),
                ("Leaving out the group used for comparison", against, "against"), (f"Finding the effect of {doing} on {what} without a group to compare with", against, "against"),
                ("Knowing how each volunteer will do", each, "each"), (f"Knowing in advance how the {what} of each volunteer in the two groups will change", each, "each")]
        return text(rng, f"In a study, {n} {who} who volunteered are assigned at random to two groups. For eight weeks one group will {do}, and the other will not. "
                         f"The researchers will then compare the groups' {what}. What does the random assignment make possible?",
                    right, by_length(rng, right, [], pool),
                    sub=sub, tags=["inference", "experiment"],
                    why=f"Random assignment makes the groups alike, on average, in everything but the treatment, so a difference in their {what} can be put down to it.")
    if d == "medium":
        return text(rng, f"A study of {who} {place} finds that those who {do} tend to have {better} than those who do not. "
                         f"The {who} decided for themselves whether to {do}. Which conclusion does the study support?",
                    f"{Doing} is linked to {better} among the {who}.",
                    [(f"{Doing} causes {better} among the {who}.", "Nobody was assigned to a group, so another difference between the groups could explain the result."),
                     (f"Having {better} causes the {who} to {do}.", "The study shows a link. It cannot show which way a cause runs, or whether there is one."),
                     (f"{Doing} makes no difference to {what} among the {who}.", "The study found a link. Only its cause is unknown."),
                     (f"Any of the {who} who start to {do} will get {better}.", "A link in a group is not a promise for each person, and the study does not show a cause.")],
                    sub=sub, tags=["inference", "observational"],
                    why="A study in which people choose their own group can show a link but not a cause.")
    return text(rng, f"Researchers want to find out whether {doing} causes {better}, and to apply the result to all the {who} {place}. Which design supports both?",
                f"Choose {who} {there} at random, then assign each one at random to {do} or not to",
                [(f"Choose {who} {there} at random, then let each one decide whether to {do}", "Those who decide to may differ from the others in other ways, so a cause cannot be shown."),
                 (f"Ask for volunteers {there}, then assign each one at random to {do} or not to", f"This can show a cause, but volunteers may differ from the other {who} {there}."),
                 (f"Choose {who} {there} at random, then compare those who already {do} with the rest", "The result would apply to them all, but the groups may differ in other ways, so a cause cannot be shown."),
                 (f"Ask for volunteers {there}, then let each one decide whether to {do}", "Neither the sample nor the groups are formed at random.")],
                sub=sub, tags=["inference", "experiment"],
                why=f"Choosing at random makes the result apply to all the {who} {there}, and assigning at random makes it possible to show a cause.")


# a lot of things, one of them, what is measured, its unit, a believable range, a believable margin
_BATCHES = [("jars of honey", "jar", "mass", "grams", (340, 520), (2, 9)), ("light bulbs", "bulb", "life", "hours", (900, 1600), (10, 60)),
            ("loaves of bread", "loaf", "mass", "grams", (450, 800), (3, 15)), ("phone batteries", "battery", "charging time", "minutes", (60, 150), (2, 8)),
            ("steel cables", "cable", "strength", "pounds", (900, 2400), (15, 60)), ("candles", "candle", "burning time", "minutes", (180, 420), (4, 20))]


def si_compare(rng, d):
    """Compare estimates and sample statistics."""
    pop, poss, one_, *_, topics = rng.choice(_SURVEYS)
    topic = rng.choice(topics)
    if d == "easy":
        n1, n2 = rng.sample([100, 200, 400, 800, 1600, 2500], 2)
        big, small = ("A", "B") if n1 > n2 else ("B", "A")
        right = f"Sample {big}'s, because it is larger"
        same, none, less = "The size of a random sample affects how close its estimate is likely to be.", "Random samples can estimate a population.", "Estimates from smaller samples vary more."
        wrong = by_length(rng, right, [], [
            ("Both are equally close", same, "both"), ("Both are equally close, because both samples are random", same, "both"),
            ("Neither can be close", none, "neither"), ("Neither, because samples cannot estimate a population", none, "neither"),
            (f"Sample {small}'s, as it is smaller", less, "small"), (f"Sample {small}'s, because a smaller sample is easier to check", less, "small"),
            (f"Sample {small}'s, because it has fewer unusual people", less, "few")])
        return text(rng, f"Two random samples of {pop} are taken to estimate the percentage of all the {poss} who "
                         f"{topic}. Sample A has {n1:,} {one_}s, and Sample B has {n2:,}. Which estimate is likely to be "
                         f"closer to the true percentage?", right, wrong,
                    sub="sample_estimates", tags=["inference", "sample-size"],
                    why="Estimates from larger random samples vary less from the true value.")
    if d == "medium":
        # Two ranges that overlap a little can still show a real difference, so the gap is either
        # within one margin of error or beyond both.
        a, me = rng.randint(30, 60), rng.randint(2, 5)
        b = a + rng.choice([-1, 1]) * (rng.randint(1, me) if rng.random() < 0.5 else rng.randint(2 * me + 1, 2 * me + 8))
        overlap = abs(a - b) <= me
        top, low = (1, 2) if a > b else (2, 1)
        unclear = "The data do not show a clear difference between the two groups."
        right = unclear if overlap else f"The percentage is likely higher in the group with {max(a, b)}%."
        ranges = "The two plausible ranges do not overlap, so the data do show a difference."
        sure = "Each percentage is within the other's range, so the data do not settle which is higher." if overlap else "An estimate from a sample is never certain or exact."
        equal, lower, normal = "Estimates from samples are not exact.", f"The estimate for Group {top} is the higher one.", "Every estimate from a sample has a margin of error."
        gap = f"{abs(a - b)} point{'s' if abs(a - b) > 1 else ''}"
        pool = [(f"Group {top} is certainly higher.", sure, "certain"), (f"The percentage is certainly higher in the group with {max(a, b)}%, by exactly {gap}.", sure, "certain"),
                ("The two percentages are equal.", equal, "equal"), ("The two population percentages are exactly equal, because both samples were random.", equal, "equal"),
                (f"Group {low} is likely higher.", lower, "lower"), (f"The percentage is likely higher in the group with {min(a, b)}%, once the margin of error is counted.", lower, "lower"),
                ("The surveys were flawed.", normal, "flawed"), ("The margin of error shows that something was wrong with both of the surveys.", normal, "flawed")]
        if not overlap:
            pool += [("The data show no clear difference.", ranges, "unclear"), (unclear, ranges, "unclear")]
        return text(rng, f"A researcher took a random sample from each of two groups of {pop}. In the samples, {a}% of Group 1 and {b}% of Group 2 {topic}. Each estimate has a "
                         f"margin of error of {me} percentage points. Which conclusion is best supported?", right, by_length(rng, right, [], pool),
                    sub="margin_of_error", tags=["inference", "comparison"],
                    why=f"The plausible ranges are {a - me}% to {a + me}% and {b - me}% to {b + me}%. " +
                        ("Each estimate lies inside the other range, so the samples may differ only by chance." if overlap else "They do not overlap."))
    things, thing, what, unit, span, wide = rng.choice(_BATCHES)
    mean, me, n = rng.randint(*span), rng.randint(*wide), rng.choice([40, 60, 80, 100, 150, 200])
    lo, hi, mid = f"{mean - me:,}", f"{mean + me:,}", f"{mean:,}"
    right = f"The mean {what} of all the {things} is likely between {lo} and {hi} {unit}."
    each, exact = f"The margin of error is about the mean, not about the {what} of each {thing}.", "The mean of a sample is an estimate. The true mean can differ from it."
    over = f"The true mean can be below {mid} {unit} as well as above it."
    wrong = by_length(rng, right, [], [
        (f"Every one of the {things} has a {what} between {lo} and {hi} {unit}.", each, "each"), (f"Each {thing} has a {what} between {lo} and {hi} {unit}.", each, "each"),
        (f"Most of the {things} in the sample have a {what} between {lo} and {hi} {unit}.", each, "most"), (f"Most have a {what} between {lo} and {hi} {unit}.", each, "most"),
        (f"The mean {what} of all the {things} is exactly {mid} {unit}.", exact, "exact"), (f"The mean {what} of all the {things} is exactly {mid} {unit}, because the sample was chosen at random.", exact, "exact"),
        (f"The mean {what} of all the {things} is greater than {mid} {unit}.", over, "over"), (f"The mean {what} of all the {things} is greater than {mid} {unit}, because the sample left most of them out.", over, "over")])
    return text(rng, f"A factory tests a random sample of {n} {things} from a large batch. Their mean {what} is {mid} {unit}, with a margin of error of {me} {unit}. "
                     f"Which statement about the batch is best supported?", right, wrong,
                sub="sample_estimates", tags=["inference", "mean"],
                why=f"The estimate and its margin of error describe the mean of the whole batch: values from {mid} − {me} = {lo} to {mid} + {me} = {hi} {unit} are plausible.")


# --------------------------------------------------------------------------- #
# matrices_vectors
# --------------------------------------------------------------------------- #
def _mat(rows):
    return "[" + "; ".join(" ".join(m(v) for v in r) for r in rows) + "]"


def mv_arithmetic(rng, d):
    """Matrix sums and scalar multiples."""
    A = [[rng.randint(-6, 9) for _ in range(2)] for _ in range(2)]
    B = [[rng.randint(-6, 9) for _ in range(2)] for _ in range(2)]
    i, j = rng.randrange(2), rng.randrange(2)
    pos = f"row {i + 1}, column {j + 1}"
    note = " (Rows are separated by semicolons.)"
    if d == "easy":
        val = A[i][j] + B[i][j]
        return num(rng, f"If A = {_mat(A)} and B = {_mat(B)}, what is the entry in {pos} of A + B?{note}", val,
                   [(A[i][j] - B[i][j], "Add corresponding entries."), (A[i][j] * B[i][j], "Matrix addition adds entries; it does not multiply them."),
                    (A[j][i] + B[j][i], "Use the stated row and column."), (A[i][j], "Add B's entry.")],
                   sub="matrix_operations", tags=["matrices"], why=f"{m(A[i][j])} + ({m(B[i][j])}) = {m(val)}.")
    k, q = nz(rng, 2, 5), nz(rng, -3, 3)
    if d == "medium":
        val = k * A[i][j] - B[i][j]
        return num(rng, f"If A = {_mat(A)} and B = {_mat(B)}, what is the entry in {pos} of {k}A − B?{note}", val,
                   [(k * (A[i][j] - B[i][j]), "Only A is multiplied by the scalar."), (k * A[i][j] + B[i][j], "Subtract B's entry."),
                    (A[i][j] - B[i][j], "Multiply A's entry by the scalar first."), (k * A[j][i] - B[j][i], "Use the stated row and column.")],
                   sub="matrix_operations", tags=["matrices"], why=f"{k}({m(A[i][j])}) − ({m(B[i][j])}) = {m(val)}.")
    x = rng.randint(-5, 6)
    tot = k * x + B[i][j]
    return num(rng, f"The entry in {pos} of A is x, and the entry in {pos} of B is {m(B[i][j])}. If the entry in "
                    f"{pos} of {k}A + B is {m(tot)}, what is x?", x,
               [(tot - B[i][j], "Divide by the scalar after subtracting."), (F(tot, k), "Subtract B's entry before dividing."), (-x if x else 1, "Check the signs."),
                (tot + B[i][j], "Subtract B's entry.")],
               sub="matrix_operations", tags=["matrices"], why=f"{k}x + ({m(B[i][j])}) = {m(tot)}, so x = {m(x)}.")


def mv_product(rng, d):
    """Matrix products and dimensions."""
    if d == "easy":
        r, c, c2 = rng.randint(1, 4), rng.randint(1, 4), rng.randint(1, 4)
        return text(rng, f"Matrix A has {count(r, 'rows')} and {count(c, 'columns')}, and matrix B has {count(c, 'rows')} and {count(c2, 'columns')}. What "
                         f"are the dimensions of the product AB?", f"{r} × {c2}",
                    [(f"{c} × {c}", "The inner dimensions match and disappear."), (f"{c2} × {r}", "Rows come from A and columns from B."),
                     (f"{r * c} × {c * c2}", "Dimensions are not multiplied."), ("The product is not defined", "A's columns equal B's rows, so the product exists."),
                     (f"{r + c} × {c + c2}", "Dimensions are not added.")],
                    sub="matrix_products", tags=["matrices", "dimensions"],
                    why=f"A {r} × {c} matrix times a {c} × {c2} matrix is {r} × {c2}.")
    A = [[rng.randint(-4, 6) for _ in range(2)] for _ in range(2)]
    B = [[rng.randint(-4, 6) for _ in range(2)] for _ in range(2)]
    i, j = rng.randrange(2), rng.randrange(2)
    val = A[i][0] * B[0][j] + A[i][1] * B[1][j]
    if d == "medium":
        return num(rng, f"If A = {_mat(A)} and B = {_mat(B)}, what is the entry in row {i + 1}, column {j + 1} of "
                        f"AB? (Rows are separated by semicolons.)", val,
                   [(A[i][j] * B[i][j], "Matrix multiplication is not entry-by-entry."), (B[i][0] * A[0][j] + B[i][1] * A[1][j], "That is the entry of BA."),
                    (A[i][0] * B[0][j], "Add the second product as well."), (A[i][0] + B[0][j] + A[i][1] + B[1][j], "Multiply, then add.")],
                   sub="matrix_products", tags=["matrices"],
                   why=f"Row {i + 1} of A times column {j + 1} of B: ({m(A[i][0])})({m(B[0][j])}) + ({m(A[i][1])})({m(B[1][j])}) = {m(val)}.")
    v = [nz(rng, -5, 6), nz(rng, -5, 6)]
    out = [A[0][0] * v[0] + A[0][1] * v[1], A[1][0] * v[0] + A[1][1] * v[1]]
    return text(rng, f"If A = {_mat(A)} (rows separated by semicolons) and v is the column vector with entries "
                     f"{m(v[0])} and {m(v[1])}, what are the entries of Av?", f"{m(out[0])} and {m(out[1])}",
                [(f"{m(out[1])} and {m(out[0])}", "Keep the rows in order."), (f"{m(A[0][0] * v[0])} and {m(A[1][1] * v[1])}", "Each entry is a full row-times-column sum."),
                 (f"{m(A[0][0] * v[0] + A[1][0] * v[1])} and {m(A[0][1] * v[0] + A[1][1] * v[1])}", "Use A's rows, not its columns."),
                 (f"{m(out[0] + 1)} and {m(out[1] - 1)}", "Recompute each row-times-column product.")],
                sub="matrix_products", tags=["matrices"],
                why=f"First entry: ({m(A[0][0])})({m(v[0])}) + ({m(A[0][1])})({m(v[1])}) = {m(out[0])}; second: {m(out[1])}.")


def mv_determinant(rng, d):
    """Determinants of 2 × 2 matrices."""
    a, b, c, dd = (nz(rng, -6, 7) for _ in range(4))
    if d != "hard":
        val = a * dd - b * c
        q = "determinant" if d == "easy" else "determinant"
        return num(rng, f"What is the {q} of the matrix {_mat([[a, b], [c, dd]])}? (Rows are separated by "
                        f"semicolons.)", val,
                   [(a * dd + b * c, "Subtract the product of the other diagonal."), (a * b - c * dd, "Multiply along the diagonals."),
                    (b * c - a * dd, "The main diagonal's product comes first."), (a + dd, "That is the trace.")],
                   sub="determinants", tags=["matrices", "determinant"], why=f"ad − bc = ({m(a)})({m(dd)}) − ({m(b)})({m(c)}) = {m(val)}.")
    k = nz(rng, -5, 6)
    a = rng.choice([1, 2, 3, -1, -2])
    b = a * rng.choice([1, 2, 3])
    # det [[a, b], [c, k]] = 0 with c chosen so k is the integer answer: a·k = b·c
    c = a * rng.choice([1, 2, -1, 3])
    k = b * c // a
    return num(rng, f"For what value of k does the matrix [{m(a)} {m(b)}; {m(c)} k] "
                    f"have a determinant of 0? (Rows are separated by semicolons.)", k,
               [(-k if k else 1, "Set ak − bc = 0 and solve."), (b * c, "Divide by a."), (F(a, b * c) if b * c else 0, "Solve ak = bc for k."), (b + c - a, "Use the products of the diagonals.")],
               sub="determinants", tags=["matrices", "determinant"], why=f"({m(a)})k − ({m(b)})({m(c)}) = 0 gives k = {m(k)}.")


def mv_vectors(rng, d):
    """Vector sums, scalar multiples and magnitudes."""
    u, v = [nz(rng, -6, 7), nz(rng, -6, 7)], [nz(rng, -6, 7), nz(rng, -6, 7)]
    V = lambda w: f"⟨{m(w[0])}, {m(w[1])}⟩"
    if d == "easy":
        s = [u[0] + v[0], u[1] + v[1]]
        return text(rng, f"If u = {V(u)} and v = {V(v)}, what is u + v?", V(s),
                    [(V([u[0] - v[0], u[1] - v[1]]), "Add corresponding components."), (V([u[0] * v[0], u[1] * v[1]]), "Vector addition adds components."),
                     (V([s[1], s[0]]), "Keep the components in order."), (V([u[0] + v[1], u[1] + v[0]]), "Add x to x and y to y."), (V([s[0] + 1, s[1]]), "Recheck the arithmetic.")],
                    sub="vectors", tags=["vectors"], why=f"⟨{m(u[0])} + ({m(v[0])}), {m(u[1])} + ({m(v[1])})⟩ = {V(s)}.")
    if d == "medium":
        a, b = nz(rng, 2, 4), nz(rng, -3, 3)
        s = [a * u[0] + b * v[0], a * u[1] + b * v[1]]
        return text(rng, f"If u = {V(u)} and v = {V(v)}, what is {a}u {sg(b)}v?".replace("1v", "v"), V(s),
                    [(V([u[0] + b * v[0], u[1] + b * v[1]]), "Multiply u by its scalar."), (V([a * u[0] - b * v[0], a * u[1] - b * v[1]]), "Check the sign of the second scalar."),
                     (V([a * (u[0] + v[0]), a * (u[1] + v[1])]), "Each vector has its own scalar."), (V([s[1], s[0]]), "Keep the components in order."),
                     (V([s[0], s[1] + a]), "Recheck the arithmetic.")],
                    sub="vectors", tags=["vectors"], why=f"Scale each vector, then add components: {V(s)}.")
    p, q, h = rng.choice([(3, 4, 5), (5, 12, 13), (6, 8, 10), (8, 15, 17), (7, 24, 25), (9, 12, 15)])
    w = [p * rng.choice([1, -1]), q * rng.choice([1, -1])]
    return num(rng, f"What is the magnitude of the vector {V(w)}?", h,
               [(p + q, "Magnitude is √(x² + y²), not the sum of the components."), (abs(w[0] + w[1]) or 1, "Square each component before adding."),
                (p * p + q * q, "Take the square root."), (max(p, q), "Both components contribute.")],
               sub="vectors", tags=["vectors", "magnitude"], why=f"√({p * p} + {q * q}) = √{h * h} = {h}.")


def mv_systems(rng, d):
    """Matrices and vectors in context."""
    if d == "easy":
        a = [rng.randint(2, 9) for _ in range(3)]
        p = [rng.randint(2, 12) for _ in range(3)]
        val = sum(x * y for x, y in zip(a, p))
        return num(rng, f"A shop sells {a[0]}, {a[1]} and {a[2]} units of three items at prices of ${p[0]}, ${p[1]} "
                        f"and ${p[2]} each. The total revenue is the product of the row matrix [{a[0]} {a[1]} {a[2]}] "
                        f"and the column matrix of prices. What is the total revenue, in dollars?", val,
                   [(sum(a) * sum(p), "Multiply matching entries, then add."), (sum(a) + sum(p), "Multiply quantities by prices."), (a[0] * p[0], "Include all three items.")],
                   sub="matrix_products", tags=["matrices", "context"],
                   why=" + ".join(f"{x}·{y}" for x, y in zip(a, p)) + f" = {val}.")
    u = [nz(rng, -6, 7), nz(rng, -6, 7)]
    if d == "medium":
        k = nz(rng, -4, 4)
        while abs(k) == 1:
            k = nz(rng, -4, 4)
        V = lambda w: f"⟨{m(w[0])}, {m(w[1])}⟩"
        return text(rng, f"Which vector is parallel to {V(u)}?", V([k * u[0], k * u[1]]),
                    [(V([u[1], u[0]]), "Swapping components changes the direction."), (V([k * u[0], u[1]]), "Both components must be multiplied by the same number."),
                     (V([u[0] + k, u[1] + k]), "Adding the same number to each component changes the direction."), (V([-u[1], u[0]]), "That vector is perpendicular."),
                     (V([k * u[0], -k * u[1]]), "Both components need the same multiplier, sign included.")],
                    sub="vectors", tags=["vectors", "parallel"], why=f"Parallel vectors are scalar multiples: {k}·{V(u)}.")
    start = [rng.randint(-5, 6), rng.randint(-5, 6)]
    t = rng.randint(2, 5)
    end = [start[0] + t * u[0], start[1] + t * u[1]]
    return text(rng, f"An object starts at the point ({m(start[0])}, {m(start[1])}) and moves with velocity vector "
                     f"⟨{m(u[0])}, {m(u[1])}⟩ units per second. Where is it after {t} seconds?", f"({m(end[0])}, {m(end[1])})",
                [(f"({m(start[0] + u[0])}, {m(start[1] + u[1])})", "Multiply the velocity by the elapsed time."), (f"({m(t * u[0])}, {m(t * u[1])})", "Add the displacement to the starting point."),
                 (f"({m(end[1])}, {m(end[0])})", "Keep the coordinates in order."), (f"({m(start[0] + t)}, {m(start[1] + t)})", "Use the velocity components."),
                 (f"({m(start[0] - t * u[0])}, {m(start[1] - t * u[1])})", "Add the displacement; do not subtract it.")],
                sub="vectors", tags=["vectors", "context"],
                why=f"Position = start + t·velocity = ({m(start[0])} + {t}({m(u[0])}), {m(start[1])} + {t}({m(u[1])})).")


FAMILIES = table_of(
    ("nonlinear_equations", [ne_rational, ne_radical, ne_system, ne_expressions, ne_quartic]),
    ("statistical_inference", [si_margin, si_estimate, si_generalize, si_design, si_compare]),
    ("matrices_vectors", [mv_arithmetic, mv_product, mv_determinant, mv_vectors, mv_systems]),
)
