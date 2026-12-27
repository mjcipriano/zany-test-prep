"""AP Calculus BC-only families: further integration techniques, parametric /
polar / vector-valued functions, and infinite series.
"""
from __future__ import annotations

import math

from .ap_core import F, coef, m, nz, num, pi, pick, poly, sg, sup, table, table_of, text
from .calc_gen import ekx
from .util import joined, term

DIV = "The integral diverges."


# --------------------------------------------------------------------------- #
# advanced_integration
# --------------------------------------------------------------------------- #
def bi_parts(rng, d):
    """Integration by parts."""
    k = rng.randint(2, 7)
    if d == "easy":
        forms = [
            (f"x·{ekx(k)}", f"(x/{k}){ekx(k)} − (1/{k * k}){ekx(k)} + C",
             [f"(x/{k}){ekx(k)} + (1/{k * k}){ekx(k)} + C", f"(x²/2){ekx(k)} + C", f"(x/{k}){ekx(k)} + C",
              f"x{ekx(k)} − {ekx(k)} + C"]),
            (f"x·cos({k}x)", f"(x/{k})sin({k}x) + (1/{k * k})cos({k}x) + C",
             [f"(x/{k})sin({k}x) − (1/{k * k})cos({k}x) + C", f"(x²/2)sin({k}x) + C", f"(x/{k})sin({k}x) + C",
              f"−(x/{k})sin({k}x) + (1/{k * k})cos({k}x) + C"]),
            (f"x·sin({k}x)", f"−(x/{k})cos({k}x) + (1/{k * k})sin({k}x) + C",
             [f"(x/{k})cos({k}x) + (1/{k * k})sin({k}x) + C", f"−(x²/2)cos({k}x) + C", f"−(x/{k})cos({k}x) + C",
              f"−(x/{k})cos({k}x) − (1/{k * k})sin({k}x) + C"]),
        ]
        f, right, wrong = rng.choice(forms)
        return text(rng, f"Which is the indefinite integral of {f} with respect to x?", right,
                    [(w, "Differentiate this candidate: it does not return the integrand.") for w in wrong],
                    sub="integration_by_parts", tags=["by-parts"],
                    why="Use parts with u = x and dv the other factor: ∫u dv = uv − ∫v du. Differentiating the "
                        "result returns the integrand.")
    a = rng.randint(1, 4)
    f0, fa, g0, ga = (nz(rng, -5, 6) for _ in range(4))
    I = rng.randint(-9, 9)
    if d == "medium":
        val = fa * ga - f0 * g0 - I
        stim = table("Values of f and g", ["x", "f(x)", "g(x)"], [[0, m(f0), m(g0)], [a, m(fa), m(ga)]])
        return num(rng, f"Functions f and g have continuous derivatives, with the values shown. If the integral "
                        f"of f′(x)g(x) from 0 to {a} is {m(I)}, what is the integral of f(x)g′(x) from 0 to {a}?",
                   val, [(fa * ga - f0 * g0, "Subtract the other integral as well."),
                         (fa * ga - f0 * g0 + I, "The parts formula subtracts the integral of f′g."),
                         (fa * ga - I, "Evaluate fg at both limits.")],
                   sub="integration_by_parts", tags=["by-parts", "table"], stim=stim,
                   why=f"∫f g′ = [fg] − ∫f′g = ({m(fa)})({m(ga)}) − ({m(f0)})({m(g0)}) − ({m(I)}) = {m(val)}.")
    val = a * fa - I
    return num(rng, f"A function f has a continuous derivative, f({a}) = {m(fa)}, and the integral of f from 0 "
                    f"to {a} is {m(I)}. What is the integral of x·f′(x) from 0 to {a}?", val,
               [(a * fa + I, "The parts formula subtracts the integral of f."), (fa - I, "The boundary term is x·f(x) at the upper limit."),
                (a * fa, "Subtract the integral of f.")],
               sub="integration_by_parts", tags=["by-parts"],
               why=f"With u = x, dv = f′ dx: [x·f(x)] from 0 to {a} − ∫f = {a}({m(fa)}) − ({m(I)}) = {m(val)}.")


def bi_partial(rng, d):
    """Partial fractions."""
    a, b = rng.sample([v for v in range(-6, 7) if v], 2)
    c = nz(rng, 1, 6)
    den = f"(x {sg(-a)})(x {sg(-b)})"
    if d == "easy":
        val = F(c, a - b)
        return num(rng, f"If {c}/({den}) = A/(x {sg(-a)}) + B/(x {sg(-b)}), what is the value of A?", val,
                   [(-val, "That is B; cover the factor (x − a) and substitute x = a."),
                    (F(c, a + b) if a + b else c, "Substitute x = a into the remaining factor (x − b)."),
                    (c, "Divide by the value of the other factor at x = a.")],
                   sub="partial_fractions", tags=["partial-fractions"],
                   why=f"Multiply by (x {sg(-a)}) and set x = {m(a)}: A = {c}/({m(a)} − ({m(b)})) = {m(val)}.")
    if d == "medium":
        k = F(c, a - b)

        def co(v):
            # a whole coefficient is written bare, so that "(6)·ln" and "6·ln" cannot both appear
            return ("" if v == 1 else "−" if v == -1 else m(v) + "·") if v.denominator == 1 else f"({m(v)})·"
        return text(rng, f"Which is the indefinite integral of {c}/({den}) with respect to x?",
                    f"{co(k)}ln|(x {sg(-a)})/(x {sg(-b)})| + C",
                    [(f"{co(k)}ln|(x {sg(-a)})(x {sg(-b)})| + C", "The two logarithms have opposite signs, giving a quotient."),
                     (f"{co(F(c))}ln|{den}| + C", "Decompose into partial fractions before integrating."),
                     (f"{co(-k)}ln|(x {sg(-a)})/(x {sg(-b)})| + C", "Check which factor carries the positive coefficient."),
                     (f"−{c}/({den})² + C", "This is not a power-rule integral.")],
                    sub="partial_fractions", tags=["partial-fractions"],
                    why=f"The integrand is {'' if k == 1 else f'({m(k)})'}(1/(x {sg(-a)}) − 1/(x {sg(-b)})); integrating gives a "
                        f"difference of logarithms.")
    p = rng.randint(1, 9)
    top, bot = (p + 1) ** 2, p * (p + 2)
    g = math.gcd(top, bot)

    def ln(n_, d_):
        return f"ln {n_}" if d_ == 1 else f"ln({n_}/{d_})"
    return text(rng, f"What is the value of the integral of 1/((x + {p})(x + {p + 1})) from x = 0 to x = 1?",
                ln(top // g, bot // g),
                [(ln(bot // g, top // g), "The value is positive: the integrand is positive on the interval."),
                 (ln(F(p + 2, p).numerator, F(p + 2, p).denominator), "Evaluate both logarithms at both limits."),
                 (ln(p + 1, p), "Subtract the second partial fraction's contribution."),
                 (f"1/{(p + 1) * (p + 2)}", "Integrate; do not just evaluate the integrand.")],
                sub="partial_fractions", tags=["partial-fractions"],
                why=f"1/((x + {p})(x + {p + 1})) = 1/(x + {p}) − 1/(x + {p + 1}). Integrating from 0 to 1 gives "
                    f"{ln(p + 1, p)} − ln({p + 2}/{p + 1}) = {ln(top // g, bot // g)}.")


def bi_improper(rng, d):
    """Improper integrals: converge to a value or diverge."""
    if d == "easy":
        p = rng.randint(2, 7)
        val = F(1, p - 1)
        return text(rng, f"What is the value of the integral of 1/x{sup(p)} from x = 1 to ∞?", m(val),
                    [(DIV, "For powers greater than 1 the integral converges."), (m(F(1, p)), "The antiderivative has exponent p − 1."),
                     (m(F(1, p + 1)), "Integrating lowers the exponent's size by 1, not raises it."), ("0", "The area is positive.")],
                    sub="improper_integrals", tags=["improper"],
                    why=f"The antiderivative is −1/(({p - 1})x{sup(p - 1)}). It tends to 0 at ∞ and equals "
                        f"−1/{p - 1} at 1, so the value is {m(val)}.")
    if d == "medium":
        if rng.random() < 0.5:
            k = rng.randint(2, 9)
            return text(rng, f"What is the value of the integral of {ekx(-k)} from x = 0 to ∞?", f"1/{k}",
                        [(DIV, "A decaying exponential has finite area."), (str(k), "Divide by the constant; do not multiply."),
                         ("1", "The chain rule contributes a factor of 1/k."), (f"−1/{k}", "The area under a positive function is positive.")],
                        sub="improper_integrals", tags=["improper"],
                        why=f"The antiderivative −(1/{k}){ekx(-k)} tends to 0 at ∞ and equals −1/{k} at 0.")
        fn, why = rng.choice([("1/x", "The antiderivative ln x grows without bound."),
                              ("1/√x", "The antiderivative 2√x grows without bound."),
                              ("1/(x + 1)", "The antiderivative ln(x + 1) grows without bound.")])
        return text(rng, f"What is the value of the integral of {fn} from x = 1 to ∞?", DIV,
                    [("1", "Check the antiderivative's behavior at infinity."), ("0", "The integrand tending to 0 is not enough for convergence."),
                     ("2", "Check the antiderivative's behavior at infinity."), ("ln 2", "The upper limit is infinity.")],
                    sub="improper_integrals", tags=["improper"], why=why + " The integral diverges.")
    q, name = rng.choice([(F(1, 2), "1/√x"), (F(1, 3), "1/x^(1/3)"), (F(2, 3), "1/x^(2/3)"), (F(1, 1), "1/x"), (F(2, 1), "1/x²")])
    if q < 1:
        val = 1 / (1 - q)
        return text(rng, f"What is the value of the integral of {name} from x = 0 to x = 1?", m(val),
                    [(DIV, "For powers less than 1 the integral converges at 0."), ("1", "Divide by the new exponent."),
                     (m(1 - q), "Divide by the new exponent; do not multiply."), (m(val + 1), "Evaluate the antiderivative at both limits.")],
                    sub="improper_integrals", tags=["improper"],
                    why=f"The antiderivative is x^({m(1 - q)})/({m(1 - q)}), which is 0 at 0 and {m(val)} at 1.")
    return text(rng, f"What is the value of the integral of {name} from x = 0 to x = 1?", DIV,
                [("1", "The antiderivative is unbounded near 0."), ("0", "The integrand is positive."),
                 ("2", "That is the value for 1/√x."), ("−1", "The integrand is positive.")],
                sub="improper_integrals", tags=["improper"],
                why="The antiderivative is unbounded as x approaches 0 from the right, so the integral diverges.")


def bi_euler(rng, d):
    """Euler's method."""
    x0, y0 = rng.randint(0, 2), rng.randint(-2, 4)
    h = pick(rng, d, [F(1, 2), F(1)], [F(1, 2)], [F(1, 2), F(1, 4)])
    name, f = rng.choice([("x + y", lambda x, y: x + y), ("2x − y", lambda x, y: 2 * x - y),
                          ("y − x", lambda x, y: y - x), ("x·y", lambda x, y: x * y)] if d != "easy" else
                         [("x + y", lambda x, y: x + y), ("2x − y", lambda x, y: 2 * x - y)])
    n = 1 if d == "easy" else 2
    x, y, steps = F(x0), F(y0), []
    for _ in range(n):
        s = f(x, y)
        steps.append(f"slope {m(s)} gives y ≈ {m(y + h * s)} at x = {m(x + h)}")
        x, y = x + h, y + h * s
    one = y0 + h * f(F(x0), F(y0))
    return num(rng, f"Let y = f(x) be the solution of dy/dx = {name} with f({x0}) = {m(y0)}. What is the "
                    f"approximation for f({m(x)}) from Euler's method with {n} step{'s' if n > 1 else ''} of "
                    f"size {m(h)}?", y,
               [(y0 + f(F(x0), F(y0)), "Multiply each slope by the step size."),
                (one if n > 1 else y0 + 2 * h * f(F(x0), F(y0)), "Use the stated number of steps."),
                (y0 + n * h * f(F(x0), F(y0)), "Recompute the slope at each new point.")],
               sub="eulers_method", tags=["euler"], why="Step by step: " + "; ".join(steps) + ".")


def bi_logistic(rng, d):
    """Logistic growth."""
    L = rng.choice([200, 400, 500, 800, 1000, 1200, 2000])
    k = rng.choice(["0.2", "0.5", "0.1", "0.4", "2", "3"])
    if d == "easy":
        return num(rng, f"A population P satisfies dP/dt = {k}P(1 − P/{L}) with 0 < P(0) < {L}. What is the "
                        f"limit of P(t) as t approaches ∞?", L,
                   [(L // 2, "That is where the population grows fastest."), (0, "The population grows toward the carrying capacity."),
                    (2 * L, "The population cannot pass the value that makes dP/dt = 0.")],
                   sub="logistic", tags=["logistic"],
                   why=f"dP/dt = 0 at P = {L}, the carrying capacity; solutions starting below it rise toward {L}.")
    if d == "medium":
        return num(rng, f"A population P satisfies dP/dt = {k}P(1 − P/{L}). At what population size is P "
                        f"growing fastest?", L // 2,
                   [(L, "At the carrying capacity the growth rate is 0."), (L // 4, "The growth rate, a parabola in P, peaks at half the capacity."),
                    (0, "At P = 0 the growth rate is 0.")],
                   sub="logistic", tags=["logistic"],
                   why=f"dP/dt is a downward parabola in P with zeros at 0 and {L}; it peaks midway, at {L // 2}.")
    b = rng.choice([2, 4, 5, 8])
    a = rng.choice([20, 40, 60, 80, 120])
    val = F(a, b)
    return num(rng, f"A population P, in thousands, satisfies dP/dt = P({a} − {b}P)/100. What is the carrying "
                    f"capacity, in thousands?", val,
               [(val / 2, "That is where growth is fastest."), (a, "Solve a − bP = 0 for P."), (F(a * b, 100), "Set the growth rate equal to 0.")],
               sub="logistic", tags=["logistic"],
               why=f"Growth stops when {a} − {b}P = 0, so the carrying capacity is {m(val)}.")


# --------------------------------------------------------------------------- #
# parametric_polar_vector
# --------------------------------------------------------------------------- #
def pp_slope(rng, d):
    """Slope of a parametric curve; horizontal and vertical tangents."""
    t = rng.randint(1, 3)
    a, b = nz(rng, -4, 5), nz(rng, -5, 5)
    if d == "hard":
        c = rng.randint(1, 4)
        kind = rng.choice(["horizontal", "vertical"])
        a = rng.choice([v for v in range(-4, 5) if abs(v) != c])
        right = f"t = −{c} and t = {c}" if kind == "horizontal" else f"t = {m(a)}"
        other = f"t = {m(a)}" if kind == "horizontal" else f"t = −{c} and t = {c}"
        return text(rng, f"A curve is defined by x(t) = {joined('t²', term(-2 * a, 't'))} and y(t) = t³ − {3 * c * c}t. For which "
                         f"values of t does the curve have a {kind} tangent line?", right,
                    [(other, f"There the tangent is {'vertical' if kind == 'horizontal' else 'horizontal'}."),
                     ("t = 0", "Solve dy/dt = 0 or dx/dt = 0, as required."), (f"t = {c} only", "The quadratic 3t² − 3c² has two zeros."),
                     (f"t = {m(2 * a)}", "dx/dt = 2t − 2a.")],
                    sub="parametric_derivatives", tags=["parametric"],
                    why=f"dx/dt = {joined('2t', m(-2 * a))} and dy/dt = 3t² − {3 * c * c}. A horizontal tangent needs dy/dt = 0 "
                        f"(t = ±{c}); a vertical tangent needs dx/dt = 0 (t = {m(a)}).")
    while 2 * t + a == 0:
        a += 1
    xs, ys = (f"{joined('t²', term(a, 't'))}", f"{coef(b, 't')}") if d == "easy" else (f"{joined('t²', term(a, 't'))}", f"{joined('t³', term(b, 't'))}")
    dy = b if d == "easy" else 3 * t * t + b
    val = F(dy, 2 * t + a)
    return num(rng, f"A curve is defined by x(t) = {xs} and y(t) = {ys}. What is dy/dx at t = {t}?", val,
               [(F(2 * t + a, dy) if dy else 1, "dy/dx = (dy/dt)/(dx/dt), in that order."), (dy, "Divide by dx/dt."),
                (dy * (2 * t + a), "Divide the two rates; do not multiply.")],
               sub="parametric_derivatives", tags=["parametric"],
               why=f"dy/dt = {m(dy)} and dx/dt = {m(2 * t + a)} at t = {t}, so dy/dx = {m(val)}.")


def pp_speed(rng, d):
    """Velocity vectors, speed and distance traveled."""
    p, q, h = rng.choice([(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (6, 8, 10), (8, 15, 17)])
    c = rng.randint(1, 3)
    t = rng.randint(1, 4)
    pos = f"({m(F(p * c, 2))}t², {m(F(q * c, 2))}t²)"
    if d == "easy":
        return text(rng, f"A particle has position {pos} at time t. What is its velocity vector at t = {t}?",
                    f"⟨{p * c * t}, {q * c * t}⟩",
                    [(f"⟨{m(F(p * c * t * t, 2))}, {m(F(q * c * t * t, 2))}⟩", "That is the position."),
                     (f"⟨{p * c}, {q * c}⟩", "That is the acceleration."), (f"⟨{q * c * t}, {p * c * t}⟩", "Keep the components in order."),
                     (f"⟨{p * c * t * 2}, {q * c * t * 2}⟩", "The derivative of t²/2 is t.")],
                    sub="vector_motion", tags=["vectors"],
                    why=f"Differentiate each component: v(t) = ⟨{p * c}t, {q * c}t⟩.")
    if d == "medium":
        val = h * c * t
        return num(rng, f"A particle has position {pos} at time t. What is its speed at t = {t}?", val,
                   [((p + q) * c * t, "Speed is the magnitude: √(x′² + y′²)."), (h * c, "Evaluate the velocity at the given time."),
                    (p * c * t, "Include both components.")],
                   sub="vector_motion", tags=["vectors", "speed"],
                   why=f"v = ⟨{p * c * t}, {q * c * t}⟩, so the speed is √({(p * c * t) ** 2} + {(q * c * t) ** 2}) = {val}.")
    val = F(h * c * t * t, 2)
    return num(rng, f"A particle has velocity vector ⟨{p * c}t, {q * c}t⟩ for t ≥ 0. What is the total distance "
                    f"it travels from t = 0 to t = {t}?", val,
               [(h * c * t, "That is the speed at the end; integrate the speed."), (F((p + q) * c * t * t, 2), "Integrate the magnitude, not the sum of components."),
                (h * c * t * t, "Integrating t gives t²/2.")],
               sub="vector_motion", tags=["vectors", "distance"],
               why=f"Speed = {h * c}t. Integrating from 0 to {t} gives {h * c}·{t * t}/2 = {m(val)}.")


def pp_polar_area(rng, d):
    """Areas enclosed by polar curves."""
    a = rng.randint(1, 6)
    if d == "easy":
        th = rng.choice([F(1, 2), F(1, 3), F(1, 4), F(1, 6), F(2, 3), F(1, 1)])
        v = F(a * a, 2) * th
        return text(rng, f"What is the area of the region bounded by the polar curve r = {a} between θ = 0 and "
                         f"θ = {pi(th)}?", pi(v),
                    [(pi(a * a * th), "The polar area formula has a factor of 1/2."), (pi(a * th), "That is the arc length; area uses r²."),
                     (pi(F(a, 2) * th), "Square the radius."), (pi(a * a), "That is the full circle.")],
                    sub="polar_area", tags=["polar"],
                    why=f"Area = (1/2)∫r² dθ = (1/2)({a * a})({pi(th)}) = {pi(v)}.")
    if d == "medium":
        fn = rng.choice(["cos", "sin"])
        return text(rng, f"What is the area enclosed by the polar curve r = {2 * a}{fn} θ?", pi(a * a),
                    [(pi(4 * a * a), f"The curve is a circle of diameter {2 * a}, so its radius is {a}."), (pi(2 * a * a), "Trace the circle once: θ runs from 0 to π."),
                     (pi(F(a * a, 2)), "The whole circle has area πa²."), (pi(2 * a), "That is the circumference.")],
                    sub="polar_area", tags=["polar"],
                    why=f"r = {2 * a}{fn} θ is a circle of diameter {2 * a} (radius {a}), so its area is {pi(a * a)}.")
    if rng.random() < 0.5:
        v = F(a * a, 8)
        return text(rng, f"What is the area of one petal of the polar curve r = {coef(a, 'sin(2θ)')}?", pi(v),
                    [(pi(F(a * a, 4)), "One petal spans 0 ≤ θ ≤ π/2, and sin² averages 1/2."), (pi(F(a * a, 2)), "That is the area of all four petals."),
                     (pi(F(a * a, 16)), "Integrate over the whole petal."), (pi(a * a), "That is the circle that contains the rose.")],
                    sub="polar_area", tags=["polar"],
                    why=f"(1/2)∫{coef(a * a, 'sin²(2θ)')} dθ from 0 to π/2 = (1/2)({a * a})(π/4) = {pi(v)}.")
    v = F(3 * a * a, 2)
    return text(rng, f"What is the area enclosed by the cardioid r = {coef(a, '(1 + cos θ)')}?", pi(v),
                [(pi(a * a), "The cross term integrates to 0, but cos² contributes π."), (pi(3 * a * a), "Keep the factor of 1/2 from the area formula."),
                 (pi(2 * a * a), "Expand (1 + cos θ)² and integrate each term."), (pi(F(a * a, 2)), "Integrate over the full interval 0 to 2π.")],
                sub="polar_area", tags=["polar"],
                why=f"(1/2)∫{coef(a * a, '(1 + 2cos θ + cos² θ)')} dθ from 0 to 2π = (1/2)({a * a})(2π + 0 + π) = {pi(v)}.")


def pp_convert(rng, d):
    """Polar and rectangular forms."""
    r = rng.randint(1, 5) * 2
    if d == "easy":
        th, pt = rng.choice([("0", (r, 0)), ("π/2", (0, r)), ("π", (-r, 0)), ("3π/2", (0, -r))])
        right = f"({m(pt[0])}, {m(pt[1])})"
        allp = [(r, 0), (0, r), (-r, 0), (0, -r), (r, r)]
        return text(rng, f"What are the rectangular coordinates of the point with polar coordinates "
                         f"(r, θ) = ({r}, {th})?", right,
                    [(f"({m(x)}, {m(y)})", "Use x = r cos θ and y = r sin θ.") for x, y in allp if (x, y) != pt],
                    sub="polar_coordinates", tags=["polar"], why=f"x = {coef(r, f'cos({th})')} = {m(pt[0])} and y = {coef(r, f'sin({th})')} = {m(pt[1])}.")
    if d == "medium":
        h = r // 2
        th, right, why = rng.choice([
            ("π/6", f"({coef(h, '√3')}, {h})", "cos(π/6) = √3/2 and sin(π/6) = 1/2."),
            ("π/3", f"({h}, {coef(h, '√3')})", "cos(π/3) = 1/2 and sin(π/3) = √3/2."),
            ("π/4", f"({coef(h, '√2')}, {coef(h, '√2')})", "cos(π/4) = sin(π/4) = √2/2."),
            ("2π/3", f"(−{h}, {coef(h, '√3')})", "cos(2π/3) = −1/2 and sin(2π/3) = √3/2."),
            ("5π/6", f"(−{coef(h, '√3')}, {h})", "cos(5π/6) = −√3/2 and sin(5π/6) = 1/2.")])
        opts = [f"({coef(h, '√3')}, {h})", f"({h}, {coef(h, '√3')})", f"({coef(h, '√2')}, {coef(h, '√2')})", f"(−{h}, {coef(h, '√3')})", f"(−{coef(h, '√3')}, {h})", f"({r}, {r})"]
        return text(rng, f"What are the rectangular coordinates of the point with polar coordinates "
                         f"(r, θ) = ({r}, {th})?", right,
                    [(o, "Use x = r cos θ and y = r sin θ with the exact values.") for o in opts if o != right],
                    sub="polar_coordinates", tags=["polar"], why=f"{why} Multiply each by r = {r}.")
    a = rng.randint(1, 6)
    eq, right = rng.choice([(f"x² + y² = {a * a}", f"r = {a}"), (f"x² + y² = {2 * a}y", f"r = {2 * a}sin θ"),
                            (f"x² + y² = {2 * a}x", f"r = {2 * a}cos θ"), (f"x = {a}", f"r = {coef(a, 'sec θ')}"),
                            (f"y = {a}", f"r = {coef(a, 'csc θ')}")])
    opts = [f"r = {a}", f"r = {2 * a}sin θ", f"r = {2 * a}cos θ", f"r = {coef(a, 'sec θ')}", f"r = {coef(a, 'csc θ')}", f"r = {a * a}"]
    return text(rng, f"Which polar equation is equivalent to the rectangular equation {eq}?", right,
                [(o, "Substitute x = r cos θ, y = r sin θ and x² + y² = r², then simplify.") for o in opts if o != right],
                sub="polar_coordinates", tags=["polar"],
                why=f"Replace x² + y² with r², x with r cos θ and y with r sin θ; simplifying gives {right}.")


def pp_position(rng, d):
    """Position from a velocity (or acceleration) vector."""
    a, b = nz(rng, -3, 4) * 2, nz(rng, -5, 6)
    x0, y0 = rng.randint(-4, 6), rng.randint(-4, 6)
    T = rng.randint(1, 3)
    if d == "easy":
        val = x0 + a * T
        return num(rng, f"A particle moves in the plane with constant velocity ⟨{m(a)}, {m(b)}⟩ and is at "
                        f"({m(x0)}, {m(y0)}) when t = 0. What is the x-coordinate of its position at t = {T}?", val,
                   [(y0 + b * T, "That is the y-coordinate."), (a * T, "Add the starting x-coordinate."), (x0 + a, "Multiply the velocity by the elapsed time.")],
                   sub="vector_motion", tags=["vectors", "position"], why=f"x({T}) = {m(x0)} + ({m(a)})({T}) = {m(val)}.")
    if d == "medium":
        val = y0 + F(a * T * T, 2) + b * T
        return num(rng, f"A particle moves in the plane with velocity ⟨{m(b)}, {coef(a, 't')} {sg(b)}⟩ and is at "
                        f"({m(x0)}, {m(y0)}) when t = 0. What is the y-coordinate of its position at t = {T}?", val,
                   [(y0 + a * T + b, "Integrate the velocity; do not just evaluate it."), (F(a * T * T, 2) + b * T, "Add the starting y-coordinate."),
                    (x0 + b * T, "That is the x-coordinate.")],
                   sub="vector_motion", tags=["vectors", "position"],
                   why=f"y({T}) = {m(y0)} + ∫({coef(a, 't')} {sg(b)}) dt from 0 to {T} = {m(val)}.")
    v0 = nz(rng, -4, 5)
    val = v0 + F(a * T * T, 2)
    return num(rng, f"A particle moves in the plane with acceleration ⟨{coef(a, 't')}, {m(b)}⟩ and velocity "
                    f"⟨{m(v0)}, {m(y0)}⟩ at t = 0. What is the x-component of its velocity at t = {T}?", val,
               [(v0 + a * T, "Integrate the acceleration: the integral of at is at²/2."), (F(a * T * T, 2), "Add the initial velocity."),
                (y0 + b * T, "That is the y-component.")],
               sub="vector_motion", tags=["vectors", "velocity"],
               why=f"vₓ({T}) = {m(v0)} + ∫{coef(a, 't')} dt from 0 to {T} = {m(val)}.")


def pp_setup(rng, d):
    """Set up arc-length and polar-area integrals."""
    p, q = rng.randint(2, 5), rng.randint(2, 5)
    lim = rng.randint(1, 4)
    if d == "easy":
        return text(rng, f"Which integral gives the length of the curve x(t) = t{sup(p)}, y(t) = {q}t for "
                         f"0 ≤ t ≤ {lim}?", f"∫ √(({p}t{sup(p - 1) if p > 2 else ''})² + {q * q}) dt from 0 to {lim}",
                    [(f"∫ √(t{sup(2 * p)} + {q * q}t²) dt from 0 to {lim}", "Use the derivatives of x and y, not x and y themselves."),
                     (f"∫ ({p}t{sup(p - 1) if p > 2 else ''} + {q}) dt from 0 to {lim}", "Arc length uses √(x′² + y′²)."),
                     (f"∫ √(1 + ({p}t{sup(p - 1) if p > 2 else ''})²) dt from 0 to {lim}", "Include (dy/dt)², which is not 1 here."),
                     (f"∫ ({p}t{sup(p - 1) if p > 2 else ''})² + {q * q} dt from 0 to {lim}", "Take the square root of the sum.")],
                    sub="arc_length", tags=["arc-length", "parametric"],
                    why=f"Length = ∫√((dx/dt)² + (dy/dt)²) dt with dx/dt = {p}t{sup(p - 1) if p > 2 else ''} and dy/dt = {q}.")
    if d == "medium":
        return text(rng, f"Which integral gives the length of the graph of y = x{sup(p)} from x = 0 to x = {lim}?",
                    f"∫ √(1 + {p * p}x{sup(2 * p - 2)}) dx from 0 to {lim}",
                    [(f"∫ √(1 + x{sup(2 * p)}) dx from 0 to {lim}", "Use the derivative of y, not y."),
                     (f"∫ √(1 + {p}x{sup(p - 1) if p > 2 else ''}) dx from 0 to {lim}", "Square the derivative."),
                     (f"∫ (1 + {p * p}x{sup(2 * p - 2)}) dx from 0 to {lim}", "Take the square root."),
                     (f"∫ π(x{sup(p)})² dx from 0 to {lim}", "That is a volume of revolution.")],
                    sub="arc_length", tags=["arc-length"],
                    why=f"Length = ∫√(1 + (y′)²) dx with y′ = {p}x{sup(p - 1) if p > 2 else ''}.")
    a = rng.randint(3, 8)
    return text(rng, f"Which integral gives the area of the region inside the polar curve r = {a} + {a - 1}cos θ?",
                f"(1/2)∫ ({a} + {a - 1}cos θ)² dθ from 0 to 2π",
                [(f"∫ ({a} + {a - 1}cos θ)² dθ from 0 to 2π", "The polar area formula has a factor of 1/2."),
                 (f"(1/2)∫ ({a} + {a - 1}cos θ) dθ from 0 to 2π", "Square r."),
                 (f"(1/2)∫ ({a} + {a - 1}cos θ)² dθ from 0 to π", "The curve is traced once as θ runs from 0 to 2π."),
                 (f"π∫ ({a} + {a - 1}cos θ)² dθ from 0 to 2π", "That mixes up the area and volume formulas.")],
                sub="polar_area", tags=["polar", "setup"],
                why="Polar area = (1/2)∫r² dθ over one full trace of the curve, here 0 ≤ θ ≤ 2π.")


# --------------------------------------------------------------------------- #
# infinite_series
# --------------------------------------------------------------------------- #
def se_geometric(rng, d):
    """Geometric series."""
    r = rng.choice([F(1, 2), F(1, 3), F(2, 3), F(1, 4), F(3, 4), F(-1, 2), F(-1, 3), F(2, 5), F(-2, 3)])
    a = rng.randint(1, 9)
    if d == "easy":
        val = a / (1 - r)
        return num(rng, f"What is the sum of the infinite geometric series with first term {a} and common ratio "
                        f"{m(r)}?", val,
                   [(a / (1 + r), "The formula is a/(1 − r); mind the sign of r."), (a * r / (1 - r), "The first term is a, not ar."),
                    (F(a) / r, "Divide by 1 − r, not by r.")],
                   sub="geometric_series", tags=["series", "geometric"], why=f"S = a/(1 − r) = {a}/({m(1 - r)}) = {m(val)}.")
    if d == "medium":
        val = a * r / (1 - r)
        return num(rng, f"What is the sum of the series ∑ {coef(a, f'({m(r)})ⁿ')}, taken from n = 1 to ∞?", val,
                   [(a / (1 - r), "The series starts at n = 1, so its first term is ar."), (a * r / (1 + r), "Use 1 − r in the denominator."),
                    (a * r, "That is only the first term.")],
                   sub="geometric_series", tags=["series", "geometric"],
                   why=f"The first term is {m(a * r)} and the ratio is {m(r)}: S = {m(a * r)}/({m(1 - r)}) = {m(val)}.")
    k = rng.randint(2, 6)
    S = rng.choice([2, 3, 4, 5])
    val = F(k * (S - 1), S)
    return num(rng, f"For what value of x does the series 1 + (x/{k}) + (x/{k})² + (x/{k})³ + … have the sum {S}?",
               val, [(F(k, S), "Solve 1/(1 − x/k) = S."), (k * (S - 1), "Divide by S after isolating the ratio."),
                     (F(k * (S + 1), S), "The ratio is 1 − 1/S.")],
               sub="geometric_series", tags=["series", "geometric"],
               why=f"1/(1 − x/{k}) = {S} gives x/{k} = 1 − 1/{S}, so x = {m(val)}.")


_CONV = [("∑ 1/n²", "a p-series with p = 2 > 1"), ("∑ 1/n³", "a p-series with p = 3 > 1"),
         ("∑ (−1)ⁿ/n", "an alternating series whose terms decrease to 0"), ("∑ (1/2)ⁿ", "a geometric series with |r| < 1"),
         ("∑ 1/n!", "the ratio test gives limit 0"), ("∑ (2/3)ⁿ", "a geometric series with |r| < 1"),
         ("∑ 1/(n√n)", "a p-series with p = 3/2 > 1"), ("∑ (−1)ⁿ/√n", "an alternating series whose terms decrease to 0"),
         ("∑ n/2ⁿ", "the ratio test gives limit 1/2")]
_DIVG = [("∑ 1/n", "the harmonic series"), ("∑ 1/√n", "a p-series with p = 1/2 ≤ 1"),
         ("∑ n/(n + 1)", "its terms tend to 1, not 0"), ("∑ (3/2)ⁿ", "a geometric series with |r| > 1"),
         ("∑ 1/(2n + 1)", "comparable to the harmonic series"), ("∑ (−1)ⁿ", "its terms do not tend to 0"),
         ("∑ n!/2ⁿ", "the ratio test gives an infinite limit"), ("∑ ln n", "its terms do not tend to 0"),
         ("∑ 2ⁿ/n²", "the ratio test gives limit 2")]


def se_tests(rng, d):
    """Convergence tests."""
    if d == "hard":
        s, why = rng.choice([("∑ (−1)ⁿ/n", "Its absolute values form the divergent harmonic series."),
                             ("∑ (−1)ⁿ/√n", "Its absolute values form a divergent p-series (p = 1/2)."),
                             ("∑ (−1)ⁿ/ln(n + 1)", "Its terms decrease to 0, but 1/ln(n + 1) > 1/(n + 1), which diverges.")])
        other = rng.sample(["∑ (−1)ⁿ/n²", "∑ (−1)ⁿ/n!", "∑ (−1/2)ⁿ", "∑ (−1)ⁿ/n³"], 2) + rng.sample(["∑ (−1)ⁿ", "∑ (−1)ⁿn/(n + 1)"], 1)
        return text(rng, "Which series (summed from n = 1 to ∞) converges conditionally?", s,
                    [(o, "It converges absolutely." if "²" in o or "!" in o or "1/2" in o or "³" in o else "It diverges: its terms do not tend to 0.")
                     for o in other] + [("∑ 1/n", "It diverges, and it is not alternating.")],
                    sub="convergence_tests", tags=["series", "convergence"],
                    why=f"The series converges by the Alternating Series Test, but not absolutely. {why}")
    want = "converges" if d == "easy" or rng.random() < 0.5 else "diverges"
    good, bad = (_CONV, _DIVG) if want == "converges" else (_DIVG, _CONV)
    s, why = rng.choice(good)
    return text(rng, f"Which series (summed from n = 1 to ∞) {want}?", s,
                [(o, f"It {'diverges' if want == 'converges' else 'converges'}: {w}.") for o, w in rng.sample(bad, 4)],
                sub="convergence_tests", tags=["series", "convergence"], why=f"{s} {want}: {why}.")


def se_taylor(rng, d):
    """Taylor and Maclaurin coefficients."""
    n = rng.choice([2, 3, 4])
    fact = math.factorial(n)
    if d == "easy":
        ds = [nz(rng, -6, 9) for _ in range(5)]
        val = F(ds[n], fact)
        stim = table("Derivatives of f at x = 0", ["f(0)", "f′(0)", "f″(0)", "f‴(0)", "f⁽⁴⁾(0)"], [[m(v) for v in ds]])
        return num(rng, f"Using the table, what is the coefficient of x{sup(n)} in the Maclaurin series for f?",
                   val, [(ds[n], "Divide the derivative by n factorial."), (F(ds[n], n), "Divide by n!, not n."),
                         (F(ds[n - 1], fact), "Use the nth derivative for the xⁿ term.")],
                   sub="taylor_series", tags=["taylor"], stim=stim,
                   why=f"The coefficient is f⁽ⁿ⁾(0)/n! = {m(ds[n])}/{fact} = {m(val)}.")
    k = rng.randint(2, 4)
    if d == "medium":
        val = F(k ** n, fact)
        return num(rng, f"What is the coefficient of x{sup(n)} in the Maclaurin series for {ekx(k)}?", val,
                   [(F(1, fact), "Replace x by kx: the constant is raised to the nth power."), (F(k, fact), "Raise the constant to the nth power."),
                    (k ** n, "Divide by n!.")],
                   sub="taylor_series", tags=["taylor"],
                   why=f"eᵘ = ∑uⁿ/n! with u = {k}x gives the coefficient {k}{sup(n)}/{n}! = {m(val)}.")
    fn, n, sign = rng.choice([("sin", 3, -1), ("cos", 2, -1), ("sin", 5, 1), ("cos", 4, 1)])
    val = F(sign * k ** n, math.factorial(n))
    return num(rng, f"What is the coefficient of x{sup(n)} in the Maclaurin series for {fn}({k}x)?", val,
               [(-val, "The signs alternate; check this term's sign."), (F(sign, math.factorial(n)), "Replace x by kx: the constant is raised to the nth power."),
                (F(sign * k, math.factorial(n)), "Raise the constant to the nth power.")],
               sub="taylor_series", tags=["taylor", "trig"],
               why=f"In the series for {fn} u, the u{sup(n)} term is {'−' if sign < 0 else ''}u{sup(n)}/{n}!. With "
                   f"u = {k}x the coefficient is {m(val)}.")


def se_radius(rng, d):
    """Radius and interval of convergence."""
    b, c = rng.randint(2, 7), nz(rng, -5, 5)
    xc = f"(x {sg(-c)})"
    if d == "easy":
        return num(rng, f"What is the radius of convergence of the power series ∑ {xc}ⁿ/{b}ⁿ?", b,
                   [(F(1, b), "The ratio test gives |x − c|/b < 1."), (abs(c) if abs(c) != b else b + 1, "That is the center, not the radius."),
                    (b * b, "Solve |x − c|/b < 1 for |x − c|.")],
                   sub="power_series", tags=["series", "radius"],
                   why=f"The series is geometric with ratio {xc}/{b}; it converges when |x {sg(-c)}| < {b}.")
    if d == "medium":
        s, right, why = rng.choice([
            ("∑ xⁿ/n!", "∞", "The ratio |x|/(n + 1) tends to 0 for every x."),
            ("∑ n!·xⁿ", "0", "The ratio (n + 1)|x| tends to ∞ unless x = 0."),
            (f"∑ {b}ⁿxⁿ", f"1/{b}", f"The ratio is {b}|x|, which is less than 1 when |x| < 1/{b}."),
            (f"∑ xⁿ/{b}ⁿ", str(b), f"The ratio is |x|/{b}, which is less than 1 when |x| < {b}.")])
        return text(rng, f"What is the radius of convergence of the power series {s}?", right,
                    [(o, "Apply the ratio test and solve for |x|.") for o in ["∞", "0", "1", f"1/{b}", str(b)] if o != right],
                    sub="power_series", tags=["series", "radius"], why=why)
    lo, hi = c - b, c + b
    return text(rng, f"What is the interval of convergence of the power series ∑ {xc}ⁿ/(n·{b}ⁿ), n ≥ 1?",
                f"{m(lo)} ≤ x < {m(hi)}",
                [(f"{m(lo)} < x < {m(hi)}", "At the left endpoint the series is the convergent alternating harmonic series."),
                 (f"{m(lo)} ≤ x ≤ {m(hi)}", "At the right endpoint the series is the divergent harmonic series."),
                 (f"{m(lo)} < x ≤ {m(hi)}", "Check each endpoint: the alternating one converges."),
                 (f"{m(-b)} < x < {m(b)}", "The interval is centered at the series' center.")],
                sub="power_series", tags=["series", "interval"],
                why=f"The ratio test gives |x {sg(-c)}| < {b}. At x = {m(lo)} the series is alternating harmonic "
                    f"(converges); at x = {m(hi)} it is harmonic (diverges).")


def se_error(rng, d):
    """Error bounds for series approximations."""
    N = rng.randint(2, 5)
    if d == "easy":
        p = rng.choice([1, 2, 3])
        val = F(1, (N + 1) ** p)
        term = "1/n" if p == 1 else f"1/n{sup(p)}"
        return num(rng, f"The series ∑ (−1)ⁿ⁺¹·{term} (n ≥ 1) is approximated by the sum of its first {N} terms. "
                        f"What is the alternating series error bound?", val,
                   [(F(1, N ** p), "The bound is the first omitted term, not the last one used."), (F(1, (N + 2) ** p), "Use the very next term."),
                    (F(1, N + 1) if p != 1 else F(1, (N + 1) ** 2), "Evaluate the general term at n = N + 1.")],
                   sub="error_bounds", tags=["series", "error"],
                   why=f"The error is at most the first omitted term: {term} at n = {N + 1}, which is {m(val)}.")
    if d == "medium":
        val = F(1, math.factorial(N + 1))
        return num(rng, f"The series ∑ (−1)ⁿ/n! (n ≥ 0) is approximated by the partial sum ending with the "
                        f"n = {N} term. What is the alternating series error bound?", val,
                   [(F(1, math.factorial(N)), "The bound is the first omitted term."), (F(1, N + 1), "The terms are 1/n!, not 1/n."),
                    (F(1, math.factorial(N + 2)), "Use the very next term.")],
                   sub="error_bounds", tags=["series", "error"],
                   why=f"The first omitted term has size 1/({N + 1})! = {m(val)}.")
    M, n = rng.randint(2, 9), rng.choice([2, 3])
    h = rng.choice([F(1, 2), F(1, 10), F(1, 5)])
    val = M * h ** (n + 1) / math.factorial(n + 1)
    return num(rng, f"A function f satisfies |f⁽{sup(n + 1)}⁾(x)| ≤ {M} for all x. The degree-{n} Taylor "
                    f"polynomial about x = 0 is used to approximate f({m(h)}). What is the Lagrange error bound?"
               .replace(f"⁽{sup(n + 1)}⁾", f"⁽{sup(n + 1)}⁾"), val,
               [(M * h ** n / math.factorial(n), "Use the next degree: n + 1."), (M * h ** (n + 1), "Divide by (n + 1)!."),
                (M * h / math.factorial(n + 1), "Raise the distance to the power n + 1.")],
               sub="error_bounds", tags=["series", "lagrange"],
               why=f"Error ≤ M·|x|ⁿ⁺¹/(n + 1)! = {M}·({m(h)}){sup(n + 1)}/{math.factorial(n + 1)} = {m(val)}.")


def se_identify(rng, d):
    """Recognize a function from its Maclaurin series (and vice versa)."""
    k = rng.randint(2, 6)
    forms = {
        f"{ekx(k)}": f"1 + {k}x + {k * k}x²/2! + {k ** 3}x³/3! + …",
        f"sin({k}x)": f"{k}x − {k ** 3}x³/3! + {k ** 5}x⁵/5! − …",
        f"cos({k}x)": f"1 − {k * k}x²/2! + {k ** 4}x⁴/4! − …",
        f"1/(1 − {k}x)": f"1 + {k}x + {k * k}x² + {k ** 3}x³ + …",
        f"1/(1 + {k}x)": f"1 − {k}x + {k * k}x² − {k ** 3}x³ + …",
    }
    if d == "hard":
        forms = {f"x·{ekx(k)}": f"x + {k}x² + {k * k}x³/2! + {k ** 3}x⁴/3! + …",
                 f"x·sin({k}x)": f"{k}x² − {k ** 3}x⁴/3! + {k ** 5}x⁶/5! − …",
                 f"ln(1 + {k}x)": f"{k}x − {k * k}x²/2 + {k ** 3}x³/3 − …",
                 f"x/(1 − {k}x)": f"x + {k}x² + {k * k}x³ + {k ** 3}x⁴ + …",
                 f"x²·cos({k}x)": f"x² − {k * k}x⁴/2! + {k ** 4}x⁶/4! − …"}
    fn = rng.choice(list(forms))
    if d == "easy":
        return text(rng, f"Which function has the Maclaurin series {forms[fn]}?", fn,
                    [(o, "Compare the powers, signs and factorials with the standard series.") for o in forms if o != fn],
                    sub="taylor_series", tags=["taylor", "identify"],
                    why=f"Substituting {k}x into the standard series gives the Maclaurin series of {fn}.")
    return text(rng, f"Which is the Maclaurin series for {fn}?", forms[fn],
                [(s, "Compare the powers, signs and factorials with the standard series.") for o, s in forms.items() if o != fn],
                sub="taylor_series", tags=["taylor", "identify"],
                why=f"Start from the standard series and substitute {k}x (multiplying by any extra power of x).")


# The topic-level skills that use these families are assembled in calc_topics.
FAMILIES = {}
