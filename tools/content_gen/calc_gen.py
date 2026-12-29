"""AP Calculus AB/BC families: limits, derivatives, integrals, differential
equations and applications (the eight units AB and BC share).

Same ``FAMILIES`` contract as the other generators; every answer is computed
with exact fractions. BC-only topics live in calc_bc.py.

Every wrong option is a mistake a student makes in this very question, with a note that names
it. ``num`` and ``text`` below never invent a number to fill a place: a draw that leaves fewer
than three different mistakes raises ``Degenerate`` and is drawn again (``retrying``). Until
v3.21 a quarter of the options in some families were random numbers with the note "This comes
from a small arithmetic slip", which taught nothing.
"""
from __future__ import annotations

import math

from .ap_core import Degenerate, F, coef, ep, m, num_str, nz, pi, pick, retrying, root, sg, sup, table, table_of, text as _text  # noqa: F401
from .util import bracket, count, joined, term, units

DNE = "The limit does not exist."


# --------------------------------------------------------------------------- #
# building a question from the family's own mistakes
# --------------------------------------------------------------------------- #
def _whole(t):
    return t.lstrip("−-").replace(",", "").isdigit()


def num(rng, prompt, val, wrong, *, sub, why, est=80, tags=(), stim=None, fmt=num_str, qtype="multiple_choice"):
    """A question whose answer is a number. ``wrong`` is a list of ``(value, note)``, likeliest
    first; those equal to the answer or to each other are dropped. Three are chosen so that the
    answer is the smallest, the largest or in between about equally often."""
    right, seen, below, above = fmt(val), [float(val)], [], []
    for v, note in wrong:
        if any(abs(float(v) - s) < 1e-9 for s in seen):
            continue
        seen.append(float(v))
        (below if v < val else above).append((fmt(v), note))
    ways = [k for k in range(4) if k <= len(below) and 3 - k <= len(above)]
    if not ways:
        raise Degenerate(prompt)
    for turn in range(12):
        k = rng.choice(ways)
        lo, hi = list(below), list(above)
        if turn > 3 or rng.random() < 0.3:                      # now and then the mistakes that look like the answer first
            lo.sort(key=lambda p: _whole(p[0]) != _whole(right))
            hi.sort(key=lambda p: _whole(p[0]) != _whole(right))
        chosen = lo[:k] + hi[:3 - k]
        # The answer is not the only positive, the only negative or the only whole number among the options.
        if (val == 0 or any(t.startswith(("-", "−")) == (val < 0) and t != "0" for t, _ in chosen)) and any(_whole(t) == _whole(right) for t, _ in chosen):
            break
    return _text(rng, prompt, right, chosen, sub=sub, why=why, est=est, tags=tags, stim=stim, qtype=qtype)


def text(rng, prompt, right, wrong, *, sub, why, est=80, tags=(), stim=None, qtype="multiple_choice"):
    """A question whose options are expressions or statements."""
    kept = {}
    for option, note in wrong:
        if option != right:
            kept.setdefault(option, note)
    if len(kept) < 3:
        raise Degenerate(prompt)
    return _text(rng, prompt, right, list(kept.items())[:3], sub=sub, why=why, est=est, tags=tags, stim=stim, qtype=qtype)


def poly(coeffs, var="x") -> str:
    """Coefficients from the highest power down: poly([3, 0, -2, 5]) -> '3x³ − 2x + 5'."""
    top = len(coeffs) - 1

    def one(c, letters):
        if letters and F(c).denominator > 1:                       # '(3/2)x²': '3/2x²' can be read as 3/(2x²)
            return f"{'−' if c < 0 else ''}({m(abs(c))}){letters}"
        return term(c, letters) if letters else m(c)
    return joined(*(one(c, "" if i == top else var + ("" if top - i == 1 else sup(top - i))) for i, c in enumerate(coeffs)))


def ekx(k) -> str:
    """e^(kx) with a tidy exponent: eˣ, e^(−x), e^(3x)."""
    return "eˣ" if k == 1 else f"e^({coef(k, 'x')})"


def fact(c, var="x") -> str:
    """The factor that is 0 at c: '(x − 2)', '(x + 2)', and 'x' for 0."""
    return var if c == 0 else f"({var} {sg(-c)})"


def named(c, name) -> str:
    """A number times a named function: '3 sin x', '−ln x'."""
    return {1: "", -1: "−"}.get(c, m(c) + " ") + name


def ratio(p, q) -> str:
    """'6/4 = 3/2', but '3/2' alone when there is nothing to reduce."""
    first = f"{m(p)}/{m(q)}" if q > 0 else f"{m(p)}/({m(q)})"
    return first if first == m(F(p, q)) else f"{first} = {m(F(p, q))}"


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


def _anti(c):
    """Antiderivative coefficients, with constant 0."""
    n = len(c)
    return [F(k, n - i) for i, k in enumerate(c)] + [0]


def _int(c, a, b):
    """Exact definite integral of a polynomial from a to b."""
    return _ev(_anti(c), F(b)) - _ev(_anti(c), F(a))


def _steps(c, a, b):
    """'[x² + 3x] from 1 to 4 = 28 − 4 = 24'."""
    A = _anti(c)
    hi, lo = _ev(A, F(b)), _ev(A, F(a))
    return f"[{poly(A)}] from {m(a)} to {m(b)} = {m(hi)} − {bracket(lo)} = {m(hi - lo)}"


# --------------------------------------------------------------------------- #
# Unit 1: limits and continuity
# --------------------------------------------------------------------------- #
@retrying
def lim_algebraic(rng, d):
    """Direct substitution, factor-and-cancel, then rationalizing / cubes."""
    a = nz(rng, -5, 6)
    if d == "easy":
        c = [nz(rng, -4, 4), nz(rng, -5, 5), rng.randint(-6, 6)]
        val = _ev(c, a)
        return num(rng, f"What is the limit of {poly(c)} as x approaches {m(a)}?", val,
                   [(c[0] * a + c[1] * a + c[2], f"Square {bracket(a)} before multiplying by {m(c[0])}."),
                    (_ev(c, -a), f"That substitutes {m(-a)} for x, not {m(a)}."),
                    (_ev(_d(c), a), "That is the slope of the curve at the point, not the limit."),
                    (_ev([c[0], -c[1], c[2]], a) if a > 0 else -c[0] * a * a + c[1] * a + c[2], "Check the sign of the term in x." if a > 0 else f"The square of {m(a)} is positive."),
                    (val - c[2], "The constant term is part of the limit."), (c[0] * a * a + c[1] + c[2], "The term in x is multiplied by the value of x.")],
                   sub="evaluate_limits", tags=["limits"],
                   why=f"A polynomial is continuous, so substitute x = {m(a)}: the limit is {m(val)}.")
    if d == "medium":
        b = nz(rng, -6, 6)
        if b == -a or b == a:
            raise Degenerate
        top, val = poly([1, b - a, -a * b]), a + b
        return num(rng, f"What is the limit of ({top}) / {fact(a)} as x approaches {m(a)}?", val,
                   [(0, "0/0 does not mean 0. Factor and cancel first."),
                    (b - a, f"That is the coefficient of x. After canceling, substitute x = {m(a)} into x {sg(b)}."),
                    (a - b, f"The numerator factors as {fact(a)}{fact(-b)}. Check the sign of {abs(b)}."),
                    (-a - b, f"Substitute x = {m(a)}, not {m(-a)}, and check the sign of {abs(b)}."),
                    (b, f"That is only the constant in the factor that is left. Add x = {m(a)} to it."),
                    (-a * b, "That is the constant term of the numerator, not the value of the factor that is left.")],
                   sub="evaluate_limits", tags=["limits", "factoring"],
                   why=f"{top} = {fact(a)}{fact(-b)}. Cancel the common factor and substitute: "
                       f"{m(a)} {sg(b)} = {m(val)}.")
    a = rng.randint(2, 9)
    if rng.random() < 0.6:
        k = rng.choice([1, 2, 3, 4, 5, 6])
        val, inside = F(k, 2 * a), f"√({coef(k, 'x')} + {a * a})"
        return num(rng, f"What is the limit of ({inside} − {a}) / x as x approaches 0?", val,
                   [(F(k, a), f"The conjugate {inside} + {a} tends to {a} + {a} = {2 * a}, not to {a}."),
                    (0, "0/0 does not mean 0. Multiply by the conjugate first."), (F(1, 2 * a), f"The numerator becomes {k}x, so the factor {k} stays.") if k > 1 else (F(1, a * a), f"The denominator tends to {a} + {a}, not to {a}·{a}."),
                    (F(k, 2 * a * a), f"The root of {a * a} is {a}. The denominator tends to 2·{a}."),
                    (F(2 * a, k), "The fraction is upside down.") if k > 1 else (2 * a, "That is what the denominator tends to. The limit is its reciprocal.")],
                   sub="evaluate_limits", tags=["limits", "conjugate"],
                   why=f"Multiply top and bottom by {inside} + {a}: the quotient becomes "
                       f"{k}/({inside} + {a}), which tends to {ratio(k, 2 * a)}.")
    val = 3 * a * a
    return num(rng, f"What is the limit of (x³ − {a ** 3}) / (x − {a}) as x approaches {a}?", val,
               [(a * a, f"The factor that is left is x² + {a}x + {a * a}. All three terms count."),
                (0, "0/0 does not mean 0. Factor the difference of cubes first."),
                (2 * a * a, f"The factor that is left has three terms, x² + {a}x + {a * a}, and each tends to {a * a}."),
                (3 * a, f"That is 3x at x = {a}. The limit is the derivative of x³ there, 3x²."), (3 * a ** 3, f"The factor that is left has degree 2: each of its terms tends to {a}², not {a}³."), (a ** 3, "That is the constant in the numerator, not the limit.")],
               sub="evaluate_limits", tags=["limits", "factoring"],
               why=f"x³ − {a ** 3} = (x − {a})(x² + {a}x + {a * a}). After canceling, substitute "
                   f"x = {a}: 3·{a * a} = {val}.")


@retrying
def lim_infinity(rng, d):
    """End behavior of rational functions (and a radical at −∞)."""
    p, q = nz(rng, -6, 6), nz(rng, 2, 7)
    b, c = nz(rng, -9, 9), nz(rng, -9, 9)
    if d == "easy":
        val, k = F(p, q), rng.choice([v for v in range(1, 10) if v != abs(c)])
        return num(rng, f"What is the limit of ({poly([p, b, k])}) / ({poly([q, 0, c])}) as x approaches ∞?",
                   val, [(0, "The degrees are equal, so the limit is the ratio of the leading coefficients."),
                         (F(q, p), f"The coefficient from the numerator, {m(p)}, goes on top."),
                         (F(k, c), "The constants do not matter for large x. The leading terms do."), (-val, "Check the signs of the leading coefficients."),
                         (F(p + b + k, q + c) if q + c else F(b, c), "That is the value at x = 1, not the behavior for large x." if q + c else "The leading terms decide, not the other coefficients.")],
                   sub="limits_at_infinity", tags=["limits", "infinity"],
                   why=f"Top and bottom both have degree 2, so the limit is the ratio of the leading coefficients: {ratio(p, q)}.")
    if d == "medium":
        if rng.random() < 0.5:
            pr = f"What is the limit of ({poly([p, b])}) / ({poly([q, 0, c])}) as x approaches ∞?"
            right, why = "0", f"The denominator has the higher degree. For large x the quotient behaves like {coef(p, 'x')}/({q}x²) = {m(F(p, q)) if F(p, q).denominator == 1 else f'({m(F(p, q))})'}/x, which tends to 0."
            wrong = [(m(F(p, q)), "The ratio of the leading coefficients is the limit only when the degrees are equal."),
                     ("∞" if p > 0 else "−∞", "The numerator grows without bound, but the denominator grows much faster."),
                     (m(F(b, c)), "The constants do not matter for large x."),
                     ("−∞" if p > 0 else "∞", "The denominator grows much faster than the numerator.")]
        else:
            pr = f"What is the limit of ({poly([p, 0, b])}) / ({poly([q, c])}) as x approaches ∞?"
            right = "∞" if p > 0 else "−∞"
            why = (f"The numerator has the higher degree. For large x the quotient behaves like "
                   f"{m(F(p, q)) if F(p, q).denominator == 1 else f'({m(F(p, q))})'}x, which tends to {right}.").replace(" 1x", " x").replace(" −1x", " −x")
            wrong = [(m(F(p, q)), "The ratio of the leading coefficients is the limit only when the degrees are equal."),
                     ("0", "For that the denominator would need the higher degree."),
                     ("−∞" if p > 0 else "∞", f"The leading coefficients are {m(p)} and {q}, so the quotient is {'positive' if p > 0 else 'negative'} for large x."),
                     (m(F(b, c)), "The constants do not matter for large x.")]
        return text(rng, pr, right, wrong, sub="limits_at_infinity", tags=["limits", "infinity"], why=why)
    a, q = rng.randint(2, 6), rng.randint(2, 5)
    val = F(-a, q)
    return num(rng, f"What is the limit of √({a * a}x² + {abs(b)}) / ({poly([q, c])}) as x approaches −∞?", val,
               [(F(a, q), "For x < 0, √(x²) = −x. The root is positive and the denominator is negative."),
                (F(-a * a, q), f"√({a * a}x²) is {a} times |x|, not {a * a} times."),
                (0, "Top and bottom both grow like |x|, so the limit is not 0."), (F(-q, a), f"The root is in the numerator, so {a} goes on top."), (F(a * a, q), f"Two things: √({a * a}x²) is {a}|x|, and the denominator is negative.")],
               sub="limits_at_infinity", tags=["limits", "infinity"],
               why=f"For x far below 0, √({a * a}x²) = −{a}x, so the quotient behaves like "
                   f"−{a}x/({q}x) = {m(val)}.")


@retrying
def lim_piecewise(rng, d):
    """One-sided limits and continuity of a piecewise function."""
    a = rng.randint(-3, 4)
    p, q = nz(rng, -4, 4), rng.randint(-6, 6)
    left = p * a + q
    if d == "easy":
        r, s = nz(rng, -3, 3), rng.randint(-6, 6)
        right = r * a * a + s
        if right == left or a == 0:
            raise Degenerate
        side, val, other = rng.choice([("left", left, right), ("right", right, left)])
        own = [(p + q, f"Substitute x = {m(a)}, not 1."), (q, f"That is the constant alone. Add {bracket(p)}·{bracket(a)}."), (p * a, "The constant term is part of the limit."), (-p * a + q, f"The product {bracket(p)}·{bracket(a)} is {m(p * a)}.")] if side == "left" else \
              [(r * a + s, f"Square {bracket(a)} first: the piece has x²."), (-r * a * a + s, f"The square of {m(a)} is positive, and its coefficient is {m(r)}."), (r * a * a, "The constant term is part of the limit."), (s, f"That is the constant alone. Add {bracket(r)}·{a * a}.")]
        return num(rng, f"Let f(x) = {poly([p, q])} for x < {m(a)} and f(x) = {poly([r, 0, s])} for "
                        f"x ≥ {m(a)}. What is the limit of f(x) as x approaches {m(a)} from the {side}?",
                   val, [(other, f"That is the limit from the other side. On the {side} of {m(a)} the {'first' if side == 'left' else 'second'} piece applies.")] + own + [(F(left + right, 2), "A one-sided limit uses one piece only. Averages play no part.")],
                   sub="one_sided_limits", tags=["limits", "piecewise"],
                   why=f"On the {side} of {m(a)}, f follows the {'first' if side == 'left' else 'second'} piece; "
                       f"substituting x = {m(a)} gives {m(val)}.")
    if d == "medium":
        k = left - a * a
        if a == 0:
            raise Degenerate
        return num(rng, f"Let f(x) = x² + k for x < {m(a)} and f(x) = {poly([p, q])} for x ≥ {m(a)}. "
                        f"For what value of k is f continuous at x = {m(a)}?", k,
                   [(left, "That is the value both pieces must share, not k itself."),
                    (left + a * a, f"Subtract {a * a}, the value of x² at the boundary."),
                    (-k, "Check the sign when solving for k."), (q, f"Match the pieces at x = {m(a)}, not at x = 0."), (left - a, f"Subtract x² = {a * a}, not x."), (left - 2 * a, "Continuity compares values. That uses the derivative of x²."), (left + a, f"Subtract x² = {a * a} from the common value.")],
                   sub="continuity", tags=["continuity", "piecewise"],
                   why=f"Continuity needs the pieces to agree at x = {m(a)}: {a * a} + k = {m(left)}, "
                       f"so k = {m(k)}.")
    case = rng.choice(["jump", "hole"])
    rt = left if case == "hole" else left + nz(rng, -4, 4)
    fa = left + nz(rng, 1, 5) if case == "hole" else rng.choice([left, rt])
    pr = (f"As x approaches {m(a)} from the left, f(x) approaches {m(left)}. As x approaches {m(a)} from the right, f(x) approaches {m(rt)}. "
          f"Also, f({m(a)}) = {m(fa)}. Which statement is true?")
    opts = {"jump": f"The limit of f(x) as x approaches {m(a)} does not exist, and f is not continuous there.",
            "hole": f"The limit of f(x) as x approaches {m(a)} exists, but f is not continuous there.",
            "cont": f"The limit of f(x) as x approaches {m(a)} exists, and f is continuous there.",
            "both": f"The limit of f(x) as x approaches {m(a)} does not exist, but f is continuous there."}
    why = (f"{m(left)} and {m(rt)} differ, so the two-sided limit does not exist, and without a limit f cannot be continuous." if case == "jump" else
           f"Both one-sided limits are {m(left)}, so the limit is {m(left)}. It differs from f({m(a)}) = {m(fa)}, so f is not continuous there.")
    notes = {"jump": "The one-sided limits agree, so the limit exists.",
             "hole": "The one-sided limits differ, so the limit does not exist.",
             "cont": f"The limit would have to exist and equal f({m(a)}) = {m(fa)}." if case == "hole" else "The one-sided limits differ, so there is no limit, and f is not continuous.",
             "both": "Continuity includes that the limit exists. Without a limit there is no continuity."}
    return text(rng, pr, opts[case], [(opts[k], notes[k]) for k in ("hole", "jump", "cont", "both") if k != case], sub="continuity", tags=["continuity"], why=why)


@retrying
def lim_table(rng, d):
    """Estimate a limit from a table of nearby values."""
    a = rng.randint(-2, 5)
    L = rng.randint(-6, 9)
    k = rng.choice([1, 2, 3, -1, -2])
    M = L if d != "medium" else L + nz(rng, 2, 5)
    hs = [0.1, 0.01, 0.001]
    xs = [round(a - h, 3) for h in hs] + [round(a + h, 3) for h in reversed(hs)]
    ys = [round(L - k * h, 4) for h in hs] + [round(M + k * h, 4) for h in reversed(hs)]
    stim = table("Selected values of f", ["x"] + [m(x) for x in xs], [["f(x)"] + [m(y) for y in ys]])
    pr = f"The table gives values of a function f near x = {m(a)}."
    if d == "medium":
        return text(rng, pr + f" Based on the table, what is the limit of f(x) as x approaches {m(a)}?", DNE,
                    [(m(L), "That is only the limit from the left."),
                     (m(M), "That is only the limit from the right."),
                     (m(F(L + M, 2)), "Averaging the one-sided limits does not give a limit.")],
                    sub="estimate_limits", tags=["limits", "table"], stim=stim,
                    why=f"From the left the values approach {m(L)}; from the right they approach {m(M)}. "
                        f"The one-sided limits differ, so the limit does not exist.")
    fa = L + rng.choice([-5, -4, -3, -2, 2, 3, 4, 5])
    extra = f" It is also known that f({m(a)}) = {m(fa)}." if d == "hard" else ""
    wrong = [(ys[0], f"That is f({m(xs[0])}). The values closer to {m(a)} are still moving, toward {m(L)}."), (a, "That is the x-value being approached, not the limit of f(x)."),
             (ys[-1], f"That is f({m(xs[-1])}). The values closer to {m(a)} are still moving, toward {m(L)}."), (ys[2], f"That is f({m(xs[2])}), close to the limit. The values on both sides head for {m(L)}.")]
    if d == "hard":
        wrong.insert(0, (fa, f"That is f({m(a)}). The limit describes the values near {m(a)}, not the value at {m(a)}."))
        wrong.append((F(L + fa, 2), f"The value f({m(a)}) plays no part in the limit, so there is nothing to average."))
    return num(rng, pr + extra + f" What is the best estimate of the limit of f(x) as x approaches {m(a)}?", L, wrong,
               sub="estimate_limits", tags=["limits", "table"], stim=stim, fmt=m,
               why=f"From both sides the values of f(x) come closer and closer to {m(L)}, so the limit is {m(L)}"
                   + (f", although f({m(a)}) = {m(fa)}." if d == "hard" else "."))


@retrying
def lim_trig(rng, d):
    """Special trigonometric limits."""
    a, b = rng.sample([2, 3, 4, 5, 6, 7, 8, 9], 2)
    if d == "easy":
        val, expr = F(a, b), f"sin({a}x) / ({b}x)"
        why = f"Since sin(u)/u → 1, write sin({a}x)/({b}x) = ({a}/{b})·sin({a}x)/({a}x). The limit is {ratio(a, b)}."
        wrong = [(F(b, a), f"The {a} comes from the sine in the numerator, so it goes on top."), (1, f"sin(u)/u → 1 needs the same u above and below. Here it is {a}x above and {b}x below."), (0, "0/0 does not mean 0."),
                 (a, f"The {b} in the denominator stays."), (F(1, b), f"The {a} inside the sine matters: sin({a}x) is close to {a}x."), (a * b, f"Divide by {b}, do not multiply.")]
    elif d == "medium":
        fn = rng.choice(["sin", "tan"])
        val, expr = F(a, b), f"{fn}({a}x) / sin({b}x)"
        why = f"Near 0, {fn}({a}x) is close to {a}x and sin({b}x) is close to {b}x, so the quotient tends to {ratio(a, b)}."
        wrong = [(F(b, a), f"The {a} comes from the numerator, so it goes on top."), (1, f"Each part is close to its own angle, {a}x and {b}x, and these are not equal."), (0, "0/0 does not mean 0."),
                 (a, f"The denominator is close to {b}x, not to x."), (F(1, b), f"The numerator is close to {a}x, not to x."), (a - b, "Divide the two coefficients, do not subtract them.")]
    else:
        den = rng.choice([1, 1, b])
        val, expr = F(a * a, 2 * den), f"(1 − cos({a}x)) / {'x²' if den == 1 else f'({den}x²)'}"
        why = f"Near 0, 1 − cos(u) is close to u²/2. With u = {a}x the numerator is close to {a * a}x²/2, so the limit is {ratio(a * a, 2 * den)}."
        wrong = [(F(a, 2 * den), f"The angle is squared: ({a}x)² = {a * a}x²."), (F(a * a, den), "1 − cos(u) is close to u²/2, not to u²."), (0, "0/0 does not mean 0."), (F(1, 2 * den), f"The {a} inside the cosine matters."),
                 (F(2 * a * a, den), "1 − cos(u) is close to u²/2: divide by 2, do not multiply."), (F(-a * a, 2 * den), "cos u is at most 1, so the numerator is never negative.")]
    return num(rng, f"What is the limit of {expr} as x approaches 0?", val, wrong, sub="evaluate_limits", tags=["limits", "trig"], why=why)


@retrying
def lim_discontinuity(rng, d):
    """Holes and vertical asymptotes of a rational function."""
    a, b, c = rng.sample([v for v in range(-7, 8) if v], 3)
    if b == -a or b == -c:
        raise Degenerate
    f = f"({fact(a)}{fact(-b)}) / ({fact(a)}{fact(c)})"
    if d == "easy":
        return num(rng, f"Let f(x) = {f}. At what value of x does the graph of f have a vertical asymptote?",
                   c, [(a, f"The factor {fact(a)} cancels, which leaves a hole there, not an asymptote."),
                       (-b, "There the numerator is 0: the graph crosses the x-axis."),
                       (-c, f"The factor {fact(c)} is 0 at x = {m(c)}, not at x = {m(-c)}."), (-a, f"The factor {fact(a)} is 0 at x = {m(a)}, and it cancels."), (b, f"The numerator's factor {fact(-b)} does not give an asymptote.")],
                   sub="discontinuities", tags=["continuity", "asymptotes"],
                   why=f"After {fact(a)} is canceled, the denominator is still 0 at x = {m(c)} while "
                       f"the numerator is not, so there is a vertical asymptote at x = {m(c)}.")
    if d == "medium":
        return num(rng, f"Let f(x) = {f}. At what value of x does f have a removable discontinuity?",
                   a, [(c, "There only the denominator is 0: a vertical asymptote, not a hole."),
                       (-b, "There f is 0, and it is continuous."),
                       (-a, f"The common factor {fact(a)} is 0 at x = {m(a)}, not at x = {m(-a)}."), (-c, f"f is defined and continuous at x = {m(-c)}."), (b, f"f is defined and continuous at x = {m(b)}.")],
                   sub="discontinuities", tags=["continuity"],
                   why=f"The factor {fact(a)} cancels, so the limit exists at x = {m(a)} but f is "
                       f"undefined there: a removable discontinuity.")
    val = F(a + b, a - c)
    return num(rng, f"Let f(x) = {f}. What value should be assigned to f({m(a)}) to make f continuous "
                    f"at x = {m(a)}?", val,
               [(0, f"At x = {m(a)} the form is 0/0, which is not 0. Cancel first."),
                (F(a - c, a + b), "The quotient is upside down."),
                (F(a - b, a + c) if a + c else F(-b, a - c), f"Substitute x = {m(a)} into {fact(-b)}/{fact(c)} with the signs as they are."),
                (-val, "Check the signs of the numerator and the denominator."), (1, f"Only the factor {fact(a)} cancels. The other two factors are different."), (F(b, -c), f"That substitutes x = 0. Substitute x = {m(a)}."), (a, f"That is the x-value. The value assigned is the limit of f at x = {m(a)}.")],
               sub="continuity", tags=["continuity"],
               why=f"Cancel the common factor: f(x) = {fact(-b)}/{fact(c)} near x = {m(a)}, which "
                   f"tends to {m(val)}. Defining f({m(a)}) as that limit removes the discontinuity.")


@retrying
def lim_ivt(rng, d):
    """Intermediate Value Theorem: guaranteed values and solution counts."""
    if d == "easy":
        lo, hi = sorted(rng.sample(range(-9, 12), 2))
        a, b = sorted(rng.sample(range(-4, 9), 2))
        if hi - lo < 3:
            raise Degenerate
        ya, yb = rng.choice([(lo, hi), (hi, lo)])
        val = rng.randint(lo + 1, hi - 1)
        up, down = rng.randint(1, 3), rng.randint(1, 3)
        return num(rng, f"A function f is continuous on [{m(a)}, {m(b)}] with f({m(a)}) = {m(ya)} and "
                        f"f({m(b)}) = {m(yb)}. Which of the following must be a value of f somewhere "
                        f"in the interval?", val,
                   [(hi + up, f"{m(hi + up)} is greater than both end values. f may rise above them, but nothing forces it to."),
                    (lo - down, f"{m(lo - down)} is less than both end values. f may drop below them, but nothing forces it to."),
                    (hi + up + rng.randint(1, 4), f"The theorem guarantees only the values between {m(lo)} and {m(hi)}."), (lo - down - rng.randint(1, 4), f"The theorem guarantees only the values between {m(lo)} and {m(hi)}.")],
                   sub="intermediate_value_theorem", tags=["ivt"],
                   why=f"By the Intermediate Value Theorem a continuous function takes every value between "
                       f"{m(lo)} and {m(hi)}, and {m(val)} lies between them.")
    n = 5 if d == "medium" else 6
    k = 0 if d == "medium" else rng.randint(1, 4)
    xs = list(range(0, n))
    ys = [k + nz(rng, -6, 6) for _ in xs]
    signs = [y > k for y in ys]
    count_ = sum(1 for u, v in zip(signs, signs[1:]) if u != v)
    if count_ < 1:
        raise Degenerate
    stim = table("Selected values of f", ["x"] + [str(x) for x in xs], [["f(x)"] + [m(y) for y in ys]])
    turns = sum(1 for u, v, w in zip(ys, ys[1:], ys[2:]) if (v - u) * (w - v) < 0)
    wrong = [(sum(signs), f"That counts the entries where f(x) is {'greater than ' + str(k) if k else 'positive'}. Count the changes from one side to the other."), (n - sum(signs), f"That counts the entries where f(x) is {'less than ' + str(k) if k else 'negative'}. Count the changes from one side to the other."),
             (count_ - 1, "One of the changes has been missed."), (count_ + 1, f"Only a step in the table that crosses {k} guarantees a solution."), (turns, f"That counts how often the values turn from rising to falling or back. A turn need not cross {k}."), (n - 1, f"Not every step in the table crosses {k}.")]
    if k:
        zero = sum(1 for u, v in zip(ys, ys[1:]) if u * v < 0)
        wrong.insert(0, (zero, f"That counts sign changes. The target here is {k}, not 0."))
    return num(rng, f"The continuous function f has the values shown. What is the least possible number of "
                    f"solutions to f(x) = {k} in the interval [0, {n - 1}]?", count_, [(v, t) for v, t in wrong if v >= 0],
               sub="intermediate_value_theorem", tags=["ivt", "table"], stim=stim,
               why=(f"Compared with {k}, the entries are {', '.join('above' if s else 'below' for s in signs)}" if k else f"The signs of the entries are {', '.join('+' if s else '−' for s in signs)}")
                   + f": {count(count_, 'changes')}. By the Intermediate Value Theorem each change guarantees at least one solution.")


# --------------------------------------------------------------------------- #
# Unit 2: the derivative
# --------------------------------------------------------------------------- #
@retrying
def dv_power(rng, d):
    """Power rule: slope at a point, then negative and fractional powers."""
    a = nz(rng, -3, 4)
    if d == "easy":
        c = [nz(rng, -4, 5), nz(rng, -6, 6), rng.randint(-9, 9)]
        val = _ev(_d(c), a)
        return num(rng, f"If f(x) = {poly(c)}, what is f′({m(a)})?", val,
                   [(_ev(c, a), f"That is f({m(a)}), not f′({m(a)})."),
                    (c[0] * a + c[1], "The derivative of x² is 2x: the exponent comes down as a factor."),
                    (2 * c[0] * a, f"The derivative of {coef(c[1], 'x')} is {m(c[1])}. Add it."), (val + c[2] if c[2] else 2 * c[0] * a - c[1], "The derivative of a constant is 0." if c[2] else "Check the sign of the second term."),
                    (2 * c[0] * a * a + c[1], "The exponent also goes down by 1: x² becomes 2x."), (2 * c[0] * a + c[1] * a, f"The derivative of {coef(c[1], 'x')} is the constant {m(c[1])}, with no x.")],
                   sub="power_rule", tags=["derivative"],
                   why=f"f′(x) = {poly(_d(c))}, so f′({m(a)}) = {m(val)}.")
    if d == "medium":
        c = [nz(rng, -3, 3), nz(rng, -4, 4), 0, nz(rng, -6, 6), rng.randint(-9, 9)][rng.choice([0, 1]):]
        val, n = _ev(_d(c), a), len(c) - 1
        if val == 0:
            raise Degenerate
        no_factor = _ev([v for v in c[:-1]], a)
        return num(rng, f"If f(x) = {poly(c)}, what is the slope of the line tangent to the graph of f "
                        f"at x = {m(a)}?", val,
                   [(_ev(c, a), "That is the y-coordinate of the point of tangency."),
                    (_ev(_d(_d(c)), a), "That is the second derivative there."),
                    (no_factor, "That lowers each exponent but leaves out the factor that comes down."), (_ev(_d(c), -a), f"That is the slope at x = {m(-a)}."), (val - c[-2], f"The derivative of {coef(c[-2], 'x')} is {m(c[-2])}. Add it."), (-val, "Check the signs term by term.")],
                   sub="power_rule", tags=["derivative", "tangent"],
                   why=f"f′(x) = {poly(_d(c))}. At x = {m(a)} the slope is {m(val)}.")
    k, n = nz(rng, 2, 9), rng.choice([2, 3])
    if rng.random() < 0.5:
        a = rng.choice([1, 2, 4]) if n == 2 else rng.choice([1, 2, 3])
        val = F(-k * n, a ** (n + 1))
        return num(rng, f"If f(x) = {k}/x{sup(n)}, what is f′({a})?", val,
                   [(-val, "The exponent is negative, and it comes down as a factor."), (F(-k * n, a ** (n - 1)), f"Subtracting 1 from −{n} gives −{n + 1}, not −{n - 1}."),
                    (F(k, n * a ** (n - 1)), "The derivative of a quotient is not the quotient of the derivatives."), (F(-k, a ** (n + 1)), f"The exponent −{n} comes down as a factor."), (F(k, a ** n), f"That is f({a})."), (F(-k * n, a ** n), "The exponent also goes down by 1.")],
                   sub="power_rule", tags=["derivative"], why=f"f(x) = {k}x{sup(-n)}, so f′(x) = −{k * n}x{sup(-n - 1)} = −{k * n}/x{sup(n + 1)}, and f′({a}) = {m(val)}.")
    a = rng.choice([1, 4, 9, 16, 25])
    s = math.isqrt(a)
    val = F(k, 2 * s)
    return num(rng, f"If f(x) = {k}√x, what is f′({a})?", val,
               [(F(k * s, 2), "Subtracting 1 from 1/2 gives −1/2, so √x goes to the denominator."), (F(k, s), "The exponent 1/2 comes down as a factor."), (F(2 * k, s), "The factor is 1/2, not 2."),
                (k * s, f"That is f({a})."), (-val, "The exponent 1/2 is positive, and √x increases."), (F(k, 2 * a), f"The denominator is 2√x, and √{a} is {s}."), (F(k, 2), "That leaves out √x.")],
               sub="power_rule", tags=["derivative"], why=f"f(x) = {k}x^(1/2), so f′(x) = {k}/(2√x), and f′({a}) = {ratio(k, 2 * s)}.")


@retrying
def dv_definition(rng, d):
    """Recognize a limit as a derivative; average vs instantaneous rate."""
    a, n = rng.randint(1, 4), rng.choice([2, 3, 4])
    if d == "easy":
        a = rng.randint(1, {2: 9, 3: 6, 4: 3}[n])
        val = n * a ** (n - 1)
        return num(rng, f"What is the limit of (({a} + h){sup(n)} − {a ** n}) / h as h approaches 0?", val,
                   [(a ** n, f"That is the value of x{sup(n)} at {a}, not its derivative."),
                    (0, "0/0 does not mean 0. This limit is a derivative."),
                    (n * a ** n, "The power rule also lowers the exponent by 1."), (a ** (n - 1), f"The exponent {n} comes down as a factor."), (n * a if n > 2 else 2 * a + 1, f"The exponent of {a} goes down by 1, from {n} to {n - 1}." if n > 2 else "The term h disappears in the limit."), ((a + 1) ** n - a ** n, "That is the value for h = 1. The limit is for h close to 0."), (n * (n - 1) * a ** (n - 2) if n > 2 else 2, "That is the second derivative.")],
                   sub="definition", tags=["derivative", "definition"],
                   why=f"The limit is the derivative of x{sup(n)} at x = {a}: {n}·{a}{sup(n - 1) if n > 2 else ''} = {val}.")
    c = [nz(rng, -3, 4), nz(rng, -5, 5), rng.randint(-6, 6)]
    if d == "medium":
        b = a + rng.randint(1, 4)
        ya, yb = _ev(c, a), _ev(c, b)
        val = F(yb - ya, b - a)
        return num(rng, f"What is the average rate of change of f(x) = {poly(c)} on the interval "
                        f"[{a}, {b}]?", val,
                   [(yb - ya, f"That is the change in f. Divide it by the length of the interval, {b - a}.") if b - a > 1 else (F(ya + yb, 2), "That is the average of the two values, not a rate of change."),
                    (_ev(_d(c), a), "That is the rate at the left end alone."), (_ev(_d(c), b), "That is the rate at the right end alone."),
                    (-val, "Subtract in the same order above and below."), (F(yb, b), f"Use both ends: f({b}) − f({a}) over {b} − {a}."), (F(ya + yb, 2), "That is the average of the two values, not a rate of change.")],
                   sub="rates_of_change", tags=["derivative", "average-rate"],
                   why=f"(f({b}) − f({a}))/({b} − {a}) = ({m(yb)} − {bracket(ya)})/{b - a} = {m(val)}.")
    if _ev(_d(c), a) in (0, _ev(c, a)):                          # then a wrong expression has the right value
        raise Degenerate
    kind = rng.choice(["h", "x"])
    S = lambda body, to: f"The limit of {body} as {to}"
    right = S(f"[f({a} + h) − f({a})]/h", "h approaches 0") if kind == "h" else S(f"[f(x) − f({a})]/(x − {a})", f"x approaches {a}")
    wrong = [(f"[f({a + 1}) − f({a})]/1", "That is the average rate over an interval of length 1."),
             (S(f"[f({a} + h) − f({a})]", "h approaches 0") if kind == "h" else S(f"[f(x) − f({a})]", f"x approaches {a}"), "Without a division by the change in x this limit is 0."),
             (S(f"[f({a} + h) − f({a})]/h", f"h approaches {a}") if kind == "h" else S(f"[f(x) − f({a})]/(x − {a})", "x approaches 0"), "The two inputs have to come together: h approaches 0." if kind == "h" else f"The two inputs have to come together: x approaches {a}."),
             (S("f(x)", f"x approaches {a}"), "That is what the values of f approach, not the rate at which they change.")]
    i, j = rng.sample(range(4), 2)
    return text(rng, f"For f(x) = {poly(c)}, which expression gives the instantaneous rate of change of f at x = {a}?", right,
                [wrong[k] for k in range(4) if k != i], sub="definition", tags=["derivative", "definition"],
                why="The derivative is the limit of the average rate of change as the two inputs come together.")


@retrying
def dv_table_rules(rng, d):
    """Sum, product and quotient rules from a table of values."""
    a = rng.randint(1, 5)
    f, g, fp, gp = nz(rng, -5, 6), nz(rng, 1, 5), nz(rng, -4, 5), nz(rng, -4, 4)
    stim = table(f"Values at x = {a}", ["f", "f′", "g", "g′"], [[m(f), m(fp), m(g), m(gp)]])
    if d == "easy":
        k, j = nz(rng, 2, 5), nz(rng, -4, 4)
        val = k * fp + j * gp
        return num(rng, f"Using the table, if h(x) = {joined(term(k, 'f(x)'), term(j, 'g(x)'))}, what is h′({a})?", val,
                   [(k * f + j * g, f"That is h({a}). Use f′({a}) and g′({a})."),
                    (fp + gp, "The constant multiples stay."), (k * fp - j * gp, "Check the sign of the second term."), (k * fp, f"The term with g has a derivative too: {coef(j, f'g′({a})')}."), (k * fp + gp if j != 1 else fp + j * gp, "Both functions keep their constant multiples."), (k * fp + j * g, f"In the second term use g′({a}), not g({a}).")],
                   sub="derivative_rules", tags=["derivative", "table"], stim=stim,
                   why=f"h′ = {joined(term(k, 'f′'), term(j, 'g′'))} = {joined(term(k, f'({m(fp)})'), term(j, f'({m(gp)})'))} = {m(val)}.")
    if d == "medium":
        val = fp * g + f * gp
        return num(rng, f"Using the table, if h(x) = f(x)·g(x), what is h′({a})?", val,
                   [(fp * gp, "The derivative of a product is not the product of the derivatives."),
                    (fp * g - f * gp, "The product rule adds the two terms. Subtracting belongs to quotients."),
                    (f * g, f"That is h({a}), not h′({a})."), (f * fp + g * gp, "Each derivative is multiplied by the other function."), (fp * g, f"The second term, f({a})·g′({a}), is missing."), (f * gp, f"The first term, f′({a})·g({a}), is missing."), (fp + gp, "That is the derivative of f + g.")],
                   sub="derivative_rules", tags=["derivative", "product-rule", "table"], stim=stim,
                   why=f"h′ = f′g + fg′ = ({m(fp)})({m(g)}) + ({m(f)})({m(gp)}) = {m(val)}.")
    if g == 1:
        raise Degenerate
    val = F(fp * g - f * gp, g * g)
    return num(rng, f"Using the table, if h(x) = f(x)/g(x), what is h′({a})?", val,
               [(F(fp, gp), "The derivative of a quotient is not the quotient of the derivatives."),
                (F(f * gp - fp * g, g * g), "The numerator is f′g − fg′, in that order."),
                (F(fp * g + f * gp, g * g), "The quotient rule subtracts in the numerator."),
                (F(fp * g - f * gp, g), "The denominator is g squared."), (F(fp * g - f * gp, gp * gp), "The denominator is the square of g, not of g′."), (F(f, g), f"That is h({a}), not h′({a}).")],
               sub="derivative_rules", tags=["derivative", "quotient-rule", "table"], stim=stim,
               why=f"h′ = (f′g − fg′)/g² = (({m(fp)})({m(g)}) − ({m(f)})({m(gp)}))/{g * g} = {ratio(fp * g - f * gp, g * g)}.")


@retrying
def dv_tangent_line(rng, d):
    """Equation of a tangent line (and where a tangent is horizontal)."""
    a = nz(rng, -3, 3)
    if d == "easy":
        p, q, c0 = nz(rng, -4, 4), nz(rng, -7, 7), rng.randint(-6, 6)
        val = F(-q, 2 * p)
        return num(rng, f"At what value of x does the graph of f(x) = {poly([p, q, c0])} have a horizontal tangent?",
                   val, [(F(q, 2 * p), f"Solve {poly([2 * p, q])} = 0 with the signs as they are."),
                         (F(-q, p), f"The derivative of {coef(p, 'x²')} is {coef(2 * p, 'x')}, not {coef(p, 'x')}."), (0, "f′(0) is the coefficient of x, which is not 0."), (F(-2 * p, q), f"Divide {m(-q)} by {m(2 * p)}, not the reverse."), (F(-q, 4 * p), "The 2 comes in once."), (q, "That is the slope at x = 0.")],
                   sub="tangent_lines", tags=["derivative", "tangent"],
                   why=f"f′(x) = {poly([2 * p, q])} = 0 gives x = {m(val)}.")
    c = [nz(rng, -3, 3), nz(rng, -5, 5), rng.randint(-6, 6)] if d != "hard" else [nz(rng, -2, 2), 0, nz(rng, -6, 6), rng.randint(-5, 5)]
    y0, s = _ev(c, a), _ev(_d(c), a)
    if s == 0:
        raise Degenerate

    def line(s_, b_):
        return f"y = {joined(term(s_, 'x'), m(b_))}"
    b = y0 - s * a
    return text(rng, f"Which is an equation of the line tangent to the graph of f(x) = {poly(c)} at "
                     f"x = {m(a)}?", line(s, b),
                [(line(s, y0), f"{m(y0)} is the height at x = {m(a)}, not at x = 0."),
                 (line(s, y0 + s * a), f"Solve y {sg(-y0)} = {term(s, fact(a))} for y: the constant is {m(y0)} − {bracket(s * a)}." if y0 else f"Expand {term(s, fact(a))}: check the sign of the constant."),
                 (line(-s, y0 + s * a), f"The slope is f′({m(a)}) = {m(s)}. Check its sign."),
                 (line(y0, y0 - y0 * a), f"The slope is f′({m(a)}) = {m(s)}, not f({m(a)}) = {m(y0)}.")],
                sub="tangent_lines", tags=["derivative", "tangent"],
                why=f"f({m(a)}) = {m(y0)} and f′({m(a)}) = {m(s)}, so {joined('y', m(-y0))} = {term(s, fact(a))}, "
                    f"which simplifies to {line(s, b)}.")


@retrying
def dv_transcendental(rng, d):
    """Derivatives of sin, cos, eˣ and ln x at friendly points."""
    a, b = nz(rng, -6, 6), nz(rng, -6, 6)
    if d == "easy":
        pt, val = rng.choice([("0", a), ("π/2", -b), ("π", -a)])
        s0, c0 = {"0": (0, 1), "π/2": (1, 0), "π": (0, -1)}[pt]
        return num(rng, f"If f(x) = {joined(named(a, 'sin x'), named(b, 'cos x'))}, what is f′({pt})?", val,
                   [(a * c0 + b * s0 if a * c0 + b * s0 != val else -val, "The derivative of cos x is −sin x." if s0 else f"cos {pt} is {m(c0)}."), (-val, f"The derivative of cos x is −sin x, and sin(π/2) = 1." if s0 else f"The derivative of sin x is cos x, and cos {pt} is {m(c0)}."),
                    (a * s0 + b * c0, f"That is f({pt}), not f′({pt})."), (a + b, f"At {pt} one of sin and cos is 0, so one of the two terms vanishes."), (a - b, f"At {pt} one of sin and cos is 0, so one of the two terms vanishes."), (0, f"Only one of the two terms is 0 at {pt}."), (a if s0 else b, f"The other term is the one that is not 0 at {pt}."), (-a if s0 else -b, f"The other term is the one that is not 0 at {pt}.")],
                   sub="transcendental", tags=["derivative", "trig"],
                   why=f"f′(x) = {joined(named(a, 'cos x'), named(-b, 'sin x'))}. At {pt}, sin x = {m(s0)} and cos x = {m(c0)}, so f′({pt}) = {m(val)}.")
    if d == "medium":
        k = rng.randint(2, 5)
        val = a + F(b, k)
        return num(rng, f"If f(x) = {joined(term(a, 'x'), named(b, 'ln x'))}, what is f′({k})?", val,
                   [(a + b, "The derivative of ln x is 1/x, not 1."),
                    (a + b * k, f"The derivative of ln x is 1/x: divide {m(b)} by {k}."), (F(b, k), f"The derivative of {coef(a, 'x')} is {m(a)}. Add it."), (a - F(b, k), "Check the sign of the second term."), (a * k + F(b, k), f"The derivative of {coef(a, 'x')} is {m(a)}, with no x."), (a, f"The term {named(b, 'ln x')} has a derivative too.")],
                   sub="transcendental", tags=["derivative", "ln"],
                   why=f"f′(x) = {joined(m(a), f'{m(b)}/x')}, so f′({k}) = {m(val)}.")
    k = rng.randint(1, 4)
    val = a * (k + 1)
    if val == 0:
        raise Degenerate
    return text(rng, f"If f(x) = {coef(a, 'x')}eˣ, what is f′({k})?", coef(val, ep(k)),
                [(coef(a, ep(k)), f"That is the first term of the product rule. The second is {coef(a, 'x')}·eˣ."),
                 (coef(a * k, ep(k)), f"That is f({k}): the product rule adds the term {coef(a, 'eˣ')}."),
                 (coef(a * k, ep(k - 1)) if k > 1 else coef(2 * a + a, ep(1)), "eˣ is its own derivative. The power rule does not apply to it." if k > 1 else f"The two terms are {coef(a, 'e')} and {coef(a, 'e')}."),
                 (coef(a * (k * k + 1), ep(k)), f"The second term is {coef(a, 'x')}·eˣ, with x only once.")],
                sub="transcendental", tags=["derivative", "product-rule"],
                why=f"f′(x) = {joined(term(a, 'eˣ'), term(a, 'x·eˣ'))} = {term(a, '(1 + x)eˣ')}, so f′({k}) = {coef(val, ep(k))}.")


_THINGS = [("V(t) is the volume of water in a tank, in liters, t minutes after noon", "V", "the volume of water", "liters", "minute", (2, 9)), ("H(t) is the height of a sunflower, in centimeters, t weeks after it is planted", "H", "the height of the sunflower", "centimeters", "week", (4, 20)),
           ("T(t) is the temperature of an oven, in degrees, t minutes after it is switched on", "T", "the temperature of the oven", "degrees", "minute", (5, 20)), ("P(t) is the number of people at a concert, t minutes after the doors open", "P", "the number of people", "people", "minute", (5, 40)),
           ("S(t) is the amount of money in a jar, in dollars, t days after it was started", "S", "the amount of money", "dollars", "day", (2, 9))]


@retrying
def dv_estimate(rng, d):
    """Estimate a derivative from a table; the meaning of a derivative."""
    if d == "hard":
        what, L, name, u, per, (lo, hi) = rng.choice(_THINGS)
        k, a = rng.randint(lo, hi), rng.randint(3, 9)
        if k == a:
            raise Degenerate
        A = f"At t = {a}, "
        return text(rng, f"{what}. Which is the best interpretation of {L}′({a}) = {k}?",
                    f"{A}{name} is increasing at a rate of {k} {u} per {per}.",
                    [(f"{A}{name} is {k}{'' if u == 'people' else ' ' + u}, and it is increasing.", f"That describes {L}({a}), not the derivative."),
                     (f"From t = 0 to t = {a}, {name} increases by {k}{'' if u == 'people' else ' ' + u} in all.", f"A derivative is the rate at one moment, not the total change since t = 0."),
                     (f"From t = 0 to t = {a}, {name} increases by {k} {u} every {per}.", f"The derivative is the rate at t = {a} only. Before that it may have been different.")],
                    sub="interpretation", tags=["derivative", "units"],
                    why=f"{L}′({a}) is the instantaneous rate of change at t = {a}. Its units are {u} per {per}, and it is positive, so {name} is increasing.")
    xs = sorted(rng.sample(range(0, 13), 4))
    ys = [rng.randint(-9, 20) for _ in xs]
    i = 1 if d == "easy" else rng.choice([1, 2])
    stim = table("Selected values of f", ["x"] + [str(x) for x in xs], [["f(x)"] + [m(y) for y in ys]])
    if d == "easy":
        mid = F(xs[1] + xs[2], 2)
        if xs[2] - xs[1] == 1 or mid.denominator > 1:
            raise Degenerate
        val = F(ys[2] - ys[1], xs[2] - xs[1])
        return num(rng, f"Using the table, what is the best estimate of f′({m(mid)})?", val,
                   [(ys[2] - ys[1], f"That is the change in f. Divide it by the change in x, {xs[2] - xs[1]}."), (-val, "Subtract in the same order above and below."), (F(ys[1] + ys[2], 2), f"That estimates f({m(mid)}), not f′({m(mid)})."),
                    (F(ys[3] - ys[0], xs[3] - xs[0]), f"The entries nearest to {m(mid)} give a better estimate than the ends of the table."), (F(xs[2] - xs[1], ys[2] - ys[1]) if ys[2] != ys[1] else 1, "The change in f goes on top."), (F(ys[1] - ys[0], xs[1] - xs[0]), f"{m(mid)} lies between {xs[1]} and {xs[2]}. Use those two entries.")],
                   sub="rates_of_change", tags=["derivative", "table"], stim=stim,
                   why=f"{m(mid)} lies between {xs[1]} and {xs[2]}, so use those two entries: ({m(ys[2])} − {bracket(ys[1])})/({xs[2]} − {xs[1]}) = {m(val)}.")
    x0, x1, y0, y1 = xs[i - 1], xs[i + 1], ys[i - 1], ys[i + 1]
    val = F(y1 - y0, x1 - x0)
    return num(rng, f"Using the table, what is the estimate of f′({xs[i]}) given by the average rate of change "
                    f"over [{x0}, {x1}]?", val,
               [(y1 - y0, f"That is the change in f. Divide it by the change in x, {x1 - x0}."), (-val, "Subtract in the same order above and below."), (F(y1 - ys[i], x1 - xs[i]), f"That is the average rate over [{xs[i]}, {x1}]."), (F(ys[i] - y0, xs[i] - x0), f"That is the average rate over [{x0}, {xs[i]}]."),
                (F(y0 + y1, 2), "That is the average of two values of f, not a rate."), (F(x1 - x0, y1 - y0) if y1 != y0 else 1, "The change in f goes on top.")],
               sub="rates_of_change", tags=["derivative", "table"], stim=stim,
               why=f"({m(y1)} − {bracket(y0)})/({x1} − {x0}) = {m(val)}.")


# --------------------------------------------------------------------------- #
# Unit 3: chain rule, implicit, inverse, higher order
# --------------------------------------------------------------------------- #
@retrying
def ch_table(rng, d):
    """Chain rule from a table of values."""
    xs = [1, 2, 3, 4]
    g = rng.sample(xs, 4)
    f, fp, gp = ([nz(rng, -5, 6) for _ in xs] for _ in range(3))
    stim = table("Values of f, g and their derivatives", ["x", "f(x)", "f′(x)", "g(x)", "g′(x)"],
                 [[x, m(f[i]), m(fp[i]), g[i], m(gp[i])] for i, x in enumerate(xs)])
    a = rng.choice(xs)
    i = a - 1
    u = g[i]
    if u == a:
        raise Degenerate
    F0, F1, G1 = f[u - 1], fp[u - 1], gp[i]
    if d == "hard":
        val = 2 * F0 * F1 * G1
        return num(rng, f"Using the table, if h(x) = [f(g(x))]², what is h′({a})?", val,
                   [(2 * F0 * F1, f"Multiply by g′({a}) as well: there are three layers."), (2 * F0 * G1, f"Multiply by f′({u}) as well: there are three layers."), (F1 * G1, f"The square brings down a factor of 2·f(g({a}))."), (2 * f[i] * fp[i] * G1, f"Take f and f′ at g({a}) = {u}, not at {a}."), (2 * F1 * G1, f"The factor f({u}) = {m(F0)} is missing."), (F0 * F1 * G1, "The derivative of a square brings down a factor of 2."), (F0 * F0, f"That is h({a}), not h′({a})."), (-val, "Check the signs of the three factors.")],
                   sub="chain_rule", tags=["chain-rule", "table"], stim=stim,
                   why=f"h′(x) = 2f(g(x))·f′(g(x))·g′(x). With g({a}) = {u}: 2({m(F0)})({m(F1)})({m(G1)}) = {m(val)}.")
    if d == "easy":
        val = F1 * G1
        return num(rng, f"Using the table, if h(x) = f(g(x)), what is h′({a})?", val,
                   [(fp[i] * G1, f"Take f′ at g({a}) = {u}, not at {a}."), (F1, f"Multiply by g′({a}) = {m(G1)}."), (F0, f"That is h({a}) = f({u}), not h′({a})."), (F1 * u, f"Multiply by g′({a}) = {m(G1)}, not by g({a})."), (F1 + G1, "The chain rule multiplies the two derivatives."), (F0 * G1, f"Use f′({u}), not f({u})."), (-val, "Check the signs of the two factors.")],
                   sub="chain_rule", tags=["chain-rule", "table"], stim=stim,
                   why=f"h′({a}) = f′(g({a}))·g′({a}) = f′({u})·({m(G1)}) = ({m(F1)})({m(G1)}) = {m(val)}.")
    k = rng.choice([2, 3])
    b = rng.choice([v for v in xs if k * v <= 4])
    if rng.random() < 0.5:
        w = k * b
        val = k * fp[w - 1]
        return num(rng, f"Using the table, if h(x) = f({k}x), what is h′({b})?", val,
                   [(fp[w - 1], f"Multiply by {k}, the derivative of {k}x."), (k * fp[b - 1], f"Take f′ at {k}·{b} = {w}, not at {b}."), (fp[b - 1], f"Take f′ at {k}·{b} = {w}, and multiply by {k}."), (f[w - 1], f"That is h({b}) = f({w}), not h′({b})."), (k * f[w - 1], f"Use f′({w}), not f({w})."), (w * fp[w - 1], f"The derivative of {k}x is {k}, not {k}x."), (-val, "Check the signs.")],
                   sub="chain_rule", tags=["chain-rule", "table"], stim=stim,
                   why=f"h′(x) = {k}f′({k}x), so h′({b}) = {k}·f′({w}) = {k}({m(fp[w - 1])}) = {m(val)}.")
    val = F1 * G1 + 1
    return num(rng, f"Using the table, if h(x) = x + f(g(x)), what is h′({a})?", val,
               [(F1 * G1, "The derivative of x is 1. Add it."), (fp[i] * G1 + 1, f"Take f′ at g({a}) = {u}, not at {a}."), (a + F1 * G1, "The derivative of x is 1, not x."), (1 + F1, f"Multiply f′({u}) by g′({a}) = {m(G1)}."), (a + F0, f"That is h({a}), not h′({a})."), (1 + F1 + G1, "The chain rule multiplies f′ and g′."), (1 - F1 * G1, "Check the signs of the two factors.")],
               sub="chain_rule", tags=["chain-rule", "table"], stim=stim,
               why=f"h′(x) = 1 + f′(g(x))·g′(x). At x = {a}, g({a}) = {u}: 1 + ({m(F1)})({m(G1)}) = {m(val)}.")


@retrying
def ch_power(rng, d):
    """Chain rule on a power of a polynomial."""
    n = pick(rng, d, [3, 4], [2, 3], [2, 3])
    if d == "hard":
        a, k = nz(rng, -2, 2), nz(rng, -3, 4)
        if rng.random() < 0.5:
            inner = a * a + k
            if inner in (0, 1, -1):
                raise Degenerate
            val = n * inner ** (n - 1) * 2 * a
            return num(rng, f"If f(x) = (x² {sg(k)}){sup(n)}, what is f′({m(a)})?", val,
                       [(n * inner ** (n - 1), "Multiply by the derivative of the inside, 2x."), (inner ** n, f"That is f({m(a)})."), (n * (2 * a) ** (n - 1), f"The inside, x² {sg(k)}, stays as it is. Its derivative is a separate factor."),
                        (inner ** (n - 1) * 2 * a, f"The exponent {n} comes down as a factor."), (n * inner ** n * 2 * a, "The exponent goes down by 1."), (n * inner ** (n - 1) * a, "The derivative of x² is 2x."), (-val, f"The derivative of the inside at x = {m(a)} is {m(2 * a)}.")],
                       sub="chain_rule", tags=["chain-rule"],
                       why=f"f′(x) = {n}(x² {sg(k)}){sup(n - 1) if n > 2 else ''}·2x. At x = {m(a)} that is {n}·{bracket(inner)}{sup(n - 1) if n > 2 else ''}·{bracket(2 * a)} = {m(val)}.")
        p, x0 = rng.randint(2, 6), rng.randint(1, 5)
        s = rng.randint(2, 6)
        c = s * s - p * x0
        if c == 0:
            raise Degenerate
        val = F(p, 2 * s)
        return num(rng, f"If f(x) = √({poly([p, c])}), what is f′({x0})?", val,
                   [(F(1, 2 * s), f"Multiply by the derivative of the inside, {p}."), (F(p, s), "The derivative of √u is 1/(2√u)."), (s, f"That is f({x0})."), (F(p * s, 2), "The root goes to the denominator: the new exponent is −1/2."), (F(p, 2 * s * s), f"The denominator is 2√{s * s} = {2 * s}."), (F(2 * p, s), "The factor is 1/2, not 2."), (F(s, 2 * p), f"The derivative of the inside, {p}, goes on top.")],
                   sub="chain_rule", tags=["chain-rule"],
                   why=f"f′(x) = {p}/(2√({poly([p, c])})). At x = {x0} the root is √{s * s} = {s}, so f′({x0}) = {ratio(p, 2 * s)}.")
    p, q, a = nz(rng, 2, 4), nz(rng, -4, 4), rng.randint(-1, 2)
    if d == "medium":
        p = -p if rng.random() < 0.5 else p
    inner = p * a + q
    if inner in (0, 1) or abs(inner) > (7 if n < 4 else 5):
        raise Degenerate
    val = n * inner ** (n - 1) * p
    body = poly([p, q]) if p > 0 else poly([p, q]) if q <= 0 else joined(str(q), term(p, "x"))
    return num(rng, f"If f(x) = ({body}){sup(n)}, what is f′({m(a)})?", val,
               [(n * inner ** (n - 1), f"Multiply by the derivative of the inside, {m(p)}."), (inner ** n, f"That is f({m(a)})."), (n * p * inner ** n, "The exponent goes down by 1."), (p * inner ** (n - 1), f"The exponent {n} comes down as a factor."), (n * p ** (n - 1), "The inside stays as it is. Its derivative is a separate factor."), (-val, "Check the sign of the inside or of its derivative."), (n * inner ** (n - 1) + p, f"The derivative of the inside is a factor, not a term.")],
               sub="chain_rule", tags=["chain-rule"],
               why=f"f′(x) = {n}({body}){sup(n - 1) if n > 2 else ''}·{bracket(p)}. At x = {m(a)} the inside is {m(inner)}, so f′({m(a)}) = {m(val)}.")


@retrying
def ch_implicit(rng, d):
    """Implicit differentiation at a point."""
    if d == "easy":
        x, y = rng.choice([(3, 4), (6, 8), (5, 12), (8, 15), (9, 12), (7, 24)])
        if rng.random() < 0.5:
            x, y = y, x
        x, y = x * rng.choice([1, -1]), y * rng.choice([1, -1])
        val = F(-x, y)
        return num(rng, f"If x² + y² = {x * x + y * y}, what is dy/dx at the point ({m(x)}, {m(y)})?", val,
                   [(F(x, y), "Moving 2x to the other side changes its sign: 2y·(dy/dx) = −2x."),
                    (F(-y, x), "dy/dx = −x/y, not −y/x."), (F(y, x), "dy/dx = −x/y: the fraction is upside down and the sign is missing."), (-2 * x, "Differentiating y² gives 2y·(dy/dx). Divide by 2y.")],
                   sub="implicit", tags=["implicit"],
                   why=f"2x + 2y·(dy/dx) = 0, so dy/dx = −x/y. At the point this is {m(val)}.")
    x, y = nz(rng, -4, 4), nz(rng, 1, 4)
    if d == "medium" and rng.random() < 0.5:
        K = x * x + x * y
        if K == 0 or 2 * x + y == 0:
            raise Degenerate
        val = F(-2 * x - y, x)
        return num(rng, f"If x² + xy = {m(K)}, what is dy/dx at the point ({m(x)}, {y})?", val,
                   [(-2 * x, "xy is a product: its derivative is y + x·(dy/dx)."), (F(2 * x + y, x), "Moving 2x + y to the other side changes its sign."), (F(-2 * x, x), "The derivative of xy also has the term y."), (F(-2 * x - y, y), "The term with dy/dx is x·(dy/dx), so divide by x."), (F(-x - y, x), "The derivative of x² is 2x."), (F(-x, 2 * x + y), "The fraction is upside down."), (-2 * x - y, f"Divide by x = {m(x)} at the end.")],
                   sub="implicit", tags=["implicit", "product-rule"],
                   why=f"2x + y + x·(dy/dx) = 0, so dy/dx = −(2x + y)/x. At the point this is {m(val)}.")
    if d == "medium":
        K = x * y + y * y
        if x + 2 * y == 0 or K == 0 or x == -1:
            raise Degenerate
        val = F(-y, x + 2 * y)
        return num(rng, f"If xy + y² = {m(K)}, what is dy/dx at the point ({m(x)}, {y})?", val,
                   [(F(-y, x), "Differentiating y² gives 2y·(dy/dx). That term is missing."),
                    (F(y, x + 2 * y), "Moving y to the other side changes its sign."),
                    (F(-2 * y, x), "Only the terms with dy/dx stay on the left: x and 2y."), (F(-y, x + 1), "The derivative of y² is 2y·(dy/dx), not dy/dx."), (F(-1, 2 * y), "xy is a product: its derivative is y + x·(dy/dx)."), (F(x + 2 * y, -y), "The fraction is upside down."), (F(-y, x + y), "The derivative of y² is 2y·(dy/dx): the 2 is missing.")],
                   sub="implicit", tags=["implicit", "product-rule"],
                   why=f"y + x·(dy/dx) + 2y·(dy/dx) = 0, so dy/dx = −y/(x + 2y). At the point this is {m(val)}.")
    val = F(-2 * x * y, x * x + 3 * y * y)
    return num(rng, f"If x²y + y³ = {x * x * y + y ** 3}, what is dy/dx at the point ({m(x)}, {y})?", val,
               [(-val, "Moving 2xy to the other side changes its sign."),
                (F(-2 * x * y, 3 * y * y), "x²y is a product. Its derivative also has the term x²·(dy/dx)."),
                (F(-2 * x, x * x + 3 * y * y), "The derivative of x² times y is 2xy, not 2x."), (F(-2 * x, 3 * y * y), "x²y is a product: its derivative is 2xy + x²·(dy/dx)."), (F(x * x + 3 * y * y, -2 * x * y), "The fraction is upside down."), (F(-2 * x * y, x * x + y * y), "The derivative of y³ is 3y²·(dy/dx): the 3 is missing.")],
               sub="implicit", tags=["implicit", "product-rule"],
               why=f"2xy + x²·(dy/dx) + 3y²·(dy/dx) = 0, so dy/dx = −2xy/(x² + 3y²). At the point this is {m(val)}.")


@retrying
def ch_inverse(rng, d):
    """Derivative of an inverse function."""
    a = rng.randint(1, 3)
    if d == "easy":
        b, fp, fb = rng.randint(4, 12), nz(rng, 2, 9), rng.randint(2, 9)
        if len({b, fp, fb, a}) < 4:
            raise Degenerate
        val = F(1, fp)
        return num(rng, f"The function f is differentiable and invertible, with f({a}) = {b}, "
                        f"f′({a}) = {fp} and f′({b}) = {fb}. If g is the inverse of f, what is g′({b})?", val,
                   [(fp, "The slope of the inverse is the reciprocal of this."), (F(1, b), f"Use f′({a}), not f({a})."), (F(1, fb), f"g({b}) = {a}, so use f′({a}), not f′({b})."),
                    (F(-1, fp), "Take the reciprocal only. The sign does not change."), (fb, f"g({b}) = {a}, so use f′({a}), and take the reciprocal."), (F(a, b), f"Divide 1 by f′({a}).")],
                   sub="inverse_functions", tags=["inverse"],
                   why=f"g({b}) = {a}, because f({a}) = {b}. So g′({b}) = 1/f′(g({b})) = 1/f′({a}) = {m(val)}.")
    p, q = rng.randint(1, 3), rng.randint(1, 5)
    c = [1, 0, q, rng.randint(-4, 4)] if d == "medium" else [p, 0, q, rng.randint(-4, 4)]
    b, fp = _ev(c, a), _ev(_d(c), a)
    if b in (0, 1, -1, fp, a):
        raise Degenerate
    val = F(1, fp)
    given = f" Given that f({a}) = {m(b)}, what" if d == "medium" else " What"
    return num(rng, f"Let f(x) = {poly(c)} and let g be the inverse of f.{given} "
                    f"is g′({m(b)})?", val,
               [(fp, f"That is f′({a}). The slope of the inverse is its reciprocal."),
                (F(1, _ev(_d(c), b)), f"g({m(b)}) = {a}, so take f′ at {a}, not at {m(b)}."),
                (F(1, b), f"Use f′({a}), not f({a})."), (F(-1, fp), "Take the reciprocal only. The sign does not change."), (F(1, fp - q), f"The derivative of {coef(q, 'x')} is {q}. Add it."), (F(1, fp + b), f"Use f′({a}) alone.")],
               sub="inverse_functions", tags=["inverse"],
               why=(f"f({a}) = {m(b)}, so g({m(b)}) = {a}. " if d == "hard" else "") + f"f′(x) = {poly(_d(c))}, so f′({a}) = {fp} and g′({m(b)}) = 1/{fp}.")


@retrying
def ch_higher(rng, d):
    """Second derivatives."""
    a = nz(rng, -2, 3)
    if d == "easy":
        c = [nz(rng, -3, 3), nz(rng, -4, 4), nz(rng, -5, 5), rng.randint(-6, 6)]
        val, f2 = _ev(_d(_d(c)), a), _d(_d(c))
        return num(rng, f"If f(x) = {poly(c)}, what is f″({m(a)})?", val,
                   [(_ev(_d(c), a), f"That is f′({m(a)}). Differentiate once more."),
                    (_ev(c, a), f"That is f({m(a)})."), (f2[0], f"That is the coefficient of x in f″. Substitute x = {m(a)} into {poly(f2)}."), (f2[0] * a, f"The constant in f″(x) = {poly(f2)} is missing."), (_ev(f2, -a), f"That is f″({m(-a)})."), (3 * c[0] * a + 2 * c[1], "The exponent 2 of the first derivative comes down as a factor too."), (f2[0] * a - f2[1], "Check the sign of the second term.")],
                   sub="higher_order", tags=["second-derivative"],
                   why=f"f′(x) = {poly(_d(c))} and f″(x) = {poly(f2)}, so f″({m(a)}) = {m(val)}.")
    k = rng.choice([v for v in range(-9, 10) if abs(v) > 1])
    if d == "medium":
        e, b = ekx(k), rng.choice([1, 1, 2, 3, 5]) if abs(k) < 6 else 1
        return text(rng, f"If y = {coef(b, e)}, what is d²y/dx²?", f"{b * k * k}{e}",
                    [(f"{m(b * k)}{e}", "That is the first derivative."), *rng.sample([(coef(b, e), f"Each derivative brings out a factor of {m(k)}."),
                     (f"{b * k * k}x²{e}", f"The derivative of {coef(k, 'x')} is {m(k)}, with no x."),
                     (f"{m(2 * b * k)}{e}", f"The factors are multiplied: {bracket(k)}·{bracket(k)} = {k * k}."), (f"{m(-b * k * k)}{e}", f"{bracket(k)}·{bracket(k)} is positive." if k < 0 else "No minus sign appears: that happens with sine and cosine.")], 2)],
                    sub="higher_order", tags=["second-derivative", "chain-rule"],
                    why=f"dy/dx = {m(b * k)}{e}. Differentiating again brings out another factor of {m(k)}: {bracket(b * k)}·{bracket(k)} = {b * k * k}.")
    k = abs(k)
    kind = rng.choice(["trig", "xe", "ln"])
    if kind == "trig":
        fn = rng.choice(["sin", "cos"])
        return text(rng, f"If y = {fn}({k}x), what is d²y/dx²?", f"−{k * k} {fn}({k}x)",
                    rng.sample([(f"{k * k} {fn}({k}x)", f"Two derivatives of {fn} u give −{fn} u."),
                                (f"−{k} {fn}({k}x)", f"Each derivative brings out a factor of {k}, so {k}·{k}."),
                                (f"−{k * k} {'cos' if fn == 'sin' else 'sin'}({k}x)", f"One derivative changes {fn} to {'cos' if fn == 'sin' else 'sin'}. The second changes it back."),
                                (f"−{fn}({k}x)", f"The chain rule brings out a factor of {k} each time.")], 3),
                    sub="higher_order", tags=["second-derivative", "trig"],
                    why=f"Each derivative brings out a factor of {k}, and two derivatives of {fn} u give −{fn} u.")
    if kind == "xe":
        b = rng.choice([1, 2, 3])
        e = ekx(b)
        ans = f"({b * b}x + {2 * b}){e}" if b > 1 else f"(x + 2){e}"
        return text(rng, f"If y = x{e}, what is d²y/dx²?", ans,
                    [(f"({b}x + 1){e}" if b > 1 else f"(x + 1){e}", "That is the first derivative."), (f"{b * b}x{e}" if b > 1 else f"x{e}", "x is a factor that changes too: use the product rule each time."), (f"({b * b}x + {b}){e}" if b > 1 else f"(x + 3){e}", "The second use of the product rule adds one more term from x." if b > 1 else "Two uses of the product rule add 2, not 3."), (f"({b * b}x + 1){e}" if b > 1 else f"(2x + 2){e}", "Differentiate the whole of the first derivative, both terms.")],
                    sub="higher_order", tags=["second-derivative", "product-rule"],
                    why=f"dy/dx = {e} + {coef(b, 'x')}{e} = ({coef(b, 'x')} + 1){e}. Differentiating again gives {coef(b, e)} + {f'{b}({b}x + 1)' if b > 1 else '(x + 1)'}{e} = {ans}.")
    b = rng.randint(1, 5)
    return text(rng, f"If y = {coef(b, 'x²')} ln x, what is d²y/dx²?", f"{2 * b} ln x + {3 * b}",
                [(f"{2 * b}x ln x + {coef(b, 'x')}", "That is the first derivative."), (f"{2 * b} ln x + {2 * b}", f"The first derivative is {2 * b}x ln x + {coef(b, 'x')}, and its last term has the derivative {b}."), (f"{2 * b} ln x + {b}", f"{2 * b}x ln x is a product. Its derivative is {2 * b} ln x + {2 * b}."), (f"{2 * b}/x", "The derivative of a product is not the product of the derivatives.")],
                sub="higher_order", tags=["second-derivative", "product-rule"],
                why=f"dy/dx = {2 * b}x ln x + {coef(b, 'x')}. Differentiating again gives {2 * b} ln x + {2 * b} + {b} = {2 * b} ln x + {3 * b}.")


@retrying
def ch_exp_log(rng, d):
    """Chain rule with exponentials and logarithms."""
    k, a = rng.randint(2, 9 if d == "easy" else 5), rng.randint(1, 4)
    if d == "easy":
        if k * a > 15:
            raise Degenerate                                         # e³⁶ is no fun to look at
        return text(rng, f"If f(x) = e^({k}x), what is f′({a})?", f"{k}{ep(k * a)}",
                    [(f"{ep(k * a)}", f"Multiply by the derivative of the exponent, {k}."), *rng.sample([
                     (f"{k * a}{ep(k * a)}", f"The derivative of {k}x is {k}, not {k}x.") if a > 1 else (f"{k * k}{ep(k)}", f"The factor {k} comes out once."),
                     (f"{k}{ep(k * a - 1)}", "The exponent stays. The power rule is for powers of x, not for e to a power."),
                     (f"{k}{ep(a)}" if ep(a) != ep(k * a) else f"{k}", f"The exponent {k}x stays in the derivative.")], 2)],
                    sub="chain_rule", tags=["chain-rule", "exponential"],
                    why=f"f′(x) = {k}e^({k}x), so f′({a}) = {k}{ep(k * a)}.")
    if d == "medium":
        b = rng.randint(1, 6)
        val, u = F(k, k * a + b), k * a + b
        return num(rng, f"If f(x) = ln({k}x + {b}), what is f′({a})?", val,
                   [(F(1, u), f"Multiply by the derivative of the inside, {k}."),
                    (F(k, a), f"The whole inside, {k}x + {b}, goes in the denominator."),
                    (F(1, a), "The derivative of ln u is u′/u."), (F(1, k * u), f"The derivative of the inside, {k}, is a factor on top."), (F(k * a, u), f"The derivative of {k}x + {b} is {k}, with no x."), (F(u, k), "The fraction is upside down.")],
                   sub="chain_rule", tags=["chain-rule", "ln"],
                   why=f"f′(x) = {k}/({k}x + {b}), so f′({a}) = {ratio(k, u)}.")
    b = rng.randint(1, 5)
    if rng.random() < 0.5:
        val, u = F(2 * a, a * a + b), a * a + b
        return num(rng, f"If f(x) = ln(x² + {b}), what is f′({a})?", val,
                   [(F(1, u), "Multiply by the derivative of the inside, 2x."), (F(2, a), f"The whole inside, x² + {b}, goes in the denominator."),
                    (F(a, u), "The derivative of x² is 2x, not x."), (F(2, u), "The derivative of x² is 2x, not 2."), (F(u, 2 * a), "The fraction is upside down."), (F(2 * a + b, u), f"The derivative of the constant {b} is 0.")],
                   sub="chain_rule", tags=["chain-rule", "ln"],
                   why=f"f′(x) = 2x/(x² + {b}), so f′({a}) = {ratio(2 * a, u)}.")
    e = a * a
    return text(rng, f"If f(x) = {coef(b, '')}e^(x²), what is f′({a})?".replace(" 1e^", " e^"), coef(2 * a * b, ep(e)),
                [(coef(b, ep(e)), "Multiply by the derivative of the exponent, 2x."), (coef(b * e, ep(e)) if e != 2 * a and e > 1 else coef(2 * b + 2 * a * b, ep(e)), "The derivative of x² is 2x, not x²." if e != 2 * a and e > 1 else "The derivative of the exponent is a factor, and it comes in once."), (coef(2 * a * b, ep(2 * a)) if e != 2 * a else coef(4 * b, ep(3)), "The exponent stays x². Only a factor of 2x comes out."), (coef(e * b, ep(e - 1)) if e > 1 else coef(2 * b, "e²"), "The power rule does not apply to e raised to a function of x.")],
                sub="chain_rule", tags=["chain-rule", "exponential"],
                why=f"f′(x) = {2 * b}x·e^(x²), so f′({a}) = {coef(2 * a * b, ep(e))}.")


# --------------------------------------------------------------------------- #
# Unit 4: motion, rates in context, related rates, linearization, L'Hôpital
# --------------------------------------------------------------------------- #
@retrying
def ca_motion(rng, d):
    """Particle motion along a line."""
    t = rng.randint(1, 4)
    if d == "easy":
        c = [nz(rng, -3, 4), nz(rng, -8, 8), rng.randint(-5, 9)]
        val = _ev(_d(c), t)
        return num(rng, f"A particle moves along the x-axis with position x(t) = {poly(c, 't')}. What is its "
                        f"velocity at time t = {t}?", val,
                   [(_ev(c, t), f"That is the position, x({t})."), (2 * c[0], "That is the acceleration."),
                    (2 * c[0] * t, f"The derivative of {coef(c[1], 't')} is {m(c[1])}. Add it."), (c[0] * t + c[1], "The derivative of t² is 2t."), (F(_ev(c, t), t), "Position divided by time is not the velocity at one moment."), (2 * c[0] * t - c[1], "Check the sign of the second term."), (abs(val), "That is the speed. The velocity has a sign.")],
                   sub="motion", tags=["motion"],
                   why=f"v(t) = x′(t) = {poly(_d(c), 't')}, so v({t}) = {m(val)}.")
    r1, r2 = sorted(rng.sample(range(1, 7), 2))
    c = [2, -3 * (r1 + r2), 6 * r1 * r2, rng.randint(-4, 6)]
    if d == "medium":
        val = _ev(_d(_d(c)), t)
        return num(rng, f"A particle moves along the x-axis with position x(t) = {poly(c, 't')}. What is its "
                        f"acceleration at time t = {t}?", val,
                   [(_ev(_d(c), t), f"That is the velocity, v({t})."), (_ev(c, t), f"That is the position, x({t})."),
                    (12 * t, f"The derivative of {coef(-6 * (r1 + r2), 't')} is {m(-6 * (r1 + r2))}. Add it."), (6 * t - 6 * (r1 + r2), "The derivative of 6t² is 12t."), (12, "That is the derivative of the acceleration."), (-val, "Check the signs."), (F(_ev(_d(c), t), t), "Velocity divided by time is not the acceleration at one moment.")],
                   sub="motion", tags=["motion", "acceleration"],
                   why=f"v(t) = {poly(_d(c), 't')} and a(t) = {poly(_d(_d(c)), 't')}, so a({t}) = {m(val)}.")
    if rng.random() < 0.5:
        return text(rng, f"A particle moves along the x-axis with position x(t) = {poly(c, 't')} for t ≥ 0. At "
                         f"which times is the particle at rest?", f"t = {r1} and t = {r2}",
                    [(f"t = {m(F(r1 + r2, 2))} only", "There the acceleration is 0, not the velocity."),
                     (f"t = {r1} only", f"The velocity is a quadratic. It is 0 at t = {r2} as well."),
                     (f"t = 0 and t = {r1 + r2}", "Set the velocity, not the position, equal to 0.") if rng.random() < 0.5 else (f"t = {r1 * r2} and t = {r1 + r2}" if r1 * r2 < r1 + r2 else f"t = {r1 + r2} and t = {r1 * r2}", f"The two times multiply to {r1 * r2} and add to {r1 + r2}. They are not these numbers themselves.")],
                    sub="motion", tags=["motion"],
                    why=f"v(t) = {poly(_d(c), 't')} = 6(t − {r1})(t − {r2}), which is 0 at t = {r1} and t = {r2}.")
    T1 = r2 + rng.randint(1, 2)
    val = _ev(_d(_d(c)), r2)
    return num(rng, f"A particle moves along the x-axis with position x(t) = {poly(c, 't')} for t ≥ 0. What is its acceleration at the moment when it comes to rest for the second time?", val,
               [(0, "The velocity is 0 at that moment. The acceleration is not."), (_ev(_d(_d(c)), r1), f"That is the acceleration when it first comes to rest, at t = {r1}."), (r2, "That is the time, not the acceleration."), (_ev(c, r2), "That is the position at that moment."), (12 * r2, f"a(t) = {poly(_d(_d(c)), 't')} has a constant term too."), (_ev(_d(_d(c)), T1), f"The particle is at rest at t = {r2}, not at t = {T1}.")],
               sub="motion", tags=["motion", "acceleration"],
               why=f"v(t) = 6(t − {r1})(t − {r2}) is 0 for the second time at t = {r2}. a(t) = {poly(_d(_d(c)), 't')}, so a({r2}) = {m(val)}.")


_SETTINGS = [("The volume of water in a tank, in gallons,", "gallons", "minute", "minutes", "the volume of water", (20, 90), (-2, 3), (2, 12)), ("The number of people in a stadium", "people", "minute", "minutes", "the number of people", (200, 900), (-3, 5), (20, 60)),
             ("The temperature of an oven, in degrees Fahrenheit,", "degrees", "minute", "minutes", "the temperature", (150, 300), (-2, 2), (8, 24)), ("The height of a hot-air balloon, in feet,", "feet", "second", "seconds", "the height", (30, 200), (-1, 1), (6, 16))]


@retrying
def ca_rates_context(rng, d):
    """Rates in context: a rate at a moment, when it is 0, and two rates that work against each other."""
    what, u, per, pers, name, (lo, hi), (a0, a1), (b0, b1) = rng.choice(_SETTINGS)
    c = [nz(rng, a0, a1), rng.randint(b0, b1), rng.choice(range(lo, hi + 1, 1 if hi < 100 else 5))]
    t = rng.randint(2, 5)
    if d == "easy":
        val, v = _ev(_d(c), t), _ev(c, t)
        if min(_ev(c, s) for s in range(t + 1)) <= 0:
            raise Degenerate
        return num(rng, f"{what} after t {pers} is modeled by N(t) = {poly(c, 't')}. What is the rate of "
                        f"change, in {u} per {per}, at t = {t}?", val,
                   [(v, f"That is N({t}), the value and not its rate of change."), (2 * c[0], "That is the rate at which the rate itself changes."),
                    (F(v - c[2], t), f"That is the average rate from t = 0 to t = {t}."), (2 * c[0] * t, f"The derivative of {coef(c[1], 't')} is {m(c[1])}. Add it."), (2 * c[0] * t - c[1], "Check the sign of the second term."), (val + c[2], "The derivative of a constant is 0.")],
                   sub="interpretation", tags=["rates"],
                   why=f"N′(t) = {poly(_d(c), 't')}, so N′({t}) = {count(val, u + ' per ' + per)}.")
    if d == "medium":
        k, t0 = -rng.randint(1, 3), rng.randint(2, 8)
        c = [k, -2 * k * t0, c[2]]
        return num(rng, f"{what} after t {pers} is modeled by N(t) = {poly(c, 't')} for 0 ≤ t ≤ {t0 + 3}. At what time t is "
                        f"{name} greatest?", t0,
                   [(2 * t0, f"The derivative of {coef(k, 't²')} is {coef(2 * k, 't')}: the 2 is missing."), (t0 + 3, f"{name[0].upper() + name[1:]} falls again after t = {t0}."), (0, f"At t = 0 the rate is {m(c[1])}, so {name} is still increasing."), (-2 * k * t0, "That is the rate at t = 0."), (F(t0, 2), f"Solve {poly(_d(c), 't')} = 0 for t."), (t0 - 1, f"At t = {t0 - 1} the rate is still positive.")],
                   sub="interpretation", tags=["rates"], why=f"N′(t) = {poly(_d(c), 't')} is 0 at t = {t0}. It is positive before that and negative after it.")
    rin, rout = rng.randint(4, 24), rng.randint(2, 6)
    val = F(rin, rout)
    if val.denominator > 1 and val.denominator != 2 or val < 2:
        raise Degenerate
    T = int(2 * val) + rng.randint(1, 3)
    return num(rng, f"Water enters a tank at a constant {rin} liters per minute and leaves at a rate of {term(rout, 't')} "
                    f"liters per minute, where t is the time in minutes and 0 ≤ t ≤ {T}. At what time is the amount of water "
                    f"in the tank greatest?", val,
               [(0, f"At t = 0 nothing leaves yet, so the amount is increasing."), (T, f"After t = {m(val)} more leaves than enters, so the amount falls."),
                (2 * val, "At that time the total that has left equals the total that has entered. The amount is back at its starting value."), (F(rin, 2 * rout), f"At that time {m(F(rin, 2))} liters per minute leave and {rin} enter. The amount is still increasing."), (F(rout, rin), f"Solve {rin} = {term(rout, 't')} for t: divide {rin} by {rout}."), (rin - rout, "Set the two rates equal. Do not subtract the numbers.")],
               sub="interpretation", tags=["rates", "optimization"],
               why=f"The amount increases while {rin} > {term(rout, 't')} and decreases afterward, so it is greatest when "
                   f"{rin} = {term(rout, 't')}, at t = {m(val)}.")


@retrying
def ca_related_rates(rng, d):
    """Related rates: circle, ladder, sphere."""
    r, k = rng.randint(2, 9), rng.randint(2, 6)
    if d == "easy":
        return text(rng, f"The radius of a circle increases at {k} centimeters per second. At what rate is the "
                         f"area increasing when the radius is {r} centimeters?", f"{2 * r * k}π cm²/s",
                    rng.sample([(f"{r * k}π cm²/s", "dA/dt = 2πr·(dr/dt): the factor 2 is missing."),
                     (f"{r * r}π cm²/s", "That is the area at that moment, not its rate of change."),
                     (f"{2 * k}π cm²/s", f"dA/dt = 2πr·(dr/dt): the radius, {r}, is missing."),
                     (f"{2 * r}π cm²/s", f"dA/dt = 2πr·(dr/dt): the rate of the radius, {k}, is missing."),
                     (f"{r * r * k}π cm²/s", "The derivative of πr² is 2πr·(dr/dt), not πr²·(dr/dt).")], 4),
                    sub="related_rates", tags=["related-rates"],
                    why=f"A = πr², so dA/dt = 2πr·(dr/dt) = 2π({r})({k}) = {2 * r * k}π.")
    if d == "medium":
        x, y, h = rng.choice([(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (4, 3, 5), (12, 5, 13), (9, 12, 15), (12, 16, 20)])
        k = rng.randint(1, 4)
        if rng.random() < 0.5:
            val = F(y * k, x)
            return num(rng, f"A {h}-foot ladder leans against a wall. Its top slides down the wall at {count(k, 'feet')} "
                            f"per second. How fast, in feet per second, is the base moving away from the wall when it is {x} feet from the wall?", val,
                       [(F(x * k, y), f"dx/dt = (y/x)·{k}: the height of the top, {y}, goes above the distance of the base."), (k, "The two ends do not move at the same speed."), (F(h * k, x), f"The numerator is the height of the top, {y}, not the length of the ladder."), (F(y * k, h), f"Divide by the distance of the base, {x}, not by the length of the ladder."), (F(x * k, h), f"Divide by the distance of the base, {x}, and multiply by the height, {y}."), (F(-y * k, x), "The base moves away from the wall, so x increases.")],
                       sub="related_rates", tags=["related-rates"],
                       why=f"x² + y² = {h * h} gives 2x·(dx/dt) + 2y·(dy/dt) = 0. With x = {x}, y = {y} and dy/dt = −{k}: "
                           f"dx/dt = ({y})({k})/{x} = {m(val)}.")
        val = F(-x * k, y)
        return num(rng, f"A {h}-foot ladder leans against a wall. Its base slides away from the wall at {count(k, 'feet')} "
                        f"per second. How fast is the top moving, in feet per second, when the base is "
                        f"{x} feet from the wall? (A negative rate means the top is moving down.)", val,
                   [(-val, "The top moves down as the base moves out, so its rate is negative."),
                    (F(-y * k, x), "dy/dt = −(x/y)·(dx/dt): the distance of the base goes on top."),
                    (-k, "The two ends do not move at the same speed."), (F(-x * k, h), f"Divide by the height of the top, {y}, not by the length of the ladder."), (F(-y * k, h), "dy/dt = −(x/y)·(dx/dt)."), (F(-h * k, y), f"The numerator is the distance of the base, {x}, not the length of the ladder."), (F(y * k, x), "The fraction is upside down, and the top moves down.")],
                   sub="related_rates", tags=["related-rates"],
                   why=f"x² + y² = {h * h} gives 2x·(dx/dt) + 2y·(dy/dt) = 0. With x = {x}, y = {y}: "
                       f"dy/dt = −({x})({k})/{y} = {m(val)}.")
    r = rng.randint(2, 6)
    if rng.random() < 0.5:
        return text(rng, f"A spherical balloon is inflated so that its radius increases at {k} centimeters per "
                         f"second. How fast is its volume increasing when the radius is {r} centimeters?",
                    f"{4 * r * r * k}π cm³/s",
                    rng.sample([(f"{pi(F(4 * r ** 3, 3))} cm³/s", "That is the volume at that moment, not its rate of change."),
                     (f"{4 * r * r}π cm³/s", f"Multiply by dr/dt = {k}."),
                     (f"{4 * r * k}π cm³/s", "dV/dt = 4πr²·(dr/dt): the radius is squared."),
                     (f"{pi(F(4 * r * r * k, 3))} cm³/s", "The derivative of (4/3)πr³ is 4πr²: the 3 cancels.")], 4),
                    sub="related_rates", tags=["related-rates"],
                    why=f"V = (4/3)πr³, so dV/dt = 4πr²·(dr/dt) = 4π({r * r})({k}) = {4 * r * r * k}π.")
    q = rng.choice([v for v in range(2, 13)]) * r * r * 2
    val = F(q, 4 * r * r)
    over = lambda v: f"{m(F(v))}/π" if F(v).denominator == 1 else f"{F(v).numerator}/({F(v).denominator}π)"
    return text(rng, f"Air is blown into a spherical balloon at {q} cubic centimeters per second. How fast, in centimeters per second, is its radius increasing when the radius is {r} centimeters?", over(val),
                rng.sample([(over(F(3 * q, 4 * r ** 3)), "Use the derivative of the volume, 4πr²·(dr/dt), not the volume itself."), (over(F(q, r * r)), "dV/dt = 4πr²·(dr/dt): the 4 is missing."), (over(F(q, 4 * r)), "dV/dt = 4πr²·(dr/dt): the radius is squared."), (f"{4 * r * r * q}π", "Divide by 4πr². The rate given is that of the volume, not of the radius."), (over(F(3 * q, 4 * r * r)), "The derivative of (4/3)πr³ is 4πr²: the 3 cancels.")], 4),
                sub="related_rates", tags=["related-rates"],
                why=f"V = (4/3)πr³, so dV/dt = 4πr²·(dr/dt). Then {q} = {4 * r * r}π·(dr/dt), and dr/dt = {over(val)}.")


@retrying
def ca_linearization(rng, d):
    """Tangent-line approximation."""
    if d == "easy":
        a, f, fp = rng.randint(1, 6), rng.randint(-5, 9), nz(rng, -5, 5)
        h = rng.choice([F(1, 10), F(1, 5), F(-1, 10), F(1, 2), F(-1, 5), F(3, 10)])
        val = f + fp * h
        dec = lambda v: f"{float(v):g}".replace("-", "−")
        return num(rng, f"A differentiable function f has f({a}) = {m(f)} and f′({a}) = {m(fp)}. Using the "
                        f"tangent line at x = {a}, what is the approximation for f({dec(a + h)})?",
                   val, [(f + fp, f"Multiply the slope by the change in x, {dec(h)}."), (f - fp * h, f"The change in x is {dec(h)}. Check the sign of slope times change."),
                         (f, "That is the starting value. The line rises or falls from there."), (fp * h, f"That is the change along the line. Add it to f({a}) = {m(f)}."), (f + h, f"Multiply the change in x by the slope, {m(fp)}."), (f + fp * (a + h), f"Multiply the slope by x − {a}, not by x."), (fp + f * h, f"f({a}) and f′({a}) have changed places.")],
                   sub="linearization", tags=["linearization"], fmt=dec,
                   why=f"L(x) = f({a}) + f′({a})(x − {a}) = {m(f)} + ({m(fp)})({dec(h)}) = {dec(val)}.")
    if d == "medium":
        if rng.random() < 0.6:
            s = rng.randint(2, 9)
            a, h = s * s, rng.choice([1, -1, 2, -2, 3])
            val = s + F(h, 2 * s)
            return num(rng, f"Using the line tangent to y = √x at x = {a}, what is the approximation for "
                            f"√{a + h}?", val,
                       [(s + F(h, s), "The slope of √x is 1/(2√x), not 1/√x."), (s + h, f"Multiply the change in x by the slope, 1/{2 * s}."),
                        (s - F(h, 2 * s), f"The change in x is {m(h)}. Check the sign."), (s + F(h, 2 * a), f"The slope is 1/(2√{a}) = 1/{2 * s}, not 1/(2·{a})."), (s, f"That is √{a}. The tangent line rises from there."), (F(h, 2 * s), f"That is the change along the line. Add it to √{a} = {s}.")],
                       sub="linearization", tags=["linearization"],
                       why=f"L(x) = {s} + (1/{2 * s})(x − {a}). At x = {a + h} that is {m(val)}.")
        s = rng.randint(2, 4)
        a, h = s ** 3, rng.choice([1, -1])
        val = s + F(h, 3 * s * s)
        return num(rng, f"Using the line tangent to y = x^(1/3) at x = {a}, what is the approximation for "
                        f"{a + h}^(1/3)?", val,
                   [(s + F(h, s * s), "The derivative of x^(1/3) is (1/3)x^(−2/3): the 1/3 is missing."), (s + F(h, 3 * s), f"{a}^(2/3) is {s}² = {s * s}, not {s}."), (s - F(h, 3 * s * s), f"The change in x is {m(h)}. Check the sign."), (s + F(h, 3), f"Multiply by {a}^(−2/3) = 1/{s * s} as well."), (s + h, f"Multiply the change in x by the slope, 1/{3 * s * s}."), (s, f"That is {a}^(1/3). The tangent line changes from there.")],
                   sub="linearization", tags=["linearization"],
                   why=f"The slope at x = {a} is (1/3)·{a}^(−2/3) = 1/{3 * s * s}. So L({a + h}) = {s} {sg(h)}/{3 * s * s} = {m(val)}.")
    a = rng.randint(-6, 9)
    h = rng.choice([F(1, 10), F(1, 5), F(-1, 10)])
    down = rng.random() < 0.5
    rise = rng.random() < 0.5
    conc, over, under = ("down", "greater", "less") if down else ("up", "less", "greater")
    near = f"{float(a + h):g}".replace("-", "−")
    return text(rng, f"The function f is twice differentiable. Near x = {m(a)} it is {'increasing' if rise else 'decreasing'}, and its graph is concave {conc}. The line tangent to the graph at "
                     f"x = {m(a)} is used to approximate f({near}). How does the approximation compare with f({near})?", f"It is {over}, because the tangent line lies {'above' if down else 'below'} the graph.",
                [(f"It is {under}, because the tangent line lies {'below' if down else 'above'} the graph.", f"A graph that is concave {conc} lies {'below' if down else 'above'} its tangent lines."),
                 (f"It is {over}, because f is {'increasing' if rise else 'decreasing'} near x = {m(a)}.", "Whether f increases or decreases does not decide this. The concavity does."),
                 (f"It is {under}, because f is {'increasing' if rise else 'decreasing'} near x = {m(a)}.", "Whether f increases or decreases does not decide this. The concavity does.") if rng.random() < 0.5 else
                 ("It is equal, because the tangent line touches the graph.", f"The two agree only at x = {m(a)} itself.")],
                sub="linearization", tags=["linearization", "concavity"],
                why=f"A graph that is concave {conc} lies {'below' if down else 'above'} its tangent lines, so the value on the line is {over} than f({near}).")


@retrying
def ca_lhopital(rng, d):
    """L'Hôpital's rule on 0/0 forms."""
    a, b = rng.sample(range(2, 9), 2)
    if d == "easy":
        val, expr = F(a, b), f"(e^({a}x) − 1) / ({b}x)"
        why = f"The form is 0/0. Differentiating top and bottom gives {a}e^({a}x)/{b}, which tends to {ratio(a, b)}."
        wrong = [(F(1, b), f"The chain rule brings out a factor of {a} on top."), (F(b, a), f"The {a} comes from the numerator, so it goes on top."), (0, "0/0 does not mean 0. Use L'Hôpital's rule."), (1, "Top and bottom tend to 0 at different rates."), (a, f"The derivative of the denominator is {b}."), (a * b, f"Divide by {b}, do not multiply.")]
    elif d == "medium":
        val, expr = F(a, b), f"ln(1 + {a}x) / sin({b}x)"
        why = f"The form is 0/0. Differentiating top and bottom gives [{a}/(1 + {a}x)]/[{b} cos({b}x)], which tends to {ratio(a, b)}."
        wrong = [(F(1, b), f"The chain rule brings out a factor of {a} on top."), (F(b, a), f"The {a} comes from the numerator, so it goes on top."), (0, "0/0 does not mean 0. Use L'Hôpital's rule."), (a, f"The chain rule brings out a factor of {b} below."), (F(a, b * (1 + a)), "Substitute x = 0 after differentiating: 1 + 0 = 1."), (1, "Top and bottom tend to 0 at different rates.")]
    else:
        c = rng.choice([1, 1, 2, 3])
        val, expr = F(a - b, c), f"(e^({a}x) − e^({b}x)) / {'x' if c == 1 else f'({c}x)'}"
        why = f"The form is 0/0. Differentiating top and bottom gives {f'{a}e^({a}x) − {b}e^({b}x)' if c == 1 else f'[{a}e^({a}x) − {b}e^({b}x)]/{c}'}, which tends to {f'{a} − {b} = {m(val)}' if c == 1 else f'({a} − {b})/{c} = {m(val)}'}."
        wrong = [(0, "0/0 does not mean 0. Use L'Hôpital's rule."), (F(a + b, c), "The two terms are subtracted."), (F(b - a, c), f"Keep the order: {a} − {b}."), (F(a, b), "The rule divides the derivative of the numerator by that of the denominator, not one term by the other."), (a - b if c > 1 else a, f"The derivative of the denominator is {c}." if c > 1 else f"The second term has a derivative too: −{b}e^({b}x)."), (F(1, c), "The chain rule brings out the factors " + f"{a} and {b}.")]
    return num(rng, f"What is the limit of {expr} as x approaches 0?", val, wrong, sub="lhopital", tags=["lhopital"], why=why)


# --------------------------------------------------------------------------- #
# Unit 5: extrema, concavity, MVT, optimization
# --------------------------------------------------------------------------- #
def _cubic(rng):
    """A cubic 2x³ − 3(r+s)x² + 6rs·x + c with critical points r < s."""
    r, s = sorted(rng.sample(range(-3, 5), 2))
    return r, s, [2, -3 * (r + s), 6 * r * s, rng.randint(-5, 5)]


@retrying
def aa_extrema(rng, d):
    """Critical points, local extrema and absolute extrema of a cubic."""
    r, s, c = _cubic(rng)
    f, fp = poly(c), f"6{fact(r)}{fact(s)}" if r else f"6x{fact(s)}"
    if d == "easy":
        kind, val, other = rng.choice([("maximum", r, s), ("minimum", s, r)])
        anti = "minimum" if kind == "maximum" else "maximum"
        return num(rng, f"At what value of x does f(x) = {f} have a relative {kind}?", val,
                   [(other, f"There f′ changes sign the other way: a relative {anti}."),
                    (F(r + s, 2), "There f″ is 0: a point of inflection."), (_ev(c, val), f"That is the value of f there. The question asks for x."), (-val, f"Set {fp} equal to 0: the signs of the solutions are the opposite of those in the factors."), (-other, f"Set {fp} equal to 0: the signs of the solutions are the opposite of those in the factors.")],
                   sub="extrema", tags=["extrema"],
                   why=f"f′(x) = {fp}. It changes from positive to negative at "
                       f"x = {m(r)}, a relative maximum, and from negative to positive at x = {m(s)}, a relative minimum.")
    if d == "medium":
        want = rng.choice(["decreasing", "increasing"])
        mid = m(F(r + s, 2))
        if want == "decreasing":
            return text(rng, f"On which interval is f(x) = {f} decreasing?", f"{m(r)} < x < {m(s)}",
                        [(f"x < {mid}", f"There the graph is concave down. That is about f″, not f′."), (f"x < {m(r)}", "There both factors of f′ are negative, so f′ is positive."),
                         (f"x > {m(s)}", "There both factors of f′ are positive, so f′ is positive.")],
                        sub="increasing_decreasing", tags=["first-derivative"],
                        why=f"f′(x) = {fp} is negative only between its zeros, {m(r)} and {m(s)}.")
        return text(rng, f"On which intervals is f(x) = {f} increasing?", f"x < {m(r)} and x > {m(s)}",
                    [(f"{m(r)} < x < {m(s)}", "Between the zeros of f′ the two factors have opposite signs, so f′ is negative."), (f"x > {m(s)} only", f"For x < {m(r)} both factors of f′ are negative, and their product is positive."), (f"x > {mid}", "There the graph is concave up. That is about f″, not f′."), (f"x < {m(r)} only", f"For x > {m(s)} both factors of f′ are positive.")],
                    sub="increasing_decreasing", tags=["first-derivative"],
                    why=f"f′(x) = {fp} is positive outside its zeros, {m(r)} and {m(s)}, and negative between them.")
    lo, hi = r - rng.randint(0, 2), s + rng.randint(0, 2)
    want = rng.choice(["maximum", "minimum"])
    cands = {x: _ev(c, x) for x in sorted({lo, r, s, hi})}
    val = (max if want == "maximum" else min)(cands.values())
    where = [x for x, v in cands.items() if v == val]
    name = lambda x: "an end of the interval" if x in (lo, hi) else "a critical point"
    wrong = [(v, f"That is f({m(x)}), at {name(x)}. {m(val)} is {'greater' if want == 'maximum' else 'less'}.") for x, v in cands.items() if v != val]
    if len(where) > 1 or len(wrong) < 2:
        raise Degenerate
    opp = (min if want == "maximum" else max)(cands.values())
    wrong.sort(key=lambda p: p[0] == opp)
    wrong += [(where[0], f"That is where the {want} occurs, not its value.")]
    if c[3]:
        wrong.append((val - c[3], "The constant term of f is missing."))
    return num(rng, f"What is the absolute {want} value of f(x) = {f} on the closed interval "
                    f"[{m(lo)}, {m(hi)}]?", val, wrong,
               sub="extrema", tags=["extrema", "closed-interval"],
               why=f"f′(x) = {fp}. Compare f at the critical points and at the ends: " + ", ".join(f"f({m(x)}) = {m(v)}" for x, v in cands.items())
                   + f". The {'greatest' if want == 'maximum' else 'least'} is {m(val)}.")


@retrying
def aa_concavity(rng, d):
    """Inflection points and concavity."""
    r, s, c = _cubic(rng)
    infl, f2 = F(r + s, 2), poly(_d(_d(c)))
    if d == "easy":
        return num(rng, f"At what value of x does the graph of f(x) = {poly(c)} have a point of inflection?",
                   infl, [(r, "There f′ is 0, not f″: a critical point."), (s, "There f′ is 0, not f″: a critical point."),
                          (r + s, f"Solve f″(x) = {f2} = 0: divide by 12."), (-infl, f"Solve f″(x) = {f2} = 0 with the signs as they are."), (_d(_d(c))[1], "That is f″(0)."), (F(r + s, 4), f"Solve f″(x) = {f2} = 0: divide by 12.")],
                   sub="concavity", tags=["concavity"],
                   why=f"f″(x) = {f2} is 0 at x = {m(infl)}, and it changes sign there.")
    if d == "medium":
        up = rng.random() < 0.5
        good, bad = (f"x > {m(infl)}", f"x < {m(infl)}") if up else (f"x < {m(infl)}", f"x > {m(infl)}")
        return text(rng, f"On which interval is the graph of f(x) = {poly(c)} concave {'up' if up else 'down'}?", good,
                    [(bad, f"There f″ is {'negative' if up else 'positive'}: concave {'down' if up else 'up'}."), *rng.sample([
                     (f"{m(r)} < x < {m(s)}", "There f is decreasing. Concavity depends on f″."),
                     (f"x > {m(s)}" if up else f"x < {m(r)}", f"The graph is concave {'up' if up else 'down'} there, but not only there: concavity changes where f″ is 0, not where f′ is."),
                     (f"x < {m(r)}" if up else f"x > {m(s)}", "There f is increasing. Concavity depends on f″.")], 2)],
                    sub="concavity", tags=["concavity"],
                    why=f"f″(x) = {f2} is {'positive' if up else 'negative'} for {good}.")
    # f″(x) = 12(x − p)(x − q)
    p, q = sorted(rng.sample(range(-3, 5), 2))
    lin = nz(rng, -9, 9)
    if (p + q) % 1 or p + q == 0 and p * q == 0:
        raise Degenerate
    c4 = [1, -2 * (p + q), 6 * p * q, lin, 0]
    f2 = f"12{fact(p)}{fact(q)}" if p else f"12x{fact(q)}"
    if rng.random() < 0.5:
        return text(rng, f"On which interval is the graph of f(x) = {poly(c4)} concave down?", f"{m(p)} < x < {m(q)}",
                    [(f"x < {m(p)}", "There both factors of f″ are negative, so f″ is positive."), (f"x > {m(q)}", "There both factors of f″ are positive, so f″ is positive."), (f"x < {m(F(p + q, 2))}", "There f″ is decreasing. What counts is whether f″ is negative.")],
                    sub="concavity", tags=["concavity"], why=f"f″(x) = {f2} is negative only between its zeros, {m(p)} and {m(q)}.")
    return text(rng, f"At which values of x does the graph of f(x) = {poly(c4)} have a point of inflection?", f"x = {m(p)} and x = {m(q)}",
                [(f"x = {m(p)} only", f"f″ changes sign at x = {m(q)} as well."), (f"x = {m(F(p + q, 2))} only", "There f″ has its least value. Points of inflection are where f″ changes sign."), (f"x = {m(-q)} and x = {m(-p)}" if {-p, -q} != {p, q} else f"x = {m(q)} only", f"Set {f2} equal to 0: the signs of the solutions are the opposite of those in the factors." if {-p, -q} != {p, q} else f"f″ changes sign at x = {m(p)} as well."), ("x = 0 only", "f″ is not 0 there." if p * q else "f″ has another zero, and it changes sign there too.")],
                sub="concavity", tags=["concavity"], why=f"f″(x) = {f2} is 0 at x = {m(p)} and x = {m(q)}, and it changes sign at both.")


@retrying
def aa_mvt(rng, d):
    """Mean Value Theorem."""
    a = rng.randint(-2, 2)
    b = a + rng.choice([2, 4, 6])
    if d == "easy":
        c = [nz(rng, -3, 3), nz(rng, -5, 5), rng.randint(-5, 5)]
        val, avg = F(a + b, 2), F(_ev(c, b) - _ev(c, a), b - a)
        return num(rng, f"Let f(x) = {poly(c)}. What value of c in ({m(a)}, {m(b)}) satisfies the conclusion "
                        f"of the Mean Value Theorem on [{m(a)}, {m(b)}]?", val,
                   [(avg, "That is the average rate of change. Now find where f′ takes that value."),
                    (a, "c lies strictly between the ends of the interval."), (b, "c lies strictly between the ends of the interval."), (F(-c[1], 2 * c[0]), "There f′ is 0. It has to equal the average rate of change."), (b - a, "That is the length of the interval."), (F(b - a, 2), f"That is half of the length of the interval. The interval starts at {m(a)}.")],
                   sub="mean_value_theorem", tags=["mvt"],
                   why=f"The average rate of change is ({m(_ev(c, b))} − {bracket(_ev(c, a))})/{b - a} = {m(avg)}. Setting "
                       f"f′(c) = {poly(_d(c), 'c')} equal to it gives c = {m(val)}.")
    if d == "medium":
        fa, fb = rng.randint(-6, 6), rng.randint(-6, 6)
        if fa == fb:
            raise Degenerate
        val = F(fb - fa, b - a)
        return num(rng, f"A function f is continuous on [{m(a)}, {m(b)}] and differentiable on ({m(a)}, {m(b)}), "
                        f"with f({m(a)}) = {m(fa)} and f({m(b)}) = {m(fb)}. For some c in the interval, the Mean Value Theorem guarantees that "
                        f"f′(c) has which value?", val,
                   [(fb - fa, f"That is the change in f. Divide it by the length of the interval, {b - a}."), (F(fa + fb, 2), "That is the average of the two values, not a rate of change."),
                    (0, "A slope of 0 is guaranteed only when the two values are equal."), (-val, "Subtract in the same order above and below."), (F(b - a, fb - fa), "The change in f goes on top."), (F(a + b, 2), "That is the middle of the interval, not a slope.")],
                   sub="mean_value_theorem", tags=["mvt"],
                   why=f"f′(c) equals the average rate of change: ({m(fb)} − {bracket(fa)})/({m(b)} − {bracket(a)}) = {m(val)}.")
    k, w = rng.randint(1, 9), rng.randint(1, 4)
    lo, hi = k - w, k + rng.choice([w, w + 1])
    form, right, why = rng.choice([(f"|x − {k}|", f"f is not differentiable at x = {k}.", f"The graph has a corner at x = {k}, inside the interval. There f is continuous, but it has no derivative."),
                                   (f"(x − {k})^(2/3)", f"f is not differentiable at x = {k}.", f"The graph has a cusp at x = {k}, inside the interval. There f is continuous, but it has no derivative."),
                                   (f"1/(x − {k})²", f"f is not continuous at x = {k}.", f"f is not defined at x = {k}, inside the interval, so it is not continuous on it.")])
    cont = "continuous" in right
    other = (f"f is not continuous at x = {k}.", f"f is defined at x = {k} and equal to its limit there, 0. It is the derivative that fails.") if not cont else (f"f′(x) is never equal to 0 on the interval.", "The theorem does not need f′ to be 0.")
    same = (f"f({lo}) and f({hi}) are equal.", "Equal values at the ends would be allowed.") if hi - k == w else (f"f({lo}) and f({hi}) are different.", "Different values at the ends are allowed. They give the slope that f′(c) must have.")
    return text(rng, f"Let f(x) = {form}. Why does the Mean Value Theorem not apply to f on [{lo}, {hi}]?", right,
                [other, same, ("The interval is closed.", "The theorem is stated for a closed interval."), (f"f is not defined at x = {lo}.", f"f({lo}) exists.")][:4 if rng.random() < 0.5 else 3],
                sub="mean_value_theorem", tags=["mvt", "hypotheses"], why=why)


@retrying
def aa_optimization(rng, d):
    """Optimization problems."""
    if d == "easy":
        p = rng.choice(range(20, 201, 4))
        val, q = F(p, 4) ** 2, p // 4
        return num(rng, f"A rectangle has a perimeter of {p} meters. What is the greatest possible area, in "
                        f"square meters?", val,
                   [((q + 5) * (q - 5) if q > 6 else (q + 2) * (q - 2), f"A rectangle {q + 5} by {q - 5} has that area. One that is closer to a square has more." if q > 6 else f"A rectangle {q + 2} by {q - 2} has that area. One that is closer to a square has more."),
                    (F(p * p, 8), f"That is {p // 2} by {q}, a rectangle with a perimeter of {p + 2 * q} meters."), (q, "That is the side of the best rectangle, not its area."), (F(p, 2) ** 2, f"Two sides add up to {p // 2}, so each side of a square is {q}, not {p // 2}."), (F(p, 2), "That is the sum of the length and the width.")],
                   sub="optimization", tags=["optimization"],
                   why=f"With sides x and {p // 2} − x, the area is A = x({p // 2} − x), and A′ = {p // 2} − 2x is 0 at x = {q}. The best rectangle is "
                       f"a square of area {q}² = {m(val)}.")
    if d == "medium":
        L = rng.choice(range(24, 481, 24))
        val = F(L * L, 8)
        return num(rng, f"A farmer has {L} meters of fencing to enclose a rectangular pen along a straight "
                        f"river; no fence is needed along the river. What is the greatest possible area, in "
                        f"square meters?", val,
                   [(F(L * L, 16), "That is a square with fence on all four sides. Here only three sides need fence."),
                    (F(L * L, 9), "That is a square with three fenced sides. A longer side along the river gives more."), (F(L * L, 4), f"That is {L // 2} by {L // 2}, which needs {3 * L // 2} meters of fence."), (F(L, 2), "That is the length of the long side, not the area."), (F(L, 4), "That is the width, not the area.")],
                   sub="optimization", tags=["optimization"],
                   why=f"With width x, the side along the river is {L} − 2x, and A = x({L} − 2x). A′ = {L} − 4x is 0 at x = {L // 4}, so the area is "
                       f"{L // 4}·{L // 2} = {m(val)}.")
    kind = rng.choice(["sum", "product", "distance"])
    if kind == "sum":
        k, s = rng.choice([(1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (2, 2), (2, 3), (2, 4), (3, 2), (3, 3), (4, 2), (4, 3)])
        a = k * s * s
        f1 = k + a
        return num(rng, f"For x > 0, what is the minimum value of f(x) = {coef(k, 'x')} + {a}/x?", 2 * k * s,
                   [(s, "That is where the minimum occurs, not its value."), (f1, "That is f(1), which is not the minimum."), (0, "Both terms are positive, so f(x) is never 0."), (k * s, "Both terms count: at the minimum they are equal."), (a, f"Set f′(x) = {k} − {a}/x² equal to 0 and find f there."), (4 * k * s, "At the minimum the two terms are equal, and there are two of them.")],
                   sub="optimization", tags=["optimization"],
                   why=f"f′(x) = {k} − {a}/x² is 0 at x = {s}, and f({s}) = {k * s} + {k * s} = {2 * k * s}. f′ changes from negative to positive there.")
    if kind == "product":
        s = rng.randint(2, 9)
        S = 3 * s
        val = 4 * s ** 3
        return num(rng, f"Two positive numbers x and y add up to {S}. What is the greatest possible value of x²y?", val,
                   [(F(S, 2) ** 3, "That takes the two numbers equal. The square makes it better for x to be larger."), (2 * s ** 3, f"That is xy² for x = {2 * s} and y = {s}. The larger number is the one that is squared."), (2 * s, "That is the best value of x, not of x²y."), (s ** 3, f"That is {s}³. x and y are not equal to {s} both."), (2 * s * s, "That is xy at the best point. x is squared."), (8 * s ** 3, f"That is {2 * s}³. y is only {s}.")],
                   sub="optimization", tags=["optimization"],
                   why=f"With y = {S} − x, P = x²({S} − x) = {S}x² − x³. P′ = {2 * S}x − 3x² = 3x({2 * s} − x) is 0 at x = {2 * s}, so y = {s} and P = {4 * s * s}·{s} = {val}.")
    s = rng.randint(1, 4)
    # the point of y = √x closest to (c, 0): c = x + 1/2
    x0 = s * s
    c = F(2 * x0 + 1, 2)
    return num(rng, f"Which point on the graph of y = √x is closest to the point ({m(c)}, 0)? What is its x-coordinate?".replace("Which point on the graph of y = √x is closest to the point", "One point on the graph of y = √x is closest to the point").replace("? What", ". What"), x0,
               [(c, "That is the point straight above. Another point is closer."), (F(2 * x0 + 1, 4), "Check the derivative of the squared distance: 2(x − c) + 1."), (0, f"The distance from (0, 0) is {m(c)}, which is greater."), (c + F(1, 2), "Check the sign: 2(x − c) + 1 = 0."), (s, "That is the y-coordinate of the closest point."), (c - 1, "The derivative of x is 1, and it is divided by 2.")],
               sub="optimization", tags=["optimization"],
               why=f"The square of the distance is D = (x − {m(c)})² + x, because y² = x. D′ = 2(x − {m(c)}) + 1 is 0 at x = {m(c)} − 1/2 = {x0}, and D″ = 2 > 0.")


@retrying
def aa_sign_chart(rng, d):
    """Read behavior of f from the signs of f′ and f″."""
    a, b, c = sorted(rng.sample(range(-6, 9), 3))
    if d == "easy":
        first = rng.choice("+−")
        signs = [first, "−" if first == "+" else "+", first]
        if rng.random() < 0.4:                                   # a zero of f′ without a change of sign
            i = rng.randrange(1, 3)
            signs = signs[:i] + [signs[i - 1]] + signs[i:]
        else:
            signs = signs + ["−" if first == "+" else "+"]
        signs = signs[:4]
    else:
        signs = [rng.choice("+−") for _ in range(4)]
    which = "f′" if d != "hard" else "f″"
    pts = [(x, u, v) for x, u, v in zip((a, b, c), signs, signs[1:])]
    n = sum(1 for _, u, v in pts if u != v)
    stim = table(f"Sign of {which}", ["Interval", which],
                 [[f"x < {m(a)}", signs[0]], [f"{m(a)} < x < {m(b)}", signs[1]], [f"{m(b)} < x < {m(c)}", signs[2]], [f"x > {m(c)}", signs[3]]])
    say = {("+", "−"): "from positive to negative", ("−", "+"): "from negative to positive"}
    if d == "easy":
        want = rng.choice(["maximum", "minimum"])
        turn = ("+", "−") if want == "maximum" else ("−", "+")
        hits = [x for x, u, v in pts if (u, v) == turn]
        if len(hits) != 1:
            raise Degenerate
        wrong = [(f"x = {m(x)}", f"There {which} changes {say[u, v]}: a relative {'minimum' if want == 'maximum' else 'maximum'}." if u != v else f"There {which} does not change sign, so f has no relative extremum.") for x, u, v in pts if x != hits[0]]
        mid = [x for x in range(a + 1, b)] or [x for x in range(b + 1, c)]
        if not mid:
            raise Degenerate
        wrong.append((f"x = {m(rng.choice(mid))}", f"{which} keeps its sign around this value."))
        return text(rng, f"The table shows the sign of f′ for a function f that is differentiable for all real numbers. At which value of x "
                         f"does f have a relative {want}?", f"x = {m(hits[0])}", wrong, sub="extrema", tags=["sign-chart"], stim=stim,
                    why=f"A relative {want} is where f′ changes {say[turn]}. That happens at x = {m(hits[0])}.")
    if n == 0:
        raise Degenerate
    plus = signs.count("+")
    where = [f"x = {m(x)}" for x, u, v in pts if u != v]
    where = "at " + (", ".join(where[:-1]) + " and " + where[-1] if n > 1 else where[0])
    if d == "hard":
        return num(rng, f"The table shows the sign of f″ for a function f that is twice differentiable for all real numbers. How many "
                        f"points of inflection does the graph of f have?", n,
                   [(3, "All three values separate intervals, but f″ has to change sign there."), (plus, "That counts the intervals on which f″ is positive."), (0, "f″ does change sign."), (4 - plus, "That counts the intervals on which f″ is negative."), (4, "That counts the intervals."), (n - 1, "One change of sign has been missed."), (n + 1, "One of these places has the same sign on both sides."), (2, "Count the changes of sign from one row to the next."), (1, "Count the changes of sign from one row to the next.")],
                   sub="concavity", tags=["sign-chart"], stim=stim,
                   why=f"A point of inflection is where f″ changes sign: {where}. That is {n}.")
    return num(rng, "The table shows the sign of f′ for a function f that is differentiable for all real numbers. How many relative "
                    "extrema does f have?", n,
               [(3, "All three values separate intervals, but f′ has to change sign there."), (plus, "That counts the intervals on which f increases."), (0, "f′ does change sign."), (4 - plus, "That counts the intervals on which f decreases."), (4, "That counts the intervals."), (n - 1, "One change of sign has been missed."), (n + 1, "One of these places has the same sign on both sides."), (2, "Count the changes of sign from one row to the next."), (1, "Count the changes of sign from one row to the next.")],
               sub="extrema", tags=["sign-chart"], stim=stim,
               why=f"A relative extremum is where f′ changes sign: {where}. That is {n}.")


# --------------------------------------------------------------------------- #
# Unit 6: Riemann sums, FTC, antiderivatives, substitution
# --------------------------------------------------------------------------- #
@retrying
def in_riemann(rng, d):
    """Riemann and trapezoidal sums from a table."""
    n = 4
    step = [rng.randint(1, 4) for _ in range(n)] if d == "hard" else [rng.randint(1, 3)] * n
    if d == "hard" and len(set(step)) == 1:
        raise Degenerate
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
    if len({left, right, trap}) < 3:
        raise Degenerate
    name = f"a {kind} Riemann sum" if kind != "trapezoidal" else "a trapezoidal sum"
    wrong = [(v, f"That is the {k} {'Riemann ' if k != 'trapezoidal' else ''}sum.") for k, v in (("left", left), ("right", right), ("trapezoidal", trap)) if v != val]
    heights = {"left": ys[:-1], "right": ys[1:]}.get(kind)
    if kind == "trapezoidal":
        wrong += [(left + right, "A trapezoid's area is the width times the average of its two heights: divide by 2."), (sum(ys) * step[0] if d != "hard" else sum(ys), "The first and the last height count half." if d != "hard" else "Each height has to be multiplied by a width.")]
        work = " + ".join(f"{s}·({u} + {v})/2" for s, u, v in zip(step, ys, ys[1:]))
    else:
        wrong += [(sum(heights), "Those are the heights alone. Multiply each by the width of its subinterval.") if step != [1] * n else (sum(ys), "Four subintervals need four heights, not five."), (F(sum(heights) * xs[-1], n), "The widths are not equal. Multiply each height by its own width.") if d == "hard" else (sum(ys) * step[0], "Four subintervals need four heights, not five.")]
        work = " + ".join(f"{s}·{y}" for s, y in zip(step, heights))
    return num(rng, f"Using {name} with the {n} subintervals indicated by the table, what is the "
                    f"approximation for the integral of f from {xs[0]} to {xs[-1]}?", val, wrong,
               sub="riemann_sums", tags=["riemann"], stim=stim,
               why=f"Width times {'average height' if kind == 'trapezoidal' else 'the height at the ' + kind + ' end'}, for each subinterval: {work} = {m(val)}.")


@retrying
def in_definite(rng, d):
    """Definite integrals of polynomials."""
    a = rng.randint(-2, 1)
    b = a + rng.randint(1, 3)
    c = pick(rng, d, [[nz(rng, -3, 4) * 2, rng.randint(-5, 6)]],
             [[nz(rng, -2, 2) * 3, nz(rng, -3, 3) * 2, rng.randint(-4, 5)]],
             [[nz(rng, -2, 2) * 4, 0, nz(rng, -3, 3) * 2, rng.randint(-4, 5)]])
    if d == "hard" and rng.random() < 0.5:
        # a power of x that is not a whole number
        k, s = rng.randint(1, 4) * 3, rng.randint(2, 4)
        r0 = rng.choice([0, 1])
        val = F(2 * k, 3) * (s ** 3 - r0)
        return num(rng, f"What is the value of the integral of {k}√x from x = {r0} to x = {s * s}?", val,
                   [(F(3 * k, 2) * (s ** 3 - r0), "Divide by the new exponent, 3/2, which multiplies by 2/3."), (k * (s ** 3 - r0), "Divide by the new exponent, 3/2."), (F(k, 2) * (F(1, s) - (1 if r0 else 0)) if r0 else F(k, 2 * s), "Integrate, do not differentiate."), (F(2 * k, 3) * s ** 3 if r0 else F(2 * k, 3) * s * s, "Subtract the value at the lower limit." if r0 else f"{s * s}^(3/2) is {s}³ = {s ** 3}."), (k * (s - r0), "Evaluate an antiderivative at the limits, not √x itself."), (F(2 * k, 3) * (s - r0), f"The antiderivative has x^(3/2), and {s * s}^(3/2) = {s ** 3}.")],
                   sub="definite_integrals", tags=["ftc"],
                   why=f"An antiderivative of {k}x^(1/2) is {F(2 * k, 3)}x^(3/2). At {s * s} it is {F(2 * k, 3)}·{s ** 3} = {F(2 * k, 3) * s ** 3}, and at {r0} it is {F(2 * k, 3) * r0}. The difference is {m(val)}.")
    A, val = _anti(c), _int(c, a, b)
    lo, hi = _ev(A, F(a)), _ev(A, F(b))
    raw = _ev([*c, 0], F(b)) - _ev([*c, 0], F(a))
    return num(rng, f"What is the value of the integral of {poly(c)} from x = {m(a)} to x = {m(b)}?", val,
               [(_ev(c, b) - _ev(c, a), "That evaluates the function itself at the limits. Use an antiderivative."),
                (-val, "Subtract the value at the lower limit from the value at the upper limit, not the reverse."),
                (hi, f"Subtract the antiderivative's value at the lower limit, {m(lo)}."), (hi + lo, f"The value at the lower limit, {m(lo)}, is subtracted."), (raw, "Each new exponent also divides its term."), (F(_ev(c, a) + _ev(c, b), 2) * (b - a), "That is the area of one trapezoid. The graph is not a line.") if d != "easy" else (val - c[1] * (b - a), "The constant term has to be integrated too.")],
               sub="definite_integrals", tags=["ftc"],
               why=f"The integral is {_steps(c, a, b)}.")


@retrying
def in_ftc(rng, d):
    """Fundamental Theorem of Calculus: derivative of an integral."""
    a = rng.randint(1, 3)
    c = [nz(rng, -3, 3), nz(rng, -4, 4), rng.randint(-5, 5)]
    if d == "easy":
        val = _ev(c, a)
        return num(rng, f"Let g(x) be the integral of {poly(c, 't')} with respect to t from t = 0 to t = x. "
                        f"What is g′({a})?", val,
                   [(_int(c, 0, a), f"That is g({a}), not g′({a})."), (_ev(_d(c), a), "g′ is the function under the integral itself, not its derivative."),
                    (val - c[2] if c[2] else -val, f"No value at 0 is subtracted in a derivative: g′({a}) is the function at {a}." if c[2] else "Check the signs."), (0, "g changes with x, so its derivative is not 0."), (c[2], f"That is the function at 0. Substitute x = {a}."), (_ev([*c, 0], a), "Do not integrate: the derivative undoes the integral.")],
                   sub="ftc", tags=["ftc"],
                   why=f"By the Fundamental Theorem, g′(x) = {poly(c)}, so g′({a}) = {m(val)}.")
    if d == "medium":
        A = a * a
        val = 2 * a * _ev(c, A)
        if a == 1 or val == 0:
            raise Degenerate
        return num(rng, f"Let g(x) be the integral of {poly(c, 't')} with respect to t from t = 0 to t = x². "
                        f"What is g′({a})?", val,
                   [(_ev(c, A), "Multiply by the derivative of the upper limit, 2x."),
                    (_ev(c, a), f"The upper limit is x² = {A}. Use the function there, and multiply by 2x."),
                    (2 * a * _ev(c, a), f"Evaluate the function at x² = {A}, not at {a}."), (A * _ev(c, A), f"The derivative of x² is 2x = {2 * a}, not x²."), (2 * a * _ev(_d(c), A), "The function under the integral is not differentiated."), (2 * _ev(c, A), "The derivative of x² is 2x, not 2."), (_int(c, 0, A), f"That is g({a}), not g′({a}).")],
                   sub="ftc", tags=["ftc", "chain-rule"],
                   why=f"g′(x) = f(x²)·2x, where f is the function under the integral. f({A}) = {m(_ev(c, A))}, so g′({a}) = {bracket(_ev(c, A))}·{2 * a} = {m(val)}.")
    areas = [rng.randint(2, 9) for _ in range(3)]
    sign = [1, -1, 1]
    xs = [0, 2, 5, 7]
    k = rng.choice([2, 3])
    val = sum(s * v for s, v in zip(sign[:k], areas[:k]))
    return num(rng, f"The graph of f lies above the x-axis on (0, 2), below it on (2, 5) and above it on (5, 7). "
                    f"The regions between the graph and the x-axis on those intervals have areas {areas[0]}, "
                    f"{areas[1]} and {areas[2]}. If g(x) is the integral of f from 0 to x, what is g({xs[k]})?",
               val, [(sum(areas[:k]), "A region below the x-axis counts as negative."),
                     (areas[k - 1] * sign[k - 1], "Start at 0 and include the earlier regions."),
                     (-val, "Regions above the axis are positive and regions below it negative."), (sum(s * v for s, v in zip(sign, areas)) if k == 2 else areas[0] - areas[1], f"Stop at x = {xs[k]}." if k == 2 else "The third region counts too."), (areas[0], "Include every region from 0 on.")],
               sub="accumulation", tags=["ftc", "accumulation"],
               why="Add the signed areas from 0: " + joined(*[s * v for s, v in zip(sign[:k], areas[:k])]) + f" = {m(val)}.")


@retrying
def in_properties(rng, d):
    """Properties of definite integrals."""
    a, b, c = sorted(rng.sample(range(-3, 9), 3))
    p, q = nz(rng, -8, 9), nz(rng, -8, 9)
    k = nz(rng, 2, 5)
    base = f"The integral of f from {m(a)} to {m(b)} is {m(p)}, and the integral of f from {m(b)} to {m(c)} is {m(q)}."
    if d == "easy":
        return num(rng, f"{base} What is the integral of f from {m(a)} to {m(c)}?", p + q,
                   [(p - q, "The two intervals lie side by side, so the integrals are added."), (q - p, "The two intervals lie side by side, so the integrals are added."), (p * q, "The integrals are added, not multiplied."), (-p - q, "The limits are in their usual order, so no sign changes."), (F(p + q, 2), "The integrals are added. An average is something else."), (p, f"That stops at {m(b)}."), (q, f"That starts at {m(b)}.")],
                   sub="integral_properties", tags=["properties"], why=f"The two intervals together run from {m(a)} to {m(c)}, so the integrals are added: {m(p)} + {bracket(q)} = {m(p + q)}.")
    if d == "medium":
        w = b - a
        if w == 1:
            raise Degenerate
        val = k * p + w * q
        return num(rng, f"The integral of f from {m(a)} to {m(b)} is {m(p)}. What is the integral of "
                        f"{k}f(x) {sg(q)} from {m(a)} to {m(b)}?", val,
                   [(k * p + q, f"The constant {m(q)} is integrated over an interval of length {w}."),
                    (k * p, f"The constant {m(q)} has to be integrated too."), (k * (p + w * q), f"Only f is multiplied by {k}."), (p + w * q, f"f is multiplied by {k}."), (k * p - w * q, f"Check the sign of the constant."), (k * p + b * q if b * q != w * q else k * p + (w + 1) * q, f"The length of the interval is {m(b)} − {bracket(a)} = {w}."), (k * p * w + w * q, f"The integral of f already covers the whole interval. It is not multiplied by {w}.")],
                   sub="integral_properties", tags=["properties"],
                   why=f"{k}·{bracket(p)} + {bracket(q)}·{w} = {m(val)}: the constant {m(q)} is multiplied by the length of the interval.")
    kind = rng.choice(["reverse", "inner"])
    if kind == "reverse":
        return num(rng, f"{base} What is the integral of f from {m(c)} to {m(a)}?", -(p + q),
                   [(p + q, f"The limits are reversed, from {m(c)} back to {m(a)}, so the sign changes."), (p - q, "Add the two integrals first, then change the sign of the sum."),
                    (q - p, "Add the two integrals first, then change the sign of the sum."), (-p, f"That covers only the part between {m(a)} and {m(b)}."), (-q, f"That covers only the part between {m(b)} and {m(c)}."), (-p * q, "The integrals are added, not multiplied.")],
                   sub="integral_properties", tags=["properties"],
                   why=f"From {m(a)} to {m(c)} the integral is {m(p)} + {bracket(q)} = {m(p + q)}. Reversing the limits changes the sign: {m(-(p + q))}.")
    whole = p + q
    j = rng.randint(2, 4)
    return num(rng, f"The integral of f from {m(a)} to {m(c)} is {m(whole)}, and the integral of f from {m(b)} to {m(c)} is {m(q)}. What is the integral of {j}f(x) from {m(a)} to {m(b)}?", j * p,
               [(p, f"Multiply by {j}."), (j * (whole + q), f"The part from {m(b)} to {m(c)} is taken away, not added."), (j * whole, f"That covers the whole interval from {m(a)} to {m(c)}."), (-j * p, "Subtract the part from the whole."), (j * whole - q, f"Both integrals are multiplied by {j}."), (whole - q * j, f"Both integrals are multiplied by {j}.")],
               sub="integral_properties", tags=["properties"],
               why=f"The integral of f from {m(a)} to {m(b)} is {m(whole)} − {bracket(q)} = {m(p)}. The factor {j} stays: {j}·{bracket(p)} = {m(j * p)}.")


@retrying
def in_substitution(rng, d):
    """u-substitution."""
    k = rng.randint(2, 9)
    if d == "easy":
        f, g, sgn = rng.choice([("cos", "sin", ""), ("sin", "cos", "−"), ("e^", "e^", "")])
        sp = "" if f == "e^" else " "
        alt = "−" if sgn == "" else ""
        dg = {"sin": f"cos({k}x)", "cos": f"−sin({k}x)", "e^": f"e^({k}x)"}[g]
        return text(rng, f"Which is an antiderivative of {f}({k}x)?", f"{sgn}(1/{k}){sp}{g}({k}x)",
                    [(f"{sgn}{k}{sp}{g}({k}x)", f"Divide by {k}. Multiplying by {k} is for derivatives."),
                     (f"{sgn}{g}({k}x)", f"Its derivative is {k}{sp}{f}({k}x), too large by a factor of {k}."),
                     (f"{alt}(1/{k}){sp}{g}({k}x)", f"Check the sign: the derivative of {g}({k}x) is {k} times {dg}.") if f != "e^" else (f"(1/{k + 1})e^({k + 1}x)", "The power rule is for powers of x. The exponent of e does not change.")],
                    sub="substitution", tags=["substitution"],
                    why=f"Let u = {k}x, so dx = du/{k}. Check: the derivative of {sgn}(1/{k}){sp}{g}({k}x) is {f}({k}x).")
    n = rng.choice([2, 3])
    if d == "medium":
        b, c0, j = rng.randint(1, 2), rng.randint(1, 5), rng.randint(1, 3)
        hi = b * b + c0
        if hi > 7:
            raise Degenerate
        top = hi ** (n + 1) - c0 ** (n + 1)
        val = F(j * top, n + 1)
        return num(rng, f"What is the value of the integral of {2 * j}x(x² + {c0}){sup(n)} from x = 0 to x = {b}?", val,
                   [(F(j * hi ** (n + 1), n + 1), f"Subtract the value at the lower limit, where u = {c0}."),
                    (F(j * b ** (n + 1), n + 1), f"With u = x² + {c0} the limits become {c0} and {hi}, not 0 and {b}."),
                    (j * top, f"Divide by the new exponent, {n + 1}."), (2 * val, f"{2 * j}x dx is {coef(j, 'du')}, because du = 2x dx."), (hi ** n * 2 * j * b, "That is the function at the upper limit, not an integral."), (F(j * (hi ** n - c0 ** n), n), f"The exponent goes up from {n} to {n + 1}.")],
                   sub="substitution", tags=["substitution"],
                   why=f"Let u = x² + {c0}, du = 2x dx. The integral is {'' if j == 1 else f'{j} times '}the integral of u{sup(n)} from {c0} to {hi}: {'' if j == 1 else f'{j}·'}({hi ** (n + 1)} − {c0 ** (n + 1)})/{n + 1} = {m(val)}.")
    if rng.random() < 0.5:
        a, p = rng.choice([(1, 2), (2, 2), (3, 2), (1, 3), (2, 3)])
        e = a ** p
        return text(rng, f"What is the value of the integral of x{sup(p - 1) if p > 2 else ''}·e^(x{sup(p)}) from "
                         f"x = 0 to x = {a}?", f"({ep(e)} − 1)/{p}",
                    [(f"{ep(e)} − 1", f"With u = x{sup(p)}, x{sup(p - 1) if p > 2 else ''} dx is du/{p}: divide by {p}."),
                     (f"{ep(e)}/{p}", f"Subtract the value at the lower limit, e⁰/{p} = 1/{p}."),
                     (f"({ep(a)} − 1)/{p}", f"The upper limit becomes u = {a}{sup(p)} = {e}.") if e != a else (f"{p}(e − 1)", f"With u = x{sup(p)}, x{sup(p - 1) if p > 2 else ''} dx is du/{p}: divide by {p}, do not multiply.")],
                    sub="substitution", tags=["substitution"],
                    why=f"Let u = x{sup(p)}, du = {p}x{sup(p - 1) if p > 2 else ''} dx. The integral is "
                        f"1/{p} of the integral of e^u from 0 to {e}.")
    c0, b, j = rng.randint(1, 5), rng.randint(1, 4), rng.randint(1, 3)
    hi = b * b + c0
    ln = lambda q: f"ln {q.numerator}" if q.denominator == 1 else f"ln({q})"
    k2 = 2 * j
    lead = lambda v: "" if v == 1 else f"{v} " if F(v).denominator == 1 else f"({v}) "
    R = F(hi, c0)
    return text(rng, f"What is the value of the integral of {coef(k2, 'x')}/(x² + {c0}) from x = 0 to x = {b}?", f"{lead(j)}{ln(R)}",
                [(f"{lead(k2)}{ln(R)}", f"With u = x² + {c0}, x dx is du/2, so {coef(k2, 'x')} dx is {coef(j, 'du')}."), (f"{lead(j)}ln {hi}" if c0 > 1 else f"{lead(j)}ln {hi + 1}", f"Subtract ln {c0}, the value at the lower limit." if c0 > 1 else f"The upper limit becomes u = {b}² + 1 = {hi}."), (f"{lead(j)}ln({F(b, c0)})" if F(b, c0).denominator > 1 else f"{lead(j)}ln {F(b, c0)}" if F(b, c0) > 1 else f"{lead(j)}ln {hi - c0 + 1}" if hi - c0 + 1 != R else f"{lead(F(j, 2))}{ln(R)}", f"With u = x² + {c0} the limits become {c0} and {hi}."), (f"{lead(F(j, 2))}{ln(R)}", f"{coef(k2, 'x')} dx is {coef(j, 'du')}, not half of that.")],
                sub="substitution", tags=["substitution"],
                why=f"Let u = x² + {c0}, du = 2x dx. The integral becomes {'' if j == 1 else f'{j} times '}the integral of 1/u from {c0} to {hi}: " + (f"{lead(j) + '(' if j > 1 else ''}ln {hi} − ln {c0}{')' if j > 1 else ''} = {lead(j)}{ln(R)}." if c0 > 1 else f"{lead(j)}{ln(R)}, because ln 1 = 0."))


@retrying
def in_initial(rng, d):
    """Antiderivatives with an initial condition; net change."""
    a = rng.randint(0, 2)
    b = a + rng.randint(1, 3)
    if d != "hard":
        c = [nz(rng, -3, 4) * 2, rng.randint(-5, 5)] if d == "easy" else [nz(rng, -2, 2) * 3, nz(rng, -3, 3) * 2, rng.randint(-4, 4)]
        fa, ch = rng.randint(-6, 9), _int(c, a, b)
        val = fa + ch
        if fa == 0:
            raise Degenerate
        return num(rng, f"If f′(x) = {poly(c)} and f({a}) = {m(fa)}, what is f({b})?", val,
                   [(ch, f"That is the change in f from {a} to {b}. Add f({a}) = {m(fa)}."), (fa + _ev(c, b), "f′ is a rate. Integrate it, do not just evaluate it."),
                    (fa - ch, "The change is added to the starting value."), (_ev(_anti(c), F(b)) + fa if a else fa + _ev([*c, 0], F(b)), f"Subtract the value of the antiderivative at x = {a}." if a else "Each new exponent also divides its term."), (_ev(c, b), f"That is f′({b})."), (fa + _ev(c, b) - _ev(c, a), "That adds the change in f′, not the integral of f′.")],
                   sub="antiderivatives", tags=["ftc", "initial-condition"],
                   why=f"f({b}) = f({a}) + the integral of f′ from {a} to {b} = {m(fa)} + {bracket(ch)} = {m(val)}.")
    p, q = nz(rng, -2, 3) * 6, nz(rng, -4, 4) * 2
    f1, f0, b = nz(rng, -6, 6), nz(rng, -6, 9), rng.randint(1, 3)
    # f″ = p x + q, f′(0) = f1, f(0) = f0
    val = p // 6 * b ** 3 + q // 2 * b * b + f1 * b + f0
    d1 = p // 2 * b * b + q * b + f1
    return num(rng, f"If f″(x) = {poly([p, q])}, f′(0) = {m(f1)} and f(0) = {m(f0)}, what is f({b})?", val,
               [(d1, f"That is f′({b}). Integrate once more."), (val - f0, f"The constant of the second integration is f(0) = {m(f0)}."), (val - f1 * b, f"f′(0) = {m(f1)} is a constant in f′, so f has the term {coef(f1, 'x')}."), (val - f1 * b + f1, f"The constant {m(f1)} in f′ becomes {coef(f1, 'x')} in f."), (p * b + q, f"That is f″({b})."), (f0 + d1, "Integrate f′, do not add its value.")],
               sub="antiderivatives", tags=["ftc", "initial-condition"],
               why=f"f′(x) = {poly([p // 2, q, f1])}, because f′(0) = {m(f1)}. Then f(x) = {poly([p // 6, q // 2, f1, f0])}, because f(0) = {m(f0)}. So f({b}) = {m(val)}.")


# --------------------------------------------------------------------------- #
# Unit 7: differential equations
# --------------------------------------------------------------------------- #
@retrying
def de_slope(rng, d):
    """Slopes in a slope field."""
    x, y = nz(rng, -3, 3), nz(rng, -3, 3)
    forms = {"easy": [("x + y", x + y, x - y, "Add the two coordinates."), ("x − y", x - y, x + y, "Subtract y from x."), ("2x + y", 2 * x + y, x + y, "Double x first: 2x + y, not x + y."), ("y − 2x", y - 2 * x, y + 2 * x, "2x is subtracted, not added.")],
             "medium": [("xy", x * y, x + y, "Multiply the coordinates, do not add them."), ("x² − y", x * x - y, 2 * x - y, "x² is x times x, not 2x."), ("y − x²", y - x * x, y - 2 * x, "x² is x times x, not 2x."), ("x(y + 1)", x * (y + 1), x * y + 1, f"The factor x multiplies the whole of y + 1.")],
             "hard": [("x/y", F(x, y), F(y, x), "The fraction is upside down."), ("y²/x", F(y * y, x), F(2 * y, x), "y² is y times y, not 2y."), ("(x + y)/y", F(x + y, y), F(x, y), "Dividing gives x/y + 1: the 1 is missing.")]}
    if d == "hard" and rng.random() < 0.55:
        k = rng.randint(1, 4)
        rows = {f"dy/dx = x − y": "the line y = x", "dy/dx = x + y": "the line y = −x", f"dy/dx = y − {k}": f"the line y = {k}", f"dy/dx = x − {k}": f"the line x = {k}", "dy/dx = xy": "both axes", f"dy/dx = y + {k}": f"the line y = −{k}", f"dy/dx = x + {k}": f"the line x = −{k}"}
        right = rng.choice([r for r in rows if r != "dy/dx = xy"])
        near = [r for r in rows if r != right]
        return text(rng, f"A slope field has horizontal segments exactly at the points on {rows[right]}. Which "
                         f"differential equation could it represent?", right,
                    [(o, f"Its slopes are 0 on {rows[o]}.") for o in rng.sample(near, 3)],
                    sub="slope_fields", tags=["slope-field"],
                    why=f"Horizontal segments mean dy/dx = 0. For {right} that happens exactly on {rows[right]}.")
    expr, val, slip, note = rng.choice(forms[d])
    f = {"x + y": lambda u, v: u + v, "x − y": lambda u, v: u - v, "2x + y": lambda u, v: 2 * u + v, "y − 2x": lambda u, v: v - 2 * u, "xy": lambda u, v: u * v, "x² − y": lambda u, v: u * u - v, "y − x²": lambda u, v: v - u * u, "x(y + 1)": lambda u, v: u * (v + 1),
         "x/y": lambda u, v: F(u, v), "y²/x": lambda u, v: F(v * v, u), "(x + y)/y": lambda u, v: F(u + v, v)}[expr]
    flips = [(f(-x, y), "x"), (f(x, -y), "y")]
    return num(rng, f"A slope field is drawn for the differential equation dy/dx = {expr}. What is the slope "
                    f"of the segment at the point ({m(x)}, {m(y)})?", val,
               [(slip, note), *[(v, f"That uses {n} = {m(-x if n == 'x' else -y)}. Check its sign.") for v, n in flips], (F(y, x), "That is the slope of the line from the origin to the point. The slope comes from the equation."), (f(y, x), "x and y have changed places."), (0, "The segment is horizontal only where dy/dx is 0."), (y, "That is the y-coordinate of the point."), (x, "That is the x-coordinate of the point."), (-val, "Check the signs of the coordinates.")],
               sub="slope_fields", tags=["slope-field"],
               why=f"Substitute x = {m(x)} and y = {m(y)} into {expr}: the slope is {m(val)}.")


@retrying
def de_separable(rng, d):
    """Solve separable equations with an initial condition."""
    if d == "easy":
        p, q, y0 = nz(rng, -3, 3) * 2, rng.randint(-5, 5), nz(rng, -5, 6)
        t = rng.randint(1, 3)
        ch = _int([p, q], 0, t)
        val = y0 + ch
        return num(rng, f"If dy/dx = {poly([p, q])} and y = {m(y0)} when x = 0, what is y when x = {t}?", val,
                   [(ch, f"That is the change in y. Add the starting value, {m(y0)}."), (y0 + _ev([p, q], t), "dy/dx is a rate. Integrate it, do not just evaluate it."),
                    (y0 - ch, "The change in y is added to the starting value."), (y0 + p * t * t + q * t, f"The antiderivative of {coef(p, 'x')} is {coef(p // 2, 'x²')}."), (_ev([p, q], t), "That is dy/dx at that point, not y."), (y0 + p // 2 * t * t if q else y0 + p * t, f"The term {m(q)} has the antiderivative {coef(q, 'x')}." if q else "The antiderivative of x is x²/2.")],
                   sub="separable", tags=["differential-equations"],
                   why=f"y = {poly([p // 2, q, y0])}. At x = {t}, y = {m(val)}.")
    if d == "medium":
        k, y0 = nz(rng, -4, 4), rng.randint(2, 9)
        return text(rng, f"Which function is the solution of dy/dx = {coef(k, 'y')} with y(0) = {y0}?",
                    f"y = {y0}{ekx(k)}",
                    rng.sample([(f"y = {ekx(k)} + {y0 - 1}", f"It gives y(0) = {y0}, but its derivative is {coef(k, ekx(k))}, not {coef(k, 'y')}. The constant is a factor."),
                     (f"y = {y0}{ekx(-k)}", f"Its derivative is {m(-k)} times y. Check the sign of the exponent." if abs(k) > 1 else f"Its derivative is {'−y' if k > 0 else 'y'}. Check the sign of the exponent."),
                     (f"y = {coef(k, 'x')} + {y0}" if k > 0 else f"y = {y0} − {coef(-k, 'x')}", f"Its derivative is the constant {m(k)}, not {coef(k, 'y')}."),
                     (f"y = {ekx(k)}", f"At x = 0 this is 1, not {y0}.")], 4),
                    sub="separable", tags=["differential-equations", "exponential"],
                    why=f"Separating gives ln|y| = {coef(k, 'x')} + C, so y = C{ekx(k)}, and y(0) = {y0} gives C = {y0}.")
    x0, y0 = rng.choice([(0, 3), (0, 4), (0, 2), (3, 4), (4, 3), (0, 5), (1, 2), (2, 1), (1, 3)])
    s = rng.choice([1, -1])
    # dy/dx = s x / y: y² = s x² + C
    C = y0 * y0 - s * x0 * x0
    x1 = rng.choice([v for v in range(1, 10) if v != x0 and s * v * v + C > 0] or [None])
    if x1 is None:
        raise Degenerate
    v2 = s * x1 * x1 + C
    right = root(v2)
    f = "x/y" if s > 0 else "−x/y"
    alt = -s * x1 * x1 + y0 * y0 + s * x0 * x0
    opts = [(str(v2), "That is y². Take the square root."), (root(x1 * x1 + y0) if s > 0 else root(abs(y0 * y0 - x1)), f"Use the starting point: y² {'−' if s > 0 else '+'} x² = {C} there."), (root(alt) if alt > 0 else str(y0), "Check the sign of x² in the solution." if alt > 0 else "y changes when x changes."),
            (str(y0 + s * (x1 - x0)) if y0 + s * (x1 - x0) > 0 else root(x1 * x1 + 1), "The slope is not constant. Separate the variables first."), (root(v2 + abs(C)) if C else root(v2 + 1), f"The constant is {m(C)}: check it with the starting point.")]
    return text(rng, f"If dy/dx = {f} and y = {y0} when x = {x0}, what is y when x = {x1}? (y > 0)", right, opts,
                sub="separable", tags=["differential-equations"],
                why=f"y dy = {'x dx' if s > 0 else '−x dx'} gives y² = {'x²' if s > 0 else '−x²'} + C. The starting point gives C = {C}, so y² = {v2} and "
                    f"y = {right}.")


@retrying
def de_verify(rng, d):
    """Recognize a solution or a proportional-growth statement."""
    if d == "easy":
        k = rng.choice([v for v in range(-9, 10) if abs(v) > 1])
        e = ekx(k)
        return text(rng, f"Which differential equation is satisfied by y = {e}?", f"dy/dx = {m(k)}y",
                    rng.sample([("dy/dx = y", f"Differentiating brings out a factor of {m(k)}."), (f"dy/dx = {m(k)}x", f"The derivative is {m(k)}{e}, a multiple of y and not of x."),
                     (f"dy/dx = {m(-k)}y", "Check the sign of the exponent."), (f"dy/dx = {m(k)}xy", f"The derivative of {coef(k, 'x')} is {m(k)}, with no x.")], 4),
                    sub="solutions", tags=["differential-equations"],
                    why=f"dy/dx = {m(k)}{e} = {m(k)}y.")
    if d == "medium":
        q, v, ways = rng.choice([("a population P of rabbits", "P", (1, 0)), ("the mass M of a radioactive sample", "M", (0,)),
                           ("the balance B of a savings account", "B", (1,)), ("the number N of bacteria in a dish", "N", (1, 0)),
                           ("the amount A of a drug in the bloodstream", "A", (0,)),
                           ("the value V of a machine", "V", (0,)), ("the charge Q on a capacitor", "Q", (0,)), ("the number D of people who own a new device", "D", (1,)), ("the mass F of a piece of melting ice", "F", (0,)), ("the area S covered by a mold", "S", (1,)), ("the number L of lilies on a pond", "L", (1,))])
        grow = rng.choice(ways)
        s, o = ("", "−") if grow else ("−", "")
        return text(rng, f"The rate of change of {q} with respect to time t is proportional to {v} itself, and {v} is {'increasing' if grow else 'decreasing'}. Which equation "
                         f"models this, where k is a positive constant?", f"d{v}/dt = {s}k{v}",
                    rng.sample([(f"d{v}/dt = {o}k{v}", f"k and {v} are positive, so this makes {v} {'decrease' if grow else 'increase'}."),
                     (f"d{v}/dt = {s}kt", f"The rate is proportional to {v}, not to the time."),
                     (f"d{v}/dt = {s}k", f"That is a constant rate. Here the rate depends on {v}."),
                     (f"{v} = {s}kt", f"The rate of change is d{v}/dt, not {v}.")], 4),
                    sub="modeling", tags=["differential-equations", "modeling"],
                    why=f"“Proportional to {v}” means a constant times {v}. {v} is {'increasing' if grow else 'decreasing'}, so the rate is {'positive' if grow else 'negative'}.")
    if rng.random() < 0.5:
        a = nz(rng, -9, 9)
        return num(rng, f"For which value of the constant r is y = e^(rx) a solution of dy/dx {sg(-a)}y = 0?".replace(" 1y", " y"), a,
                   [(-a, f"Substituting gives r {sg(-a)} = 0. Check the sign."), (0, f"With r = 0, y = 1 and dy/dx = 0, and the left side is {m(-a)}."), (F(1, a), f"Substituting gives r {sg(-a)} = 0."), (a - 1, f"Substituting gives r {sg(-a)} = 0, not r {sg(1 - a)} = 0."), (a + 1, f"Substituting gives r {sg(-a)} = 0, not r {sg(-1 - a)} = 0."), (2 * a, "The equation has only the first derivative.")],
                   sub="solutions", tags=["differential-equations"],
                   why=f"With y = e^(rx), dy/dx = r·y, so (r {sg(-a)})y = 0 and r = {m(a)}.")
    p, q = nz(rng, 1, 5), nz(rng, -6, 6)
    # y = Ax + B solves dy/dx = px − y + q? : A = p x − Ax − B + q → A = p, B = q − p
    right = f"y = {poly([p, q - p])}"
    return text(rng, f"Which function is a solution of dy/dx = {joined(term(p, 'x'), '−y', m(q))}?", right,
                [(f"y = {poly([p, q])}", f"Its slope is {p}, but the right side becomes {coef(p, 'x')} − ({poly([p, q])}) {sg(q)} = 0."), (f"y = {poly([p, p + q])}", f"Its slope is {p}, but the right side becomes {m(-p)}."), (f"y = {poly([-p, q - p])}", f"Its slope is {m(-p)}, and the terms in x on the right side do not cancel."), (f"y = {poly([p, -p - q])}" if -p - q not in (q, p + q, q - p) else f"y = {poly([p, q + 1 - p])}", "Substitute it: the two sides differ by a constant.")],
                sub="solutions", tags=["differential-equations"],
                why=f"For y = {poly([p, q - p])} the left side is {p}. The right side is {coef(p, 'x')} − ({poly([p, q - p])}) {sg(q)} = {p}. The two sides agree for every x.")


@retrying
def de_exponential(rng, d):
    """Exponential growth and decay models."""
    T = rng.randint(2, 9)
    if d == "easy":
        n = rng.randint(2, 4)
        p0 = rng.choice([50, 100, 150, 200, 300, 400, 500])
        if rng.random() < 0.5:
            val = p0 * 2 ** n
            return num(rng, f"A population grows at a rate proportional to its size and doubles every {T} hours. "
                            f"If it starts at {p0}, what is its size after {T * n} hours?", val,
                       [(p0 * (n + 1), f"That adds {p0} every {T} hours. The population doubles each time."), (p0 * 2 * n, f"{n} doublings multiply by 2{sup(n)} = {2 ** n}, not by 2·{n}."), (p0 * 2 ** (n - 1), f"{T * n} hours is {n} doubling periods, not {n - 1}."), (p0 * 2 ** (n + 1), f"{T * n} hours is {n} doubling periods, not {n + 1}."), (p0 * n, f"{n} doublings multiply by 2{sup(n)} = {2 ** n}, not by {n}."), (p0 * n * n, f"The number is multiplied by 2{sup(n)}, not by {n}².")],
                       sub="exponential_models", tags=["exponential"],
                       why=f"{T * n} hours is {n} doubling periods: {p0}·2{sup(n)} = {val}.")
        p0 = rng.choice([160, 240, 320, 400, 480, 640, 800, 960])
        val = F(p0, 2 ** n)
        return num(rng, f"A radioactive sample decays at a rate proportional to its mass, with a half-life of {T} days. "
                        f"If it starts at {p0} grams, how many grams are left after {T * n} days?", val,
                   [(F(p0, 2 * n), f"{n} half-lives divide by 2{sup(n)} = {2 ** n}, not by 2·{n}."), (F(p0, 2 ** (n - 1)), f"{T * n} days is {n} half-lives, not {n - 1}."), (F(p0, 2 ** (n + 1)), f"{T * n} days is {n} half-lives, not {n + 1}."), (p0 - val, "That is the mass that has decayed."), (0, "Half of what is left decays each time, so some always remains."), (F(p0, n), f"{n} half-lives divide by 2{sup(n)} = {2 ** n}, not by {n}.")],
                   sub="exponential_models", tags=["exponential"],
                   why=f"{T * n} days is {n} half-lives: {p0}/2{sup(n)} = {m(val)}.")
    if d == "medium":
        r, w, per = rng.choice([(2, "doubles", "years"), (3, "triples", "years"), (2, "doubles", "hours"), (3, "triples", "days")])
        return text(rng, f"A quantity satisfies dy/dt = ky and {w} every {T} {per}. What is k?", f"(ln {r})/{T}",
                    rng.sample([(f"{T} ln {r}", f"From {T}k = ln {r}, divide by {T}."), (f"{r}/{T}", f"e^({T}k) = {r}: take a logarithm before dividing."),
                     (f"(ln {T})/{r}", f"The factor in {T} {per} is {r}, so the logarithm is ln {r}."), (f"ln({F(r, T)})" if F(r, T).denominator > 1 else f"ln {F(r, T)}", f"The logarithm is of {r} alone, and then it is divided by {T}.")], 4),
                    sub="exponential_models", tags=["exponential"],
                    why=f"y = y₀e^(kt), so after {T} {per} e^({T}k) = {r}. Then {T}k = ln {r}, and k = (ln {r})/{T}.")
    r = rng.choice([2, 3, 4, 5])
    if rng.random() < 0.5:
        return text(rng, f"A substance decays so that dy/dt = −ky. After {T} days, 1/{r} of the original amount "
                         f"remains. What is k?", f"(ln {r})/{T}",
                    rng.sample([(f"−(ln {r})/{T}", "The minus sign is already in dy/dt = −ky, so k is positive."),
                     (f"{T} ln {r}", f"From {T}k = ln {r}, divide by {T}."), (f"1/{r * T}", f"e^(−{T}k) = 1/{r}: take a logarithm before dividing."),
                     (f"(ln {T})/{r}", f"The logarithm is of the fraction that remains, 1/{r}.")], 4),
                    sub="exponential_models", tags=["exponential", "decay"],
                    why=f"e^(−{T}k) = 1/{r} gives −{T}k = −ln {r}, so k = (ln {r})/{T}.")
    a, b = rng.choice([(2, 8), (3, 9), (2, 6), (4, 8), (5, 10), (2, 10), (3, 12)])
    j = b // a
    y0, f = rng.choice([4, 6, 8, 10, 12]), rng.choice([2, 3])
    val = y0 * f ** j
    return num(rng, f"The quantity y satisfies dy/dt = ky. At t = 0, y = {y0}, and at t = {a}, y = {y0 * f}. What is y at t = {b}?", val,
               [(y0 + y0 * (f - 1) * j, f"That adds {y0 * (f - 1)} every {a} units of time. The quantity is multiplied by {f} each time."), (y0 * f * j, f"It is multiplied by {f} a total of {j} times, not by {f}·{j}."), (y0 * f ** (j - 1) if j > 2 else y0 * f, f"From t = 0 to t = {b} there are {j} such steps."), (y0 * f ** (j + 1), f"From t = 0 to t = {b} there are {j} such steps."), (y0 * f * f ** j, f"Start from y = {y0} at t = 0."), (y0 * f ** b if b < 5 else y0 * b, f"It is multiplied by {f} in every {a} units of time, not in every unit." if b < 5 else "The quantity grows by a factor, not in proportion to t.")],
               sub="exponential_models", tags=["exponential"],
               why=f"In {a} units of time y is multiplied by {f}. From t = 0 to t = {b} that happens {j} times: {y0}·{f}{sup(j)} = {val}.")


@retrying
def de_general(rng, d):
    """General solutions and behavior of solution curves."""
    p, q = nz(rng, -3, 4) * 2, rng.randint(-5, 5)
    if d == "easy":
        return text(rng, f"Which is the general solution of dy/dx = {poly([p, q])}?", f"y = {poly([p // 2, q, 0])} + C",
                    [(f"y = {poly([p, q, 0])} + C", f"The antiderivative of {coef(p, 'x')} is {coef(p // 2, 'x²')}."),
                     (f"y = {poly([p // 2, q, 0])}", "That is one solution. The general solution has a constant C."),
                     (f"y = {m(p)} + C", "That is the derivative of the right side. Integrate it instead.") if rng.random() < 0.5 else (f"y = {poly([p * 2, q, 0])} + C", "Divide by the new exponent, do not multiply.")],
                    sub="solutions", tags=["differential-equations"],
                    why=f"Integrate the right side: y = {poly([p // 2, q, 0])} + C.")
    a = rng.randint(1, 12)
    if d == "medium":
        up, flip = rng.random() < 0.5, rng.random() < 0.5
        eq = f"{a} − y" if flip else f"y − {a}"
        rise = up != flip
        return text(rng, f"For the differential equation dy/dx = {eq}, which statement describes the solution "
                         f"curve through a point with y {'>' if up else '<'} {a}?",
                    f"It {'rises' if rise else 'falls'}, because dy/dx is {'positive' if rise else 'negative'} there.",
                    [(f"It {'falls' if rise else 'rises'}, because dy/dx is {'negative' if rise else 'positive'} there.", f"For y {'>' if up else '<'} {a}, {eq} is {'positive' if rise else 'negative'}."),
                     (f"It is horizontal, because dy/dx is 0 there.", f"dy/dx is 0 only on the line y = {a}."),
                     (f"It crosses the line y = {a} and then turns back.", f"y = {a} is a solution itself, and other solutions do not cross it.")],
                    sub="slope_fields", tags=["differential-equations", "qualitative"],
                    why=f"When y {'>' if up else '<'} {a}, dy/dx = {eq} is "
                        f"{'positive, so the curve rises' if rise else 'negative, so the curve falls'}.")
    k = rng.randint(1, 4)
    L = rng.randint(2, 9)
    y0 = rng.choice([v for v in range(0, 15) if v != L])
    eq = f"{L} − y" if k == 1 else f"{k * L} − {k}y"
    return num(rng, f"For dy/dx = {eq} with y(0) = {y0}, what is the limit of y as x approaches ∞?", L,
               [(y0, f"y changes from its starting value, because the slope there is {m(k * L - k * y0)}."), (k * L, f"Set {eq} equal to 0 and solve for y.") if k > 1 else (2 * L, f"The slope is 0 at y = {L}, and the solution cannot pass that line."), (0, f"At y = 0 the slope is {k * L}, so y does not stay there."), (-L, f"Set {eq} equal to 0 and check the sign."), (F(L + y0, 2), "The solution does not stop halfway. It keeps coming closer to the line where the slope is 0."), (F(L, k) if k > 1 else L + 1, f"Set {eq} equal to 0 and solve for y."), (L + y0, f"The starting value is not added to the limit.")],
               sub="solutions", tags=["differential-equations", "equilibrium"],
               why=f"dy/dx is 0 at y = {L}. {'Below' if y0 < L else 'Above'} that line the slope is {'positive' if y0 < L else 'negative'}, so the solution {'rises' if y0 < L else 'falls'} toward y = {L} and levels off.")


# --------------------------------------------------------------------------- #
# Unit 8: applications of integration
# --------------------------------------------------------------------------- #
@retrying
def ia_average(rng, d):
    """Average value of a function."""
    a = rng.randint(-1, 2)
    b = a + rng.choice([2, 3, 4])
    if d == "hard":
        kind = rng.choice(["root", "trig", "exp"])
        if kind == "root":
            s, k = rng.randint(2, 4), rng.randint(1, 4) * 3
            val = F(2 * k * s, 3)
            return num(rng, f"What is the average value of f(x) = {k}√x on the interval [0, {s * s}]?", val,
                       [(F(2 * k * s ** 3, 3), f"That is the integral. Divide it by the length of the interval, {s * s}."), (F(k * s, 2), "That is the average of the two end values. The graph is not a line."), (F(k, s), "That is the average rate of change."), (k * s, "That is the greatest value, at the right end."), (F(3 * k * s, 2), "Divide by the new exponent, 3/2, which multiplies by 2/3."), (F(2 * k * s * s, 3), f"{s * s}^(3/2) is {s ** 3}, and dividing it by {s * s} leaves {s}.")],
                       sub="average_value", tags=["average-value"],
                       why=f"The integral is {F(2 * k, 3)}·{s * s}^(3/2) = {F(2 * k, 3) * s ** 3}. Dividing by {s * s} gives {m(val)}.")
        k = rng.randint(1, 6)
        if kind == "trig":
            fn, hi, area, w = rng.choice([("sin", "π", 2, F(1)), ("sin", "π/2", 1, F(1, 2)), ("cos", "π/2", 1, F(1, 2))])
            q = k * area / w                                    # over π
            return text(rng, f"What is the average value of f(x) = {coef(k, f'{fn} x') if k == 1 else f'{k} {fn} x'} on the interval [0, {hi}]?", f"{m(q)}/π",
                        [(f"{m(k * area)}", f"That is the integral. Divide it by the length of the interval, {hi}."), (f"{m(F(k, 2))}" if w == F(1, 2) else "0", "That is the average of the two end values. The graph is not a line."), (pi(k * area * w), "Divide by the length of the interval, do not multiply."), (f"{m(2 * q)}/π", f"The integral of {fn} x from 0 to {hi} is {area}.")],
                        sub="average_value", tags=["average-value"],
                        why=f"The integral of {fn} x from 0 to {hi} is {area}, so the integral of f is {m(k * area)}. Dividing by {hi} gives {m(q)}/π.")
        T = rng.choice([2, 3, 4])
        return text(rng, f"What is the average value of f(x) = {coef(k, 'eˣ')} on the interval [0, {T}]?", f"{k}({ep(T)} − 1)/{T}" if k > 1 else f"({ep(T)} − 1)/{T}",
                    [(f"{k}({ep(T)} − 1)" if k > 1 else f"{ep(T)} − 1", f"That is the integral. Divide it by the length of the interval, {T}."), (f"{k}({ep(T)} + 1)/2" if k > 1 else f"({ep(T)} + 1)/2", "That is the average of the two end values. The graph is not a line."), (f"{coef(k, ep(T))}/{T}", "Subtract the value of the antiderivative at 0, where e⁰ = 1.")],
                    sub="average_value", tags=["average-value"],
                    why=f"The integral is {coef(k, ep(T))} − {k}. Dividing by the length of the interval, {T}, gives the average value.")
    c = [nz(rng, -3, 4) * 2, rng.randint(-5, 6)] if d == "easy" else [rng.choice([3, -3, 6]), nz(rng, -3, 3) * 2, rng.randint(-4, 5)]
    I = _int(c, a, b)
    val = I / (b - a)
    fa, fb = _ev(c, a), _ev(c, b)
    wrong = [(I, f"That is the integral. Divide it by the length of the interval, {b - a}."), (F(fb - fa, b - a), "That is the average rate of change, not the average value."), (fb, "That is the value at the right end."), (fa, "That is the value at the left end.")]
    wrong += [(F(fa + fb, 2), "That is the average of the two end values. The graph is not a line."), (_ev(c, F(a + b, 2)), "That is the value at the middle of the interval. The graph is not a line."), (I / 2 if b - a != 2 else I / 4, f"Divide by the length of the interval, {b - a}.")] if d == "medium" else [(val - c[1] if c[1] else -val, "The constant term belongs to the average too." if c[1] else "Check the sign."), (F(I, 2) if b - a != 2 else F(I, b) if b not in (0, 2) else I * 2, f"Divide by the length of the interval, {m(b)} − {bracket(a)} = {b - a}.")]
    return num(rng, f"What is the average value of f(x) = {poly(c)} on the interval [{m(a)}, {m(b)}]?", val, wrong,
               sub="average_value", tags=["average-value"],
               why=f"The integral is {_steps(c, a, b)}. Dividing by the length of the interval, {b - a}, gives {m(val)}.")


@retrying
def ia_area(rng, d):
    """Area between curves."""
    if d == "easy":
        k, b = rng.randint(1, 5), rng.randint(2, 4)
        c = [k, rng.randint(1, 6)]
        val, h = _int(c, 0, b), _ev(c, b)
        return num(rng, f"What is the area of the region bounded by y = {poly(c)}, the x-axis, x = 0 and "
                        f"x = {b}?", val,
                   [(h * b, f"That is a rectangle {b} by {h}. The line starts at {c[1]}, lower than {h}."), (_int([k, 0], 0, b), f"The constant {c[1]} adds a rectangle, {c[1]} by {b}."), (h, "That is the height at the right side, not an area."),
                    (c[1] * b, "That is only the rectangle under the starting height."), (k * b * b + c[1] * b, "The antiderivative of x is x²/2."), (2 * val, "A trapezoid's area is the width times the average of the two heights.")],
                   sub="area", tags=["area"], why=f"The area is {_steps(c, 0, b)}.")
    if d == "medium":
        s, j = rng.randint(1, 5), rng.randint(1, 4)                # y = js·x and y = jx² meet at 0 and s
        K, Q, u = coef(j * s, "x"), coef(j, "x²"), j * s ** 3
        val = F(u, 6)
        return num(rng, f"What is the area of the region enclosed by y = {K} and y = {Q}?", val,
                   [(F(u, 3), "That is the area under the parabola. Subtract it from the area under the line."), (F(u, 2), "That is the area under the line. Subtract the area under the parabola."),
                    (F(5 * u, 6), "Subtract the two areas, do not add them."), (u, f"That is a rectangle {s} by {j * s * s}."), (F((j * s) ** 3, 6), f"The curves meet where {K} = {Q}, at x = {s}.") if j > 1 else (F(u, 12), "The difference 1/2 − 1/3 is 1/6.")],
                   sub="area", tags=["area-between"],
                   why=f"The curves meet at x = 0 and x = {s}, with the line on top. The integral of {K} − {Q} from 0 to {s} "
                       f"is {m(F(u, 2))} − {m(F(u, 3))} = {m(val)}.")
    a, k = rng.randint(1, 5), rng.randint(1, 4)
    val, top = F(4 * k * a ** 3, 3), k * a * a
    region = (f"y = {coef(k, 'x²')} and y = {top}" if rng.random() < 0.5 else
              f"y = {top} − {coef(k, 'x²')} and the x-axis")
    return num(rng, f"What is the area of the region enclosed by {region}?", val,
               [(F(2 * k * a ** 3, 3), f"That is the half from x = 0 to x = {a}. The region also reaches from −{a} to 0."),
                (2 * k * a ** 3, f"That is the whole rectangle {2 * a} by {top}. Subtract the part outside the region."), (F(8 * k * a ** 3, 3), "Subtract the integral of the squared term, do not add it."), (top, "That is the greatest height of the region, not its area."), (k * a ** 3, "That is a triangle. The curved region is larger."), (4 * k * a ** 3, "The antiderivative of x² is x³/3.")],
               sub="area", tags=["area-between"],
               why=f"The curves meet at x = −{a} and x = {a}. The integral of {top} − {coef(k, 'x²')} from −{a} to {a} is {2 * k * a ** 3} − {m(F(2 * k * a ** 3, 3))} = {m(val)}.")


@retrying
def ia_volume(rng, d):
    """Volumes of revolution and known cross-sections."""
    b, k = rng.randint(1, 6), rng.randint(1, 5)

    def three(rows):
        rows = [r for r in rows if r]
        return rng.sample(rows, len(rows))
    if d == "easy":
        v = F(k * k * b ** 3, 3)
        K = coef(k, "x")
        return text(rng, f"The region bounded by y = {K}, the x-axis and x = {b} is revolved about the "
                         f"x-axis. What is the volume of the solid?", pi(v),
                    three([(pi(F(k * b * b, 2)), "A disc has area πr²: square the radius before integrating."), (m(v), "A disc has area πr²: π is a factor."),
                     (pi(F(k * k * b ** 3, 1)), "The antiderivative of x² is x³/3."), k > 1 and (pi(F(k * b ** 3, 3)), f"Square the whole radius: ({K})² = {k * k}x²."), (pi(2 * v), "A disc has area πr², with no factor of 2.")]),
                    sub="volume", tags=["volume", "disk"],
                    why=f"A disc has radius {K} and area π·{coef(k * k, 'x²')}. The integral from 0 to {b} is π·{'' if k == 1 else f'{k * k}·'}{b ** 3}/3 = {pi(v)}.")
    if d == "medium":
        v = F(k * k * b * b, 2)
        K = coef(k, "√x")
        return text(rng, f"The region bounded by y = {K}, the x-axis and x = {b} is revolved about "
                         f"the x-axis. What is the volume of the solid?", pi(v),
                    three([(m(v), "A disc has area πr²: π is a factor."), (pi(k * k * b * b), "The antiderivative of x is x²/2."), k > 1 and (pi(F(k * b * b, 2)), f"Square the whole radius: ({K})² = {k * k}x."), (pi(F(k * k * b ** 3, 3)), "The square of √x is x, not x²."), (pi(4 * v), "The 2 of the antiderivative divides. It does not multiply.")]),
                    sub="volume", tags=["volume", "disk"],
                    why=f"A disc has radius {K} and area π·{coef(k * k, 'x')}. The integral from 0 to {b} is π·{'' if k == 1 else f'{k * k}·'}{b * b}/2 = {pi(v)}.")
    if rng.random() < 0.5:
        # squares on the region under y = k√x or between y = x² and y = c
        c = rng.randint(1, 3)
        val = F(16 * c ** 5, 15)
        return num(rng, f"The base of a solid is the region enclosed by y = x² and y = {c * c}. "
                        f"Cross sections perpendicular to the x-axis are squares. What is the volume of the solid?", val,
                   [(F(4 * c ** 3, 3), "That is the area of the base. Square the side before integrating."), (F(8 * c ** 5, 15), f"The region runs from x = −{c} to x = {c}."), (2 * c ** 5 - F(2 * c ** 5, 5), f"({c * c} − x²)² has a middle term, −{2 * c * c}x²."), (2 * c ** 5, f"That is a box {2 * c} long with squares of side {c * c} throughout. The side shrinks toward the ends."), (F(2 * c ** 5, 5), f"The side is {c * c} − x², not x²."), (F(32 * c ** 5, 15), f"The region runs from x = −{c} to x = {c}. It is counted once.")],
                   sub="volume", tags=["volume", "cross-sections"],
                   why=f"The side of a square at x is {c * c} − x². The integral of ({c * c} − x²)² = {c ** 4} − {2 * c * c}x² + x⁴ from −{c} to {c} is {m(val)}.")
    k = rng.randint(1, 3)
    val = F(k * k * b ** 3, 3)
    K = coef(k, "x")
    return num(rng, f"The base of a solid is the region bounded by y = {K}, the x-axis and x = {b}. "
                    f"Cross sections perpendicular to the x-axis are squares. What is the volume of the solid?",
               val, [(F(k * b * b, 2), "That is the area of the base. Square the side before integrating."),
                     (k * k * b ** 3, "The antiderivative of x² is x³/3."), (F(k * b ** 3, 3), f"Square the whole side: ({K})² = {k * k}x².") if k > 1 else (F(b ** 3, 6), "That would be half of each square."), (k * k * b * b, "That is the area of the largest square."), (F(k * k * b ** 3, 2), "A square's area is the side squared, and the antiderivative of x² is x³/3."), (F(k * k * b * b, 2), "The antiderivative of x² is x³/3, not x²/2.")],
               sub="volume", tags=["volume", "cross-sections"],
               why=f"The side of a square at x is {K}, and its area is {coef(k * k, 'x²')}. The integral from 0 to {b} is {m(val)}.")


@retrying
def ia_motion(rng, d):
    """Displacement, total distance and position from velocity."""
    r = rng.randint(1, 4)
    k = rng.randint(1, 3) * 2
    T = r + rng.randint(1, 3)
    c = [k, -k * r]          # v(t) = k(t − r)
    if rng.random() < 0.4:
        c = [-k, k * r]
    disp, one_, two = _int(c, 0, T), _int(c, 0, r), _int(c, r, T)
    dist = abs(one_) + abs(two)
    v, vT, v0 = f"v(t) = {poly(c, 't') if c[0] > 0 else joined(m(c[1]), term(c[0], 't'))}", _ev(c, T), _ev(c, 0)
    if d == "easy":
        return num(rng, f"A particle moves along a line with velocity {v}. What is its displacement from "
                        f"t = 0 to t = {T}?", disp,
                   [(dist, "That is the total distance traveled. Displacement counts the two directions with opposite signs."), (vT, "That is the velocity at the end."),
                    (vT - v0, "That is the change in velocity. Displacement is the integral of the velocity."), (vT * T, "The velocity is not constant, so multiplying it by the time does not work."), (-disp, "Check the signs of the two terms."), (one_, f"That stops at t = {r}, when the particle turns around."), (F(c[0] * T * T, 2), f"The constant term {m(c[1])} has to be integrated too.")],
                   sub="motion", tags=["motion", "displacement"],
                   why=f"Displacement is the integral of the velocity: {_steps(c, 0, T).replace('x', 't')}.")
    if d == "medium":
        return num(rng, f"A particle moves along a line with velocity {v}. What is the total distance it "
                        f"travels from t = 0 to t = {T}?", dist,
                   [(abs(disp), "That is the size of the displacement. The particle turns around, and distance counts both parts."),
                    (abs(one_), f"That is the distance up to t = {r}. Add the part after the particle turns around."),
                    (abs(two), f"That is the distance after t = {r}. Add the part before the particle turns around."), (abs(v0) * T, "The speed is not constant, so multiplying it by the time does not work."), (2 * dist, "The antiderivative of t is t²/2."), (abs(vT) * T, "The speed is not constant, so multiplying it by the time does not work."), (abs(vT) + abs(v0), "Those are the speeds at the two ends, not distances.")],
                   sub="motion", tags=["motion", "distance"],
                   why=f"v changes sign at t = {r}. The particle covers {m(abs(one_))} before that and {m(abs(two))} after it: {m(abs(one_))} + {m(abs(two))} = {m(dist)}.")
    x0 = nz(rng, -5, 8)
    return num(rng, f"A particle moves along the x-axis with velocity {v} and is at x = {m(x0)} when t = 0. "
                    f"What is its position at t = {T}?", x0 + disp,
               [(disp, f"That is the displacement. Add the starting position, {m(x0)}."), (x0 + dist, "The position changes by the displacement, not by the total distance."),
                (x0 + vT, "The velocity at the end is not the change in position."), (x0 - disp, "The displacement is added to the starting position."), (x0 + one_, f"That is the position at t = {r}, when the particle turns around."), (x0 + vT * T, "The velocity is not constant, so multiplying it by the time does not work."), (x0 + F(c[0] * T * T, 2), f"The constant term {m(c[1])} has to be integrated too.")],
               sub="motion", tags=["motion", "position"],
               why=f"The displacement is the integral of the velocity from 0 to {T}, which is {m(disp)}. So x({T}) = {m(x0)} + {bracket(disp)} = {m(x0 + disp)}.")


_FLOWS = [("Water flows into a tank", "liters", "of water flow into the tank", "leave", "leaves", "in the tank", 1), ("Sand is added to a pile", "tons", "of sand are added", "are taken away", "is taken away", "in the pile", 1),
          ("Customers enter a store", "people", "enter the store", "leave", "leaves", "in the store", 2)]


@retrying
def ia_accumulation(rng, d):
    """Net change from a rate."""
    T = rng.randint(2, 4)
    ctx, u, does, leave, leaves, place, by = rng.choice(_FLOWS)
    if d == "hard":
        c = [-3, rng.randint(2, 7) * 2, rng.randint(1, 9)]
        if min(_ev(c, F(j, 4)) for j in range(4 * T + 1)) < 0:           # a rate of arrival is never negative
            raise Degenerate
    else:
        c = [rng.randint(1, 4) * 2, rng.randint(1, 9)]
    tot, end, r0 = _int(c, 0, T), _ev(c, T), _ev(c, 0)
    r = poly(c, "t") if c[0] > 0 else joined(m(c[2]), term(c[1], "t"), term(c[0], "t²"))
    if d == "easy":
        return num(rng, f"{ctx} at a rate of r(t) = {r} {u} per hour. How many {u} {does} "
                        f"from t = 0 to t = {T} hours?", tot,
                   [(end * T, f"The rate reaches {end} only at the end. Integrate it."), (end, f"That is the rate at t = {T}, not an amount."), (r0 * T, f"The rate is {r0} only at the start. Integrate it."),
                    (end - r0, "That is the change in the rate, not an amount."), (_int([c[0], 0], 0, T), f"The constant {c[1]} in the rate has to be integrated too."), (c[0] * T * T + c[1] * T, "The antiderivative of t is t²/2.")],
                   sub="accumulation", tags=["net-change"], why=f"The amount is the integral of the rate: {_steps(c, 0, T).replace('x', 't')}.")
    start, out = rng.randint(10, 60), rng.randint(1, 5)
    val = start + tot - out * T
    if val <= 0 or min(start + _int(c, 0, F(j, 2)) - out * F(j, 2) for j in range(2 * T + 1)) < 0:
        raise Degenerate
    return num(rng, f"{ctx} at a rate of r(t) = {r} {u} per hour, while {count(out, u)} per hour {leave if out > 1 else leaves}. "
                    f"There are {start} {u} {place} at t = 0. How many {u} are there at t = {T} hours?", val,
               [(start + tot, f"Subtract what is lost: {out} per hour for {T} hours."), (tot - out * T, f"That is the change. Add the {start} at the start."),
                *[p for p in [(start + tot - out, f"{out} per hour for {T} hours is {out * T}, not {out}."), (start + end - out, f"That adds the net rate at t = {T}. Integrate the rates."), (start - tot + out * T, "What comes in is added, and what goes out is subtracted."), (start + tot + out * T, "What goes out is subtracted."), (start + (end - out) * T, "The rate is not constant. Integrate it.")] if p[0] >= 0]],
               sub="accumulation", tags=["net-change"],
               why=f"The integral of r from 0 to {T} is {m(tot)}, and {out}·{T} = {out * T} {'go' if u == 'people' else 'are lost'}: {start} + {m(tot)} − {out * T} = {m(val)}.".replace(" go:", " leave:"))


# The topic-level skills that use these families are assembled in calc_topics.
FAMILIES = {}
