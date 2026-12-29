"""Further AP Precalculus families and the course's topic-level skills."""
from __future__ import annotations

from .ap_core import F, coef, m, nz, pi, poly, sg, sup, table, table_of, text
from . import precalc_core as _core, precalc_gen as _p, precalc_graphs as _pg, topics_apprecalc as _t
from .calc_topics import lim_vertical
from .precalc_core import spread
from .util import joined


# --------------------------------------------------------------------------- Unit 1

def pm_model_select(rng, d):
    """Choosing a function model from a table of values."""
    xs = [0, 1, 2, 3, 4]
    a, b, c = nz(rng, 1, 4), nz(rng, -5, 6), rng.randint(-6, 9)
    base, start = rng.choice([2, 3]), rng.randint(1, 5)
    lin = [b * x + c for x in xs]
    quad = [a * x * x + b * x + c for x in xs]
    expo = [start * base ** x for x in xs]
    kind = {"easy": rng.choice(["linear", "exponential"]), "medium": rng.choice(["quadratic", "exponential", "linear"]),
            "hard": rng.choice(["quadratic", "exponential"])}[d]
    ys = {"linear": lin, "quadratic": quad, "exponential": expo}[kind]
    stim = table("Values of a function f", ["x", "f(x)"], [[str(x), m(y)] for x, y in zip(xs, ys)])
    reason = {"linear": f"The first differences are constant ({m(b)}), which marks a linear function.",
              "quadratic": f"The first differences change, but the second differences are constant ({m(2 * a)}), which marks a quadratic function.",
              "exponential": f"Each output is {base} times the one before: a constant ratio marks an exponential function."}[kind]
    if d != "hard":
        diffs = [q - p for p, q in zip(ys, ys[1:])]
        changes = ", ".join(m(v) for v in diffs[:-1]) + f" and {m(diffs[-1])}"
        notes = {"linear": f"The changes are {changes}. They are not equal.", "quadratic": f"The changes are {changes}. " + ("They are equal already, so the function is linear." if kind == "linear" else "They do not rise or fall by equal steps."),
                 "exponential": "The quotients of neighboring outputs are not equal.", "logarithmic": f"The changes are {changes}. The changes of a logarithm shrink toward 0 as x grows."}
        return text(rng, "Based on the table, which type of function best models the data?", kind.capitalize(),
                    [(o.capitalize(), notes[o]) for o in notes if o != kind],
                    stim=stim, sub="model_selection", tags=["functions", "models"], qtype="data_interpretation", why=reason)
    nxt = a * 25 + b * 5 + c if kind == "quadratic" else start * base ** 5
    wrong = ([(ys[4] + (ys[4] - ys[3]), "The differences are not constant; the second differences are."),
              (ys[4] + 2 * a, "Add the next first difference, not the second difference."), (2 * ys[4] - ys[2], "Extend the pattern in the differences.")]
             if kind == "quadratic" else
             [(ys[4] + (ys[4] - ys[3]), "The outputs grow by a constant ratio, not a constant difference."),
              (ys[4] + base, "Multiply by the common ratio."), (ys[4] * base * base, "Multiply by the ratio once.")])
    return spread(rng, "Assuming the pattern in the table continues, what is f(5)?", nxt, wrong, stim=stim,
               sub="model_selection", tags=["functions", "models"], qtype="data_interpretation",
               why=reason + f" Continuing the pattern gives f(5) = {m(nxt)}.")


def pm_end_behavior(rng, d):
    """End behavior, multiplicity and complex zeros of polynomials."""
    lead, n = nz(rng, -6, 6), rng.randint(2, 7)
    rest = [nz(rng, -9, 9) for _ in range(2)]
    f = joined(coef(lead, 'x' + sup(n)), coef(rest[0], 'x'), m(rest[1]))
    up_right = lead > 0
    up_left = up_right if n % 2 == 0 else not up_right
    if d == "easy":
        side = rng.choice(["∞", "−∞"])
        ans = ("∞" if up_right else "−∞") if side == "∞" else ("∞" if up_left else "−∞")
        return text(rng, f"For f(x) = {f}, what does f(x) approach as x approaches {side}?", ans,
                    [("−∞" if ans == "∞" else "∞", f"When x is a very {'large positive' if side == '∞' else 'large negative'} number, x{sup(n)} is {'positive' if side == '∞' or n % 2 == 0 else 'negative'}, and the coefficient {m(lead)} is {'positive' if lead > 0 else 'negative'}."),
                     ("0", "A polynomial of degree 1 or more is unbounded at both ends."),
                     (m(lead), "The leading coefficient is not a limit of the function.")],
                    sub="end_behavior", tags=["polynomials", "end-behavior"],
                    why=f"For large |x| the term {coef(lead, 'x' + sup(n))} dominates. "
                        f"Its degree is {'even' if n % 2 == 0 else 'odd'} and its coefficient is "
                        f"{'positive' if lead > 0 else 'negative'}, so f(x) approaches {ans}.")
    if d == "medium":
        word = lambda up: "rises" if up else "falls"
        say = lambda l, r: f"It {word(l)} to the left and {word(r)} to the right"
        right, even = say(up_left, up_right), n % 2 == 0
        note = lambda l, r: (f"The degree is {'even: both ends go the same way' if even else 'odd: the ends go opposite ways'}." if (l == r) != even else
                             f"The leading coefficient is {'positive, so the right end rises' if lead > 0 else 'negative, so the right end falls'}.")
        return text(rng, f"Which statement describes the end behavior of the graph of f(x) = {f}?", right,
                    [(say(l, r), note(l, r)) for l in (True, False) for r in (True, False) if (l, r) != (up_left, up_right)],
                    sub="end_behavior", tags=["polynomials", "end-behavior"],
                    why=f"The degree is {'even' if n % 2 == 0 else 'odd'} and the leading coefficient is "
                        f"{'positive' if lead > 0 else 'negative'}. {right}.")
    if rng.random() < 0.5:
        a, b = rng.sample(range(-6, 7), 2)
        p = rng.choice([2, 3])
        fa, fb = (f"(x {sg(-a)})" if a else "x"), (f"(x {sg(-b)})" if b else "x")
        right = (f"It touches the x-axis at x = {m(a)} without crossing" if p == 2 else f"It crosses the x-axis at x = {m(a)}, flattening as it does")
        return text(rng, f"How does the graph of f(x) = {fa}{sup(p)}{fb} behave at x = {m(a)}?", right,
                    [(f"It crosses the x-axis at x = {m(a)}, flattening as it does" if p == 2 else f"It touches the x-axis at x = {m(a)} without crossing",
                      "Even multiplicity: touches and turns. Odd multiplicity: crosses."),
                     (f"It crosses the x-axis at x = {m(a)} without flattening, as a line does", f"That is what a factor to the first power does. Here the power is {p}."),
                     (f"It does not meet the x-axis at x = {m(a)}", f"f({m(a)}) = 0, so the graph has the point ({m(a)}, 0).")],
                    sub="multiplicity", tags=["polynomials", "zeros"],
                    why=f"The zero at x = {m(a)} has multiplicity {p}, which is {'even' if p == 2 else 'odd'}: f "
                        f"{'does not change' if p == 2 else 'changes'} sign there.")
    re, im, k = nz(rng, -5, 5), rng.randint(1, 6), rng.randint(1, 3)
    reals = rng.sample(range(-6, 7), k)
    deg = 2 + k
    names = [f"{m(re)} + {coef(im, 'i')}"] + [m(r) for r in reals]
    return spread(rng, f"A polynomial with real coefficients has the zeros {', '.join(names[:-1])} and {names[-1]}. "
                    f"What is the least possible degree of the polynomial?", deg,
               [(deg - 1, "Non-real zeros of a real polynomial come in conjugate pairs."), (deg + 1, "Only the non-real zero brings a partner."),
                (2 * (k + 1), "Real zeros do not need partners."), (k, "That counts only the real zeros."), (2, "That counts only the non-real zero and its conjugate."), (deg + 2, "No zero is forced beyond the ones named and the conjugate.")],
               sub="complex_zeros", tags=["polynomials", "zeros", "complex"], fmt=lambda v: str(int(v)),
               why=f"The conjugate {m(re)} − {coef(im, 'i')} must also be a zero. With {k} real zero{'s' if k > 1 else ''}, the "
                   f"degree is at least {deg}.")


# --------------------------------------------------------------------------- Unit 2

def xm_equations(rng, d):
    """Exponential and logarithmic equations."""
    b = rng.choice([2, 3, 5])
    if d == "easy":
        k, c = rng.randint(2, 4), nz(rng, -4, 4)
        return spread(rng, f"What value of x satisfies {b}^(x {sg(c)}) = {b ** k}?", k - c,
                   [(k + c, "Subtract, do not add, when isolating x."), (k, "Account for the constant in the exponent."),
                    (b ** k - c, "Write " + str(b ** k) + " as a power of " + str(b) + " first.")],
                   sub="exponential_equations", tags=["exponential", "equations"],
                   why=f"{b ** k} = {b}{sup(k)}, so x {sg(c)} = {k} and x = {m(k - c)}.")
    if d == "medium":
        k, c = rng.randint(1, 3), nz(rng, -6, 6)
        return spread(rng, f"What value of x satisfies log{''.join(chr(0x2080 + int(ch)) for ch in str(b))}(x {sg(c)}) = {k}?",
                   b ** k - c,
                   [(b * k - c, "A logarithm equation converts to a power, not a product."), (b ** k + c, "Subtract the constant after converting."),
                    (k ** b - c, "The base of the logarithm is the base of the power."), (b ** k, f"That is x {sg(c)}. {'Subtract' if c > 0 else 'Add'} {abs(c)}."), (b ** (k + 1) - c, f"That goes with the value {k + 1} of the logarithm."), (F(b) ** (k - 1) - c, f"That goes with the value {k - 1} of the logarithm."), (k - c, "The logarithm has to be undone first.")],
                   sub="logarithmic_equations", tags=["logarithms", "equations"],
                   why=f"Rewrite in exponential form: x {sg(c)} = {b}{sup(k)} = {b ** k}, so x = {m(b ** k - c)}.")
    base, k = rng.choice([(2, 2), (2, 3), (2, 4), (2, 5), (2, 6), (3, 1), (3, 2), (3, 3), (4, 2), (5, 1), (5, 2), (6, 1), (6, 2), (10, 1), (10, 2)])
    T = base ** k
    small = rng.choice([v for v in range(1, T) if T % v == 0 and v * v < T])       # x(x − a) = T for x = T/small
    x0, a = T // small, T // small - small
    lg = "log" + "".join(chr(0x2080 + int(ch)) for ch in str(base))
    return spread(rng, f"What value of x satisfies {lg}(x) + {lg}(x − {a}) = {k}?", x0,
               [(a - x0, "A logarithm needs a positive input, so the negative root is rejected."),
                (F(base ** k + a, 2), "The logs combine into a product, x(x − " + str(a) + "), not a sum."),
                (base ** k, "Combine the logarithms before converting."), (small, f"x(x − {a}) is {small * (small - a):,} for this number, not {T}.".replace("-", "−")), (x0 + a, "Factor the quadratic equation and check the signs."), (x0 + 1, "Check it in the original equation.")],
               sub="logarithmic_equations", tags=["logarithms", "equations"],
               why=f"{lg}(x(x − {a})) = {k} gives x² − {coef(a, 'x')} − {base ** k} = 0, so x = {x0} or x = {m(a - x0)}. Only "
                   f"x = {x0} makes both logarithms defined.")


def xm_growth(rng, d):
    """Exponential growth and decay models."""
    if d == "easy":
        a0, t, n = rng.choice([50, 100, 200, 300, 500]), rng.choice([2, 3, 4, 5, 10]), rng.randint(2, 4)
        halving = rng.random() < 0.4
        after = lambda k: F(a0, 2 ** k) if halving else a0 * 2 ** k
        val, periods = after(n), f"Count the periods: {t * n} ÷ {t} = {n}."
        wrong = [(0, "Each period takes away half of what is left, not half of the starting amount.")] if halving else [
            (a0 * 2 * n, f"{n} periods make a factor of 2{sup(n)}, not 2·{n}."), (a0 * (n + 1), f"That adds {a0} in every period. Doubling adds as much as is there already.")]
        return spread(rng, f"A quantity starts at {a0} and {'halves' if halving else 'doubles'} every {t} hours. What is "
                        f"its value after {t * n} hours?", val,
                   [(after(n + 1), "That is one period too many. " + periods), (after(n - 1), "That is one period too few. " + periods), *wrong, (after(1), "That is the value after one period. " + periods)],
                   sub="exponential_models", tags=["exponential", "models"], fmt=lambda v: f"{float(v):.10g}",
                   why=f"{t * n} hours is {n} periods, so the value is {a0}·{'(1/2)' if halving else '2'}{sup(n)} = {float(val):.10g}.")
    if d == "medium":
        pct = rng.choice([2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25])
        grow = rng.random() < 0.5
        base = f"{(100 + pct) / 100:g}" if grow else f"{(100 - pct) / 100:g}"
        a0 = rng.choice([40, 120, 250, 800, 1500])
        right = f"It {'increases' if grow else 'decreases'} by {pct}% each year"
        return text(rng, f"The value of an investment after t years is modeled by V(t) = {a0}({base})ᵗ. Which statement "
                         f"describes how the value changes?", right,
                    [(f"It {'decreases' if grow else 'increases'} by {pct}% each year", "A base above 1 means growth; a base below 1 means decay."),
                     (f"It {'increases' if grow else 'decreases'} by {base}% each year", "Compare the base with 1: the difference is the rate."),
                     (f"It {'increases' if grow else 'decreases'} by {a0} each year", "That is the initial value; an exponential model changes by a constant percentage.")],
                    sub="exponential_models", tags=["exponential", "models", "percent"],
                    why=f"The base {base} is 1 {'+' if grow else '−'} {pct / 100:g}, so the value changes by {pct}% per year.")
    h, n = rng.choice([3, 5, 6, 8, 12, 20]), rng.randint(2, 5)
    return spread(rng, f"A sample decays according to A(t) = A₀(1/2)^(t/{h}), with t in days. After how many days is "
                    f"1/{2 ** n} of the original sample left?", h * n,
               [(h * 2 ** n, "The number of half-lives is the exponent, " + str(n) + ", not " + str(2 ** n) + "."), (h, "That is one half-life."),
                (F(h, n), "Multiply the half-life by the number of half-lives.")],
               sub="exponential_models", tags=["exponential", "models", "half-life"],
               why=f"1/{2 ** n} = (1/2){sup(n)}, so t/{h} = {n} and t = {h * n} days.")


def xm_semilog(rng, d):
    """Semi-log plots and linearised exponential data."""
    if d == "easy" and rng.random() < 0.6:
        a, step = rng.randint(2, 9), rng.choice([2, 3, 4, 5, 10])
        geometric = rng.random() < 0.6
        ys = [a * step ** i for i in range(4)] if geometric else [a + step * i for i in range(4)]
        right = "log y against x" if geometric else "y against x"
        return text(rng, f"For x = 0, 1, 2 and 3, the values of y are {', '.join(str(v) for v in ys)}. Which plot of "
                         f"these data is a straight line?", right,
                    [(o, n) for o, n in (("y against log x", "That is a line when equal factors of x, not equal steps, add equal amounts to y."), ("log y against x", f"The quotients of neighboring y-values are not equal, so log y does not rise by equal steps."),
                                         ("y against x", f"y rises by {ys[1] - ys[0]}, then by {ys[2] - ys[1]}: not by equal steps."),
                                         ("y against x²", f"From x² = 0 to 1 y rises by {ys[1] - ys[0]}, and from 1 to 4 by {ys[2] - ys[1]}. The slope is not constant."),
                                         ("y² against x", f"y² is {ys[0] ** 2}, {ys[1] ** 2} and {ys[2] ** 2} for the first three points: not equal steps.")) if o != right],
                    sub="semi_log", tags=["exponential", "semi-log"],
                    why=(f"Each y is {step} times the one before, so y = {a}·{step}ˣ is exponential and log y is linear in x."
                         if geometric else
                         f"y rises by {step} each time, so y = {a} + {step}x is already linear in x."))
    if d == "easy":
        which = rng.choice(["semi", "linear", "ratio"])
        prompt, right = {
            "semi": ("When the logarithm of y is plotted against x, the points lie on a straight line. Which type of function models y in terms of x?", "Exponential"),
            "linear": ("When y is plotted against x on ordinary axes, the points lie on a straight line. Which type of function models y in terms of x?", "Linear"),
            "ratio": ("In a data set, y is multiplied by the same factor each time x increases by 1. On which kind of plot will the data appear linear?", "A semi-log plot, with a logarithmic scale for y")}[which]
        opts = (["Exponential", "Linear", "Quadratic", "Logarithmic"] if which != "ratio" else
                ["A semi-log plot, with a logarithmic scale for y", "An ordinary plot of y against x", "A plot of y against x²", "No plot can make such data linear"])
        notes = {"Exponential": "Then y itself would curve upward or downward ever more steeply, not lie on a line.", "Linear": "Then y itself, not its logarithm, would lie on a line.",
                 "Quadratic": "The logarithm of a quadratic function is not linear in x." if which == "semi" else "A quadratic function gives a parabola on ordinary axes.",
                 "Logarithmic": "Then y would lie on a line when plotted against the logarithm of x.", "An ordinary plot of y against x": "There equal factors make a curve, not a line.",
                 "A plot of y against x²": "That makes some quadratic data linear, not data with a constant factor.", "No plot can make such data linear": "Equal factors in y are equal steps in log y, so a logarithmic scale works."}
        return text(rng, prompt, right, [(o, notes[o]) for o in opts if o != right],
                    sub="semi_log", tags=["exponential", "semi-log"],
                    why="On ordinary axes a straight line is the graph of y = a + bx, a linear function." if which == "linear" else
                        "If y = a·bˣ then log y = log a + x·log b, which is linear in x. Exponential data therefore look linear on a semi-log plot.")
    c, slope, k = rng.choice([(1, 0.5, 2), (2, 0.5, 2), (1, 1, 1), (2, 1, 2), (3, 0.5, 4), (1, 0.25, 4), (2, 2, 1), (0, 1, 2),
                              (1, 0.5, 4), (3, 1, 1), (2, 0.25, 8), (0, 0.5, 6)])
    line = f"log₁₀ y = {joined(c, coef(slope, 'x'))}"
    if d == "medium":
        return spread(rng, f"Data on a semi-log plot follow the line {line}. What is the value of y when x = 0?", 10 ** c,
                   [(c if c > 1 else 5, "That is log₁₀ y; convert back to y." if c > 1 else "y = 10 raised to the power " + str(c) + "."),
                    (10 ** (c + 1), "At x = 0 the slope term contributes nothing."), (10 * c if c > 1 else 11, f"y is 10 raised to the power {c}, not 10 times {c}." if c > 1 else "y is 10 raised to the power 1, and nothing is added."),
                    (10 ** (c + 2), f"The power of 10 is {c}, the value of the line at x = 0.")],
                   sub="semi_log", tags=["exponential", "semi-log"],
                   why=f"At x = 0, log₁₀ y = {c}, so y = 10{sup(c)} = {10 ** c}.")
    factor = round(10 ** (slope * k))
    return spread(rng, f"Data on a semi-log plot follow the line {line}. By what factor is y multiplied when x increases "
                    f"by {k}?", factor,
               [(slope * k if slope * k != factor else 2, "That is the change in log₁₀ y; convert it to a factor."),
                (factor * 10, "Only the slope term changes; the constant does not matter."),
                (factor * 100, "The factor is 10 raised to the change in log₁₀ y."), (k, "Use the slope: log₁₀ y rises by slope × " + str(k) + ".")],
               sub="semi_log", tags=["exponential", "semi-log"],
               why=f"log₁₀ y increases by {slope:g} × {k} = {slope * k:g}, so y is multiplied by 10^{slope * k:g} = {factor}.")


# --------------------------------------------------------------------------- Unit 3

TAN = [(F(1, 6), "√3/3"), (F(1, 4), "1"), (F(1, 3), "√3"), (F(2, 3), "−√3"), (F(3, 4), "−1"), (F(5, 6), "−√3/3"),
       (F(7, 6), "√3/3"), (F(5, 4), "1"), (F(4, 3), "√3"), (F(5, 3), "−√3"), (F(7, 4), "−1"), (F(11, 6), "−√3/3"), (1, "0"), (0, "0")]


def ts_tangent(rng, d):
    """The tangent function."""
    b = rng.choice([2, 3, 4, 5, 6, F(1, 2), F(1, 3)])
    arg = f"{b}x" if F(b).denominator == 1 else f"x/{F(b).denominator}"
    if d == "easy":
        return text(rng, f"What is the period of f(x) = tan({arg})?", pi(1 / F(b)),
                    [(pi(2 / F(b)), "Tangent repeats every π, not every 2π."), (pi(F(b)), "Divide π by the coefficient of x. Do not multiply." if F(b) > 1 else f"Dividing by {m(F(b))} is multiplying by {m(1 / F(b))}."), (pi(F(1, 2) / F(b)), "That is half a period: the distance from a zero to the next asymptote."),
                     (pi(1) if F(b) != 1 else pi(2), "The coefficient of x changes the period.")],
                    sub="tangent_function", tags=["trig", "tangent"],
                    why=f"tan x has period π, so tan({arg}) has period π ÷ {m(F(b))} = {pi(1 / F(b))}.")
    if d == "medium":
        return text(rng, f"What is the smallest positive value of x at which the graph of f(x) = tan({arg}) has a "
                         f"vertical asymptote?", f"x = {pi(F(1, 2) / F(b))}",
                    [(f"x = {pi(1 / F(b))}", "That is a zero of the function, where the graph crosses the x-axis."),
                     (f"x = {pi(F(1, 2) * F(b))}", "Divide π/2 by the coefficient of x." + (" Do not multiply." if F(b) > 1 else "")), (f"x = {pi(F(3, 2) / F(b))}", "There is an asymptote there too, but not the first one."),
                     (f"x = {pi(F(1, 2))}" if F(b) != 1 else "x = π", "The coefficient of x shifts the asymptotes.")],
                    sub="tangent_function", tags=["trig", "tangent", "asymptotes"],
                    why=f"tan u is undefined when u = π/2. Setting {arg} = π/2 gives x = {pi(F(1, 2) / F(b))}.")
    ang, val = rng.choice([t for t in TAN[:12] if t[0] > F(1, 2)])      # past the first quadrant: the sign must be reasoned out
    quad = "II" if ang < 1 else "III" if ang < F(3, 2) else "IV"
    ref = 1 - ang if quad == "II" else ang - 1 if quad == "III" else 2 - ang
    others = [v for v in ("√3/3", "1", "√3", "−√3", "−1", "−√3/3", "0") if v != val]
    neg = ("−" + val) if not val.startswith("−") else val[1:]
    wrong = [neg] + [o for o in rng.sample(others, len(others)) if o != neg][:3]
    return text(rng, f"What is the exact value of tan({pi(ang)})?", val,
                [(w, f"In Quadrant {quad} the sine and the cosine have {'the same sign' if quad in ('I', 'III') else 'opposite signs'}, so the tangent is {'positive' if quad in ('I', 'III') else 'negative'}." if w == neg else
                  "That is the tangent of a multiple of π." if w == "0" else f"The reference angle is {pi(ref)}, and tan({pi(ref)}) = {val.lstrip('−')}.") for w in wrong],
                sub="tangent_function", tags=["trig", "tangent", "unit-circle"],
                why=f"The reference angle is {pi(ref)}, whose tangent is {val.lstrip('−')}. In Quadrant {quad} the tangent is {'positive' if quad == 'III' else 'negative'}, so tan({pi(ang)}) = {val}.")


SIN_FACTORS = [("(sin x − 1)", 1, "sin x = 1 has 1 solution"), ("(sin x + 1)", 1, "sin x = −1 has 1 solution"),
               ("(2 sin x − 1)", 2, "sin x = 1/2 has 2 solutions"), ("(2 sin x + 1)", 2, "sin x = −1/2 has 2 solutions"),
               ("sin x", 2, "sin x = 0 has 2 solutions"), ("(sin x − 2)", 0, "sin x = 2 has no solution"),
               ("(sin x + 3)", 0, "sin x = −3 has no solution"), ("(2 sin x − √3)", 2, "sin x = √3/2 has 2 solutions"),
               ("(2 sin x + √2)", 2, "sin x = −√2/2 has 2 solutions")]


def te_count(rng, d):
    """Counting solutions of trigonometric equations on an interval."""
    fmt = lambda v: str(int(v))
    if d == "easy":
        fn = rng.choice(["sin", "cos"])
        c, n = rng.choice([("1/2", 2), ("−1/2", 2), ("1", 1), ("−1", 1), ("2", 0), ("√3/2", 2), ("−√2/2", 2), ("0", 2), ("3/2", 0), ("1/3", 2), ("−3/4", 2)])
        return spread(rng, f"How many solutions does {fn} x = {c} have on the interval 0 ≤ x < 2π?", n,
                   [(v, {0: f"{c} is between −1 and 1, so the graph reaches it.", 1: "One solution in a cycle is right only for the values 1 and −1." if n == 2 else f"{c} is greater than 1, so the graph never reaches it.",
                         2: f"{c} is {'greater than 1, so the graph never reaches it' if n == 0 else 'reached only once in a cycle, at the top or the bottom of the wave'}.", 3: "In one full cycle the graph meets a horizontal line at most twice.", 4: "In one full cycle the graph meets a horizontal line at most twice."}[v]) for v in range(5) if v != n],
                   sub="trig_equation_solutions", tags=["trig", "equations"], fmt=fmt,
                   why=f"Values strictly between −1 and 1 are reached twice per cycle, ±1 once, and values outside "
                       f"[−1, 1] never: {n} solution{'s' if n != 1 else ''}.")
    if d == "medium":
        k = rng.randint(2, 5)
        fn = rng.choice(["sin", "cos"])
        c, per = rng.choice([("1/2", 2), ("−1/2", 2), ("1", 1), ("−1", 1), ("√3/2", 2), ("0", 2)])
        return spread(rng, f"How many solutions does {fn}({k}x) = {c} have on the interval 0 ≤ x < 2π?", per * k,
                   [(per, "The graph completes " + str(k) + " cycles on this interval."), (per * k * 2, "Count the solutions in one cycle, then multiply by the number of cycles."),
                    (k, "Each cycle contributes " + str(per) + " solution" + ("s" if per > 1 else "") + ".") if per > 1 else (2 * k, "±1 is reached only once in each cycle, at the top or the bottom of the wave."),
                    (per * k + 1, f"The interval stops before 2π, so a solution at 0 is not counted again at 2π."), (per * (k - 1), f"{fn}({k}x) goes through {k} full cycles, not {k - 1}.")],
                   sub="trig_equation_solutions", tags=["trig", "equations", "period"], fmt=fmt,
                   why=f"{fn}({k}x) completes {k} cycles on [0, 2π), each with {per} solution{'s' if per > 1 else ''}: {per * k}.")
    (f1, n1, w1), (f2, n2, w2) = rng.sample(SIN_FACTORS, 2)
    total = n1 + n2
    return spread(rng, f"How many solutions does {f1}{f2} = 0 have on the interval 0 ≤ x < 2π?".replace(")sin x", ")·sin x"), total,
               [(v, f"Here {w1}, and {w2}. Add the two counts.") for v in (range(total + 2) if total < 3 else range(total - 2, total + 3)) if v != total],
               sub="trig_equation_solutions", tags=["trig", "equations", "factoring"], fmt=fmt,
               why=f"Set each factor to zero: {w1}, and {w2}. Together that is {total}.")


# --------------------------------------------------------------------------- Unit 3: a point on a circle (topics 3.2 and 3.3)

_TRIPLES = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (9, 40, 41)]
_HALVES = {"1/6": ("√3", ""), "1/4": ("√2", "√2"), "1/3": ("", "√3")}          # 2·cos and 2·sin of π/6, π/4, π/3
_CIRCLE = [(F(1, 6), "1/6", 1, 1, "I"), (F(1, 4), "1/4", 1, 1, "I"), (F(1, 3), "1/3", 1, 1, "I"),
           (F(2, 3), "1/3", -1, 1, "II"), (F(3, 4), "1/4", -1, 1, "II"), (F(5, 6), "1/6", -1, 1, "II"),
           (F(7, 6), "1/6", -1, -1, "III"), (F(5, 4), "1/4", -1, -1, "III"), (F(4, 3), "1/3", -1, -1, "III"),
           (F(5, 3), "1/3", 1, -1, "IV"), (F(7, 4), "1/4", 1, -1, "IV"), (F(11, 6), "1/6", 1, -1, "IV")]


def uc_circle_point(rng, d):
    """The point where a terminal ray meets a circle: from the point to sine, cosine and tangent, and from the angle
    to the point."""
    if d == "hard":
        a, ref, sx, sy, quad = rng.choice(_CIRCLE)
        half = rng.randint(2, 9)
        c, s = _HALVES[ref]
        size = lambda k, root: f"{k if k > 1 or not root else ''}{root}"
        pt = lambda x, y, p, q: f"({'−' if p < 0 else ''}{x}, {'−' if q < 0 else ''}{y})"
        X, Y = size(half, c), size(half, s)
        bigger = pt(size(2 * half, c), size(2 * half, s), sx, sy)
        wrong = [(pt(Y, X, sx, sy), "The first coordinate is r cos θ and the second is r sin θ.") if X != Y else
                 (bigger, "The cosine and the sine of this angle each have a 2 underneath."),
                 (pt(X, Y, -sx, sy), f"The angle is in Quadrant {quad}. Check the sign of x there."),
                 (pt(X, Y, sx, -sy), f"The angle is in Quadrant {quad}. Check the sign of y there."), (bigger, "The cosine and the sine of this angle each have a 2 underneath.")]
        return text(rng, f"An angle of {pi(a)} radians is in standard position. Where does its terminal ray meet the circle of radius {2 * half} "
                         f"centered at the origin?", pt(X, Y, sx, sy), wrong, sub="unit_circle", tags=["trig", "unit-circle", "coordinates"],
                    why=f"The point is (r cos θ, r sin θ) with r = {2 * half}. The reference angle is {pi(F(ref))} and the angle is in Quadrant {quad}, "
                        f"which gives {pt(X, Y, sx, sy)}.")
    x, y, r = rng.choice(_TRIPLES)
    if rng.random() < 0.5:
        x, y = y, x
    if r <= 17:
        k = rng.choice([1, 2])
        x, y, r = x * k, y * k, r * k
    sx, sy = (1, 1) if d == "easy" else rng.choice([(-1, 1), (-1, -1), (1, -1)])
    x, y = sx * x, sy * y
    n = lambda v: f"{v}".replace("-", "−")
    fr = lambda p, q: ("−" if (p < 0) != (q < 0) else "") + f"{F(abs(p), abs(q))}"
    vals = {"sin": (y, r, "y/r"), "cos": (x, r, "x/r"), "tan": (y, x, "y/x")}
    fn = rng.choice(["sin", "cos", "tan"] if d == "medium" else ["sin", "cos"])
    p, q, rule = vals[fn]
    others = [g for g in vals if g != fn]
    wrong = [(fr(vals[g][0], vals[g][1]), f"That is {g} θ, which is {vals[g][2]}.") for g in others]
    wrong += [(fr(-p, q), "Keep the signs of the coordinates. The radius is positive.") if d == "medium" else
              (fr(q, p), f"The ratio is upside down: {fn} θ = {rule}."), (fr(q, p), f"The ratio is upside down: {fn} θ = {rule}.")]
    return text(rng, f"The terminal ray of an angle θ in standard position meets the circle of radius {r} centered at the origin at the point "
                     f"({n(x)}, {n(y)}). What is {fn} θ?", fr(p, q), wrong, sub="unit_circle", tags=["trig", "unit-circle", "coordinates"],
                why=f"{fn} θ = {rule} = {fr(p, q)}, with x = {n(x)}, y = {n(y)} and r = {r}.")


# The pg_ families (precalc_graphs) show a graph to read; they come last in
# each list, so a lesson deals them after the families that were there before.
# polynomial_functions, exponential_functions and logarithmic_functions are what the skills ``polynomials``,
# ``exponential`` and ``logarithms`` draw from in this course (``Course.sources`` in ap_exams.py).
FAMILIES = {**_core.FAMILIES, **table_of(
    ("function_models", [_p.fc_transform, pm_model_select, pm_end_behavior, _t.mo_inverse, _t.mo_piecewise, _t.mo_domain, _pg.pg_transform, _pg.pg_poly_zeros]),
    ("rational_asymptotes", [_p.rf_asymptote, _p.rf_end_behavior, _p.rf_domain_intercept, _pg.pg_rational_asym]),
    ("rational_zeros", [_p.rf_zeros, _p.rf_inequality, lim_vertical, _pg.pg_rational_holes]),
    ("function_composition_inverses", [_p.fc_compose, _p.fc_inverse, _t.cp_graph, _p.fc_inverse_table, _t.cp_decompose, _t.iv_restrict, _pg.pg_exp_log]),
    ("exp_log_models", [_p.fc_exp_log, xm_equations, xm_growth, _t.mv_errors, xm_semilog, _t.iv_exp_log, _pg.pg_model_fit, _pg.pg_semilog]),
    # The laws of sines and cosines are in Unit 4 (4.8.D.2), which the exam does not assess.
    ("unit_circle_trig", [_p.tf_unit_circle, _p.tf_radians, uc_circle_point, _t.uc_slope, _t.uc_radian]),
    ("sinusoidal_functions", [_t.pd_period, _p.tf_sinusoid, _t.sg_circle, _p.tf_model, _t.ss_shift, _t.sf_frequency, ts_tangent, _t.rc_reciprocal, _pg.pg_sinusoid, _pg.pg_tangent]),
    ("inverse_trig_equations", [_p.te_solve, _p.te_inverse, te_count, _t.ti_inequality, _t.iv_trig, _t.te_general]),
    ("trig_identities", [_p.te_pythagorean, _p.te_identities, _p.te_sum, _t.ti_rewrite]),
)}
