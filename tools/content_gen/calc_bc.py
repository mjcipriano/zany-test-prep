"""AP Calculus BC-only families: further integration techniques, parametric /
polar / vector-valued functions, and infinite series.

``num`` and ``text`` come from calc_gen: every wrong option is a mistake made in this very
question, with a note that names it, and a draw with fewer than three of them is drawn again.
"""
from __future__ import annotations

import math

from .ap_core import Degenerate, F, coef, m, nz, pi, pick, retrying, sg, sup, table, table_of  # noqa: F401
from .calc_gen import ekx, fact, named, num, poly, ratio, text
from .util import bracket, joined, term

DIV = "The integral diverges."


# --------------------------------------------------------------------------- #
# Unit 6 (BC): integration by parts, partial fractions, improper integrals
# --------------------------------------------------------------------------- #
@retrying
def bi_parts(rng, d):
    """Integration by parts."""
    k = rng.randint(2, 7)
    if d == "easy":
        q = k * k
        E, S, C = ekx(k), f"sin({k}x)", f"cos({k}x)"
        minus, plus = "The formula is uv minus the integral of v du.", "The formula is uv minus the integral of v du, and here that integral is negative."
        parts, power = "The second part, the integral of v du, is missing.", f"The antiderivative of a product is not found factor by factor. Use u = x."
        f, right, wrong = rng.choice([
            (f"x·{E}", f"(x/{k}){E} − (1/{q}){E}", [(f"(x/{k}){E} + (1/{q}){E}", minus), (f"(x²/2)·(1/{k}){E}", power), (f"(x/{k}){E}", parts), (f"(x/{k}){E} − (1/{k}){E}", f"{E} is integrated twice, and each time it brings a factor of 1/{k}.")]),
            (f"x·{C}", f"(x/{k}) {S} + (1/{q}) {C}", [(f"(x/{k}) {S} − (1/{q}) {C}", f"The integral of {S} is −(1/{k}) {C}, so the two minus signs give a plus."), (f"(x²/2)·(1/{k}) {S}", power), (f"(x/{k}) {S}", parts), (f"(x/{k}) {S} + (1/{k}) {C}", f"There are two integrations, and each brings a factor of 1/{k}.")]),
            (f"x·{S}", f"−(x/{k}) {C} + (1/{q}) {S}", [(f"(x/{k}) {C} + (1/{q}) {S}", f"An antiderivative of {S} is −(1/{k}) {C}."), (f"−(x²/2)·(1/{k}) {C}", power), (f"−(x/{k}) {C}", parts), (f"−(x/{k}) {C} − (1/{q}) {S}", plus)])])
        return text(rng, f"Which is the indefinite integral of {f} with respect to x?", f"{right} + C", [(f"{w} + C", n) for w, n in rng.sample(wrong, 4)],
                    sub="integration_by_parts", tags=["by-parts"],
                    why=f"Take u = x and dv = {f[2:]} dx. Then du = dx, and uv minus the integral of v du gives the answer.")
    a = rng.randint(1, 4)
    f0, fa, g0, ga = (nz(rng, -5, 6) for _ in range(4))
    I = nz(rng, -9, 9)
    if d == "medium":
        val = fa * ga - f0 * g0 - I
        stim = table("Values of f and g", ["x", "f(x)", "g(x)"], [[0, m(f0), m(g0)], [a, m(fa), m(ga)]])
        return num(rng, f"Functions f and g have continuous derivatives, with the values shown. If the integral "
                        f"of f′(x)g(x) from 0 to {a} is {m(I)}, what is the integral of f(x)g′(x) from 0 to {a}?",
                   val, [(fa * ga - f0 * g0, "That is the change in f(x)g(x). The given integral has to be subtracted."),
                         (fa * ga - f0 * g0 + I, "The given integral is subtracted, not added."),
                         (fa * ga - I, f"Subtract f(0)g(0) = {m(f0 * g0)} as well."), (fa * ga + f0 * g0 - I, "The value of f(x)g(x) at 0 is subtracted, not added."), (I - fa * ga + f0 * g0, "The two parts have changed places."), ((fa - f0) * (ga - g0) - I, "Take the change of the product f(x)g(x), not the product of the changes.")],
                   sub="integration_by_parts", tags=["by-parts", "table"], stim=stim,
                   why=f"The two integrals add up to the change in f(x)g(x): ({m(fa)})({m(ga)}) − ({m(f0)})({m(g0)}) = {m(fa * ga - f0 * g0)}. Subtract {bracket(I)}: {m(val)}.")
    val = a * fa - I
    if rng.random() < 0.5:
        return num(rng, f"A function f has a continuous derivative, f({a}) = {m(fa)}, and the integral of f from 0 "
                        f"to {a} is {m(I)}. What is the integral of x·f′(x) from 0 to {a}?", val,
                   [(a * fa + I, "The integral of f is subtracted, not added."), (fa - I, f"The first part is x·f(x) at x = {a}, which is {a}·{bracket(fa)}."),
                    (a * fa, "The integral of f has to be subtracted."), (I - a * fa, "The two parts have changed places."), (F(a * a, 2) * fa, "x and f′ cannot be integrated separately and multiplied."), (a * fa - a * I, "The integral of f is subtracted once. It is not multiplied by x.")],
                   sub="integration_by_parts", tags=["by-parts"],
                   why=f"Take u = x and dv = f′(x) dx. The integral is [x·f(x)] from 0 to {a}, minus the integral of f: {a}·{bracket(fa)} − {bracket(I)} = {m(val)}.")
    if a == 1:
        raise Degenerate
    # the integral of ln x · x^(n) from 1 to e
    n = rng.randint(1, 4)
    c = (n + 1) ** 2
    E = "e²" if n == 1 else f"e{sup(n + 1)}"
    return text(rng, f"What is the value of the integral of {'x' if n == 1 else 'x' + sup(n)} ln x from x = 1 to x = e?", f"({coef(n, E)} + 1)/{c}",
                [(f"({coef(n, E)} − 1)/{c}", f"At x = 1 the second part is −1/{c}, and it is subtracted: that gives a plus."), (f"{E}/{n + 1}", "That is only uv. The integral of v du has to be subtracted."), (f"({coef(n + 2, E)} − 1)/{c}", "The integral of v du is subtracted, not added.")],
                sub="integration_by_parts", tags=["by-parts", "logarithm"],
                why=f"Take u = ln x and dv = {'x' if n == 1 else 'x' + sup(n)} dx. An antiderivative is (x{sup(n + 1)}/{n + 1}) ln x − x{sup(n + 1)}/{c}. At e it is {coef(n, E)}/{c}, and at 1 it is −1/{c}.")


@retrying
def bi_partial(rng, d):
    """Partial fractions."""
    a, b = rng.sample([v for v in range(-6, 7) if v], 2)
    c = nz(rng, 1, 6)
    A, B = fact(a), fact(b)
    if d == "easy":
        den = a - b
        val = F(c, den)
        return num(rng, f"If {c}/({A}{B}) = A/{A} + B/{B}, what is the value of A?", val,
                   [(-val, f"That is B. For A substitute x = {m(a)}, where {A} is 0."),
                    (F(c, a + b) if a + b else c, f"Substitute x = {m(a)} into {B}: {m(a)} {sg(-b)} = {m(den)}."),
                    (c, f"Divide by the value of {B} at x = {m(a)}."), (F(den, c), f"{c} goes on top, and the value of {B} below."), (den, f"That is the value of {B} at x = {m(a)}. Divide {c} by it."), (F(c, 2), f"{c} is not simply shared between A and B."), (F(c, -a * b), f"That is the left side at x = 0, not A.")],
                   sub="partial_fractions", tags=["partial-fractions"],
                   why=f"Multiply both sides by {A} and set x = {m(a)}: A = {c}/({m(a)} {sg(-b)}) = {m(val)}.")
    if d == "medium":
        k = F(c, a - b)

        def ln(v, inside):
            v = F(v)
            lead = {1: "", -1: "−"}.get(v, f"{m(v)} " if v.denominator == 1 else f"{'−' if v < 0 else ''}({m(abs(v))}) ")
            return f"{lead}ln |{inside}| + C"
        return text(rng, f"Which is the indefinite integral of {c}/({A}{B}) with respect to x?", ln(k, f"{A}/{B}"),
                    [(ln(k, f"{A}{B}"), "The two coefficients have opposite signs, so the logarithms are subtracted. That gives a quotient."),
                     (ln(c, f"{A}{B}"), "The logarithm of the whole denominator does not work. Split the fraction first."),
                     (ln(-k, f"{A}/{B}"), f"The coefficient of 1/{A} is {c}/({m(a)} {sg(-b)}) = {m(k)}. Check its sign.")],
                    sub="partial_fractions", tags=["partial-fractions"],
                    why=f"The coefficient of 1/{A} is {c}/({m(a)} {sg(-b)}) = {m(k)}, and that of 1/{B} is {m(-k)}. The difference of the two logarithms is the logarithm of a quotient.")
    p, w, hi = rng.randint(1, 6), rng.choice([1, 1, 2, 3]), rng.randint(1, 3)
    # w/((x+p)(x+p+w)) from 0 to hi = ln[(hi+p)(p+w)/((hi+p+w)p)]
    q = p + w
    V = F((hi + p) * q, (hi + q) * p)
    ln = lambda v: f"ln {v}" if F(v).denominator == 1 else f"ln({F(v)})"
    return text(rng, f"What is the value of the integral of {w}/((x + {p})(x + {q})) from x = 0 to x = {hi}?", ln(V),
                [(ln(1 / V), "The function is positive on the interval, so the value is positive. This one is negative."),
                 (ln(F((hi + p) * (hi + q), p * q)), "The second logarithm is subtracted, because its coefficient is −1."),
                 (ln(F(hi + p, p)), f"That is only the part with 1/(x + {p}). Subtract the part with 1/(x + {q})."),
                 (ln(F(hi + p, hi + q)) if F(hi + p, hi + q) != V else f"{F(w, (hi + p) * (hi + q))}", f"Subtract the value at the lower limit, x = 0.")],
                sub="partial_fractions", tags=["partial-fractions"],
                why=f"{w}/((x + {p})(x + {q})) = 1/(x + {p}) − 1/(x + {q}). An antiderivative is ln[(x + {p})/(x + {q})]. From 0 to {hi} this gives "
                    f"{ln(F(hi + p, hi + q))} − {ln(F(p, q))} = {ln(V)}.")


@retrying
def bi_improper(rng, d):
    """Improper integrals: converge to a value or diverge."""
    if d == "easy":
        p, k, a = rng.randint(2, 6), rng.choice([1, 1, 2, 3, 4, 6]), rng.choice([1, 1, 2])
        val = F(k, (p - 1) * a ** (p - 1))
        prompt = f"What is the value of the integral of {k}/x{sup(p)} from x = {a} to ∞?"
        wrong = [(DIV, f"The exponent is {p}, greater than 1, so the integral converges."), (m(F(k, p * a ** (p - 1))) if p > 1 else "0", f"Divide by the size of the new exponent, {p - 1}, not by {p}."),
                 (m(F(k, (p + 1) * a ** (p + 1))), f"Adding 1 to −{p} gives −{p - 1}, not −{p + 1}."), (m(-val), "The function is positive, so the value is positive.")]
        if a == 1 and p > 2:
            wrong.append((m(F(k)), f"That is the function at x = 1. The antiderivative divides by {p - 1}."))
        return text(rng, prompt, m(val), [wrong[0], *rng.sample(wrong[1:], len(wrong) - 1)], sub="improper_integrals", tags=["improper"],
                    why=f"An antiderivative of {coef(k, 'x' + sup(-p))} is {coef(-F(k, p - 1), 'x' + sup(1 - p)) if F(k, p - 1).denominator == 1 else f'−({m(F(k, p - 1))})x{sup(1 - p)}'}. It tends to 0 as x approaches ∞, and at x = {a} it is −{m(val)}, so the value is {m(val)}.")
    if d == "medium":
        if rng.random() < 0.5:
            k, j = rng.randint(2, 9), rng.choice([1, 1, 2, 3, 5])
            val = F(j, k)
            return text(rng, f"What is the value of the integral of {coef(j, ekx(-k))} from x = 0 to ∞?", m(val),
                        [(DIV, f"{ekx(-k)} tends to 0 so quickly that the area is finite."), *rng.sample([(m(j * k), f"The antiderivative divides by {k}. It does not multiply."),
                         (m(j), f"That is the value at x = 0. The antiderivative divides by {k}."), (m(-val), "The function is positive, so the value is positive.")], 3)],
                        sub="improper_integrals", tags=["improper"],
                        why=f"An antiderivative is −({m(val)}){ekx(-k)}. It tends to 0 as x approaches ∞, and at 0 it is −{m(val)}, so the value is {m(val)}." if val.denominator > 1 else f"An antiderivative is −{'' if val == 1 else m(val)}{ekx(-k)}. It tends to 0 as x approaches ∞, and at 0 it is −{m(val)}, so the value is {m(val)}.")
        a = rng.randint(1, 5)
        fn, anti, end, slope = rng.choice([("1/x", "ln x", 1, "−1"), ("1/√x", "2√x", 1, "−2"), (f"1/(x + {a})", f"ln(x + {a})", 1, "−1"), ("1/x^(1/3)", "(3/2)x^(2/3)", 1, "−3/2"), (f"1/(2x + {a})", f"(1/2) ln(2x + {a})", 1, "−1/2")])
        return text(rng, f"What is the value of the integral of {fn} from x = 1 to ∞?", DIV,
                    [("0", "The function tends to 0, but not quickly enough: the area keeps growing."), ("1", f"The antiderivative {anti} does not level off for large x. It grows without bound."),
                     ("2", f"The antiderivative {anti} does not approach a number as x approaches ∞.")],
                    sub="improper_integrals", tags=["improper"], why=f"An antiderivative is {anti}. It grows without bound as x approaches ∞, so the integral diverges.")
    q, name = rng.choice([(F(1, 2), "1/√x"), (F(1, 3), "1/x^(1/3)"), (F(2, 3), "1/x^(2/3)"), (F(3, 4), "1/x^(3/4)"), (F(1, 1), "1/x"), (F(2, 1), "1/x²"), (F(3, 2), "1/x^(3/2)"), (F(4, 3), "1/x^(4/3)")])
    k = rng.choice([1, 1, 2, 3])
    fn = name.replace("1", str(k), 1)
    prompt = f"What is the value of the integral of {fn} from x = 0 to x = 1?"
    if q < 1:
        val = k / (1 - q)
        return text(rng, prompt, m(val),
                    [(DIV, f"The function is unbounded near 0, but the exponent {m(q)} is less than 1, so the area is finite."), (m(k * (1 - q)), f"Divide by the new exponent, {m(1 - q)}. Do not multiply by it."), (m(k), f"That is the function at x = 1. The antiderivative divides by {m(1 - q)}.")],
                    sub="improper_integrals", tags=["improper"],
                    why=f"An antiderivative is {f'({m(val)})' if F(val).denominator > 1 else m(val)}x^({m(1 - q)}). At x = 0 it is 0, and at x = 1 it is {m(val)}.")
    naive = F(k, 1) / (1 - q) if q != 1 else None
    return text(rng, prompt, DIV,
                [(m(naive), "That puts in the two limits as if the function were defined at 0. The antiderivative has no finite value there.") if naive is not None else ("0", "ln 1 is 0, but ln x tends to −∞ as x approaches 0."),
                 (m(-naive) if naive is not None else m(k), "The antiderivative does not approach a finite value as x approaches 0." if naive is not None else "That is the function at x = 1, not the area."), ("0" if naive is not None else m(2 * k), "The function is positive, so the value cannot be 0." if naive is not None else f"That is the value for {k}/√x, whose exponent is less than 1.")],
                sub="improper_integrals", tags=["improper"],
                why=f"The exponent {m(q)} is not less than 1. The antiderivative is unbounded as x approaches 0 from the right, so the integral diverges.")


# --------------------------------------------------------------------------- #
# Unit 7 (BC): Euler's method and logistic growth
# --------------------------------------------------------------------------- #
_EULER = [("x + y", lambda x, y: x + y), ("2x − y", lambda x, y: 2 * x - y), ("y − x", lambda x, y: y - x), ("xy", lambda x, y: x * y), ("x − 2y", lambda x, y: x - 2 * y), ("3x + y", lambda x, y: 3 * x + y)]


@retrying
def bi_euler(rng, d):
    """Euler's method."""
    name, f = rng.choice(_EULER)
    x0, y0 = rng.randint(0, 3), rng.randint(-3, 5)
    h = pick(rng, d, [F(1, 2), F(1, 5), F(1, 10), F(1, 4)], [F(1, 2), F(1, 5), F(1, 10)], [F(1, 2), F(1, 4), F(1, 10), F(-1, 2)])
    n = 1 if d == "easy" else 2
    dec = lambda v: f"{float(v):.6f}".rstrip("0").rstrip(".").replace("-", "−") or "0"
    x, y, steps = F(x0), F(y0), []
    for _ in range(n):
        s = f(x, y)
        steps.append((x, y, s))
        x, y = x + h, y + h * s
    s0 = steps[0][2]
    if s0 == 0 or (n > 1 and steps[1][2] in (0, s0)):
        raise Degenerate
    one = y0 + h * s0
    size = f"size {dec(h)}" if h > 0 else f"size {dec(h)} (to the left)"
    if n == 1:
        wrong = [(y0 + s0, f"Multiply the slope by the step size, {dec(h)}."), (y0 - h * s0, "The change is added to the starting value."), (h * s0, f"That is the change in y. Add the starting value, {dec(y0)}."), (y0 + h, f"Multiply the step size by the slope, {dec(s0)}."),
                 (y0 + h * f(x, F(y0)), f"The slope is taken at the start of the step, at x = {x0}."), (s0, "That is the slope at the start, not the new value of y."), (x0 + h * s0, "The step starts from the value of y, not of x.")]
        why = f"The slope at ({x0}, {dec(y0)}) is {dec(s0)}. One step gives y ≈ {dec(y0)} + {dec(h)}·{'(' + dec(s0) + ')' if s0 < 0 else dec(s0)} = {dec(y)}."
    else:
        x1, y1, s1 = steps[1]
        wrong = [(y0 + 2 * h * s0, "The slope changes. Compute it again at the new point."), (one, "That is the value after one step. There are two."), (y1 + h * f(F(x0), y1), f"In the second step x is {dec(x1)}, not {x0}."), (y1 + h * f(x1, F(y0)), f"In the second step y is {dec(y1)}, not {dec(y0)}."),
                 (y0 + s0 + f(F(x0) + 1, y0 + s0), f"Multiply each slope by the step size, {dec(h)}."), (y1 + s1, f"In the second step the slope has to be multiplied by {dec(h)} too."), (y1 - h * s1, "The change is added in the second step too.")]
        b = lambda v: "(" + dec(v) + ")" if v < 0 else dec(v)
        why = f"At ({x0}, {dec(y0)}) the slope is {dec(s0)}, so y ≈ {dec(y0)} + {b(h)}·{b(s0)} = {dec(y1)} at x = {dec(x1)}. There the slope is {dec(s1)}, so y ≈ {dec(y1)} + {b(h)}·{b(s1)} = {dec(y)}."
    return num(rng, f"Let y = f(x) be the solution of dy/dx = {name} with f({x0}) = {m(y0)}. What is the "
                    f"approximation for f({dec(x)}) from Euler's method with {n} step{'s of equal' if n > 1 else ' of'} {size}?", y, wrong,
               sub="eulers_method", tags=["euler"], fmt=dec, why=why)


@retrying
def bi_logistic(rng, d):
    """Logistic growth."""
    L = rng.choice([200, 400, 500, 600, 800, 1000, 1200, 2000, 3000])
    k = rng.choice(["0.2", "0.5", "0.1", "0.4", "2", "3"])
    if d == "easy":
        above = rng.random() < 0.35
        p0 = rng.choice([L * 3 // 2, L * 5 // 4, 2 * L]) if above else rng.choice([L // 10, L // 5, L // 4, 3 * L // 4])
        return num(rng, f"A population P satisfies dP/dt = {k}P(1 − P/{L}) with P(0) = {p0}. What is the "
                        f"limit of P(t) as t approaches ∞?", L,
                   [(L // 2, "That is where the population grows fastest, not where it levels off."), (0, "Near P = 0 the rate dP/dt is positive, so the population moves away from 0."),
                    (p0, "That is the starting value. dP/dt is not 0 there."), (2 * L, f"The rate dP/dt is 0 at P = {L}. The population does not cross that value."), (F(L + p0, 2), f"The population does not stop halfway. It comes closer and closer to {L}.")],
                   sub="logistic", tags=["logistic"],
                   why=f"dP/dt = 0 at P = {L}, the carrying capacity. The population starts {'above' if above else 'below'} it and {'falls' if above else 'rises'} toward {L}.")
    if d == "medium":
        return num(rng, f"A population P satisfies dP/dt = {k}P(1 − P/{L}). At what population size is P "
                        f"growing fastest?", L // 2,
                   [(L, f"At P = {L} the rate dP/dt is 0."), (F(L, 4), f"dP/dt is a parabola in P with zeros at 0 and {L}. Its highest point is halfway between them."),
                    (0, "At P = 0 the rate dP/dt is 0."), (F(3 * L, 4), f"dP/dt is highest halfway between its zeros, 0 and {L}. After that the growth slows down."), (2 * L, f"Above {L} the rate dP/dt is negative.")],
                   sub="logistic", tags=["logistic"],
                   why=f"dP/dt is a parabola in P that opens down, with zeros at 0 and {L}. It is highest halfway between them, at P = {L // 2}.")
    b = rng.choice([2, 4, 5, 8])
    cap = rng.choice([4, 6, 8, 10, 12, 15, 20, 25])
    a, kind = b * cap, rng.choice(["capacity", "fastest"])
    head = f"A population P, in thousands, satisfies dP/dt = P({a} − {b}P)/100."
    if kind == "capacity":
        return num(rng, f"{head} What is the carrying capacity, in thousands?", cap,
                   [(F(cap, 2), "That is where the growth is fastest."), (a, f"Solve {a} − {b}P = 0 for P: divide by {b}."), (F(a * b, 100), f"The factor 1/100 does not move the zeros. Solve {a} − {b}P = 0."), (F(a, 100), f"The factor 1/100 does not move the zeros. Solve {a} − {b}P = 0."), (F(b, a), f"Divide {a} by {b}, not the reverse."), (a - b, f"That is the factor at P = 1. Solve {a} − {b}P = 0.")],
                   sub="logistic", tags=["logistic"],
                   why=f"Growth stops where {a} − {b}P = 0, so the carrying capacity is {a}/{b} = {cap}.")
    return num(rng, f"{head} What is P, in thousands, when the population is growing fastest?", F(cap, 2),
               [(cap, "That is the carrying capacity, where the growth has stopped."), (F(a, 2), f"The carrying capacity is {a}/{b} = {cap}, not {a}. Take half of it."), (F(cap, 4), "The growth is fastest at half of the carrying capacity."), (a, f"There the rate is negative. The carrying capacity is {a}/{b} = {cap}."), (F(a, 100), "The factor 1/100 does not move the point where the growth is fastest.")],
               sub="logistic", tags=["logistic"],
               why=f"The growth is fastest at half of the carrying capacity. Growth stops where {a} − {b}P = 0, at P = {cap}, so the answer is {cap}/2 = {m(F(cap, 2))}.")


# --------------------------------------------------------------------------- #
# Unit 9: parametric, polar and vector-valued functions
# --------------------------------------------------------------------------- #
@retrying
def pp_slope(rng, d):
    """Slope of a parametric curve; horizontal and vertical tangents."""
    t = rng.randint(1, 3)
    a, b = nz(rng, -4, 5), nz(rng, -5, 5)
    if d == "hard":
        c = rng.randint(1, 5)
        kind = rng.choice(["horizontal", "vertical"])
        a = rng.choice([v for v in range(-4, 5) if abs(v) != c and v])
        right = f"t = −{c} and t = {c}" if kind == "horizontal" else f"t = {m(a)}"
        other = f"t = {m(a)}" if kind == "horizontal" else f"t = −{c} and t = {c}"
        X, Y = joined("t²", term(-2 * a, "t")), f"t³ − {3 * c * c}t"
        dx, dy = joined("2t", m(-2 * a)), f"3t² − {3 * c * c}"
        wrong = [(other, f"There {'dx/dt is 0, so the tangent is vertical' if kind == 'horizontal' else 'dy/dt is 0, so the tangent is horizontal'}."), (f"t = {c} only", f"3t² = {3 * c * c} has two solutions."), ("t = 0", "There y is 0, not dy/dt.")] if kind == "horizontal" else \
                [(other, "There dy/dt is 0, so the tangent is horizontal."), (f"t = {m(2 * a)}", f"The derivative of t² is 2t: solve {dx} = 0."), ("t = 0", "There x is 0, not dx/dt.")]
        return text(rng, f"A curve is defined by x(t) = {X} and y(t) = {Y}. For which "
                         f"values of t does the curve have a {kind} tangent line?", right, wrong,
                    sub="parametric_derivatives", tags=["parametric"],
                    why=f"dx/dt = {dx} and dy/dt = {dy}. A {kind} tangent needs {'dy/dt = 0' if kind == 'horizontal' else 'dx/dt = 0'}, and the other derivative not 0: {right}.")
    dx = 2 * t + a
    if d == "easy":
        xs, ys, dy, Y1 = joined("t²", term(a, "t")), coef(b, "t"), b, m(b)
    else:
        xs, ys, dy, Y1 = joined("t²", term(a, "t")), joined("t³", term(b, "t")), 3 * t * t + b, joined("3t²", m(b))
    if dx == 0 or abs(dx) == 1 or dy == 0 or dx == dy:
        raise Degenerate
    val = F(dy, dx)
    X, Y = t * t + a * t, b * t if d == "easy" else t ** 3 + b * t
    return num(rng, f"A curve is defined by x(t) = {xs} and y(t) = {ys}. What is dy/dx at t = {t}?", val,
               [(F(dx, dy), "dy/dt goes on top and dx/dt below."), (dy, f"That is dy/dt. Divide it by dx/dt = {m(dx)}."),
                (dy * dx, "The two rates are divided, not multiplied."), (-val, "Check the signs of the two rates."), (F(Y, X) if X else dx, "That is y divided by x. Divide the derivatives." if X else "That is dx/dt."), (dy - dx, "The two rates are divided, not subtracted."), (dx, "That is dx/dt.")],
               sub="parametric_derivatives", tags=["parametric"],
               why=f"dy/dt = {Y1}{'' if d == 'easy' else f' = {m(dy)}'} and dx/dt = {joined('2t', m(a))} = {m(dx)} at t = {t}, so dy/dx = {ratio(dy, dx)}.")


_TRIPLES = [(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (6, 8, 10), (8, 15, 17)]


@retrying
def pp_speed(rng, d):
    """Velocity vectors, speed and distance traveled."""
    p, q, h = rng.choice(_TRIPLES)
    c, t = rng.randint(1, 3), rng.randint(1, 4)
    half = lambda v: (f"{v // 2}t²" if v % 2 == 0 else f"({v}/2)t²").replace("1t²", "t²") if v != 2 else "t²"
    x0, y0 = nz(rng, -5, 6), nz(rng, -5, 6)
    pos = f"({half(p * c)} {sg(x0)}, {half(q * c)} {sg(y0)})"
    vx, vy = p * c * t, q * c * t
    if d == "easy":
        P = lambda u, v: f"⟨{m(F(u))}, {m(F(v))}⟩"
        return text(rng, f"A particle has position {pos} at time t. What is its velocity vector at t = {t}?", P(vx, vy),
                    [(P(F(vx * t, 2) + x0, F(vy * t, 2) + y0), f"That is the position at t = {t}."), *rng.sample([(P(p * c, q * c), "That is the acceleration."), (P(vy, vx), "The two components have changed places."),
                     (P(vx + x0, vy + y0), "The constants in the position have the derivative 0."), (P(F(vx, 2), F(vy, 2)), "The derivative of t² is 2t.")], 4)],
                    sub="vector_motion", tags=["vectors"],
                    why=f"Differentiate each component: v(t) = ⟨{p * c}t, {q * c}t⟩, which is {P(vx, vy)} at t = {t}.")
    if d == "medium":
        val = h * c * t
        return num(rng, f"A particle has position {pos} at time t. What is its speed at t = {t}?", val,
                   [(vx + vy, f"Speed is the length of the velocity vector, √({vx}² + {vy}²), not the sum of its components."), (h * c, f"That is the size of the acceleration.") if t > 1 else (F(val, 2), "The derivative of t² is 2t."),
                    (vx, "That is only the x-component of the velocity."), (vy, "That is only the y-component of the velocity."), (vx * vx + vy * vy, "Take the square root of the sum of the squares."), (F(val, 2), "The derivative of t² is 2t.")],
                   sub="vector_motion", tags=["vectors", "speed"],
                   why=f"The velocity is ⟨{vx}, {vy}⟩, so the speed is √({vx}² + {vy}²) = √{vx * vx + vy * vy} = {val}.")
    val = F(h * c * t * t, 2)
    return num(rng, f"A particle has velocity vector ⟨{p * c}t, {q * c}t⟩ for t ≥ 0. What is the total distance "
                    f"it travels from t = 0 to t = {t}?", val,
               [(h * c * t, f"That is the speed at t = {t}. Integrate the speed."), (F((p + q) * c * t * t, 2), "The two components do not simply add. The speed is the length of the vector."),
                (h * c * t * t, "The antiderivative of t is t²/2."), (F(p * c * t * t, 2), "That is only the horizontal part of the path."), (h * c, "That is the size of the acceleration."), (F(q * c * t * t, 2), "That is only the vertical part of the path.")],
               sub="vector_motion", tags=["vectors", "distance"],
               why=f"The speed is √(({p * c}t)² + ({q * c}t)²) = {h * c}t. Its integral from 0 to {t} is {h * c}·{t * t}/2 = {m(val)}.")


@retrying
def pp_polar_area(rng, d):
    """Areas enclosed by polar curves."""
    a = rng.randint(2, 9)
    if d == "easy":
        th = rng.choice([F(1, 2), F(1, 3), F(1, 4), F(1, 6), F(2, 3), F(3, 4), F(1, 1)])
        v = F(a * a, 2) * th
        return text(rng, f"What is the area of the region bounded by the polar curve r = {a} between θ = 0 and "
                         f"θ = {pi(th)}?", pi(v),
                    rng.sample([(pi(a * a * th), "The area is one half of the integral of r²: the 1/2 is missing."), (pi(a * th), "That is the length of the arc."),
                     (pi(F(a, 2) * th), "The formula uses r², not r."), (pi(a * a), "That is the area of the whole circle.")], 4),
                    sub="polar_area", tags=["polar"],
                    why=f"The area is one half of the integral of r²: (1/2)·{a * a}·{pi(th)} = {pi(v)}.")
    if d == "medium":
        fn = rng.choice(["cos", "sin"])
        k = rng.randint(1, 9)
        v = F(k * k, 4)
        lo, hi = ("−π/2", "π/2") if fn == "cos" else ("0", "π")
        return text(rng, f"What is the area enclosed by the polar curve r = {k} {fn} θ?".replace(" 1 ", " "), pi(v),
                    rng.sample([(pi(k * k), f"{k} is the diameter of the circle, not its radius."), (pi(2 * v), f"The circle is traced once for θ from {lo} to {hi}. From 0 to 2π it is traced twice."), (pi(F(k * k, 8)), "That is half of the circle."), (pi(k), "That is the circumference of the circle.")] if k != 1 else
                               [(pi(1), "1 is the diameter of the circle, not its radius."), (pi(2 * v), f"The circle is traced once for θ from {lo} to {hi}. From 0 to 2π it is traced twice."), (pi(F(1, 8)), "That is half of the circle.")], 3),
                    sub="polar_area", tags=["polar"],
                    why=f"r = {k} {fn} θ is a circle of diameter {k}, so its area is π({m(F(k, 2))})² = {pi(v)}.".replace("r = 1 ", "r = "))
    kind = rng.choice(["petal", "cardioid", "petal3"])
    if kind == "petal":
        v = F(a * a, 8)
        return text(rng, f"What is the area of one petal of the polar curve r = {named(a, 'sin(2θ)')}?", pi(v),
                    rng.sample([(pi(F(a * a, 4)), "The area is one half of the integral of r²: the 1/2 is missing."), (pi(F(a * a, 2)), "That is the area of all four petals."),
                     (pi(F(a * a, 16)), "That is half of a petal: a petal runs from θ = 0 to θ = π/2."), (pi(a * a), "That is the circle around the whole curve.")], 4),
                    sub="polar_area", tags=["polar"],
                    why=f"A petal runs from θ = 0 to θ = π/2. The integral of sin²(2θ) there is π/4, so the area is (1/2)·{a * a}·π/4 = {pi(v)}.")
    if kind == "petal3":
        v = F(a * a, 12)
        return text(rng, f"What is the area of one petal of the polar curve r = {named(a, 'cos(3θ)')}?", pi(v),
                    rng.sample([(pi(F(a * a, 6)), "The area is one half of the integral of r²: the 1/2 is missing."), (pi(F(a * a, 4)), "That is the area of all three petals."),
                     (pi(F(a * a, 24)), "That is half of a petal: a petal runs from θ = −π/6 to θ = π/6."), (pi(a * a), "That is the circle around the whole curve.")], 4),
                    sub="polar_area", tags=["polar"],
                    why=f"A petal runs from θ = −π/6 to θ = π/6. The integral of cos²(3θ) there is π/6, so the area is (1/2)·{a * a}·π/6 = {pi(v)}.")
    fn = rng.choice(["cos", "sin"])
    v = F(3 * a * a, 2)
    return text(rng, f"What is the area enclosed by the polar curve r = {coef(a, f'(1 + {fn} θ)')}?", pi(v),
                rng.sample([(pi(a * a), f"(1 + {fn} θ)² has a third term, {fn}² θ, whose integral is π."), (pi(3 * a * a), "The area is one half of the integral of r²: the 1/2 is missing."),
                 (pi(F(a * a, 2)), f"The term 1 in (1 + {fn} θ)² has the integral 2π."), (pi(F(3 * a * a, 4)), "That is for half of the curve. It is traced once for θ from 0 to 2π.")], 4),
                sub="polar_area", tags=["polar"],
                why=f"r² = {a * a}(1 + 2 {fn} θ + {fn}² θ). From 0 to 2π the three terms have the integrals 2π, 0 and π. The area is (1/2)·{a * a}·3π = {pi(v)}.")


@retrying
def pp_convert(rng, d):
    """Polar and rectangular forms."""
    r = rng.randint(1, 5) * 2
    P = lambda x, y: f"({x}, {y})"
    if d == "easy":
        th, x, y = rng.choice([("0", 1, 0), ("π/2", 0, 1), ("π", -1, 0), ("3π/2", 0, -1)])
        r = rng.randint(2, 12)
        right = P(m(r * x), m(r * y))
        return text(rng, f"What are the rectangular coordinates of the point with polar coordinates "
                         f"(r, θ) = ({r}, {th})?", right,
                    [(P(m(r * y), m(r * x)), "x uses the cosine of θ and y uses the sine. They have changed places."), (P(m(-r * x) if x else "0", m(-r * y) if y else "0"), f"At θ = {th} the point lies on the {'right' if x > 0 else 'left' if x < 0 else 'upper' if y > 0 else 'lower'} part of the {'x' if x else 'y'}-axis."), (P(r, th), "Those are the polar coordinates. Convert them.")],
                    sub="polar_coordinates", tags=["polar"], why=f"x = {r} cos({th}) = {m(r * x)} and y = {r} sin({th}) = {m(r * y)}.")
    if d == "medium":
        h = r // 2
        s2, s3 = coef(h, "√2"), coef(h, "√3")
        n = lambda v: f"−{v}"
        th, x, y, why = rng.choice([
            ("π/6", s3, h, "cos(π/6) = √3/2 and sin(π/6) = 1/2"), ("π/3", h, s3, "cos(π/3) = 1/2 and sin(π/3) = √3/2"), ("π/4", s2, s2, "cos(π/4) = √2/2 and sin(π/4) = √2/2"),
            ("2π/3", n(h), s3, "cos(2π/3) = −1/2 and sin(2π/3) = √3/2"), ("5π/6", n(s3), h, "cos(5π/6) = −√3/2 and sin(5π/6) = 1/2"), ("3π/4", n(s2), s2, "cos(3π/4) = −√2/2 and sin(3π/4) = √2/2"), ("7π/6", n(s3), n(h), "cos(7π/6) = −√3/2 and sin(7π/6) = −1/2")])
        flip = lambda v: str(v)[1:] if str(v).startswith("−") else n(v)
        neg = str(x).startswith("−")
        quad = {"π/6": "first", "π/3": "first", "π/4": "first", "2π/3": "second", "5π/6": "second", "3π/4": "second", "7π/6": "third"}[th]
        wrong = [(P(y, x), "x uses the cosine of θ and y uses the sine. They have changed places."), (P(flip(x), y), f"θ = {th} is in the {quad} quadrant, so x is {'negative' if neg else 'positive'}."), (P(flip(x), flip(y)), f"θ = {th} is in the {quad} quadrant. Check both signs."),
                 (P(x, flip(y)), f"θ = {th} is in the {quad} quadrant, so y is {'negative' if str(y).startswith('−') else 'positive'}."), (P(r, r), f"The point is at a distance of {r} from the origin. This one is farther away.")]
        return text(rng, f"What are the rectangular coordinates of the point with polar coordinates "
                         f"(r, θ) = ({r}, {th})?", P(x, y), [w for w in rng.sample(wrong, len(wrong)) if w[0] != P(x, y)],
                    sub="polar_coordinates", tags=["polar"], why=f"{why}. Multiply each by r = {r}.")
    a = rng.randint(2, 9)
    R = {"c": f"r = {a}", "sq": f"r = {a * a}", "sin": f"r = {2 * a} sin θ", "cos": f"r = {2 * a} cos θ", "sec": f"r = {a} sec θ", "csc": f"r = {a} csc θ", "asin": f"r = {a} sin θ", "acos": f"r = {a} cos θ"}
    eq, right, why, wrong = rng.choice([
        (f"x² + y² = {a * a}", "c", f"x² + y² is r², so r² = {a * a} and r = {a}", [("sq", f"x² + y² is r², not r."), ("cos", f"That is the circle x² + y² = {2 * a}x."), ("sec", f"That is the vertical line x = {a}.")]),
        (f"x² + y² = {2 * a}y", "sin", f"r² = {2 * a}r sin θ, and dividing by r gives r = {2 * a} sin θ", [("cos", "y is r sin θ, not r cos θ."), ("c", f"That is the circle x² + y² = {a * a}, centered at the origin."), ("csc", f"That is the horizontal line y = {a}.")]),
        (f"x² + y² = {2 * a}x", "cos", f"r² = {2 * a}r cos θ, and dividing by r gives r = {2 * a} cos θ", [("sin", "x is r cos θ, not r sin θ."), ("c", f"That is the circle x² + y² = {a * a}, centered at the origin."), ("sec", f"That is the vertical line x = {a}.")]),
        (f"x = {a}", "sec", f"r cos θ = {a}, so r = {a}/cos θ = {a} sec θ", [("acos", f"From r cos θ = {a}, divide by cos θ. Do not multiply."), ("csc", f"That is y = {a}, because y is r sin θ."), ("c", f"That is a circle of radius {a}.")]),
        (f"y = {a}", "csc", f"r sin θ = {a}, so r = {a}/sin θ = {a} csc θ", [("asin", f"From r sin θ = {a}, divide by sin θ. Do not multiply."), ("sec", f"That is x = {a}, because x is r cos θ."), ("c", f"That is a circle of radius {a}.")])])
    return text(rng, f"Which polar equation is equivalent to the rectangular equation {eq}?", R[right], [(R[w], n) for w, n in wrong],
                sub="polar_coordinates", tags=["polar"], why=f"{why}.")


@retrying
def pp_position(rng, d):
    """Position from a velocity (or acceleration) vector."""
    a, b = nz(rng, -3, 4) * 2, nz(rng, -5, 6)
    x0, y0 = nz(rng, -4, 6), nz(rng, -4, 6)
    T = rng.randint(2, 4)
    if d == "easy":
        val = x0 + a * T
        return num(rng, f"A particle moves in the plane with constant velocity ⟨{m(a)}, {m(b)}⟩ and is at "
                        f"({m(x0)}, {m(y0)}) when t = 0. What is the x-coordinate of its position at t = {T}?", val,
                   [(y0 + b * T, "That is the y-coordinate."), (a * T, f"That is the change in x. Add the starting value, {m(x0)}."), (x0 + a, f"That is the position after 1 unit of time. Multiply the velocity by {T}."), (x0 - a * T, "The change in x is added to the starting value."), (x0 * T + a, f"The velocity is multiplied by the time, not the starting value."), (a, "That is the velocity in the x-direction.")],
                   sub="vector_motion", tags=["vectors", "position"], why=f"x({T}) = {m(x0)} + {bracket(a)}·{T} = {m(val)}.")
    if d == "medium":
        ch = a // 2 * T * T + b * T
        val = y0 + ch
        c = nz(rng, -5, 6)
        return num(rng, f"A particle moves in the plane with velocity ⟨{m(c)}, {coef(a, 't')} {sg(b)}⟩ and is at "
                        f"({m(x0)}, {m(y0)}) when t = 0. What is the y-coordinate of its position at t = {T}?", val,
                   [(y0 + a * T + b, "That adds the velocity at the end. Integrate the velocity instead."), (ch, f"That is the change in y. Add the starting value, {m(y0)}."),
                    (x0 + c * T, "That is the x-coordinate."), (y0 + a * T * T + b * T, f"The antiderivative of {coef(a, 't')} is {coef(a // 2, 't²')}."), (y0 - ch, "The change in y is added to the starting value."), (x0 + ch, f"The starting value of y is {m(y0)}. {m(x0)} is that of x."), (y0 + a // 2 * T * T, f"The constant {m(b)} has to be integrated too.")],
                   sub="vector_motion", tags=["vectors", "position"],
                   why=f"The change in y is the integral of {coef(a, 't')} {sg(b)} from 0 to {T}, which is {m(ch)}. So y({T}) = {m(y0)} + {bracket(ch)} = {m(val)}.")
    v0, w0 = nz(rng, -4, 5), nz(rng, -4, 5)
    ax = rng.choice([v for v in range(-3, 5) if v]) * 6
    # x″ = ax·t; x′(0) = v0; x(0) = x0
    val = ax // 6 * T ** 3 + v0 * T + x0
    vT = ax // 2 * T * T + v0
    return num(rng, f"A particle moves in the plane with acceleration ⟨{coef(ax, 't')}, {m(b)}⟩. At t = 0 its velocity is ⟨{m(v0)}, {m(w0)}⟩ and its position is ({m(x0)}, {m(y0)}). What is the x-coordinate of its position at t = {T}?", val,
               [(vT, f"That is the x-component of the velocity at t = {T}. Integrate once more."), (val - x0, f"That is the change in x. Add the starting value, {m(x0)}."), (val - v0 * T, f"The starting velocity {m(v0)} adds {m(v0 * T)} to x."), (val - v0 * T + v0, f"The starting velocity {m(v0)} acts for {T} units of time."), (F(b * T * T, 2) + w0 * T + y0, "That is the y-coordinate."), (x0 + vT, "That adds the velocity at the end. Integrate the velocity instead.")],
               sub="vector_motion", tags=["vectors", "velocity"],
               why=f"x′(t) = {joined(coef(ax // 2, 't²'), m(v0))}, and x(t) = {joined(coef(ax // 6, 't³'), coef(v0, 't'), m(x0))}. So x({T}) = {m(val)}.")


@retrying
def pp_setup(rng, d):
    """Set up arc-length and polar-area integrals."""
    p, q = rng.randint(2, 5), rng.randint(2, 5)
    lim = rng.randint(1, 4)
    xp = lambda v, e: f"{v}{sup(e) if e > 1 else ''}"
    if d == "easy":
        dx = f"{p}{xp('t', p - 1)}"
        J = lambda f: f"∫ {f} dt from 0 to {lim}"
        return text(rng, f"Which integral gives the length of the curve x(t) = t{sup(p)}, y(t) = {q}t for "
                         f"0 ≤ t ≤ {lim}?", J(f"√(({dx})² + {q * q})"),
                    [(J(f"√(t{sup(2 * p)} + {q * q}t²)"), "That uses x and y themselves. The formula uses their derivatives."), *rng.sample([
                     (J(f"({dx} + {q})"), "The length of the velocity vector is the root of the sum of the squares."),
                     (J(f"√(1 + ({dx})²)"), f"Under the root goes (dy/dt)² = {q * q}, not 1."),
                     (J(f"[({dx})² + {q * q}]"), "The square root is missing.")], 3)],
                    sub="arc_length", tags=["arc-length", "parametric"],
                    why=f"The length is the integral of √((dx/dt)² + (dy/dt)²). Here dx/dt = {dx} and dy/dt = {q}.")
    if d == "medium":
        J = lambda f: f"∫ {f} dx from 0 to {lim}"
        sq = f"{p * p}x{sup(2 * p - 2)}"
        return text(rng, f"Which integral gives the length of the graph of y = x{sup(p)} from x = 0 to x = {lim}?", J(f"√(1 + {sq})"),
                    rng.sample([(J(f"√(1 + x{sup(2 * p)})"), "That uses y itself. The formula uses the derivative of y."),
                     (J(f"√(1 + {p}{xp('x', p - 1)})"), "The derivative is squared under the root."),
                     (J(f"(1 + {sq})"), "The square root is missing."),
                     (J(f"√({sq})"), "The 1 under the root is missing.")], 4),
                    sub="arc_length", tags=["arc-length"],
                    why=f"The length is the integral of √(1 + (y′)²). Here y′ = {p}{xp('x', p - 1)}, so (y′)² = {sq}.")
    fn, sign = rng.choice(["cos", "sin"]), rng.choice(["+", "−"])
    b = rng.randint(1, 6)
    a = b + rng.randint(1, 3)
    r = f"({a} {sign} {named(b, fn + ' θ')})"
    J = lambda f, hi="2π": f"{f} dθ from 0 to {hi}"
    return text(rng, f"Which integral gives the area of the region inside the polar curve r = {r[1:-1]}?", J(f"(1/2)∫ {r}²"),
                rng.sample([(J(f"∫ {r}²"), "The factor 1/2 of the polar area formula is missing."), (J(f"(1/2)∫ {r}"), "The formula uses r², not r."),
                 (J(f"(1/2)∫ {r}²", "π"), "The curve is traced once for θ from 0 to 2π. This covers only part of it."), (J(f"π∫ {r}²"), "The factor π belongs to volumes of revolution. For a polar area it is 1/2.")], 4),
                sub="polar_area", tags=["polar", "setup"],
                why="The area is one half of the integral of r², taken once around the curve. Here that is for θ from 0 to 2π.")


# --------------------------------------------------------------------------- #
# Unit 10: infinite series
# --------------------------------------------------------------------------- #
@retrying
def se_geometric(rng, d):
    """Geometric series."""
    r = rng.choice([F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(-1, 2), F(-1, 3), F(2, 5), F(-2, 3), F(1, 5), F(-1, 4), F(3, 5)])
    a = rng.randint(1, 9)
    neg = " (r is negative, so 1 − r is greater than 1)" if r < 0 else ""
    if d == "easy":
        val = a / (1 - r)
        return num(rng, f"What is the sum of the infinite geometric series with first term {a} and common ratio "
                        f"{m(r)}?", val,
                   [(a / (1 + r), f"The formula is a/(1 − r), with a minus sign{neg}."), (a * r / (1 - r), f"The first term is {a}. This starts with the second term."),
                    (a / r, "Divide by 1 − r, not by r."), (a * (1 - r), "Divide by 1 − r. Do not multiply by it."), (a + a * r, "That is the sum of the first two terms only."), (a * r, "That is the second term, not the sum.")],
                   sub="geometric_series", tags=["series", "geometric"], why=f"The sum is a/(1 − r) = {a}/({m(1 - r)}) = {m(val)}.")
    if d == "medium":
        val = a * r / (1 - r)
        return num(rng, f"What is the sum of the series ∑ {coef(a, f'({m(r)})ⁿ')}, taken from n = 1 to ∞?", val,
                   [(a / (1 - r), f"The series starts at n = 1, so its first term is {m(a * r)}, not {a}."), (a * r / (1 + r), f"The formula has 1 − r in the denominator{neg}."),
                    (a * r, "That is only the first term."), (a * r * r / (1 - r), "That starts at n = 2."), (r / (1 - r), f"The factor {a} is missing.") if a > 1 else (1 / (1 - r) - r, "The first term is r, and the ratio is r."), (a * r * (1 - r), "Divide by 1 − r. Do not multiply by it.")],
                   sub="geometric_series", tags=["series", "geometric"],
                   why=f"The first term is {m(a * r)} and the ratio is {m(r)}. The sum is {f'({m(a * r)})' if F(a * r).denominator > 1 else m(a * r)}/({m(1 - r)}) = {m(val)}.")
    k, S = rng.randint(2, 9), rng.randint(2, 6)
    if rng.random() < 0.5:
        val = F(k * (S - 1), S)
        return num(rng, f"For what value of x does the series 1 + (x/{k}) + (x/{k})² + (x/{k})³ + … have the sum {S}?",
                   val, [(F(k, S), f"That is {k} times 1/{S}. From 1 − x/{k} = 1/{S}, solve for x."), (k * (S - 1), f"The ratio x/{k} is 1 − 1/{S}, not {S} − 1. For this x the series diverges."),
                         (F(k * (S + 1), S), f"The ratio x/{k} is 1 − 1/{S}, not 1 + 1/{S}. For this x the series diverges."), (F(S - 1, S), f"That is the ratio x/{k}. Multiply it by {k}."), (F(k * S, S + 1), f"That gives the sum {S + 1}."), (-val, "Check the sign: the sum is greater than 1, so the ratio is positive.")],
                   sub="geometric_series", tags=["series", "geometric"],
                   why=f"The sum is 1/(1 − x/{k}) = {S}, so 1 − x/{k} = 1/{S}, and x/{k} = {m(F(S - 1, S))}. That gives x = {m(val)}.")
    # find the first term from the sum and the ratio starting later
    a = rng.randint(2, 9)
    r = rng.choice([F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(-1, 2), F(-1, 3), F(3, 4)])
    # sum of the terms from the third on
    val = a * r * r / (1 - r)
    return num(rng, f"What is the value of the sum {m(a * r * r)} + {m(a * r ** 3)} + {m(a * r ** 4)} + …, where each term is {m(r)} times the one before it?".replace("+ −", "− "), val,
               [(a * r * r / (1 + r), f"The formula is a/(1 − r), with a minus sign{neg}."), (a * r * r * r / (1 - r), "The first term counts too."), (a * r / (1 - r), "That starts one term too early."), (a * r * r + a * r ** 3 + a * r ** 4, "That is the sum of the three terms shown. The series goes on."), (a * r * r * (1 - r), "Divide by 1 − r. Do not multiply by it."), (a / (1 - r), f"The first term is {m(a * r * r)}.")],
               sub="geometric_series", tags=["series", "geometric"],
               why=f"The first term is {m(a * r * r)} and the ratio is {m(r)}. The sum is {f'({m(a * r * r)})' if F(a * r * r).denominator > 1 else m(a * r * r)}/({m(1 - r)}) = {m(val)}.")


# series, why it converges or diverges
_CONV = [("∑ 1/n²", "it is a p-series with p = 2, greater than 1"), ("∑ 1/n³", "it is a p-series with p = 3, greater than 1"),
         ("∑ (−1)ⁿ/n", "it alternates and its terms shrink to 0"), ("∑ (1/2)ⁿ", "it is geometric with ratio 1/2"),
         ("∑ 1/n!", "the ratio test gives the limit 0"), ("∑ (2/3)ⁿ", "it is geometric with ratio 2/3"),
         ("∑ 1/(n√n)", "it is a p-series with p = 3/2, greater than 1"), ("∑ (−1)ⁿ/√n", "it alternates and its terms shrink to 0"),
         ("∑ n/2ⁿ", "the ratio test gives the limit 1/2"), ("∑ 1/(n² + 1)", "its terms are smaller than those of 1/n²"), ("∑ 3ⁿ/n!", "the ratio test gives the limit 0"), ("∑ (−3/4)ⁿ", "it is geometric with ratio −3/4")]
_DIVG = [("∑ 1/n", "it is the harmonic series, p = 1"), ("∑ 1/√n", "it is a p-series with p = 1/2, not greater than 1"),
         ("∑ n/(n + 1)", "its terms tend to 1, not 0"), ("∑ (3/2)ⁿ", "it is geometric with ratio 3/2"),
         ("∑ 1/(2n + 1)", "it behaves like half of the harmonic series"), ("∑ (−1)ⁿ", "its terms do not tend to 0"),
         ("∑ n!/2ⁿ", "its terms grow without bound"), ("∑ ln n", "its terms do not tend to 0"),
         ("∑ 2ⁿ/n²", "the ratio test gives the limit 2"), ("∑ 1/n^(9/10)", "it is a p-series with p = 9/10, not greater than 1"), ("∑ (−1)ⁿ·n/(n + 5)", "its terms do not tend to 0"), ("∑ 5/n", "it is 5 times the harmonic series")]
_COND = [("∑ (−1)ⁿ/n", "the harmonic series"), ("∑ (−1)ⁿ/√n", "a p-series with p = 1/2"), ("∑ (−1)ⁿ/ln(n + 1)", "one with greater terms than 1/(n + 1)"), ("∑ (−1)ⁿ/n^(2/3)", "a p-series with p = 2/3"), ("∑ (−1)ⁿ/(3n + 1)", "one that behaves like a third of the harmonic series")]
_ABS = [("∑ (−1)ⁿ/n²", "a p-series with p = 2"), ("∑ (−1)ⁿ/n!", "∑ 1/n!, for which the ratio test gives the limit 0"), ("∑ (−1/2)ⁿ", "a geometric series with ratio 1/2"), ("∑ (−1)ⁿ/n³", "a p-series with p = 3"), ("∑ (−1)ⁿ/n^(3/2)", "a p-series with p = 3/2")]


def se_tests(rng, d):
    """Convergence tests."""
    stem = "Each series is summed from n = 1 to ∞. "
    if d == "hard":
        if rng.random() < 0.6:
            s, why = rng.choice(_COND)
            wrong = [(o, f"It converges absolutely: the series of absolute values is {w}.") for o, w in rng.sample(_ABS, 2)] + [rng.choice([("∑ (−1)ⁿ", "It diverges, because its terms do not tend to 0."), ("∑ (−1)ⁿ·n/(n + 1)", "It diverges, because its terms do not tend to 0."), ("∑ 1/n", "It diverges. Conditional convergence needs a series that converges.")])]
            return text(rng, stem + "Which series converges conditionally?", s, wrong, sub="convergence_tests", tags=["series", "convergence"],
                        why=f"It alternates and its terms shrink to 0, so it converges. The series of absolute values is {why}, which diverges.")
        s, why = rng.choice([v for v in _ABS])
        wrong = [(o, f"It converges, but only conditionally: the series of absolute values is {w}, which diverges.") for o, w in rng.sample(_COND, 2)] + [rng.choice([("∑ (−1)ⁿ", "It diverges, because its terms do not tend to 0."), ("∑ (−1)ⁿ·n/(n + 1)", "It diverges, because its terms do not tend to 0."), ("∑ (−4/3)ⁿ", "It diverges, because it is geometric with ratio −4/3.")])]
        return text(rng, stem + "Which series converges absolutely?", s, wrong, sub="convergence_tests", tags=["series", "convergence"],
                    why=f"The series of absolute values is {why}, and it converges.")
    want = "converges" if d == "easy" or rng.random() < 0.5 else "diverges"
    good, bad = (_CONV, _DIVG) if want == "converges" else (_DIVG, _CONV)
    s, why = rng.choice(good)
    return text(rng, stem + f"Which series {want}?", s,
                [(o, f"It {'diverges' if want == 'converges' else 'converges'}: {w}.") for o, w in rng.sample(bad, 3)],
                sub="convergence_tests", tags=["series", "convergence"], why=f"{s} {want}: {why}.")


@retrying
def se_taylor(rng, d):
    """Taylor and Maclaurin coefficients."""
    n = rng.choice([2, 3, 4])
    f_ = math.factorial(n)
    k = rng.randint(2, 5)
    if d == "easy":
        ds = [nz(rng, -6, 9) for _ in range(5)]
        val = F(ds[n], f_)
        names = ["f(0)", "f′(0)", "f″(0)", "f‴(0)", "f⁽⁴⁾(0)"]
        stim = table("Derivatives of f at x = 0", names, [[m(v) for v in ds]])
        return num(rng, f"Using the table, what is the coefficient of x{sup(n)} in the Maclaurin series for f?",
                   val, [(ds[n], f"Divide the derivative by {n}! = {f_}."), (F(ds[n], n), f"Divide by {n}! = {f_}, not by {n}.") if n > 2 else (2 * ds[n], "Divide by 2!, do not multiply."),
                         (F(ds[n - 1], math.factorial(n - 1)), f"That is the coefficient of x{sup(n - 1) if n > 2 else ''}."), (-val, "Check the sign of the derivative."), (F(ds[n - 1], f_), f"The term in x{sup(n)} uses {names[n]}, not {names[n - 1]}."), (ds[n] * f_, f"Divide by {n}! = {f_}. Do not multiply."), (F(ds[n], math.factorial(n + 1)), f"Divide by {n}! = {f_}, not by {n + 1}!.")],
                   sub="taylor_series", tags=["taylor"], stim=stim,
                   why=f"The coefficient of x{sup(n)} is {names[n]}/{n}! = {ratio(ds[n], f_)}.")
    if d == "medium":
        s = rng.choice([1, 1, -1])
        val = F((s * k) ** n, f_)
        return num(rng, f"What is the coefficient of x{sup(n)} in the Maclaurin series for {ekx(s * k)}?", val,
                   [(F(s ** n, f_), f"With u = {coef(s * k, 'x')}, the {k} is raised to the power {n} as well."), (F(s * k, f_), f"The whole of {coef(s * k, 'x')} is raised to the power {n}: {bracket(s * k)}{sup(n)} = {m((s * k) ** n)}."),
                    ((s * k) ** n, f"Divide by {n}! = {f_}."), (F((s * k) ** n, n), f"Divide by {n}! = {f_}, not by {n}.") if n > 2 else (F(k ** 3, 6), "That is the size of the coefficient of x³."), (-val, f"{bracket(s * k)}{sup(n)} is {'positive' if val > 0 else 'negative'}."), (F(k * n, f_), f"{k}{sup(n)} is {k ** n}, not {k}·{n}.")],
                   sub="taylor_series", tags=["taylor"],
                   why=f"In the series for eᵘ the term is u{sup(n)}/{n}!. With u = {coef(s * k, 'x')} the coefficient is {bracket(s * k)}{sup(n)}/{n}! = {ratio((s * k) ** n, f_)}.")
    fn, n, sign = rng.choice([("sin", 3, -1), ("cos", 2, -1), ("sin", 5, 1), ("cos", 4, 1), ("cos", 6, -1)])
    if k ** n > 4000:
        raise Degenerate
    f_ = math.factorial(n)
    val = F(sign * k ** n, f_)
    return num(rng, f"What is the coefficient of x{sup(n)} in the Maclaurin series for {fn}({k}x)?", val,
               [(-val, f"The signs alternate. The term with u{sup(n)} is {'negative' if sign < 0 else 'positive'}."), (F(sign, f_), f"With u = {k}x, the {k} is raised to the power {n} as well."),
                (F(sign * k, f_), f"The whole of {k}x is raised to the power {n}: {k}{sup(n)} = {k ** n}."), (sign * k ** n, f"Divide by {n}! = {f_}."), (F(sign * k ** n, n), f"Divide by {n}! = {f_}, not by {n}."), (0, f"The series for {fn} has the {'odd' if fn == 'sin' else 'even'} powers, and {n} is one of them.")],
               sub="taylor_series", tags=["taylor", "trig"],
               why=f"In the series for {fn} u, the term with u{sup(n)} is {'−' if sign < 0 else ''}u{sup(n)}/{n}!. With "
                   f"u = {k}x the coefficient is {ratio(sign * k ** n, f_)}.")


@retrying
def se_radius(rng, d):
    """Radius and interval of convergence."""
    b, c = rng.randint(2, 7), nz(rng, -6, 6)
    X = fact(c)
    if d == "easy":
        return num(rng, f"What is the radius of convergence of the power series ∑ {X}ⁿ/{b}ⁿ?", b,
                   [(F(1, b), f"The ratio is {X}/{b}. It is less than 1 in size when |x {sg(-c)}| < {b}."), (c, "That is the center of the interval of convergence, not the radius.") if c > 0 else (abs(c), f"The center is x = {m(c)}. The radius is a different number."),
                    (2 * b, "That is the length of the whole interval. The radius is half of it."), (b * b, f"The ratio of one term to the one before it is {X}/{b}, with one factor of {b}."), (b + abs(c), "The radius does not depend on the center."), (1, f"The ratio is {X}/{b}, not {X}.")],
                   sub="power_series", tags=["series", "radius"],
                   why=f"The series is geometric with ratio {X}/{b}. It converges when |x {sg(-c)}| < {b}, so the radius is {b}.")
    if d == "medium":
        k = rng.randint(2, 5)
        kind = rng.choice(["inf", "zero", "times", "over", "n", "both"])
        if kind == "inf":
            s, right, why, wrong = rng.choice(["∑ xⁿ/n!", f"∑ {b}ⁿxⁿ/n!"]), "∞", "The ratio of the sizes of neighboring terms tends to 0 for every x, because of the factorial below.", [("0", "The factorial is in the denominator. It makes the terms small."), ("1", "The factorial makes the ratio tend to 0 for every x, not only for |x| < 1."), (str(b), "No value of x makes the ratio reach 1.")]
        elif kind == "zero":
            s, right, why, wrong = rng.choice(["∑ n!·xⁿ", f"∑ n!·xⁿ/{b}ⁿ"]), "0", "The ratio of the sizes of neighboring terms grows without bound unless x = 0, because of the factorial.", [("∞", "The factorial is in the numerator. It makes the terms large."), ("1", "Even for small x the factor n! makes the terms grow."), (str(b), "The factor n! grows faster than any power, so the series converges only at x = 0.")]
        elif kind == "times":
            s, right, why, wrong = f"∑ {b}ⁿxⁿ", f"1/{b}", f"The ratio is {b}x. Its size is less than 1 when |x| < 1/{b}.", [(str(b), f"The ratio is {b}x, so |x| has to be less than 1/{b}."), ("1", f"The factor {b}ⁿ makes the interval smaller."), ("∞", "A geometric series does not converge for every x.")]
        elif kind == "over":
            s, right, why, wrong = f"∑ xⁿ/{b}ⁿ", str(b), f"The ratio is x/{b}. Its size is less than 1 when |x| < {b}.", [(f"1/{b}", f"The ratio is x/{b}, so |x| has to be less than {b}."), ("1", f"The factor {b}ⁿ in the denominator makes the interval larger."), ("∞", "A geometric series does not converge for every x.")]
        elif kind == "n":
            s, right, why, wrong = f"∑ n·xⁿ/{b}ⁿ", str(b), f"The ratio of the sizes of neighboring terms tends to |x|/{b}, because (n + 1)/n tends to 1. It is less than 1 when |x| < {b}.", [(f"1/{b}", f"The ratio tends to |x|/{b}, so |x| has to be less than {b}."), ("0", "The factor n does not change the radius: (n + 1)/n tends to 1."), ("1", f"The factor {b}ⁿ in the denominator makes the interval larger.")]
        else:
            if k == b or math.gcd(k, b) > 1:
                raise Degenerate
            s, right, why, wrong = f"∑ {k}ⁿxⁿ/{b}ⁿ", f"{b}/{k}", f"The ratio is {k}x/{b}. Its size is less than 1 when |x| < {b}/{k}.", [(f"{k}/{b}", f"The ratio is {k}x/{b}. Solve {k}|x|/{b} < 1 for |x|."), (str(b), f"The factor {k}ⁿ counts too."), (f"1/{k}", f"The factor {b}ⁿ counts too.")]
        return text(rng, f"What is the radius of convergence of the power series {s}?", right, wrong, sub="power_series", tags=["series", "radius"], why=why)
    lo, hi = m(c - b), m(c + b)
    kind = rng.choice(["n", "altn", "n2", "geo"])
    s = {"n": f"∑ {X}ⁿ/(n·{b}ⁿ)", "altn": f"∑ (−1)ⁿ{X}ⁿ/(n·{b}ⁿ)", "n2": f"∑ {X}ⁿ/(n²·{b}ⁿ)", "geo": f"∑ {X}ⁿ/{b}ⁿ"}[kind]
    series = {"n": ("∑ (−1)ⁿ/n", True, "∑ 1/n", False), "altn": ("∑ 1/n", False, "∑ (−1)ⁿ/n", True), "n2": ("∑ (−1)ⁿ/n²", True, "∑ 1/n²", True), "geo": ("∑ (−1)ⁿ", False, "∑ 1", False)}[kind]
    L, inL, R, inR = series
    show = lambda l, r: f"{lo} {'≤' if l else '<'} x {'≤' if r else '<'} {hi}"
    say = lambda x, t, ok: f"At x = {x} the series is {t}, which {'converges' if ok else 'diverges'}."
    wrong = []
    for l in (True, False):
        for r in (True, False):
            if (l, r) != (inL, inR):
                wrong.append((show(l, r), " ".join([say(lo, L, inL)] * (l != inL) + [say(hi, R, inR)] * (r != inR))))
    return text(rng, f"What is the interval of convergence of the power series {s}, n ≥ 1?", show(inL, inR), wrong,
                sub="power_series", tags=["series", "interval"],
                why=f"The ratio test gives |x {sg(-c)}| < {b}, so the ends are {lo} and {hi}. {say(lo, L, inL)} {say(hi, R, inR)}")


@retrying
def se_error(rng, d):
    """Error bounds for series approximations."""
    N = rng.randint(2, 9 if d == "easy" else 5)
    if d == "easy":
        p = rng.choice([1, 2, 3]) if N < 5 else rng.choice([1, 2])
        val = F(1, (N + 1) ** p)
        nth = "1/n" if p == 1 else f"1/n{sup(p)}"
        return num(rng, f"The series ∑ (−1)ⁿ⁺¹·{nth} (n ≥ 1) is approximated by the sum of its first {N} terms. "
                        f"What is the alternating series error bound?", val,
                   [(F(1, N ** p), f"That is the last term used. The bound is the first term left out, n = {N + 1}."), (F(1, (N + 2) ** p), f"The first term left out is the one for n = {N + 1}."),
                    (F(1, N + 1), f"The general term is {nth}: raise {N + 1} to the power {p}.") if p != 1 else (F(1, 2 * (N + 1)), f"The bound is the whole first term left out, 1/{N + 1}."), (F(1, N), f"That is for the harmonic terms and n = {N}. The bound is the first term left out.") if p != 1 else (F(1, N * (N + 1)), "The bound is the first term left out, not a difference of two terms."), (F(1, (N + 1) ** (p + 1)), f"The general term is {nth}.")],
                   sub="error_bounds", tags=["series", "error"],
                   why=f"The error is at most the size of the first term left out: {nth} at n = {N + 1}, which is {m(val)}.")
    if d == "medium":
        k = rng.choice([1, 1, 2, 3])
        val = F(k ** (N + 1), math.factorial(N + 1))
        if k > 1 and val >= F(k ** N, math.factorial(N)):
            raise Degenerate
        t = "1/n!" if k == 1 else f"{k}ⁿ/n!"
        return num(rng, f"The series ∑ (−1)ⁿ{'/n!' if k == 1 else f'·{t}'} (n ≥ 0) is approximated by the partial sum ending with the "
                        f"n = {N} term. What is the alternating series error bound?", val,
                   [(F(k ** N, math.factorial(N)), f"That is the last term used. The bound is the first term left out, n = {N + 1}."), (F(k ** (N + 1), N + 1), f"The denominator is {N + 1}! = {math.factorial(N + 1)}, not {N + 1}."),
                    (F(k ** (N + 2), math.factorial(N + 2)), f"The first term left out is the one for n = {N + 1}."), (F(1, math.factorial(N + 1)), f"The numerator {k}ⁿ counts too.") if k > 1 else (F(1, N), f"The terms are 1/n!, not 1/n."), (F(k ** N, math.factorial(N + 1)), f"The numerator is {k}{sup(N + 1)}, not {k}{sup(N)}.")],
                   sub="error_bounds", tags=["series", "error"],
                   why=f"The error is at most the size of the first term left out: {t} at n = {N + 1}, which is {'' if k == 1 else f'{k ** (N + 1)}/{math.factorial(N + 1)}'}{f'1/{math.factorial(N + 1)}' if k == 1 else '' if m(val) == f'{k ** (N + 1)}/{math.factorial(N + 1)}' else f' = {m(val)}'}.")
    M, n = rng.randint(2, 9), rng.choice([2, 3])
    h = rng.choice([F(1, 2), F(1, 10), F(1, 5), F(1, 3), F(1)])
    f1 = math.factorial(n + 1)
    val = M * h ** (n + 1) / f1
    H = f"({m(h)}){sup(n + 1)}" if h != 1 else f"1{sup(n + 1)}"
    return num(rng, f"A function f satisfies |f⁽{sup(n + 1)}⁾(x)| ≤ {M} for all x. The degree-{n} Taylor "
                    f"polynomial about x = 0 is used to approximate f({m(h)}). What is the Lagrange error bound?", val,
               [(M * h ** n / math.factorial(n), f"The bound uses the next degree, {n + 1}."), (M * h ** (n + 1), f"Divide by {n + 1}! = {f1}."),
                (M * h / f1, f"The distance {m(h)} is raised to the power {n + 1}."), (M * h ** (n + 1) / (n + 1), f"Divide by {n + 1}! = {f1}, not by {n + 1}."), (M * h ** (n + 1) / math.factorial(n), f"Divide by {n + 1}!, not by {n}!."), (h ** (n + 1) / f1, f"The bound {M} for the derivative is a factor."), (M * h ** (n + 2) / math.factorial(n + 2), f"The bound uses degree {n + 1}, the first one left out.")],
               sub="error_bounds", tags=["series", "lagrange"],
               why=f"The error is at most {M}·{H}/{n + 1}! = {m(M * h ** (n + 1)) if h == 1 else f'{M}·{H}'}/{f1} = {m(val)}.")


@retrying
def se_identify(rng, d):
    """Recognize a function from its Maclaurin series (and vice versa)."""
    k = rng.randint(2, 6)
    a, b, c = k, k * k, k ** 3
    E = ekx(k)
    # function: its series, and what its series looks like
    forms = {
        E: (f"1 + {a}x + {b}x²/2! + {c}x³/3! + …", "all powers, factorials below, all signs positive"),
        f"sin({k}x)": (f"{a}x − {c}x³/3! + {k ** 5}x⁵/5! − …", "odd powers, factorials below, alternating signs"),
        f"cos({k}x)": (f"1 − {b}x²/2! + {k ** 4}x⁴/4! − …", "even powers, factorials below, alternating signs"),
        f"1/(1 − {k}x)": (f"1 + {a}x + {b}x² + {c}x³ + …", "all powers, no factorials, all signs positive"),
        f"1/(1 + {k}x)": (f"1 − {a}x + {b}x² − {c}x³ + …", "all powers, no factorials, alternating signs"),
        ekx(-k): (f"1 − {a}x + {b}x²/2! − {c}x³/3! + …", "all powers, factorials below, alternating signs"),
    }
    if d == "hard":
        forms = {f"x{E}": (f"x + {a}x² + {b}x³/2! + {c}x⁴/3! + …", f"the series for {E}, multiplied by x"),
                 f"x sin({k}x)": (f"{a}x² − {c}x⁴/3! + {k ** 5}x⁶/5! − …", f"the series for sin({k}x), multiplied by x"),
                 f"ln(1 + {k}x)": (f"{a}x − {b}x²/2 + {c}x³/3 − …", "all powers, each divided by its exponent, alternating signs"),
                 f"x/(1 − {k}x)": (f"x + {a}x² + {b}x³ + {c}x⁴ + …", f"the series for 1/(1 − {k}x), multiplied by x"),
                 f"x² cos({k}x)": (f"x² − {b}x⁴/2! + {k ** 4}x⁶/4! − …", f"the series for cos({k}x), multiplied by x²"),
                 f"−ln(1 − {k}x)": (f"{a}x + {b}x²/2 + {c}x³/3 + …", "all powers, each divided by its exponent, all signs positive")}
    fn = rng.choice(list(forms))
    others = rng.sample([o for o in forms if o != fn], 3)
    if d == "easy":
        return text(rng, f"Which function has the Maclaurin series {forms[fn][0]}?", fn, [(o, f"Its series has {forms[o][1]}.") for o in others],
                    sub="taylor_series", tags=["taylor", "identify"], why=f"The series has {forms[fn][1]}. That is the series for {fn}.")
    def of(o):
        how = forms[o][1]
        return f"is {how}" if how.startswith("the series") else f"has {how}"
    return text(rng, f"Which is the Maclaurin series for {fn}?", forms[fn][0], [(forms[o][0], f"This {of(o)}. It belongs to {o}.") for o in others],
                sub="taylor_series", tags=["taylor", "identify"], why=f"The series for {fn} {of(fn)}.")


# The topic-level skills that use these families are assembled in calc_topics.
FAMILIES = {}
