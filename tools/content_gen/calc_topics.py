"""Further AP Calculus families, written when the course units were split into
topic-level skills (one skill per run of lessons a class would cover together).

Same conventions as calc_gen: ``fn(rng, difficulty) -> body``, four options,
answers exact.
"""
from __future__ import annotations

from .ap_core import F, coef, m, nz, num, pi, poly, sg, sup, table, text
from .calc_gen import _ev, ekx
from .util import joined, term

DNE = "The limit does not exist"


# --------------------------------------------------------------------------- Unit 1: limits and continuity

def lim_one_sided(rng, d):
    """One-sided limits and when a two-sided limit exists."""
    a = nz(rng, -5, 6)
    if d == "easy":
        left = rng.randint(-6, 8)
        right = left if rng.random() < 0.45 else left + nz(rng, -4, 4)
        val = left + nz(rng, 1, 5) * rng.choice([-1, 1])
        ans = m(left) if left == right else DNE
        wrong = [(m(val), "The value of f at the point does not decide the limit."),
                 (DNE if left == right else m(left), "Compare the two one-sided limits." if left == right
                  else "The two-sided limit needs the one-sided limits to agree."),
                 (m(right) if left != right else m(left + right), "Both one-sided limits must be considered."),
                 (m(F(left + right, 2)) if left != right else m(left + 1), "Limits are not found by averaging.")]
        return text(rng, f"As x approaches {m(a)} from the left, f(x) approaches {m(left)}. As x approaches {m(a)} "
                         f"from the right, f(x) approaches {m(right)}. Also, f({m(a)}) = {m(val)}. What is the limit "
                         f"of f(x) as x approaches {m(a)}?", ans, wrong, sub="one_sided_limits",
                    tags=["limits", "one-sided"],
                    why=("The one-sided limits agree, so the limit is their common value, " + m(left) + "."
                         if left == right else
                         "The one-sided limits differ, so the two-sided limit does not exist.")
                        + " The value of f at the point plays no part.")
    k = nz(rng, -6, 6)
    a = rng.randint(1, 6)
    if d == "medium":
        side = rng.choice(["left", "right", "both"])
        expr = f"{coef(k, '|x − ' + str(a) + '|')} / (x − {a})"
        if side == "both":
            return text(rng, f"What is the limit of {expr} as x approaches {a}?", DNE,
                        [(m(k), "That is only the right-hand limit."), (m(-k), "That is only the left-hand limit."),
                         ("0", "The quotient equals ±" + str(abs(k)) + " near the point, never 0.")],
                        sub="one_sided_limits", tags=["limits", "one-sided", "absolute-value"],
                        why=f"For x > {a} the quotient is {m(k)}; for x < {a} it is {m(-k)}. The one-sided limits "
                            f"differ, so the limit does not exist.")
        val = -k if side == "left" else k
        return num(rng, f"What is the limit of {expr} as x approaches {a} from the {side}?", val,
                   [(-val, "Check the sign of x − " + str(a) + " on that side."), (0, "The quotient is constant on each side of the point."),
                    (abs(k) * a if abs(k) * a != val else val + 1, "Simplify |x − a|/(x − a) to ±1 first.")],
                   sub="one_sided_limits", tags=["limits", "one-sided", "absolute-value"],
                   why=f"From the {side}, x − {a} is {'negative' if side == 'left' else 'positive'}, so "
                       f"|x − {a}|/(x − {a}) = {'−1' if side == 'left' else '1'} and the limit is {m(val)}.")
    side = rng.choice(["left", "right"])
    val = -2 * a if side == "left" else 2 * a
    return num(rng, f"What is the limit of (x² − {a * a}) / |x − {a}| as x approaches {a} from the {side}?", val,
               [(-val, "Check the sign of x − " + str(a) + " on that side."), (0, "Factor the numerator before substituting."),
                (a if side == "right" else -a, "x² − a² = (x − a)(x + a), and x + a tends to 2a.")],
               sub="one_sided_limits", tags=["limits", "one-sided", "absolute-value"],
               why=f"x² − {a * a} = (x − {a})(x + {a}). From the {side}, (x − {a})/|x − {a}| = "
                   f"{'−1' if side == 'left' else '1'}, so the limit is {'−' if side == 'left' else ''}({a} + {a}) = {m(val)}.")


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
                   [(p + q, "Apply the constant multiples as well."), (a * p - b * q, "Keep the sign of the second term."),
                    (a * p, "Include the g(x) term.")],
                   sub="limit_laws", tags=["limits", "properties"],
                   why=f"Limits of sums and constant multiples can be taken term by term: {joined(term(a, f'({m(p)})'), term(b, f'({m(q)})'))} = {m(val)}.")
    if d == "medium":
        if rng.random() < 0.5:
            a = nz(rng, -5, 5)
            val = p * q + a
            return num(rng, given + f"What is the limit of f(x)·g(x) {sg(a)} as x approaches {m(c)}?", val,
                       [(p + q + a, "The limit of a product is the product of the limits."), (p * q, "Include the constant term."),
                        (p * q - a, "Keep the sign of the constant.")],
                       sub="limit_laws", tags=["limits", "properties"],
                       why=f"The limit of a product is the product of the limits: ({m(p)})({m(q)}) {sg(a)} = {m(val)}.")
        val = F(p, q)
        return num(rng, given + f"What is the limit of f(x) / g(x) as x approaches {m(c)}?", val,
                   [(F(q, p), "Divide the limit of f by the limit of g."), (p - q, "The limit of a quotient is the quotient of the limits."),
                    (p * q, "Divide, do not multiply.")],
                   sub="limit_laws", tags=["limits", "properties"],
                   why=f"Because the limit of g is not 0, the limit of the quotient is {m(p)}/{m(q)} = {m(val)}.")
    k = q + nz(rng, 1, 4) * rng.choice([-1, 1])
    val = F(p * p, q - k)
    return num(rng, given + f"What is the limit of [f(x)]² / {'(' * bool(k)}{joined('g(x)', m(-k))}{')' * bool(k)} as x approaches {m(c)}?", val,
               [(F(p, q - k), "Square the limit of f."), (F(p * p, q + k) if q + k else p * p, "Keep the sign in the denominator."),
                (F(2 * p, q - k), "[f(x)]² tends to the square of the limit, not twice the limit.")],
               sub="limit_laws", tags=["limits", "properties"],
               why=f"Powers, differences and quotients of limits behave as expected when the denominator's limit is "
                   f"not 0: ({m(p)})² / ({joined(m(q), m(-k))}) = {m(val)}.")


def lim_squeeze(rng, d):
    """The squeeze theorem."""
    c, L = nz(rng, -4, 5), nz(rng, -6, 8)
    if d == "easy":
        shift = f"(x {sg(-c)})²"
        return num(rng, f"Suppose {m(L)} − {shift} ≤ f(x) ≤ {m(L)} + {shift} for all x. What is the limit of f(x) "
                        f"as x approaches {m(c)}?", L,
                   [(c, "That is where the limit is taken, not its value."), (0, "Both bounds approach the same non-zero number." if L else "Evaluate the bounds at the point."),
                    (L + 1, "Both bounds approach the same value.")],
                   sub="squeeze_theorem", tags=["limits", "squeeze"],
                   why=f"Both bounds tend to {m(L)} as x approaches {m(c)}, so f(x), trapped between them, must tend to "
                       f"{m(L)} as well (squeeze theorem).")
    if d == "medium":
        n, trig = rng.choice([2, 4]), rng.choice(["sin", "cos"])
        inner = rng.choice(["1/x", "1/x²", "π/x"])
        return num(rng, f"What is the limit of {m(L)} + x{sup(n)}·{trig}({inner}) as x approaches 0?", L,
                   [(L + 1, f"{trig}({inner}) does not settle at 1; it oscillates, but x{sup(n)} forces the product to 0."),
                    (L - 1, f"The product x{sup(n)}·{trig}({inner}) tends to 0."), (0, "The constant term remains." if L else "Check the constant term.")],
                   sub="squeeze_theorem", tags=["limits", "squeeze"],
                   why=f"Since −1 ≤ {trig}({inner}) ≤ 1, the product lies between −x{sup(n)} and x{sup(n)}, both of which "
                       f"tend to 0. So the limit is {m(L)}.")
    a = rng.randint(1, 6)
    return num(rng, f"Suppose {2 * a}x ≤ f(x) ≤ x² + {a * a} for all x. What is the limit of f(x) as x approaches {a}?",
               2 * a * a,
               [(2 * a, "Evaluate the bounds at x = " + str(a) + "."), (a * a, "Both bounds equal 2a² at the point."),
                (0, "The bounds meet at a non-zero value.")],
               sub="squeeze_theorem", tags=["limits", "squeeze"],
               why=f"At x = {a} both bounds equal {2 * a * a}: {2 * a}({a}) = {2 * a * a} and {a}² + {a * a} = {2 * a * a}. "
                   f"By the squeeze theorem the limit is {2 * a * a}.")


def lim_continuity_k(rng, d):
    """Choosing a constant that makes a function continuous."""
    c = nz(rng, -4, 5)
    if d == "easy":
        mm, b = nz(rng, 2, 5), nz(rng, -6, 6)
        k = (mm - 1) * c + b
        return num(rng, f"Let f(x) = x + k for x < {m(c)} and f(x) = {poly([mm, b])} for x ≥ {m(c)}. For what value "
                        f"of k is f continuous at x = {m(c)}?", k,
                   [(mm * c + b, "That is the value f must take, not k."), (b, "Set the two pieces equal at the boundary."),
                    (k + 2 * c if c else k + 2, "Set " + m(c) + " + k equal to the other piece's value there.")],
                   sub="continuity", tags=["continuity", "piecewise"],
                   why=f"The pieces must agree at x = {m(c)}: {m(c)} + k = {mm}({m(c)}) {sg(b)} = {m(mm * c + b)}, so k = {m(k)}.")
    if d == "medium":
        c = rng.randint(1, 4) * rng.choice([-1, 1])
        k, dd = nz(rng, -5, 5), nz(rng, -6, 6)
        b = c * c + dd - k * c
        return num(rng, f"Let f(x) = kx {sg(b)} for x < {m(c)} and f(x) = x² {sg(dd)} for x ≥ {m(c)}. For what value "
                        f"of k is f continuous at x = {m(c)}?", k,
                   [(c * c + dd, "That is the value f must take, not k."), (-k, "Check the sign when solving for k."),
                    (2 * c, "That would match the slopes; continuity only needs the values to match.")],
                   sub="continuity", tags=["continuity", "piecewise"],
                   why=f"Both pieces must give the same value at x = {m(c)}: k({m(c)}) {sg(b)} = ({m(c)})² {sg(dd)} = "
                       f"{m(c * c + dd)}, so k = {m(k)}.")
    a, r = rng.randint(1, 6), nz(rng, -6, 6)
    while r == a:
        r = nz(rng, -6, 6)
    top = poly([1, -(a + r), a * r])
    return num(rng, f"Let f(x) = ({top}) / (x − {a}) for x ≠ {a}, and f({a}) = k. For what value of k is f "
                    f"continuous at x = {a}?", a - r,
               [(0, "The numerator is 0 at that point, but the limit of the quotient is not."), (a + r, "The numerator factors as (x − " + str(a) + ")(x " + sg(-r) + ")."),
                (r - a, "Substitute x = " + str(a) + " into the remaining factor.")],
               sub="removable_discontinuity", tags=["continuity", "removable"],
               why=f"{top} = (x − {a})(x {sg(-r)}), so for x ≠ {a} the function equals x {sg(-r)}, which tends to "
                   f"{m(a - r)}. Setting k = {m(a - r)} removes the discontinuity.")


def lim_vertical(rng, d):
    """Infinite limits and vertical asymptotes."""
    c = nz(rng, -6, 6)
    if d == "easy":
        a, b = nz(rng, -5, 5), nz(rng, -7, 7)
        while a * c + b == 0:
            b += 1
        return text(rng, f"Where does the graph of f(x) = ({poly([a, b])}) / (x {sg(-c)}) have a vertical asymptote?",
                    f"x = {m(c)}",
                    [(f"x = {m(-c)}", "The denominator is zero when x = " + m(c) + "."), (f"y = {m(a)}", "That is the horizontal asymptote."),
                     (f"x = {m(F(-b, a))}", "That is where the numerator is zero: an x-intercept.")],
                    sub="vertical_asymptotes", tags=["limits", "asymptotes"],
                    why=f"The denominator is 0 at x = {m(c)} while the numerator is not, so the function is unbounded there.")
    if d == "medium":
        k = nz(rng, -7, 7)
        side = rng.choice(["left", "right"])
        pos = (k > 0) == (side == "right")
        return text(rng, f"What is the limit of {m(k)} / (x {sg(-c)}) as x approaches {m(c)} from the {side}?",
                    "∞" if pos else "−∞",
                    [("−∞" if pos else "∞", "Check the signs of the numerator and of x " + sg(-c) + " on that side."),
                     ("0", "The denominator tends to 0, so the quotient grows without bound."),
                     (m(k), "The denominator tends to 0, not 1.")],
                    sub="infinite_limits", tags=["limits", "infinite"],
                    why=f"From the {side}, x {sg(-c)} is a small {'negative' if side == 'left' else 'positive'} number, "
                        f"and the numerator is {'positive' if k > 0 else 'negative'}, so the quotient tends to "
                        f"{'∞' if pos else '−∞'}.")
    a, b, c = rng.sample([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6], 3)
    top, bot = poly([1, -(a + b), a * b]), poly([1, -(a + c), a * c])
    return text(rng, f"Which statement describes the graph of f(x) = ({top}) / ({bot})?",
                f"It has a hole at x = {m(a)} and a vertical asymptote at x = {m(c)}",
                [(f"It has vertical asymptotes at x = {m(a)} and x = {m(c)}", "A factor common to top and bottom gives a hole, not an asymptote."),
                 (f"It has a hole at x = {m(c)} and a vertical asymptote at x = {m(a)}", "The common factor, x " + sg(-a) + ", marks the hole."),
                 (f"It has vertical asymptotes at x = {m(a)} and x = {m(b)}", "Asymptotes come from zeros of the denominator.")],
                sub="vertical_asymptotes", tags=["limits", "asymptotes", "removable"],
                why=f"f(x) = (x {sg(-a)})(x {sg(-b)}) / ((x {sg(-a)})(x {sg(-c)})). The common factor gives a hole at "
                    f"x = {m(a)}; the remaining zero of the denominator gives an asymptote at x = {m(c)}.")


def lim_growth(rng, d):
    """Limits at infinity with exponentials and logarithms."""
    p, q, a, b = nz(rng, -6, 6), nz(rng, 2, 7), nz(rng, -8, 8), nz(rng, -8, 8)
    expr = f"({coef(p, 'eˣ')} {sg(a)}) / ({coef(q, 'eˣ')} {sg(b)})"
    if d == "easy":
        return num(rng, f"What is the limit of {expr} as x approaches ∞?", F(p, q),
                   [(F(a, b), "That is the limit as x approaches −∞."), (0, "Numerator and denominator grow at the same rate."),
                    (F(q, p), "Divide the numerator's leading coefficient by the denominator's.")],
                   sub="limits_at_infinity", tags=["limits", "infinity", "exponential"],
                   why=f"Divide top and bottom by eˣ: the constants vanish and the limit is {m(p)}/{q} = {m(F(p, q))}.")
    if d == "medium":
        n, k = rng.randint(2, 9), rng.randint(2, 9)
        top, bot, ans, why = rng.choice([
            (f"{k}x{sup(n)}", "eˣ", "0", "Exponential functions grow faster than any power of x."),
            ("eˣ", f"{k}x{sup(n)}", "∞", "Exponential functions grow faster than any power of x."),
            (f"{k} ln x", f"x{sup(n) if n < 4 else ''}", "0", "Logarithms grow more slowly than any positive power of x."),
            (f"x{sup(n) if n < 4 else ''}", f"{k} ln x", "∞", "Any positive power of x grows faster than a logarithm."),
            (f"{k} ln x", "eˣ", "0", "A logarithm grows far more slowly than an exponential.")])
        return text(rng, f"What is the limit of ({top}) / ({bot}) as x approaches ∞?", ans,
                    [(o, "Compare how fast the numerator and denominator grow.") for o in ("0", "∞", "1", str(k)) if o != ans],
                    sub="growth_rates", tags=["limits", "infinity", "growth"], why=why)
    return num(rng, f"What is the limit of {expr} as x approaches −∞?", F(a, b),
               [(F(p, q), "That is the limit as x approaches ∞."), (0, "The constants remain when eˣ tends to 0."),
                (F(b, a), "Divide the numerator's constant by the denominator's.")],
               sub="limits_at_infinity", tags=["limits", "infinity", "exponential"],
               why=f"As x approaches −∞, eˣ tends to 0, leaving {m(a)}/{m(b)} = {m(F(a, b))}.")


# --------------------------------------------------------------------------- Unit 2: the derivative

def dv_differentiable(rng, d):
    """Where a function is, and is not, differentiable."""
    c = nz(rng, -5, 6)
    if d == "easy":
        k, b = nz(rng, 2, 5), nz(rng, -6, 6)
        return num(rng, f"At what value of x is f(x) = {k}|x {sg(-c)}| {sg(b)} not differentiable?", c,
                   [(-c, "The corner is where the expression inside the absolute value is zero."), (b, "That is the value of f at the corner."),
                    (0, "The corner has been shifted away from 0." if c else "Check where the inside is zero.")],
                   sub="differentiability", tags=["derivative", "differentiability"],
                   why=f"The graph has a corner where x {sg(-c)} = 0, that is at x = {m(c)}: the slopes on the two sides "
                       f"are {m(-k)} and {m(k)}.")
    c = rng.randint(1, 5) * rng.choice([-1, 1])
    p = nz(rng, -6, 6)
    stem = (f"Let f(x) = x² {sg(p)} for x ≤ {m(c)} and f(x) = ax + b for x > {m(c)}. If f is differentiable at "
            f"x = {m(c)}, ")
    if d == "medium":
        return num(rng, stem + "what is the value of a?", 2 * c,
                   [(c, "The slope of x² is 2x."), (c * c + p, "That is the value of f at the point, not its slope."),
                    (2, "Evaluate the derivative 2x at the point.")],
                   sub="differentiability", tags=["derivative", "differentiability", "piecewise"],
                   why=f"The slopes must match: the derivative of x² {sg(p)} at x = {m(c)} is 2({m(c)}) = {m(2 * c)}, so a = {m(2 * c)}.")
    b = p - c * c
    return num(rng, stem + "what is the value of b?", b,
               [(c * c + p, "That is the value of f at the point; solve ac + b for b."), (p, "Use a = " + m(2 * c) + " and match the values at the point."),
                (p - 2 * c * c, "b = f(c) − ac, with f(c) = c² + p.")],
               sub="differentiability", tags=["derivative", "differentiability", "piecewise"],
               why=f"Matching slopes gives a = {m(2 * c)}. Matching values: {m(2 * c)}({m(c)}) + b = {m(c * c + p)}, so b = {m(b)}.")


def dv_product_quotient(rng, d):
    """Product and quotient rules."""
    a, b, c, e = nz(rng, -4, 5), nz(rng, -5, 5), nz(rng, -4, 4), nz(rng, -5, 6)
    x0 = rng.randint(-2, 3)
    if d == "easy":
        val = a * (c * x0 + e) + c * (a * x0 + b)
        return num(rng, f"Let f(x) = ({poly([a, b])})({poly([c, e])}). What is f′({m(x0)})?", val,
                   [(a * c, "That multiplies the two derivatives; use the product rule."),
                    ((a * x0 + b) * (c * x0 + e), "That is f(" + m(x0) + "), not the derivative."),
                    (a * (c * x0 + e), "The product rule has two terms.")],
                   sub="product_rule", tags=["derivative", "product-rule"],
                   why=f"f′(x) = {term(a, f'({poly([c, e])})')} + ({poly([a, b])})({m(c)}). At x = {m(x0)}: "
                       f"{m(a * (c * x0 + e))} + ({m(c * (a * x0 + b))}) = {m(val)}.")
    if d == "medium":
        while c * x0 + e == 0 or a * e - b * c == 0:
            e += 1
        val = F(a * e - b * c, (c * x0 + e) ** 2)
        return num(rng, f"Let f(x) = ({poly([a, b])}) / ({poly([c, e])}). What is f′({m(x0)})?", val,
                   [(-val, "The quotient rule is (low·d(high) − high·d(low)) / low²."), (F(a, c), "That divides the two derivatives; use the quotient rule."),
                    (F(a * e - b * c, c * x0 + e), "Square the denominator.")],
                   sub="quotient_rule", tags=["derivative", "quotient-rule"],
                   why=f"f′(x) = [{term(a, f'({poly([c, e])})')} − ({poly([a, b])})({m(c)})] / ({poly([c, e])})² = "
                       f"{m(a * e - b * c)} / ({poly([c, e])})². At x = {m(x0)} this is {m(val)}.")
    n, k = rng.randint(2, 5), rng.randint(2, 6)
    g, dg, sign = rng.choice([("sin x", "cos x", "+"), ("eˣ", "eˣ", "+"), ("cos x", "sin x", "−"), ("ln x", None, "+")])
    low = f"x{sup(n - 1)}" if n > 2 else "x"
    term1 = f"{k * n}{low}·{g}"
    term2 = f"{k}{low}" if dg is None else f"{k}x{sup(n)}·{dg}"
    right = f"{term1} {sign} {term2}"
    both = (f"{k * n}" + ("" if n == 2 else "x" if n == 3 else f"x{sup(n - 2)}")) if dg is None else \
        f"{'−' if sign == '−' else ''}{k * n}{low}·{dg}"
    return text(rng, f"What is the derivative of f(x) = {k}x{sup(n)}·{g}?", right,
                [(both, "That multiplies the two derivatives; the product rule adds two terms."),
                 (f"{term1} {'+' if sign == '−' else '−'} {term2}", "Check the sign of the second term."),
                 (f"{k}x{sup(n)}·{g} {sign} {term2}", "Differentiate the power in the first term.")],
                sub="product_rule", tags=["derivative", "product-rule"],
                why=f"Product rule: (first)′(second) + (first)(second)′ = {right}.")


# --------------------------------------------------------------------------- Unit 3: inverse trigonometric functions

def ch_inverse_trig(rng, d):
    """Derivatives of inverse trigonometric functions."""
    k = rng.randint(2, 7)
    if d == "easy":
        fn = rng.choice(["arctan", "arcsin"])
        return num(rng, f"Let f(x) = {fn}({k}x). What is f′(0)?", k,
                   [(1, "Apply the chain rule: multiply by the derivative of " + str(k) + "x."), (0, f"{fn}(0) = 0, but its derivative there is not 0."),
                    (F(1, k), "Multiply by the inner derivative, do not divide.")],
                   sub="inverse_trig_derivatives", tags=["derivative", "inverse-trig"],
                   why=(f"d/dx arctan(u) = u′/(1 + u²)" if fn == "arctan" else "d/dx arcsin(u) = u′/√(1 − u²)")
                       + f". With u = {k}x and x = 0 this is {k}/1 = {k}.")
    if d == "medium":
        if rng.random() < 0.5:
            return text(rng, f"What is the derivative of f(x) = arctan({k}x)?", f"{k} / (1 + {k * k}x²)",
                        [(f"1 / (1 + {k * k}x²)", "Multiply by the derivative of the inside, " + str(k) + "."),
                         (f"{k} / (1 + {k}x²)", "Square the whole inside: (" + str(k) + "x)² = " + str(k * k) + "x²."),
                         (f"{k} / √(1 − {k * k}x²)", "That is the form for arcsin.")],
                        sub="inverse_trig_derivatives", tags=["derivative", "inverse-trig"],
                        why=f"d/dx arctan(u) = u′/(1 + u²) with u = {k}x gives {k}/(1 + {k * k}x²).")
        return text(rng, f"What is the derivative of f(x) = arcsin({k}x)?", f"{k} / √(1 − {k * k}x²)",
                    [(f"1 / √(1 − {k * k}x²)", "Multiply by the derivative of the inside, " + str(k) + "."),
                     (f"{k} / √(1 − {k}x²)", "Square the whole inside: (" + str(k) + "x)² = " + str(k * k) + "x²."),
                     (f"{k} / (1 + {k * k}x²)", "That is the form for arctan.")],
                    sub="inverse_trig_derivatives", tags=["derivative", "inverse-trig"],
                    why=f"d/dx arcsin(u) = u′/√(1 − u²) with u = {k}x gives {k}/√(1 − {k * k}x²).")
    a = rng.randint(1, 4)
    val = F(k, 1 + k * k * a * a)
    return num(rng, f"Let f(x) = arctan({k}x). What is f′({a})?", val,
               [(F(1, 1 + k * k * a * a), "Multiply by the derivative of the inside."), (F(k, 1 + k * a * a), "Square the whole inside, (" + str(k) + "·" + str(a) + ")²."),
                (F(k, 1 + k * a), "The denominator is 1 + u², with u = " + str(k * a) + ".")],
               sub="inverse_trig_derivatives", tags=["derivative", "inverse-trig"],
               why=f"f′(x) = {k}/(1 + {k * k}x²), so f′({a}) = {k}/(1 + {k * k * a * a}) = {m(val)}.")


# --------------------------------------------------------------------------- Unit 4: contextual applications

CONTEXTS = [("W", "the volume of water in a tank", "liters", "minutes"), ("P", "the population of a town", "people", "years"),
            ("T", "the temperature of a cup of coffee", "degrees Celsius", "minutes"), ("C", "the cost of producing a batch", "dollars", "hours"),
            ("H", "the height of a plant", "centimeters", "weeks"), ("M", "the mass of a sample", "grams", "days"),
            ("D", "the depth of snow on a roof", "inches", "hours"), ("A", "the amount of a drug in the bloodstream", "milligrams", "hours")]


def ca_interpret(rng, d):
    """Interpreting a derivative in context."""
    f, what, unit, tunit = rng.choice(CONTEXTS)
    a, v = rng.randint(2, 12), rng.randint(2, 15)
    stem = f"The function {f}(t) gives {what}, in {unit}, t {tunit} after measurements begin. "
    one = tunit.rstrip("s")
    if d == "easy":
        neg = rng.random() < 0.5
        return text(rng, stem + f"What does {f}′({a}) = {'−' if neg else ''}{v} mean?",
                    f"At t = {a} {tunit}, it is {'decreasing' if neg else 'increasing'} at {v} {unit} per {one}",
                    [(f"At t = {a} {tunit}, it equals {v} {unit}", f"That would be a statement about {f}({a}), not its derivative."),
                     (f"At t = {a} {tunit}, it is {'increasing' if neg else 'decreasing'} at {v} {unit} per {one}", "A negative derivative means decreasing; a positive one means increasing."),
                     (f"Over the first {a} {tunit}, it changed by {v} {unit} in total", "A derivative is an instantaneous rate, not a total change.")],
                    sub="derivative_meaning", tags=["derivative", "context"],
                    why=f"{f}′({a}) is the instantaneous rate of change at t = {a}: {v} {unit} per {one}, "
                        f"{'downward' if neg else 'upward'}.")
    if d == "medium":
        which = rng.choice(["first", "second"])
        right = f"{unit} per {one}" if which == "first" else f"{unit} per {one} per {one}"
        return text(rng, stem + f"What are the units of {f}{'′' if which == 'first' else '″'}(t)?", _cap(right),
                    [(_cap(o), "A derivative's units are the output units divided by the input units, once per differentiation.")
                     for o in (unit, f"{unit} per {one}", f"{unit} per {one} per {one}", f"{unit} times {tunit}") if o != right][:3],
                    sub="derivative_units", tags=["derivative", "units"],
                    why=f"Each differentiation with respect to t divides the units by {tunit}: {right}.")
    up, slowing = rng.random() < 0.5, rng.random() < 0.5
    right = f"It is {'increasing' if up else 'decreasing'}, and its rate of change is {'falling' if slowing else 'rising'}"
    opts = [f"It is {i}, and its rate of change is {r}" for i in ("increasing", "decreasing") for r in ("falling", "rising")]
    return text(rng, stem + f"At t = {a}, {f}′(t) is {'positive' if up else 'negative'} and {f}″(t) is "
                            f"{'negative' if slowing else 'positive'}. Which statement describes the quantity at that time?",
                right, [(o, f"The sign of {f}′ says whether the quantity rises or falls; the sign of {f}″ says whether "
                            f"that rate is rising or falling.") for o in opts if o != right],
                sub="derivative_meaning", tags=["derivative", "context", "second-derivative"],
                why=f"{f}′ {'> 0' if up else '< 0'} means the quantity is {'increasing' if up else 'decreasing'}; "
                    f"{f}″ {'< 0' if slowing else '> 0'} means {f}′ itself is {'falling' if slowing else 'rising'}.")


def _cap(s):
    return s[0].upper() + s[1:]


def ca_related_shapes(rng, d):
    """Related rates with squares, cubes and moving objects."""
    s, k = rng.randint(2, 12), rng.randint(2, 6)
    if d == "easy":
        return num(rng, f"The side of a square grows at {k} centimeters per second. How fast is its area increasing, "
                        f"in square centimeters per second, when the side is {s} centimeters long?", 2 * s * k,
                   [(s * k, "dA/dt = 2s·(ds/dt); keep the factor of 2."), (s * s * k, "Differentiate s² to get 2s."),
                    (2 * k, "Multiply by the current side length.")],
                   sub="related_rates", tags=["related-rates"],
                   why=f"A = s², so dA/dt = 2s·(ds/dt) = 2({s})({k}) = {2 * s * k}.")
    if d == "medium":
        return num(rng, f"Each edge of a cube grows at {k} centimeters per second. How fast is its volume increasing, "
                        f"in cubic centimeters per second, when each edge is {s} centimeters long?", 3 * s * s * k,
                   [(s * s * k, "dV/dt = 3s²·(ds/dt); keep the factor of 3."), (3 * s * k, "The edge is squared: 3s²."),
                    (s ** 3 * k, "Differentiate s³ to get 3s².")],
                   sub="related_rates", tags=["related-rates"],
                   why=f"V = s³, so dV/dt = 3s²·(ds/dt) = 3({s * s})({k}) = {3 * s * s * k}.")
    u, v = rng.choice([(30, 40), (20, 10), (40, 30), (10, 30), (50, 25), (15, 20), (5, 10), (25, 50)])
    t = rng.choice([1, 2, 3])
    val = F(3 * u + 4 * v, 5)
    return num(rng, f"Car A travels east at {u} miles per hour and car B travels north at {v} miles per hour, both "
                    f"away from the same intersection. At a certain moment car A is {3 * t} miles and car B is "
                    f"{4 * t} miles from the intersection. How fast is the distance between them increasing at that "
                    f"moment, in miles per hour?", val,
               [(u + v, "The distance is a hypotenuse; speeds do not simply add."), (F(4 * u + 3 * v, 5), "Pair each car's distance with its own speed."),
                (round((u * u + v * v) ** 0.5), "That would be right only if the distances were in the same ratio as the speeds.")],
               sub="related_rates", tags=["related-rates"],
               why=f"z² = x² + y² gives z(dz/dt) = x(dx/dt) + y(dy/dt). With x = {3 * t}, y = {4 * t}, z = {5 * t}: "
                   f"dz/dt = ({3 * t}·{u} + {4 * t}·{v})/{5 * t} = {m(val)}.")


RELATIONS = [("the area A of a circle of radius r", "A = πr²", "dA/dt = 2πr·(dr/dt)", ["dA/dt = πr²·(dr/dt)", "dA/dt = 2π·(dr/dt)", "dA/dt = 2πr"], "easy"),
             ("the area A of a square of side s", "A = s²", "dA/dt = 2s·(ds/dt)", ["dA/dt = s²·(ds/dt)", "dA/dt = 2·(ds/dt)", "dA/dt = 2s"], "easy"),
             ("the circumference C of a circle of radius r", "C = 2πr", "dC/dt = 2π·(dr/dt)", ["dC/dt = 2πr·(dr/dt)", "dC/dt = 2π", "dC/dt = πr²·(dr/dt)"], "easy"),
             ("the volume V of a cube of edge s", "V = s³", "dV/dt = 3s²·(ds/dt)", ["dV/dt = s³·(ds/dt)", "dV/dt = 3s²", "dV/dt = 3s·(ds/dt)"], "medium"),
             ("the volume V of a sphere of radius r", "V = (4/3)πr³", "dV/dt = 4πr²·(dr/dt)", ["dV/dt = (4/3)πr²·(dr/dt)", "dV/dt = 4πr²", "dV/dt = 4πr³·(dr/dt)"], "medium"),
             ("the distances x and y of a ladder's base and top from a corner, for a ladder of fixed length L", "x² + y² = L²",
              "x·(dx/dt) + y·(dy/dt) = 0", ["x·(dx/dt) + y·(dy/dt) = L", "(dx/dt)² + (dy/dt)² = 0", "x·(dy/dt) + y·(dx/dt) = 0"], "medium"),
             ("the volume V of water of depth h in a cylinder of fixed radius R", "V = πR²h", "dV/dt = πR²·(dh/dt)",
              ["dV/dt = 2πRh·(dh/dt)", "dV/dt = πR²h·(dh/dt)", "dV/dt = 2πR·(dh/dt)"], "hard"),
             ("the area A of a rectangle whose length x and width y both change", "A = xy", "dA/dt = x·(dy/dt) + y·(dx/dt)",
              ["dA/dt = (dx/dt)·(dy/dt)", "dA/dt = x·(dx/dt) + y·(dy/dt)", "dA/dt = xy·(dx/dt)·(dy/dt)"], "hard"),
             ("the volume V of a cone whose height h always equals its radius", "V = (1/3)πh³", "dV/dt = πh²·(dh/dt)",
              ["dV/dt = (1/3)πh²·(dh/dt)", "dV/dt = πh³·(dh/dt)", "dV/dt = πh²"], "hard"),
             ("the angle θ of elevation to a balloon at height h, seen from a point a fixed distance D away", "tan θ = h/D",
              "sec²θ·(dθ/dt) = (1/D)·(dh/dt)", ["dθ/dt = (1/D)·(dh/dt)", "sec²θ = (1/D)·(dh/dt)", "tan θ·(dθ/dt) = (1/D)·(dh/dt)"], "hard")]


def ca_related_setup(rng, d):
    """Setting up a related-rates equation."""
    what, eq, right, wrong, _ = rng.choice([r for r in RELATIONS if r[4] == d])
    lead = rng.choice(["Differentiating with respect to time t, which equation relates the rates of change?",
                       "Which equation results from differentiating both sides with respect to time t?"])
    return text(rng, f"A related-rates problem involves {what}, linked by {eq}. {lead}", right,
                [(w, "Differentiate every changing quantity with respect to t, using the chain rule.") for w in wrong],
                sub="related_rates_setup", tags=["related-rates", "setup"],
                why=f"Differentiating {eq} with respect to t, with the chain rule on each changing quantity, gives {right}.")


def ca_lhopital_forms(rng, d):
    """L'Hôpital's rule beyond the simplest cases."""
    a, b = rng.randint(2, 7), rng.randint(2, 6)
    if d == "easy":
        n, mm = rng.sample(range(2, 9), 2)
        return num(rng, f"What is the limit of (x{sup(n)} − 1) / (x{sup(mm)} − 1) as x approaches 1?", F(n, mm),
                   [(1, "Both top and bottom tend to 0, but their ratio does not tend to 1."), (0, "The form 0/0 is indeterminate; apply L'Hôpital's rule."),
                    (F(mm, n), "Differentiate the numerator for the top and the denominator for the bottom.")],
                   sub="lhopital", tags=["limits", "lhopital"],
                   why=f"The form is 0/0. Differentiating top and bottom gives {n}x{sup(n - 1)} / ({mm}x{sup(mm - 1)}), "
                       f"which tends to {n}/{mm} = {m(F(n, mm))}.")
    if d == "medium":
        val = F(a * a, 2 * b)
        return num(rng, f"What is the limit of ({ekx(a)} − 1 − {a}x) / ({b}x²) as x approaches 0?", val,
                   [(F(a, b), "The form is still 0/0 after one step; apply the rule again."), (0, "Apply L'Hôpital's rule twice."),
                    (F(a * a, b), "The second derivative of " + str(b) + "x² is " + str(2 * b) + ".")],
                   sub="lhopital", tags=["limits", "lhopital"],
                   why=f"Two applications of L'Hôpital's rule give {a * a}{ekx(a)} / {2 * b}, which tends to {m(val)}.")
    if rng.random() < 0.5:
        val = F(a * a, 2 * b)
        return num(rng, f"What is the limit of (1 − cos({a}x)) / ({b}x²) as x approaches 0?", val,
                   [(F(a, 2 * b), "Each differentiation of cos(" + str(a) + "x) brings out a factor of " + str(a) + "."), (0, "Apply L'Hôpital's rule twice."),
                    (F(a * a, b), "The second derivative of " + str(b) + "x² is " + str(2 * b) + ".")],
                   sub="lhopital", tags=["limits", "lhopital", "trig"],
                   why=f"Twice applying L'Hôpital's rule gives {a * a}cos({a}x) / {2 * b}, which tends to {m(val)}.")
    val = F(-a ** 3, 6)
    return num(rng, f"What is the limit of (sin({a}x) − {a}x) / x³ as x approaches 0?", val,
               [(-val, "The third derivative of sin(" + str(a) + "x) is −" + str(a ** 3) + "cos(" + str(a) + "x)."), (0, "Apply L'Hôpital's rule three times."),
                (F(-a, 6), "Each differentiation brings out another factor of " + str(a) + ".")],
               sub="lhopital", tags=["limits", "lhopital", "trig"],
               why=f"Three applications of L'Hôpital's rule give −{a ** 3}cos({a}x) / 6, which tends to {m(val)}.")


# --------------------------------------------------------------------------- Unit 5: analytical applications

def aa_critical(rng, d):
    """Critical points."""
    if d == "easy":
        a, h = nz(rng, -4, 4), nz(rng, -6, 6)
        b, c = -2 * a * h, nz(rng, -9, 9)
        return num(rng, f"At what value of x does f(x) = {poly([a, b, c])} have a critical point?", h,
                   [(-h, "Solve f′(x) = 0 carefully."), (c, "That is f(0), not a critical point."),
                    (2 * h, "f′(x) = " + poly([2 * a, b]) + "; set it equal to 0.")],
                   sub="critical_points", tags=["derivative", "critical-points"],
                   why=f"f′(x) = {poly([2 * a, b])} = 0 when x = {m(h)}.")
    if d == "medium":
        a, c = rng.randint(1, 5), nz(rng, -9, 9)
        return text(rng, f"What are the critical points of f(x) = {poly([1, 0, -3 * a * a, c])}?",
                    f"x = −{a} and x = {a}",
                    [(f"x = {a} only", "x² = " + str(a * a) + " has two solutions."), (f"x = −{3 * a * a} and x = {3 * a * a}", "Divide by 3 before taking the square root."),
                     ("x = 0 only", "Set f′(x) = 3x² − " + str(3 * a * a) + " equal to 0.")],
                    sub="critical_points", tags=["derivative", "critical-points"],
                    why=f"f′(x) = 3x² − {3 * a * a} = 3(x − {a})(x + {a}), which is 0 at x = ±{a}.")
    roots = rng.sample(range(-6, 7), 3)
    powers = [rng.choice([1, 2, 3]) for _ in roots]
    if all(p == 2 for p in powers):
        powers[0] = 1
    expr = "".join(f"(x {sg(-r)})" + (sup(p) if p > 1 else "") if r else "x" + (sup(p) if p > 1 else "")
                   for r, p in zip(roots, powers))
    count = sum(1 for p in powers if p % 2)
    return num(rng, f"The derivative of a function f is f′(x) = {expr}. At how many values of x does f have a local "
                    f"maximum or minimum?", count,
               [(3, "A factor raised to an even power does not change sign, so f has no extremum there."),
                (3 - count if 3 - count != count else 0, "Count the factors with odd powers."), (sum(powers), "Count sign changes of f′, not the degree.")],
               sub="critical_points", tags=["derivative", "extrema", "sign-analysis"], fmt=lambda v: str(int(v)),
               why=f"f′ changes sign only at zeros of odd multiplicity. {count} of the three factors "
                   f"{'has' if count == 1 else 'have'} an odd power, so f has {count} local extrem{'um' if count == 1 else 'a'}.")


def aa_second_test(rng, d):
    """The second derivative test and points of inflection."""
    c = nz(rng, -6, 7)
    if d == "easy":
        v = nz(rng, -9, 9)
        right = "A local minimum" if v > 0 else "A local maximum"
        return text(rng, f"A twice-differentiable function f has f′({m(c)}) = 0 and f″({m(c)}) = {m(v)}. What does f have "
                         f"at x = {m(c)}?", right,
                    [("A local maximum" if v > 0 else "A local minimum", "Concave up at a critical point means a minimum; concave down means a maximum."),
                     ("A point of inflection", "An inflection point needs f″ to change sign."),
                     ("Neither a maximum nor a minimum", "The second derivative test applies because f″ is not 0.")],
                    sub="second_derivative_test", tags=["derivative", "second-derivative-test"],
                    why=f"f′ = 0 and f″ {'> 0 (concave up)' if v > 0 else '< 0 (concave down)'} there, so the critical point "
                        f"is {right.lower()}.")
    if d == "medium":
        a, b, k = rng.randint(1, 5) * rng.choice([-1, 1]), nz(rng, -9, 9), nz(rng, -9, 9)
        return num(rng, f"At what value of x does the graph of f(x) = {poly([1, -3 * a, b, k])} have a point of "
                        f"inflection?", a,
                   [(-a, "Solve f″(x) = 6x " + sg(-6 * a) + " = 0."), (3 * a, "f″(x) = 6x " + sg(-6 * a) + ", not 2x " + sg(-6 * a) + "."),
                    (2 * a, "Set the second derivative, not the first, equal to 0.")],
                   sub="inflection_points", tags=["derivative", "concavity"],
                   why=f"f″(x) = 6x {sg(-6 * a)}, which is 0 and changes sign at x = {m(a)}.")
    a, b = rng.sample(range(-6, 7), 2)
    fa, fb = (f"(x {sg(-a)})" if a else "x"), (f"(x {sg(-b)})" if b else "x")
    return text(rng, f"The second derivative of a function f is f″(x) = {fa}{fb}². At which value or values of x does "
                     f"the graph of f have a point of inflection?", f"x = {m(a)} only",
                [(f"x = {m(a)} and x = {m(b)}", "The squared factor does not change sign, so concavity does not change there."),
                 (f"x = {m(b)} only", "The squared factor does not change sign."),
                 ("There are no points of inflection", "f″ changes sign where the unsquared factor is zero.")],
                sub="inflection_points", tags=["derivative", "concavity", "sign-analysis"],
                why=f"f″ changes sign at x = {m(a)} but not at x = {m(b)}, where the squared factor keeps the same sign "
                    f"on both sides.")


# --------------------------------------------------------------------------- Unit 6: integration

def in_accumulation(rng, d):
    """Accumulation functions and the first part of the Fundamental Theorem."""
    a = rng.randint(0, 3)
    co = [nz(rng, -4, 5), nz(rng, -6, 6), nz(rng, -7, 8)]
    f_t = poly(co, "t")
    if d == "easy":
        c = rng.randint(-3, 4)
        return num(rng, f"Let g(x) be the integral from {a} to x of ({f_t}) dt. What is g′({m(c)})?", _ev(co, c),
                   [(_ev(co, c) - _ev(co, a), "No subtraction is needed: g′(x) is the integrand evaluated at x."),
                    (2 * co[0] * c + co[1], "That differentiates the integrand; g′(x) = f(x)."), (_ev(co, a), "Evaluate at x = " + m(c) + ", not at the lower limit.")],
                   sub="accumulation_functions", tags=["integration", "ftc"],
                   why=f"By the Fundamental Theorem, g′(x) = {poly(co)}, so g′({m(c)}) = {m(_ev(co, c))}.")
    if d == "medium":
        c = rng.randint(1, 3)
        co2 = [nz(rng, -3, 4), nz(rng, -6, 7)]
        val = _ev(co2, c * c) * 2 * c
        return num(rng, f"Let g(x) be the integral from {a} to x² of ({poly(co2, 't')}) dt. What is g′({c})?", val,
                   [(_ev(co2, c * c), "Multiply by the derivative of the upper limit, 2x."), (_ev(co2, c) * 2 * c, "Evaluate the integrand at x², not x."),
                    (_ev(co2, c), "Use the chain rule: g′(x) = f(x²)·2x.")],
                   sub="accumulation_functions", tags=["integration", "ftc", "chain-rule"],
                   why=f"g′(x) = f(x²)·2x. At x = {c}: f({c * c}) = {m(_ev(co2, c * c))}, times {2 * c}, gives {m(val)}.")
    c, k = rng.randint(1, 3), rng.randint(2, 4)
    co2 = [nz(rng, -3, 4), nz(rng, -6, 7)]
    if rng.random() < 0.5:
        val = -_ev(co2, c)
        return num(rng, f"Let g(x) be the integral from x to {a + 5} of ({poly(co2, 't')}) dt. What is g′({c})?", val,
                   [(-val, "x is the lower limit, which reverses the sign."), (_ev(co2, a + 5) - _ev(co2, c), "g′(x) involves only the integrand at x."),
                    (co2[0], "g′(x) = −f(x), not f′(x).")],
                   sub="accumulation_functions", tags=["integration", "ftc"],
                   why=f"Swapping the limits changes the sign, so g′(x) = −({poly(co2)}), and g′({c}) = {m(val)}.")
    val = k * _ev(co2, k * c)
    return num(rng, f"Let g(x) be the integral from {a} to {k}x of ({poly(co2, 't')}) dt. What is g′({c})?", val,
               [(_ev(co2, k * c), "Multiply by the derivative of the upper limit, " + str(k) + "."), (k * _ev(co2, c), "Evaluate the integrand at " + str(k) + "x."),
                (_ev(co2, c), "Use the chain rule: g′(x) = f(" + str(k) + "x)·" + str(k) + ".")],
               sub="accumulation_functions", tags=["integration", "ftc", "chain-rule"],
               why=f"g′(x) = {k}·f({k}x). At x = {c}: {k}·f({k * c}) = {k}({m(_ev(co2, k * c))}) = {m(val)}.")


def in_usub_bounds(rng, d):
    """Substitution in definite integrals."""
    n, a, c = rng.randint(2, 5), rng.randint(2, 4), rng.randint(1, 6)
    if d == "easy":
        lo, hi = c, a * a + c
        right = f"The integral from {lo} to {hi} of u{sup(n)} du"
        return text(rng, f"Using the substitution u = x² + {c}, the integral from 0 to {a} of 2x(x² + {c}){sup(n)} dx "
                         f"becomes which integral?", right,
                    [(f"The integral from 0 to {a} of u{sup(n)} du", "Change the limits to values of u."),
                     (f"The integral from {lo} to {hi} of 2u{sup(n)} du", "du = 2x dx already accounts for the factor 2x."),
                     (f"The integral from 0 to {a * a} of u{sup(n)} du", "u = x² + " + str(c) + ", so add " + str(c) + " to each limit.")],
                    sub="substitution", tags=["integration", "substitution"],
                    why=f"du = 2x dx. When x = 0, u = {lo}; when x = {a}, u = {hi}. So the integral is ∫ u{sup(n)} du from {lo} to {hi}.")
    if d == "medium":
        n, k = rng.randint(1, 3), rng.randint(1, 4)
        val = F(k ** (n + 1), n + 1)
        upper = "e" if k == 1 else f"e{sup(k)}"
        return num(rng, f"What is the value of the integral from 1 to {upper} of (ln x){sup(n) if n > 1 else ''} / x dx?", val,
                   [(k ** (n + 1), "Divide by the new power, " + str(n + 1) + "."), (F(k ** n, n) if n > 1 else k, "Raise the power by one before dividing."),
                    (F(k ** (n + 1) - 1, n + 1), "The lower limit becomes u = ln 1 = 0, not 1.")],
                   sub="substitution", tags=["integration", "substitution", "logarithm"],
                   why=f"Let u = ln x, so du = dx/x. The limits become 0 and {k}, and ∫ u{sup(n) if n > 1 else ''} du = "
                       f"{k}{sup(n + 1)}/{n + 1} = {m(val)}.")
    k, lo = rng.randint(2, 5), rng.randint(0, 3)
    hi = lo + rng.randint(1, 4)
    big = k * rng.randint(2, 9) * rng.choice([-1, 1])
    return num(rng, f"Suppose the integral from {k * lo} to {k * hi} of f(u) du equals {m(big)}. What is the integral "
                    f"from {lo} to {hi} of f({k}x) dx?", F(big, k),
               [(big, "dx = du/" + str(k) + ", so a factor of 1/" + str(k) + " appears."), (big * k, "Divide by " + str(k) + ", do not multiply."),
                (F(big, k * k), "Only one factor of 1/" + str(k) + " comes from du = " + str(k) + " dx.")],
               sub="substitution", tags=["integration", "substitution"],
               why=f"Let u = {k}x, so du = {k} dx and the limits become {k * lo} and {k * hi}. The integral is "
                   f"(1/{k})({m(big)}) = {m(F(big, k))}.")


def _fx(fr, sym):
    """A rational coefficient on a symbol: '3x', 'x', '(3/2)x'."""
    fr = F(fr)
    if fr == 1:
        return sym
    return f"{fr.numerator}{sym}" if fr.denominator == 1 else f"({fr.numerator}/{fr.denominator}){sym}"


def in_antideriv_forms(rng, d):
    """Recognizing standard antiderivatives."""
    k, a = rng.randint(2, 9), rng.randint(2, 6)
    frac = m(F(k, a))
    if d == "easy":
        if rng.random() < 0.5:
            return text(rng, f"What is the indefinite integral of {k}{ekx(a)} dx?", f"{_fx(F(k, a), ekx(a))} + C",
                        [(f"{k}{ekx(a)} + C", "Divide by the coefficient of x in the exponent."), (f"{k * a}{ekx(a)} + C", "That is the derivative; integrate by dividing by " + str(a) + "."),
                         (f"{k}e^({a + 1}x)/{a + 1} + C", "The power rule does not apply to exponentials.")],
                        sub="antiderivative_forms", tags=["integration", "antiderivative"],
                        why=f"∫ e^(ax) dx = e^(ax)/a + C, so the answer is {_fx(F(k, a), ekx(a))} + C.")
        return text(rng, f"What is the indefinite integral of {k}/x dx, for x > 0?", f"{k} ln x + C",
                    [(f"−{k}/x² + C", "That is the derivative of " + str(k) + "/x."), (f"{k}x⁰ + C", "The power rule fails for x⁻¹; the antiderivative is a logarithm."),
                     (f"ln({k}x) + C", "The constant multiplies the logarithm.")],
                    sub="antiderivative_forms", tags=["integration", "antiderivative", "logarithm"],
                    why=f"∫ (1/x) dx = ln x + C for x > 0, so ∫ {k}/x dx = {k} ln x + C.")
    if d == "medium":
        fn, anti, sign = rng.choice([("cos", "sin", ""), ("sin", "cos", "−")])
        right = f"{sign}{_fx(F(k, a), anti + '(' + str(a) + 'x)')} + C"
        return text(rng, f"What is the indefinite integral of {k} {fn}({a}x) dx?", right,
                    [(f"{'−' if not sign else ''}{_fx(F(k, a), anti + '(' + str(a) + 'x)')} + C", "Check the sign: the derivative of cos is −sin."),
                     (f"{sign}{k * a} {anti}({a}x) + C", "Divide by " + str(a) + " rather than multiplying."),
                     (f"{sign}{k} {anti}({a}x) + C", "Divide by the coefficient of x.")],
                    sub="antiderivative_forms", tags=["integration", "antiderivative", "trig"],
                    why=f"Differentiating {right.replace(' + C', '')} gives {k} {fn}({a}x), by the chain rule.")
    form, right, wrong = rng.choice([
        (f"{k}/(1 + x²)", f"{k} arctan x + C", [f"{k} ln(1 + x²) + C", f"{k} arcsin x + C", f"−{k}/(1 + x²)² + C"]),
        (f"{k}/√(1 − x²)", f"{k} arcsin x + C", [f"{k} arctan x + C", f"{2 * k}√(1 − x²) + C", f"{k} ln√(1 − x²) + C"]),
        (f"{k} sec²({a}x)", f"{_fx(F(k, a), 'tan(' + str(a) + 'x)')} + C", [f"{k} tan({a}x) + C", f"{_fx(F(k, a), 'sec(' + str(a) + 'x)')} + C", f"{k * a} tan({a}x) + C"]),
        (f"{k}x/(x² + {a})", f"{_fx(F(k, 2), 'ln(x² + ' + str(a) + ')')} + C", [f"{k} ln(x² + {a}) + C", f"{k} arctan(x) + C", f"{_fx(F(k, 2), '(x² + ' + str(a) + ')²')} + C"])])
    return text(rng, f"What is the indefinite integral of {form} dx?", right,
                [(w, "Differentiate each option to see which gives the integrand.") for w in wrong],
                sub="antiderivative_forms", tags=["integration", "antiderivative"],
                why=f"Differentiating {right.replace(' + C', '')} returns {form}.")


# --------------------------------------------------------------------------- Unit 7: differential equations

MODELS = [("{y}", "the rate of change of {q} is proportional to {q} itself", "d{y}/dt = k{y}", ["d{y}/dt = kt", "d{y}/dt = k", "{y} = kt"], "easy"),
          ("{y}", "{q} changes at a constant rate", "d{y}/dt = k", ["d{y}/dt = k{y}", "d{y}/dt = kt", "{y} = k"], "easy"),
          ("{y}", "the rate of change of {q} is proportional to the time t elapsed", "d{y}/dt = kt", ["d{y}/dt = k{y}", "d{y}/dt = k", "d{y}/dt = k{y}t"], "easy"),
          ("{y}", "the rate of change of {q} is proportional to the square of {q}", "d{y}/dt = k{y}²", ["d{y}/dt = 2k{y}", "d{y}/dt = kt²", "d{y}/dt = k{y}"], "medium"),
          ("{y}", "the rate of change of {q} is inversely proportional to {q}", "d{y}/dt = k/{y}", ["d{y}/dt = k{y}", "d{y}/dt = −k{y}", "d{y}/dt = k/t"], "medium"),
          ("{y}", "the rate of change of {q} is proportional to the difference between {q} and a constant level A",
           "d{y}/dt = k({y} − A)", ["d{y}/dt = k{y} − A", "d{y}/dt = k{y}A", "d{y}/dt = kA"], "medium"),
          ("{y}", "the rate of change of {q} is proportional to the square root of {q}", "d{y}/dt = k√{y}", ["d{y}/dt = k{y}²", "d{y}/dt = k/√t", "d{y}/dt = √(k{y}t)"], "medium"),
          ("{y}", "the rate of change of {q} is proportional to the product of {q} and the amount by which a limit L exceeds it",
           "d{y}/dt = k{y}(L − {y})", ["d{y}/dt = k{y}L", "d{y}/dt = k(L − {y})", "d{y}/dt = k{y} − L"], "hard"),
          ("{y}", "{q} increases at a constant rate r while also decreasing at a rate proportional to {q}",
           "d{y}/dt = r − k{y}", ["d{y}/dt = r·k{y}", "d{y}/dt = k{y} − r", "d{y}/dt = (r − k){y}"], "hard"),
          ("{y}", "the rate of change of {q} is proportional to both {q} and the time t", "d{y}/dt = k{y}t", ["d{y}/dt = k({y} + t)", "d{y}/dt = k{y}/t", "d{y}/dt = k{y}"], "hard")]
QUANTITIES = [("P", "a population P"), ("M", "the mass M of a substance"), ("H", "the temperature H of an object"),
              ("V", "the volume V of water in a tank"), ("N", "the number N of people who have heard a rumor"),
              ("A", "the amount A of a drug in the body"), ("y", "a quantity y")]


def de_model(rng, d):
    """Writing a differential equation from a verbal description."""
    _, desc, right, wrong, _ = rng.choice([mod for mod in MODELS if mod[4] == d])
    y, q = rng.choice(QUANTITIES)
    short = y
    fill = lambda s: s.format(y=y, q=y)
    sentence = desc.format(y=y, q=y)
    return text(rng, f"Consider {q}, which varies with time t. Suppose {sentence}. Which differential equation, "
                     f"with k a constant, models this situation?", fill(right),
                [(fill(w), "Translate 'rate of change' as the derivative and 'proportional to' as k times.") for w in wrong],
                sub="de_modeling", tags=["differential-equations", "modeling"],
                why=f"'Rate of change of {short}' is d{y}/dt, and the description gives its right-hand side: {fill(right)}.")


# --------------------------------------------------------------------------- Unit 8: applications of integration

def ia_cross_section(rng, d):
    """Volumes with known cross sections and washers."""
    k, a = rng.randint(1, 4), rng.randint(1, 4)
    if d == "easy":
        val = F(k * k * a ** 3, 3)
        return num(rng, f"The base of a solid is the region between the line y = {coef(k, 'x')} and the x-axis, from "
                        f"x = 0 to x = {a}. Each cross section perpendicular to the x-axis is a square whose side "
                        f"lies in the base. What is the volume of the solid?", val,
                   [(F(k * a * a, 2), "That is the area of the base; integrate the area of each square."), (F(k * a ** 3, 3), "The square has side " + coef(k, 'x') + ", so its area is " + str(k * k) + "x².")
                    if k > 1 else (F(a ** 3, 2), "∫ x² dx = x³/3, not x³/2."), (k * k * a ** 3, "∫ x² dx = x³/3.")],
                   sub="volume_cross_sections", tags=["integration", "volume"],
                   why=f"Each square has area ({coef(k, 'x')})² = {coef(k * k, 'x²')}. V = ∫ {coef(k * k, 'x²')} dx from 0 to {a} = "
                       f"{'' if k == 1 else f'{k * k}·'}{a}³/3 = {m(val)}.")
    if d == "medium":
        a = rng.choice([2, 4, 6, 8])
        shape = rng.choice(["squares", "semicircles"])
        if shape == "squares":
            return num(rng, f"The base of a solid is the region between y = √x and the x-axis, from x = 0 to x = {a}. "
                            f"Each cross section perpendicular to the x-axis is a square whose side lies in the base. "
                            f"What is the volume of the solid?", F(a * a, 2),
                       [(a * a, "∫ x dx = x²/2."), (a, "The area of each square is (√x)² = x; integrate it."),
                        (F(a * a, 4), "Check the antiderivative of x.")],
                       sub="volume_cross_sections", tags=["integration", "volume"],
                       why=f"Each square has area (√x)² = x. V = ∫ x dx from 0 to {a} = {a}²/2 = {m(F(a * a, 2))}.")
        return text(rng, f"The base of a solid is the region between y = √x and the x-axis, from x = 0 to x = {a}. "
                         f"Each cross section perpendicular to the x-axis is a semicircle whose diameter lies in the "
                         f"base. What is the volume of the solid?", f"{pi(F(a * a, 16))}",
                    [(pi(F(a * a, 8)), "The radius is half the diameter: r = √x/2."), (pi(F(a * a, 4)), "A semicircle has half the area of a circle, and r = √x/2."),
                     (pi(F(a * a, 2)), "Use area = ½π(√x/2)² = πx/8.")],
                    sub="volume_cross_sections", tags=["integration", "volume"],
                    why=f"Each semicircle has radius √x/2 and area ½π(x/4) = πx/8. V = (π/8)∫ x dx from 0 to {a} = "
                        f"(π/8)({a * a}/2) = {pi(F(a * a, 16))}.")
    kind = rng.choice(["washer", "cone", "root"])
    if kind == "cone":
        k, a = rng.randint(1, 4), rng.randint(1, 4)
        val = F(k * k * a ** 3, 3)
        return text(rng, f"The region between the line y = {coef(k, 'x')} and the x-axis, from x = 0 to x = {a}, is "
                         f"revolved about the x-axis. What is the volume of the solid formed?", pi(val),
                    [(pi(F(k * a * a, 2)), "Square the radius: the cross-sectional area is π(" + coef(k, 'x') + ")²."),
                     (pi(k * k * a ** 3), "∫ x² dx = x³/3."), (pi(F(2 * k * k * a ** 3, 3)), "Disks have area πr², with no extra factor of 2.")],
                    sub="volume_disks", tags=["integration", "volume", "disk"],
                    why=f"Disks: V = π∫ ({coef(k, 'x')})² dx from 0 to {a} = π·{'' if k == 1 else f'{k * k}·'}{a}³/3 = {pi(val)}.")
    if kind == "root":
        a = rng.randint(2, 9)
        return text(rng, f"The region between y = √x and the x-axis, from x = 0 to x = {a}, is revolved about the "
                         f"x-axis. What is the volume of the solid formed?", pi(F(a * a, 2)),
                    [(pi(a * a), "∫ x dx = x²/2."), (pi(F(a, 2)), "The cross-sectional area is π(√x)² = πx; integrate it."),
                     (pi(F(a * a, 4)), "Check the antiderivative of x.")],
                    sub="volume_disks", tags=["integration", "volume", "disk"],
                    why=f"Disks: V = π∫ (√x)² dx = π∫ x dx from 0 to {a} = {pi(F(a * a, 2))}.")
    k = rng.randint(1, 3)
    val = F(2 * k ** 5, 15)
    return text(rng, f"The region between y = {coef(k, 'x')} and y = x², from x = 0 to x = {k}, is revolved about the "
                     f"x-axis. What is the volume of the solid formed?", pi(val),
                [(pi(F(k ** 5, 30)), "Square each radius separately: π(R² − r²), not π(R − r)²."), (pi(F(k ** 5, 3)), "Subtract the volume of the hole made by y = x²."),
                 (pi(F(k ** 5, 15)), "Check the arithmetic: 1/3 − 1/5 = 2/15.")],
                sub="volume_washers", tags=["integration", "volume", "washer"],
                why=f"Washers: V = π∫ [({coef(k, 'x')})² − (x²)²] dx from 0 to {k} = π({k ** 5}/3 − {k ** 5}/5) = {pi(val)}.")


# --------------------------------------------------------------------------- BC: arc length and series tests

CURVES = [("x²", "2x", "4x²"), ("x³", "3x²", "9x⁴"), ("eˣ", "eˣ", "e²ˣ"), ("ln x", "1/x", "1/x²"), ("sin x", "cos x", "cos²x"),
          ("2x³", "6x²", "36x⁴"), ("3x²", "6x", "36x²"), ("cos x", "−sin x", "sin²x"), ("e²ˣ", "2e²ˣ", "4e⁴ˣ")]


def bi_arc_length(rng, d):
    """Arc length."""
    if d == "easy":
        fx, dfx, sq = rng.choice(CURVES)
        a = rng.randint(1, 3)
        b = a + rng.randint(1, 4)
        right = f"The integral from {a} to {b} of √(1 + {sq}) dx"
        return text(rng, f"Which integral gives the length of the curve y = {fx} from x = {a} to x = {b}?", right,
                    [(f"The integral from {a} to {b} of √(1 + {dfx.lstrip('−')}) dx", "Square the derivative inside the root."),
                     (f"The integral from {a} to {b} of (1 + {sq}) dx", "Take the square root of 1 + (y′)²."),
                     # y = eˣ is its own derivative, so "used y, not y′" would equal the key there
                     (f"The integral from {a} to {b} of √({sq}) dx", "Keep the 1 under the root: √(1 + (y′)²).") if fx == dfx else
                     (f"The integral from {a} to {b} of √(1 + ({fx})²) dx", "Use the derivative of y, not y itself.")],
                    sub="arc_length", tags=["integration", "arc-length"],
                    why=f"Arc length is ∫ √(1 + (y′)²) dx. Here y′ = {dfx}, so (y′)² = {sq}.")
    if d == "medium":
        if rng.random() < 0.6:
            lo, hi = rng.choice([(0, 3), (0, 8), (3, 8), (0, 15), (3, 15), (8, 15)])
            val = F(2, 3) * (round((1 + hi) ** 1.5) - round((1 + lo) ** 1.5))
            return num(rng, f"What is the length of the curve y = (2/3)x^(3/2) from x = {lo} to x = {hi}?", val,
                       [(hi - lo, "That is only the horizontal distance."),
                        (F(2, 3) * round((hi + 1) ** 1.5), "Subtract the value at the lower limit."),
                        (val * F(3, 2), "The antiderivative of √(1 + x) is (2/3)(1 + x)^(3/2).")],
                       sub="arc_length", tags=["integration", "arc-length"],
                       why=f"y′ = √x, so the length is ∫ √(1 + x) dx = (2/3)(1 + x)^(3/2) from {lo} to {hi} = {m(val)}.")
        k = rng.randint(1, 5)
        return num(rng, f"What is the length of the line segment y = (3/4)x from x = 0 to x = {4 * k}?", 5 * k,
                   [(4 * k, "That is only the horizontal distance."), (7 * k, "Use the Pythagorean theorem, not a sum of the legs."),
                    (3 * k, "That is only the vertical distance.")],
                   sub="arc_length", tags=["integration", "arc-length"],
                   why=f"y′ = 3/4, so the length is ∫ √(1 + 9/16) dx = (5/4)({4 * k}) = {5 * k}.")
    a = rng.randint(3, 7)   # a = 2 would make two of the distractors equal (a² = 2a)
    if rng.random() < 0.5:
        frac = rng.choice([F(1, 2), F(1, 3), F(1, 4), F(2, 3), F(1, 6), 1])
        return text(rng, f"A curve is given by x = {a} cos t and y = {a} sin t for 0 ≤ t ≤ {pi(frac)}. What is its "
                         f"length?", pi(a * frac),
                    [(pi(frac), "The speed is " + str(a) + ", not 1."), (pi(a * a * frac), "The speed is √(a² sin²t + a² cos²t) = a."),
                     (pi(2 * a * frac), "Integrate the speed, " + str(a) + ", over the interval.")],
                    sub="arc_length", tags=["parametric", "arc-length"],
                    why=f"√((dx/dt)² + (dy/dt)²) = √({a * a}sin²t + {a * a}cos²t) = {a}, so the length is {a}·{pi(frac)} = {pi(a * frac)}.")
    T = rng.randint(3, 7)
    return num(rng, f"A particle's position is x = 3t², y = 4t² for 0 ≤ t ≤ {T}. What is the length of its path?",
               5 * T * T,
               [(7 * T * T, "Combine the components with the Pythagorean theorem."), (10 * T, "That is the speed at the final time; integrate the speed."),
                (5 * T, "The speed is 10t; integrate it from 0 to " + str(T) + ".")],
               sub="arc_length", tags=["parametric", "arc-length"],
               why=f"Speed = √((6t)² + (8t)²) = 10t. Length = ∫ 10t dt from 0 to {T} = 5({T})² = {5 * T * T}.")


def se_nth_term(rng, d):
    """The nth-term test, p-series and alternating series."""
    if d == "easy":
        a, c = rng.randint(1, 7), rng.randint(2, 9)
        b, e = rng.randint(1, 9), rng.randint(1, 9)
        return text(rng, f"Does the series whose nth term is ({coef(a, 'n')} + {b}) / ({c}n + {e}), for n ≥ 1, converge or "
                         f"diverge?", "It diverges, because its terms do not approach 0",
                    [(f"It converges to {m(F(a, c))}", "That is the limit of the terms, not the sum of the series."),
                     ("It converges, because its terms are bounded", "Bounded terms are not enough; they must approach 0."),
                     ("It diverges, because its terms grow without bound", "The terms stay bounded, approaching " + m(F(a, c)) + ".")],
                    sub="nth_term_test", tags=["series", "convergence"],
                    why=f"The terms approach {m(F(a, c))}, not 0, so the series diverges by the nth-term test.")
    p = rng.choice([F(1, 3), F(1, 2), F(2, 3), F(3, 4), 1, F(5, 4), F(3, 2), 2, 3, F(4, 3)])
    pw = m(p) if F(p).denominator == 1 else f"({m(p)})"
    if d == "medium":
        conv = p > 1
        return text(rng, f"Does the series whose nth term is 1 / n^{pw}, for n ≥ 1, converge or diverge?",
                    "It converges, because p > 1" if conv else "It diverges, because p ≤ 1",
                    [("It diverges, because p ≤ 1" if conv else "It converges, because p > 1", "Compare the exponent with 1."),
                     ("It converges, because its terms approach 0", "Terms approaching 0 is necessary but not sufficient."),
                     ("It diverges, because its terms do not approach 0", "The terms do approach 0.")],
                    sub="p_series", tags=["series", "p-series"],
                    why=f"A p-series Σ 1/nᵖ converges exactly when p > 1. Here p = {m(p)}.")
    kind = rng.choice(["abs", "cond", "div"])
    if kind == "div":
        a, c = rng.randint(1, 6), rng.randint(1, 7)
        term, right, why = f"(−1)ⁿ·{coef(a, 'n')} / ({coef(a, 'n')} + {c})", "It diverges", "The terms do not approach 0 (their sizes approach 1)."
    else:
        p = rng.choice([F(1, 3), F(1, 2), F(2, 3), 1] if kind == "cond" else [F(3, 2), 2, 3, F(5, 4)])
        pw = m(p) if F(p).denominator == 1 else f"({m(p)})"
        term = f"(−1)ⁿ / n^{pw}"
        right = "It converges conditionally" if kind == "cond" else "It converges absolutely"
        why = (f"The alternating series test gives convergence, but Σ 1/n^{pw} diverges (p ≤ 1)." if kind == "cond"
               else f"Σ 1/n^{pw} converges (p > 1), so the series converges absolutely.")
    return text(rng, f"Which statement describes the series whose nth term is {term}, for n ≥ 1?", right,
                [(o, "Test the series of absolute values first, then the alternating series itself.")
                 for o in ("It converges absolutely", "It converges conditionally", "It diverges",
                           "It converges, but the alternating series test cannot be used") if o != right],
                sub="alternating_series", tags=["series", "alternating"], why=why)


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
