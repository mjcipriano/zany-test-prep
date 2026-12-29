"""Advanced Math families of the hard SAT-suite questions. See hard_sat.py."""
from __future__ import annotations

import math
from fractions import Fraction as F

from .ap_core import coef, table
from .hard_sat_algebra import WORD, dec, need, number, nz, par, percent, quad, shift, show, words
from .math_gen import NAMES, _lin as lin, _pm as pm


# ------------------------------------------------------------------- functions

def fn_moved(rng, d):
    form = rng.choice(("point", "rule", "zeros"))
    side = lambda h: f"{abs(h)} unit{'s' if abs(h) > 1 else ''} to the {'left' if h > 0 else 'right'}"
    if form == "point":
        p, q, a, h, k = nz(rng, -7, 9), nz(rng, -7, 9), rng.choice((2, 3, 4, -2, -3)), nz(rng, -5, 6), nz(rng, -9, 9)
        pt = lambda x, y: f"({show(x)}, {show(y)})"
        return words(rng, f"In the xy-plane, the point {pt(p, q)} lies on the graph of y = f(x). Which point must lie on the graph of y = {show(a)}f(x {pm(h)}) {pm(k)}?", pt(p - h, a * q + k),
                     [(pt(p + h, a * q + k), f"Solve x {pm(h)} = {show(p)} to find the x-coordinate."), (pt(p - h, a * (q + k)), f"Multiply by {show(a)} first, then add {show(k)}."), (pt(p + h, q + k), f"The y-coordinate is multiplied by {show(a)}, and the x-coordinate moves the other way."), (pt(a * p - h, q + k), f"The {show(a)} multiplies the output, not the input."), (pt(p - h, q + k), f"The y-coordinate is multiplied by {show(a)} as well.")],
                     f"The value f({show(p)}) = {show(q)} is used when x {pm(h)} = {show(p)}, so x = {show(p - h)}. Then y = {show(a)} × {par(q)} {pm(k)} = {show(a * q + k)}.")
    if form == "rule":
        b, c, h, k = 2 * nz(rng, -5, 5), nz(rng, -12, 12), nz(rng, -5, 5), nz(rng, -9, 9)
        f = lambda s, t: f"g(x) = {quad(1, b + 2 * s, s * s + b * s + c + t)}"
        need(b + h and b + 2 * h and b - 2 * h)
        return words(rng, f"The function f is defined by f(x) = {quad(1, b, c)}. In the xy-plane, the graph of y = g(x) is the graph of y = f(x) translated {side(h)} and {abs(k)} unit{'s' if abs(k) > 1 else ''} {'up' if k > 0 else 'down'}. Which equation defines g?", f(h, k),
                     [(f(-h, k), f"This moves the graph {side(-h)}."), (f(h, -k), f"This moves the graph {'down' if k > 0 else 'up'}."), (f"g(x) = {quad(1, b, c + h * h + b * h + k)}", f"Squaring x {pm(h)} gives a middle term as well."), (f"g(x) = {quad(1, b + h, c + b * h + k)}", f"The square of x {pm(h)} is x² {pm(2 * h)}x + {h * h}.")],
                     f"The move {side(h)} replaces x with x {pm(h)}, and the move {'up' if k > 0 else 'down'} adds {show(k)}. So g(x) = (x {pm(h)})² {'+' if b > 0 else '−'} {abs(b)}(x {pm(h)}) {pm(c)} {pm(k)}, which expands to {f(h, k)[7:]}.")
    s1, s2, h = nz(rng, -9, 6), nz(rng, -5, 12), nz(rng, -6, 7)
    total = s1 + s2 - 2 * h
    need(s1 < s2 and s1 + s2 and total)
    return number(rng, f"In the xy-plane, the graph of y = f(x) crosses the x-axis at exactly two points, where x = {show(s1)} and x = {show(s2)}. The function g is defined by g(x) = f(x {pm(h)}). What is the sum of the x-coordinates of the points where the graph of y = g(x) crosses the x-axis?", total,
                  [(s1 + s2 + 2 * h, f"The graph of g is the graph of f moved {side(h)}, not the other way."), (s1 + s2, "This is the sum for f, before the graph is moved."), (s1 + s2 - h, "Both points move, not just one."), (s1 + s2 + h, "Both points move, and they move the other way."), ((s1 - h) * (s2 - h), "This is the product of the two x-coordinates.")],
                  f"g(x) = 0 when x {pm(h)} is {show(s1)} or {show(s2)}, so x is {show(s1 - h)} or {show(s2 - h)}. The sum is {show(s1 - h)} + {par(s2 - h)} = {show(total)}.")


def fn_rule(rng, d):
    a, b, n = rng.choice((-5, -4, -3, 2, 3, 4, 5, 6, 7)), nz(rng, -12, 12), nz(rng, -8, 12)
    if rng.random() < 0.5:
        h = nz(rng, -6, 7)
        val = a * (n - h) + b
        need(n != h and val)
        return number(rng, f"For the function f, f(x {pm(h)}) = {lin(a, b)} for all values of x. What is the value of f({show(n)})?", val,
                      [(a * n + b, f"This puts {show(n)} in for x, which gives f({show(n + h)})."), (a * (n + h) + b, f"Solve x {pm(h)} = {show(n)} by {'subtracting' if h > 0 else 'adding'} {abs(h)}."), (a * n + b - h, f"The {abs(h)} changes the input, so its effect is multiplied by {show(a)}."), (a * n + b + h, f"The {abs(h)} changes the input, not the output."), (n - h, "This is the value of x to use, not the value of f.")],
                      f"The input is {show(n)} when x {pm(h)} = {show(n)}, so x = {show(n - h)}. Then f({show(n)}) = {show(a)} × {par(n - h)} {pm(b)} = {show(val)}.")
    c, n = rng.choice((2, 3, 4, 5)), nz(rng, -6, 7)
    val = a * n + b
    need(val and abs(n) > 1)
    return number(rng, f"For the function f, f({c}x) = {lin(a, b)} for all values of x. What is the value of f({show(c * n)})?", val,
                  [(a * c * n + b, f"This puts {show(c * n)} in for x, which gives f({show(c * c * n)})."), (c * val, f"The {c} belongs to the input; the output is not multiplied by it."), (a * n - b, f"The {abs(b)} has the wrong sign."), (a * c * c * n + b, f"Divide the input by {c}; do not multiply by it."), (n, "This is the value of x to use, not the value of f.")],
                  f"The input is {show(c * n)} when {c}x = {show(c * n)}, so x = {show(n)}. Then f({show(c * n)}) = {show(a)} × {par(n)} {pm(b)} = {show(val)}.")


def fn_twice(rng, d):
    a, b, n = rng.choice((2, 3, 4, 5)), nz(rng, -7, 9), nz(rng, -5, 8)
    val, k = a * n + b, a * b + b
    need(val)
    return number(rng, f"The function f is defined by f(x) = ax + b, where a and b are constants and a > 0. For all values of x, f(f(x)) = {lin(a * a, k)}. What is the value of f({show(n)})?", val,
                  [(a * a * n + k, f"This is f(f({show(n)}))."), (a * n + k, f"The constant {show(k)} is ab + b, not b."), (F(a * a * n + k, a), "Applying f twice is not the same as multiplying by a."), (a * n - b, "Check the sign of b."), (a * n + F(k, a), "The constant is ab + b, so divide it by a + 1.")],
                  f"f(f(x)) = a(ax + b) + b, which is a²x + ab + b. Since a² is {a * a} and a > 0, a = {a}. Then {a}b + b = {show(k)} gives b = {show(b)}, and f({show(n)}) = {a} × {par(n)} {pm(b)} = {show(val)}.")


def fn_linear(rng, d):
    s, u, w = nz(rng, -6, 7), rng.randint(2, 5), rng.randint(6, 11)
    if rng.random() < 0.6:
        p = nz(rng, -20, 40)
        z = -rng.randint(1, 4) if rng.random() < 0.4 else w
        val = p + s * z
        need(val and p + s * u)
        stim = table("Values of a linear function f, where k is a constant", ["x", "f(x)"], [["k", show(p)], [f"k + {u}", show(p + s * u)]])
        return number(rng, f"The table shows two values of the linear function f, where k is a constant. What is the value of f(k {pm(z)})?", val,
                      [(p + s * u + s * z, f"This starts from f(k + {u}) instead of f(k)."), (p - s * z, f"The function {'rises' if s > 0 else 'falls'} as x grows, and this goes the other way."), (p + z, f"The function changes by {show(s)} for each 1 in x, not by 1."), (p + s * u * z, f"The change of {show(s * u)} is for {u} units of x, not for 1."), (s * z, "This is the change from f(k), not the value of f."), (p + s * (z - u), f"The table gives f(k) = {show(p)}, so there is no need to go back {u} first.")],
                      f"The function changes by {show(s * u)} over {u}, or {show(s)} for each 1. From k to k {pm(z)} it changes by {show(s)} × {par(z)} = {show(s * z)}, so f(k {pm(z)}) = {show(p)} + {par(s * z)} = {show(val)}.", stim=stim)
    a, c = rng.randint(-5, 9), rng.randint(-6, 20)
    b, e = a - u, c - w
    need(abs(s) > 1)
    return number(rng, f"For the linear function h, h({show(a)}) − h({show(b)}) = {show(s * u)}. What is the value of h({show(c)}) − h({show(e)})?", s * w,
                  [(s * u, "The two pairs of inputs are not the same distance apart."), (s, "This is the slope of the graph of h."), (s * u + w - u, f"Each 1 in x changes h by {show(s)}, not by 1."), (-s * w, "Check the order of the subtraction."), (s * c, "Only the difference of the inputs matters."), (s * (w + 1), f"The inputs are {w} apart, not {w + 1}."), (s * u * w, f"The change of {show(s * u)} is for {u} units of x, not for 1.")],
                  f"The inputs {show(a)} and {show(b)} are {u} apart, so h changes by {show(s * u)}/{u} = {show(s)} for each 1. The inputs {show(c)} and {show(e)} are {w} apart, so the difference is {show(s)} × {w} = {show(s * w)}.")


# ------------------------------------------------------------------- quadratics

def qu_solutions(rng, d):
    form = rng.choice(("one", "none", "touch", "two"))
    if form == "one":
        w, u, v, neg = rng.choice((1, 1, 2, 3)), rng.randint(1, 7), rng.randint(2, 9), rng.random() < 0.5
        need(u != v)
        a, c, k = w * u * u, w * v * v, 2 * w * u * v
        return number(rng, f"{coef(a, 'x²')} {'−' if neg else '+'} kx + {c} = 0\nIn the given equation, k is a positive constant. The equation has exactly one real solution. What is the value of k?", k,
                      [(F(k, 2), "The middle term of a perfect square is doubled."), (k * k, "This is the value of k². Take its square root."), (2 * k, "The discriminant is k² − 4ac, and the square root of 4 is 2, not 4."), (a + c, "The first and last coefficients are multiplied, not added."), (2 * c, "This leaves the leading coefficient out of the discriminant.")],
                      f"One real solution means that the discriminant is 0: k² − 4({a})({c}) = 0. So k² is {k * k} and, since k is positive, k = {k}.", pos=True)
    if form == "none":
        a, b = rng.randint(1, 5), rng.choice((-1, 1)) * rng.randint(3, 15)
        edge = F(b * b, 4 * a)
        k = math.floor(edge) + 1
        return number(rng, f"In the equation {coef(a, 'x²')} {'+' if b > 0 else '−'} {abs(b)}x + k = 0, k is an integer constant. The equation has no real solution. What is the least possible value of k?", k,
                      [(k - 1, f"At this value the discriminant is {show(b * b - 4 * a * (k - 1))}, which is not negative."), (b * b + 1, "This leaves the 4a out of the discriminant."), (k + 1, "The integer before this one works too."), (b * b // 4 + 1, "This leaves the leading coefficient out of the discriminant."), (b * b // (2 * a) + 1, "The discriminant is b² − 4ac, not b² − 2ac."), (k - 2, "The discriminant is positive at this value."), (b * b // (4 * a * 2) + 1, "This doubles the 4ac in the discriminant.")],
                      f"No real solution means that {b * b} − 4({a})k < 0, so k > {b * b}/{4 * a}, which is {'exactly' if (edge * 100).denominator == 1 else 'about'} {dec(round(float(edge), 2))}. The least integer that is greater is {k}.")
    if form == "touch":
        a, h, c = rng.choice((-3, -2, 1, 2, 3)), nz(rng, -6, 6), nz(rng, -15, 20)
        k = c - a * h * h
        need(k)
        return number(rng, f"In the xy-plane, the line y = k, where k is a constant, meets the graph of y = {quad(a, -2 * a * h, c)} at exactly one point. What is the value of k?", k,
                      [(h, "This is the x-coordinate of the point where they meet."), (c, "This is the y-intercept of the graph."), (c + a * h * h, "Check the sign when completing the square."), (c - h * h, f"The {show(a)} multiplies the square as well."), (c - 4 * a * h * h, "Halve the coefficient of x before squaring it."), (c + 3 * a * h * h, "This uses the opposite of the x-coordinate of the vertex.")],
                      f"A horizontal line meets a parabola exactly once only at the vertex, where x = {show(h)}. There y = {show(a)} × {h * h} {pm(-2 * a * h)} × {par(h)} {pm(c)} = {show(k)}, so k = {show(k)}.")
    c, b = rng.randint(1, 5), rng.randint(5, 16)
    edge = F(b * b, 4 * c)
    k = math.ceil(edge) - 1
    need(k > 2)
    return number(rng, f"In the equation kx² − {b}x + {c} = 0, k is a positive integer constant. The equation has two distinct real solutions. What is the greatest possible value of k?", k,
                  [(k + 1, f"At this value the discriminant is {show(b * b - 4 * c * (k + 1))}, which is not positive."), (k - 1, "The next integer works too."), (b * b - 1, "This leaves the 4c out of the discriminant."), (math.ceil(F(b * b, 4)) - 1, "This leaves the constant term out of the discriminant."), (math.ceil(F(b * b, 2 * c)) - 1, "The discriminant is b² − 4ac, not b² − 2ac."), (math.ceil(F(b * b, 8 * c)) - 1, "This doubles the 4ac in the discriminant.")],
                  f"Two real solutions need {b * b} − 4({c})k > 0, so k < {b * b}/{4 * c}, which is {'exactly' if (edge * 100).denominator == 1 else 'about'} {dec(round(float(edge), 2))}. The greatest integer that is less is {k}.", pos=True)


def qu_form(rng, d):
    a, s1, s2 = rng.choice((1, 1, 2, 3, -1, -2)), nz(rng, -7, 7), nz(rng, -5, 9)
    need(s1 < s2 and (s1 + s2) % 2 == 0 and s1 + s2)
    if rng.random() < 0.5:
        s1, s2 = s2, s1
    h, k, b, c = (s1 + s2) // 2, -a * ((s2 - s1) // 2) ** 2, -a * (s1 + s2), a * s1 * s2
    lead = {1: "", -1: "−"}.get(a, show(a))
    tail = a * (s1 - s2)
    forms = {"vertex": f"f(x) = {lead}({shift(h)})² {pm(k)}", "zeros": f"f(x) = {lead}({shift(s1)})({shift(s2)})", "start": f"f(x) = {coef(a, 'x')}({shift(s1 + s2)}) {pm(c)}",
             "mixed": f"f(x) = {lead}({shift(s1)})² {pm(tail)}({shift(s1)})"}
    asks = {"vertex": f"the {'minimum' if a > 0 else 'maximum'} value of f", "zeros": "the x-coordinates of both x-intercepts of the graph of y = f(x)", "start": "the y-coordinate of the y-intercept of the graph of y = f(x)"}
    notes = {"vertex": f"This form shows the vertex, ({show(h)}, {show(k)}).", "zeros": f"This form shows where the graph crosses the x-axis, at {show(s1)} and {show(s2)}.", "start": f"This form shows the value of f at x = 0, which is {show(c)}.", "mixed": f"This form shows only that f({show(s1)}) is 0."}
    want = rng.choice(list(asks))
    why = {"vertex": f"The square ({shift(h)})² is never negative and is 0 at x = {show(h)}, so f has its {'minimum' if a > 0 else 'maximum'} there. The constant in this form, {show(k)}, is that value.",
           "zeros": f"A product is 0 when one of its factors is 0. The two factors show the zeros, {show(s1)} and {show(s2)}.", "start": f"At x = 0 the first term is 0, so the constant in this form, {show(c)}, is the value f(0)."}
    return words(rng, f"The function f is defined by f(x) = {quad(a, b, c)}. Each choice is an equivalent form of f. Which one displays {asks[want]} as {'constants or coefficients' if want == 'zeros' else 'a constant or coefficient'}?",
                 forms[want], [(forms[q], notes[q]) for q in forms if q != want], why[want])


def qu_roots(rng, d):
    form = rng.choice(("other", "b"))
    a, s, t = rng.choice((1, 1, 2, 3, 4)), nz(rng, -9, 9), nz(rng, -9, 12)
    need(s != t and s != -t and abs(s) > 1)
    b, c = -a * (s + t), a * s * t
    if form == "other":
        return number(rng, f"In the equation {coef(a, 'x²')} {'+' if b > 0 else '−'} {coef(abs(b), 'x')} + k = 0, k is a constant. One solution to the equation is x = {show(s)}. What is the other solution?", t,
                      [(-t, "Check the sign: the two solutions add to −b/a."), (c, "This is the value of k."), (-b - s, "The solutions add to −b/a. This leaves out the division by a."), (s + t, "This is the sum of the two solutions."), (-(s + t) - s, "The sum of the solutions has the wrong sign here."), (F(c, s), "This is k divided by the known solution. Divide by the leading coefficient as well.")],
                      f"The solutions add to {show(s + t) if a == 1 else f'{show(-b)}/{a} = {show(s + t)}'}. The other one is {show(s + t)} − {par(s)} = {show(t)}.")
    return number(rng, f"In the equation {coef(a, 'x²')} + bx {pm(c)} = 0, b is a constant. One solution to the equation is x = {show(s)}. What is the value of b?", b,
                  [(-b, "Check the sign when solving for b."), (t, "This is the other solution."), (s + t, "This is the sum of the solutions."), (F(c - a * s * s, s), f"The {show(abs(c))} has the wrong sign."), (F(-(s * s + c), s), f"Multiply the square by {a}."), (-(a * s * s + c), f"Divide by {show(s)} at the end.")],
                  f"Put {show(s)} in for x: {f'{a} × ' if a > 1 else ''}{s * s} {'+' if s > 0 else '−'} {abs(s)}b {pm(c)} = 0. So {show(s)}b = {show(-(a * s * s + c))} and b = {show(b)}.")


def qu_formula(rng, d):
    a, b, c = rng.randint(1, 5), rng.choice((-1, 1)) * rng.randint(3, 13), nz(rng, -7, 7)
    k = b * b - 4 * a * c
    need(k > 0 and math.isqrt(k) ** 2 != k)
    return number(rng, f"The solutions to the equation {quad(a, b, c)} = 0 can be written as ({show(-b)} ± √k)/{2 * a}, where k is a constant. What is the value of k?", k,
                  [(b * b + 4 * a * c, "Check the sign of 4ac."), (b * b, "This leaves out 4ac."), (b * b - a * c, "This leaves out the 4 in 4ac."), (b * b - 2 * a * c, "The product ac is multiplied by 4, not 2."), (abs(b) - 4 * a * c, f"Square the {abs(b)}."), (4 * k, "This is four times the quantity under the root.")],
                  f"By the quadratic formula, the quantity under the root is b² − 4ac = {b * b} − 4 × {a} × {par(c)} = {show(k)}.", pos=True)


def qu_symmetry(rng, d):
    a, h, w = rng.choice((-3, -2, -1, 1, 2, 3)), nz(rng, -6, 9), rng.randint(2, 5)
    if rng.random() < 0.6:
        k, u = nz(rng, -15, 15), h + rng.choice((-1, 1)) * rng.choice([v for v in range(1, 7) if v != w])
        v, val, e = a * w * w + k, a * (u - h) ** 2 + k, abs(u - h)
        p, q, end = h - w, h + w, "minimum" if a > 0 else "maximum"
        need(v and val)
        return number(rng, f"The function f is quadratic, and f({show(p)}) = f({show(q)}) = {show(v)}. The {end} value of f is {show(k)}. What is the value of f({show(u)})?", val,
                      [(k - a * e * e, f"The function has a {end}, so its graph opens {'upward' if a > 0 else 'downward'}."), (a * e * e, f"This leaves out the {end} value, {show(k)}."), ((-e * e if a < 0 else e * e) + k, f"The square is multiplied by {show(a)}."), (a * e * w + k, "The change grows with the square of the distance from the axis of symmetry."), (a * e + k, "Square the distance from the axis of symmetry."), (v + a * (e - w), "The graph of f is not a straight line.")],
                      f"By symmetry the vertex is midway between {show(p)} and {show(q)}, at x = {show(h)}, so f(x) = a({shift(h)})² {pm(k)}. From f({show(q)}) = {show(v)}, {w * w}a = {show(v - k)} and a = {show(a)}. Then f({show(u)}) = {show(a)} × {e * e} {pm(k)} = {show(val)}.")
    k, s = -a * w * w, h + w * rng.choice((1, -1))
    y0 = a * h * h + k
    need(y0 and s and y0 != k)
    return number(rng, f"In the xy-plane, a parabola has its vertex at ({show(h)}, {show(k)}) and crosses the x-axis at x = {show(s)}. The parabola is the graph of a quadratic function. What is the y-coordinate of the point where it crosses the y-axis?", y0,
                  [(k, "This is the y-coordinate of the vertex."), (a * h * h, f"This leaves out the {show(k)} from the vertex."), (-a * h * h + k, "Check which way the parabola opens."), (2 * h - s, "This is the other x-intercept."), (h * h + k, "This leaves out the number that multiplies the square."), (-y0, "Check the signs when putting 0 in for x.")],
                  f"The equation is y = a({shift(h)})² {pm(k)}. At x = {show(s)}, {w * w}a {pm(k)} = 0, so a = {show(a)}. At x = 0, y = {show(a)} × {h * h} {pm(k)} = {show(y0)}.")


# ------------------------------------------------------------------- exponents and radicals

def ex_linked(rng, d):
    base = rng.choice((2, 2, 3, 5))
    p, q = rng.sample((1, 2, 3, 4, 5) if base == 2 else (1, 2, 3), 2)
    n, plus = rng.randint(2, {2: 7, 3: 4, 5: 3}[base]), rng.random() < 0.5
    left = f"{coef(p, 'a')} {'+' if plus else '−'} {coef(q, 'b')}"
    P, Q, val = base ** p, base ** q, base ** n
    return number(rng, f"If {left} = {n}, what is the value of {P}^a · {Q}^b?" if plus else f"If {left} = {n}, what is the value of {P}^a/{Q}^b?", val,
                  [(base * n, f"This multiplies {base} by {n}; {n} is an exponent."), (base ** (n + 1), "This has one factor too many."), (base ** (n - 1), "This has one factor too few."), (P * n, f"Write {P} as a power of {base} before combining."), (n ** base, "The base and the exponent are swapped."), (P * Q if plus else F(P, Q), "This leaves the exponents out."), (n, "This is the exponent.")],
                  f"Write both as powers of {base}: " + " and ".join(f"{base ** r}^{v} is {base}^({r}{v})" for r, v in ((p, "a"), (q, "b")) if r > 1) + f". The expression is {base}^({left}), which is {base}^{n} = {val:,}.", pos=True)


def ex_solve(rng, d):
    if rng.random() < 0.55:
        base = rng.choice((2, 3, 5))
        p, q = rng.sample((1, 2, 3, 4) if base < 5 else (1, 2, 3), 2)
        a, b = nz(rng, -7, 7), nz(rng, -7, 7)
        x = F(q * b - p * a, p - q)
        need(x.denominator == 1 and x and a != b and math.gcd(p, q) == 1)
        side = lambda k, c: f"{k}({lin(1, c)})" if k > 1 else lin(1, c)
        return number(rng, f"If {base ** p}^(x {pm(a)}) = {base ** q}^(x {pm(b)}), what is the value of x?", x,
                      [(-x, "Check the signs when collecting the terms."), (F(b - a, p - q), f"Multiply the constants by {p} and {q} as well."), (F(q * b - p * a, p + q), "Subtract the terms with x; do not add them."), (q * b - p * a, "Divide by the coefficient of x at the end."), (F(p * b - q * a, p - q), "Each exponent is multiplied by the power that belongs to its own base."), (b - a, "The bases are different, so the exponents are not simply equal.")],
                      f"Write both sides as powers of {base}: {side(p, a)} = {side(q, b)}. Collecting terms gives " + (f"x = {show(x)}." if p - q == 1 else f"{coef(p - q, 'x')} = {show(q * b - p * a)}, so x = {show(x)}."))
    base = rng.choice((2, 3, 4, 5))
    j = rng.choice((1, 2)) if base == 2 else 1
    copies, p, q = base ** j, rng.choice((2, 3)) if base < 4 else 2, rng.randint(3, 9)
    x = p * q - j
    return number(rng, f"If {' + '.join([f'{base}^x'] * copies)} = {base ** p}^{q}, what is the value of x?", x,
                  [(p * q, f"The sum of {copies} equal powers is {copies} times one of them, and that factor raises the exponent."), (q, f"Write {base ** p} as a power of {base} first."), (F(p * q, copies), f"Adding {copies} equal powers does not multiply the exponent by {copies}."), (x - 1, "This takes one too many from the exponent."), (p * q + j, f"The factor {copies} is on the left, so its exponent is subtracted."), (q - j, f"Multiply {q} by {p}, since {base ** p} is {base}^{p}.")],
                  f"The left side is {copies} times {base}^x, which is {base}^(x + {j}). The right side is {base}^{p * q}, since {base ** p} is {base}^{p}. So x + {j} = {p * q} and x = {x}.", pos=True)


ROOTS = {2: "√", 3: "∛", 4: "∜"}
_ORD = {2: "square", 3: "cube", 4: "fourth", 5: "fifth"}


def ex_rational(rng, d):
    if rng.random() < 0.55:
        n1, n2 = rng.sample((2, 3, 4), 2)
        a, b, times = rng.randint(1, 9), rng.randint(1, 9), rng.random() < 0.6
        sgn = 1 if times else -1
        k = F(a, n1) + sgn * F(b, n2)
        need(a % n1 and b % n2 and math.gcd(a, n1) == 1 and math.gcd(b, n2) == 1 and k and k.denominator > 1)
        root = lambda n, e: f"{ROOTS[n]}x" if e == 1 else f"{ROOTS[n]}(x^{e})"
        expr = f"{root(n1, a)} · {root(n2, b)}" if times else f"{root(n1, a)}/{root(n2, b)}"
        wrong = [(F(n1, a) + sgn * F(n2, b), "The root goes in the denominator of the exponent."), (F(a + sgn * b, n1 + n2), "The fractions need a common denominator."), (F(a * b, n1 * n2), "The exponents are not multiplied here."), (a + sgn * b, "This leaves out the roots."), (F(a, n1) - sgn * F(b, n2), "Exponents are added in a product and subtracted in a quotient."), (F(a + sgn * b, n1 * n2), "The numerators have to be changed to the common denominator too.")]
        return number(rng, f"The expression {expr} is equivalent to x^k for all x > 1, where k is a constant. What is the value of k?", k, [w for w in wrong if w[0]],
                      f"The first root is x^({a}/{n1}) and the second is x^({b}/{n2}). {'Multiplying adds' if times else 'Dividing subtracts'} the exponents: {a}/{n1} {'+' if times else '−'} {b}/{n2} = {show(k)}.")
    r, n = rng.choice([(2, 4), (3, 4), (2, 5), (2, 3), (3, 3), (4, 3), (5, 3), (3, 2), (5, 2), (4, 2)])
    p, times = rng.choice((2, 3, 4)), rng.randint(1, 4)
    need(math.gcd(p, n) == 1 and p != n and r ** p <= 125)
    c, e, C, E = r ** n, n * times, r ** p, times * p
    return number(rng, f"For all x > 0, ({c}x^{e})^({p}/{n}) is equivalent to ax^b, where a and b are constants. What is the value of a + b?", C + E,
                  [(F(c * p, n) + E, f"Raise {c} to the power {p}/{n}; do not multiply by it."), (C + e, f"Multiply the exponent {e} by {p}/{n}."), (r + E, f"The {_ORD[n]} root of {c} is {r}. Raise it to the power {p} as well."), (C * E, "This is the product of a and b."), (c + E, f"The {c} is raised to the power {p}/{n} too."), (C + e + p, "Exponents are multiplied when a power is raised to a power.")],
                  f"The {_ORD[n]} root of {c} is {r}, and {r}^{p} = {C}. The new exponent is {e} × {p}/{n} = {E}. So a is {C}, b is {E}, and a + b = {C + E}.", pos=True)


def ex_radical(rng, d):
    r = rng.choice((2, 3, 5, 6, 7))
    if rng.random() < 0.55:
        u, v, w = rng.randint(2, 7), rng.randint(2, 7), rng.randint(2, 5)
        k = w * u - v
        need(u != v and k > 1)
        A, B = u * u * r, v * v * r
        return number(rng, f"The expression {w}√{A} − √{B} is equivalent to k√{r}, where k is a constant. What is the value of k?", k,
                      [(u - v, f"The {w} multiplies the first root."), (w * u * u - v * v, "Take the square root of the factor that comes out."), (w * (u - v), f"This multiplies √{B} by {w} as well."), (w * u + v, "The second root is subtracted."), (w + u - v, f"The {u} that comes out of the root is multiplied by {w}, not added to it."), (w * u, "This leaves out the second root.")],
                      f"√{A} is {u}√{r} and √{B} is {v}√{r}. So k = {w} × {u} − {v} = {k}.", pos=True)
    u, v, plus = rng.randint(1, 4), rng.randint(2, 6), rng.random() < 0.6
    need(u < v)
    A, B = u * u * r, v * v * r
    n = v + u if plus else v - u
    mul = lambda k: coef(k, f"√{r}")
    return number(rng, f"What is the value of (√{B} {'+' if plus else '−'} √{A})²?", r * n * n,
                  [(A + B, "Squaring a sum or a difference gives a middle term as well."), (B - A, "This is the difference of the squares."), (r * (2 * v - n) ** 2, "Check the sign of the middle term."), (A + B + (1 if plus else -1) * r * u * v, "The middle term is twice the product of the roots."), (n * n, f"The common factor √{r} is squared too.")],
                  f"√{B} is {mul(v)}{f' and √{A} is {mul(u)}' if u > 1 else ''}, so the expression in parentheses is {mul(n)}. Its square is {n * n} × {r} = {r * n * n}.", pos=True)


# ------------------------------------------------------------------- polynomials

def po_match(rng, d):
    form = rng.choice(("square", "linear", "either"))
    if form == "square":
        b, c = nz(rng, -9, 9), nz(rng, -15, 20)
        val = c - b * b
        need(abs(b) > 1 and val)
        return number(rng, f"When (x {pm(b)})(x² + kx {pm(c)}) is expanded, where k is a constant, the coefficient of x² is 0. What is the coefficient of x?", val,
                      [(c + b * b, f"The terms with x² show that k is {show(-b)}, not {show(b)}."), (c, f"The product of {show(b)} and kx adds to the x term too."), (-b, "This is the value of k."), (b * c, "This is the constant term."), (-b * b, f"The product of x and {show(c)} adds to the x term too.")],
                      f"The coefficient of x² is k {pm(b)}, so k = {show(-b)}. The coefficient of x is {show(c)} {'+' if b > 0 else '−'} {abs(b)}k. That is {show(c)} + {par(b)} × {par(-b)} = {show(val)}.")
    if form == "linear":
        b, k = nz(rng, -9, 9), nz(rng, -8, 8)
        c, val = -b * k, k + b
        need(abs(b) > 1 and val)
        return number(rng, f"When (x {pm(b)})(x² + kx {pm(c)}) is expanded, where k is a constant, the coefficient of x is 0. What is the coefficient of x²?", val,
                      [(k, "This is the value of k."), (b - k, "Check the sign of k."), (b, "The product of x and kx adds to the x² term too."), (b * c, "This is the constant term."), (-val, "Check the signs of both terms."), (c + b, "Solve for k first. The coefficient of x² is k plus the constant of the first factor.")],
                      f"The coefficient of x is {show(c)} {'+' if b > 0 else '−'} {abs(b)}k. It is 0, so k = {show(k)}. The coefficient of x² is k {pm(b)}, or {show(k)} + {par(b)} = {show(val)}.")
    a, b = rng.sample(range(2, 9), 2)
    p, q = rng.sample(range(2, 10), 2)
    one, two = a * q + b * p, a * p + b * q
    val = rng.choice((one, two))
    bad = [(p * q, "This is the constant term of the product."), (a * b, "This is the coefficient of x²."), ((a + b) * (p + q), "This adds all four products; only two of them are x terms."), (a + b + p + q, "The x terms come from products, not sums."), (a * b + p * q, "This adds the first and last coefficients of the product."), ((a + b) * q, f"Only one of a and b is multiplied by {q}; the other is multiplied by {p}."), ((a + b) * p, f"This multiplies both a and b by {p}.")]
    return number(rng, f"For all values of x, (ax + {p})(bx + {q}) = {a * b}x² + cx + {p * q}, where a, b and c are constants. If a + b = {a + b}, what is one possible value of c?", val, [w for w in bad if w[0] not in (one, two)],
                  f"The product ab is {a * b} and the sum a + b is {a + b}, so a and b are {a} and {b} in some order. The coefficient c is {q}a + {p}b, which is {q} × {a} + {p} × {b} = {one} or {q} × {b} + {p} × {a} = {two}.", pos=True, kind=0)


def po_factors(rng, d):
    if rng.random() < 0.6:
        r1, r2, r3 = nz(rng, -6, 6), nz(rng, -6, 6), nz(rng, -7, 7)
        need(len({r1, r2, r3}) == 3 and r1 + r2 + r3 and r1 < r2)
        a, b, c = -(r1 + r2 + r3), r1 * r2 + r1 * r3 + r2 * r3, -r1 * r2 * r3
        need(b)
        base = f"p(x) = x³ + ax² + bx {pm(c)}\nIn the given polynomial, a and b are constants. Both {shift(r1)} and {shift(r2)} are factors of the polynomial. "
        if rng.random() < 0.5:
            return number(rng, base + "What is the value of a?", a, [(-a, "The coefficient of x² is the opposite of the sum of the zeros."), (r3, "This is the third zero."), (b, "This is the value of b."), (-(r1 + r2), "There is a third zero as well."), (-(r1 + r2) + r3, "Check the sign of the third zero."), (r1 + r2, "There is a third zero, and the sum changes sign.")],
                          f"The zeros {show(r1)}, {show(r2)} and r multiply to {show(-c)}, the opposite of the constant, so r = {show(-c)} ÷ {par(r1 * r2)} = {show(r3)}. The coefficient of x² is the opposite of the sum of the zeros, so a = {show(a)}.")
        return number(rng, base + "The graph of y = p(x) in the xy-plane crosses the x-axis at one more point. What is the x-coordinate of that point?", r3,
                      [(-r3, f"The three zeros multiply to {show(-c)}, the opposite of the constant."), (c, "This is the y-intercept of the graph."), (F(-c, r1), f"Divide by the other known zero, {show(r2)}, as well."), (F(-c, r2), f"Divide by the other known zero, {show(r1)}, as well."), (-(r1 + r2), "The zeros add to −a, and the value of a is not known to be 0."), (r1 * r2, "This is the product of the two known zeros.")],
                      f"In factored form, p(x) is ({shift(r1)})({shift(r2)})(x − r). The three zeros multiply to {show(-c)}, the opposite of the constant term. So r = {show(-c)} ÷ {par(r1 * r2)} = {show(r3)}.")
    xs = sorted(rng.sample([v for v in range(-7, 9) if v], 4))
    zero, hit, trap, other = rng.sample(range(4), 4)
    k = nz(rng, -8, 8)
    ys = [0] * 4
    ys[hit], ys[trap], ys[other] = k, -k, rng.choice([v for v in range(-9, 10) if v not in (0, k, -k)])
    need(-xs[hit] not in xs)
    stim = table("Values of the polynomial p", ["x", "p(x)"], [[show(x), show(y)] for x, y in zip(xs, ys)])
    return words(rng, f"The table shows some values of the polynomial p. Which expression must be a factor of p(x) {pm(-k)}?", shift(xs[hit]),
                 [(shift(xs[zero]), f"This is a factor of p(x), because p({show(xs[zero])}) is 0."), (shift(-xs[hit]), f"This would need the value of p at {show(-xs[hit])}, which the table does not show."), (shift(xs[trap]), f"At x = {show(xs[trap])} the value of p(x) {pm(-k)} is {show(-2 * k)}, not 0.")],
                 f"An expression x − c is a factor of p(x) {pm(-k)} when that polynomial is 0 at c, that is, when p(c) is {show(k)}. The table shows p({show(xs[hit])}) = {show(k)}.", stim)


def po_identity(rng, d):
    form = rng.choice(("difference", "sum", "minus", "expand"))
    if form == "difference":
        A, X, y = rng.choice((1, 1, 2, 3)), rng.randint(3, 14), rng.randint(1, 15)
        x, lead = A * X, coef(A, "x")
        s, t = x + y, x - y
        need(x > y and t > 1)
        return number(rng, f"{coef(A * A, 'x²')} − y² = {s * t}\n{lead} + y = {s}\nIf (x, y) is the solution to the given system of equations, what is the value of x?", X,
                      [(t, f"This is the value of {lead} − y."), (y, "This is the value of y."), (F(s + t, A), f"The sum of the two equations gives {2 * A}x. Divide by {2 * A}."), (s + t, f"This is {2 * A}x."), (s, f"This is {lead} + y."), (F(s * t - s, 2), "Divide the equations; do not subtract them.")],
                      f"The left side of the first equation is ({lead} − y)({lead} + y), so {lead} − y is {s * t}/{s} = {t}. Adding this to the second equation gives {2 * A}x = {s + t}, so x = {X}.", pos=True)
    if form == "expand":
        h, a, b, c = nz(rng, -4, 5), rng.randint(2, 6), nz(rng, -9, 9), nz(rng, -9, 9)
        B, C = b - 2 * a * h, a * h * h - b * h + c
        need(B and C)
        return number(rng, f"For all values of x, {quad(a, B, C)} = a({shift(h)})² + b({shift(h)}) + c, where a, b and c are constants. What is the value of b?", b,
                      [(B, "This is the coefficient of x on the left. The square on the right has an x term too."), (B - 2 * a * h, "Check the sign of the middle term of the square."), (c, "This is the value of c."), (B + a * h, "The middle term of the square is doubled."), (C, "This is the constant on the left side."), (-b, "Check the sign when solving for b.")],
                      f"The x² terms show that a = {a}. Then {a}({shift(h)})² has the x term {show(-2 * a * h)}x, so b {pm(-2 * a * h)} = {show(B)} and b = {show(b)}.")
    x, y = rng.randint(2, 12), nz(rng, -6, 11)
    need(x != y and x + y > 0)
    s, p, sq = x + y, x * y, x * x + y * y
    if form == "minus":
        return number(rng, f"If x + y = {s} and xy = {show(p)}, what is the value of (x − y)²?", (x - y) ** 2,
                      [(sq, "This is x² + y²."), (s * s, "This is (x + y)²."), (s * s + 4 * p, "Check the sign of 4xy."), (s * s - p, "The two squares differ by 4xy."), (abs(x - y), "This is the distance between x and y. Square it.")],
                      f"(x − y)² is (x + y)² − 4xy, which is {s * s} − 4 × {par(p)} = {(x - y) ** 2}.")
    return number(rng, f"If x + y = {s} and xy = {show(p)}, what is the value of x² + y²?", sq,
                  [(s * s, "This is (x + y)², which has a middle term 2xy."), (s * s + 2 * p, "Take 2xy away from (x + y)²; do not add it."), (s * s - p, "The middle term is 2xy, not xy."), ((x - y) ** 2, "This is (x − y)²."), (2 * s, "Squaring is not doubling."), (s * s + p, "The middle term is 2xy, and it is taken away.")],
                  f"(x + y)² is x² + 2xy + y², so x² + y² is {s * s} − 2 × {par(p)} = {sq}.")


# ------------------------------------------------------------------- nonlinear equations and systems

def ne_touch(rng, d):
    h, b, c = nz(rng, -6, 6), nz(rng, -9, 9), nz(rng, -9, 15)
    slope, k = b + 2 * h, c - h * h
    need(slope and k)
    if rng.random() < 0.6:
        return number(rng, f"y = {quad(1, b, c)}\ny = {coef(slope, 'x')} + k\nIn the given system of equations, k is a constant. The system has exactly one solution (x, y). What is the value of k?", k,
                      [(c + h * h, "Check the sign: the discriminant must be 0."), (c, "Making the constants equal gives two solutions, one of them at x = 0."), (h, "This is the x-coordinate of the solution."), (slope * h + k, "This is the y-coordinate of the solution."), (c - 4 * h * h, "Halve the coefficient of x before squaring it."), (F(4 * c - b * b, 4), "Combine the two x terms before completing the square.")],
                      f"Setting the right sides equal gives {quad(1, -2 * h, c)} − k = 0. One solution means that the discriminant is 0: {4 * h * h} − 4({show(c)} − k) = 0, so {show(c)} − k is {h * h} and k = {show(k)}.")
    y = slope * h + k
    need(y)
    return number(rng, f"y = {quad(1, b, c)}\ny = {lin(slope, k)}\nThe graphs of the given equations in the xy-plane meet at exactly one point, (r, s). What is the value of s?", y,
                  [(h, "This is r, the x-coordinate."), (k, "This is the y-intercept of the line."), (-slope * h + k, "Check the sign of r."), (slope * h, f"This leaves out the {show(k)}."), (c, "This is the y-intercept of the parabola."), (h + y, "This is r + s.")],
                  f"Setting the right sides equal gives {quad(1, -2 * h, h * h)} = 0, or ({shift(h)})² = 0, so r = {show(h)}. Then s = {show(slope)} × {par(h)} {pm(k)} = {show(y)}.")


def ne_meet(rng, d):
    x1, x2, slope, n = nz(rng, -7, 6), nz(rng, -5, 9), nz(rng, -5, 6), nz(rng, -9, 12)
    need(x1 < x2 and x1 + x2)
    b, c = slope - x1 - x2, n + x1 * x2
    y1, y2 = slope * x1 + n, slope * x2 + n
    need(b and c and y1 + y2)
    system = f"y = {quad(1, b, c)}\ny = {lin(slope, n)}\n"
    made = f"Setting the right sides equal gives {quad(1, -x1 - x2, x1 * x2)} = 0, which factors as ({shift(x1)})({shift(x2)}) = 0. "
    if rng.random() < 0.5:
        return number(rng, system + "The solutions to the given system of equations are (x₁, y₁) and (x₂, y₂). What is the value of y₁ + y₂?", y1 + y2,
                      [(x1 + x2, "This is the sum of the x-coordinates."), (slope * (x1 + x2) + n, f"The {show(n)} counts once for each point."), (slope * (x1 + x2), f"Each y-coordinate includes the {show(n)}."), (y1 * y2, "This is the product of the y-coordinates."), (y1, f"This is the y-coordinate at x = {show(x1)} only."), (y2, f"This is the y-coordinate at x = {show(x2)} only.")],
                      made + f"At x = {show(x1)} the line gives y = {show(y1)}, and at x = {show(x2)} it gives y = {show(y2)}. The sum is {show(y1)} + {par(y2)} = {show(y1 + y2)}.")
    return number(rng, system + "The graphs of the given equations meet at two points in the xy-plane. What is the greater of the two x-coordinates?", x2,
                  [(x1, "This is the lesser x-coordinate."), (-x1, f"The factor {shift(x1)} is 0 at x = {show(x1)}, not at its opposite."), (-x2, f"The factor {shift(x2)} is 0 at x = {show(x2)}, not at its opposite."), (max(y1, y2), "This is a y-coordinate."), (x1 + x2, "This is the sum of the x-coordinates."), (x2 - x1, "This is the distance between the x-coordinates.")],
                  made + f"The x-coordinates are {show(x1)} and {show(x2)}, and the greater is {show(x2)}.")


def ne_radical(rng, d):
    s1, s2, c = nz(rng, -6, 12), nz(rng, -6, 12), nz(rng, -8, 9)
    sign = rng.choice((1, -1)) if c > 0 else 1
    a, b = s1 + s2 - 2 * c, c * c - s1 * s2
    need(s1 < s2 and s1 != -s2 and a and b and s1 != c and s2 != c)
    rhs = lin(1, -c) if sign > 0 else f"{show(c)} − x"
    val = lambda s: sign * (s - c)
    ok = [s for s in (s1, s2) if val(s) > 0]
    need(len(ok) == rng.choice((1, 2)))
    one = lambda x: f"x = {show(x)} only"
    both = f"x = {show(s1)} and x = {show(s2)}"
    right = both if len(ok) == 2 else one(ok[0])
    options = [(one(s), f"At x = {show(s1 + s2 - s)} both sides are {show(val(s1 + s2 - s))}, so it is a solution too." if len(ok) == 2 else f"At x = {show(s)} the left side is {abs(val(s))} and the right side is {show(val(s))}.") for s in (s1, s2)]
    options += [(both, "One of these makes the right side negative, and a square root is never negative."), ("No solution", f"At x = {show(ok[0])} both sides are {show(val(ok[0]))}.")]
    return words(rng, f"√({lin(a, b)}) = {rhs}\nWhich choice gives all the solutions to the given equation?", right, [o for o in options if o[0] != right],
                 f"Squaring both sides leads to {quad(1, -s1 - s2, s1 * s2)} = 0, so x could be {show(s1)} or {show(s2)}. The right side is {show(val(s1))} at x = {show(s1)} and {show(val(s2))} at x = {show(s2)}. A square root is never negative, so {'both values are solutions' if len(ok) == 2 else f'only {show(ok[0])} is a solution'}.")


_SPLIT = [("The ${C} cost of renting a lake cabin was to be split equally among a group of friends. When {k} more friends joined the group, each person's share fell by ${d}. How many friends were in the group at first?", "friends"),
          ("A club agreed to share the ${C} price of a kiln equally among its members. After {k} new members joined, each member paid ${d} less. How many members did the club have at first?", "members"),
          ("Some neighbors planned to divide the ${C} cost of a shared well equally. When {k} more households took part, each household's share went down by ${d}. How many households were in the plan at first?", "households")]


def ne_shared(rng, d):
    if rng.random() < 0.55:
        n, k, cut = rng.randint(3, 16), rng.randint(2, 6), rng.randint(2, 30)
        C = F(cut * n * (n + k), k)
        need(C.denominator == 1 and C % n == 0 and 60 <= C <= 5000 and n != k)
        C = int(C)
        text, unit = rng.choice(_SPLIT)
        return number(rng, text.format(C=f"{C:,}", k=k, d=cut), n,
                      [(n + k, f"This is the number of {unit} after {k} more joined."), (F(C, n), "This is the first share, in dollars."), (n + 2 * k, f"This adds the {k} newcomers twice."), (n - k, f"The {k} newcomers are not part of the first number, so they are not taken from it."), (F(C, n + k), "This is the final share, in dollars."), (F(C, cut * k), f"The two shares are {C:,} divided by two different numbers, so their difference is not {C:,} divided by {k}.")],
                      f"If there were n at first, then {C}/n − {C}/(n + {k}) = {cut}. Multiplying by n(n + {k}) and dividing by {cut} gives n(n + {k}) = {n * (n + k)}. The positive solution is n = {n}.", pos=True, whole=True)
    v, u, h = rng.randrange(20, 65, 5), rng.choice((5, 10, 15, 20)), rng.choice((1, 2, 3))
    D = F(h * v * (v + u), u)
    need(D.denominator == 1 and D % v == 0 and D <= 900 and v != u)
    D, who = int(D), rng.choice(NAMES)
    return number(rng, f"{who} drove {D} miles at a constant speed. At a speed {u} miles per hour faster, the drive would have taken {h} hour{'s' if h > 1 else ''} less. What was {who}'s speed, in miles per hour?", v,
                  [(v + u, "This is the faster speed."), (F(D, v), "This is the time of the drive, in hours."), (v - u, f"This is {u} miles per hour slower than the actual speed."), (F(2 * v + u, 2), "This is the mean of the two speeds."), (v + 2 * u, "This adds the difference in speed twice.")],
                  f"If the speed was v, then {D}/v − {D}/(v + {u}) = {h}. Multiplying by v(v + {u}) and dividing by {h} gives v(v + {u}) = {D * u // h}. The positive solution is v = {v}.", pos=True, whole=True)


_ROOT_LETTERS = [("v", "h", "g"), ("T", "m", "k"), ("w", "r", "s"), ("d", "p", "q")]
_LENS_LETTERS = [("f", "p", "q"), ("R", "s", "t"), ("c", "a", "b"), ("m", "u", "v")]


def ne_formula(rng, d):
    form = rng.choice(("root", "reciprocal", "fraction"))
    if form == "root":
        n, (q, r, s), top = rng.choice((2, 3, 4, 5, 6)), rng.choice(_ROOT_LETTERS), rng.random() < 0.5
        nn = n * n
        prompt = f"The formula {q} = {n}√({r}/{s}) relates the positive quantities {q}, {r} and {s}. Which equation correctly gives {r if top else s} in terms of the other two?"
        if top:
            return words(rng, prompt, f"{r} = {q}²{s}/{nn}", [(f"{r} = {q}²{s}/{n}", f"The {n} is squared too."), (f"{r} = {nn}{q}²{s}", f"Divide by {n} before squaring; do not multiply."), (f"{r} = {q}²/({nn}{s})", f"Multiply both sides by {s} at the end."), (f"{r} = √({q}{s}/{n})", "Undo the root by squaring both sides.")],
                         f"Divide by {n} to get {q}/{n} = √({r}/{s}), and square both sides to get {q}²/{nn} = {r}/{s}. Then multiply by {s}.")
        return words(rng, prompt, f"{s} = {nn}{r}/{q}²", [(f"{s} = {n}{r}/{q}²", f"The {n} is squared too."), (f"{s} = {q}²{r}/{nn}", f"The {s} is in the denominator, so turn the fraction over."), (f"{s} = {q}²/({nn}{r})", "This is the reciprocal of the right expression."), (f"{s} = √({n}{r}/{q})", "Undo the root by squaring both sides.")],
                     f"Divide by {n} and square both sides to get {q}²/{nn} = {r}/{s}. Turn both sides over and multiply by {r}.")
    if form == "reciprocal":
        r, a, b = rng.choice(_LENS_LETTERS)
        x, y = rng.sample((a, b), 2)
        k = rng.choice((1, 1, 2, 3))
        ky = y if k == 1 else f"{k}{y}"
        return words(rng, f"The equation {k}/{r} = 1/{a} + 1/{b} relates the positive quantities {r}, {a} and {b}. Which equation correctly gives {x} in terms of {r} and {y}?", f"{x} = {r}{y}/({ky} − {r})",
                     [(f"{x} = {r}{y}/({r} − {ky})", "The subtraction is in the wrong order."), (f"{x} = ({ky} − {r})/({r}{y})", f"This is 1/{x}. Turn it over."), (f"{x} = {r}/{k} − {y}" if k > 1 else f"{x} = {r} − {y}", "The reciprocal of a sum is not the sum of the reciprocals."), (f"{x} = {r}{y}/({ky} + {r})", f"Subtract 1/{y} from both sides; do not add it.")],
                     f"Subtract 1/{y} from both sides: 1/{x} is {k}/{r} − 1/{y}, which is ({ky} − {r})/({r}{y}). Turn both sides over.")
    (y, x), n, p, sign = rng.choice([("y", "x"), ("w", "t"), ("p", "n"), ("s", "r")]), rng.randint(2, 9), rng.randint(2, 9), rng.choice((1, -1))
    under, back = (f"{n} − {y}", f"{y} − {n}") if sign > 0 else (f"{y} − {n}", f"{n} − {y}")
    return words(rng, f"The equation {y} = {n}{x}/({x} {pm(sign * p)}) relates the quantities {x} and {y}, where {x} ≠ {show(-sign * p)} and {y} ≠ {n}. Which equation correctly gives {x} in terms of {y}?", f"{x} = {p}{y}/({under})",
                 [(f"{x} = {p}{y}/({back})", "Check the signs when collecting the terms."), (f"{x} = {p}{y}/{n + 1 if n == 2 else n - 1}", f"The product {x}{y} has to be collected with the other term in {x}."), (f"{x} = ({p} {'−' if sign > 0 else '+'} {y})/{n}", "Multiply both sides by the whole denominator first."), (f"{x} = {p}/({under})", f"The {p} is multiplied by {y} too.")],
                 f"Multiply by the denominator: {x}{y} {'+' if sign > 0 else '−'} {p}{y} = {n}{x}. Collect the terms with {x} on one side: " + (f"{p}{y} = {x}({n} − {y})" if sign > 0 else f"{x}({y} − {n}) = {p}{y}") + ". Then divide by the expression in parentheses.")


def ne_dimension(rng, d):
    if rng.random() < 0.6:
        W, k, c = rng.randint(4, 20), rng.choice((2, 3)), nz(rng, -7, 9)
        L = k * W + c
        need(L > W + 1)
        what, u = rng.choice([("garden", "feet"), ("mural", "feet"), ("patio", "meters"), ("rug", "feet")])
        return number(rng, f"A rectangular {what} has an area of {L * W} square {u}. Its length is {abs(c)} {u if abs(c) > 1 else {'feet': 'foot', 'meters': 'meter'}[u]} {'more' if c > 0 else 'less'} than {WORD[k]} its width. What is its perimeter, in {u}?", 2 * (L + W),
                      [(L + W, "This adds one length and one width; a perimeter has two of each."), (L, "This is the length."), (W, "This is the width."), (2 * L + W, "The width is counted twice as well."), (2 * (k + 1) * W, f"This leaves out the {abs(c)}."), (4 * L, "The length and the width are different.")],
                      f"If the width is w, then w({k}w {pm(c)}) = {L * W}. The positive solution is w = {W}, so the length is {L}. The perimeter is 2 × ({W} + {L}) = {2 * (L + W)}.", pos=True)
    a, g = rng.randint(3, 25), rng.randint(2, 14)
    b = a + g
    return number(rng, f"One positive number is {g} greater than another, and the product of the two numbers is {a * b}. What is the sum of the two numbers?", a + b,
                  [(b, "This is the greater number."), (a, "This is the lesser number."), (2 * a, "This counts the lesser number twice."), (2 * b, "This counts the greater number twice."), (a * b - g, "The sum is not the product less the difference."), (a + 2 * g, "This adds the difference twice instead of adding the lesser number.")],
                  f"If the lesser number is n, then n(n + {g}) = {a * b}. The positive solution is n = {a}, so the numbers are {a} and {b}, and their sum is {a + b}.", pos=True)


# ------------------------------------------------------------------- exponential functions

_UNITS = {"year": ("months", "m", 12), "day": ("hours", "h", 24), "hour": ("minutes", "m", 60), "week": ("days", "d", 7), "decade": ("years", "y", 10)}
# a quantity, its short name for the second time, the units in which it may be said to grow with the
# least and greatest percent for one of them, and the unit in which it doubles every few
_GROW = [("the number of bacteria in a dish", "the number of bacteria", {"hour": (10, 60), "day": (20, 90)}, "hours"),
         ("the number of users of an app", "the number of users", {"year": (10, 90), "week": (3, 20)}, "months"),
         ("the value, in dollars, of a collectible coin", "the value of the coin", {"year": (3, 15), "decade": (15, 90)}, "years"),
         ("the number of duckweed plants on a pond", "the number of plants", {"week": (20, 90), "day": (5, 30)}, "days")]
_FALL = ("the mass, in grams, of a radioactive sample", "the mass, in grams,", {u: (3, 60) for u in _UNITS}, "years")
cap = lambda s: s[0].upper() + s[1:]


def ex_units(rng, d):
    a = rng.randrange(120, 980, 20)
    if rng.random() < 0.6:
        up = rng.random() < 0.7
        what, brief, rates, _ = rng.choice(_GROW) if up else _FALL
        one = rng.choice(list(rates))
        (small, v, n), p = _UNITS[one], rng.randint(*rates[one])
        need(p != 50)
        b, bad = dec(1 + p / 100 if up else 1 - p / 100), dec(p / 100)
        return words(rng, f"{cap(what)} {'increases' if up else 'decreases'} by {p}% every {one}. It is {a} at the start. Which function gives {brief} {v} {small} after the start?", f"f({v}) = {a}({b})^({v}/{n})",
                     [(f"f({v}) = {a}({b})^({n}{v})", f"This applies the change {n} times in each of the {small}."), (f"f({v}) = {a}({b}/{n})^{v}", f"The factor for a shorter time is a root of {b}, not {b} divided by {n}."),
                      (f"f({v}) = {a}(1 {'+' if up else '−'} {bad}/{n})^{v}", f"The changes in the {n} {small} build on one another, so dividing {p}% by {n} does not give {p}% for the {one}."), (f"f({v}) = {a}({bad})^({v}/{n})", f"A{'n increase' if up else ' decrease'} of {p}% multiplies the amount by {b}, not by {bad}."), (f"f({v}) = {a}({b})^{v}", f"This applies the {p}% change in each of the {small}.")],
                     f"The amount is multiplied by {b} every {one}, and {v} {small} is {v}/{n} of {'an' if one == 'hour' else 'a'} {one}. So the exponent is {v}/{n}.")
    (what, _, _, t), h, times = rng.choice(_GROW), rng.randint(2, 8), rng.choice((2, 2, 3))
    p = rng.choice((5, 10, 20, 30) if t == "years" else (10, 20, 30, 40, 50, 60))
    b = 1 + F(p, 100)
    val = (b ** times - 1) * 100
    need(len(dec(val)) <= 5 and (val * 10).denominator == 1 or times == 2)
    return number(rng, f"The function N(t) = {a}({dec(b)})^(t/{h}) models {what} t {t} after records began. By what percent does N(t) increase every {h * times} {t}?", val,
                  [(p, f"This is the increase every {h} {t}."), (p * times, "Each later increase applies to an amount that has already grown."), (b ** times * 100, "This is the new amount as a percent of the old one. Subtract 100."), (F(p, times), "Over a longer time the increase is larger, not smaller."), ((b ** (times + 1) - 1) * 100, f"In {h * times} {t} the growth factor applies {times} times, not {times + 1}.")],
                  f"In {h * times} {t} the exponent t/{h} grows by {times}, so N(t) is multiplied by {dec(b)}^{times} = {dec(b ** times)}. That is an increase of {dec(val)}%.", fmt=percent, pos=True)


def ex_points(rng, d):
    form = rng.choice(("back", "growth", "decay", "shift"))
    if form == "back":
        b, p, q, a = rng.choice((2, 3, 4, 5)), rng.randint(1, 2), rng.choice((2, 2, 3)), rng.randint(2, 12)
        A, B = a * b ** p, a * b ** (p + q)
        need(B < 9000 and a != b)
        return number(rng, f"The function f is defined by f(x) = a · b^x, where a and b are positive constants. If f({p}) = {A} and f({p + q}) = {B:,}, what is the value of f(0)?", a,
                      [(A - F((B - A) * p, q), "An exponential function changes by a constant factor, not by a constant amount."), (b, "This is the value of b."), (A - b * p, f"Going back one step divides by {b}; it does not subtract {b}."), (A, f"This is f({p})."), (F(A, b ** (p + 1)), "This goes back one step too many."), (a * b, "This is f(1)."), (b ** q, f"This is b^{q}.")],
                      f"From x = {p} to x = {p + q} the value is multiplied by {B}/{A} = {b ** q}, so b^{q} is {b ** q} and b is {b}. Then f(0) = {A}/{b ** p} = {a}.", pos=True)
    if form in ("growth", "decay"):
        j, h, more = rng.randint(2, 4), rng.randint(2, 9), rng.choice((1, 2, 3))
        need(j != more)
        T, late = h * j, h * (j + more)
        name = "doubling" if form == "growth" else "halving"
        next_ = f"there {'is 1 more ' + name if more == 1 else f'are {more} more {name}s'}"
        if form == "growth":
            A = rng.randrange(15, 90, 5)
            B, val = A * 2 ** j, A * 2 ** (j + more)
            return number(rng, f"A colony of yeast cells grows exponentially. There are {A} thousand cells at the start and {B:,} thousand cells after {T} hours. How many thousand cells are there {late} hours after the start?", val,
                          [(B + F((B - A) * more, j), "This adds the same number each hour. Exponential growth multiplies by the same factor."), (2 * val, "This doubles once too often."), (F(val, 2), "This doubles once too few times."), (F(B * late, T), "The number of cells is not proportional to the time."), (B + A * more, "Each doubling starts from the amount already there."), (B * B // A, f"This repeats the growth of the first {T} hours, but only {late - T} more pass.")],
                          f"The number is multiplied by {B}/{A} = {2 ** j} in {T} hours, which is {j} doublings, one every {h} hours. In the next {h * more} hours {next_}: {B} × {2 ** more} = {val}.", pos=True, whole=True)
        val = rng.randint(3, 25)
        B, A = val * 2 ** more, val * 2 ** (more + j)
        need(A <= 1000)
        return number(rng, f"The amount of a medicine in the blood falls exponentially. A patient has {A} milligrams at first and {B} milligrams after {T} hours. How many milligrams are left {late} hours after the start?", val,
                      [(B - F((A - B) * more, j), "This takes away the same amount each hour. Exponential decay takes the same fraction."), (F(val, 2), "This halves once too often."), (2 * val, f"This is the amount {h} hours earlier."), (F(B * T, late), "The amount is not inversely proportional to the time."), (F(B * B, A), f"This repeats the fall of the first {T} hours, but only {late - T} more pass."), (F(A, late), "This divides the first amount by the number of hours."), (3 * val, "Each halving divides by 2, not by 3.")],
                      f"The amount is divided by {A}/{B} = {2 ** j} in {T} hours, which is {j} halvings, one every {h} hours. In the next {h * more} hours {next_}: {B}/{2 ** more} = {val}.", pos=True)
    b, a, n, minus = rng.choice((2, 3, 4, 5)), rng.randint(2, 15), rng.choice((2, 2, 3)), rng.random() < 0.4
    if minus:
        a *= b ** n
    c = a // b ** n if minus else a * b ** n
    need(max(a, c) < 2000)
    return number(rng, f"The function f is defined by f(x) = {a}({b})^x, and g(x) = f(x {'−' if minus else '+'} {n}) for all values of x. The function g can be written as g(x) = c({b})^x, where c is a constant. What is the value of c?", c,
                  [(a - n if minus else a + n, f"The {n} belongs to the exponent, not to the {a}."), (F(a, n) if minus else a * n, f"The {n} is an exponent, not a factor."), (a * b ** n if minus else F(a, b ** n), "The exponent has the wrong sign."), (a, "This is f(0). The value of c is g(0)."), (F(a, b * n) if minus else a * b * n, f"{b}^{n} is not {b} times {n}."), (b ** n, f"This leaves out the {a}.")],
                  f"g(x) is {a}({b})^(x {'−' if minus else '+'} {n}), which is {a} {'÷' if minus else '×'} {b}^{n} times {b}^x. So c = {a} {'÷' if minus else '×'} {b ** n} = {c}.", pos=True)


def ex_meaning(rng, d):
    (what, brief, _, t), a, h = rng.choice(_GROW), rng.randrange(40, 900, 20), rng.randint(3, 12)
    b = rng.choice((F(3, 2), F(6, 5), F(5, 4), F(7, 5)) if t == "years" else (2, 3, F(3, 2), F(6, 5), F(5, 4), F(7, 5)))
    pct = dec((b - 1) * 100)
    one = {2: "doubles", 3: "triples"}.get(b) or f"increases by {pct}%"
    prompt = f"The function f(t) = {a}({dec(b)})^(t/{h}) models {what} t {t} after records began. "
    if rng.random() < 0.55:
        return words(rng, prompt + f"What is the best interpretation of the number {h} in this context?", f"Every {h} {t}, {brief} {one}.",
                     [(f"Every {t[:-1]}, {brief} {one} a total of {h} times.", f"The exponent t/{h} grows by 1 only every {h} {t}, so the change is slower than this."), (f"After {h} {t}, {brief} {one} once and then stays the same.", f"The change happens again in each later {h} {t}."), (f"Every {t[:-1]}, {brief} increases by {h}.", "The function multiplies by a constant factor; it does not add a constant amount.")],
                     f"When t grows by {h}, the exponent t/{h} grows by 1, and the function is multiplied by {dec(b)}. That happens every {h} {t}.")
    n = rng.randint(2, 4)
    return words(rng, prompt + f"Which statement about the value of the function from t = 0 to t = {h * n} is true?", f"It is multiplied by {dec(b)} a total of {n} times.",
                 [(f"It is multiplied by {dec(b)} a total of {h * n} times.", f"The exponent goes from 0 to {n}, not to {h * n}."), (f"It increases by the same amount in each of the {h * n} {t}.", "An exponential function changes by a constant factor, not a constant amount."), (f"It increases by {dec((b - 1) * 100 * n)}% in all.", f"Each {pct}% increase applies to a larger amount than the one before.")],
                 f"The exponent t/{h} goes from 0 to {n}, so {a} is multiplied by {dec(b)} a total of {n} times.")
