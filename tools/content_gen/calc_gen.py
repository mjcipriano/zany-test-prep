"""AP Calculus AB/BC families: limits, derivatives, integrals, differential
equations and applications (the eight units AB and BC share).

Same ``FAMILIES`` contract as the other generators; every answer is computed
with exact fractions. BC-only topics live in calc_bc.py.
"""
from __future__ import annotations

import math

from .ap_core import F, coef, m, nz, num, pi, pick, poly, root, sg, sup, table, table_of, text

DNE = "The limit does not exist."


def ekx(k) -> str:
    """e^(kx) with a tidy exponent: e^(−x), e^(3x)."""
    return f"e^({coef(k, 'x')})"


def _ev(c, x):
    """Evaluate a polynomial (coeffs high -> low) at x."""
    v = 0
    for k in c:
        v = v * x + k
    return v


def _d(c):
    """Derivative coefficients of a polynomial."""
    n = len(c) - 1
    return [k * (n - i) for i, k in enumerate(c[:-1])] or [0]


def _int(c, a, b):
    """Exact definite integral of a polynomial from a to b."""
    n = len(c)
    anti = [F(k, n - i) for i, k in enumerate(c)] + [0]
    return _ev(anti, F(b)) - _ev(anti, F(a))


# --------------------------------------------------------------------------- #
# limits_continuity
# --------------------------------------------------------------------------- #
def lim_algebraic(rng, d):
    """Direct substitution, factor-and-cancel, then rationalising / cubes."""
    a = nz(rng, -5, 6)
    if d == "easy":
        c = [nz(rng, -4, 4), nz(rng, -5, 5), rng.randint(-6, 6)]
        val = _ev(c, a)
        return num(rng, f"What is the limit of {poly(c)} as x approaches {m(a)}?", val,
                   [(_ev(_d(c), a), "That is the slope of the curve at the point, not the limit."),
                    (c[0] * a + c[1] * a + c[2], "Square x before multiplying by the leading coefficient."),
                    (_ev(c, -a), "Substitute the given value, keeping its sign.")],
                   sub="evaluate_limits", tags=["limits"],
                   why=f"A polynomial is continuous, so substitute x = {m(a)}: the limit is {m(val)}.")
    if d == "medium":
        b = nz(rng, -6, 6)
        while b == -a:
            b = nz(rng, -6, 6)
        top = poly([1, b - a, -a * b])
        val = a + b
        return num(rng, f"What is the limit of ({top}) / (x {sg(-a)}) as x approaches {m(a)}?", val,
                   [(0, "0/0 is indeterminate, not 0: factor and cancel first."),
                    (b - a, "The numerator factors as (x − a)(x + b); substitute into x + b."),
                    (-a * b, "That is the constant term, not the value of the remaining factor.")],
                   sub="evaluate_limits", tags=["limits", "factoring"],
                   why=f"{top} = (x {sg(-a)})(x {sg(b)}). Cancel the common factor and substitute: "
                       f"{m(a)} {sg(b)} = {m(val)}.")
    a = abs(a) + 1
    if rng.random() < 0.5:
        val = F(1, 2 * a)
        return num(rng, f"What is the limit of (√(x + {a * a}) − {a}) / x as x approaches 0?", val,
                   [(F(1, a), "Multiplying by the conjugate leaves √(x + a²) + a, which tends to 2a."),
                    (0, "0/0 is indeterminate: multiply by the conjugate first."),
                    (F(1, 2 * a * a), "The denominator tends to 2a, not 2a².")],
                   sub="evaluate_limits", tags=["limits", "conjugate"],
                   why=f"Multiply top and bottom by √(x + {a * a}) + {a}: the quotient becomes "
                       f"1/(√(x + {a * a}) + {a}), which tends to 1/{2 * a}.")
    val = 3 * a * a
    return num(rng, f"What is the limit of (x³ − {a ** 3}) / (x − {a}) as x approaches {a}?", val,
               [(a * a, "x³ − a³ = (x − a)(x² + ax + a²): all three terms tend to a²."),
                (0, "0/0 is indeterminate: factor the difference of cubes."),
                (2 * a * a, "The remaining factor is x² + ax + a², which tends to 3a².")],
               sub="evaluate_limits", tags=["limits", "factoring"],
               why=f"x³ − {a ** 3} = (x − {a})(x² + {a}x + {a * a}). After cancelling, substitute "
                   f"x = {a}: 3·{a * a} = {val}.")


def lim_infinity(rng, d):
    """End behaviour of rational functions (and a radical at −∞)."""
    p, q = nz(rng, -6, 6), nz(rng, 2, 7)
    b, c = nz(rng, -9, 9), nz(rng, -9, 9)
    if d == "easy":
        val = F(p, q)
        return num(rng, f"What is the limit of ({poly([p, b, 1])}) / ({poly([q, 0, c])}) as x approaches ∞?",
                   val, [(0, "The degrees are equal, so the limit is the ratio of leading coefficients."),
                         (F(1, c), "Constants do not decide the limit at infinity; leading terms do."),
                         (F(q, p), "Divide the numerator's leading coefficient by the denominator's.")],
                   sub="limits_at_infinity", tags=["limits", "infinity"],
                   why=f"Top and bottom both have degree 2, so the limit is {m(p)}/{q} = {m(val)}.")
    if d == "medium":
        if rng.random() < 0.5:
            pr = f"What is the limit of ({poly([p, b])}) / ({poly([q, 0, c])}) as x approaches ∞?"
            right, why = "0", "The denominator has the higher degree, so the quotient tends to 0."
            wrong = [(m(F(p, q)), "That ratio applies only when the degrees are equal."),
                     ("∞", "The denominator grows faster than the numerator."),
                     ("−∞", "The denominator grows faster than the numerator."),
                     (m(F(b, c)), "Constants do not decide the limit at infinity.")]
        else:
            pr = f"What is the limit of ({poly([p, 0, b])}) / ({poly([q, c])}) as x approaches ∞?"
            right = "∞" if p > 0 else "−∞"
            why = (f"The numerator has the higher degree, so the quotient is unbounded; it behaves like "
                   f"({m(p)}/{q})x, which tends to {right}.")
            wrong = [(m(F(p, q)), "That ratio applies only when the degrees are equal."),
                     ("0", "That would need the denominator to have the higher degree."),
                     ("−∞" if p > 0 else "∞", "Check the sign of the leading coefficients."),
                     (m(F(b, c)), "Constants do not decide the limit at infinity.")]
        return text(rng, pr, right, wrong, sub="limits_at_infinity", tags=["limits", "infinity"], why=why)
    a, q = rng.randint(2, 6), nz(rng, 2, 5)
    val = F(-a, q)
    return num(rng, f"What is the limit of √({a * a}x² + {abs(b)}) / ({poly([q, c])}) as x approaches −∞?", val,
               [(F(a, q), "For x < 0, √(x²) = −x, which makes the quotient negative here."),
                (F(a * a, q), "Take the square root of the leading coefficient."),
                (0, "Top and bottom both grow like |x|, so the limit is a non-zero ratio.")],
               sub="limits_at_infinity", tags=["limits", "infinity"],
               why=f"For large negative x, √({a * a}x²) = −{a}x, so the quotient behaves like "
                   f"−{a}x/({q}x) = {m(val)}.")


def lim_piecewise(rng, d):
    """One-sided limits and continuity of a piecewise function."""
    a = rng.randint(-3, 4)
    p, q = nz(rng, -4, 4), rng.randint(-6, 6)
    left = p * a + q
    if d == "easy":
        r = nz(rng, -3, 3)
        s = rng.randint(-6, 6)
        while r * a * a + s == left:
            s += 1
        right = r * a * a + s
        side, val, other = rng.choice([("left", left, right), ("right", right, left)])
        return num(rng, f"Let f(x) = {poly([p, q])} for x < {m(a)} and f(x) = {poly([r, 0, s])} for "
                        f"x ≥ {m(a)}. What is the limit of f(x) as x approaches {m(a)} from the {side}?",
                   val, [(other, f"That is the limit from the other side; use the piece that applies on the {side}."),
                         (val + p, "Substitute the boundary value into the correct piece.")],
                   sub="one_sided_limits", tags=["limits", "piecewise"],
                   why=f"From the {side}, f follows the {'first' if side == 'left' else 'second'} piece; "
                       f"substituting x = {m(a)} gives {m(val)}.")
    if d == "medium":
        k = left - a * a
        return num(rng, f"Let f(x) = x² + k for x < {m(a)} and f(x) = {poly([p, q])} for x ≥ {m(a)}. "
                        f"For what value of k is f continuous at x = {m(a)}?", k,
                   [(left, "That is the value both pieces must share, not k itself."),
                    (left + a * a, "Subtract a², the value of x² at the boundary."),
                    (-k if k else 1, "Check the sign when solving for k.")],
                   sub="continuity", tags=["continuity", "piecewise"],
                   why=f"Continuity needs the pieces to agree at x = {m(a)}: {a * a} + k = {m(left)}, "
                       f"so k = {m(k)}.")
    case = rng.choice(["jump", "hole"])
    rt = left if case == "hole" else left + nz(rng, -4, 4)
    fa = left + nz(rng, 1, 5)
    pr = (f"A function f satisfies: the limit of f(x) as x approaches {m(a)} from the left is {m(left)}, the "
          f"limit from the right is {m(rt)}, and f({m(a)}) = {m(fa)}. Which statement is true?")
    opts = {"jump": "The limit of f(x) as x approaches the point does not exist.",
            "hole": "The limit exists, but f is not continuous at the point.",
            "cont": "f is continuous at the point.",
            "undef": "f is not defined at the point.",
            "val": f"The limit of f(x) as x approaches the point equals {m(fa)}."}
    why = ("The one-sided limits differ, so the two-sided limit does not exist." if case == "jump" else
           f"Both one-sided limits equal {m(left)}, so the limit exists; it differs from f({m(a)}) = "
           f"{m(fa)}, so f is not continuous there.")
    wrong = [(opts[k], r) for k, r in (
        ("jump", "The one-sided limits agree, so the limit exists."),
        ("hole", "The one-sided limits differ, so the limit does not exist."),
        ("cont", "Continuity needs the limit to exist and equal the function value."),
        ("undef", "The function value is given."),
        ("val", "The limit depends on nearby values, not on the value at the point.")) if k != case]
    return text(rng, pr, opts[case], wrong, sub="continuity", tags=["continuity"], why=why)


def lim_table(rng, d):
    """Estimate a limit from a table of nearby values."""
    a = rng.randint(-2, 5)
    L = rng.randint(-6, 9)
    k = rng.choice([1, 2, 3, -1, -2])
    M = L if d != "medium" else L + nz(rng, 2, 5)
    hs = [0.1, 0.01, 0.001]
    xs = [round(a - h, 3) for h in hs] + [round(a + h, 3) for h in reversed(hs)]
    ys = [round(L - k * h, 4) for h in hs] + [round(M + k * h, 4) for h in reversed(hs)]
    stim = table("Selected values of f", ["x"] + [str(x) for x in xs], [["f(x)"] + [str(y) for y in ys]])
    pr = f"The table gives values of a function f near x = {a}."
    if d == "medium":
        return text(rng, pr + f" Based on the table, what is the limit of f(x) as x approaches {a}?", DNE,
                    [(str(L), "That is only the limit from the left."),
                     (str(M), "That is only the limit from the right."),
                     (m(F(L + M, 2)), "Averaging the one-sided limits does not give a limit."),
                     ("0", "The values do not approach 0.")],
                    sub="estimate_limits", tags=["limits", "table"], stim=stim,
                    why=f"From the left the values approach {L}; from the right they approach {M}. "
                        f"The one-sided limits differ, so the limit does not exist.")
    extra = ""
    fa = L + nz(rng, 2, 6)
    if d == "hard":
        extra = f" It is also known that f({a}) = {fa}."
    return num(rng, pr + extra + f" What is the best estimate of the limit of f(x) as x approaches {a}?", L,
               [(fa, "The limit describes nearby values, not the value at the point."),
                (ys[0], "Use the values closest to the point, which are heading toward a single number."),
                (a, "That is the x-value being approached, not the limit of f(x).")],
               sub="estimate_limits", tags=["limits", "table"], stim=stim,
               why=f"From both sides the values of f(x) get arbitrarily close to {L}, so the limit is {L}"
                   + (f" (even though f({a}) = {fa})." if d == "hard" else "."))


def lim_trig(rng, d):
    """Special trigonometric limits."""
    a, b = rng.sample([2, 3, 4, 5, 6, 7, 8, 9], 2)
    if d == "easy":
        val, expr = F(a, b), f"sin({a}x) / ({b}x)"
        why = f"Since sin(u)/u → 1, sin({a}x)/({b}x) = ({a}/{b})·sin({a}x)/({a}x) → {m(F(a, b))}."
    elif d == "medium":
        fn = rng.choice(["sin", "tan"])
        val, expr = F(a, b), f"{fn}({a}x) / sin({b}x)"
        why = (f"Near 0, {fn}({a}x) behaves like {a}x and sin({b}x) like {b}x, so the quotient tends to "
               f"{a}/{b} = {m(F(a, b))}.")
    else:
        val, expr = F(a * a, 2), f"(1 − cos({a}x)) / x²"
        why = (f"1 − cos(u) behaves like u²/2 near 0, so the quotient tends to ({a}x)²/(2x²) = "
               f"{m(F(a * a, 2))}. (L'Hospital's rule twice gives the same value.)")
    return num(rng, f"What is the limit of {expr} as x approaches 0?", val,
               [(0, "0/0 is indeterminate; the quotient tends to a non-zero number."),
                (1, "sin(u)/u → 1 only when the same u appears on top and bottom."),
                (F(b, a) if d != "hard" else F(a, 2), "Check which coefficient belongs on top."),
                (a if d != "hard" else a * a, "Account for the constant in the denominator.")],
               sub="evaluate_limits", tags=["limits", "trig"], why=why)


def lim_discontinuity(rng, d):
    """Holes and vertical asymptotes of a rational function."""
    a, b, c = rng.sample([v for v in range(-7, 8) if v], 3)
    while b == -a or b == -c:
        b = nz(rng, -7, 7)
    f = f"((x {sg(-a)})(x {sg(b)})) / ((x {sg(-a)})(x {sg(-c)}))"
    if d == "easy":
        return num(rng, f"Let f(x) = {f}. At what value of x does the graph of f have a vertical asymptote?",
                   c, [(a, "The factor cancels there, leaving a hole rather than an asymptote."),
                       (-b, "That is a zero of the numerator: an x-intercept."),
                       (-c, "Solve x − c = 0 for the asymptote.")],
                   sub="discontinuities", tags=["continuity", "asymptotes"],
                   why=f"After cancelling (x {sg(-a)}), the denominator is still zero at x = {m(c)} while "
                       f"the numerator is not, so there is a vertical asymptote at x = {m(c)}.")
    if d == "medium":
        return num(rng, f"Let f(x) = {f}. At what value of x does f have a removable discontinuity?",
                   a, [(c, "There the denominator alone is zero: a vertical asymptote, not a hole."),
                       (-b, "That is a zero of f, where f is continuous."),
                       (-a, "Solve x − a = 0 for the common factor.")],
                   sub="discontinuities", tags=["continuity"],
                   why=f"The factor (x {sg(-a)}) cancels, so the limit exists at x = {m(a)} but f is "
                       f"undefined there: a removable discontinuity.")
    val = F(a + b, a - c)
    return num(rng, f"Let f(x) = {f}. What value should be assigned to f({m(a)}) to make f continuous "
                    f"at x = {m(a)}?", val,
               [(0, "The limit of the simplified quotient is not 0 here."),
                (F(a - c, a + b) if a + b else 1, "Keep the numerator's factor on top."),
                (F(a - b, a + c) if a + c else 2, "Substitute into (x + b)/(x − c) with the correct signs.")],
               sub="continuity", tags=["continuity"],
               why=f"Cancel the common factor: f(x) = (x {sg(b)})/(x {sg(-c)}) near x = {m(a)}, which "
                   f"tends to {m(val)}. Defining f({m(a)}) as that limit removes the discontinuity.")


def lim_ivt(rng, d):
    """Intermediate Value Theorem: guaranteed values and solution counts."""
    if d == "easy":
        lo, hi = sorted(rng.sample(range(-9, 12), 2))
        while hi - lo < 3:
            lo, hi = sorted(rng.sample(range(-9, 12), 2))
        a, b = sorted(rng.sample(range(-4, 9), 2))
        ya, yb = rng.choice([(lo, hi), (hi, lo)])
        val = rng.randint(lo + 1, hi - 1)
        return num(rng, f"A function f is continuous on [{m(a)}, {m(b)}] with f({m(a)}) = {m(ya)} and "
                        f"f({m(b)}) = {m(yb)}. Which of the following must be a value of f somewhere "
                        f"in the interval?", val,
                   [(hi + rng.randint(1, 3), "Nothing forces f to rise above its endpoint values."),
                    (lo - rng.randint(1, 3), "Nothing forces f to drop below its endpoint values."),
                    (hi + 5, "The theorem only guarantees values between the endpoint values.")],
                   sub="intermediate_value_theorem", tags=["ivt"],
                   why=f"By the Intermediate Value Theorem a continuous function takes every value between "
                       f"{m(lo)} and {m(hi)}; {m(val)} lies between them.")
    n = 5 if d == "medium" else 6
    k = 0 if d == "medium" else rng.randint(1, 4)
    xs = list(range(0, n))
    ys = [k + nz(rng, -6, 6) for _ in xs]
    count = sum(1 for u, v in zip(ys, ys[1:]) if (u - k) * (v - k) < 0)
    while count < 1 or any(y == k for y in ys):
        ys = [k + nz(rng, -6, 6) for _ in xs]
        count = sum(1 for u, v in zip(ys, ys[1:]) if (u - k) * (v - k) < 0)
    stim = table("Selected values of f", ["x"] + [str(x) for x in xs], [["f(x)"] + [m(y) for y in ys]])
    return num(rng, f"The continuous function f has the values shown. What is the least possible number of "
                    f"solutions to f(x) = {k} in the interval [0, {n - 1}]?", count,
               [(v, "Count the intervals where f moves from one side of the target to the other: each "
                    "guarantees exactly one solution.") for v in range(0, n + 1) if v != count],
               sub="intermediate_value_theorem", tags=["ivt", "table"], stim=stim,
               why=f"f − {k} changes sign {count} time(s) between consecutive table values, and the "
                   f"Intermediate Value Theorem guarantees a solution in each such interval.")


# --------------------------------------------------------------------------- #
# derivative_basics
# --------------------------------------------------------------------------- #
def dv_power(rng, d):
    """Power rule: slope at a point, then negative and fractional powers."""
    a = nz(rng, -3, 4)
    if d == "easy":
        c = [nz(rng, -4, 5), nz(rng, -6, 6), rng.randint(-9, 9)]
        val = _ev(_d(c), a)
        return num(rng, f"If f(x) = {poly(c)}, what is f′({m(a)})?", val,
                   [(_ev(c, a), "That is f at the point, not f′."),
                    (c[0] * a + c[1], "The derivative of x² is 2x."),
                    (2 * c[0] * a, "Differentiate the linear term as well.")],
                   sub="power_rule", tags=["derivative"],
                   why=f"f′(x) = {poly(_d(c))}, so f′({m(a)}) = {m(val)}.")
    if d == "medium":
        c = [nz(rng, -3, 3), nz(rng, -4, 4), 0, nz(rng, -6, 6), rng.randint(-9, 9)][rng.choice([0, 1]):]
        val = _ev(_d(c), a)
        return num(rng, f"If f(x) = {poly(c)}, what is the slope of the line tangent to the graph of f "
                        f"at x = {m(a)}?", val,
                   [(_ev(c, a), "That is the y-coordinate of the point of tangency."),
                    (_ev(_d(_d(c)), a), "That is the second derivative."),
                    (-val if val else 1, "Check the signs term by term.")],
                   sub="power_rule", tags=["derivative", "tangent"],
                   why=f"f′(x) = {poly(_d(c))}; at x = {m(a)} the slope is {m(val)}.")
    k, n = nz(rng, 2, 9), rng.choice([2, 3])
    a = rng.choice([1, 2, 4]) if n == 2 else rng.choice([1, 2])
    if rng.random() < 0.5:
        val = F(-k * n, a ** (n + 1))
        expr, dexpr = f"{k}/x{sup(n)}", f"−{k * n}/x{sup(n + 1)}"
        bad = F(k * n, a ** (n - 1))
    else:
        a = rng.choice([1, 4, 9, 16])
        val = F(k, 2 * math.isqrt(a))
        expr, dexpr = f"{k}√x", f"{k}/(2√x)"
        bad = F(k * math.isqrt(a), 2)
    return num(rng, f"If f(x) = {expr}, what is f′({a})?", val,
               [(-val, "Check the sign of the exponent after differentiating."),
                (bad, "Subtract 1 from the exponent; do not add."),
                (F(k, a) if F(k, a) != val else F(k, a + 1), "Rewrite as a power of x, then apply the power rule.")],
               sub="power_rule", tags=["derivative"], why=f"f′(x) = {dexpr}, so f′({a}) = {m(val)}.")


def dv_definition(rng, d):
    """Recognise a limit as a derivative; average vs instantaneous rate."""
    a, n = rng.randint(1, 4), rng.choice([2, 3, 4])
    if d == "easy":
        val = n * a ** (n - 1)
        return num(rng, f"What is the limit of (({a} + h){sup(n)} − {a ** n}) / h as h approaches 0?", val,
                   [(a ** n, "That is the function value, not the derivative."),
                    (0, "0/0 is indeterminate; this limit is a derivative."),
                    (n * a ** n, "The power rule lowers the exponent by 1.")],
                   sub="definition", tags=["derivative", "definition"],
                   why=f"The limit is the derivative of x{sup(n)} at x = {a}: {n}·{a}{sup(n - 1)} = {val}.")
    c = [nz(rng, -3, 4), nz(rng, -5, 5), rng.randint(-6, 6)]
    if d == "medium":
        b = a + rng.randint(1, 4)
        val = F(_ev(c, b) - _ev(c, a), b - a)
        return num(rng, f"What is the average rate of change of f(x) = {poly(c)} on the interval "
                        f"[{a}, {b}]?", val,
                   [(_ev(_d(c), a), "That is the instantaneous rate at the left endpoint."),
                    (_ev(c, b) - _ev(c, a), "Divide the change in f by the length of the interval."),
                    (_ev(_d(c), b), "That is the instantaneous rate at the right endpoint.")],
                   sub="rates_of_change", tags=["derivative", "average-rate"],
                   why=f"(f({b}) − f({a}))/({b} − {a}) = ({m(_ev(c, b))} − {m(_ev(c, a))})/{b - a} = {m(val)}.")
    fn = poly(c)
    right = f"The limit of (f({a} + h) − f({a})) / h as h approaches 0"
    return text(rng, f"For f(x) = {fn}, which expression gives the instantaneous rate of change of f at "
                     f"x = {a}?", right,
                [(f"(f({a} + 1) − f({a})) / 1", "That is an average rate over an interval of length 1."),
                 (f"The limit of (f({a} + h) − f({a})) as h approaches 0", "Without dividing by h this limit is 0."),
                 (f"f({a}) / {a}", "That is the slope of a line through the origin, not a derivative."),
                 (f"The limit of f(x) as x approaches {a}", "That is the function's limit, not its rate of change.")],
                sub="definition", tags=["derivative", "definition"],
                why="The derivative is the limit of the difference quotient as the interval shrinks to 0.")


def dv_table_rules(rng, d):
    """Product and quotient rules from a table of values."""
    a = rng.randint(1, 5)
    f, g, fp, gp = nz(rng, -5, 6), nz(rng, 1, 5), nz(rng, -4, 5), nz(rng, -4, 4)
    stim = table(f"Values at x = {a}", ["f", "f′", "g", "g′"], [[m(f), m(fp), m(g), m(gp)]])
    if d == "easy":
        k, j = nz(rng, 2, 5), nz(rng, -4, 4)
        val = k * fp + j * gp
        return num(rng, f"Using the table, if h(x) = {k}f(x) {sg(j)}g(x), what is h′({a})?", val,
                   [(k * f + j * g, "Use the derivative values, not the function values."),
                    (fp + gp, "Keep the constant multiples."), (k * fp - j * gp, "Check the sign of the second term.")],
                   sub="derivative_rules", tags=["derivative", "table"], stim=stim,
                   why=f"h′ = {k}f′ {sg(j)}g′ = {k}({m(fp)}) {sg(j)}({m(gp)}) = {m(val)}.")
    if d == "medium":
        val = fp * g + f * gp
        return num(rng, f"Using the table, if h(x) = f(x)·g(x), what is h′({a})?", val,
                   [(fp * gp, "The derivative of a product is not the product of the derivatives."),
                    (fp * g - f * gp, "The product rule adds the two terms."),
                    (f * g, "That is h at the point, not h′.")],
                   sub="derivative_rules", tags=["derivative", "product-rule", "table"], stim=stim,
                   why=f"h′ = f′g + fg′ = ({m(fp)})({m(g)}) + ({m(f)})({m(gp)}) = {m(val)}.")
    val = F(fp * g - f * gp, g * g)
    return num(rng, f"Using the table, if h(x) = f(x)/g(x), what is h′({a})?", val,
               [(F(fp, gp), "The derivative of a quotient is not the quotient of the derivatives."),
                (F(f * gp - fp * g, g * g), "The numerator is f′g − fg′, in that order."),
                (F(fp * g + f * gp, g * g), "The quotient rule subtracts in the numerator."),
                (F(fp * g - f * gp, g), "Divide by g squared.")],
               sub="derivative_rules", tags=["derivative", "quotient-rule", "table"], stim=stim,
               why=f"h′ = (f′g − fg′)/g² = (({m(fp)})({m(g)}) − ({m(f)})({m(gp)}))/{g * g} = {m(val)}.")


def dv_tangent_line(rng, d):
    """Equation of a tangent line (and where a tangent is horizontal)."""
    a = nz(rng, -3, 3)
    c = [nz(rng, -3, 3), nz(rng, -5, 5), rng.randint(-6, 6)] if d != "hard" else \
        [nz(rng, -2, 2), 0, nz(rng, -6, 6), rng.randint(-5, 5)]
    y0, s = _ev(c, a), _ev(_d(c), a)
    if d == "easy":
        p, q = nz(rng, -4, 4), nz(rng, -3, 3)
        val = F(-q, 2 * p)
        cc = [p, q, c[2]]
        return num(rng, f"At what value of x does the graph of f(x) = {poly(cc)} have a horizontal tangent?",
                   val, [(F(q, 2 * p), "Solve 2ax + b = 0 carefully; the sign matters."),
                         (F(-q, p), "The derivative of ax² is 2ax."), (0, "The slope is 0 where f′(x) = 0.")],
                   sub="tangent_lines", tags=["derivative", "tangent"],
                   why=f"f′(x) = {poly(_d(cc))} = 0 gives x = {m(val)}.")
    def line(s_, b_):
        if not s_:
            return f"y = {m(b_)}"
        return f"y = {coef(s_, 'x')} {sg(b_)}" if b_ else f"y = {coef(s_, 'x')}"
    b = y0 - s * a
    return text(rng, f"Which is an equation of the line tangent to the graph of f(x) = {poly(c)} at "
                     f"x = {m(a)}?", line(s, b),
                [(line(s, y0), "y₀ is the point's height, not the y-intercept of the tangent."),
                 (line(y0 if y0 else 1, s), "The slope is f′(a), not f(a)."),
                 (line(-s if s else 2, b), "Check the sign of the slope."),
                 (line(s, b + a if a else b + 1), "Use y − f(a) = f′(a)(x − a) and simplify.")],
                sub="tangent_lines", tags=["derivative", "tangent"],
                why=f"f({m(a)}) = {m(y0)} and f′({m(a)}) = {m(s)}, so y − ({m(y0)}) = {m(s)}(x − ({m(a)})), "
                    f"which simplifies to {line(s, b)}.")


def dv_transcendental(rng, d):
    """Derivatives of sin, cos, eˣ and ln x at friendly points."""
    a, b = nz(rng, -6, 6), nz(rng, -6, 6)
    if d == "easy":
        pt, val, why = rng.choice([
            ("0", a, f"f′(x) = {a}cos x − ({b})sin x; at 0 that is {a}."),
            ("π/2", -b, f"f′(x) = {a}cos x − ({b})sin x; at π/2 that is {-b}."),
            ("π", -a, f"f′(x) = {a}cos x − ({b})sin x; at π that is {-a}.")])
        return num(rng, f"If f(x) = {coef(a, 'sin x')} {sg(b)}cos x, what is f′({pt})?", val,
                   [(b if b != val else b + 1, "The derivative of cos x is −sin x."),
                    (-val if val else 2, "Check the sign: the derivative of sin x is cos x."),
                    (a + b if a + b != val else a - b, "Evaluate sin and cos separately at the point.")],
                   sub="transcendental", tags=["derivative", "trig"], why=why)
    if d == "medium":
        k = rng.randint(1, 5)
        val = a + F(b, k)
        return num(rng, f"If f(x) = {coef(a, 'x')} {sg(b)}ln x, what is f′({k})?", val,
                   [(a * k + b, "The derivative of ln x is 1/x, not 1."),
                    (a + b * k, "Divide by x; do not multiply."), (F(b, k), "Differentiate the linear term too.")],
                   sub="transcendental", tags=["derivative", "ln"],
                   why=f"f′(x) = {m(a)} + ({m(b)})/x, so f′({k}) = {m(val)}.")
    k = rng.randint(1, 4)
    val = a * (k + 1)
    return text(rng, f"If f(x) = {coef(a, 'x')}eˣ, what is f′({k})?", f"{m(val)}e{sup(k)}",
                [(f"{m(a)}e{sup(k)}", "The product rule gives two terms: a·eˣ + ax·eˣ."),
                 (f"{m(a * k)}e{sup(k)}", "Add the term from differentiating x as well."),
                 (f"{m(a * k)}e{sup(k - 1)}", "eˣ is its own derivative; the power rule does not apply to it."),
                 (f"{m(val)}e", "Evaluate eˣ at the given point.")],
                sub="transcendental", tags=["derivative", "product-rule"],
                why=f"f′(x) = {m(a)}eˣ + {m(a)}x·eˣ = {m(a)}(1 + x)eˣ, so f′({k}) = {m(val)}e{sup(k)}.")


def dv_estimate(rng, d):
    """Estimate a derivative from a table; units of a derivative."""
    xs = sorted(rng.sample(range(0, 13), 4))
    if d == "hard":
        q, u, t = rng.choice([("the volume of water in a tank", "liters", "minutes"),
                              ("the temperature of a liquid", "degrees Celsius", "minutes"),
                              ("the height of a plant", "centimeters", "weeks"),
                              ("the cost of producing x items", "dollars", "items")])
        k = rng.randint(2, 9)
        a = rng.randint(2, 9)
        return text(rng, f"Let W(t) be {q}, measured in {u}, where t is measured in {t}. Which is the best "
                         f"interpretation of W′({a}) = {k}?",
                    f"At t = {a}, the quantity is increasing at a rate of {k} {u} per unit of t.",
                    [(f"At t = {a}, the quantity equals {k} {u}.", "That describes W, not its derivative."),
                     (f"Over the first {a} units of t, the quantity increased by {k} {u}.",
                      "That would be a total change, not an instantaneous rate."),
                     (f"The quantity increases by {k} {u} every {a} units of t.", "The rate applies at one instant only."),
                     (f"The average value of the quantity over the first {a} units of t is {k} {u}.",
                      "A derivative is a rate of change, not an average value.")],
                    sub="interpretation", tags=["derivative", "units"],
                    why=f"A derivative is an instantaneous rate: {u} per unit of t, at the instant t = {a}.")
    ys = [rng.randint(-9, 20) for _ in xs]
    i = 1 if d == "easy" else rng.choice([1, 2])
    stim = table("Selected values of f", ["x"] + [str(x) for x in xs], [["f(x)"] + [m(y) for y in ys]])
    if d == "easy":
        val = F(ys[i + 1] - ys[i], xs[i + 1] - xs[i])
        mid = F(xs[i] + xs[i + 1], 2)
        pr = f"Using the table, what is the best estimate of f′({m(mid)})?"
        why = f"Use the two nearest points: ({m(ys[i + 1])} − {m(ys[i])})/({xs[i + 1]} − {xs[i]}) = {m(val)}."
    else:
        val = F(ys[i + 1] - ys[i - 1], xs[i + 1] - xs[i - 1])
        pr = (f"Using the table, what is the estimate of f′({xs[i]}) given by the average rate of change "
              f"over [{xs[i - 1]}, {xs[i + 1]}]?")
        why = (f"({m(ys[i + 1])} − {m(ys[i - 1])})/({xs[i + 1]} − {xs[i - 1]}) = {m(val)}.")
    return num(rng, pr, val,
               [(ys[i + 1] - ys[i], "Divide the change in f by the change in x."),
                (-val if val else 1, "Subtract in the same order on top and bottom."),
                (F(ys[i], xs[i]) if xs[i] else ys[i], "A derivative is a slope between nearby points, not f(x)/x.")],
               sub="rates_of_change", tags=["derivative", "table"], stim=stim, why=why)


# --------------------------------------------------------------------------- #
# derivative_composite (chain rule, implicit, inverse, higher order)
# --------------------------------------------------------------------------- #
def ch_table(rng, d):
    """Chain rule from a table of values."""
    xs = [1, 2, 3, 4]
    g = rng.sample(xs, 4)
    f, fp, gp = ([nz(rng, -5, 6) for _ in xs] for _ in range(3))
    stim = table("Values of f, g and their derivatives", ["x", "f(x)", "f′(x)", "g(x)", "g′(x)"],
                 [[x, m(f[i]), m(fp[i]), g[i], m(gp[i])] for i, x in enumerate(xs)])
    a = rng.choice(xs)
    i = a - 1
    if d == "hard":
        val = 2 * f[g[i] - 1] * fp[g[i] - 1] * gp[i]
        return num(rng, f"Using the table, if h(x) = (f(g(x)))², what is h′({a})?", val,
                   [(2 * f[g[i] - 1], "Multiply by the derivative of the inside as well."),
                    (2 * f[g[i] - 1] * fp[g[i] - 1], "The chain rule continues through g: multiply by g′."),
                    (2 * f[i] * fp[i] * gp[i], "Evaluate f and f′ at g(a), not at a.")],
                   sub="chain_rule", tags=["chain-rule", "table"], stim=stim,
                   why=f"h′ = 2f(g(x))·f′(g(x))·g′(x). With g({a}) = {g[i]}: 2({m(f[g[i] - 1])})"
                       f"({m(fp[g[i] - 1])})({m(gp[i])}) = {m(val)}.")
    val = fp[g[i] - 1] * gp[i]
    name = "f(g(x))"
    return num(rng, f"Using the table, if h(x) = {name}, what is h′({a})?", val,
               [(fp[i] * gp[i], "Evaluate f′ at g(a), not at a."),
                (fp[g[i] - 1], "Multiply by the derivative of the inside function."),
                (f[g[i] - 1], "That is h at the point, not h′.")],
               sub="chain_rule", tags=["chain-rule", "table"], stim=stim,
               why=f"h′({a}) = f′(g({a}))·g′({a}) = f′({g[i]})·({m(gp[i])}) = ({m(fp[g[i] - 1])})({m(gp[i])}) "
                   f"= {m(val)}.")


def ch_power(rng, d):
    """Chain rule on a power of a polynomial."""
    n = pick(rng, d, [2, 3], [3, 4], [2, 3])
    if d == "hard":
        a, k = nz(rng, -2, 2), nz(rng, -3, 3)
        inner = a * a + k
        val = n * inner ** (n - 1) * 2 * a
        return num(rng, f"If f(x) = (x² {sg(k)}){sup(n)}, what is f′({m(a)})?", val,
                   [(n * inner ** (n - 1), "Multiply by the derivative of the inside, 2x."),
                    (inner ** n, "That is f at the point."), (n * (2 * a) ** (n - 1), "Keep the inside function; differentiate around it.")],
                   sub="chain_rule", tags=["chain-rule"],
                   why=f"f′(x) = {n}(x² {sg(k)}){sup(n - 1)}·2x; at x = {m(a)} that is {m(val)}.")
    p, q, a = nz(rng, 2, 4), nz(rng, -4, 4), rng.randint(-1, 2)
    inner = p * a + q
    val = n * inner ** (n - 1) * p
    return num(rng, f"If f(x) = ({poly([p, q])}){sup(n)}, what is f′({m(a)})?", val,
               [(n * inner ** (n - 1), f"Multiply by the derivative of the inside, {p}."),
                (inner ** n, "That is f at the point."),
                (n * p * inner ** n, "Lower the exponent by 1.")],
               sub="chain_rule", tags=["chain-rule"],
               why=f"f′(x) = {n}({poly([p, q])}){sup(n - 1)}·{p}; at x = {m(a)} that is {m(val)}.")


def ch_implicit(rng, d):
    """Implicit differentiation at a point."""
    if d == "easy":
        x, y = rng.choice([(3, 4), (6, 8), (5, 12), (8, 15), (9, 12), (7, 24)])
        if rng.random() < 0.5:
            x, y = y, x
        x, y = x * rng.choice([1, -1]), y * rng.choice([1, -1])
        val = F(-x, y)
        return num(rng, f"If x² + y² = {x * x + y * y}, what is dy/dx at the point ({m(x)}, {m(y)})?", val,
                   [(F(x, y), "Differentiating gives 2x + 2y·(dy/dx) = 0; solve with the sign."),
                    (F(-y, x), "dy/dx = −x/y, not −y/x."), (F(y, x), "dy/dx = −x/y.")],
                   sub="implicit", tags=["implicit"],
                   why=f"2x + 2y(dy/dx) = 0, so dy/dx = −x/y = {m(val)} at the point.")
    x, y = nz(rng, -4, 4), nz(rng, 1, 4)
    if d == "medium":
        while x + 2 * y == 0:
            y += 1
        val = F(-y, x + 2 * y)
        return num(rng, f"If xy + y² = {x * y + y * y}, what is dy/dx at the point ({m(x)}, {y})?", val,
                   [(F(-y, x), "Differentiate y² as 2y·(dy/dx) too."),
                    (F(y, x + 2 * y), "Move the y term across with its sign."),
                    (F(-x, x + 2 * y), "The product rule on xy gives y + x(dy/dx).")],
                   sub="implicit", tags=["implicit", "product-rule"],
                   why=f"y + x(dy/dx) + 2y(dy/dx) = 0, so dy/dx = −y/(x + 2y) = {m(val)}.")
    val = F(-2 * x * y, x * x + 3 * y * y)
    return num(rng, f"If x²y + y³ = {x * x * y + y ** 3}, what is dy/dx at the point ({m(x)}, {y})?", val,
               [(-val, "Keep the minus sign when the 2xy term moves across."),
                (F(-2 * x * y, 3 * y * y), "The product rule on x²y also gives x²(dy/dx)."),
                (F(-2 * x, x * x + 3 * y * y), "The derivative of x²y with respect to x includes 2xy.")],
               sub="implicit", tags=["implicit", "product-rule"],
               why=f"2xy + x²(dy/dx) + 3y²(dy/dx) = 0, so dy/dx = −2xy/(x² + 3y²) = {m(val)}.")


def ch_inverse(rng, d):
    """Derivative of an inverse function."""
    a = rng.randint(1, 3)
    if d == "easy":
        b, fp = rng.randint(4, 12), nz(rng, 2, 9)
        val = F(1, fp)
        return num(rng, f"The function f is differentiable and invertible with f({a}) = {b} and "
                        f"f′({a}) = {fp}. If g is the inverse of f, what is g′({b})?", val,
                   [(fp, "The inverse's slope is the reciprocal."), (F(1, b), "Use f′(a), not the value b."),
                    (F(-1, fp), "No sign change: take the reciprocal only."), (F(a, b), "g′(b) = 1/f′(a).")],
                   sub="inverse_functions", tags=["inverse"],
                   why=f"g′({b}) = 1/f′(g({b})) = 1/f′({a}) = {m(val)}.")
    p, q = rng.randint(1, 3), rng.randint(1, 5)
    c = [p, 0, q, rng.randint(-4, 4)] if d == "hard" else [1, 0, q, rng.randint(-4, 4)]
    b, fp = _ev(c, a), _ev(_d(c), a)
    val = F(1, fp)
    return num(rng, f"Let f(x) = {poly(c)} and let g be the inverse of f. Given that f({a}) = {m(b)}, what "
                    f"is g′({m(b)})?", val,
               [(fp, "The inverse's slope is the reciprocal of f′."),
                (F(1, _ev(_d(c), b)) if _ev(_d(c), b) != fp else F(1, fp + 1), "Evaluate f′ at g(b) = a, not at b."),
                (F(1, b) if b not in (0, fp) else F(1, fp + 2), "Use the derivative, not the function value.")],
               sub="inverse_functions", tags=["inverse"],
               why=f"f′(x) = {poly(_d(c))}, so f′({a}) = {fp} and g′({m(b)}) = 1/{fp}.")


def ch_higher(rng, d):
    """Second derivatives."""
    a = nz(rng, -2, 3)
    if d == "easy":
        c = [nz(rng, -3, 3), nz(rng, -4, 4), nz(rng, -5, 5), rng.randint(-6, 6)]
        val = _ev(_d(_d(c)), a)
        return num(rng, f"If f(x) = {poly(c)}, what is f″({m(a)})?", val,
                   [(_ev(_d(c), a), "That is the first derivative."),
                    (_ev(c, a), "That is f itself."), (_d(_d(c))[0], "Evaluate f″ at the given x.")],
                   sub="higher_order", tags=["second-derivative"],
                   why=f"f′(x) = {poly(_d(c))} and f″(x) = {poly(_d(_d(c)))}, so f″({m(a)}) = {m(val)}.")
    k = nz(rng, -9, 9)
    while abs(k) == 1:
        k = nz(rng, -9, 9)
    if d == "medium":
        e = ekx(k)
        return text(rng, f"If y = {e}, what is d²y/dx²?", f"{k * k}{e}",
                    [(f"{m(k)}{e}", "That is the first derivative."), (e, "Each derivative multiplies by the constant."),
                     (f"{k * k}x²{e}", "The chain rule multiplies by the constant, not by x."),
                     (f"{m(2 * k)}{e}", "Multiply by the constant twice: k·k, not 2k.")],
                    sub="higher_order", tags=["second-derivative", "chain-rule"],
                    why=f"dy/dx = {m(k)}{e}; differentiating again multiplies by {m(k)} once more.")
    fn = rng.choice(["sin", "cos"])
    k = abs(k)
    return text(rng, f"If y = {fn}({k}x), what is d²y/dx²?", f"−{k * k}{fn}({k}x)",
                [(f"{k * k}{fn}({k}x)", "Two derivatives of sine or cosine introduce a minus sign."),
                 (f"−{k}{fn}({k}x)", "Each derivative multiplies by the constant, giving its square."),
                 (f"−{k * k}{'cos' if fn == 'sin' else 'sin'}({k}x)", "Two derivatives return the original function."),
                 (f"−{fn}({k}x)", "The chain rule contributes the constant each time.")],
                sub="higher_order", tags=["second-derivative", "trig"],
                why=f"Each derivative brings out a factor of {k}, and two derivatives of {fn} give −{fn}.")


def ch_exp_log(rng, d):
    """Chain rule with exponentials and logarithms."""
    k, a = rng.randint(2, 5), rng.randint(1, 3)
    if d == "easy":
        return text(rng, f"If f(x) = e^({k}x), what is f′({a})?", f"{k}e{sup(k * a)}",
                    [(f"e{sup(k * a)}", f"Multiply by the derivative of the exponent, {k}."),
                     (f"{k * a}e{sup(k * a)}", "Multiply by the derivative of the exponent, not the exponent."),
                     (f"{k}e{sup(k * a - 1)}", "The power rule does not apply to e raised to x."),
                     (f"{k}e{sup(a)}", "Evaluate the exponent at the point.")],
                    sub="chain_rule", tags=["chain-rule", "exponential"],
                    why=f"f′(x) = {k}e^({k}x), so f′({a}) = {k}e{sup(k * a)}.")
    if d == "medium":
        b = rng.randint(1, 6)
        val = F(k, k * a + b)
        return num(rng, f"If f(x) = ln({k}x + {b}), what is f′({a})?", val,
                   [(F(1, k * a + b), f"Multiply by the derivative of the inside, {k}."),
                    (F(k, a), "Keep the whole inside expression in the denominator."),
                    (F(1, a), "The derivative of ln(u) is u′/u.")],
                   sub="chain_rule", tags=["chain-rule", "ln"],
                   why=f"f′(x) = {k}/({k}x + {b}), so f′({a}) = {m(val)}.")
    b = rng.randint(1, 5)
    val = F(2 * a, a * a + b)
    return num(rng, f"If f(x) = ln(x² + {b}), what is f′({a})?", val,
               [(F(1, a * a + b), "Multiply by the derivative of the inside, 2x."),
                (F(2, a), "Keep the whole inside expression in the denominator."),
                (F(a, a * a + b), "The derivative of x² is 2x.")],
               sub="chain_rule", tags=["chain-rule", "ln"],
               why=f"f′(x) = 2x/(x² + {b}), so f′({a}) = {m(val)}.")


# --------------------------------------------------------------------------- #
# derivative_context (motion, related rates, linearisation, L'Hospital)
# --------------------------------------------------------------------------- #
def ca_motion(rng, d):
    """Particle motion along a line."""
    t = rng.randint(1, 4)
    if d == "easy":
        c = [nz(rng, -3, 4), nz(rng, -8, 8), rng.randint(-5, 9)]
        val = _ev(_d(c), t)
        return num(rng, f"A particle moves along the x-axis with position x(t) = {poly(c, 't')}. What is its "
                        f"velocity at time t = {t}?", val,
                   [(_ev(c, t), "That is the position."), (_d(_d(c))[0], "That is the acceleration."),
                    (-val if val else 3, "Check the signs when differentiating.")],
                   sub="motion", tags=["motion"],
                   why=f"v(t) = x′(t) = {poly(_d(c), 't')}, so v({t}) = {m(val)}.")
    r1, r2 = sorted(rng.sample(range(1, 7), 2))
    c = [2, -3 * (r1 + r2), 6 * r1 * r2, rng.randint(-4, 6)]
    if d == "medium":
        val = _ev(_d(_d(c)), t)
        return num(rng, f"A particle moves along the x-axis with position x(t) = {poly(c, 't')}. What is its "
                        f"acceleration at time t = {t}?", val,
                   [(_ev(_d(c), t), "That is the velocity."), (_ev(c, t), "That is the position."),
                    (12 * t, "Differentiate every term of the velocity.")],
                   sub="motion", tags=["motion", "acceleration"],
                   why=f"v(t) = {poly(_d(c), 't')} and a(t) = {poly(_d(_d(c)), 't')}, so a({t}) = {m(val)}.")
    return text(rng, f"A particle moves along the x-axis with position x(t) = {poly(c, 't')} for t ≥ 0. At "
                     f"which times is the particle at rest?", f"t = {r1} and t = {r2}",
                [(f"t = {F(r1 + r2, 2)} only", "That is where the acceleration is zero."),
                 (f"t = {r1} only", "The velocity is a quadratic with two positive zeros."),
                 (f"t = 0 and t = {r1 + r2}", "Set the velocity, not the position, equal to zero."),
                 (f"t = {r1 * r2} only", "Factor the velocity: 6(t − a)(t − b).")],
                sub="motion", tags=["motion"],
                why=f"v(t) = {poly(_d(c), 't')} = 6(t − {r1})(t − {r2}), which is zero at t = {r1} and t = {r2}.")


def ca_related_rates(rng, d):
    """Related rates: circle, ladder, sphere."""
    r, k = rng.randint(2, 9), rng.randint(2, 6)
    if d == "easy":
        return text(rng, f"The radius of a circle increases at {k} centimeters per second. At what rate is the "
                         f"area increasing when the radius is {r} centimeters?", f"{2 * r * k}π cm²/s",
                    [(f"{r * k}π cm²/s", "dA/dt = 2πr·(dr/dt); keep the factor of 2."),
                     (f"{r * r}π cm²/s", "That is the area, not its rate of change."),
                     (f"{2 * k}π cm²/s", "Multiply by the current radius."),
                     (f"{r * r * k}π cm²/s", "Differentiate πr²: the result is 2πr·(dr/dt).")],
                    sub="related_rates", tags=["related-rates"],
                    why=f"A = πr², so dA/dt = 2πr·(dr/dt) = 2π({r})({k}) = {2 * r * k}π.")
    if d == "medium":
        x, y, h = rng.choice([(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (4, 3, 5), (12, 5, 13)])
        val = F(-x * k, y)
        return num(rng, f"A {h}-foot ladder leans against a wall. Its base slides away from the wall at {k} "
                        f"feet per second. How fast is the top moving, in feet per second, when the base is "
                        f"{x} feet from the wall? (A negative rate means the top is moving down.)", val,
                   [(-val, "The top moves down as the base moves out, so the rate is negative."),
                    (F(-y * k, x), "dy/dt = −(x/y)(dx/dt): the base distance goes on top."),
                    (-k, "The two ends do not move at the same speed.")],
                   sub="related_rates", tags=["related-rates"],
                   why=f"x² + y² = {h * h} gives 2x(dx/dt) + 2y(dy/dt) = 0. With x = {x}, y = {y}: "
                       f"dy/dt = −({x})({k})/{y} = {m(val)}.")
    return text(rng, f"A spherical balloon is inflated so that its radius increases at {k} centimeters per "
                     f"second. How fast is its volume increasing when the radius is {r} centimeters?",
                f"{4 * r * r * k}π cm³/s",
                [(f"{F(4 * r ** 3, 3)}π cm³/s", "That is the volume, not its rate of change."),
                 (f"{4 * r * r}π cm³/s", "Multiply by dr/dt."),
                 (f"{4 * r * k}π cm³/s", "dV/dt = 4πr²·(dr/dt): the radius is squared."),
                 (f"{F(4 * r * r * k, 3)}π cm³/s", "Differentiating (4/3)πr³ gives 4πr²; the 3 cancels.")],
                sub="related_rates", tags=["related-rates"],
                why=f"V = (4/3)πr³, so dV/dt = 4πr²·(dr/dt) = 4π({r * r})({k}) = {4 * r * r * k}π.")


def ca_linearization(rng, d):
    """Tangent-line approximation."""
    if d == "easy":
        a, f, fp = rng.randint(1, 6), rng.randint(-5, 9), nz(rng, -5, 5)
        h = rng.choice([F(1, 10), F(1, 5), F(-1, 10), F(1, 2)])
        val = f + fp * h
        return num(rng, f"A differentiable function f has f({a}) = {m(f)} and f′({a}) = {m(fp)}. Using the "
                        f"tangent line at x = {a}, what is the approximation for f({float(a + h):g})?",
                   float(val), [(float(f + fp), "Multiply the slope by the small change in x."),
                                (float(f - fp * h), "Add slope × change; watch the sign."),
                                (float(f), "The tangent line changes by slope × change in x.")],
                   sub="linearization", tags=["linearization"],
                   why=f"L(x) = f({a}) + f′({a})(x − {a}) = {m(f)} + ({m(fp)})({float(h):g}) = {float(val):g}.")
    if d == "medium":
        a = rng.choice([4, 9, 16, 25])
        h = rng.choice([1, -1, 2])
        s = math.isqrt(a)
        val = s + F(h, 2 * s)
        return num(rng, f"Using the line tangent to y = √x at x = {a}, what is the approximation for "
                        f"√{a + h}?", val,
                   [(s + F(h, s), "The slope of √x is 1/(2√x)."), (s + h, "Multiply the change by the slope."),
                    (s - F(h, 2 * s), "Add slope × change with the correct sign.")],
                   sub="linearization", tags=["linearization"],
                   why=f"L(x) = {s} + (1/{2 * s})(x − {a}); at x = {a + h} that is {m(val)}.")
    a = rng.randint(-6, 9)
    over = "an overestimate" if rng.random() < 0.5 else "an underestimate"
    conc = "down" if over == "an overestimate" else "up"
    return text(rng, f"The graph of a twice-differentiable function f is concave {conc} on an interval "
                     f"containing x = {a}. The tangent line at x = {a} is used to approximate f at a nearby "
                     f"point of the interval. The approximation is", f"{over}, because the tangent line lies "
                     f"{'above' if conc == 'down' else 'below'} the graph.",
                [(f"{'an underestimate' if conc == 'down' else 'an overestimate'}, because the tangent line lies "
                  f"{'below' if conc == 'down' else 'above'} the graph.", "Check which side of a curve its tangent lies on."),
                 ("exact, because the tangent line touches the graph.", "It is exact only at the point of tangency."),
                 (f"{over}, because f is increasing.", "Concavity, not the sign of the slope, decides this."),
                 ("impossible to classify without a formula for f.", "The concavity is enough.")],
                sub="linearization", tags=["linearization", "concavity"],
                why=f"A concave-{conc} graph lies {'below' if conc == 'down' else 'above'} its tangent lines, "
                    f"so the tangent-line value is {over}.")


def ca_lhopital(rng, d):
    """L'Hospital's rule on 0/0 forms."""
    a, b = rng.sample(range(2, 9), 2)
    if d == "easy":
        val, expr = F(a, b), f"(e^({a}x) − 1) / ({b}x)"
        why = f"The form is 0/0. Differentiating top and bottom gives {a}e^({a}x)/{b}, which tends to {m(val)}."
    elif d == "medium":
        val, expr = F(a, b), f"ln(1 + {a}x) / sin({b}x)"
        why = (f"The form is 0/0. Differentiating gives ({a}/(1 + {a}x)) / ({b}cos({b}x)), which tends to "
               f"{m(val)}.")
    else:
        val, expr = F(a - b, 1), f"(e^({a}x) − e^({b}x)) / x"
        why = f"The form is 0/0. Differentiating gives {a}e^({a}x) − {b}e^({b}x), which tends to {a} − {b}."
    return num(rng, f"What is the limit of {expr} as x approaches 0?", val,
               [(0, "0/0 is indeterminate; apply L'Hospital's rule."), (1, "Differentiate top and bottom separately."),
                (F(b, a) if d != "hard" else a + b, "Check the constants produced by the chain rule."),
                (a if d != "hard" else F(a, b), "Both parts of the quotient contribute a constant.")],
               sub="lhospital", tags=["lhospital"], why=why)


def ca_rates_context(rng, d):
    """Rates in context: marginal change and comparing rates."""
    c = [nz(rng, -2, 3), nz(rng, 2, 12), rng.randint(10, 60)]
    t = rng.randint(1, 5)
    ctx, unit = rng.choice([("The number of gallons of water in a tank", "gallons per minute"),
                            ("The number of people in a stadium", "people per minute"),
                            ("The temperature of an oven, in degrees", "degrees per minute")])
    if d == "easy":
        val = _ev(_d(c), t)
        return num(rng, f"{ctx} after t minutes is modeled by N(t) = {poly(c, 't')}. What is the rate of "
                        f"change, in {unit}, at t = {t}?", val,
                   [(_ev(c, t), "That is the amount, not the rate."), (_d(_d(c))[0], "That is the rate of change of the rate."),
                    (F(_ev(c, t), t), "An average of amount over time is not the instantaneous rate.")],
                   sub="interpretation", tags=["rates"],
                   why=f"N′(t) = {poly(_d(c), 't')}, so N′({t}) = {m(val)} {unit}.")
    if d == "medium":
        c[0] = -abs(c[0])
        val = F(-c[1], 2 * c[0])
        return num(rng, f"{ctx} after t minutes is modeled by N(t) = {poly(c, 't')}. At what time t is the "
                        f"amount neither increasing nor decreasing?", val,
                   [(-val, "Solve N′(t) = 0 with the signs intact."), (F(-c[1], c[0]), "The derivative of at² is 2at."),
                    (0, "At t = 0 the rate equals the linear coefficient, which is not zero.")],
                   sub="interpretation", tags=["rates"], why=f"N′(t) = {poly(_d(c), 't')} = 0 at t = {m(val)}.")
    rin, rout = rng.randint(5, 12), rng.randint(1, 4)
    val = F(rin, rout)
    return num(rng, f"Water enters a tank at a constant {rin} liters per minute and leaves at a rate of {rout}t "
                    f"liters per minute, where t is the time in minutes. At what time is the amount of water "
                    f"in the tank greatest?", val,
               [(rin - rout, "Set the two rates equal; do not subtract the constants."),
                (F(rin, 2 * rout), "The amount peaks when the net rate is zero."),
                (rin * rout, "Solve rin = rout·t for t.")],
               sub="interpretation", tags=["rates", "optimization"],
               why=f"The amount increases while {rin} > {rout}t and decreases afterwards, so it peaks when "
                   f"{rin} = {rout}t, at t = {m(val)}.")


# --------------------------------------------------------------------------- #
# derivative_analysis (extrema, concavity, MVT, optimisation)
# --------------------------------------------------------------------------- #
def _cubic(rng):
    """A cubic 2x³ − 3(r+s)x² + 6rs·x + c with critical points r < s."""
    r, s = sorted(rng.sample(range(-3, 5), 2))
    return r, s, [2, -3 * (r + s), 6 * r * s, rng.randint(-5, 5)]


def aa_extrema(rng, d):
    """Critical points, local extrema and absolute extrema of a cubic."""
    r, s, c = _cubic(rng)
    f = poly(c)
    if d == "easy":
        kind, val, other = rng.choice([("maximum", r, s), ("minimum", s, r)])
        return num(rng, f"At what value of x does f(x) = {f} have a relative {kind}?", val,
                   [(other, f"There f′ changes sign the other way: a relative {'minimum' if kind == 'maximum' else 'maximum'}."),
                    (F(r + s, 2), "That is the inflection point."), (r + s, "Solve f′(x) = 0 by factoring.")],
                   sub="extrema", tags=["extrema"],
                   why=f"f′(x) = 6(x − ({m(r)}))(x − ({m(s)})). f′ changes from positive to negative at "
                       f"x = {m(r)} (maximum) and from negative to positive at x = {m(s)} (minimum).")
    if d == "medium":
        return text(rng, f"On which interval is f(x) = {f} decreasing?", f"{m(r)} < x < {m(s)}",
                    [(f"x < {m(r)}", "There f′ is positive, so f is increasing."),
                     (f"x > {m(s)}", "There f′ is positive, so f is increasing."),
                     (f"x < {m(F(r + s, 2))}", "That describes concavity, not where f decreases."),
                     (f"{m(r)} < x < {m(F(r + s, 2))} only", "f keeps decreasing until the second critical point.")],
                    sub="increasing_decreasing", tags=["first-derivative"],
                    why=f"f′(x) = 6(x − ({m(r)}))(x − ({m(s)})) is negative between its zeros.")
    lo, hi = r - 1, s + rng.randint(1, 2)
    cands = {x: _ev(c, x) for x in (lo, r, s, hi)}
    val = max(cands.values())
    return num(rng, f"What is the absolute maximum value of f(x) = {f} on the closed interval "
                    f"[{m(lo)}, {m(hi)}]?", val,
               [(v, "Compare f at every critical point and both endpoints.") for v in cands.values() if v != val]
               + [(max(cands, key=cands.get), "The question asks for the maximum value, not where it occurs.")],
               sub="extrema", tags=["extrema", "closed-interval"],
               why="Candidates: " + ", ".join(f"f({m(x)}) = {m(v)}" for x, v in cands.items())
                   + f". The largest is {m(val)}.")


def aa_concavity(rng, d):
    """Inflection points and concavity."""
    r, s, c = _cubic(rng)
    infl = F(r + s, 2)
    if d == "easy":
        return num(rng, f"At what value of x does the graph of f(x) = {poly(c)} have a point of inflection?",
                   infl, [(r, "That is a critical point, where f′ = 0."), (s, "That is a critical point, where f′ = 0."),
                          (r + s, "Solve f″(x) = 12x − 6(r + s) = 0.")],
                   sub="concavity", tags=["concavity"],
                   why=f"f″(x) = {poly(_d(_d(c)))} = 0 at x = {m(infl)}, where f″ changes sign.")
    if d == "medium":
        return text(rng, f"On which interval is the graph of f(x) = {poly(c)} concave up?", f"x > {m(infl)}",
                    [(f"x < {m(infl)}", "There f″ is negative: concave down."),
                     (f"{m(r)} < x < {m(s)}", "That is where f decreases."),
                     (f"x > {m(s)}", "Concavity changes at the inflection point, not at a critical point."),
                     (f"x < {m(r)}", "Use the sign of f″, not of f′.")],
                    sub="concavity", tags=["concavity"],
                    why=f"f″(x) = {poly(_d(_d(c)))} is positive for x > {m(infl)}.")
    a = rng.randint(-3, 4)
    f2 = nz(rng, -5, 5)
    kind = "relative minimum" if f2 > 0 else "relative maximum"
    return text(rng, f"A twice-differentiable function f satisfies f′({m(a)}) = 0 and f″({m(a)}) = {m(f2)}. "
                     f"Which statement must be true?", f"f has a {kind} at x = {m(a)}.",
                [(f"f has a {'relative maximum' if f2 > 0 else 'relative minimum'} at x = {m(a)}.",
                  "A positive second derivative means concave up (a minimum); negative means a maximum."),
                 (f"The graph of f has a point of inflection at x = {m(a)}.", "f″ is not zero there."),
                 (f"f is increasing at x = {m(a)}.", "The slope there is zero."),
                 ("Nothing can be concluded without a formula for f.", "The Second Derivative Test applies.")],
                sub="concavity", tags=["second-derivative-test"],
                why=f"By the Second Derivative Test, f′ = 0 with f″ {'> 0' if f2 > 0 else '< 0'} gives a {kind}.")


def aa_mvt(rng, d):
    """Mean Value Theorem."""
    a = rng.randint(-2, 2)
    b = a + rng.choice([2, 4, 6])
    if d == "easy":
        c = [nz(rng, -3, 3), nz(rng, -5, 5), rng.randint(-5, 5)]
        val = F(a + b, 2)
        return num(rng, f"Let f(x) = {poly(c)}. What value of c in ({m(a)}, {m(b)}) satisfies the conclusion "
                        f"of the Mean Value Theorem on [{m(a)}, {m(b)}]?", val,
                   [(F(_ev(c, b) - _ev(c, a), b - a), "That is the average rate of change, not the x-value c."),
                    (a, "c must lie strictly inside the interval."), (b, "c must lie strictly inside the interval.")],
                   sub="mean_value_theorem", tags=["mvt"],
                   why=f"The average rate of change is {m(F(_ev(c, b) - _ev(c, a), b - a))}. Setting "
                       f"f′(c) = {poly(_d(c), 'c')} equal to it gives c = {m(val)} (the midpoint, for a quadratic).")
    if d == "medium":
        fa, fb = rng.randint(-6, 6), rng.randint(-6, 6)
        val = F(fb - fa, b - a)
        return num(rng, f"A function f is continuous on [{m(a)}, {m(b)}] and differentiable on ({m(a)}, {m(b)}), "
                        f"with f({m(a)}) = {m(fa)} and f({m(b)}) = {m(fb)}. The Mean Value Theorem guarantees a "
                        f"number c in the interval with f′(c) equal to which value?", val,
                   [(fb - fa, "Divide by the length of the interval."), (F(fa + fb, 2), "That is the average of the endpoint values."),
                    (0, "A zero slope is guaranteed only when the endpoint values are equal.")],
                   sub="mean_value_theorem", tags=["mvt"],
                   why=f"f′(c) = (f({m(b)}) − f({m(a)}))/({m(b)} − ({m(a)})) = {m(val)}.")
    k, w = rng.randint(1, 9), rng.randint(1, 4)
    return text(rng, f"Let f(x) = |x − {k}|. Why does the Mean Value Theorem not apply to f on [{k - w}, {k + w}]?",
                f"f is not differentiable at x = {k}.",
                [("f is not continuous on the interval.", "Absolute-value functions are continuous."),
                 (f"f({k - w}) and f({k + w}) are equal.", "Equal endpoint values do not prevent the theorem from applying."),
                 ("The interval is closed.", "The theorem is stated for a closed interval."),
                 ("f is not defined at the endpoints.", "f is defined everywhere.")],
                sub="mean_value_theorem", tags=["mvt", "hypotheses"],
                why=f"The graph has a corner at x = {k}, so f is not differentiable on the open interval.")


def aa_optimization(rng, d):
    """Optimisation problems."""
    if d == "easy":
        p = rng.choice(range(20, 121, 4))
        val = F(p, 4) ** 2
        return num(rng, f"A rectangle has a perimeter of {p} meters. What is the greatest possible area, in "
                        f"square meters?", val,
                   [(F(p, 2) ** 2, "Each side of the best rectangle is a quarter of the perimeter."),
                    (F(p * p, 8), "Maximise x(p/2 − x)."), (F(p, 4), "That is the side length, not the area.")],
                   sub="optimization", tags=["optimization"],
                   why=f"With sides x and {p // 2} − x, the area x({p // 2} − x) peaks at x = {m(F(p, 4))}, "
                       f"a square of area {m(val)}.")
    if d == "medium":
        L = rng.choice(range(40, 201, 8))
        val = F(L * L, 8)
        return num(rng, f"A farmer has {L} meters of fencing to enclose a rectangular pen along a straight "
                        f"river; no fence is needed along the river. What is the greatest possible area, in "
                        f"square meters?", val,
                   [(F(L * L, 16), "With only three sides fenced, the best pen is not a square."),
                    (F(L * L, 4), "Maximise x(L − 2x)."), (F(L, 2), "That is the length of the long side.")],
                   sub="optimization", tags=["optimization"],
                   why=f"With width x, the area is x({L} − 2x), which peaks at x = {L // 4}: "
                       f"{L // 4} × {L // 2} = {m(val)}.")
    a = rng.choice([4, 9, 16, 25, 36])
    s = math.isqrt(a)
    return num(rng, f"For x > 0, what is the minimum value of f(x) = x + {a}/x?", 2 * s,
               [(s, "That is where the minimum occurs, not the minimum value."), (a + 1, "That is f(1), which is not the minimum."),
                (a, "Set f′(x) = 1 − a/x² equal to 0.")],
               sub="optimization", tags=["optimization"],
               why=f"f′(x) = 1 − {a}/x² = 0 at x = {s}, and f({s}) = {s} + {s} = {2 * s}.")


def aa_sign_chart(rng, d):
    """Read behaviour of f from the signs of f′ and f″."""
    a, b, c = sorted(rng.sample(range(-5, 8), 3))
    signs = rng.choice([("+", "−", "+"), ("−", "+", "−"), ("+", "−", "−"), ("−", "+", "+"), ("+", "+", "−"), ("−", "−", "+")])
    which = "f′" if d != "hard" else "f″"
    stim = table(f"Sign of {which}", ["Interval", f"Sign of {which}"],
                 [[f"x < {m(a)}", signs[0]], [f"{m(a)} < x < {m(b)}", signs[1]], [f"x > {m(b)}", signs[2]]])
    pts = [(a, signs[0], signs[1]), (b, signs[1], signs[2])]
    if d == "hard":
        n = sum(1 for _, u, v in pts if u != v)
        return num(rng, f"The table shows the sign of f″ for a twice-differentiable function f. How many "
                        f"points of inflection does the graph of f have?", n,
                   [(v, "Count only the boundary points where the sign of f″ changes.") for v in (0, 1, 2, 3) if v != n],
                   sub="concavity", tags=["sign-chart"], stim=stim,
                   why=f"A point of inflection occurs where f″ changes sign; that happens {n} time(s).")
    want = rng.choice(["maximum", "minimum"]) if d == "easy" else None
    if d == "easy":
        hit = [x for x, u, v in pts if (u, v) == (("+", "−") if want == "maximum" else ("−", "+"))]
        right = f"x = {m(hit[0])}" if hit else "No such x-value"
        wrong = [(f"x = {m(x)}", "Check the direction of the sign change there.") for x, _, _ in pts if not hit or x != hit[0]]
        if hit:
            wrong.append(("No such x-value", "There is a sign change of the required kind."))
        wrong += [(f"x = {m(c + 2)}", "That value is not a boundary in the table."), ("x = 0 only", "Use the sign changes in the table.")]
        return text(rng, f"The table shows the sign of f′ for a differentiable function f. At which x-value "
                         f"does f have a relative {want}?", right, wrong, sub="extrema", tags=["sign-chart"], stim=stim,
                    why=f"A relative {want} occurs where f′ changes from "
                        f"{'positive to negative' if want == 'maximum' else 'negative to positive'}.")
    n = sum(1 for _, u, v in pts if u != v)
    return num(rng, "The table shows the sign of f′ for a differentiable function f. How many relative "
                    "extrema does f have?", n,
               [(v, "Count only the boundary points where the sign of f′ changes.") for v in (0, 1, 2, 3) if v != n],
               sub="extrema", tags=["sign-chart"], stim=stim,
               why=f"A relative extremum occurs where f′ changes sign; that happens {n} time(s).")


# --------------------------------------------------------------------------- #
# integration (Riemann sums, FTC, antiderivatives, substitution)
# --------------------------------------------------------------------------- #
def in_riemann(rng, d):
    """Riemann and trapezoidal sums from a table."""
    n = 4
    step = [rng.randint(1, 4) for _ in range(n)] if d == "hard" else [rng.randint(1, 3)] * n
    xs = [0]
    for s in step:
        xs.append(xs[-1] + s)
    ys = [rng.randint(1, 12) for _ in xs]
    stim = table("Selected values of f", ["x"] + [str(x) for x in xs], [["f(x)"] + [str(y) for y in ys]])
    left = sum(s * y for s, y in zip(step, ys))
    right = sum(s * y for s, y in zip(step, ys[1:]))
    trap = F(left + right, 2)
    kind = pick(rng, d, ["left", "right"], ["trapezoidal"], ["left", "right", "trapezoidal"])
    val = {"left": left, "right": right, "trapezoidal": trap}[kind]
    name = f"a {kind} Riemann sum" if kind != "trapezoidal" else "a trapezoidal sum"
    return num(rng, f"Using {name} with the {n} subintervals indicated by the table, what is the "
                    f"approximation for the integral of f from {xs[0]} to {xs[-1]}?", val,
               [(v, f"That is the {k} sum.") for k, v in (("left", left), ("right", right), ("trapezoidal", trap)) if v != val]
               + [(sum(ys), "Multiply each height by the width of its subinterval.")],
               sub="riemann_sums", tags=["riemann"], stim=stim,
               why=f"Widths {step}; {name} gives {m(val)}.")


def in_definite(rng, d):
    """Definite integrals of polynomials."""
    a = rng.randint(-2, 1)
    b = a + rng.randint(1, 3)
    c = pick(rng, d, [[nz(rng, -3, 4) * 2, rng.randint(-5, 6)]],
             [[nz(rng, -2, 2) * 3, nz(rng, -3, 3) * 2, rng.randint(-4, 5)]],
             [[nz(rng, -2, 2) * 4, 0, nz(rng, -3, 3) * 2, rng.randint(-4, 5)]])
    val = _int(c, a, b)
    return num(rng, f"What is the value of the integral of {poly(c)} from x = {m(a)} to x = {m(b)}?", val,
               [(_ev(c, b) - _ev(c, a), "Evaluate an antiderivative, not the integrand, at the limits."),
                (-val if val else 1, "Subtract the value at the lower limit from the value at the upper limit."),
                (_int(c, 0, b), "Subtract the antiderivative's value at the lower limit.")],
               sub="definite_integrals", tags=["ftc"],
               why=f"An antiderivative evaluated from {m(a)} to {m(b)} gives {m(val)}.")


def in_ftc(rng, d):
    """Fundamental Theorem of Calculus: derivative of an integral."""
    a = rng.randint(1, 3)
    c = [nz(rng, -3, 3), nz(rng, -4, 4), rng.randint(-5, 5)]
    if d == "easy":
        val = _ev(c, a)
        return num(rng, f"Let g(x) be the integral of {poly(c, 't')} with respect to t from t = 0 to t = x. "
                        f"What is g′({a})?", val,
                   [(_int(c, 0, a), "That is g at the point, not g′."), (_ev(_d(c), a), "g′ is the integrand itself, not its derivative."),
                    (0, "The derivative of an accumulation function is the integrand.")],
                   sub="ftc", tags=["ftc"],
                   why=f"By the Fundamental Theorem, g′(x) = {poly(c)}, so g′({a}) = {m(val)}.")
    if d == "medium":
        val = 2 * a * _ev(c, a * a)
        return num(rng, f"Let g(x) be the integral of {poly(c, 't')} with respect to t from t = 0 to t = x². "
                        f"What is g′({a})?", val,
                   [(_ev(c, a * a), "Multiply by the derivative of the upper limit, 2x."),
                    (_ev(c, a), "Evaluate the integrand at x², then use the chain rule."),
                    (2 * a * _ev(c, a), "Evaluate the integrand at the upper limit x².")],
                   sub="ftc", tags=["ftc", "chain-rule"],
                   why=f"g′(x) = f(x²)·2x. At x = {a}: f({a * a})·{2 * a} = {m(val)}.")
    areas = [rng.randint(2, 9) for _ in range(3)]
    sign = [1, -1, 1]
    xs = [0, 2, 5, 7]
    k = rng.choice([2, 3])
    val = sum(s * v for s, v in zip(sign[:k], areas[:k]))
    return num(rng, f"The graph of f lies above the x-axis on (0, 2), below it on (2, 5) and above it on (5, 7). "
                    f"The regions between the graph and the x-axis on those intervals have areas {areas[0]}, "
                    f"{areas[1]} and {areas[2]}. If g(x) is the integral of f from 0 to x, what is g({xs[k]})?",
               val, [(sum(areas[:k]), "Regions below the x-axis count as negative."),
                     (areas[k - 1] * sign[k - 1], "Accumulate from 0, including the earlier regions."),
                     (-val if val else 1, "Keep the sign of each region.")],
               sub="accumulation", tags=["ftc", "accumulation"],
               why="Add signed areas from 0: " + " ".join(f"{'+' if s > 0 else '−'} {v}" for s, v in zip(sign[:k], areas[:k]))
                   + f" = {m(val)}.")


def in_properties(rng, d):
    """Properties of definite integrals."""
    a, b, c = sorted(rng.sample(range(-3, 9), 3))
    p, q = nz(rng, -8, 9), nz(rng, -8, 9)
    k = nz(rng, 2, 5)
    base = f"The integral of f from {m(a)} to {m(b)} is {m(p)}, and the integral of f from {m(b)} to {m(c)} is {m(q)}."
    if d == "easy":
        return num(rng, f"{base} What is the integral of f from {m(a)} to {m(c)}?", p + q,
                   [(p - q, "Adjacent intervals add."), (q - p, "Adjacent intervals add."), (p * q, "Integrals over adjacent intervals add; they do not multiply.")],
                   sub="integral_properties", tags=["properties"], why=f"{m(p)} + ({m(q)}) = {m(p + q)}.")
    if d == "medium":
        val = k * p + (b - a) * q
        return num(rng, f"The integral of f from {m(a)} to {m(b)} is {m(p)}. What is the integral of "
                        f"{k}f(x) {sg(q)} from {m(a)} to {m(b)}?", val,
                   [(k * p + q, "Integrating a constant gives the constant times the interval's length."),
                    (k * p, "Integrate the constant term too."), (k * (p + q), "Only f is multiplied by the constant.")],
                   sub="integral_properties", tags=["properties"],
                   why=f"{k}({m(p)}) + ({m(q)})({b - a}) = {m(val)}.")
    return num(rng, f"{base} What is the integral of f from {m(c)} to {m(a)}?", -(p + q),
               [(p + q, "Reversing the limits changes the sign."), (p - q, "Add the two pieces, then reverse the sign."),
                (q - p, "Add the two pieces, then reverse the sign.")],
               sub="integral_properties", tags=["properties"],
               why=f"From {m(a)} to {m(c)} the integral is {m(p + q)}; reversing the limits gives {m(-(p + q))}.")


def in_substitution(rng, d):
    """u-substitution."""
    k = rng.randint(2, 9)
    if d == "easy":
        f, g, sgn = rng.choice([("cos", "sin", ""), ("sin", "cos", "−"), ("e^", "e^", "")])
        alt = "−" if sgn == "" else ""
        return text(rng, f"Which is an antiderivative of {f}({k}x)?", f"{sgn}(1/{k}){g}({k}x)",
                    [(f"{sgn}{k}{g}({k}x)", "Divide by the inside constant; differentiating would multiply by it."),
                     (f"{sgn}{g}({k}x)", f"Its derivative is too large by a factor of {k}."),
                     (f"{alt}(1/{k}){g}({k}x)", "Check the sign by differentiating your answer."),
                     (f"(1/{k}){'cos' if g == 'sin' else 'sin'}({k}x)" if f != "e^" else f"(1/{k + 1})e^({k + 1}x)",
                      "Differentiate your answer: it must return the integrand.")],
                    sub="substitution", tags=["substitution"],
                    why=f"Let u = {k}x, so dx = du/{k}. Differentiating {sgn}(1/{k}){g}({k}x) returns {f}({k}x).")
    n = rng.choice([2, 3])
    if d == "medium":
        b, c0 = rng.randint(1, 2), rng.randint(1, 4)
        val = F((b * b + c0) ** (n + 1) - c0 ** (n + 1), n + 1)
        return num(rng, f"What is the value of the integral of 2x(x² + {c0}){sup(n)} from x = 0 to x = {b}?", val,
                   [(F((b * b + c0) ** (n + 1), n + 1), f"Subtract the value at the lower limit, where u = {c0}."),
                    (F(b ** (2 * n + 2), n + 1), f"With u = x² + {c0} the limits become {c0} and {b * b + c0}."),
                    ((b * b + c0) ** n * 2 * b, "That is the integrand at the upper limit.")],
                   sub="substitution", tags=["substitution"],
                   why=f"Let u = x² + {c0}, du = 2x dx. The integral of u{sup(n)} from {c0} to {b * b + c0} is {m(val)}.")
    a, p = rng.randint(1, 4), rng.choice([2, 3])
    e = a ** p
    return text(rng, f"What is the value of the integral of x{sup(p - 1) if p > 2 else ''}·e^(x{sup(p)}) from "
                     f"x = 0 to x = {a}?", f"(e{sup(e)} − 1)/{p}",
                [(f"e{sup(e)} − 1", f"With u = x{sup(p)}, the differential brings a factor of 1/{p}."),
                 (f"e{sup(e)}/{p}", f"Subtract the value at the lower limit, e⁰/{p}."),
                 (f"(e{sup(a)} − 1)/{p}", "Change the upper limit to its u-value."),
                 (f"{a ** (p - 1)}e{sup(e)}", "That is the integrand at the upper limit.")],
                sub="substitution", tags=["substitution"],
                why=f"Let u = x{sup(p)}, du = {p}x{sup(p - 1) if p > 2 else ''} dx. The integral is "
                    f"(1/{p})e^u from 0 to {e}.")


def in_initial(rng, d):
    """Antiderivatives with an initial condition; net change."""
    a = rng.randint(0, 2)
    b = a + rng.randint(1, 3)
    c = pick(rng, d, [[nz(rng, -3, 4) * 2, rng.randint(-5, 5)]],
             [[nz(rng, -2, 2) * 3, nz(rng, -3, 3) * 2, rng.randint(-4, 4)]],
             [[nz(rng, -2, 2) * 3, nz(rng, -3, 3) * 2, rng.randint(-4, 4)]])
    fa = rng.randint(-6, 9)
    val = fa + _int(c, a, b)
    ctx = "" if d != "hard" else " (Use the Fundamental Theorem: f(b) = f(a) + the integral of f′ from a to b.)"
    return num(rng, f"If f′(x) = {poly(c)} and f({a}) = {m(fa)}, what is f({b})?{ctx}", val,
               [(_int(c, a, b), "Add the starting value f(a)."), (fa + _ev(c, b), "Integrate f′; do not just evaluate it."),
                (fa - _int(c, a, b), "The net change is added to the starting value.")],
               sub="antiderivatives", tags=["ftc", "initial-condition"],
               why=f"f({b}) = f({a}) + the integral of f′ from {a} to {b} = {m(fa)} + ({m(_int(c, a, b))}) = {m(val)}.")


# --------------------------------------------------------------------------- #
# differential_equations
# --------------------------------------------------------------------------- #
def de_slope(rng, d):
    """Slopes in a slope field."""
    x, y = nz(rng, -3, 3), nz(rng, -3, 3)
    forms = {"easy": [("x + y", x + y), ("x − y", x - y), ("2x + y", 2 * x + y)],
             "medium": [("xy", x * y), ("x² − y", x * x - y), ("y − x²", y - x * x)],
             "hard": [("x/y", F(x, y)), ("y²/x", F(y * y, x)), ("(x + y)/y", F(x + y, y))]}
    if d == "hard" and rng.random() < 0.5:
        right, w = rng.choice([("dy/dx = x − y", "the line y = x"), ("dy/dx = x + y", "the line y = −x"),
                               ("dy/dx = y − 1", "the line y = 1"), ("dy/dx = x − 2", "the line x = 2")])
        others = ["dy/dx = x − y", "dy/dx = x + y", "dy/dx = y − 1", "dy/dx = x − 2", "dy/dx = xy"]
        return text(rng, f"A slope field has horizontal segments exactly at the points on {w}. Which "
                         f"differential equation could it represent?", right,
                    [(o, "Its slopes are zero on a different set of points.") for o in others if o != right],
                    sub="slope_fields", tags=["slope-field"],
                    why=f"Horizontal segments mean dy/dx = 0; for {right} that happens on {w}.")
    expr, val = rng.choice(forms[d])
    return num(rng, f"A slope field is drawn for the differential equation dy/dx = {expr}. What is the slope "
                    f"of the segment at the point ({m(x)}, {m(y)})?", val,
               [(-val if val else 1, "Substitute both coordinates with their signs."),
                (F(y, x), "The slope comes from the equation, not from y/x."), (x + y if x + y != val else x * y + 7, "Use the given expression for dy/dx.")],
               sub="slope_fields", tags=["slope-field"],
               why=f"Substitute x = {m(x)} and y = {m(y)} into {expr}: the slope is {m(val)}.")


def de_separable(rng, d):
    """Solve separable equations with an initial condition."""
    if d == "easy":
        p, q, y0 = nz(rng, -3, 3) * 2, rng.randint(-5, 5), rng.randint(-5, 6)
        t = rng.randint(1, 3)
        val = y0 + _int([p, q], 0, t)
        return num(rng, f"If dy/dx = {poly([p, q])} and y = {m(y0)} when x = 0, what is y when x = {t}?", val,
                   [(_int([p, q], 0, t), "Add the initial value."), (y0 + _ev([p, q], t), "Integrate the right-hand side."),
                    (y0 - _int([p, q], 0, t), "The change in y is added.")],
                   sub="separable", tags=["differential-equations"],
                   why=f"y = {poly([F(p, 2), q, y0])}; at x = {t}, y = {m(val)}.")
    if d == "medium":
        k, y0 = nz(rng, -3, 3), rng.randint(2, 9)
        return text(rng, f"Which function is the solution of dy/dx = {coef(k, 'y')} with y(0) = {y0}?",
                    f"y = {y0}{ekx(k)}",
                    [(f"y = {ekx(k)} + {y0 - 1}", "The constant multiplies the exponential; it is not added."),
                     (f"y = {y0}{ekx(-k)}", "Check the sign of the rate constant."),
                     (f"y = {coef(k, 'x')} + {y0}", "That solves dy/dx = k, not dy/dx = ky."),
                     (f"y = {y0 + 1}{ekx(k)}", "Use the initial condition to find the constant.")],
                    sub="separable", tags=["differential-equations", "exponential"],
                    why=f"Separating gives ln|y| = {coef(k, 'x')} + C, so y = C{ekx(k)}; y(0) = {y0} gives C = {y0}.")
    x0, y0 = rng.choice([(0, 3), (0, 4), (0, 2), (3, 4), (4, 3), (0, 5)])
    c = y0 * y0 - x0 * x0
    x1 = rng.choice([v for v in range(1, 10) if v != x0 and v * v + c > 0])
    v2 = x1 * x1 + c
    right = root(v2)
    return text(rng, f"If dy/dx = x/y and y = {y0} when x = {x0}, what is y when x = {x1}? (y > 0)", right,
                [(str(y0 + x1 - x0), "Separate the variables: y dy = x dx."),
                 (root(v2 + 2 * abs(c) + 1), "Use the initial condition to find the constant."),
                 (str(v2), "Take the square root: the relation gives y²."),
                 (root(x1 * x1 + y0), "Integrating gives y² = x² + C.")],
                sub="separable", tags=["differential-equations"],
                why=f"y dy = x dx gives y² = x² + C. The initial condition gives C = {c}, so y² = {v2} and "
                    f"y = {right}.")


def de_verify(rng, d):
    """Recognise a solution or a proportional-growth statement."""
    k = rng.randint(2, 6)
    if d == "easy":
        k = rng.choice([-9, -7, -5, -4, -3, -2, 2, 3, 4, 5, 6, 7, 8, 9])
        return text(rng, f"Which differential equation is satisfied by y = {ekx(k)}?", f"dy/dx = {m(k)}y",
                    [("dy/dx = y", f"Differentiating brings out a factor of {m(k)}."), (f"dy/dx = {m(k)}x", "The derivative is a multiple of y, not of x."),
                     (f"dy/dx = {m(-k)}y", "Check the sign of the constant in the exponent."), (f"dy/dx = {m(k)}e", "The derivative still depends on x.")],
                    sub="solutions", tags=["differential-equations"],
                    why=f"dy/dx = {m(k)}{ekx(k)} = {m(k)}y.")
    if d == "medium":
        q, v = rng.choice([("a population P", "P"), ("the mass M of a substance", "M"),
                           ("an account balance B", "B"), ("the number N of bacteria", "N"),
                           ("the amount A of a drug in the bloodstream", "A"),
                           ("the value V of a machine", "V"), ("the charge Q on a capacitor", "Q")])
        grow = rng.random() < 0.5
        return text(rng, f"The rate of change of {q} with respect to time t is proportional to the amount "
                         f"present, and the amount is {'increasing' if grow else 'decreasing'}. Which equation "
                         f"models this, where k is a positive constant?", f"d{v}/dt = {'' if grow else '−'}k{v}",
                    [(f"d{v}/dt = {'−' if grow else ''}k{v}", "Check the sign: growth needs a positive rate."),
                     (f"d{v}/dt = {'' if grow else '−'}kt", "The rate is proportional to the amount, not to time."),
                     (f"d{v}/dt = {'' if grow else '−'}k", "A constant rate is not proportional to the amount."),
                     (f"{v} = {'' if grow else '−'}kt", "That is not a statement about the rate of change.")],
                    sub="modeling", tags=["differential-equations", "modeling"],
                    why="“Proportional to the amount present” means the derivative equals a constant times the amount.")
    a, b = nz(rng, -4, 4), nz(rng, 2, 5)
    return text(rng, f"For which value of the constant r is y = e^(rx) a solution of dy/dx {sg(-a * b)}y = 0?"
                .replace("+ -", "− "), str(a * b),
                [(str(-a * b), "Substitute y = e^(rx) and solve for r, keeping the sign."),
                 (str(a + b), "Substitute y and dy/dx and factor out e^(rx)."), ("0", "r = 0 gives a constant, which fails unless the coefficient is 0."),
                 (str(b), "Use the full coefficient of y.")],
                sub="solutions", tags=["differential-equations"],
                why=f"With y = e^(rx), dy/dx = r·y, so (r − ({m(a * b)}))y = 0 and r = {m(a * b)}.")


def de_exponential(rng, d):
    """Exponential growth and decay models."""
    p0 = rng.choice([50, 100, 200, 400, 500])
    T = rng.randint(2, 9)
    if d == "easy":
        n = rng.randint(2, 4)
        val = p0 * 2 ** n
        return num(rng, f"A population grows at a rate proportional to its size and doubles every {T} hours. "
                        f"If it starts at {p0}, what is its size after {T * n} hours?", val,
                   [(p0 * 2 * n, "Doubling repeats: multiply by 2 each period, not by 2n once."),
                    (p0 * n, "Each period doubles the population."), (p0 * 2 ** (n - 1), f"{T * n} hours is {n} doubling periods.")],
                   sub="exponential_models", tags=["exponential"],
                   why=f"{T * n} hours is {n} doubling periods: {p0}·2{sup(n)} = {val}.")
    if d == "medium":
        return text(rng, f"A quantity satisfies dy/dt = ky and doubles every {T} years. What is k?", f"(ln 2)/{T}",
                    [(f"{T} ln 2", "Solve e^(kT) = 2 for k: divide by T."), (f"2/{T}", "Take a natural logarithm to undo the exponential."),
                     (f"ln({T})/2", "The doubling condition is e^(kT) = 2."), (f"1/{T}", "The growth factor per period is 2, so ln 2 appears.")],
                    sub="exponential_models", tags=["exponential"],
                    why=f"y = y₀e^(kt) and e^({T}k) = 2, so k = (ln 2)/{T}.")
    r = rng.choice([2, 3, 4, 5])
    return text(rng, f"A substance decays so that dy/dt = −ky. After {T} days, 1/{r} of the original amount "
                     f"remains. What is k?", f"(ln {r})/{T}",
                [(f"−(ln {r})/{T}", "With dy/dt = −ky, the constant k itself is positive."),
                 (f"{T} ln {r}", "Divide by the time, do not multiply."), (f"1/{r * T}", "Solve e^(−kT) = 1/r with logarithms."),
                 (f"(ln {T})/{r}", "The logarithm applies to the fraction remaining.")],
                sub="exponential_models", tags=["exponential", "decay"],
                why=f"e^(−{T}k) = 1/{r} gives −{T}k = −ln {r}, so k = (ln {r})/{T}.")


def de_general(rng, d):
    """General solutions and behaviour of solution curves."""
    p = nz(rng, -3, 4) * 2
    q = rng.randint(-5, 5)
    if d == "easy":
        return text(rng, f"Which is the general solution of dy/dx = {poly([p, q])}?", f"y = {poly([p // 2, q, 0])} + C",
                    [(f"y = {poly([p, q, 0])} + C", "Integrating x gives x²/2: halve the coefficient."),
                     (f"y = {m(p)} + C", "That is the derivative of the right-hand side."),
                     (f"y = {poly([p // 2, q, 0])}", "A general solution includes an arbitrary constant."),
                     (f"y = {poly([p * 2, q, 0])} + C", "Divide the coefficient by the new exponent.")],
                    sub="solutions", tags=["differential-equations"],
                    why=f"Integrate both sides: y = {poly([p // 2, q, 0])} + C.")
    a = rng.randint(1, 12)
    if d == "medium":
        up = rng.random() < 0.5
        return text(rng, f"For the differential equation dy/dx = y − {a}, which statement describes the solution "
                         f"curve through a point with y {'>' if up else '<'} {a}?",
                    "It is increasing." if up else "It is decreasing.",
                    [("It is decreasing." if up else "It is increasing.", "Check the sign of y minus the constant there."),
                     ("It is horizontal.", f"That happens only on the line y = {a}."),
                     ("It increases, then decreases.", "The sign of dy/dx cannot change without crossing the equilibrium."),
                     ("Nothing can be determined without solving.", "The sign of dy/dx gives the direction.")],
                    sub="slope_fields", tags=["differential-equations", "qualitative"],
                    why=f"When y {'>' if up else '<'} {a}, dy/dx = y − {a} is "
                        f"{'positive, so the curve rises' if up else 'negative, so the curve falls'}.")
    return text(rng, f"For dy/dx = {a} − y with y(0) = 0, what is the limit of y as x approaches ∞?", str(a),
                [("0", "The solution moves away from 0 because the slope there is positive."),
                 ("∞", "The slope shrinks to 0 as y approaches the equilibrium."),
                 (str(-a), "The equilibrium is where dy/dx = 0."), (str(2 * a), "The solution cannot pass the equilibrium value.")],
                sub="solutions", tags=["differential-equations", "equilibrium"],
                why=f"y = {a} is an equilibrium (dy/dx = 0). Starting below it, the solution rises toward {a} "
                    f"and levels off: y = {a}(1 − e^(−x)).")


# --------------------------------------------------------------------------- #
# integration_applications
# --------------------------------------------------------------------------- #
def ia_average(rng, d):
    """Average value of a function."""
    a = rng.randint(-1, 2)
    b = a + rng.choice([2, 3, 4])
    c = pick(rng, d, [[nz(rng, -3, 4) * 2, rng.randint(-5, 6)]], [[3, nz(rng, -3, 3) * 2, rng.randint(-4, 5)]],
             [[nz(rng, -2, 2) * 3, nz(rng, -3, 3) * 2, rng.randint(-4, 5)]])
    val = _int(c, a, b) / (b - a)
    return num(rng, f"What is the average value of f(x) = {poly(c)} on the interval [{m(a)}, {m(b)}]?", val,
               [(_int(c, a, b), "Divide the integral by the length of the interval."),
                (F(_ev(c, a) + _ev(c, b), 2), "Averaging the endpoint values is not the average value of a curve."),
                (F(_ev(c, b) - _ev(c, a), b - a), "That is the average rate of change.")],
               sub="average_value", tags=["average-value"],
               why=f"(1/({b - a}))·(integral from {m(a)} to {m(b)}) = {m(_int(c, a, b))}/{b - a} = {m(val)}.")


def ia_area(rng, d):
    """Area between curves."""
    if d == "easy":
        k, b = rng.randint(1, 5), rng.randint(1, 4)
        c = [k, rng.randint(1, 6)]
        val = _int(c, 0, b)
        return num(rng, f"What is the area of the region bounded by y = {poly(c)}, the x-axis, x = 0 and "
                        f"x = {b}?", val,
                   [(_ev(c, b), "That is the height at the right edge."), (_ev(c, b) * b, "The region is a trapezoid, not a rectangle."),
                    (_int([c[0], 0], 0, b), "Include the constant term.")],
                   sub="area", tags=["area"], why=f"The integral of {poly(c)} from 0 to {b} is {m(val)}.")
    k = rng.randint(1, 4)
    if d == "medium":
        val = F(k ** 3, 6)
        return num(rng, f"What is the area of the region enclosed by y = {coef(k, 'x')} and y = x²?", val,
                   [(F(k ** 3, 3), "Subtract the lower curve: integrate kx − x²."), (F(k ** 3, 2), "That is the area under the line only."),
                    (F(k * k, 6), "The curves meet at x = 0 and x = k.")],
                   sub="area", tags=["area-between"],
                   why=f"The curves meet at x = 0 and x = {k}. The integral of {coef(k, 'x')} − x² from 0 to {k} "
                       f"is {m(val)}.")
    a, k = rng.randint(1, 4), rng.randint(1, 3)
    val = F(4 * k * a ** 3, 3)
    region = (f"y = {coef(k, 'x²')} and y = {k * a * a}" if rng.random() < 0.5 else
              f"y = {k * a * a} − {coef(k, 'x²')} and the x-axis")
    return num(rng, f"What is the area of the region enclosed by {region}?", val,
               [(F(2 * k * a ** 3, 3), "Integrate over the whole interval between the intersection points."),
                (2 * k * a ** 3, "Subtract the area under the parabola."), (F(k * a ** 3, 3), "The region runs from −a to a.")],
               sub="area", tags=["area-between"],
               why=f"The boundary curves meet at x = ±{a}. The integral of {k}({a * a} − x²) from −{a} to {a} is {m(val)}.")


def ia_volume(rng, d):
    """Volumes of revolution and known cross-sections."""
    b = rng.randint(1, 4)
    if d == "easy":
        k = rng.randint(1, 4)
        v = F(k * k * b ** 3, 3)
        return text(rng, f"The region bounded by y = {coef(k, 'x')}, the x-axis and x = {b} is revolved about the "
                         f"x-axis. What is the volume of the solid?", pi(v),
                    [(pi(F(k * b * b, 2)), "Square the radius: integrate π(kx)²."), (m(v), "Disks have area πr²; keep the π."),
                     (pi(F(k * k * b ** 3, 1)), "Integrating x² gives x³/3."), (pi(F(k * k * b * b, 2)), "Integrate (kx)², not kx·k.")],
                    sub="volume", tags=["volume", "disk"],
                    why=f"V = π·integral of ({k}x)² from 0 to {b} = π·{k * k}·{b ** 3}/3 = {pi(v)}.")
    if d == "medium":
        k = rng.randint(1, 4)
        v = F(k * k * b * b, 2)
        return text(rng, f"The region bounded by y = {coef(k, '√x')}, the x-axis and x = {b} is revolved about "
                         f"the x-axis. What is the volume of the solid?", pi(v),
                    [(pi(F(2 * k * b * b + 1, 3)), "Square the radius first: (k√x)² = k²x."), (m(v), "Keep the factor of π."),
                     (pi(k * k * b * b), "Integrating x gives x²/2."), (pi(F(k * b * b, 2)), "Square the constant as well.")],
                    sub="volume", tags=["volume", "disk"],
                    why=f"V = π·integral of {k * k}x from 0 to {b} = π·{k * k}·{b * b}/2 = {pi(v)}.")
    k = rng.randint(1, 3)
    val = F(k * k * b ** 3, 3)
    return num(rng, f"The base of a solid is the region bounded by y = {coef(k, 'x')}, the x-axis and x = {b}. "
                    f"Cross-sections perpendicular to the x-axis are squares. What is the volume of the solid?",
               val, [(F(k * b * b, 2), "That is the area of the base; square the side length before integrating."),
                     (k * k * b ** 3, "Integrating x² gives x³/3."), (F(k * k * b * b, 2), "Integrate the square of the side.")],
               sub="volume", tags=["volume", "cross-sections"],
               why=f"Each square has side {k}x and area {k * k}x². Integrating from 0 to {b} gives {m(val)}.")


def ia_motion(rng, d):
    """Displacement, total distance and position from velocity."""
    r = rng.randint(1, 4)
    k = rng.randint(1, 3) * 2
    T = r + rng.randint(1, 3)
    c = [k, -k * r]          # v(t) = k(t − r)
    disp = _int(c, 0, T)
    dist = -_int(c, 0, r) + _int(c, r, T)
    v = f"v(t) = {poly(c, 't')}"
    if d == "easy":
        return num(rng, f"A particle moves along a line with velocity {v}. What is its displacement from "
                        f"t = 0 to t = {T}?", disp,
                   [(dist, "That is the total distance traveled."), (_ev(c, T), "That is the velocity at the end."),
                    (_ev(c, T) - _ev(c, 0), "Integrate the velocity; do not subtract velocities.")],
                   sub="motion", tags=["motion", "displacement"],
                   why=f"Displacement is the integral of v from 0 to {T}: {m(disp)}.")
    if d == "medium":
        return num(rng, f"A particle moves along a line with velocity {v}. What is the total distance it "
                        f"travels from t = 0 to t = {T}?", dist,
                   [(disp, "That is the displacement; distance counts motion in both directions."),
                    (abs(_int(c, 0, r)), "Add the distance after the particle turns around."),
                    (_int(c, r, T), "Add the distance before the particle turns around.")],
                   sub="motion", tags=["motion", "distance"],
                   why=f"v changes sign at t = {r}. Distance = |integral on [0, {r}]| + integral on [{r}, {T}] = "
                       f"{m(-_int(c, 0, r))} + {m(_int(c, r, T))} = {m(dist)}.")
    x0 = rng.randint(-5, 8)
    return num(rng, f"A particle moves along the x-axis with velocity {v} and is at x = {m(x0)} when t = 0. "
                    f"What is its position at t = {T}?", x0 + disp,
               [(disp, "Add the initial position."), (x0 + dist, "Position uses displacement, not total distance."),
                (x0 + _ev(c, T), "Integrate the velocity.")],
               sub="motion", tags=["motion", "position"],
               why=f"x({T}) = x(0) + the integral of v from 0 to {T} = {m(x0)} + ({m(disp)}) = {m(x0 + disp)}.")


def ia_accumulation(rng, d):
    """Net change from a rate."""
    c = pick(rng, d, [[rng.randint(1, 4) * 2, rng.randint(1, 9)]], [[rng.randint(1, 4) * 2, rng.randint(1, 9)]],
             [[-3, rng.randint(2, 5) * 2, rng.randint(1, 9)]])
    T = rng.randint(2, 4)
    start = rng.randint(10, 60)
    tot = _int(c, 0, T)
    ctx, u = rng.choice([("Water flows into a tank", "liters"), ("Sand is added to a pile", "kilograms"),
                         ("Customers enter a store", "people")])
    if d == "easy":
        return num(rng, f"{ctx} at a rate of r(t) = {poly(c, 't')} {u} per hour. How many {u} are added "
                        f"from t = 0 to t = {T} hours?", tot,
                   [(_ev(c, T), "That is the rate at the end."), (_ev(c, T) * T, "The rate is not constant; integrate it."),
                    (_ev(c, T) - _ev(c, 0), "Integrate the rate.")],
                   sub="accumulation", tags=["net-change"], why=f"The integral of r from 0 to {T} is {m(tot)}.")
    out = rng.randint(1, 5)
    val = start + tot - out * T
    return num(rng, f"{ctx} at a rate of r(t) = {poly(c, 't')} {u} per hour while {out} {u} per hour leave. "
                    f"There are {start} {u} at t = 0. How many {u} are there at t = {T} hours?", val,
               [(start + tot, "Subtract the amount that leaves."), (tot - out * T, "Add the starting amount."),
                (start + _ev(c, T) - out, "Integrate the rates over the interval.")],
               sub="accumulation", tags=["net-change"],
               why=f"{start} + (integral of r from 0 to {T}) − {out}·{T} = {start} + {m(tot)} − {out * T} = {m(val)}.")


FAMILIES = table_of(
    ("limits_continuity", [lim_algebraic, lim_infinity, lim_piecewise, lim_table, lim_trig,
                           lim_discontinuity, lim_ivt]),
    ("derivative_basics", [dv_power, dv_definition, dv_table_rules, dv_tangent_line, dv_transcendental,
                           dv_estimate]),
    ("derivative_composite", [ch_table, ch_power, ch_implicit, ch_inverse, ch_higher, ch_exp_log]),
    ("derivative_context", [ca_motion, ca_related_rates, ca_linearization, ca_lhopital, ca_rates_context]),
    ("derivative_analysis", [aa_extrema, aa_concavity, aa_mvt, aa_optimization, aa_sign_chart]),
    ("integration", [in_riemann, in_definite, in_ftc, in_properties, in_substitution, in_initial]),
    ("differential_equations", [de_slope, de_separable, de_verify, de_exponential, de_general]),
    ("integration_applications", [ia_average, ia_area, ia_volume, ia_motion, ia_accumulation]),
)
