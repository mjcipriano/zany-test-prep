"""AP Precalculus families: rates of change, polynomial and rational
functions, composition and inverses, trigonometric and polar functions.

``trig_functions`` is also used by the ACT plan, so its text families bring
four distractors (five-choice exams).
"""
from __future__ import annotations

import math

from .ap_core import Degenerate, F, coef, m, nz, num, pi, pick, poly, retrying, root, sg, sup, table, table_of, text
from .calc_bc import pp_convert
from .calc_gen import _ev
from .precalc_core import spread
from .util import bracket, count, factor, factors, joined, shifted, term


def _vals(xs, ys, cap="Selected values of f", fx="f(x)"):
    return table(cap, ["x"] + [m(x) for x in xs], [[fx] + [m(y) for y in ys]])


# --------------------------------------------------------------------------- #
# rates_of_change
# --------------------------------------------------------------------------- #
def rc_average(rng, d):
    """Average rate of change of a function on an interval."""
    a = rng.randint(-3, 3)
    b = a + rng.randint(2, 4)
    if d == "hard":
        k = nz(rng, 2, 12)
        a, b = rng.choice([(1, 3), (1, 4), (2, 4), (2, 6), (3, 6), (4, 6), (1, 6)])
        val = F(F(k, b) - F(k, a), b - a)
        return spread(rng, f"What is the average rate of change of f(x) = {k}/x on the interval [{a}, {b}]?", val,
                   [(-val, "f decreases on the interval, so the rate is negative."), (F(k, b) - F(k, a), "Divide by the length of the interval."),
                    (F(-k, a * a), f"That is the rate of change at the point x = {a}, not over the interval."), (F(F(k, a) + F(k, b), 2), "That is the average of two outputs, not a rate.")],
                   sub="average_rate", tags=["rate-of-change"],
                   why=f"(f({b}) − f({a}))/({b} − {a}) = ({m(F(k, b))} − {m(F(k, a))})/{b - a} = {m(val)}.")
    c = pick(rng, d, [[nz(rng, -3, 3), nz(rng, -5, 5), rng.randint(-6, 6)]],
             [[nz(rng, -2, 2), 0, nz(rng, -5, 5), rng.randint(-6, 6)]], None)
    val = F(_ev(c, b) - _ev(c, a), b - a)
    return spread(rng, f"What is the average rate of change of f(x) = {poly(c)} on the interval [{m(a)}, {m(b)}]?", val,
               [(_ev(c, b) - _ev(c, a), "Divide the change in f by the change in x."), (F(_ev(c, b) + _ev(c, a), 2), "That is the average of two outputs, not a rate."),
                (-val, "Subtract in the same order on top and bottom.") if val else (1, f"f({m(a)}) and f({m(b)}) are equal, so the change in f is 0."),
                (F(_ev(c, b), b) if b and F(_ev(c, b), b) != val else _ev(c, b), "Use the change in f and the change in x, not the values at one point."),
                (F(_ev(c, b) - _ev(c, a), b - a + 1), f"From {m(a)} to {m(b)} the input changes by {b - a}.")],
               sub="average_rate", tags=["rate-of-change"],
               why=f"(f({m(b)}) − f({m(a)}))/({m(b)} − {bracket(a)}) = ({m(_ev(c, b))} − {bracket(_ev(c, a))})/{b - a} = {m(val)}.")


def rc_function_type(rng, d):
    """Linear, quadratic or exponential from a table."""
    xs = list(range(0, 5))
    kind = pick(rng, d, ["linear", "quadratic"], ["linear", "quadratic", "exponential"], ["quadratic", "exponential"])
    if kind == "linear":
        # One slope and one intercept for the whole table. (Five pairs are still drawn,
        # so the questions that follow in the course keep their values.)
        slope, start = [(nz(rng, -4, 5), rng.randint(-6, 6)) for _ in xs][0]
        ys = [slope * x + start for x in xs]
        why = "The outputs change by a constant amount over equal input intervals."
    elif kind == "quadratic":
        a, b, c = nz(rng, -2, 3), nz(rng, -4, 4), rng.randint(-5, 5)
        ys = [a * x * x + b * x + c for x in xs]
        why = "The first differences are not constant, but the second differences are."
    else:
        a, r = rng.randint(1, 5), rng.choice([2, 3])
        ys = [a * r ** x for x in xs]
        why = f"Each output is {r} times the previous one: the outputs change proportionally."
    if d == "hard":
        ask = "second differences" if kind == "quadratic" else "ratios of successive outputs"
        val = ys[2] - 2 * ys[1] + ys[0] if kind == "quadratic" else ys[1] // ys[0]
        return spread(rng, f"The table gives values of f at equally spaced inputs. What is the constant value of "
                        f"the {ask} of f?", val,
                   [(ys[1] - ys[0], "That is the first of the first differences, which are not constant."), (F(val, 2) if kind == "quadratic" else val * val, "That is the coefficient of x². Each second difference is twice as large." if kind == "quadratic" else "That is the ratio of two outputs that are two steps apart."),
                    (-val if kind == "quadratic" else F(1, val), "Subtract the earlier difference from the later one." if kind == "quadratic" else "Divide each output by the one before it, not by the one after it."),
                    (ys[2] - ys[1], "That is the second of the first differences, which are not constant."), (ys[0], "That is the first output.")],
                   sub="function_types", tags=["rate-of-change", "table"], stim=_vals(xs, ys), why=why)
    names = {"linear": "Linear", "quadratic": "Quadratic", "exponential": "Exponential"}
    diffs = [q - p for p, q in zip(ys, ys[1:])]
    changes = ", ".join(m(v) for v in diffs[:-1]) + f" and {m(diffs[-1])}"
    notes = {"linear": f"The changes from one output to the next are {changes}. A linear function would have equal changes.",
             "quadratic": f"The changes from one output to the next are {changes}. " + ("They are all equal, so the function is linear." if kind == "linear" else
                          "For a quadratic function these would rise or fall by equal steps."),
             "exponential": "The quotients of successive outputs are not equal." if 0 not in ys[:-1] else "The outputs include 0. An exponential function a·bˣ is never 0."}
    return text(rng, "The table gives values of f at equally spaced inputs. Which type of function best models f?",
                names[kind],
                [(names[k], notes[k]) for k in names if k != kind]
                + [("Logarithmic", "The table has a value at x = 0, where a logarithm of x is not defined, and the changes do not shrink the way a logarithm's do."), ("Constant", "The outputs change.")],
                sub="function_types", tags=["rate-of-change", "table"], stim=_vals(xs, ys), why=why)


def rc_concavity(rng, d):
    """Rates of change of rates of change: concavity from a table."""
    xs = list(range(0, 5))
    up = rng.random() < 0.5
    inc = rng.random() < 0.5
    steps = sorted(rng.sample(range(1, 12), 4), reverse=not up)
    if not inc:
        steps = [-s for s in reversed(steps)] if up else [-s for s in reversed(steps)]
        steps = sorted(steps, reverse=not up)
    ys = [rng.randint(-5, 9)]
    for s in steps:
        ys.append(ys[-1] + s)
    stim = _vals(xs, ys)
    conc = "concave up" if up else "concave down"
    if d == "easy":
        return text(rng, "The table gives values of f at equally spaced inputs. On the interval shown, the "
                         "average rates of change of f over consecutive intervals are",
                    "increasing" if up else "decreasing",
                    [("decreasing" if up else "increasing", "Compute the differences between consecutive outputs and compare them."),
                     ("constant", "The differences between consecutive outputs are not equal."),
                     ("increasing at first and then decreasing" if up else "decreasing at first and then increasing", "Each difference is " + ("greater" if up else "less") + " than the one before it, to the end of the table.")],
                    sub="concavity", tags=["rate-of-change", "concavity"], stim=stim,
                    why=f"The consecutive differences are {', '.join(m(s) for s in steps)}, which are "
                        f"{'increasing' if up else 'decreasing'}.")
    return text(rng, "The table gives values of f at equally spaced inputs. Which describes the graph of f on "
                     "the interval shown?", f"{'Increasing' if inc else 'Decreasing'} and {conc}",
                [(f"{'Increasing' if inc else 'Decreasing'} and {'concave down' if up else 'concave up'}",
                  "Concavity follows whether the rates of change are increasing or decreasing."),
                 (f"{'Decreasing' if inc else 'Increasing'} and {conc}", "Check whether the outputs rise or fall."),
                 (f"{'Decreasing' if inc else 'Increasing'} and {'concave down' if up else 'concave up'}", "Check both the outputs and their differences."),
                 ("Linear", "The differences between consecutive outputs are not constant.")],
                sub="concavity", tags=["rate-of-change", "concavity"], stim=stim,
                why=f"The outputs {'rise' if inc else 'fall'}, and the consecutive differences "
                    f"({', '.join(m(s) for s in steps)}) are {'increasing' if up else 'decreasing'}, so the graph is {conc}.")


def rc_compare(rng, d):
    """Compare average rates of change across intervals of a table."""
    xs = [0]
    for _ in range(4):
        xs.append(xs[-1] + (rng.randint(1, 4) if d != "easy" else 2))
    ys = [rng.randint(-9, 20) for _ in xs]
    rates = [F(ys[i + 1] - ys[i], xs[i + 1] - xs[i]) for i in range(4)]
    while len(set(rates)) < 4:
        ys = [rng.randint(-9, 20) for _ in xs]
        rates = [F(ys[i + 1] - ys[i], xs[i + 1] - xs[i]) for i in range(4)]
    want = pick(rng, d, ["greatest"], ["greatest", "least"], ["least"])
    i = rates.index(max(rates) if want == "greatest" else min(rates))
    iv = [f"[{xs[j]}, {xs[j + 1]}]" for j in range(4)]
    return text(rng, f"Using the table, on which interval is the average rate of change of f {want}?", iv[i],
                [(iv[j], f"There the average rate of change is {m(rates[j])}.") for j in range(4) if j != i],
                sub="average_rate", tags=["rate-of-change", "table"], stim=_vals(xs, ys),
                why="Average rates: " + ", ".join(f"{iv[j]}: {m(rates[j])}" for j in range(4)) + f". The {want} is on {iv[i]}.")


# what is measured, its noun, its unit, the time step, starting values, change per step
_RATE_SETTINGS = [("The population of a town", "population", "people", "year", (1200, 9000), (-90, 240)),
                  ("The depth of water in a reservoir", "depth", "feet", "week", (60, 180), (-6, 5)),
                  ("The number of subscribers to a service", "number of subscribers", "subscribers", "month", (300, 900), (-30, 60)),
                  ("The mass of a culture", "mass", "milligrams", "hour", (100, 600), (4, 40))]


@retrying
def rc_context(rng, d):
    """Average rate of change with units, and what it predicts."""
    ctx, q, u, t, start, per = rng.choice(_RATE_SETTINGS)
    t0 = rng.randint(1, 4)
    dt = rng.randint(2, 6)
    y0, r = rng.randint(*start), nz(rng, *per)
    if abs(r) == 1:
        raise Degenerate
    y1 = y0 + r * dt
    if d == "easy":
        return spread(rng, f"{ctx} was {y0} {u} at the end of {t} {t0} and {y1} {u} at the end of {t} {t0 + dt}. What was the average rate "
                        f"of change, in {u} per {t}?", r,
                   [(y1 - y0, f"That is the whole change. Divide by the number of {t}s, {dt}."), (-r, "Subtract the earlier value from the later one."),
                    (F(y1, t0 + dt), "Use the change in the quantity, not the quantity itself."), (F(y1 - y0, t0 + dt), f"The interval is {dt} {t}s long, not {t0 + dt}.")],
                   sub="average_rate", tags=["rate-of-change", "context"], why=f"({y1} − {y0})/({t0 + dt} − {t0}) = {count(r, u)} per {t}.", fmt=lambda v: f"{float(v):.1f}".removesuffix(".0"))
    extra = rng.randint(1, 4)
    if d == "medium":
        val = y1 + r * extra
        return spread(rng, f"{ctx} was {y0} {u} at the end of {t} {t0} and {y1} {u} at the end of {t} {t0 + dt}. If the average rate of "
                        f"change over that interval continues, what is the predicted {q} at the end of {t} {t0 + dt + extra}?",
                   val, [(y1 + r, f"That is one {t} later. The prediction is for {extra} {t}s later.") if extra > 1 else (y1 + 2 * r, f"That is two {t}s later. The prediction is for one {t} later."),
                         (y1 + (y1 - y0), f"That adds the change for {dt} {t}s. Work out the change for one {t} first."),
                         (y0 + r * extra, f"Start from the later value, {y1}."), (y1 - r * extra, "Check whether the quantity rises or falls.")],
                   sub="average_rate", tags=["rate-of-change", "context"],
                   why=f"The rate is {count(r, u)} per {t}; {extra} more {t}{'s change' if extra > 1 else ' changes'} the {q} by {m(r * extra)}, giving {val}.")
    return text(rng, f"{ctx} is modeled by a function P of time in {t}s. On an interval, the average rate of "
                     f"change of P is {count(r, u)} per {t}. Which statement must be true?",
                f"Over the interval, the {q} changed by {count(r, u)} per {t} on average.",
                [(f"The {q} changed by exactly {count(r, u)} during every {t} of the interval.", "An average does not describe each part of the interval."),
                 (f"The {q} was {count(abs(r), u)} at the end of the interval.", "A rate of change is not a value of the quantity."),
                 (f"The {q} {'increased' if r < 0 else 'decreased'} over the interval as a whole.", f"The rate is {'negative' if r < 0 else 'positive'}, so the {q} {'fell' if r < 0 else 'rose'} over the interval as a whole."),
                 ("The graph of P is a line on the interval.", "Many curves share the same average rate of change.")],
                sub="average_rate", tags=["rate-of-change", "interpretation"],
                why="An average rate of change is the net change divided by the length of the interval; it says "
                    "nothing about the behavior inside the interval.")


# --------------------------------------------------------------------------- #
# rational_functions (and polynomial behavior)
# --------------------------------------------------------------------------- #
def rf_asymptote(rng, d):
    """Vertical asymptotes and holes."""
    a, b, c = rng.sample([v for v in range(-7, 8) if v], 3)
    while b == -a or b == -c:
        b = nz(rng, -7, 7)
    if d == "easy":
        return spread(rng, f"What is the vertical asymptote of the graph of f(x) = (x {sg(b)}) / (x {sg(-c)})? "
                        f"Give the value of x.", c,
                   [(-b, "That is the zero of the function."), (-c, f"The denominator is 0 when x {sg(-c)} = 0, which gives x = {m(c)}."), (1, "That is the horizontal asymptote, y = 1."), (b, f"The numerator is 0 at x = {m(-b)}, and that is a zero of the function."), (F(b, -c), "That is f(0).")],
                   sub="asymptotes_holes", tags=["rational", "asymptote"],
                   why=f"The denominator is zero at x = {m(c)} and the numerator is not, so x = {m(c)} is a vertical asymptote.")
    f = f"((x {sg(-a)})(x {sg(b)})) / ((x {sg(-a)})(x {sg(-c)}))"
    if d == "medium":
        return spread(rng, f"The graph of f(x) = {f} has a hole. What is the x-coordinate of the hole?", a,
                   [(c, "There only the denominator is zero: a vertical asymptote."), (-b, "That is a zero of the function."), (-a, f"The common factor is 0 when x {sg(-a)} = 0, which gives x = {m(a)}."), (b, "The hole comes from the factor that is on top and on the bottom."), (-c, "The hole comes from the factor that is on top and on the bottom."), (0, "At x = 0 f has a value: neither factor of the denominator is 0 there.")],
                   sub="asymptotes_holes", tags=["rational", "hole"],
                   why=f"The factor (x {sg(-a)}) appears on top and bottom with the same multiplicity, so the graph has a hole at x = {m(a)}.")
    val = F(a + b, a - c)
    return spread(rng, f"The graph of f(x) = {f} has a hole. What is the y-coordinate of the hole?", val,
               [(0, f"The hole is not a zero. Cancel the common factor and put x = {m(a)} into what is left."), (a, "That is the hole's x-coordinate."),
                (F(a - c, a + b) if a + b else 1, "Keep the numerator's factor on top."), (F(b, -c), "That is f(0)."), (1, "That is the horizontal asymptote, y = 1."), (-val, f"At x = {m(a)} the numerator is {m(a + b)} and the denominator is {m(a - c)}.")],
               sub="asymptotes_holes", tags=["rational", "hole"],
               why=f"After canceling, f(x) = (x {sg(b)})/(x {sg(-c)}); at x = {m(a)} that is {m(val)}.")


@retrying
def rf_end_behavior(rng, d):
    """End behavior of rational and polynomial functions."""
    p, q = nz(rng, -6, 6), nz(rng, 2, 7)
    if d == "easy":
        n = rng.choice([2, 3, 4, 5])
        lead = nz(rng, -5, 5)
        fx = joined(coef(lead, 'x' + sup(n)), term(nz(rng, -9, 9), 'x'), rng.randint(1, 9))
        left = ("∞" if lead > 0 else "−∞") if n % 2 == 0 else ("−∞" if lead > 0 else "∞")
        right = "∞" if lead > 0 else "−∞"
        say = lambda l, r: f"f(x) → {l} as x → −∞ and f(x) → {r} as x → ∞"
        even = n % 2 == 0
        note = lambda l, r: (f"The degree is {'even, so both ends go the same way' if even else 'odd, so the two ends go opposite ways'}." if (l == r) != even else
                             f"The leading coefficient is {'positive, so the right end goes up' if lead > 0 else 'negative, so the right end goes down'}.")
        return text(rng, f"Which describes the end behavior of f(x) = {fx}?", say(left, right),
                    [(say(l, r), note(l, r)) for l in ("∞", "−∞") for r in ("∞", "−∞") if (l, r) != (left, right)],
                    sub="end_behavior", tags=["polynomial", "end-behavior"],
                    why=f"The leading term {coef(lead, 'x' + sup(n))} dominates: degree {n} is {'even' if n % 2 == 0 else 'odd'} and "
                        f"the leading coefficient is {'positive' if lead > 0 else 'negative'}.")
    if d == "medium":
        val, b1, b2 = F(p, q), nz(rng, -9, 9), nz(rng, -9, 9)
        if p * b2 == q * b1:                    # top and bottom proportional: a constant function with a hole
            raise Degenerate
        return spread(rng, f"What is the horizontal asymptote of f(x) = ({poly([p, b1])}) / "
                        f"({poly([q, b2])})? Give the value of y.", val,
                   [(0, "The degrees are equal, so the asymptote is the ratio of leading coefficients."), (F(q, p), "Put the numerator's leading coefficient on top."),
                    (1, "The leading coefficients are not equal."), (F(b1, b2), "That is f(0). The asymptote is about x of large size."), (-val, "Check the sign of the quotient."), (p, "Divide by the leading coefficient of the denominator.")],
                   sub="end_behavior", tags=["rational", "asymptote"],
                   why=f"Numerator and denominator have the same degree, so the asymptote is the quotient of the leading coefficients: y = {m(val)}.")
    kind = rng.choice(["zero", "slant"])
    if kind == "zero":
        fx, ans = f"({poly([p, 1])}) / ({poly([q, 0, 1])})", "The line y = 0 is a horizontal asymptote, and there is no slant asymptote."
        why = "The denominator has the higher degree, so the outputs approach 0."
    else:
        if p == -q * q:                         # (2x + 1) divides 1 − 4x²: a line with a hole, and no asymptote
            raise Degenerate
        fx, ans = f"({poly([p, 0, 1])}) / ({poly([q, 1])})", "The graph has a slant asymptote, and there is no horizontal asymptote."
        why = "The numerator's degree is exactly one more than the denominator's, so the quotient behaves like a line."
    opts = [("The line y = 0 is a horizontal asymptote, and there is no slant asymptote.", "That needs a denominator of higher degree. Here the numerator has the higher degree."),
            ("The graph has a slant asymptote, and there is no horizontal asymptote.", "That needs a numerator whose degree is one more than the denominator's. Here it is one less."),
            (f"The line y = {m(F(p, q))} is a horizontal asymptote, and there is no slant asymptote.", f"The quotient of the leading coefficients is the asymptote only when the degrees are equal. Here they are {1 if kind == 'zero' else 2} and {2 if kind == 'zero' else 1}."),
            ("The graph has neither a horizontal nor a slant asymptote.", f"For x of large size the leading terms decide. Their quotient is {'a number over x, which approaches 0' if kind == 'zero' else 'a number times x, so the graph comes close to a line'}."),]
    return text(rng, f"Which describes the end behavior of f(x) = {fx}?", ans,
                [o for o in opts if o[0] != ans],
                sub="end_behavior", tags=["rational", "end-behavior"], why=why)


def rf_zeros(rng, d):
    """Zeros, multiplicity and degree."""
    a, b, c = rng.sample([v for v in range(-6, 7) if v], 3)
    if d == "easy":
        return text(rng, f"What are the zeros of f(x) = (x {sg(-a)})(x {sg(-b)}) / (x {sg(-c)})?",
                    f"x = {m(min(a, b))} and x = {m(max(a, b))}",
                    [(f"x = {m(c)}", "That is where f is undefined."), (f"x = {m(min(-a, -b))} and x = {m(max(-a, -b))}", "Solve each factor of the numerator for x."),
                     (f"x = {m(a)}, x = {m(b)} and x = {m(c)}", "A zero of the denominator is not a zero of the function."),
                     (f"x = {m(a)} only", "Each factor of the numerator gives a zero.")],
                    sub="zeros", tags=["rational", "zeros"],
                    why="A rational function is zero where its numerator is zero and its denominator is not.")
    j, k = rng.choice([(1, 2), (2, 1), (2, 3), (3, 2), (1, 3)])
    fx = f"(x {sg(-a)}){sup(j) if j > 1 else ''}(x {sg(-b)}){sup(k) if k > 1 else ''}"
    if d == "medium":
        touch = a if j % 2 == 0 else b if k % 2 == 0 else None
        if touch is None:
            j, k = 2, 3
            fx = f"(x {sg(-a)})²(x {sg(-b)})³"
            touch = a
        other = b if touch == a else a
        return spread(rng, f"At which zero does the graph of p(x) = {fx} touch the x-axis without crossing it?", touch,
                   [(other, "There the multiplicity is odd, so the graph crosses."), (-touch, "Solve the factor for x."), (0, "0 is not a zero of p.")],
                   sub="zeros", tags=["polynomial", "multiplicity"],
                   why=f"The factor (x {sg(-touch)}) has even multiplicity, so the graph touches and turns at x = {m(touch)}.")
    n = rng.randint(1, 3)
    return spread(rng, f"A polynomial p has real zeros at x = {m(a)} (multiplicity {j}) and x = {m(b)} (multiplicity "
                    f"{k}), and {n} pair{'s' if n > 1 else ''} of non-real complex zeros. What is the degree of p?",
               j + k + 2 * n,
               [(j + k + n, "Each pair of complex zeros counts as two."), (j + k, "Include the non-real zeros."), (2 + 2 * n, "Count each zero with its multiplicity."), (j * k + 2 * n, "The multiplicities are added, not multiplied."), (j + k + 4 * n, "Each pair is two zeros, not four."), (j + k + 2 * n + 1, "Every zero has been counted already.")],
               sub="zeros", tags=["polynomial", "degree"],
               why=f"Counting multiplicity: {j} + {k} + {2 * n} = {j + k + 2 * n}.")


def rf_inequality(rng, d):
    """Polynomial and rational inequalities."""
    a, b = sorted(rng.sample(range(-6, 7), 2))
    if d == "easy":
        gt = rng.random() < 0.5
        ans = f"x < {m(a)} or x > {m(b)}" if gt else f"{m(a)} < x < {m(b)}"
        return text(rng, f"What is the solution of {factors(-a, -b)} {'>' if gt else '<'} 0?", ans,
                    [(f"{m(a)} < x < {m(b)}" if gt else f"x < {m(a)} or x > {m(b)}", "Test a value between the zeros to find the sign there."),
                     *([(f"x < {m(-b)} or x > {m(-a)}" if gt else f"{m(-b)} < x < {m(-a)}", f"The factor {factor(-a if a else -b)} is 0 at x = {m(a if a else b)}, not at x = {m(-a if a else -b)}.")] if a + b else []),
                     (f"x > {m(b)}", "The product is also positive when both factors are negative." if gt else "Both factors are positive there."),
                     (f"x < {m(a)}", "Check the sign of the product on each interval."), (f"x > {m(a)}", "The sign changes at each zero.")],
                    sub="inequalities", tags=["polynomial", "inequality"],
                    why=f"The product changes sign at x = {m(a)} and x = {m(b)}; it is negative between them and positive outside.")
    if d == "medium":
        ans = f"{m(a)} ≤ x < {m(b)}"
        return text(rng, f"What is the solution of {factor(-a)} / {factor(-b)} ≤ 0?", ans,
                    [(f"{m(a)} ≤ x ≤ {m(b)}", "The quotient is undefined where the denominator is zero."),
                     (f"{m(a)} < x < {m(b)}", "The quotient equals 0 at the numerator's zero, which satisfies ≤."),
                     (f"x ≤ {m(a)} or x > {m(b)}", "There the quotient is positive."), (f"x < {m(b)}", "Left of both critical values the quotient is positive.")],
                    sub="inequalities", tags=["rational", "inequality"],
                    why=f"The quotient is negative between {m(a)} and {m(b)}, zero at x = {m(a)}, and undefined at x = {m(b)}.")
    c = rng.choice([v for v in range(-7, 8) if v not in (a, b)])
    pts = sorted([a, b, c])
    ans = f"{m(pts[0])} < x < {m(pts[1])} or x > {m(pts[2])}"
    return text(rng, f"For which values of x is p(x) = {factors(*(-v for v in pts))} positive?", ans,
                [(f"x < {m(pts[0])} or {m(pts[1])} < x < {m(pts[2])}", "There an odd number of factors are negative."),
                 (f"x > {m(pts[2])} only", "The product is also positive where exactly two factors are negative."),
                 (f"x < {m(pts[0])} or x > {m(pts[2])}", "Left of every zero, all three factors are negative."),
                 (f"{m(pts[0])} < x < {m(pts[2])}", "The sign changes at the middle zero.")],
                sub="inequalities", tags=["polynomial", "inequality"],
                why="A cubic with positive leading coefficient is negative left of its smallest zero and alternates sign at each simple zero.")


def rf_domain_intercept(rng, d):
    """y-intercepts, domains and function values of rational functions."""
    a, b, c = rng.sample([v for v in range(-6, 7) if v], 3)
    k = nz(rng, 1, 5)
    if d == "easy":
        val = F(k * -a, -c)
        return spread(rng, f"What is the y-intercept of the graph of f(x) = {k}(x {sg(-a)}) / (x {sg(-c)})?".replace("1(", "("), val,
                   [(-val, "Check the signs at x = 0."), (F(a, c) if k > 1 else F(c, a), f"The factor {k} is missing." if k > 1 else "That is the quotient turned over."), (F(k * c, a), "That is the quotient turned over: the numerator goes on top."), (a, "That is the x-intercept."), (c, "That is the vertical asymptote."), (k, "That is the horizontal asymptote.")],
                   sub="graph_features", tags=["rational"], why=f"f(0) = {k}({m(-a)})/{bracket(-c)} = {m(val)}.")
    if d == "medium":
        return text(rng, f"What is the domain of f(x) = (x {sg(-a)}) / ((x {sg(-b)})(x {sg(-c)}))?",
                    f"All real numbers except x = {m(min(b, c))} and x = {m(max(b, c))}",
                    [(f"All real numbers except x = {m(a)}", "A zero of the numerator is in the domain."),
                     (f"All real numbers except x = {m(min(-b, -c))} and x = {m(max(-b, -c))}", "Solve each factor of the denominator for x."),
                     ("All real numbers", "Division by zero is undefined."),
                     (f"All real numbers except x = {m(b)}", "Each factor of the denominator excludes a value.")],
                    sub="graph_features", tags=["rational", "domain"],
                    why="A rational function is undefined exactly where its denominator is zero.")
    h, v = nz(rng, -6, 6), nz(rng, -6, 6)
    return text(rng, f"The graph of g is the graph of f(x) = 1/x translated so that its asymptotes are x = {m(h)} "
                     f"and y = {m(v)}. Which is an equation for g?", f"g(x) = 1/(x {sg(-h)}) {sg(v)}",
                [(f"g(x) = 1/(x {sg(h)}) {sg(v)}", "A shift right by h replaces x with x − h."),
                 (f"g(x) = 1/(x {sg(-v)}) {sg(h)}", "The vertical asymptote comes from the denominator."),
                 (f"g(x) = 1/(x {sg(-h)}) {sg(-v)}", "A shift up by k adds k outside the function."),
                 (f"g(x) = {m(v)}/(x {sg(-h)})", "A vertical stretch does not move the horizontal asymptote.")],
                sub="graph_features", tags=["rational", "transformations"],
                why=f"Replacing x with x {sg(-h)} moves the vertical asymptote to x = {m(h)}; adding {m(v)} moves the horizontal asymptote to y = {m(v)}.")


# --------------------------------------------------------------------------- #
# function_composition_inverses
# --------------------------------------------------------------------------- #
def fc_compose(rng, d):
    """Compositions from formulas and tables."""
    a = rng.randint(-3, 4)
    f, g = [nz(rng, -3, 4), rng.randint(-5, 5)], [nz(rng, -2, 3), 0, rng.randint(-4, 4)]
    if d == "easy":
        val = _ev(f, _ev(g, a))
        return spread(rng, f"If f(x) = {poly(f)} and g(x) = {poly(g)}, what is f(g({m(a)}))?", val,
                   [(_ev(g, _ev(f, a)), f"That is g(f({m(a)})); work from the inside out."), (_ev(f, a) * _ev(g, a), f"That is f({m(a)}) times g({m(a)}). Composition is not multiplication."),
                    (_ev(f, a) + _ev(g, a), f"That is f({m(a)}) plus g({m(a)}). Put g's output into f."), (_ev(f, a), f"That is f({m(a)}). The input of f is g({m(a)})."), (_ev(g, a), f"That is g({m(a)}). Now put it into f.")],
                   sub="composition", tags=["composition"],
                   why=f"g({m(a)}) = {m(_ev(g, a))}, and f({m(_ev(g, a))}) = {m(val)}.")
    if d == "medium":
        xs = [1, 2, 3, 4]
        fv, gv = rng.sample(xs, 4), rng.sample(xs, 4)
        x = rng.choice(xs)
        val = fv[gv[x - 1] - 1]
        stim = table("Values of f and g", ["x", "f(x)", "g(x)"], [[i, fv[i - 1], gv[i - 1]] for i in xs])
        return spread(rng, f"Using the table, what is f(g({x}))?", val,
                   [(v, f"That is g({x}). Now find f({v})." if v == gv[x - 1] else f"That is f({x}). The inside function, g, comes first." if v == fv[x - 1] else
                     f"That is g(f({x})). The inside function here is g." if v == gv[fv[x - 1] - 1] else f"That is f({fv.index(v) + 1}), but g({x}) = {gv[x - 1]}.") for v in xs if v != val],
                   sub="composition", tags=["composition", "table"], stim=stim,
                   why=f"g({x}) = {gv[x - 1]} and f({gv[x - 1]}) = {val}.")
    p, q, r = nz(rng, 2, 4), nz(rng, -5, 5), nz(rng, -4, 4)
    return text(rng, f"If f(x) = x² {sg(r)} and g(x) = {poly([p, q])}, which expression is f(g(x))?",
                poly([p * p, 2 * p * q, q * q + r]),
                [(poly([p * p, p * q, q * q + r]), f"The middle term is twice the product of {coef(p, 'x')} and {m(q)}.") if rng.random() < 0.7 else (poly([p * p, -2 * p * q, q * q + r]), "Check the sign of the middle term."), (poly([p, 0, p * r + q]), "That is g(f(x))."), (poly([p * p, 0, q * q + r]), "Squaring a binomial produces a middle term."),
                 (poly([p, q, r]), "Square the whole expression for g."), (poly([p * p, 2 * p * q, q * q]), "Add the constant after squaring.")],
                sub="composition", tags=["composition"],
                why=f"f(g(x)) = ({poly([p, q])})² {sg(r)} = {poly([p * p, 2 * p * q, q * q + r])}.")


@retrying
def fc_inverse(rng, d):
    """Inverses of linear and rational functions."""
    a, b = nz(rng, 2, 6), nz(rng, -7, 7)
    if d == "easy":
        return text(rng, f"If f(x) = {poly([a, b])}, which is f⁻¹(x)?", f"(x {sg(-b)})/{a}",
                    [(f"(x {sg(b)})/{a}", f"To undo {sg(b)}, {'subtract' if b > 0 else 'add'} {abs(b)}."), (f"x/{a} {sg(-b)}", f"{'Subtract' if b > 0 else 'Add'} {abs(b)} before you divide."),
                     (f"{a}x {sg(-b)}", "Divide by the coefficient to undo the multiplication."), (f"1/({poly([a, b])})", "An inverse function is not a reciprocal.")],
                    sub="inverses", tags=["inverse"],
                    why=f"Solve y = {poly([a, b])} for x: x = (y {sg(-b)})/{a}.")
    if d == "medium":
        c = [1, 0, 0, b]
        x = rng.randint(-2, 3)
        out = _ev(c, x)
        return spread(rng, f"If f(x) = x³ {sg(b)}, what is f⁻¹({m(out)})?", x,
                   [(_ev(c, out), f"That is f({m(out)}). f⁻¹ asks which input gives the output {m(out)}.") if abs(out) < 6 else (F(out - b, 3), "That divides by 3. Undo a cube with a cube root."),
                    (out - b, f"That is x³. Take its cube root.") if x not in (0, 1) else (out + b, f"To undo {sg(b)}, {'subtract' if b > 0 else 'add'} {abs(b)}. Then take the cube root."),
                    (-x, "Check the sign of the cube root.") if x else (1, f"f(1) = {m(1 + b)}, not {m(out)}."), (out, "That is the output of f, which is the input of f⁻¹."), (x + 1, f"f({m(x + 1)}) = {m(_ev(c, x + 1))}, not {m(out)}."), (x - 1, f"f({m(x - 1)}) = {m(_ev(c, x - 1))}, not {m(out)}.")],
                   sub="inverses", tags=["inverse"],
                   why=f"Solve x³ {sg(b)} = {m(out)}: x³ = {m(out - b)}, so x = {m(x)}.")
    c = nz(rng, -5, 5)
    if b == a * c:                              # f(x) = a(x + c)/(x + c) is constant and has no inverse
        raise Degenerate
    return text(rng, f"If f(x) = ({poly([a, b])}) / (x {sg(c)}), which is f⁻¹(x)?",
                f"({coef(-c, 'x')} {sg(b)}) / (x {sg(-a)})",
                [(f"(x {sg(c)}) / ({poly([a, b])})", "That is the reciprocal, not the inverse."),
                 (f"({coef(c, 'x')} {sg(b)}) / (x {sg(-a)})", "Check the sign when collecting the x terms."),
                 (f"({coef(-c, 'x')} {sg(b)}) / (x {sg(a)})", "Solving y(x + c) = ax + b gives x(y − a) on one side."),
                 (f"({poly([a, -b])}) / (x {sg(-c)})", "Swap the variables and solve; do not just change signs.")],
                sub="inverses", tags=["inverse", "rational"],
                why=f"From y(x {sg(c)}) = {poly([a, b])}: x(y − {a}) = {joined(coef(-c, 'y'), m(b))}, so x = ({coef(-c, 'y')} {sg(b)})/(y {sg(-a)}).")


def fc_exp_log(rng, d):
    """Exponential and logarithmic functions as inverses."""
    b = rng.choice([2, 3, 5, 10])
    h, k = nz(rng, -5, 5), nz(rng, -5, 5)
    lg = f"log{str(b).translate(str.maketrans('0123456789', '₀₁₂₃₄₅₆₇₈₉'))}"
    if d == "easy":
        n = rng.randint(1, 4)
        return spread(rng, f"If f(x) = {b}ˣ, what is f⁻¹({b ** n})?", n,
                   [(b ** n, "f⁻¹ returns the exponent, not the power."), (b, "That is the base."), (n + 1, f"{b}{sup(n + 1)} = {b ** (n + 1)}. Count the factors of the base."), (b ** (n - 1) if n > 1 else 0, f"That is {b ** n} ÷ {b}. f⁻¹ asks for an exponent." if n > 1 else f"{b}{sup(0)} = 1, not {b}."), (b * n, f"{b}·{n} is {b * n}. The {b} is raised to a power, not multiplied."), (F(1, b ** n), "f⁻¹ is the inverse function, not the reciprocal."), (n + 2, f"{b}{sup(n + 2)} = {b ** (n + 2):,}. Count the factors of the base.")],
                   sub="exponential_log_inverses", tags=["inverse", "logarithm"],
                   why=f"f⁻¹(x) = {lg}(x), and {b}{sup(n)} = {b ** n}, so the value is {n}.")
    if d == "medium":
        return text(rng, f"If f(x) = {b}^(x {sg(-h)}) {sg(k)}, which is f⁻¹(x)?", f"{lg}(x {sg(-k)}) {sg(h)}",
                    [(f"{lg}(x {sg(k)}) {sg(-h)}", f"To undo {sg(k)} on the outputs, use {sg(-k)} on the new inputs. Both signs are the wrong way around."), (f"{lg}(x {sg(-h)}) {sg(k)}", "In the inverse the two shifts trade places: the one inside comes out, and the one outside goes in."),
                     (shifted(h - k, f"{lg}(x)"), f"The {sg(-k)} belongs inside the logarithm, with x."), (f"{b}^(x {sg(-k)}) {sg(h)}", "The inverse of an exponential is a logarithm.")],
                    sub="exponential_log_inverses", tags=["inverse", "logarithm"],
                    why=f"Solve y = {b}^(x {sg(-h)}) {sg(k)}: y {sg(-k)} = {b}^(x {sg(-h)}), so x = {lg}(y {sg(-k)}) {sg(h)}.")
    return text(rng, f"The function f(x) = {lg}(x {sg(-h)}) {sg(k)} has a vertical asymptote at x = {m(h)}. "
                     f"Which must be true of its inverse?",
                f"Its graph has a horizontal asymptote at y = {m(h)}.",
                [(f"Its graph has a vertical asymptote at x = {m(h)}.", "That is the asymptote of f. The inverse swaps x and y."),
                 (f"Its graph has a horizontal asymptote at y = {m(k)}.", f"The {m(k)} shifts the graph of f up or down. The asymptote comes from x = {m(h)}."),
                 ("Its graph has no asymptotes, because it is defined for all x.", "The inverse is an exponential function, which has a horizontal asymptote."),
                 (f"Its domain is x > {m(h)}.", "That is the domain of f; it becomes the range of the inverse.")],
                sub="exponential_log_inverses", tags=["inverse", "asymptote"],
                why=f"Reflecting across y = x swaps coordinates, so the vertical asymptote x = {m(h)} becomes the horizontal asymptote y = {m(h)}.")


def fc_transform(rng, d):
    """Transformations of functions."""
    p, q = nz(rng, -5, 6), nz(rng, -6, 6)
    h, k, a = nz(rng, -4, 4), nz(rng, -5, 5), rng.choice([2, 3, -1, -2])
    across = f"x {sg(-h)} inside f shifts the graph {abs(h)} {'right' if h > 0 else 'left'}."
    upward = f"{sg(k)} outside f shifts the graph {abs(k)} {'up' if k > 0 else 'down'}."
    if d == "easy":
        return text(rng, f"The point ({m(p)}, {m(q)}) is on the graph of f. Which point must be on the graph of "
                         f"g(x) = f(x {sg(-h)}) {sg(k)}?", f"({m(p + h)}, {m(q + k)})",
                    [(f"({m(p - h)}, {m(q + k)})", across), (f"({m(p + h)}, {m(q - k)})", upward),
                     (f"({m(p + k)}, {m(q + h)})", "The inside change moves x; the outside change moves y."), (f"({m(p - h)}, {m(q - k)})", "Check the direction of each shift.")],
                    sub="transformations", tags=["transformations"],
                    why=f"The graph shifts {abs(h)} {'right' if h > 0 else 'left'} and {abs(k)} {'up' if k > 0 else 'down'}.")
    if d == "medium":
        return text(rng, f"The point ({m(p)}, {m(q)}) is on the graph of f. Which point must be on the graph of "
                         f"g(x) = {coef(a, 'f(x)')} {sg(k)}?", f"({m(p)}, {m(a * q + k)})",
                    [(f"({m(a * p)}, {m(q + k)})", "A multiplier outside the function scales the outputs."), (f"({m(p)}, {m(a * (q + k))})", "Multiply first, then add."),
                     (f"({m(p + k)}, {m(a * q)})", "Adding outside changes the y-coordinate."), (f"({m(p)}, {m(q + a + k)})", "The outside factor multiplies the output.")],
                    sub="transformations", tags=["transformations"],
                    why=f"The x-coordinate is unchanged; the output becomes {m(a)}({m(q)}) {sg(k)} = {m(a * q + k)}.")
    b = rng.choice([2, 3, 4])
    p = p * b
    return text(rng, f"The point ({m(p)}, {m(q)}) is on the graph of f. Which point must be on the graph of "
                     f"g(x) = f({b}x) {sg(k)}?", f"({m(p // b)}, {m(q + k)})",
                [(f"({m(p * b)}, {m(q + k)})", f"{b}x must equal {m(p)}, so divide {m(p)} by {b}. The graph gets narrower, not wider."),
                 (f"({m(p)}, {m(b * q + k)})", "The factor is inside the function, so it affects x."),
                 (f"({m(p // b)}, {m(q - k)})", upward), (f"({m(p * b)}, {m(q - k)})", "Check both transformations.")],
                sub="transformations", tags=["transformations", "dilation"],
                why=f"g({m(p // b)}) = f({b}({m(p // b)})) {sg(k)} = f({m(p)}) {sg(k)} = {m(q + k)}.")


@retrying
def fc_inverse_table(rng, d):
    """Inverse values and invertibility from a table."""
    xs = sorted(rng.sample(range(-4, 9), 5))
    ys = rng.sample(range(-6, 12), 5)
    i = rng.randrange(5)
    stim = _vals(xs, ys)
    if d == "easy":
        return spread(rng, f"The table gives values of an invertible function f. What is f⁻¹({m(ys[i])})?", xs[i],
                   [(ys[i], "f⁻¹ returns the input whose output is the given value."), *([(ys[xs.index(ys[i])], f"That is f({m(ys[i])}). f⁻¹ asks which input gives {m(ys[i])}.")] if ys[i] in xs else []),
                    *[(xs[k], f"f({m(xs[k])}) = {m(ys[k])}, not {m(ys[i])}.") for k in rng.sample(range(5), 5) if k != i]],
                   sub="inverses", tags=["inverse", "table"], stim=stim, why=f"f({m(xs[i])}) = {m(ys[i])}, so f⁻¹({m(ys[i])}) = {m(xs[i])}.")
    if d == "medium":
        # f sends xs[j] to xs[i] and xs[i] to another value, so undoing f twice leads from that value back to xs[j]
        j = rng.choice([k for k in range(5) if k != i])
        ys2 = list(ys)
        ys2[j] = xs[i]
        if len(set(ys2)) < 5 or ys2[i] in (xs[i], xs[j]):
            raise Degenerate
        return spread(rng, f"The table gives values of an invertible function f. What is f⁻¹(f⁻¹({m(ys2[i])}))?", xs[j],
                   [(xs[i], f"That is f⁻¹({m(ys2[i])}). Apply the inverse a second time."), (ys2[i], "f⁻¹ undoes f. Undoing it twice does not lead back to the start."), (ys2[j], f"That is f({m(xs[j])}). Read the table from output to input.")]
                   + [(xs[k], f"f({m(xs[k])}) = {m(ys2[k])}, not {m(xs[i])}.") for k in rng.sample(range(5), 5) if k not in (i, j)],
                   sub="inverses", tags=["inverse", "table"], stim=_vals(xs, ys2),
                   why=f"f({m(xs[i])}) = {m(ys2[i])}, so f⁻¹({m(ys2[i])}) = {m(xs[i])}. f({m(xs[j])}) = {m(xs[i])}, so f⁻¹({m(xs[i])}) = {m(xs[j])}.")
    ys3 = list(ys)
    j = (i + 2) % 5
    rep = rng.random() < 0.5
    if rep:
        ys3[j] = ys3[i]
    ans = "No, because two different inputs have the same output." if rep else "Yes, because each output comes from exactly one input."
    return text(rng, "The table gives all the values of a function f on its domain. Is f invertible?", ans,
                [("Yes, because each input has exactly one output.", "That makes f a function; invertibility needs distinct outputs."),
                 ("No, because the outputs are not in increasing order.", "A function need not be increasing to be invertible."),
                 ("No, because two different inputs have the same output." if not rep else "Yes, because each output comes from exactly one input.", "Check whether any output repeats."),
                 ("No, because some outputs are negative.", "The sign of the outputs is irrelevant.")],
                sub="inverses", tags=["inverse", "one-to-one"], stim=_vals(xs, ys3),
                why="A function is invertible exactly when no output is repeated (it is one-to-one).")


# --------------------------------------------------------------------------- #
# trig_functions
# --------------------------------------------------------------------------- #
_UNIT = {"π/6": ("1/2", "√3/2", "√3/3"), "π/4": ("√2/2", "√2/2", "1"), "π/3": ("√3/2", "1/2", "√3"),
         "2π/3": ("√3/2", "−1/2", "−√3"), "3π/4": ("√2/2", "−√2/2", "−1"), "5π/6": ("1/2", "−√3/2", "−√3/3"),
         "7π/6": ("−1/2", "−√3/2", "√3/3"), "5π/4": ("−√2/2", "−√2/2", "1"), "4π/3": ("−√3/2", "−1/2", "√3"),
         "5π/3": ("−√3/2", "1/2", "−√3"), "7π/4": ("−√2/2", "√2/2", "−1"), "11π/6": ("−1/2", "√3/2", "−√3/3")}


def tf_unit_circle(rng, d):
    """Exact values on the unit circle."""
    angles = list(_UNIT)[:3] if d == "easy" else list(_UNIT)[3:6] if d == "medium" else list(_UNIT)[6:]
    th = rng.choice(angles)
    i = rng.choice([0, 1] if d == "easy" else [0, 1, 2])
    fn = ["sin", "cos", "tan"][i]
    right = _UNIT[th][i]
    pool = ["1/2", "√3/2", "√2/2", "−1/2", "−√3/2", "−√2/2", "√3", "−√3", "1", "−1", "√3/3", "−√3/3"]
    neg = right[1:] if right.startswith("−") else "−" + right
    wrong = [(neg, "Check the sign of the function in that quadrant.")]
    wrong += [(_UNIT[th][j], f"That is {['sin', 'cos', 'tan'][j]} of the angle.") for j in range(3) if j != i]
    wrong += [(o, "Use the reference angle's exact value.") for o in rng.sample(pool, 6)]
    return text(rng, f"What is the exact value of {fn}({th})?", right, wrong, sub="unit_circle", tags=["trig", "unit-circle"],
                why=(f"On the unit circle the angle {th} gives sin = {_UNIT[th][0]}, cos = {_UNIT[th][1]}, "
                     f"tan = {_UNIT[th][2]}, so {fn}({th}) = {right}."))


def tf_sinusoid(rng, d):
    """Amplitude, period and midline of a sinusoidal function."""
    a = rng.randint(2, 9)
    dd, k = rng.choice([v for v in range(-8, 10) if abs(v) not in (0, a, 2 * a)]), rng.randint(2, 9)      # or two of the wrong answers would be one number
    fn = rng.choice(["sin", "cos"])
    fx = f"{a}{fn}(πx/{k}) {sg(dd)}"
    if d == "easy":
        what, val, why = rng.choice([("amplitude", a, f"The amplitude is the coefficient {a}."),
                                     ("maximum value", a + dd, f"The midline is y = {m(dd)} and the amplitude is {a}: {m(dd)} + {a}."),
                                     ("minimum value", dd - a, f"The midline is y = {m(dd)} and the amplitude is {a}: {m(dd)} − {a}.")])
        return num(rng, f"What is the {what} of f(x) = {fx}?", val,
                   [(v, n) for v, n in ((a, "That is the amplitude."), (a + dd, "That is the maximum value, midline plus amplitude."), (dd - a, "That is the minimum value, midline minus amplitude."),
                                        (dd, "That is the height of the midline."), (2 * a, "That is the distance from the minimum to the maximum.")) if v != val],
                   sub="sinusoidal", tags=["trig", "sinusoid"], why=why)
    if d == "medium":
        return num(rng, f"What is the period of f(x) = {fx}?", 2 * k,
                   [(k, "The period is 2π divided by the coefficient of x."), (F(k, 2), f"Divide 2π by π/{k}. That divides {k} by 2."), *([(a, "That is the amplitude.")] if a not in (k, 2 * k, 4 * k) else []), (F(2, k), "That is upside down."), (4 * k, "That is two full cycles.")],
                   sub="sinusoidal", tags=["trig", "period"], why=f"Period = 2π ÷ (π/{k}) = {2 * k}.")
    b = rng.randint(2, 6)
    return text(rng, f"What is the period of f(x) = {a}tan({b}x) {sg(dd)}?", f"π/{b}",
                [(pi(F(2, b)), "Tangent repeats every π, not every 2π."), (f"{b}π", "Divide by the coefficient of x. Do not multiply."), ("π", "That is the period of tan x. The coefficient of x changes it."),
                 (pi(F(1, 2 * b)), "That is the distance from the middle of a branch to the next asymptote: half a period.")],
                sub="sinusoidal", tags=["trig", "period", "tangent"], why=f"The tangent function has period π, so the period is π/{b}.")


def tf_model(rng, d):
    """Sinusoidal models in context."""
    # what varies, its unit, the unit of time, least values, amplitudes and periods that fit the setting
    ctx, u, clock, lows, amps, pers = rng.choice([("The height of a seat on a Ferris wheel", "meters", "minutes", (1, 4), (8, 30), (4, 6, 8, 10, 12)),
                                                  ("The depth of water at a dock", "feet", "hours", (3, 12), (2, 8), (12,)),
                                                  ("The temperature in a greenhouse", "degrees Celsius", "hours", (8, 18), (3, 9), (24,))])
    lo, amp, per = rng.randint(*lows), rng.randint(*amps), rng.choice(pers)
    hi, mid = lo + 2 * amp, lo + amp
    base = f"{ctx} varies sinusoidally between a minimum of {count(lo, u)} and a maximum of {hi} {u}"
    if d == "easy":
        what, val = rng.choice([("amplitude", amp), ("midline value", mid)])
        return num(rng, f"{base}. What is the {what} of the sinusoidal model?", val,
                   [(v, n) for v, n in ((amp, "That is the amplitude, half the difference of the extremes."), (mid, "That is the midline value, the average of the extremes."),
                                        (hi - lo, "That is the whole distance from the minimum to the maximum. The amplitude is half of it."), (hi + lo, "Divide the sum of the extremes by 2."), (hi, "That is the maximum itself.")) if v != val],
                   sub="sinusoidal", tags=["trig", "model"],
                   why=f"Amplitude = ({hi} − {lo})/2 = {amp}; midline = ({hi} + {lo})/2 = {mid}.")
    if d == "medium":
        return text(rng, f"{base}, completing one cycle every {per} {clock}, and is at its midline and rising at "
                         f"t = 0. Which function models it?", f"{amp}sin(πt/{per // 2}) + {mid}",
                    [(f"{amp}sin({per}t) + {mid}", f"A period of {per} needs the coefficient 2π/{per}."), (f"{mid}sin(πt/{per // 2}) + {amp}", "The amplitude multiplies the sine; the midline is added."),
                     (f"{amp}cos(πt/{per // 2}) + {mid}", "Cosine starts at its maximum, not at the midline."), (f"{2 * amp}sin(πt/{per // 2}) + {mid}", "The amplitude is half the range.")],
                    sub="sinusoidal", tags=["trig", "model"],
                    why=f"Amplitude {amp}, midline {mid}, and coefficient 2π/{per} = π/{per // 2}; sine starts at the midline going up.")
    t = rng.choice([per // 4, per // 2, 3 * per // 4])
    val = {per // 4: mid, per // 2: lo, 3 * per // 4: mid}[t]
    return num(rng, f"{base}, completing one cycle every {per} {clock}, and is at its maximum at t = 0. What is "
                    f"its value at t = {count(F(per * {per // 4: 1, per // 2: 2, 3 * per // 4: 3}[t], 4), clock)}?", val,
               [(v, n) for v, n in ((hi, f"That is the maximum. It comes at t = 0 and at t = {per}."), (lo, f"That is the minimum. It comes half a cycle after the maximum, at t = {per // 2}."),
                                    (mid, f"That is the midline value, reached a quarter of a cycle after the maximum and again after three quarters."), (amp, "That is the amplitude, not a value of the model."), (mid + F(amp, 2), "The model does not change at a constant rate.")) if v != val],
               sub="sinusoidal", tags=["trig", "model"],
               why=f"Starting at the maximum, the model reaches the midline ({mid}) after a quarter cycle, the minimum ({lo}) after half a cycle, and the midline again after three quarters.")


def tf_radians(rng, d):
    """Radians, arc length and coterminal angles."""
    if d == "easy":
        deg, rad = rng.choice([(30, F(1, 6)), (45, F(1, 4)), (60, F(1, 3)), (90, F(1, 2)), (120, F(2, 3)), (135, F(3, 4)),
                               (150, F(5, 6)), (210, F(7, 6)), (240, F(4, 3)), (270, F(3, 2)), (300, F(5, 3)), (330, F(11, 6))])
        return text(rng, f"What is {deg}° in radians?", pi(rad),
                    [(pi(F(deg, 90)), "Multiply by π/180."), (pi(F(deg, 360)), "A full turn is 2π radians, not π."), (pi(rad / 2), "180° is π radians."),
                     (pi(F(180, deg)), "Multiply by π/180, not 180/π.")],
                    sub="radians", tags=["trig", "radians"], why=f"{deg}·(π/180) = {pi(rad)}.")
    r = rng.randint(2, 12)
    th = rng.choice([F(1, 6), F(1, 4), F(1, 3), F(1, 2), F(2, 3), F(3, 4), F(5, 6), F(3, 2)])
    if d == "medium":
        return text(rng, f"A circle has radius {r}. What is the length of the arc intercepted by a central angle "
                         f"of {pi(th)} radians?", pi(r * th),
                    [(pi(r * r * th / 2), "That is the sector's area."), (pi(th), "Multiply the angle by the radius."), (pi(2 * r), "That is the full circumference."),
                     (pi(r * th * 2), "Arc length is rθ."), (pi(r * th / 2), "Arc length is rθ, with no factor of 1/2."), (pi(r * th + r), "Multiply; do not add the radius.")],
                    sub="radians", tags=["trig", "arc-length"], why=f"s = rθ = {r}·{pi(th)} = {pi(r * th)}.")
    k = rng.choice([1, 2, -1])
    base = rng.choice([F(1, 6), F(1, 4), F(1, 3), F(2, 3), F(3, 4), F(5, 6), F(7, 6), F(5, 4), F(4, 3), F(5, 3), F(7, 4), F(11, 6)])
    ang = base + 2 * k
    return text(rng, f"Which angle in the interval [0, 2π) is coterminal with {pi(ang)}?", pi(base),
                [(pi((base + 1) % 2), "This angle is half a turn away. Coterminal angles differ by full turns, multiples of 2π."), (pi(2 - base), f"That is the opposite of {pi(ang)}." if 2 - base == -ang else f"That is coterminal with {pi(-ang)}, the opposite of {pi(ang)}."),
                 (pi((1 - base) % 2), "This angle has the same sine, but its terminal ray is on the other side of the vertical axis."), (pi(base / 2), "Do not halve the angle.")],
                sub="radians", tags=["trig", "coterminal"], why=f"{pi(ang)} {'−' if k > 0 else '+'} {pi(2 * abs(k))} = {pi(base)}.")


_SINES = {30: ("1/2", 1), 45: ("√2/2", 2), 60: ("√3/2", 3), 90: ("1", 4), 120: ("√3/2", 3), 135: ("√2/2", 2)}      # the sine, and 4 times its square


def _surd(square):
    """√square for a fraction, in simplest form: "7", "2√13", "5√3/3"."""
    square = F(square)
    top, bottom = square.numerator * square.denominator, square.denominator
    k = max(v for v in range(1, math.isqrt(top) + 1) if top % (v * v) == 0)
    rest, out = top // (k * k), F(k, bottom)
    return str(out) if rest == 1 else f"{'' if out.numerator == 1 else out.numerator}√{rest}" + (f"/{out.denominator}" if out.denominator > 1 else "")


@retrying
def tf_triangle_laws(rng, d):
    """Exact angles: law of sines (easy), a side by the law of cosines (medium), an angle or a side across from 120° (hard)."""
    from .math_act import _n, _need, _texts
    sub_ = "triangle_laws"
    if d == "easy":
        A, B = rng.choice([(30, 90), (90, 30), (30, 45), (30, 60), (30, 120), (30, 135), (45, 30), (60, 30), (60, 90), (45, 90), (90, 45), (90, 60), (45, 60), (45, 120), (120, 30)])
        ratio2 = F(_SINES[B][1], _SINES[A][1])             # (sin B / sin A)²
        a = rng.randint(2, 20)
        val = _surd(a * a * ratio2)
        _need((a * a * ratio2).denominator == 1)
        longer = lambda x, y: "greater" if x > y else "less"
        return _texts(rng, f"In triangle ABC, angle A measures {A}° and angle B measures {B}°. The side across from angle A is {a} units long. How long, in units, is the side across from angle B?", val, [
            (str(F(a * B, A)), "The sides are proportional to the sines of the angles across from them, not to the angles."),
            (_surd(a * a / ratio2), f"That multiplies by sin {A}° and divides by sin {B}°. Angle B is {longer(B, A)} than angle A, so its side is {'longer' if B > A else 'shorter'} than {a}."),
            (str(a), "Two sides are equal only if the angles across from them are equal."), (str(F(a) * ratio2) if ratio2 != 1 else None, f"The ratio of the sines is {_surd(ratio2)}. That uses its square."),
            (_surd(F(a * a * _SINES[B][1], 4)), f"That is {a} · sin {B}°. It still has to be divided by sin {A}°.")],
            f"By the law of sines, b/sin {B}° = {a}/sin {A}°. With sin {A}° = {_SINES[A][0]} and sin {B}° = {_SINES[B][0]}, b = {a}{'' if B == 90 else f' · ({_SINES[B][0]})'}{'' if A == 90 else f' ÷ ({_SINES[A][0]})'} = {val}.", sub=sub_, tags=["trig", "law-of-sines"], est=80)
    if d == "hard" and rng.random() < 0.45:
        angle, sign = rng.choice([(60, -1), (120, 1)])
        found = [(x, y, z) for x in range(3, 41) for y in range(x + 1, 41) for z in [math.isqrt(x * x + y * y + sign * x * y)] if z * z == x * x + y * y + sign * x * y and z != x and z != y and z < 60]
        x, y, z = rng.choice(found)
        cos_ = "−1/2" if angle == 120 else "1/2"
        shown = [x, y, z]
        rng.shuffle(shown)
        return _texts(rng, f"The sides of a triangle are {shown[0]}, {shown[1]}, and {shown[2]} units long. What is the measure of the angle across from the side that is {z} units long?", f"{angle}°", [
            (f"{180 - angle}°", f"The cosine is {cos_}, not {'1/2' if angle == 120 else '−1/2'}. " + ("A side with a square greater than the sum of the other two squares is across from an obtuse angle." if angle == 120 else "A side with a square less than the sum of the other two squares is across from an acute angle.")),
            ("90°", f"Across from a right angle the square of the side would be {_n(x * x)} + {_n(y * y)}, or {_n(x * x + y * y)}. Here it is {_n(z * z)}."), (f"{'150' if angle == 120 else '30'}°", f"Its cosine is {'−' if angle == 120 else ''}√3/2. Here the cosine is {cos_}."), (f"{'135' if angle == 120 else '45'}°", f"Its cosine is {'−' if angle == 120 else ''}√2/2. Here the cosine is {cos_}.")],
            f"By the law of cosines, {z}² = {x}² + {y}² − 2({x})({y})cos C. So cos C = ({_n(x * x)} + {_n(y * y)} − {_n(z * z)})/(2 · {x} · {y}) = {_n(x * x + y * y - z * z)}/{_n(2 * x * y)} = {cos_}, and the angle is {angle}°.", sub=sub_, tags=["trig", "law-of-cosines"], est=120, qtype="multi_step_math")
    angle, sign = (60, -1) if d == "medium" else (120, 1)
    x, y = sorted(rng.sample(range(2, 17), 2))
    square, cos_ = x * x + y * y + sign * x * y, "1/2" if angle == 60 else "−1/2"
    val = _surd(square)
    _need(square != x * x, square != y * y)
    whole = math.isqrt(square) ** 2 == square
    return _texts(rng, f"Two sides of a triangle are {x} and {y} units long, and the angle between them measures {angle}°. How long, in units, is the third side?", val, [
        (_surd(x * x + y * y), "The Pythagorean theorem works only for a right angle. " + ("An angle of 60° makes the third side shorter." if angle == 60 else "An angle of 120° makes the third side longer.")),
        (_surd(x * x + y * y - sign * x * y), f"The cosine of {angle}° is {cos_}, not {'−1/2' if angle == 60 else '1/2'}."),
        (str(y - x), f"That leaves out the cosine of {angle}°, {cos_}."),
        (str(square) if whole else None, "That is the square of the third side."),
        (str(x + y) if whole or angle == 120 else None, "The third side of a triangle is always shorter than the other two together.")],
        f"By the law of cosines, c² = {x}² + {y}² − 2({x})({y})cos {angle}°. Since cos {angle}° = {cos_}, c² = {x * x} + {y * y} {'−' if sign < 0 else '+'} {x * y} = {square}, and c = {val}.", sub=sub_, tags=["trig", "law-of-cosines"], est=95 if d == "medium" else 110, qtype="multi_step_math")


# --------------------------------------------------------------------------- #
# trig_equations_identities
# --------------------------------------------------------------------------- #
def te_solve(rng, d):
    """Solve basic trigonometric equations on [0, 2π)."""
    sols = {("sin", "1/2"): "π/6 and 5π/6", ("sin", "−1/2"): "7π/6 and 11π/6", ("cos", "1/2"): "π/3 and 5π/3",
            ("cos", "−1/2"): "2π/3 and 4π/3", ("sin", "√2/2"): "π/4 and 3π/4", ("cos", "√2/2"): "π/4 and 7π/4",
            ("sin", "√3/2"): "π/3 and 2π/3", ("cos", "√3/2"): "π/6 and 11π/6", ("sin", "−√3/2"): "4π/3 and 5π/3",
            ("cos", "−√2/2"): "3π/4 and 5π/4", ("tan", "1"): "π/4 and 5π/4", ("tan", "−1"): "3π/4 and 7π/4"}
    solves = {v: f"At these angles {f} x = {c}." for (f, c), v in sols.items()}
    (fn, v), right = rng.choice(list(sols.items()))
    if d == "easy":
        return text(rng, f"What are the solutions of {fn} x = {v} in the interval [0, 2π)?", f"x = {right}",
                    [(f"x = {o}", solves[o]) for o in rng.sample([s for s in sols.values() if s != right], 5)],
                    sub="trig_equations", tags=["trig", "equations"],
                    why=f"{'Sine' if fn == 'sin' else 'Cosine' if fn == 'cos' else 'Tangent'} is {'negative' if v.startswith('−') else 'positive'} in two quadrants. The angle there with {fn} x = {v} is {right.replace(' and ', ' in one and ')} in the other.")
    k = rng.choice([2, 3, 4])
    if d == "medium":
        c = rng.choice(["1/2", "−1/2", "√2/2", "√3/2"])
        return spread(rng, f"How many solutions does {fn if fn != 'tan' else 'sin'}({k}x) = {c} have in the interval [0, 2π)?", 2 * k,
                   [(2, f"The graph completes {k} cycles on the interval."), (k, "Each cycle contributes two solutions."), (4 * k, "Each cycle contributes two solutions, not four."), (2 * k + 2, "Count two per cycle.")],
                   sub="trig_equations", tags=["trig", "equations"],
                   why=f"The function completes {k} cycles on [0, 2π) and reaches the value twice per cycle: {2 * k} solutions.")
    eq, right, why = rng.choice([
        ("2sin²x − sin x − 1 = 0", "x = π/2, 7π/6 and 11π/6", "(2sin x + 1)(sin x − 1) = 0 gives sin x = −1/2 or sin x = 1."),
        ("2cos²x − cos x − 1 = 0", "x = 0, 2π/3 and 4π/3", "(2cos x + 1)(cos x − 1) = 0 gives cos x = −1/2 or cos x = 1."),
        ("2sin²x + sin x = 0", "x = 0, π, 7π/6 and 11π/6", "sin x(2sin x + 1) = 0 gives sin x = 0 or sin x = −1/2."),
        ("2cos²x + cos x = 0", "x = π/2, 2π/3, 4π/3 and 3π/2", "cos x(2cos x + 1) = 0 gives cos x = 0 or cos x = −1/2."),
        ("sin²x = 1/4", "x = π/6, 5π/6, 7π/6 and 11π/6", "sin x = 1/2 or sin x = −1/2."),
        ("tan²x = 1", "x = π/4, 3π/4, 5π/4 and 7π/4", "tan x = 1 or tan x = −1.")])
    others = {"x = π/2, 7π/6 and 11π/6": "sin x = 1 or sin x = −1/2", "x = 0, 2π/3 and 4π/3": "cos x = 1 or cos x = −1/2", "x = 0, π, 7π/6 and 11π/6": "sin x = 0 or sin x = −1/2",
              "x = π/2, 2π/3, 4π/3 and 3π/2": "cos x = 0 or cos x = −1/2", "x = π/6, 5π/6, 7π/6 and 11π/6": "sin x = 1/2 or sin x = −1/2", "x = π/4, 3π/4, 5π/4 and 7π/4": "tan x = 1 or tan x = −1",
              "x = π/6 and 5π/6": "sin x = 1/2 only", "x = π/3, π and 5π/3": "cos x = 1/2 or cos x = −1", "x = π/6, 5π/6 and 3π/2": "sin x = 1/2 or sin x = −1"}
    # the first wrong option has the same factors with the signs turned around, where there is one
    near = {"x = π/2, 7π/6 and 11π/6": "x = π/6, 5π/6 and 3π/2", "x = 0, 2π/3 and 4π/3": "x = π/3, π and 5π/3", "x = π/6, 5π/6, 7π/6 and 11π/6": "x = π/6 and 5π/6"}.get(right)
    wrong = [near] * bool(near) + rng.sample([o for o in others if o not in (right, near)], 4)
    return text(rng, f"What are the solutions of {eq} in the interval [0, 2π)?", right,
                [(o, f"At these angles {others[o]}." + (" Check the signs in the factors." if o == near else "")) for o in wrong],
                sub="trig_equations", tags=["trig", "equations", "quadratic"], why=why)


def te_inverse(rng, d):
    """Inverse trigonometric values."""
    vals = {"easy": [("arcsin(1/2)", "π/6"), ("arccos(1/2)", "π/3"), ("arctan(1)", "π/4"), ("arcsin(1)", "π/2"), ("arccos(0)", "π/2"),
                     ("arcsin(√2/2)", "π/4"), ("arccos(√3/2)", "π/6"), ("arctan(√3)", "π/3")],
            "medium": [("arcsin(−1/2)", "−π/6"), ("arccos(−1/2)", "2π/3"), ("arctan(−1)", "−π/4"), ("arccos(−1)", "π"),
                       ("arcsin(−√3/2)", "−π/3"), ("arccos(−√2/2)", "3π/4"), ("arctan(−√3)", "−π/3"), ("arcsin(−1)", "−π/2")],
            "hard": [("arcsin(sin(5π/6))", "π/6"), ("arccos(cos(5π/3))", "π/3"), ("arctan(tan(3π/4))", "−π/4"), ("arcsin(sin(7π/6))", "−π/6"),
                     ("arccos(cos(4π/3))", "2π/3"), ("arcsin(sin(3π/4))", "π/4"), ("arccos(cos(7π/4))", "π/4"), ("arctan(tan(5π/4))", "π/4")]}
    e, right = rng.choice(vals[d])
    pool = ["π/6", "π/4", "π/3", "π/2", "2π/3", "3π/4", "5π/6", "π", "−π/6", "−π/4", "−π/3", "−π/2", "5π/3", "7π/6", "4π/3", "5π/4", "7π/4"]
    fn = e[3:6]
    limits = {"sin": "between −π/2 and π/2", "tan": "between −π/2 and π/2", "cos": "from 0 to π"}[fn]
    size = lambda t: (-1 if t.startswith("−") else 1) * float(F(int((t.strip("−").split("π")[0]) or 1), int(t.partition("/")[2] or 1)))
    at = lambda t: round({"sin": math.sin, "cos": math.cos, "tan": math.tan}[fn](size(t) * math.pi), 9) if not (fn == "tan" and t.endswith("/2")) else None

    def note(o):
        if at(o) == at(right):
            return f"{fn}({o}) has the right value, but arc{fn} gives only angles {limits}."
        if at(o) is not None and at(o) == -at(right):
            return f"{fn}({o}) has the opposite sign."
        return f"The {'tangent' if fn == 'tan' else 'sine' if fn == 'sin' else 'cosine'} of {o} is a different number." if at(o) is not None else "The tangent of this angle is not defined."
    options = [o for o in pool if o != right]
    rng.shuffle(options)
    if d == "easy":
        options = [o for o in options if at(o) == at(right)] + [o for o in options if o in ("π/6", "π/4", "π/3", "π/2", "π")] + options
        options = list(dict.fromkeys(options))
        return text(rng, f"What is the value of {e}?", right, [(o, note(o)) for o in options[:3]], sub="inverse_trig", tags=["trig", "inverse"],
                    why=f"arc{fn} gives only angles {limits}. The angle there with the required {'tangent' if fn == 'tan' else 'sine' if fn == 'sin' else 'cosine'} is {right}.")
    options.sort(key=lambda o: 0 if at(o) == at(right) else 1 if at(o) is not None and at(o) == -at(right) else 2)     # first an angle out of range, then a wrong sign
    return text(rng, f"What is the value of {e}?", right,
                [(o, note(o)) for o in options[:2] + rng.sample(options[2:], 3)],
                sub="inverse_trig", tags=["trig", "inverse"],
                why=f"arc{fn} gives only angles {limits}. The angle there with the required {'tangent' if fn == 'tan' else 'sine' if fn == 'sin' else 'cosine'} is {right}.")


def te_pythagorean(rng, d):
    """Find one trig value from another using the Pythagorean identity."""
    p, q, h = rng.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (9, 40, 41)])
    if rng.random() < 0.5:
        p, q = q, p
    quad = pick(rng, d, ["I"], ["II", "IV"], ["II", "III", "IV"])
    ss = 1 if quad in ("I", "II") else -1
    cs = 1 if quad in ("I", "IV") else -1
    if d == "hard":
        val = F(ss * p, cs * q)
        return spread(rng, f"If cos θ = {m(F(cs * q, h))} and θ is in Quadrant {quad}, what is tan θ?", val,
                   [(-val, f"Check the sign of tangent in Quadrant {quad}."), (F(cs * q, ss * p), "tan θ = sin θ / cos θ."), (F(ss * p, h), "That is sin θ.")],
                   sub="identities", tags=["trig", "identities"],
                   why=f"sin²θ = 1 − cos²θ gives sin θ = {m(F(ss * p, h))} in Quadrant {quad}; tan θ = sin θ/cos θ = {m(val)}.")
    if rng.random() < 0.5:
        val = F(ss * p, h)
        return spread(rng, f"If cos θ = {m(F(cs * q, h))} and θ is in Quadrant {quad}, what is sin θ?", val,
                   [(-val, f"Check the sign of sine in Quadrant {quad}."), (ss * F(h - q, h), "Use sin²θ + cos²θ = 1, not sin θ + cos θ = 1."), (ss * F(p, q), "That is a ratio of the legs, not sine."), (F(cs * q, h), "That is cos θ."), (F(ss * h, p), "That is the reciprocal of the sine.")],
                   sub="identities", tags=["trig", "identities"], why=f"sin²θ = 1 − ({q}/{h})² = ({p}/{h})², and sine is {'positive' if ss > 0 else 'negative'} in Quadrant {quad}.")
    val = F(cs * q, h)
    return spread(rng, f"If sin θ = {m(F(ss * p, h))} and θ is in Quadrant {quad}, what is cos θ?", val,
               [(-val, f"Check the sign of cosine in Quadrant {quad}."), (cs * F(h - p, h), "Use sin²θ + cos²θ = 1, not sin θ + cos θ = 1."), (cs * F(q, p), "That is a ratio of the legs, not cosine."), (F(ss * p, h), "That is sin θ."), (F(cs * h, q), "That is the reciprocal of the cosine.")],
               sub="identities", tags=["trig", "identities"],
               why=f"cos²θ = 1 − ({p}/{h})² = ({q}/{h})², and cosine is {'positive' if cs > 0 else 'negative'} in Quadrant {quad}.")


_AT60 = {"sin x": "√3/2", "cos x": "1/2", "tan x": "√3", "1": "1", "sec x": "2", "csc x": "2√3/3", "cot x": "√3/3"}       # at x = π/3


def te_identities(rng, d):
    """Simplify with identities; double-angle values."""
    if d == "easy":
        e, right, why = rng.choice([
            ("(1 − cos²x) / sin x", "sin x", "1 − cos²x = sin²x."), ("tan x · cos x", "sin x", "tan x = sin x / cos x."),
            ("(1 − sin²x) / cos x", "cos x", "1 − sin²x = cos²x."), ("sin x / tan x", "cos x", "Dividing by tan x multiplies by cos x / sin x."),
            ("sec x · cos x", "1", "sec x = 1 / cos x."), ("sec²x − tan²x", "1", "1 + tan²x = sec²x."),
            ("cos x · tan x · csc x", "1", "tan x = sin x/cos x and csc x = 1/sin x."), ("sin x · sec x", "tan x", "sec x = 1/cos x.")])
        return text(rng, f"Which is equivalent to {e}, wherever both are defined?", right,
                    [(o, f"Try x = π/3: the expression is {_AT60[right]}, and {'this' if o == '1' else o} is {_AT60[o]}.") for o in rng.sample([o for o in _AT60 if o != right], 5)],
                    sub="identities", tags=["trig", "identities"], why=why + f" The expression simplifies to {right}.")
    p, q, h = rng.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (9, 40, 41)])
    if rng.random() < 0.5:
        p, q = q, p
    if d == "medium" and rng.random() < 0.5:
        val = F(q * q - p * p, h * h)
        return spread(rng, f"If sin θ = {p}/{h} and cos θ = {q}/{h}, what is cos(2θ)?", val,
                   [(F(2 * q, h) if 2 * q < h else F(q, h), "cos(2θ) is not 2·cos θ." if 2 * q < h else "That is cos θ."), (-val, "cos(2θ) = cos²θ − sin²θ, in this order."), (F(2 * p * q, h * h), "That is sin(2θ)."), (1, "That is cos²θ + sin²θ. The two squares are subtracted."), (F(q * q, h * h), "That is cos²θ only."), (F(p * p, h * h), "That is sin²θ only.")],
                   sub="identities", tags=["trig", "double-angle"], why=f"cos(2θ) = cos²θ − sin²θ = {q * q}/{h * h} − {p * p}/{h * h} = {m(val)}.")
    if d == "medium":
        val = F(2 * p * q, h * h)
        return spread(rng, f"If sin θ = {p}/{h} and cos θ = {q}/{h}, what is sin(2θ)?", val,
                   [(F(2 * p, h) if 2 * p < h else F(p, h), "sin(2θ) is not 2·sin θ." if 2 * p < h else "That is sin θ."), (F(p * q, h * h), "The identity has a factor of 2."), (F(q * q - p * p, h * h), "That is cos(2θ)."), (F(2 * p * p, h * h) if 2 * p * p < h * h else F(q, h), "One factor is the sine and the other the cosine." if 2 * p * p < h * h else "That is cos θ."), (1, "That is sin²θ + cos²θ.")],
                   sub="identities", tags=["trig", "double-angle"], why=f"sin(2θ) = 2 sin θ cos θ = 2({p}/{h})({q}/{h}) = {m(val)}.")
    if rng.random() < 0.5:
        val = F(2 * p * p - h * h, h * h)
        return spread(rng, f"If cos θ = {p}/{h}, what is cos(2θ)?", val,
                   [(F(2 * p, h) if 2 * p < h else F(p, h), "cos(2θ) is not 2·cos θ." if 2 * p < h else "That is cos θ."), (-val, "cos(2θ) = 2cos²θ − 1."), (F(2 * p * p, h * h) if 2 * p * p < h * h else F(p * p, h * h), "Subtract 1 as well." if 2 * p * p < h * h else "That is cos²θ."), (F(p * p - h * h, h * h), "The square has a factor of 2."), (F(q * q, h * h), "That is sin²θ.")],
                   sub="identities", tags=["trig", "double-angle"], why=f"cos(2θ) = 2cos²θ − 1 = 2({p * p}/{h * h}) − 1 = {m(val)}.")
    val = F(h * h - 2 * p * p, h * h)
    return spread(rng, f"If sin θ = {p}/{h}, what is cos(2θ)?", val,
               [(F(2 * q, h) if 2 * q < h else F(q, h), "cos(2θ) is not 2·cos θ." if 2 * q < h else "That is the size of cos θ."), (-val, "cos(2θ) = 1 − 2sin²θ."), (F(q * q, h * h), "That is cos²θ."), (F(h * h - 4 * p * p, h * h) if 4 * p * p < 2 * h * h else F(p * p, h * h), "Square sin θ, then double it. The 2 is not squared." if 4 * p * p < 2 * h * h else "That is sin²θ.")],
               sub="identities", tags=["trig", "double-angle"], why=f"cos(2θ) = 1 − 2sin²θ = 1 − 2({p * p}/{h * h}) = {m(val)}.")


def te_sum(rng, d):
    """Angle-sum values and cofunctions, in radians as on the exam."""
    if d == "easy":
        n = rng.choice([5, 7, 8, 9, 10, 12, 14, 18])
        k = rng.choice([k for k in range(1, n) if 2 * k < n and 4 * k != n])
        x, rest = F(k, n), F(1, 2) - F(k, n)
        f, g = rng.choice([("sin", "cos"), ("cos", "sin")])
        return text(rng, f"Which is equal to {f}({pi(x)})?", f"{g}({pi(rest)})",
                    [(f"{g}({pi(x)})", "Sine and cosine are equal in Quadrant I only at π/4."), (f"{f}({pi(rest)})", f"The angles add to π/2, but the function has to change from {'sine to cosine' if f == 'sin' else 'cosine to sine'} as well."),
                     (f"−{g}({pi(rest)})", "The angle is between 0 and π/2, where sine and cosine are both positive."), (f"{g}({pi(1 - x)})", "The two angles must add to π/2, not to π.")],
                    sub="identities", tags=["trig", "cofunction"], why=f"sin θ = cos(π/2 − θ) and cos θ = sin(π/2 − θ). Here π/2 − {pi(x)} = {pi(rest)}.")
    e, right, why = rng.choice([
        ("sin(5π/12)", "(√6 + √2)/4", "sin(π/4 + π/6) = sin(π/4) cos(π/6) + cos(π/4) sin(π/6)."),
        ("cos(5π/12)", "(√6 − √2)/4", "cos(π/4 + π/6) = cos(π/4) cos(π/6) − sin(π/4) sin(π/6)."),
        ("sin(π/12)", "(√6 − √2)/4", "sin(π/4 − π/6) = sin(π/4) cos(π/6) − cos(π/4) sin(π/6)."),
        ("cos(π/12)", "(√6 + √2)/4", "cos(π/4 − π/6) = cos(π/4) cos(π/6) + sin(π/4) sin(π/6)."),
        ("sin(7π/12)", "(√6 + √2)/4", "sin(π/3 + π/4) = sin(π/3) cos(π/4) + cos(π/3) sin(π/4)."),
        ("cos(7π/12)", "(√2 − √6)/4", "cos(π/3 + π/4) = cos(π/3) cos(π/4) − sin(π/3) sin(π/4)."),
        ("sin(13π/12)", "(√2 − √6)/4", "sin(3π/4 + π/3) = sin(3π/4) cos(π/3) + cos(3π/4) sin(π/3)."),
        ("cos(13π/12)", "−(√6 + √2)/4", "cos(3π/4 + π/3) = cos(3π/4) cos(π/3) − sin(3π/4) sin(π/3)."),
        ("sin(11π/12)", "(√6 − √2)/4", "sin(2π/3 + π/4) = sin(2π/3) cos(π/4) + cos(2π/3) sin(π/4)."),
        ("cos(11π/12)", "−(√6 + √2)/4", "cos(2π/3 + π/4) = cos(2π/3) cos(π/4) − sin(2π/3) sin(π/4).")])
    if d == "medium":
        notes = {"(√6 + √2)/4": "about 0.97", "(√6 − √2)/4": "about 0.26", "(√2 − √6)/4": "about −0.26", "−(√6 + √2)/4": "about −0.97"}
        return text(rng, f"What is the exact value of {e}?", right,
                    [(o, f"This is {n}, and {e} is {notes[right]}. Check the signs of the two products.") for o, n in notes.items() if o != right],
                    sub="identities", tags=["trig", "sum-formula"], why=why)
    a, b = rng.choice([("x", "y"), ("α", "β")])
    f, right = rng.choice([(f"sin({a} + {b})", f"sin {a} cos {b} + cos {a} sin {b}"), (f"sin({a} − {b})", f"sin {a} cos {b} − cos {a} sin {b}"),
                           (f"cos({a} + {b})", f"cos {a} cos {b} − sin {a} sin {b}"), (f"cos({a} − {b})", f"cos {a} cos {b} + sin {a} sin {b}")])
    opts = [f"sin {a} cos {b} + cos {a} sin {b}", f"sin {a} cos {b} − cos {a} sin {b}", f"cos {a} cos {b} − sin {a} sin {b}",
            f"cos {a} cos {b} + sin {a} sin {b}", f"sin {a} + sin {b}", f"cos {a} + cos {b}"]
    names = [f"sin({a} + {b})", f"sin({a} − {b})", f"cos({a} + {b})", f"cos({a} − {b})"]
    notes = {o: f"That is {name}." for o, name in zip(opts, names)} | {o: f"The function of a sum is not the sum of the functions. Try {a} = {b} = π/2." for o in opts[4:]}
    first = opts[4] if f.startswith("sin") else opts[5]
    opts = [o for o in opts[:4] if o != right][:3] if rng.random() < 0.5 else [first] + rng.sample([o for o in opts[:4] if o != right], 2)
    return text(rng, f"Which expression is equivalent to {f}?", right,
                [(o, notes[o]) for o in opts if o != right][:5],
                sub="identities", tags=["trig", "sum-formula"], why=f"{f} = {right}. The sine of a sum mixes the two functions and keeps the sign; the cosine pairs like with like and changes the sign.")


# --------------------------------------------------------------------------- #
# polar_functions
# --------------------------------------------------------------------------- #
def pf_rose(rng, d):
    """Petals and extent of rose curves; classify limaçons."""
    a, n = rng.randint(2, 9), rng.randint(2, 7)
    fn = rng.choice(["cos", "sin"])
    if d == "easy":
        return spread(rng, f"What is the greatest distance from the origin of a point on the polar curve r = {a}{fn}({n}θ)?", a,
                   [(n, "That value controls the number of petals."), (a * n, "The number in front of θ is inside the cosine or sine. It does not multiply r.".replace("cosine or sine", {"cos": "cosine", "sin": "sine"}[fn])), (2 * a, "That is the distance between the tips of two petals on one line, at most."), (a + n, f"{a} multiplies the {'cosine' if fn == 'cos' else 'sine'} and {n} multiplies θ. They do not add.")],
                   sub="polar_graphs", tags=["polar", "rose"], why=f"|{fn}({n}θ)| ≤ 1, so |r| ≤ {a}.")
    if d == "medium":
        val = n if n % 2 else 2 * n
        return spread(rng, f"How many petals does the graph of the polar curve r = {a}{fn}({n}θ) have?", val,
                   [(2 * n if n % 2 else n, "For odd n there are n petals; for even n there are 2n."), (a, "That is the length of a petal.")]
                   + [(v, f"A rose has {v} petals when the number in front of θ is {v if v % 2 else v // 2}.") for v in rng.sample([3, 4, 5, 7, 8, 12], 6) if v != val],
                   sub="polar_graphs", tags=["polar", "rose"],
                   why=f"n = {n} is {'odd' if n % 2 else 'even'}, so the rose has {val} petals.")
    a, b = rng.sample(range(1, 9), 2)
    if rng.random() < 0.25:
        a = b
    kinds = {"loop": "It has a small loop inside a larger one, because r is negative for some values of θ.", "clear": "It goes all the way around the pole without reaching it, because r is never 0.",
             "touch": "It reaches the pole once in each turn, because r is 0 at one angle and positive at the others.", "circle": "It is a circle centered at the pole, because r has the same value for every θ."}
    right = "loop" if a < b else "clear" if a > b else "touch"
    facts = {"loop": f"The least value of r is {a} − {b} = {m(a - b)}, so r is never negative.", "clear": f"r = {a} − {b} = {m(a - b)} at one angle, so the curve does reach the pole.",
             "touch": f"The least value of r is {a} − {b} = {m(a - b)}, not 0.", "circle": f"r goes from {m(a - b)} to {a + b} as θ changes."}
    return text(rng, f"Which describes the graph of the polar curve r = {a} + {coef(b, fn + ' θ')} for 0 ≤ θ ≤ 2π?", kinds[right], [(kinds[k], facts[k]) for k in kinds if k != right],
                sub="polar_graphs", tags=["polar", "limacon"],
                why=f"r takes all values from {a} − {b} = {m(a - b)} to {a} + {b} = {a + b}. " + {"loop": "Where r is negative the points lie on the opposite side of the pole, which makes the inner loop.",
                    "clear": "r is always positive, so the point is never at the pole.", "touch": "r is 0 only once in a turn and is not negative, so there is no inner loop."}[right])


def pf_value(rng, d):
    """Evaluate polar functions; distance from the origin."""
    a, b = rng.randint(1, 9), rng.randint(1, 9)
    th, s, c = rng.choice([("0", 0, 1), ("π/2", 1, 0), ("π", 0, -1), ("3π/2", -1, 0)])
    if d == "easy":
        fn, v = rng.choice([("sin", s), ("cos", c)])
        val = a + b * v
        return spread(rng, f"For the polar function r = {a} + {coef(b, fn + ' θ')}, what is r when θ = {th}?", val,
                   [(w, f"That is r where {fn} θ = {n}. At θ = {th}, {fn} θ = {m(v)}.") for w, n in ((a + b, "1"), (a - b, "−1"), (a, "0")) if w != val] + [(b * v if v else b, f"Add the constant {a} as well."), (a * b, "The two numbers are not multiplied."), (-val, "Check the sign.")],
                   sub="polar_graphs", tags=["polar"], why=f"{fn}({th}) = {m(v)}, so r = {a} + {b}·{bracket(v)} = {m(val)}.")
    if d == "medium":
        val = abs(a - b) if a != b else a + b
        ask = "least" if a != b else "greatest"
        return spread(rng, f"For the polar curve r = {a} + {coef(b, 'cos θ')}, what is the {ask} distance from the origin "
                        f"among the points where θ = 0 and θ = π?", val,
                   [(a + b, "That is the distance at θ = 0, the greater of the two.") if ask == "least" else (0, "That is the distance at θ = π, the smaller of the two."), (a, "That is r where cos θ = 0, at neither of the two angles."), (b, f"That is the coefficient of cos θ. Add {a} to {coef(b, 'cos θ')}."), (a - b, "A distance is |r|, which is not negative.")],
                   sub="polar_graphs", tags=["polar", "distance"],
                   why=f"At θ = 0, r = {a + b}; at θ = π, r = {m(a - b)}. The distance from the origin is |r|.")
    neg, dec = rng.random() < 0.5, rng.random() < 0.5
    order = ["0", "π/6", "π/4", "π/3", "π/2", "2π/3", "3π/4", "π"]
    a0, a1 = sorted(rng.sample(order, 2), key=order.index)
    grow = neg == dec     # |r| grows when r moves away from 0
    lo, hi = sorted(rng.sample(range(1, 8), 2))
    near, far = (-hi, -lo) if neg else (lo, hi)                       # increasing order
    first, last = (far, near) if dec else (near, far)
    say = lambda p, q, out: f"f({a0}) = {m(p)} and f({a1}) = {m(q)}, and the point moves {'away from' if out else 'toward'} the pole."
    way, turn = "decreasing" if dec else "increasing", "increasing" if dec else "decreasing"
    return text(rng, f"For {a0} ≤ θ ≤ {a1}, the polar function r = f(θ) is {'negative' if neg else 'positive'} and {way}. "
                     f"Which could be true as θ increases from {a0} to {a1}?", say(first, last, grow),
                [(say(first, last, not grow), f"The distance from the pole is |r|, which goes from {abs(first)} to {abs(last)}."),
                 (say(last, first, not grow), f"From {m(last)} to {m(first)}, f is {turn}."), (say(last, first, grow), f"From {m(last)} to {m(first)}, f is {turn}, and |r| goes from {abs(last)} to {abs(first)}.")],
                sub="polar_graphs", tags=["polar", "rates"],
                why=f"f is {way}, so its value goes from {m(first)} to {m(last)}. The distance from the pole is |r|, which goes from {abs(first)} to {abs(last)}, so the point moves "
                    f"{'away from' if grow else 'toward'} the pole.")


def pf_points(rng, d):
    """Equivalent polar coordinates and symmetry."""
    r = rng.randint(1, 9)
    th = rng.choice([F(1, 6), F(1, 4), F(1, 3), F(2, 3), F(3, 4), F(5, 6)])
    if d == "easy":
        return text(rng, f"Which polar coordinates name the same point as ({r}, {pi(th)})?", f"({r}, {pi(th + 2)})",
                    [(f"({r}, {pi(th + 1)})", "Adding π points in the opposite direction."), (f"(−{r}, {pi(th)})", "A negative r reflects the point through the origin."),
                     (f"({r}, {pi(-th)})", "That reflects the point across the polar axis."), (f"({2 * r}, {pi(th)})", "That point is twice as far from the origin.")],
                    sub="polar_coordinates", tags=["polar"], why="Adding a full turn of 2π to the angle returns to the same point.")
    if d == "medium":
        return text(rng, f"Which polar coordinates name the same point as ({r}, {pi(th)})?", f"(−{r}, {pi(th + 1)})",
                    [(f"(−{r}, {pi(th)})", "That point is on the opposite side of the origin."), (f"({r}, {pi(th + 1)})", "That point is on the opposite side of the origin."),
                     (f"(−{r}, {pi(th + 2)})", "A full turn does not undo the negative radius."), (f"({r}, {pi(-th)})", "That reflects the point across the polar axis.")],
                    sub="polar_coordinates", tags=["polar"], why="A negative radius with the angle turned by π lands on the original point.")
    x, y = rng.choice([(1, 1), (-1, 1), (-1, -1), (1, -1)])
    k = rng.randint(1, 6)
    ang = {(1, 1): F(1, 4), (-1, 1): F(3, 4), (-1, -1): F(5, 4), (1, -1): F(7, 4)}[(x, y)]
    right = f"({coef(k, '√2')}, {pi(ang)})"
    return text(rng, f"Which polar coordinates represent the point with rectangular coordinates ({m(k * x)}, {m(k * y)})?", right,
                [(f"({coef(k, '√2')}, {pi(a)})", f"{pi(a)} points into Quadrant {q}. The point has x {'positive' if x > 0 else 'negative'} and y {'positive' if y > 0 else 'negative'}.")
                 for a, q in ((F(1, 4), "I"), (F(3, 4), "II"), (F(5, 4), "III"), (F(7, 4), "IV")) if a != ang]
                + [(f"({k}, {pi(ang)})", "r = √(x² + y²).")],
                sub="polar_coordinates", tags=["polar"],
                why=f"r = √({k * k} + {k * k}) = {coef(k, '√2')}, and the point lies in the quadrant where θ = {pi(ang)}.")


# The other topic-level skills that use these families are assembled in
# precalc_topics; trig_functions stays here because the ACT uses it too.
from . import precalc_graphs as _pg, topics_apprecalc as _t  # noqa: E402  (the graph-reading families, pg_, come last in a list)

FAMILIES = table_of(
    ("rates_of_change", [rc_average, _t.vt_story, rc_function_type, rc_concavity, _t.rp_point, rc_compare, rc_context, _t.rq_rates, _pg.pg_avg_rate, _pg.pg_piecewise]),
    ("trig_functions", [tf_unit_circle, tf_sinusoid, tf_model, tf_radians, tf_triangle_laws]),
    ("polar_functions", [pp_convert, pf_rose, _t.pz_complex, pf_value, pf_points, _t.pr_rate, _t.pd_quadrant, _pg.pg_polar]),
)
