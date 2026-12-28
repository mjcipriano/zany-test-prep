"""Further AP Calculus families, written when the course units were split into
topic-level skills (one skill per run of lessons a class would cover together).

Same conventions as calc_gen: ``fn(rng, difficulty) -> body``, four options, answers
exact, and every wrong option a mistake made in this very question. ``num`` and ``text``
come from calc_gen: they raise ``Degenerate`` instead of inventing a filler.
"""
from __future__ import annotations

from .ap_core import Degenerate, F, coef, m, nz, pi, retrying, sg, sup, table  # noqa: F401
from .calc_gen import _ev, ekx, fact, named, num, poly, ratio, text
from .util import bracket, joined, term, units

DNE = "The limit does not exist"


# --------------------------------------------------------------------------- Unit 1: limits and continuity

@retrying
def lim_one_sided(rng, d):
    """One-sided limits and when a two-sided limit exists."""
    a = nz(rng, -5, 6)
    if d == "easy":
        left = rng.randint(-6, 8)
        right = left if rng.random() < 0.45 else left + nz(rng, -4, 4)
        val = left + nz(rng, 1, 5) * rng.choice([-1, 1])
        if val == right:
            raise Degenerate
        prompt = (f"As x approaches {m(a)} from the left, f(x) approaches {m(left)}. As x approaches {m(a)} "
                  f"from the right, f(x) approaches {m(right)}. Also, f({m(a)}) = {m(val)}. What is the limit "
                  f"of f(x) as x approaches {m(a)}?")
        if left == right:
            wrong = [(m(val), f"That is f({m(a)}). The value at the point does not decide the limit."), (DNE, f"Both one-sided limits are {m(left)}. They agree, so the limit exists."),
                     (m(F(left + val, 2)), f"The value f({m(a)}) plays no part, so there is nothing to average.") if rng.random() < 0.5 else (m(a), "That is the value that x approaches.")]
            return text(rng, prompt, m(left), wrong, sub="one_sided_limits", tags=["limits", "one-sided"],
                        why=f"The value f({m(a)}) = {m(val)} plays no part. The two one-sided limits agree, so the limit is their common value, {m(left)}.")
        wrong = [(m(val), f"That is f({m(a)}). The value at the point does not decide the limit."), (m(left), "That is only the limit from the left."), (m(right), "That is only the limit from the right."), (m(F(left + right, 2)), "One-sided limits are compared, not averaged.")]
        return text(rng, prompt, DNE, [w for i, w in enumerate(wrong) if i != rng.choice([0, 3])], sub="one_sided_limits", tags=["limits", "one-sided"],
                    why=f"The value of f at the point plays no part. The one-sided limits, {m(left)} and {m(right)}, differ, so the two-sided limit does not exist.")
    k = nz(rng, -6, 6)
    a = rng.randint(1, 6)
    if d == "medium":
        side = rng.choice(["left", "right", "both"])
        expr = f"{coef(k, '|x − ' + str(a) + '|')} / (x − {a})"
        if side == "both":
            return text(rng, f"What is the limit of {expr} as x approaches {a}?", DNE,
                        [(m(k), "That is only the limit from the right."), (m(-k), "That is only the limit from the left."),
                         ("0", f"Near x = {a} the quotient is {m(k)} on one side and {m(-k)} on the other. It is never near 0.")],
                        sub="one_sided_limits", tags=["limits", "one-sided", "absolute-value"],
                        why=f"For x > {a} the quotient is {m(k)}; for x < {a} it is {m(-k)}. The one-sided limits "
                            f"differ, so the limit does not exist.")
        val = -k if side == "left" else k
        return text(rng, f"What is the limit of {expr} as x approaches {a} from the {side}?", m(val),
                    [(m(-val), f"On the {side} of {a}, x − {a} is {'negative' if side == 'left' else 'positive'}, so |x − {a}|/(x − {a}) is {'−1' if side == 'left' else '1'}."), ("0", f"The quotient is not near 0. It is {m(val)} everywhere on the {side} of {a}."),
                     (DNE, f"The limits from the two sides differ, but this question asks for one side only.")],
                    sub="one_sided_limits", tags=["limits", "one-sided", "absolute-value"],
                    why=f"On the {side} of {a}, x − {a} is {'negative' if side == 'left' else 'positive'}, so "
                        f"|x − {a}|/(x − {a}) = {'−1' if side == 'left' else '1'} and the limit is {m(val)}.")
    side = rng.choice(["left", "right"])
    j = rng.randint(1, 3)
    val = (-2 if side == "left" else 2) * a * j
    top = f"x² − {a * a}" if j == 1 else f"{j}x² − {j * a * a}"
    return num(rng, f"What is the limit of ({top}) / |x − {a}| as x approaches {a} from the {side}?", val,
               [(-val, f"On the {side} of {a}, x − {a} is {'negative' if side == 'left' else 'positive'}. That decides the sign."), (0, "0/0 does not mean 0. Factor the numerator first."),
                (F(val, 2), f"The factor that is left is x + {a}. It tends to {a} + {a}, not to {a}."), (F(-val, 2), f"The factor that is left tends to {2 * a}, and x − {a} is {'negative' if side == 'left' else 'positive'} on the {side}."), (val * a, f"The numerator has the factor x + {a}, which tends to {2 * a}, not to {2 * a * a}.")],
               sub="one_sided_limits", tags=["limits", "one-sided", "absolute-value"],
               why=f"{top} = {'' if j == 1 else j}(x − {a})(x + {a}). On the {side} of {a}, (x − {a})/|x − {a}| = "
                   f"{'−1' if side == 'left' else '1'}, so the limit is {'−' if side == 'left' else ''}{'' if j == 1 else f'{j}·'}({a} + {a}) = {m(val)}.")


@retrying
def lim_laws(rng, d):
    """Algebraic properties of limits."""
    c = nz(rng, -4, 6)
    p, q = nz(rng, -6, 8), nz(rng, -5, 7)
    given = (f"Suppose the limit of f(x) as x approaches {m(c)} is {m(p)} and the limit of g(x) as x approaches "
             f"{m(c)} is {m(q)}. ")
    if d == "easy":
        a, b = nz(rng, 2, 5), nz(rng, -4, 4)
        val = a * p + b * q
        return num(rng, given + f"What is the limit of {joined(term(a, 'f(x)'), term(b, 'g(x)'))} as x approaches {m(c)}?", val,
                   [(p + q, "The two constant factors stay."), (a * p - b * q, f"The second term is {m(b)} times {bracket(q)}. Check its sign."),
                    (a * p, "The term with g(x) counts too."), (a * p + q, f"The factor {m(b)} of g(x) stays."), ((a + b) * c, f"Use the limits {m(p)} and {m(q)}. x approaches {m(c)}, but f(x) and g(x) do not."), (a * q + b * p, "The two limits have changed places.")],
                   sub="limit_laws", tags=["limits", "properties"],
                   why=f"Limits of sums and constant multiples can be taken term by term: {joined(term(a, f'({m(p)})'), term(b, f'({m(q)})'))} = {m(val)}.")
    if d == "medium":
        if rng.random() < 0.5:
            a = nz(rng, -5, 5)
            val = p * q + a
            return num(rng, given + f"What is the limit of f(x)·g(x) {sg(a)} as x approaches {m(c)}?", val,
                       [(p + q + a, "The two limits are multiplied, not added."), (p * q, f"The constant {m(a)} belongs to the limit too."),
                        (p * q - a, "Check the sign of the constant."), (p * (q + a), f"Only the product is taken first. Then {m(a)} is added."), (c * c + a, f"Use the limits of f and g, not the value {m(c)} that x approaches."), (-p * q + a, "Check the sign of the product.")],
                       sub="limit_laws", tags=["limits", "properties"],
                       why=f"The limit of a product is the product of the limits: ({m(p)})({m(q)}) {sg(a)} = {m(val)}.")
        k = rng.choice([1, 1, 2, 3])
        val = F(k * p, q)
        return num(rng, given + f"What is the limit of {coef(k, 'f(x)')} / g(x) as x approaches {m(c)}?", val,
                   [(F(q, k * p), "The limit of f goes on top."), (k * p - q, "The two limits are divided, not subtracted."),
                    (k * p * q, "The two limits are divided, not multiplied."), (-val, "Check the signs of the two limits."), (F(p, q), f"The factor {k} stays.") if k > 1 else (1, f"Use the limits of f and g, not the value {m(c)} that x approaches."), (F(p, k * q), f"The factor {k} belongs to the numerator.")],
                   sub="limit_laws", tags=["limits", "properties"],
                   why=f"The limit of g is not 0, so the limit of the quotient is the quotient of the limits: {ratio(k * p, q)}.")
    k = q + nz(rng, 1, 4) * rng.choice([-1, 1])
    if k == 0:
        raise Degenerate
    den = q - k
    val = F(p * p, den)
    return num(rng, given + f"What is the limit of [f(x)]² / (g(x) {sg(-k)}) as x approaches {m(c)}?", val,
               [(F(p, den), "The numerator is the square of the limit of f."), (F(p * p, q + k) if q + k else p * p, f"The denominator tends to {m(q)} {sg(-k)} = {m(den)}. Check the sign."),
                (F(2 * p, den), "Squaring is not doubling."), (F(p * p, q), f"The constant in the denominator counts: {m(q)} {sg(-k)} = {m(den)}."), (-val, "Check the signs: a square is never negative."), (F(p * p, q) - k, f"The whole of g(x) {sg(-k)} is in the denominator.")],
               sub="limit_laws", tags=["limits", "properties"],
               why=f"The denominator tends to {m(q)} {sg(-k)} = {m(den)}, which is not 0. So the limit is ({m(p)})²/{bracket(den)} = {m(val)}.")


@retrying
def lim_squeeze(rng, d):
    """The squeeze theorem."""
    c, L = nz(rng, -4, 5), nz(rng, -6, 8)
    if d == "easy":
        k = rng.choice([1, 1, 2, 3])
        shift = coef(k, f"{fact(c)}²")
        if c == L:
            raise Degenerate
        return num(rng, f"Suppose {m(L)} − {shift} ≤ f(x) ≤ {m(L)} + {shift} for all x. What is the limit of f(x) "
                        f"as x approaches {m(c)}?", L,
                   [(c, "That is the value that x approaches, not the limit of f(x)."), (0, f"The term {shift} tends to 0, but the {m(L)} stays."),
                    (L + k * c * c, f"That is the upper bound at x = 0. Evaluate the bounds at x = {m(c)}."), (L - k * c * c, f"That is the lower bound at x = 0. Evaluate the bounds at x = {m(c)}."), (L + 4 * k * c * c, f"At x = {m(c)} the expression in parentheses is 0. Check its sign.")],
                   sub="squeeze_theorem", tags=["limits", "squeeze"],
                   why=f"Both bounds tend to {m(L)} as x approaches {m(c)}. f(x) lies between them, so by the squeeze theorem it tends to {m(L)} too.")
    if d == "medium":
        n, trig = rng.choice([2, 4]), rng.choice(["sin", "cos"])
        inner = rng.choice(["1/x", "1/x²", "π/x"])
        return text(rng, f"What is the limit of {m(L)} + x{sup(n)}·{trig}({inner}) as x approaches 0?", m(L),
                    [(m(L + 1), f"{trig}({inner}) does not tend to 1. It keeps moving between −1 and 1, and the factor x{sup(n)} makes the product small."),
                     ("0", f"The product tends to 0, but the {m(L)} stays."), (DNE, f"{trig}({inner}) has no limit, but it stays between −1 and 1, so its product with x{sup(n)} tends to 0.")],
                    sub="squeeze_theorem", tags=["limits", "squeeze"],
                    why=f"{trig}({inner}) lies between −1 and 1, so the product lies between −x{sup(n)} and x{sup(n)}, and both of these "
                        f"tend to 0. The limit is {m(L)} + 0 = {m(L)}.")
    a, j = rng.randint(1, 6), rng.randint(1, 3)
    # 2ajx ≤ f ≤ jx² + ja²; equal at x = a, value 2ja²
    val = 2 * j * a * a
    return num(rng, f"Suppose {2 * a * j}x ≤ f(x) ≤ {coef(j, 'x²')} + {j * a * a} for all x. What is the limit of f(x) as x approaches {a}?", val,
               [(2 * a * j, f"That is the slope of the lower bound. Evaluate the bounds at x = {a}."), (j * a * a, f"That is the upper bound at x = 0. Evaluate it at x = {a}."),
                (0, f"The bounds meet at x = {a}, but their value there is not 0."), (a, "That is the value that x approaches."), (4 * j * a * a, f"The bounds are not added. Each of them is {val} at x = {a}."), (3 * j * a * a, f"At x = {a} the upper bound is {j * a * a} + {j * a * a}.")],
               sub="squeeze_theorem", tags=["limits", "squeeze"],
               why=f"At x = {a} both bounds equal {val}: {2 * a * j}·{a} = {val} and {j * a * a} + {j * a * a} = {val}. "
                   f"By the squeeze theorem the limit of f(x) is {val}.")


@retrying
def lim_continuity_k(rng, d):
    """Choosing a constant that makes a function continuous."""
    c = nz(rng, -4, 5)
    if d == "easy":
        mm, b = nz(rng, 2, 5), nz(rng, -6, 6)
        v = mm * c + b
        k = v - c
        return num(rng, f"Let f(x) = x + k for x < {m(c)} and f(x) = {poly([mm, b])} for x ≥ {m(c)}. For what value "
                        f"of k is f continuous at x = {m(c)}?", k,
                   [(v, f"That is the value both pieces must have at x = {m(c)}, not k."), (b, f"That matches the pieces at x = 0. The boundary is x = {m(c)}."),
                    (v + c, f"Solve {m(c)} + k = {m(v)} for k."), (-k, f"Solve {m(c)} + k = {m(v)} for k. Check the sign."), (mm, "That matches a slope, not the values."), (mm + b - 1, f"That matches the pieces at x = 1. The boundary is x = {m(c)}.")],
                   sub="continuity", tags=["continuity", "piecewise"],
                   why=f"The pieces must agree at x = {m(c)}: {m(c)} + k = {mm}({m(c)}) {sg(b)} = {m(v)}, so k = {m(k)}.")
    if d == "medium":
        c = rng.randint(1, 4) * rng.choice([-1, 1])
        k, dd = nz(rng, -5, 5), nz(rng, -6, 6)
        b = c * c + dd - k * c
        if b == 0:
            raise Degenerate
        v = c * c + dd
        return num(rng, f"Let f(x) = kx {sg(b)} for x < {m(c)} and f(x) = x² {sg(dd)} for x ≥ {m(c)}. For what value "
                        f"of k is f continuous at x = {m(c)}?", k,
                   [(v, f"That is the value both pieces must have at x = {m(c)}, not k."), (-k, "Check the sign when solving for k."),
                    (2 * c, "That matches the slopes. Continuity needs the values to match."), (k * c, f"That is k times {bracket(c)}. Divide by {m(c)}."), (F(v, c), f"The first piece is k({m(c)}) {sg(b)}. The {m(b)} is missing."), (F(v + b, c), f"Subtract {bracket(b)} from both sides before dividing.")],
                   sub="continuity", tags=["continuity", "piecewise"],
                   why=f"Both pieces must have the same value at x = {m(c)}: k({m(c)}) {sg(b)} = ({m(c)})² {sg(dd)} = "
                       f"{m(v)}, so k = {m(k)}.")
    a, r = rng.randint(1, 6), nz(rng, -6, 6)
    if r in (a, -a):
        raise Degenerate
    top = poly([1, -(a + r), a * r])
    return num(rng, f"Let f(x) = ({top}) / (x − {a}) for x ≠ {a}, and f({a}) = k. For what value of k is f "
                    f"continuous at x = {a}?", a - r,
               [(0, "0/0 does not mean 0. Factor and cancel first."), (a + r, f"The numerator factors as (x − {a}){fact(r)}. Check the sign of {abs(r)}."),
                (r - a, f"Substitute x = {a} into {fact(r)} and check the signs."), (-r, f"That is {fact(r)} at x = 0. Substitute x = {a}."), (a, f"That is the value of x. k is the limit of f there."), (-a - r, f"That is the coefficient of x. Factor, cancel and substitute x = {a}."), (-a * r, f"Factor first: the factor that is left is {fact(r)}.")],
               sub="removable_discontinuity", tags=["continuity", "removable"],
               why=f"{top} = (x − {a}){fact(r)}, so for x ≠ {a} the function equals x {sg(-r)}, which tends to "
                   f"{m(a - r)}. With k = {m(a - r)} the hole is filled.")


@retrying
def lim_vertical(rng, d):
    """Infinite limits and vertical asymptotes."""
    c = nz(rng, -6, 6)
    if d == "easy":
        a, b = nz(rng, -5, 5), nz(rng, -7, 7)
        if a * c + b == 0:
            raise Degenerate
        return text(rng, f"What is the vertical asymptote of the graph of f(x) = ({poly([a, b])}) / {fact(c)}?",
                    f"x = {m(c)}",
                    [(f"x = {m(-c)}", f"The denominator is 0 at x = {m(c)}, not at x = {m(-c)}."), (f"y = {m(a)}", "That is the horizontal asymptote."),
                     (f"x = {m(F(-b, a))}", "There the numerator is 0: the graph crosses the x-axis.")],
                    sub="vertical_asymptotes", tags=["limits", "asymptotes"],
                    why=f"The denominator is 0 at x = {m(c)} while the numerator is not, so f is unbounded there.")
    if d == "medium":
        k = nz(rng, -7, 7)
        side = rng.choice(["left", "right"])
        sq = rng.random() < 0.35
        pos = (k > 0) if sq else (k > 0) == (side == "right")
        den = f"{fact(c)}²" if sq else fact(c)
        s = "positive" if sq or side == "right" else "negative"
        return text(rng, f"What is the limit of {m(k)} / {den} as x approaches {m(c)} from the {side}?",
                    "∞" if pos else "−∞",
                    [("−∞" if pos else "∞", f"{'A square is positive on both sides' if sq else f'On the {side} of {m(c)}, x {sg(-c)} is {s}'}, and the numerator is {'positive' if k > 0 else 'negative'}."),
                     ("0", "The denominator tends to 0, not the quotient. Dividing by a number close to 0 gives a large result."),
                     (m(k), "For that the denominator would have to tend to 1. It tends to 0.")],
                    sub="infinite_limits", tags=["limits", "infinite"],
                    why=f"{f'The denominator is a square, so near x = {m(c)}' if sq else f'On the {side} of {m(c)}'} the denominator is a small {s} number. "
                        f"The numerator is {'positive' if k > 0 else 'negative'}, so the quotient tends to "
                        f"{'∞' if pos else '−∞'}.")
    a, b, c = rng.sample([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6], 3)
    top, bot = poly([1, -(a + b), a * b]), poly([1, -(a + c), a * c])
    return text(rng, f"Which statement describes the graph of f(x) = ({top}) / ({bot})?",
                f"It has a hole at x = {m(a)} and a vertical asymptote at x = {m(c)}",
                [(f"It has vertical asymptotes at x = {m(a)} and x = {m(c)}", f"The factor {fact(a)} cancels. It gives a hole, not an asymptote."),
                 (f"It has a hole at x = {m(c)} and a vertical asymptote at x = {m(a)}", f"The factor that cancels is {fact(a)}, so the hole is at x = {m(a)}."),
                 (f"It has a hole at x = {m(a)} and a vertical asymptote at x = {m(b)}", f"At x = {m(b)} the numerator is 0. An asymptote needs a denominator of 0.")],
                sub="vertical_asymptotes", tags=["limits", "asymptotes", "removable"],
                why=f"f(x) = {fact(a)}{fact(b)} / ({fact(a)}{fact(c)}). The common factor gives a hole at "
                    f"x = {m(a)}. The other zero of the denominator gives an asymptote at x = {m(c)}.")


# numerator, denominator, limit at ∞, reason: which of the two grows faster
def _growth(rng):
    n, k = rng.randint(2, 9), rng.randint(2, 9)
    e, g = rng.choice([("eˣ", "exponential function"), ("e^(2x)", "exponential function"), ("2ˣ", "exponential function"), ("e^(0.1x)", "exponential function")])
    power, log = f"{k}x{sup(n)}", f"{k} ln x"
    small = "x" if rng.random() < 0.4 else rng.choice(["√x", "x²"])
    return rng.choice([(power, e, "0", f"In the end the {g} {e} grows faster than any power of x, so the denominator wins."),
                       (e, power, "∞", f"In the end the {g} {e} grows faster than any power of x, so the numerator wins."),
                       (log, small, "0", f"A logarithm grows more slowly than any positive power of x, so the denominator wins."),
                       (small, log, "∞", f"Any positive power of x grows faster than a logarithm, so the numerator wins."),
                       (log, e, "0", f"A logarithm grows far more slowly than the {g} {e}, so the denominator wins.")]), k, n


@retrying
def lim_growth(rng, d):
    """Limits at infinity with exponentials and logarithms."""
    p, q, a, b = nz(rng, -6, 6), nz(rng, 2, 7), nz(rng, -8, 8), nz(rng, -8, 8)
    expr = f"({coef(p, 'eˣ')} {sg(a)}) / ({coef(q, 'eˣ')} {sg(b)})"
    at0 = F(p + a, q + b) if q + b else None
    if d == "easy":
        return num(rng, f"What is the limit of {expr} as x approaches ∞?", F(p, q),
                   [(F(a, b), "That is the limit as x approaches −∞, where eˣ tends to 0."), (0, "Top and bottom grow at the same rate, so the limit is not 0."),
                    (F(q, p), f"The coefficient from the numerator, {m(p)}, goes on top."), (F(-p, q), "Check the signs of the coefficients of eˣ."), *([(at0, "That is the value at x = 0, not the behavior for large x.")] if at0 is not None else [])],
                   sub="limits_at_infinity", tags=["limits", "infinity", "exponential"],
                   why=f"Divide top and bottom by eˣ. The constants then tend to 0, and the limit is {ratio(p, q)}.")
    if d == "medium":
        (top, bot, ans, why), k, n = _growth(rng)
        slow = "The denominator grows faster" if ans == "0" else "The numerator grows faster"
        return text(rng, f"What is the limit of ({top}) / ({bot}) as x approaches ∞?", ans,
                    [("∞" if ans == "0" else "0", f"{slow} in the long run, even if it starts out smaller."), ("1", f"The limit is 1 only when both grow alike. {slow}."), (str(k) if ans == "0" else f"1/{k}", f"A constant factor does not matter here. {slow}.")],
                    sub="growth_rates", tags=["limits", "infinity", "growth"], why=why)
    return num(rng, f"What is the limit of {expr} as x approaches −∞?", F(a, b),
               [(F(p, q), "That is the limit as x approaches ∞. For x far below 0, eˣ is close to 0."), (0, "Only the terms with eˣ tend to 0. The constants stay."),
                (F(b, a), f"The constant from the numerator, {m(a)}, goes on top."), (F(-a, b), "Check the signs of the two constants."), *([(at0, "That is the value at x = 0, not the behavior far to the left.")] if at0 is not None else [])],
               sub="limits_at_infinity", tags=["limits", "infinity", "exponential"],
               why=f"As x approaches −∞, eˣ tends to 0. What is left is {ratio(a, b)}.")


# --------------------------------------------------------------------------- Unit 2: the derivative

@retrying
def dv_differentiable(rng, d):
    """Where a function is, and is not, differentiable."""
    c = nz(rng, -5, 6)
    if d == "easy":
        k, b = nz(rng, 2, 5), nz(rng, -6, 6)
        return num(rng, f"At what value of x is f(x) = {k}|x {sg(-c)}| {sg(b)} not differentiable?", c,
                   [(-c, f"x {sg(-c)} is 0 at x = {m(c)}, not at x = {m(-c)}."), (b, "That is the value of f at the corner. The question asks for x."),
                    (0, f"The corner has moved: it is where x {sg(-c)} is 0."), (k, "That is the slope on the right side of the corner."), (k * abs(c) + b, "That is f(0)."), (c + b, f"Only x {sg(-c)} decides where the corner is.")],
                   sub="differentiability", tags=["derivative", "differentiability"],
                   why=f"The graph has a corner where x {sg(-c)} = 0, that is at x = {m(c)}. The slopes on the two sides "
                       f"are {m(-k)} and {k}.")
    c = rng.randint(1, 5) * rng.choice([-1, 1])
    p = nz(rng, -6, 6)
    stem = (f"Let f(x) = x² {sg(p)} for x ≤ {m(c)} and f(x) = ax + b for x > {m(c)}. If f is differentiable at "
            f"x = {m(c)}, ")
    v, b = c * c + p, p - c * c
    if d == "medium":
        return num(rng, stem + "what is the value of a?", 2 * c,
                   [(c, "The derivative of x² is 2x."), (v, f"That is f({m(c)}). The slope is what a stands for."),
                    (b, "That is b."), (-2 * c, f"The slope of x² at x = {m(c)} is 2·{bracket(c)}."), (2, f"The derivative 2x has to be evaluated at x = {m(c)}."), (c * c, f"That is x² at x = {m(c)}. The slope there is 2x."), (2 * c + p, f"The derivative of the constant {m(p)} is 0.")],
                   sub="differentiability", tags=["derivative", "differentiability", "piecewise"],
                   why=f"The slopes on the two sides must match. The derivative of x² {sg(p)} at x = {m(c)} is 2({m(c)}) = {m(2 * c)}, so a = {m(2 * c)}.")
    return num(rng, stem + "what is the value of b?", b,
               [(v, f"That is f({m(c)}). The line has that height at x = {m(c)}, not at x = 0."), (p, f"That is the constant of the first piece. Match the values at x = {m(c)}."),
                (v + 2 * c * c, f"Solve {m(2 * c)}·{bracket(c)} + b = {m(v)} for b: subtract {2 * c * c}."), (2 * c, "That is a."), (p - 2 * c * c, f"The value to match is {m(v)}, not {m(p)}."), (-b, f"Solve {m(2 * c)}·{bracket(c)} + b = {m(v)} for b. Check the sign.")],
               sub="differentiability", tags=["derivative", "differentiability", "piecewise"],
               why=f"Matching slopes gives a = 2({m(c)}) = {m(2 * c)}. Matching values gives {m(2 * c)}·{bracket(c)} + b = {m(v)}, so b = {m(b)}.")


@retrying
def dv_product_quotient(rng, d):
    """Product and quotient rules."""
    a, b, c, e = nz(rng, -4, 5), nz(rng, -5, 5), nz(rng, -4, 4), nz(rng, -5, 6)
    x0 = rng.randint(-2, 3)
    u, v = a * x0 + b, c * x0 + e
    if d == "easy":
        val = a * v + c * u
        U, V = f"({poly([a, b])})", f"({poly([c, e])})"
        return num(rng, f"Let f(x) = {U}{V}. What is f′({m(x0)})?", val,
                   [(a * c, "The derivative of a product is not the product of the derivatives."), (u * v, f"That is f({m(x0)}), not f′({m(x0)})."),
                    (a * v, f"The product rule has a second term, {U} times {m(c)}."), (a * v - c * u, "The product rule adds the two terms."), (c * u, f"The product rule has another term, {m(a)} times {V}."), (a * u + c * v, "Each derivative is multiplied by the other factor."), (a * e + b * c, f"That is f′(0). Substitute x = {m(x0)}.")],
                   sub="product_rule", tags=["derivative", "product-rule"],
                   why=f"f′(x) = {term(a, V)} + {U}({m(c)}). At x = {m(x0)}: {m(a * v)} + {bracket(c * u)} = {m(val)}.")
    if d == "medium":
        top = a * e - b * c
        if v == 0 or top == 0 or abs(v) == 1:
            raise Degenerate
        val = F(top, v * v)
        return num(rng, f"Let f(x) = ({poly([a, b])}) / ({poly([c, e])}). What is f′({m(x0)})?", val,
                   [(-val, "The numerator starts with the derivative of the top times the bottom. The other order changes the sign."), (F(a, c), "The derivative of a quotient is not the quotient of the derivatives."),
                    (F(top, v), "The denominator is squared."), (F(u, v), f"That is f({m(x0)}), not f′({m(x0)})."), (F(a * v + u * c, v * v), "The quotient rule subtracts in the numerator."), (F(a, v), "The numerator needs both terms of the quotient rule."), (F(top, c * c), f"The denominator is the square of the bottom, ({m(v)})², not of its derivative.")],
                   sub="quotient_rule", tags=["derivative", "quotient-rule"],
                   why=f"f′(x) = [{term(a, f'({poly([c, e])})')} − ({poly([a, b])})({m(c)})] / ({poly([c, e])})². At x = {m(x0)}: "
                       f"[{m(a * v)} − {bracket(u * c)}]/{v * v} = {ratio(top, v * v)}.")
    n, k = rng.randint(2, 5), rng.randint(2, 6)
    g, dg, sign = rng.choice([("sin x", "cos x", "+"), ("eˣ", "eˣ", "+"), ("cos x", "sin x", "−"), ("ln x", None, "+")])
    low = f"x{sup(n - 1)}" if n > 2 else "x"
    term1 = f"{k * n}{low}·{g}"
    term2 = f"{k}{low}" if dg is None else f"{k}x{sup(n)}·{dg}"
    right = f"{term1} {sign} {term2}"
    both = (f"{k * n}" + ("" if n == 2 else "x" if n == 3 else f"x{sup(n - 2)}")) if dg is None else \
        f"{'−' if sign == '−' else ''}{k * n}{low}·{dg}"
    slip = {"sin x": "The derivative of sin x is cos x, with a plus sign.", "eˣ": "The product rule adds the two terms.", "cos x": "The derivative of cos x is −sin x.", "ln x": "The product rule adds the two terms."}[g]
    return text(rng, f"What is the derivative of f(x) = {k}x{sup(n)}·{g}?", right,
                [(both, "That multiplies the two derivatives. The product rule has two terms."),
                 (f"{term1} {'+' if sign == '−' else '−'} {term2}", slip),
                 (f"{k}x{sup(n)}·{g} {sign} {term2}", f"In the first term {k}x{sup(n)} has to be differentiated.")],
                sub="product_rule", tags=["derivative", "product-rule"],
                why=f"Derivative of the first times the second, plus the first times the derivative of the second: {right}.")


# --------------------------------------------------------------------------- Unit 3: inverse trigonometric functions

@retrying
def ch_inverse_trig(rng, d):
    """Derivatives of inverse trigonometric functions."""
    k = rng.randint(2, 9)
    if d == "easy":
        fn, form, near = rng.choice([("arctan", "u′/(1 + u²)", "1 + 0"), ("arcsin", "u′/√(1 − u²)", "√(1 − 0)")])
        j = rng.choice([1, 1, 2, 3, 5])
        return num(rng, f"Let f(x) = {'' if j == 1 else f'{j} '}{fn}({k}x). What is f′(0)?", j * k,
                   [(j, f"Multiply by the derivative of the inside, {k}."), (0, f"That is f(0). The slope there is not 0."),
                    (F(j, k), f"Multiply by the derivative of the inside, {k}. Do not divide."), (F(j * k, 1 + k * k) if fn == "arctan" else j * k * k, f"At x = 0 the inside, {k}x, is 0."), (-j * k, f"{fn} increases, so its slope is positive."), (j + k, f"The factors {j} and {k} are multiplied.") if j > 1 else (F(k, 2), f"At x = 0 the denominator is {near} = 1.")],
                   sub="inverse_trig_derivatives", tags=["derivative", "inverse-trig"],
                   why=f"The derivative of {fn}(u) is {form}. With u = {k}x and x = 0 the denominator is 1, so f′(0) = {f'{j}·{k} = {j * k}' if j > 1 else k}.")
    if d == "medium":
        if rng.random() < 0.5:
            return text(rng, f"What is the derivative of f(x) = arctan({k}x)?", f"{k}/(1 + {k * k}x²)",
                        [(f"1/(1 + {k * k}x²)", f"Multiply by the derivative of the inside, {k}."),
                         (f"{k}/(1 + {k}x²)", f"Square the whole inside: ({k}x)² = {k * k}x²."),
                         (f"{k}/√(1 − {k * k}x²)", f"That is the derivative of arcsin({k}x).")],
                        sub="inverse_trig_derivatives", tags=["derivative", "inverse-trig"],
                        why=f"The derivative of arctan(u) is u′/(1 + u²). With u = {k}x this is {k}/(1 + {k * k}x²).")
        return text(rng, f"What is the derivative of f(x) = arcsin({k}x)?", f"{k}/√(1 − {k * k}x²)",
                    [(f"1/√(1 − {k * k}x²)", f"Multiply by the derivative of the inside, {k}."),
                     (f"{k}/√(1 − {k}x²)", f"Square the whole inside: ({k}x)² = {k * k}x²."),
                     (f"{k}/(1 + {k * k}x²)", f"That is the derivative of arctan({k}x).")],
                    sub="inverse_trig_derivatives", tags=["derivative", "inverse-trig"],
                    why=f"The derivative of arcsin(u) is u′/√(1 − u²). With u = {k}x this is {k}/√(1 − {k * k}x²).")
    a = rng.randint(1, 4)
    k = rng.randint(1, 5)
    if rng.random() < 0.5:
        val = F(k, 1 + k * k * a * a)
        if k == 1:
            raise Degenerate
        return num(rng, f"Let f(x) = arctan({k}x). What is f′({a})?", val,
                   [(F(1, 1 + k * k * a * a), f"Multiply by the derivative of the inside, {k}."), (F(k, 1 + k * a * a), f"Square the whole inside: ({k}·{a})² = {k * k * a * a}."),
                    (F(k, 1 + k * a), f"The denominator is 1 + u², and u is {k * a}."), (F(k, k * k * a * a), "The 1 in the denominator, 1 + u², is missing."), (F(k * a, 1 + k * k * a * a), f"The derivative of {k}x is {k}, with no x.")],
                   sub="inverse_trig_derivatives", tags=["derivative", "inverse-trig"],
                   why=f"f′(x) = {k}/(1 + {k * k}x²), so f′({a}) = {ratio(k, 1 + k * k * a * a)}.")
    # arctan(x²) or arctan(x/a)
    if rng.random() < 0.5:
        val = F(2 * a, 1 + a ** 4)
        return num(rng, f"Let f(x) = arctan(x²). What is f′({a})?", val,
                   [(F(1, 1 + a ** 4), "Multiply by the derivative of the inside, 2x."), (F(2 * a, 1 + a * a), f"The denominator is 1 + u², and u is x². So it is 1 + {a}⁴."), (F(a, 1 + a ** 4), "The derivative of x² is 2x."), (F(2, 1 + a ** 4), "The derivative of x² is 2x, not 2."), (F(2 * a, a ** 4), "The 1 in the denominator, 1 + u², is missing."), (F(1, 1 + a * a), "That is the derivative of arctan x.")],
                   sub="inverse_trig_derivatives", tags=["derivative", "inverse-trig"],
                   why=f"f′(x) = 2x/(1 + x⁴), so f′({a}) = {ratio(2 * a, 1 + a ** 4)}.")
    q = rng.randint(2, 6)
    val = F(q, q * q + a * a)
    return num(rng, f"Let f(x) = arctan(x/{q}). What is f′({a})?", val,
               [(F(q * q, q * q + a * a), f"Multiply by the derivative of the inside, 1/{q}."), (F(q * q * q, q * q + a * a), f"The derivative of x/{q} is 1/{q}, not {q}."), (F(1, q * (1 + a * a)), f"Square the whole inside: ({a}/{q})²."), (F(1, 1 + a * a), "That is the derivative of arctan x."), (F(1, q * q + a * a), f"(1/{q})/(1 + x²/{q * q}) = {q}/({q * q} + x²).")],
               sub="inverse_trig_derivatives", tags=["derivative", "inverse-trig"],
               why=f"f′(x) = (1/{q})/(1 + x²/{q * q}) = {q}/({q * q} + x²), so f′({a}) = {ratio(q, q * q + a * a)}.")


# --------------------------------------------------------------------------- Unit 4: contextual applications

# letter, what it is, unit, time unit, one time unit, may rise, may fall, sizes of the rate
CONTEXTS = [("W", "the volume of water in a tank", "liters", "minutes", "minute", 1, 1, (3, 12)), ("P", "the population of a town", "people", "years", "year", 1, 1, (20, 90)),
            ("T", "the temperature of a cup of coffee", "degrees Celsius", "minutes", "minute", 0, 1, (2, 6)), ("H", "the height of a sunflower", "centimeters", "weeks", "week", 1, 0, (4, 20)),
            ("M", "the mass of a block of melting ice", "grams", "minutes", "minute", 0, 1, (5, 30)), ("D", "the depth of the snow on a roof", "inches", "hours", "hour", 1, 1, (1, 2)),
            ("A", "the amount of a drug in the bloodstream", "milligrams", "hours", "hour", 0, 1, (5, 25)), ("N", "the number of visitors in a museum", "people", "minutes", "minute", 1, 1, (3, 20)),
            ("L", "the depth of a river", "centimeters", "days", "day", 1, 1, (3, 15))]


@retrying
def ca_interpret(rng, d):
    """What a derivative means in context, and its units."""
    f, what, unit, tunit, one, up_ok, down_ok, (lo, hi) = rng.choice(CONTEXTS)
    v, a = rng.randint(lo, hi), rng.randint(2, 9)
    if v == a:
        raise Degenerate
    stem = f"Let {f}(t) be {what}, in {unit}, after t {tunit}. "
    if d == "easy":
        neg = rng.random() < 0.5 if up_ok and down_ok else bool(down_ok)
        way, other = ("decreasing", "increasing") if neg else ("increasing", "decreasing")
        u = units(v, unit)
        return text(rng, stem + f"What does {f}′({a}) = {m(-v if neg else v)} mean?",
                    f"At t = {a}, {what} is {way} at a rate of {v} {u} per {one}",
                    [(f"At t = {a}, {what} is {other} at a rate of {v} {u} per {one}", f"The derivative is {'negative' if neg else 'positive'}, so the function is {way}."),
                     (f"At t = {a}, {what} is {v} {u}, and it is {way}", f"That describes the value {f}({a}). The derivative is a rate."),
                     (f"From t = 0 to t = {a}, {what} has {'fallen' if neg else 'risen'} by {v} {u} in all", "The derivative is a rate at one moment, not the total change.")],
                    sub="derivative_meaning", tags=["derivative", "context"],
                    why=f"{f}′({a}) is the instantaneous rate of change at t = {a}. It is {'negative' if neg else 'positive'}, so {what} is {way}, by {v} {u} per {one}.")
    if d == "medium":
        first = rng.random() < 0.5
        once, twice = f"{unit} per {one}", f"{unit} per {one} per {one}"
        right = once if first else twice
        wrong = [(unit, f"Those are the units of {f}(t). Each derivative divides by one more {one}."),
                 (twice, f"Those are the units of {f}″(t), the rate of change of the rate.") if first else (once, f"Those are the units of {f}′(t). The second derivative divides by one more {one}."),
                 (f"{unit} times {tunit}", "A derivative divides by the units of t. Multiplying belongs to integrals.")]
        return text(rng, stem + f"What are the units of {f}{'′' if first else '″'}(t)?", _cap(right), [(_cap(o), n) for o, n in wrong],
                    sub="derivative_units", tags=["derivative", "units"],
                    why=f"Each differentiation with respect to t divides the units by {tunit}: {right}.")
    up = rng.random() < 0.5 if up_ok and down_ok else bool(up_ok)
    rising = rng.random() < 0.5
    say = lambda i, r: f"It is {'increasing' if i else 'decreasing'}, and its rate of change is {'increasing' if r else 'decreasing'}"
    n1 = f"{f}′ is {'positive' if up else 'negative'}, so {f} itself is {'increasing' if up else 'decreasing'}."
    n2 = f"{f}″ is {'positive' if rising else 'negative'}, so {f}′, the rate of change, is {'increasing' if rising else 'decreasing'}."
    return text(rng, stem + f"At t = {a}, {f}′(t) is {'positive' if up else 'negative'} and {f}″(t) is "
                            f"{'positive' if rising else 'negative'}. Which statement describes {f}(t) at that time?",
                say(up, rising), [(say(not up, rising), n1), (say(up, not rising), n2), (say(not up, not rising), n1 + " " + n2)],
                sub="derivative_meaning", tags=["derivative", "context", "second-derivative"], why=n1 + " " + n2)


def _cap(s):
    return s[0].upper() + s[1:]


@retrying
def ca_related_shapes(rng, d):
    """Related rates with squares, cubes and moving objects."""
    s, k = rng.randint(3, 12), rng.randint(2, 6)
    if d == "easy":
        return num(rng, f"The side of a square grows at {k} centimeters per second. How fast is its area increasing, "
                        f"in square centimeters per second, when the side is {s} centimeters long?", 2 * s * k,
                   [(s * k, "dA/dt = 2s·(ds/dt): the factor 2 is missing."), (s * s * k, f"The derivative of s² is 2s·(ds/dt). That uses s² = {s * s} itself."),
                    (2 * k, f"dA/dt = 2s·(ds/dt): the side, {s}, is missing."), (4 * k, "That is how fast the perimeter grows."), (s * s, "That is the area at that moment, not its rate of change."), (2 * s, f"dA/dt = 2s·(ds/dt): the rate {k} is missing.")],
                   sub="related_rates", tags=["related-rates"],
                   why=f"A = s², so dA/dt = 2s·(ds/dt) = 2({s})({k}) = {2 * s * k}.")
    if d == "medium":
        if rng.random() < 0.5:
            return num(rng, f"Each edge of a cube grows at {k} centimeters per second. How fast is its volume increasing, "
                            f"in cubic centimeters per second, when each edge is {s} centimeters long?", 3 * s * s * k,
                       [(s * s * k, "dV/dt = 3s²·(ds/dt): the factor 3 is missing."), (3 * s * k, "dV/dt = 3s²·(ds/dt): the edge is squared."),
                        (s ** 3 * k, f"The derivative of s³ is 3s²·(ds/dt). That uses s³ = {s ** 3} itself."), (12 * s * k, "That is how fast the surface area grows."), (3 * s * s, f"dV/dt = 3s²·(ds/dt): the rate {k} is missing."), (s ** 3, "That is the volume at that moment, not its rate of change.")],
                       sub="related_rates", tags=["related-rates"],
                       why=f"V = s³, so dV/dt = 3s²·(ds/dt) = 3({s * s})({k}) = {3 * s * s * k}.")
        q = rng.randint(1, 5)
        dv = 3 * s * s * q
        return num(rng, f"The volume of a cube increases at {dv} cubic centimeters per second. How fast is each edge growing, in centimeters per second, when it is {s} centimeters long?", q,
                   [(3 * q, "dV/dt = 3s²·(ds/dt): divide by 3 as well."), (F(dv, 3 * s), f"dV/dt = 3s²·(ds/dt): the edge is squared, so divide by {3 * s * s}."), (F(dv, s ** 3), f"The derivative of s³ is 3s²·(ds/dt), not s³."), (F(dv, 6 * s * s), "That divides by the surface area, 6s². The derivative of s³ is 3s².")],
                   sub="related_rates", tags=["related-rates"],
                   why=f"V = s³, so dV/dt = 3s²·(ds/dt). Then {dv} = {3 * s * s}·(ds/dt), and ds/dt = {q}.")
    u, v = rng.choice([(30, 40), (20, 10), (40, 30), (10, 30), (50, 25), (15, 20), (5, 10), (25, 50), (60, 45), (35, 20)])
    x, y, z = rng.choice([(3, 4, 5), (6, 8, 10), (9, 12, 15), (4, 3, 5), (8, 6, 10)])
    toward = rng.random() < 0.4
    val = F(x * u - y * v, z) if toward else F(x * u + y * v, z)
    if val == 0:
        raise Degenerate
    move = (f"Car A travels east, away from an intersection, at {u} miles per hour. Car B travels south, toward the same intersection, at {v} miles per hour. At a certain moment car A is {x} miles east of the intersection and car B is {y} miles north of it. "
            f"At what rate is the distance between them changing at that moment, in miles per hour? (A negative rate means that the distance is decreasing.)") if toward else \
           (f"Car A travels east at {u} miles per hour and car B travels north at {v} miles per hour, both away from the same intersection. At a certain moment car A is {x} miles and car B is {y} miles from the intersection. "
            f"How fast is the distance between them increasing at that moment, in miles per hour?")
    t = -v if toward else v
    return num(rng, move, val,
               [(u + t, "The distance between them is a hypotenuse. The two speeds do not simply add."), (F(y * u + x * t, z), "Each car's distance goes with its own speed."), (F(x * u - y * t, z), f"Car B's distance from the intersection is {'decreasing' if toward else 'increasing'}, so dy/dt is {m(t)}."),
                (x * u + y * t, f"Divide by the distance between the cars, {z}."), (z, "That is the distance between the cars, not its rate of change."), (-val, "Check the signs of the two rates.")],
               sub="related_rates", tags=["related-rates"],
               why=f"z² = x² + y² gives z·(dz/dt) = x·(dx/dt) + y·(dy/dt). With x = {x}, y = {y} and z = {z}: "
                   f"dz/dt = ({x}·{u} {'−' if toward else '+'} {y}·{v})/{z} = {m(val)}.")


RELATIONS = [("the area A of a circle of radius r", "A = πr²", "dA/dt = 2πr·(dr/dt)",
              [("dA/dt = πr²·(dr/dt)", "The derivative of r² is 2r·(dr/dt)."), ("dA/dt = 2π·(dr/dt)", "The derivative of r² is 2r·(dr/dt): the r is missing."), ("dA/dt = 2πr", "r changes with time too, so the factor dr/dt is needed.")], "easy"),
             ("the area A of a square of side s", "A = s²", "dA/dt = 2s·(ds/dt)",
              [("dA/dt = s²·(ds/dt)", "The derivative of s² is 2s·(ds/dt)."), ("dA/dt = 2·(ds/dt)", "The derivative of s² is 2s·(ds/dt): the s is missing."), ("dA/dt = 2s", "s changes with time too, so the factor ds/dt is needed.")], "easy"),
             ("the circumference C of a circle of radius r", "C = 2πr", "dC/dt = 2π·(dr/dt)",
              [("dC/dt = 2πr·(dr/dt)", "The derivative of 2πr with respect to r is 2π, with no r."), ("dC/dt = 2π", "r changes with time too, so the factor dr/dt is needed."), ("dC/dt = πr²·(dr/dt)", "That uses the area, πr². Here C = 2πr is differentiated.")], "easy"),
             ("the area A of a triangle of fixed base 10 and height h", "A = 5h", "dA/dt = 5·(dh/dt)",
              [("dA/dt = 5h·(dh/dt)", "The derivative of 5h with respect to h is 5, with no h."), ("dA/dt = 5", "h changes with time too, so the factor dh/dt is needed."), ("dA/dt = 10·(dh/dt)", "The area is half the base times the height.")], "easy"),
             ("the volume V of a cube of edge s", "V = s³", "dV/dt = 3s²·(ds/dt)",
              [("dV/dt = s³·(ds/dt)", "The derivative of s³ is 3s²·(ds/dt)."), ("dV/dt = 3s²", "s changes with time too, so the factor ds/dt is needed."), ("dV/dt = 3s·(ds/dt)", "The exponent goes down from 3 to 2, not to 1.")], "medium"),
             ("the volume V of a sphere of radius r", "V = (4/3)πr³", "dV/dt = 4πr²·(dr/dt)",
              [("dV/dt = (4/3)πr²·(dr/dt)", "The exponent 3 comes down as a factor and cancels the 3 in 4/3."), ("dV/dt = 4πr²", "r changes with time too, so the factor dr/dt is needed."), ("dV/dt = 4πr³·(dr/dt)", "The exponent goes down from 3 to 2.")], "medium"),
             ("the surface area S of a sphere of radius r", "S = 4πr²", "dS/dt = 8πr·(dr/dt)",
              [("dS/dt = 4πr²·(dr/dt)", "The derivative of r² is 2r·(dr/dt)."), ("dS/dt = 8πr", "r changes with time too, so the factor dr/dt is needed."), ("dS/dt = 8π·(dr/dt)", "The derivative of r² is 2r·(dr/dt): the r is missing.")], "medium"),
             ("the distances x and y of a ladder's base and top from a corner, for a ladder of fixed length L", "x² + y² = L²", "x·(dx/dt) + y·(dy/dt) = 0",
              [("x·(dx/dt) + y·(dy/dt) = L", "L is constant, so the derivative of L² is 0."), ("(dx/dt)² + (dy/dt)² = 0", "The derivative of x² is 2x·(dx/dt), not (dx/dt)²."), ("x·(dy/dt) + y·(dx/dt) = 0", "The derivative of x² has the factor dx/dt, and that of y² the factor dy/dt.")], "medium"),
             ("the volume V of water of depth h in a cylinder of fixed radius R", "V = πR²h", "dV/dt = πR²·(dh/dt)",
              [("dV/dt = 2πRh·(dh/dt)", "R is fixed. Only h changes with time."), ("dV/dt = πR²h·(dh/dt)", "The derivative of h is dh/dt, with no h left."), ("dV/dt = 2πR·(dh/dt)", "R² is a constant factor. It is not differentiated.")], "hard"),
             ("the area A of a rectangle whose length x and width y both change", "A = xy", "dA/dt = x·(dy/dt) + y·(dx/dt)",
              [("dA/dt = (dx/dt)·(dy/dt)", "The derivative of a product is not the product of the derivatives."), ("dA/dt = x·(dx/dt) + y·(dy/dt)", "Each rate is multiplied by the other side."), ("dA/dt = xy·(dx/dt)·(dy/dt)", "The product rule adds two terms.")], "hard"),
             ("the volume V of a cone whose height h always equals its radius", "V = (1/3)πh³", "dV/dt = πh²·(dh/dt)",
              [("dV/dt = (1/3)πh²·(dh/dt)", "The exponent 3 comes down as a factor and cancels the 3 in 1/3."), ("dV/dt = πh³·(dh/dt)", "The exponent goes down from 3 to 2."), ("dV/dt = πh²", "h changes with time too, so the factor dh/dt is needed.")], "hard"),
             ("the angle θ of elevation to a balloon at height h, seen from a point a fixed distance D away", "tan θ = h/D", "sec²θ·(dθ/dt) = (1/D)·(dh/dt)",
              [("dθ/dt = (1/D)·(dh/dt)", "The derivative of tan θ is sec²θ·(dθ/dt)."), ("sec²θ = (1/D)·(dh/dt)", "θ changes with time too, so the factor dθ/dt is needed."), ("tan θ·(dθ/dt) = (1/D)·(dh/dt)", "The derivative of tan θ is sec²θ·(dθ/dt), not tan θ·(dθ/dt).")], "hard"),
             ("the volume V of a cylinder whose radius r and height h both change", "V = πr²h", "dV/dt = πr²·(dh/dt) + 2πrh·(dr/dt)",
              [("dV/dt = 2πr·(dr/dt)·(dh/dt)", "The derivative of a product is not the product of the derivatives."), ("dV/dt = πr²·(dh/dt)", "r changes too, so the product rule gives a second term."), ("dV/dt = πr²·(dh/dt) + πrh·(dr/dt)", "The derivative of r² is 2r·(dr/dt): the 2 is missing.")], "hard")]


def ca_related_setup(rng, d):
    """Setting up a related-rates equation."""
    what, eq, right, wrong, _ = rng.choice([r for r in RELATIONS if r[4] == d])
    lead = rng.choice(["Differentiating with respect to time t, which equation relates the rates of change?",
                       "Which equation results from differentiating both sides with respect to time t?"])
    return text(rng, f"A related-rates problem involves {what}, linked by {eq}. {lead}", right, wrong,
                sub="related_rates_setup", tags=["related-rates", "setup"],
                why=f"Differentiate {eq} with respect to t. Each quantity that changes brings in its own rate by the chain rule: {right}.")


@retrying
def ca_lhopital_forms(rng, d):
    """L'Hôpital's rule beyond the simplest cases."""
    a, b = rng.randint(2, 7), rng.randint(2, 6)
    if d == "easy":
        n, mm = rng.sample(range(2, 10), 2)
        return num(rng, f"What is the limit of (x{sup(n)} − 1) / (x{sup(mm)} − 1) as x approaches 1?", F(n, mm),
                   [(1, "Top and bottom both tend to 0, but not at the same rate."), (0, "0/0 does not mean 0. Use L'Hôpital's rule."),
                    (F(mm, n), f"The derivative of the numerator, {n}x{sup(n - 1) if n > 2 else ''}, goes on top."), (n - mm, "Divide the two derivatives, do not subtract the exponents."), (F(n - 1, mm - 1) if mm > 2 else n, f"At x = 1 the derivative of x{sup(n)} is {n}, not {n - 1}." if mm > 2 else f"The derivative of the denominator is {mm} at x = 1.")],
                   sub="lhopital", tags=["limits", "lhopital"],
                   why=f"The form is 0/0. Differentiating top and bottom gives {n}x{sup(n - 1) if n > 2 else ''} / ({mm}x{sup(mm - 1) if mm > 2 else ''}), "
                       f"which tends to {ratio(n, mm)}.")
    if d == "medium":
        val, e = F(a * a, 2 * b), ekx(a)
        return num(rng, f"What is the limit of ({e} − 1 − {a}x) / ({b}x²) as x approaches 0?", val,
                   [(F(a, 2 * b), f"Each derivative of {e} brings out a factor of {a}, so {a}·{a}."), (0, "After one step the form is still 0/0. Use the rule a second time."),
                    (F(a * a, b), f"The second derivative of {b}x² is {2 * b}, not {b}."), (F(a, b), "After one step the form is still 0/0. Use the rule a second time."), (F(1, 2 * b), f"Each derivative of {e} brings out a factor of {a}."), (F(2 * b, a * a), "The derivatives of the numerator go on top.")],
                   sub="lhopital", tags=["limits", "lhopital"],
                   why=f"Using L'Hôpital's rule twice gives {a * a}{e} / {2 * b}, which tends to {ratio(a * a, 2 * b)}.")
    if rng.random() < 0.5:
        val = F(a * a, 2 * b)
        return num(rng, f"What is the limit of (1 − cos({a}x)) / ({b}x²) as x approaches 0?", val,
                   [(F(a, 2 * b), f"Each derivative brings out a factor of {a}, so {a}·{a}."), (0, "After one step the form is still 0/0. Use the rule a second time."),
                    (F(a * a, b), f"The second derivative of {b}x² is {2 * b}, not {b}."), (F(-a * a, 2 * b), f"The derivative of −cos({a}x) is +{a} sin({a}x)."), (F(1, 2 * b), f"Each derivative brings out a factor of {a}.")],
                   sub="lhopital", tags=["limits", "lhopital", "trig"],
                   why=f"Using L'Hôpital's rule twice gives {a * a} cos({a}x) / {2 * b}, which tends to {ratio(a * a, 2 * b)}.")
    val = F(-a ** 3, 6)
    return num(rng, f"What is the limit of (sin({a}x) − {a}x) / x³ as x approaches 0?", val,
               [(-val, f"The third derivative of sin({a}x) is −{a ** 3} cos({a}x)."), (0, "After one or two steps the form is still 0/0. Use the rule three times."),
                (F(-a, 6), f"Each of the three derivatives brings out a factor of {a}."), (F(-a ** 3, 3), "The third derivative of x³ is 3·2·1 = 6."), (-a ** 3, "The third derivative of x³ is 6, not 1."), (F(-a * a, 6), f"There are three derivatives, so the factor is {a}·{a}·{a}.")],
               sub="lhopital", tags=["limits", "lhopital", "trig"],
               why=f"Using L'Hôpital's rule three times gives −{a ** 3} cos({a}x) / 6, which tends to {ratio(-a ** 3, 6)}.")


# --------------------------------------------------------------------------- Unit 5: analytical applications

@retrying
def aa_critical(rng, d):
    """Critical points."""
    if d == "easy":
        a, h = nz(rng, -4, 4), nz(rng, -6, 6)
        b, c = -2 * a * h, nz(rng, -9, 9)
        fp = poly([2 * a, b])
        return num(rng, f"At what value of x does f(x) = {poly([a, b, c])} have a critical point?", h,
                   [(-h, f"Solve {fp} = 0 and check the sign."), (c, "That is f(0). A critical point is where f′ is 0."),
                    (2 * h, f"The derivative of {coef(a, 'x²')} is {coef(2 * a, 'x')}, not {coef(a, 'x')}."), (F(h, 2), f"Solve {fp} = 0: divide {m(-b)} by {m(2 * a)}."), (0, f"f′(0) is {m(b)}, not 0."), (_ev([a, b, c], h), "That is the value of f there. The question asks for x."), (b, "That is f′(0). Find where f′ is 0.")],
                   sub="critical_points", tags=["derivative", "critical-points"],
                   why=f"f′(x) = {fp} is 0 when x = {m(h)}.")
    if d == "medium":
        a, c, k = rng.randint(1, 6), nz(rng, -9, 9), rng.choice([1, 1, 2])
        f1 = f"{3 * k}x² − {3 * k * a * a}"
        two = lambda u, v: f"x = {m(u)} and x = {m(v)}"
        return text(rng, f"At which values of x does f(x) = {poly([k, 0, -3 * k * a * a, c])} have a critical point?", two(-a, a),
                    [(f"x = {a} only", f"x² = {a * a} has two solutions, one of them negative."), (two(-3 * a, 3 * a) if a > 1 else two(-3, 3), f"Divide {3 * k * a * a} by {3 * k} before taking the square root."),
                     ("x = 0 only", f"There f″ is 0. Set f′(x) = {f1} equal to 0.")],
                    sub="critical_points", tags=["derivative", "critical-points"],
                    why=f"f′(x) = {f1} = {3 * k}(x − {a})(x + {a}), which is 0 at x = {m(-a)} and x = {a}.")
    roots = sorted(rng.sample(range(-6, 7), 3))
    powers = [rng.choice([1, 2, 3]) for _ in roots]
    count = sum(1 for p in powers if p % 2)
    expr = "".join(fact(r) + (sup(p) if p > 1 else "") for r, p in sorted(zip(roots, powers), key=lambda rp: rp[0] != 0))
    odd = [r for r, p in zip(roots, powers) if p % 2]
    if count == 0:
        raise Degenerate
    return num(rng, f"The derivative of a function f is f′(x) = {expr}. At how many values of x does f have a relative "
                    f"maximum or minimum?", count,
               [(3, "f′ is 0 at three values of x, but at a factor with an even power it does not change sign."),
                (3 - count, "Those are the factors with an even power, where f′ does not change sign."), (sum(powers), "That is the degree of f′. Count the values where f′ changes sign."), (count - 1, "One change of sign has been missed."), (count + 1 if count < 3 else 4, "At a factor with an even power f′ does not change sign." if count < 3 else "f′ is 0 at only three values of x."), (sum(powers) - 1, "Count the values of x where f′ changes sign, not the powers."), (2 if count != 2 else 1, "A factor with power 1 or 3 changes sign at its zero. A factor with power 2 does not.")],
               sub="critical_points", tags=["derivative", "extrema", "sign-analysis"],
               why=f"f′ changes sign only where a factor has an odd power: at {_list([f'x = {m(r)}' for r in odd])}. That is {count}.")


def _list(items):
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


@retrying
def aa_second_test(rng, d):
    """The second derivative test and points of inflection."""
    c = nz(rng, -6, 7)
    if d == "easy":
        v = rng.choice([v for v in range(-9, 10) if v not in (0, c)])
        up = v > 0
        right, other = ("A relative minimum", "A relative maximum") if up else ("A relative maximum", "A relative minimum")
        return text(rng, f"A twice-differentiable function f has f′({m(c)}) = 0 and f″({m(c)}) = {m(v)}. What does f have "
                         f"at x = {m(c)}?", right,
                    [(other, f"f″ is {'positive' if up else 'negative'}, so the graph is concave {'up' if up else 'down'} there: a {'valley' if up else 'hill'}."),
                     ("A point of inflection", f"There f″ would be 0 and change sign. Here it is {m(v)}."),
                     ("Neither a relative maximum nor a relative minimum", "f′ is 0 and f″ is not, so the second derivative test decides.")],
                    sub="second_derivative_test", tags=["derivative", "second-derivative-test"],
                    why=f"f′ is 0, and f″ is {'positive' if up else 'negative'}, so the graph has a horizontal tangent and is concave {'up' if up else 'down'}. That is {right[0].lower() + right[1:]}.")
    if d == "medium":
        a, b, k = rng.randint(1, 5) * rng.choice([-1, 1]), nz(rng, -9, 9), nz(rng, -9, 9)
        j = rng.choice([1, 1, 2, -1])
        f2 = poly([6 * j, -6 * j * a])
        return num(rng, f"At what value of x does the graph of f(x) = {poly([j, -3 * j * a, b, k])} have a point of "
                        f"inflection?", a,
                   [(-a, f"Solve {f2} = 0 and check the sign."), (3 * a, f"f″(x) = {f2}: the derivative of {coef(3 * j, 'x²')} is {coef(6 * j, 'x')}."),
                    (2 * a, f"The first derivative is {poly([3 * j, -6 * j * a, b])}. Differentiate once more."), (0, f"f″(0) is {m(-6 * j * a)}, not 0."), (F(a, 2), f"Solve {f2} = 0: divide by {m(6 * j)}."), (6 * a, f"Divide by {m(6 * j)}.") if j == 1 else (-6 * j * a, "That is f″(0).")],
                   sub="inflection_points", tags=["derivative", "concavity"],
                   why=f"f″(x) = {f2} is 0 at x = {m(a)}, and it changes sign there.")
    a, b = rng.sample(range(-6, 7), 2)
    swap = rng.random() < 0.5
    expr = f"{fact(b)}²{fact(a)}" if swap and a else f"{fact(a)}{fact(b)}²"
    return text(rng, f"The second derivative of a function f is f″(x) = {expr}. At which value or values of x does "
                     f"the graph of f have a point of inflection?", f"x = {m(a)} only",
                [(f"x = {m(min(a, b))} and x = {m(max(a, b))}", f"{fact(b)}² is never negative, so f″ does not change sign at x = {m(b)}."),
                 (f"x = {m(b)} only", f"{fact(b)}² is never negative, so f″ does not change sign at x = {m(b)}."),
                 ("None", f"f″ changes sign at x = {m(a)}, where the factor {fact(a)} does.")],
                sub="inflection_points", tags=["derivative", "concavity", "sign-analysis"],
                why=f"f″ is 0 at both values, but it changes sign only at x = {m(a)}. At x = {m(b)} the squared factor has the same sign "
                    f"on both sides.")


# --------------------------------------------------------------------------- Unit 6: integration

@retrying
def in_accumulation(rng, d):
    """Accumulation functions and the first part of the Fundamental Theorem."""
    a = rng.randint(0, 3)
    co = [nz(rng, -4, 5), nz(rng, -6, 6), nz(rng, -7, 8)]
    if d == "easy":
        c = nz(rng, -3, 4)
        val, lower = _ev(co, c), _ev(co, a)
        if c == a:
            raise Degenerate
        return num(rng, f"Let g(x) be the integral from {a} to x of ({poly(co, 't')}) dt. What is g′({m(c)})?", val,
                   [(val - lower, f"Nothing is subtracted for the lower limit: g′({m(c)}) is the function under the integral at {m(c)}."),
                    (2 * co[0] * c + co[1], "g′ is the function under the integral itself, not its derivative."), (lower, f"That uses the lower limit, {a}. Substitute x = {m(c)}."), (0, "g changes with x, so its derivative is not 0."), (val - co[2], f"The constant {m(co[2])} belongs to the function too."), (_ev(co, -c), f"That uses x = {m(-c)}. Check the sign.")],
                   sub="accumulation_functions", tags=["integration", "ftc"],
                   why=f"By the Fundamental Theorem, g′(x) = {poly(co)}, so g′({m(c)}) = {m(val)}.")
    co2 = [nz(rng, -3, 4), nz(rng, -6, 7)]
    f_t = poly(co2, "t")
    if d == "medium":
        c = rng.randint(2, 4)
        k = rng.randint(2, 4)
        if rng.random() < 0.5:
            u, du, U = c * c, 2 * c, "x²"
            slip, note = c * c * _ev(co2, c * c), f"The derivative of x² is 2x = {2 * c}, not x²."
        else:
            u, du, U = k * c, k, f"{k}x"
            slip, note = k * c * _ev(co2, k * c), f"The derivative of {k}x is {k}, not {k}x."
        at, val = _ev(co2, u), _ev(co2, u) * du
        return num(rng, f"Let g(x) be the integral from {a} to {U} of ({f_t}) dt. What is g′({c})?", val,
                   [(at, f"Multiply by the derivative of the upper limit, {'2x' if U == 'x²' else k}."), (_ev(co2, c) * du, f"Evaluate the function at {U} = {u}, not at {c}."),
                    (_ev(co2, c), f"Evaluate the function at {U} = {u}, and multiply by the derivative of {U}."), (slip, note), (at - _ev(co2, a), f"Nothing is subtracted for the lower limit. Multiply by the derivative of {U}."), (co2[0] * du, "The function under the integral is not differentiated."), (-val, "Check the signs.")],
                   sub="accumulation_functions", tags=["integration", "ftc", "chain-rule"],
                   why=f"g′(x) = f({U}) times the derivative of {U}, where f is the function under the integral. f({u}) = {m(at)}, so g′({c}) = {bracket(at)}·{du} = {m(val)}.")
    c = rng.randint(1, 3)
    if rng.random() < 0.5:
        at, up = _ev(co2, c), _ev(co2, a + 5)
        return num(rng, f"Let g(x) be the integral from x to {a + 5} of ({f_t}) dt. What is g′({c})?", -at,
                   [(at, "x is the lower limit. Reversing the limits changes the sign."), (up - at, f"The constant limit, {a + 5}, adds nothing to the derivative."),
                    (up, f"That uses the constant limit, {a + 5}. Only the limit x matters."), (-co2[0], "The function under the integral is not differentiated."), (co2[0], "The function under the integral is not differentiated."), (0, "g changes with x, so its derivative is not 0.")],
                   sub="accumulation_functions", tags=["integration", "ftc"],
                   why=f"Reversing the limits changes the sign, so g′(x) = −({poly(co2)}), and g′({c}) = −{bracket(at)} = {m(-at)}.")
    # from x to x²: both limits move
    c = rng.randint(2, 3)
    hi, lo = _ev(co2, c * c), _ev(co2, c)
    val = 2 * c * hi - lo
    return num(rng, f"Let g(x) be the integral from x to x² of ({f_t}) dt. What is g′({c})?", val,
               [(2 * c * hi, "The lower limit moves too: subtract the function at x."), (hi - lo, "Multiply the first term by the derivative of x², which is 2x."), (2 * c * hi + lo, "The part for the lower limit is subtracted."), (2 * c * (hi - lo), "The factor 2x belongs to the upper limit only."), (c * c * hi - lo, f"The derivative of x² is 2x = {2 * c}, not x²."), (2 * c * lo - lo, f"At the upper limit the function is evaluated at x² = {c * c}.")],
               sub="accumulation_functions", tags=["integration", "ftc", "chain-rule"],
               why=f"g′(x) = f(x²)·2x − f(x), where f is the function under the integral. f({c * c}) = {m(hi)} and f({c}) = {m(lo)}, so g′({c}) = {bracket(hi)}·{2 * c} − {bracket(lo)} = {m(val)}.")


@retrying
def in_usub_bounds(rng, d):
    """Substitution in definite integrals."""
    n, a, c = rng.randint(2, 5), rng.randint(2, 4), rng.randint(1, 6)
    if d == "easy":
        lo, hi = c, a * a + c
        J = lambda u, v, f: f"The integral from {u} to {v} of {f} du"
        k = rng.choice([1, 1, 2, 3])
        f = f"{'' if k == 1 else k}u{sup(n)}"
        return text(rng, f"Using the substitution u = x² + {c}, the integral from 0 to {a} of {2 * k}x(x² + {c}){sup(n)} dx "
                         f"becomes which integral?", J(lo, hi, f),
                    [(J(0, a, f), f"Those are values of x. With u = x² + {c} the limits become {lo} and {hi}."),
                     (J(lo, hi, f"{2 * k}u{sup(n)}"), f"du = 2x dx, so {2 * k}x dx is {coef(k, 'du')}."),
                     (J(0, a * a, f), f"u is x² + {c}, not x²: add {c} to each limit.")],
                    sub="substitution", tags=["integration", "substitution"],
                    why=f"du = 2x dx, so {2 * k}x dx = {coef(k, 'du')}. When x = 0, u = {lo}; when x = {a}, u = {hi}.")
    if d == "medium":
        n, k, j = rng.randint(1, 3), rng.randint(1, 4), rng.randint(1, 4)
        val = F(j * k ** (n + 1), n + 1)
        upper = "e" if k == 1 else f"e{sup(k)}"
        p = sup(n) if n > 1 else ""
        body = f"[{'' if j == 1 else j}{f'(ln x){p}' if n > 1 else 'ln x' if j == 1 else ' ln x'}]/x"
        return num(rng, f"What is the value of the integral from 1 to {upper} of {body} dx?", val,
                   [(j * k ** (n + 1), f"Divide by the new exponent, {n + 1}."), (F(j * k ** n, n) if n > 1 else j * k, f"The exponent goes up by 1, from {n} to {n + 1}." if n > 1 else "Integrate u: the antiderivative is u²/2."),
                    (F(j * (k ** (n + 1) - 1), n + 1), "The lower limit becomes u = ln 1 = 0, not 1."), (F(k ** (n + 1), n + 1), f"The factor {j} stays.") if j > 1 else (F(1, n + 1), f"The upper limit becomes u = ln {upper} = {k}."), (j * k ** n, f"That is the function u{p} at the upper limit. Integrate it.")],
                   sub="substitution", tags=["integration", "substitution", "logarithm"],
                   why=f"Let u = ln x, du = dx/x. The limits become ln 1 = 0 and ln {upper} = {k}. An antiderivative of {'' if j == 1 else j}u{p} is {'' if j == 1 else f'{j}·'}u{sup(n + 1)}/{n + 1}, so the value is {'' if j == 1 else f'{j}·'}{k ** (n + 1)}/{n + 1}{'' if (j == 1 and m(val) == f'{k ** (n + 1)}/{n + 1}') else f' = {m(val)}'}.")
    k, lo = rng.randint(2, 5), rng.randint(0, 3)
    hi = lo + rng.randint(1, 4)
    big = k * rng.randint(2, 9) * rng.choice([-1, 1])
    if rng.random() < 0.5:
        return num(rng, f"Suppose the integral from {k * lo} to {k * hi} of f(u) du equals {m(big)}. What is the integral "
                        f"from {lo} to {hi} of f({k}x) dx?", F(big, k),
                   [(big, f"With u = {k}x, dx is du/{k}. The factor 1/{k} is missing."), (big * k, f"With u = {k}x, dx is du/{k}. Divide, do not multiply."),
                    (F(big, k * k), f"The factor 1/{k} comes in only once, from dx."), (-F(big, k), "No sign changes: the limits keep their order."), (big - k, f"Divide by {k}, do not subtract it."), (0, "The value depends on the integral that is given.")],
                   sub="substitution", tags=["integration", "substitution"],
                   why=f"Let u = {k}x, so du = {k} dx, and the limits become {k * lo} and {k * hi}. The integral is {m(big)}/{k} = {m(F(big, k))}.")
    # x f(x²)
    lo, hi = rng.randint(0, 2), rng.randint(3, 5)
    big = 2 * rng.randint(2, 12) * rng.choice([-1, 1])
    return num(rng, f"Suppose the integral from {lo * lo} to {hi * hi} of f(u) du equals {m(big)}. What is the integral from {lo} to {hi} of x·f(x²) dx?", F(big, 2),
               [(big, "With u = x², x dx is du/2. The factor 1/2 is missing."), (2 * big, "With u = x², x dx is du/2. Divide, do not multiply."), (F(big, 4), "The factor 1/2 comes in only once."), (-F(big, 2), "No sign changes: the limits keep their order."), (F(big, 2) * hi, "The factor x is used up by du. It does not stay in the answer."), (big - 2, "Divide by 2, do not subtract it.")],
               sub="substitution", tags=["integration", "substitution"],
               why=f"Let u = x², so du = 2x dx and x dx = du/2. The limits become {lo * lo} and {hi * hi}. The integral is {m(big)}/2 = {m(F(big, 2))}.")


def _fx(fr, sym):
    """A rational coefficient on a symbol: '3x', 'x', '(3/2)x'. A named function keeps a space: '3 sin(2x)'."""
    fr = F(fr)
    gap = " " if sym[:3] in ("sin", "cos", "tan", "sec", "ln ", "ln(", "arc") else ""
    if fr == 1:
        return sym
    return f"{fr.numerator}{gap}{sym}" if fr.denominator == 1 else f"({fr.numerator}/{fr.denominator}){gap}{sym}"


@retrying
def in_antideriv_forms(rng, d):
    """Recognizing standard antiderivatives."""
    k, a = rng.randint(2, 9), rng.randint(2, 6)
    if d == "easy":
        kind = rng.choice(["exp", "ln", "power"])
        if kind == "exp":
            return text(rng, f"What is the indefinite integral of {k}{ekx(a)} dx?", f"{_fx(F(k, a), ekx(a))} + C",
                        [(f"{k}{ekx(a)} + C", f"Its derivative is {k * a}{ekx(a)}. Divide by {a}."), (f"{k * a}{ekx(a)} + C", f"That is the derivative. For an antiderivative divide by {a}."),
                         (f"{_fx(F(k, a + 1), f'e^({a + 1}x)')} + C", "The power rule is for powers of x. The exponent of e does not change.")],
                        sub="antiderivative_forms", tags=["integration", "antiderivative"],
                        why=f"An antiderivative of {ekx(a)} is (1/{a}){ekx(a)}, so the answer is {_fx(F(k, a), ekx(a))} + C.")
        if kind == "ln":
            return text(rng, f"What is the indefinite integral of {k}/x dx, for x > 0?", f"{k} ln x + C",
                        [(f"−{k}/x² + C", f"That is the derivative of {k}/x."), (f"{k} ln(x²) + C", f"That equals {2 * k} ln x, and its derivative is {2 * k}/x."),
                         (f"ln({k}x) + C", f"Its derivative is 1/x. The factor {k} stays in front.")],
                        sub="antiderivative_forms", tags=["integration", "antiderivative", "logarithm"],
                        why=f"The derivative of ln x is 1/x, so an antiderivative of {k}/x is {k} ln x.")
        n = rng.randint(2, 5)

        def over(c, e):                                            # c/xᵉ, the fraction written on one line
            c, p = F(c), "x" + (sup(e) if e > 1 else "")
            return f"{'−' if c < 0 else ''}{abs(c.numerator)}/" + (p if c.denominator == 1 else f"({c.denominator}{p})")
        return text(rng, f"What is the indefinite integral of {k}/x{sup(n)} dx?", f"{over(F(-k, n - 1), n - 1)} + C",
                    [(f"{over(-k * n, n + 1)} + C", "That is the derivative."), (f"{k} ln(x{sup(n)}) + C", "The logarithm is for 1/x only. Here the power rule works."), (f"{over(F(-k, n + 1), n + 1)} + C", f"Adding 1 to −{n} gives −{n - 1}, not −{n + 1}.")],
                    sub="antiderivative_forms", tags=["integration", "antiderivative"],
                    why=f"{k}/x{sup(n)} = {k}x{sup(-n)}. Add 1 to the exponent and divide by the new exponent, −{n - 1}.")
    if d == "medium":
        fn, anti, sign = rng.choice([("cos", "sin", ""), ("sin", "cos", "−")])
        A = f"{anti}({a}x)"
        body = _fx(F(k, a), A)
        flip = "−" if not sign else ""
        return text(rng, f"What is the indefinite integral of {k} {fn}({a}x) dx?", f"{sign}{body} + C",
                    [(f"{flip}{body} + C", f"Check by differentiating: the derivative of {A} is {'−' if sign else ''}{a} {fn}({a}x)."),
                     (f"{sign}{k * a} {A} + C", f"Divide by {a}. Multiplying by {a} is for derivatives."),
                     (f"{sign}{k} {A} + C", f"Its derivative is {k * a} {fn}({a}x). Divide by {a}.")],
                    sub="antiderivative_forms", tags=["integration", "antiderivative", "trig"],
                    why=f"The derivative of {sign}{body} is {k} {fn}({a}x), by the chain rule.")
    sq = a * a
    form, right, wrong = rng.choice([
        (f"{k}/(1 + x²)", f"{k} arctan x", [(f"{k} ln(1 + x²)", f"Its derivative is {2 * k}x/(1 + x²). The numerator here has no x."), (f"{k} arcsin x", f"Its derivative is {k}/√(1 − x²)."), (f"−{k}/(1 + x²)", f"Its derivative is {2 * k}x/(1 + x²)²." )]),
        (f"{k}/√(1 − x²)", f"{k} arcsin x", [(f"{k} arctan x", f"Its derivative is {k}/(1 + x²)."), (f"{2 * k}√(1 − x²)", f"Its derivative is −{2 * k}x/√(1 − x²)."), (f"{k} ln √(1 − x²)", f"Its derivative is −{k}x/(1 − x²).")]),
        (f"{k}/({sq} + x²)", f"{_fx(F(k, a), f'arctan(x/{a})')}", [(f"{k} arctan(x/{a})", f"Its derivative is {k * a}/({sq} + x²). Divide by {a}."), (f"{_fx(F(k, sq), f'arctan(x/{a})')}", f"The substitution u = x/{a} gives the factor 1/{a}, not 1/{sq}."), (f"{k} ln({sq} + x²)", f"Its derivative is {2 * k}x/({sq} + x²). The numerator here has no x.")]),
        (f"{k} sec²({a}x)", f"{_fx(F(k, a), f'tan({a}x)')}", [(f"{k} tan({a}x)", f"Its derivative is {k * a} sec²({a}x). Divide by {a}."), (f"{_fx(F(k, 3 * a), f'sec³({a}x)')}", "The derivative of sec u is sec u tan u, so the power rule does not work like this."), (f"{k * a} tan({a}x)", f"Divide by {a}. Multiplying by {a} is for derivatives.")]),
        (f"{k}x/(x² + {a})", f"{_fx(F(k, 2), f'ln(x² + {a})')}", [(f"{k} ln(x² + {a})", f"Its derivative is {2 * k}x/(x² + {a}). Divide by 2."), (f"{k} arctan x", f"Its derivative is {k}/(1 + x²), with no x in the numerator."), (f"{_fx(F(k, 2), f'(x² + {a})²')}", f"Its derivative is {2 * k}x(x² + {a}), a product and not a quotient.")])])
    return text(rng, f"What is the indefinite integral of {form} dx?", f"{right} + C", [(f"{w} + C", n) for w, n in wrong],
                sub="antiderivative_forms", tags=["integration", "antiderivative"],
                why=f"The derivative of {right} is {form}.")


# --------------------------------------------------------------------------- Unit 7: differential equations

# what is said, the equation, its wrong answers with their notes, tier ({y} is the quantity)
MODELS = [("the rate of change of {y} is proportional to {y} itself", "k{y}", [("d{y}/dt = kt", "The rate is proportional to {y}, not to the time."), ("d{y}/dt = k", "That is a constant rate. Here the rate changes with {y}."), ("{y} = kt", "The rate of change is d{y}/dt, not {y}.")], "easy"),
          ("{y} changes at a constant rate", "k", [("d{y}/dt = k{y}", "That rate changes with {y}. A constant rate does not."), ("d{y}/dt = kt", "That rate changes with the time. A constant rate does not."), ("{y} = k", "That says that {y} never changes.")], "easy"),
          ("the rate of change of {y} is proportional to the time t", "kt", [("d{y}/dt = k{y}", "The rate is proportional to t, not to {y}."), ("d{y}/dt = k", "That is a constant rate. Here the rate changes with t."), ("d{y}/dt = k/t", "That is inversely proportional to t.")], "easy"),
          ("the rate of change of {y} is proportional to the square of {y}", "k{y}²", [("d{y}/dt = 2k{y}", "Squaring is not doubling."), ("d{y}/dt = kt²", "It is the square of {y}, not of the time."), ("d{y}/dt = (k{y})²", "Only {y} is squared. The constant k multiplies the square.")], "medium"),
          ("the rate of change of {y} is inversely proportional to {y}", "k/{y}", [("d{y}/dt = k{y}", "That is directly proportional to {y}."), ("d{y}/dt = −k{y}", "Inversely proportional means divided by {y}. It does not mean a minus sign."), ("d{y}/dt = k/t", "It is inversely proportional to {y}, not to the time.")], "medium"),
          ("the rate of change of {y} is proportional to the difference between {y} and a constant level L", "k({y} − L)", [("d{y}/dt = k{y} − L", "k multiplies the whole difference {y} − L."), ("d{y}/dt = k{y}/L", "A difference is a subtraction, not a quotient."), ("d{y}/dt = {y} − L", "“Proportional to” brings in a constant factor k.")], "medium"),
          ("the rate of change of {y} is proportional to the square root of {y}", "k√{y}", [("d{y}/dt = k{y}²", "That is the square of {y}, not the square root."), ("d{y}/dt = k√t", "It is the square root of {y}, not of the time."), ("d{y}/dt = k/√{y}", "That is inversely proportional to the square root.")], "medium"),
          ("the rate of change of {y} is proportional to the product of {y} and the amount by which a limit L exceeds {y}", "k{y}(L − {y})", [("d{y}/dt = k{y}({y} − L)", "The amount by which L exceeds {y} is L − {y}."), ("d{y}/dt = k(L − {y})", "The factor {y} is missing."), ("d{y}/dt = k{y} − L", "It is a product of {y} and the difference L − {y}.")], "hard"),
          ("{y} increases at a constant rate r and at the same time decreases at a rate proportional to {y}", "r − k{y}", [("d{y}/dt = k{y} − r", "The constant rate r is the one that increases {y}."), ("d{y}/dt = (r − k){y}", "The rate r does not depend on {y}."), ("d{y}/dt = r − k", "The rate of decrease is proportional to {y}: k{y}.")], "hard"),
          ("the rate of change of {y} is proportional to both {y} and the time t", "k{y}t", [("d{y}/dt = k({y} + t)", "Proportional to both means proportional to their product."), ("d{y}/dt = k{y}/t", "That is inversely proportional to the time."), ("d{y}/dt = k{y}", "The rate also depends on the time.")], "hard"),
          ("the rate of change of {y} is proportional to {y} and inversely proportional to the time t", "k{y}/t", [("d{y}/dt = k{y}t", "Inversely proportional to t means divided by t."), ("d{y}/dt = kt/{y}", "That is inversely proportional to {y}, not to t."), ("d{y}/dt = k{y} − t", "Inversely proportional means divided by t, not minus t.")], "hard")]
QUANTITIES = [("P", "a population P"), ("M", "the mass M of a substance"), ("H", "the temperature H of an object"),
              ("V", "the volume V of water in a tank"), ("N", "the number N of people who have heard a rumor"),
              ("A", "the amount A of a drug in the body"), ("y", "a quantity y")]


def de_model(rng, d):
    """Writing a differential equation from a verbal description."""
    desc, right, wrong, _ = rng.choice([mod for mod in MODELS if mod[3] == d])
    y, q = rng.choice(QUANTITIES)
    fill = lambda s: s.replace("{y}", y)
    right = f"d{y}/dt = {fill(right)}"
    return text(rng, f"Consider {q}, which varies with time t. Suppose {fill(desc)}. Which differential equation, "
                     f"with k a constant, models this situation?", right, [(fill(w), fill(n)) for w, n in wrong],
                sub="de_modeling", tags=["differential-equations", "modeling"],
                why=f"The rate of change of {y} is d{y}/dt, and the description gives the other side: {right}.")


# --------------------------------------------------------------------------- Unit 8: applications of integration

@retrying
def ia_cross_section(rng, d):
    """Volumes with known cross sections and washers."""
    if d == "easy":
        a, k, c = rng.randint(1, 4), rng.randint(1, 4) * 3, rng.randint(1, 6)
        val = k // 3 * a ** 3 + c * a
        end = k * a * a + c
        return num(rng, f"A solid lies between x = 0 and x = {a}. The area of its cross section at x is A(x) = {k}x² + {c}. What is the volume of the solid?", val,
                   [(end, f"That is the area of the cross section at x = {a}, not the volume."), (end * a, f"The area is {end} only at x = {a}. It has to be integrated."), (k * a ** 3 + c * a, "The antiderivative of x² is x³/3."), (k // 3 * a ** 3, f"The constant {c} adds {c * a} to the volume."), (2 * k * a, "That is the derivative of A. The volume is its integral."), (F((c + end) * a, 2), "The area does not grow at a constant rate, so the average of the two ends does not work.")],
                   sub="volume_cross_sections", tags=["integration", "volume"],
                   why=f"The volume is the integral of the area: [{coef(k // 3, 'x³')} + {coef(c, 'x')}] from 0 to {a} = {val}.")
    if d == "medium":
        a = rng.choice([2, 4, 6, 8, 10])
        shape = rng.choice(["squares", "semicircles", "rectangles", "triangles"])
        base = f"The base of a solid is the region between y = √x and the x-axis, from x = 0 to x = {a}. "
        if shape == "semicircles":
            return text(rng, base + f"Each cross section perpendicular to the x-axis is a semicircle whose diameter lies in the "
                             f"base. What is the volume of the solid?", pi(F(a * a, 16)),
                        rng.sample([(pi(F(a * a, 4)), "√x is the diameter. The radius is √x/2."), (pi(F(a * a, 8)), "That is for whole circles. A semicircle has half the area."),
                         (pi(F(a * a, 2)), "That is for whole circles of radius √x. The radius is √x/2, and only half of each circle counts."), (pi(F(a, 8)), f"That is the area of the cross section at x = {a}. Integrate it.")], 4),
                        sub="volume_cross_sections", tags=["integration", "volume"],
                        why=f"A semicircle of radius √x/2 has the area (1/2)π(x/4) = πx/8. The integral from 0 to {a} is (π/8)({a * a}/2) = {pi(F(a * a, 16))}.")
        what, h, area, note = {"squares": ("a square with one side in the base", 1, "(√x)² = x", "A square's area is the side squared."), "rectangles": ("a rectangle with one side in the base and a height of three times that side", 3, "√x·3√x = 3x", "The height is three times the side in the base."),
                               "triangles": ("a right triangle with one leg in the base and both legs equal", F(1, 2), "(1/2)(√x)² = x/2", "The area of the triangle is half the product of its legs.")}[shape]
        val = F(h * a * a, 2)
        return num(rng, base + f"Each cross section perpendicular to the x-axis is {what}. What is the volume of the solid?", val,
                   [(2 * val, "The antiderivative of x is x²/2."), (h * a, f"That is the area of the cross section at x = {a}. Integrate it."), (F(a * a, 2) if h != 1 else a ** 3 // 3 if a % 3 == 0 else F(a ** 3, 3), note if h != 1 else "The square of √x is x, not x²."), (val / 2, "Integrating x gives x²/2, with only one factor of 1/2."), (h * a * a * 2, "The antiderivative of x is x²/2: divide by 2, do not multiply.")],
                   sub="volume_cross_sections", tags=["integration", "volume"],
                   why=f"The area at x is {area}. The integral from 0 to {a} is {m(val)}.")
    if rng.random() < 0.5:
        k, b = rng.randint(1, 3), rng.randint(1, 3)                 # y = bk·x and y = bx² meet at 0 and k
        u = b * b * k ** 5
        val = F(2 * u, 15)
        L, Q = coef(b * k, "x"), coef(b, "x²")
        return text(rng, f"The region enclosed by y = {L} and y = {Q} is revolved about the "
                         f"x-axis. What is the volume of the solid formed?", pi(val),
                    [(pi(F(u, 30)), "Square each radius and then subtract: R² − r², not (R − r)²."), (pi(F(u, 3)), f"That is the solid under the line. Subtract the hole made by y = {Q}."),
                     (m(val), "Each cross section is a washer between two circles: π is a factor.") if rng.random() < 0.5 else (pi(F(8 * u, 15)), "The volume of the hole is subtracted, not added.")],
                    sub="volume_washers", tags=["integration", "volume", "washer"],
                    why=f"The curves meet at x = 0 and x = {k}, with the line on top. A washer has the area π({coef(b * b * k * k, 'x²')} − {coef(b * b, 'x⁴')}), and the integral from 0 to {k} is π({m(F(u, 3))} − {m(F(u, 5))}) = {pi(val)}.")
    k = rng.randint(2, 6)
    val = F(k ** 4, 6)
    return text(rng, f"The region enclosed by y = √x and y = x/{k} is revolved about the x-axis. What is the volume of the solid formed?", pi(val),
                rng.sample([(pi(F(k ** 4, 2)), f"That is the solid under y = √x. Subtract the hole made by y = x/{k}."), (pi(F(5 * k ** 4, 6)), "The volume of the hole is subtracted, not added."), (m(val), "Each cross section is a washer between two circles: π is a factor."),
                            (pi(F(k ** 4, 30)), "Square each radius and then subtract: R² − r², not (R − r)²."), (pi(F(k ** 3, 6)), "Square both radii before integrating. That is π times the area of the region.")], 5),
                sub="volume_washers", tags=["integration", "volume", "washer"],
                why=f"√x = x/{k} at x = 0 and x = {k * k}, and √x is larger between them. A washer has the area π(x − x²/{k * k}), and the integral from 0 to {k * k} is π({m(F(k ** 4, 2))} − {m(F(k ** 4, 3))}) = {pi(val)}.")


# --------------------------------------------------------------------------- BC: arc length and series tests

CURVES = [("x²", "2x", "4x²"), ("x³", "3x²", "9x⁴"), ("eˣ", "eˣ", "e²ˣ"), ("ln x", "1/x", "1/x²"), ("sin x", "cos x", "cos²x"),
          ("2x³", "6x²", "36x⁴"), ("3x²", "6x", "36x²"), ("cos x", "−sin x", "sin²x"), ("e²ˣ", "2e²ˣ", "4e⁴ˣ"), ("√x", "1/(2√x)", "1/(4x)"), ("1/x", "−1/x²", "1/x⁴")]


@retrying
def bi_arc_length(rng, d):
    """Arc length."""
    if d == "easy":
        fx, dfx, sq = rng.choice(CURVES)
        a = rng.randint(1, 3)
        b = a + rng.randint(1, 4)
        J = lambda f: f"The integral from {a} to {b} of {f} dx"
        return text(rng, f"Which integral gives the length of the curve y = {fx} from x = {a} to x = {b}?", J(f"√(1 + {sq})"),
                    [(J(f"√(1 + {dfx.lstrip('−')})"), "The derivative is squared under the root."),
                     (J(f"(1 + {sq})"), "The root is missing: the length is the integral of √(1 + (y′)²)."),
                     # y = eˣ is its own derivative, so "used y, not y′" would equal the key there
                     (J(f"√({sq})"), "The 1 under the root is missing: √(1 + (y′)²).") if fx == dfx else
                     (J(f"√(1 + ({fx})²)"), "Use the derivative of y, not y itself.")],
                    sub="arc_length", tags=["integration", "arc-length"],
                    why=f"The length is the integral of √(1 + (y′)²). Here y′ = {dfx}, so (y′)² = {sq}.")
    if d == "medium":
        if rng.random() < 0.6:
            lo, hi = rng.choice([(0, 3), (0, 8), (3, 8), (0, 15), (3, 15), (8, 15), (3, 24), (8, 24), (0, 24)])
            cube = lambda t: round((1 + t) ** 1.5)
            val = F(2, 3) * (cube(hi) - cube(lo))
            return num(rng, f"What is the length of the curve y = (2/3)x^(3/2) from x = {lo} to x = {hi}?", val,
                       [(hi - lo, "That is only the horizontal distance."), (F(2, 3) * cube(hi), f"Subtract the value at the lower limit, (2/3)·{cube(lo)}."),
                        (cube(hi) - cube(lo), "The antiderivative of √(1 + x) is (2/3)(1 + x)^(3/2): the 2/3 is missing."), (F(3, 2) * (cube(hi) - cube(lo)), "Dividing by the new exponent, 3/2, multiplies by 2/3."), (round((1 + hi) ** 0.5) - round((1 + lo) ** 0.5), "Integrate √(1 + x). Do not just evaluate it at the ends."), (hi - lo + F(hi * hi - lo * lo, 2), "That integrates 1 + x. The root is missing.")],
                       sub="arc_length", tags=["integration", "arc-length"],
                       why=f"y′ = √x, so the length is the integral of √(1 + x) from {lo} to {hi}: [(2/3)(1 + x)^(3/2)] = (2/3)({cube(hi)} − {cube(lo)}) = {m(val)}.")
        k = rng.randint(1, 5)
        p, q, h = rng.choice([(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 15, 17)])
        return num(rng, f"What is the length of the line segment y = ({p}/{q})x from x = 0 to x = {q * k}?", h * k,
                   [(q * k, "That is only the horizontal distance."), ((p + q) * k, "The horizontal and the vertical distance are the legs of a right triangle. The length is the hypotenuse."), (p * k, "That is only the vertical distance."), (F(p, q) * q * q * k * k / 2, "That is the area under the segment, not its length."), (h, f"The segment reaches x = {q * k}, not x = {q}.")],
                   sub="arc_length", tags=["integration", "arc-length"],
                   why=f"y′ = {p}/{q}, so √(1 + (y′)²) = {h}/{q}. The integral from 0 to {q * k} is ({h}/{q})·{q * k} = {h * k}.")
    a = rng.randint(3, 7)   # a = 2 would make two of the distractors equal (a² = 2a)
    if rng.random() < 0.5:
        frac = rng.choice([F(1, 2), F(1, 3), F(1, 4), F(2, 3), F(1, 6), F(1)])
        return text(rng, f"A curve is given by x = {a} cos t and y = {a} sin t for 0 ≤ t ≤ {pi(frac)}. What is its "
                         f"length?", pi(a * frac),
                    [(pi(frac), f"The speed is {a}, not 1."), (pi(a * a * frac), f"The root is missing: the speed is √{a * a} = {a}."),
                     (pi(2 * a * frac), f"That is for a curve traced from 0 to {pi(2 * frac)}.")],
                    sub="arc_length", tags=["parametric", "arc-length"],
                    why=f"The speed is √({a * a} sin²t + {a * a} cos²t) = {a}, so the length is {a}·{pi(frac)} = {pi(a * frac)}.")
    p, q, h = rng.choice([(3, 4, 5), (4, 3, 5), (6, 8, 10), (5, 12, 13)])
    T = rng.randint(2, 7)
    val = h * T * T
    return num(rng, f"A particle's position is x = {p}t², y = {q}t² for 0 ≤ t ≤ {T}. What is the length of its path?", val,
               [((p + q) * T * T, "The two components are the legs of a right triangle. They do not simply add."), (2 * h * T, "That is the speed at the end. Integrate the speed."),
                (h * T, f"The speed is {2 * h}t. Integrate it: the antiderivative is {h}t²."), (2 * h * T * T, f"The antiderivative of {2 * h}t is {h}t²."), (F(h * T ** 3, 3), f"The speed is {2 * h}t, the length of the velocity vector ({2 * p}t, {2 * q}t).")],
               sub="arc_length", tags=["parametric", "arc-length"],
               why=f"The speed is √(({2 * p}t)² + ({2 * q}t)²) = {2 * h}t. The integral from 0 to {T} is {h}·{T}² = {val}.")


def _npow(p):
    """n to a power, as the app shows it: 'n²', 'n', '√n', 'n^(3/2)'."""
    p = F(p)
    if p.denominator > 1:
        return "√n" if p == F(1, 2) else f"n^({p})"
    return "n" + (sup(int(p)) if p > 1 else "")


@retrying
def se_nth_term(rng, d):
    """The nth-term test, p-series and alternating series."""
    if d == "easy":
        a, c = rng.randint(1, 7), rng.randint(2, 9)
        b, e = rng.randint(1, 9), rng.randint(1, 9)
        L = F(a, c)
        return text(rng, f"Does the series whose nth term is ({coef(a, 'n')} + {b}) / ({c}n + {e}), for n ≥ 1, converge or "
                         f"diverge?", "It diverges, because its terms do not approach 0",
                    [(f"It converges to {m(L)}", "That is the limit of the terms, not the sum of the series."),
                     (f"It converges, because its terms approach {m(L)}", "For a series to converge, its terms must approach 0. Approaching another number is not enough."),
                     ("It diverges, because its terms grow without bound", f"The terms approach {m(L)}, so they stay bounded.")],
                    sub="nth_term_test", tags=["series", "convergence"],
                    why=f"The terms approach {m(L)}, not 0, so the series diverges by the nth-term test.")
    if d == "medium":
        p = rng.choice([F(1, 3), F(1, 2), F(2, 3), F(3, 4), F(1), F(5, 4), F(3, 2), F(2), F(3), F(4, 3), F(1, 5), F(6, 5), F(9, 10), F(11, 10)])
        k = rng.choice([1, 1, 2, 3, 5])
        conv = p > 1
        return text(rng, f"Does the series whose nth term is {k}/{_npow(p)}, for n ≥ 1, converge or diverge?",
                    "It converges, because p > 1" if conv else "It diverges, because p ≤ 1",
                    [("It diverges, because p ≤ 1" if conv else "It converges, because p > 1", f"The exponent is p = {m(p)}. Compare it with 1."),
                     ("It converges, because its terms approach 0", f"Terms that approach 0 are needed, but they are not enough{'' if conv else ': this series is an example'}."),
                     ("It diverges, because its terms do not approach 0", "The terms do approach 0.")],
                    sub="p_series", tags=["series", "p-series"],
                    why=f"A p-series, with nth term 1/nᵖ, converges exactly when p > 1. Here p = {m(p)}{f', and the factor {k} changes nothing' if k > 1 else ''}.")
    kind = rng.choice(["abs", "cond", "div"])
    if kind == "div":
        a, c = rng.randint(1, 6), rng.randint(1, 7)
        b = rng.choice([v for v in range(1, 7)])
        nth, right, why = f"(−1)ⁿ·{coef(a, 'n')} / ({coef(b, 'n')} + {c})", "It diverges", f"The sizes of the terms approach {m(F(a, b))}, not 0, so the series diverges."
        notes = {"It converges absolutely": f"The sizes of the terms approach {m(F(a, b))}, not 0.", "It converges conditionally": "The alternating series test needs terms that approach 0. These do not."}
    else:
        p = rng.choice([F(1, 3), F(1, 2), F(2, 3), F(1), F(1, 4)] if kind == "cond" else [F(3, 2), F(2), F(3), F(5, 4), F(4, 3)])
        nth = f"(−1)ⁿ / {_npow(p)}"
        right = "It converges conditionally" if kind == "cond" else "It converges absolutely"
        why = (f"The terms alternate and shrink to 0, so the series converges. The series of absolute values, 1/{_npow(p)}, diverges, because p = {m(p)} is not greater than 1." if kind == "cond"
               else f"The series of absolute values, 1/{_npow(p)}, converges, because p = {m(p)} is greater than 1.")
        notes = {"It converges absolutely": f"The series of absolute values, 1/{_npow(p)}, diverges, because p = {m(p)} is not greater than 1.", "It converges conditionally": "That is for a series that converges only because of its signs. Here the series of absolute values converges too.",
                 "It diverges": "The terms alternate in sign and shrink to 0, so the series converges."}
    notes["The series cannot be tested, because its terms change sign"] = "Terms that change sign can be tested: use the absolute values or the alternating series test."
    return text(rng, f"Which statement describes the series whose nth term is {nth}, for n ≥ 1?", right,
                [(o, n) for o, n in notes.items() if o != right], sub="alternating_series", tags=["series", "alternating"], why=why)


# --------------------------------------------------------------------------- topic-level skills
from . import calc_bc as _bc, calc_gen as _g, calc_graphs as _gr  # noqa: E402
from .ap_core import table_of  # noqa: E402

# The families from calc_graphs show a graph to read (the real exam leans on
# them); they come last in each list, so a 12-question lesson of a skill with
# three other families shows a graph in one question out of four.
FAMILIES = table_of(
    # Unit 1
    ("limits_estimating", [_g.lim_table, _g.lim_piecewise, lim_one_sided, _gr.gl_limits]),
    ("limits_algebraic", [_g.lim_algebraic, _g.lim_trig, lim_laws, lim_squeeze]),
    ("continuity", [_g.lim_discontinuity, _g.lim_ivt, lim_continuity_k, _gr.gc_continuity]),
    ("limits_infinity", [_g.lim_infinity, lim_vertical, lim_growth, _gr.gl_asymptotes]),
    # Unit 2
    ("derivative_definition", [_g.dv_definition, _g.dv_estimate, _g.dv_tangent_line, dv_differentiable, _gr.gd_differentiable]),
    ("derivative_rules", [_g.dv_power, _g.dv_table_rules, _g.dv_transcendental, dv_product_quotient]),
    # Unit 3
    ("chain_rule", [_g.ch_table, _g.ch_power, _g.ch_exp_log, _gr.gd_chain_graphs]),
    ("implicit_inverse", [_g.ch_implicit, _g.ch_inverse, _g.ch_higher, ch_inverse_trig]),
    # Unit 4
    ("motion_rates", [_g.ca_motion, _g.ca_rates_context, ca_interpret, _gr.gm_velocity_motion]),
    ("related_rates", [_g.ca_related_rates, ca_related_shapes, ca_related_setup]),
    ("linearization_lhopital", [_g.ca_linearization, _g.ca_lhopital, ca_lhopital_forms]),
    # Unit 5
    ("mvt_extrema", [_g.aa_mvt, _g.aa_extrema, aa_critical, _gr.ga_fprime_extrema, _gr.gt_mvt_graph]),
    ("curve_analysis", [_g.aa_concavity, _g.aa_sign_chart, aa_second_test, _g.aa_optimization, _gr.gd_slope_signs,
                        _gr.ga_fprime_concavity]),
    # Unit 6
    ("riemann_accumulation", [_g.in_riemann, _g.in_properties, in_accumulation, _gr.gi_riemann_graph, _gr.gi_accumulation]),
    # in_ftc's hard form describes a graph in words (areas above and below the
    # axis); at that tier the graph family takes its place
    ("fundamental_theorem", {"easy": [_g.in_definite, _g.in_ftc, _g.in_initial, _gr.gi_ftc_area],
                             "medium": [_g.in_definite, _g.in_ftc, _g.in_initial, _gr.gi_ftc_area],
                             "hard": [_g.in_definite, _g.in_initial, _gr.gi_ftc_area]}),
    ("substitution", [_g.in_substitution, in_usub_bounds, in_antideriv_forms]),
    # Unit 7
    ("slope_fields_modeling", [_g.de_slope, _g.de_verify, de_model, _gr.gs_slope_field]),
    ("separable_equations", [_g.de_separable, _g.de_exponential, _g.de_general]),
    # Unit 8
    ("average_value_motion", [_g.ia_average, _g.ia_motion, _g.ia_accumulation, _gr.gm_velocity_distance]),
    ("integral_area_volume", [_g.ia_area, _g.ia_volume, ia_cross_section, _gr.gb_area_between]),
    # BC only
    ("integration_techniques", [_bc.bi_parts, _bc.bi_partial, _bc.bi_improper]),
    ("euler_logistic_arc", [_bc.bi_euler, _bc.bi_logistic, bi_arc_length, _gr.gb_logistic]),
    ("parametric_vector", [_bc.pp_slope, _bc.pp_speed, _bc.pp_position, _gr.gp_parametric]),
    ("polar_calculus", [_bc.pp_polar_area, _bc.pp_convert, _bc.pp_setup, _gr.gp_polar_curve]),
    ("series_convergence", [_bc.se_geometric, _bc.se_tests, se_nth_term]),
    ("power_series", [_bc.se_taylor, _bc.se_radius, _bc.se_error, _bc.se_identify]),
)
