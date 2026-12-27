"""AP Precalculus families: rates of change, polynomial and rational
functions, composition and inverses, trigonometric and polar functions.

``trig_functions`` is also used by the ACT plan, so its text families bring
four distractors (five-choice exams).
"""
from __future__ import annotations

from .ap_core import F, coef, m, nz, num, pi, pick, poly, root, sg, sup, table, table_of, text
from .calc_bc import pp_convert
from .calc_gen import _ev
from .util import count, joined, shifted, term


def _vals(xs, ys, cap="Selected values of f", fx="f(x)"):
    return table(cap, ["x"] + [m(x) for x in xs], [[fx] + [m(y) for y in ys]])


# --------------------------------------------------------------------------- #
# rates_of_change
# --------------------------------------------------------------------------- #
def rc_average(rng, d):
    """Average rate of change of a function on an interval."""
    a = rng.randint(-3, 3)
    b = a + rng.randint(1, 4)
    if d == "hard":
        k = nz(rng, 2, 12)
        a, b = sorted(rng.sample([1, 2, 3, 4, 6], 2))
        val = F(F(k, b) - F(k, a), b - a)
        return num(rng, f"What is the average rate of change of f(x) = {k}/x on the interval [{a}, {b}]?", val,
                   [(-val, "f decreases on the interval, so the rate is negative."), (F(k, b) - F(k, a), "Divide by the length of the interval."),
                    (F(-k, a * a), "That is an instantaneous rate at one endpoint.")],
                   sub="average_rate", tags=["rate-of-change"],
                   why=f"(f({b}) − f({a}))/({b} − {a}) = ({m(F(k, b))} − {m(F(k, a))})/{b - a} = {m(val)}.")
    c = pick(rng, d, [[nz(rng, -3, 3), nz(rng, -5, 5), rng.randint(-6, 6)]],
             [[nz(rng, -2, 2), 0, nz(rng, -5, 5), rng.randint(-6, 6)]], None)
    val = F(_ev(c, b) - _ev(c, a), b - a)
    return num(rng, f"What is the average rate of change of f(x) = {poly(c)} on the interval [{m(a)}, {m(b)}]?", val,
               [(_ev(c, b) - _ev(c, a), "Divide the change in f by the change in x."), (F(_ev(c, b) + _ev(c, a), 2), "That is the average of two outputs, not a rate."),
                (-val if val else 1, "Subtract in the same order on top and bottom.")],
               sub="average_rate", tags=["rate-of-change"],
               why=f"(f({m(b)}) − f({m(a)}))/({m(b)} − ({m(a)})) = ({m(_ev(c, b))} − ({m(_ev(c, a))}))/{b - a} = {m(val)}.")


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
        return num(rng, f"The table gives values of f at equally spaced inputs. What is the constant value of "
                        f"the {ask} of f?", val,
                   [(ys[1] - ys[0], "That is a first difference, which is not constant here."), (ys[2] - ys[1], "That is a first difference, which is not constant here."),
                    (ys[0], "That is the first output.")],
                   sub="function_types", tags=["rate-of-change", "table"], stim=_vals(xs, ys), why=why)
    names = {"linear": "Linear", "quadratic": "Quadratic", "exponential": "Exponential"}
    return text(rng, "The table gives values of f at equally spaced inputs. Which type of function best models f?",
                names[kind],
                [(names[k], "Check the first differences, second differences and successive ratios.") for k in names if k != kind]
                + [("Constant", "The outputs change."), ("Logarithmic", "Equal input steps would give shrinking output steps.")],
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
                     ("zero", "The outputs change."), ("always positive" if not inc else "always negative", "Check the sign of the differences.")],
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


def rc_context(rng, d):
    """Average rate of change with units, and what it predicts."""
    ctx, q, u, t = rng.choice([("The population of a town", "population", "people", "year"),
                               ("The depth of water in a reservoir", "depth", "feet", "day"),
                               ("The number of subscribers to a service", "number of subscribers", "subscribers", "month"),
                               ("The mass of a culture", "mass", "grams", "hour")])
    t0 = rng.randint(0, 4)
    dt = rng.randint(2, 6)
    y0, r = rng.randint(100, 900), nz(rng, -30, 60)
    y1 = y0 + r * dt
    if d == "easy":
        return num(rng, f"{ctx} was {y0} {u} at {t} {t0} and {y1} {u} at {t} {t0 + dt}. What was the average rate "
                        f"of change, in {u} per {t}?", r,
                   [(y1 - y0, "Divide by the number of time units."), (-r, "Subtract the earlier value from the later one."),
                    (F(y1, t0 + dt), "Use the change in the quantity, not the quantity itself.")],
                   sub="average_rate", tags=["rate-of-change", "context"], why=f"({y1} − {y0})/{dt} = {count(r, u)} per {t}.")
    extra = rng.randint(1, 4)
    if d == "medium":
        val = y1 + r * extra
        return num(rng, f"{ctx} was {y0} {u} at {t} {t0} and {y1} {u} at {t} {t0 + dt}. If the average rate of "
                        f"change over that interval continues, what is the predicted {q} at {t} {t0 + dt + extra}?",
                   val, [(y1 + r, "Multiply the rate by the number of additional time units."), (y1 + extra, "Use the rate of change, not 1 per unit."),
                         (y0 + r * extra, "Start from the later measurement.")],
                   sub="average_rate", tags=["rate-of-change", "context"],
                   why=f"The rate is {count(r, u)} per {t}; {extra} more {t}{'s change' if extra > 1 else ' changes'} the {q} by {m(r * extra)}, giving {val}.")
    return text(rng, f"{ctx} is modeled by a function P of time in {t}s. On an interval, the average rate of "
                     f"change of P is {count(r, u)} per {t}. Which statement must be true?",
                f"Over the interval, the {q} changed by {count(r, u)} per {t} on average.",
                [(f"The {q} changed by exactly {count(r, u)} during every {t} of the interval.", "An average does not describe each individual unit of time."),
                 (f"The {q} was {count(abs(r), u)} at the end of the interval.", "A rate of change is not a value of the quantity."),
                 (f"The {q} {'increased' if r < 0 else 'decreased'} over the interval.", "Check the sign of the rate."),
                 (f"The graph of P is a line on the interval.", "Many curves share the same average rate of change.")],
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
        return num(rng, f"What is the vertical asymptote of the graph of f(x) = (x {sg(b)}) / (x {sg(-c)})? "
                        f"Give the value of x.", c,
                   [(-b, "That is the zero of the function."), (-c, "Solve x − c = 0."), (1, "That is the horizontal asymptote, y = 1.")],
                   sub="asymptotes_holes", tags=["rational", "asymptote"],
                   why=f"The denominator is zero at x = {m(c)} and the numerator is not, so x = {m(c)} is a vertical asymptote.")
    f = f"((x {sg(-a)})(x {sg(b)})) / ((x {sg(-a)})(x {sg(-c)}))"
    if d == "medium":
        return num(rng, f"The graph of f(x) = {f} has a hole. What is the x-coordinate of the hole?", a,
                   [(c, "There only the denominator is zero: a vertical asymptote."), (-b, "That is a zero of the function."), (-a, "Solve x − a = 0.")],
                   sub="asymptotes_holes", tags=["rational", "hole"],
                   why=f"The factor (x {sg(-a)}) appears on top and bottom with the same multiplicity, so the graph has a hole at x = {m(a)}.")
    val = F(a + b, a - c)
    return num(rng, f"The graph of f(x) = {f} has a hole. What is the y-coordinate of the hole?", val,
               [(0, "Evaluate the simplified function at the hole's x-value."), (a, "That is the hole's x-coordinate."),
                (F(a - c, a + b) if a + b else 1, "Keep the numerator's factor on top.")],
               sub="asymptotes_holes", tags=["rational", "hole"],
               why=f"After canceling, f(x) = (x {sg(b)})/(x {sg(-c)}); at x = {m(a)} that is {m(val)}.")


def rf_end_behavior(rng, d):
    """End behavior of rational and polynomial functions."""
    p, q = nz(rng, -6, 6), nz(rng, 2, 7)
    if d == "easy":
        n = rng.choice([2, 3, 4, 5])
        lead = nz(rng, -5, 5)
        fx = joined(coef(lead, 'x' + sup(n)), term(nz(rng, -9, 9), 'x'), rng.randint(1, 9))
        left = ("∞" if lead > 0 else "−∞") if n % 2 == 0 else ("−∞" if lead > 0 else "∞")
        right = "∞" if lead > 0 else "−∞"
        ans = f"f(x) → {left} as x → −∞ and f(x) → {right} as x → ∞"
        opts = [f"f(x) → {l} as x → −∞ and f(x) → {r} as x → ∞" for l in ("∞", "−∞") for r in ("∞", "−∞")]
        return text(rng, f"Which describes the end behavior of f(x) = {fx}?", ans,
                    [(o, "Use the degree (even or odd) and the sign of the leading coefficient.") for o in opts if o != ans]
                    + [("f(x) → 0 as x → −∞ and as x → ∞", "A non-constant polynomial is unbounded at both ends.")],
                    sub="end_behavior", tags=["polynomial", "end-behavior"],
                    why=f"The leading term {coef(lead, 'x' + sup(n))} dominates: degree {n} is {'even' if n % 2 == 0 else 'odd'} and "
                        f"the leading coefficient is {'positive' if lead > 0 else 'negative'}.")
    if d == "medium":
        val = F(p, q)
        return num(rng, f"What is the horizontal asymptote of f(x) = ({poly([p, nz(rng, -9, 9)])}) / "
                        f"({poly([q, nz(rng, -9, 9)])})? Give the value of y.", val,
                   [(0, "The degrees are equal, so the asymptote is the ratio of leading coefficients."), (F(q, p), "Put the numerator's leading coefficient on top."),
                    (1, "The leading coefficients are not equal.")],
                   sub="end_behavior", tags=["rational", "asymptote"],
                   why=f"Numerator and denominator have the same degree, so y = {m(p)}/{q} = {m(val)}.")
    kind = rng.choice(["zero", "slant"])
    if kind == "zero":
        fx, ans = f"({poly([p, 1])}) / ({poly([q, 0, 1])})", "The line y = 0 is a horizontal asymptote."
        why = "The denominator has the higher degree, so the outputs approach 0."
    else:
        fx, ans = f"({poly([p, 0, 1])}) / ({poly([q, 1])})", "The graph has a slant asymptote and no horizontal asymptote."
        why = "The numerator's degree is exactly one more than the denominator's, so the quotient behaves like a line."
    opts = ["The line y = 0 is a horizontal asymptote.", "The graph has a slant asymptote and no horizontal asymptote.",
            f"The line y = {m(F(p, q))} is a horizontal asymptote.", "The graph has no asymptotes of any kind.",
            "The line y = 1 is a horizontal asymptote."]
    return text(rng, f"Which describes the end behavior of f(x) = {fx}?", ans,
                [(o, "Compare the degrees of the numerator and the denominator.") for o in opts if o != ans],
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
        return num(rng, f"At which zero does the graph of p(x) = {fx} touch the x-axis without crossing it?", touch,
                   [(other, "There the multiplicity is odd, so the graph crosses."), (-touch, "Solve the factor for x."), (0, "0 is not a zero of p.")],
                   sub="zeros", tags=["polynomial", "multiplicity"],
                   why=f"The factor (x {sg(-touch)}) has even multiplicity, so the graph touches and turns at x = {m(touch)}.")
    n = rng.randint(1, 3)
    return num(rng, f"A polynomial p has real zeros at x = {m(a)} (multiplicity {j}) and x = {m(b)} (multiplicity "
                    f"{k}), and {n} pair{'s' if n > 1 else ''} of non-real complex zeros. What is the degree of p?",
               j + k + 2 * n,
               [(j + k + n, "Each pair of complex zeros counts as two."), (j + k, "Include the non-real zeros."), (2 + 2 * n, "Count each zero with its multiplicity.")],
               sub="zeros", tags=["polynomial", "degree"],
               why=f"Counting multiplicity: {j} + {k} + {2 * n} = {j + k + 2 * n}.")


def rf_inequality(rng, d):
    """Polynomial and rational inequalities."""
    a, b = sorted(rng.sample(range(-6, 7), 2))
    if d == "easy":
        gt = rng.random() < 0.5
        ans = f"x < {m(a)} or x > {m(b)}" if gt else f"{m(a)} < x < {m(b)}"
        return text(rng, f"What is the solution of (x {sg(-a)})(x {sg(-b)}) {'>' if gt else '<'} 0?"
                    .replace("(x + 0)", "(x)").replace("(x − 0)", "(x)"), ans,
                    [(f"{m(a)} < x < {m(b)}" if gt else f"x < {m(a)} or x > {m(b)}", "Test a value between the zeros to find the sign there."),
                     (f"x > {m(b)}", "The product is also positive when both factors are negative." if gt else "Both factors are positive there."),
                     (f"x < {m(a)}", "Check the sign of the product on each interval."), (f"x > {m(a)}", "The sign changes at each zero.")],
                    sub="inequalities", tags=["polynomial", "inequality"],
                    why=f"The product changes sign at x = {m(a)} and x = {m(b)}; it is negative between them and positive outside.")
    if d == "medium":
        ans = f"{m(a)} ≤ x < {m(b)}"
        return text(rng, f"What is the solution of (x {sg(-a)}) / (x {sg(-b)}) ≤ 0?".replace("(x + 0)", "(x)").replace("(x − 0)", "(x)"), ans,
                    [(f"{m(a)} ≤ x ≤ {m(b)}", "The quotient is undefined where the denominator is zero."),
                     (f"{m(a)} < x < {m(b)}", "The quotient equals 0 at the numerator's zero, which satisfies ≤."),
                     (f"x ≤ {m(a)} or x > {m(b)}", "There the quotient is positive."), (f"x < {m(b)}", "Left of both critical values the quotient is positive.")],
                    sub="inequalities", tags=["rational", "inequality"],
                    why=f"The quotient is negative between {m(a)} and {m(b)}, zero at x = {m(a)}, and undefined at x = {m(b)}.")
    c = rng.choice([v for v in range(-7, 8) if v not in (a, b)])
    pts = sorted([a, b, c])
    ans = f"{m(pts[0])} < x < {m(pts[1])} or x > {m(pts[2])}"
    return text(rng, f"For which values of x is p(x) = (x {sg(-pts[0])})(x {sg(-pts[1])})(x {sg(-pts[2])}) positive?"
                .replace("(x + 0)", "(x)").replace("(x − 0)", "(x)"), ans,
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
        return num(rng, f"What is the y-intercept of the graph of f(x) = {k}(x {sg(-a)}) / (x {sg(-c)})?".replace("1(", "("), val,
                   [(a, "That is the x-intercept."), (c, "That is the vertical asymptote."), (k, "That is the horizontal asymptote.")],
                   sub="graph_features", tags=["rational"], why=f"f(0) = {k}({m(-a)})/({m(-c)}) = {m(val)}.")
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
        return num(rng, f"If f(x) = {poly(f)} and g(x) = {poly(g)}, what is f(g({m(a)}))?", val,
                   [(_ev(g, _ev(f, a)), "That is g(f(a)); work from the inside out."), (_ev(f, a) * _ev(g, a), "Composition is not multiplication."),
                    (_ev(f, a) + _ev(g, a), "Substitute g's output into f.")],
                   sub="composition", tags=["composition"],
                   why=f"g({m(a)}) = {m(_ev(g, a))}, and f({m(_ev(g, a))}) = {m(val)}.")
    if d == "medium":
        xs = [1, 2, 3, 4]
        fv, gv = rng.sample(xs, 4), rng.sample(xs, 4)
        x = rng.choice(xs)
        val = fv[gv[x - 1] - 1]
        stim = table("Values of f and g", ["x", "f(x)", "g(x)"], [[i, fv[i - 1], gv[i - 1]] for i in xs])
        return num(rng, f"Using the table, what is f(g({x}))?", val,
                   [(gv[fv[x - 1] - 1], "That is g(f(x)); start with the inside function."), (fv[x - 1], "Apply g first."), (gv[x - 1], "Then apply f to that output.")],
                   sub="composition", tags=["composition", "table"], stim=stim,
                   why=f"g({x}) = {gv[x - 1]} and f({gv[x - 1]}) = {val}.")
    p, q, r = nz(rng, 2, 4), nz(rng, -5, 5), nz(rng, -4, 4)
    return text(rng, f"If f(x) = x² {sg(r)} and g(x) = {poly([p, q])}, which expression is f(g(x))?",
                poly([p * p, 2 * p * q, q * q + r]),
                [(poly([p, 0, p * r + q]), "That is g(f(x))."), (poly([p * p, 0, q * q + r]), "Squaring a binomial produces a middle term."),
                 (poly([p, q, r]), "Square the whole expression for g."), (poly([p * p, 2 * p * q, q * q]), "Add the constant after squaring.")],
                sub="composition", tags=["composition"],
                why=f"f(g(x)) = ({poly([p, q])})² {sg(r)} = {poly([p * p, 2 * p * q, q * q + r])}.")


def fc_inverse(rng, d):
    """Inverses of linear and rational functions."""
    a, b = nz(rng, 2, 6), nz(rng, -7, 7)
    if d == "easy":
        return text(rng, f"If f(x) = {poly([a, b])}, which is f⁻¹(x)?", f"(x {sg(-b)})/{a}",
                    [(f"(x {sg(b)})/{a}", "Undo the constant by subtracting it."), (f"x/{a} {sg(-b)}", "Subtract the constant before dividing."),
                     (f"{a}x {sg(-b)}", "Divide by the coefficient to undo the multiplication."), (f"1/({poly([a, b])})", "An inverse function is not a reciprocal.")],
                    sub="inverses", tags=["inverse"],
                    why=f"Solve y = {poly([a, b])} for x: x = (y {sg(-b)})/{a}.")
    if d == "medium":
        c = [1, 0, 0, b]
        x = rng.randint(-2, 3)
        out = _ev(c, x)
        return num(rng, f"If f(x) = x³ {sg(b)}, what is f⁻¹({m(out)})?", x,
                   [(_ev(c, out) if abs(out) < 6 else out - b, "f⁻¹ asks which input gives this output."),
                    (out - b, "Take the cube root after undoing the constant."), (-x if x else 1, "Check the sign of the cube root.")],
                   sub="inverses", tags=["inverse"],
                   why=f"Solve x³ {sg(b)} = {m(out)}: x³ = {m(out - b)}, so x = {m(x)}.")
    c = nz(rng, -5, 5)
    return text(rng, f"If f(x) = ({poly([a, b])}) / (x {sg(c)}), which is f⁻¹(x)?",
                f"({coef(-c, 'x')} {sg(b)}) / (x {sg(-a)})",
                [(f"(x {sg(c)}) / ({poly([a, b])})", "That is the reciprocal, not the inverse."),
                 (f"({coef(c, 'x')} {sg(b)}) / (x {sg(-a)})", "Check the sign when collecting the x terms."),
                 (f"({coef(-c, 'x')} {sg(b)}) / (x {sg(a)})", "Solving y(x + c) = ax + b gives x(y − a) on one side."),
                 (f"({poly([a, -b])}) / (x {sg(-c)})", "Swap the variables and solve; do not just change signs.")],
                sub="inverses", tags=["inverse", "rational"],
                why=f"From y(x {sg(c)}) = {poly([a, b])}: x(y − {a}) = {m(b)} − ({m(c)})y, so x = ({coef(-c, 'y')} {sg(b)})/(y {sg(-a)}).")


def fc_exp_log(rng, d):
    """Exponential and logarithmic functions as inverses."""
    b = rng.choice([2, 3, 5, 10])
    h, k = nz(rng, -5, 5), nz(rng, -5, 5)
    lg = f"log{str(b).translate(str.maketrans('0123456789', '₀₁₂₃₄₅₆₇₈₉'))}"
    if d == "easy":
        n = rng.randint(1, 4)
        return num(rng, f"If f(x) = {b}ˣ, what is f⁻¹({b ** n})?", n,
                   [(b ** n, "f⁻¹ returns the exponent, not the power."), (b, "That is the base."), (n + 1, "Count the factors of the base.")],
                   sub="exponential_log_inverses", tags=["inverse", "logarithm"],
                   why=f"f⁻¹(x) = {lg}(x), and {b}{sup(n)} = {b ** n}, so the value is {n}.")
    if d == "medium":
        return text(rng, f"If f(x) = {b}^(x {sg(-h)}) {sg(k)}, which is f⁻¹(x)?", f"{lg}(x {sg(-k)}) {sg(h)}",
                    [(f"{lg}(x {sg(k)}) {sg(-h)}", "Undo each shift with the opposite operation."), (f"{lg}(x {sg(-h)}) {sg(k)}", "The roles of the two shifts swap in the inverse."),
                     (shifted(h - k, f"{lg}(x)"), "Subtract k inside the logarithm."), (f"{b}^(x {sg(-k)}) {sg(h)}", "The inverse of an exponential is a logarithm.")],
                    sub="exponential_log_inverses", tags=["inverse", "logarithm"],
                    why=f"Solve y = {b}^(x {sg(-h)}) {sg(k)}: y {sg(-k)} = {b}^(x {sg(-h)}), so x = {lg}(y {sg(-k)}) {sg(h)}.")
    return text(rng, f"The function f(x) = {lg}(x {sg(-h)}) {sg(k)} has a vertical asymptote at x = {m(h)}. "
                     f"Which must be true of its inverse?",
                f"Its graph has a horizontal asymptote at y = {m(h)}.",
                [(f"Its graph has a vertical asymptote at x = {m(h)}.", "Inverses swap the roles of x and y."),
                 (f"Its graph has a horizontal asymptote at y = {m(k)}.", "The asymptote x = h becomes y = h."),
                 ("Its graph has no asymptotes.", "The inverse is an exponential function, which has a horizontal asymptote."),
                 (f"Its domain is x > {m(h)}.", "That is the domain of f; it becomes the range of the inverse.")],
                sub="exponential_log_inverses", tags=["inverse", "asymptote"],
                why="Reflecting across y = x swaps coordinates, so a vertical asymptote x = h becomes a horizontal asymptote y = h.")


def fc_transform(rng, d):
    """Transformations of functions."""
    p, q = nz(rng, -5, 6), nz(rng, -6, 6)
    h, k, a = nz(rng, -4, 4), nz(rng, -5, 5), rng.choice([2, 3, -1, -2])
    if d == "easy":
        return text(rng, f"The point ({m(p)}, {m(q)}) is on the graph of f. Which point must be on the graph of "
                         f"g(x) = f(x {sg(-h)}) {sg(k)}?", f"({m(p + h)}, {m(q + k)})",
                    [(f"({m(p - h)}, {m(q + k)})", "Replacing x with x − h shifts the graph right by h."), (f"({m(p + h)}, {m(q - k)})", "Adding k outside shifts the graph up by k."),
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
                [(f"({m(p * b)}, {m(q + k)})", "Multiplying the input by b compresses the graph horizontally by a factor of b."),
                 (f"({m(p)}, {m(b * q + k)})", "The factor is inside the function, so it affects x."),
                 (f"({m(p // b)}, {m(q - k)})", "Adding k outside shifts the graph up by k."), (f"({m(p * b)}, {m(q - k)})", "Check both transformations.")],
                sub="transformations", tags=["transformations", "dilation"],
                why=f"g({m(p // b)}) = f({b}({m(p // b)})) {sg(k)} = f({m(p)}) {sg(k)} = {m(q + k)}.")


def fc_inverse_table(rng, d):
    """Inverse values and invertibility from a table."""
    xs = sorted(rng.sample(range(-4, 9), 5))
    ys = rng.sample(range(-6, 12), 5)
    i = rng.randrange(5)
    stim = _vals(xs, ys)
    if d == "easy":
        return num(rng, f"The table gives values of an invertible function f. What is f⁻¹({m(ys[i])})?", xs[i],
                   [(ys[i], "f⁻¹ returns the input whose output is the given value."), (xs[(i + 1) % 5], "Find the column whose output is the given value."),
                    (F(1, ys[i]) if ys[i] else 1, "An inverse function is not a reciprocal.")],
                   sub="inverses", tags=["inverse", "table"], stim=stim, why=f"f({m(xs[i])}) = {m(ys[i])}, so f⁻¹({m(ys[i])}) = {m(xs[i])}.")
    if d == "medium":
        j = rng.randrange(5)
        ys2 = list(ys)
        ys2[j] = xs[i]
        while len(set(ys2)) < 5:
            j = (j + 1) % 5
            ys2 = list(ys)
            ys2[j] = xs[i]
        ys2 = ys2 if ys2[j] == xs[i] else ys2
        val = xs[j]
        return num(rng, f"The table gives values of an invertible function f. What is f⁻¹(f⁻¹({m(ys2[i])}))?" if ys2[i] != xs[i]
                   else f"The table gives values of an invertible function f. What is f⁻¹({m(ys2[j])})?", val if ys2[i] != xs[i] else xs[j],
                   [(xs[i], "Apply the inverse a second time."), (ys2[i], "Read the table from output to input."), (ys2[j], "Find the input, not the output.")],
                   sub="inverses", tags=["inverse", "table"], stim=_vals(xs, ys2),
                   why=f"f⁻¹({m(ys2[i])}) = {m(xs[i])}, and f⁻¹({m(xs[i])}) = {m(xs[j])}.")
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
    a, dd, k = rng.randint(2, 9), nz(rng, -8, 9), rng.randint(2, 9)
    fn = rng.choice(["sin", "cos"])
    fx = f"{a}{fn}(πx/{k}) {sg(dd)}"
    if d == "easy":
        what, val, why = rng.choice([("amplitude", a, f"The amplitude is the coefficient {a}."),
                                     ("maximum value", a + dd, f"The midline is y = {m(dd)} and the amplitude is {a}: {m(dd)} + {a}."),
                                     ("minimum value", dd - a, f"The midline is y = {m(dd)} and the amplitude is {a}: {m(dd)} − {a}.")])
        return num(rng, f"What is the {what} of f(x) = {fx}?", val,
                   [(v, "Separate the amplitude (the coefficient) from the midline (the constant).") for v in (a, a + dd, dd - a, dd, 2 * a) if v != val],
                   sub="sinusoidal", tags=["trig", "sinusoid"], why=why)
    if d == "medium":
        return num(rng, f"What is the period of f(x) = {fx}?", 2 * k,
                   [(k, "The period is 2π divided by the coefficient of x."), (F(k, 2), "Divide 2π by π/k."), (a, "That is the amplitude."), (2 * a, "The period comes from the coefficient of x.")],
                   sub="sinusoidal", tags=["trig", "period"], why=f"Period = 2π ÷ (π/{k}) = {2 * k}.")
    b = rng.randint(2, 6)
    return text(rng, f"What is the period of f(x) = {a}tan({b}x) {sg(dd)}?", f"π/{b}",
                [(f"2π/{b}", "Tangent repeats every π, not every 2π."), (f"{b}π", "Divide by the coefficient of x."), ("π", "The coefficient of x compresses the graph."),
                 (f"{2 * b}π", "Divide π by the coefficient of x.")],
                sub="sinusoidal", tags=["trig", "period", "tangent"], why=f"The tangent function has period π, so the period is π/{b}.")


def tf_model(rng, d):
    """Sinusoidal models in context."""
    lo, amp = rng.randint(1, 20), rng.randint(2, 15)
    hi, mid = lo + 2 * amp, lo + amp
    per = rng.choice([4, 6, 8, 10, 12, 24])
    ctx, u = rng.choice([("The height of a seat on a Ferris wheel", "meters"), ("The depth of water at a dock", "feet"),
                         ("The temperature in a greenhouse", "degrees")])
    base = f"{ctx} varies sinusoidally between a minimum of {count(lo, u)} and a maximum of {hi} {u}"
    if d == "easy":
        what, val = rng.choice([("amplitude", amp), ("midline value", mid)])
        return num(rng, f"{base}. What is the {what} of the sinusoidal model?", val,
                   [(v, "Amplitude is half the difference of the extremes; the midline is their average.") for v in (amp, mid, hi - lo, hi + lo, hi) if v != val],
                   sub="sinusoidal", tags=["trig", "model"],
                   why=f"Amplitude = ({hi} − {lo})/2 = {amp}; midline = ({hi} + {lo})/2 = {mid}.")
    if d == "medium":
        return text(rng, f"{base}, completing one cycle every {per} hours, and is at its midline and rising at "
                         f"t = 0. Which function models it?", f"{amp}sin(πt/{per // 2}) + {mid}",
                    [(f"{amp}sin({per}t) + {mid}", f"A period of {per} needs the coefficient 2π/{per}."), (f"{mid}sin(πt/{per // 2}) + {amp}", "The amplitude multiplies the sine; the midline is added."),
                     (f"{amp}cos(πt/{per // 2}) + {mid}", "Cosine starts at its maximum, not at the midline."), (f"{2 * amp}sin(πt/{per // 2}) + {mid}", "The amplitude is half the range.")],
                    sub="sinusoidal", tags=["trig", "model"],
                    why=f"Amplitude {amp}, midline {mid}, and coefficient 2π/{per} = π/{per // 2}; sine starts at the midline going up.")
    t = rng.choice([per // 4, per // 2, 3 * per // 4])
    val = {per // 4: mid, per // 2: lo, 3 * per // 4: mid}[t]
    return num(rng, f"{base}, completing one cycle every {per} hours, and is at its maximum at t = 0. What is "
                    f"its value at t = {count(F(per * {per // 4: 1, per // 2: 2, 3 * per // 4: 3}[t], 4), 'hours')}?", val,
               [(v, "A quarter of a cycle after the maximum the graph is at the midline; half a cycle after, at the minimum.") for v in (hi, lo, mid, amp) if v != val],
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
    base = rng.choice([F(1, 6), F(1, 4), F(1, 3), F(2, 3), F(3, 4), F(5, 6)])
    ang = base + 2 * k
    return text(rng, f"Which angle in the interval [0, 2π) is coterminal with {pi(ang)}?", pi(base),
                [(pi(base + 1), "Coterminal angles differ by multiples of 2π, not π."), (pi(2 - base), "Add or subtract full turns of 2π."),
                 (pi(1 - base) if base != F(1, 2) else pi(F(3, 2)), "Add or subtract full turns of 2π."), (pi(base / 2), "Do not halve the angle.")],
                sub="radians", tags=["trig", "coterminal"], why=f"{pi(ang)} − ({pi(2 * k)}) = {pi(base)}.")


def tf_triangle_laws(rng, d):
    """Law of Cosines and Law of Sines with exact angles."""
    if d == "easy":
        a = rng.randint(2, 12)
        A, B, ratio, name = rng.choice([(30, 90, 2, "sin 30° = 1/2 and sin 90° = 1"), (90, 30, F(1, 2), "sin 90° = 1 and sin 30° = 1/2")])
        val = a * ratio
        return num(rng, f"In triangle ABC, angle A measures {A}°, angle B measures {B}°, and side a (opposite A) "
                        f"has length {a}. What is the length of side b?", val,
                   [(a, "The sides are proportional to the sines of the opposite angles."), (a * ratio * 2, "Use a/sin A = b/sin B."), (F(a) / ratio if ratio != 2 else F(a, 2), "Check which side is opposite the larger angle.")],
                   sub="triangle_laws", tags=["trig", "law-of-sines"], why=f"a/sin A = b/sin B with {name}: b = {m(val)}.")
    if d == "medium":
        a, b, c = rng.choice([(3, 8, 7), (5, 8, 7), (7, 15, 13), (8, 15, 13), (5, 21, 19), (16, 21, 19)])
        return num(rng, f"Two sides of a triangle have lengths {a} and {b}, and the angle between them measures "
                        f"60°. What is the length of the third side?", c,
                   [(a + b, "The third side is shorter than the sum of the other two."), (b - a, "Use the Law of Cosines."), (c + 1, "c² = a² + b² − 2ab·cos 60° = a² + b² − ab.")],
                   sub="triangle_laws", tags=["trig", "law-of-cosines"],
                   why=f"c² = {a}² + {b}² − 2({a})({b})(1/2) = {a * a + b * b - a * b}, so c = {c}.")
    a, b, c = rng.choice([(3, 5, 7), (7, 8, 13), (5, 16, 19), (6, 10, 14), (9, 15, 21)])
    return num(rng, f"Two sides of a triangle have lengths {a} and {b}, and the angle between them measures 120°. "
                    f"What is the length of the third side?", c,
               [(c - 2, "cos 120° is negative, which makes the third side longer."), (a + b, "The third side is shorter than the sum of the other two."),
                (c + 1, "c² = a² + b² − 2ab·cos 120° = a² + b² + ab.")],
               sub="triangle_laws", tags=["trig", "law-of-cosines"],
               why=f"c² = {a}² + {b}² − 2({a})({b})(−1/2) = {a * a + b * b + a * b}, so c = {c}.")


# --------------------------------------------------------------------------- #
# trig_equations_identities
# --------------------------------------------------------------------------- #
def te_solve(rng, d):
    """Solve basic trigonometric equations on [0, 2π)."""
    sols = {("sin", "1/2"): "π/6 and 5π/6", ("sin", "−1/2"): "7π/6 and 11π/6", ("cos", "1/2"): "π/3 and 5π/3",
            ("cos", "−1/2"): "2π/3 and 4π/3", ("sin", "√2/2"): "π/4 and 3π/4", ("cos", "√2/2"): "π/4 and 7π/4",
            ("sin", "√3/2"): "π/3 and 2π/3", ("cos", "√3/2"): "π/6 and 11π/6", ("sin", "−√3/2"): "4π/3 and 5π/3",
            ("cos", "−√2/2"): "3π/4 and 5π/4", ("tan", "1"): "π/4 and 5π/4", ("tan", "−1"): "3π/4 and 7π/4"}
    (fn, v), right = rng.choice(list(sols.items()))
    if d == "easy":
        return text(rng, f"What are the solutions of {fn} x = {v} in the interval [0, 2π)?", f"x = {right}",
                    [(f"x = {o}", "Check each value's sign and reference angle.") for o in rng.sample([s for s in sols.values() if s != right], 5)],
                    sub="trig_equations", tags=["trig", "equations"],
                    why=f"The reference angle and the quadrants where {fn} has the required sign give x = {right}.")
    k = rng.choice([2, 3, 4])
    if d == "medium":
        c = rng.choice(["1/2", "−1/2", "√2/2", "√3/2"])
        return num(rng, f"How many solutions does {fn if fn != 'tan' else 'sin'}({k}x) = {c} have in the interval [0, 2π)?", 2 * k,
                   [(2, f"The graph completes {k} cycles on the interval."), (k, "Each cycle contributes two solutions."), (4 * k, "Each cycle contributes two solutions, not four."), (2 * k + 2, "Count two per cycle.")],
                   sub="trig_equations", tags=["trig", "equations"],
                   why=f"The function completes {k} cycles on [0, 2π) and reaches the value twice per cycle: {2 * k} solutions.")
    eq, right, why = rng.choice([
        ("2sin²x − sin x − 1 = 0", "x = π/2, 7π/6 and 11π/6", "(2sin x + 1)(sin x − 1) = 0 gives sin x = −1/2 or sin x = 1."),
        ("2cos²x − cos x − 1 = 0", "x = 0, 2π/3 and 4π/3", "(2cos x + 1)(cos x − 1) = 0 gives cos x = −1/2 or cos x = 1."),
        ("2sin²x + sin x = 0", "x = 0, π, 7π/6 and 11π/6", "sin x(2sin x + 1) = 0 gives sin x = 0 or sin x = −1/2."),
        ("2cos²x + cos x = 0", "x = π/2, 3π/2, 2π/3 and 4π/3", "cos x(2cos x + 1) = 0 gives cos x = 0 or cos x = −1/2."),
        ("sin²x = 1/4", "x = π/6, 5π/6, 7π/6 and 11π/6", "sin x = 1/2 or sin x = −1/2."),
        ("tan²x = 1", "x = π/4, 3π/4, 5π/4 and 7π/4", "tan x = 1 or tan x = −1.")])
    others = ["x = π/2, 7π/6 and 11π/6", "x = 0, 2π/3 and 4π/3", "x = 0, π, 7π/6 and 11π/6", "x = π/2, 3π/2, 2π/3 and 4π/3",
              "x = π/6, 5π/6, 7π/6 and 11π/6", "x = π/4, 3π/4, 5π/4 and 7π/4", "x = π/6 and 5π/6"]
    return text(rng, f"What are the solutions of {eq} in the interval [0, 2π)?", right,
                [(o, "Factor, solve for the trigonometric function, then find every angle in the interval.") for o in rng.sample([o for o in others if o != right], 5)],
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
    return text(rng, f"What is the value of {e}?", right,
                [(o, "The result must lie in the inverse function's restricted range.") for o in rng.sample([o for o in pool if o != right], 6)],
                sub="inverse_trig", tags=["trig", "inverse"],
                why="arcsin and arctan return angles in [−π/2, π/2] (open for arctan); arccos returns angles in [0, π]. "
                    f"The angle in that range with the required value is {right}.")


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
        return num(rng, f"If cos θ = {m(F(cs * q, h))} and θ is in Quadrant {quad}, what is tan θ?", val,
                   [(-val, f"Check the sign of tangent in Quadrant {quad}."), (F(cs * q, ss * p), "tan θ = sin θ / cos θ."), (F(ss * p, h), "That is sin θ.")],
                   sub="identities", tags=["trig", "identities"],
                   why=f"sin²θ = 1 − cos²θ gives sin θ = {m(F(ss * p, h))} in Quadrant {quad}; tan θ = sin θ/cos θ = {m(val)}.")
    val = F(cs * q, h)
    return num(rng, f"If sin θ = {m(F(ss * p, h))} and θ is in Quadrant {quad}, what is cos θ?", val,
               [(-val, f"Check the sign of cosine in Quadrant {quad}."), (F(h - p, h), "Use sin²θ + cos²θ = 1, not sin θ + cos θ = 1."), (F(q, p), "That is a ratio of the legs, not cosine.")],
               sub="identities", tags=["trig", "identities"],
               why=f"cos²θ = 1 − ({p}/{h})² = ({q}/{h})², and cosine is {'positive' if cs > 0 else 'negative'} in Quadrant {quad}.")


def te_identities(rng, d):
    """Simplify with identities; double-angle values."""
    if d == "easy":
        e, right, why = rng.choice([
            ("(1 − cos²x) / sin x", "sin x", "1 − cos²x = sin²x."), ("tan x · cos x", "sin x", "tan x = sin x / cos x."),
            ("(1 − sin²x) / cos x", "cos x", "1 − sin²x = cos²x."), ("sin x / tan x", "cos x", "Dividing by tan x multiplies by cos x / sin x."),
            ("sec x · cos x", "1", "sec x = 1 / cos x."), ("sec²x − tan²x", "1", "1 + tan²x = sec²x."),
            ("cos x · tan x · csc x", "1", "tan x = sin x/cos x and csc x = 1/sin x."), ("sin x · sec x", "tan x", "sec x = 1/cos x.")])
        return text(rng, f"Which is equivalent to {e}, wherever both are defined?", right,
                    [(o, "Rewrite everything in terms of sine and cosine.") for o in ["sin x", "cos x", "tan x", "1", "sec x", "csc x", "cot x"] if o != right],
                    sub="identities", tags=["trig", "identities"], why=why)
    p, q, h = rng.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (9, 40, 41)])
    if rng.random() < 0.5:
        p, q = q, p
    if d == "medium":
        val = F(2 * p * q, h * h)
        return num(rng, f"If sin θ = {p}/{h} and cos θ = {q}/{h}, what is sin(2θ)?", val,
                   [(F(2 * p, h), "sin(2θ) is not 2·sin θ."), (F(p * q, h * h), "The identity has a factor of 2."), (F(q * q - p * p, h * h), "That is cos(2θ).")],
                   sub="identities", tags=["trig", "double-angle"], why=f"sin(2θ) = 2 sin θ cos θ = 2({p}/{h})({q}/{h}) = {m(val)}.")
    val = F(h * h - 2 * p * p, h * h)
    return num(rng, f"If sin θ = {p}/{h}, what is cos(2θ)?", val,
               [(F(2 * q, h), "cos(2θ) is not 2·cos θ."), (-val, "cos(2θ) = 1 − 2sin²θ."), (F(q * q, h * h), "That is cos²θ.")],
               sub="identities", tags=["trig", "double-angle"], why=f"cos(2θ) = 1 − 2sin²θ = 1 − 2({p * p}/{h * h}) = {m(val)}.")


def te_sum(rng, d):
    """Angle-sum values and cofunctions."""
    if d == "easy":
        a = rng.choice([10, 15, 20, 25, 35, 40, 50, 55, 65, 70])
        return text(rng, f"Which is equal to sin {a}°?", f"cos {90 - a}°",
                    [(f"cos {a}°", "Sine and cosine are equal only at 45°."), (f"sin {90 - a}°", "The cofunction of sine is cosine."), (f"−cos {90 - a}°", "Both values are positive for acute angles."),
                     (f"cos {180 - a}°", "Use the complement, 90° − θ.")],
                    sub="identities", tags=["trig", "cofunction"], why=f"sin θ = cos(90° − θ), so sin {a}° = cos {90 - a}°.")
    e, right, why = rng.choice([
        ("sin 75°", "(√6 + √2)/4", "sin(45° + 30°) = sin 45° cos 30° + cos 45° sin 30°."),
        ("cos 75°", "(√6 − √2)/4", "cos(45° + 30°) = cos 45° cos 30° − sin 45° sin 30°."),
        ("sin 15°", "(√6 − √2)/4", "sin(45° − 30°) = sin 45° cos 30° − cos 45° sin 30°."),
        ("cos 15°", "(√6 + √2)/4", "cos(45° − 30°) = cos 45° cos 30° + sin 45° sin 30°."),
        ("sin 105°", "(√6 + √2)/4", "sin(60° + 45°) = sin 60° cos 45° + cos 60° sin 45°."),
        ("cos 105°", "(√2 − √6)/4", "cos(60° + 45°) = cos 60° cos 45° − sin 60° sin 45°.")])
    if d == "medium":
        return text(rng, f"What is the exact value of {e}?", right,
                    [(o, "Expand with the angle-sum or angle-difference formula.") for o in ["(√6 + √2)/4", "(√6 − √2)/4", "(√2 − √6)/4", "(√3 + 1)/2", "(√3 + √2)/2", "√6/4"] if o != right],
                    sub="identities", tags=["trig", "sum-formula"], why=why)
    a, b = rng.choice([("x", "y"), ("α", "β")])
    f, right = rng.choice([(f"sin({a} + {b})", f"sin {a} cos {b} + cos {a} sin {b}"), (f"sin({a} − {b})", f"sin {a} cos {b} − cos {a} sin {b}"),
                           (f"cos({a} + {b})", f"cos {a} cos {b} − sin {a} sin {b}"), (f"cos({a} − {b})", f"cos {a} cos {b} + sin {a} sin {b}")])
    opts = [f"sin {a} cos {b} + cos {a} sin {b}", f"sin {a} cos {b} − cos {a} sin {b}", f"cos {a} cos {b} − sin {a} sin {b}",
            f"cos {a} cos {b} + sin {a} sin {b}", f"sin {a} + sin {b}", f"cos {a} + cos {b}"]
    return text(rng, f"Which expression is equivalent to {f}?", right,
                [(o, "Recall the sum and difference formulas; sine mixes the functions, cosine pairs them with the opposite sign.") for o in opts if o != right],
                sub="identities", tags=["trig", "sum-formula"], why=f"{f} = {right}.")


# --------------------------------------------------------------------------- #
# polar_functions
# --------------------------------------------------------------------------- #
def pf_rose(rng, d):
    """Petals and extent of rose curves; classify limaçons."""
    a, n = rng.randint(2, 9), rng.randint(2, 7)
    fn = rng.choice(["cos", "sin"])
    if d == "easy":
        return num(rng, f"What is the greatest distance from the origin of a point on the polar curve r = {a}{fn}({n}θ)?", a,
                   [(n, "That value controls the number of petals."), (a * n, "The cosine or sine factor is at most 1."), (2 * a, "The maximum of |r| is the coefficient.")],
                   sub="polar_graphs", tags=["polar", "rose"], why=f"|{fn}({n}θ)| ≤ 1, so |r| ≤ {a}.")
    if d == "medium":
        val = n if n % 2 else 2 * n
        return num(rng, f"How many petals does the graph of the polar curve r = {a}{fn}({n}θ) have?", val,
                   [(2 * n if n % 2 else n, "For odd n there are n petals; for even n there are 2n."), (a, "That is the petal length."), (n + 1, "Count n petals (odd n) or 2n petals (even n).")],
                   sub="polar_graphs", tags=["polar", "rose"],
                   why=f"n = {n} is {'odd' if n % 2 else 'even'}, so the rose has {val} petals.")
    a, b = rng.sample(range(1, 9), 2)
    kind = "a limaçon with an inner loop" if a < b else "a dimpled or convex limaçon without an inner loop"
    return text(rng, f"Which describes the graph of the polar curve r = {a} + {coef(b, fn + ' θ')}?", kind.capitalize(),
                [(o.capitalize(), "Compare the constant term with the coefficient of the trigonometric term.") for o in
                 ["a limaçon with an inner loop", "a dimpled or convex limaçon without an inner loop", "a cardioid", "a circle through the origin",
                  f"a rose with {b} petals"] if o != kind],
                sub="polar_graphs", tags=["polar", "limacon"],
                why=f"Because {a} {'<' if a < b else '>'} {b}, r {'becomes negative for some angles, creating an inner loop' if a < b else 'is always positive, so there is no inner loop'}.")


def pf_value(rng, d):
    """Evaluate polar functions; distance from the origin."""
    a, b = rng.randint(1, 9), rng.randint(1, 9)
    th, s, c = rng.choice([("0", 0, 1), ("π/2", 1, 0), ("π", 0, -1), ("3π/2", -1, 0)])
    if d == "easy":
        fn, v = rng.choice([("sin", s), ("cos", c)])
        val = a + b * v
        return num(rng, f"For the polar function r = {a} + {coef(b, fn + ' θ')}, what is r when θ = {th}?", val,
                   [(a + b, "Evaluate the trigonometric function at the given angle."), (a - b, "Evaluate the trigonometric function at the given angle."), (a, "Check whether the trigonometric term is zero here.")],
                   sub="polar_graphs", tags=["polar"], why=f"{fn}({th}) = {v}, so r = {a} + {coef(b, f'({m(v)})')} = {m(val)}.")
    if d == "medium":
        val = abs(a - b) if a != b else a + b
        ask = "least" if a != b else "greatest"
        return num(rng, f"For the polar curve r = {a} + {coef(b, 'cos θ')}, what is the {ask} distance from the origin "
                        f"among the points where θ = 0 and θ = π?", val,
                   [(a + b if ask == "least" else 0, "Compare |r| at the two angles."), (a, "Include the cosine term."), (b, "Add or subtract the constant.")],
                   sub="polar_graphs", tags=["polar", "distance"],
                   why=f"At θ = 0, r = {a + b}; at θ = π, r = {a - b}. Distance from the origin is |r|.")
    neg, dec = rng.random() < 0.5, rng.random() < 0.5
    a0, a1 = sorted(rng.sample(["0", "π/6", "π/4", "π/3", "π/2", "2π/3", "3π/4", "π"], 2),
                    key=["0", "π/6", "π/4", "π/3", "π/2", "2π/3", "3π/4", "π"].index)
    grow = neg == dec     # |r| grows when r moves away from 0
    right = "It is increasing." if grow else "It is decreasing."
    return text(rng, f"For {a0} ≤ θ ≤ {a1}, the polar function r = f(θ) is {'negative' if neg else 'positive'} and "
                     f"{'decreasing' if dec else 'increasing'}. Which is true of the distance between the point "
                     f"(r, θ) and the origin on that interval?", right,
                [("It is decreasing." if grow else "It is increasing.", "Distance is |r|: ask whether r is moving toward 0 or away from it."),
                 ("It is constant.", "r is changing."), ("It is negative.", "Distance is never negative."),
                 ("It cannot be determined.", "The sign and direction of r determine how |r| behaves.")],
                sub="polar_graphs", tags=["polar", "rates"],
                why=f"Distance from the origin is |r|. A {'negative' if neg else 'positive'} r that is "
                    f"{'decreasing' if dec else 'increasing'} is moving {'away from' if grow else 'toward'} 0, so the "
                    f"distance is {'increasing' if grow else 'decreasing'}.")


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
                [(f"({coef(k, '√2')}, {pi(a)})", "Check the quadrant of the point.") for a in (F(1, 4), F(3, 4), F(5, 4), F(7, 4)) if a != ang]
                + [(f"({k}, {pi(ang)})", "r = √(x² + y²).")],
                sub="polar_coordinates", tags=["polar"],
                why=f"r = √({k * k} + {k * k}) = {coef(k, '√2')}, and the point lies in the quadrant where θ = {pi(ang)}.")


# The other topic-level skills that use these families are assembled in
# precalc_topics; trig_functions stays here because the ACT uses it too.
from . import precalc_graphs as _pg  # noqa: E402  (graph-reading families; they come last in a list)

FAMILIES = table_of(
    ("rates_of_change", [rc_average, rc_function_type, rc_concavity, rc_compare, rc_context, _pg.pg_avg_rate, _pg.pg_piecewise]),
    ("trig_functions", [tf_unit_circle, tf_sinusoid, tf_model, tf_radians, tf_triangle_laws]),
    ("polar_functions", [pp_convert, pf_rose, pf_value, pf_points, _pg.pg_polar]),
)
