"""Hard-tier questions for AP Precalculus, Calculus AB and Calculus BC (docs/gap-report.md, B).

Each family combines two ideas, works backward from a result, solves for an unknown, or asks
which condition or theorem supports a conclusion. The gap reports of the three courses list
what was missing: justification with theorems, accumulation in context, set-ups, named
convergence tests, Taylor polynomials away from 0, error bounds, parametric and polar
derivatives, and in Precalculus questions that describe, interpret and justify.

Conventions
* ``fn(rng, d)``; called with "hard" only. A draw whose numbers would make two options equal
  raises ``Degenerate`` and is drawn again.
* ``val`` is for answers that are numbers in any notation (3/4, 2π, 5√3/2). Each family
  brings its own mistakes, on both sides of the answer where it can, and three are picked so
  that the answer's rank among the options varies. No filler values are added.
* ``say`` is for expressions, intervals and sentences.
* Integrals are written the way the courses already write them: "the integral from 0 to 2 of
  x² dx" in a sentence, "∫ x² dx from 0 to 2" as an option.
Keys are worked out again from the printed text in ``tools/tests/test_hard_calc.py``.
"""
from __future__ import annotations

import math
import re
from fractions import Fraction as F
from itertools import combinations

from . import figures as G
from .ap_core import Degenerate, coef, m, nz, pi, poly, sg, sub, sup, table
from .calc_graphs import n_
from .hard_tasks import ask, hard
from .util import factors, joined, shifted, units

DNE = "The limit does not exist"


# --------------------------------------------------------------------------- helpers

def say(rng, prompt, right, wrong, why, stim=None, **kw):
    """A question whose options are words, intervals or expressions."""
    return ask(rng, prompt, right, wrong, why, stim, rank=False, **kw)


def _pair(v, fmt):
    return v if isinstance(v, tuple) else (float(v), fmt(v))


def val(rng, prompt, value, wrong, why, stim=None, fmt=n_, put=ask, **kw):
    """A question whose answer is one number. ``value`` and each wrong value is a number, or a
    pair (float, text). Wrong answers equal to the right one or to each other are dropped. ``put``
    builds the question from the options chosen (topics_calc.py brings its own)."""
    r, right = _pair(value, fmt)
    below, above, seen, signs = [], [], [r], {}
    for v, note in wrong:
        x, t = _pair(v, fmt)
        if any(abs(x - s) < 1e-6 for s in seen):
            continue
        seen.append(x)
        (below if x < r else above).append((t, note))
        signs[t] = x > 0
    ways = [k for k in range(4) if k <= len(below) and 3 - k <= len(above)]
    if not ways:
        raise Degenerate(prompt)
    sides = below, above
    for turn in range(16):
        k, below, above = _pick(rng, ways, *map(list, sides), right)
        others = [t for t, _ in below[:k] + above[:3 - k]]
        # The answer must not be the only positive or the only negative option, nor, where the
        # mistakes allow it, the only whole number.
        if (r == 0 or any(signs[t] == (r > 0) for t in others)) and (turn > 9 or any(_whole(t) == _whole(right) for t in others)):
            break
    else:
        raise Degenerate(prompt)
    return put(rng, prompt, right, below[:k] + above[:3 - k], why, stim, rank=False, **kw)


def _whole(t):
    return bool(re.fullmatch(r"−?[\d,]+%?", t))


def _pick(rng, ways, below, above, right):
    """How many mistakes lie below the answer, and the order in which they are taken."""
    k = rng.choice(ways)
    # Of the mistakes on one side, the first ones listed are the likeliest. But the answer must not
    # be the only whole number among the options, or the only one that is not whole, so now and then
    # mistakes that look like the answer go first.
    unlike = lambda pair: _whole(pair[0]) != _whole(right)
    if rng.random() < 0.4 or all(map(unlike, below[:k] + above[:3 - k])):
        below.sort(key=unlike)
        above.sort(key=unlike)
    # In the same way a short answer is sometimes set among short ones, and a long one among long ones.
    elif rng.random() < 0.55:
        size = (lambda pair: len(pair[0])) if len(right) < 3 else (lambda pair: -len(pair[0]))
        below.sort(key=size)
        above.sort(key=size)
    return k, below, above


def xm(c, v="x"):
    """'x − 2', 'x + 2' or 'x'."""
    return v if c == 0 else f"{v} − {n_(c)}" if c > 0 else f"{v} + {n_(-c)}"


def br(c, v="x"):
    """The same as a factor: '(x − 2)' or 'x'."""
    return v if c == 0 else f"({xm(c, v)})"


def par(v):
    return f"({n_(v)})" if float(v) < 0 else n_(v)


def frac(v):
    """A fraction written a/b, never as a decimal."""
    return m(F(v))


def surd(q, n):
    """(value, text) of q·√n for a rational q: 3√2/4."""
    q = F(q)
    k, r = 1, n
    f = 2
    while f * f <= r:
        while r % (f * f) == 0:
            k, r = k * f, r // (f * f)
        f += 1
    q *= k
    if r == 1:
        return float(q), frac(q)
    top = coef(q.numerator, f"√{r}")
    return float(q) * math.sqrt(r), top + ("" if q.denominator == 1 else f"/{q.denominator}")


def over_pi(q):
    """(value, text) of q/π."""
    q = F(q)
    d = "π" if q.denominator == 1 else f"({q.denominator}π)"
    return float(q) / math.pi, f"{m(q.numerator)}/{d}"


def times_pi(q):
    return float(q) * math.pi, pi(q)


def grid(rng, prompt, firsts, seconds, note, why, stim=None, join="{0}, {1}", **kw):
    """Two choices of each part, the right one first in each list: every part appears twice."""
    f, s = firsts, seconds
    opt = lambda a, b: join.format(a, b)
    return say(rng, prompt, opt(f[0], s[0]), [(opt(f[0], s[1]), note[1]), (opt(f[1], s[0]), note[0]), (opt(f[1], s[1]), note[2])], why, stim, **kw)


# =========================================================================== Unit 1: limits

def lim_compose(rng, d):
    """The side from which the inner function arrives decides the limit."""
    c, p, k = rng.randint(-3, 4), nz(rng, -3, 6), rng.randint(2, 5)
    left, right, at = rng.sample([v for v in range(-6, 10) if v], 3)
    s, t = nz(rng, -3, 3), nz(rng, -3, 3)
    rows = [[n_(round(p + h, 3)), n_(round((left + s * h) if h < 0 else (right + t * h), 3)) if h else n_(at)] for h in (-0.1, -0.01, -0.001, 0, 0.001, 0.01, 0.1)]
    sq = rng.choice([f"{k}{br(c)}²", f"{k}|{xm(c)}|"])
    kind = rng.choice(["above", "below", "through", "constant"])
    g, ans, why = {
        "above": (f"{n_(p)} + {sq}", n_(right), f"For x near {n_(c)}, g(x) is a little more than {n_(p)}, so f(g(x)) follows the values of f to the right of {n_(p)}, which approach {n_(right)}."),
        "below": (f"{n_(p)} − {sq}", n_(left), f"For x near {n_(c)}, g(x) is a little less than {n_(p)}, so f(g(x)) follows the values of f to the left of {n_(p)}, which approach {n_(left)}."),
        "through": (f"{n_(p)} + {k}{br(c)}", DNE, f"g(x) is below {n_(p)} on one side of x = {n_(c)} and above it on the other, so f(g(x)) approaches {n_(left)} from one side and {n_(right)} from the other."),
        "constant": (f"{n_(p)}", n_(at), f"g(x) equals {n_(p)} for every x, so f(g(x)) = f({n_(p)}) = {n_(at)} for every x, and the limit is {n_(at)}."),
    }[kind]
    notes = {n_(right): f"That is the limit of f from the right of {n_(p)}. Check on which side of {n_(p)} the values of g(x) lie.",
             n_(left): f"That is the limit of f from the left of {n_(p)}. Check on which side of {n_(p)} the values of g(x) lie.",
             n_(at): f"That is f({n_(p)}). It matters only if g(x) actually equals {n_(p)} near x = {n_(c)}.",
             DNE: f"The limit of f at {n_(p)} does not exist, but f(g(x)) uses only the inputs that g produces."}
    name = f"g(x) = {g}" + (" for all x" if kind == "constant" else "")
    return say(rng, f"The table gives values of a function f, and the pattern continues on each side of x = {n_(p)}. Let {name}. What is the limit of f(g(x)) as x approaches {n_(c)}?",
               ans, [(o, n) for o, n in notes.items() if o != ans], why, table("Values of f", ["x", "f(x)"], rows))


def lim_make_exist(rng, d):
    """One-sided limits that differ, combined so that the limit exists."""
    c = rng.randint(-2, 5)
    a, b, g1 = rng.sample([-6, -4, -3, -2, 2, 3, 4, 5, 6, 8], 3)
    op = rng.choice(["product", "quotient"])
    k = F(a * g1, b) if op == "product" else F(b * g1, a)
    other = F(b * g1, a) if op == "product" else F(a * g1, b)
    if k.denominator > 5 or other.denominator > 6:
        raise Degenerate
    sym = "f(x)·g(x)" if op == "product" else "f(x)/g(x)"
    line = f"{n_(a)}·{par(g1)} = {n_(b)}·k" if op == "product" else f"{n_(a)}/{par(g1)} = {n_(b)}/k"
    return val(rng, f"As x approaches {n_(c)} from the left, f(x) approaches {n_(a)} and g(x) approaches {n_(g1)}. As x approaches {n_(c)} from the right, f(x) approaches {n_(b)} and g(x) approaches k. For what value of k does the limit of {sym} as x approaches {n_(c)} exist?",
               k, [(other, "The ratio is upside down: match the two one-sided limits and solve for k."), (a + g1 - b, "That makes the limit of the sum exist, not the limit asked about."),
                   (g1, "With the same limit for g on both sides, the jump in f remains."), (a * g1 if op == "product" else b * g1, "One more division is needed to solve for k."),
                   (-k, "Check the signs of the one-sided limits.")],
               f"The one-sided limits of {sym} must agree: {line}, so k = {n_(k)}.")


def lim_unknowns(rng, d):
    """A limit that exists forces the numerator to vanish: work back to the constants."""
    kind = rng.choice(["quadratic", "quadratic", "root", "conjugate"])
    if kind == "quadratic":
        c, L = nz(rng, -5, 5), nz(rng, -7, 9)
        a, b = L - 2 * c, c * c - L * c
        want = rng.choice("ab")
        if a == 0 or b == 0:
            raise Degenerate
        ans = a if want == "a" else b
        two = f"The numerator is ({xm(c)})({xm(c - L)})"
        wrong = [(L + 2 * c, f"{two}. Check the sign of the sum of the two roots."), (-c * c - c * L, f"{two}. Check the signs in the product of the two constants."), (-b if want == "b" else -a, f"{two}. Expand it and check the sign of {want}."),
                 (L - c, f"The factor that is left, x + {n_(L - c)}, equals {n_(L)} at x = {n_(c)}. That gives {n_(L - c)}, which is not {want}." if L - c > 0 else f"{two}. Expand it: neither a nor b is that number alone."), (c * c, "That would make the numerator a perfect square, and the limit 0."), (L * c, f"{two}. Expand it to find a and b.")]
        return val(rng, f"The limit of (x² + ax + b)/({xm(c)}) as x approaches {n_(c)} is {n_(L)}. What is the value of {want}?", ans, wrong,
                   f"The denominator approaches 0, so the numerator must too: it is ({xm(c)})(x − r) for some r. The limit is then {n_(c)} − r = {n_(L)}, so r = {n_(c - L)}. Expanding gives a = {n_(a)} and b = {n_(b)}.")
    if kind == "root":
        q, L = rng.randint(2, 6), nz(rng, 1, 5)
        a, b = 2 * q * L, q * q
        return val(rng, f"The limit of (√(ax + b) − {q})/x as x approaches 0 is {L}. What is the value of a + b?", a + b,
                   [(2 * q * L + q, f"b is {q}², because √b must equal {q}."), (q * L + q * q, f"Multiplying by the conjugate gives a/(√(ax + b) + {q}), and its limit is a/{2 * q}."), (a, "That is a alone."), (b + L, f"The limit is a/{2 * q}, not a."), (a * b, "That is the product of a and b."), (4 * q * L + b, "The conjugate sum at x = 0 is 2√b, counted once.")],
                   f"The numerator must be 0 at x = 0, so √b = {q} and b = {b}. Multiplying by the conjugate gives a/(√(ax + b) + {q}), which approaches a/{2 * q} = {L}. So a = {a}, and a + b = {a + b}.")
    q = rng.randint(2, 7)
    k = rng.randint(1, 9)
    a = q * q - k
    if a <= 0 or a == k:
        raise Degenerate
    return val(rng, f"For a constant a > 0, the limit of (√(x + a) − {q})/(x − {k}) as x approaches {k} is a real number L. What is the value of L?", F(1, 2 * q),
               [(F(1, q), f"The conjugate, √(x + a) + {q}, tends to {q} + {q}."), (2 * q, "The limit is the reciprocal of the conjugate."), (0, "The numerator and the denominator both approach 0, so the limit has to be worked out."), (F(1, 2 * a), "Use the value of √(x + a) at the point, not a."), (F(1, q * q), "Use the root itself, not its square."), (q, "That is the value of √(x + a) at the point.")],
               f"The numerator must approach 0, so √({k} + a) = {q} and a = {a}. Multiplying by the conjugate leaves 1/(√(x + {a}) + {q}), whose limit is 1/{2 * q}.", fmt=frac)


def ivt_functions(rng, d):
    """For which function does the theorem apply? Each wrong one breaks one condition."""
    a, b = rng.choice([(0, 4), (1, 5), (0, 5), (1, 4), (2, 6), (-1, 3)])
    k = rng.choice([1, 2, 3, 4])
    mid = rng.randint(a + 1, b - 1)
    # continuous and on both sides of k
    out = a - rng.randint(1, 3)
    good = []
    for A in range(2, 25):
        for e in range(-6, 7):
            f = lambda x: F(A, x - out) + e
            if min(f(a), f(b)) < k < max(f(a), f(b)):
                good.append(f"f(x) = {A}/{br(out)} {sg(e)}" if e else f"f(x) = {A}/{br(out)}")
    c0 = [c for c in range(-20, 21) if c and a * a + c < k < b * b + c and abs(a) != abs(b)]
    good2 = [f"f(x) = x² {sg(c)}" for c in c0]
    right = rng.choice(rng.choice([good, good2]) or good)
    A = nz(rng, 1, 6)
    pole = f"f(x) = {A}/{br(mid)} {sg(k)}"
    r1 = rng.randint(a + 1, b - 1)
    h = rng.randint(1, 3)
    same = f"f(x) = {br(r1)}² {sg(k - h)}" if k != h else f"f(x) = {br(r1)}²"
    if (a - r1) ** 2 <= h or (b - r1) ** 2 <= h:
        raise Degenerate
    step = f"f(x) = |{xm(mid)}|/{br(mid)} {sg(k)}"
    s = [c for c in range(-20, 30) if c and min(a * a + c, b * b + c) > k]
    high = f"f(x) = x² {sg(rng.choice(s[:6]))}"
    wrong = [(pole, f"This function is not continuous on [{n_(a)}, {n_(b)}]: it has a vertical asymptote at x = {n_(mid)}, and it never equals {k}."),
             rng.choice([(same, f"f({n_(a)}) and f({n_(b)}) are both greater than {k}, so the theorem promises nothing about {k}, whether or not f takes that value."),
                         (high, f"f({n_(a)}) and f({n_(b)}) are both greater than {k}, so {k} is not between them.")]),
             (step, f"This function is not defined at x = {n_(mid)} and jumps there from {n_(k - 1)} to {n_(k + 1)}.")]
    return say(rng, f"The Intermediate Value Theorem is applied to f on the closed interval [{n_(a)}, {n_(b)}]. For which function does it guarantee a number c in the interval with f(c) = {k}?",
               right, wrong, f"The theorem needs f to be continuous on [{n_(a)}, {n_(b)}] and {k} to lie between f({n_(a)}) and f({n_(b)}). Only {right} meets both conditions.")


def ivt_count(rng, d):
    """How many times two continuous functions must meet."""
    n = rng.choice([5, 6])
    xs = sorted(rng.sample(range(0, 11), n))
    f = [rng.randint(-4, 12) for _ in xs]
    same = rng.random() < 0.4
    g = list(xs) if same else [rng.randint(-4, 12) for _ in xs]
    diff = [p - q for p, q in zip(f, g)]
    if 0 in diff or len(set(f)) < n - 1:
        raise Degenerate
    changes = sum(1 for p, q in zip(diff, diff[1:]) if p * q < 0)
    turns = sum(1 for i in range(1, n - 1) if (f[i] - f[i - 1]) * (f[i + 1] - f[i]) < 0)
    fsign = sum(1 for p, q in zip(f, f[1:]) if p * q < 0)
    above = sum(1 for v in diff if v > 0)
    if not 1 <= changes <= n - 1:
        raise Degenerate
    name = "f(x) = x" if same else "f(x) = g(x)"
    other = "x" if same else "g(x)"
    wrong = [(turns, "That counts the times f changes direction. Compare f(x) with " + other + " instead."), (fsign, f"That counts sign changes of f. The sign that matters is that of f(x) − {other}."),
             (above, f"That counts the table entries where f(x) is greater than {other}."), (n - above, f"That counts the table entries where f(x) is less than {other}."),
             (n - 1, "Not every interval between entries has to hold a solution."), (0, f"f(x) − {other} is continuous and changes sign, so it must be 0 somewhere."),
             (changes + 1, "Count each change of sign once."), (changes - 1, "One change of sign has been missed.")]
    heads, rows = ["x", "f(x)"], [[n_(x), n_(p)] for x, p in zip(xs, f)]
    if not same:
        heads, rows = ["x", "f(x)", "g(x)"], [[n_(x), n_(p), n_(q)] for x, p, q in zip(xs, f, g)]
    return val(rng, ("The function f is" if same else "The functions f and g are") + f" continuous on the closed interval [{xs[0]}, {xs[-1]}]. Selected values are given in the table. What is the least number of solutions that the equation {name} can have in that interval?",
               changes, wrong, f"Look at the sign of f(x) − {other} at the entries: " + ", ".join("+" if v > 0 else "−" for v in diff) + f". It changes {changes} time{'s' if changes > 1 else ''}, and by the Intermediate Value Theorem each change needs a solution of {name}.",
               table("Selected values", heads, rows))


def cont_parameters(rng, d):
    """Unknown constants that make a function continuous."""
    if rng.random() < 0.5:
        s, w = rng.randint(-3, 2), rng.randint(2, 5)
        t, slope, p = s + w, nz(rng, -4, 4), rng.randint(-6, 9)
        q, b = p + slope * w, p - slope * s
        if b == 0 or s == 0 or b in (p, q):
            raise Degenerate
        return val(rng, f"The function f is defined by f(x) = {n_(p)} for x ≤ {n_(s)}, f(x) = ax + b for {n_(s)} < x < {n_(t)}, and f(x) = {n_(q)} for x ≥ {n_(t)}. If f is continuous for all real numbers, what is the value of b?", b,
                   [(p + slope * s, "Check the sign: b = f(x) − ax at either end."), (slope, "That is a, the slope of the middle piece."), (p, "The line has this value at the left end, not at x = 0."), (q, "The line has this value at the right end, not at x = 0."), (-b, "Check the sign of b.")],
                   f"The middle piece must meet ({n_(s)}, {n_(p)}) and ({n_(t)}, {n_(q)}). Its slope is a = {n_(slope)}, so b = {n_(p)} − {par(slope)}·{par(s)} = {n_(b)}.")
    c, r1, r2 = rng.randint(1, 4), *rng.sample([v for v in range(-5, 7) if v], 2)
    s, e = r1 + r2, -c * r1 * r2
    if s == 0:
        raise Degenerate
    lo, hi = sorted((r1, r2))
    two = lambda x, y: f"k = {n_(min(x, y))} and k = {n_(max(x, y))}"
    return say(rng, f"Let f(x) = k²x for x ≤ {c} and f(x) = {coef(s, 'kx')} {sg(e)} for x > {c}. What are all values of the constant k for which f is continuous at x = {c}?", two(lo, hi),
               [(two(-lo, -hi), f"Both signs are reversed: the quadratic factors as (k {sg(-lo)})(k {sg(-hi)})."), (f"k = {n_(hi)} only", f"The equation is quadratic in k, and k = {n_(lo)} makes the two pieces meet too."), (f"k = {n_(lo)} only", f"The equation is quadratic in k, and k = {n_(hi)} makes the two pieces meet too."),
                (two(-lo, hi) if lo + hi and rng.random() < 0.5 else two(lo, -hi), f"One of the two has the wrong sign: the quadratic factors as (k {sg(-lo)})(k {sg(-hi)}).")],
               f"At x = {c} the pieces must agree: {c if c > 1 else ''}k² = {coef(c * s, 'k')} {sg(e)}. Dividing by {c} gives {poly([1, -s, r1 * r2], 'k')} = 0, so k = {n_(lo)} or k = {n_(hi)}." if c > 1 else
               f"At x = 1 the pieces must agree: k² = {coef(s, 'k')} {sg(e)}, so {poly([1, -s, r1 * r2], 'k')} = 0 and k = {n_(lo)} or k = {n_(hi)}.")


def rational_features(rng, d):
    """From the features of a graph back to the function."""
    a = nz(rng, -4, 5)
    h, z, v = rng.sample([x for x in range(-5, 7) if x], 3)
    hole, yint = F(a * (h - z), h - v), F(a * z, v)
    if hole.denominator > 7 or yint.denominator > 7 or hole == yint:
        raise Degenerate
    stem = f"The function f is the quotient of two quadratic polynomials. Its graph has a hole at x = {n_(h)}, a vertical asymptote at x = {n_(v)}, the horizontal asymptote y = {n_(a)}, and the single x-intercept ({n_(z)}, 0)."
    why = f"The hole means a common factor ({xm(h)}); the other features give f(x) = {coef(a, '')if abs(a) == 1 else n_(a)}({xm(z)})/({xm(v)}) for x ≠ {n_(h)}."
    if rng.random() < 0.5:
        return val(rng, f"{stem} What value does f(x) approach as x approaches {n_(h)}?", hole,
                   [(F(h - z, h - v), f"The leading coefficients must give the horizontal asymptote y = {n_(a)}."), (F(a * (h - v), h - z), "The zero belongs in the numerator and the asymptote in the denominator."), (0, "f(x) is 0 at the x-intercept, not at the hole."), (F(a * (h + z), h + v) if h + v else a, "A zero at x = z comes from the factor x − z."), (a, "That is the value approached as x grows without bound."), (yint, "That is f(0).")],
                   why + f" At x = {n_(h)} that expression is {n_(hole)}.")
    return val(rng, f"{stem} What is f(0)?", yint,
               [(F(z, v), f"The leading coefficients must give the horizontal asymptote y = {n_(a)}."), (F(a * v, z), "The zero belongs in the numerator and the asymptote in the denominator."), (-yint, f"Both factors are negative or positive together at x = 0: ({n_(-z)})/({n_(-v)})."), (a, "That is the value approached as x grows without bound."), (hole, "That is the height of the hole."), (F(a * z * h, v), "The factor that makes the hole cancels.")],
               why + f" At x = 0 that expression is {n_(yint)}.")


def two_asymptotes(rng, d):
    """√(x²) is −x on the left: two horizontal asymptotes."""
    c, M, K = rng.randint(1, 3), rng.randint(1, 6), nz(rng, -5, 6)
    n, e = rng.randint(1, 9), nz(rng, 1, 9)
    hi, lo = F(K + M, c), F(K - M, c)
    over = lambda t: t if c == 1 else f"({t})/{c}"
    if K == M or K == -M:
        raise Degenerate
    if rng.random() < 0.5:
        top = f"{coef(K, 'x')} + √({coef(M * M, 'x²')} + {n})"
        bot = f"{coef(c, 'x')} + {e}"
        good = f"y = {n_(lo)} and y = {n_(hi)}"
        return say(rng, f"What are all horizontal asymptotes of the graph of f(x) = ({top})/({bot})?", good,
                   [(f"y = {n_(hi)} only", "As x decreases without bound, √(x²) is −x, which gives a second value."), (f"y = {n_(F(K, c))} only", "The root grows as fast as x does, so it cannot be ignored."),
                    (f"y = {n_(-hi)} and y = {n_(hi)}", "Only the root changes sign relative to x; the other term does not."), (f"y = {n_(-hi)} and y = {n_(-lo)}", f"Both signs are reversed. For large positive x the numerator behaves like {coef(K, 'x')} {'+' if M > 0 else '−'} {coef(M, 'x')}.")],
                   f"For large positive x the root behaves like {coef(M, 'x')}, and f(x) approaches {over(f"{n_(K)} + {M}")} = {n_(hi)}. For large negative x it behaves like {coef(-M, 'x')}, and f(x) approaches {over(f"{n_(K)} − {M}")} = {n_(lo)}.")
    want, ans = rng.choice([("a", K), ("b", M * M)])
    return val(rng, f"The graph of f(x) = (ax + √(bx² + {n}))/({coef(c, 'x')} + {e}), where a and b are constants and b > 0, has the horizontal asymptotes y = {n_(lo)} and y = {n_(hi)}. What is the value of {want}?", ans,
               [(M, "That is √b, half the distance between the asymptotes times the coefficient of x in the denominator."), (hi, "One asymptote alone is a sum of two terms."), (lo, "One asymptote alone is a sum of two terms."), (K + M, "This is a + √b. The other asymptote gives a − √b."), (K - M, "This is a − √b. The other asymptote gives a + √b."),
                (2 * K, "Adding the two equations gives 2a."), (4 * M * M, "Subtracting the two equations gives 2√b."), (2 * M, "Subtracting the two equations gives 2√b.")],
               f"For large positive x, f(x) approaches {over("a + √b")} = {n_(hi)}; for large negative x, √(bx²) = −√b·x and f(x) approaches {over("a − √b")} = {n_(lo)}. Adding gives a = {n_(K)}, and subtracting gives √b = {M}, so b = {M * M}.")


# =========================================================================== Units 2 and 3: derivatives

def diff_parameters(rng, d):
    """Continuity and equal slopes: two conditions for two constants."""
    kind = rng.choice(["quad", "cubic", "exp"])
    if kind == "quad":
        a, c = nz(rng, -3, 4), nz(rng, -3, 3)
        M, n = 2 * a * c, rng.randint(-6, 9)
        b = M * c + n - a * c * c
        if b == 0 or n == 0:
            raise Degenerate
        head = f"Let f(x) = ax² + b for x ≤ {n_(c)} and f(x) = {coef(M, 'x')} {sg(n)} for x > {n_(c)}"
        ans, why = b, f"Equal slopes at x = {n_(c)} give 2a·{par(c)} = {n_(M)}, so a = {n_(a)}. Equal values give a·{c * c} + b = {n_(M * c + n)}, so b = {n_(b)}."
        wrong = [(n, "That is the constant of the line. The two pieces must meet at the boundary, not at x = 0."), (M * c + n, "That is f at the boundary. Subtract a times the square of the boundary."), (M * c + n - M * c * c, "Use 2ax, not ax, for the slope of the first piece."), (M * c + n + a * c * c, "Check the sign when you solve for b."), (a, "That is the value of a, the other constant.")]
        q = "b"
    elif kind == "cubic":
        a, b = nz(rng, -3, 4), nz(rng, -5, 6)
        V, D = a + b, 3 * a + b
        p, r = D, V - D
        if r == 0 or p == 0:
            raise Degenerate
        head = f"Let f(x) = ax³ + bx for x ≤ 1 and f(x) = {coef(p, 'x')} {sg(r)} for x > 1"
        ans, why = b, f"Equal values at x = 1 give a + b = {n_(V)}, and equal slopes give 3a + b = {n_(D)}. Subtracting, 2a = {n_(D - V)}, so a = {n_(a)} and b = {n_(b)}."
        wrong = [(a, "That is the value of a, the other constant."), (V, "Equal values give the sum a + b."), (D, "Equal slopes give 3a + b."), (V + a, "Check the sign: b is the common value minus a."), (r, "That is the constant of the line."), (D - V, "That is 2a. Halve it to get a, then find b.")]
        q = "b"
    else:
        k, r = nz(rng, 1, 3), nz(rng, -6, 9)
        a = nz(rng, -4, 5)
        p, b = a * k, r - a
        if b == 0:
            raise Degenerate
        expo = "eˣ" if k == 1 else f"e^({k}x)"
        head = f"Let f(x) = a{expo} + b for x ≤ 0 and f(x) = {coef(p, 'x')} {sg(r)} for x > 0"
        ans, why = b, f"At x = 0 the slopes must agree: {'' if k == 1 else k}a = {n_(p)}, so a = {n_(a)}. The values must agree too: a + b = {n_(r)}, so b = {n_(b)}."
        wrong = [(r, "At x = 0 the first piece equals a + b, because e⁰ = 1."), (a, "That is the value of a, the other constant."), (r - p, f"The slope of a{expo} at 0 is {'a' if k == 1 else str(k) + 'a'}." if k > 1 else "Check the arithmetic."), (r + a, "Check the sign when you solve for b."), (-b, "Check the sign when you solve for b."), (a + r + p, "Match the values and the slopes separately.")]
        q = "b"
    return val(rng, f"{head}, where a and b are constants. If f is differentiable for all real numbers, what is the value of {q}?", ans, wrong, why)


def derivative_limits(rng, d):
    """Difference quotients in disguise."""
    c = nz(rng, -3, 5)
    kind = rng.choice(["scaled", "symmetric", "reversed", "known", "known"])
    if kind != "known":
        D, k = nz(rng, -6, 8), rng.randint(2, 5)
        top, mult = {"scaled": (f"f({n_(c)} + {k}h) − f({n_(c)})", k), "symmetric": (f"f({n_(c)} + {k}h) − f({n_(c)} − {k}h)", 2 * k), "reversed": (f"f({n_(c)}) − f({n_(c)} + {k}h)", -k)}[kind]
        L = D * mult
        return val(rng, f"The function f is differentiable, and the limit of [{top}]/h as h approaches 0 is {n_(L)}. What is f′({n_(c)})?", D,
                   [(L, "The numerator is not f(c + h) − f(c): compare the step in the numerator with the h below it."), (-D, "Check which value is subtracted from which."), (L * mult if abs(L * mult) < 200 else L * 2, "Divide by the factor, do not multiply."), (F(L, k), "Count how far apart the two inputs are."), (F(L, 2 * k), "Count how far apart the two inputs are."), (F(L, 2), "The step is not 2h here unless the inputs differ by 2h."), (L + mult, "The factor multiplies the derivative; it is not added.")],
                   f"The two inputs differ by {abs(mult)}h, so the quotient approaches {n_(mult)}·f′({n_(c)}). Then {n_(mult)}·f′({n_(c)}) = {n_(L)}, and f′({n_(c)}) = {n_(D)}.")
    p, s = nz(rng, -5, 7), nz(rng, -5, 6)
    form, ans, rule = rng.choice([("x·f(x)", p + c * s, "f(c) + c·f′(c)"), ("[f(x)]²", 2 * p * s, "2f(c)·f′(c)"), ("x²·f(x)", 2 * c * p + c * c * s, "2c·f(c) + c²·f′(c)")])
    return val(rng, f"The function f is continuous for all real numbers, and the limit of (f(x) {sg(-p)})/({xm(c)}) as x approaches {n_(c)} is {n_(s)}. If g(x) = {form}, what is g′({n_(c)})?", ans,
               [(c * s, "The product rule has two terms."), (s, "That is f′(c)."), (2 * p, "Multiply by f′(c) as well: the chain rule."), (p + s, "The second term is c times f′(c)."), (2 * c * s, "The product rule does not multiply the two derivatives."), (c * p + s, "Match each factor with the derivative of the other."), (2 * s, "Both the value and the slope of f are needed."), (p * s, "Work out the rule for g first, then substitute.")],
               f"For the limit to exist, f({n_(c)}) = {n_(p)}, and the limit itself is f′({n_(c)}) = {n_(s)}. Then g′(c) = {rule} = {n_(ans)}.")


def tangent_parameters(rng, d):
    """For what constant is the line tangent to the curve?"""
    kind = rng.choice(["line", "line", "root", "outside", "exp"])
    if kind == "line":
        x0, b, c = nz(rng, -4, 5), nz(rng, -6, 6), rng.randint(-5, 9)
        M = 2 * x0 + b
        k = x0 * x0 + b * x0 + c - M * x0
        if M == 0 or k == c:
            raise Degenerate
        return val(rng, f"For what value of k is the line y = {coef(M, 'x')} + k tangent to the graph of y = {poly([1, b, c])}?", k,
                   [(x0, "That is the x-coordinate of the point of tangency."), (x0 * x0 + b * x0 + c, "That is the y-coordinate of the point of tangency, not the y-intercept of the line."), (c, "The line meets the y-axis at a different point from the curve."), (c + x0 * x0, "Check the sign when you solve for k."), (c - 4 * x0 * x0, "If you use the discriminant, its equation is (b − m)² = 4(c − k)."), (c - 2 * x0 * x0, "Subtract the slope times x from the y-coordinate of the point of tangency."), (k + M * x0 + M * x0, "Subtract the slope times x, do not add it.")],
                   f"The slopes agree where 2x {sg(b)} = {n_(M)}, at x = {n_(x0)}. The curve is at y = {n_(x0 * x0 + b * x0 + c)} there, so k = {n_(x0 * x0 + b * x0 + c)} − {par(M)}·{par(x0)} = {n_(k)}.")
    if kind == "root":
        r = rng.randint(2, 7)
        c = r * r
        return val(rng, f"For what value of k is the line y = x + {c} tangent to the graph of y = k√x?", 2 * r,
                   [(r, "The slope of k√x is k/(2√x)."), (c, "That is the x-coordinate of the point of tangency."), (2 * c, "That is the y-coordinate of the point of tangency."), (4 * r, "The slopes agree where k = 2√x."), (F(r, 2), "The slopes agree where k = 2√x."), (r * r * r, "Substitute k = 2√x into k√x = x + c.")],
                   f"Equal slopes need k/(2√x) = 1, so k = 2√x. Equal heights need k√x = x + {c}, which becomes 2x = x + {c}, so x = {c} and k = 2√{c} = {2 * r}.")
    if kind == "outside":
        s, c = rng.randint(2, 6), rng.randint(-6, 9)
        y0 = c - s * s
        return val(rng, f"A line with positive slope passes through the point (0, {n_(y0)}) and is tangent to the graph of y = x² {sg(c)}. What is the slope of the line?" if c else f"A line with positive slope passes through the point (0, {n_(y0)}) and is tangent to the graph of y = x². What is the slope of the line?", 2 * s,
                   [(s, "That is the x-coordinate of the point of tangency; the slope is twice as large."), (s * s, "That is the distance between the point and the vertex."), (4 * s, "The slope of y = x² + c at x = a is 2a."), (F(s, 2), "The slope of y = x² + c at x = a is 2a."), (2 * s * s, "The point of tangency satisfies a² = " + str(s * s) + ".")],
                   f"Let the point of tangency have x = a. Its slope is 2a, and measured from (0, {n_(y0)}) it is (a² {sg(c)} − {par(y0)})/a = (a² + {s * s})/a. So 2a² = a² + {s * s}, a = {s}, and the slope is {2 * s}.".replace("(a² + 0", "(a²"))
    k, A = rng.randint(2, 6), rng.randint(1, 4)
    def t(q, e):
        q = F(q)
        power = "" if e == 0 else "e" if e == 1 else f"e{sup(e)}"
        top = power if q.numerator == 1 and power else f"{q.numerator}{power}"
        return float(q) * math.exp(e), top + ("" if q.denominator == 1 else f"/{q.denominator}")
    return val(rng, f"A line through the origin is tangent to the graph of y = {'' if A == 1 else A}e^({k}x). What is the slope of the line?", t(A * k, 1),
               [(t(A * k, 0), "That is the slope of the curve at x = 0. The line through the origin touches the curve elsewhere."), (t(A, 1), "That is the y-coordinate of the point of tangency."), (t(A * k, k), "The point of tangency is not at x = 1."), (t(F(A, k), 1), f"The derivative of e^({k}x) is {k}e^({k}x)."), (t(A * k * k, 1), "Use the chain rule once."), (t(A * k, 2), f"The exponent {k}x equals 1 at the point of tangency.")],
               f"At x = a the slope is {A * k}e^({k}a), and the slope from the origin is {'' if A == 1 else A}e^({k}a)/a. They agree when {k}a = 1, so the slope is {A * k}e.")


def rules_backward(rng, d):
    """A product or quotient whose tangent line is known: find the missing derivative."""
    c = nz(rng, -3, 4)
    gv, gd, fv, fd = nz(rng, -4, 5), nz(rng, -4, 5), nz(rng, -5, 6), nz(rng, -5, 6)
    if gv in (1, -1) or gd == gv:
        raise Degenerate
    if rng.random() < 0.6:
        H, D, sym = fv * gv, fd * gv + fv * gd, "f(x)·g(x)"
        wrong = [(F(D, gd), "The derivative of a product is not the product of the derivatives."), (F(D, gv), "The term f(c)·g′(c) has been left out."), (F(D - H * gd, gv), "Use f(c), not h(c), in the second term. f(c) is h(c)/g(c)."), (F(D + fv * gd, gv), "Subtract f(c)·g′(c), do not add it."), (D - fv * gd, "Divide by g(c) at the end."), (fv, "That is f(c).")]
        line = f"h′ = f′g + fg′ gives {n_(D)} = f′({n_(c)})·{par(gv)} + {par(fv)}·{par(gd)}"
    else:
        fv = gv * nz(rng, -3, 4)
        H = F(fv, gv)
        num = fd * gv - fv * gd
        if num % (gv * gv):
            raise Degenerate
        D, sym = num // (gv * gv), "f(x)/g(x)"
        wrong = [(D * gd, "The derivative of a quotient is not the quotient of the derivatives."), (D * gv, "The term h(c)·g′(c) has been left out."), (D * gv - H * gd, "Add h(c)·g′(c): differentiate f = h·g."), (D * gv + fv * gd, "Use h(c), not f(c), with g′(c) after dividing."), (D, "That is h′(c)."), (fv, "That is f(c)."), (-fd, "Check the signs.")]
        line = f"f = h·g gives f′({n_(c)}) = {par(D)}·{par(gv)} + {par(H)}·{par(gd)}"
    if D == 0:
        raise Degenerate
    b = H - D * c
    tail = f" {sg(b)}" if b else ""
    return val(rng, f"Let h(x) = {sym}, where f and g are differentiable. The line y = {coef(D, 'x')}{tail} is tangent to the graph of h at x = {n_(c)}. If g({n_(c)}) = {n_(gv)} and g′({n_(c)}) = {n_(gd)}, what is f′({n_(c)})?", fd, wrong,
               f"The tangent line gives h({n_(c)}) = {n_(H)} and h′({n_(c)}) = {n_(D)}, so f({n_(c)}) = {n_(fv)}. Then {line}, and f′({n_(c)}) = {n_(fd)}.")


def chain_table(rng, d):
    """Layers of the chain rule read from a table."""
    xs = [1, 2, 3, 4]
    f, g = rng.sample(xs, 4), rng.sample(xs, 4)
    fp, gp = [nz(rng, -5, 6) for _ in xs], [nz(rng, -5, 6) for _ in xs]
    T = lambda col, x: col[x - 1]
    kind = rng.choice(["xfg", "square", "x2", "triple"])
    if kind == "xfg":
        c = rng.choice([2, 3, 4])
        u = T(g, c)
        core = T(fp, u) * T(gp, c)
        sym, ans = "x·f(g(x))", T(f, u) + c * core
        wrong = [(core, "The product rule adds f(g(c)) and multiplies the rest by c."), (c * core, "The first term of the product rule, f(g(c)), is missing."), (T(f, u) + core, "The second term is multiplied by c."), (T(f, u) + c * T(fp, c) * T(gp, c), "f′ is evaluated at g(c), not at c."), (T(f, c) + c * core, "f is evaluated at g(c), not at c."), (T(f, u) + c * T(fp, u), "Multiply by g′(c).")]
        why = f"h′(x) = f(g(x)) + x·f′(g(x))·g′(x). At x = {c}, g({c}) = {u}, so h′({c}) = {n_(T(f, u))} + {c}·{par(T(fp, u))}·{par(T(gp, c))} = {n_(ans)}."
    elif kind == "square":
        c = rng.choice(xs)
        u = T(g, c)
        core = T(fp, u) * T(gp, c)
        sym, ans = "[f(g(x))]²", 2 * T(f, u) * core
        wrong = [(core * T(f, u), "The derivative of a square brings down a factor of 2."), (2 * T(f, u), "Multiply by the derivative of f(g(x))."), (2 * core, "The factor f(g(c)) is missing."), (2 * T(f, u) * T(fp, u), "Multiply by g′(c)."), (2 * T(f, c) * T(fp, c) * T(gp, c), "f and f′ are evaluated at g(c), not at c."), (core, "That is the derivative of f(g(x)) without the square."), (core * core, "The derivative of a square is not the square of the derivative.")]
        why = f"h′(x) = 2f(g(x))·f′(g(x))·g′(x). At x = {c}, g({c}) = {u}, so h′({c}) = 2·{n_(T(f, u))}·{par(T(fp, u))}·{par(T(gp, c))} = {n_(ans)}."
    elif kind == "x2":
        c = 2
        u = T(g, 4)
        sym, ans = "f(g(x²))", T(fp, u) * T(gp, 4) * 4
        wrong = [(T(fp, u) * T(gp, 4), "The derivative of x² is a third factor."), (T(fp, u) * T(gp, 4) * 2, "The derivative of x² at x = 2 is 4."), (T(fp, 4) * T(gp, 4) * 4, "f′ is evaluated at g(4)."), (T(fp, T(g, 2)) * T(gp, 2) * 4, "g and g′ are evaluated at x² = 4, not at 2."), (T(fp, T(g, 2)) * T(gp, 2), "g and g′ are evaluated at x² = 4, and x² has its own derivative."), (T(f, u) * T(gp, 4) * 4, "Use f′, not f, at g(4).")]
        why = f"h′(x) = f′(g(x²))·g′(x²)·2x. At x = 2, x² = 4 and g(4) = {u}, so h′(2) = {par(T(fp, u))}·{par(T(gp, 4))}·4 = {n_(ans)}."
    else:
        c = rng.choice([1, 2])
        u = T(f, 2 * c)
        sym, ans = "g(f(2x))", T(gp, u) * T(fp, 2 * c) * 2
        wrong = [(T(gp, u) * T(fp, 2 * c), "The derivative of 2x is a third factor."), (T(gp, T(f, c)) * T(fp, c) * 2, f"f and f′ are evaluated at 2x = {2 * c}, not at {c}."), (T(gp, 2 * c) * T(fp, 2 * c) * 2, "g′ is evaluated at f(2x)."), (T(fp, T(g, 2 * c)) * T(gp, 2 * c) * 2, "f is the inner function here and g the outer one."), (T(gp, u) * 2, "Multiply by f′(2x)."), (T(gp, T(f, c)) * T(fp, c), f"f and f′ are evaluated at 2x = {2 * c}, and 2x has its own derivative.")]
        why = f"h′(x) = g′(f(2x))·f′(2x)·2. At x = {c}, f({2 * c}) = {u}, so h′({c}) = {par(T(gp, u))}·{par(T(fp, 2 * c))}·2 = {n_(ans)}."
    return val(rng, f"The table gives values of the differentiable functions f and g and of their derivatives. If h(x) = {sym}, what is h′({c})?", ans, wrong, why,
               table("Values of f, g and their derivatives", ["x", "f", "f′", "g", "g′"], [[str(x), n_(T(f, x)), n_(T(fp, x)), n_(T(g, x)), n_(T(gp, x))] for x in xs]))


def chain_parameters(rng, d):
    """A derivative found with the chain rule, then solved for a constant."""
    kind = rng.choice(["log", "root", "exp", "sine"])
    if kind == "log":
        c, k = rng.randint(1, 3), rng.randint(1, 9)
        s = F(2 * k * c, k * c * c + 1)
        cc = "" if c == 1 else c * c
        return val(rng, f"Let f(x) = ln(kx² + 1), where k is a positive constant. If f′({c}) = {frac(s)}, what is the value of k?", k,
                   [(F(s, 2 * c), "Divide by the inside function: f′(x) = 2kx/(kx² + 1)."), (F(1) / (c * c / s - c * c) if c != c * c and s != 1 and c * c / s != c * c else 2 * k, "The derivative of kx² is 2kx."), (2 * k, "The derivative of kx² is 2kx: the 2 has been lost."), (F(k, 2), "The factor 2 from the derivative of kx² has been divided out twice."), (s * c, "Multiply out before you solve for k.")],
                   f"f′(x) = 2kx/(kx² + 1), so f′({c}) = {2 * c}k/({cc}k + 1) = {frac(s)}. Then {2 * c * s.denominator}k = {s.numerator}({cc}k + 1), which gives k = {k}.")
    if kind == "root":
        c, r = rng.randint(1, 5), rng.randint(2, 9)
        k = r * r - c * c
        if k == 0:
            raise Degenerate
        s = 3 * c * r
        return val(rng, f"Let f(x) = (x² + k)^(3/2), where k is a constant. If f′({c}) = {s}, what is the value of k?", k,
                   [(r * r, "That is c² + k. Subtract c²."), (r - c * c, "Square both sides before you subtract."), (4 * r * r - c * c, "f′(x) = (3/2)(x² + k)^(1/2)·2x: keep the factor 2x."), (r * r + c * c, "Subtract c², do not add it."), (r * r - c, "Subtract the square of c."), (r, "That is √(c² + k).")],
                   f"f′(x) = (3/2)√(x² + k)·2x = 3x√(x² + k). So {3 * c}√({c * c} + k) = {s}, √({c * c} + k) = {r}, and k = {r * r} − {c * c} = {n_(k)}.")
    if kind == "exp":
        c, k, A = rng.randint(2, 4), rng.randint(2, 9), rng.randint(2, 6)
        ratio = 2 * k * c
        return val(rng, f"Let f(x) = {A}e^(kx²), where k is a constant. If f′({c})/f({c}) = {ratio}, what is the value of k?", k,
                   [(F(ratio, c * c), "The derivative of kx² is 2kx."), (F(ratio, 2 * c * A), "The factor in front cancels in the quotient."), (F(ratio, c), "The derivative of kx² is 2kx."), (F(ratio, 2 * c * c), "The derivative of kx² is 2kx, not 2kx²."), (ratio, "Divide by the derivative of x² at the point."), (F(ratio, 2), "Divide by x as well.")],
                   f"f′(x) = {A}e^(kx²)·2kx = f(x)·2kx, so f′({c})/f({c}) = {2 * c}k = {ratio} and k = {k}.")
    k, A = rng.randint(2, 6), rng.randint(2, 9)
    if A == k:
        raise Degenerate
    n, slope = k * k, A * k
    return val(rng, f"The function y = A sin(kx), with A > 0 and k > 0, satisfies d²y/dx² = −{n}y for all x. The slope of its graph at x = 0 is {slope}. What is the value of A?", A,
               [(slope, f"The slope at x = 0 is Ak, not A. Divide by k = {k}."), (k, "That is the value of k, the other constant."), (F(slope, n), f"The coefficient {n} is k². Divide the slope by k, not by k²."), (slope * k, "The slope at x = 0 is Ak: divide by k, do not multiply."), (F(2 * slope, n), f"k² is {n}, so take its square root, not half of it."), (F(slope, 2 * k), f"cos 0 is 1, so the slope at x = 0 is Ak = {k}A.")],
               f"Each derivative brings out a factor of k, so d²y/dx² = −k²y. Then k² = {n} and k = {k}. The slope is dy/dx = Ak cos(kx), which is Ak at x = 0. So {k}A = {slope} and A = {A}.")


def implicit_tangents(rng, d):
    """Horizontal and vertical tangents of a tilted ellipse."""
    k, s = rng.randint(1, 5), rng.choice([1, -1])
    want = rng.choice(["horizontal", "vertical"])
    pts = lambda x, y: f"({n_(x)}, {n_(y)}) and ({n_(-x)}, {n_(-y)})"
    # x² + s·xy + y² = 3k²: dy/dx = −(2x + s·y)/(s·x + 2y)
    hor, ver = pts(k, -2 * k * s), pts(2 * k, -k * s)
    offh, offv = pts(k, 2 * k * s), pts(2 * k, k * s)
    right = hor if want == "horizontal" else ver
    notes = {hor: "At these points the numerator of dy/dx is 0, so the tangent is horizontal.", ver: "At these points the denominator of dy/dx is 0, so the tangent is vertical.",
             offh: f"At ({n_(k)}, {n_(2 * k * s)}) the left side of the equation is {7 * k * k}, so these points are not on the curve.", offv: f"At ({n_(2 * k)}, {n_(k * s)}) the left side of the equation is {7 * k * k}, so these points are not on the curve."}
    curve = f"x² {'+' if s > 0 else '−'} xy + y² = {3 * k * k}"
    cond = (f"2x {'+' if s > 0 else '−'} y = 0, so y = {'−' if s > 0 else ''}2x" if want == "horizontal" else f"{'' if s > 0 else '−'}x + 2y = 0, so x = {'−' if s > 0 else ''}2y")
    return say(rng, f"At which points is the line tangent to the curve {curve} {want}?", right, [(o, n) for o, n in notes.items() if o != right],
               f"Implicit differentiation gives dy/dx = −(2x {'+' if s > 0 else '−'} y)/({'' if s > 0 else '−'}x + 2y). The tangent is {want} where {cond}. Substituting in the curve gives 3{'x' if want == 'horizontal' else 'y'}² = {3 * k * k}, and the points are {right}.")


def implicit_second(rng, d):
    """A second derivative found implicitly: y′ has to be put back in."""
    kind = rng.choice(["circle", "hyperbola", "parabola"])
    if kind == "circle":
        p, q, r = rng.choice([(3, 4, 5), (4, 3, 5), (6, 8, 10), (8, 6, 10), (5, 12, 13), (12, 5, 13)])
        p, q = p * rng.choice([1, -1]), q * rng.choice([1, -1])
        eq, y1, ans = f"x² + y² = {r * r}", F(-p, q), F(-r * r, q ** 3)
        wrong = [(-ans, "Check the sign: this half of the circle bends the other way."), (F(-1, q), "y also changes with x: use the quotient rule on −x/y."), (F(-(q - p), q * q), "Differentiating y gives y′, not 1."), (F(p * p - q * q, q ** 3), "Check the sign of the term with y′."), (y1, "That is dy/dx."), (F(-r * r, q * q), "The denominator is y³ after y′ = −x/y is substituted.")]
        work = "dy/dx = −x/y and d²y/dx² = −(y − x·y′)/y² = −(x² + y²)/y³"
    elif kind == "hyperbola":
        p, q = rng.choice([(5, 3), (5, 4), (3, 1), (3, 2), (4, 2), (4, 1), (7, 5), (6, 2)])
        p, q = p * rng.choice([1, -1]), q * rng.choice([1, -1])
        c = p * p - q * q
        eq, y1, ans = f"x² − y² = {c}", F(p, q), F(-c, q ** 3)
        wrong = [(-ans, "Check the sign of the numerator, y² − x²."), (F(1, q), "y also changes with x: use the quotient rule on x/y."), (F(q - p, q * q), "Differentiating y gives y′, not 1."), (F(p * p + q * q, q ** 3), "The quotient rule subtracts the second term."), (y1, "That is dy/dx."), (F(-c, q * q), "The denominator is y³ after y′ = x/y is substituted.")]
        work = "dy/dx = x/y and d²y/dx² = (y − x·y′)/y² = (y² − x²)/y³"
    else:
        a, q = rng.randint(1, 5), nz(rng, -3, 3)
        k = 2 * a
        if q * q % k and F(q * q, k).denominator > 4:
            raise Degenerate
        p = F(q * q, k)
        eq, y1, ans = f"y² = {k}x", F(a, q), F(-a * a, q ** 3)
        wrong = [(-ans, "Check the sign: differentiating 1/y gives −1/y²."), (F(-a, q * q), "Multiply by y′: y changes with x."), (y1, "That is dy/dx."), (F(-a * a, q * q), "Substituting y′ = " + str(a) + "/y brings in another factor of y."), (F(a, q ** 3), "Square the constant and check the sign."), (F(-k * k, q ** 3), f"dy/dx is {k}/(2y).")]
        work = f"dy/dx = {a}/y and d²y/dx² = −({a}/y²)·y′ = −{a * a}/y³"
        return val(rng, f"If {eq}, what is d²y/dx² at the point ({frac(p)}, {n_(q)})?", ans, wrong, f"{work}. At the point this is {frac(ans)}.", fmt=frac)
    return val(rng, f"If {eq}, what is d²y/dx² at the point ({n_(p)}, {n_(q)})?", ans, wrong, f"{work}. At the point this is {frac(ans)}.", fmt=frac)


def inverse_linear(rng, d):
    """The tangent line of an inverse function, with a tempting wrong row in the table."""
    xs = sorted(rng.sample(range(1, 9), 3))
    a, p = xs[0], xs[1]                       # f(a) = p, and p is also a row of the table
    s1, s2, s3 = rng.choice([2, 4, 5]), rng.choice([2, 3, 4, 5, 10]), rng.randint(2, 6)
    q = p + rng.randint(2, 6)
    if s1 == s2 or q <= p or q in xs[:2]:
        raise Degenerate
    r = q + rng.randint(2, 6)
    dx = F(rng.choice([1, 2, 3, 4]), 10) * rng.choice([1, -1])
    ans = a + dx / s1
    x = p + dx
    return val(rng, f"The differentiable function f is increasing, and selected values are given in the table. Let g be the inverse of f. What value does the line tangent to the graph of g at x = {p} give as an approximation of g({n_(x)})?", ans,
               [(a + dx * s1, "The slope of the inverse is the reciprocal of f′."), (a + dx / s2, f"The slope is 1/f′(g({p})) = 1/f′({a}), not 1/f′({p})."), (a - dx / s1, "Check the sign of the change in x."), (q + dx * s2, "That approximates f, not its inverse."), (a + dx, f"Multiply the change in x by the slope 1/f′({a})."), (p + dx / s1, f"g({p}) is the input at which f equals {p}."), (a + dx * s2, f"The slope is 1/f′({a}).")],
               f"f({a}) = {p}, so g({p}) = {a} and g′({p}) = 1/f′({a}) = 1/{s1}. The line gives {a} {'+' if dx > 0 else '−'} {n_(abs(dx))}/{s1} = {n_(float(ans))}.",
               table("Selected values of f and f′", ["x", "f(x)", "f′(x)"], [[str(a), str(p), str(s1)], [str(p), str(q), str(s2)], [str(xs[2]), str(max(r, q + 1)), str(s3)]]), fmt=lambda v: n_(float(v)))


# =========================================================================== Unit 4: contexts

def speeding_up(rng, d):
    """Speed rises when velocity and acceleration have the same sign."""
    a = rng.randint(1, 4)
    b = a + 2 * rng.randint(1, 3)
    mid = (a + b) // 2
    x = poly([1, -3 * mid, 3 * a * b, rng.randint(0, 9)]).replace("x", "t")
    parts = {"up": f"{a} < t < {mid} and t > {b}", "down": f"0 < t < {a} and {mid} < t < {b}", "a>0": f"t > {mid}", "v>0": f"0 < t < {a} and t > {b}", "v<0": f"{a} < t < {b}", "a<0": f"0 < t < {mid}"}
    want = rng.choice(["up", "down"])
    notes = {"up": "There velocity and acceleration have the same sign, so the speed is increasing.", "down": "There velocity and acceleration have opposite signs, so the speed is decreasing.",
             "a>0": "There the acceleration is positive, which is not enough: the sign of the velocity matters too.", "v>0": "There the velocity is positive: the particle moves to the right.",
             "v<0": "There the velocity is negative: the particle moves to the left.", "a<0": "There the acceleration is negative, which is not enough: the sign of the velocity matters too."}
    wrong = [("down" if want == "up" else "up"), "v>0", rng.choice(["a>0", "v<0", "a<0"])]
    return say(rng, f"A particle moves along the x-axis with position x(t) = {x} for t ≥ 0. On which intervals is the speed of the particle {'increasing' if want == 'up' else 'decreasing'}?", parts[want], [(parts[w], notes[w]) for w in wrong],
               f"v(t) = 3(t − {a})(t − {b}) and a(t) = 6(t − {mid}). The speed {'increases where v and a have the same sign' if want == 'up' else 'decreases where v and a have opposite signs'}: {parts[want]}.")


def total_distance(rng, d):
    """Distance needs the turning points; displacement does not."""
    a = rng.randint(1, 3)
    b = a + 2 * rng.randint(1, 2)
    T = rng.choice([b, b + 1, b + 2])
    x = lambda t: t ** 3 - F(3 * (a + b), 2) * t * t + 3 * a * b * t
    legs = [x(a) - x(0), x(b) - x(a), x(T) - x(b)]
    dist, disp = sum(abs(v) for v in legs), x(T) - x(0)
    v = poly([3, -3 * (a + b), 3 * a * b]).replace("x", "t")
    speed = lambda t: abs(3 * (t - a) * (t - b))
    return val(rng, f"A particle moves along the x-axis with velocity v(t) = {v} meters per second. What is the total distance, in meters, that it travels from t = 0 to t = {T}?", dist,
               [(abs(disp), "That is the displacement. The particle turns around on the way."), (abs(legs[0]) + abs(legs[1]) if T > b else abs(legs[0]), "Part of the trip is missing."), (abs(legs[1]), "That is only the part traveled to the left."), (legs[0] + abs(legs[2]), "That is only the part traveled to the right."), (2 * dist - abs(disp) if disp else 2 * dist, "Add each leg once."), (speed(T) * T, "The velocity is not constant."), (dist + abs(legs[1]), "The part traveled to the left has been counted twice.")],
               f"v(t) = 3(t − {a})(t − {b}) changes sign at t = {a}" + (f" and t = {b}" if T > b else "") + ". The legs are " + ", ".join(n_(abs(l)) for l in legs if l) + f" meters, and they add to {n_(dist)}.")


# (what the function gives, its letter, a noun for it, unit of its value, when, plural time unit, singular)
RATES = [
    ("the rate, in gallons per hour, at which water leaves a tank", "W", "the rate at which water leaves the tank", "gallons per hour", "hours after noon", "hour"),
    ("the speed, in meters per second, of a cyclist", "S", "the speed of the cyclist", "meters per second", "seconds after the start", "second"),
    ("the rate, in people per minute, at which visitors enter a museum", "E", "the rate at which visitors enter", "people per minute", "minutes after opening", "minute"),
    ("the rate, in liters per day, at which a dairy uses milk", "M", "the rate at which the dairy uses milk", "liters per day", "days after June 1", "day"),
    ("the power, in kilowatts, drawn by a greenhouse", "K", "the power drawn by the greenhouse", "kilowatts", "hours after sunrise", "hour"),
]
INVERSES = [
    ("C(w) is the cost, in dollars, of roasting w kilograms of coffee, and C is increasing", "C", "When the cost is ${a}, one more dollar pays for about {v} kilogram more.", [
        ("When {a} kilograms are roasted, one more kilogram adds about ${v} to the cost.", "That describes C′({a}). The input of the inverse is a cost."),
        ("When the cost is ${a}, one more kilogram adds about ${v} to the cost.", "The derivative of the inverse is measured in kilograms per dollar."),
        ("A cost of ${a} pays for about {v} kilogram of coffee in all.", "That describes the value of the inverse, not its derivative.")]),
    ("H(t) is the height, in centimeters, of a sunflower t days after planting, and H is increasing", "H", "When the plant is {a} cm tall, it needs about {v} day to grow one more centimeter.", [
        ("On day {a}, the plant is growing at about {v} centimeter per day.", "That describes H′({a}). The input of the inverse is a height."),
        ("When the plant is {a} cm tall, it is growing at about {v} centimeter per day.", "The derivative of the inverse is measured in days per centimeter."),
        ("The plant reaches a height of {a} cm about {v} day after it was planted.", "That describes the value of the inverse, not its derivative.")]),
    ("V(h) is the volume, in liters, of water in a basin filled to a depth of h centimeters, and V is increasing", "V", "When the basin holds {a} liters, one more liter raises the water about {v} cm.", [
        ("When the water is {a} cm deep, one more centimeter takes about {v} liter.", "That describes V′({a}). The input of the inverse is a volume."),
        ("When the basin holds {a} liters, one more centimeter of depth takes about {v} liter.", "The derivative of the inverse is measured in centimeters per liter."),
        ("When the basin holds {a} liters, the water in it is about {v} cm deep.", "That describes the value of the inverse, not its derivative.")]),
]


def derivative_meaning(rng, d):
    """Derivatives of rates and of inverse functions, in words with units."""
    if rng.random() < 0.6:
        what, L, noun, unit, when, one = rng.choice(RATES)
        a, v = rng.randint(3, 12), rng.choice([0.4, 0.5, 0.6, 0.8, 1.2, 1.5] if L == "S" else [2, 3, 4, 5, 6, 8]) * rng.choice([1, -1])
        rise, fall = ("rising", "falling") if v > 0 else ("falling", "rising")
        N = noun[0].upper() + noun[1:]
        return say(rng, f"{L}(t) is {what} t {when}. Which is the best interpretation of {L}′({a}) = {n_(v)}?", f"At t = {a}, {noun} is {rise} by about {n_(abs(v))} {unit} each {one}.",
                   [(f"At t = {a}, {noun} is {n_(abs(v))} {unit}, and it is {rise}.", f"That gives {n_(abs(v))} as the value of {L}({a}), not of its derivative."),
                    (f"From t = 0 to t = {a}, {noun} {'rose' if v > 0 else 'fell'} by a total of {n_(abs(v))} {unit}.", f"A derivative describes one moment, not the change since t = 0."),
                    (f"At t = {a}, {noun} is {fall} by about {n_(abs(v))} {unit} each {one}.", f"The derivative is {'positive' if v > 0 else 'negative'}, so the quantity is {rise} at that moment."),
                    (f"{N} is {rise} by {n_(abs(v))} {unit} each {one} at all times.", f"The derivative is given only at t = {a}.")],
                   f"{L}′({a}) is the rate at which {L} itself changes at t = {a}, in {unit} per {one}. It is {'positive, so the quantity is rising' if v > 0 else 'negative, so the quantity is falling'}.")
    setting, L, right, wrong = rng.choice(INVERSES)
    a, v = rng.choice([20, 30, 40, 60, 80, 120]), rng.choice([0.2, 0.25, 0.4, 0.5, 0.8])
    fill = lambda s: s.replace("{a}", str(a)).replace("{v}", n_(v))
    return say(rng, f"{setting}. Which is the best interpretation of ({L}⁻¹)′({a}) = {n_(v)}?", fill(right), [(fill(o), fill(n)) for o, n in wrong],
               f"The inverse takes a value of {L} and gives back the input. Its derivative at {a} is the change in the input for each unit of change in {L}, when {L} is {a}.")


def cone_rates(rng, d):
    """Water in a cone: two variables until similar triangles remove one."""
    H = rng.choice([6, 8, 9, 10, 12, 15])
    R = rng.choice([r for r in range(2, 9) if r < H])
    a = F(R, H)
    h = rng.choice([x for x in range(2, H)])
    r = a * h
    if a.denominator > 4 or r.denominator > 2:
        raise Degenerate
    kind = rng.choice(["depth", "volume", "leak"])
    of = lambda q: f"({pi(q)})" if "/" in pi(q) else pi(q)
    tank = f"A tank has the shape of a cone with its point at the bottom. It is {H} feet tall, and its top has a radius of {R} feet."
    sim = f"By similar triangles the radius of the water is r = {'' if a == 1 else frac(a) if a.denominator == 1 else '(' + frac(a) + ')'}h, so V = (1/3)πr²h = {of(a * a / 3)}h³ and dV/dt = {of(a * a)}h²·dh/dt."
    if kind == "volume":
        v = F(rng.choice([1, 2, 3, 4]), rng.choice([2, 3, 4]))
        ans = a * a * h * h * v
        return val(rng, f"{tank} Water flows in so that the depth increases at {frac(v)} foot per minute. How fast, in cubic feet per minute, is the volume of water increasing when the depth is {h} feet?" if v <= 1 else f"{tank} Water flows in so that the depth increases at {frac(v)} feet per minute. How fast, in cubic feet per minute, is the volume of water increasing when the depth is {h} feet?", times_pi(ans),
                   [(times_pi(F(R * R) * v), "Use the radius of the water at this depth, not that of the tank."), (times_pi(ans / 3), "The radius of the water changes too: write r in terms of h before you differentiate."), (times_pi(h * h * v), "The radius of the water is not equal to its depth."), (times_pi(2 * r * h * v / 3), "Write r in terms of h first, so that there is one variable."), (times_pi(3 * ans), "Differentiating h³ gives 3h², which cancels the 1/3."), (times_pi(a * h * h * v), "Square the ratio of radius to height.")],
                   f"{sim} At h = {h} this is {of(a * a * h * h)}({frac(v)}) = {pi(ans)}.")
    if kind == "leak":
        out = rng.randint(2, 5)
        net = rng.randint(2, 9)
        flow = f"Water flows in at {net + out} cubic feet per minute and leaks out at {out} cubic feet per minute."
        extra = [(over_pi(F(net + out) / (r * r)), "Subtract the water that leaks out.")]
    else:
        net, flow, extra = rng.randint(2, 12), None, []
        flow = f"Water flows in at {net} cubic feet per minute."
    ans = F(net) / (r * r)
    if ans.denominator > 60:
        raise Degenerate
    return val(rng, f"{tank} {flow} How fast, in feet per minute, is the depth of the water increasing when the water is {h} feet deep?", over_pi(ans),
               extra + [(over_pi(F(net, R * R)), "Use the radius of the water at this depth, not that of the tank."), (over_pi(3 * ans), "The radius of the water changes too: write r in terms of h before you differentiate."), (over_pi(F(net, h * h)), "The radius of the water is not equal to its depth."), (over_pi(F(net) / (a * h * h)), "Square the ratio of radius to height."), (over_pi(ans / 3), "Differentiating h³ gives 3h², which cancels the 1/3.")],
               f"{sim} {'The net rate is ' + str(net) + '. ' if kind == 'leak' else ''}At h = {h}, {net} = {of(r * r)}·dh/dt, so dh/dt = {over_pi(ans)[1]}.")


def mixed_rates(rng, d):
    """Set up the relation first: an angle, a shadow, a fixed area."""
    kind = rng.choice(["angle", "shadow", "area", "ladder"])
    if kind == "angle":
        D, h, hyp = rng.choice([(3, 4, 5), (4, 3, 5), (6, 8, 10), (8, 6, 10), (5, 12, 13), (12, 5, 13), (1, 1, 0), (2, 2, 0), (3, 3, 0)])
        u = rng.choice([10, 20, 100])
        v = rng.choice([40, 60, 80, 100, 120]) if u == 100 else rng.choice([2, 3, 4, 5, 6, 8])
        thing, lies = ("rocket", "a launch pad") if u == 100 else ("balloon", "a point")
        dist, ht = D * u, h * u
        ans = F(v * dist, dist * dist + ht * ht)
        return val(rng, f"A {thing} rises straight up from {lies} on level ground {dist} meters from an observer, also on the ground. It rises at {v} meters per second. How fast, in radians per second, is the observer's angle of elevation to the {thing} increasing when the {thing} is {ht} meters high?", ans,
                   [(F(v, dist), "Multiply by cos²θ: the derivative of tan θ is sec²θ·dθ/dt."), (F(v * (dist * dist + ht * ht), dist ** 3), "Divide by sec²θ, do not multiply."), (F(v, ht), "The height changes and the horizontal distance is fixed: tan θ = height/distance."), (F(v * ht, dist * dist + ht * ht), "Use the fixed distance in tan θ = h/d and in cos θ."), (F(ht, dist), "That is tan θ at this moment."), (F(v * dist, (dist + ht) ** 2), "The square of the hypotenuse is d² + h².")],
                   f"tan θ = h/{dist}, so sec²θ·dθ/dt = (1/{dist})·dh/dt. At this moment cos²θ = {dist}²/({dist}² + {ht}²), and dθ/dt = {v}·{dist}/({dist}² + {ht}²) = {frac(ans)}.", fmt=frac)
    if kind == "shadow":
        H, p = rng.choice([(15, 6), (18, 6), (20, 5), (16, 6), (12, 4), (15, 5), (24, 6), (10, 5), (12, 6)])
        v = rng.choice([2, 3, 4, 5, 6])
        tip, sh = F(v * H, H - p), F(v * p, H - p)
        which = rng.choice(["tip", "shadow"])
        ans = tip if which == "tip" else sh
        ask_ = "the tip of the shadow moving along the ground" if which == "tip" else "the length of the shadow increasing"
        return val(rng, f"A person {p} feet tall walks at {v} feet per second straight away from a street light that is {H} feet high. How fast, in feet per second, is {ask_}?", ans,
                   [(sh if which == "tip" else tip, "That is the rate at which the shadow grows." if which == "tip" else "That is the speed of the tip, which includes the walking speed."), (v, "The shadow also changes length as the person walks."), (F(v * p, H), "The shadow and the whole distance form similar triangles: compare s/" + str(p) + f" with (x + s)/{H}."), (F(v * H, p), "The similar triangles have bases s and x + s."), (F(v * (H - p), p), "The ratio is upside down."), (F(v * (H - p), H), "The ratio is upside down.")],
                   f"Let x be the distance walked and s the length of the shadow. Similar triangles give s/{p} = (x + s)/{H}, so s = ({frac(F(p, H - p))})x and ds/dt = {frac(sh)}." + (f" The tip is at x + s, so it moves at {v} + {frac(sh)} = {frac(tip)}." if which == "tip" else ""), fmt=frac)
    if kind == "area":
        l, w, v = rng.randint(6, 20), rng.randint(3, 12), rng.randint(2, 6)
        ans = F(-w * v, l)
        if l == w or ans.denominator > 8:
            raise Degenerate
        return val(rng, f"The length of a rectangle increases at {v} centimeters per second while its area stays constant. At what rate, in centimeters per second, is the width changing when the length is {l} centimeters and the width is {w} centimeters?", ans,
                   [(-ans, "The width must shrink for the area to stay the same."), (-v, "Equal and opposite rates would keep the perimeter constant, not the area."), (F(-l * v, w), "The ratio is upside down: l·dw/dt = −w·dl/dt."), (F(-v, l), "The width multiplies the rate of the length."), (F(-l, w), "The rate of change of the length has been left out."), (0, "The width has to change if the length does.")],
                   f"A = lw is constant, so 0 = l·dw/dt + w·dl/dt. Then {l}·dw/dt = −{w}·{v} and dw/dt = {frac(ans)}.", fmt=frac)
    x, y, L = rng.choice([(6, 8, 10), (8, 6, 10), (5, 12, 13), (12, 5, 13), (9, 12, 15), (12, 9, 15)])
    v = rng.choice([1, 2, 3, 4])
    ans = F(-v, y)
    return val(rng, f"A {L}-foot ladder leans against a vertical wall. Its foot slides away from the wall at {v} feet per second. At what rate, in radians per second, is the angle between the ladder and the ground changing when the foot is {x} feet from the wall?".replace("at 1 feet", "at 1 foot"), ans,
               [(-ans, "The angle shrinks as the foot slides out."), (F(-v * x, y), "That is the rate at which the top slides down, in feet per second."), (F(-v, x), "Differentiating cos θ gives −sin θ, and sin θ uses the height."), (F(-v, L), "Divide by sin θ as well."), (F(-v * L, y), "cos θ = x/L: keep the length of the ladder in the denominator."), (F(-v * y, L * L), "Divide by sin θ, do not multiply.")],
               f"cos θ = x/{L}, so −sin θ·dθ/dt = {frac(F(v, L))}. The top is {y} feet up, so sin θ = {y}/{L}, and dθ/dt = {frac(ans)}.", fmt=frac)


def linear_bound(rng, d):
    """A tangent line estimate, and on which side of the truth it lies."""
    c, p, s = rng.randint(1, 6), rng.randint(-3, 9), nz(rng, -5, 6)
    dx = rng.choice([0.1, 0.2, 0.3, 0.4]) * rng.choice([1, -1])
    up = rng.random() < 0.5
    x = round(c + dx, 1)
    est, bad = round(p + s * dx, 2), round(p - s * dx, 2)
    side = ("less", "greater") if up else ("greater", "less")
    told = rng.choice([f"f″(x) {'>' if up else '<'} 0 for all x", f"the graph of f is concave {'up' if up else 'down'} everywhere", f"f′ is {'increasing' if up else 'decreasing'} for all x"])
    return grid(rng, f"The function f is twice differentiable, and {told}. If f({c}) = {n_(p)} and f′({c}) = {n_(s)}, which statement about the tangent line approximation of f({n_(x)}) at x = {c} is true?",
                (f"It is {n_(est)}", f"It is {n_(bad)}"), (f"which is {side[0]} than f({n_(x)})", f"which is {side[1]} than f({n_(x)})"),
                (f"The change in x is {n_(dx)}, so the estimate is {n_(p)} + {par(s)}·{par(dx)}.", f"The graph is concave {'up' if up else 'down'}, so it lies {'above' if up else 'below'} its tangent lines.", "Check both the arithmetic and the concavity."),
                f"The line gives {n_(p)} + {par(s)}·{par(dx)} = {n_(est)}. The graph is concave {'up' if up else 'down'}, so it lies {'above' if up else 'below'} the tangent line and the estimate is {'too small' if up else 'too large'}.")


def lhopital_choice(rng, d):
    """L'Hôpital's rule run backward, and a case where it does not apply."""
    kind = rng.choice(["cos", "exp", "table", "table", "square"])
    if kind == "cos":
        k = rng.randint(2, 9)
        L = F(k * k, 2)
        return val(rng, f"The limit of (1 − cos(kx))/x² as x approaches 0 is {n_(L)}, where k > 0. What is the value of k?", k,
                   [(L, "Applying the rule twice gives k²/2, not k."), (2 * L, "That is k²: take its square root."), surd_pair(k * k, 2, "Multiply by 2 before you take the root."), (2 * k, "The second derivative of x² is 2, and k²/2 is the limit."), (F(k, 2), "k² is twice the limit.")],
                   f"Applying L'Hôpital's rule twice gives k sin(kx)/(2x), then k² cos(kx)/2, which approaches k²/2 = {n_(L)}. So k² = {k * k} and k = {k}.")
    if kind == "exp":
        k, b = rng.randint(2, 7), rng.randint(2, 5)
        L = F(k * k, 2 * b)
        return val(rng, f"What is the limit of (e^({k}x) − 1 − {k}x)/({b}x²) as x approaches 0?", L,
                   [(F(k, 2 * b), "The second derivative of the numerator has a factor of k²."), (F(k * k, b), "The second derivative of x² is 2."), (0, "After one use of the rule the form is still 0/0. Use it again."), (F(k, b), "Use the rule twice, with the chain rule each time."), (F(1, 2 * b), "The chain rule brings out a factor each time."), (F(k * k, 2), "Keep the coefficient of the denominator.")],
                   f"The form is 0/0. One use of L'Hôpital's rule gives ({k}e^({k}x) − {k})/({2 * b}x), still 0/0; a second gives {k * k}e^({k}x)/{2 * b}, which approaches {frac(L)}.", fmt=frac)
    c = rng.randint(1, 5)
    if kind == "square":
        q, s = rng.randint(2, 6), nz(rng, -4, 6)
        return val(rng, f"The differentiable function f satisfies f({c}) = {q} and f′({c}) = {n_(s)}. What is the limit of ([f(x)]² − {q * q})/(x − {c}) as x approaches {c}?", 2 * q * s,
                   [(q * s, "The derivative of the square brings down a factor of 2."), (2 * q, "Multiply by f′(c): the chain rule."), (0, "Both the numerator and the denominator approach 0."), (s * s, "The derivative of a square is not the square of the derivative."), (2 * s, "The factor f(c) is missing."), (s, "That is the limit of (f(x) − f(c))/(x − c).")],
                   f"The form is 0/0. Differentiating the numerator and the denominator gives 2f(x)·f′(x)/1, which approaches 2·{q}·{par(s)} = {n_(2 * q * s)}.")
    fv, gv = rng.sample([v for v in range(-5, 8) if v], 2)
    fd, gd = nz(rng, -6, 8), nz(rng, -6, 8)
    zero = rng.random() < 0.55
    u, w = (fv, gv) if zero else (fv - nz(rng, 1, 6), gv)
    if not zero:
        w = gv - nz(rng, 1, 6)
    top, bot = fv - u, gv - w
    ratio, vals = F(fd, gd), F(fv, gv)
    ans = ratio if zero else F(top, bot)
    if u == 0 or w == 0 or (not zero and ans == ratio):
        raise Degenerate
    return val(rng, f"The functions f and g are differentiable, with the values in the table. What is the limit of (f(x) {sg(-u)})/(g(x) {sg(-w)}) as x approaches {c}?", ans,
               [(ratio, f"L'Hôpital's rule needs 0/0 or ∞/∞. Here the numerator approaches {n_(top)} and the denominator {n_(bot)}."), (vals, "Subtract the constants before you divide."), (F(fd * gv - fv * gd, gv * gv), "The rule uses the quotient of the derivatives, not the derivative of the quotient." if zero else "That is the derivative of the quotient. The question asks for its limit."), (1 / ratio, "The quotient is upside down." if zero else "No derivative is needed: neither part approaches 0."), (F(fv * fd, gv * gd), "Use the derivatives alone." if zero else "No derivative is needed: neither part approaches 0."), (0, "A numerator of 0 does not settle a 0/0 form." if zero else "Substitute the values from the table."), (1, "Two expressions that both approach 0 need not have the ratio 1." if zero else "Substitute the values from the table.")],
               (f"f(x) {sg(-u)} and g(x) {sg(-w)} both approach 0, so L'Hôpital's rule applies: the limit is f′({c})/g′({c}) = {frac(ans)}." if zero else
                f"The numerator approaches {n_(top)} and the denominator {n_(bot)}. That is not an indeterminate form, so substitute: the limit is {frac(ans)}."),
               table(f"Values at x = {c}", ["f", "f′", "g", "g′"], [[n_(fv), n_(fd), n_(gv), n_(gd)]]), fmt=frac)


def surd_pair(n, k, note):
    """(√(n)/√k as a value, note) written √(n/k) in simplest form."""
    q = F(n, k)
    return surd(F(1, q.denominator), q.numerator * q.denominator), note


# =========================================================================== Unit 5: theorems and curves

def mvt_functions(rng, d):
    """Which function meets the conditions? The trouble spot is inside for three, outside for one."""
    a = rng.randint(-2, 3)
    b = a + rng.choice([4, 6, 8])
    inside = lambda: rng.randint(a + 1, b - 1)
    outside = lambda: rng.choice([a - 3, a - 2, a - 1, b + 1, b + 2, b + 3])
    forms = [("|{x}|", "it has a corner", True), ("({x})^(2/3)", "it has a cusp", True), ("({x})^(1/3)", "its tangent line is vertical", True), ("1/({x})", "it is not continuous", False), ("1/({x})²", "it is not continuous", False)]
    picked = rng.sample(forms, 4)
    show = lambda form, c: "f(x) = " + (form.format(x=xm(c)).replace("(x)", "x") if c == 0 else form.format(x=xm(c)))
    form, _, _ = picked[0]
    if form == "({x})^(1/3)" and rng.random() < 0.5:
        spot, extra = a, f"Its tangent is vertical only at the endpoint x = {n_(a)}, where the theorem does not ask for a derivative."
    else:
        spot, extra = outside(), "The point where it would fail lies outside the interval."
    wrong = []
    for form2, fault, cont in picked[1:]:
        c = inside()
        wrong.append((show(form2, c), f"At x = {n_(c)}, inside the interval, {fault}" + (", so it is not differentiable there." if cont else ".")))
    right = show(form, spot)
    return say(rng, f"Which function satisfies the hypotheses of the Mean Value Theorem on the closed interval [{n_(a)}, {n_(b)}]?", right, wrong,
               f"The theorem needs f to be continuous on [{n_(a)}, {n_(b)}] and differentiable on ({n_(a)}, {n_(b)}). Only {right} is both. {extra}")


def theorem_statements(rng, d):
    """What a table of values does and does not guarantee."""
    xs = sorted(rng.sample(range(0, 13), 4))
    ys = [rng.randint(-8, 16) for _ in xs]
    slope = lambda i, j: F(ys[j] - ys[i], xs[j] - xs[i])
    pairs = [(i, j) for i, j in combinations(range(4), 2) if slope(i, j).denominator == 1]
    if len(set(ys)) < 4 or not pairs:
        raise Degenerate
    known = lambda i, j: [slope(p, p + 1) for p in range(i, j)]
    span = lambda i, j: f"{xs[i]} < c < {xs[j]}"
    D = lambda i, j, v: f"f′(c) = {n_(v)} for some c with {span(i, j)}"
    V = lambda i, j, v: f"f(c) = {n_(v)} for some c with {span(i, j)}"
    options = []
    # derivative statements that are not guaranteed: outside the range of the slopes between entries
    for i, j in combinations(range(4), 2):
        lo, hi = min(known(i, j)), max(known(i, j))
        for v in {int(slope(i, j)) + e for e in (-3, -2, 2, 3)} | {ys[j] - ys[i], ys[j], -int(slope(i, j)) or 7}:
            if not lo <= v <= hi:
                options.append((D(i, j, v), f"The average rate of change from x = {xs[i]} to x = {xs[j]} is {frac(slope(i, j))}. The table does not force a slope of {n_(v)} there."))
    vals = []
    for i, j in combinations(range(4), 2):
        lo, hi = min(ys[i:j + 1]), max(ys[i:j + 1])
        for v in (lo - 1, lo - 2, hi + 1, hi + 2):
            vals.append((V(i, j, v), f"{n_(v)} is not between values of f in that part of the table. f might reach it, but nothing guarantees it."))
    options.sort()
    rng.shuffle(options)
    rng.shuffle(vals)
    if rng.random() < 0.55:
        i, j = rng.choice(pairs)
        s = int(slope(i, j))
        right, why = D(i, j, s), f"f is differentiable, so the Mean Value Theorem applies: (f({xs[j]}) − f({xs[i]}))/({xs[j]} − {xs[i]}) = {n_(s)}, and f′ takes that value between them."
        wrong = options[:1] + vals[:1] + (options[1:2] if rng.random() < 0.5 else vals[1:2])
    else:
        i = rng.randrange(3)
        lo, hi = sorted((ys[i], ys[i + 1]))
        if hi - lo < 2:
            raise Degenerate
        v = rng.randint(lo + 1, hi - 1)
        right, why = V(i, i + 1, v), f"A differentiable function is continuous, and {n_(v)} lies between f({xs[i]}) = {n_(ys[i])} and f({xs[i + 1]}) = {n_(ys[i + 1])}. The Intermediate Value Theorem gives the value c."
        wrong = options[:1] + vals[:1] + (options[1:2] if rng.random() < 0.5 else vals[1:2])
    if len(wrong) < 3 or right in [w for w, _ in wrong]:
        raise Degenerate
    return say(rng, "The function f is differentiable for all real numbers. Selected values are given in the table. Which statement must be true?", right, wrong, why, table("Selected values of f", ["x", "f(x)"], [[str(x), n_(y)] for x, y in zip(xs, ys)]))


def slope_bounds(rng, d):
    """Bounds on f′ give bounds on f."""
    a, w = rng.randint(0, 4), rng.randint(2, 6)
    b = a + w
    lo = rng.randint(-3, 3)
    hi = lo + rng.randint(2, 5)
    start = rng.random() < 0.6
    p = rng.randint(-5, 12)
    big = rng.random() < 0.5
    if start:
        ans = p + w * (hi if big else lo)
        given, target, wrong_side = f"f({a}) = {n_(p)}", f"f({b})", p + w * (lo if big else hi)
        why = f"By the Mean Value Theorem, f({b}) − f({a}) = f′(c)·{w} for some c, so it is {'at most' if big else 'at least'} {par(hi if big else lo)}·{w} = {n_(w * (hi if big else lo))}. Then f({b}) is {'at most' if big else 'at least'} {n_(ans)}."
    else:
        ans = p - w * (lo if big else hi)
        given, target, wrong_side = f"f({b}) = {n_(p)}", f"f({a})", p - w * (hi if big else lo)
        why = f"By the Mean Value Theorem, f({b}) − f({a}) = f′(c)·{w} for some c. f({a}) is {'greatest when f rises the least' if big else 'least when f rises the most'}: {n_(p)} − {par(lo if big else hi)}·{w} = {n_(ans)}."
    e = hi if big else lo
    return val(rng, f"The function f is differentiable, with {given} and {n_(lo)} ≤ f′(x) ≤ {n_(hi)} for all x. What is the {'greatest' if big else 'least'} possible value of {target}?", ans,
               [(wrong_side, f"That is the {'least' if big else 'greatest'} possible value."), (p + e, f"The bound on the slope applies to each unit of x, and the interval is {w} units long."), (p + b * e if start else p - b * e, f"Multiply by the length of the interval, {w}."), (w * e, "That is the change in f. Combine it with the known value."), (p + w * F(lo + hi, 2) if start else p - w * F(lo + hi, 2), "Use the extreme slope, not the middle one."), (p - w * e if start else p + w * (lo if big else hi), "Check the direction in which f changes.")], why)


def relative_extreme_line(rng, d):
    """g(x) = f(x) − kx: compare f′ with k on its graph."""
    for _ in range(400):                       # few random graphs have every crossing on the grid
        try:
            return _extreme_line(rng, [rng.randint(-3, 5) for _ in range(5)], nz(rng, -2, 3))
        except Degenerate:
            continue
    raise Degenerate


def _extreme_line(rng, ys, k):
    pts = [(2 * i, y) for i, y in enumerate(ys)]

    def crossings(level):
        out = {}
        for x in range(1, 8):
            l, mid, r = (at(pts, x + e) for e in (-1, 0, 1))
            if mid == level and (l - level) * (r - level) < 0:
                out[x] = "max" if l > level else "min"
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if (y0 - level) * (y1 - level) < 0 and (x0 + (level - y0) * F(x1 - x0, y1 - y0)).denominator != 1:
                raise Degenerate
        return out
    atk, at0 = crossings(k), crossings(0)
    want = rng.choice(["max", "min"])
    hit = [x for x, t in atk.items() if t == want]
    if len(hit) != 1:
        raise Degenerate
    ans = hit[0]
    wrong = [(x, f"There f′ crosses {n_(k)} the other way, so g has a relative {'minimum' if want == 'max' else 'maximum'}.") for x, t in atk.items() if t != want]
    wrong += [(x, f"There f′(x) = 0. That matters for f; for g compare f′(x) with {n_(k)}.") for x in at0 if x not in atk]
    for i in (1, 2, 3):
        if (ys[i] - ys[i - 1]) * (ys[i + 1] - ys[i]) < 0 and 2 * i not in atk:
            wrong.append((2 * i, "There f′ has its own relative extreme value, so the graph of f has a point of inflection."))
    wrong = list({x: (x, note) for x, note in reversed(wrong)}.values())
    if len(wrong) < 3 or any(a == k and b == k for a, b in zip(ys, ys[1:])):
        raise Degenerate
    wrong.sort()
    rng.shuffle(wrong)
    fig = G.line_graph("Graph of f′", "x", "y", (0, 8, 1), (-4, 6, 1), [("f′", pts)])
    g = f"f(x) − {coef(k, 'x')}" if k > 0 else f"f(x) + {coef(-k, 'x')}"
    return say(rng, f"The graph of f′, the derivative of f, is shown for 0 ≤ x ≤ 8. Let g(x) = {g}. At what value of x in the open interval (0, 8) does g have a relative {'maximum' if want == 'max' else 'minimum'}?", f"x = {ans}", [(f"x = {x}", note) for x, note in wrong],
               f"g′(x) = f′(x) {sg(-k)}, which is 0 where f′(x) = {n_(k)}. g′ changes from {'positive to negative' if want == 'max' else 'negative to positive'} where the graph of f′ crosses the height {n_(k)} going {'down' if want == 'max' else 'up'}, at x = {ans}.", G.stimulus(fig))


def at(pts, x):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            return y0 + F((y1 - y0) * (x - x0), x1 - x0)


def shape_parameters(rng, d):
    """Extreme values and inflection points used to find constants."""
    kind = rng.choice(["cubic", "cubic", "rational", "exp", "quartic"])
    if kind == "cubic":
        p, q = nz(rng, -4, 5), rng.randint(-3, 5)
        if p == q or q == 0:
            raise Degenerate
        A, B = -3 * q, -3 * p * p + 6 * p * q
        other = 2 * q - p
        want = rng.choice(["b", "other"]) if B else "other"
        stem = f"The graph of f(x) = x³ + ax² + bx + 5 has a relative extreme value at x = {n_(p)} and a point of inflection at x = {n_(q)}."
        why = f"f″({n_(q)}) = 0 gives 6·{par(q)} + 2a = 0, so a = {n_(A)}. f′({n_(p)}) = 0 gives 3·{p * p} + 2·{par(A)}·{par(p)} + b = 0, so b = {n_(B)}."
        if want == "b":
            return val(rng, f"{stem} What is the value of b?", B,
                       [(A, "That is the value of a, the other constant."), (-B, f"f′({n_(p)}) = 0 gives b = −3·{p * p} − 2·{par(A)}·{par(p)}: both terms change sign."), (-3 * p * p, "The term 2ax is missing from f′."), (-3 * q * q - 2 * A * q, "Set f′, not f″, equal to 0 at the extreme value, and use its own x."), (-3 * p * p - A * p, "The derivative of ax² is 2ax."), (-3 * p * p + 2 * A * p, "Check the sign of the term 2ax.")], why)
        return val(rng, f"{stem} At what other value of x does f have a relative extreme value?", other,
                   [(q - p, "The inflection point lies halfway between the two extreme values."), (-p, "The two are symmetric about the inflection point, not about 0."), (F(p + q, 2), "The inflection point, not the answer, is the midpoint."), (2 * p - q, "Reflect the known extreme value across the inflection point, not the reverse."), (p + 2 * q, f"Check the sign: the two x-values add to {n_(2 * q)}."), (2 * q, "That is the sum of the two x-values."), (-other, f"The two x-values add to {n_(2 * q)}. This one has the wrong sign.")],
                   why + f" Then f′(x) = 3({xm(p)})({xm(other)}), so the other is x = {n_(other)}, as far from the inflection point as the first.")
    if kind == "rational":
        p, a = rng.randint(2, 6), rng.randint(1, 6)
        M, b = 2 * a * p, a * p * p
        want, ans = rng.choice([("a + b", a + b), ("b", b)])
        return val(rng, f"For x > 0, the function f(x) = ax + b/x has a relative minimum at the point ({p}, {M}). What is the value of {want}?", ans,
                   [(b if want == "a + b" else a, f"That is {'b' if want == 'a + b' else 'a'} alone."), (M, "That is the minimum value of f."), (F(M, p) + M, "f(p) = M gives one equation. f′(p) = 0 gives a second."), (a * p + a, "f′(x) = a − b/x², so b = a times the square of x."), (M * p, "Both terms of f are equal at the minimum, so each is half of its value."), (a * p, "f′(x) = a − b/x², so b = a times the square of x."), (2 * b, "Both terms of f are equal at the minimum, so each is half of its value.")],
                   f"f′({p}) = a − b/{p * p} = 0, so b = {p * p}a. Then f({p}) = {p}a + {p}a = {M}, so a = {a} and b = {b}." + (f" The sum is {a + b}." if want == "a + b" else ""))
    if kind == "exp":
        n, c = rng.choice([1, 2, 3]), rng.randint(2, 8)
        k = F(n, c)
        if n == 1 and rng.random() < 0.5:
            return val(rng, f"The function f(x) = xe^(−kx) has a point of inflection at x = {2 * c}. What is the value of the constant k?", F(1, c),
                       [(F(1, 2 * c), "The relative maximum is at 1/k; the inflection point is at 2/k."), (F(2, c), "f″(x) = e^(−kx)(k²x − 2k)."), (c, "Solve 2/k = x for k, not for its reciprocal."), (2 * c, "That is the x-coordinate itself."), (F(1, 4 * c), "f″(x) = e^(−kx)(k²x − 2k)."), (F(3, 2 * c), "The product rule, used twice, gives −2k + k²x.")],
                       f"f″(x) = e^(−kx)(k²x − 2k), which changes sign at x = 2/k. So 2/k = {2 * c} and k = {frac(F(1, c))}.", fmt=frac)
        return val(rng, f"For x > 0, the function f(x) = {'x' + sup(n) if n > 1 else 'x'}e^(−kx) has its greatest value at x = {c}. What is the value of the constant k?", k,
                   [(1 / k, f"f′(x) = 0 where x = {n}/k. Solve for k."), (F(1, c) if n > 1 else F(2, c), f"The derivative of x{sup(n) if n > 1 else ''} gives the factor {n}." if n > 1 else "Differentiate x once."), (F(n + 1, c), "Use the product rule, then factor out e^(−kx)."), (c, "That is the x-coordinate itself."), (n * c, f"f′(x) = 0 where x = {n}/k."), (F(n, c * c), "Set f′(x) = 0 before you substitute."), (F(n, 2 * c), "Check the factor left after e^(−kx) is taken out.")],
                   f"f′(x) = {'' if n == 1 else 'x' + (sup(n - 1) if n > 2 else '')}e^(−kx)({n} − kx), which changes from positive to negative at x = {n}/k. So {n}/k = {c} and k = {frac(k)}.", fmt=frac)
    M = 4 * nz(rng, -3, 3)
    top = F(3 * M * M, 8)
    return say(rng, f"For which values of k does the graph of f(x) = x⁴ {sg(M)}x³ + kx² have two points of inflection?", f"k < {n_(top)}",
               [(f"k > {n_(top)}", "Then f″ has no real zeros, and the graph is concave up everywhere."), (f"k ≤ {n_(top)}", f"At k = {n_(top)}, f″ touches 0 without changing sign, so there is no point of inflection."), (f"k < {n_(top * 4)}", "Check the discriminant of f″(x) = 12x² + 6mx + 2k."), (f"k < {n_(-top)}", "Check the sign of 2k in the discriminant.")],
               f"f″(x) = 12x² {sg(6 * M)}x + 2k must change sign twice, so its discriminant is positive: {36 * M * M} − 96k > 0, which gives k < {n_(top)}.")


def optimization_context(rng, d):
    """Best dimensions when the parts cost different amounts or are shared."""
    kind = rng.choice(["box", "pens", "parabola", "closed"])
    if kind == "box":
        x, p, q = rng.randint(2, 6), rng.randint(1, 6), rng.randint(1, 6)
        # cost p·x² + 4q·V/x: 2p·x³ = 4qV
        if p * x ** 3 % (2 * q) or p == q:
            raise Degenerate
        V = p * x ** 3 // (2 * q)
        h = F(V, x * x)
        if V < 8 or V == x ** 3:
            raise Degenerate
        cost = p * x * x + 4 * q * x * h
        return val(rng, f"An open box with a square base must hold {V} cubic feet. Material for the base costs ${p} per square foot and material for the four sides costs ${q} per square foot. What is the least possible cost of the material, in dollars?", cost,
                   [(p * x * x, "That is the cost of the base alone."), (4 * q * x * h, "That is the cost of the sides alone."), (cost + p * x * x, "The box is open: there is no top."), (p * x * x + q * x * h, "There are four sides."), (x * x + 4 * x * h, "That is the area of the material, not its cost."), (x, "That is the side of the base."), (cost + 4 * q * x * h, "Count each side once.")],
                   f"With base side x and height {V}/x², the cost is C = {'' if p == 1 else p}x² + {4 * q * V}/x. C′ = {2 * p}x − {4 * q * V}/x² = 0 gives x³ = {x ** 3}, so x = {x}. C″ > 0, so this is the minimum: C = {n_(cost)} dollars.")
    if kind == "pens":
        n, s = rng.choice([(3, 6), (3, 6), (4, 2), (5, 10), (6, 3)]), rng.randint(3, 9)
        cross, base = n
        A = base * s * s                       # 2·cross·A is a square
        root = math.isqrt(2 * cross * A)
        if root * root != 2 * cross * A:
            raise Degenerate
        total, x = 2 * root, F(root, 2)
        y = F(root, cross)
        return val(rng, f"A rectangular garden of {A} square meters is to be fenced on all four sides and divided by {cross - 2 if cross > 3 else 'one'} fence{'s' if cross > 3 else ''} parallel to two of its sides. What is the least total length of fence, in meters, that is needed?", total,
                   [(2 * x + 2 * y, "The fence inside the garden has been left out."), (surd(4, A) if math.isqrt(A) ** 2 != A else 4 * math.isqrt(A), "That is the fence around a square garden, with none inside it."), (surd(2 + cross, A) if math.isqrt(A) ** 2 != A else (2 + cross) * math.isqrt(A), "A square is not the best shape once there is fence inside the garden."), (root, "The two parts of the total are equal: add both."), (x + y, "Count every length of fence."), (2 * total, "Substitute the best width in the total once.")],
                   f"Let the {cross} parallel fences have length y and the other two sides length x. Then xy = {A}, and the total is 2x + {cross}·{A}/x. Its derivative is 0 when x² = {n_(F(cross * A, 2))}, x = {n_(x)}, and the total is {n_(2 * x)} + {n_(cross * y)} = {n_(total)}.")
    if kind == "parabola":
        s, a = rng.randint(1, 4), rng.randint(1, 3)
        c = 3 * a * s * s
        area = 2 * s * (c - a * s * s)
        ax2 = coef(a, "x²")
        return val(rng, f"A rectangle has its base on the x-axis and its two upper corners on the graph of y = {c} − {ax2}. What is the greatest possible area of the rectangle?", area,
                   [(F(area, 2), "The base runs from −x to x, so its length is 2x."), (2 * s * c, "The height is the value of y at the corner, not at the vertex."), (s, "That is the x-coordinate of the corner."), (c - a * s * s, "That is the height of the rectangle."), (surd(4 * a * s ** 3, 3), "That is the area of the whole region under the curve. No rectangle fills it."), (2 * s, "That is the base of the rectangle.")],
                   f"The area is A = 2x({c} − {ax2}). A′ = {2 * c} − {6 * a}x² = 0 gives x = {s}, where A′ changes from positive to negative. The area is 2·{s}·{c - a * s * s} = {area}.")
    s = rng.randint(2, 7)
    k = rng.choice([2, 3, 4])                  # top and bottom cost k times as much as the sides, per square foot
    V = k * s ** 3
    return val(rng, f"A closed box with a square base must hold {V} cubic inches. Each square inch of its top and bottom costs {['', '', 'twice', 'three times', 'four times'][k]} as much as each square inch of its sides. What side length of the base, in inches, gives the least cost?", s,
               [(k * s, "That is the height of the box."), ((V ** (1 / 3), f"{n_(V)}^(1/3)"), "That would be a cube, which is best only when all six faces cost the same."), (s * s, "That is the area of the base."), (((2 * s ** 3) ** (1 / 3), f"{2 * s ** 3}^(1/3)"), "Both the top and the bottom belong in the cost."), ((s / 2 ** (1 / 3), f"{s ** 3 // 2}^(1/3)" if s % 2 == 0 else f"({s ** 3}/2)^(1/3)"), "There are four sides, not two."), (s ** 3, "That is the cube of the side. Take the cube root.")],
               f"With base side x, the height is {V}/x² and the cost is proportional to {2 * k}x² + 4·{V}/x. The derivative {4 * k}x − {4 * V}/x² is 0 when x³ = {s ** 3}, so x = {s}, and the second derivative is positive.")


# =========================================================================== Unit 6: accumulation

FLOWS = [
    ("Water flows into a tank at the rate R(t), in liters per minute", "liters", "t (min)"),
    ("Grain pours into a silo at the rate R(t), in tons per hour", "tons", "t (hours)"),
    ("Visitors enter an exhibition at the rate R(t), in people per hour", "people", "t (hours)"),
    ("A mill produces paper at the rate R(t), in meters per minute", "meters", "t (min)"),
    ("Snow is cleared from a road at the rate R(t), in cubic meters per hour", "cubic meters", "t (hours)"),
]


def riemann_context(rng, d):
    """An estimate from uneven steps, and which way it errs."""
    setting, unit, head = rng.choice(FLOWS)
    n = rng.choice([4, 5])
    steps = [rng.randint(1, 5) for _ in range(n - 1)]
    if len(set(steps)) == 1:
        raise Degenerate
    ts = [sum(steps[:i]) for i in range(n)]
    up = rng.random() < 0.5
    rs = [rng.randint(8, 20)]
    for _ in range(n - 1):
        rs.append(rs[-1] + rng.randint(2, 9))
    if not up:
        rs.reverse()
    L = sum(w * r for w, r in zip(steps, rs))
    R = sum(w * r for w, r in zip(steps, rs[1:]))
    side = rng.choice(["left", "right"])
    est, other = (L, R) if side == "left" else (R, L)
    low = (side == "left") == up
    a, b = ("less", "greater") if low else ("greater", "less")
    return grid(rng, f"{setting}, where R is a strictly {'increasing' if up else 'decreasing'} function. Selected values are given in the table. A {side} Riemann sum with the {n - 1} subintervals in the table estimates the total from t = 0 to t = {ts[-1]}. Which statement about the estimate is true?",
                (f"It is {est} {unit}", f"It is {other} {unit}"), (f"which is {a} than the actual total", f"which is {b} than the actual total"),
                (f"That is the {'right' if side == 'left' else 'left'} Riemann sum.", f"R is {'increasing' if up else 'decreasing'}, so the {side} end of each subinterval has its {'least' if low else 'greatest'} value.", "Check which end of each subinterval is used, and what that does when R only " + ("rises." if up else "falls.")),
                f"The {side} sum is " + " + ".join(f"{w}·{r}" for w, r in zip(steps, rs if side == "left" else rs[1:])) + f" = {est}. R is {'increasing' if up else 'decreasing'}, so the {side} endpoint gives the {'least' if low else 'greatest'} rate in each subinterval, and the estimate is too {'small' if low else 'large'}.",
                table("Selected values of R", [head, "R(t)"], [[str(t), str(r)] for t, r in zip(ts, rs)]))


def riemann_limit(rng, d):
    """A limit of sums recognized as an integral."""
    a, w = rng.randint(1, 5), rng.randint(2, 6)
    b = a + w
    fn, body, note = rng.choice([("x²", "({u})²", ""), ("√x", "√({u})", ""), ("1/x", "1/({u})", ""), ("x³", "({u})³", ""), ("ln x", "ln({u})", "")])
    term = body.replace("{u}", f"{a} + {w}k/n")
    lead = f"({w}/n)·{term}"
    I = lambda s, lo, hi: f"∫ {s} dx from {lo} to {hi}"
    shifted = body.replace("{u}", f"{a} + {w}x")
    lift = {"x²": f"{w}x²", "√x": f"{w}√x", "1/x": f"{w}/x", "x³": f"{w}x³", "ln x": f"{w} ln x"}[fn]
    if rng.random() < 0.65:
        right, why = I(fn, a, b), f"Take Δx = {w}/n and x = {a} + k·Δx. As k runs from 1 to n, x runs from {a} to {a + w}, so the sums are right Riemann sums for {I(fn, a, b)}."
        wrong = [(I(fn, 0, w), f"The first point is near {a}, not near 0."), (I(lift, a, b), f"The factor {w}/n is Δx. It is used up as dx."), (I(shifted, 0, 1), f"With x = k/n, Δx is 1/n, so a factor of {w} is left over."), (I(fn, a, a + 1), f"The width of the interval is {w}, from Δx = {w}/n."), (I(shifted, a, b), f"The shift by {a} has been counted twice.")]
    else:
        right, why = I(shifted, 0, w).replace(f"{a} + {w}x", f"{a} + x"), f"Take Δx = {w}/n and x = k·Δx = {w}k/n, which runs from 0 to {w}. Each term is then the value of the function at {a} + x, times Δx."
        wrong = [(I(shifted, 0, 1), f"With x = k/n, Δx is 1/n, so a factor of {w} is left over."), (I(body.replace("{u}", f"{a} + x"), a, b), f"The shift by {a} has been counted twice."), (I(fn, 0, w), f"The first point is near {a}, not near 0."), (I(shifted, 0, w), f"With x = {w}k/n the inside is {a} + x.")]
    return say(rng, f"Which integral is equal to the limit, as n approaches ∞, of the sum from k = 1 to n of {lead}?", right, wrong, why)


def ftc_backward(rng, d):
    """The Fundamental Theorem with an unknown limit, function or constant."""
    kind = rng.choice(["tangent", "limit", "find", "product", "second"])
    if kind == "tangent":
        c, q = rng.randint(1, 3), rng.randint(2, 5)
        e = q * q - c * c
        base, step = rng.randint(1, 9), rng.randint(1, 3)
        slope = 2 * c * q
        ans = base + slope * step
        return val(rng, f"Let g(x) = {base} + the integral from {c * c} to x² of √(t {sg(e)}) dt.".replace("(t + 0)", "t").replace("√t ", "√t ") + f" The line tangent to the graph of g at x = {c} passes through the point ({c + step}, y). What is the value of y?", ans,
                   [(base + q * step, "Multiply by the derivative of the upper limit, 2x."), (slope * step, f"At x = {c} the integral is 0, and g({c}) = {base}."), (base + slope * (c + step), "Multiply the slope by the change in x."), (base + slope, f"The change in x is {step}." if step > 1 else "Check the slope."), (base + 2 * q * step, "The derivative of x² is 2x, evaluated at the point."), (base, "That is g at the point of tangency.")],
                   f"At x = {c} both limits are {c * c}, so g({c}) = {base}. g′(x) = √({joined('x²', m(e))})·2x, so g′({c}) = {q}·{2 * c} = {slope}. The line reaches {base} + {slope}·{step} = {ans} at x = {c + step}.")
    if kind == "limit":
        a, k = rng.randint(1, 4), rng.randint(2, 9)
        s = rng.randint(0, 3)
        # integral from s to k of (2x − a) dx = (k² − ak) − (s² − as)
        V = (k * k - a * k) - (s * s - a * s)
        other = a - k
        if k <= s or V == 0 or other >= s:     # the second root must lie outside the condition
            raise Degenerate
        return val(rng, f"If k > {s} and the integral from {s} to k of (2x − {a}) dx equals {n_(V)}, what is the value of k?", k,
                   [(w, note) for w, note in [(abs(other), f"The quadratic has the root {n_(other)}, which is not greater than {s}. Its opposite is not a root."), (surd(1, V + s * s) if V + s * s > 0 else V, f"The term {coef(-a, 'x')} of the antiderivative has been left out."), (V, "That is the value of the integral."), (F(V + a, 2), "Integrate first: the antiderivative of 2x is x²."), (k + a, f"The quadratic factors as {factors(-k, -other, var='k')}, and this is a root of neither factor."), (V + a, "Integrate before you solve for k."), (2 * k - a, "That is the value of the integrand at x = k.")] if (w[0] if isinstance(w, tuple) else w) > s],
                   f"The integral is [x² − {'' if a == 1 else a}x] from {s} to k: {joined('k²', coef(-a, 'k'), m(a * s - s * s))} = {n_(V)}. This factors as (k − {k})(k {sg(-other)}) = 0, and only k = {k} is greater than {s}.".replace("(k + 0)", "k").replace("(k − 0)", "k"))
    if kind == "find":
        c, p = rng.randint(2, 4), rng.choice([2, 3])
        A = rng.randint(1, 4)
        const = A * c ** p
        want = rng.choice(["a", "f"])
        fa = A * p * c ** (p - 1)
        if want == "a":
            return val(rng, f"The function f is continuous, and the integral from a to x of f(t) dt equals {'' if A == 1 else A}x{sup(p)} − {const} for all x > 0, where a > 0. What is f(a)?", fa,
                       [(c, "That is a. Evaluate f at that point."), (0, f"The integral is 0 at x = a. f is the derivative of {'' if A == 1 else A}x{sup(p)}."), (const, "That is the constant. It disappears when you differentiate."), (A * c ** p * p, "The power drops by 1 when you differentiate."), (A * p, "That is f(1)."), (c ** (p - 1), "Keep the coefficients from the power rule.")],
                       f"At x = a the integral is 0, so {'' if A == 1 else A}a{sup(p)} = {const} and a = {c}. Differentiating both sides gives f(x) = {A * p}x{sup(p - 1) if p > 2 else ''}, so f(a) = {fa}.")
        F1 = A * p
        return val(rng, f"The function f is continuous, and the integral from a to x of f(t) dt equals {'' if A == 1 else A}x{sup(p)} − {const} for all x > 0, where a > 0. What is a + f(1)?", c + F1,
                   [(F1, "That is f(1) alone."), (c, "That is a alone."), (const + F1, f"a solves {'' if A == 1 else A}a{sup(p)} = {const}."), (c + A, "f is the derivative of the right side."), (c + A - const, "f is the derivative of the right side, not the right side itself."), (F(const, A) + F1, f"Take the {'square' if p == 2 else 'cube'} root to find a.")],
                   f"At x = a the integral is 0, so {'' if A == 1 else A}a{sup(p)} = {const} and a = {c}. Differentiating gives f(x) = {A * p}x{sup(p - 1) if p > 2 else ''}, so f(1) = {F1}. The sum is {c + F1}.")
    if kind == "product":
        a, b = rng.randint(0, 2), rng.randint(3, 6)
        fa, fb, ga, gb = (nz(rng, -4, 6) for _ in range(4))
        J = nz(rng, -8, 12)
        total = fb * gb - fa * ga
        return val(rng, f"The functions f and g have continuous derivatives, with the values in the table. If the integral from {a} to {b} of f(x)·g′(x) dx equals {n_(J)}, what is the integral from {a} to {b} of f′(x)·g(x) dx?", total - J,
                   [(total, "That is the integral of the sum f′g + fg′. Subtract the known part."), (J, "The two integrals add up to the change in f·g."), (total + J, "Subtract the known integral."), (J - total, "Check which way the subtraction goes."), ((fb - fa) * (gb - ga), "Evaluate the product f·g at the two ends, not the product of the changes."), (-J, "The two add up to 0 only if f·g has the same value at both ends."), (fb * gb + fa * ga - J, "Subtract the value at the lower limit.")],
                   f"(f·g)′ = f′g + fg′, so the two integrals add up to f({b})g({b}) − f({a})g({a}) = {n_(fb * gb)} − {par(fa * ga)} = {n_(total)}. The other integral is {n_(total)} − {par(J)} = {n_(total - J)}.",
                   table("Values of f and g", ["x", "f(x)", "g(x)"], [[str(a), n_(fa), n_(ga)], [str(b), n_(fb), n_(gb)]]))
    c, q, s = rng.randint(1, 3), nz(rng, -5, 6), nz(rng, -4, 6)
    # g(x) = ∫_0^{x²} f; g″(c) = 2f(c²) + 4c² f′(c²)
    u = c * c
    ans = 2 * q + 4 * u * s
    return val(rng, f"Let g(x) be the integral from 0 to x² of f(t) dt, where f is differentiable. If f({u}) = {n_(q)} and f′({u}) = {n_(s)}, what is g″({c})?", ans,
               [(2 * c * q, "That is g′. Differentiate once more."), (4 * u * s, "The product rule gives a second term, 2f(x²)."), (2 * q + 2 * c * s, "Differentiating f(x²) brings out another factor of 2x."), (s, "Use the chain rule: the upper limit is x²."), (2 * c * s, "g′(x) = f(x²)·2x is a product, and f(x²) needs the chain rule."), (2 * q, "The term with f′ is missing."), (q + 4 * u * s, "The derivative of 2x is 2.")],
               f"g′(x) = f(x²)·2x, so g″(x) = 2f(x²) + 2x·f′(x²)·2x. At x = {c} this is 2·{par(q)} + {4 * u}·{par(s)} = {n_(ans)}.")


def substitution_backward(rng, d):
    """Substitution with an unnamed function, with symmetry, or with an unknown limit."""
    kind = rng.choice(["square", "log", "even", "limit", "shift"])
    if kind == "square":
        b, a = rng.randint(2, 5), rng.randint(0, 1)
        V, k = nz(rng, -9, 14), rng.randint(1, 4)
        ans = F(V * k, 2)
        return val(rng, f"If the integral from {a} to {b * b} of f(u) du equals {n_(V)}, what is the integral from {a} to {b} of {'' if k == 1 else k}x·f(x²) dx?", ans,
                   [(V * k, "du = 2x dx, so x dx is half of du."), (2 * V * k, "Divide by 2, do not multiply."), (V, "Account for the constant factors.") if k != 2 else (F(V, 4), "Divide by 2 once."), (F(V * k * b, 2), "The factor x is part of du. It is not evaluated separately."), (F(V, 2), "Keep the constant factor in front."), (F(V * k, 2 * b), "The limits change to values of u by themselves.")],
                   f"Let u = x², so x dx = du/2, and the limits become {a} and {b * b}. The integral is ({n_(k)}/2)·{par(V)} = {n_(ans)}.")
    if kind == "log":
        n, V, k = rng.randint(2, 5), nz(rng, -9, 14), rng.randint(2, 4)
        top = "e" if n == 1 else f"e{sup(n)}"
        return val(rng, f"If the integral from 0 to {n * k} of f(u) du equals {n_(V)}, what is the integral from 1 to {top} of f({k} ln x)/x dx?", F(V, k),
                   [(V, f"du = {k}/x dx, so dx/x is du/{k}."), (V * k, f"Divide by {k}, do not multiply."), (F(V, n), "The number to divide by is the coefficient of ln x."), (F(V, n * k), "Only the coefficient of ln x is divided out."), (F(V, k * k), f"Divide by {k} once."), (F(V * n, k), "The limits are already accounted for.")],
                   f"Let u = {k} ln x, so dx/x = du/{k}. When x = 1, u = 0; when x = {top}, u = {n * k}. The integral is {n_(V)}/{k} = {n_(F(V, k))}.")
    if kind == "even":
        a, k, V, c = rng.randint(2, 4), rng.randint(2, 3), rng.randint(2, 12), rng.randint(1, 5)
        even = rng.random() < 0.6
        base = F(2 * V, k) if even else F(0)
        ans = base + 2 * a * c
        return val(rng, f"The function f is continuous and {'even' if even else 'odd'}, and the integral from 0 to {a * k} of f(x) dx equals {V}. What is the integral from {n_(-a)} to {a} of (f({k}x) + {c}) dx?", ans,
                   [(F(V, k) + 2 * a * c, "f is even, so the two halves of the interval contribute equally." if even else "f is odd, so the two halves of the interval cancel."), (2 * V * k + 2 * a * c, f"With u = {k}x, dx = du/{k}." if even else "f is odd, so the two halves of the interval cancel."), (2 * V + 2 * a * c, f"With u = {k}x, dx = du/{k}." if even else "f is odd, so the two halves of the interval cancel."), (base + c, "The constant is integrated over the whole interval."), (2 * a * c if even else F(2 * V, k) + 2 * a * c, "An even function does not cancel over a symmetric interval; an odd one does."), (base + a * c, f"The interval has length {2 * a}."), (base, "The integral of the constant is missing.")],
                   f"With u = {k}x, the integral of f({k}x) over [{n_(-a)}, {a}] is (1/{k}) times the integral of f over [{n_(-a * k)}, {a * k}]. " + (f"f is even, so that is (1/{k})·2·{V} = {n_(base)}." if even else "f is odd, so that is 0.") + f" The constant adds {c}·{2 * a} = {2 * a * c}, for a total of {n_(ans)}.")
    if kind == "limit":
        a, n = rng.choice([1, 1, 2, 3, 4]), rng.randint(2, 5)
        k2 = a * (n * n - 1)
        r = surd(1, k2)
        return val(rng, f"For k > 0, the integral from 0 to k of x/(x² + {a}) dx equals ln {n}. What is the value of k?", r,
                   [(surd(1, a * (n - 1)), "The integral is half of a logarithm: (1/2) ln((k² + a)/a)."), (k2, "That is k². Take the square root."), (surd(1, n * n * a), f"Subtract {a} after you clear the logarithm."), (n, "Undo the logarithm, then solve for k."), *([(surd(1, a * (2 * n - 1)), f"2 ln {n} is ln {n * n}, not ln {2 * n}.")] if n > 2 else []), (surd(1, k2 + 2 * a), "Subtract the constant, do not add it.")],
                   f"The integral is (1/2) ln({"k² + 1" if a == 1 else f"(k² + {a})/{a}"}). Setting it equal to ln {n} gives {"k² + 1" if a == 1 else f"(k² + {a})/{a}"} = {n * n}, so k² = {k2} and k = {r[1]}.")
    a, w, h, V = rng.randint(1, 4), rng.randint(2, 6), rng.randint(1, 5), nz(rng, -8, 15)
    k = rng.randint(2, 4)
    ans = V + 0 * h
    return val(rng, f"If the integral from {a} to {a + w} of f(x) dx equals {n_(V)}, what is the integral from {a + h} to {a + w + h} of [{k}f(x − {h}) − 1] dx?", k * V - w,
               [(k * V - 1, "The constant is integrated over the whole interval."), (k * V, "The integral of the constant is missing."), (k * (V - h) - w, "A shift of the graph and of the limits together leaves the area unchanged."), (k * V + w, "The constant is subtracted."), (V - w, f"Keep the factor {k}."), (k * V - w - h, f"The interval still has length {w}."), (k * (V - w), f"The factor {k} multiplies only f(x − {h}).")],
               f"With u = x − {h} the limits return to {a} and {a + w}, so the first part is {k}·{par(V)} = {n_(k * V)}. The constant contributes −1·{w}. The total is {n_(k * V - w)}.")


def antiderivative_forms(rng, d):
    """Completing the square and long division before integrating."""
    if rng.random() < 0.5:
        h, a, A = nz(rng, -4, 4), rng.randint(2, 6), rng.choice([1, 1, 2, 3, 5])
        b, c = -2 * h, h * h + a * a
        q = F(A, a)
        inner = f"arctan(({xm(h)})/{a})"
        den = f"x² {sg(b)}x + {c}"
        L = lambda x: "" if x == 1 else (f"{n_(x)} " if F(x).denominator == 1 else f"({frac(x)}) ")
        return say(rng, f"What is the indefinite integral of {A}/({den}) dx?", f"{L(q)}{inner} + C",
                   [(f"{L(F(A))}{inner} + C", f"The substitution u = ({xm(h)})/{a} leaves a factor of 1/{a}."), (f"{L(F(A))}ln({den}) + C", "The derivative of that logarithm has a numerator of 2x + b."), (f"{L(q)}arctan(({xm(-h)})/{a}) + C", "Check the sign when you complete the square."), (f"{L(F(A, a * a))}{inner} + C", f"Only one factor of 1/{a} is left over."), (f"{L(q)}arcsin(({xm(h)})/{a}) + C", "The arcsine comes from a square root in the denominator.")],
                   f"Completing the square, {den} = ({xm(h)})² + {a * a}. With u = {xm(h)}, the integral of {A}/(u² + {a * a}) is {L(q)}arctan(u/{a}) + C.")
    p, q, r = rng.randint(1, 4), nz(rng, -5, 6), nz(rng, -6, 7)
    c = nz(rng, -4, 4)
    # (2p x + q) + r/(x − c)
    top = poly([2 * p, q - 2 * p * c, r - q * c])
    if q - 2 * p * c == 0 or r - q * c == 0:
        raise Degenerate
    sq = coef(p, "x²")
    lin = lambda k: f"{'+' if k > 0 else '−'} {'' if abs(k) == 1 else abs(k)}x"
    lg = lambda k, z: f"{'+' if k > 0 else '−'} {'' if abs(k) == 1 else abs(k)}{' ' if abs(k) != 1 else ''}ln|{xm(z)}|"
    rem2 = r - q * c
    return say(rng, f"What is the indefinite integral of ({top})/({xm(c)}) dx?", f"{sq} {lin(q)} {lg(r, c)} + C",
               [(f"{sq} {lin(q)} {lg(-r, c)} + C", "Check the sign of the remainder in the long division."), (f"{coef(2 * p, 'x²')} {lin(q)} {lg(r, c)} + C", "The antiderivative of 2x is x²."), (f"{sq} {lin(-q)} {lg(r, c)} + C", "Check the second term of the quotient."),
                (f"{sq} {lin(q)} − {abs(r)}/({xm(c)})² + C", "The antiderivative of 1/(x − c) is a logarithm. That is its derivative."), (f"{sq} {lin(q)} {lg(rem2 if rem2 not in (r, -r) else 2 * r, c)} + C", "The remainder is not the constant term of the numerator.")],
               f"Long division gives {coef(2 * p, 'x')} {sg(q)} {'+' if r > 0 else '−'} {abs(r)}/({xm(c)}). Integrating term by term gives {sq} {lin(q)} {lg(r, c)} + C.")


# =========================================================================== Unit 7: differential equations

def de_concavity(rng, d):
    """The second derivative of a solution, or a solution that is a line."""
    a, b = nz(rng, -4, 4), nz(rng, -3, 3)
    rhs = f"{coef(a, 'x')} {'+' if b > 0 else '−'} {coef(abs(b), 'y')}"
    if rng.random() < 0.65:
        p, q = rng.randint(-3, 3), nz(rng, -4, 5)
        s = a * p + b * q
        c = a + b * s
        if s == 0 or c == 0:
            raise Degenerate
        rise, bend = ("increasing", "decreasing"), ("concave up", "concave down")
        f = rise if s > 0 else rise[::-1]
        g = bend if c > 0 else bend[::-1]
        return grid(rng, f"The function y = f(x) is a solution of dy/dx = {rhs}, and its graph passes through the point ({n_(p)}, {n_(q)}). Which describes the graph of f at that point?",
                    (f"It is {f[0]}", f"It is {f[1]}"), (f"and {g[0]}", f"and {g[1]}"),
                    (f"dy/dx = {n_(s)} at the point.", f"d²y/dx² = {n_(a)} {'+' if b > 0 else '−'} {'' if abs(b) == 1 else str(abs(b)) + '·'}dy/dx. Substitute dy/dx = {n_(s)}.", f"dy/dx = {n_(s)} and d²y/dx² = {n_(c)} at the point."),
                    f"At the point, dy/dx = {n_(s)}. Differentiating again, d²y/dx² = {n_(a)} {'+' if b > 0 else '−'} {'' if abs(b) == 1 else str(abs(b)) + '·'}dy/dx = {n_(c)}. So the graph is {f[0]} and {g[0]}.", join="{0} {1}")
    # y = Mx + K: M = −a/b, K = M/b
    M, K = F(-a, b), F(-a, b * b)
    if M.denominator > 1 or K.denominator > 4:
        raise Degenerate
    L = lambda u, v: f"y = {coef(int(u), 'x')} {'+' if v > 0 else '−'} {n_(abs(v))}"
    return say(rng, f"Which line is a solution of the differential equation dy/dx = {rhs}?", L(M, K),
               [(L(M, -K), "Its slope is right, but the two sides differ by a constant."), (L(-M, K), "The x-terms on the right side do not cancel."), (L(-M, -K), "The x-terms on the right side do not cancel."), (L(M, K + 1 if K != -1 else K + 2), "Substitute y in the right side: it does not equal the slope.")],
               f"For y = Mx + K the left side is M, and the right side is ({n_(a)} {'+' if b > 0 else '−'} {'' if abs(b) == 1 else abs(b)}M)x {'+' if b > 0 else '−'} {'' if abs(b) == 1 else abs(b)}K. The x-term must vanish, so M = {n_(M)}, and then K = {n_(K)}.")


def de_from_words(rng, d):
    """A model with its constant found from one known rate."""
    kind = rng.choice(["tank", "cool", "spread", "root"])
    if kind == "tank":
        c, k = rng.randint(3, 12), rng.choice([10, 20, 25, 40, 50])
        E = c * k
        ask_ = f"Water is pumped into a tank at a constant {c} liters per minute and leaks out at a rate proportional to the volume V, in liters, of water in the tank. When the tank holds {E} liters, the volume is not changing. Which equation models the volume?"
        return say(rng, ask_, f"dV/dt = {c} − V/{k}", [(f"dV/dt = {c} − {k}V", f"The leak is {c} liters per minute when V = {E}, so the constant is {c}/{E}."), (f"dV/dt = V/{k} − {c}", "Water pumped in makes the volume grow."), (f"dV/dt = {c}V − V/{k}", "The inflow is constant. It does not depend on V."), (f"dV/dt = {c} − V/{E}", f"At V = {E} the leak must equal {c}, not 1."), (f"dV/dt = −{c}V/{k}", "The inflow and the leak are separate terms.")],
                   f"dV/dt = {c} − kV. At V = {E} the rate is 0, so k = {c}/{E} = 1/{k}.")
    if kind == "cool":
        R, D, k = rng.choice([18, 20, 22, 70, 72]), rng.choice([40, 50, 60, 80]), rng.choice([10, 20, 25])
        r = F(D, k)
        if r.denominator > 2:
            raise Degenerate
        T = R + D
        return say(rng, f"A dish cools in a room kept at {R} degrees. Its temperature T, in degrees, changes at a rate proportional to the difference between T and the room temperature. When the dish is at {T} degrees, it is cooling at {n_(r)} degrees per minute. Which equation models T?", f"dT/dt = −(T − {R})/{k}",
                   [(f"dT/dt = (T − {R})/{k}", "The dish is warmer than the room, so T must fall."), (f"dT/dt = −(T − {R})/{D}" if D != k else f"dT/dt = −(T − {R})/{2 * k}", f"At T = {T} this gives the wrong rate. Solve {n_(r)} = k·{D} for k."), (f"dT/dt = {R} − T/{k}", "The rate depends on the difference T − " + str(R) + "."), (f"dT/dt = −T/{k} − {R}", "The rate depends on the difference T − " + str(R) + "."), (f"dT/dt = −{k}(T − {R})", f"Solve {n_(r)} = k·{D} for k.")],
                   f"dT/dt = −k(T − {R}). At T = {T} the rate is −{n_(r)}, so {n_(r)} = k·{D} and k = 1/{k}.")
    if kind == "spread":
        N, P = rng.choice([(500, 100), (600, 100), (800, 200), (1000, 200), (400, 100)])
        prod = P * (N - P)
        den = rng.choice([1000, 2000, 4000, 5000, 8000])
        if prod % den:
            raise Degenerate
        r = prod // den
        return say(rng, f"In a school of {N} students, a rumor spreads at a rate proportional to the product of the number of students, P, who have heard it and the number who have not. When {P} students have heard it, it is spreading at {r} students per hour. Which equation models P?", f"dP/dt = P({N} − P)/{den}",
                   [(f"dP/dt = P({N} − P)/{prod}", f"At P = {P} this gives a rate of 1."), (f"dP/dt = P(P − {N})/{den}", f"The number who have not heard it is {N} − P."), (f"dP/dt = ({N} − P)/{den}", "The rate is proportional to a product of two numbers of students."), (f"dP/dt = P/{den}", "The number who have not heard the rumor matters too."), (f"dP/dt = {r}P({N} − P)", f"Use the known rate to find the constant: {r} = k·{P}·{N - P}.")],
                   f"dP/dt = kP({N} − P). At P = {P}, {r} = k·{P}·{N - P}, so k = 1/{den}.")
    s, k = rng.randint(2, 6), F(rng.randint(1, 5), rng.choice([1, 2, 4]))
    h, r = s * s, F(s) * k
    if r.denominator > 2 or k == 1:
        raise Degenerate
    K = "" if k == 1 else (f"{n_(k)}")
    return say(rng, f"Water drains from a barrel so that the depth h, in inches, falls at a rate proportional to the square root of the depth. When the water is {h} inches deep, the depth is falling at {n_(r)} {units(r, 'inches')} per minute. Which equation models the depth?", f"dh/dt = −{K}√h",
               [(f"dh/dt = {K}√h", "The depth is falling, so its derivative is negative."), (f"dh/dt = {coef(-r if r != k else -2 * k, '√h')}", f"Use the known rate to find the constant: {n_(r)} = k√{h}."), (f"dh/dt = −{K}h²", "The rate is proportional to the square root of h, not to its square."), (f"dh/dt = −{'' if r == h else n_(F(r, h))}√h" if F(r, h).denominator in (1, 2, 4, 5, 10, 20) else f"dh/dt = −{n_(2 * k)}√h" if k != F(1, 2) else "dh/dt = −√h", f"Divide the rate by √{h}, not by {h}.")],
               f"dh/dt = −k√h. At h = {h}, {n_(r)} = k·{s}, so k = {n_(k)}.")


def separable_value(rng, d):
    """Separate, use the condition, and mind where the solution exists."""
    kind = rng.choice(["square", "square", "growth", "domain", "level"])
    if kind in ("square", "domain"):
        a, c = rng.randint(1, 3), rng.randint(2, 12)
        rhs = f"{2 * a}xy²"
        if kind == "square":
            x1 = rng.randint(1, 3)
            den = c - a * x1 * x1
            if den <= 0:
                raise Degenerate
            return val(rng, f"The function y = f(x) satisfies dy/dx = {rhs} and f(0) = {frac(F(1, c))}. What is f({x1})?", F(1, den),
                       [(F(1, c + a * x1 * x1), "The antiderivative of 1/y² is −1/y."), (den, "That is 1/y. Take the reciprocal."), (F(1, c) + a * x1 * x1, "Separate the variables: divide by y² before you integrate."), (F(1, c - 2 * a * x1 or 1), "Integrate the side with x as well."), (F(1, abs(F(1, c) - a * x1 * x1)) if F(1, c) != a * x1 * x1 else c, f"At x = 0, 1/y = {c}, not {frac(F(1, c))}."), (F(1, c), "That is the value at x = 0."), (F(1, a * x1 * x1), "Do not forget the constant of integration.")],
                       f"Separating gives dy/y² = {2 * a}x dx, so −1/y = {'' if a == 1 else a}x² + C. At x = 0, C = −{c}, so y = 1/({c} − {'' if a == 1 else a}x²). At x = {x1} that is {frac(F(1, den))}.", fmt=frac)
        s = rng.randint(1, 4)
        c = a * s * s
        J = lambda lo, hi: f"{lo} < x < {hi}"
        return say(rng, f"The function y = f(x) is the solution of dy/dx = {rhs} with f(0) = {frac(F(1, c))}. What is the largest open interval containing x = 0 on which the solution is defined?", J(n_(-s), n_(s)),
                   [("All real numbers", f"The solution is y = 1/({c} − {'' if a == 1 else a}x²), which has vertical asymptotes."), (J(n_(-c), n_(c)) if c != s else J(n_(-2 * s), n_(2 * s)), f"Solve {'' if a == 1 else a}x² = {c} for x."), (f"x > {n_(-s)}", f"There is a second asymptote, at x = {s}."), (f"x < {s}", f"There is a second asymptote, at x = {n_(-s)}.")],
                   f"Separating gives −1/y = {'' if a == 1 else a}x² − {c}, so y = 1/({c} − {'' if a == 1 else a}x²). It is undefined where x² = {s * s}. The interval between x = {n_(-s)} and x = {s} contains 0.")
    if kind == "growth":
        A, k, x1 = nz(rng, -5, 9), rng.choice([2, 4, 6, 1]), rng.randint(1, 3)
        e = F(k * x1 * x1, 2)
        if e.denominator > 1 or e > 9:
            raise Degenerate
        E = lambda q, n: (float(q) * math.exp(float(n)), ("" if q == 1 else "−" if q == -1 else n_(q)) + ("e" if n == 1 else f"e{sup(n)}"))
        return val(rng, f"If dy/dx = {'' if k == 1 else k}xy and y = {n_(A)} when x = 0, what is y when x = {x1}?", E(A, int(e)),
                   [(E(A, int(e) * 2), "The antiderivative of x is x²/2."), (E(1, int(e)), "Use the starting value."), ((A + math.exp(float(e)), f"{n_(A)} + " + E(1, int(e))[1]), "The constant of integration becomes a factor, not a term, when you undo the logarithm."), (E(A, k * x1) if k * x1 != e and k * x1 != 2 * e else E(A, k * x1 + 1), "Integrate the side with x."), (E(-A, int(e)), "Check the sign of the starting value."), (A + k * x1 * x1, "Separate the variables: dy/y gives a logarithm."), (E(A * k, int(e)), "The coefficient goes in the exponent only.")],
                   f"Separating gives dy/y = {'' if k == 1 else k}x dx, so ln|y| = {frac(F(k, 2)) if k != 2 else ''}x² + C and y = {coef(A, 'e')}^({frac(F(k, 2)) if k != 2 else ''}x²). At x = {x1} that is {E(A, int(e))[1]}.")
    r, s, k = rng.randint(1, 9), nz(rng, -5, 8), rng.randint(1, 4)
    A = r + s
    if A == 0:
        raise Degenerate
    return val(rng, f"The function y = f(t) satisfies dy/dt = {'−' if k == 1 else n_(-k)}(y − {r}) and f(0) = {n_(A)}. What is the value of t at which f(t) is halfway between f(0) and the limit of f(t) as t approaches ∞?", (math.log(2) / k, "ln 2" if k == 1 else f"(ln 2)/{k}"),
               [((k * math.log(2), f"{k} ln 2"), "Divide by the constant, do not multiply.") if k > 1 else ((2 * math.log(2), "2 ln 2"), "The difference from the limit has to be halved once."), ((math.log(abs(s) + 1) / k, f"ln {abs(s) + 1}" if k == 1 else f"(ln {abs(s) + 1})/{k}"), "The starting difference cancels when it is halved."), ((1 / k, frac(F(1, k))), f"After that time the difference has shrunk by a factor of e, not 2."), ((1 / (2 * k), frac(F(1, 2 * k))), "The difference shrinks exponentially, not at a constant rate."), ((math.log(3) / k, "ln 3" if k == 1 else f"(ln 3)/{k}"), "Halfway means that the factor is 1/2."), ((math.log(2) / (k + 1), f"(ln 2)/{k + 1}"), "Check the exponent in the solution.")],
               f"y = {r} {'+' if s > 0 else '−'} {'' if abs(s) == 1 else abs(s)}e^({'−' if k == 1 else n_(-k)}t), which approaches {r}. Halfway means e^({'−' if k == 1 else n_(-k)}t) = 1/2, so t = {'ln 2' if k == 1 else f'(ln 2)/{k}'}.")


def cooling_ratio(rng, d):
    """The difference from the room shrinks by the same factor in equal times."""
    num_, den = rng.choice([(1, 2), (2, 3), (3, 4), (1, 3), (4, 5), (3, 5), (2, 5)])
    n = rng.choice([2, 3])
    D = rng.randint(1, 20) * den ** n
    warm = rng.random() < 0.4
    R = rng.choice([18, 20, 22, 25, 65, 68, 70, 72]) if not warm else rng.choice([68, 70, 72, 75, 78, 80])
    # In degrees Celsius water boils at 100, in degrees Fahrenheit at 212.
    if D < 24 or not warm and not (60 if R < 30 else 130) <= R + D <= (100 if R < 30 else 200) or warm and not 0 < R - D <= 50:
        raise Degenerate
    sgn = -1 if warm else 1
    q = F(num_, den)
    T = [R + sgn * D * q ** i for i in range(4)]
    if any(t.denominator > 1 for t in T[:n + 1]):
        raise Degenerate
    tau = rng.choice([5, 6, 8, 10, 12, 15])
    what = rng.choice(["A jug of cold tea is left in a room"] if warm and T[0] > 32 else ["A steel tray is taken from a freezer and left in a room"] if warm else ["A cup of soup is left in a room", "A pan of water is taken off the stove in a room"])
    ans = T[n]
    line = T[0] + n * (T[1] - T[0])
    inside = lambda pairs: [(v, w) for v, w in pairs if min(T[0], R) <= v <= max(T[0], R)]
    return val(rng, f"{what} kept at {R} degrees. The difference between its temperature and the room's changes at a rate proportional to that difference. At first the temperature is {n_(T[0])} degrees, and after {tau} minutes it is {n_(T[1])} degrees. What is the temperature, in degrees, {n * tau} minutes after the start?", ans,
               inside([(line, "The temperature does not change by the same amount in equal times."), (T[0] * (T[1] / T[0]) ** n if (T[0] * (T[1] / T[0]) ** n).denominator < 6 else R + sgn * F(D * num_, den * n), "The difference from the room, not the temperature itself, shrinks by a constant factor."), (sgn * D * q ** n, "That is the difference from the room. Combine it with the room temperature."), (T[1], f"That is the temperature after {tau} minutes."), (R + sgn * D * q ** (n + 1), "One step too many has been taken."), (T[n - 1], "One step too few has been taken."), (F(T[1] + R, 2), "Halfway to the room temperature is right only if the factor is 1/2."), (R, "The temperature approaches this value but does not reach it.")]),
               f"The difference from the room goes from {D} to {n_(abs(T[1] - R))} degrees in {tau} minutes, a factor of {frac(q)}. After {n} such periods it is {D}·({frac(q)}){sup(n)} = {n_(D * q ** n)}, so the temperature is {n_(ans)}.")


# =========================================================================== Unit 8: applications

def accumulation_extreme(rng, d):
    """When is the amount greatest, and how much is it?"""
    b = rng.choice([1, 2, 3, 4])
    t1 = rng.randint(2, 6)
    c = rng.randint(3, 12)
    top = c + b * t1
    end = rng.randint(t1 + 1, t1 + 5)
    if b * end > top:
        raise Degenerate
    V0 = rng.randint(10, 60)
    rise = F(b * t1 * t1, 2)
    peak = V0 + rise
    thing, unit = rng.choice([("Water", "gallons"), ("Oil", "barrels"), ("Rainwater", "liters")])
    lin = f"{top} − {coef(b, 't')}"
    up = rng.random() < 0.6
    if up:
        s = f"{thing} flows into a tank at the rate {lin} {unit} per hour and is pumped out at a constant {c} {unit} per hour, for 0 ≤ t ≤ {end}. The tank holds {V0} {unit} at t = 0. What is the greatest amount, in {unit}, in the tank during this time?"
        ans = peak
        wrong = [(V0 + b * t1 * t1, "The net rate falls steadily to 0, so its average is half of its starting value."), (V0 + b * t1, "That adds the net rate at the start. The amount added is the integral of the net rate."), (V0 + top * t1 - rise, "Subtract what is pumped out."), (V0 + F(b * t1 * t1, 2) - F(b * (end - t1) ** 2, 2), "That is the amount at the end, not the greatest amount."), (V0, "The amount rises while more flows in than is pumped out."), (V0 + top * t1, "The rate of flow is not constant, and some is pumped out.")]
        why = f"The amount grows while {lin} > {c}, that is, until t = {t1}. The net gain is the integral from 0 to {t1} of ({b * t1} − {coef(b, 't')}) dt = {n_(rise)}, so the greatest amount is {V0} + {n_(rise)} = {n_(peak)}."
    else:
        if V0 - rise <= 0:
            raise Degenerate
        s = f"{thing} is pumped out of a tank at the rate {lin} {unit} per hour while {c} {unit} per hour flow in, for 0 ≤ t ≤ {end}. The tank holds {V0} {unit} at t = 0. What is the least amount, in {unit}, in the tank during this time?"
        ans = V0 - rise
        wrong = [(V0 - b * t1 * t1, "The net rate falls steadily to 0, so its average is half of its starting value."), (rise, "That is the amount lost. Subtract it from the starting amount."), (V0 - rise + F(b * (end - t1) ** 2, 2), "That is the amount at the end, not the least amount."), (V0 - b * t1, "That subtracts the net rate at the start. The amount lost is the integral of the net rate."), (V0, "The amount falls while more is pumped out than flows in.")]
        why = f"The amount falls while {lin} > {c}, that is, until t = {t1}. The net loss is the integral from 0 to {t1} of ({b * t1} − {coef(b, 't')}) dt = {n_(rise)}, so the least amount is {V0} − {n_(rise)} = {n_(ans)}."
    # The amount rises (or falls) at first, so an option on the wrong side of the start gives itself away.
    wrong = [(v, n) for v, n in wrong if (v >= V0 if up else 0 < v <= V0)]
    return val(rng, s, ans, wrong, why)


INTEGRALS = [
    ("R(t) is the rate, in gallons per hour, at which water drains from a pool t hours after noon", "gallons", "water drains", "hour"),
    ("R(t) is the rate, in letters per minute, at which a machine sorts mail t minutes after it is started", "letters", "the machine sorts mail", "minute"),
    ("R(t) is the rate, in kilograms per day, at which a bakery uses flour t days after March 1", "kilograms", "the bakery uses flour", "day"),
    ("R(t) is the rate, in tons per hour, at which a quarry ships gravel t hours after opening", "tons", "the quarry ships gravel", "hour"),
]


def integral_meaning(rng, d):
    """Four expressions built from one rate, and four meanings."""
    setting, unit, does, one = rng.choice(INTEGRALS)
    a = rng.randint(1, 4)
    b = a + rng.randint(2, 6)
    w = b - a
    span = f"from t = {a} to t = {b}"
    past = {"water drains": "that drained", "the machine sorts mail": "that the machine sorted", "the bakery uses flour": "of flour that the bakery used", "the quarry ships gravel": "of gravel that the quarry shipped"}[does]
    table_ = {
        f"the integral from {a} to {b} of R(t) dt": f"The number of {unit} {past} {span}",
        f"1/{w} times the integral from {a} to {b} of R(t) dt": f"The average rate, in {unit} per {one}, at which {does} {span}",
        f"the integral from {a} to {b} of R′(t) dt": f"The change, in {unit} per {one}, in the rate at which {does} {span}",
        f"1/{w} times the integral from {a} to {b} of R′(t) dt": f"The average rate of change, in {unit} per {one} per {one}, of the rate at which {does} {span}",
    }
    keys = list(table_)
    k = rng.choice(keys)
    notes = dict(zip(keys, ["That is the integral of R itself: a rate times a time gives an amount.", f"That is the integral of R divided by the length of the interval, {w}.", "That is the integral of R′, which equals R(b) − R(a).", f"That is the integral of R′ divided by the length of the interval, {w}."]))
    return say(rng, f"{setting}, and R is differentiable. What does {k} represent?", table_[k], [(table_[x], notes[x]) for x in keys if x != k],
               {keys[0]: f"Integrating a rate gives the total amount, here in {unit}.", keys[1]: "The integral divided by the length of the interval is the average value of R, which is itself a rate.", keys[2]: f"By the Fundamental Theorem this is R({b}) − R({a}), the change in the rate.", keys[3]: f"This is (R({b}) − R({a}))/{w}, the average rate of change of R."}[k])


def average_backward(rng, d):
    """Average value with a missing piece."""
    kind = rng.choice(["join", "constant", "point", "velocity"])
    if kind == "join":
        a, w1, w2 = rng.randint(0, 3), rng.randint(2, 6), rng.randint(2, 6)
        m1, m3 = rng.randint(1, 12), rng.randint(1, 12)
        b, c = a + w1, a + w1 + w2
        ans = F(m3 * (w1 + w2) - m1 * w1, w2)
        if ans.denominator > 2 or w1 == w2 or m1 == m3:
            raise Degenerate
        return val(rng, f"The average value of a continuous function f on [{a}, {b}] is {m1}, and its average value on [{a}, {c}] is {m3}. What is its average value on [{b}, {c}]?", ans,
                   [(2 * m3 - m1, "The two intervals have different lengths, so they carry different weights."), (m3 - m1, "Averages do not subtract. Integrals do."), (m3 * (w1 + w2) - m1 * w1, f"That is the integral over [{b}, {c}]. Divide by its length."), (F(m1 + m3, 2), "Work with the integrals: each is an average times a length."), (F(m3 * (w1 + w2) - m1 * w1, w1 + w2), f"Divide by the length of [{b}, {c}]."), (F(m3 * (w1 + w2) + m1 * w1, w2), "Subtract the part over the first interval."), (F(m1 * w1 + m3 * w2, w1 + w2), "That treats the second average as if it belonged to the second interval alone.")],
                   f"The integral over [{a}, {c}] is {m3}·{w1 + w2} = {m3 * (w1 + w2)}, and over [{a}, {b}] it is {m1}·{w1} = {m1 * w1}. The difference, {n_(m3 * (w1 + w2) - m1 * w1)}, divided by {w2} gives {n_(ans)}.")
    if kind == "constant":
        b, k = rng.choice([3, 3, 6]), nz(rng, -6, 9)
        q = rng.choice([1, 2, 3])
        avg = q * b * b // 3 + k
        return val(rng, f"The average value of f(x) = {coef(q, 'x²')} + k on the interval [0, {b}] is {n_(avg)}. What is the value of k?", k,
                   [(avg - q * b * b, "The average of x² is a third of its value at the right end."), (avg, "The term with x² contributes to the average too."), (avg - F(q * b * b * b, 3), f"Divide the integral by the length of the interval, {b}."), (avg + F(q * b * b, 3), "Check the sign when you solve for k."), (avg - F(q * b * b, 4), "The average of x² on [0, b] is b²/3, not its value at the middle."), (F(avg, b), "Solve the whole equation for k."), (avg - F(q * b * b, 2), "The antiderivative of x² is x³/3.")],
                   f"The average is (1/{b})·[{'' if q == 3 else f'({frac(F(q, 3))})'}x³ + kx] from 0 to {b} = {q * b * b // 3} + k. So k = {n_(avg)} − {q * b * b // 3} = {n_(k)}.")
    if kind == "point":
        r = rng.randint(1, 4)
        b = 3 * r
        A = rng.choice([1, 2, 3])
        # f(x) = A·√x on [0, b²…]: use f = 3A x² average on [0,b]: A b² = 3A c² → c = b/√3
        c = surd(F(b, 3), 3)
        k = rng.randint(1, 9)
        return val(rng, f"Let f(x) = {3 * A}x² + {k}. At what value of c in the interval (0, {b}) does f(c) equal the average value of f on [0, {b}]?", c,
                   [(F(b, 2), "The average value of a curve that is not a line is not reached at the midpoint."), (F(b, 3), "Solve for c², then take the square root."), (surd(b, 3), "This lies outside the interval."), (surd(F(b, 2), 2), "The average of x² on [0, b] is b²/3, not b²/2."), (A * b * b + k, "That is the average value itself. Find the x at which f reaches it."), (F(b * b, 3), "That is c². Take the square root."), (surd(F(2 * b, 3), 3), "This lies outside the interval.")],
                   f"The average value is (1/{b})·[{coef(A, 'x³')} + {'' if k == 1 else k}x] from 0 to {b} = {A * b * b} + {k}. Setting {3 * A}c² + {k} equal to it gives c² = {b * b // 3}, so c = {c[1]}.")
    T, v0, a = rng.choice([4, 6, 8, 10]), rng.randint(2, 12), rng.choice([2, 4, 6])
    x0 = nz(rng, -9, 9)
    avg = v0 + F(a * T, 2)
    return val(rng, f"A particle moves along the x-axis with constant acceleration {a}. At t = 0 its velocity is {v0} and its position is {n_(x0)}. What is its average velocity from t = 0 to t = {T}?", avg,
               [(v0 + a * T, "That is the velocity at the end."), (F(a * T, 2), "The starting velocity counts too."), (x0 + avg * T, "That is the position at the end."), (avg * T, "That is the displacement. Divide by the time."), (v0 + a, "Use the whole interval of time."), (F(x0 + avg * T, T), "Subtract the starting position before you divide by the time."), (a, "That is the average acceleration.")],
               f"v(t) = {a}t + {v0}. Its average value on [0, {T}] is (1/{T})·[{a // 2 if a > 2 else ''}t² + {v0}t] from 0 to {T} = {n_(avg)}.")


def volume_setup(rng, d):
    """Set up a volume: axis of rotation above, below or to the left; or cross sections."""
    kind = rng.choice(["below", "above", "left", "cross", "cross"])
    fn, end, f2 = rng.choice([("√x", 4, "x"), ("√x", 9, "x"), ("x²", 2, "x⁴"), ("eˣ", 1, "e^(2x)"), ("x³", 2, "x⁶"), ("eˣ", 2, "e^(2x)")])
    region = f"The region R is bounded by the graph of y = {fn}, the x-axis" + (", the y-axis" if fn == "eˣ" else "") + f" and the line x = {end}."
    I = lambda s, hi=end: f"{s} dx from 0 to {hi}"
    if kind == "below":
        k = rng.choice([1, 2, 3, 5])               # at 4 two of the wrong set-ups happen to give the right volume
        return say(rng, f"{region} Which expression gives the volume of the solid formed when R is rotated about the line y = −{k}?", I(f"π∫ [({fn} + {k})² − {k * k}]"),
                   [(I(f"π∫ ({fn} + {k})²"), f"The solid has a hole of radius {k}."), (I(f"π∫ [({fn})² + {k * k}]"), "Square the whole radius, then subtract the square of the hole."), (I(f"π∫ [({fn} − {k})² − {k * k}]"), f"The axis is below the region, so the distance to the curve is {fn} + {k}."), (I(f"π∫ {f2}"), "That is the volume for rotation about the x-axis.")],
                   f"The outer radius is {fn} − (−{k}) = {fn} + {k} and the inner radius is 0 − (−{k}) = {k}. Subtract the squares.")
    if kind == "above":
        top = {("√x", 4): 2, ("√x", 9): 3, ("x²", 2): 4, ("eˣ", 1): 3, ("x³", 2): 8, ("eˣ", 2): 8}[fn, end]
        k = top + rng.choice([2, 3])
        return say(rng, f"{region} Which expression gives the volume of the solid formed when R is rotated about the line y = {k}?", I(f"π∫ [{k * k} − ({k} − {fn})²]"),
                   [(I(f"π∫ ({k} − {fn})²"), "That is the volume of the hole. The solid lies between it and the x-axis."), (I(f"π∫ [({k} − {fn})² − {k * k}]"), "The x-axis is farther from the axis of rotation than the curve is, so it gives the outer radius."), (I(f"π∫ [{k * k} − ({fn})²]"), f"The inner radius is the distance from the curve to y = {k}."), (I(f"π∫ {f2}"), "That is the volume for rotation about the x-axis.")],
                   f"The x-axis is {k} units from the line, so the outer radius is {k}. The curve is {k} − {fn} from it, the inner radius. Subtract the squares.")
    if kind == "left":
        s, k = rng.randint(2, 4), rng.randint(1, 3)
        q = s * s
        J = lambda t: f"{t} dy from 0 to {q}"
        return say(rng, f"The region R in the first quadrant is bounded by the graph of y = x², the y-axis and the line y = {q}. Which expression gives the volume of the solid formed when R is rotated about the line x = −{k}?", J(f"π∫ [(√y + {k})² − {k * k}]"),
                   [(J(f"π∫ (√y + {k})²"), f"The solid has a hole of radius {k}."), (f"π∫ [(x² + {k})² − {k * k}] dx from 0 to {s}", "The axis is vertical, so slices at right angles to it have thickness dy."), (J(f"π∫ [(y² + {k})² − {k * k}]"), "Solve y = x² for x: the radius uses √y."), (J("π∫ y"), "That is the volume for rotation about the y-axis.")],
                   f"Slices at right angles to a vertical axis are washers of thickness dy. The curve is x = √y, so the outer radius is √y + {k} and the inner radius is {k}.")
    shape, lead, note = rng.choice([("squares", "∫", None), ("semicircles with their diameters in R", "(π/8)∫", None), ("equilateral triangles with one side in R", "(√3/4)∫", None), ("isosceles right triangles with one leg in R", "(1/2)∫", None), ("rectangles with the side in R half as long as the height", "2∫", None)])
    notes = {"∫": "That gives square cross sections.", "(π/8)∫": "That gives semicircles with diameters in R.", "(√3/4)∫": "That gives equilateral triangles.", "(1/2)∫": "That gives right triangles with one leg in R, or half of each square.", "2∫": "That gives rectangles twice as tall as the side in R.", "(π/2)∫": "The side in R is the diameter, not the radius." if lead == "(π/8)∫" else "That gives semicircles whose radius lies in R.", "π∫": "That is the solid formed by rotating R about the x-axis."}
    # The wrong set-ups: the wrong constant twice, and a side that is not squared.
    pool = [l for l in ("∫", "(π/8)∫", "(√3/4)∫", "(1/2)∫", "2∫", "(π/2)∫", "π∫") if l != lead]
    if lead == "(π/8)∫":
        pick = ["(π/2)∫", rng.choice(["π∫", "∫"])]
    else:
        pick = rng.sample(pool, 2)
    body = f2
    return say(rng, f"{region} R is the base of a solid. Cross sections at right angles to the x-axis are {shape}. Which expression gives the volume of the solid?", I(f"{lead} {body}"),
               [(I(f"{p} {body}"), notes[p]) for p in pick] + [(I(f"{lead} {fn}"), "The area of a cross section depends on the square of its side.")],
               f"The side in R has length {fn}, and its square is {f2}. The area of each cross section is " + {"∫": "that square", "(π/8)∫": "(1/2)π(side/2)² = (π/8)(side)²", "(√3/4)∫": "(√3/4)(side)²", "(1/2)∫": "(1/2)(side)²", "2∫": "side · 2(side)"}[lead] + ".")


def cube(q, note):
    """(the cube root of a fraction as a pair, note)."""
    return ((float(q) ** (1 / 3), f"{q}^(1/3)" if q.denominator == 1 else f"({q})^(1/3)"), note)


def area_parameters(rng, d):
    """For what constant does the region have a given area or volume?"""
    kind = rng.choice(["between", "between", "half", "volume"])
    if kind == "between":
        k, a = rng.randint(2, 6), rng.choice([1, 1, 2, 3])
        # y = a x² and y = a k x: area a k³/6
        A = F(a * k ** 3, 6)
        slope = a * k
        curve = coef(a, "x²")
        return val(rng, f"For k > 0, the region bounded by the graphs of y = {curve} and y = kx has an area of {frac(A)}. What is the value of k?", slope,
                   ([(k, f"That is the x-coordinate where the graphs meet: x = k/{a}.")] if a > 1 else []) +
                   [(k * k * a, "That is the y-coordinate where the graphs meet."), cube(F(slope ** 3, 6), f"The area is k³/{6 * a * a}, not k³/{a * a}." if a > 1 else "The area is k³/6, not k³."), (surd(1, slope ** 3), f"k³ is {slope ** 3}: take the cube root, not the square root."), cube(F(slope ** 3, 5), "Subtract the area under the parabola; do not add it.")] + ([(slope ** 3, "That is k³. Take the cube root.")] if slope <= 8 else []),
                   f"The graphs meet at x = 0 and x = {'k' if a == 1 else f'k/{a}'}. The area is the integral of (kx − {curve}), which is k³/{6 * a * a}. Setting it equal to {frac(A)} gives k³ = {slope ** 3} and k = {slope}.")
    if kind == "half":
        s = rng.randint(1, 5)
        H = 4 * s * s if rng.random() < 0.5 else rng.choice([1, 9, 16, 25])
        # y = √x from 0 to H: area under to c is half: c^{3/2} = H^{3/2}/2 → c = H / 2^{2/3}
        val_ = H / 2 ** (2 / 3)
        return val(rng, f"The region between the graph of y = √x and the x-axis from x = 0 to x = {H} is divided into two parts of equal area by the line x = c. What is the value of c?", (val_, f"{H}/2^(2/3)" if H > 1 else "1/2^(2/3)"),
                   [((H / 2, n_(F(H, 2))), "The region is taller on the right, so equal widths do not give equal areas."), ((H / 2 ** 1.5, f"{H}/2^(3/2)"), "Solve c^(3/2) = H^(3/2)/2 by raising both sides to the power 2/3."), ((H / 4, n_(F(H, 4))), "Take the 2/3 power of 1/2, not its square."), ((3 * H / 4, n_(F(3 * H, 4))), "Set the integral from 0 to c equal to half of the whole area."), ((H / 2 ** 0.5, f"{H}/√2"), "The antiderivative of √x is (2/3)x^(3/2)."), ((H / 2 ** (1 / 3), f"{H}/2^(1/3)"), "Raise 1/2 to the power 2/3.")],
                   f"The area from 0 to c is (2/3)c^(3/2), and the whole area is (2/3)·{H}^(3/2). Half of it means c^(3/2) = {H}^(3/2)/2, so c = {H}/2^(2/3).")
    k, n = rng.randint(2, 6), rng.choice([1, 2])
    a = rng.randint(1, 4)
    # y = a√x rotated about the x-axis from 0 to k: π a² k²/2
    V = F(a * a * k * k, 2)
    fn = "√x" if a == 1 else f"{a}√x"
    return val(rng, f"The region bounded by the graph of y = {fn}, the x-axis and the line x = k, with k > 0, is rotated about the x-axis. The volume of the solid is {pi(V)}. What is the value of k?", k,
               [(k * k, "That is k². Take the square root."), (surd(F(k, 2), 2), "The antiderivative of x is x²/2, not x²."), (F(k * k, 2), "The antiderivative of x is x²/2, and k² still needs a square root."), (surd(k, a), f"Square the whole radius: the factor {a} becomes {a * a}."), (a * k, f"Square the factor {a} in the radius, then divide by it.") if a > 1 else (surd(k, 2), "The integral of x from 0 to k is k²/2. The 2 has been used twice."), (V, "That is the volume divided by π.")],
               f"The volume is π times the integral from 0 to k of {'' if a == 1 else a * a}x dx = {f"({pi(F(a * a, 2))})" if a % 2 else pi(F(a * a, 2))}k². Setting it equal to {pi(V)} gives k² = {k * k} and k = {k}.")


# =========================================================================== Calculus BC only

def parts_table(rng, d):
    """Integration by parts with values from a table."""
    a, b = rng.choice([(0, 2), (1, 3), (0, 3), (1, 4), (2, 5)])
    fa, fb, da, db = (nz(rng, -5, 7) for _ in range(4))
    if rng.random() < 0.5:
        ans = (b * db - fb) - (a * da - fa)
        return val(rng, f"The function f has a continuous second derivative, with the values in the table. What is the integral from {a} to {b} of x·f″(x) dx?", ans,
                   [(b * db - a * da, "That is u·v. Subtract the integral of v du, which is f(b) − f(a)."), ((b * db + fb) - (a * da + fa), "Integration by parts subtracts the second integral."), (b * db - fb, "Subtract the value at the lower limit."), (db - da, "That is the integral of f″ without the factor x."), (fb - fa, "That is the integral of f′."), (F(b * b - a * a, 2) * (db - da), "The integral of a product is not the product of the integrals."), (b * fb - a * fa, "v is f′, the antiderivative of f″.")],
                   f"Let u = x and dv = f″(x) dx, so v = f′(x). The integral is [x·f′(x) − f(x)] from {a} to {b} = ({n_(b * db)} − {par(fb)}) − ({n_(a * da)} − {par(fa)}) = {n_(ans)}.",
                   table("Values of f and f′", ["x", "f(x)", "f′(x)"], [[str(a), n_(fa), n_(da)], [str(b), n_(fb), n_(db)]]))
    J = nz(rng, -9, 12)
    ans = b * fb - a * fa - J
    return val(rng, f"The function f has a continuous derivative, with the values in the table. If the integral from {a} to {b} of f(x) dx is {n_(J)}, what is the integral from {a} to {b} of x·f′(x) dx?", ans,
               [(b * fb - a * fa, "That is u·v. Subtract the integral of v du, which is the given integral."), (ans + 2 * J, "Integration by parts subtracts the second integral."), (b * fb - J, "Subtract the value of x·f(x) at the lower limit."), (fb - fa - J, "u·v is x·f(x), so multiply each value of f by its x."), (F(b * b - a * a, 2) * (fb - fa), "The integral of a product is not the product of the integrals."), (J - b * fb + a * fa, "Check which way the subtraction goes."), (b * db - a * da - J, "v is f(x), the antiderivative of f′(x).")],
               f"Let u = x and dv = f′(x) dx, so v = f(x). The integral is [x·f(x)] from {a} to {b} minus the integral of f: {n_(b * fb)} − {par(a * fa)} − {par(J)} = {n_(ans)}.",
               table("Values of f and f′", ["x", "f(x)", "f′(x)"], [[str(a), n_(fa), n_(da)], [str(b), n_(fb), n_(db)]]))


def improper_parameters(rng, d):
    """Improper integrals solved for a constant."""
    kind = rng.choice(["xe", "power", "converge", "atan"])
    if kind == "xe":
        k = rng.randint(2, 7)
        return val(rng, f"For a constant k > 0, the integral from 0 to ∞ of xe^(−kx) dx equals 1/{k * k}. What is the value of k?", k,
                   [(k * k, "Integration by parts gives 1/k², not 1/k."), (F(1, k), "Solve 1/k² for k, not for its reciprocal."), (F(1, k * k), "That is the value of the integral."), (2 * k, "The integral is 1/k², with no factor of 2."), (F(k * k, 2), "Take the square root.")],
                   f"By parts, the integral is the limit of [−(x/k)e^(−kx) − (1/k²)e^(−kx)] from 0 to b, which is 1/k². So k² = {k * k} and k = {k}.", fmt=frac)
    if kind == "power":
        p, a = rng.randint(2, 4), rng.randint(2, 4)
        c = rng.randint(1, 6)
        k = c * (p - 1) * a ** (p - 1)
        return val(rng, f"For what value of k does the integral from {a} to ∞ of k/x{sup(p)} dx equal {c}?", k,
                   [(c * (p + 1) * a ** (p + 1) if p < 3 else c * (p - 1) * a ** p, "The antiderivative of x to a power raises the exponent by 1."), (c * a ** (p - 1), f"Dividing by the new exponent gives a factor of 1/{p - 1}.") if p > 2 else (c * (p + 1), "Evaluate the antiderivative at the lower limit too."), (c * p * a ** p, "That differentiates instead of integrating."), (c * (p - 1), f"The lower limit is {a}, not 1."), (F(c, (p - 1) * a ** (p - 1)), "Solve for k by multiplying, not dividing."), (c, "The integral of 1/xᵖ alone is not 1.")],
                   f"The integral is k times the limit of [−1/({'' if p == 2 else p - 1}x{sup(p - 1) if p > 2 else ''})] from {a} to b, which is k/{(p - 1) * a ** (p - 1)}. Setting it equal to {c} gives k = {k}.".replace("1/(x)", "1/x"))
    if kind == "converge":
        m_, c = rng.randint(2, 4), rng.randint(1, 6)
        up = rng.random() < 0.6
        t = F(1 + c, m_)
        expo = f"{m_}p − {c}"
        if t.denominator > 1 and t.denominator > 4:
            raise Degenerate
        lo = F(c, m_)
        T = lambda s, v: f"p {s} {frac(v)}"
        if up:
            return say(rng, f"For which values of p does the integral from 1 to ∞ of 1/x^({expo}) dx converge?", T(">", t),
                       [(T("≥", t), "At that value the integrand is 1/x, and the integral diverges."), (T("<", t), "The integral from 0 to 1 behaves that way. Here x grows without bound."), (T(">", lo), "It is not enough for the integrand to approach 0: the exponent must exceed 1."), (T(">", 1), "The exponent, not p itself, must exceed 1.") if t != 1 else (T(">", 2), "The exponent, not p itself, must exceed 1.")],
                       f"The integral of 1/xᵃ from 1 to ∞ converges only when a > 1. So {expo} > 1, which gives p > {frac(t)}.")
        return say(rng, f"For which values of p does the integral from 0 to 1 of 1/x^({expo}) dx have a finite value?", T("<", t),
                   [(T("≤", t), "At that value the integrand is 1/x, and the integral diverges."), (T(">", t), "The integral from 1 to ∞ behaves that way. Here the trouble is at 0."), (T("<", lo), "The integrand may be unbounded near 0 and still have a finite integral."), (T("<", 1), "The exponent, not p itself, must be less than 1.") if t != 1 else (T("<", 2), "The exponent, not p itself, must be less than 1.")],
                   f"The integral of 1/xᵃ from 0 to 1 is finite only when a < 1. So {expo} < 1, which gives p < {frac(t)}.")
    c, A = rng.randint(2, 6), rng.randint(1, 5)
    q = F(A, 2 * c)
    return val(rng, f"For a constant k > 0, the integral from 0 to ∞ of {A}/(x² + k²) dx equals {pi(q)}. What is the value of k?", c,
               [(2 * c, "The limit of arctan(x/k) is π/2, not π."), (c * c, "That is k². Take the square root."), (F(c, 2), "The limit of arctan(x/k) is π/2, not 2π."), (F(1, c), "The integral of 1/(x² + k²) is (1/k) arctan(x/k)."), (F(A, 2), "Solve for k: it is in the denominator."), (A * c, "The coefficient belongs on both sides of the equation.")],
               f"The integral is the limit of ({A}/k) arctan(x/k) from 0 to b, which is ({A}/k)(π/2). Setting it equal to {pi(q)} gives k = {c}.")


def partial_fractions(rng, d):
    """Two constants, two signs: only one combination has the right numerator."""
    p, q = rng.sample([v for v in range(-5, 6) if v], 2)
    A, B = rng.sample([v for v in range(-4, 6) if v], 2)
    if A == -B or p == -q:
        raise Degenerate
    lin, const = A + B, -(A * q + B * p)
    top = poly([lin, const])
    den = poly([1, -(p + q), p * q])
    term = lambda k, z, first=False: ((("−" if k < 0 else "") if first else ("+ " if k > 0 else "− ")) + ("" if abs(k) == 1 else f"{abs(k)} ") + f"ln|{xm(z)}|")
    L = lambda a, u, b, v: f"{term(a, u, True)} {term(b, v)} + C"
    first = rng.random() < 0.5
    args = (A, p, B, q) if first else (B, q, A, p)
    a, u, b, v = args
    return say(rng, f"What is the indefinite integral of ({top})/({den}) dx?", L(*args),
               [(L(b, u, a, v), "The two constants are attached to the wrong factors."), (L(a, -u, b, -v), f"The denominator is 0 at x = {n_(u)} and x = {n_(v)}, so its factors are {br(u)} and {br(v)}."), (L(-a, u, b, v), f"After the denominators are cleared, x = {n_(u)} gives the first constant: {n_(a)}, not {n_(-a)}."), (L(a, u, -b, v), f"After the denominators are cleared, x = {n_(v)} gives the second constant: {n_(b)}, not {n_(-b)}.")],
               f"The denominator is {br(u)}{br(v)}. Writing the fraction as A/{br(u)} + B/{br(v)} and clearing denominators, x = {n_(u)} gives A = {n_(a)} and x = {n_(v)} gives B = {n_(b)}. Each term integrates to a logarithm.")


def euler_backward(rng, d):
    """Two Euler steps with an unknown constant, or the side on which the estimate falls."""
    if rng.random() < 0.5:
        h = F(1, 2)
        y0, k = 4 * rng.randint(1, 4), 4 * nz(rng, -5, 6)
        y1 = y0 * (1 + h)
        y2 = y1 + h * (k * h + y1)
        return val(rng, f"Let y = f(x) be the solution of dy/dx = kx + y with f(0) = {y0}, where k is a constant. Euler's method, starting at x = 0 with two steps of equal size, gives the approximation f(1) ≈ {n_(y2)}. What is the value of k?", k,
                   [(F(k, 2), "The second slope is k(1/2) + y₁, and it is multiplied by the step size too."), (2 * k, "The x-value at the second step is 1/2."), (y2 - 2 * y0, "That uses one step of size 1."), (y2 - y1, "That is the change in y over the second step."), ((y2 - y1) / h - y0, "Use the new value of y in the second slope."), (-k, "Check the sign when you solve for k."), (F(k, 4), "The term with k is multiplied by the step size once and by x once.")],
                   f"The first slope is k·0 + {y0} = {y0}, so y₁ = {y0} + (1/2)·{y0} = {n_(y1)}. The second slope is k/2 + {n_(y1)}, so y₂ = {n_(y1)} + (1/2)(k/2 + {n_(y1)}) = {n_(y1 * F(3, 2))} + k/4. Setting this equal to {n_(y2)} gives k = {n_(k)}.")
    h = rng.choice([F(1, 2), F(1, 10), F(1, 5)])
    if rng.random() < 0.5:
        y0, x0 = rng.randint(1, 6), 0
        f = lambda x, y: x + y
        rhs, low, bend = "x + y", True, "d²y/dx² = 1 + dy/dx, which is positive for x ≥ 0 and y > 0, so the graph is concave up and lies above its tangent lines"
    else:
        c = rng.randint(6, 14)
        y0, x0 = rng.randint(1, c - 2), 0
        f = lambda x, y: c - y
        rhs, low, bend = f"{c} − y", False, f"d²y/dx² = −dy/dx = −({c} − y), which is negative for y < {c}, so the graph is concave down and lies below its tangent lines"
    y1 = y0 + h * f(x0, y0)
    y2 = y1 + h * f(x0 + h, y1)
    bad = y0 + 2 * h * f(x0, y0)
    a, b = ("less", "greater") if low else ("greater", "less")
    D = lambda v: n_(float(v))
    end = D(x0 + 2 * h)
    return grid(rng, f"Let y = f(x) be the solution of dy/dx = {rhs} with f(0) = {y0}. Euler's method with two steps of size {D(h)} is used to approximate f({end}). Which statement about the approximation is true?",
                (f"It is {D(y2)}", f"It is {D(bad)}"), (f"which is {a} than f({end})", f"which is {b} than f({end})"),
                (f"That is one step of size {D(2 * h)}. The slope must be worked out again after the first step.", "Use the sign of d²y/dx²: it tells on which side of its tangent lines the graph lies.", "Check both the second step and the concavity."),
                f"y₁ = {y0} + {D(h)}·{D(f(x0, y0))} = {D(y1)}, and y₂ = {D(y1)} + {D(h)}·{D(f(x0 + h, y1))} = {D(y2)}. Also, {bend}. The approximation is too {'small' if low else 'large'}.")


def logistic_reasoning(rng, d):
    """What a logistic equation says without solving it."""
    K = rng.choice([200, 300, 400, 500, 600, 800])
    b = F(1, rng.choice([100, 200, 400, 500, 1000]))
    r = K * b
    if r.denominator not in (1, 2, 4, 5, 10) or r > 4:
        raise Degenerate
    D = lambda v: n_(float(v))
    eq = f"dP/dt = {D(r) if r != 1 else ''}P − P²/{b.denominator}"
    kind = rng.choice(["rate", "size", "fate", "start"])
    what = rng.choice((["deer in a park", "trout in a lake"] if r <= F(1, 2) else []) + (["rabbits on an island"] if r <= 2 else []) + ["beetles in a greenhouse", "snails in a pond"])
    if kind == "rate":
        ans = r * K / 4
        return val(rng, f"The number P of {what} t years after a count satisfies {eq}. What is the greatest rate, per year, at which the population can grow?", ans,
                   [(r * K / 2, "Substitute P = K/2 in both terms."), (F(K, 2), "That is the population at which it grows fastest, not the rate."), (r * K, "That uses only the first term, at the carrying capacity."), (r, "That is the growth rate per head for a very small population."), (F(K), "That is the carrying capacity."), (r * K / 8, "The product P(K − P) is K²/4 at its greatest."), (0, "The rate is 0 at the carrying capacity, where growth stops.")],
                   f"dP/dt = P({K} − P)/{b.denominator}, a parabola in P that is greatest halfway between its zeros, at P = {K // 2}. There dP/dt = {K // 2}·{K // 2}/{b.denominator} = {D(ans)}.")
    if kind == "size":
        return val(rng, f"The number P of {what} t years after a count satisfies {eq}, and P(0) = {K // 10}. How large is the population when it is growing fastest?", F(K, 2),
                   [(K, "That is the carrying capacity, where the growth rate is 0."), (F(K, 4), "The growth rate is a parabola in P with zeros at 0 and at the carrying capacity."), (F(b.denominator), "That is a constant of the equation. Find where dP/dt is 0 first."), (F(b.denominator, 2), "Factor the equation to find the carrying capacity."), (F(K * 11, 20), "The starting value does not matter: use the midpoint between 0 and the carrying capacity."), (2 * K, "The population cannot grow past the carrying capacity from below."), (F(3 * K, 4), "The growth rate is greatest at the middle of its two zeros.")],
                   f"dP/dt = P({K} − P)/{b.denominator} is 0 at P = 0 and P = {K}. It is a parabola in P, so it is greatest at P = {K // 2}, which the population passes on its way from {K // 10} to {K}.")
    if kind == "fate":
        P0 = rng.choice([K // 10, K // 2 + K // 10, K + K // 2, 2 * K])
        opts = {"up": f"It increases toward {K}", "down": f"It decreases toward {K}", "zero": "It decreases toward 0", "free": "It increases without bound", "half": f"It increases toward {K // 2}"}
        right = "up" if P0 < K else "down"
        notes = {"up": f"At P = {P0} the right side is negative.", "down": f"At P = {P0} the right side is positive.", "zero": f"dP/dt is 0 at P = {K}, and the population cannot cross that value.", "free": f"The term −P²/{b.denominator} takes over as P grows.", "half": f"{K // 2} is where the growth is fastest, not where it stops."}
        others = ["down", "zero", "free", "half"] if right == "up" else ["up", "zero", "free"]
        return say(rng, f"The number P of {what} t years after a count satisfies {eq}, and P(0) = {P0}. What happens to P as t increases?", opts[right], [(opts[o], notes[o]) for o in others],
                   f"dP/dt = P({K} − P)/{b.denominator}. Since P(0) is {'less' if P0 < K else 'greater'} than {K}, dP/dt is {'positive' if P0 < K else 'negative'}, and P {'rises' if P0 < K else 'falls'} toward the carrying capacity {K}.")
    a_, c_ = rng.choice([(K // 4, F(3, 16)), (K // 5, F(4, 25)), (K // 10, F(9, 100))])
    ans = b * a_ * (K - a_)
    if ans.denominator > 10:
        raise Degenerate
    return val(rng, f"The number P of {what} t years after a count satisfies {eq}. The population is growing at {D(ans)} per year when P = {a_}. At what other value of P does it grow at the same rate?", K - a_,
               [(K, "At the carrying capacity the growth rate is 0."), (F(K, 2), "That is where the growth is fastest. The rate is reached once on each side of it."), (F(K, 2) + a_, f"Reflect {a_} across {K // 2}: the two values add to {K}."), (2 * a_, "Doubling the population does not leave the rate unchanged."), (K + a_, "Above the carrying capacity the population falls."), (F(b.denominator) - a_, "The two values add to the carrying capacity, not to the constant in the equation."), (F(K, 2) - a_, f"The two values add to {K}.")],
               f"dP/dt = P({K} − P)/{b.denominator} is a parabola in P, symmetric about P = {K // 2}. The value that matches {a_} is {K} − {a_} = {K - a_}.")


def arc_recognize(rng, d):
    """From a length integral back to the curve."""
    kind = rng.choice(["power", "root", "log", "exp"])
    c = rng.randint(1, 9)
    sgn = lambda v: "" if v == 0 else f" {sg(v)}"
    if kind == "power":
        a, n = rng.randint(1, 3), rng.choice([2, 3])
        x0, inside = 1, f"{(a * n) ** 2}x{sup(2 * n - 2)}"
        y = lambda A, e, off: f"y = {coef(A, 'x' + sup(e) if e > 1 else 'x')}{sgn(off)}"
        right = y(a, n, c - a)
        wrong = [(y(a * n, n - 1, c - a * n), "That is y′ (with a constant added). Integrate it to get y."), (y(a * n, n, c - a * n), "The power rule brings down a factor when you differentiate: check y′."), (y(a, n, c), f"Its derivative is right, but at x = 1 it is {a + c}."), (y((a * n) ** 2, 2 * n - 2, c - (a * n) ** 2), "The integrand holds the square of y′. Take its root first.")]
        why = f"The length is the integral of √(1 + (y′)²), so (y′)² = {inside} and y′ = {coef(a * n, 'x' + (sup(n - 1) if n > 2 else ''))}. Then y = {coef(a, 'x' + sup(n))} + C, and y(1) = {c} gives the constant."
    elif kind == "root":
        a = rng.randint(1, 5)
        x0, inside = 1, f"{a * a}/x" if a > 1 else "1/x"
        right = f"y = {2 * a}√x{sgn(c - 2 * a)}"
        wrong = [(f"y = {a if a > 1 else ''}√x{sgn(c - a)}", f"The derivative of √x is 1/(2√x)."), (f"y = {a if a > 1 else ''}/√x{sgn(c - a)}".replace("= /", "= 1/"), "That is y′ (with a constant added). Integrate it to get y."), (f"y = {a * a if a > 1 else ''}{' ' if a > 1 else ''}ln x{sgn(c)}", "The integrand holds the square of y′. Take its root first."), (f"y = {2 * a}√x{sgn(c)}", f"Its derivative is right, but at x = 1 it is {2 * a + c}.")]
        why = f"(y′)² = {inside}, so y′ = {a}/√x and y = {2 * a}√x + C. The condition y(1) = {c} gives the constant."
    elif kind == "log":
        a = rng.randint(2, 6)
        x0, inside = 1, f"{a * a}/x²"
        right = f"y = {a} ln x{sgn(c)}"
        wrong = [(f"y = {a}/x{sgn(c - a)}", "That is y′ (with a constant added). Integrate it to get y."), (f"y = −{a * a}/x{sgn(c + a * a)}", "The integrand holds the square of y′. Take its root first."), (f"y = {a * a} ln x{sgn(c)}", "The integrand holds the square of y′. Take its root first."), (f"y = {a} ln x{sgn(c - a)}", f"Its derivative is right, but at x = 1 it is {n_(c - a)}: ln 1 = 0.")]
        why = f"(y′)² = {inside}, so y′ = {a}/x and y = {a} ln x + C. Since ln 1 = 0, the constant is {c}."
    else:
        k = rng.randint(2, 4)
        x0, inside = 0, f"{k * k}e^({2 * k}x)"
        right = f"y = e^({k}x){sgn(c - 1)}"
        wrong = [(f"y = {k}e^({k}x){sgn(c - k)}", "That is y′ (with a constant added). Integrate it to get y."), (f"y = e^({2 * k}x){sgn(c - 1)}", "The square root halves the exponent."), (f"y = e^({k}x){sgn(c)}", f"Its derivative is right, but at x = 0 it is {c + 1}: e⁰ = 1."), (f"y = {k * k}e^({k}x){sgn(c - k * k)}", "Take the square root of the whole expression, then integrate.")]
        why = f"(y′)² = {inside}, so y′ = {k}e^({k}x) and y = e^({k}x) + C. Since e⁰ = 1, the constant is {c - 1}."
    b = x0 + rng.randint(2, 4)
    return say(rng, f"The length of an increasing curve y = f(x) from x = {x0} to x = {b} is given by ∫ √(1 + {inside}) dx from {x0} to {b}, and f({x0}) = {c}. Which could be the equation of the curve?", right, wrong, why)


def parametric_second(rng, d):
    """d²y/dx² for a parametric curve: divide by dx/dt a second time."""
    kind = rng.choice(["poly", "poly", "log", "ellipse"])
    if kind == "poly":
        a, c, t = rng.randint(1, 3), nz(rng, -6, 6), rng.choice([1, 2, 3, -1, -2])
        b, e = rng.randint(-5, 9), rng.randint(-5, 9)
        xt = f"{coef(a, 't²')}" + (f" {sg(b)}" if b else "")
        yt = f"t³ {'+' if c > 0 else '−'} {coef(abs(c), 't')}" + (f" {sg(e)}" if e else "")
        dx, d2x, dy, d2y = 2 * a * t, 2 * a, 3 * t * t + c, 6 * t
        work = f"dy/dx = (3t² {sg(c)})/({coef(2 * a, 't')})"
    elif kind == "log":
        c, t = nz(rng, -5, 6), rng.choice([1, 2, 3])
        a = rng.randint(1, 3)
        xt, yt = "ln t", f"{coef(a, 't²')} {'+' if c > 0 else '−'} {coef(abs(c), 't')}"
        dx, d2x, dy, d2y = F(1, t), F(-1, t * t), 2 * a * t + c, 2 * a
        work = f"dy/dx = ({coef(2 * a, 't')} {sg(c)})/(1/t) = {coef(2 * a, 't²')} {'+' if c > 0 else '−'} {coef(abs(c), 't')}"
    else:
        p, q = rng.sample(range(2, 7), 2)
        th, s, co = rng.choice([("π/2", F(1), 0), ("π/6", F(1, 2), None)])
        ans = F(-q, p * p) / s ** 3
        return val(rng, f"A curve is given by x = {p} cos t and y = {q} sin t. What is d²y/dx² at t = {th}?", ans,
                   [(-ans, "Check the sign of the derivative of cot t."), (F(q, p), "The second derivative of y is not divided by the second derivative of x."), (F(-q, p) / s ** 2 if s != 1 else F(-q, 1), "Divide by dx/dt once more after differentiating dy/dx."), (F(-q, p * p) / s if s != 1 else F(-p, q * q), "Three factors of sin t end up in the denominator." if s != 1 else "x′ is −" + str(p) + " sin t, so the denominator has the square of " + str(p) + "."), (F(q, p) / s ** 2, "Divide by dx/dt once more, and check the sign."), (-q * s, "That is the second derivative of y with respect to t.")],
                   f"dy/dx = {q} cos t/(−{p} sin t) = −({frac(F(q, p))}) cot t. Its derivative with respect to t is ({frac(F(q, p))}) csc² t. Dividing by dx/dt = −{p} sin t gives −{"" if q == p * p else frac(F(q, p * p)) + "·"}csc³ t, which is {frac(ans)} at t = {th}.", fmt=frac)
    m1 = F(dy) / dx
    dm = (F(d2y) * dx - F(dy) * d2x) / F(dx) ** 2
    ans = dm / dx
    if ans.denominator > 40 or ans == 0:
        raise Degenerate
    return val(rng, f"A curve is given by x = {xt} and y = {yt}" + (" for t > 0" if kind == "log" else "") + f". What is d²y/dx² at t = {n_(t)}?", ans,
               [(F(d2y) / d2x, "The second derivative of y is not divided by the second derivative of x."), (dm, "That is the derivative of dy/dx with respect to t. Divide by dx/dt once more."), (m1, "That is dy/dx."), (F(d2y) / F(dx) ** 2, "dy/dx is a quotient: its derivative needs the quotient rule."), (dm * dx, "Divide by dx/dt, do not multiply."), (F(d2y), "That is the second derivative of y with respect to t."), (F(d2y) / dx, "Differentiate the whole quotient dy/dx, not only its numerator.")],
               f"{work}. Its derivative with respect to t is {frac(dm)} at t = {n_(t)}. Dividing by dx/dt = {frac(F(dx))} gives {frac(ans)}.", fmt=frac)


def plane_motion(rng, d):
    """A particle in the plane: several steps from velocity to the answer."""
    kind = rng.choice(["speed", "distance", "position"])
    if kind == "speed":
        r = rng.randint(1, 3)
        a, c, k = rng.randint(1, 5), rng.randint(1, 3), None
        # x′ = 2a t − s, y′ = 3c(t² − r²)
        s = rng.randint(0, 6)
        xs_ = f"{coef(a, 't²')}" + (f" − {coef(s, 't')}" if s else "")
        ys_ = f"{coef(c, 't³')} − {coef(3 * c * r * r, 't')}"
        vx = 2 * a * r - s
        if vx == 0:
            raise Degenerate
        return val(rng, f"A particle moves in the plane so that x(t) = {xs_} and y(t) = {ys_} for t > 0. What is the speed of the particle at the moment when its path has a horizontal tangent?", abs(vx),
                   [(r, "That is the time at which the tangent is horizontal."), (0, "Only the vertical part of the velocity is 0 at that moment."), (6 * c * r, "That is the vertical part of the acceleration."), (abs(a * r * r - s * r) if abs(a * r * r - s * r) != abs(vx) else 2 * a, "That uses the position. Speed comes from the derivatives."), (2 * a * r + s if s else a * r, "Check the derivative of x."), (3 * c * r * r, "That comes from only part of dy/dt."), (2 * a, "That is the horizontal part of the acceleration.")],
                   f"dy/dt = {3 * c}t² − {3 * c * r * r} is 0 at t = {r}. There dx/dt = {2 * a}·{r}{' − ' + str(s) if s else ''} = {n_(vx)}, and the speed is √({n_(vx)}² + 0²) = {abs(vx)}.".replace(f"√(−", "√((−").replace("((−" + str(abs(vx)) + "²", "((−" + str(abs(vx)) + ")²"))
    if kind == "distance":
        k, T = rng.randint(1, 3), rng.randint(1, 4)
        # x′ = 6kt, y′ = 3kt² − 3k → speed 3k(t²+1); scale
        dist = k * (T ** 3 + 3 * T)
        disp2 = (3 * k * T * T) ** 2 + (k * T ** 3 - 3 * k * T) ** 2
        R = surd(1, disp2)
        return val(rng, f"A particle moves in the plane with velocity vector ⟨{6 * k}t, {3 * k}t² − {3 * k}⟩ for t ≥ 0. What is the total distance it travels from t = 0 to t = {T}?", dist,
                   [(R, "That is the straight distance between the two ends of the path."), (3 * k * (T * T + 1), "That is the speed at the end. Integrate the speed over the time."), (3 * k * T * T + abs(k * T ** 3 - 3 * k * T), "Combine the two parts of the velocity as √(x′² + y′²) before integrating."), (3 * k * (T * T + 1) * T, "The speed is not constant."), (k * T ** 3, "The constant term of the speed has been lost."), (3 * k * T * T, "That is the change in x alone."), (dist + 3 * k * T, "Check the antiderivative of the constant term.")],
                   f"The speed is √({36 * k * k}t² + ({3 * k}t² − {3 * k})²) = √(({3 * k}t² + {3 * k})²) = {3 * k}t² + {3 * k}. Its integral from 0 to {T} is {coef(k, '')}{T ** 3}{' + '}{3 * k * T} = {dist}.".replace(f"{coef(k, '')}{T ** 3}", str(k * T ** 3)))
    a, b = rng.randint(1, 4), nz(rng, 1, 4)
    p, q = rng.randint(-5, 7), rng.randint(-5, 7)
    t1 = rng.randint(2, 4)
    X = p + a * (t1 * t1 - 1)
    Y = q + b * (t1 ** 3 - 1)
    P = lambda x, y: f"({n_(x)}, {n_(y)})"
    return say(rng, f"A particle moves in the plane with velocity vector ⟨{2 * a}t, {3 * b}t²⟩. At t = 1 it is at the point {P(p, q)}. Where is it at t = {t1}?", P(X, Y),
               [(P(X + a, Y + b), "Integrate from t = 1, not from t = 0."), (P(X - p, Y - q), "That is the displacement. Add the position at t = 1."), (P(p + 2 * a * t1, q + 3 * b * t1 * t1), "Integrate the velocity; do not add its final value."), (P(p + 2 * a * t1 * (t1 - 1), q + 3 * b * t1 * t1 * (t1 - 1)), "The velocity is not constant.")],
               f"The displacement is the integral of the velocity from 1 to {t1}: ⟨{a * t1 * t1} − {a}, {b * t1 ** 3} − {b}⟩ = ⟨{X - p}, {Y - q}⟩. Adding it to {P(p, q)} gives {P(X, Y)}.")


def polar_slope(rng, d):
    """dy/dx, or a rate, on a polar curve."""
    a, b = rng.randint(1, 6), nz(rng, -5, 6)
    fn = rng.choice(["sin", "cos"])
    ang, S, C = rng.choice([("0", 0, 1), ("π/2", 1, 0), ("π", 0, -1), ("3π/2", -1, 0)])
    r = a + b * (S if fn == "sin" else C)
    dr = b * (C if fn == "sin" else -S)
    dy, dx = dr * S + r * C, dr * C - r * S
    curve = f"r = {a} {'+' if b > 0 else '−'} {'' if abs(b) == 1 else str(abs(b)) + ' '}{fn} θ"
    if rng.random() < 0.6:
        if dx == 0 or dy == 0 or r == 0 or abs(F(dy, dx)) == 1:
            raise Degenerate
        ans = F(dy, dx)
        return val(rng, f"What is the slope of the line tangent to the polar curve {curve} at the point where θ = {ang}?", ans,
                   [(dr, "That is dr/dθ, not dy/dx."), (F(dx, dy), "dy/dx is dy/dθ divided by dx/dθ, not the reverse."), (-ans, "x = r cos θ, so dx/dθ = (dr/dθ) cos θ − r sin θ."), (0, "Both terms of dy/dθ = (dr/dθ) sin θ + r cos θ have to be worked out."), (F(dr, a), "Find x and y as functions of θ first."), (r, "That is the value of r.") , (1, "Work out dy/dθ and dx/dθ separately.")],
                   f"At θ = {ang}, r = {n_(r)} and dr/dθ = {n_(dr)}. dy/dθ = (dr/dθ) sin θ + r cos θ = {n_(dy)} and dx/dθ = (dr/dθ) cos θ − r sin θ = {n_(dx)}, so dy/dx = {frac(ans)}.", fmt=frac)
    w = rng.randint(2, 5)
    which = rng.choice(["x", "y"])
    ans, other = (dx * w, dy * w) if which == "x" else (dy * w, dx * w)
    if ans == 0:
        raise Degenerate
    return val(rng, f"A particle moves along the polar curve {curve} so that dθ/dt = {w} at all times. What is d{which}/dt when θ = {ang}?", ans,
               [(F(ans, w), "Multiply by dθ/dt: the chain rule."), (other, f"That is d{'y' if which == 'x' else 'x'}/dt."), (dr * w, "That is dr/dt."), (-ans, f"Check the signs in d{which}/dθ."), (r * w, f"d{which}/dθ has a term with dr/dθ and a term with r."), (r, "That is the value of r."), (w, "That is dθ/dt."), (0, f"One term of d{which}/dθ is 0 here, but not both.")],
               f"At θ = {ang}, r = {n_(r)} and dr/dθ = {n_(dr)}. d{which}/dθ = " + ("(dr/dθ) cos θ − r sin θ" if which == "x" else "(dr/dθ) sin θ + r cos θ") + f" = {n_(F(ans, w))}. Multiplying by dθ/dt = {w} gives {n_(ans)}.")


def polar_region(rng, d):
    """Set up the area between two polar curves."""
    k = rng.randint(1, 4)
    kind = rng.choice(["card", "circle", "inner"])
    I = lambda body, lo, hi: f"(1/2)∫ {body} dθ from {lo} to {hi}"
    if kind == "card":
        out, inn = f"{3 * k} sin θ", f"{k} + {coef(k, 'sin θ') if k == 1 else str(k) + ' sin θ'}"
        lo, hi, wlo, whi = "π/6", "5π/6", "0", "π"
        cond = "sin θ = 1/2"
        io, ii = f"({out})²", f"({inn})²"
    elif kind == "circle":
        out, inn = f"{4 * k} sin θ", f"{2 * k}"
        lo, hi, wlo, whi = "π/6", "5π/6", "0", "π"
        cond = "sin θ = 1/2"
        io, ii = f"({out})²", f"{4 * k * k}"
    else:
        out, inn = f"{2 * k} cos θ", f"{k}"
        lo, hi, wlo, whi = "−π/3", "π/3", "−π/2", "π/2"
        cond = "cos θ = 1/2"
        io, ii = f"({out})²", f"{k * k}"
    return say(rng, f"Which expression gives the area of the region inside the curve r = {out} and outside the curve r = {inn}?", I(f"[{io} − {ii}]", lo, hi),
               [(I(f"({out} − {inn})²" if kind != "card" else f"({out} − ({inn}))²", lo, hi), "Square each radius first, then subtract."), (I(f"[{io} − {ii}]", wlo, whi), f"The curves cross where {cond}. Outside those angles the second curve is the larger one."), rng.choice([(f"∫ [{io} − {ii}] dθ from {lo} to {hi}", "The formula for polar area has a factor of 1/2."), (f"2·{I(f'[{io} − {ii}]', lo, hi)}", "These limits already cover the whole region, so nothing is doubled.")]), (I(f"[{ii} − {io}]", lo, hi), "Between these angles the first curve is the outer one, so this is negative.")],
               f"The curves cross where {out} = {inn}, that is, where {cond}: θ = {lo} and θ = {hi}. Between those angles r = {out} is farther from the pole, so the area is half the integral of the difference of the squares.")


def polar_distance(rng, d):
    """r negative and falling means moving away from the pole."""
    a, b = rng.randint(1, 3), rng.randint(4, 7)
    fn = rng.choice(["cos", "sin"])
    names = {"cos": [("π/6", "π/3", 1, -1), ("2π/3", "5π/6", -1, -1), ("7π/6", "4π/3", -1, 1), ("5π/3", "11π/6", 1, 1)],
             "sin": [("π/6", "π/3", 1, 1), ("2π/3", "5π/6", 1, -1), ("7π/6", "4π/3", -1, 1 * -1), ("5π/3", "11π/6", -1, 1)]}[fn]
    lo, hi, _, _ = rng.choice(names)
    val_ = {"π/6": 30, "π/3": 60, "2π/3": 120, "5π/6": 150, "7π/6": 210, "4π/3": 240, "5π/3": 300, "11π/6": 330}
    f = lambda t: a + b * (math.cos if fn == "cos" else math.sin)(math.radians(t))
    r0, r1 = f(val_[lo]), f(val_[hi])
    if r0 * r1 <= 0 or min(abs(r0), abs(r1)) < 0.05:
        raise Degenerate
    neg, down = r0 < 0, r1 < r0
    away = neg == down
    signs, moves = ("r is positive", "r is negative"), ("closer to the pole", "farther from the pole")
    s = signs[::-1] if neg else signs
    mv = moves[::-1] if away else moves
    trend = "decreasing" if down else "increasing"
    opt = lambda x, y: f"{x} and {trend}, so the point moves {y}"
    return say(rng, f"A point moves along the polar curve r = {a} + {b} {fn} θ as θ increases from {lo} to {hi}. Which describes r and the motion of the point?", opt(s[0], mv[0]),
               [(opt(s[0], mv[1]), "The distance from the pole is |r|. Check whether |r| grows or shrinks."), (opt(s[1], mv[0]), f"Work out r at θ = {lo}: check its sign."), (opt(s[1], mv[1]), f"Work out r at θ = {lo}, then see what happens to |r|.")],
               f"At θ = {lo}, r ≈ {n_(round(r0, 2))}; at θ = {hi}, r ≈ {n_(round(r1, 2))}. The distance from the pole is |r|, which goes from {n_(round(abs(r0), 2))} to {n_(round(abs(r1), 2))}, so the point moves {mv[0]}.")


def _named_test(rng, *which):
    """Which argument settles the series? The wrong ones reach a wrong verdict or use a false reason."""
    k, c = rng.randint(2, 9), rng.randint(2, 9)
    q = rng.choice([1, 3, 5, 7])
    cases = [
        (f"n/(n³ + {k})", "It converges, by limit comparison with ∑ 1/n².", ["It converges, because its terms approach 0 as n increases.", "It diverges, by limit comparison with the series ∑ 1/n.", "It diverges, by the nth term test, because n³ grows faster than n."],
         ["Terms that approach 0 are not enough: ∑ 1/n has them too, and it diverges.", "The terms behave like n/n³ = 1/n², not like 1/n.", "The terms approach 0, so that test decides nothing."], "For large n the terms behave like n/n³ = 1/n². The ratio of the terms to 1/n² approaches 1, and ∑ 1/n² converges (p = 2)."),
        (f"{c}n/(n² + {k})", "It diverges, by limit comparison with ∑ 1/n.", ["It converges, by limit comparison with ∑ 1/n².", "It converges, because its terms approach 0.", "It diverges, by the nth term test."],
         ["The terms behave like n/n² = 1/n, not like 1/n².", "Terms that approach 0 are not enough: the harmonic series has them too.", "The terms approach 0, so that test decides nothing."], f"For large n the terms behave like {c}n/n² = {c}/n. The ratio of the terms to 1/n approaches {c}, and ∑ 1/n diverges."),
        (f"n{sup(rng.choice([2, 3, 4]))}/{c}ⁿ", "It converges, by the ratio test.", ["It diverges, by the ratio test.", f"It converges, as a geometric series with ratio 1/{c}.", "It diverges, by the nth term test."],
         [f"The ratio of successive terms approaches 1/{c}, which is less than 1.", "The ratio of successive terms is not constant, so the series is not geometric.", "The terms approach 0, because the exponential grows faster than the power."], f"The ratio of successive terms is a factor that approaches 1, times 1/{c}. The limit 1/{c} is less than 1."),
        (f"n!/{10 * k}ⁿ", "It diverges, by the ratio test.", ["It converges, by the ratio test.", f"It diverges, as a geometric series with ratio n/{10 * k}.", "It converges, by comparison with ∑ 1/n²."],
         ["The ratio of successive terms grows without bound.", "The ratio of successive terms is not constant, so the series is not geometric.", "The terms grow without bound, so they are not less than 1/n²."], f"The ratio of successive terms is (n + 1)/{10 * k}, which grows without bound."),
        (f"{c}n/({c + q}n + {k})", "It diverges, by the nth term test.", [f"It converges, because its terms approach {frac(F(c, c + q))}.", "It diverges, by the ratio test, with a limit of 1.", f"It converges, as a geometric series with ratio {frac(F(c, c + q))}."],
         ["For a series to converge its terms must approach 0.", "The ratio of successive terms approaches 1, so that test decides nothing.", "The ratio of successive terms is not constant, so the series is not geometric."], f"The terms approach {frac(F(c, c + q))}, which is not 0, so the series diverges."),
        (f"(−1)ⁿ/√(n + {k})", "It converges, by the alternating series test.", ["It diverges, by the nth term test.", "It converges, as a p-series with p = 1/2.", "It converges, because its absolute values form a convergent series."],
         ["The terms approach 0.", "A p-series has positive terms, and it diverges when p = 1/2.", "The absolute values behave like 1/√n, and that series diverges."], "The signs alternate, and 1/√(n + " + str(k) + ") decreases to 0. The series converges, though not absolutely."),
        (f"1/(n² + {k}n)", "It converges, by comparison with ∑ 1/n².", ["It diverges, by comparison with ∑ 1/n².", f"It diverges, by comparison with ∑ 1/({k}n).", "It converges, because its terms approach 0."],
         ["∑ 1/n² converges, so it cannot show that another series diverges.", f"The terms are less than 1/({k}n). Being smaller than a divergent series shows nothing.", "Terms that approach 0 are not enough: the harmonic series has them too."], f"Each term is less than 1/n², and ∑ 1/n² converges."),
        (f"(ln n)/({c}n)", "It diverges, by comparison with ∑ " + f"1/({c}n).", ["It converges, because its terms approach 0.", "It converges, by comparison with ∑ 1/n².", "It diverges, by the nth term test."],
         ["Terms that approach 0 are not enough: the harmonic series has them too.", "The terms are greater than 1/n² for large n, so that comparison shows nothing.", "The terms approach 0, so that test decides nothing."], f"For n ≥ 3, ln n > 1, so each term is greater than 1/({c}n), and ∑ 1/({c}n) diverges."),
    ]
    cases += [
        (f"{c}ⁿ/n!", "It converges, by the ratio test.", ["It diverges, by the ratio test.", f"It diverges, as a geometric series with ratio {c}.", f"It converges, as a geometric series with ratio 1/{c}."],
         [f"The ratio of successive terms is {c}/(n + 1), which approaches 0.", "The ratio of successive terms is not constant, so the series is not geometric.", "The ratio of successive terms is not constant, so the series is not geometric."], f"The ratio of successive terms is {c}/(n + 1). It approaches 0, which is less than 1."),
        (f"(−1)ⁿn/({c}n + {k})", "It diverges, by the nth term test.", ["It converges, by the alternating series test.", "It diverges, by the ratio test, with a limit of 1.", f"It converges, because its terms approach 1/{c}."],
         [f"That test needs terms whose absolute values decrease to 0. Here they approach 1/{c}.", "The ratio of successive terms has an absolute value that approaches 1, so that test decides nothing.", "For a series to converge its terms must approach 0."], f"The absolute values of the terms approach 1/{c}, not 0, so the terms do not approach 0 and the series diverges."),
    ]
    s, right, wrong, notes, why = cases[rng.choice(which)]
    return say(rng, f"Which is a valid argument about the series ∑ {s}, summed from n = 1 to ∞?", right, list(zip(wrong, notes)), why)


def series_by_comparison(rng, d):
    """Comparison and limit comparison with a p-series."""
    return _named_test(rng, 0, 1, 6, 7)


def series_by_ratio(rng, d):
    """The ratio test, where powers, exponentials or factorials meet."""
    return _named_test(rng, 2, 3, 8)


def series_by_terms(rng, d):
    """The nth term test and the alternating series test."""
    return _named_test(rng, 4, 5, 9)


def converge_parameters(rng, d):
    """For which values of the constant does the series converge?"""
    kind = rng.choice(["p", "conditional", "compare", "geometric"])
    if kind == "p":
        a, b = rng.randint(2, 4), rng.randint(1, 8)
        t, z = F(b + 1, a), F(b, a)
        T = lambda s, v: f"p {s} {frac(v)}"
        return say(rng, f"For which values of p does the series ∑ 1/n^({a}p − {b}), summed from n = 1 to ∞, converge?", T(">", t),
                   [(T("≥", t), "At that value the series is the harmonic series, which diverges."), (T(">", z), "It is not enough for the terms to approach 0."), (T(">", 1), "The whole exponent, not p, must be greater than 1.") if t != 1 else (T(">", 2), "The whole exponent, not p, must be greater than 1."), (T("<", t), "A larger exponent makes the terms smaller.")],
                   f"A p-series converges only when its exponent is greater than 1: {a}p − {b} > 1, so p > {frac(t)}.")
    if kind == "conditional":
        a = rng.randint(1, 6)
        T = lambda lo, hi, s1="<", s2="≤": f"{lo} {s1} p {s2} {hi}"
        return say(rng, f"For which values of p does the series ∑ (−1)ⁿ/n^(p − {a}), summed from n = 1 to ∞, converge conditionally?", T(a, a + 1),
                   [(f"p > {a}", f"For p > {a + 1} the convergence is absolute."), (f"p > {a + 1}", "Then the series converges absolutely."), (T(a, a + 1, "≤", "≤"), f"At p = {a} the terms are ±1 and do not approach 0."), (T(a, a + 1, "<", "<"), f"At p = {a + 1} the series is the alternating harmonic series, which converges conditionally."), (T(0, 1), f"The exponent is p − {a}, not p.")],
                   f"The alternating series test needs p − {a} > 0. The series of absolute values diverges when p − {a} ≤ 1. Both hold when {a} < p ≤ {a + 1}.")
    if kind == "compare":
        a, c = rng.randint(1, 5), rng.randint(1, 9)
        return say(rng, f"For which positive integers p does the series ∑ n{sup(a) if a > 1 else ''}/(nᵖ + {c}), summed from n = 1 to ∞, converge?", f"p ≥ {a + 2}",
                   [(f"p ≥ {a + 1}", f"At p = {a + 1} the terms behave like 1/n, and the series diverges."), ("p ≥ 2", f"The numerator grows too: the terms behave like 1/n to the power p − {a}."), (f"p ≤ {a + 1}", "A larger p makes the terms smaller."), (f"p ≥ {a + 3}", f"At p = {a + 2} the terms behave like 1/n², and the series converges."), (f"p ≥ {a}", "It is not enough for the terms to be bounded.")],
                   f"For large n the terms behave like 1/n^(p − {a}). By limit comparison with that p-series, the series converges when p − {a} > 1. For integers that means p ≥ {a + 2}.")
    a, b = rng.randint(2, 6), rng.randint(2, 9)
    if a == b:
        raise Degenerate
    lim = F(b, a)
    I = lambda v, s="<": f"{frac(-v)} {s} k {s} {frac(v)}"
    return say(rng, f"For which values of k does the series ∑ ({a}k/{b})ⁿ, summed from n = 0 to ∞, converge?", I(lim),
               [(I(lim, "≤"), "At the two ends the terms are ±1, and they do not approach 0."), (I(F(a, b)), f"Solve |{a}k/{b}| < 1 for k: multiply by {b}/{a}."), (f"0 < k < {frac(lim)}", "The common ratio may be negative."), (I(F(1)), "The common ratio, not k, must be between −1 and 1.")],
               f"The series is geometric with ratio {a}k/{b}. It converges when |{a}k/{b}| < 1, that is, when |k| < {frac(lim)}.")


def series_values(rng, d):
    """Partial sums and what an error bound promises."""
    kind = rng.choice(["partial", "between", "count", "telescope"])
    if kind == "partial":
        a, c, n = rng.randint(2, 7), rng.randint(1, 5), rng.randint(3, 6)
        S = lambda j: F(a * j, j + c)
        ask_ = rng.choice(["term", "rest"])
        if ask_ == "term":
            ans = S(n) - S(n - 1)
            return val(rng, f"The nth partial sum of the series ∑ aₙ, summed from n = 1 to ∞, is Sₙ = {a}n/(n + {c}). What is the value of a{sub(n)}?", ans,
                       [(S(n), f"That is S{sub(n)}, the sum of the first {n} terms."), (a, "That is the sum of the series."), (S(n - 1), f"That is S{sub(n - 1)}, the sum of the first {n - 1} terms."), (S(n + 1) - S(n), f"That is a{sub(n + 1)}, the next term."), (a - S(n), f"That is what remains after the first {n} terms."), (S(n) / n, "The terms are not all equal.")],
                       f"a{sub(n)} = S{sub(n)} − S{sub(n - 1)} = {frac(S(n))} − {frac(S(n - 1))} = {frac(ans)}.", fmt=frac)
        ans = a - S(n)
        return val(rng, f"The nth partial sum of the series ∑ aₙ, summed from n = 1 to ∞, is Sₙ = {a}n/(n + {c}). What is the sum of all the terms after the first {n}?", ans,
                   [(S(n), f"That is the sum of the first {n} terms."), (a, "That is the sum of the whole series."), (S(n) - S(n - 1), f"That is a{sub(n)} alone."), (S(n + 1) - S(n), "That is only the next term."), (a - S(n + 1), "One term too many has been removed."), (a - S(n - 1), "One term too few has been removed.")],
                   f"The sum of the series is the limit of Sₙ, which is {a}. The first {n} terms add to S{sub(n)} = {frac(S(n))}, so the rest add to {frac(ans)}.", fmt=frac)
    if kind == "between":
        n = rng.randint(3, 8)
        s, e, sign = rng.randint(300, 2400), rng.choice([12, 21, 34, 45, 53]), rng.choice([1, -1])
        D = lambda v: f"{v / 1000:.3f}"
        t = s + sign * e                       # the next partial sum
        J = lambda x, y: f"Between {D(min(x, y))} and {D(max(x, y))}"
        return say(rng, f"An alternating series converges to S. The absolute values of its terms decrease to 0. The sum of its first {n} terms is {D(s)}, and the next term is {'' if sign > 0 else '−'}{D(e)}. Which describes S?", J(s, t),
                   [(J(s, s - sign * e), "The next term moves the sum toward S, so its sign tells the direction."), (f"{'Greater' if sign > 0 else 'Less'} than {D(t)}", "The next partial sum goes past S."), (f"Exactly {D(t)}", "That is the next partial sum, not the sum of the series."), (f"{'Less' if sign > 0 else 'Greater'} than {D(s)}", "The next term moves the sum toward S.")],
                   f"The partial sums of such a series fall on alternate sides of S. S lies between S{sub(n)} = {D(s)} and S{sub(n + 1)} = {D(t)}.")
    if kind == "count":
        form, f, inv = rng.choice([("1/n²", lambda n: F(1, n * n), None), ("1/n³", lambda n: F(1, n ** 3), None), ("1/(2n + 1)", lambda n: F(1, 2 * n + 1), None), ("1/n!", lambda n: F(1, math.factorial(n)), None), ("1/(n² + 1)", lambda n: F(1, n * n + 1), None), ("1/(n·2ⁿ)", lambda n: F(1, n * 2 ** n), None)])
        E = rng.choice([50, 100, 200, 500, 1000])
        n = 1
        while f(n + 1) >= F(1, E):
            n += 1
        if n < 2 or n > 40:
            raise Degenerate
        if f(n + 1) == F(1, E) or f(n) == F(1, E):
            raise Degenerate
        return val(rng, f"The sum of the series ∑ (−1)ⁿ⁺¹·{form}, summed from n = 1 to ∞, is approximated by the sum of its first N terms. What is the least N for which the alternating series error bound guarantees an error of less than 1/{E}?", n,
                   [(n + 1, "The bound is the first term left out, so that term itself is not needed in the sum."), (n - 1, "The first term left out is still too large."), (n + 2, "The bound is the first term left out."), (E, "The size of the terms, not their number, sets the bound."), (2 * n, "Compare the first term left out with the error allowed."), (F(n + 1, 2), "Compare the first term left out with the error allowed.") if n % 2 else (F(n, 2), "Compare the first term left out with the error allowed."), (1, "The second term is larger than the error allowed.")],
                   f"The error is less than the first term left out. For N = {n} that term has absolute value {frac(f(n + 1))}, less than 1/{E}. For N = {n - 1} it is {frac(f(n))}, which is not.")
    k, c = rng.randint(1, 3), rng.randint(1, 6)
    # sum c/(n(n+k)) = c/k (1 + 1/2 + ... + 1/k)
    H = sum(F(1, i) for i in range(1, k + 1))
    ans = F(c, k) * H
    shown = f"n(n + {k})"
    q = F(c, k)
    lead = "" if q == 1 else str(q) if q.denominator == 1 else f"({q})"
    return val(rng, f"What is the sum of the series ∑ {c}/({shown}), summed from n = 1 to ∞?", ans,
               [(F(c, k), "More than one term is left when the series collapses.") if k > 1 else (2 * c, "Only the first term is left when the series collapses."), (c * H if k > 1 else F(c, 2), f"The partial fractions have a factor of 1/{k}." if k > 1 else "That is only the first term."), (F(c, k + 1) if k > 1 else F(2 * c, 3), "That is only the first term." if k > 1 else "That is only the sum of the first two terms."), (F(c, k) * (H + F(1, k + 1)), "One term too many has been kept."), *([(F(c, k) * (H - F(1, k)), "One term too few has been kept.")] if k > 1 else [])],
               f"By partial fractions, {c}/({shown}) = {lead}(1/n − 1/(n + {k})). In the partial sums everything cancels except {'the first term' if k == 1 else f'the first {k} terms'} 1/n, so the sum is " + (f"{lead or 1}·{frac(H)} = {frac(ans)}." if H != 1 else f"{frac(ans)}."), fmt=frac)


def taylor_center(rng, d):
    """Taylor polynomials about a point other than 0."""
    kind = rng.choice(["value", "value", "read", "pattern"])
    c = rng.choice([1, 2, 3, 4, 5, -1, -2, -3])
    if kind == "value":
        ds = [nz(rng, -6, 9) for _ in range(4)]
        deg = rng.choice([2, 3])
        if deg == 3:
            ds[3] = 6 * nz(rng, -3, 3)
        ds[2] = 2 * nz(rng, -5, 5)
        h = rng.choice([1, -1, 2])
        terms = [F(ds[i] * h ** i, math.factorial(i)) for i in range(deg + 1)]
        ans = sum(terms)
        raw = sum(ds[i] * h ** i for i in range(deg + 1))
        x = c + h
        atx = sum(F(ds[i] * x ** i, math.factorial(i)) for i in range(deg + 1))
        div = sum(F(ds[i] * h ** i, max(i, 1)) for i in range(deg + 1))
        return val(rng, f"The function f has derivatives of all orders, with the values in the table. What does the Taylor polynomial of degree {deg} for f about x = {n_(c)} give as an approximation of f({n_(x)})?", ans,
                   [(raw, "Divide each derivative by the factorial of its order."), (atx, f"The powers are powers of (x {sg(-c)}), not of x."), (sum(terms[:-1]), f"The term of degree {deg} is missing."), (div, "The third derivative is divided by 3! = 6, not by 3."), (ans - 2 * terms[1], f"The value of x {sg(-c)} is {n_(h)}. Check its sign."), (ans - terms[0], f"The polynomial starts with f({n_(c)})."), (sum(terms[:2]), "That is the tangent line approximation.")],
                   f"With x {sg(-c)} = {n_(h)}, the polynomial is " + " + ".join([n_(ds[0])] + [f"{par(ds[i])}·{par(h)}{sup(i) if i > 1 else ''}" + (f"/{math.factorial(i)}" if i > 1 else "") for i in range(1, deg + 1)]) + f" = {n_(ans)}.",
                   table(f"Derivatives of f at x = {n_(c)}", [f"f({n_(c)})", f"f′({n_(c)})", f"f″({n_(c)})", f"f‴({n_(c)})"], [[n_(v) for v in ds]]))
    if kind == "read":
        a = [nz(rng, -7, 9) for _ in range(4)]
        P = f"{n_(a[0])} {sg(a[1]) if abs(a[1]) > 1 else '+ ' if a[1] > 0 else '− '}{br(c)} {sg(a[2]) if abs(a[2]) > 1 else '+ ' if a[2] > 0 else '− '}{br(c)}² {sg(a[3]) if abs(a[3]) > 1 else '+ ' if a[3] > 0 else '− '}{br(c)}³".replace("+ (", "+ (").replace("− (", "− (")
        want = rng.choice(["third", "product"])
        if want == "third":
            return val(rng, f"The third-degree Taylor polynomial for f about x = {n_(c)} is {P}. What is f‴({n_(c)})?", 6 * a[3],
                       [(a[3], "The coefficient is the third derivative divided by 3!."), (3 * a[3], "Multiply the coefficient by 3! = 6."), (F(a[3], 6), "Multiply by 3!, do not divide."), (2 * a[2], "That is f″ at the center."), (0, "Only the derivatives after the third are missing from the polynomial."), (-6 * a[3], "Check the sign of the coefficient."), (a[0] + a[1] + a[2] + a[3], "That is the value of the polynomial one unit from the center.")],
                       f"The coefficient of {br(c)}³ is f‴({n_(c)})/3!, so f‴({n_(c)}) = 6·{par(a[3])} = {n_(6 * a[3])}.")
        ans = 2 * a[1] + c * 2 * a[2]
        return val(rng, f"The third-degree Taylor polynomial for f about x = {n_(c)} is {P}. If g(x) = x·f(x), what is g″({n_(c)})?", ans,
                   [(a[1] + c * 2 * a[2], "g″ = 2f′ + x·f″: the first derivative of f appears twice."), (2 * a[1] + c * a[2], "f″ at the center is twice the coefficient of the squared term."), (c * 2 * a[2], "The product rule, used twice, also gives a term with f′."), (2 * a[2], "That is f″ at the center."), (2 * a[1] + 2 * a[2], "The second term is multiplied by x."), (a[0] + c * a[1], "That is g′ at the center."), (2 * a[1] - 2 * c * a[2], "Check the sign of the second term.")],
                   f"g′ = f + x·f′ and g″ = 2f′ + x·f″. The polynomial gives f′({n_(c)}) = {n_(a[1])} and f″({n_(c)}) = 2·{par(a[2])} = {n_(2 * a[2])}. So g″({n_(c)}) = {n_(2 * a[1])} + {par(c)}·{par(2 * a[2])} = {n_(ans)}.")
    b, n = rng.randint(2, 5), rng.choice([2, 3])
    s = rng.choice([1, -1])
    A = rng.randint(1, 4)
    top = ("(−1)ⁿ·" if s < 0 else "") + f"{A if A > 1 else ''}{'·' if A > 1 else ''}n!"
    co = F(A * s ** n, b ** n)
    return val(rng, f"For every n ≥ 0, the nth derivative of f at x = {n_(c)} is {top}/{b}ⁿ. What is the coefficient of {br(c)}{sup(n)} in the Taylor series for f about x = {n_(c)}?", co,
               [(co * math.factorial(n), "Divide the derivative by n!."), (co / math.factorial(n), "The n! in the derivative cancels the n! in the coefficient."), (-co, "Check the sign: (−1) is raised to the nth power." if s < 0 else "All the derivatives are positive."), (F(A, b * n), f"{b} is raised to the power n, not multiplied by it."), (co * b, "The exponent is the degree of the term."), (F(A, b), "That is the size of the coefficient of the first-degree term."), (co / b, "The exponent is the degree of the term.")],
               f"The coefficient is the nth derivative divided by n!, which leaves {'(−1)ⁿ' if s < 0 else ''}{'·' if s < 0 and A > 1 else ''}{A if A > 1 or s > 0 else ''}/{b}ⁿ. For n = {n} it is {frac(co)}.".replace("(−1)ⁿ/", "(−1)ⁿ/"), fmt=frac)


def lagrange_bound(rng, d):
    """The Lagrange error bound: the next derivative, the next power, the next factorial."""
    n = rng.choice([2, 3, 3, 4])
    c = rng.choice([0, 1, 2, 3, 4])
    h = F(1, rng.choice([2, 10, 5]))
    f1, f0 = math.factorial(n + 1), math.factorial(n)
    M = f1 * rng.choice([1, 1, 2, 3]) if h != F(1, 2) else rng.choice([f1 // 2, f1, 2 * f1, 3, 6, 12])
    ans = M * h ** (n + 1) / f1
    x = float(c + h)
    order = {3: "third", 4: "fourth", 5: "fifth"}[n + 1]
    pre = {2: "second", 3: "third", 4: "fourth"}[n]
    text_ = (lambda v: plain_decimal(v)) if h != F(1, 2) else frac
    if any(len(text_(v)) > 12 for v in (ans, M * h ** n / f0, M * h ** n / f1)):
        raise Degenerate
    return val(rng, f"Let P be the {pre}-degree Taylor polynomial for f about x = {c}. The {order} derivative of f satisfies |f{'‴' if n == 2 else '⁽' + sup(n + 1) + '⁾'}(x)| ≤ {M} for {c} ≤ x ≤ {c + 1}. What does the Lagrange error bound give for |f({n_(x)}) − P({n_(x)})|?", ans,
               [(M * h ** n / f0, f"The bound uses degree {n + 1}, one more than the degree of the polynomial."), (M * h ** (n + 1), f"Divide by {n + 1}!."), (M * h ** (n + 1) / f0, f"Divide by {n + 1}!, not by {n}!."), (M * h ** n / f1, f"The distance from the center is raised to the power {n + 1}."), (F(M, f1), f"Multiply by the distance from the center, {n_(float(h))}, raised to the power {n + 1}."), (h ** (n + 1) / f1, "Multiply by the bound on the derivative."), (M * h ** (n + 2) / (f1 * (n + 2)), "That uses one degree too many."), (M * h ** (n + 2) / f1, f"The distance from the center is raised to the power {n + 1}, the degree plus one.")],
               f"The bound is M·|{shifted(-c)}|{sup(n + 1)}/{n + 1}! = {M}·({n_(float(h))}){sup(n + 1)}/{f1} = {text_(ans)}.", fmt=text_)


def primes(n):
    out, p = set(), 2
    while n > 1:
        while n % p == 0:
            out.add(p)
            n //= p
        p += 1
    return out


def plain_decimal(v):
    """A fraction as a decimal without exponents, or rounded to 3 significant figures."""
    v = F(v)
    x = float(v)
    if primes(v.denominator) <= {2, 5}:
        s = f"{x:.10f}".rstrip("0").rstrip(".")
    else:
        places = 2 - math.floor(math.log10(abs(x)))
        s = f"{x:.{max(places, 0)}f}"
    return s


def interval_endpoints(rng, d):
    """The four choices differ only at the ends: each end needs its own test."""
    c, b = nz(rng, -5, 6), rng.randint(2, 6)
    form, l, r, why = rng.choice([
        ("{u}ⁿ/(n·{b}ⁿ)", True, False, "At the right end the series is ∑ 1/n, which diverges. At the left end it is ∑ (−1)ⁿ/n, which converges."),
        ("(−1)ⁿ{u}ⁿ/(n·{b}ⁿ)", False, True, "At the right end the series is ∑ (−1)ⁿ/n, which converges. At the left end it is ∑ 1/n, which diverges."),
        ("{u}ⁿ/(n²·{b}ⁿ)", True, True, "At both ends the absolute values are 1/n², and that series converges."),
        ("(−1)ⁿ{u}ⁿ/(√n·{b}ⁿ)", False, True, "At the right end the series is ∑ (−1)ⁿ/√n, which converges. At the left end it is ∑ 1/√n, which diverges."),
        ("{u}ⁿ/(√n·{b}ⁿ)", True, False, "At the right end the series is ∑ 1/√n, which diverges. At the left end it is ∑ (−1)ⁿ/√n, which converges."),
        ("n·{u}ⁿ/{b}ⁿ", False, False, "At both ends the terms have absolute value n, which does not approach 0."),
        ("{u}ⁿ/{b}ⁿ", False, False, "At both ends the terms are ±1, which do not approach 0."),
    ])
    lo, hi = c - b, c + b
    J = lambda p, q: f"{n_(lo)} {'≤' if p else '<'} x {'≤' if q else '<'} {n_(hi)}"
    s = form.replace("{u}", br(c)).replace("{b}", str(b))
    wrong = [(J(p, q), "Substitute each end in the series and test it: " + ("the left end" if p != l else "the right end") + " is wrong here" + (", and so is the right end." if p != l and q != r else ".")) for p in (True, False) for q in (True, False) if (p, q) != (l, r)]
    return say(rng, f"What is the interval of convergence of the power series ∑ {s}, summed from n = 1 to ∞?", J(l, r), wrong,
               f"The ratio test gives |x {sg(-c)}| < {b}, so the interval runs from {n_(lo)} to {n_(hi)}. {why}")


def series_manipulation(rng, d):
    """New series from known ones: derivatives at 0, limits and sums."""
    kind = rng.choice(["deriv", "limit", "sum", "integral"])
    if kind == "deriv":
        fn, k, p = rng.choice(["sin", "cos", "exp"]), rng.randint(2, 3), rng.choice([1, 2])
        j = {"sin": rng.choice([1, 3]), "cos": rng.choice([2, 4]), "exp": rng.choice([2, 3])}[fn]
        co = F(k ** j, math.factorial(j)) * {"sin": {1: 1, 3: -1}, "cos": {2: -1, 4: 1}, "exp": {2: 1, 3: 1}}[fn][j]
        n = p + j
        ans = co * math.factorial(n)
        body = {"sin": f"sin({k}x)", "cos": f"cos({k}x)", "exp": f"e^({k}x)"}[fn]
        X = "x" if p == 1 else "x²"
        if abs(ans) > 5000:
            raise Degenerate
        return val(rng, f"Let f(x) = {X}·{body}. What is the value of the {['', '', 'second', 'third', 'fourth', 'fifth', 'sixth'][n]} derivative of f at x = 0?", ans,
                   [(co, f"That is the coefficient of x{sup(n)}. Multiply it by {n}!."), (-ans, "Check the sign of the term."), (co * math.factorial(j), f"Multiply by {n}!, because the factor {X} raises the degree of the term to {n}."), (0, f"The series for f has a term in x{sup(n)}."), (F(ans, k ** (j - 1)) if j > 1 else F(ans, k), f"Every factor of x inside brings a factor of {k}."), (co * math.factorial(n) * k, f"The power of {k} is the power of x in the inner series."), (math.factorial(n), "The coefficient is missing.")],
                   f"The term in x{sup(j) if j > 1 else ''} of the series for {body} has the coefficient {frac(co)}. Multiplying by {X} makes it the term in x{sup(n)}. The {n}th derivative at 0 is {n}! times that coefficient: {n_(ans)}.".replace("2th", "second").replace("3th", "third"))
    if kind == "limit":
        k, b = rng.randint(2, 6), rng.randint(1, 4)
        which = rng.choice(["sin", "cos", "atan"])
        top, ans, term = {"sin": (f"sin({k}x) − {k}x", F(-k ** 3, 6 * b), f"−{k ** 3}x³/6"), "cos": (f"cos({k}x) − 1 + {frac(F(k * k, 2)) if k % 2 == 0 else '(' + frac(F(k * k, 2)) + ')'}x²", F(k ** 4, 24 * b), f"{k ** 4}x⁴/24"), "atan": (f"{k}x − arctan({k}x)", F(k ** 3, 3 * b), f"{k ** 3}x³/3")}[which]
        pw = "x⁴" if which == "cos" else "x³"
        unit = F(1, {"sin": 6, "cos": 24, "atan": 3}[which] * b) * (-1 if which == "sin" else 1)
        den = pw if b == 1 else f"({b}{pw})"
        return val(rng, f"What is the limit of ({top})/{den} as x approaches 0?", ans,
                   [(-ans, "Check the sign of the first term that does not cancel."), (unit * k, f"{k}x is raised to a power, so the {k} is too."), (unit, f"{k}x is raised to a power, so the {k} is too."), (0, "The terms of lowest degree cancel, but the next one has the same degree as the denominator."), (ans * {"sin": 2, "cos": 4, "atan": F(1, 2)}[which], "Check the factorial in the series." if which != "atan" else "The series for arctan x has 3, not 3!, under x³."), (ans * b if b > 1 else ans * k, "Keep the coefficient of the denominator." if b > 1 else f"The {k} is raised to the wrong power.")],
                   f"In the Maclaurin series the terms of lower degree cancel. The first one left is {term}, and dividing by {pw if b == 1 else str(b) + pw} gives {frac(ans)}. Later terms approach 0.", fmt=frac)
    if kind == "sum":
        t = rng.choice(["exp", "cos", "sin", "geo"])
        if t == "exp":
            k = rng.randint(2, 6)
            E = lambda s, v: (v, s)
            return val(rng, f"What is the sum of the series 1 − {k} + {k}²/2! − {k}³/3! + …?", E(f"1/e{sup(k)}", math.exp(-k)),
                       [(E(f"e{sup(k)}", math.exp(k)), "The signs alternate, so the exponent is negative."), (E(f"cos {k}", math.cos(k)), "The cosine series has only even powers."), (E(f"1/{k + 1}", 1 / (k + 1)), "That is the value of a geometric formula; the factorials make this a different series."), (E(f"1 − e{sup(k)}", 1 - math.exp(k)), "Compare the terms with the series for eˣ."), (E(f"−e{sup(k)}", -math.exp(k)), "The sign belongs in the exponent."), (E(f"sin {k}", math.sin(k)), "The sine series has only odd powers.")],
                       f"The series for eˣ is 1 + x + x²/2! + x³/3! + …. With x = −{k} it gives this sum, e{sup(-k)} = 1/e{sup(k)}.")
        if t in ("cos", "sin"):
            den, cv, sv = rng.choice([(3, (0.5, "1/2"), surd(F(1, 2), 3)), (6, surd(F(1, 2), 3), (0.5, "1/2")), (4, surd(F(1, 2), 2), None), (2, (0.0, "0"), (1.0, "1"))])
            if den == 4 and t == "sin":
                t = "cos"
            u = f"(π/{den})"
            right, other = (cv, sv) if t == "cos" else (sv, cv)
            stem = f"1 − {u}²/2! + {u}⁴/4! − {u}⁶/6! + …" if t == "cos" else f"{u} − {u}³/3! + {u}⁵/5! − {u}⁷/7! + …"
            ex = (math.exp(-math.pi / den), f"e^(−π/{den})")
            return val(rng, f"What is the sum of the series {stem}?", right,
                       [(other, f"That is the value of the {'sine' if t == 'cos' else 'cosine'}. Look at which powers appear.") if other else ((-right[0], "−" + right[1]), "The first term is 1, and the terms shrink quickly."), (ex, "The series for eˣ has every power of x."), ((-1.0, "−1"), "Compare the terms with the series for " + ("cos x." if t == "cos" else "sin x.")), ((math.pi / den, f"π/{den}"), "That is the number put in for x."), ((1.0, "1"), "The terms after the first do not cancel out."), (surd(1, 3), f"That is tan(π/3). The powers and signs here are those of the {'cosine' if t == 'cos' else 'sine'} series."), ((0.0, "0"), "The terms after the first do not cancel it.")],
                       f"This is the Maclaurin series for {'cos' if t == 'cos' else 'sin'} x at x = π/{den}, so the sum is {right[1]}.")
        r = F(1, rng.randint(2, 6))
        q = r.denominator
        return val(rng, f"Differentiating the series for 1/(1 − x) gives 1/(1 − x)² = 1 + 2x + 3x² + 4x³ + …. What is the sum of the series 1/{q} + 2/{q}² + 3/{q}³ + 4/{q}⁴ + …?", r / (1 - r) ** 2,
                   [(1 / (1 - r) ** 2, f"The series given is the known one multiplied by 1/{q}."), (r / (1 - r), "That is the sum of the powers alone, without the factors 1, 2, 3."), (1 / (1 - r), "That is the sum of a geometric series that starts with 1."), (r * r / (1 - r) ** 2, f"Multiply by 1/{q} once."), (F(1, (q - 1) ** 2), f"Put x = 1/{q} in x/(1 − x)²."), (r / (1 - r ** 2), "Square 1 − x, not x.")],
                   f"Put x = 1/{q} in x·(1 + 2x + 3x² + …) = x/(1 − x)². The sum is (1/{q})/({frac(1 - r)})² = {frac(r / (1 - r) ** 2)}.", fmt=frac)
    fn, terms, wrongs = rng.choice([
        ("e^(−t²)", "x − x³/3 + x⁵/10", [("1 − x² + x⁴/2", "That is the series for the integrand. Integrate it term by term."), ("x − x²/2 + x³/6", "Replace t by −t² in the series for eᵗ before you integrate."), ("x + x³/3 + x⁵/10", "The exponent −t² is negative, so the terms alternate in sign."), ("x − x³/3 + x⁵/5", "The term t⁴ has the coefficient 1/2!.")]),
        ("cos(t²)", "x − x⁵/10 + x⁹/216", [("1 − x⁴/2 + x⁸/24", "That is the series for the integrand. Integrate it term by term."), ("x − x³/6 + x⁵/120", "That is the series for sin x."), ("x − x⁵/2 + x⁹/24", "Integrating divides each term by its new exponent."), ("x + x⁵/10 + x⁹/216", "The terms of the cosine series alternate in sign.")]),
        ("sin(t²)", "x³/3 − x⁷/42 + x¹¹/1320", [("x² − x⁶/6 + x¹⁰/120", "That is the series for the integrand. Integrate it term by term."), ("x²/2 − x⁴/24 + x⁶/720", "Replace t by t² in the series for sin t before you integrate."), ("x³/3 + x⁷/42 + x¹¹/1320", "The terms of the sine series alternate in sign."), ("x³/3 − x⁷/6 + x¹¹/120", "Integrating divides each term by its new exponent.")]),
        ("1/(1 + t³)", "x − x⁴/4 + x⁷/7", [("1 − x³ + x⁶", "That is the series for the integrand. Integrate it term by term."), ("x + x⁴/4 + x⁷/7", "The common ratio is −t³, so the signs alternate."), ("x − x⁴ + x⁷", "Integrating divides each term by its new exponent."), ("x − x²/2 + x³/3", "Replace t by t³ before you integrate.")]),
        ("ln(1 + t²)", "x³/3 − x⁵/10 + x⁷/21", [("x² − x⁴/2 + x⁶/3", "That is the series for the integrand. Integrate it term by term."), ("x²/2 − x³/6 + x⁴/12", "Replace t by t² before you integrate."), ("x³/3 + x⁵/10 + x⁷/21", "The terms of the series for ln(1 + u) alternate in sign."), ("x³/3 − x⁵/5 + x⁷/7", "The terms of the series for ln(1 + u) are divided by 1, 2, 3.")]),
    ])
    c = rng.randint(1, 9)
    return say(rng, f"Let g(x) = {c} + the integral from 0 to x of {fn} dt. What are the first four nonzero terms of the Maclaurin series for g?", f"{c} + {terms}", [(f"{c} + {w}", note) for w, note in wrongs],
               f"Write the Maclaurin series for {fn}, integrate it term by term from 0 to x, and add g(0) = {c}.")


# =========================================================================== Precalculus, Unit 1

def rate_of_rates(rng, d):
    """What a table says about a function and about its rates of change."""
    up, more = rng.random() < 0.5, rng.random() < 0.5
    steps = sorted(rng.sample(range(1, 14), 4))
    if not up:
        steps = [-s for s in steps]            # -1, -3, -7: falling, with rates that decrease
    if (steps[1] > steps[0]) != more:
        steps.reverse()
    w, x0, y0 = rng.choice([1, 2, 3, 5]), rng.randint(-4, 3), rng.randint(20, 45)
    ys = [y0]
    for s in steps:
        ys.append(ys[-1] + s)
    rise = "increasing" if up else "decreasing"
    fall = "decreasing" if up else "increasing"
    t, u = ("increasing", "decreasing") if more else ("decreasing", "increasing")
    opt = lambda a, b: f"f is {a}, and its average rates of change are {b}"
    return say(rng, "The table gives values of a function f at equally spaced inputs. Average rates of change are taken over successive intervals in the table. Which statement do the values support?", opt(rise, t),
               [(opt(rise, u), f"The first change is {n_(steps[0])} and the last one is {n_(steps[-1])}. That is a {'greater' if more else 'smaller'} number, so the rates are {t}."),
                (opt(fall, t), f"The outputs go from {n_(ys[0])} to {n_(ys[-1])}, so f is {rise}."), (opt(fall, u), f"The outputs {'rise' if up else 'fall'} from {n_(ys[0])} to {n_(ys[-1])}, and the changes go from {n_(steps[0])} to {n_(steps[-1])}.")],
               f"The outputs {'rise' if up else 'fall'}. The changes are " + ", ".join(n_(s) for s in steps) + f" over equal steps, and these numbers {'rise' if more else 'fall'}, so the average rates of change are {t}.",
               table("Values of f", ["x", "f(x)"], [[n_(x0 + w * i), n_(y)] for i, y in enumerate(ys)]))


AROC = [
    ("the temperature, in degrees Celsius, of a kiln {t} hours after it is turned off", "T", "temperature", "degrees", "hour", -1, (700, 900), "t (hours)"),
    ("the number of liters of water in a trough {t} minutes after a valve is opened", "W", "amount of water", "liters", "minute", -1, (300, 500), "t (min)"),
    ("the height, in centimeters, of a climbing bean {t} weeks after planting", "H", "height", "centimeters", "week", 1, (2, 12), "t (weeks)"),
    ("the number of people who have signed a petition {t} days after it opens", "N", "number of signers", "people", "day", 1, (20, 60), "t (days)"),
]


def aroc_context(rng, d):
    """An average rate, with its unit, that is not a rate at every moment."""
    what, L, noun, unit, one, sgn, (lo, hi), head = rng.choice(AROC)
    ts = [0]
    for _ in range(4):
        ts.append(ts[-1] + rng.randint(1, 4))
    ys = [rng.randint(lo, hi)]
    for i in range(4):
        ys.append(ys[-1] + sgn * rng.randint(3, 60 if hi > 100 else 14))
    i, j = rng.choice([(0, 2), (1, 3), (1, 4), (2, 4)])
    w, ch = ts[j] - ts[i], ys[j] - ys[i]
    r = F(ch, w)
    if r.denominator not in (1, 2) or abs(r) == 1:
        raise Degenerate
    each = [F(ys[k + 1] - ys[k], ts[k + 1] - ts[k]) for k in range(i, j)]
    if any(e == r for e in each) or F(ys[j], ts[j]) == abs(r):
        raise Degenerate
    verb, opp = ("rose", "fell") if sgn > 0 else ("fell", "rose")
    A = n_(abs(r))
    span = f"from t = {ts[i]} to t = {ts[j]}"
    return say(rng, f"{L}(t) is " + what.replace("{t}", "t") + f". Selected values are given in the table. Which is the correct interpretation of the average rate of change of {L} {span}?",
               f"The {noun} {verb} by an average of {A} {unit} per {one} {span}.",
               [(f"The {noun} {verb} by {A} {unit} during every {one} {span}.", "An average rate does not say that each part of the interval had that rate. The table shows that it did not."),
                (f"The {noun} {verb} by an average of {n_(abs(ch))} {unit} per {one} {span}.", f"That is the total change. Divide by {w}, the length of the interval."),
                (f"The average {noun} {span} was {A} {unit}.", "An average rate of change is not an average of the values."),
                (f"The {noun} {opp} by an average of {A} {unit} per {one} {span}.", "Check the order of subtraction.")],
               f"({n_(ys[j])} − {n_(ys[i])})/({ts[j]} − {ts[i]}) = {n_(ch)}/{w} = {n_(r)} {unit} per {one}, an average over the interval.",
               table(f"Selected values of {L}", [head, f"{L}(t)"], [[str(t), n_(y)] for t, y in zip(ts, ys)]))


def polynomial_zeros(rng, d):
    """The least degree that symmetry, conjugates and tangency allow."""
    par_ = rng.choice(["even", "odd", "none", "none"])
    real = sorted(rng.sample(range(1, 8), rng.choice([1, 2])))
    if par_ == "none":
        real = [r * rng.choice([1, -1]) for r in real]
    touch = rng.choice(real) if rng.random() < 0.6 else None
    im = rng.randint(1, 5)
    re_ = rng.randint(1, 5) if rng.random() < 0.5 else 0
    comp = rng.random() < 0.7
    # least multiset of zeros closed under the symmetries
    mult = {}
    for r in real:
        for z in ({r, -r} if par_ != "none" else {r}):
            mult[(z, 0)] = 2 if r == touch else 1
    if par_ == "odd":
        mult[(0, 0)] = 1
    if comp:
        for a, b in {(re_, im), (re_, -im)} | ({(-re_, im), (-re_, -im)} if par_ != "none" else set()):
            mult[(a, b)] = 1
    deg = sum(mult.values())
    named = len(real) + comp
    if deg - named < 2:
        raise Degenerate
    fs = {"even": "p is an even function", "odd": "p is an odd function", "none": None}[par_]
    zero = f"{re_ if re_ else ''}{' + ' if re_ else ''}{'' if im == 1 else im}i"
    facts = [f"It has {'zeros' if len(real) > 1 else 'a zero'} at x = " + " and x = ".join(n_(r) for r in real) + "."]
    if touch is not None:
        facts.append(f"Its graph touches the x-axis at x = {n_(touch)} without crossing it.")
    if comp:
        facts.append(f"The number {zero} is a zero of p.")
    if fs:
        facts.append(f"The function p is {par_}.")
    no_conj = deg - (2 if par_ != "none" and re_ else 1) if comp else deg - 1
    no_touch = deg - (2 if par_ != "none" else 1) if touch is not None else deg + 1
    no_sym = len(real) + (1 if touch is not None else 0) + (2 if comp else 0)
    wrong = [(no_conj, "Nonreal zeros of a polynomial with real coefficients come in conjugate pairs." if comp else "One of the zeros has been missed."), (no_touch, "Where the graph touches the axis without crossing it, the zero has even multiplicity." if touch is not None else "Count each zero once."),
             (no_sym, f"Symmetry gives more zeros: if r is a zero of an {par_} function, so is −r." if par_ != "none" else "Count each conjugate pair as two zeros."), (named, "That counts only the zeros that are named."), (deg + 1, "An odd function has a zero at 0, but not here." if par_ == "even" else "Every zero in the list has already been counted."), (deg + 2, "No further zeros are forced by the facts given."), (deg - 1, "An odd function that is defined at 0 has a zero there." if par_ == "odd" else "One zero has been missed."), (2 * deg, "Count the zeros with their multiplicities once.")]
    lst = []
    if par_ != "none":
        lst.append(f"since p is {par_}, the opposite of each zero is also a zero" + (", and 0 is a zero" if par_ == "odd" else ""))
    if comp:
        lst.append("the conjugate of a nonreal zero is also a zero")
    if touch is not None:
        lst.append(f"a zero where the graph only touches the axis has multiplicity at least 2")
    s = "; ".join(lst)
    return val(rng, "Let p be a nonconstant polynomial function with real coefficients. " + " ".join(facts) + " What is the least possible degree of p?", deg, wrong,
               s[0].upper() + s[1:] + f". Counting every zero with its multiplicity gives at least {deg}.")


def polynomial_unknown(rng, d):
    """A coefficient found from a factor, an expansion or constant differences."""
    kind = rng.choice(["factor", "binomial", "difference"])
    if kind == "factor":
        c, k, a = nz(rng, -3, 4), nz(rng, -6, 7), nz(rng, -6, 6)
        R = rng.choice([0, 0, nz(rng, -9, 12)])
        # x³ + kx² + ax + b with p(c) = R
        b = R - (c ** 3 + k * c * c + a * c)
        if b == 0 or abs(b) > 90:
            raise Degenerate
        given = f"({xm(c)}) is a factor of" if R == 0 else f"When p(x) is divided by ({xm(c)}), the remainder is {n_(R)}, where"
        P = f"p(x) = x³ + kx² {'+' if a > 0 else '−'} {coef(abs(a), 'x')} {sg(b)}"
        q = f"If {given} {P}, what is the value of k?" if R == 0 else f"{given} {P}. What is the value of k?"
        s = lambda x, r=R: F(r - x ** 3 - a * x - b, x * x)
        return val(rng, q, k, [(s(-c), f"The factor ({xm(c)}) is 0 at x = {n_(c)}."), (F(-c ** 3 - a * c - b - R, c * c) if R else F(c ** 3 + a * c + b, c * c), "Every other term changes sign when it moves to the other side of the equation."), (F(R - c ** 3 - a * c - b, c), f"k is multiplied by the square of {n_(c)}."), (s(c) * c * c, f"Divide by {c * c} at the end."), (F(R - c * c - a * c - b, c * c), "Cube the first term, do not square it."), (s(c, 0) if R else F(R - c ** 3 - a * c + b, c * c), "Set p equal to the remainder, not to 0." if R else "The constant term changes sign when it moves to the other side of the equation."), (F(R - c ** 3 + a * c - b, c * c), "The term in x changes sign when it moves to the other side of the equation.")],
                   f"p({n_(c)}) must equal {n_(R)}: {n_(c ** 3)} + {c * c if c * c > 1 else ''}k {sg(a * c)} {sg(b)} = {n_(R)}, so k = {n_(k)}.")
    if kind == "binomial":
        n = rng.choice([4, 5, 6])
        j = rng.randint(1, n - 2)              # power of x
        k, a = rng.randint(2, 6), rng.choice([1, 1, 2, 3])
        C = math.comb(n, j)
        co = C * a ** j * k ** (n - j)
        if co > 6000:
            raise Degenerate
        root_ = F(co, C * a ** j)
        pw = n - j
        return val(rng, f"In the expansion of ({coef(a, 'x')} + k){sup(n)}, where k > 0, the coefficient of x{sup(j) if j > 1 else ''} is {co}. What is the value of k?", k,
                   [(root_ if pw > 1 else F(co, C), f"That is k{sup(pw)}. Take the root." if pw > 1 else "The coefficient of x inside the parentheses is raised to a power too."), (F(co, C * a ** j * pw), f"k is raised to the power {pw}, not multiplied by it."), (F(co, n * a ** j), f"The binomial coefficient for this term is {C}."), (pw, "That is the exponent of k in this term, not the value of k."), (j, "That is the exponent of x in this term.")] + ([(k * a, f"That is k times {a}. The factor {a} belongs to x.")] if a > 1 else []) + [(F(k * n, j), "The powers of x and k add to " + str(n) + "."), (co, "Divide by the binomial coefficient first.")],
                   f"The term is {C}·{'x' if a == 1 else f'({a}x)'}{sup(j) if j > 1 else ''}·k{sup(pw)}, so {C * a ** j}k{sup(pw) if pw > 1 else ''} = {co}. Then k{sup(pw) if pw > 1 else ''} = {n_(root_)}" + (f" and k = {k}." if pw > 1 else "."))
    n, h = rng.choice([2, 3]), rng.choice([1, 2])
    a = nz(rng, -5, 5)
    cs = [a] + [rng.randint(-4, 5) for _ in range(n)]
    P = lambda x: sum(c * x ** (n - i) for i, c in enumerate(cs))
    x0 = rng.randint(-2, 1)
    xs = [x0 + h * i for i in range(n + 3)]
    ys = [P(x) for x in xs]
    if max(abs(y) for y in ys) > 999:
        raise Degenerate
    D = a * math.factorial(n) * h ** n
    first = ys[1] - ys[0]
    return val(rng, f"The table gives values of a polynomial function p of degree {n}. What is the leading coefficient of p?", a,
               [(D, f"That is the constant value of the {'second' if n == 2 else 'third'} differences."), (F(D, n), f"Divide by {n}! and by the {'square' if n == 2 else 'cube'} of the step in x."), *([(F(D, math.factorial(n)), f"The inputs are {h} apart: divide by the {'square' if n == 2 else 'cube'} of the step too."), (F(D, h ** n), f"Divide by {n}! as well.")] if h > 1 else []), (F(first, h), "That is the first average rate of change."), (F(ys[2] - ys[1], h), "That is the second average rate of change."), (P(0), "That is p(0), the constant term.") if 0 in xs else (ys[0], f"That is p({n_(xs[0])}), the first output in the table."), (F(ys[2] - 2 * ys[1] + ys[0], 1), "That is the first of the second differences." if n == 3 else "That is the value of the second differences.")],
               f"The {'second' if n == 2 else 'third'} differences are constant and equal to {n_(D)}. For a leading coefficient a and a step of {h} they equal a·{n}!·{h}{sup(n)} = {math.factorial(n) * h ** n}a, so a = {n_(a)}.",
               table("Values of p", ["x", "p(x)"], [[n_(x), n_(y)] for x, y in zip(xs, ys)]))


def transform_feature(rng, d):
    """Follow a point, a domain or a range through a combined transformation."""
    a, b, h, k = rng.choice([-3, -2, 2, 3]), rng.choice([2, 3]), nz(rng, -4, 4), nz(rng, -6, 7)
    c = b * h                                   # g(x) = a f(bx + c) + k
    inside = f"{b}x {sg(c)}"
    g = f"g(x) = {coef(a, '')if abs(a) == 1 else n_(a)}f({inside}) {sg(k)}"
    kind = rng.choice(["point", "range", "domain"])
    if kind == "point":
        x1, q = nz(rng, -4, 5), nz(rng, -5, 6)
        p = b * x1 + c
        X, Y = x1, a * q + k
        P = lambda x, y: f"({n_(x)}, {n_(y)})"
        if p in (x1, 0):
            raise Degenerate
        return say(rng, f"The point ({n_(p)}, {n_(q)}) is on the graph of f. If {g}, which point must be on the graph of g?", P(X, Y),
                   [(P(b * p + c, Y), f"Solve {inside} = {n_(p)} for x. Do not put {n_(p)} in for x."), (P(F(p, b) - c, Y), f"Subtract {n_(c)} first, then divide by {b}." if c > 0 else f"Add {n_(-c)} first, then divide by {b}."), (P(X, a * (q + k)), "Multiply first, then add the constant outside."), (P(F(p + c, b), Y), "Check the sign when you solve for x.")],
                   f"g uses f({n_(p)}) = {n_(q)} when {inside} = {n_(p)}, that is, when x = {n_(X)}. Then g({n_(X)}) = {n_(a)}·{par(q)} {sg(k)} = {n_(Y)}.")
    if kind == "range":
        lo = rng.randint(-6, 3)
        hi = lo + rng.randint(3, 9)
        J = lambda u, v: f"{n_(u)} ≤ y ≤ {n_(v)}"
        A, B = sorted((a * lo + k, a * hi + k))
        w = [(sorted((a * (lo + k), a * (hi + k))), "Multiply first, then add the constant outside."), ((lo + k, hi + k), f"The factor {n_(a)} stretches the range."), (sorted((-a * lo + k, -a * hi + k)), "The sign of the factor decides which end becomes the greater one."), (sorted((a * lo, a * hi)), "The constant outside shifts the range."), (sorted((a * lo - k, a * hi - k)), "Check the sign of the constant outside.")]
        return say(rng, f"The range of f is {n_(lo)} ≤ y ≤ {n_(hi)}. If {g}, what is the range of g?", J(A, B), [(J(*u), n) for u, n in w],
                   f"The change inside f affects only the inputs. The outputs are multiplied by {n_(a)} and then {'increased' if k > 0 else 'decreased'} by {abs(k)}: the ends become {n_(a * lo + k)} and {n_(a * hi + k)}." + (" The negative factor reverses their order." if a < 0 else ""))
    L = rng.randint(-3, 1)
    R = L + rng.randint(2, 5)
    lo, hi = b * L + c, b * R + c
    J = lambda u, v: f"{n_(u)} ≤ x ≤ {n_(v)}"
    return say(rng, f"The domain of f is {n_(lo)} ≤ x ≤ {n_(hi)}. If {g}, what is the domain of g?", J(L, R),
               [(J(b * lo + c, b * hi + c), f"Solve {n_(lo)} ≤ {inside} ≤ {n_(hi)} for x."), (J(F(lo, b) - c, F(hi, b) - c), f"Undo the constant before you divide by {b}."), (J(F(lo + c, b), F(hi + c, b)), "Check the sign when you solve for x."), (J(F(lo, b), F(hi, b)), f"The {n_(c)} inside also shifts the domain."), (J(lo - c, hi - c), f"Divide by {b} as well.")],
               f"{inside} must lie in the domain of f: {n_(lo)} ≤ {inside} ≤ {n_(hi)}. {'Subtracting' if c > 0 else 'Adding'} {abs(c)} and dividing by {b} gives {J(L, R)}.")


# (scenario, right "type, because reason", three wrong ones with notes)
def model_choice(rng, d):
    """Which kind of function, and why."""
    p, n, r, c = rng.choice([3, 4, 6, 8, 12]), rng.choice([20, 25, 40, 50]), rng.choice([3, 5, 7]), rng.choice([60, 90, 120, 180])
    s = rng.choice([2, 3, 4])
    cases = [
        (f"A club pays ${c} to rent a hall, plus ${p} for each guest, and splits the whole cost equally among the n guests. The model gives the cost for each guest as a function of n.",
         "Rational, because a linear total is divided by the number of guests", [("Linear, because each guest adds the same amount to the total cost", "The total cost is linear. The cost for each guest is that total divided by n."), ("Exponential, because the cost for each guest falls by the same percent each time", "The percent change is not constant: the share of the rent falls quickly at first and slowly later."), ("Quadratic, because the total cost is multiplied by the number of guests", "The total is divided by n, not multiplied.")],
         f"The cost for each guest is ({p}n + {c})/n, a quotient of two polynomials."),
        (f"A shop sells {10 * n} mugs a week at ${2 * p}. For each dollar added to the price it sells {n} fewer. The model gives weekly revenue as a function of the price.",
         "Quadratic, because revenue is the product of two linear functions of price", [("Linear, because sales fall by the same number for each dollar added", "That describes the number sold. Revenue also has the price as a factor."), ("Exponential, because sales fall by the same percent for each dollar added", "Sales fall by the same number, not by the same percent."), ("Rational, because revenue is divided by the number of mugs sold", "Revenue is price times number sold.")],
         "The number sold is a linear function of price, and revenue is price times that number: a product of two linear factors."),
        (f"The value of a machine is ${1000 * p} when new. At the end of each year it is worth {100 - r}% of what it was worth a year before. The model gives the value as a function of the years since purchase.",
         "Exponential, because equal steps in time multiply the value by the same factor", [("Linear, because the value falls by the same number of dollars each year", f"{r}% of a smaller value is a smaller number of dollars."), ("Quadratic, because the yearly drops in value change by the same amount each year", "The drops shrink by a constant factor, not by a constant amount."), ("Rational, because the value gets close to zero but never reaches it", "Many functions do that. What fixes the model is the constant ratio.")],
         f"Each year the value is multiplied by {n_(1 - r / 100)}. Constant ratios over equal steps mean an exponential function."),
        (f"Balls of the same clay are made in different sizes. A ball {s} centimeters across is weighed, then a larger one, and so on. The model gives the mass as a function of the diameter.",
         "Cubic, because the mass is proportional to the volume of the ball", [("Linear, because every added centimeter of diameter adds the same mass", "The outer layers of a larger ball hold more clay."), ("Quadratic, because the mass is proportional to the surface of the ball", "The ball is solid: the mass depends on its volume."), ("Exponential, because every added centimeter multiplies the mass by the same factor", "Going from 1 to 2 cm multiplies the volume by 8, and going from 2 to 4 cm does the same.")],
         "The volume of a ball is a constant times the cube of its diameter, and the density is the same for all of them."),
        (f"A phone plan costs ${2 * n} a month for up to {p} gigabytes of data. Every gigabyte beyond that costs ${r} more. The model gives the monthly cost as a function of the data used.",
         "Piecewise linear, because the rate of change has one value before the limit and another after it", [("Linear, because each extra gigabyte always adds the same amount to the cost", f"Below {p} gigabytes an extra gigabyte adds nothing."), ("Exponential, because the cost stays level for a time and then begins to climb", f"Beyond {p} gigabytes the cost rises by a constant ${r} for each one."), ("Quadratic, because the cost rises more and more quickly as data is used", f"Beyond {p} gigabytes the rate does not change: ${r} for each one.")],
         f"The cost is constant up to {p} gigabytes and rises by ${r} for each gigabyte after that."),
        (f"A lamp shines on a wall. At {s} meters it gives {36 * p} units of brightness on the wall, at twice the distance a fourth as much, and at three times the distance a ninth as much. The model gives brightness as a function of distance.",
         "Rational, because brightness times the square of the distance is constant", [("Exponential, because brightness falls by the same factor for every meter added", "Doubling the distance, not adding a fixed amount, divides the brightness by 4."), ("Linear, because brightness falls by the same amount for every meter added", "The drop from the first distance to the second is far larger than the next one."), ("Quadratic, because brightness is proportional to the square of the distance", "Brightness falls as the distance grows. It is proportional to the reciprocal of the square.")],
         "At 2 and 3 times the distance the brightness is divided by 4 and 9, so it is k/x², a constant divided by a polynomial."),
    ]
    scene, right, wrong, why = rng.choice(cases)
    return say(rng, f"{scene} Which type of function fits, and why?", right, wrong, why)


def piecewise_model(rng, d):
    """A model in two parts, run backward or simplified."""
    a = rng.choice([10, 20, 30, 40, 50])
    r1, r2 = rng.sample(range(2, 10), 2)
    # A large order gets a lower price; heavy use of water or power is charged at a higher one.
    what, unit, x, where_ = rng.choice([("Potting soil", "a bag", "bags", "in an order"), ("Fabric", "a meter", "meters", "in an order"), ("Rope", "a meter", "meters", "in an order")] if r2 < r1 else
                                       [("City water", "a cubic meter", "cubic meters", "used in a month"), ("Parking space", "a day", "days", "used in a month")])
    base = f"{what} costs ${r1} {unit} for the first {a} {x} {where_} and ${r2} {unit} for the amount beyond {a}."
    extra = rng.randint(3, 25)
    if rng.random() < 0.5:
        total = r1 * a + r2 * extra
        q = a + extra
        return val(rng, f"{base} The bill for one {"order" if r2 < r1 else "month"} is ${total}. How many {x} {"were ordered" if r2 < r1 else "were used"}?", q,
                   [(v, note) for v, note in [(F(total, r1), f"Only the first {a} are charged at ${r1}."), (F(total, r2), f"The first {a} are charged at ${r1}, not ${r2}."), (extra, f"That is the amount beyond {a}. Add the first {a}."), (F(total, r1 + r2), "The two prices are never charged for the same unit."), (F(2 * total, r1 + r2), "The two prices do not apply to equal amounts."), (a + F(total, r2), f"Subtract ${r1 * a}, the cost of the first {a}, before you divide by ${r2}."), (F(total - r1 * a, r1) + a, f"The amount beyond {a} is charged at ${r2}, not ${r1}.")] if F(v).denominator in (1, 2, 4, 5, 10)],
                   f"The first {a} cost ${r1 * a}, which leaves ${r2 * extra}. At ${r2} each that is {extra} more, for a total of {q}.")
    b = r1 * a - r2 * a
    L = lambda m1, c: f"C(x) = {coef(m1, 'x')}" + (f" {sg(c)}" if c else "")
    return say(rng, f"{base} Let C(x) be the cost, in dollars, of x {x} {"in one order" if r2 < r1 else "in one month"}. Which equation gives C(x) for x > {a}?", L(r2, b),
               [(L(r2, r1 * a), f"This charges ${r2} for the first {a} as well."), (L(r2, 0), f"The first {a} are charged at ${r1}."), (L(r1, r2 * a), "The two prices have been exchanged."), (L(r1 + r2, -r2 * a), f"The price beyond {a} replaces the first price. It is not added to it."), (L(r2, -b), f"Check the sign: C({a}) should be {r1 * a}.")],
               f"C(x) = {r1}·{a} + {r2}(x − {a}) = {L(r2, b)[7:]}. At x = {a} it gives {r1 * a}, which agrees with the first price.")


def slant_asymptote(rng, d):
    """Find the slant asymptote, and on which side of it the graph lies."""
    a, q, c, r = nz(rng, -3, 4), nz(rng, -6, 6), nz(rng, -4, 5), nz(rng, -6, 9)
    top = poly([a, q - a * c, r - q * c])
    if q - a * c == 0 or r - q * c == 0:
        raise Degenerate
    line = lambda k, b: f"y = {coef(k, 'x')} {sg(b)}"
    f = f"f(x) = ({top})/({xm(c)})"
    up = r > 0
    if rng.random() < 0.5:
        s = ("above", "below") if up else ("below", "above")
        bad = q - a * c
        return say(rng, f"For large positive values of x, how does the graph of {f} lie relative to its slant asymptote?", f"Just {s[0]} the line {line(a, q)}",
                   [(f"Just {s[1]} the line {line(a, q)}", f"The remainder is {n_(r)}, so f(x) minus the line is {n_(r)}/({xm(c)})."), (f"Just {s[0]} the line {line(a, bad)}", "Carry out the division: the constant is not the coefficient of x in the numerator."), (f"Just {s[1]} the line {line(a, bad)}", "Carry out the division to find the line, then check the sign of the remainder.")],
                   f"Dividing gives f(x) = {coef(a, 'x')} {sg(q)} {'+' if r > 0 else '−'} {abs(r)}/({xm(c)}). For large positive x the last term is small and {'positive' if up else 'negative'}, so the graph is just {s[0]} the line {line(a, q)}.")
    # unknown: coefficient of x in the numerator
    k = q - a * c
    const = r - q * c
    num_ = f"{coef(a, 'x²')} + kx {sg(const)}"
    return val(rng, f"The graph of f(x) = ({num_})/({xm(c)}) has the slant asymptote {line(a, q)}. What is the value of k?", k,
               [(q, "That is the constant in the equation of the asymptote."), (q + a * c, "Check the sign: multiply the line by the denominator and compare the terms in x."), (-a * c, "The constant of the asymptote also contributes to the term in x."), (const, "That is the constant term of the numerator."), (a * c, "The constant of the asymptote also contributes to the term in x."), (-k, "In the product, the term in x has the opposite sign."), (q - c, "Multiply the divisor's constant by the leading coefficient.")],
               f"({line(a, q)[4:]})({xm(c)}) = {coef(a, 'x²')} {'+' if k > 0 else '−'} {coef(abs(k), 'x')} {sg(-q * c)}. The numerator may differ from this only in its constant, so k = {n_(k)}.")


def mixture_model(rng, d):
    """A rational model in context: what its asymptote means, and its input for an output."""
    V, p0, p1 = rng.choice([10, 20, 30, 40, 60]), rng.choice([10, 20, 30]), rng.choice([50, 60, 80, 90])
    salt = F(V * p0, 100)
    pt = rng.choice([p for p in range(p0 + 5, p1, 5)])
    x = F(V * (pt - p0), p1 - pt)
    if salt.denominator > 1 or x.denominator > 1 or x == V:
        raise Degenerate
    model = f"C(x) = ({n_(salt)} + {n_(p1 / 100)}x)/({V} + x)"
    scene = f"A tank holds {V} liters of a solution that is {p0}% acid. When x liters of a solution that is {p1}% acid are added, the fraction of acid in the mixture is {model}."
    if rng.random() < 0.5:
        return val(rng, f"{scene} How many liters must be added to make the mixture {pt}% acid?", x,
                   [(V, "Equal amounts give a strength halfway between the two."), (F(V * (p1 - pt), pt - p0), "The ratio of the amounts is upside down."), (F(V * (pt - p0), p1 - p0), "The added liters also increase the total volume."), (F(V * pt, 100), "That is the amount of acid that would be needed with no added volume."), (F(V * (pt - p0), 100), "That adds pure acid to a tank whose volume does not change."), (x + V, "That is the total volume of the mixture."), (F(V * pt, p1), "Set the model equal to the fraction and solve.")],
                   f"Set ({n_(salt)} + {n_(p1 / 100)}x)/({V} + x) = {n_(pt / 100)}. Then {n_(salt)} + {n_(p1 / 100)}x = {n_(V * pt / 100)} + {n_(pt / 100)}x, so {n_(round((p1 - pt) / 100, 2))}x = {n_(float(F(V * pt, 100) - salt))} and x = {n_(x)}.")
    A = n_(p1 / 100)
    return say(rng, f"{scene} The graph of C has the horizontal asymptote y = {A}. What does this mean for the mixture?", f"As more solution is added, its strength approaches {p1}% from below.",
               [(f"The mixture reaches a strength of {p1}% once {V} liters have been added.", f"C({V}) is halfway between the two strengths, {n_((p0 + p1) / 2)}%."), (f"The mixture never holds more than {A} liter of acid, however much is added.", "C is a fraction, not an amount. The amount of acid keeps growing."), (f"As more solution is added, its strength rises by {p1}% for each liter.", "The strength rises more and more slowly."), (f"As more solution is added, its strength falls back toward {p0}%.", f"The strength starts at {p0}% and rises.")],
               f"For very large x the {V} liters at the start hardly matter, and C(x) approaches {A}, the strength of the solution that is being added. It stays below that value for every x.")


def rational_inequality(rng, d):
    """A sign analysis with a hole inside the solution."""
    lo, hi = sorted(rng.sample(range(-6, 8), 2))
    if hi - lo < 3:
        raise Degenerate
    h = rng.randint(lo + 1, hi - 1)
    if 0 in (lo, hi, h):
        raise Degenerate
    zero_first = rng.random() < 0.5
    z, v = (lo, hi) if zero_first else (hi, lo)
    # f(x) = (x − z)(x − h)/((x − v)(x − h)) ≤ 0 or ≥ 0
    J = lambda cl, cr, hole=True: f"{n_(lo)} {'≤' if cl else '<'} x {'≤' if cr else '<'} {n_(hi)}" + (f", x ≠ {n_(h)}" if hole else "")
    right = J(zero_first, not zero_first)
    f = f"({br(z)}{br(h)})/({br(v)}{br(h)})"
    return say(rng, f"What are all solutions of the inequality {f} ≤ 0?", right,
               [(J(zero_first, not zero_first, False), f"At x = {n_(h)} the expression is not defined, although the factor cancels."), (J(True, True), f"At x = {n_(v)} the denominator is 0."), (J(False, False), f"At x = {n_(z)} the expression equals 0, which satisfies ≤."), (J(not zero_first, zero_first), f"The expression is 0 at x = {n_(z)} and undefined at x = {n_(v)}, not the reverse.")],
               f"For x ≠ {n_(h)} the expression equals {br(z)}/{br(v)}, which is negative between {n_(lo)} and {n_(hi)}. It is 0 at x = {n_(z)} and undefined at x = {n_(v)} and x = {n_(h)}.")


def rational_parameters(rng, d):
    """For what constant does a zero, a hole or a solution appear or vanish?"""
    kind = rng.choice(["hole", "nosol", "zero"])
    if kind == "hole":
        c, o = rng.sample([v for v in range(-6, 8) if v], 2)
        # numerator x² + kx + c·o vanishes at x = c
        k = -(c + o)
        if k == 0:
            raise Degenerate
        N = c * o
        return val(rng, f"For what value of k does the graph of f(x) = (x² + kx {sg(N)})/({xm(c)}) have a hole, and no vertical asymptote?", k,
                   [(c + o, "Check the sign: put the zero of the denominator into the numerator."), (o, "That is the other zero of the numerator."), (-o, "Set the whole numerator equal to 0 at the zero of the denominator."), (-c, "The constant term also counts."), (N, "That is the constant term."), (c - o, "The coefficient of x is the opposite of the sum of the zeros, not their difference."), (F(N, c * c) if N % (c * c) == 0 and F(N, c * c) != k else o - c, "The coefficient of x is the opposite of the sum of the zeros, not their difference.")],
                   f"The denominator is 0 at x = {n_(c)}, so the numerator must be 0 there too: {joined(c * c, coef(c, 'k'), m(N))} = 0. This gives k = {n_(k)}, and f(x) = {xm(o)} for x ≠ {n_(c)}.")
    a, c = nz(rng, -5, 6), nz(rng, -5, 6)
    b = nz(rng, -9, 9)
    if kind == "nosol":
        if b == -a * c or abs(a) == 1:
            raise Degenerate
        return val(rng, f"For what value of k does the equation ({coef(a, 'x')} {sg(b)})/({xm(c)}) = k have no solution?", a,
                   [(1, f"The leading coefficient of the numerator is {n_(a)}, so the two sides still differ in x."), (F(b, -c), "That is the value of the expression at x = 0, so for this k the equation has the solution x = 0."), (0, "The expression is 0 where its numerator is 0."), (c, "That is where the expression is undefined. k is a value of the expression, not of x."), (F(-b, a), "That is the zero of the numerator."), (-a, "Check the sign: divide the leading coefficients."), (F(1, a), "Divide the leading coefficients the other way.")],
                   f"Clearing the denominator gives {coef(a, 'x')} {sg(b)} = k({xm(c)}), or ({n_(a)} − k)x = {n_(-b)} {'−' if c > 0 else '+'} {'' if abs(c) == 1 else abs(c)}k. When k = {n_(a)} the left side is 0 and the right side is not. y = {n_(a)} is the horizontal asymptote, which the graph never meets.")
    r1, r2 = rng.sample([v for v in range(-6, 7) if v], 2)
    # f(x) = a + K/(x − c): zero at x = r1
    K = -a * (r1 - c)
    if K == 0 or r1 == c:
        raise Degenerate
    return val(rng, f"The function f(x) = {n_(a)} + k/({xm(c)}) has a zero at x = {n_(r1)}. What is the value of k?", K,
               [(-K, "Check the sign: the two terms must add to 0."), (-a, f"Multiply by the value of {xm(c)} at the zero."), (-a * r1, f"Multiply by the value of {xm(c)} at the zero, not by x."), (-a * (r1 + c), f"The denominator at x = {n_(r1)} is {n_(r1 - c)}."), (F(-(r1 - c), a), "Solve for k by multiplying, not dividing."), (r1 - c, "That is the denominator at the zero."), (a * c, f"The denominator is evaluated at x = {n_(r1)}.")],
               f"f({n_(r1)}) = {n_(a)} + k/{par(r1 - c)} = 0, so k = {n_(-a)}·{par(r1 - c)} = {n_(K)}.")


# =========================================================================== Precalculus, Unit 2

def sequences_meet(rng, d):
    """An arithmetic and a geometric sequence through the same two terms."""
    r, g1 = rng.choice([2, 3]), rng.randint(1, 5)
    i = rng.choice([1, 2])
    gap = rng.choice([2, 2, 3])
    j = i + gap
    n = j + rng.choice([1, 2])
    g = lambda t: F(g1) * F(r) ** (t - 1)
    dd = (g(j) - g(i)) / gap
    a = lambda t: g(i) + dd * (t - i)
    ans = g(n) - a(n)
    if g(n) > 3000 or dd.denominator > 1:
        raise Degenerate
    return val(rng, f"An arithmetic sequence and a geometric sequence with a positive common ratio have the same term {i}, which is {n_(g(i))}, and the same term {j}, which is {n_(g(j))}. How much greater is term {n} of the geometric sequence than term {n} of the arithmetic sequence?", ans,
               [(g(n), "That is the term of the geometric sequence. Subtract the arithmetic one."), (a(n), "That is the term of the arithmetic sequence."), (g(n + 1) - a(n + 1), "One step too many has been taken."), (g(j) * F(g(j), g(i)) - a(n) if g(j) * F(g(j), g(i)) != g(n) else g(n) - g(j), f"Terms {i} and {j} are {gap} steps apart, so their ratio is r{sup(gap)}."), (g(n) - (g(j) + (n - j) * (g(j) - g(i))), f"Terms {i} and {j} are {gap} steps apart, so their difference is {gap}d."), (g(n) - g(j), "The arithmetic sequence keeps growing too.")],
               f"The common difference is ({n_(g(j))} − {n_(g(i))})/{gap} = {n_(dd)}, so the arithmetic term is {n_(g(j))} + {n - j}·{n_(dd)} = {n_(a(n))}. The common ratio satisfies r{sup(gap)} = {n_(F(g(j), g(i)))}, so r = {r} and the geometric term is {n_(g(n))}. The difference is {n_(ans)}.")


def sequence_formula(rng, d):
    """A formula from two terms that are not next to each other."""
    r = rng.choice([F(2), F(3), F(1, 2), F(1, 3), F(3, 2), F(2, 3)])
    i, gap = rng.randint(2, 4), 3
    j = i + gap
    A = rng.randint(1, 5) * r.denominator ** gap if r.denominator > 1 else rng.randint(1, 7)
    B = A * r ** gap
    if B.denominator > 1:
        raise Degenerate
    R = frac(r) if r.denominator == 1 else f"({frac(r)})"
    opt = lambda c, e, q=R: f"gₙ = {n_(c)}·{q}" + ("ⁿ" if e == "n" else f"^({e})")
    ratio = F(B, A)
    Q = frac(ratio) if ratio.denominator == 1 else f"({frac(ratio)})"
    return say(rng, f"In a geometric sequence, term {i} is {n_(A)} and term {j} is {n_(B)}. Which formula gives term n?", opt(A, f"n − {i}"),
               [(opt(A, f"n − {i}", Q), f"The ratio of the two terms is r{sup(gap)}, because they are {gap} steps apart."), (opt(A, "n"), f"This gives {n_(A)} at n = 0, not at n = {i}."), (opt(A, "n − 1"), f"This gives {n_(A)} at n = 1, not at n = {i}."), (opt(B, f"n − {i}"), f"{n_(B)} is term {j}, so the exponent must be 0 there.")],
               f"r{sup(gap)} = {n_(B)}/{n_(A)}{"" if frac(ratio) == f"{B}/{A}" else f" = {frac(ratio)}"}, so r = {frac(r)}. Starting from term {i}, term n is {n_(A)} multiplied by r a total of n − {i} times.")


def growth_period(rng, d):
    """Change the time unit of a growth factor."""
    if rng.random() < 0.5:
        g, n = rng.choice([(10, 2), (20, 2), (30, 2), (40, 2), (50, 2), (10, 3), (20, 3)])
        k = rng.choice([1, 3, 3] if n == 2 else [1, 2, 2])
        rate = 1 + F(g, 100)
        P, ans = (rate ** n - 1) * 100, (rate ** k - 1) * 100
        thing, unit = rng.choice([("The mass of a colony of yeast", "hour"), ("The number of users of a new app", "month"), ("The mass of a crystal in a warm solution", "day"), ("The area covered by duckweed on a pond", "day")] + ([("A town's use of electricity", "year")] if g == 10 else []))
        plain = lambda v: f"{float(v):.4f}".rstrip("0").rstrip(".")
        pc = lambda v: (float(v), plain(v) + "%")
        each = f"every {unit}" if k == 1 else f"every {k} {unit}s"
        wrong = [(pc(round(P * k / n, 1)), "The increases compound: growth factors multiply, percents do not add."), (pc(P), f"That is the increase over {n} {unit}s."), (pc(ans + 100), "That is the growth factor as a percent. The increase is what it exceeds 100% by."),
                 (pc(round(100 * (float(P) / 100) ** (1 / n), 1)), "Take the root of the growth factor, not of the percent."), (pc((rate ** (n + 1) - 1) * 100) if k == 1 else pc(F(g)), f"That is the increase over {n + 1} {unit}s." if k == 1 else f"That is the increase over one {unit}."), (pc(g * k), f"The increase in one {unit} is {g}%, and it compounds.") if k > 1 else (pc(g / 2), "Take the root of the growth factor, not a fraction of the percent.")]
        return val(rng, f"{thing} grows exponentially. It increases by {plain(P)}% every {n} {unit}s. By what percent does it increase {each}?", pc(ans), wrong,
                   f"The growth factor for {n} {unit}s is {plain(rate ** n)}. For one {unit} it is the {'square' if n == 2 else 'cube'} root, {plain(rate)}" + (f", an increase of {g}%." if k == 1 else f". For {k} {unit}s it is {plain(rate)}{sup(k)} = {plain(rate ** k)}, an increase of {plain(ans)}%."))
    b, n, A = rng.choice([(8, 3), (27, 3), (16, 4), (16, 2), (9, 2), (81, 4), (4, 2), (25, 2)]) + (rng.randint(2, 9),)
    c = round(b ** (1 / n))
    m_ = rng.choice([2, 3, 5, 6])
    if m_ == n:
        raise Degenerate
    f = f"f(t) = {A}·{b}^(t/{n})"
    ans = c ** m_
    if ans > 4000:
        raise Degenerate
    return val(rng, f"Let {f}, where t is measured in hours. By what factor is f multiplied when t increases by {m_}?", ans,
               [(b ** m_ if b ** m_ < 10 ** 6 else b, f"The factor {b} belongs to an increase of {n} hours, not 1."), (F(b * m_, n), "Growth factors multiply; they do not scale with time."), (c * m_, "Raise the hourly factor to a power, do not multiply it by the number of hours."), (c, "That is the factor for one hour."), (b, f"That is the factor for {n} hours."), (A * ans, "The starting value does not affect the factor."), (c ** (m_ + 1), f"That is the factor for {m_ + 1} hours.")],
               f"f(t + {m_})/f(t) = {b}^({m_}/{n}). Since {b}^(1/{n}) = {c}, this is {c}{sup(m_)} = {ans}.")


def exponential_shifted(rng, d):
    """An exponential function with a vertical shift, built from features."""
    c, a, b = nz(rng, -6, 9), rng.choice([-4, -3, -2, 1, 2, 3, 4, 5]), rng.choice([2, 3])
    n = rng.choice([3, 4])
    y0, y1 = a + c, a * b + c
    ans = a * b ** n + c
    if y0 == 0 or y1 == 0 or y0 == c:
        raise Degenerate
    return val(rng, f"The function f(x) = a·bˣ + c, with b > 0, has the horizontal asymptote y = {n_(c)}. Its graph passes through (0, {n_(y0)}) and (1, {n_(y1)}). What is f({n})?", ans,
               [(ans - c, f"Add the constant {n_(c)}."), (F(y0) * F(y1, y0) ** n if F(y1, y0).denominator == 1 else y0 * b ** n, "Subtract the constant before you take the ratio of the outputs."), (y0 + n * (y1 - y0), "The outputs do not change by equal amounts."), (y0 * b ** n + c, f"f(0) = a + c, so a is {n_(y0)} − {par(c)}."), (a * b ** (n - 1) + c, f"That is f({n - 1})."), (a * b * n + c, "The base is raised to the power; it is not multiplied by it."), (a * b ** n - c, f"The constant is c = {n_(c)}. It is added, not subtracted."), (a * b ** (n + 1) + c, f"That is f({n + 1}).")],
               f"c = {n_(c)}. f(0) = a + c gives a = {n_(a)}, and f(1) = ab + c gives {coef(a, 'b')} = {n_(a * b)}, so b = {b}. Then f({n}) = {n_(a)}·{b}{sup(n)} {sg(c)} = {n_(ans)}.")


def exponential_shift_scale(rng, d):
    """A shift to the left is a vertical stretch."""
    b, h, A = rng.choice([2, 3, 4, 5]), rng.choice([2, 3]), rng.randint(2, 9)
    left = rng.random() < 0.6
    k = F(b ** h) if left else F(1, b ** h)
    side = "left" if left else "right"
    opt = lambda q: "g(x) = " + ("" if q == 1 else (n_(q) if F(q).denominator == 1 else f"({frac(q)})") + "·") + f"{b}ˣ"
    return say(rng, f"The graph of g is the graph of f(x) = {A}·{b}ˣ translated {h} units to the {side}. Which is an equation for g?", opt(A * k),
               [(opt(A / k), f"A translation to the {side} replaces x by x {'+' if left else '−'} {h}."), (opt(A * b * h) if left else opt(F(A, b * h)), f"Use {b}{sup(h)}, not {b}·{h}."), (opt(A + b ** h) if left else opt(F(A - 1) if A > 2 else F(A + 1)), "The extra factor multiplies the coefficient."), (f"g(x) = {A}·{b}ˣ {'+' if left else '−'} {h}", "That is a vertical translation."), (f"g(x) = {A}·{b * h}ˣ", "The base does not change under a translation.")],
               f"g(x) = f(x {'+' if left else '−'} {h}) = {A}·{b}^(x {'+' if left else '−'} {h}) = {A}·{b}{sup(h if left else -h)}·{b}ˣ = {opt(A * k)[7:]}. A horizontal translation of an exponential function is also a vertical dilation.")


def log_scaling(rng, d):
    """What multiplying the input does to a logarithm."""
    b, n = rng.choice([(2, 3), (3, 2), (2, 4), (4, 2), (5, 2), (3, 3), (2, 5), (10, 2), (5, 3), (10, 3)])
    kind = rng.choice(["base", "factor", "stretch"])
    if kind == "base":
        a = rng.choice([v for v in range(2, 7) if v != b])
        T, inc = b ** n, a * n
        return val(rng, f"Let f(x) = {a} log_b x. The output of f increases by {inc} whenever the input is multiplied by {T}. What is the value of b?", b,
                   [(T, f"That is b{sup(n)}. Take the root."), (F(T, n), f"b{sup(n)} = {T}: take a root, do not divide."), (F(T, inc), f"Write {a} log_b {T} = {inc} in exponential form; do not divide {T} by {inc}."), (n, f"That is log_b {T}, not b."), (F(T, a), f"Divide the increase, {inc}, by {a}. The factor {T} stays inside the logarithm."), (a * b, f"The factor {a} divides the increase. It does not multiply the base."), (inc, "That is the increase in the output.")],
                   f"f({T}x) − f(x) = {a} log_b {T} = {inc}, so log_b {T} = {n}. Then b{sup(n)} = {T} and b = {b}.")
    a = rng.randint(2, 5)
    if kind == "factor":
        inc = a * n
        return val(rng, f"Let f(x) = {a} log{sub(b)} x. By what factor must the input be multiplied for the output to increase by {inc}?", b ** n,
                   [(b ** inc if b ** inc < 10 ** 7 else b * inc, f"The factor {a} in front also multiplies the increase: divide it out first."), (n, f"That is the increase in log{sub(b)} x. Turn it into a factor of x."), (b * n, "Use a power of the base, not a product."), (inc, "Equal increases of the output come from equal factors of the input, not from the same number."), (F(b ** n, a), f"Divide the increase, not the factor, by {a}."), (b ** (n + 1), f"That factor would raise the output by {a * (n + 1)}."), (b ** (n - 1), f"That factor would raise the output by {a * (n - 1)}.")],
                   f"The output grows by {a} log{sub(b)} k when x is multiplied by k. Setting {a} log{sub(b)} k = {inc} gives log{sub(b)} k = {n}, so k = {b}{sup(n)} = {b ** n}.")
    k = b ** n
    return say(rng, f"The graph of g(x) = log{sub(b)}({k}x) is the image of the graph of f(x) = log{sub(b)} x under which transformation?", f"A vertical translation up {n} units",
               [(f"A vertical translation up {k} units", f"log{sub(b)}({k}x) = log{sub(b)} {k} + log{sub(b)} x, and log{sub(b)} {k} is {n}."), (f"A vertical dilation by a factor of {n}", "The logarithm of a product is a sum, not a product."), (f"A horizontal translation left {n} units", "That would add to x inside the logarithm."), (f"A vertical translation down {n} units", f"log{sub(b)} {k} is positive.")],
               f"log{sub(b)}({k}x) = log{sub(b)} {k} + log{sub(b)} x = {n} + f(x).")


def log_rewrite(rng, d):
    """Write a logarithm in terms of two others."""
    P, Q = rng.sample([2, 3, 5, 7], 2)
    i, j, e = rng.randint(1, 3), rng.randint(1, 2), rng.choice([1, 2, 3])
    if i == j:
        raise Degenerate
    N = P ** i * Q ** j
    pq = lambda u, v, w: f"{coef(u, 'p')} + {coef(v, 'q')} − {w}"
    return say(rng, f"If log_b {P} = p and log_b {Q} = q, which expression equals log_b({N}/{'b' if e == 1 else 'b' + sup(e)})?", pq(i, j, e),
               [(pq(j, i, e), f"{N} = {P}{sup(i) if i > 1 else ''}·{Q}{sup(j) if j > 1 else ''}. Check which exponent belongs to which prime."), (f"{'p' + sup(i) if i > 1 else 'p'} + {'q' + sup(j) if j > 1 else 'q'} − {e}", "An exponent inside a logarithm becomes a factor in front of it."), (f"({coef(i, 'p')} + {coef(j, 'q')})/{'b' if e == 1 else e}", "The logarithm of a quotient is a difference."), (f"{coef(i * j, 'pq')} − {e}", "The logarithm of a product is a sum."), (f"{coef(i, 'p')} + {coef(j, 'q')} − {'b' if e == 1 else 'b' + sup(e)}", f"log_b of {'b' if e == 1 else 'b' + sup(e)} is {e}.")],
               f"{N} = {P}{sup(i) if i > 1 else ''}·{Q}{sup(j) if j > 1 else ''}, so log_b {N} = {coef(i, 'p')} + {coef(j, 'q')}. Subtract log_b({'b' if e == 1 else 'b' + sup(e)}) = {e}.")


def log_equation(rng, d):
    """A logarithmic equation with a root outside the domain."""
    b, n = rng.choice([(2, 3), (2, 4), (3, 2), (2, 5), (6, 2), (10, 1), (10, 2), (4, 2)])
    T = b ** n
    fac = [(s, T // s) for s in range(1, T) if T % s == 0 and s < T // s]
    s, l = rng.choice(fac)
    # x(x − c) = T with roots l and −s, c = l − s;  or (x)(c' − x) = T with roots s and l (both valid)
    c = l - s
    one = rng.random() < 0.65
    if one:
        eq = f"log{sub(b)} x + log{sub(b)}(x − {c}) = {n}"
        return say(rng, f"What are all solutions of the equation {eq}?", f"x = {l} only",
                   [(f"x = {n_(-s)} and x = {l}", f"The logarithm of {n_(-s)} is not defined."), (f"x = {n_(-s)} only", f"The logarithm of {n_(-s)} is not defined."), (f"x = {n_(F(T + c, 2))} only" if F(T + c, 2) != l and (T + c) % 2 == 0 else f"x = {T + c} only", "The sum of the logarithms is the logarithm of the product, not of the sum."), (f"x = {s} and x = {l}", f"Substitute x = {s}: the equation does not hold.")],
                   f"The left side is log{sub(b)}(x(x − {c})), so x(x − {c}) = {T}. This gives x = {l} or x = {n_(-s)}. Both logarithms need positive inputs, so only x = {l} works.")
    k = l + s
    eq = f"log{sub(b)} x + log{sub(b)}({k} − x) = {n}"
    return say(rng, f"What are all solutions of the equation {eq}?", f"x = {s} and x = {l}",
               [(f"x = {l} only", f"At x = {s} both logarithms are defined, and the equation holds."), (f"x = {s} only", f"At x = {l} both logarithms are defined, and the equation holds."), (f"x = {n_(-s)} and x = {n_(-l)}", "Check the signs when you factor."), (f"x = {n_(F(k, 2))} only", "Set the product of the two inputs equal to " + str(T) + ".")],
               f"The left side is log{sub(b)}(x({k} − x)), so x({k} − x) = {T}, or x² − {k}x + {T} = 0. The roots are {s} and {l}. For both, x and {k} − x are positive.")


def composition_backward(rng, d):
    """Given f(g(x)) and g, find a value of f."""
    if rng.random() < 0.5:
        a, b = rng.choice([2, 3, 4]), nz(rng, -5, 5)
        q, r = nz(rng, -5, 5), nz(rng, -6, 9)
        # f(u) = u² + qu + r, g = ax + b
        h = [a * a, 2 * a * b + a * q, b * b + q * b + r]
        x = rng.randint(-2, 3)
        u = a * x + b
        ans = u * u + q * u + r
        H = lambda t: h[0] * t * t + h[1] * t + h[2]
        if u in (0, x) or h[1] == 0 or h[2] == 0:
            raise Degenerate
        return val(rng, f"If g(x) = {coef(a, 'x')} {sg(b)} and f(g(x)) = {poly(h)}, what is f({n_(u)})?", ans,
                   [(H(u), f"{n_(u)} is the input of f, not of f(g(x)). Find the x for which g(x) = {n_(u)}."), (x, f"That is the x for which g(x) = {n_(u)}. Use it in f(g(x))."), (H(-x) if x else H(1), f"At x = {n_(-x if x else 1)}, g(x) is {n_(a * (-x if x else 1) + b)}, not {n_(u)}."), (a * u + b, "That is g at that input."), (H(x + 1), f"At x = {n_(x + 1)}, g(x) is {n_(u + a)}, not {n_(u)}."), (H(x) + b, "f(g(x)) already gives the value of f."), (H(x - 1), f"At x = {n_(x - 1)}, g(x) is {n_(u - a)}, not {n_(u)}."), (h[2], "That is f(g(0)).")],
                   f"g(x) = {n_(u)} when x = {n_(x)}. So f({n_(u)}) = f(g({n_(x)})) = {h[0]}·{x * x} {sg(h[1])}·{par(x)} {sg(h[2])} = {n_(ans)}.")
    xs = [1, 2, 3, 4, 5]
    g = rng.sample(xs, 5)
    f = rng.sample(range(-6, 12), 5)
    hvals = [f[g[i] - 1] for i in range(5)]
    c = rng.choice(xs)                          # f(c) = ? from tables of g and of f(g(x))
    i = g.index(c)
    if g[c - 1] == c or i + 1 == c:
        raise Degenerate
    return val(rng, f"The table gives values of g(x) and of f(g(x)). What is f({c})?", hvals[i],
               [(hvals[c - 1], f"That is f(g({c})). Find the x for which g(x) = {c}."), (g[c - 1], f"That is g({c})."), (i + 1, f"That is the x for which g(x) = {c}. Read f(g(x)) in the same row."), (hvals[g[c - 1] - 1], f"That is f(g(g({c})))."), *[(hvals[j], f"In that row g(x) = {g[j]}, so the entry is f({g[j]}).") for j in ((i + 1) % 5, (i + 2) % 5, (i + 3) % 5)]],
               f"g({i + 1}) = {c}, so f({c}) = f(g({i + 1})) = {n_(hvals[i])}.",
               table("Values of g and of f(g(x))", ["x", "g(x)", "f(g(x))"], [[str(x), str(g[x - 1]), n_(hvals[x - 1])] for x in xs]))


INVERSE_CONTEXT = [
    ("N(t) is the number of bacteria, in thousands, in a dish t hours after noon", "N", "hours", "thousand bacteria", "the count", "after noon"),
    ("D(t) is the distance, in kilometers, that a barge has traveled t hours after leaving port", "D", "hours", "kilometers", "the distance", "after leaving"),
    ("V(t) is the number of liters in a tub t minutes after a tap is opened", "V", "minutes", "liters", "the volume", "after the start"),
    ("M(t) is the mass, in grams, of a crystal t days after it is placed in a solution", "M", "days", "grams", "the mass", "after the start"),
]


def inverse_context(rng, d):
    """Four expressions with a function or its inverse, and four meanings."""
    setting, L, tu, yu, it, _ = rng.choice(INVERSE_CONTEXT)
    p = rng.randint(12, 40)
    q = p + rng.randint(5, 30)
    v = rng.randint(2, 9)
    inv = f"{L}⁻¹"
    exprs = {
        f"{inv}({q}) − {inv}({p}) = {v}": f"It takes {v} {tu} for {it} to go from {p} to {q} {yu}.",
        f"{L}({q}) − {L}({p}) = {v}": f"From t = {p} to t = {q} {tu}, {it} grows by {v} {yu}.",
        f"{inv}({q} − {p}) = {v}": f"After {v} {tu}, {it} is {q - p} {yu}.",
        f"{L}({q} − {p}) = {v}": f"After {q - p} {tu}, {it} is {v} {yu}.",
    }
    notes = [f"That is said by {inv}({q}) − {inv}({p}) = {v}: a difference of two times.", f"That is said by {L}({q}) − {L}({p}) = {v}: a difference of two outputs of {L}.",
             f"That is said by {inv}({q} − {p}) = {v}: one output of the inverse, a time.", f"That is said by {L}({q} − {p}) = {v}: one output of {L}."]
    keys = list(exprs)
    k = rng.randrange(4)
    if k == 1 and rng.random() < 0.5:
        k = 0
    whys = [f"{inv} takes an amount and gives the time at which it is reached. The difference of two such times is how long the change takes.", f"{L} takes a time and gives an amount. The difference of two outputs is the change between those times.",
            f"{inv} takes an amount, here {q} − {p} = {q - p}, and gives the time at which it is reached, {v}.", f"{L} takes a time, here {q} − {p} = {q - p}, and gives the amount at that time, {v}."]
    return say(rng, f"{setting}, and {L} is increasing. What does {keys[k]} mean?", exprs[keys[k]], [(exprs[keys[i]], notes[i]) for i in range(4) if i != k], whys[k])


def composition_domain(rng, d):
    """The domain of a composition depends on both functions."""
    kind = rng.choice(["recip", "log", "sqrt"])
    k = rng.randint(2, 6)
    if kind == "recip":
        c = rng.choice([1, 2, 3])
        # f(x) = 1/(x − k), g(x) = √(x − c)... keep √x + shift
        z = k * k + c
        return say(rng, f"Let f(x) = 1/(x − {k}) and g(x) = √(x − {c}). What is the domain of f(g(x))?", f"x ≥ {c}, x ≠ {z}",
                   [(f"x ≥ {c}, x ≠ {k}", f"The denominator is 0 when g(x) = {k}, not when x = {k}."), (f"x ≥ {c}", f"g(x) may not equal {k}."), (f"x > {z}", f"Only one value above {c} makes the denominator 0."), (f"x ≥ 0, x ≠ {z}", f"The square root needs x − {c} ≥ 0.")],
                   f"g needs x ≥ {c}. Then f needs g(x) ≠ {k}: √(x − {c}) = {k} when x = {z}, so that value is left out.")
    if kind == "log":
        c = rng.randint(1, 3)
        return say(rng, f"Let f(x) = ln x and g(x) = {k * k} − x². What is the domain of f(g(x))?", f"−{k} < x < {k}",
                   [("x > 0", "The input of the logarithm is g(x), not x."), (f"0 < x < {k}", "x itself may be negative: only g(x) must be positive."), (f"−{k} ≤ x ≤ {k}", f"At x = ±{k}, g(x) = 0, and ln 0 is not defined."), (f"x < −{k} or x > {k}", "There g(x) is negative.")],
                   f"The logarithm needs g(x) > 0: {k * k} − x² > 0, so x² < {k * k} and −{k} < x < {k}.")
    return say(rng, f"Let f(x) = √x and g(x) = x² − {k * k}. What is the domain of f(g(x))?", f"x ≤ −{k} or x ≥ {k}",
               [("x ≥ 0", "The input of the square root is g(x), not x."), (f"x ≥ {k}", f"For x ≤ −{k}, g(x) is not negative either."), (f"−{k} ≤ x ≤ {k}", "Between those values g(x) is negative."), (f"x < −{k} or x > {k}", f"At x = ±{k}, g(x) = 0, and √0 is defined.")],
               f"The square root needs g(x) ≥ 0: x² ≥ {k * k}, so x ≤ −{k} or x ≥ {k}.")


def semilog_line(rng, d):
    """A line on a semi-log plot, turned back into an exponential model."""
    b, r = rng.choice([(2, 2), (2, 3), (3, 2), (10, 1), (2, 1), (3, 1)])
    c, x1 = rng.randint(1, 4), rng.choice([1, 2, 3])
    m_ = r                                       # log_b y = m x + c
    X = rng.choice([x for x in (2, 3, 4) if x != x1])
    A, B = b ** c, b ** m_
    y = A * B ** X
    if y > 2 * 10 ** 6:
        raise Degenerate
    pts = f"(0, {c}) and ({x1}, {c + m_ * x1})"
    if rng.random() < 0.5:
        return val(rng, f"A set of data is plotted with x on the horizontal axis and log{sub(b)} y on the vertical axis. The points lie on the line through {pts}. According to this line, what is y when x = {X}?", (float(y), f"{y:,}"),
                   [((m_ * X + c, str(m_ * X + c)), f"That is log{sub(b)} y. Undo the logarithm."), ((B ** X, f"{B ** X:,}"), f"The line does not pass through the origin: at x = 0, y = {b}{sup(c) if c > 1 else ''}."), ((A + B ** X, f"{A + B ** X:,}"), f"A sum of exponents becomes a product of powers."), ((c * B ** X, f"{c * B ** X:,}"), f"At x = 0, log{sub(b)} y = {c}, so y = {A}, not {c}."), ((b ** (m_ * X), f"{b ** (m_ * X):,}"), "Keep the constant of the line."), ((y * b, f"{y * b:,}"), f"There log{sub(b)} y would be {m_ * X + c + 1}. On the line it is {m_ * X + c} at x = {X}."), (((A * B) ** X, f"{(A * B) ** X:,}"), "Only the base that comes from the slope is raised to the power x."), ((y * b * b, f"{y * b * b:,}"), f"There log{sub(b)} y would be {m_ * X + c + 2}. On the line it is {m_ * X + c} at x = {X}."), ((y // b, f"{y // b:,}"), f"There log{sub(b)} y would be {m_ * X + c - 1}. On the line it is {m_ * X + c} at x = {X}.")],
                   f"The slope is {m_}, so log{sub(b)} y = {coef(m_, 'x')} + {c}. At x = {X} it is {m_ * X + c}, and y = {b}{sup(m_ * X + c)} = {y:,}.")
    opt = lambda u, v: f"y = {f'{u}·' if u != 1 else ''}{v}ˣ"
    if A == c or B == m_ and A == c:
        raise Degenerate
    return say(rng, f"A set of data is plotted with x on the horizontal axis and log{sub(b)} y on the vertical axis. The points lie on the line through {pts}. Which equation relates x and y?", opt(A, B),
               [(opt(c, B), f"At x = 0, log{sub(b)} y = {c}, so y = {b}{f'{sup(c)} = {A}' if c > 1 else ''}."), (opt(A, m_) if m_ > 1 else opt(A, b + 1), f"The slope is the logarithm of the base: the base is {b}{sup(m_) if m_ > 1 else ''}."), (f"y = {coef(m_, 'x')} + {c}", f"That is log{sub(b)} y."), (opt(B, A) if A != B else opt(A, B * b), "The intercept gives the starting value, and the slope gives the base.")],
               f"log{sub(b)} y = {coef(m_, 'x')} + {c}, so y = {b}^({coef(m_, 'x')} + {c}) = {b}{sup(c) if c > 1 else ''}·{f'({b}{sup(m_)})' if m_ > 1 else b}ˣ{f' = {A}·{B}ˣ' if c > 1 or m_ > 1 else ''}.")


def exp_log_inequality(rng, d):
    """Inequalities in which the direction or the domain is easy to miss."""
    kind = rng.choice(["decay", "log", "logpair"])
    if kind == "decay":
        n, w, A = rng.randint(2, 6), rng.randint(2, 6), rng.choice([1, 3, 5])
        top = A * 2 ** (n + rng.randint(0, 2))
        low = F(top, 2 ** n)
        if low.denominator > 1:
            raise Degenerate
        t = n * w
        return say(rng, f"For which values of t is {top}(1/2)^(t/{w}) < {n_(low)}?", f"t > {t}",
                   [(f"t < {t}", "The base is less than 1, so larger exponents give smaller values."), (f"t > {n}", f"The exponent is t/{w}, not t."), (f"t > {n_(F(n, w))}" if F(n, w).denominator in (1, 2, 3, 4, 5, 6) and n != w else f"t > {n + w}", f"Multiply by {w} at the end, do not divide."), (f"t < {n}", f"Check the direction of the inequality and the {w} in the exponent.")],
                   f"Dividing by {top} gives (1/2)^(t/{w}) < 1/{2 ** n} = (1/2){sup(n)}. The function (1/2)ˣ is decreasing, so t/{w} > {n} and t > {t}.")
    b, n = rng.choice([(2, 3), (2, 4), (3, 2), (5, 2), (10, 1), (10, 2), (2, 2)])
    c = nz(rng, -6, 8)
    hi = b ** n + c
    if kind == "log":
        J = lambda s, v, e, lo=None: f"{n_(lo)} < x {s} {n_(v)}" if lo is not None else f"x {s} {n_(v)}"
        return say(rng, f"What are all solutions of the inequality log{sub(b)}({xm(c)}) ≤ {n}?", J("≤", hi, 0, c),
                   [(J("≤", hi, 0), f"The logarithm needs {xm(c)} > 0."), (J("≤", b * n + c, 0, c) if b * n != b ** n else J("≤", n + c, 0, c), f"Undo the logarithm with a power: {b}{sup(n)}, not {b}·{n}."), (f"0 < x ≤ {n_(hi)}" if hi > 0 else f"x ≥ {n_(hi)}", f"It is {xm(c)}, not x, that must be positive."), (J("≥", hi, 0), "The logarithm is increasing, so the inequality keeps its direction.")],
                   f"The input must be positive, so x > {n_(c)}. Then {xm(c)} ≤ {b}{sup(n)} = {b ** n}, so x ≤ {n_(hi)}. Both conditions hold when {n_(c)} < x ≤ {n_(hi)}.")
    k = rng.randint(1, 9)
    a = rng.randint(2, 5)
    # log(x + k) > log(a x − m): x + k > ax − m, and ax − m > 0
    m_ = a * rng.randint(1, 4)
    top, bot = F(k + m_, a - 1), F(m_, a)
    if top.denominator > 1 or top <= bot:
        raise Degenerate
    return say(rng, f"What are all solutions of the inequality log{sub(b)}(x + {k}) > log{sub(b)}({a}x − {m_})?", f"{n_(bot)} < x < {n_(top)}",
               [(f"x < {n_(top)}", f"The logarithm on the right needs {a}x − {m_} > 0."), (f"x > {n_(top)}", "Check the direction: compare the two inputs."), (f"−{k} < x < {n_(top)}", f"x + {k} > 0 is not enough: the other logarithm needs {a}x − {m_} > 0."), (f"0 < x < {n_(top)}", f"The inputs of the logarithms, not x, must be positive.")],
               f"The logarithm is increasing, so x + {k} > {a}x − {m_}, which gives x < {n_(top)}. Both inputs must be positive, and {a}x − {m_} > 0 gives x > {n_(bot)}.")


def model_residual(rng, d):
    """Build the model from two points, then use a residual."""
    b, a = rng.choice([2, 3]), rng.randint(2, 9)
    t1 = rng.choice([1, 2])
    gap = rng.choice([2, 3])
    t2, t3 = t1 + gap, t1 + gap + rng.choice([1, 2])
    f = lambda t: a * b ** t
    pred = f(t3)
    if pred > 5000:
        raise Degenerate
    res = nz(rng, 1, 9) * rng.choice([1, -1])
    what, unit = rng.choice([("the number of downloads of a new song", "days"), ("the number of aphids in a greenhouse", "weeks"), ("the number of water hyacinths on a lake", "months"), ("the number of cells in a culture", "hours"), ("the number of members of an online club", "months")])
    ans = pred + res
    lin = f(t2) + (t3 - t2) * F(f(t2) - f(t1), gap)
    return val(rng, f"The model N(t) = abᵗ is fitted to {what} t {unit} after a first count. It gives N({t1}) = {f(t1)} and N({t2}) = {f(t2)}. At t = {t3} the residual, the actual value minus the predicted value, is {n_(res)}. What is the actual value at t = {t3}?", ans,
               [(pred, "That is the predicted value. Use the residual as well."), (pred - res, "The residual is the actual value minus the predicted value, so add it to the prediction."), (lin + res, "The model multiplies by a constant factor. It does not add a constant amount."), *([(f(t2) * F(f(t2), f(t1)) + res, f"The ratio N({t2})/N({t1}) covers {gap} {unit}, not {t3 - t2}.")] if gap != t3 - t2 else []), (f(t2) + res, f"That uses the model at t = {t2}."), (f(t3 + 1) + res, "One step too many has been taken."), (lin, "The model is exponential, and the residual has to be included.")],
               f"b{sup(gap)} = {f(t2)}/{f(t1)} = {b ** gap}, so b = {b}. The prediction at t = {t3} is {f(t2)}·{b}{sup(t3 - t2) if t3 - t2 > 1 else ''} = {pred}. The actual value is {pred} {sg(res)} = {ans}.")


# =========================================================================== Precalculus, Unit 3

def circle_symmetry(rng, d):
    """Move a point around a circle by symmetry, and to another circle by scale."""
    p, q, r = rng.choice([(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 6, 10), (6, 8, 10), (8, 15, 17), (15, 8, 17)])
    p, q = p * rng.choice([1, -1]), q * rng.choice([1, -1])
    k = rng.choice([2, 3])
    how, (x, y) = rng.choice([("π − θ", (-p, q)), ("π + θ", (-p, -q)), ("−θ", (p, -q)), ("θ + π/2", (-q, p)), ("π/2 − θ", (q, p)), ("θ − π/2", (q, -p))])
    P = lambda u, v: f"({n_(k * u)}, {n_(k * v)})"
    all_ = {(-p, q): "π − θ", (-p, -q): "π + θ", (p, -q): "−θ", (-q, p): "θ + π/2", (q, p): "π/2 − θ", (q, -p): "θ − π/2", (p, q): "θ"}
    wrong = [(P(*uv), f"That is the point for the angle {name}.") for uv, name in all_.items() if uv != (x, y)]
    rng.shuffle(wrong)
    wrong = wrong[:2] + [(f"({n_(x)}, {n_(y)})", f"That point is on the circle of radius {r}. Multiply both coordinates by {k}.")]
    return say(rng, f"In standard position, the terminal ray of an angle of θ radians meets the circle of radius {r} centered at the origin at the point ({n_(p)}, {n_(q)}). At what point does the terminal ray of the angle {how} meet the circle of radius {k * r} centered at the origin?", P(x, y), wrong,
               f"cos θ = {frac(F(p, r))} and sin θ = {frac(F(q, r))}. For {how} the cosine is {frac(F(x, r))} and the sine is {frac(F(y, r))}. Multiplying by {k * r} gives {P(x, y)}.")


SURDS = {0: (F(1), 1), 30: (F(1, 2), 3), 45: (F(1, 2), 2), 60: (F(1, 2), 1), 90: (F(0), 1)}


def cos_exact(deg, R=1):
    """(value, text) of R·cos(deg)."""
    deg %= 360
    ref = deg if deg <= 180 else 360 - deg
    sign = 1
    if ref > 90:
        ref, sign = 180 - ref, -1
    q, n = SURDS[ref]
    if q == 0:
        return 0.0, "0"
    return surd(sign * q * R, n)


def sin_exact(deg, R=1):
    return cos_exact(90 - deg, R)


def rad(deg):
    return pi(F(deg, 180))


def arc_walk(rng, d):
    """An arc length gives the angle; the angle gives the place."""
    R = rng.choice([2, 4, 6, 8, 10, 12, 20])
    deg = rng.choice([v for v in range(120, 331, 15) if v % 30 == 0 or v % 45 == 0 if v % 90])
    start = rng.choice([0, 0, 90])
    s = F(deg, 180) * R
    end = (start + deg) % 360
    if end % 90 == 0:
        raise Degenerate
    X, Y = cos_exact(end, R)[1], sin_exact(end, R)[1]
    P = lambda a, b: f"({a}, {b})"
    neg = lambda t: t[1:] if t.startswith("−") else ("0" if t == "0" else "−" + t)
    frm = f"({R}, 0)" if start == 0 else f"(0, {R})"
    return say(rng, f"An ant walks counterclockwise around a circle of radius {R} centered at the origin. It starts at {frm} and walks a distance of {pi(s)}. At what point does it stop?", P(X, Y),
               [(P(Y, X), "The x-coordinate is the cosine and the y-coordinate is the sine."), *[(p, f"That is the point at the angle {rad(v % 360)}. The ant stops at {rad(end)}.") for p, v in ((P(X, neg(Y)), -end), (P(neg(X), Y), 180 - end), (P(neg(X), neg(Y)), 180 + end))], (P(cos_exact(deg, R)[1], sin_exact(deg, R)[1]) if start else P(cos_exact(end)[1], sin_exact(end)[1]), "The angle is measured from the starting point, which is not on the positive x-axis." if start else f"Multiply by the radius, {R}.")],
               f"The angle walked is {pi(s)} ÷ {R} = {rad(deg)}" + (f", and the ant started at π/2, so it stops at {rad(end)}" if start else "") + f". The point is ({R} cos({rad(end)}), {R} sin({rad(end)})) = {P(X, Y)}.")


WHEELS = [
    # scene, letter, time unit, noun, half periods, least values, amplitudes
    ("A Ferris wheel turns at a constant speed. The height of one seat, in feet,", "h", "minutes", "height", (2, 3, 4, 5, 6, 8), (3, 10), (15, 60)),
    ("The depth of water at a pier, in feet,", "d", "hours", "depth", (6,), (5, 20), (2, 6)),
    ("The brightness of a slowly pulsing light, in lumens,", "b", "seconds", "brightness", (2, 3, 4, 5, 6, 8), (10, 40), (3, 18)),
    ("The length of a spring with a bouncing weight, in centimeters,", "L", "seconds", "length", (2, 3), (20, 45), (3, 9)),
]


def sinusoid_context(rng, d):
    """A model from a high point and the next low point, away from t = 0."""
    scene, L, unit, noun, halves, least, sizes = rng.choice(WHEELS)
    half = rng.choice(halves)
    t1 = rng.randint(1, 6)
    if t1 % half == 0:                          # a shift by t1 the other way would give the same graph
        raise Degenerate
    amp = rng.randint(*sizes)
    mid = rng.randint(*least) + amp
    hi, lo = mid + amp, mid - amp
    w = pi(F(1, half))
    # b = 2π/(2·half) = π/half
    B = lambda q: ("π" if q == 1 else f"({pi(q)})")
    f = lambda a, q, sh, c: f"{L}(t) = {a} cos({B(q)}(t {sh})) + {c}"
    stem = f"{scene} is a sinusoidal function of the time t in {unit}. It has a maximum value of {hi} at t = {t1}, and the next minimum value, {lo}, comes at t = {t1 + half}."
    if rng.random() < 0.55:
        q = F(1, half)
        return say(rng, f"{stem} Which equation models it?", f(amp, q, f"− {t1}", mid),
                   [(f(amp, 2 * q, f"− {t1}", mid), f"The time from a maximum to the next minimum is half a period, so the period is {2 * half}."), (f(amp, q, f"+ {t1}", mid), f"This has its maximum at t = −{t1}."), (f(hi, q, f"− {t1}", lo), "The amplitude is half the distance between the maximum and the minimum."), (f(2 * amp, q, f"− {t1}", mid), "The amplitude is half the distance between the maximum and the minimum."), (f"{L}(t) = {amp} sin({B(q)}(t − {t1})) + {mid}", f"A sine function is on its midline, not at its maximum, at t = {t1}.")],
                   f"The midline is ({hi} + {lo})/2 = {mid} and the amplitude is {amp}. Half a period is {half}, so the period is {2 * half} and the coefficient of t is 2π/{2 * half} = {w}. A cosine with its maximum at t = {t1} has t − {t1} inside.")
    fr = rng.choice([F(1, 3), F(2, 3), F(4, 3), F(5, 3), F(1, 2), F(3, 2)])
    T = t1 + fr * half
    if T.denominator > 2:
        raise Degenerate
    deg = int(fr * 180)
    cosv = {60: F(1, 2), 120: F(-1, 2), 240: F(-1, 2), 300: F(1, 2), 90: F(0), 270: F(0)}[deg]
    ans = mid + amp * cosv
    line = hi - (hi - lo) * (fr if fr <= 1 else 2 - fr)
    return val(rng, f"{stem} What is the {noun} at t = {n_(T)}?", ans,
               [(line, "The function does not change at a constant rate between its maximum and its minimum."), (mid - amp * cosv if cosv else mid + F(amp, 2), f"The cosine is {'positive' if cosv > 0 else 'negative'} there, so the value is {'above' if cosv > 0 else 'below'} the midline, {mid}." if cosv else f"The cosine is 0 there, so the value is on the midline, {mid}."), (mid, "That is the value on the midline."), (hi, f"That is the value at t = {t1} and at t = {t1 + 2 * half}."), (lo, f"That is the value at t = {t1 + half}."), (hi + 2 * amp * cosv if cosv else mid - F(amp, 2), "The amplitude is half the distance between the maximum and the minimum."), (amp * cosv if cosv else amp, "Add the height of the midline.")],
               f"The model is {amp} cos({B(F(1, half))}(t − {t1})) + {mid}. At t = {n_(T)} the angle is {rad(deg)}, whose cosine is {frac(cosv)}, so the value is {mid} {'+' if cosv >= 0 else '−'} {n_(abs(amp * cosv))} = {n_(ans)}.")


def sinusoid_shape(rng, d):
    """Increasing or decreasing, and concave up or down, over a quarter of a period."""
    P = rng.choice([4, 8, 12, 16, 20])
    q = P // 4
    s = rng.randint(0, 5)
    D, A = rng.randint(-5, 9), rng.randint(2, 7)
    # maximum at x = s: quarters from s: falling/down, falling/up, rising/up, rising/down
    names = ["decreasing and concave down", "decreasing and concave up", "increasing and concave up", "increasing and concave down"]
    J = lambda i: f"{s + i * q} < x < {s + (i + 1) * q}"
    k = rng.randrange(4)
    b = F(2, P)
    coefx = pi(b)
    inner = f"({coefx})(x − {s})" if s else f"πx/{P // 2}"
    shift = f" {sg(D)}" if D else ""
    f = f"f(x) = {A} cos({inner}){shift}"
    return say(rng, f"Let {f}. On which interval is the graph of f {names[k]}?", J(k), [(J(i), f"There the graph is {names[i]}.") for i in range(4) if i != k],
               f"The period is 2π ÷ ({coefx}) = {P}, and f has a maximum at x = {s} and a minimum at x = {s + 2 * q}. It crosses its midline, where the concavity changes, at x = {s + q} and x = {s + 3 * q}. So it is {names[k]} for {J(k)}.")


def periodic_table(rng, d):
    """A period used to reach an input far outside the table."""
    P = rng.choice([5, 6, 7, 8])
    ys = [rng.randint(-6, 12) for _ in range(P)]
    if len(set(ys)) < P - 1:
        raise Degenerate
    n = rng.randint(4, 12)
    r = rng.randint(1, P - 1)
    N = n * P + r
    neg = rng.random() < 0.3
    if neg:
        N = -(n * P) + r
    if rng.random() < 0.6:
        ans = ys[r]
        return val(rng, f"The function f is periodic with period {P}. The table gives its values at the whole numbers from 0 to {P - 1}. What is f({n_(N)})?", ans,
                   [(ys[(r + 1) % P], f"That is f({(r + 1) % P}). Subtract multiples of {P} from the input again."), (ys[r - 1], f"That is f({r - 1}). Subtract multiples of {P} from the input again."), (ys[0], "That is the value at the multiples of the period."), (ys[(P - r) % P], f"That is f({(P - r) % P}). Check the direction of the shift."), (n * ys[r], "The outputs repeat. They do not grow with each period."), (ys[r] + n, "The outputs repeat. They do not grow with each period."), (ys[(r + 2) % P], f"That is f({(r + 2) % P}).")],
                   f"Adding or subtracting {P} any number of times leaves the output unchanged. {n_(N)} {'+' if neg else '−'} {n}·{P} = {r}, so f({n_(N)}) = f({r}) = {n_(ans)}.",
                   table("Values of f over one period", ["x", "f(x)"], [[str(i), n_(y)] for i, y in enumerate(ys)]))
    i, j = r, (r + rng.randint(2, 4)) % P
    a_, b_ = n * P + i, (n + (1 if j < i else 0)) * P + j
    w = b_ - a_
    ans = F(ys[j] - ys[i], w)
    if ans.denominator > 5 or i == j or w < 2:
        raise Degenerate
    return val(rng, f"The function f is periodic with period {P}. The table gives its values at the whole numbers from 0 to {P - 1}. What is the average rate of change of f from x = {a_} to x = {b_}?", ans,
               [(ys[j] - ys[i], "Divide the change in f by the change in x."), (-ans, "Check the order of subtraction."), (0, f"The change is 0 only over whole periods, and {w} is not a multiple of {P}."), (F(ys[j] - ys[i], P), f"The change in x is {w}, not the period."), (F(ys[j] + ys[i], 2), "That is the mean of two outputs."), (F(ys[(i + 1) % P] - ys[i], 1), f"That is the change from x = {a_} to x = {a_ + 1} only."), (F(ys[j] - ys[(i + 1) % P], w), f"f({a_}) equals f({i}).")],
               f"f({a_}) = f({i}) = {n_(ys[i])} and f({b_}) = f({j}) = {n_(ys[j])}. The average rate of change is ({n_(ys[j])} − {par(ys[i])})/{w} = {n_(ans)}.",
               table("Values of f over one period", ["x", "f(x)"], [[str(k), n_(y)] for k, y in enumerate(ys)]))


def trig_inequality(rng, d):
    """A trigonometric inequality on one turn."""
    fn, rel, lev, base = rng.choice([
        ("sin", ">", "1/2", (30, 150)), ("sin", "<", "1/2", (30, 150)), ("sin", ">", "√3/2", (60, 120)), ("sin", "<", "−1/2", (210, 330)), ("sin", ">", "√2/2", (45, 135)), ("sin", "<", "−√2/2", (225, 315)),
        ("sin", ">", "−1/2", (210, 330)), ("cos", "<", "−1/2", (120, 240)), ("cos", "<", "−√2/2", (135, 225)), ("cos", "<", "1/2", (60, 300)), ("cos", ">", "1/2", (60, 300)), ("cos", ">", "−1/2", (120, 240)), ("cos", ">", "√3/2", (30, 330)), ("cos", "<", "−√3/2", (150, 210))])
    lo, hi = base
    # is the solution the inner interval (lo, hi) or the outer one?
    inner = (rel == ">") == (fn == "sin" and not lev.startswith("−")) if fn == "sin" else rel == "<"
    if fn == "sin":
        midv = math.sin(math.radians((lo + hi) / 2))
        L = {"1/2": .5, "√3/2": .866, "√2/2": .707, "−1/2": -.5, "−√2/2": -.707}[lev]
        inner = (midv > L) == (rel == ">")
    I = lambda a, b: f"{rad(a)} < x < {rad(b)}"
    O = lambda a, b: f"0 ≤ x < {rad(a)} or {rad(b)} < x < 2π"
    right = I(lo, hi) if inner else O(lo, hi)
    flip = O(lo, hi) if inner else I(lo, hi)
    alt = {(30, 150): (60, 300), (60, 120): (30, 150), (45, 135): (135, 225), (210, 330): (120, 240), (225, 315): (135, 225), (120, 240): (210, 330), (135, 225): (225, 315), (60, 300): (30, 150), (30, 330): (60, 120), (150, 210): (240, 300)}[base]
    alt2 = {(30, 150): (30, 330), (60, 120): (60, 240), (45, 135): (45, 225), (210, 330): (30, 150), (225, 315): (45, 135), (120, 240): (60, 300), (135, 225): (45, 315), (60, 300): (60, 120), (30, 330): (30, 150), (150, 210): (30, 330)}[base]
    same, other = (I, O) if inner else (O, I)
    exact = lambda v: (sin_exact if fn == "sin" else cos_exact)(v)[1]

    def off(pair):
        v = next(v for v in pair if exact(v) != lev)
        return f"At x = {rad(v)} the {'sine' if fn == 'sin' else 'cosine'} is {exact(v)}, not {lev}, so it is not a boundary."
    far = rng.random() < 0.5
    return say(rng, f"What are all solutions of {fn} x {rel} {lev} in the interval 0 ≤ x < 2π?", right,
               [(flip, "The boundary angles are right, but the inequality holds on the other side of them."), (same(*alt), off(alt)), (same(*alt2), off(alt2)) if far else (other(*alt), off(alt) + " The interval is on the wrong side as well.")],
               f"{fn} x = {lev} at x = {rad(lo)} and x = {rad(hi)}. Test an angle between them, such as {rad((lo + hi) // 2)}: the inequality {'holds' if inner else 'fails'} there, so the solutions lie {'between' if inner else 'outside'} the two angles.")


def _inverse_of_other(rng):
    """arccos(sin x) and arcsin(cos x): an exact value first, then the angle in the right range."""
    out, inn = rng.choice([("cos", "sin"), ("sin", "cos")])
    x = rng.choice([v for v in range(120, 331, 15) if v % 90 and (v % 30 == 0 or v % 45 == 0)])
    inside = (sin_exact if inn == "sin" else cos_exact)(x)
    # the angle whose sine is cos x is 90 − x, and the angle whose cosine is sin x is 90 − x
    a = (90 - x) % 360
    if out == "cos":
        ans, dom = min(a, 360 - a), "between 0 and π"
        twin = 360 - ans
    else:
        r = a if a <= 180 else a - 360
        ans, dom = (r if abs(r) <= 90 else (180 - r if r > 0 else -180 - r)), "between −π/2 and π/2"
        twin = 180 - ans
    own = {"cos": (lambda v: min(v % 360, 360 - v % 360)), "sin": (lambda v: math.degrees(math.asin(math.sin(math.radians(v)))))}
    names = {"cos": "cosine", "sin": "sine"}
    flip = 180 - ans if out == "cos" else -ans
    ref = abs(ans) if abs(ans) <= 90 else 180 - ans
    mixed = 90 - ref if ans == ref else -(90 - ref) if ans == -ref else 180 - (90 - ref)
    P = lambda v: (math.radians(v), rad(v))
    wrong = [(flip, f"The {names[out]} of this angle is {(cos_exact if out == 'cos' else sin_exact)(flip)[1]}. {inn}({rad(x)}) has the opposite sign."),
             (twin, f"This angle has the right {names[out]}, but the values of arc{out} lie {dom}."),
             (round(own[inn](x)), f"That is arc{inn}({inn}({rad(x)})). The outer function here is arc{out}."),
             (x, f"arc{out} does not undo the {names[inn]}. Work out {inn}({rad(x)}) first."),
             (mixed, f"The {names[out]} of this angle is {(cos_exact if out == 'cos' else sin_exact)(mixed)[1]}, not {inside[1]}."),
             (-ans if out == "cos" else 180 + ans, f"The values of arc{out} lie {dom}.")]
    return val(rng, f"What is the exact value of arc{out}({inn}({rad(x)}))?", P(ans), [(P(v), n) for v, n in wrong if v != ans],
               f"{inn}({rad(x)}) = {inside[1]}. The values of arc{out} lie {dom}, and the angle there whose {names[out]} is {inside[1]} is {rad(ans)}.")


def inverse_trig_range(rng, d):
    """arccos(cos x) is x only when x is in the restricted domain."""
    if rng.random() < 0.6:
        return _inverse_of_other(rng)
    fn = rng.choice(["cos", "sin", "tan"])
    pool = {"cos": [210, 225, 240, 300, 315, 330, -60, -45, -30, -120], "sin": [120, 135, 150, 210, 225, 240, 300, 330], "tan": [120, 135, 150, 210, 225, 240, 300, 315]}[fn]
    x = rng.choice(pool)
    if fn == "cos":
        ans = x % 360
        ans = 360 - ans if ans > 180 else ans
        dom = "between 0 and π"
    elif fn == "sin":
        r = x % 360
        ans = 180 - r if 90 < r <= 270 else r - 360 if r > 270 else r
        dom = "between −π/2 and π/2"
    else:
        ans = ((x + 90) % 180) - 90
        dom = "between −π/2 and π/2"
    P = lambda v: (math.radians(v), rad(v))
    ref = abs(ans) if abs(ans) <= 90 else 180 - abs(ans)
    noun = {"cos": "cosine", "sin": "sine", "tan": "tangent"}[fn]
    f = {"cos": math.cos, "sin": math.sin, "tan": math.tan}[fn]

    def note(v):
        if abs(f(math.radians(v)) - f(math.radians(x))) < 1e-9:
            return f"This angle has the same {noun} as {rad(x)}, but the values of arc{fn} lie {dom}."
        out = not (0 <= v <= 180 if fn == "cos" else -90 <= v <= 90)
        return f"The {noun} of this angle has the opposite sign to that of {rad(x)}" + (f", and the values of arc{fn} lie {dom}." if out else ".")
    cands = [(v, note(v)) for v in (x, -ans, 180 - ans, ref, ans - 180, 180 - ref, -ref, x - 360 if x > 0 else x + 360)]
    return val(rng, f"What is the exact value of arc{fn}({fn}({rad(x)}))?", P(ans), [(P(v), n) for v, n in cands if v not in (ans,)],
               f"The values of arc{fn} lie {dom}. The angle in that range with the same {'cosine' if fn == 'cos' else 'sine' if fn == 'sin' else 'tangent'} as {rad(x)} is {rad(ans)}.")


def time_above(rng, d):
    """How long in each cycle a model stays above a level."""
    scene, unit, periods, mids = rng.choice([("The temperature in an oven whose heater switches on and off, in degrees Fahrenheit,", "minutes", (6, 12, 18, 24), range(325, 451, 25)),
                                             ("The height of the water at a dock, in inches,", "hours", (12, 24), range(30, 71)), ("The brightness of a signal lamp, in lumens,", "seconds", (6, 12, 18, 24, 30), range(20, 61))])
    P, amp, mid = rng.choice(periods), 2 * rng.randint(1, 8), rng.choice(mids)
    lev = rng.choice([1, -1])
    up = rng.random() < 0.6
    level = mid + lev * amp // 2
    # fraction of the period with sin > 1/2 is 1/3; sin > −1/2 is 2/3
    above = F(1, 3) if lev > 0 else F(2, 3)
    share = above if up else 1 - above
    ans = P * share
    w = pi(F(2, P))
    fn = rng.choice(["sin", "cos"])
    return val(rng, f"{scene} is modeled by f(t) = {amp} {fn}(({w})t) + {mid}, with t in {unit}. For how many {unit} in each period is f(t) {'greater' if up else 'less'} than {level}?", ans,
               [(P - ans, f"That is the time for which f(t) is {'less' if up else 'greater'} than {level}."), (F(P, 2), f"That is the time spent {'above' if up else 'below'} the midline, {mid}."), (F(P, 4), "The model does not change at a constant rate: solve for the angles."), (F(P, 6), f"That is half of the {'interval' if share == F(1, 3) else 'rest of the period'}."), (P, "That is the whole period."), (F(3 * P, 4), "The model does not change at a constant rate: solve for the angles."), (F(P, 12), f"That is the time from the midline to the level {level}.") if fn == "sin" else (F(5 * P, 6), "Find both times in the period at which the model equals the level.")],
               f"f(t) {'>' if up else '<'} {level} means {fn}(({w})t) {'>' if up else '<'} {'1/2' if lev > 0 else '−1/2'}. That holds for {frac(share)} of each turn, and the period is {P}, so the time is {n_(ans)} {unit}.")


IDENTITY = [
    # equation, solutions in degrees, [(wrong solutions, note)], explanation
    ("cos 2x = sin x", (30, 150, 270), [((30, 150), "sin x = −1 is also a solution of the quadratic."), ((210, 330, 90), "Check the signs when you factor 2 sin²x + sin x − 1."), ((30, 330, 180), "The quadratic is in sin x, not in cos x.")], "Replacing cos 2x by 1 − 2 sin²x gives 2 sin²x + sin x − 1 = 0, or (2 sin x − 1)(sin x + 1) = 0. So sin x = 1/2 or sin x = −1."),
    ("cos 2x = cos x", (0, 120, 240), [((0, 60, 300), "Check the signs when you factor 2 cos²x − cos x − 1."), ((120, 240), "cos x = 1 is also a solution of the quadratic."), ((180, 60, 300), "Check the signs when you factor 2 cos²x − cos x − 1.")], "Replacing cos 2x by 2 cos²x − 1 gives 2 cos²x − cos x − 1 = 0, or (2 cos x + 1)(cos x − 1) = 0. So cos x = −1/2 or cos x = 1."),
    ("sin 2x = cos x", (30, 90, 150, 270), [((30, 150), "Dividing by cos x loses the solutions where cos x = 0."), ((60, 90, 270, 300), "After factoring, sin x = 1/2."), ((90, 210, 270, 330), "Check the sign: sin x = 1/2.")], "Replacing sin 2x by 2 sin x cos x gives cos x(2 sin x − 1) = 0. So cos x = 0 or sin x = 1/2."),
    ("sin 2x = sin x", (0, 60, 180, 300), [((60, 300), "Dividing by sin x loses the solutions where sin x = 0."), ((0, 30, 150, 180), "After factoring, cos x = 1/2."), ((0, 120, 180, 240), "Check the sign: cos x = 1/2.")], "Replacing sin 2x by 2 sin x cos x gives sin x(2 cos x − 1) = 0. So sin x = 0 or cos x = 1/2."),
    ("2 sin²x = 1 + cos x", (60, 180, 300), [((60, 300), "cos x = −1 is also a solution of the quadratic."), ((0, 120, 240), "Check the signs when you factor 2 cos²x + cos x − 1."), ((30, 150, 180), "The quadratic is in cos x, not in sin x.")], "Replacing sin²x by 1 − cos²x gives 2 cos²x + cos x − 1 = 0, or (2 cos x − 1)(cos x + 1) = 0. So cos x = 1/2 or cos x = −1."),
    ("2 cos²x = 1 − sin x", (90, 210, 330), [((210, 330), "sin x = 1 is also a solution of the quadratic."), ((30, 150, 270), "Check the signs when you factor 2 sin²x − sin x − 1."), ((90, 120, 240), "The quadratic is in sin x, not in cos x.")], "Replacing cos²x by 1 − sin²x gives 2 sin²x − sin x − 1 = 0, or (2 sin x + 1)(sin x − 1) = 0. So sin x = −1/2 or sin x = 1."),
    ("2 sin²x = 3 cos x", (60, 300), [((60, 120), "cos x is positive in Quadrants I and IV."), ((30, 330), "After factoring, cos x = 1/2."), ((60, 180, 300), "The other factor gives cos x = −2, which has no solution.")], "Replacing sin²x by 1 − cos²x gives 2 cos²x + 3 cos x − 2 = 0, or (2 cos x − 1)(cos x + 2) = 0. Only cos x = 1/2 is possible."),
    ("tan²x = sec x + 1", (60, 180, 300), [((60, 300), "sec x = −1 is also a solution of the quadratic."), ((0, 120, 240), "Check the signs when you factor sec²x − sec x − 2."), ((30, 180, 330), "sec x = 2 means cos x = 1/2.")], "Replacing tan²x by sec²x − 1 gives sec²x − sec x − 2 = 0, or (sec x − 2)(sec x + 1) = 0. So cos x = 1/2 or cos x = −1."),
]


def identity_equation(rng, d):
    """An identity first, then a quadratic, then every solution."""
    eq, sols, wrong, why = rng.choice(IDENTITY)
    L = lambda ds: "x = " + ", ".join(rad(v) for v in sorted(ds)[:-1]) + f" and {rad(max(ds))}"
    return say(rng, f"What are all solutions of the equation {eq} in the interval 0 ≤ x < 2π?", L(sols), [(L(w), n) for w, n in wrong], why)


def angle_sum(rng, d):
    """Exact values of a sum, difference or double angle from two quadrants."""
    (a, b, c), (p, q, r) = rng.sample([(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 15, 17), (15, 8, 17)], 2)
    qa, qb = rng.choice([1, 2, 3, 4]), rng.choice([1, 2, 3, 4])
    ss, cs = {1: 1, 2: 1, 3: -1, 4: -1}, {1: 1, 2: -1, 3: -1, 4: 1}
    sa, ca = F(a, c) * ss[qa], F(b, c) * cs[qa]
    sb, cb = F(p, r) * ss[qb], F(q, r) * cs[qb]
    kind = rng.choice(["sin+", "cos-", "cos+", "sin-", "double"])
    roman = {1: "I", 2: "II", 3: "III", 4: "IV"}
    if kind == "double":
        which = rng.choice(["sin", "cos"])
        ans = 2 * sa * ca if which == "sin" else ca * ca - sa * sa
        if qa == 1:
            raise Degenerate
        return val(rng, f"If sin α = {frac(sa)} and α is in Quadrant {roman[qa]}, what is {which} 2α?", ans,
                   [(v, note) for v, note in [(-ans, f"Check the sign of cos α in Quadrant {roman[qa]}." if which == "sin" else "cos 2α is cos²α − sin²α."), (2 * sa, "Doubling the angle does not double the sine."), (sa * ca, "The identity has a factor of 2."), (2 * ca, "Doubling the angle does not double the cosine."), (2 * sa * ca if which == "cos" else ca * ca - sa * sa, f"That is {'sin' if which == 'cos' else 'cos'} 2α."), (sa, "That is sin α. The identity for the double angle also uses cos α."), (ca, "That is cos α. The identity for the double angle also uses sin α."), (-(2 * sa * ca) if which == "cos" else sa * sa - ca * ca, f"That is the opposite of {'sin' if which == 'cos' else 'cos'} 2α.")] if abs(v) <= 1],
                   f"cos α = {frac(ca)} in Quadrant {roman[qa]}. " + (f"sin 2α = 2 sin α cos α = {frac(ans)}." if which == "sin" else f"cos 2α = cos²α − sin²α = {frac(ca * ca)} − {frac(sa * sa)} = {frac(ans)}."), fmt=frac)
    if qa == 1 and qb == 1:
        raise Degenerate
    form, ans, other, name = {
        "sin+": ("sin(α + β)", sa * cb + ca * sb, sa * cb - ca * sb, "sin α cos β + cos α sin β"),
        "sin-": ("sin(α − β)", sa * cb - ca * sb, sa * cb + ca * sb, "sin α cos β − cos α sin β"),
        "cos+": ("cos(α + β)", ca * cb - sa * sb, ca * cb + sa * sb, "cos α cos β − sin α sin β"),
        "cos-": ("cos(α − β)", ca * cb + sa * sb, ca * cb - sa * sb, "cos α cos β + sin α sin β")}[kind]
    crossed = ca * cb - sa * sb if kind.startswith("sin") else sa * cb + ca * sb
    return val(rng, f"If sin α = {frac(sa)} with α in Quadrant {roman[qa]}, and cos β = {frac(cb)} with β in Quadrant {roman[qb]}, what is {form}?", ans,
               [(v, note) for v, note in [(other, "The sign between the two products is the wrong one for this identity."), (-ans, "Check the signs of the missing sine and cosine."), (sa + sb if kind.startswith("sin") else ca + cb, "The function of a sum is not the sum of the functions."), (crossed, "That is the formula for the other function."), (abs(sa * cb) + abs(ca * sb) if kind.startswith("sin") else abs(ca * cb) + abs(sa * sb), "Use the quadrants to find the signs of cos α and sin β."), (abs(sa * cb) - abs(ca * sb) if kind.startswith("sin") else abs(ca * cb) - abs(sa * sb), "Use the quadrants to find the signs of cos α and sin β."), (sa * cb, "One of the two products is missing.")] if abs(v) <= 1],
               f"The quadrants give cos α = {frac(ca)} and sin β = {frac(sb)}. Then {form} = {name} = {frac(ans)}.", fmt=frac)


def polar_rate(rng, d):
    """The average rate of change of r, and its use for an estimate."""
    a, b = rng.randint(1, 6), rng.randint(2, 8) * rng.choice([1, -1])
    fn = rng.choice(["cos", "sin"])
    C = {0: F(1), 60: F(1, 2), 90: F(0), 120: F(-1, 2), 180: F(-1), 240: F(-1, 2), 270: F(0), 300: F(1, 2), 360: F(1)}
    S = {0: F(0), 30: F(1, 2), 90: F(1), 150: F(1, 2), 180: F(0), 210: F(-1, 2), 270: F(-1), 330: F(-1, 2), 360: F(0)}
    T = C if fn == "cos" else S
    lo, hi = sorted(rng.sample(sorted(T), 2))
    r0, r1 = a + b * T[lo], a + b * T[hi]
    if r0 == r1 or hi - lo > 180:
        raise Degenerate
    w = F(hi - lo, 180)
    rate = (r1 - r0) / w
    curve = f"r = {a} {'+' if b > 0 else '−'} {abs(b)} {fn} θ"
    if rng.random() < 0.6:
        return val(rng, f"For the polar curve {curve}, what is the average rate of change of r with respect to θ from θ = {rad(lo)} to θ = {rad(hi)}?", over_pi(rate),
                   [(r1 - r0, f"That is the change in r. Divide by the change in θ, {rad(hi - lo)}."), (over_pi(-rate), "Check the order of subtraction."), (over_pi((r0 + r1) / w), "Subtract the two values of r, do not add them."), ((float(r1 - r0) * float(w) * math.pi, pi((r1 - r0) * w)), "Divide by the change in θ, do not multiply."), (over_pi((abs(r1) - abs(r0)) / w) if abs(r1) != abs(r0) else 0, "That is the rate for the distance from the pole. r itself may be negative."), (F(r0 + r1, 2), "That is the mean of the two values of r."), (over_pi(rate / 2), f"The change in θ is {rad(hi - lo)}, not {rad(2 * (hi - lo))}."), (over_pi(2 * rate), f"The change in θ is {rad(hi - lo)}, not half of that.")],
                   f"r changes from {n_(r0)} to {n_(r1)}. Dividing the change, {n_(r1 - r0)}, by {rad(hi - lo)} gives {over_pi(rate)[1]}.")
    frac_ = rng.choice([F(1, 3), F(2, 3), F(1, 4), F(3, 4)])
    x = lo + frac_ * (hi - lo)
    ans = r0 + frac_ * (r1 - r0)
    if ans.denominator > 4 or x.denominator > 1:
        raise Degenerate
    true = a + b * (math.cos if fn == "cos" else math.sin)(math.radians(float(x)))
    if abs(true - float(ans)) < 0.05:
        raise Degenerate
    return val(rng, f"For the polar curve {curve}, the average rate of change of r from θ = {rad(lo)} to θ = {rad(hi)} is used to estimate r at θ = {rad(int(x))}. What is the estimate?", ans,
               [(r1 - frac_ * (r1 - r0), "Start from the value of r at the smaller angle."), (F(r0 + r1, 2), "That is the estimate for the middle of the interval."), (r0, f"That is r at θ = {rad(lo)}."), (r1, f"That is r at θ = {rad(hi)}."), (frac_ * (r1 - r0), "That is the change in r. Add it to the starting value."), (r0 - frac_ * (r1 - r0), "Check the sign of the rate."), (a, "That is r where the trigonometric term is 0.")],
               f"r is {n_(r0)} at θ = {rad(lo)} and {n_(r1)} at θ = {rad(hi)}. θ = {rad(int(x))} is {frac(frac_)} of the way, so the estimate is {n_(r0)} + ({frac(frac_)})·{par(r1 - r0)} = {n_(ans)}.")


def polar_same_point(rng, d):
    """Negative r and extra turns: which pair names another point?"""
    R, deg = rng.randint(2, 9), rng.choice([30, 45, 60, 120, 135, 150, 210, 225, 240, 300, 315, 330])
    neg = rng.random() < 0.5
    r0 = -R if neg else R
    P = lambda r, a: f"({n_(r)}, {rad(a)})"
    same = [(-r0, deg + 180 if deg < 180 else deg - 180), (r0, deg - 360), (-r0, deg - 180 if deg < 180 else deg - 540)]
    # The three images of the point, each written in two or three ways.
    opposite = [((-r0, deg), "Changing the sign of r alone gives the point on the opposite side of the pole."), ((r0, deg + 180 if deg < 180 else deg - 180), "Changing θ by π alone gives the point on the opposite side of the pole."), ((-r0, deg - 360), "The full turn changes nothing, but the sign of r does: this is the point on the opposite side of the pole.")]
    across = [((r0, -deg), "The angles θ and −θ are reflections of each other across the polar axis."), ((-r0, 180 - deg), "This is the reflection of the point across the polar axis.")]
    side = [((r0, 180 - deg), "The angles θ and π − θ are reflections of each other across the line θ = π/2."), ((-r0, -deg), "This is the reflection of the point across the line θ = π/2.")]
    diff = [rng.choice(opposite), rng.choice(across), rng.choice(side)]
    if rng.random() < 0.5:
        right = rng.choice(same)
        return say(rng, f"Which polar coordinates name the same point as {P(r0, deg)}?", P(*right), [(P(*p), n) for p, n in diff],
                   f"Adding or subtracting 2π leaves the point unchanged, and so does changing the sign of r together with adding or subtracting π. That gives {P(*right)}.")
    right, note = rng.choice(diff)
    return say(rng, f"Which polar coordinates do NOT name the same point as {P(r0, deg)}?", P(*right), [(P(*p), "This names the same point: " + ("only full turns separate the angles." if p[0] == r0 else "the sign of r is reversed and the angle differs by an odd multiple of π.")) for p in same],
               f"The other three differ from {P(r0, deg)} by full turns, or by an odd multiple of π together with a change in the sign of r. {P(*right)} does not. {note}")


def complex_polar(rng, d):
    """A complex number from rectangular to polar form, or back."""
    deg = rng.choice([30, 45, 60, 120, 135, 150, 210, 225, 240, 300, 315, 330])
    R = rng.choice([2, 4, 6, 8, 10])
    f = lambda r, a: f"{r}cos({rad(a % 360)}) + i·{r}sin({rad(a % 360)})"
    if deg % 90 == 45:
        k = rng.randint(2, 6)
        x, y = [k * v for v in {45: (1, 1), 135: (-1, 1), 225: (-1, -1), 315: (1, -1)}[deg]]
        z = f"{n_(x)} {'+' if y > 0 else '−'} {'' if abs(y) == 1 else abs(y)}i"
        Rt = surd(k, 2)[1]
        g = lambda r, a: f"{r}·cos({rad(a % 360)}) + i·{r}·sin({rad(a % 360)})"
        wrong = [(g(Rt, deg + 180), "This point is in the opposite quadrant. The tangent of its angle is the same, but both signs are wrong."), (g(str(k), deg), "r is √(a² + b²), the distance from the origin to the point (a, b)."), (g(Rt, 360 - deg), "This number has the opposite imaginary part."), (g(str(2 * k), deg), "r is √(a² + b²), not a + b.")]
        return say(rng, f"Which is a polar form of the complex number {z}?", g(Rt, deg), wrong,
                   f"The distance from the origin is r = √({x * x} + {y * y}) = {Rt}. The point ({n_(x)}, {n_(y)}) is in Quadrant {['I', 'II', 'III', 'IV'][deg // 90]}, so the angle is {rad(deg)}.")
    X, Y = cos_exact(deg, R)[1], sin_exact(deg, R)[1]
    y = Y.lstrip("−")
    z = f"{X} {'−' if Y.startswith('−') else '+'} {'' if y == '1' else y}i"
    swap = {30: 60, 60: 30, 120: 150, 150: 120, 210: 240, 240: 210, 300: 330, 330: 300}[deg]
    return say(rng, f"Which is a polar form of the complex number {z}?", f(R, deg),
               [(f(R, deg + 180), "This point is in the opposite quadrant. The tangent of its angle is the same, but both signs are wrong."), (f(R, swap), "The real part belongs to the cosine and the imaginary part to the sine."), (f(R, 360 - deg), "This number has the opposite imaginary part."), (f(R // 2 if R > 2 else 4, deg), "r is √(a² + b²), the distance from the origin to the point (a, b).")],
               f"The distance from the origin is r = {R}. cos θ = {cos_exact(deg)[1]} and sin θ = {sin_exact(deg)[1]}, so the angle is {rad(deg)}.")


# =========================================================================== the three courses

_AB = [
    ("limits_estimating", lim_compose), ("limits_estimating", lim_make_exist), ("limits_algebraic", lim_unknowns),
    ("continuity", ivt_functions), ("continuity", ivt_count), ("continuity", cont_parameters),
    ("limits_infinity", rational_features), ("limits_infinity", two_asymptotes),
    ("derivative_definition", diff_parameters), ("derivative_definition", derivative_limits),
    ("derivative_rules", tangent_parameters), ("derivative_rules", rules_backward),
    ("chain_rule", chain_table), ("chain_rule", chain_parameters),
    ("implicit_inverse", implicit_tangents), ("implicit_inverse", implicit_second), ("implicit_inverse", inverse_linear),
    ("motion_rates", speeding_up), ("motion_rates", total_distance), ("motion_rates", derivative_meaning),
    ("related_rates", cone_rates), ("related_rates", mixed_rates),
    ("linearization_lhopital", linear_bound), ("linearization_lhopital", lhopital_choice),
    ("mvt_extrema", mvt_functions), ("mvt_extrema", theorem_statements), ("mvt_extrema", slope_bounds),
    ("curve_analysis", relative_extreme_line), ("curve_analysis", shape_parameters), ("curve_analysis", optimization_context),
    ("riemann_accumulation", riemann_context), ("riemann_accumulation", riemann_limit),
    ("fundamental_theorem", ftc_backward), ("substitution", substitution_backward), ("substitution", antiderivative_forms),
    ("slope_fields_modeling", de_concavity), ("slope_fields_modeling", de_from_words),
    ("separable_equations", separable_value), ("separable_equations", cooling_ratio),
    ("average_value_motion", accumulation_extreme), ("average_value_motion", integral_meaning), ("average_value_motion", average_backward),
    ("integral_area_volume", volume_setup), ("integral_area_volume", area_parameters),
]
# Two of each in Units 5, 6 and 8, the heavy sections of the AB exam, and of the families with the most structures.
_TWICE = {lim_unknowns, derivative_limits, tangent_parameters, chain_table, mixed_rates, theorem_statements, mvt_functions, relative_extreme_line, shape_parameters, optimization_context, riemann_context, riemann_limit,
          accumulation_extreme, volume_setup, area_parameters, separable_value, substitution_backward, average_backward, de_from_words, lhopital_choice, cone_rates, antiderivative_forms, chain_parameters, integral_meaning}
hard("apcalcab", *[(s, f, 4 if f is ftc_backward else 2 if f in _TWICE else 1) for s, f in _AB])

# BC gives the shared units fewer, so that its own units (6 to 10) have about half.
_BC_SKIP = {cont_parameters, rational_features, rules_backward, chain_parameters, total_distance, slope_bounds, cooling_ratio}
_BC_TWICE = {lim_unknowns, two_asymptotes, tangent_parameters, chain_table, ftc_backward, separable_value}
hard("apcalcbc", *[(s, f, 2 if f in _BC_TWICE else 1) for s, f in _AB if f not in _BC_SKIP],
     ("integration_techniques", parts_table, 1), ("integration_techniques", improper_parameters, 2), ("integration_techniques", partial_fractions, 1),
     ("euler_logistic_arc", euler_backward, 2), ("euler_logistic_arc", logistic_reasoning, 2), ("euler_logistic_arc", arc_recognize, 1),
     ("parametric_vector", parametric_second, 3), ("parametric_vector", plane_motion, 3),
     ("polar_calculus", polar_slope, 3), ("polar_calculus", polar_region, 2), ("polar_calculus", polar_distance, 1),
     ("series_convergence", series_by_comparison, 1), ("series_convergence", series_by_ratio, 1), ("series_convergence", series_by_terms, 1), ("series_convergence", converge_parameters, 3), ("series_convergence", series_values, 2),
     ("power_series", taylor_center, 3), ("power_series", lagrange_bound, 2), ("power_series", interval_endpoints, 2), ("power_series", series_manipulation, 2))

hard("apprecalc",
     ("rates_of_change", rate_of_rates, 2), ("rates_of_change", aroc_context, 2),
     ("polynomials", polynomial_zeros, 2), ("polynomials", polynomial_unknown, 2),
     ("function_models", transform_feature, 2), ("function_models", model_choice, 2), ("function_models", piecewise_model, 1),
     ("rational_asymptotes", slant_asymptote, 2), ("rational_asymptotes", rational_features, 1), ("rational_asymptotes", mixture_model, 2),
     ("rational_zeros", rational_inequality, 2), ("rational_zeros", rational_parameters, 2),
     ("sequences", sequences_meet, 2), ("sequences", sequence_formula, 2),
     ("exponential", growth_period, 2), ("exponential", exponential_shifted, 1), ("exponential", exponential_shift_scale, 1),
     ("logarithms", log_scaling, 2), ("logarithms", log_rewrite, 1), ("logarithms", log_equation, 2),
     ("function_composition_inverses", composition_backward, 2), ("function_composition_inverses", inverse_context, 2), ("function_composition_inverses", composition_domain, 1),
     ("exp_log_models", semilog_line, 2), ("exp_log_models", exp_log_inequality, 2), ("exp_log_models", model_residual, 1),
     ("unit_circle_trig", circle_symmetry, 2), ("unit_circle_trig", arc_walk, 2),
     ("sinusoidal_functions", sinusoid_context, 2), ("sinusoidal_functions", sinusoid_shape, 2), ("sinusoidal_functions", periodic_table, 2),
     ("inverse_trig_equations", trig_inequality, 2), ("inverse_trig_equations", inverse_trig_range, 2), ("inverse_trig_equations", time_above, 1),
     ("trig_identities", identity_equation, 2), ("trig_identities", angle_sum, 2),
     ("polar_functions", polar_rate, 2), ("polar_functions", polar_distance, 2), ("polar_functions", polar_same_point, 1), ("polar_functions", complex_polar, 1))
