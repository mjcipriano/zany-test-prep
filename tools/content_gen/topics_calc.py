"""Calculus AB and BC: questions for topics of the course description that had few or none (v3.21).

Every family is computed. ``fn(rng, d)`` works at three tiers that ask for different things:
easy asks for the idea or one step, medium for a value or a set-up, hard for several steps or a
judgment. A draw whose options would coincide raises ``Degenerate`` and is drawn again. Each
wrong option carries the mistake that leads to it. The topic codes are those of the course
description; ``content/coverage/apcalcab.json`` and ``apcalcbc.json`` list which families
test which topic. ``tools/tests/test_topics_calc.py`` works the keys out again from the prompts.
"""
from __future__ import annotations

import functools
import math
from fractions import Fraction as F

from . import calc_graphs as GR
from . import figures as G
from .ap_core import Degenerate, coef, ep, m, nz, pi, poly, sg, sup, table
from .ap_data import ask as _ask
from .calc_graphs import n_
from .hard_calc import br, frac, par, surd, times_pi, val as _val, xm
from .util import bracket, joined, term, units

TAG = "by-topic"


def topic(sub):
    """Give a family its subskill."""
    def wrap(fn):
        @functools.wraps(fn)
        def family(rng, d):
            body = fn(rng, d)
            body["subskill"] = sub
            return body
        family.sub = sub
        return family
    return wrap


def ask(rng, prompt, right, wrong, why, stim=None, est=90, **kw):
    return _ask(rng, prompt, right, wrong, why, stim, tag=TAG, est=est, rank=False,
                qtype="multiple_choice" if stim is None else "data_interpretation")


def say(rng, prompt, right, wrong, why, stim=None, est=90):
    """Options that are words, intervals or expressions."""
    return ask(rng, prompt, right, wrong, why, stim, est)


def val(rng, prompt, value, wrong, why, stim=None, fmt=n_, est=90):
    """An answer that is one number: a value, or a pair (value, text)."""
    return _val(rng, prompt, value, wrong, why, stim, fmt, put=ask, est=est)


def only(*rows):
    """The wrong options that are not equal to the right one: ``(keep, text, note)``."""
    return [(t, n) for keep, t, n in rows if keep]


def lead(q, sym):
    """A number times a power: 'x²', '3x²', '(2/3)x²'."""
    q = F(q)
    return coef(int(q), sym) if q.denominator == 1 else f"{'−' if q < 0 else ''}({abs(q)}){sym}"


def over(expr, a, b, var="x"):
    """An integral as an option: ∫ x² dx from 0 to 2."""
    return f"∫ {expr} d{var} from {a if isinstance(a, str) else n_(a)} to {b if isinstance(b, str) else n_(b)}"


def the(expr, a, b, var="x"):
    """An integral in a sentence: the integral from 0 to 2 of x² dx."""
    return f"the integral from {a if isinstance(a, str) else n_(a)} to {b if isinstance(b, str) else n_(b)} of {expr} d{var}"


def dec(v):
    """A decimal as in a table: 5.99, −0.001."""
    return f"{float(v):g}".replace("-", "−")


def J(*parts):
    """A sum of written terms; empty ones are left out."""
    return joined(*[p for p in parts if p])


def quo(expr, c):
    """expr/(x − c), or expr/x when c is 0."""
    return f"{expr}/x" if c == 0 else f"{expr}/({xm(c)})"


def ln(c):
    """ln 2, and '0' for ln 1."""
    c = F(c)
    return "0" if c == 1 else f"ln {c.numerator}" if c.denominator == 1 else f"ln({m(c)})"


# =========================================================================== Unit 1

_MOVERS = [("A cart rolls down a ramp", "cart", "meters", "second"), ("A sled starts down a slope", "sled", "meters", "second"),
           ("A model train pulls out of a station", "train", "feet", "second"), ("A drone climbs from the ground", "drone", "feet", "second")]
_CHANGING = [("T(t) is the temperature, in degrees, of a pot of water t minutes after it is put on the stove", "T", "temperature", "minute"),
             ("V(t) is the volume, in liters, of water in a tank t minutes after a tap is opened", "V", "volume of water", "minute"),
             ("P(t) is the number of bacteria in a dish t hours after noon", "P", "number of bacteria", "hour"),
             ("D(t) is the depth, in inches, of snow on a field t hours after midnight", "D", "depth of the snow", "hour")]


@topic("instantaneous_rate")
def instant_rate(rng, d):
    """1.1: change at an instant as the limit of average rates over shorter and shorter intervals."""
    a = rng.randint(2, 6)
    if d == "easy":
        k = rng.choice([F(1, 2), 1, F(3, 2), 2, F(5, 2), 3])
        what, name, unit, per = rng.choice(_MOVERS)
        hs = [1, F(1, 10), F(1, 100), F(1, 1000)]
        left = rng.random() < 0.4
        avg = [k * (2 * a - h if left else 2 * a + h) for h in hs]
        rows = [[f"{dec(a - h)} to {a}" if left else f"{a} to {dec(a + h)}", dec(v)] for h, v in zip(hs, avg)]
        step = -k if not left else k
        wrong = [(float(avg[0]), "That is the average over a whole second, the longest interval in the table."), (0.0, f"No distance is covered in no time, but the averages over short intervals do not approach 0."),
                 (float(2 * k * a + step), "The averages level off. Each change is about a tenth of the one before."),
                 (round(float(sum(avg) / 4), 2), "Do not average the averages. Look at what they approach."), (float(k * a), "The averages in the table do not come near this value.")]
        return val(rng, f"{what}. The table gives its average velocity, in {unit} per {per}, over shorter and shorter intervals of time. What is the best estimate of the velocity of the {name}, in {unit} per {per}, at t = {a}?",
                   float(2 * k * a), wrong, f"As the interval that {'ends' if left else 'begins'} at t = {a} shrinks, the average velocity gets closer and closer to one number. That limit is the velocity at the instant t = {a}. Here it is {n_(2 * k * a)}.",
                   table("Average velocity", ["Interval (s)", "Average"], rows))
    if d == "medium":
        what, L, name, per = rng.choice(_CHANGING)
        h = rng.choice(["0.01", "0.001"])
        near = f"{a}{h[1:]}"
        return say(rng, f"{what}. Which expression gives the best estimate of the rate at which the {name} is changing at t = {a}?",
                   f"[{L}({near}) − {L}({a})]/{h}",
                   [(f"{L}({near}) − {L}({a})", f"That is the change over a short time. Divide it by the length of time, {h}."),
                    (f"[{L}({a + 1}) − {L}({a})]/1", f"That is the average rate over a whole {per}. A shorter interval gives a better estimate."),
                    (f"{L}({a})/{a}", f"Dividing the amount by the time does not give the rate of change at t = {a}."),
                    (f"[{L}({a + 1}) − {L}({a})]/{h}", f"The change over a whole {per} has to be divided by 1, not by {h}."),
                    (f"[{L}({near}) − {L}({dec(a - F(h))})]/{h}", f"From t = {dec(a - F(h))} to t = {near} the time is twice {h}. Divide by {dec(2 * F(h))}."),
                    (f"[{L}({near}) − {L}({a})]/{near}", f"Divide by the length of the interval, {h}, not by the time at its end.")],
                   f"The average rate of change over the very short interval from t = {a} to t = {near} is close to the rate at the instant t = {a}.")
    A, B = rng.randint(4, 30), rng.choice([2, 3, 4, 5])
    what, name, unit, per = rng.choice(_MOVERS)
    s = rng.choice([1, -1])
    form = f"{A} {'+' if s > 0 else '−'} {B}h"
    return say(rng, f"{what}. For every h ≠ 0 close to 0, its average velocity from t = {a} to t = {a} + h is {form} {unit} per {per}. What can be said about its velocity at t = {a}?",
               f"It is {A} {units(A, unit)} per {per}, because {form} approaches {A} as h approaches 0.",
               [(f"It cannot be found, because the average velocity is 0/0 when h = 0.", "The velocity at an instant is a limit. The value at h = 0 is never used."),
                (f"It is {A + s * B} {units(A + s * B, unit)} per {per}, because the next second is from h = 0 to h = 1.", f"That is the average velocity over a whole {per}, not the velocity at t = {a}."),
                (f"It is 0 {unit} per {per}, because the {name} covers no distance in a single instant.", "Velocity at an instant is what average velocities approach, not a distance."),
                (f"It is {form} {unit} per {per}, and so it depends on the value chosen for h.", "That is the average velocity. The velocity at an instant is one number, its limit.")],
               f"The average velocity over an interval that shrinks to the instant t = {a} approaches {A}. That limit is the velocity at t = {a}.", est=80)


@topic("limit_definition")
def limit_meaning(rng, d):
    """1.2: what a statement about a limit says, in words and in symbols."""
    c, L = rng.sample([v for v in range(-6, 10) if v], 2)
    if d == "easy":
        return say(rng, f"What does it mean to say that the limit of f(x) as x approaches {n_(c)} is {n_(L)}?",
                   f"f(x) is as close to {n_(L)} as we like for every x close enough to {n_(c)}, other than {n_(c)} itself.",
                   [(f"f(x) is equal to {n_(L)} when x is {n_(c)}, and close to {n_(L)} for x near {n_(c)}.", f"A limit says nothing about f({n_(c)}), which may be another number or may not exist."),
                    (f"f(x) is as close to {n_(c)} as we like for every x close enough to {n_(L)}, other than {n_(L)} itself.", "The two numbers have changed places: x approaches the first, f(x) the second."),
                    (f"f(x) is equal to {n_(L)} for every x close enough to {n_(c)}, other than {n_(c)} itself.", f"The values of f only have to come close to {n_(L)}."),
                    (f"f(x) comes closer to {n_(L)}, without ever reaching it, as x grows larger and larger.", "That is about x increasing without bound. It is not a requirement that the value is never reached, either.")],
                   f"The limit describes the values of f near {n_(c)}, not at {n_(c)}: they can be kept as close to {n_(L)} as we like by keeping x close enough to {n_(c)}.")
    if d == "medium":
        kind = rng.choice(["right", "left", "infinite", "atinf"])
        P, M = "⁺", "⁻"
        lim = lambda x, y: f"The limit of f(x) as x → {x} is {y}"
        cc, LL = n_(c), n_(L)
        if kind == "right":
            words, right = f"As x decreases toward {cc}, f(x) gets closer and closer to {LL}.", lim(cc + P, LL)
            wrong = [(lim(cc + M, LL), f"x comes down to {cc} from larger values, which is from the right."), (lim("−∞", LL), f"x decreases toward {cc}, not without bound."), (lim(LL + P, cc), "The two numbers have changed places.")]
            why = f"x decreases toward {cc}, so it stays greater than {cc}: a limit from the right, written x → {cc}⁺."
        elif kind == "left":
            words, right = f"As x increases toward {cc}, f(x) gets closer and closer to {LL}.", lim(cc + M, LL)
            wrong = [(lim(cc + P, LL), f"x comes up to {cc} from smaller values, which is from the left."), (lim("∞", LL), f"x increases toward {cc}, not without bound."), (lim(LL + M, cc), "The two numbers have changed places.")]
            why = f"x increases toward {cc}, so it stays less than {cc}: a limit from the left, written x → {cc}⁻."
        elif kind == "infinite":
            side = rng.choice([P, M])
            words = f"As x {'decreases' if side == P else 'increases'} toward {cc}, f(x) increases without bound."
            right = lim(cc + side, "∞")
            wrong = [(lim(cc + (M if side == P else P), "∞"), f"x stays {'greater' if side == P else 'less'} than {cc}, so it comes from the {'right' if side == P else 'left'}."), (lim("∞", cc), f"It is f(x) that grows without bound, while x approaches {cc}."), (lim(cc + side, "−∞"), "f(x) increases without bound. −∞ would mean that it decreases without bound.")]
            why = f"x approaches {cc} from the {'right' if side == P else 'left'}, and f(x) becomes greater than any number, which is written ∞."
        else:
            words, right = f"As x increases without bound, f(x) gets closer and closer to {LL}.", lim("∞", LL)
            wrong = [(lim(LL, "∞"), f"It is x that grows without bound, while f(x) approaches {LL}."), (lim("−∞", LL), "x increases without bound. −∞ would mean that it decreases without bound."), (lim(LL + M, "∞"), f"That says f(x) grows without bound as x comes up to {LL}.")]
            why = f"“x increases without bound” is written x → ∞, and the number that f(x) approaches is {LL}."
        return say(rng, f"“{words}” Which statement says the same?", right, wrong, why)
    rights = [(f"If g(x) = f(x) for every x except {n_(c)}, the limit of g(x) as x → {n_(c)} is {n_(L)} too.", f"The limit depends only on the values of f near {n_(c)}, not on the value at {n_(c)}. A function that differs from f only at {n_(c)} has the same limit."),
              (f"The limit of f(x) as x approaches {n_(c)} from the left is also equal to {n_(L)}.", f"A limit exists only if both one-sided limits exist and are equal to it, so the limit from the left is {n_(L)}."),
              (f"f(x) is greater than {n_(L - 1)} for all x close enough to {n_(c)}, except perhaps {n_(c)} itself.", f"The values of f can be kept as close to {n_(L)} as we like, so certainly within 1 of {n_(L)}, by keeping x close to {n_(c)}.")]
    right, why = rng.choice(rights)
    return say(rng, f"The limit of f(x) as x approaches {n_(c)} is {n_(L)}. Which statement must be true?", right,
               rng.sample([(f"The value of f at x = {n_(c)} is {n_(L)}, and so f is continuous at x = {n_(c)}.", f"The limit says nothing about f({n_(c)})."),
                           (f"The function f is defined at x = {n_(c)}, though its value there may not be {n_(L)}.", f"f may have no value at {n_(c)} at all: its graph may have a hole there."),
                           (f"f(x) is not equal to {n_(L)} for any x that is close to {n_(c)} but different from {n_(c)}.", f"Values equal to {n_(L)} are allowed. A constant function takes no other value."),
                           (f"Whenever x moves closer to {n_(c)}, the value of f(x) moves closer to {n_(L)}.", "The values may swing back and forth on the way, as x·sin(1/x) does near 0.")], 3), why, est=80)


@topic("choose_method")
def limit_procedure(rng, d):
    """1.7: which first step finds the limit?"""
    c = nz(rng, -5, 6)
    cc, X = n_(c), xm(c)
    SUB = "Substitute the value: the function is continuous there."
    FAC = f"Factor the numerator and cancel ({X})."
    CON = "Multiply the numerator and the denominator by the conjugate of the numerator."
    COM = "Combine the two fractions in the numerator into one."
    END = "Compare the signs on each side: the quotient grows without bound."
    DIV = "Divide the numerator and the denominator by the highest power of x."
    if d == "easy" or (d == "medium" and rng.random() < 0.25):
        r = rng.choice([v for v in range(-6, 7) if v not in (c, 0)])
        if rng.random() < 0.5:
            e = rng.choice([v for v in range(-6, 7) if v not in (c, 0, r)])
            expr, right = f"({poly([1, -(c + r), c * r])})/({xm(e)})", SUB
            why = f"At x = {cc} the denominator is {n_(c - e)}, not 0. A rational function is continuous wherever its denominator is not 0, so the limit is its value, 0/{par(c - e)} = 0."
            wrong = [(FAC, f"The denominator is not 0 at x = {cc}, so there is nothing to cancel."), (END, f"The denominator is not 0 at x = {cc}, so the quotient stays bounded."), (DIV, "That is for a limit as x approaches ∞ or −∞.")]
        else:
            expr, right = f"({poly([1, -(c + r), c * r])})/({X})", FAC
            why = f"The form is 0/0. The numerator is {br(c)}{br(r)}, and once ({X}) is canceled the limit is {cc} {sg(-r)} = {n_(c - r)}."
            wrong = [(SUB, "The numerator and the denominator are both 0 there, so the function is not defined at that value."), (END, "The numerator is 0 there too, so the quotient need not be large."), (DIV, "That is for a limit as x approaches ∞ or −∞.")]
        return say(rng, f"Which is the best way to find the limit of {expr} as x approaches {cc}?", right, wrong, why)
    if d == "medium":
        kind = rng.choice(["conj", "common", "stop", "infinity"])
        if kind == "conj":
            q = rng.randint(2, 6)
            k = q * q - c
            if k == 0:
                raise Degenerate
            expr, right = f"(√(x {sg(k)}) − {q})/({X})", CON
            why = f"The form is 0/0. Multiplying by √(x {sg(k)}) + {q} leaves (x {sg(k - q * q)}) on top, which cancels, and the limit is 1/{2 * q}."
            wrong = [(SUB, "The numerator and the denominator are both 0 there, so the function is not defined at that value."), (COM, "There are no fractions in the numerator."), (END, "The numerator is 0 there too, so the quotient need not be large."), (DIV, "That is for a limit as x approaches ∞ or −∞.")]
        elif kind == "common":
            if abs(c) == 1:
                raise Degenerate
            expr, right = f"(1/x {'−' if c > 0 else '+'} 1/{abs(c)})/({X})", COM
            why = f"The form is 0/0. As one fraction the numerator is ({cc} − x)/({n_(c)}x), and the factor ({X}) cancels. The limit is −1/{c * c}."
            wrong = [(SUB, "The numerator and the denominator are both 0 there, so the function is not defined at that value."), (CON, "A conjugate helps with a square root. Here there is none."), (END, "The numerator is 0 there too, so the quotient need not be large."), (DIV, "That is for a limit as x approaches ∞ or −∞.")]
        elif kind == "stop":
            r = rng.choice([v for v in range(-6, 7) if v not in (c, 0)])
            expr, right = f"({xm(r)})/({X})", END
            why = f"The denominator is 0 at x = {cc} and the numerator is {n_(c - r)}, not 0. The quotient grows without bound, with opposite signs on the two sides, so there is no limit."
            wrong = [(SUB, f"The denominator is 0 at x = {cc}, so the function is not defined there."), (FAC, f"({X}) is not a factor of the numerator."), (CON, "A conjugate helps with a square root. Here there is none."), (DIV, "That is for a limit as x approaches ∞ or −∞.")]
        else:
            a, b, e = rng.randint(2, 9), nz(rng, -9, 9), rng.randint(2, 9)
            if a == e:
                raise Degenerate
            return say(rng, f"Which is the best way to find the limit of ({poly([a, b, 0])})/({poly([e, 0, 1])}) as x approaches ∞?", DIV,
                       [("Factor out x from the numerator and cancel it.", "x is not a factor of the denominator, so it does not cancel."), ("Substitute larger and larger numbers for x: both parts grow, so there is no limit.", "Both parts grow, but at the same rate, and the quotient settles down."),
                        ("Multiply the numerator and the denominator by the conjugate of the denominator.", "A conjugate helps with a square root. Here there is none.")],
                       f"Dividing by x² gives ({a} {'+' if b > 0 else '−'} {abs(b)}/x)/({e} + 1/x²). The small fractions approach 0, and the limit is {m(F(a, e))}.")
        return say(rng, f"Which is the best way to find the limit of {expr} as x approaches {cc}?", right, wrong, why)
    kind = rng.choice(["identity", "squeeze", "split", "abs"])
    if kind == "identity":
        s = rng.choice([("sin²x/(1 − cos x)", "Replace sin²x with (1 − cos x)(1 + cos x) and cancel 1 − cos x.", "2", "1 + cos x"),
                        ("sin²x/(1 + cos x)", None, None, None),
                        ("tan x/sin x", "Replace tan x with sin x/cos x and cancel sin x.", "1", "1/cos x"),
                        ("sin(2x)/sin x", "Replace sin(2x) with 2 sin x cos x and cancel sin x.", "2", "2 cos x")])
        if s[1] is None:
            return say(rng, f"Which is the best way to find the limit of {s[0]} as x approaches 0?", "Substitute 0: the function is continuous there.",
                       [("Replace sin²x with 1 − cos²x, because the form is 0/0.", "That is allowed, but the form is not 0/0: at x = 0 the denominator is 2."), ("Use the squeeze theorem with the bounds −1 and 1.", "Bounds that approach different numbers settle nothing."),
                        ("Stop: the denominator is 0 there, so there is no limit.", "At x = 0 the denominator is 1 + 1 = 2.")],
                       "At x = 0 the denominator is 1 + cos 0 = 2, not 0. The function is continuous there, so the limit is its value, 0/2 = 0.")
        return say(rng, f"Which is the best way to find the limit of {s[0]} as x approaches 0?", s[1],
                   [("Substitute 0: the function is continuous there.", "The numerator and the denominator are both 0 at x = 0."), ("Use the squeeze theorem with the bounds −1 and 1.", "Bounds that approach different numbers settle nothing."),
                    ("Stop: the denominator is 0 there, so there is no limit.", "The numerator is 0 there too. A form 0/0 may well have a limit.")],
                   f"The form is 0/0. After the replacement the quotient is {s[3]} for x near 0, and its limit is {s[2]}.")
    if kind == "squeeze":
        n, t, k = rng.choice([1, 2]), rng.choice(["sin", "cos"]), rng.randint(2, 9)
        p = "x²" if n == 2 else "x⁴"
        return say(rng, f"Which is the best way to find the limit of {k}{p}·{t}(1/x) as x approaches 0?", f"Use the squeeze theorem with the bounds −{k}{p} and {k}{p}.",
                   [(f"Use the squeeze theorem with the bounds −{k} and {k}.", "Those bounds approach different numbers, so they settle nothing."), ("Substitute 0: the function is continuous there.", "1/x is not defined at 0."),
                    (f"Take the limits of {k}{p} and of {t}(1/x) and multiply them.", f"The limit of {t}(1/x) does not exist, so the product rule for limits cannot be used.")],
                   f"Since −1 ≤ {t}(1/x) ≤ 1, the function lies between −{k}{p} and {k}{p}. Both bounds approach 0, and so does the function.")
    if kind == "split":
        a, b = rng.sample(range(2, 10), 2)
        return say(rng, f"Which is the best way to find the limit of sin({a}x)/({b}x) as x approaches 0?", f"Write it as ({a}/{b})·sin({a}x)/({a}x) and use the limit of sin(u)/u.",
                   [("Substitute 0: the function is continuous there.", "The numerator and the denominator are both 0 at x = 0."), (f"Cancel x from the numerator and the denominator, so that sin({a})/{b} is left.", "The x in the numerator is inside the sine. It is not a factor."),
                    ("Use the squeeze theorem with the bounds −1 and 1.", "Bounds that approach different numbers settle nothing.")],
                   f"The limit of sin(u)/u as u approaches 0 is 1. With u = {a}x, the limit is {m(F(a, b))}.")
    k = rng.randint(2, 9)
    return say(rng, f"Which is the best way to find the limit of {k}|{X}|/({X}) as x approaches {cc}?", f"Find the limits from the left and from the right, and compare them.",
               [(SUB, "The numerator and the denominator are both 0 there, so the function is not defined at that value."), (f"Cancel ({X}) in the numerator and the denominator, so that the limit is {k}.", f"|{X}| is equal to {X} only on the right of {cc}. On the left it is the opposite."),
                ("Use the squeeze theorem with the bounds −1 and 1.", "Bounds that approach different numbers settle nothing.")],
               f"For x > {cc} the quotient is {k}, and for x < {cc} it is −{k}. The one-sided limits differ, so there is no limit.")


def _near_table(rng, c, left, right, at):
    s, t = nz(rng, -3, 3), nz(rng, -3, 3)
    return [[n_(round(c + h, 3)), n_(round((left + s * h) if h < 0 else (right + t * h), 3)) if h else ("—" if at is None else n_(at))] for h in (-0.1, -0.01, -0.001, 0, 0.001, 0.01, 0.1)]


@topic("limit_representations")
def limit_sources(rng, d):
    """1.9: limits of functions given in different ways: a table, a formula, words."""
    c = nz(rng, -4, 6)
    cc = n_(c)
    if d != "hard":
        A, at = rng.sample([v for v in range(-6, 9) if v], 2)
        if d == "easy":
            k, b = nz(rng, -3, 4), rng.randint(-6, 6)
            B = k * c + b
            g, op, ans = poly([k, b]), rng.choice(["+", "−"]), None
            ans = A + B if op == "+" else A - B
            comb = f"f(x) {op} g(x)"
            wrong = [(at + B if op == "+" else at - B, f"That uses f({cc}) = {n_(at)}. The limit uses the values near {cc}."), (A - B if op == "+" else A + B, "Check the sign between the two functions."),
                     (A, "That is the limit of f alone."), (B, "That is the limit of g alone."), (A * B, "The limits are added or subtracted here, not multiplied.")]
            why = f"The table shows that f(x) approaches {n_(A)}, whatever f({cc}) is. g is continuous, so its limit is g({cc}) = {n_(B)}. The limit is {n_(A)} {op} {par(B)} = {n_(ans)}."
        else:
            r = rng.choice([v for v in range(-6, 7) if v not in (c, 0)])
            B = c - r
            g, comb = f"({poly([1, -(c + r), c * r])})/({xm(c)})", "f(x)·g(x)"
            ans = A * B
            wrong = [(at * B, f"That uses f({cc}) = {n_(at)}. The limit uses the values near {cc}."), (0, f"Both parts of g are 0 at x = {cc}, but g has a limit there."), (A + B, "The limits are multiplied, not added."), (A * (c + r), f"The numerator of g is {br(c)}{br(r)}. Check the sign."), (B, "That is the limit of g alone."), (A, "That is the limit of f alone.")]
            why = f"The table shows that f(x) approaches {n_(A)}, whatever f({cc}) is. For x ≠ {cc}, g(x) = {xm(r)}, which approaches {n_(B)}. The limit of the product is {n_(A)}·{par(B)} = {n_(ans)}."
        return val(rng, f"The table gives values of a function f, and g(x) = {g}. Based on the table, what is the limit of {comb} as x approaches {cc}?", ans, wrong, why, table("Values of f", ["x", "f(x)"], _near_table(rng, c, A, A, at)))
    L = rng.choice([v for v in range(-5, 9) if v])
    truth = [rng.random() < 0.55 for _ in "fgh"]
    if not any(truth):
        raise Degenerate
    other = L + rng.choice([1, 2, -1, -2, 3])
    rows = _near_table(rng, c, L, L if truth[0] else other, None if rng.random() < 0.4 else other)
    if truth[1]:
        g, gwhy = f"({poly([1, L - 2 * c, c * c - L * c])})/({xm(c)})", f"For x ≠ {cc}, g(x) = {xm(c - L)}, which approaches {n_(L)}."
        if L == 2 * c or c * c == L * c:
            raise Degenerate
    else:
        k = nz(rng, -3, 3)
        g, gwhy = poly([k, other - k * c]), f"The function g is continuous, and g({cc}) = {n_(other)}."
    h = f"For the function h, h({cc}) = {n_(other if truth[2] else L)}, and h(x) approaches {n_(L if truth[2] else other)} as x approaches {cc} from either side"
    name = lambda t: {1: "{0} only", 2: "{0} and {1} only", 3: "f, g and h"}[sum(t)].format(*[n for n, ok in zip("fgh", t) if ok])
    right = name(truth)
    reason = {"f": f"The values in the table approach {n_(L)} from both sides." if truth[0] else f"The values of f approach {n_(L)} from the left and {n_(other)} from the right.", "g": gwhy, "h": f"h(x) approaches {n_(L if truth[2] else other)}, and h({cc}) does not matter."}
    rivals = []
    for i, n in enumerate("fgh"):
        t = list(truth)
        t[i] = not t[i]
        if any(t):
            rivals.append((name(t), f"Look again at {n}. {reason[n]}"))
    for i, j in ((0, 1), (1, 2), (0, 2)):
        t = list(truth)
        t[i], t[j] = not t[i], not t[j]
        if any(t):
            rivals.append((name(t), f"Look again at {'fgh'[i]} and {'fgh'[j]}. {reason['fgh'[i]]} {reason['fgh'[j]]}"))
    return say(rng, f"The function f is given by the table, and g(x) = {g}. {h}. For which of the functions is the limit as x approaches {cc} equal to {n_(L)}?", right, rivals[:4],
               " ".join(reason.values()), table("Values of f", ["x", "f(x)"], rows), est=120)


@topic("continuity_interval")
def continuous_on(rng, d):
    """1.12: where a function is continuous."""
    if d == "easy":
        p, q = sorted(rng.sample(range(-4, 8), 2))
        if q - p < 4:
            raise Degenerate
        r = rng.choice([v for v in range(-6, 9) if v not in (p, q, 0)])
        a, b = p + 1, q - 1
        iv = lambda u, v: f"[{n_(u)}, {n_(v)}]"
        return say(rng, f"Let f(x) = ({xm(r)})/({"x" + br(p + q) if p * q == 0 else br(p) + br(q)}). On which closed interval is f continuous?", iv(a, b),
                   [(iv(p - 1, p + 1), f"f is not defined at x = {n_(p)}, which lies inside this interval."), (iv(p, b), f"The interval includes its end x = {n_(p)}, where f is not defined."),
                    (iv(q - 1, q + 2), f"f is not defined at x = {n_(q)}, which lies inside this interval."), (iv(a, q), f"The interval includes its end x = {n_(q)}, where f is not defined.")],
                   f"A rational function is continuous wherever its denominator is not 0. The denominator is 0 at x = {n_(p)} and x = {n_(q)}, and only {iv(a, b)} avoids both. (A zero of the numerator does no harm.)")
    if d == "medium":
        a = rng.randint(-4, 5)
        b = a + rng.randint(1, 5)
        num = f"ln({xm(a)})" if a else "ln x"
        return say(rng, f"What are all values of x at which f(x) = {quo(num, b)} is continuous?", f"x > {n_(a)}, except x = {n_(b)}",
                   [(f"x ≥ {n_(a)}, except x = {n_(b)}", f"At x = {n_(a)} the numerator would be ln 0, which is not defined."), (f"All real numbers except x = {n_(b)}", f"The logarithm needs {xm(a)} > 0."),
                    (f"x > {n_(b)}", f"f is also continuous between {n_(a)} and {n_(b)}."), (f"x > {n_(a)}", f"At x = {n_(b)} the denominator is 0."), (f"All real numbers except x = {n_(a)} and x = {n_(b)}", f"For x < {n_(a)} the logarithm is not defined.")],
                   f"A quotient of continuous functions is continuous wherever it is defined. The logarithm needs x > {n_(a)}, and the denominator must not be 0, which rules out x = {n_(b)}.")
    k, a = rng.randint(2, 9), rng.randint(1, 5)
    good = [f"f(x) = {k}/(x² + {a})", f"f(x) = ln(x² + {a})", f"f(x) = √(x² + {a})", f"f(x) = x/({a + 1} + cos x)", f"f(x) = e^(−x)/(x² + {a})"]
    bad = [(f"f(x) = {k}/(x² − {a * a})", f"The denominator is 0 at x = {a} and x = −{a}."), (f"f(x) = ln(x² − {a * a})", f"The logarithm is not defined where x² ≤ {a * a}, for example at x = 0."), (f"f(x) = {k} tan x", "tan x is not defined at π/2, where cos x = 0."),
           ("f(x) = ln(x²)", "At x = 0 this is ln 0, which is not defined."), (f"f(x) = √(x² − {a * a})", f"The root is not a real number for x between −{a} and {a}."), ("f(x) = x/(1 + cos x)", "The denominator is 0 at x = π, where cos x = −1."), (f"f(x) = {k}|x|/x", "It is not defined at x = 0, and it jumps there.")]
    right = rng.choice(good)
    why = {"/(x² +": "The denominator is never 0", "ln(": f"x² + {a} is always positive, so the logarithm is always defined", "√": f"x² + {a} is never negative", "cos": f"cos x is at least −1, so the denominator is never 0", "e^": "The denominator is never 0"}
    reason = next(v for key, v in why.items() if key in right.replace("ln(x² +", "ln(").replace("√(x² +", "√"))
    return say(rng, "Which function is continuous for all real numbers?", right, rng.sample(bad, 3), f"{reason}. So f is defined for every x, and a function built from polynomials, roots, exponentials, logarithms and trigonometric functions is continuous wherever it is defined. Each of the others is undefined for some x.")


# =========================================================================== Unit 2 and 3

_TRIG = {"tan": ("sec²x", "sec x"), "cot": ("−csc²x", "csc x"), "sec": ("sec x tan x", "tan x"), "csc": ("−csc x cot x", "cot x")}


def _kt(k, body):
    """k times an expression that may start with a minus sign: 3 sec²x, −3 csc²x."""
    neg = body.startswith("−")
    body = body.lstrip("−")
    k = -k if neg else k
    return f"{'−' if k < 0 else ''}{'' if abs(k) == 1 else str(abs(k)) + ' '}{body}"


@topic("trig_derivatives")
def other_trig_derivative(rng, d):
    """2.10: derivatives of the tangent, cotangent, secant and cosecant."""
    if d == "easy":
        fn, k = rng.choice(list(_TRIG)), rng.randint(2, 9)
        right = _TRIG[fn][0]
        notes = {"tan": {"sec x tan x": "That is the derivative of sec x.", "−csc²x": "That is the derivative of cot x.", "−sec²x": "Check the sign: the quotient rule on sin x/cos x gives (cos²x + sin²x)/cos²x.", "sec x": "The secant is squared."},
                 "cot": {"csc²x": "Check the sign: cot x decreases wherever it is defined.", "sec²x": "That is the derivative of tan x.", "−csc x cot x": "That is the derivative of csc x.", "−sec²x": "The derivative of cot x uses the cosecant, not the secant."},
                 "sec": {"sec²x": "That is the derivative of tan x.", "−sec x tan x": "Check the sign: differentiating (cos x)⁻¹ gives two minus signs.", "tan²x": "Differentiate 1/cos x: the result is sin x/cos²x.", "−csc x cot x": "That is the derivative of csc x."},
                 "csc": {"csc x cot x": "Check the sign: differentiating (sin x)⁻¹ gives one minus sign.", "−csc²x": "That is the derivative of cot x.", "sec x tan x": "That is the derivative of sec x.", "−cot²x": "Differentiate 1/sin x: the result is −cos x/sin²x."}}[fn]
        why = {"tan": "Write tan x as sin x/cos x. The quotient rule gives (cos²x + sin²x)/cos²x = 1/cos²x", "cot": "Write cot x as cos x/sin x. The quotient rule gives (−sin²x − cos²x)/sin²x = −1/sin²x",
               "sec": "Write sec x as 1/cos x. Its derivative is sin x/cos²x = sec x tan x", "csc": "Write csc x as 1/sin x. Its derivative is −cos x/sin²x = −csc x cot x"}[fn]
        return say(rng, f"What is the derivative of f(x) = {k} {fn} x?", _kt(k, right), [(_kt(k, w), n) for w, n in notes.items()], f"{why}. The constant {k} stays in front.")
    if d == "medium":
        a, b = rng.randint(2, 6), nz(rng, -5, 5)
        at, sec2, csc2 = rng.choice([("π/4", F(2), F(2)), ("π/3", F(4), F(4, 3)), ("π/6", F(4, 3), F(4)), ("0", F(1), None)])
        fn = rng.choice(["tan", "cot"]) if at != "0" else "tan"
        s = sec2 if fn == "tan" else -csc2
        ans = a * s + b
        other = {"tan": "sec²x", "cot": "−csc²x"}[fn]
        return val(rng, f"If f(x) = {joined(f'{a} {fn} x', term(b, 'x'))}, what is f′({at})?", ans,
                   [(a * s, "Differentiate the linear term as well."), (-a * s + b, "Check the sign: tan x increases and cot x decreases wherever they are defined."), (a + b, f"The derivative of {fn} x is {other}, not 1."),
                    (a * (sec2 if fn == "cot" else -(csc2 or sec2)) + b, f"The derivative of {fn} x uses the {'secant' if fn == 'tan' else 'cosecant'}."), (F(a, 1) / s + b, f"{'sec' if fn == 'tan' else 'csc'} x is the reciprocal of {'cos' if fn == 'tan' else 'sin'} x."), (a * s - b, "Check the sign of the linear term.")],
                   f"f′(x) = {joined(_kt(a, other), n_(b))}. At x = {at}, {'sec²x' if fn == 'tan' else 'csc²x'} = {frac(abs(s))}, so f′({at}) = {n_(a * s)} {sg(b)} = {n_(ans)}.", fmt=frac)
    if rng.random() < 0.5:
        k = rng.randint(1, 6)
        at, tan, sec2, w = rng.choice([("π/4", "1", 2, F(1, 4)), ("π/3", "√3", 4, F(1, 3)), ("π/6", "√3/3", F(4, 3), F(1, 6))])
        t = {"1": 1.0, "√3": math.sqrt(3), "√3/3": math.sqrt(3) / 3}[tan]
        kt = {"1": str(k), "√3": coef(k, "√3"), "√3/3": f"{coef(k, '√3')}/3" if k % 3 else coef(k // 3, "√3")}[tan]
        two = lambda x: (k * t + float(x) * math.pi, f"{kt} + {pi(x)}")
        ans = two(k * sec2 * w)
        return val(rng, f"If f(x) = {coef(k, 'x')} tan x, what is f′({at})?", ans,
                   [((float(k * sec2 * w) * math.pi, pi(k * sec2 * w)), "The product rule has two terms: tan x is missing."), ((float(k * sec2), frac(k * sec2)), "That multiplies the two derivatives. Use the product rule."), (two(k * w), "The derivative of tan x is sec²x, not 1."),
                    ((k * t - float(k * sec2 * w) * math.pi, f"{kt} − {pi(k * sec2 * w)}"), "The product rule adds its two terms."), ((k * t, kt), "The product rule has two terms: x·sec²x is missing."), (two(2 * k * sec2 * w), f"Check the value of sec²x at {at}: it is {frac(sec2)}.")],
                   f"By the product rule f′(x) = {coef(k, 'tan x') if k == 1 else f'{k} tan x'} + {coef(k, 'x')} sec²x. At x = {at}, tan x = {tan} and sec²x = {frac(sec2)}, so f′({at}) = {ans[1]}.")
    fn, at, v, ans = rng.choice([("tan", "π/4", "1", F(2)), ("tan", "π/3", "√3", F(4)), ("cot", "π/4", "1", F(-2)), ("cot", "π/6", "√3", F(-4)), ("tan", "0", None, F(1)), ("sec", "0", "1", F(0)), ("csc", "π/2", "1", F(0))])
    form = rng.choice(["h", "x"])
    value = {"1": 1, "√3": (math.sqrt(3), "√3"), None: 0}[v]
    if form == "h":
        inside = f"{at} + h" if at != "0" else "h"
        prompt = f"What is the limit of [{fn}({inside})" + (f" − {v}" if v else "") + "]/h as h approaches 0?"
    else:
        prompt = f"What is the limit of ({fn} x" + (f" − {v}" if v else "") + ")/" + (f"(x − {at})" if at != "0" else "x") + f" as x approaches {at}?"
    dv = {"tan": "sec²x", "cot": "−csc²x", "sec": "sec x tan x", "csc": "−csc x cot x"}[fn]
    return val(rng, prompt, ans, [(value, f"That is the value of {fn} x there. The limit is the derivative."), (0, "The form 0/0 does not mean that the limit is 0."), (-ans, f"Check the sign: the derivative of {fn} x is {dv}."), (F(1, 1), "The numerator and the denominator do not approach 0 at the same rate."),
                                  (F(ans, 2), "Square the secant or cosecant."), (2 * ans, f"Evaluate {dv} once more."), (F(1, 2), f"The derivative of {fn} x is {dv}."), (-1, f"The derivative of {fn} x is {dv}."), (2, f"The derivative of {fn} x is {dv}.")],
               f"This is the definition of the derivative of {fn} x at x = {at}. The derivative is {dv}, and its value there is {frac(ans)}.", fmt=frac)


@topic("choose_derivative_rule")
def derivative_procedure(rng, d):
    """3.5: which rules a derivative needs, and using several of them at once."""
    a, b, k = rng.randint(2, 9), rng.randint(2, 9), rng.randint(2, 7)
    if d == "easy":
        P, C, Q, PC, S = "The product rule only", "The chain rule only", "The quotient rule only", "The product rule and the chain rule", "Only the power rule and the rules for sums"
        n = rng.randint(2, 6)
        kind = rng.choice([P, C, Q, PC, S])
        f, why = {P: rng.choice([(f"x{sup(n)}·eˣ", f"x{sup(n)} times eˣ, two functions of x, and neither has another function inside it"), ("x³ sin x", "x³ times sin x, two functions of x, and neither has another function inside it"), (f"{a}x²·ln x", f"{a}x² times ln x, two functions of x, and neither has another function inside it")]),
                  C: rng.choice([(f"sin(x{sup(n)})", f"the sine of x{sup(n)}, one function inside another"), (f"(x² + {b}){sup(n + 1)}", f"a power of x² + {b}, one function inside another"), (f"e^(x² + {b})", f"e raised to a function of x, one function inside another")]),
                  Q: rng.choice([(f"(x² + {b})/(x + {a})", "one function of x divided by another"), (f"sin x/(x² + {a})", "one function of x divided by another")]),
                  PC: rng.choice([(f"x{sup(n)}·sin({k}x)", f"a product, and one of its factors, sin({k}x), has a function inside it"), (f"x²·e^({k}x)", f"a product, and one of its factors, e^({k}x), has a function inside it"), (f"x³·ln(x² + {a})", f"a product, and one of its factors, ln(x² + {a}), has a function inside it")]),
                  S: rng.choice([(f"{a}x{sup(n + 1)} − {b}x² + {k}", "a sum of constant multiples of powers of x"), (f"{a}√x + {b}/x²", f"a sum of constant multiples of powers of x: {a}x^(1/2) + {b}x⁻²")])}[kind]
        note = {P: "There is no product of two functions of x to differentiate here." if kind in (C, Q, S) else "One of the factors has a function inside it, so the chain rule is needed too.", C: "Look for a product or a quotient first." if kind in (P, Q, PC) else "No function has another function inside it.",
                Q: "No function of x is divided by another here." if kind != S else "A constant over a power of x is a constant times a power of x.", PC: {P: "Neither factor has a function inside it.", C: "There is no product of two functions of x here.", Q: "This is a quotient, not a product.", S: "There is no product of two functions, and no function inside another."}.get(kind, ""),
                S: "Powers and sums alone do not cover this."}
        return say(rng, f"Which rules are needed to differentiate f(x) = {f} as it is written?", kind, [(o, note[o]) for o in (P, C, Q, PC, S) if o != kind], f"f is {why}.")
    if d == "medium":
        p, q = rng.choice([(4, 1), (5, 1), (3, 1), (5, 2)])
        down = 2 if p != 5 else 3
        s = rng.choice([1, -1])
        # (a x^p + s b x^q)/x^down
        u, w = p - down, q - down
        num = f"{coef(a, 'x' + sup(p))} {'+' if s > 0 else '−'} {coef(b, 'x' + ('' if q == 1 else sup(q)))}"
        pw = lambda c, n: "0" if c == 0 else n_(c) if n == 0 else coef(c, "x" if n == 1 else f"x{sup(n)}") if n > 0 else f"{n_(c)}/x{'' if n == -1 else sup(-n)}"
        def ex(*ts):
            if len({n for _, n in ts}) == 1:                       # two constants: one number
                ts = [(sum(c for c, _ in ts), ts[0][1])]
            return joined(*[pw(c, n) for c, n in ts])
        right = ex((a * u, u - 1), (s * b * w, w - 1))
        return say(rng, f"If f(x) = ({num})/x{sup(down)}, what is f′(x)?", right,
                   [(ex((a * u, u - 1), (-s * b * w, w - 1)), f"The power of x in the second term is negative, and so is the factor it brings down."),
                    (f"({ex((a * p, p - 1), (s * b * q, q - 1))})/({pw(down, down - 1)})", "The derivative of a quotient is not the quotient of the derivatives."),
                    (ex((a * u, u - 1), (s * b * w, w + 1)), "Subtract 1 from a negative exponent: it moves away from 0."), (ex((a * u, u), (s * b * w, w)), "Lower each exponent by 1.")],
                   f"Divide first: f(x) = {ex((a, u), (s * b, w))}. Then the power rule gives f′(x) = {right}. The quotient rule gives the same after more work.")
    if rng.random() < 0.5:
        n, c = rng.randint(3, 5), rng.choice([v for v in range(-7, 8) if v])
        k, p = rng.randint(2, 5), rng.randint(2, 3)
        if c == p:                                                 # two of the wrong options would then be equal
            raise Degenerate
        u = f"({poly([k, c])})"
        lo = coef(p, "x" if p == 2 else f"x{sup(p - 1)}")
        X = f"x{sup(p)}"
        right = f"{lo}{u}{sup(n)} + {n * k}{X}{u}{sup(n - 1)}"
        return say(rng, f"What is the derivative of f(x) = {X}{u}{sup(n)}?", right,
                   [(f"{lo}{u}{sup(n)} + {n}{X}{u}{sup(n - 1)}", f"The chain rule also multiplies by {k}, the derivative of {poly([k, c])}."), (f"{p * n * k}{'x' if p == 2 else 'x' + sup(p - 1)}{u}{sup(n - 1)}", "That multiplies the two derivatives. The product rule adds two terms."),
                    (f"{lo}{u}{sup(n)} + {n * k}{X}{u}{sup(n)}", f"The power of {u} drops by 1 when it is differentiated."), (f"{lo}{u}{sup(n - 1)} + {n * k}{X}{u}{sup(n - 1)}", "In the first term only the power of x is differentiated.")],
                   f"By the product rule, f′ = ({X})′·{u}{sup(n)} + {X}·({u}{sup(n)})′. The chain rule makes the last factor {n}{u}{sup(n - 1)}·{k}.")
    t = rng.choice(["sin", "cos"])
    a = rng.randint(2, 5)
    dt, s = ("cos", "+") if t == "sin" else ("sin", "−")
    e = f"e^({coef(a, 'x')})"
    right = f"{a}{e} {t}({k}x) {s} {k}{e} {dt}({k}x)"
    return say(rng, f"What is the derivative of f(x) = {e} {t}({k}x)?", right,
               [(f"{a}{e} {t}({k}x) {'−' if s == '+' else '+'} {k}{e} {dt}({k}x)", f"Check the sign: the derivative of {t} x is {'' if t == 'sin' else '−'}{dt} x."), (f"{'' if t == 'sin' else '−'}{a * k}{e} {dt}({k}x)", "That multiplies the two derivatives. The product rule adds two terms."),
                (f"{e} {t}({k}x) {s} {e} {dt}({k}x)", "The chain rule multiplies each term by the derivative of what is inside."), (f"{k}{e} {t}({k}x) {s} {a}{e} {dt}({k}x)", f"The factors are exchanged: differentiating {e} brings out {a}.")],
               f"By the product rule, f′ = ({e})′·{t}({k}x) + {e}·({t}({k}x))′. The chain rule brings {a} out of the first derivative and {k} out of the second.")


# =========================================================================== Unit 5

@topic("extreme_value_theorem")
def extreme_value(rng, d):
    """5.2: the Extreme Value Theorem, and what critical points do and do not tell."""
    a = rng.randint(-5, 3)
    b = a + rng.randint(3, 7)
    I = f"[{n_(a)}, {n_(b)}]"
    if d == "easy":
        return say(rng, f"The function f is continuous on the closed interval {I}. What does the Extreme Value Theorem guarantee?",
                   f"f has a greatest value and a least value on {I}.",
                   [(f"f′(c) = 0 for some number c between {n_(a)} and {n_(b)}.", "f may only rise, or have a corner at its highest point. Then f′ is never 0."), (f"f takes every value between f({n_(a)}) and f({n_(b)}) on {I}.", "True of a continuous function, but that is the Intermediate Value Theorem."),
                    (f"f has its greatest value at x = {n_(a)} or at x = {n_(b)}.", "The greatest value may also be reached inside the interval."), (f"f′(c) is equal to the average rate of change of f on {I} for some c.", "That is the Mean Value Theorem, and it needs f to be differentiable.")],
                   "A function that is continuous on a closed interval has at least one absolute maximum and at least one absolute minimum there. The theorem does not say where.")
    if d == "medium":
        k = rng.randint(1, 6)
        mid = rng.randint(a + 1, b - 1)
        out = b + rng.randint(1, 3) if rng.random() < 0.5 else a - rng.randint(1, 3)
        op = f"({n_(a)}, {n_(b)})"
        good = [(f"f(x) = {quo(k, out)} on {I}", f"{quo(k, out)} is undefined only at x = {n_(out)}, outside the interval, so it is continuous on {I}, which is closed"),
                (f"f(x) = |{xm(mid)}| on {I}", f"|{xm(mid)}| is continuous everywhere, and {I} is closed. A corner does no harm: the theorem asks only for continuity"), (f"f(x) = {k}{br(mid)}^(2/3) on {I}" if k > 1 else f"f(x) = {br(mid)}^(2/3) on {I}", f"the function is continuous everywhere, and {I} is closed. A cusp does no harm: the theorem asks only for continuity")]
        right, why = rng.choice(good)
        bad = [(f"f(x) = {quo(k, mid)} on {I}", f"f is not continuous at x = {n_(mid)}, inside the interval, and it grows without bound there."), (f"f(x) = {k}/{br(mid)}² on {I}", f"f is not continuous at x = {n_(mid)}, inside the interval. It has no greatest value."),
               (f"f(x) = {poly([1, 0, k])} on {op}" if a >= 0 or b <= 0 else f"f(x) = {poly([k, 1])} on {op}", "The interval is open, so the values that f approaches at its ends are never reached."), (f"f(x) = {quo(k, a)} on {I}", f"f is not defined at x = {n_(a)}, one end of the interval, and it grows without bound near it.")]
        return say(rng, "For which function and interval does the Extreme Value Theorem guarantee both an absolute maximum and an absolute minimum?", right, rng.sample(bad, 3), f"The theorem needs a function that is continuous on a closed interval. Here {why}.")
    if rng.random() < 0.45:
        c, k = rng.randint(-4, 6), nz(rng, -4, 4)
        v = rng.randint(-5, 9)
        p, q = rng.sample([1, 8, 27], 2)
        lo, hi = c - p, c + q
        most = "minimum" if k > 0 else "maximum"
        ask_far = rng.random() < 0.5
        far = lo if p > q else hi
        near = hi if far == lo else lo
        f = lambda x: v + k * round(abs(x - c) ** (1 / 3)) ** 2
        want = ("maximum" if most == "minimum" else "minimum") if ask_far else most
        ans = far if ask_far else c
        form = f"{n_(v)} {'+' if k > 0 else '−'} {'' if abs(k) == 1 else abs(k)}{br(c)}^(2/3)" if v else f"{("−" if k == -1 else "" if k == 1 else n_(k))}{br(c)}^(2/3)"
        wrong = [(f"x = {n_(near)}", f"f({n_(near)}) = {n_(f(near))}, and f({n_(ans)}) = {n_(f(ans))}."), (f"x = {n_(c if ask_far else far)}", f"f({n_(c if ask_far else far)}) = {n_(f(c if ask_far else far))}, and f({n_(ans)}) = {n_(f(ans))}."),
                 (f"f has no absolute {want}, because f′(x) is never 0", "A continuous function on a closed interval always has one. It can lie at an end, or where f′ does not exist.")]
        return say(rng, f"At what value of x does f(x) = {form} have its absolute {want} on the closed interval [{n_(lo)}, {n_(hi)}]?", f"x = {n_(ans)}", wrong,
                   f"f′ is never 0, but it does not exist at x = {n_(c)}, which is therefore a critical point. Compare the values there and at the ends: f({n_(lo)}) = {n_(f(lo))}, f({n_(c)}) = {n_(v)} and f({n_(hi)}) = {n_(f(hi))}.", est=110)
    kind = rng.choice(["nozero", "zero", "ends"])
    if kind == "nozero":
        return say(rng, f"The function f is differentiable for all real numbers, and f′(x) ≠ 0 for every x between {n_(a)} and {n_(b)}. Which statement about f on the closed interval {I} must be true?",
                   f"Its absolute maximum is at x = {n_(a)} or at x = {n_(b)}, and so is its absolute minimum.",
                   [("It has no absolute maximum and no absolute minimum, because it has no critical point.", "A differentiable function is continuous, so the Extreme Value Theorem applies. The ends are candidates too."), (f"Its absolute maximum is somewhere between x = {n_(a)} and x = {n_(b)}, not at an end.", "Inside the interval it could only be at a critical point, and there is none."),
                    (f"It takes the same value at x = {n_(a)} as at x = {n_(b)}, because it does not turn.", "Then the Mean Value Theorem would give a point where f′ is 0."), ("Its absolute maximum is 0, because the derivative is never equal to 0 inside.", "The derivative says nothing about the size of the values.")],
                   "f is differentiable, so it is continuous, and it has both extreme values on the closed interval. They can only be at critical points or at the ends, and there are no critical points inside.", est=110)
    c = rng.randint(a + 1, b - 1)
    if kind == "zero":
        return say(rng, f"The function f is differentiable for all real numbers, and f′({n_(c)}) = 0. Which statement must be true?", f"x = {n_(c)} is a critical point of f, and f may or may not have a relative extremum there.",
                   [(f"f has a relative maximum or a relative minimum at x = {n_(c)}, because its graph is level there.", f"f(x) = {br(c)}³ has a level tangent at x = {n_(c)} and no extremum there."), (f"f has its absolute maximum or its absolute minimum at x = {n_(c)}, because it is a critical point.", "A critical point is only a candidate. It may be neither."),
                    (f"The graph of f has a point of inflection at x = {n_(c)}, because its slope is 0 there.", "Inflection points are about f″ changing sign, not about f′ being 0.")],
                   f"A point where f′ is 0 or does not exist is a critical point. Every relative extremum is at a critical point, but not every critical point is a relative extremum: think of {br(c)}³.", est=100)
    return say(rng, f"The function f is continuous on {I} and has exactly one critical point between {n_(a)} and {n_(b)}, at x = {n_(c)}. Which statement must be true?", f"The absolute maximum of f on {I} is at x = {n_(a)}, x = {n_(b)} or x = {n_(c)}.",
               [(f"The absolute maximum of f on {I} is at x = {n_(c)}, the only critical point.", "The critical point may be a minimum, or neither, and the ends are candidates too."), (f"f has no absolute maximum on {I} unless f′({n_(c)}) = 0.", "The theorem needs only that f is continuous on a closed interval."),
                (f"The absolute maximum of f on {I} is at x = {n_(a)} or x = {n_(b)}, one of the ends.", f"It may be at the critical point x = {n_(c)}.")],
               "A continuous function on a closed interval has an absolute maximum, and it can only be at a critical point or at an end of the interval.", est=100)


_CONICS = [(1, 1, 1), (1, -1, 1), (1, 2, 2), (1, -2, 2), (1, 2, 3), (1, -2, 3), (2, 2, 1), (2, -2, 1)]


def _conic(rng):
    """A curve Ax² + Bxy + Cy² = K with a level tangent at a whole-number point (x0, y0)."""
    A, B, C = rng.choice(_CONICS)
    x0 = nz(rng, -4, 4)
    y0 = F(-2 * A * x0, B)
    if y0.denominator != 1:
        raise Degenerate
    y0 = int(y0)
    K = A * x0 * x0 + B * x0 * y0 + C * y0 * y0
    curve = f"{coef(A, 'x²')} {'+' if B > 0 else '−'} {'' if abs(B) == 1 else abs(B)}xy + {coef(C, 'y²')} = {K}"
    g = 2 if B % 2 == 0 else 1
    if B > 0:                             # −(2x + y)/(x + 2y), or (2x − y)/(x − 2y) when B is negative
        slope = f"−({joined(term(2 * A // g, 'x'), term(B // g, 'y'))})/({joined(term(B // g, 'x'), term(2 * C // g, 'y'))})"
    else:
        slope = f"({joined(term(2 * A // g, 'x'), term(B // g, 'y'))})/({joined(term(-B // g, 'x'), term(-2 * C // g, 'y'))})"
    return A, B, C, K, x0, y0, curve, slope


@topic("implicit_curves")
def implicit_behavior(rng, d):
    """5.12: critical points, rising and falling, and concavity on a curve given by an equation."""
    A, B, C, K, x0, y0, curve, slope = _conic(rng)
    den = B * x0 + 2 * C * y0
    s = lambda x, y: F(-(2 * A * x + B * y), B * x + 2 * C * y) if B * x + 2 * C * y else None
    P = lambda x, y: f"({n_(x)}, {n_(y)})"
    on = [(x, y) for x in range(-14, 15) for y in range(-14, 15) if A * x * x + B * x * y + C * y * y == K]
    intro = f"The curve {curve} has dy/dx = {slope}. "
    if d == "easy":
        flat = [p for p in on if s(*p) == 0]
        steep = [p for p in on if s(*p) is None]
        slanted = [p for p in on if s(*p)]
        wrong = [(P(*p), "The denominator of dy/dx is 0 there, so the tangent line is vertical.") for p in steep[:1]] + [(P(*p), f"dy/dx is {frac(s(*p))} there, not 0.") for p in rng.sample(slanted, min(3, len(slanted)))]
        off = (y0, x0) if (y0, x0) not in on else (x0, -y0)
        if off not in on:
            wrong.append((P(*off), "This point does not satisfy the equation of the curve."))
        q = rng.choice(flat)
        return say(rng, intro + "At which point on the curve is the tangent line horizontal?", P(*q), wrong[:4],
                   f"The tangent is horizontal where the numerator of dy/dx is 0 and the denominator is not. At {P(*q)} the numerator is 0 and the denominator is not, and the point satisfies the equation of the curve.", est=100)
    if d == "medium":
        pts = [p for p in on if s(*p) and abs(s(*p)) <= 9 and s(*p).denominator <= 6]
        if not pts:
            raise Degenerate
        x, y = rng.choice(pts)
        k = s(x, y)
        if rng.random() < 0.5:
            up = k > 0
            opt = lambda v, u: f"dy/dx = {frac(v)}, so y {'increases' if u else 'decreases'} as x increases."
            other = -k if abs(k) == 1 else 1 / k
            return say(rng, intro + f"Which describes the curve near the point {P(x, y)}?", opt(k, up),
                       [(opt(-k, not up), "Substitute both coordinates with their signs."), (opt(k, not up), f"A {'positive' if up else 'negative'} slope means that the curve {'rises' if up else 'falls'} from left to right."),
                        (opt(other, other > 0) if other != -k else opt(2 * k, up), "Put the numerator on top." if other != -k else "Substitute both coordinates and simplify."), (opt(-k, up), "The sign of dy/dx tells whether y increases or decreases.")],
                       f"Substituting x = {n_(x)} and y = {n_(y)} gives dy/dx = {frac(k)}. It is {'positive' if up else 'negative'}, so y {'increases' if up else 'decreases'} as x increases through {n_(x)}.")
        h = rng.choice([F(1, 10), F(-1, 10), F(1, 5), F(-1, 5)])
        ans = y + k * h
        return val(rng, intro + f"The line tangent to the curve at {P(x, y)} is used to approximate y at x = {n_(x + h)}. What is the approximation?", ans,
                   [(y - k * h, "Check the sign of the slope or of the change in x."), (y + h / k, "The slope is dy/dx, not its reciprocal."), (y + k, f"Multiply the slope by the change in x, {n_(h)}."), (k * h, "That is the change in y. Add it to the y-coordinate."), (y + h, "Multiply the change in x by the slope."), (y, "The line rises or falls between the two values of x.")],
                   f"At {P(x, y)} the slope is {frac(k)}. The change in x is {n_(h)}, so the line reaches {n_(y)} + ({frac(k)})·({n_(h)}) = {n_(ans)}." )
    second = F(-2 * A, den)
    up = second > 0
    kind = "minimum" if up else "maximum"
    opp = "maximum" if up else "minimum"
    ops = lambda word, v: f"A relative {word}, because d²y/dx² = {frac(v)}"
    g = 2 if B % 2 == 0 else 1
    top, bot = n_((2 * A if B < 0 else -2 * A) // g), n_(F(-den if B < 0 else den, g))      # as printed in dy/dx
    return say(rng, intro + f"At the point {P(x0, y0)}, dy/dx = 0. What does the curve have there?", ops(kind, second),
               [(ops(opp, second), f"A {'positive' if up else 'negative'} second derivative means that the curve is concave {'up' if up else 'down'} there."), (ops(opp, -second), f"Differentiate the numerator and use dy/dx = 0. Its derivative is {top}, and the denominator is {bot}."),
                (ops(kind, -second), f"A {'negative' if up else 'positive'} value would mean a relative {opp}. Check the sign of the denominator."), ("Neither, because d²y/dx² = 0", "y changes with x, but dy/dx = 0 at this point. The numerator still changes with x.")],
               f"Use the quotient rule. The numerator and dy/dx are both 0 at the point, so what remains is the derivative of the numerator, {top}, over the denominator, {bot}. So d²y/dx² = {frac(second)}, and the curve is concave {'up' if up else 'down'} at a level tangent.", est=130)


@topic("graphs_of_derivatives")
def f_and_derivatives(rng, d):
    """5.8 and 5.9: the shape of f from the signs of f′ and f″, and three graphs to tell apart."""
    if d == "easy":
        a, b, c = sorted(rng.sample(range(-5, 7), 3))
        # f′ and f″ signs on four intervals: every combination once
        rows = [("+", "+"), ("+", "−"), ("−", "+"), ("−", "−")]
        order = rng.choice([[("+", "−"), ("−", "−"), ("−", "+"), ("+", "+")], [("−", "+"), ("+", "+"), ("+", "−"), ("−", "−")], [("−", "−"), ("−", "+"), ("+", "+"), ("+", "−")], [("+", "+"), ("+", "−"), ("−", "−"), ("−", "+")]])
        ivs = [f"x < {n_(a)}", f"{n_(a)} < x < {n_(b)}", f"{n_(b)} < x < {n_(c)}", f"x > {n_(c)}"]
        want = rng.randrange(4)
        words = lambda p: f"{'rising' if p[0] == '+' else 'falling'} and concave {'up' if p[1] == '+' else 'down'}"
        return say(rng, f"The table gives the signs of f′ and f″ for a function f. On which interval is the graph of f {words(order[want])}?", ivs[want],
                   [(ivs[i], f"There f′ is {'positive' if order[i][0] == '+' else 'negative'} and f″ is {'positive' if order[i][1] == '+' else 'negative'}: the graph is {words(order[i])}.") for i in range(4) if i != want],
                   f"The graph {'rises where f′ is positive' if order[want][0] == '+' else 'falls where f′ is negative'}, and it is concave {'up where f″ is positive' if order[want][1] == '+' else 'down where f″ is negative'}. Both hold only for {ivs[want]}.",
                   table("Signs of f′ and f″", ["Interval", "f′", "f″"], [[iv, *o] for iv, o in zip(ivs, order)]))
    if d == "medium":
        cu = GR.Cubic(rng)
        r, s, mid = cu.mid - cu.w, cu.mid + cu.w, cu.mid
        up = cu.A < 0                                    # f rises between the turning points
        side = "above" if up else "below"
        fig = G.stimulus(cu.fig([]))
        fig["figure"]["alt"] = fig["figure"]["alt"].replace("Points marked on the curve: . ", "")
        return say(rng, "The graph of the function f is shown. Which describes the graph of f′?", f"It crosses the x-axis at x = {n_(r)} and x = {n_(s)}, and it is {side} the axis between them.",
                   [(f"It crosses the x-axis at x = {n_(r)} and x = {n_(s)}, and it is {'below' if up else 'above'} the axis between them.", f"Between x = {n_(r)} and x = {n_(s)} the graph of f {'rises' if up else 'falls'}, so f′ is {'positive' if up else 'negative'} there."),
                    (f"It has its high and low points at x = {n_(r)} and x = {n_(s)}, where f has them too.", "Where f has a high or low point with a level tangent, f′ is 0. It crosses the axis there."),
                    (f"It crosses the x-axis only once, at x = {n_(mid)}, and it turns around at x = {n_(r)} and x = {n_(s)}.", f"The slope of f at x = {n_(mid)} is not 0. That is where f is steepest, so f′ has its {'high' if up else 'low'} point there.")],
                   f"f has level tangents at x = {n_(r)} and x = {n_(s)}, so f′ is 0 there. Between them f {'rises' if up else 'falls'}, so f′ is {'positive' if up else 'negative'}.", fig)
    w, c = rng.choice([1, F(3, 2)]), rng.randint(-1, 1)
    sgn = rng.choice([1, -1])
    if rng.random() < 0.5:
        k = F(1, 2) if w == F(3, 2) else F(3, 4)
        f0 = lambda x: float(sgn * k) * ((x - c) ** 3 / 3 - float(w * w) * (x - c)) * 1.5
        f1 = lambda x: float(sgn * k) * ((x - c) ** 2 - float(w * w)) * 1.5
        f2 = lambda x: float(sgn * k) * 2 * (x - c) * 1.5
        xr, yr = (c - 3, c + 3, 1), (-4, 4, 1)
        zeros1, zero2 = [c - float(w), c + float(w)], c
    else:
        A = rng.choice([2, 3])
        q = math.pi / 3
        f0 = lambda x: sgn * A * math.sin(q * (x - c))
        f1 = lambda x: sgn * A * q * math.cos(q * (x - c))
        f2 = lambda x: -sgn * A * q * q * math.sin(q * (x - c))
        raise Degenerate                                   # f and f″ would be mirror images: two readings
    names = ["A", "B", "C"]
    rng.shuffle(names)
    fs = dict(zip(names, (f0, f1, f2)))
    style = {"A": {}, "B": {"dashed": True}, "C": {"style": "dotted"}}
    lines = [G.fn(L, fs[L], xr[0], xr[1], n=28, color=col, **style[L]) for L, col in zip("ABC", ("accent", "ink", "ink"))]
    hits = lambda fn: [round(x, 2) for x in _crossings(fn, xr[0], xr[1])]
    alt = "Three curves. " + " ".join(f"Curve {L} ({'solid' if L == 'A' else 'dashed' if L == 'B' else 'dotted'}) {_say_curve(fs[L], xr, yr)}." for L in "ABC") + " " + GR.axis_words(xr, yr)
    fig = G.graph("Graphs A, B and C", "x", "y", xr, yr, lines=lines, legend=True, alt=GR.plain(alt))
    opt = lambda t: f"f is {t[0]}, f′ is {t[1]} and f″ is {t[2]}"
    n = names
    return say(rng, "The graphs of a function f and of its first two derivatives, f′ and f″, are shown. Which is which?", opt(n),
               [(opt((n[1], n[0], n[2])), f"Where graph {n[1]} turns, at x = {n_(c)}, graph {n[0]} is not 0. Its derivative would have to be."), (opt((n[2], n[1], n[0])), f"Graph {n[2]} is a line, so its derivative is a constant."),
                (opt((n[0], n[2], n[1])), f"Graph {n[0]} turns twice, so its derivative is 0 twice. Graph {n[2]} is 0 only once."), (opt((n[1], n[2], n[0])), f"Then f″, the derivative of the line {n[2]}, would be a constant, and graph {n[0]} is not one.")],
               f"Graph {n[0]} has level tangents exactly where graph {n[1]} crosses the x-axis, so {n[1]} is its derivative. Graph {n[1]} is level at x = {n_(c)}, where graph {n[2]} crosses the axis, so {n[2]} is the derivative of {n[1]}.", G.stimulus(fig), est=110)


def _crossings(fn, lo, hi, n=600):
    xs = [lo + (hi - lo) * i / n for i in range(n + 1)]
    out = []
    for u, v in zip(xs, xs[1:]):
        if fn(u) == 0:
            out.append(u)
        elif fn(u) * fn(v) < 0:
            out.append((u + v) / 2)
    if fn(xs[-1]) == 0:
        out.append(xs[-1])
    return out


def _say_curve(fn, xr, yr):
    """What the curve does inside the window, from left to right."""
    lo, hi = xr[0], xr[1]
    xs = [lo + (hi - lo) * i / 240 for i in range(241)]
    seen = [x for x in xs if yr[0] - 1e-9 <= fn(x) <= yr[1] + 1e-9]
    a, b = seen[0], seen[-1]
    turns = [x for u, x, v in zip(xs, xs[1:], xs[2:]) if (fn(x) - fn(u)) * (fn(v) - fn(x)) < 0 and yr[0] <= fn(x) <= yr[1]]
    pt = lambda x: f"({n_(round(x, 1))}, {n_(round(fn(x), 1))})"
    zero = [x for x in _crossings(fn, lo, hi) if a - 0.05 <= x <= b + 0.05]
    said = f"starts at {pt(a)}"
    if turns:
        said += ", turns at " + " and ".join(pt(x) for x in turns)
    else:
        said += ", is a straight line"
    return said + f", ends at {pt(b)} and crosses the x-axis at x = " + " and x = ".join(n_(round(x, 1)) for x in zero)


_MODELS = [("C(x) is the average cost, in dollars, of making one chair when a workshop makes x chairs a week", "C", "chairs a week", "average cost", "dollars per chair", "min"),
           ("T(x) is the time, in minutes, that a delivery takes when the van drives at x miles per hour on average", "T", "miles per hour", "time", "minutes", "min"),
           ("P(x) is the profit, in dollars per day, of a bakery that charges x cents for a roll", "P", "cents a roll", "profit", "dollars per day", "max"),
           ("Y(x) is the harvest, in crates per acre, of an orchard with x trees per acre", "Y", "trees per acre", "harvest", "crates per acre", "max")]


@topic("optimization_meaning")
def optimum_meaning(rng, d):
    """5.11: what a greatest or least value says in its setting, and when it is not at a critical point."""
    if d == "easy":
        what, L, unit, name, vu, kind = rng.choice([_MODELS[0], _MODELS[2], _MODELS[3]])
        x0, v = rng.choice(range(30, 91, 5)), rng.choice(range(20, 99, 4))
        least = "least" if kind == "min" else "greatest"
        sign = "positive" if kind == "min" else "negative"
        turn = "from negative to positive" if kind == "min" else "from positive to negative"
        return say(rng, f"{what}. For x > 0, {L}′(x) is 0 only at x = {x0}, where it changes {turn}, and {L}({x0}) = {v}. What does this say?",
                   f"The {least} possible {name} is {v} {vu}, at {x0} {unit}.",
                   [(f"The {least} possible {name} is {x0} {vu}, at {v} {unit}.", f"The input and the output have changed places: x = {x0} is the input."), (f"The {'greatest' if kind == 'min' else 'least'} possible {name} is {v} {vu}, at {x0} {unit}.", f"{L}′ changes {turn}, so {L} {'falls and then rises' if kind == 'min' else 'rises and then falls'}."),
                    (f"At {x0} {unit} the {name} is 0 {vu}, because {L}′({x0}) = 0.", f"{L}′ is the rate of change of the {name}, not the {name} itself.")],
                   f"{L} {'falls until' if kind == 'min' else 'rises until'} x = {x0} and {'rises' if kind == 'min' else 'falls'} afterward, so its {least} value is {L}({x0}) = {v}.")
    a = rng.choice([1, 2, 3])
    p = rng.randint(4, 12)
    c = rng.randint(5, 60)
    f = lambda x: -a * x * x + 2 * a * p * x + c
    form = f"{'−' if a == 1 else f'−{a}'}x² + {2 * a * p}x + {c}"
    if d == "medium":
        cap = p + rng.randint(2, 6)
        off = p + rng.choice([-2, -1, 1, 2])
        return say(rng, f"With x extra rows of seats a theater takes in R(x) = {form} hundred dollars per show, for 0 ≤ x ≤ {cap}. How many extra rows bring in the most, and why?",
                   f"{p} rows, because R′({p}) = 0 and R″ is negative.",
                   [(f"{off} rows, because R′({off}) = 0 and R″ is negative.", f"R′({off}) = {2 * a * p} − {2 * a * off} = {n_(2 * a * (p - off))}, not 0."), (f"{p} rows, because R′({p}) = 0 and R″ is positive.", f"R″(x) = −{2 * a} is negative. With a positive R″ the value at x = {p} would be the least one."),
                    (f"{cap} rows, because more seats always bring in more.", f"R falls after x = {p}: R({cap}) = {f(cap)}, less than R({p}) = {f(p)}."), (f"{a * p} rows, because R′(0) = {2 * a * p}.", f"R′(x) = {2 * a * p} − {2 * a}x is 0 at x = {p}.")],
                   f"R′(x) = {2 * a * p} − {2 * a}x is 0 at x = {p}, and R″(x) = −{2 * a} < 0, so R({p}) = {f(p)} is the greatest value. R(0) = {c} and R({cap}) = {f(cap)} are smaller.")
    cap, c = p - rng.randint(1, 3), -c                             # with nothing baked, carried or printed there is a loss
    form = f"{'−' if a == 1 else f'−{a}'}x² + {2 * a * p}x − {-c}"
    ans = f(cap)
    if ans < 5:
        raise Degenerate
    what = rng.choice([("A stall can bake at most {0} trays of bread a day. Its profit from x trays is", "profit", "dollars"), ("A boat can carry at most {0} passengers. The profit from a trip with x passengers is", "profit", "dollars"), ("A press can print at most {0} posters an hour. The profit from printing x posters an hour is", "profit", "dollars per hour")])
    return val(rng, f"{what[0].format(cap)} P(x) = {form} {what[2]}. What is the greatest {what[1]} it can reach, in {what[2]}?", ans,
               [(f(p), f"That is P({p}), where P′ is 0. But x cannot be greater than {cap}."), (c, f"That is P(0). P rises from there."), (f(cap) - c, "The constant term belongs to P as well."), (f(cap) - 2 * c, "The constant term is subtracted."), (p, "That is where P′ is 0, not the greatest value."), (cap, "That is the value of x, not of P."), (f(cap - 1), f"P still rises between {cap - 1} and {cap}."), (2 * a * p * cap, "The term with x² has been left out.")],
               f"P′(x) = {2 * a * p} − {2 * a}x is positive for every x less than {p}, so P rises on the whole interval 0 ≤ x ≤ {cap}. Its greatest value is at the end: P({cap}) = {n_(ans)}.", est=100)


# =========================================================================== Unit 6

_RATES = [("Water flows into a tank, or out of it when the rate is negative. The graph shows the rate R", "R", "liters per minute", "liters", "minutes", "water in the tank", "min"),
          ("Sand is added to a pile, or taken away when the rate is negative. The graph shows the rate R", "R", "tons per hour", "tons", "hours", "sand in the pile", "h"),
          ("People enter a hall, or leave it when the rate is negative. The graph shows the net rate R", "R", "people per minute", "people", "minutes", "people in the hall", "min")]


@topic("accumulation_of_change")
def rate_area(rng, d):
    """6.1: the area under a graph of a rate is a change in the amount, with its units."""
    what, L, ru, au, tu, thing, short = rng.choice(_RATES)
    if d == "easy":
        rate, amount, per = rng.choice([("liters per minute", "liters", "minutes"), ("gallons per hour", "gallons", "hours"), ("kilometers per hour", "kilometers", "hours"), ("dollars per day", "dollars", "days"), ("kilograms per week", "kilograms", "weeks")])
        a = rng.randint(0, 3)
        b = a + rng.randint(3, 7)
        one = per[:-1]
        return say(rng, f"A rate R(t) is measured in {rate}, and t is measured in {per}. In what units is the area of the region between the graph of R and the t-axis from t = {a} to t = {b}?", amount[0].upper() + amount[1:],
                   [(rate[0].upper() + rate[1:], "Those are the units of the height of the region, not of its area."), (f"{rate[0].upper() + rate[1:]} per {one}", "Those are the units of the slope of the graph, not of an area."), (f"{amount[0].upper() + amount[1:]} times {per}", f"The width is measured in {per}, and the height is already divided by {per}.")][rng.randrange(3):][:2] + [(per[0].upper() + per[1:], "Those are the units of the width of the region, not of its area.")],
                   f"An area is a height times a width: {rate} times {per} gives {amount}. The area is the amount that has accumulated.")
    bl, _ = GR._vel(rng)
    fig = bl.fig(f"Rate of change of the amount of {thing}" if thing.startswith(("water", "sand")) else "Rate of change of the number of people", L, xl=f"t ({'hours' if tu == 'hours' else 'minutes'})", yl="R")
    stem = f"{what}, in {ru}, for 0 ≤ t ≤ {n_(bl.hi)}. "
    if d == "medium":
        T = rng.choice([x for x in bl.corners() if x >= 3 and bl.block(x, -1)["x0"] > 0])
        net = bl.area(0, T).q
        size = sum(abs(bl.area(max(0, b["x0"]), min(T, b["x1"])).q) for b in bl.blocks if b["x0"] < T)
        gain = sum(max(0, bl.area(max(0, b["x0"]), min(T, b["x1"])).q) for b in bl.blocks if b["x0"] < T)
        if abs(net) == size or net == 0:
            raise Degenerate
        start = rng.randint(12, 40)
        low = min(bl.area(0, x).q for x, _ in bl.zeros() + [(bl.hi, True)])
        if start + low < 1 or (au == "people" and net.denominator > 1):
            raise Degenerate
        wrong = [(start + size, "Where the rate is negative the amount falls. Subtract that area."), (net, "That is the change. Add it to the amount at the start."), (start + gain, "The amount that leaves has to be subtracted."), (start - net, "Check the sign of the change."), (start + 2 * net, "The area of a triangle is half its base times its height."), (start + bl.value(T), "The height of the graph is a rate. The amount comes from the area.")]
        if au == "people":                                         # nobody counts half a person
            wrong = [w for w in wrong if F(w[0]).denominator == 1]
        return val(rng, stem + f"At t = 0 there are {start} {au}{'' if au == 'people' else ' of ' + thing.split()[0]}{' in the hall' if au == 'people' else ''}. How many {'are there' if au == 'people' else au + ' are there'} at t = {n_(T)}?", start + net,
                   wrong,
                   f"The change is the signed area from 0 to {n_(T)}: {GR._areas_why(bl, 0, T)}. That is {n_(net)}, so the amount is {start} {sg(net) if net.denominator == 1 else ('+ ' if net > 0 else '− ') + n_(abs(net))} = {n_(start + net)}.", G.stimulus(fig), est=110)
    ups = [x for x, ch in bl.zeros() if ch]
    want = rng.choice(["greatest", "least"])
    cands = [0, bl.hi] + ups
    amt = {x: bl.area(0, x).q if x else F(0) for x in cands}
    order = sorted(cands, key=lambda x: amt[x], reverse=want == "greatest")
    if abs(amt[order[0]] - amt[order[1]]) < F(1, 2) or (au == "people" and any(v.denominator > 1 for v in amt.values())):
        raise Degenerate
    peak = [b["pts"][1][0] for b in bl.blocks if b["kind"] == "tri" and (b["h"] > 0) == (want == "greatest")]
    wrong = [(f"t = {n_(x)}", f"The {'number' if au == 'people' else 'amount'} is {'greater' if want == 'greatest' else 'smaller'} at t = {n_(order[0])}: compare the areas above and below the axis.") for x in order[1:]] + [(f"t = {n_(x)}", "There the rate, not the amount, has an extreme value.") for x in peak if x not in cands]
    return say(rng, stem + f"At what time is the {'number of ' + thing if au == 'people' else 'amount of ' + thing} {want}?", f"t = {n_(order[0])}", wrong,
               f"The amount rises while R is positive and falls while R is negative, so its extreme values are at the start, at the end or where R changes sign. Changes since t = 0: " + ", ".join(f"t = {n_(x)}: {n_(amt[x])}" for x in sorted(cands)) + ".", G.stimulus(fig), est=120)


_SUMMANDS = [("√x", lambda u: f"√({u})", "√"), ("ln x", lambda u: f"ln({u})", "ln"), ("x³", lambda u: f"({u})³", "cube"), ("1/x", lambda u: f"1/({u})", "inv"), ("eˣ", lambda u: f"e^({u})", "exp"), ("sin x", lambda u: f"sin({u})", "sin")]


@topic("riemann_notation")
def sigma_sums(rng, d):
    """6.3: Riemann sums in summation notation, and the integral they approach."""
    if d == "easy":
        w, a, n = rng.choice([(F(1, 2), rng.randint(0, 3), 4), (2, rng.randint(0, 3), 4), (3, rng.randint(0, 2), 3), (F(1, 2), rng.randint(0, 3), 3), (F(1, 4), rng.randint(0, 2), 4)])
        side = rng.choice(["left", "right"])
        b = a + n * w
        xs = [a + i * w + (w if side == "right" else 0) for i in range(n)]
        terms = " + ".join(f"f({n_(x)})" for x in xs)
        what = lambda s, lo, hi, k: f"A {s} Riemann sum with {k} subintervals for {the('f(x)', lo, hi)}"
        return say(rng, f"What is the sum {n_(w)}·[{terms}]?", what(side, a, b, n),
                   [(what("right" if side == "left" else "left", a, b, n), f"The first height is f({n_(xs[0])}), at the {side} end of the first subinterval."), (what(side, xs[0], xs[-1], n - 1), f"There are {n} heights, so there are {n} subintervals, and together they are {n_(n * w)} long."),
                    (what("midpoint", a, b, n), f"The middle of the first subinterval is {dec(a + w / F(2))}, not {n_(xs[0])}."), (what(side, a, a + n, n), f"Each subinterval is {n_(w)} long, not 1.")][: 4 if w != 1 else 3],
                   f"There are {n} heights, each times the width {n_(w)}, so the interval is {n_(n * w)} long. The heights are taken at the {side} ends: {', '.join(n_(x) for x in xs)}. So the interval runs from {n_(a)} to {n_(b)}.")
    fx, at, key = rng.choice(_SUMMANDS)
    a, L = rng.randint(1, 4), rng.randint(2, 6)
    b = a + L
    if d == "medium":
        u = f"{a} + {L}k/n"
        S = lambda width, body: f"The sum from k = 1 to n of ({width})·{body}"
        return say(rng, f"The interval from {a} to {b} is divided into n subintervals of equal width. Which is the right Riemann sum for {the(fx, a, b)}?", S(f"{L}/n", at(u)),
                   [(S("1/n", at(u)), f"The interval is {L} long, so each subinterval has width {L}/n."), (S(f"{L}/n", at(f"{L}k/n")), f"The first subinterval starts at {a}, not at 0."), (S(f"{L}/n", at(f"{a} + k/n")), f"Each step moves x by {L}/n, not by 1/n."), (S(f"{L}/n", at(f"{a} + {L}/n")), f"The heights are taken at {L}/n, 2·{L}/n, 3·{L}/n and so on from {a}: the k is missing."), (S(f"{b}/n", at(f"{a} + {b}k/n")), f"The width of a subinterval is ({b} − {a})/n.")],
                   f"Each subinterval has width ({b} − {a})/n = {L}/n. The right end of the kth one is {a} + k·({L}/n), and the height there is {at(u)}.")
    k0 = rng.choice([1, 1, rng.randint(2, 5)])
    u = f"{a} + {L}k/n"
    fmt = {"√": "√x", "ln": "ln x", "cube": "x³", "inv": "1/x", "exp": "eˣ", "sin": "sin x"}[key]
    m0 = lambda k, e: e if k == 1 else (f"{k}/x" if e == "1/x" else f"{k}{e}" if e[0] in "x√e" else f"{k} {e}")
    summand = f"({k0 * L}/n)·{at(u)}"
    right = over(m0(k0, fmt), a, b)
    wrong = [(over(m0(k0 * L, fmt), a, b), f"The width {L}/n becomes dx. It is not a factor of the function as well."), (over(m0(k0, fmt), 0, L), f"x = {a} + {L}k/n starts near {a}, not near 0."), (over(m0(k0, fmt), a, a + 1), f"As k runs from 1 to n, x runs from {a} to {a} + {L}."), (over(m0(k0, fmt), a, L) if L > a and L != b else over(m0(k0, fmt), L, b), f"The last value of x is {a} + {L} = {b}, and the first is near {a}.")]
    if k0 > 1:
        wrong.append((over(fmt, a, b), f"The factor is {k0 * L}/n = {k0}·({L}/n). Only {L}/n is the width."))
    return say(rng, f"Which integral is equal to the limit, as n approaches ∞, of the sum from k = 1 to n of {summand}?", right, wrong[:4] if k0 == 1 else [wrong[0], wrong[1], wrong[-1], wrong[2]],
               f"The numbers {a} + {L}k/n divide the interval from {a} to {b} into n parts of width {L}/n." + (f" The factor {k0 * L}/n is {k0} times that width, so {k0} stays in front." if k0 > 1 else "") + f" The heights are {m0(k0, at('x')) if key not in ('√', 'ln', 'cube', 'inv', 'exp', 'sin') else m0(k0, fmt)}, so the limit is {right}.", est=110)


@topic("trig_antiderivatives")
def trig_integrals(rng, d):
    """6.8: antiderivatives that come from the derivatives of tan, cot, sec and csc."""
    table_ = {"sec²x": ("tan x", "sec x tan x"), "csc²x": ("−cot x", "−csc x cot x"), "sec x tan x": ("sec x", "tan x"), "csc x cot x": ("−csc x", "−cot x")}
    if d == "easy":
        f, k = rng.choice(list(table_)), rng.randint(2, 9)
        F0 = table_[f][0]
        neg = F0[1:] if F0.startswith("−") else "−" + F0
        third = {"sec²x": ("(1/3) sec³x", "The power rule does not apply: the derivative of sec x is not 1."), "csc²x": ("(1/3) csc³x", "The power rule does not apply: the derivative of csc x is not 1."), "sec x tan x": ("(1/2) tan²x", "The derivative of tan²x is 2 tan x sec²x."), "csc x cot x": ("(1/2) cot²x", "The derivative of cot²x is −2 cot x csc²x.")}[f]
        opt = lambda b: _kt(k, b) + " + C"
        tq = third[0].split(" ", 1)
        q = F(k, int(tq[0][3]))
        third_txt = f"{'' if q == 1 else str(q) + ' ' if q.denominator == 1 else f'({q}) '}{tq[1]} + C"
        cross = {"sec²x": "sec x", "csc²x": "−csc x", "sec x tan x": "tan x", "csc x cot x": "−cot x"}[f]
        return say(rng, f"What is the indefinite integral of {_kt(k, f)} dx?", opt(F0),
                   [(opt(neg), f"Check the sign: the derivative of {F0.lstrip('−')} is {_TRIG[F0.lstrip('−').split()[0]][0]}."), (opt(cross), f"The derivative of {cross.lstrip('−')} is {_TRIG[cross.lstrip('−').split()[0]][0]}."), (third_txt, third[1])],
                   f"The derivative of {F0} is {f}. The constant {k} stays in front.")
    if d == "medium":
        k = rng.randint(1, 6)
        f, a, b, v, text = rng.choice([("sec²x", "0", "π/4", 1.0, "1"), ("sec²x", "0", "π/3", math.sqrt(3), "√3"), ("sec²x", "π/4", "π/3", math.sqrt(3) - 1, None), ("csc²x", "π/4", "π/2", 1.0, "1"), ("csc²x", "π/6", "π/2", math.sqrt(3), "√3"), ("sec x tan x", "0", "π/3", 1.0, "1"), ("sec x tan x", "0", "π/4", math.sqrt(2) - 1, None), ("csc x cot x", "π/6", "π/2", 1.0, "1")])
        root = "√3" if f == "sec²x" else "√2"
        show = lambda c: coef(c, text) if text in ("√3",) else str(c) if text == "1" else (f"{c}({root} − 1)" if c > 1 else f"{root} − 1")
        F0 = table_[f][0]
        ends = {"sec²x": {"0": "0", "π/4": "1", "π/3": "√3"}, "csc²x": {"π/4": "−1", "π/2": "0", "π/6": "−√3"}, "sec x tan x": {"0": "1", "π/3": "2", "π/4": "√2"}, "csc x cot x": {"π/6": "−2", "π/2": "−1"}}[f]
        val_ = {"0": 0.0, "1": 1.0, "2": 2.0, "√3": math.sqrt(3), "√2": math.sqrt(2), "−1": -1.0, "−2": -2.0, "−√3": -math.sqrt(3)}
        top, bot = ends[b], ends[a]
        wrong = [((-k * v, "−" + (show(k) if not show(k).startswith("√") or text else f"({show(k)})")), "Subtract the value at the lower limit from the value at the upper limit."), ((k * (val_[top] + val_[bot]), _sum(k, top, bot)), "Subtract the value at the lower limit. Do not add it."), ((k * val_[top], _mul(k, top)), "Subtract the value at the lower limit."), ((k * val_[bot], _mul(k, bot)), "Use the value at the upper limit as well."),
                 ((2 * k * v, show(2 * k)), f"An antiderivative of {f} is {F0}, with no factor of 2."), ((k * v / 2, frac(F(k, 2)) if text == "1" else show(k // 2) if k % 2 == 0 else f"{coef(k, '√3')}/2" if text else f"{'' if k == 1 else k}({root} − 1)/2"), f"An antiderivative of {f} is {F0}. The power rule does not apply.")]
        return val(rng, f"What is the value of {the(_kt(k, f), a, b)}?", (k * v, show(k)), wrong, f"An antiderivative of {f} is {F0}. At {b} it is {top}, and at {a} it is {bot}. The difference{f' times {k}' if k > 1 else ''} is {show(k)}.")
    k = rng.randint(2, 7)
    kind = rng.choice(["tan2", "cot2", "split", "split2", "chain"])
    if kind in ("tan2", "cot2"):
        t, s = ("tan", "sec") if kind == "tan2" else ("cot", "csc")
        F0 = "tan x − x" if kind == "tan2" else "−cot x − x"
        kF = f"{k} tan x − {k}x + C" if kind == "tan2" else f"−{k} cot x − {k}x + C"
        return say(rng, f"What is the indefinite integral of {k} {t}²x dx?", kF,
                   [(f"({F(k, 3)}) {t}³x + C" if k % 3 else f"{'' if k == 3 else k // 3}{' ' if k != 3 else ''}{t}³x + C", f"The power rule does not apply: the derivative of {t} x is not 1."), (f"{k} tan x + C" if kind == "tan2" else f"−{k} cot x + C", f"{t}²x is {s}²x − 1. The 1 has to be integrated too."),
                    (f"{k} tan x + {k}x + C" if kind == "tan2" else f"−{k} cot x + {k}x + C", f"{t}²x is {s}²x − 1, not {s}²x + 1."), (f"{2 * k} tan x sec²x + C" if kind == "tan2" else f"−{2 * k} cot x csc²x + C", "That is the derivative of the function. The question asks for an antiderivative.")],
                   f"No rule fits {t}²x as it stands. Rewrite it as {s}²x − 1. An antiderivative of {s}²x is {'tan x' if kind == 'tan2' else '−cot x'}, and one of 1 is x.")
    if kind == "split":
        return say(rng, f"What is the indefinite integral of ({k} + sin x)/cos²x dx?", f"{k} tan x + sec x + C",
                   [(f"{k} tan x − sec x + C", "The derivative of sec x is sec x tan x, with a plus sign."), (f"{k} sec x + tan x + C", "1/cos²x is sec²x, and its antiderivative is tan x."), (f"({k}x − cos x)/sin²x + C", "The integral of a quotient is not the quotient of the integrals."), (f"{k} tan x + tan²x + C", "sin x/cos²x is sec x tan x, and its antiderivative is sec x.")],
                   f"Split the fraction: {k}/cos²x = {k} sec²x, and sin x/cos²x = sec x tan x. Their antiderivatives are {k} tan x and sec x.")
    if kind == "split2":
        return say(rng, f"What is the indefinite integral of ({k} − cos x)/sin²x dx?", f"−{k} cot x + csc x + C",
                   [(f"−{k} cot x − csc x + C", "An antiderivative of csc x cot x is −csc x, and here it is subtracted."), (f"{k} cot x + csc x + C", "The derivative of cot x is −csc²x."), (f"−{k} csc x + cot x + C", "1/sin²x is csc²x, and its antiderivative is −cot x."), (f"({k}x − sin x)/cos²x + C", "The integral of a quotient is not the quotient of the integrals.")],
                   f"Split the fraction: {k}/sin²x = {k} csc²x, and cos x/sin²x = csc x cot x. Their antiderivatives are −{k} cot x and −csc x, and the second is subtracted.")
    a = rng.randint(2, 6)
    c = F(k, a)
    cs = "" if c == 1 else f"{c} " if c.denominator == 1 else f"({c}) "
    f, F1, w = rng.choice([("sec²", "tan", "sec"), ("sec tan", "sec", "tan")])
    body = f"sec²({a}x)" if f == "sec²" else f"sec({a}x) tan({a}x)"
    return say(rng, f"What is the indefinite integral of {k} {body} dx?", f"{cs}{F1}({a}x) + C",
               [(f"{k * a} {F1}({a}x) + C", f"Divide by {a}, the derivative of {a}x. Multiplying is for derivatives."), (f"{k} {F1}({a}x) + C", f"Its derivative has an extra factor of {a}."), (f"{cs}{w}({a}x) + C", f"The derivative of {w} u is {'sec u tan u' if w == 'sec' else 'sec²u'}."), (f"−{cs}{F1}({a}x) + C", f"Check the sign: the derivative of {F1} u is {'sec²u' if F1 == 'tan' else 'sec u tan u'}.")],
               f"With u = {a}x, dx is du/{a}. The derivative of {F1} u is {'sec²u' if f == 'sec²' else 'sec u tan u'}, so the integral is ({k}/{a}) {F1}({a}x) + C{'' if math.gcd(k, a) == 1 else f' = {cs}{F1}({a}x) + C'}.")


def _mul(k, s):
    """k·s for s one of 0, ±1, ±2, ±√3, √2."""
    neg, s = s.startswith("−"), s.lstrip("−")
    if s == "0":
        return "0"
    out = str(k * int(s)) if s.isdigit() else coef(k, s)
    return "−" + out if neg else out


def _sum(k, s, t):
    """k·(s + t) written out."""
    if "0" in (s, t):
        return _mul(k, s if t == "0" else t)
    if s.lstrip("−").isdigit() and t.lstrip("−").isdigit():
        return n_(k * (int(s.replace("−", "-")) + int(t.replace("−", "-"))))
    b = _mul(k, t)
    return f"{_mul(k, s)} {'−' if b.startswith('−') else '+'} {b.lstrip('−')}"


@topic("division_and_squares")
def divide_or_square(rng, d):
    """6.10: long division and completing the square."""
    if d == "easy":
        if rng.random() < 0.5:
            c, q0 = nz(rng, -5, 5), nz(rng, -5, 6)
            q1, r = rng.randint(1, 4), nz(rng, -7, 7)
            num = [q1, q0 - q1 * c, r - q0 * c]
            if num[2] == 0:
                raise Degenerate
            quo = poly([q1, q0])
            R = lambda v: f"{'+' if v > 0 else '−'} {abs(v)}/({xm(c)})"
            return say(rng, f"Long division is used to rewrite ({poly(num)})/({xm(c)}) before integrating. What is the result?", f"{quo} {R(r)}",
                       [(f"{quo} {R(-r)}", f"Check the remainder: it is the value of the numerator at x = {n_(c)}."), (f"{poly([q1, num[1]])} {R(num[2])}", "The first step of the division changes the next coefficient as well."), (f"{poly([q1, -q0])} {R(r)}", f"Multiply back: {br(c)}({poly([q1, -q0])}) does not give the term in x."), (f"{quo} {'+' if r > 0 else '−'} {abs(r)}", f"The remainder still has to be divided by {xm(c)}.")],
                       f"{poly(num)} = {br(c)}({quo}) {sg(r)}. Dividing by {xm(c)} leaves {quo} {R(r)}, and each term can be integrated.")
        h, a = nz(rng, -6, 6), rng.randint(2, 7)
        q = [1, -2 * h, h * h + a * a]
        return say(rng, f"To find the indefinite integral of 1/({poly(q)}) dx, the square is completed first. What is the denominator then?", f"{br(h)}² + {a * a}",
                   [(f"{br(-h)}² + {a * a}", f"Expanding {br(-h)}² gives the term {n_(2 * h)}x, with the wrong sign."), (f"{br(h)}² + {q[2]}", f"The {h * h} in {br(h)}² has already used part of {q[2]}."), (f"{br(2 * h)}² + {a * a}", f"Halve the coefficient of x before squaring."), (f"{br(h)}² − {a * a}", f"{q[2]} − {h * h} is positive.")],
                   f"Half of the coefficient of x is {n_(-h)}, and its square is {h * h}. So {poly(q)} = {br(h)}² + {a * a}, which leads to an arctangent.")
    if d == "medium":
        if rng.random() < 0.5:
            c, q1 = rng.randint(1, 4), rng.choice([2, 4, 6])
            q0, r, b = nz(rng, -4, 5), nz(rng, -5, 6), rng.randint(1, 4)
            num = [q1, q0 + q1 * c, r + q0 * c]
            if 0 in num:
                raise Degenerate
            whole = F(q1, 2) * b * b + q0 * b
            ratio = F(b + c, c)
            L = lambda A, k, g: (float(A) + k * math.log(float(g)), (f"{n_(A)} " if A else "") + (("+ " if k > 0 else "− ") if A else ("" if k > 0 else "−")) + ("" if abs(k) == 1 else f"{abs(k)} ") + ln(g))
            return val(rng, f"What is the value of {the(f'({poly(num)})/(x + {c})', 0, b)}?", L(whole, r, ratio),
                       [(L(whole, -r, ratio), "Check the sign of the remainder in the division."), (L(whole, r, b + c), f"Subtract ln {c}, the value at x = 0." if c > 1 else "Check the value at x = 0."), (L(2 * whole - q0 * b, r, ratio), f"The antiderivative of {q1}x is {coef(q1 // 2, 'x²')}."), (L(whole, r + q0 * c, ratio), "The remainder is not the constant term of the numerator."), ((float(whole), n_(whole)), "The remainder contributes a logarithm."), (L(F(q1, 2) * b * b + num[1] * b, r, ratio), "The first step of the division changes the next coefficient as well.")],
                       f"Long division gives {poly([q1, q0])} {'+' if r > 0 else '−'} {abs(r)}/(x + {c}). An antiderivative is {poly([q1 // 2, q0, 0])} {'+' if r > 0 else '−'} {'' if abs(r) == 1 else f'{abs(r)} '}ln|x + {c}|. From 0 to {b} it changes by {L(whole, r, ratio)[1]}.", est=120)
        a, h, k = rng.randint(1, 5), nz(rng, -5, 5), rng.randint(1, 6)
        q = [1, -2 * h, h * h + a * a]
        lo, hi, ang = rng.choice([(h, h + a, F(1, 4)), (h - a, h, F(1, 4)), (h - a, h + a, F(1, 2))])
        ans = F(k, a) * ang
        P = lambda v: (float(v) * math.pi, pi(v))
        return val(rng, f"What is the value of {the(f'{k}/({poly(q)})', lo, hi)}?", P(ans),
                   [(P(ans * a), f"The substitution u = {xm(h) if a == 1 else f'({xm(h)})/{a}'} leaves a factor of 1/{a}."), (P(F(k, a * a) * ang), f"Only one factor of 1/{a} is left over."), (P(2 * ans), "arctan 1 is π/4, not π/2."), (P(ans / 2), "Evaluate the arctangent at both limits." if ang == F(1, 2) else "arctan 1 is π/4, not π/8."), (P(ang), f"The factors {k} and 1/{a} are missing." if a > 1 else f"The factor {k} is missing."), ((float(ans) * 180, n_(ans * 180)), "The arctangent is an angle in radians.")],
                   f"{poly(q)} = {br(h)}² + {a * a}. An antiderivative is {'' if F(k, a) == 1 else n_(F(k, a)) if F(k, a).denominator == 1 else f'({F(k, a)})'}{' ' if F(k, a) != 1 else ''}arctan({xm(h) if a == 1 else f'({xm(h)})/{a}'}). The arctangent goes from {'−π/4' if lo != h else '0'} to {'π/4' if hi != h else '0'}, so the integral is {pi(ans)}.", est=120)
    h, a, k = nz(rng, -5, 5), rng.randint(2, 6), rng.randint(1, 6)
    if rng.random() < 0.5:
        c0 = a * a - h * h
        parts = [n_(c0) if c0 else "", term(2 * h, "x"), "−x²"]              # start with a positive term where there is one
        inside = J(*(parts if c0 > 0 else [parts[1], parts[2], parts[0]] if h > 0 else [parts[2], parts[1], parts[0]]))
        K = "" if k == 1 else f"{k} "
        A = f"({xm(h)})/{a}"
        return say(rng, f"What is the indefinite integral of {k}/√({inside}) dx?", f"{K}arcsin({A}) + C",
                   [(f"{K}arcsin(({xm(-h)})/{a}) + C", "Check the sign when you complete the square."), (f"{'' if F(k, a) == 1 else (n_(F(k, a)) if F(k, a).denominator == 1 else f'({F(k, a)})') + ' '}arcsin({A}) + C", f"The factor 1/{a} belongs to the arctangent. Under a square root it cancels."), (f"{K}arctan({A}) + C", "The arctangent comes from a sum of squares with no root."), (f"{2 * k}√({inside}) + C", "The power rule would need the derivative of the inside as a factor.")],
                   f"Completing the square, {inside} = {a * a} − {br(h)}². With u = {A}, {k}/√({a * a} − {br(h)}²) dx becomes {k}/√(1 − u²) du, and its antiderivative is {K}arcsin u + C.", est=120)
    # (2x + b)/(quadratic): a logarithm and an arctangent
    p = nz(rng, -6, 6)
    q = [1, -2 * h, h * h + a * a]
    num = [2, p - 2 * h]
    if num[1] == 0:
        raise Degenerate
    A = f"({xm(h)})/{a}"
    ar = F(p, a)
    cs = lambda v: ("+ " if v > 0 else "− ") + ("" if abs(v) == 1 else f"{abs(v)} " if v.denominator == 1 else f"({abs(v)}) ") + "arctan("
    body = lambda sign, v, inner=A: f"{sign}ln({poly(q)}) {cs(v)}{inner}) + C"
    return say(rng, f"What is the indefinite integral of ({poly(num)})/({poly(q)}) dx?", body("", ar),
               [(body("", -ar), "Check the sign of the part that is left after 2x " + sg(-2 * h) + " is split off."), (body("", F(p)), f"The substitution u = {A} leaves a factor of 1/{a}."), (f"ln({poly(q)}) + C", f"The numerator is not the derivative of the denominator: {n_(p)} is left over."), (body("", F(num[1], a)), f"First split off 2x {sg(-2 * h)}, the derivative of the denominator. Only {n_(p)} is left.")],
               f"The derivative of the denominator is 2x {sg(-2 * h)}. Write the numerator as (2x {sg(-2 * h)}) {sg(p)}. The first part gives ln({poly(q)}). For the second, {poly(q)} = {br(h)}² + {a * a}, which gives {cs(ar).removeprefix("+ ").replace("− ", "−")}{A}).", est=140)


@topic("choose_integration_method")
def integral_procedure(rng, d):
    """6.14: which method finds the integral?"""
    a, b, n = rng.randint(2, 9), rng.randint(2, 9), rng.randint(2, 5)
    if d == "easy":
        u = f"x² + {a}"
        pairs = [(f"x·e^({u})", f"x dx is half of du"), (f"x({u}){sup(n + 1)}", "x dx is half of du"), (f"x/({u})", "x dx is half of du"), (f"x√({u})", "x dx is half of du")]
        right, why = rng.choice(pairs)
        bad = [(f"e^({u})", "There is no factor x to make du = 2x dx."), (f"√({u})", "There is no factor x to make du = 2x dx."), (f"x²/({u})", "The numerator is x², not x. Divide first."), (f"1/({u})", "There is no factor x to make du = 2x dx. This one leads to an arctangent.")]
        return say(rng, f"For which function does the substitution u = {u} lead directly to its integral?", f"f(x) = {right}", [(f"f(x) = {t}", k) for t, k in rng.sample(bad, 3)],
                   f"With u = {u}, du = 2x dx. The function must contain the factor x: here {why}, and the rest is a function of u.")
    SU, LD, SQ, EX = (lambda u: f"The substitution u = {u}"), "Long division", "Completing the square", "Multiplying out, then the power rule"
    if d == "medium":
        h = nz(rng, -4, 4)
        q = poly([1, -2 * h, h * h + a * a])
        kind = rng.choice(["ln", "div", "square", "expand", "sub"])
        if kind == "ln":
            f, right, why = f"(ln x){sup(n)}/x", SU("ln x"), f"du = dx/x is a factor of the integrand, so it becomes u{sup(n)} du"
            wrong = [(LD, "The numerator is not a polynomial."), (EX, "There is nothing to multiply out."), (SU("1/x"), "Then du = −dx/x², which is not a factor here.")]
        elif kind == "div":
            f, right, why = f"(x² + {b})/(x + {a})", LD, f"the numerator has a higher degree than the denominator. The division leaves x − {a} and a constant over x + {a}"
            wrong = [(SQ, "The denominator is linear. There is no square to complete."), (SU(f"x² + {b}"), "Then du = 2x dx, and there is no such factor."), ("The power rule for each part of the fraction", "The integral of a quotient is not the quotient of the integrals.")]
        elif kind == "square":
            f, right, why = f"1/({q})", SQ, f"the denominator becomes {br(h)}² + {a * a}, which leads to an arctangent"
            wrong = [(LD, "The numerator already has the lower degree."), (SU(q), f"Then du = (2x {sg(-2 * h)}) dx, and there is no such factor."), ("The power rule with the exponent −1", "The denominator is a quadratic, not x to a power.")]
        elif kind == "expand":
            f, right, why = f"(x² + {a})²", EX, f"the product x⁴ + {2 * a}x² + {a * a} is a sum of powers of x"
            wrong = [(SU(f"x² + {a}"), "Then du = 2x dx, and there is no factor x."), (LD, "This is a product, not a quotient."), (SQ, f"x² + {a} is already written with a square.")]
        else:
            f, right, why = f"sin{sup(n)}x cos x", SU("sin x"), f"du = cos x dx is a factor of the integrand, so it becomes u{sup(n)} du"
            wrong = [(SU("cos x"), f"Then du = −sin x dx, and sin{'' if n == 2 else sup(n - 1)}{' ' if n == 2 else ''}x is left over, which is not a power of u." if n % 2 == 0 else f"Then du = −sin x dx, and sin{sup(n - 1)}x still has to be rewritten. u = sin x is direct."), (EX, "There is nothing to multiply out."), ("The power rule for each factor", "The integral of a product is not the product of the integrals.")]
            if n % 2:
                raise Degenerate
        return say(rng, f"Which method leads most directly to the indefinite integral of {f} dx?", right, wrong, f"{'Here ' if why.startswith('du') else ''}{why if why.startswith('du') else why[0].upper() + why[1:]}.")
    k = rng.randint(2, 6)
    s = rng.choice([-1, 1])
    c = rng.randint(1, 5)
    kind = rng.choice(["which_atan", "which_ln", "algebra"])
    if kind == "algebra":
        # (x² + bx + c)/√x: rewriting as powers
        A, B = rng.randint(2, 7), rng.randint(2, 7)
        e = lambda q, x: ("" if q == 1 else f"{q}" if F(q).denominator == 1 else f"({q})") + x
        right = f"{e(F(2 * A, 5), 'x^(5/2)')} + {e(F(2 * B, 3), 'x^(3/2)')} + C"
        return say(rng, f"What is the indefinite integral of ({A}x² + {B}x)/√x dx?", right,
                   [(f"({e(F(A, 3), 'x³')} + {e(F(B, 2), 'x²')})/√x + C", "The integral of a quotient is not the quotient of the integrals. Divide each term by √x first."), (f"{e(F(3 * A, 2), '√x')} + {e(F(B, 2), 'x^(−1/2)')} + C", "That is the derivative of the function. The question asks for an antiderivative."), (f"{e(F(5 * A, 2), 'x^(5/2)')} + {e(F(3 * B, 2), 'x^(3/2)')} + C", "Divide by the new exponent, do not multiply."), (f"{A}x^(3/2) + {B}√x + C", "That is the function, rewritten. Each term still has to be integrated.")],
                   f"Divide each term by x^(1/2): the function is {A}x^(3/2) + {B}x^(1/2). The power rule gives {right}.")
    forms = {f"x/(x² + {a})": ("ln", "u = x² + " + str(a) + " gives a logarithm"), f"1/(x² + {a * a})": ("arctan", "a sum of squares in the denominator gives an arctangent"), f"1/√({a * a} − x²)": ("arcsin", "a difference of squares under a root gives an arcsine"), f"x/√({a * a} − x²)": ("power", f"u = {a * a} − x² gives a power of u"), f"1/(x + {a})": ("ln2", f"u = x + {a} gives a logarithm"), f"(x + 1)/(x² + {a * a})": ("both", "it splits into a logarithm and an arctangent")}
    want = "arctan" if kind == "which_atan" else "ln"
    name = {"arctan": "an arctangent and no logarithm", "ln": "a logarithm and no inverse trigonometric function"}[want]
    right = next(t for t, v in forms.items() if v[0] == want)
    wrong = [(f"f(x) = {t}", f"Here {v[1]}.") for t, v in forms.items() if t != right and not (want == "ln" and v[0] == "ln2")]
    return say(rng, f"Which function has an antiderivative that contains {name}?", f"f(x) = {right}", rng.sample(wrong, 3), f"For {right}, {forms[right][1]}. The forms look alike, so check the numerator and the root before choosing a method.")


# =========================================================================== Unit 7

@topic("general_solution")
def separable_general(rng, d):
    """7.6: separating the variables and finding the general solution."""
    k = rng.randint(2, 9)
    if d == "easy":
        n = rng.choice([2, 3, 4])
        X = f"x{sup(n)}"
        good = [(f"dy/dx = {X}y", f"dy/y = {X} dx"), (f"dy/dx = {k}x/y²", f"y² dy = {k}x dx"), ("dy/dx = xy + x", "dy/(y + 1) = x dx"), (f"dy/dx = e^(x − y)", "e^y dy = eˣ dx"), (f"dy/dx = y² cos x", "dy/y² = cos x dx"), (f"dy/dx = {k}y − xy", f"dy/y = ({k} − x) dx")]
        bad = [(f"dy/dx = x + {k}y", "A sum of a function of x and a function of y is not a product of the two."), ("dy/dx = xy + 1", "xy + 1 cannot be written as a function of x times a function of y."), (f"dy/dx = {X} − y²", "A difference of a function of x and a function of y is not a product of the two."), ("dy/dx = x + y²", "A sum of a function of x and a function of y is not a product of the two."), ("dy/dx = (x + y)/x", "This is 1 + y/x, and the 1 cannot be combined with y/x into a product."), ("dy/dx = ln(x + y)", "The logarithm of a sum does not split into a function of x and a function of y.")]
        right, sep = rng.choice(good)
        return say(rng, "Which differential equation can be solved by separating the variables?", right, rng.sample(bad, 3), f"All the y's can go on one side and all the x's on the other: {sep}. In the others x and y are joined by a sum that does not factor.")
    if d == "medium":
        n = rng.choice([1, 2, 3])
        c = rng.randint(1, 6)
        e = F(c, n + 1)
        X = "x" if n == 1 else f"x{sup(n)}"
        up = f"x{sup(n + 1)}"
        ex = lambda q: coef(q, up) if q.denominator == 1 else (f"{up}/{q.denominator}" if q.numerator == 1 else f"{q.numerator}{up}/{q.denominator}")
        f = coef(c, X + "y")
        return say(rng, f"What is the general solution of dy/dx = {f}?", f"y = Ce^({ex(e)})",
                   [(f"y = e^({ex(e)}) + C", "The constant is added to the exponent, and e to a sum is a product. So C multiplies."), (f"y = {ex(e)} + C", f"That solves dy/dx = {coef(c, X)}. Divide by y before integrating."), (f"y = Ce^({ex(F(c))})", f"The antiderivative of {coef(c, X)} is {ex(e)}."), (f"y = Ce^({coef(c, X)})", f"The right side has to be integrated: the antiderivative of {coef(c, X)} is {ex(e)}.")],
                   f"Separate: dy/y = {coef(c, X)} dx. Integrating gives ln|y| = {ex(e)} + C₁, so |y| = e^({ex(e)})·e^(C₁). Writing C for ±e^(C₁) gives y = Ce^({ex(e)}).", est=100)
    kind = rng.choice(["square", "exp", "root", "shift"])
    if kind == "square":
        a = 2 * rng.randint(1, 5)
        h = a // 2
        T = coef(h, "x²")
        return say(rng, f"What is the general solution, for y ≠ 0, of dy/dx = {a}xy²?", f"y = −1/({T} + C)",
                   [(f"y = −1/({T}) + C", "Solve for y last. The constant belongs with the terms in x, inside the fraction."), (f"y = Ce^({T})", f"That solves dy/dx = {a}xy. Here dy is divided by y², not by y."), (f"y = 1/({T} + C)", "The antiderivative of 1/y² is −1/y."), (f"y = −1/({coef(a, 'x²')} + C)", f"The antiderivative of {a}x is {T}.")],
                   f"Separate: dy/y² = {a}x dx. Integrating gives −1/y = {T} + C, so y = −1/({T} + C).", est=110)
    if kind == "exp":
        a = 2 * rng.randint(1, 4)
        T = coef(a // 2, "x²")
        return say(rng, f"What is the general solution of dy/dx = {a}xe^(−y)?", f"y = ln({T} + C)",
                   [(f"y = ln({T}) + C", "Take the logarithm last. The constant is inside it."), (f"y = −ln({T} + C)", "Dividing by e^(−y) gives e^y, and its antiderivative is e^y."), (f"y = Ce^({T})", f"That solves dy/dx = {a}xy."), (f"y = e^({T} + C)", "To undo e^y, take a logarithm.")],
                   f"Separate: e^y dy = {a}x dx. Integrating gives e^y = {T} + C, so y = ln({T} + C).", est=110)
    if kind == "root":
        a = rng.randint(2, 8)
        T = coef(a, "x²") if a > 1 else "x²"
        return say(rng, f"What is the general solution, for y > 0, of dy/dx = {a}x/y?", f"y = √({T} + C)",
                   [(f"y = √({T}) + C", "Take the root last. The constant is under it."), (f"y = {T} + C", "Integrating y dy gives y²/2, not y."), (f"y = √({coef(2 * a, 'x²')} + C)", f"y²/2 = {lead(F(a, 2), 'x²')} + C₁. Multiply by 2: the term becomes {T}."), (f"y = Ce^({ 'x²' if a == 2 else coef(F(a, 2), 'x²') if a % 2 == 0 else f'{a}x²/2'})", f"That solves dy/dx = {a}xy.")],
                   f"Separate: y dy = {a}x dx. Integrating gives y²/2 = {'' if a == 2 else (str(a // 2) if a % 2 == 0 else f'({a}/2)')}x² + C₁. Multiplying by 2 and writing C for 2C₁ gives y² = {T} + C, and y > 0 chooses the positive root.", est=110)
    b, a = rng.randint(1, 9), rng.randint(2, 6)
    s = rng.choice([1, -1])
    E = "x" if s * a == 1 else coef(s * a, "x")
    f = f"{a}(y − {b})" if s > 0 else f"{a}({b} − y)"
    return say(rng, f"What is the general solution of dy/dx = {f}?", f"y = {b} + Ce^({E})",
               [(f"y = {b} + Ce^({coef(-s * a, 'x')})", f"Check the sign: ln|y − {b}| = {E} + C₁."), (f"y = Ce^({E}) − {b}", f"Solve for y by adding {b}."), (f"y = Ce^({E})", f"The antiderivative of 1/(y − {b}) is ln|y − {b}|, not ln|y|."), (f"y = {b} + e^({E}) + C", "The constant is added to the exponent, so it becomes a factor.")],
               f"Separate: dy/(y − {b}) = {n_(s * a)} dx. Integrating gives ln|y − {b}| = {E} + C₁, so y − {b} = Ce^({E}).", est=110)


# =========================================================================== Unit 8

@topic("area_in_y")
def area_in_y(rng, d):
    """8.5: areas between curves given as functions of y."""
    if d == "easy":
        a = rng.randint(1, 5)
        c = a * a
        ans = F(4 * a ** 3, 3)
        half = rng.random() < 0.5
        if half:
            return val(rng, f"What is the area of the region in the first quadrant bounded by the curve x = y², the y-axis and the line y = {a}?", F(a ** 3, 3),
                       [(a ** 3, "Integrating y² gives y³/3."), (F(2 * a ** 3, 3), f"That is the area on the other side of the curve, inside the rectangle {a} by {c}."), (c, f"That is the length of the longest slice, at y = {a}."), (F(ans, 1), "The region lies between the curve and the y-axis, in the first quadrant only."), (2 * a, "Integrate y². Do not differentiate it."), (F(a ** 3, 2), "The antiderivative of y² is y³/3, not y³/2."), (F(a * a, 2), "The width of a slice at height y is y², not y."), (F(a ** 3, 4), "The antiderivative of y² is y³/3, not y³/4.")],
                       f"A horizontal slice at height y runs from x = 0 to x = y². The area is {the('y²', 0, a, 'y')}, which is {a}³/3 = {n_(F(a ** 3, 3))}.")
        return val(rng, f"What is the area of the region enclosed by the parabola x = y² and the line x = {c}?", ans,
                   [(ans / 2, f"y runs from −{a} to {a}, not from 0."), (F(2 * a ** 3, 3), f"That is the area between the curve and the y-axis. The region lies between the curve and x = {c}."), (2 * a ** 3, f"That is the area of the whole rectangle {c} by {2 * a}."), (F(2 * c ** 3, 3), f"The limits are values of y: y² = {c} at y = ±{a}."), (ans * 2, f"y runs from −{a} to {a}, so the width is counted twice here.")],
                   f"The line meets the curve at y = −{a} and y = {a}. A horizontal slice runs from x = y² to x = {c}, so the area is {the(f'({c} − y²)', -a, a, 'y')}, which is {n_(ans)}.")
    b = rng.randint(1, 4)
    a = rng.randint(1, 3)
    # x = y² and x = (b − a) y + ab : meet at y = −a, y = b
    s, t = b - a, a * b
    if s == 0:
        raise Degenerate
    lineq = joined(term(s, "y"), str(t)) if s > 0 else joined(str(t), term(s, "y"))
    if d == "medium":
        ans = F((a + b) ** 3, 6)
        ylo, yhi = -a, b
        xs = (a * a, b * b)
        return say(rng, f"The graphs of x = y² and x = {lineq} meet at ({xs[0]}, {n_(-a)}) and ({xs[1]}, {b}). Which integral gives the area of the region that they enclose?", over(f"({lineq} − y²)", ylo, yhi, "y"),
                   [(over(f"(y² − {('(' + lineq + ')')})", ylo, yhi, "y"), "Subtract the curve on the left from the one on the right. Between the points the line is on the right."), (over(f"({lineq} − y²)", min(xs), max(xs), "y") if xs[0] != xs[1] else over(f"({lineq} − y²)", 0, yhi, "y"), "The integral is in y, so its limits are the y-coordinates of the points."), (over(f"({lineq} − y²)", 0, yhi, "y"), f"The region also has a part below the x-axis, down to y = {n_(ylo)}."), (over(f"(√x − ({lineq.replace("y", "x")}))", min(xs), max(xs)), "The line has not been solved for y, and below the x-axis the curve is y = −√x.")],
                   f"Slice horizontally. Between y = {n_(ylo)} and y = {yhi}, for example at y = 0, the line (x = {t}) is to the right of the curve (x = 0). The width of a slice is the right x minus the left x.")
    if rng.random() < 0.5:
        ans = F((a + b) ** 3, 6)
        whole = lambda y: F(s * y * y, 2) + t * y - F(y ** 3, 3)
        return val(rng, f"What is the area of the region enclosed by the graphs of x = y² and x = {lineq}?", ans,
                   [(whole(b), f"The graphs also meet at y = {n_(-a)}. That is only the part above the x-axis."), (-whole(-a), f"That is only the part below the x-axis. The graphs also meet at y = {b}."), (abs(whole(b) + whole(-a)), "Subtract the value at the lower limit."), (F((a + b) ** 3, 3), "The antiderivative of y is y²/2."), (F(b ** 3 + a ** 3, 3), "That is the area between the curve and the y-axis. Subtract it from the area under the line."), (F(s * (b * b - a * a), 2) + t * (a + b), "That is the integral of the line alone.")],
                   f"y² = {lineq} gives y = {n_(-a)} and y = {b}. The line is on the right between them, so the area is {the(f'({lineq} − y²)', -a, b, 'y')}, which is {n_(ans)}.", est=120)
    # y = √x, y = c − x, the x-axis: one integral in y, two in x
    h = rng.randint(1, 4)
    c = h * h + h
    ans = c * h - F(h * h, 2) - F(h ** 3, 3)
    return say(rng, f"The region R is bounded by the graph of y = √x, the line y = {c} − x and the x-axis. The two graphs meet at ({h * h}, {h}). Which expression gives the area of R as a single integral?", over(f"({c} − y − y²)", 0, h, "y"),
               [(over(f"({c} − x − √x)", 0, c), "The upper edge of R is the root on the left and the line on the right. One integral in x cannot do that."), (over(f"(y² − ({c} − y))", 0, h, "y"), "Subtract the left edge from the right edge. The line is on the right."), (over(f"({c} − y − y²)", 0, h * h, "y"), f"The limits are y-coordinates. The highest point of R is at y = {h}."), (over(f"({c} − y − √y)", 0, h, "y"), "Solve y = √x for x: x = y².")],
               f"A horizontal slice at height y runs from the curve x = y² on the left to the line x = {c} − y on the right, for y from 0 to {h}. In x, two integrals would be needed. (The area is {n_(ans)}.)", est=120)


@topic("several_crossings")
def area_crossings(rng, d):
    """8.6: regions between graphs that cross more than twice."""
    if d == "easy":
        a = rng.randint(0, 2)
        b = a + rng.randint(1, 4)
        c = b + rng.randint(1, 4)
        P, N = rng.randint(4, 15), rng.randint(2, 12)
        if P == N:
            raise Degenerate
        return val(rng, f"The graphs of f and g meet at x = {a}, x = {b} and x = {c} and at no other points between. The integral of f(x) − g(x) is {P} from {a} to {b} and −{N} from {b} to {c}. What is the total area of the two regions between the graphs from x = {a} to x = {c}?", P + N,
                   [(P - N, f"Between {b} and {c} the graph of g is on top. An area is positive, so add {N}."), (P, "That is the area of the first region alone."), (N, "That is the area of the second region alone."), (N - P, "Areas are added, whichever graph is on top."), (P * N, "Add the two areas, do not multiply them."), (P + 2 * N, f"The second region has area {N}. Count it once."), (2 * P + N, f"The first region has area {P}. Count it once."), (F(P + N, 2), "Both regions count in full.")],
                   f"Where the integral of f − g is negative, g is the upper graph, and the area is the opposite of the integral. The total is {P} + {N} = {P + N}.")
    if d == "medium":
        a = rng.randint(1, 4)
        s = rng.choice([1, -1])
        if rng.random() < 0.5:
            f = f"y = x³ − {coef(a * a, 'x')}"
            q = f"What is the total area of the regions enclosed by the graph of {f} and the x-axis?"
            pts = f"x³ − {coef(a * a, 'x')} = 0 at x = −{a}, 0 and {a}"
        else:
            q = f"What is the total area of the regions enclosed by the graphs of y = x³ and y = {coef(a * a, 'x')}?"
            pts = f"x³ = {coef(a * a, 'x')} at x = −{a}, 0 and {a}"
        ans = F(a ** 4, 2)
        return val(rng, q, ans,
                   [(0, "The two regions lie on opposite sides, so one integral over the whole interval cancels them."), (F(a ** 4, 4), "That is the area of one of the two regions."), (F(3 * a ** 4, 2), "Subtract the integral of x³ from that of the line."), (a ** 4, "The antiderivative of x³ is x⁴/4, and that of x is x²/2."), (F(a ** 4, 1) + F(a ** 4, 4), "On each side subtract the lower graph from the upper one."), (F(a ** 4, 8), "Each region has area a⁴/4, where a is the point where the graphs meet.")],
                   f"{pts}. On each side of 0 the area is {n_(F(a ** 4, 4))}: the integral from 0 to {a} of ({coef(a * a, 'x')} − x³) is {n_(F(a ** 4, 2))} − {n_(F(a ** 4, 4))}. The graphs change places at 0, so the two areas are added: {n_(ans)}.", est=110)
    r, t = sorted(rng.sample(range(1, 5), 2))
    p = poly([1, -(r + t), r * t, 0])
    I1 = F(r ** 4, 4) - F((r + t) * r ** 3, 3) + F(r * t * r * r, 2)
    If = lambda x: F(x ** 4, 4) - F((r + t) * x ** 3, 3) + F(r * t * x * x, 2)
    I2 = If(t) - I1
    if rng.random() < 0.5:
        ans = I1 - I2
        fr = lambda v: frac(v)
        return val(rng, f"The graph of f(x) = {p} meets the x-axis at x = 0, x = {r} and x = {t}. What is the total area of the regions between the graph and the x-axis from x = 0 to x = {t}?", ans,
                   [(I1 + I2, f"The graph is below the axis between {r} and {t}. That part of the integral is negative, and an area is not."), (I1, "That is the area of the first region alone."), (-I2, "That is the area of the second region alone."), (abs(I1 + I2), "The regions lie on opposite sides of the axis, so their areas have to be found separately."), (2 * I1, "The two regions do not have the same area."), (2 * -I2, "The two regions do not have the same area.")],
                   f"f is positive between 0 and {r} and negative between {r} and {t}. The integral is {fr(I1)} on the first interval and {fr(I2)} on the second. The total area is {fr(I1)} + {fr(-I2)} = {fr(ans)}.", fmt=frac, est=130)
    return say(rng, f"The graph of f(x) = {p} meets the x-axis at x = 0, x = {r} and x = {t}. Which expression does NOT give the total area of the regions between the graph and the x-axis from x = 0 to x = {t}?", over("f(x)", 0, t),
               [(over("|f(x)|", 0, t), "This does give the area: the absolute value turns the part below the axis upward."), (f"{over('f(x)', 0, r)} plus {over('−f(x)', r, t)}", "This does give the area: the sign is reversed where the graph is below the axis."), (f"{over('f(x)', 0, r)} plus {over('f(x)', t, r)}", "This does give the area: reversing the limits changes the sign of the second part.")],
               f"Between x = {r} and x = {t} the graph lies below the axis, so the integral of f(x) counts that region as negative.", est=110)


@topic("cross_section_shapes")
def section_shapes(rng, d):
    """8.7 and 8.8: solids whose cross sections are squares, rectangles, triangles or semicircles."""
    shapes = {"squares": (F(1), "", "the square of the side", "s²"), "semicircles with their diameters in the base": (F(1, 8), "π", "π/8 times the square of the diameter", "(π/8)s²"),
              "equilateral triangles with one side in the base": (F(1, 4), "√3", "√3/4 times the square of the side", "(√3/4)s²"), "isosceles right triangles with one leg in the base": (F(1, 2), "", "half the square of the leg", "(1/2)s²"),
              "rectangles whose height is twice the side in the base": (F(2), "", "twice the square of the side in the base", "2s²"), "rectangles whose height is half the side in the base": (F(1, 2), "", "half the square of the side in the base", "(1/2)s²")}
    U = {"": 1.0, "π": math.pi, "√3": math.sqrt(3)}
    def out(q, u):
        q = F(q)
        if u == "":
            return float(q), n_(q)
        return float(q) * U[u], ("" if q.numerator == 1 else str(q.numerator)) + u + ("" if q.denominator == 1 else f"/{q.denominator}")
    if d == "easy":
        name = rng.choice(list(shapes))
        k, u, words, short = shapes[name]
        w = rng.randint(2, 8)
        n1 = name.split(" ")[0]
        one = {"squares": "a square", "semicircles": "a semicircle", "equilateral": "an equilateral triangle", "isosceles": "an isosceles right triangle", "rectangles": "a rectangle"}[n1]
        tail = {"squares": "", "semicircles": " with its diameter in the base", "equilateral": " with one side in the base", "isosceles": " with one leg in the base", "rectangles": " whose height is " + ("twice" if k == 2 else "half") + " its side in the base"}[n1]
        s2 = w * w
        return val(rng, f"The base of a solid is a region in the xy-plane, and each cross section perpendicular to the x-axis is {one}{tail}. At one value of x the base is {w} units wide. What is the area of the cross section there?", out(k * s2, u),
                   [(out(s2, ""), "That is a square. Use the area formula of the shape named.") if name != "squares" else (out(4 * w, ""), "That is the perimeter of the square."), (out(F(1, 2) * s2, u), "Check the area formula of the shape: the factor is not 1/2.") if k != F(1, 2) else (out(s2, u), "The factor 1/2 is missing."), (out(k * w, u), f"The side has to be squared."), (out(2 * k * s2, u), "Check the area formula: this is twice the area."), (out(F(1, 2) * s2, "π"), f"The width of {w} is the diameter, so the radius is {n_(F(w, 2))}." if u == "π" else "That is for a semicircle with this radius."), (out(k * s2 / 2, u), "Check the area formula: this is half of the area.")],
                   f"The area is {words}: {short} with s = {w} gives {out(k * s2, u)[1]}. Integrating such areas along the x-axis gives the volume.")
    name = rng.choice(list(shapes))
    k, u, words, short = shapes[name]
    if d == "medium":
        if rng.random() < 0.5:
            c, a = rng.randint(1, 3), rng.randint(1, 4)
            side, base, I, lim = coef(c, "x"), f"the line y = {coef(c, 'x')} and the x-axis from x = 0 to x = {a}", F(c * c * a ** 3, 3), a
            sq = coef(c * c, "x²")
        else:
            c, a = rng.randint(1, 3), rng.randint(2, 8)
            side, base, I, lim = coef(c, "√x"), f"the graph of y = {coef(c, '√x')} and the x-axis from x = 0 to x = {a}", F(c * c * a * a, 2), a
            sq = coef(c * c, "x")
        area1 = F(c * a * a, 2) if "√" not in side else None
        return val(rng, f"The base of a solid is the region between {base}. Cross sections perpendicular to the x-axis are {name}. What is the volume of the solid?", out(k * I, u),
                   [(out(I, ""), "That gives squares. Use the area formula of the shape named.") if name != "squares" else (out(I, "π"), "Cross sections that are squares have no π in their area."), (out(2 * k * I, u), "Check the area formula: this is twice the volume."), (out(k * I / 2, u), "Check the area formula: this is half of the volume."), (out(k * I * (3 if "√" not in side else 2), u), f"The antiderivative of {'x² is x³/3' if '√' not in side else 'x is x²/2'}."), (out(F(1, 2) * I, "π"), "The side in the base is the diameter, not the radius." if u == "π" else "That is for semicircles with the side as radius."), (out(k * c * F(a * a, 2), u) if "√" not in side else out(k * I / c if c > 1 else k * I * 4, u), "Square the whole side before integrating.")],
                   f"The side in the base is s = {side}, so s² = {sq}. A cross section has area {short} = {short.replace('s²', '')}{'·' if short != 's²' else ''}{sq}. {the(sq, 0, lim).capitalize()} is {n_(I)}, so the volume is {out(k * I, u)[1]}.", est=120)
    kind = rng.choice(["circle", "parabola", "triangle_y"])
    if kind == "circle":
        r = rng.randint(1, 5)
        I = F(16 * r ** 3, 3)
        base, why = f"the region inside the circle x² + y² = {r * r}", f"At x, the base runs from −√({r * r} − x²) to √({r * r} − x²), so s = 2√({r * r} − x²) and s² = 4({r * r} − x²). Its integral from −{r} to {r} is {n_(I)}"
        slip = (out(k * I / 4, u), "The base runs from the lower half of the circle to the upper half, so its width is 2√(r² − x²).")
    elif kind == "parabola":
        a = rng.randint(1, 3)
        I = F(16 * a ** 5, 15)
        base, why = f"the region enclosed by the graph of y = {a * a} − x² and the x-axis", f"At x, s = {a * a} − x², so s² = {a ** 4} − {2 * a * a}x² + x⁴. Its integral from −{a} to {a} is {n_(I)}"
        slip = (out(k * I / 2, u), f"The base runs from x = −{a} to x = {a}.")
    else:
        a = rng.randint(2, 6)
        I = F(a ** 3, 3)
        base, why = f"the triangle with vertices (0, 0), ({a}, 0) and (0, {a})", f"The third side is the line y = {a} − x, so s = {a} − x and s² = ({a} − x)². Its integral from 0 to {a} is {n_(I)}"
        slip = (out(k * F(a ** 3), u), f"The side shrinks from {a} to 0. The antiderivative of ({a} − x)² is −({a} − x)³/3.")
    return val(rng, f"The base of a solid is {base}. Cross sections perpendicular to the x-axis are {name}. What is the volume of the solid?", out(k * I, u),
               [slip, (out(I, ""), "That gives squares. Use the area formula of the shape named.") if name != "squares" else (out(I, "π"), "Cross sections that are squares have no π in their area."), (out(2 * k * I, u), "Check the area formula: this is twice the volume."), (out(k * I / 2, u) if kind != "parabola" else out(k * I * F(3, 4), u), "Check the area formula: this is half of the volume." if kind != "parabola" else "Integrate all three terms of s²."), (out(F(1, 2) * I, "π"), "The side in the base is the diameter, not the radius." if u == "π" else "That is for semicircles with the side as radius."), (out(k * I * F(3, 2), u), "The term with x² has been left out of the integral of s².") if kind == "circle" else (out(k * I * F(15, 8), u), f"Only the constant term, {a ** 4}, has been integrated.") if kind == "parabola" else (out(k * I * F(3, 2), u), "The integral of a square is not half of the base times the height.")],
               f"{why}. A cross section has area {short}, so the volume is {out(k * I, u)[1]}.", est=140)


def _pival(q):
    return times_pi(F(q))


@topic("disc_method")
def disc_axis(rng, d):
    """8.9: discs about the x-axis or the y-axis."""
    if d == "easy":
        f, sq, name = rng.choice([("2x + 1", "(2x + 1)²", None), ("eˣ", "e^(2x)", None), ("x³", "x⁶", None), ("√(x + 1)", "(x + 1)", None), ("sec x", "sec²x", None), ("1/x", "1/x²", None)])
        a, b = {"eˣ": (0, 2), "sec x": (0, 1), "1/x": (1, 4)}.get(f, (0, rng.randint(1, 4)))
        if f == "1/x":
            b = rng.randint(2, 6)
        P = lambda e: f"π{over(e, a, b)}"
        return say(rng, f"The region between the graph of y = {f} and the x-axis from x = {a} to x = {b} is revolved about the x-axis. Which expression gives the volume of the solid?", P(sq),
                   [(P(f if f in ("eˣ", "x³", "sec x", "1/x", "√(x + 1)") else f"({f})"), "A disc has area πr². The radius has to be squared."), (f"2{P(sq)}", "The area of a disc is πr², with no factor of 2."), (over(sq, a, b), "The cross sections are discs, so π is a factor."), (f"2{P('x·' + f if f not in ('2x + 1',) else 'x(2x + 1)')}", "That is the volume when the region is revolved about the y-axis.")],
                   f"A cross section perpendicular to the x-axis is a disc with radius {f}. Its area is π·{sq if sq[0] != '(' or f != '√(x + 1)' else '(x + 1)'}, and the volume is the integral of the areas.")
    if d == "medium":
        k = rng.choice([1, 2, 3])
        h = rng.randint(1, 6)
        kind = rng.choice(["parab", "line", "cube"])
        if kind == "parab":
            q, r2 = f"y = {coef(k, 'x²')}", f"{'y' if k == 1 else f'y/{k}'}"
            ans = F(h * h, 2 * k)
            extra = f"x² = {r2}"
            wrongs = [(F(h ** 5, 5) * k * k, "That integrates y² in x. The axis is vertical, so the discs have thickness dy."), (F(h * h, k), "The antiderivative of y is y²/2."), (F(h * h * k, 2), f"Solve {q} for x²: divide by {k}.") if k > 1 else (F(h, 1), "Integrate y from 0 to the top."), (F(h ** 3, 3 * k * k), f"The radius is x = √({r2}), so its square is {r2}."), (F(2 * h * h, k), "The area of a disc is πx², with no factor of 2.")]
        elif kind == "line":
            q, ans = f"y = {coef(k, 'x')}", F(h ** 3, 3 * k * k)
            extra = f"x² = {'y²' if k == 1 else f'y²/{k * k}'}"
            wrongs = [(F(h ** 3, 3) * k * k, f"Solve {q} for x: the radius is {'y' if k == 1 else f'y/{k}'}.") if k > 1 else (F(2 * h ** 3, 3), "That is what is left of the cylinder. The region touches the y-axis."), (F(h ** 3, k * k), "The antiderivative of y² is y³/3."), (F(h * h, 2 * k), "Square the radius before integrating."), (F(h ** 3, 3 * k), f"Square the whole radius: (y/{k})² = y²/{k * k}." if k > 1 else ""), (F(2 * h ** 3, 3 * k * k), "Check the formula: a cone has a third of the volume of its cylinder.")]
        else:
            h = rng.choice([1, 8])
            q, ans = "y = x³", F(3, 5) * (1 if h == 1 else 32)
            extra = "x² = y^(2/3)"
            wrongs = [(F(5, 3) * (1 if h == 1 else 32), "Divide by the new exponent, 5/3."), (F(h ** 3, 3), "The radius is x = y^(1/3), and its square is y^(2/3)."), (F(3, 4) * (1 if h == 1 else 16), "Square the radius before integrating."), (F(1 if h == 1 else 32), "The antiderivative of y^(2/3) is (3/5)y^(5/3)."), (F(2, 5) * (1 if h == 1 else 32), "That is what is left of the cylinder."), (F(3, 10) * (1 if h == 1 else 32), "The volume is π times the integral, not half of that.")]
        return val(rng, f"The region in the first quadrant bounded by the graph of {q}, the y-axis and the line y = {h} is revolved about the y-axis. What is the volume of the solid?", _pival(ans),
                   [(_pival(v), n) for v, n in wrongs if n], f"The axis is vertical, so slice horizontally. A disc at height y has radius x, and {extra}. The volume is π times the integral of this from y = 0 to y = {h}, which is {pi(ans)}.", est=110)
    kind = rng.choice(["compare", "unknown", "both"])
    if kind == "unknown":
        k = rng.randint(1, 5)
        h = rng.randint(2, 8)
        V = F(h * h, 2 * k)
        return val(rng, f"For a constant k > 0, the region in the first quadrant bounded by the graph of y = kx², the y-axis and the line y = {h} is revolved about the y-axis. The volume of the solid is {pi(V)}. What is the value of k?", k,
                   [(F(1, k), "x² is y/k, not ky."), (2 * k, "The antiderivative of y is y²/2."), (k * k, "x² = y/k. The radius does not have to be squared twice."), (F(h * h, k), "That is twice the volume divided by π, not k."), (F(k, 2), "The antiderivative of y is y²/2."), (h, "That is the height of the solid.")],
                   f"The radius of a disc at height y satisfies x² = y/k. The volume is π times the integral from 0 to {h} of y/k, which is {h * h}π/(2k). Setting it equal to {pi(V)} gives k = {k}.", est=120)
    if kind == "both":
        a = rng.randint(2, 6)
        k = rng.choice([1, 2])
        # triangle under y = kx? region under y = √x from 0 to c² about the x-axis against region left of it about the y-axis
        c = rng.randint(1, 3)
        Vx, Vy = F(c ** 4, 2), F(c ** 5, 5)
        if Vx == Vy:
            raise Degenerate
        big = Vx > Vy
        opt = lambda p, q, g: f"S has volume {pi(p)} and T has volume {pi(q)}."
        return say(rng, f"S is the solid formed when the region between y = √x and the x-axis, from x = 0 to x = {c * c}, is revolved about the x-axis. T is the solid formed when the region between x = y² and the y-axis, from y = 0 to y = {c}, is revolved about the y-axis. What are the two volumes?", opt(Vx, Vy, big),
                   [(opt(Vy, Vx, big), "The two volumes are exchanged."), (opt(Vx, Vx, big), "The two regions lie on opposite sides of the same curve, but the solids are different: T has radius y²."), (opt(Vx, F(c ** 3, 3), big), "In T the radius is x = y². It has to be squared."), (opt(F(2 * c ** 3, 3), Vy, big), "In S the radius is √x. It has to be squared.")],
                   f"In S a disc has radius √x and area πx, so the volume is π·{n_(Vx)}. In T a disc has radius y² and area πy⁴, so the volume is π·{c}⁵/5.", est=130)
    a = rng.randint(2, 7)
    n = rng.choice([1, 2])
    # volume as function: fill rate? choose solid of revolution of semicircle: sphere
    c = rng.randint(1, a - 1)
    V = F(a * a * (a - c)) - F(a ** 3 - c ** 3, 3)
    return val(rng, f"The part of the region inside the circle x² + y² = {a * a} that lies above the line y = {c} is revolved about the y-axis. What is the volume of the solid?", _pival(V),
               [(_pival(F(2 * a ** 3, 3)), f"That is a whole hemisphere. The solid begins at y = {c}."), (_pival(F(a * a * c) - F(c ** 3, 3)), f"That is the part below y = {c}. Integrate from {c} to {a}."), (_pival(F(4 * a ** 3, 3)), "That is the whole sphere."), (_pival(V * 2), "Each disc has area πx², where x² = " + f"{a * a} − y². It is counted once."), (_pival(F(a * a * (a - c))), f"The discs shrink toward the top: the term −y² has been left out."), (_pival(V / 2), "Revolving half of the region sweeps out the whole solid.")],
               f"A disc at height y has x² = {a * a} − y². The volume is π times {the(f'({a * a} − y²)', c, a, 'y')}, which is {pi(V)}.", est=130)


@topic("disc_method")
def disc_line(rng, d):
    """8.10: discs about a horizontal or vertical line other than an axis."""
    a = rng.randint(1, 3)
    c = a * a
    if d == "easy":
        k = rng.choice([v for v in range(-3, 7) if v])
        f, F1 = rng.choice([("x²", lambda k: f"(x² {sg(-k)})"), ("√x", lambda k: f"(√x {sg(-k)})")])
        if f == "x²":
            meet, q = c, f"y = x²"
            region = f"the region enclosed by the graph of y = x² and the line y = {c}"
            return say(rng, f"When {region} is revolved about the line y = {c}, each cross section is a disc. What is the radius of the disc at x?", f"{c} − x²",
                       [("x²", f"That is the distance from the curve to the x-axis, not to y = {c}."), (f"{c}", f"That is the distance from the x-axis to the line y = {c}."), (f"{c} + x²", "Subtract the smaller height from the greater one."), (f"({c} − x²)²", "That is the square of the radius.")],
                       f"The radius is the distance from the axis of revolution, y = {c}, to the curve y = x². The line is above the curve, so the distance is {c} − x².")
        L = rng.choice([4, 9, 16])
        return say(rng, f"When the region bounded by the graph of y = √x, the x-axis and the line x = {L} is revolved about the line x = {L}, each cross section is a disc. What is the radius of the disc at height y?", f"{L} − y²",
                   [("y²", f"That is the distance from the curve to the y-axis, not to x = {L}."), (f"{L} − √y", "Solve y = √x for x: x = y²."), (f"{L} + y²", "Subtract the smaller x from the greater one."), (f"({L} − y²)²", "That is the square of the radius.")],
                   f"The radius is the horizontal distance from the curve, where x = y², to the line x = {L}. The line is on the right, so the distance is {L} − y².")
    if d == "medium":
        ans = F(16 * a ** 5, 15)
        vert = rng.random() < 0.5
        x, y = ("y", "x") if vert else ("x", "y")
        curve = "x = y²" if vert else "y = x²"
        return val(rng, f"The region enclosed by the graph of {curve} and the line {y} = {c} is revolved about the line {y} = {c}. What is the volume of the solid?", _pival(ans),
                   [(_pival(ans / 2), f"The region runs from {x} = −{a} to {x} = {a}."), (_pival(F(8 * a ** 5, 5)), f"That is for revolution about the {'y' if vert else 'x'}-axis, where the solid has a hole."), (_pival(F(4 * a ** 3, 3)), "Square the radius before integrating."), (_pival(F(2 * a ** 5, 5)), f"The radius is {c} − {x}², not {x}²."), (_pival(2 * a ** 5 - F(2 * a ** 5, 5)), f"({c} − {x}²)² is not {c * c} − {x}⁴: it has a middle term."), (_pival(2 * ans), "The area of a disc is πr², with no factor of 2.")],
                   f"The radius of a disc is {c} − {x}². The volume is π times {the(f'({c} − {x}²)²', -a, a, x)}. Expanding gives {c * c} − {2 * c}{x}² + {x}⁴, and the integral is {frac(ans)}. So the volume is {_pival(ans)[1]}.", est=130)
    kind = rng.choice(["line_curve", "vertical"])
    if kind == "vertical":
        L = c
        ans = F(8 * a ** 5, 15)
        return val(rng, f"The region bounded by the graph of y = √x, the x-axis and the line x = {L} is revolved about the line x = {L}. What is the volume of the solid?", _pival(ans),
                   [(_pival(F(L * L, 2)), "That is for revolution about the x-axis."), (_pival(F(a ** 5, 5)), f"The radius is {L} − y², the distance to x = {L}, not y²."), (_pival(F(4 * a ** 5, 5)), "That is for revolution about the y-axis, where the solid has a hole."), (_pival(2 * ans), f"y runs from 0 to {a}: the region is only above the x-axis."), (_pival(F(2 * a ** 3, 3)), "Square the radius before integrating."), (_pival(ans / 2), f"Integrate over the whole height, from y = 0 to y = {a}.")],
                   f"Slice horizontally, at right angles to the axis. At height y the curve is at x = y², so the radius is {L} − y². The volume is π times {the(f'({L} − y²)²', 0, a, 'y')}, which is {pi(ans)}.", est=140)
    k, q, L = rng.choice([1, 2, 3]), rng.randint(1, 4), rng.randint(1, 4)
    # region between y = kx + q and y = q, 0..L about y = q
    ans = F(k * k * L ** 3, 3)
    return val(rng, f"The region bounded by the line y = {joined(term(k, 'x'), str(q))}, the line y = {q} and the line x = {L} is revolved about the line y = {q}. What is the volume of the solid?", _pival(ans),
               [(_pival(ans + k * q * L * L), f"That is for revolution about the x-axis, where the solid has a hole of radius {q}."), (_pival(ans + k * q * L * L + q * q * L), f"The radius is measured from y = {q}, not from the x-axis."), (_pival(3 * ans), "The antiderivative of x² is x³/3."), (_pival(F(k * L * L, 2)), "Square the radius before integrating."), (_pival(F(k * L ** 3, 3)) if k > 1 else _pival(2 * ans), f"Square the whole radius: ({coef(k, 'x')})² = {coef(k * k, 'x²')}." if k > 1 else "The area of a disc is πr², with no factor of 2."), (_pival(F(ans, 2)), "The solid is a cone: a third of its base times its height.")],
               f"The radius of a disc is the distance from the line y = {joined(term(k, 'x'), str(q))} to y = {q}, which is {coef(k, 'x')}. The volume is π times {the(coef(k * k, 'x²'), 0, L)}, which is {pi(ans)}.", est=120)


@topic("washer_method")
def washer_axis(rng, d):
    """8.11: washers about the x-axis or the y-axis."""
    k = rng.randint(1, 4)
    c = k * k
    if d == "easy":
        # which radii: y = kx and y = x²
        ax = rng.choice(["x", "y"]) if k > 1 else "x"          # about the y-axis, k = 1 gives ∫ (√y − y) dy the same value
        if ax == "x":
            R, r, a, b = coef(k, "x"), "x²", 0, k
            sR, sr = coef(c, "x²"), "x⁴"
            v = "x"
            sol = ""
        else:
            R, r, a, b = "√y", ("y" if k == 1 else f"y/{k}"), 0, c
            sR, sr = "y", ("y²" if k == 1 else f"y²/{c}")
            v = "y"
            sol = f"Solved for x, the curves are x = √y and x = {r}. "
        P = lambda e: f"π{over(e, a, b, v)}"
        return say(rng, f"The region enclosed by the graphs of y = {coef(k, 'x')} and y = x² is revolved about the {ax}-axis. Which expression gives the volume of the solid?", P(f"({sR} − {sr})"),
                   [(P(f"({R} − {r})²"), "Square each radius first, then subtract."), (P(f"({sr} − {sR})"), f"Between the points where they meet, {'the line is farther from the x-axis' if ax == 'x' else 'the parabola is farther from the y-axis'}. It gives the outer radius."), (P(f"({R} − {r})"), "The radii have to be squared."), (P(sR), f"The solid has a hole, with radius {r}."), (P(f"({sR} + {sr})"), "The hole is taken away, not added.")],
                   f"{sol}The outer radius is {R} and the inner radius is {r}. A washer has area π(R² − r²) = π({sR} − {sr}), and {v} runs from 0 to {b}.")
    if d == "medium":
        if rng.random() < 0.5:
            ans = F(2 * k ** 5, 15)
            return val(rng, f"The region enclosed by the graphs of y = {coef(k, 'x')} and y = x² is revolved about the x-axis. What is the volume of the solid?", _pival(ans),
                       [(_pival(F(k ** 5, 30)), "Square each radius first, then subtract."), (_pival(F(k ** 5, 3)), "Subtract the hole made by y = x²."), (_pival(F(k ** 5, 5)), "That is the hole. Subtract it from the outer solid."), (_pival(F(k ** 4, 6)), "That is for revolution about the y-axis.") if k > 1 else (_pival(F(1, 6)), "That is for revolution about the y-axis."), (_pival(F(8 * k ** 5, 15)), "The hole is taken away, not added."), (_pival(2 * ans), "The area of a washer is π(R² − r²), with no factor of 2.")],
                       f"They meet at x = 0 and x = {k}. The outer radius is {coef(k, 'x')} and the inner radius is x². The volume is π times {the(f'({coef(c, chr(120) + chr(178))} − x⁴)', 0, k)}, which is {pi(ans)}.", est=120)
        ans = F(k ** 4, 6)
        rr = "y" if k == 1 else f"y/{k}"
        return val(rng, f"The region enclosed by the graphs of y = {coef(k, 'x')} and y = x² is revolved about the y-axis. What is the volume of the solid?", _pival(ans),
                   [(_pival(F(2 * k ** 5, 15)), "That is for revolution about the x-axis."), (_pival(F(k ** 4, 2)), f"The solid has a hole. Subtract the integral of ({rr})²."), (_pival(F(k ** 4, 3)), "That is the hole. Subtract it from the outer solid."), (_pival(F(5 * k ** 4, 6)), "The hole is taken away, not added."), (_pival(2 * ans), "The area of a washer is π(R² − r²), with no factor of 2."), (_pival(ans / 2), "Work out both integrals once more: one antiderivative is y²/2, the other a third of y³.")],
                   f"Slice horizontally. The outer radius is x = √y and the inner radius is x = {rr}. They meet at y = 0 and y = {c}. The volume is π times {the(f'(y − ' + ('y²' if k == 1 else f'y²/{c}') + ')', 0, c, 'y')}, which is {pi(ans)}.", est=130)
    if rng.random() < 0.5:
        a, h = rng.randint(1, 4), rng.randint(1, 4)
        # region between y = x² + h and y = h.. use y = x² , x = a, x-axis about y-axis: washers R=a, r=√y
        ans = F(a ** 4, 2)
        return val(rng, f"The region bounded by the graph of y = x², the x-axis and the line x = {a} is revolved about the y-axis. What is the volume of the solid?", _pival(ans),
                   [(_pival(F(a ** 5, 5)), "That is for revolution about the x-axis."), (_pival(F(a ** 4)), "Subtract the hole: the region does not touch the y-axis except at the origin."), (_pival(F(3 * a ** 4, 2)), "The hole is taken away, not added."), (_pival(F(a ** 4, 4)), "The integral of y is y²/2, and the outer radius is constant."), (_pival(F(a ** 3, 3)), "That is the area of the region times π."), (_pival(F(a ** 6) - F(a ** 5, 5)) if a > 1 else _pival(F(4, 5)), "Slices at right angles to a vertical axis have thickness dy, and y runs from 0 to the top.")],
                   f"Slice horizontally. At height y the region runs from x = √y to x = {a}, so the outer radius is {a} and the inner radius is √y. The volume is π times {the(f'({a * a} − y)', 0, a * a, 'y')}, which is {pi(ans)}.", est=130)
    q = rng.randint(1, 4)
    a = rng.randint(1, 3)
    # between y = x² + q and y = a² + q about the x-axis
    top = a * a + q
    ans = 2 * (F(top * top * a) - (F(a ** 5, 5) + F(2 * q * a ** 3, 3) + q * q * a))
    return val(rng, f"The region enclosed by the graph of y = x² + {q} and the line y = {top} is revolved about the x-axis. What is the volume of the solid?", _pival(ans),
               [(_pival(ans / 2), f"The graphs meet at x = −{a} and x = {a}. Integrate over the whole interval."), (_pival(F(16 * a ** 5, 15)), f"That is for revolution about the line y = {top}. Here both radii are measured from the x-axis."), (_pival(2 * F(top * top * a)), f"The solid has a hole, with radius x² + {q}."), (_pival(2 * F(top * top * a) - ans), "That is the hole. Subtract it from the outer cylinder."), (_pival(2 * (F(top * top * a) - F(a ** 5, 5) - q * q * a)), f"(x² + {q})² has a middle term: {2 * q}x²."), (_pival(F(4 * a ** 3, 3)), "Square each radius before subtracting.")],
               f"The outer radius is {top} and the inner radius is x² + {q}. The volume is π times {the(f'[{top * top} − (x² + {q})²]', -a, a)}, which is {pi(ans)}.", est=150)


@topic("washer_method")
def washer_line(rng, d):
    """8.12: washers about a horizontal or vertical line other than an axis."""
    k = rng.randint(1, 3)
    if d == "easy":
        L = rng.choice([v for v in (-4, -3, -2, -1, k * k + 1, k * k + 2, k * k + 3)])
        above = L > 0
        dist = lambda e: f"{L} − {e}" if above else f"{e} + {-L}"
        line_, par_ = coef(k, "x"), "x²"
        R, r = (par_, line_) if above else (line_, par_)
        P = lambda x, y: f"R = {x} and r = {y}"
        return say(rng, f"The region enclosed by the graphs of y = {line_} and y = x² is revolved about the line y = {n_(L)}. Each cross section is a washer. What are its outer radius R and its inner radius r?", P(dist(R), dist(r)),
                   [(P(dist(r), dist(R)), f"Between x = 0 and x = {k} the line y = {line_} lies above the parabola, so it is {'closer to' if above else 'farther from'} y = {n_(L)}."), (P(line_, par_), f"Those are distances from the x-axis. The axis here is y = {n_(L)}."), (P(f"{line_} {'+' if above else '−'} {abs(L)}", f"x² {'+' if above else '−'} {abs(L)}"), f"The distance to y = {n_(L)} is {'the height of the line minus y' if above else 'y minus a negative number, a sum'}.")],
                   f"A radius is a distance from the axis of revolution, y = {n_(L)}. For the line it is {dist(line_)} and for the parabola {dist(par_)}. The {'parabola' if above else 'line'} is farther away, so it gives R.")
    if d == "medium":
        L = -rng.randint(1, 4)
        q = -L
        a = k
        ax = rng.random() < 0.5
        if ax:
            # y = x, y = x² scaled: region y = kx and y = x² about y = −q
            ans = F(2 * k ** 5, 15) + 2 * q * F(k ** 3, 6)
            return val(rng, f"The region enclosed by the graphs of y = {coef(k, 'x')} and y = x² is revolved about the line y = {n_(L)}. What is the volume of the solid?", _pival(ans),
                       [(_pival(F(2 * k ** 5, 15)), f"That is for revolution about the x-axis. Measure each radius from y = {n_(L)}."), (_pival(F(2 * k ** 5, 15) + q * q * k), f"Add {q} to each radius before squaring, not {q * q} afterward."), (_pival(abs(F(2 * k ** 5, 15) - 2 * q * F(k ** 3, 6))), f"The line y = {n_(L)} is below the region, so {q} is added to each radius."), (_pival(F(k ** 5, 30)), "Square each radius first, then subtract."), (_pival(F(2 * k ** 5, 15) + q * F(k ** 3, 6)), f"(x² + {q})² has the middle term {2 * q}x²."), (_pival(F(k ** 5, 3) + q * k ** 3 + q * q * k), "That is the outer solid. Subtract the hole.")],
                       f"The outer radius is {coef(k, 'x')} + {q} and the inner radius is x² + {q}. The volume is π times {the(f'[({coef(k, chr(120))} + {q})² − (x² + {q})²]', 0, k)}, which is {pi(ans)}.", est=140)
        b = rng.randint(1, 4)
        # region under y = √x from 0 to b² … about y = −q: outer √x + q, inner q
        B = b * b
        ans = F(B * B, 2) + 2 * q * F(2 * b ** 3, 3)
        return val(rng, f"The region bounded by the graph of y = √x, the x-axis and the line x = {B} is revolved about the line y = {n_(L)}. What is the volume of the solid?", _pival(ans),
                   [(_pival(F(B * B, 2)), f"That is for revolution about the x-axis. Measure each radius from y = {n_(L)}."), (_pival(ans + q * q * B), f"The solid has a hole of radius {q}, below the region."), (_pival(F(B * B, 2) + q * q * B), f"(√x + {q})² has the middle term {coef(2 * q, '√x')}."), (_pival(F(B * B, 2) + q * F(2 * b ** 3, 3)), f"(√x + {q})² has the middle term {coef(2 * q, '√x')}, not {coef(q, '√x')}."), (_pival(abs(F(B * B, 2) - 2 * q * F(2 * b ** 3, 3))), f"The line y = {n_(L)} is below the region, so {q} is added to each radius."), (_pival(q * q * B), "That is the hole alone.")],
                   f"The outer radius is √x + {q} and the inner radius is {q}. The volume is π times {the(f'[(√x + {q})² − {q * q}]', 0, B)}, that is, of x + {coef(2 * q, '√x')}, which gives {pi(ans)}.", est=140)
    a = rng.randint(1, 3)
    h = a * a
    if rng.random() < 0.5:
        L = -rng.randint(1, 4)
        q = -L
        # x = √y region left (y-axis, y = h) about x = −q: outer √y + q, inner q
        ans = F(h * h, 2) + 2 * q * F(2 * a ** 3, 3)
        return val(rng, f"The region in the first quadrant bounded by the graph of y = x², the y-axis and the line y = {h} is revolved about the line x = {n_(L)}. What is the volume of the solid?", _pival(ans),
                   [(_pival(F(h * h, 2)), f"That is for revolution about the y-axis. Measure each radius from x = {n_(L)}."), (_pival(ans + q * q * h), f"The solid has a hole of radius {q}, between the axis and the region."), (_pival(F(h * h, 2) + q * q * h), f"(√y + {q})² has the middle term {coef(2 * q, '√y')}."), (_pival(abs(F(h * h, 2) - 2 * q * F(2 * a ** 3, 3))), f"The line x = {n_(L)} is to the left of the region, so {q} is added to each radius."), (_pival(F(h * h, 2) + q * F(2 * a ** 3, 3)), f"The middle term of (√y + {q})² is {coef(2 * q, '√y')}."), (_pival(q * q * h), "That is the hole alone.")],
                   f"Slice horizontally. The curve is x = √y, so the outer radius is √y + {q} and the inner radius is {q}. The volume is π times {the(f'[(√y + {q})² − {q * q}]', 0, h, 'y')}, which is {pi(ans)}.", est=150)
    L = a + rng.randint(1, 3)
    # y = x², x-axis, x = a about x = L: outer L − √y, inner L − a
    ans = F(L * L * h) - 2 * L * F(2 * a ** 3, 3) + F(h * h, 2) - (L - a) ** 2 * h
    return val(rng, f"The region bounded by the graph of y = x², the x-axis and the line x = {a} is revolved about the line x = {L}. What is the volume of the solid?", _pival(ans),
               [(_pival(ans + (L - a) ** 2 * h), f"The solid has a hole of radius {L - a}, between x = {a} and x = {L}."), (_pival(F(h * h, 2)), f"That is for revolution about the y-axis. Measure each radius from x = {L}."), (_pival(F(L * L * h) - F(h * h, 2)) , f"The outer radius is {L} − √y, not {L}."), (_pival((L - a) ** 2 * h), "That is the hole alone."), (_pival(F(a ** 5, 5)), "That is for revolution about the x-axis."), (_pival(F(8 * a ** 5, 15) / 1 if L == a + 1 else ans * 2), "Slice at right angles to the axis: the radii are horizontal distances." if L == a + 1 else "The area of a washer is π(R² − r²), with no factor of 2.")],
               f"Slice horizontally. At height y the region runs from x = √y to x = {a}. The outer radius is {L} − √y and the inner radius is {L - a}. The volume is π times {the(f'[({L} − √y)² − {(L - a) ** 2}]', 0, h, 'y')}, which is {pi(ans)}.", est=150)


# =========================================================================== BC: Unit 6, 9 and 10

@topic("choose_integration_method")
def integral_procedure_bc(rng, d):
    """6.14 with the BC methods: parts, partial fractions, substitution, division."""
    a, b = rng.sample(range(1, 8), 2)
    k = rng.randint(2, 6)
    PA, PF, LD, SQ = "Integration by parts", "Partial fractions", "Long division", "Completing the square"
    SU = lambda u: f"The substitution u = {u}"
    if d == "easy":
        f, right, why, wrong = rng.choice([
            (f"x·e^({k}x)", PA, f"a power of x times e^({k}x). Differentiating x makes it simpler", [(SU(f"{k}x"), "The factor x would still be there: the integrand is not a function of u times du."), (PF, "There is no fraction to split."), ("Multiplying the integrals of x and of e^(" + str(k) + "x)", "The integral of a product is not the product of the integrals.")]),
            (f"x·e^(x²)", SU("x²"), "x dx is half of du, and the rest is e^u", [(PA, "e^(x²) has no antiderivative in elementary functions, so dv cannot be e^(x²) dx."), (PF, "There is no fraction to split."), (SU("eˣ"), "Then du = eˣ dx, and there is no such factor.")]),
            (f"1/((x + {a})(x − {b}))", PF, "a fraction whose denominator is a product of two different linear factors", [(PA, "There is no factor that becomes simpler when it is differentiated."), (SU(f"x + {a}"), f"The other factor, x − {b}, would become u − {a + b}, and the same problem is left."), (LD, "The numerator already has the lower degree.")]),
            (f"x cos({k}x)", PA, f"a power of x times a cosine. Differentiating x makes it simpler", [(SU(f"{k}x"), "The factor x would still be there: the integrand is not a function of u times du."), (PF, "There is no fraction to split."), (SU(f"cos({k}x)"), f"Then du has a sine in it, and there is no such factor.")])])
        return say(rng, f"Which method leads most directly to the indefinite integral of {f} dx?", right, wrong, f"The integrand is {why}." if right != SU("x²") else f"With u = x², {why}.")
    if d == "medium":
        q = poly([1, a + b, a * b])
        f, right, why, wrong = rng.choice([
            (f"(x² + {k})/(x² − {a * a})", "Long division, then partial fractions", f"The numerator and the denominator have the same degree, so divide first. The remainder over (x − {a})(x + {a}) then splits into two fractions", [("Partial fractions at once, with no division first", "The degree of the numerator has to be lower than that of the denominator."), (SU(f"x² − {a * a}"), "Then du = 2x dx, and there is no factor x."), (SQ + ", then an arctangent", "The denominator already is a difference of squares, and it factors.")]),
            (f"(2x + {a + b})/({q})", SU(q), f"The numerator is exactly the derivative of the denominator, so the integral is a logarithm", [(PA, "There is nothing here to integrate as one factor and differentiate as the other."), (LD + ", then a substitution", "The numerator already has the lower degree."), (SQ + ", then an arctangent", "That helps when the numerator is a constant and the denominator does not factor.")]),
            (f"x²·ln x", "Integration by parts, with u = ln x", "Differentiating ln x gives 1/x, which cancels a power of x. What is left is a power of x", [("Integration by parts, with u = x²", "Then dv = ln x dx, and finding v already needs integration by parts."), (SU("ln x"), "Then du = dx/x, and there is no such factor."), ("The power rule for each factor, then a product", "The integral of a product is not the product of the integrals.")]),
            (f"arctan x", "Integration by parts, with dv = dx", "Differentiating arctan x gives 1/(1 + x²), and then x/(1 + x²) is a substitution", [(SU("arctan x"), "Then du = dx/(1 + x²), and there is no such factor."), ("The formula 1/(1 + x²) + C", "That is the derivative of arctan x, not its integral."), (SU("1 + x²") + ", then a logarithm", "Then du = 2x dx, and neither du nor 1 + x² is part of arctan x as it stands.")])])
        return say(rng, f"Which method leads most directly to the indefinite integral of {f} dx?", right, wrong, f"{why}.")
    kind = rng.choice(["twice", "form", "uv"])
    if kind == "twice":
        n = rng.choice([2, 3])
        g = rng.choice([f"e^({k}x)", f"sin({k}x)", f"cos({k}x)"])
        return say(rng, f"How many times does integration by parts have to be used to find the indefinite integral of x{sup(n)}·{g} dx, and with which u?", f"{'Twice' if n == 2 else 'Three times'}, each time with u equal to the power of x",
                   [(f"Once, with u equal to x{sup(n)}", f"After one step there is still an integral with {'x' if n == 2 else 'x²'} in it."), (f"{'Twice' if n == 2 else 'Three times'}, each time with u equal to the other factor", "The power of x would grow at every step."), (f"{'Three times' if n == 2 else 'Twice'}, each time with u equal to the power of x", f"Each step lowers the power of x by 1. It starts at {n}.")],
                   f"Each use lowers the power of x by 1 and leaves the other factor of the same kind. After {n} steps no power of x is left.")
    if kind == "form":
        c = rng.choice([v for v in range(-6, 7) if v])
        A, B = rng.sample([v for v in range(-5, 6) if v], 2)
        num = poly([A + B, -A * b + B * a]) if A + B else n_(-A * b + B * a)
        if A + B == 0 or -A * b + B * a == 0:
            raise Degenerate
        t = lambda p, q: f"{n_(p)}/(x + {a}) {'+' if q > 0 else '−'} {abs(q)}/(x − {b})"
        return say(rng, f"Partial fractions are used to integrate ({num})/((x + {a})(x − {b})). How is the fraction split?", t(A, B),
                   [(t(B, A), "The two constants belong to the other factors."), (t(-A, B), f"Set x = −{a} after clearing the denominators: the first constant is {n_(A)}."), (t(A, -B), f"Set x = {b} after clearing the denominators: the second constant is {n_(B)}."), (t(A + B, -A * b + B * a) if -A * b + B * a not in (A, B, -B) else t(-A, -B), "The coefficients of the numerator are not the two constants.")],
                   f"Clearing denominators, {num} = A(x − {b}) + B(x + {a}). At x = {b} this gives B = {n_(B)}, and at x = −{a} it gives A = {n_(A)}.")
    f, u, v, right, wrong = rng.choice([
        ("ln x", "ln x", "x", "x ln x − x + C", [("1/x + C", "That is the derivative of ln x."), ("x ln x + x + C", "The integral of v du is subtracted."), ("x ln x − 1 + C", "The integral of v du is the integral of 1, which is x."), ("(ln x)²/2 + C", "That is the integral of (ln x)/x.")]),
        ("x ln x", "ln x", "x²/2", "(x²/2) ln x − x²/4 + C", [("(x²/2) ln x − x²/2 + C", "The integral of v du is the integral of x/2, which is x²/4."), ("(x²/2) ln x + x²/4 + C", "The integral of v du is subtracted."), ("(x²/2)(x ln x − x) + C", "The integral of a product is not the product of the integrals."), ("ln x + 1 + C", "That is the derivative of x ln x.")]),
        ("arctan x", "arctan x", "x", "x arctan x − (1/2) ln(1 + x²) + C", [("1/(1 + x²) + C", "That is the derivative of arctan x."), ("x arctan x + (1/2) ln(1 + x²) + C", "The integral of v du is subtracted."), ("x arctan x − ln(1 + x²) + C", "The substitution w = 1 + x² leaves a factor of 1/2."), ("x arctan x − x/(1 + x²) + C", "x/(1 + x²) still has to be integrated.")])])
    return say(rng, f"What is the indefinite integral of {f} dx?", right, wrong, f"Use parts with u = {u} and v = {v}: the integral is uv minus the integral of v du, which is {right}.", est=120)


@topic("parametric_second")
def parametric_second_more(rng, d):
    """9.2: second derivatives of parametric curves."""
    if d == "easy":
        a, b = rng.randint(2, 6), rng.randint(2, 9)
        s, X = rng.choice([("3t²", "6t"), ("e^t", "e^t"), ("t⁴", "4t³"), ("sin t", "cos t"), ("ln t", "1/t")])
        dx = rng.choice([f"{a}t", f"{2 * a}t + {b}", f"{a}", f"{a}/t"])
        top = lambda e: e if e in ("6t", "e^t", "4t³", "3t²", "t⁴") else f"({e})"
        low = lambda e: e if e.isdigit() else f"({e})"
        right = f"d²y/dx² = {top(X)}/{low(dx)}"
        return say(rng, f"For a curve given by x(t) and y(t), dx/dt = {dx} and dy/dx = {s} as a function of t. What is d²y/dx² in terms of t?", right,
                   [(f"d²y/dx² = {X}", "That is the derivative of dy/dx with respect to t. Divide it by dx/dt."), (f"d²y/dx² = {top(X)}·{low(dx)}", "Divide by dx/dt, do not multiply."), (f"d²y/dx² = {top(s)}/{low(dx)}", "First differentiate dy/dx with respect to t."), (f"d²y/dx² = {dx if dx.isdigit() or dx[-1] == 't' and '/' not in dx else f'({dx})'}/({X})", "The fraction is upside down.")],
                   f"d²y/dx² is the derivative of dy/dx with respect to t, divided by dx/dt. The derivative of {s} is {X}, and dx/dt = {dx}.")
    if d == "medium":
        p, q = rng.randint(1, 4), rng.randint(1, 4)
        kind = rng.choice(["poly", "exp", "root"])
        if kind == "poly":
            t0 = rng.choice([1, 2, -1, 3])
            c3, c1 = rng.randint(1, 3), rng.randint(-6, 6)
            # x = p t² , y = c3 t^4 + c1 t² -> dy/dx = (4c3 t³ + 2c1 t)/(2pt) = (2c3 t² + c1)/p ; d/dt = 4 c3 t/p ; / (2pt) = 2c3/p²
            y = J(coef(c3, "t⁴"), term(c1, "t²") if c1 else "")
            ans = F(2 * c3, p * p)
            first = F(2 * c3 * t0 * t0 + c1, p)
            dt = F(4 * c3 * t0, p)
            return val(rng, f"A curve is given by x = {coef(p, 't²')} and y = {y} for t ≠ 0. What is d²y/dx² at t = {n_(t0)}?", ans,
                       [(dt, "That is the derivative of dy/dx with respect to t. Divide by dx/dt."), (F(12 * c3 * t0 * t0 + 2 * c1, 2 * p), "The second derivative of y is not divided by the second derivative of x."), (first, "That is dy/dx."), (dt * 2 * p * t0, "Divide by dx/dt, do not multiply."), (-ans, "Check the signs of the derivatives."), (F(12 * c3 * t0 * t0 + 2 * c1, (2 * p * t0) ** 2), "dy/dx is differentiated after it has been simplified. Squaring dx/dt under y″ is not enough.")],
                       f"dy/dx = (dy/dt)/(dx/dt) = {lead(F(2 * c3, p), 't²')}{'' if c1 == 0 else f' {sg(F(c1, p))}' if F(c1, p).denominator == 1 else (' + ' if c1 > 0 else ' − ') + m(abs(F(c1, p)))}. Its derivative with respect to t is {lead(F(4 * c3, p), 't')}. Dividing by dx/dt = {2 * p}t gives {frac(ans)} for every t.", fmt=frac, est=120)
        if kind == "exp":
            k = rng.randint(2, 4)
            # x = e^t, y = e^{kt} + p t? : dy/dx = k e^{(k-1)t}; d2 = k(k-1) e^{(k-2)t}
            ans = k * (k - 1)
            j = rng.randint(1, 3)
            t0 = "ln 2"
            two = lambda c, e: (float(c) * 2 ** e, n_(F(c) * F(2) ** e))
            return val(rng, f"A curve is given by x = {'' if j == 1 else j}e^t and y = e^({k}t). What is d²y/dx² at t = ln 2?", two(F(k * (k - 1), j * j), k - 2),
                       [(two(F(k * (k - 1), j), k - 1), "That is the derivative of dy/dx with respect to t. Divide by dx/dt."), (two(F(k * k, j), k - 1), "The second derivative of y is not divided by the second derivative of x."), (two(F(k, j), k - 1), "That is dy/dx."), (two(F(k * (k - 1), j * j), 0), "Substitute t = ln 2: e^t = 2."), (two(F(k * (k - 1), j), k), "Divide by dx/dt, do not multiply.")],
                       f"dy/dx = {k}e^({k}t)/({'' if j == 1 else j}e^t). Differentiating it with respect to t and dividing by dx/dt once more leaves {frac(F(k * (k - 1), j * j))}{'' if k == 2 else '·e^t' if k == 3 else f'·e^({k - 2}t)'}. At t = ln 2, e^t = 2, so the value is {two(F(k * (k - 1), j * j), k - 2)[1]}.", est=120)
        t0 = rng.choice([1, 2, 3])
        # x = t³, y = t² p: dy/dx = 2p/(3t); d/dt = -2p/(3t²); /3t² = -2p/(9t⁴)
        ans = F(-2 * p, 9 * t0 ** 4)
        return val(rng, f"A curve is given by x = t³ and y = {coef(p, 't²')} for t > 0. What is d²y/dx² at t = {t0}?", ans,
                   [(F(-2 * p, 3 * t0 * t0), "That is the derivative of dy/dx with respect to t. Divide by dx/dt."), (-ans, "The derivative of 1/t is −1/t²."), (F(2 * p, 6 * t0), "The second derivative of y is not divided by the second derivative of x."), (F(2 * p, 3 * t0), "That is dy/dx."), (F(-2 * p), "Divide by dx/dt, do not multiply.")],
                   f"dy/dx = {2 * p}t/(3t²) = {2 * p}/(3t). Its derivative with respect to t is −{2 * p}/(3t²), and dividing by dx/dt = 3t² gives −{2 * p}/(9t⁴). At t = {t0} this is {frac(ans)}.", fmt=frac, est=120)
    # hard: where concave up
    a, c = rng.randint(1, 3), nz(rng, -4, 5)
    # x = t² + 2at? choose x = t² − 2at..., simpler: x = t² , y = t³ + b t² ; dy/dx = (3t + 2b)/2 ; d2 = (3/2)/(2t) = 3/(4t): concave up for t>0
    kind = rng.choice(["odd", "shift", "trig"])
    if kind == "odd":
        b = rng.randint(1, 5)
        # x = t² , y = t³ − 3b²... y = t³ − 3 b t: dy/dx = (3t² − 3b)/(2t); d/dt = 3(t² + b)/(2t²); /2t = 3(t²+b)/(4t³)
        s = rng.choice([1, -1])
        yy = f"t³ − {3 * b}t" if s > 0 else f"{3 * b}t − t³"
        want = rng.choice(["up", "down"])
        pos = (want == "up") == (s > 0)
        opt = lambda p: "t > 0" if p else "t < 0"
        root = {1: "1", 4: "2"}.get(b, f"√{b}")
        return say(rng, f"A curve is given by x = t² and y = {yy}. For which values of t is the curve concave {want}?", opt(pos),
                   [(opt(not pos), f"d²y/dx² is {'positive' if s > 0 else 'negative'} for t > 0: check the sign of dx/dt = 2t, which is used twice."), (f"t > {root}", f"At t = {root} dy/dt is 0 and the tangent is horizontal. The concavity does not change there."), ("All t except 0", "The sign changes at t = 0: dx/dt = 2t is in the denominator an odd number of times.")],
                   f"dy/dx = {'' if s > 0 else '−'}(3t² − {3 * b})/(2t). Its derivative with respect to t is {'' if s > 0 else '−'}3(t² + {b})/(2t²), and dividing by dx/dt = 2t gives {'' if s > 0 else '−'}3(t² + {b})/(4t³). It has the {'same sign as' if s > 0 else 'opposite sign to'} t.", est=140)
    if kind == "shift":
        b = rng.randint(1, 5)
        # x = t³ + ... x = e^t, y = t²−2bt?: dy/dx = (2t − 2b)e^{-t}; d/dt = (2 − 2t + 2b)e^{-t}; /e^t = 2(1 + b − t)e^{-2t}: concave up t < b+1
        want = rng.choice(["up", "down"])
        return say(rng, f"A curve is given by x = e^t and y = t² − {2 * b}t. For which values of t is the curve concave {want}?", f"t {'<' if want == 'up' else '>'} {b + 1}",
                   [(f"t {'>' if want == 'up' else '<'} {b + 1}", f"Check the sign of {b + 1} − t."), (f"t {'>' if want == 'up' else '<'} {b}", f"At t = {b} the tangent is horizontal. The concavity depends on d²y/dx²."), ("All values of t" if want == "up" else "No values of t", "The second derivative of y with respect to t is 2, but x also changes with t."), (f"t {'<' if want == 'up' else '>'} {b}", f"At t = {b} dy/dx is 0. Differentiate dy/dx first.")],
                   f"dy/dx = (2t − {2 * b})e^(−t). Its derivative with respect to t is (2 − 2t + {2 * b})e^(−t), and dividing by dx/dt = e^t gives 2({b + 1} − t)e^(−2t). This is {'positive' if want == 'up' else 'negative'} for t {'<' if want == 'up' else '>'} {b + 1}.", est=140)
    A, B = rng.sample(range(2, 7), 2)
    quad = rng.choice([(1, "0 < t < π/2"), (2, "π/2 < t < π"), (3, "π < t < 3π/2")])
    up = quad[0] == 3
    cot = f"−{'' if F(B, A) == 1 else m(F(B, A)) + ' ' if F(B, A).denominator == 1 else f'({F(B, A)}) '}cot t"
    second = F(B, A * A)
    return say(rng, f"A curve is given by x = {A} cos t and y = {B} sin t. For {quad[1]}, which describes the curve at each point?", f"{'Rising' if quad[0] == 2 else 'Falling'} from left to right and concave {'up' if up else 'down'}",
               [(f"{'Falling' if quad[0] == 2 else 'Rising'} from left to right and concave {'up' if up else 'down'}", f"dy/dx = {cot}: check the sign of cot t."), (f"{'Rising' if quad[0] == 2 else 'Falling'} from left to right and concave {'down' if up else 'up'}", f"d²y/dx² has the opposite sign to sin t: dx/dt = −{A} sin t is divided out twice."), (f"{'Falling' if quad[0] == 2 else 'Rising'} from left to right and concave {'down' if up else 'up'}", "Check the signs of dx/dt and dy/dt.")],
               f"dy/dx = {B} cos t/(−{A} sin t) = {cot}. Differentiating with respect to t and dividing by −{A} sin t gives d²y/dx² = −{second.numerator}/({coef(second.denominator, 'sin³t') if second.denominator == 1 else f'{second.denominator} sin³t'}). For {quad[1]}, cot t is {'negative' if quad[0] == 2 else 'positive'} and sin t is {'negative' if up else 'positive'}.", est=140)


_ANG = {"0": (0, 0, 1), "π/6": (30, F(1, 2), None), "π/2": (90, 1, 0), "π": (180, 0, -1), "3π/2": (270, -1, 0)}


@topic("polar_derivatives")
def polar_derivative(rng, d):
    """9.7: derivatives of r, x and y with respect to θ, and slopes and tangents of polar curves."""
    a, b = rng.randint(1, 6), nz(rng, -5, 5)
    fn = rng.choice(["sin", "cos"])
    r_ = f"{a} {'+' if b > 0 else '−'} {'' if abs(b) == 1 else str(abs(b)) + ' '}{fn} θ"
    if d == "easy":
        at = rng.choice(["0", "π/2", "π", "3π/2"])
        _, s, c = _ANG[at]
        r0 = a + b * (s if fn == "sin" else c)
        rd = b * c if fn == "sin" else -b * s
        if r0 <= 0 or rd == 0:
            raise Degenerate
        grow = rd > 0
        opt = lambda g, v: f"dr/dθ = {n_(v)}, so the point is moving {'away from' if g else 'toward'} the pole."
        return say(rng, f"A point moves along the polar curve r = {r_} as θ increases. What is happening at θ = {at}, where r = {r0}?", opt(grow, rd),
                   [(opt(not grow, rd), f"r is positive there, so the distance from the pole {'grows' if grow else 'shrinks'} when r {'increases' if grow else 'decreases'}."), (opt(not grow, -rd), f"The derivative of {fn} θ is {'cos θ' if fn == 'sin' else '−sin θ'}."), (opt(True, r0), f"That is the value of r, not of its derivative."), ("dr/dθ = 0, so the distance from the pole is not changing.", f"dr/dθ = {_kt(b, 'cos θ') if fn == 'sin' else _kt(-b, 'sin θ')}, which is {n_(rd)} there.")],
                   f"dr/dθ = {_kt(b, 'cos θ') if fn == 'sin' else _kt(-b, 'sin θ')}, which is {n_(rd)} at θ = {at}. r is positive and {'increasing' if grow else 'decreasing'}, so the distance from the pole {'grows' if grow else 'shrinks'}.")
    if d == "medium":
        at = rng.choice(["0", "π/2", "π", "3π/2"])
        _, s, c = _ANG[at]
        r0 = a + b * (s if fn == "sin" else c)
        rd = b * c if fn == "sin" else -b * s
        want = rng.choice(["x", "y", "slope"])
        dx, dy = rd * c - r0 * s, rd * s + r0 * c
        rdt = _kt(b, "cos θ") if fn == "sin" else _kt(-b, "sin θ")
        work = f"At θ = {at}, r = {n_(r0)} and dr/dθ = {n_(rd)}. "
        if want == "slope":
            if dx == 0 or dy == 0:
                raise Degenerate
            ans = F(dy, dx)
            return val(rng, f"What is the slope of the line tangent to the polar curve r = {r_} at the point where θ = {at}?", ans,
                       [(F(dx, dy), "dy/dx is dy/dθ divided by dx/dθ, not the reverse."), (-ans, "x = r cos θ, so dx/dθ = (dr/dθ) cos θ − r sin θ. Check the signs."), (rd, "That is dr/dθ, not dy/dx."), (r0, "That is the value of r."), (dy, "That is dy/dθ. Divide it by dx/dθ."), (dx, "That is dx/dθ.")],
                       work + f"dy/dθ = (dr/dθ) sin θ + r cos θ = {n_(dy)} and dx/dθ = (dr/dθ) cos θ − r sin θ = {n_(dx)}. The slope is {n_(dy)}/{par(dx)} = {frac(ans)}.", fmt=frac, est=120)
        ans = dx if want == "x" else dy
        return val(rng, f"For the polar curve r = {r_}, what is d{want}/dθ at θ = {at}?", ans,
                   [(dy if want == "x" else dx, f"That is d{'y' if want == 'x' else 'x'}/dθ."), (rd, "That is dr/dθ."), (r0, "That is the value of r."), (-ans, "Check the signs in the product rule."), (rd * c + r0 * s if want == "x" else rd * s - r0 * c, f"{'x = r cos θ: differentiating cos θ gives −sin θ' if want == 'x' else 'y = r sin θ: differentiating sin θ gives cos θ'}."), (-rd, f"The derivative of {fn} θ is {'cos θ' if fn == 'sin' else '−sin θ'}."), (r0 + rd, f"Each term is multiplied by a sine or a cosine, and one of them is 0 here.")],
                   work + (f"x = r cos θ, so dx/dθ = (dr/dθ) cos θ − r sin θ" if want == "x" else f"y = r sin θ, so dy/dθ = (dr/dθ) sin θ + r cos θ") + f" = {n_(ans)}.", est=110)
    kind = rng.choice(["circle", "cardioid", "increase"])
    if kind == "circle":
        A = 2 * rng.randint(1, 5)
        f2 = rng.choice(["sin", "cos"])
        T = "vertical" if f2 == "sin" else "horizontal"
        # r = A sin θ: x = (A/2) sin2θ, dx/dθ = A cos 2θ = 0 → π/4, 3π/4 ; y = A sin²θ → dy = A sin2θ=0 → 0, π/2
        v = "x" if f2 == "sin" else "y"
        other = "y" if v == "x" else "x"
        return say(rng, f"At which values of θ, for 0 ≤ θ < π, does the polar curve r = {A} {f2} θ have a {T} tangent line?", "θ = π/4 and θ = 3π/4",
                   [("θ = 0 and θ = π/2", f"There d{other}/dθ = 0, so the tangent is {'horizontal' if T == 'vertical' else 'vertical'}."), ("θ = π/2 only", f"There r is {'greatest' if f2 == 'sin' else '0'}. That does not make the tangent {T}."), ("θ = π/4 only", f"cos 2θ is 0 at two angles between 0 and π."), ("θ = π/3 and θ = 2π/3", f"d{v}/dθ is {A} cos 2θ, which is not 0 there.")],
                   f"{'x = r cos θ' if v == 'x' else 'y = r sin θ'} = {A} sin θ cos θ = {_kt(A // 2, 'sin 2θ')}, so d{v}/dθ = {A} cos 2θ. It is 0 at θ = π/4 and θ = 3π/4, and d{other}/dθ is not 0 there.", est=130)
    if kind == "cardioid":
        A = rng.randint(1, 6)
        aa = "" if A == 1 else str(A)
        # r = A(1 + cos θ): y = A(sin + sin cos); dy = A(cos + cos2θ)=A(2c²+c−1) = A(2c−1)(c+1): c=1/2 → π/3
        s = rng.choice([1, -1])
        ans = "θ = π/3" if s > 0 else "θ = 2π/3"
        q = f"{A} {'+' if s > 0 else '−'} {_kt(A, 'cos θ')}"
        return say(rng, f"For 0 < θ < π, at which value of θ is the line tangent to the polar curve r = {q} horizontal?", ans,
                   [("θ = 2π/3" if s > 0 else "θ = π/3", "There dx/dθ, not dy/dθ, is 0, so the tangent is vertical." ), ("θ = π/2", f"There r = {A}, and dy/dθ = {n_(-s * A)}, not 0."), ("θ = π/4", f"dy/dθ is 0 where 2cos²θ {'+' if s > 0 else '−'} cos θ − 1 = 0."), ("θ = π/6", f"dy/dθ is 0 where 2cos²θ {'+' if s > 0 else '−'} cos θ − 1 = 0.")],
                   f"y = r sin θ, so dy/dθ = {_kt(-s * A, 'sin²θ')} + ({q}) cos θ. With sin²θ = 1 − cos²θ this is {coef(s * A, '') if A > 1 or s < 0 else ''}(2cos²θ {'+' if s > 0 else '−'} cos θ − 1), which is 0 when cos θ = {'1/2' if s > 0 else '−1/2'} or cos θ = {'−1, at θ = π' if s > 0 else '1, at θ = 0'}. Strictly between 0 and π that leaves {ans}.", est=140)
    a, b = rng.randint(1, 4), rng.randint(5, 9)
    th = rng.choice([("π/3", F(1, 2)), ("2π/3", F(-1, 2)), ("π", F(-1))])
    r0 = a + b * th[1]
    # r = a + b cos θ ; dr/dθ = −b sin θ ; at θ in (0,π) negative
    if th[0] == "π" or r0 == 0:
        raise Degenerate
    pos = r0 > 0
    return say(rng, f"For the polar curve r = {a} + {b} cos θ, dr/dθ is negative at θ = {th[0]}. What does this say about the point on the curve as θ increases through {th[0]}?", f"r = {n_(r0)}, so the point is moving {'toward' if pos else 'away from'} the pole.",
               [(f"r = {n_(r0)}, so the point is moving {'away from' if pos else 'toward'} the pole.", f"The distance from the pole is |r|. When r is {'positive' if pos else 'negative'} and decreasing, |r| {'decreases' if pos else 'increases'}."), (f"r = {n_(-r0)}, so the point is moving {'away from' if pos else 'toward'} the pole.", f"cos({th[0]}) = {frac(th[1])}: r = {a} + {b}·{par(th[1]) if th[1] > 0 else '(' + frac(th[1]) + ')'}."), ("r is not changing there, because the curve is smooth.", "dr/dθ is the rate of change of r, and it is not 0.")],
               f"r = {a} + {b}·({frac(th[1])}) = {n_(r0)}, which is {'positive' if pos else 'negative'}, and r is decreasing. The distance from the pole, |r|, is {'decreasing' if pos else 'increasing'}.", est=120)


@topic("vector_calculus")
def vector_more(rng, d):
    """9.4 and 9.5: differentiating and integrating vector-valued functions with exponentials and trigonometric parts."""
    a, b, k = rng.randint(2, 6), rng.randint(2, 6), rng.randint(2, 5)
    V = lambda u, v: f"⟨{u}, {v}⟩"
    if d == "easy":
        (f1, d1, e1, n1), (f2, d2, e2, n2) = rng.sample([(f"e^({k}t)", f"{k}e^({k}t)", f"e^({k}t)", f"The chain rule brings out a factor of {k}."), (f"sin({a}t)", f"{a} cos({a}t)", f"cos({a}t)", f"The chain rule brings out a factor of {a}."), (f"cos({b}t)", f"−{b} sin({b}t)", f"{b} sin({b}t)", "The derivative of the cosine is the opposite of the sine."),
                                                         (f"t³ − {a}t", f"3t² − {a}", f"3t²", f"The derivative of −{a}t is −{a}."), ("ln t", "1/t", "1/ln t", "The derivative of ln t is 1/t."), (f"{b}/t", f"−{b}/t²", f"{b}/t²", f"{b}/t is {b}t⁻¹, so its derivative has a minus sign.")], 2)
        return say(rng, f"For t > 0, a vector-valued function is given by r(t) = {V(f1, f2)}. What is r′(t)?", V(d1, d2),
                   [(V(e1, d2), n1), (V(d1, e2), n2), (V(e1, e2), "Both components need another look: " + n1[0].lower() + n1[1:-1] + ", and " + n2[0].lower() + n2[1:]), (V(d2, d1), "The components have changed places.")],
                   f"Differentiate each component: the derivative of {f1} is {d1}, and that of {f2} is {d2}.")
    if d == "medium":
        t0 = rng.choice([0, 1])
        x0, y0 = rng.randint(-4, 6), rng.randint(-4, 6)
        p, q = rng.randint(1, 4), rng.randint(1, 5)
        if rng.random() < 0.5:
            # v = <2p t, q e^t>, r(0) = (x0, y0), find r(1)
            sx, sy = f"{2 * p}t", f"{'' if q == 1 else q}e^t"
            E = lambda c0, c1: (f"{n_(c0)} + " if c0 else "") + coef(c1, "e")
            e = lambda c0, c1: f"{coef(c1, 'e')}" + (f" {sg(c0)}" if c0 else "")
            right = V(n_(x0 + p), e(y0 - q, q))
            return say(rng, f"The derivative of a vector-valued function is r′(t) = {V(sx, sy)}, and r(0) = {V(n_(x0), n_(y0))}. What is r(1)?", right,
                       [(V(n_(x0 + p), e(y0, q)), "e⁰ is 1, not 0: subtract the value of the antiderivative at t = 0."), (V(n_(p), e(-q, q)), "That is the change from t = 0 to t = 1. Add r(0)."), (V(n_(x0 + 2 * p), e(y0, q)), "Integrate r′. Do not add its value at t = 1."), (V(n_(x0 + 2 * p), e(y0 - q, q)), f"The antiderivative of {2 * p}t is {coef(p, 't²')}.")],
                       f"Integrate each component from 0 to 1 and add r(0). The first gives {p}, and the second gives {coef(q, 'e')} − {q}. So r(1) = {right}.", est=110)
        # position → acceleration at t0 ; r = <a t³ , b t² + q t>
        t0 = rng.randint(1, 3)
        right = V(n_(6 * p * t0), n_(2 * q))
        return say(rng, f"A vector-valued function is given by r(t) = {V(coef(p, 't³'), J(coef(q, 't²'), term(x0, 't') if x0 else ''))}. What is r″({t0})?", right,
                   [(V(n_(3 * p * t0 * t0), n_(2 * q * t0 + x0)), f"That is r′({t0}). Differentiate once more."), (V(n_(6 * p), n_(2 * q)), f"Substitute t = {t0} in the first component."), (V(n_(6 * p * t0), n_(2 * q + x0)), f"The term {coef(x0, 't')} has a constant derivative, and that vanishes in the second one." if x0 else f"Check the second component."), (V(n_(p * t0 ** 3), n_(q * t0 * t0 + x0 * t0)), f"That is r({t0}).")],
                   f"r′(t) = {V(coef(3 * p, 't²'), J(coef(2 * q, 't'), n_(x0) if x0 else ''))} and r″(t) = {V(coef(6 * p, 't'), n_(2 * q))}. At t = {t0} this is {right}.")
    x0, y0 = rng.randint(-4, 6), rng.randint(-4, 6)
    if rng.random() < 0.5:
        # v = <a cos t? , ...>: r'(t) = <k sin t, 2ct>, r(0) known, find r(π)
        c = rng.randint(1, 3)
        right = f"{n_(x0 + 2 * k)}"
        return val(rng, f"A particle moves in the plane with velocity {V(f'{k} sin t', f'{2 * c}t')} for 0 ≤ t ≤ 2π, and it is at the point ({n_(x0)}, {n_(y0)}) when t = 0. What is the x-coordinate of its position at t = π?", x0 + 2 * k,
                   [(x0, "The antiderivative of sin t is −cos t, and it goes from −1 to 1."), (2 * k, "That is the change in x. Add the starting x-coordinate."), (x0 - 2 * k, "Check the sign: the antiderivative of sin t is −cos t."), (x0 + k, "Subtract the value of the antiderivative at t = 0 as well."), (y0 + 2 * k, "That starts from the y-coordinate."), (k, "Integrate the velocity and add the starting coordinate.")],
                   f"x(π) = {n_(x0)} + the integral from 0 to π of {k} sin t dt. The integral is [−{k} cos t] from 0 to π, which is {k} + {k} = {2 * k}. So x(π) = {n_(x0 + 2 * k)}.", est=110)
    # acceleration → velocity → speed at t
    p, q = rng.choice([(3, 4), (4, 3), (6, 8), (5, 12), (8, 6)])
    T = rng.randint(1, 3)
    ax, u = rng.randint(1, 3), rng.randint(1, 5)
    # a(t) = <2ax t, q'> with v(0) chosen so that v(T) = (p, q)
    vx0 = p - ax * T * T
    vy0 = q - u * T
    sp = math.isqrt(p * p + q * q)
    return val(rng, f"A particle moves in the plane with acceleration {V(coef(2 * ax, 't'), u)}, and its velocity at t = 0 is {V(n_(vx0), n_(vy0))}. What is its speed at t = {T}?", sp,
               [(p + q, "Speed is the length of the velocity vector, √(x′² + y′²)."), (round(math.hypot(2 * ax * T, u), 2), "That is the size of the acceleration."), (round(math.hypot(ax * T * T, u * T), 2), "Add the velocity at t = 0."), (p, "That is the x-component of the velocity alone."), (q, "That is the y-component of the velocity alone."), (sp * sp, "Take the square root.")],
               f"Integrating, the velocity at t = {T} is {V(f'{n_(vx0)} + {ax * T * T}', f'{n_(vy0)} + {u * T}')} = {V(p, q)}. The speed is √({p * p} + {q * q}) = {sp}.", est=120)


# ----------------------------------------------------------------- series

@topic("partial_sums")
def partial_sums(rng, d):
    """10.1: a series converges when its partial sums approach a number."""
    p, q, r = rng.randint(2, 9), rng.randint(1, 5), rng.randint(1, 9)
    if d == "easy":
        L = F(p, q)
        fm = f"({coef(p, 'n')} + {r})/({coef(q, 'n')} + {q + 1})"
        if F(r, q + 1) == L:
            raise Degenerate
        if rng.random() < 0.5:
            return say(rng, f"The nth partial sum of a series is Sₙ = {fm}. Which statement about the series is true?", f"It converges to {frac(L)}.",
                       [("It converges to 0.", "The terms approach 0. The sum is the limit of the partial sums."), ("It diverges, because its partial sums do not approach 0.", "The terms have to approach 0, not the partial sums."), (f"It converges to {frac(F(p + r, 2 * q + 1))}.", "That is S₁, the first term alone."), ("It cannot be decided without a formula for the terms.", "The partial sums decide it: the sum is their limit.")],
                       f"The sum of a series is the limit of its partial sums. As n grows, Sₙ approaches {p}/{q}{'' if frac(L) == f'{p}/{q}' else f' = {frac(L)}'}.")
        S = lambda n: F(p * n + r, q * n + q + 1)
        n = rng.randint(2, 4)
        return val(rng, f"The nth partial sum of the series ∑ aₙ, summed from n = 1 to ∞, is Sₙ = {fm}. What is the value of a{chr(0x2080 + n)}?", S(n) - S(n - 1),
                   [(S(n), f"That is the sum of the first {n} terms."), (S(n - 1) - S(n), "Subtract the earlier partial sum from the later one."), (L, "That is the sum of the whole series."), (S(n + 1) - S(n), f"That is a{chr(0x2080 + n + 1)}."), (S(n - 1), "That is the first term alone." if n == 2 else f"That is the sum of the first {n - 1} terms."), (L - S(n), f"That is the sum of the terms after the first {n}.")],
                   f"The nth term is what is added to the partial sum before it: a{chr(0x2080 + n)} = S{chr(0x2080 + n)} − S{chr(0x2080 + n - 1)} = {frac(S(n))} − {frac(S(n - 1))} = {frac(S(n) - S(n - 1))}.", fmt=frac)
    if d == "medium":
        k = rng.choice([1, 2, 3])
        c = rng.randint(1, 6)
        ans = F(c, k) * sum(F(1, j) for j in range(1, k + 1))
        gen = f"{c}/n − {c}/(n + {k})"
        ans = c * sum(F(1, j) for j in range(1, k + 1))
        return val(rng, f"What is the sum of the series ∑ [{gen}], summed from n = 1 to ∞?", ans,
                   [(c, "More than one term is left when the partial sums collapse.") if k > 1 else (0, "The terms approach 0, but the first ones add up to something."), (0, "The terms cancel in pairs, but the first ones have nothing to cancel with."), (F(c) - F(c, k + 1), "That is only the first term."), (F(c, k), f"The terms up to {c}/{k} are all left over."), (ans + F(c, k + 1), f"The term {c}/{k + 1} cancels."), (2 * ans, "Each term that is left counts once."), (F(c, k + 1), f"That is the first number to be subtracted. It cancels.")],
                   f"In a partial sum every {c}/m with m > {k} is added once and subtracted once, up to a few terms at the end that approach 0. What is left is " + " + ".join(f"{c}/{j}" if j > 1 else str(c) for j in range(1, k + 1)) + (f" = {frac(ans)}." if k > 1 else "."), fmt=frac, est=120)
    kind = rng.choice(["table", "ln", "claim"])
    if kind == "ln":
        k = rng.randint(1, 3)
        return say(rng, f"The nth term of a series is ln((n + {k + 1})/(n + {k})), for n ≥ 1. Which statement about the series is true?", f"It diverges: its nth partial sum is ln(n + {k + 1}) − ln {k + 1}.",
                   [(f"It converges to 0, because its terms approach ln 1 = 0.", "Terms that approach 0 are not enough. Look at the partial sums."), (f"It converges to −ln {k + 1}: all the other logarithms cancel.", f"The last logarithm, ln(n + {k + 1}), does not cancel, and it grows without bound."), ("It diverges, because its terms do not approach 0.", "The terms do approach ln 1 = 0.")],
                   f"Each term is ln(n + {k + 1}) − ln(n + {k}). In the partial sum everything cancels except ln(n + {k + 1}) − ln {k + 1}, which grows without bound. The terms approach 0, and the series diverges all the same.", est=120)
    if kind == "table":
        c = rng.randint(2, 9)
        rat = rng.choice([F(1, 2), F(1, 3), F(2, 3)])
        conv = rng.random() < 0.5
        L = c / (1 - rat)
        ns = [1, 2, 3, 10, 100, 1000]
        if conv:
            Sn = [L * (1 - rat ** n) for n in ns]
        else:
            Sn = [F(round(c * n ** 0.5 * 1000), 1000) for n in ns]
        rows = [[str(n), n_(round(float(s), 3)) if float(s) != int(s) else str(int(s))] for n, s in zip(ns, Sn)]
        if conv:
            return say(rng, "The table gives some partial sums Sₙ of a series with positive terms, and they keep to the pattern shown. What does the table suggest?", f"The series converges, and its sum is about {n_(round(float(L), 1)) if float(L) != int(L) else int(L)}.",
                       [("The series diverges, because the partial sums do not approach 0.", "The terms have to approach 0, not the partial sums."), (f"The series diverges, because the partial sums keep increasing.", "They increase, but they level off below a fixed number."), ("The series converges, and its sum is about 0.", "The differences between partial sums approach 0. The sum is what the partial sums approach.")],
                       f"The partial sums increase and level off near {n_(round(float(L), 3))}. The limit of the partial sums is the sum of the series.", table("Partial sums", ["n", "Sₙ"], rows))
        return say(rng, "The table gives some partial sums Sₙ of a series with positive terms, and they keep to the pattern shown. What does the table suggest?", "The series diverges, because the partial sums grow without bound.",
                   [("The series converges, because each step adds less than the one before.", "Smaller and smaller steps are not enough. The partial sums do not level off."), (f"The series converges, and its sum is about {n_(round(float(Sn[-1]), 1))}.", "That is the last partial sum shown. With 100 times as many terms the sum is about 10 times as large, and it goes on growing."), ("The series diverges, because its terms do not approach 0.", "The steps between partial sums do shrink toward 0. It is the partial sums that have no limit.")],
                   "With 100 times as many terms the partial sum is about 10 times as large. It passes every number, so the partial sums have no limit.", table("Partial sums", ["n", "Sₙ"], rows))
    L = rng.randint(2, 9)
    return say(rng, f"The partial sums Sₙ of the series ∑ aₙ approach {L} as n approaches ∞. Which statement must be true?", f"aₙ approaches 0 as n approaches ∞.",
               [(f"aₙ approaches {L} as n approaches ∞.", f"The partial sums approach {L}. The terms are the differences between partial sums."), ("The series ∑ |aₙ| converges as well.", "The series may converge only conditionally."), (f"No partial sum is greater than {L}.", f"If some terms are negative, the partial sums may pass {L} and come back."), ("The ratio of successive terms approaches a number less than 1.", "∑ 1/n² converges, and its ratio of terms approaches 1.")],
               f"aₙ = Sₙ − Sₙ₋₁, and both partial sums approach {L}. Their difference approaches 0.", est=100)


@topic("integral_test")
def integral_test(rng, d):
    """10.4: when the integral test applies, and what it says."""
    k = rng.randint(1, 6)
    if d == "easy":
        good = [(f"1/(n² + {k})", f"1/(x² + {k})"), (f"1/(n + {k})", f"1/(x + {k})"), (f"1/(n + {k})²", f"1/(x + {k})²"), (f"e^(−{k + 1}n)", f"e^(−{k + 1}x)"), (f"1/√(n + {k})", f"1/√(x + {k})")]
        t, f = rng.choice(good)
        return say(rng, "To which series can the integral test be applied directly?", f"∑ {t}",
                   rng.sample([(f"∑ (−1)ⁿ/n{sup(rng.randint(2, 3))}", "The terms have alternating signs. The test needs a positive function."), (f"∑ (sin n)/n²", "The terms are not all positive and do not decrease steadily."), (f"∑ n/(n + {k})", "The terms increase. The test needs a decreasing function."), (f"∑ (1 + cos n)/n²", "The terms do not decrease steadily: cos n rises and falls.")], 3),
                   f"The test needs a function that is positive, continuous and decreasing for x ≥ 1. f(x) = {f} is all three, and it equals the terms at whole numbers.", est=80)
    if d == "medium":
        kind = rng.choice(["ln", "sq", "exp", "xln", "xln2"])
        rows = {"ln": (f"n/(n² + {k})", f"x/(x² + {k})", f"(1/2) ln(x² + {k})", None), "sq": (f"1/(n² + {k * k})", f"1/(x² + {k * k})", f"{'' if k == 1 else f'(1/{k}) '}arctan({'x' if k == 1 else f'x/{k}'})", True),
                "exp": ("n·e^(−n²)", "x·e^(−x²)", "−(1/2)e^(−x²)", True), "xln": ("1/(n ln n)", "1/(x ln x)", "ln(ln x)", None), "xln2": ("1/(n(ln n)²)", "1/(x(ln x)²)", "−1/ln x", True)}
        t, f, anti, conv = rows[kind]
        start = 2 if kind.startswith("xln") else 1
        C, D = "It converges, because the integral converges.", "It diverges, because the integral diverges."
        why = {"ln": f"{anti} grows without bound", "sq": f"{anti} approaches {'π/2' if k == 1 else f'π/{2 * k}'}", "exp": "−(1/2)e^(−x²) approaches 0", "xln": "ln(ln x) grows without bound, though slowly", "xln2": "−1/ln x approaches 0"}[kind]
        return say(rng, f"The integral test is used on the series ∑ {t}, summed from n = {start} to ∞, with f(x) = {f}. An antiderivative of f is {anti}. What does the test show?", C if conv else D,
                   [(D if conv else C, f"As x approaches ∞, {why}."), ("It converges, because f(x) approaches 0 as x approaches ∞.", "That alone proves nothing: 1/x approaches 0 as well, and the harmonic series diverges."), (f"It diverges, because f({start}) is not 0." if conv else f"It converges to the value of the integral from {start} to ∞.", "One term does not decide convergence." if conv else "The integral has no value here, and even when it has one the sum is a different number.")],
                   f"f is positive, continuous and decreasing for {'x ≥ 2' if kind.startswith('xln') else 'large x'}. As x approaches ∞, {why}, so the integral from {start} to ∞ {'converges' if conv else 'diverges'}, and the series does the same.", est=110)
    kind = rng.choice(["value", "p", "missing"])
    if kind == "value":
        V = rng.choice(["1/2", "2/3", "π/4", "1/4"])
        return say(rng, f"The function f is positive, continuous and decreasing for x ≥ 1, and the integral from 1 to ∞ of f(x) dx is {V}. What can be concluded about the series ∑ f(n), summed from n = 1 to ∞?", f"It converges, and its sum is greater than {V}.",
                   [(f"It converges, and its sum is exactly {V}.", "The terms are areas of rectangles, not the area under the curve."), (f"It converges, and its sum is less than {V}.", "The rectangles with heights f(1), f(2), f(3) and so on, drawn to the right, lie above the curve."), ("It may converge or diverge: the test decides only divergence.", "The test works both ways: the series and the integral converge together or diverge together.")],
                   f"By the integral test the series converges. Each rectangle of width 1 with height f(n), from n to n + 1, covers the area under the curve there, because f decreases. So the sum is greater than the integral, {V}.", est=120)
    if kind == "p":
        c = rng.randint(1, 5)
        return say(rng, f"For which values of p does the series ∑ 1/(n(ln n)ᵖ), summed from n = 2 to ∞, converge?", "p > 1",
                   [("p > 0", "For p = 1 an antiderivative of 1/(x ln x) is ln(ln x), which grows without bound."), ("p ≥ 1", "At p = 1 an antiderivative is ln(ln x), which grows without bound."), ("All values of p", "For p ≤ 1 the integral diverges."), ("No values of p", "For p = 2 an antiderivative is −1/ln x, which approaches 0.")],
                   "Use the integral test with u = ln x: the integral of 1/(x(ln x)ᵖ) becomes the integral of 1/uᵖ, which converges only when p > 1.", est=120)
    return say(rng, "A student wants to use the integral test on ∑ aₙ, where aₙ = sin²(πn) + 1/n², with f(x) = sin²(πx) + 1/x² for x ≥ 1. The integral of f from 1 to ∞ diverges. What follows?", "Nothing: f is not decreasing, so the test cannot be used with it.",
               [("The series diverges, because the integral diverges.", "The test needs a decreasing function. This f keeps rising and falling."), ("The series converges to 0, because sin(πn) = 0 for every n.", "Then aₙ = 1/n², and those terms add up to more than 0."), ("The series diverges, because aₙ does not approach 0.", "sin(πn) = 0 for every whole number n, so aₙ = 1/n², which approaches 0.")],
               "Between whole numbers sin²(πx) rises to 1 and falls back, so f does not decrease. In fact aₙ = 1/n² for every n, and the series converges.", est=130)


@topic("comparison_tests")
def comparison_tests(rng, d):
    """10.6: direct comparison and limit comparison."""
    a, b, c = rng.randint(2, 7), rng.randint(1, 9), rng.randint(1, 9)
    if d == "easy":
        p, q = rng.choice([(1, 3), (1, 4), (2, 4), (0, 2), (1, 2), (2, 3), (0, 1)])
        top = {0: str(a), 1: f"{a}n + {b}", 2: f"{a}n² + {b}"}[p]
        den = f"n{'' if q == 1 else sup(q)} + {c}"
        r = q - p
        N = lambda e: "n" + ("" if e == 1 else sup(e))
        P = lambda e: "∑ 1/" + N(e)
        kept = f"{coef(a, N(p))}/{N(q)} = {a}/{N(r)}" if p else f"{a}/{N(q)}"
        return say(rng, f"Which series is the best one to compare with ∑ {top if p == 0 else f'({top})'}/({den}) in the limit comparison test?", P(r),
                   [(P(e), f"The ratio of the terms to 1/{N(e)} {'grows without bound' if e > r else 'approaches 0'}. A comparison needs a limit that is a positive number.") for e in (1, 2, 3, 4) if e != r],
                   f"Keep only the highest powers: {kept}. The ratio of the terms to 1/n{'' if r == 1 else sup(r)} approaches {a}, a positive number, so both series do the same: they {'diverge' if r == 1 else 'converge'}.")
    if d == "medium":
        kind = rng.choice(["ratio", "which"])
        q = rng.choice([2, 3])
        if kind == "ratio":
            e = rng.randint(2, 6)
            if a == e:
                raise Degenerate
            L = F(a, e)
            return val(rng, f"The limit comparison test is used on ∑ {coef(a, 'n')}/({e}n{sup(q)} + {c}) and ∑ 1/n{'' if q == 2 else '²'}. What is the limit, as n approaches ∞, of the ratio of the terms, [{coef(a, 'n')}/({e}n{sup(q)} + {c})]/[1/n{'' if q == 2 else '²'}]?", L,
                       [(0, "The numerator and the denominator of the ratio have the same degree."), (1, "The coefficients of the highest powers do not cancel."), (F(e, a), "The ratio is upside down."), (F(a, e + c), "The constant in the denominator plays no part when n is large."), (a, f"Divide by the coefficient {e} as well."), (F(a, c), "The highest powers decide, not the constant.")],
                       f"The ratio is {coef(a, 'n' + sup(q))}/({e}n{sup(q)} + {c}), which approaches {frac(L)}. That is a positive number, so the two series do the same: both {'diverge' if q == 2 else 'converge'}.", fmt=frac)
        g = rng.choice([(f"∑ 1/(2ⁿ + {c})", f"1/(2ⁿ + {c}) < 1/2ⁿ, and ∑ 1/2ⁿ converges.", [(f"1/(2ⁿ + {c}) < 1/n, and ∑ 1/n diverges.", "Being smaller than a divergent series shows nothing."), (f"1/(2ⁿ + {c}) > 1/2ⁿ, and ∑ 1/2ⁿ converges.", "The larger denominator makes the fraction smaller."), (f"1/(2ⁿ + {c}) approaches 0 as n approaches ∞.", "Terms that approach 0 are not enough.")], "converges"),
                        (f"∑ 1/(n² + {coef(c, '√n')})", f"1/(n² + {coef(c, '√n')}) < 1/n², and ∑ 1/n² converges.", [(f"1/(n² + {coef(c, '√n')}) < 1/√n, and ∑ 1/√n diverges.", "Being smaller than a divergent series shows nothing."), (f"1/(n² + {coef(c, '√n')}) > 1/n², and ∑ 1/n² converges.", "The larger denominator makes the fraction smaller."), (f"1/(n² + {coef(c, '√n')}) approaches 0 as n approaches ∞.", "Terms that approach 0 are not enough.")], "converges"),
                        (f"∑ (n + {c})/n²", f"(n + {c})/n² > 1/n, and ∑ 1/n diverges.", [(f"(n + {c})/n² > 1/n², and ∑ 1/n² converges.", "Being larger than a convergent series shows nothing."), (f"(n + {c})/n² < 1/n, and ∑ 1/n diverges.", f"n + {c} is greater than n, so the fraction is greater than n/n² = 1/n."), (f"(n + {c})/n² does not approach 0 as n approaches ∞.", "The terms do approach 0: the denominator has the higher degree.")], "diverges"),
                        (f"∑ (3 + sin n)/n", f"(3 + sin n)/n ≥ 2/n, and ∑ 2/n diverges.", [(f"(3 + sin n)/n ≤ 4/n, and ∑ 4/n diverges.", "Being smaller than a divergent series shows nothing."), ("(3 + sin n)/n ≥ 1/n², and ∑ 1/n² converges.", "Being larger than a convergent series shows nothing."), ("sin n has no limit as n approaches ∞.", "The terms still approach 0. That sin n has no limit decides nothing.")], "diverges")])
        return say(rng, f"Which fact shows that the series {g[0]}, summed from n = 1 to ∞, {g[3]}?", g[1], g[2], f"For the comparison test, terms smaller than those of a convergent series give convergence, and terms larger than those of a divergent series give divergence. Here {g[1][0].lower() + g[1][1:] if g[1][0].isalpha() else g[1]}", est=110)
    kind = rng.choice(["logic", "exp", "root"])
    if kind == "logic":
        big = rng.random() < 0.5
        s1, s2 = ("converges", "∑ aₙ") if big else ("diverges", "∑ bₙ")
        if big:
            return say(rng, "For every n ≥ 1, 0 < aₙ < bₙ. The series ∑ aₙ converges. What can be concluded about ∑ bₙ?", "Nothing: it may converge or diverge.",
                       [("It converges, because its terms are greater than those of a convergent series.", "That would need smaller terms. ∑ 1/n has greater terms than ∑ 1/n², and it diverges."), ("It diverges, because its terms are greater than those of a convergent series.", "∑ 2/n² has greater terms than ∑ 1/n², and it converges."), ("It converges, because bₙ approaches 0 if aₙ does.", "bₙ need not approach 0, and approaching 0 would not be enough.")],
                       "Greater terms than those of a convergent series allow both: ∑ 2/n² converges and ∑ 1/n diverges, and both are greater than ∑ 1/(n² + 1).", est=100)
        return say(rng, "For every n ≥ 1, 0 < aₙ < bₙ. The series ∑ aₙ diverges. What can be concluded about ∑ bₙ?", "It diverges, by the comparison test.",
                   [("Nothing: it may converge or diverge.", "Its partial sums are greater than those of ∑ aₙ, which grow without bound."), ("It converges, because its terms are positive.", "Positive terms do not give convergence."), ("It diverges, because bₙ does not approach 0.", "bₙ may approach 0. It is the comparison that gives divergence.")],
                   "All terms are positive, so the partial sums of ∑ aₙ grow without bound. Those of ∑ bₙ are greater, so they do the same.", est=100)
    if kind == "exp":
        u = rng.randint(2, 4)
        v = u + rng.randint(1, 3)
        w = rng.randint(1, 5)
        return say(rng, f"What does the limit comparison test with ∑ ({F(u, v)})ⁿ show about the series ∑ ({u}ⁿ + {w})/({v}ⁿ − 1), summed from n = 1 to ∞?", "It converges: the ratio of the terms approaches 1.",
                   [("It diverges: the ratio of the terms approaches 1.", "The ratio test needs a limit less than 1. Here two different series are compared, and any positive limit will do."), ("It converges: the ratio of the terms approaches 0.", f"The added {w} and the −1 lose their weight, and the ratio of the terms approaches 1."), (f"Nothing, because {u}ⁿ and {v}ⁿ both grow without bound.", "The quotient of the two still approaches 0, like the terms of a geometric series.")],
                   f"For large n the terms behave like {u}ⁿ/{v}ⁿ = ({u}/{v})ⁿ. The ratio of the terms approaches 1, a positive number, and the geometric series converges because {u}/{v} < 1.", est=120)
    q, r = rng.choice([(3, F(1, 2)), (5, F(3, 2))])
    conv = r > 1
    R = "√n" if r == F(1, 2) else f"n^({r})"
    return say(rng, f"Does the series ∑ {a}n/√(n{sup(q)} + {c}), summed from n = 1 to ∞, converge or diverge?", f"It {'converges' if conv else 'diverges'}, by limit comparison with ∑ 1/{R}.",
               [(f"It {'diverges' if conv else 'converges'}, by limit comparison with ∑ 1/{R}.", f"A p-series with p = {r} {'converges' if conv else 'diverges'}."), (f"It converges, by limit comparison with ∑ 1/n^({F(q, 2)}).", f"The n in the numerator lowers the power: n/n^({F(q, 2)}) = 1/{R}."), ("It converges, because its terms approach 0.", "Terms that approach 0 are not enough."), (f"It diverges, by limit comparison with ∑ 1/n^({F(q, 2)}).", f"The n in the numerator lowers the power: n/n^({F(q, 2)}) = 1/{R}.")][:4],
               f"For large n the terms behave like {a}n/n^({F(q, 2)}) = {a}/{R}. The ratio to 1/{R} approaches {a}, and the p-series with p = {r} {'converges' if conv else 'diverges'}.", est=130)


@topic("alternating_series_test")
def alternating_test(rng, d):
    """10.7: the two conditions of the alternating series test."""
    k = rng.randint(1, 8)
    if d == "easy":
        good = [f"∑ (−1)ⁿ/√(n + {k})", f"∑ (−1)ⁿ/(n + {k})", f"∑ (−1)ⁿ⁺¹/ln(n + {k + 1})", f"∑ (−1)ⁿ/({k + 1}n − 1)"]
        bad = [(f"∑ (−1)ⁿn/(n + {k})", "The absolute values approach 1, not 0."), (f"∑ (−1)ⁿ(1 + 1/n)", "The absolute values approach 1, not 0."), (f"∑ (−1)²ⁿ/(n + {k})", "(−1)²ⁿ is always 1, so the signs do not alternate."), (f"∑ (−1)ⁿ·{k + 1}ⁿ/n", "The absolute values grow without bound."), ("∑ (cos n)/n", "The signs of cos n do not alternate.")]
        return say(rng, "For which series, summed from n = 1 to ∞, does the alternating series test show convergence?", rng.choice(good), rng.sample(bad, 3),
                   "The test needs signs that alternate and absolute values that decrease to 0. Only this series has both.")
    if d == "medium":
        if rng.random() < 0.5:
            t, dec = rng.choice([(f"(−1)ⁿ/(n² + {k})", None), (f"(−1)ⁿ/√(n + {k})", None), (f"(−1)ⁿ⁺¹/({k + 1}n + 1)", None)])
            b = t.split("/", 1)[1]
            b = f"1/{b}"
            return say(rng, f"The alternating series test is used on ∑ {t}. Which two facts about bₙ = {b} have to be checked?", "bₙ decreases as n increases, and bₙ approaches 0.",
                       [("bₙ approaches 0, and the limit of bₙ₊₁/bₙ is less than 1.", "The two conditions are that bₙ decreases and that it approaches 0. A limit of the ratio belongs to the ratio test."), ("bₙ is positive, and the series ∑ bₙ converges.", "That would show absolute convergence. The alternating series test does not need it."), ("bₙ decreases as n increases, and bₙ is less than 1 for every n.", "Being less than 1 is not enough. bₙ must approach 0.")],
                       "If the absolute values of an alternating series decrease and approach 0, the partial sums close in on one number, and the series converges.", est=80)
        p = rng.choice([F(1, 2), F(1, 3), F(2, 3), F(3, 4), 1])
        nm = "n" if p == 1 else "√n" if p == F(1, 2) else f"n^({p})"
        return say(rng, f"What does the alternating series test show about ∑ (−1)ⁿ/{nm}, summed from n = 1 to ∞?", "It converges. The test does not say whether it converges absolutely.",
                   [("It converges absolutely, because 1/" + nm + " decreases to 0.", f"The absolute values form the series ∑ 1/{nm}, which diverges (p = {p})."), (f"It diverges, because ∑ 1/{nm} diverges.", "The signs matter: a series can converge although its absolute values do not."), ("Nothing, because the alternating series test can show only that a series diverges.", "That describes the nth term test. This test shows convergence.")],
                   f"1/{nm} decreases to 0 and the signs alternate, so the series converges. The series of absolute values is a p-series with p = {p}, which diverges, so the convergence is conditional.", est=100)
    kind = rng.choice(["fail", "eventually", "terms"])
    if kind == "fail":
        return say(rng, "In the alternating series 1 − 1/2² + 1/3 − 1/4² + 1/5 − 1/6² + …, the terms approach 0. Why does the alternating series test not apply?", "The absolute values do not decrease: 1/3 is greater than 1/2².",
                   [("The signs do not alternate after the fourth term.", "They do alternate: plus for odd n, minus for even n."), ("The absolute values approach 0 too slowly for the test.", "The test has no condition on speed."), ("The absolute values have to form a convergent series.", "The test does not need that.")],
                   "For odd n the absolute value is 1/n and for even n it is 1/n². These jump down and up: 1/4, then 1/3, then 1/16, then 1/5. One of the two conditions fails. (This series in fact diverges.)", est=120) if rng.random() < 0.5 else say(
                   rng, f"The absolute values of the terms of an alternating series decrease, and they approach {F(1, k + 1)}. What follows?", "The series diverges, by the nth term test.",
                   [("The series converges, by the alternating series test.", "That test needs absolute values that approach 0."), (f"The series converges to {F(1, k + 1)}.", "That is the limit of the absolute values of the terms, not a sum."), ("Nothing, because the alternating series test does not apply.", "Another test does: the terms do not approach 0.")],
                   f"The terms swing between values near {F(1, k + 1)} and −{F(1, k + 1)}, so they do not approach 0, and the series diverges.", est=90)
    if kind == "eventually":
        t, why, n0 = rng.choice([(f"(−1)ⁿ n/(n² + {4 * k * k})", f"The derivative of x/(x² + {4 * k * k}) is negative only for x > {2 * k}", 2 * k), ("(−1)ⁿ (ln n)/n", "The derivative of (ln x)/x is (1 − ln x)/x², which is negative only for x > e", 3)])
        return say(rng, f"The absolute values of the terms of ∑ {t} increase at first and then decrease to 0. What can be concluded?", "The series converges, because the first few terms do not affect convergence.",
                   [("The series diverges, because the absolute values do not decrease from the start.", "It is enough that they decrease from some term on."), ("Nothing, because the alternating series test needs every term to decrease.", "Leave out the first few terms and use the test on the rest."), ("The series converges absolutely, because its terms approach 0.", "The absolute values behave like 1/n or larger, and that series diverges.")],
                   f"{why}. From then on the test applies, and adding finitely many terms at the beginning changes the sum, not whether the series converges.", est=120)
    p = rng.randint(2, 4)
    return say(rng, f"Which statement about ∑ (−1)ⁿ/n{sup(p)} and ∑ (−1)ⁿ/n is true?", "Both converge, and only the first converges absolutely.",
               [("Both converge, and both converge absolutely.", "∑ 1/n, the harmonic series, diverges."), ("Both converge, and neither converges absolutely.", f"∑ 1/n{sup(p)} is a p-series with p = {p}, which converges."), ("Only the first converges, by comparison with a p-series.", "The second is the alternating harmonic series, which converges by the alternating series test.")],
               f"Both pass the alternating series test. Among the absolute values, ∑ 1/n{sup(p)} converges and ∑ 1/n diverges.", est=90)


@topic("ratio_test")
def ratio_test(rng, d):
    """10.8: the limit of the ratio of successive terms, and what each value of it means."""
    a, b = rng.randint(2, 9), rng.randint(2, 9)
    if d == "easy":
        p = rng.randint(1, 4)
        kind = rng.choice(["down", "up"])
        N = "n" if p == 1 else f"n{sup(p)}"
        if kind == "down":
            t, L = f"{N}/{a}ⁿ", F(1, a)
        else:
            t, L = f"{a}ⁿ/{N}", F(a)
        fac = ("((n + 1)/n)" if kind == "down" else "(n/(n + 1))") + (sup(p) if p > 1 else "")
        return val(rng, f"For the series ∑ {t}, what is the limit, as n approaches ∞, of |aₙ₊₁/aₙ|?", L,
                   [(1 / L, "The ratio is upside down: put the later term on top."), (1, f"The powers of n give a factor that approaches 1, but {a}ⁿ⁺¹/{a}ⁿ is {a}."), (0, "The terms may approach 0, but this is the limit of the ratio of two terms."), (L * p if p > 1 else L * 2, f"The factor {fac} approaches 1, not {p if p > 1 else 2}."), (L ** 2, f"{a}ⁿ⁺¹/{a}ⁿ is {a}, one factor and not two."), (L ** p if p > 2 else L / 2, "Only one more factor appears from one term to the next.")],
                   f"aₙ₊₁/aₙ = {f'{fac}·(1/{a})' if kind == 'down' else f'{a}·{fac}'}. The factor with n approaches 1, so the limit is {frac(L)}, and the series {'converges' if L < 1 else 'diverges'}.", fmt=frac)
    if d == "medium":
        kind = rng.choice(["fact", "fact2", "mix"])
        if kind == "fact":
            t, ratio, lim, conv = f"{a}ⁿ/n!", f"{a}/(n + 1)", "0", True
        elif kind == "fact2":
            t, ratio, lim, conv = f"n!/{10 * a}ⁿ", f"(n + 1)/{10 * a}", "∞", False
        else:
            if a == b:
                raise Degenerate
            t, ratio, lim, conv = f"n·{a}ⁿ/{b}ⁿ", f"((n + 1)/n)·({a}/{b})", frac(F(a, b)), a < b
        good, bad = "converges", "diverges"
        opt = lambda L, c: f"The limit is {L}, so the series {'converges' if c else 'diverges'}."
        wrong = [(opt(lim, not conv), "A limit less than 1 means convergence, and a limit greater than 1, or ∞, means divergence.")]
        wrong += [(opt("∞" if lim == "0" else "0" if lim == "∞" else frac(F(b, a)), not conv), "The ratio is upside down: put the later term on top."), ("The limit is 1, so the test gives no conclusion.", f"The ratio is {ratio}.")]
        if kind == "mix":
            wrong[2] = ("The limit is 1, so the test gives no conclusion.", f"The factor (n + 1)/n approaches 1, but {a}/{b} stays.")
        return say(rng, f"What does the ratio test show about the series ∑ {t}, summed from n = 1 to ∞?", opt(lim, conv), wrong, f"The ratio of successive terms is {ratio}, which " + ("grows without bound" if lim == "∞" else f"approaches {lim}. That is {'less' if conv else 'greater'} than 1") + f", so the series {'converges' if conv else 'diverges'}.", est=100)
    kind = rng.choice(["inconclusive", "given", "x", "fact"])
    if kind == "inconclusive":
        p = rng.choice([1, 2, 3])
        s = f"∑ 1/n{sup(p) if p > 1 else ''}" if rng.random() < 0.5 else f"∑ {a}/(n{sup(p) if p > 1 else ''} + {b})"
        return say(rng, f"What does the ratio test show about the series {s}, summed from n = 1 to ∞?", "Nothing: the limit of the ratio is 1, so another test is needed.",
                   [("It converges: the ratio of successive terms is less than 1 for every n.", "It is the limit of the ratio that counts, and that limit is 1."), ("It diverges: the ratio of successive terms does not approach 0.", "The ratio does not have to approach 0. Its limit has to be less than 1."), ("It converges: the limit of the ratio is 0.", "Each term is nearly as large as the one before, so the ratio approaches 1.")],
                   f"The ratio of successive terms approaches 1 whenever the terms are built from powers of n alone. {'This one is' if s.startswith('∑ 1/') else 'This one behaves like'} a p-series with p = {p}, which {'diverges' if p == 1 else 'converges'}.", est=90)
    if kind == "given":
        L = rng.choice([F(1, 3), F(2, 3), F(3, 4), F(4, 3), F(3, 2), F(5, 4)])
        conv = L < 1
        return say(rng, f"The terms of ∑ aₙ are not 0, and |aₙ₊₁/aₙ| approaches {L} as n approaches ∞. Which statement must be true?", "The series ∑ aₙ converges absolutely." if conv else "The series diverges, and its terms do not approach 0.",
                   ([(f"The series ∑ aₙ converges, and its sum is a₁/(1 − {L}).", "That holds for a geometric series. Here the ratio is only close to a constant for large n."), ("The series ∑ aₙ converges, but perhaps only conditionally.", "The test uses absolute values, so the convergence is absolute."), (f"The terms aₙ approach {L} as n approaches ∞.", "It is the ratio of the terms that approaches this number. The terms approach 0.")] if conv else
                    [("The series diverges, although its terms approach 0.", f"Each term is about {L} times as large as the one before, so the terms grow."), ("The series converges if its signs alternate.", "The absolute values grow, so the terms do not approach 0 whatever the signs."), ("The test gives no conclusion.", "It gives none only when the limit is 1.")]),
                   f"By the ratio test a limit of {L}, {'less' if conv else 'greater'} than 1, means {'absolute convergence' if conv else 'divergence. Each term is larger in size than the one before, from some point on'}.", est=90)
    if kind == "x":
        c = rng.randint(1, 5)
        R = rng.randint(2, 6)
        return say(rng, f"The ratio test is used on the power series ∑ n(x − {c})ⁿ/{R}ⁿ. The limit of the ratio of successive terms is |x − {c}|/{R}. For which values of x does the test show convergence, and what about the ends of that interval?", f"{n_(c - R)} < x < {c + R}. The ends need another test, because the limit there is 1.",
                   [(f"{n_(c - R)} ≤ x ≤ {c + R}. The ends are included, because the limit there is 1.", "At a limit of 1 the ratio test gives no conclusion."), (f"−{R} < x < {R}. The ends need another test, because the limit there is 1.", f"The series is centered at {c}, not at 0."), (f"{n_(c - R)} < x < {c + R}. At the ends the series diverges, because the limit there is 1.", "At a limit of 1 the ratio test gives no conclusion, neither convergence nor divergence.")],
                   f"The limit is less than 1 when |x − {c}| < {R}, that is, for {n_(c - R)} < x < {c + R}. At x = {n_(c - R)} and x = {c + R} the limit is exactly 1, and each end has to be tested on its own.", est=120)
    t, simp, L = rng.choice([("(n!)²/(2n)!", "(n + 1)²/((2n + 1)(2n + 2))", F(1, 4)), ("(2n)!/(n!)²", "(2n + 1)(2n + 2)/(n + 1)²", F(4)), (f"nⁿ/n!", "(1 + 1/n)ⁿ", None)])
    if L is None:
        raise Degenerate
    return val(rng, f"For the series ∑ {t}, what is the limit, as n approaches ∞, of aₙ₊₁/aₙ?", L,
               [(1 / L, "The ratio is upside down: put the later term on top."), (F(1, 2) if L < 1 else F(2), "(2n + 2)! has two more factors than (2n)!: (2n + 1) and (2n + 2)."), (1, "The highest powers do not have equal coefficients."), (0, "The numerator and the denominator of the ratio have the same degree."), (F(1, 2) * L if L > 1 else F(1, 8), "Divide the leading coefficients: 1·1 by 2·2." if L < 1 else "Divide the leading coefficients: 2·2 by 1·1."), (F(3), "Divide the leading coefficients: 2·2 by 1·1.")],
               f"(n + 1)! = (n + 1)·n!, and (2n + 2)! = (2n + 2)(2n + 1)·(2n)!. The ratio is {simp}, which approaches {frac(L)}. So the series {'converges' if L < 1 else 'diverges'}.", fmt=frac, est=130)


def _tidy_number(v):
    """A decimal of at most four places, or a fraction with a small denominator ("?" when neither fits)."""
    v = F(v)
    if (v * 10000).denominator == 1:
        return dec(v)
    return frac(v) if v.denominator <= 400 else "?"


@topic("taylor_polynomials")
def taylor_build(rng, d):
    """10.11 and 10.14: building Taylor polynomials and using them to approximate."""
    if d == "easy":
        c = rng.choice([0, 0, 1, 2, 3, -1])
        v = [nz(rng, -6, 9) for _ in range(3)]
        v[2] = 2 * nz(rng, -4, 5)
        U = br(c)
        P = lambda c0, c1, c2: J(n_(c0), coef(c1, U) if c1 else "", coef(c2, U + "²") if F(c2).denominator == 1 else f"({c2}){U}²")
        right = P(v[0], v[1], v[2] // 2)
        return say(rng, f"A function f has f({n_(c)}) = {n_(v[0])}, f′({n_(c)}) = {n_(v[1])} and f″({n_(c)}) = {n_(v[2])}. What is the second-degree Taylor polynomial for f about x = {n_(c)}?", right,
                   [(P(v[0], v[1], v[2]), "The coefficient of the squared term is f″ divided by 2!."), (P(v[0], v[1], 2 * v[2]), "Divide f″ by 2!, do not multiply."), (P(v[1], v[2] // 2 if v[2] // 2 != v[1] else v[2], v[0]), "The coefficients are in the wrong places: the constant term is f at the center."), (P(v[0], v[1], v[2] // 2).replace(U, f"(x + {c})" if c > 0 else f"(x − {-c})") if c else P(v[0], 2 * v[1], v[2]), f"The powers are powers of x − {n_(c) if c >= 0 else '(' + n_(c) + ')'}." if c else "Only the coefficients of degree 2 and higher are divided by a factorial.")],
                   f"The coefficient of the nth power is the nth derivative at {n_(c)} divided by n!: {n_(v[0])}, {n_(v[1])} and {n_(v[2])}/2 = {n_(v[2] // 2)}.")
    if d == "medium":
        kind = rng.choice(["ln", "sqrt", "recip", "exp"])
        if kind == "ln":
            h = rng.choice([F(1, 10), F(1, 5), F(-1, 10), F(1, 2)])
            t = [h, -h * h / 2, h ** 3 / 3]
            n = rng.choice([2, 3])
            ans = sum(t[:n])
            f, c, x, poly_ = "ln x", 1, 1 + h, "(x − 1) − (x − 1)²/2" + (" + (x − 1)³/3" if n == 3 else "")
            wrong = [(sum(abs(v) for v in t[:n]) if h > 0 else -sum(t[:n]), "The signs of the terms alternate." if h > 0 else "Check the sign: x is less than 1, so ln x is negative."), (h - h * h + (h ** 3 if n == 3 else 0), "Divide each derivative by the factorial of its order."), (h, "The later terms are missing."), (1 + ans, "ln 1 = 0, so there is no constant term."), (h - h * h / 2 + (h ** 3 / 6 if n == 3 else h ** 3 / 3), "The third derivative at 1 is 2, and 2/3! = 1/3." if n == 3 else "That uses one term too many.")]
        elif kind == "sqrt":
            c = rng.choice([1, 4, 9])
            s = math.isqrt(c)
            h = rng.choice([1, -1]) if c > 1 else rng.choice([F(1, 5), F(2, 5), F(-1, 5)])
            t = [F(s), F(h, 1) / (2 * s), -F(h) * h / (8 * s ** 3)]
            ans, n, f, x = sum(t), 2, "√x", c + h
            poly_ = f"{s} + (x − {c})/{2 * s} − (x − {c})²/{8 * s ** 3}"
            wrong = [(t[0] + t[1], "The term of degree 2 is missing."), (t[0] + t[1] - t[2], "The second derivative of √x is negative."), (t[0] + t[1] + 2 * t[2], "Divide the second derivative by 2!."), (t[0] - t[1] + t[2], "Check the sign of the term of degree 1."), (t[0] + 2 * t[1] + t[2], "The derivative of √x is 1/(2√x).")]
        elif kind == "recip":
            c = rng.choice([1, 2])
            h = rng.choice([F(1, 5), F(-1, 5), F(1, 2), F(-1, 2)]) if c == 1 else rng.choice([1, -1])
            t = [F(1, c), -F(h) / c ** 2, F(h) ** 2 / c ** 3]
            ans, n, f, x = sum(t), 2, "1/x", c + h
            poly_ = f"{frac(t[0])} − (x − {c}){'' if c == 1 else '/4'} + (x − {c})²{'' if c == 1 else '/8'}"
            wrong = [(t[0] + t[1], "The term of degree 2 is missing."), (t[0] + t[1] - t[2], "The second derivative of 1/x is positive for x > 0."), (t[0] - t[1] + t[2], "The derivative of 1/x is −1/x²."), (t[0] + t[1] + 2 * t[2], "Divide the second derivative by 2!."), (1 / F(x), "That is the exact value. The polynomial only comes close to it.")]
        else:
            k = rng.choice([1, 2, -1])
            h = rng.choice([F(1, 2), F(1, 5), F(1, 10)])
            n = rng.choice([2, 3]) if h == F(1, 2) else 2            # with a small step a third term hardly shows
            u = k * h
            t = [F(1), u, u * u / 2, u ** 3 / 6]
            ans, c, x, f = sum(t[:n + 1]), 0, h, f"e^({coef(k, 'x')})" if k != 1 else "eˣ"
            U = {1: "x", 2: "2x", -1: "(−x)"}[k]
            poly_ = {1: "1 + x + x²/2", 2: "1 + 2x + 2x²", -1: "1 − x + x²/2"}[k] + ({1: " + x³/6", 2: " + (4/3)x³", -1: " − x³/6"}[k] if n == 3 else "")
            wrong = [(1 + u + u * u + (u ** 3 if n == 3 else 0), "Divide each derivative by the factorial of its order."), (1 + u, "The later terms are missing."), (sum(t[1:n + 1]), "The polynomial starts with f(0) = 1."), (sum(t[:n + 1]) + (t[3] if n == 2 else u ** 4 / 24), "That uses one term too many."), (1 + u - u * u / 2 + (t[3] if n == 3 else 0), "The second derivative is positive.")]
        deg = {2: "second", 3: "third"}[n]
        if _tidy_number(ans).startswith("?"):
            raise Degenerate
        wrong = [(v, t) for v, t in wrong if not _tidy_number(v).startswith("?")]
        return val(rng, f"The {deg}-degree Taylor polynomial for f(x) = {f} about x = {c} is used to approximate f({n_(x)}). What is the approximation?", ans, wrong,
                   f"The polynomial is {poly_}. With x {sg(-c) + ' ' if c else ''}= {n_(F(x) - c)} it gives {_tidy_number(ans)}.", fmt=_tidy_number, est=130)
    kind = rng.choice(["behave", "coef", "match"])
    if kind == "behave":
        c = rng.randint(-3, 5)
        k2 = nz(rng, -5, 5)
        c0 = nz(rng, -6, 9)
        up = k2 > 0
        U = br(c)
        return say(rng, f"The second-degree Taylor polynomial for f about x = {n_(c)} is {joined(n_(c0), coef(k2, U + '²'))}. Which statement about f must be true?", f"f has a relative {'minimum' if up else 'maximum'} at x = {n_(c)}.",
                   [(f"f has a relative {'maximum' if up else 'minimum'} at x = {n_(c)}.", f"f″({n_(c)}) = 2·{par(k2)} = {n_(2 * k2)}, which is {'positive' if up else 'negative'}."), (f"The graph of f has a point of inflection at x = {n_(c)}.", f"f″({n_(c)}) is {n_(2 * k2)}, not 0."), (f"f is {'increasing' if up else 'decreasing'} at x = {n_(c)}.", f"There is no term in {U}, so f′({n_(c)}) = 0."), (f"f″({n_(c)}) = {n_(k2)}.", f"The coefficient is f″({n_(c)})/2!, so f″({n_(c)}) = {n_(2 * k2)}.")],
                   f"The missing term in {U} means that f′({n_(c)}) = 0, and f″({n_(c)}) = 2!·{par(k2)} = {n_(2 * k2)} is {'positive' if up else 'negative'}. By the second derivative test f has a relative {'minimum' if up else 'maximum'} there.", est=110)
    if kind == "coef":
        c = rng.choice([1, 2])
        n = rng.choice([3, 4])
        f, co, w = rng.choice([("ln x", F((-1) ** (n + 1), n * c ** n), "(n − 1)!"), ("1/x", F((-1) ** n, c ** (n + 1)), "n!")])
        U = br(c)
        return val(rng, f"What is the coefficient of {U}{sup(n)} in the Taylor series for f(x) = {f} about x = {c}?", co,
                   [(-co, "Each derivative changes the sign. Count them again."), (co * math.factorial(n), f"That is the derivative of order {n}. Divide it by {n}!."), (F((-1) ** (n + 1), math.factorial(n)) if abs(co) != F(1, math.factorial(n)) else 2 * co, "The derivatives bring down factors that cancel most of the factorial."), (co * n if f == "ln x" else co / n, "One factor of the factorial does not cancel." if f == "ln x" else "All factors of the factorial cancel here."), (co / c if c > 1 else co / 2, f"The power of {c} in the denominator is one less." if c > 1 else f"The derivative of order {n} is {'−' if co < 0 else ''}{math.factorial(n - 1) if f == 'ln x' else math.factorial(n)} there. Divide it by {n}!."), (co * c if c > 1 else co * 2, f"The power of {c} in the denominator is one more." if c > 1 else f"The derivative of order {n} is {'−' if co < 0 else ''}{math.factorial(n - 1) if f == 'ln x' else math.factorial(n)} there. Divide it by {n}!."), (abs(co) * 0 + F(1), "The coefficients shrink from term to term.") if co != 1 else (F(1, 2), "All coefficients are 1 or −1 here.")],
                   f"The derivative of order {n} of {f} is {'−' if (co < 0) else ''}{math.factorial(n - 1) if f == 'ln x' else math.factorial(n)}/x{sup(n if f == 'ln x' else n + 1)}. At x = {c}, divided by {n}!, it is {frac(co)}.", fmt=frac, est=130)
    k = rng.randint(2, 4)
    a2 = rng.randint(1, 4)
    # P2 for g(x) = f(kx) or product: f = a + bx + cx² → g(x)= e^x f(x)
    a, b, c = nz(rng, -4, 5), nz(rng, -4, 5), nz(rng, -4, 5)
    P = lambda *v: J(n_(v[0]), term(v[1], "x") if v[1] else "", term(v[2], "x²") if v[2] and F(v[2]).denominator == 1 else (f"{'−' if v[2] < 0 else ''}({abs(v[2])})x²" if v[2] else ""))
    if rng.random() < 0.5:
        right = P(a, b * k, c * k * k)
        return say(rng, f"The second-degree Taylor polynomial for f about x = 0 is {P(a, b, c)}. What is the second-degree Taylor polynomial for g(x) = f({k}x) about x = 0?", right,
                   [(P(a, b * k, c * k), f"Substituting {k}x for x multiplies the squared term by {k}² = {k * k}."), (P(a * k, b * k, c * k), f"That is the polynomial for {k}·f(x)."), (P(a, b, c * k * k), f"The term in x is multiplied by {k} as well."), (P(a, b * k, c * k * k * 2), "The coefficients of f are already divided by the factorials.")],
                   f"Replace x by {k}x: the term in x is multiplied by {k} and the term in x² by {k * k}. The derivatives agree: g′(0) = {k}f′(0) and g″(0) = {k * k}f″(0).", est=110)
    right = P(a, a + b, F(a, 2) + b + c)
    if a % 2:
        raise Degenerate
    if a + b == 0 or F(a, 2) + b + c == 0:
        raise Degenerate
    return say(rng, f"The second-degree Taylor polynomial for f about x = 0 is {P(a, b, c)}. What is the second-degree Taylor polynomial for g(x) = eˣ·f(x) about x = 0?", right,
               [(P(a, a + b, a + b + c), "The series for eˣ is 1 + x + x²/2 + …: the last coefficient is 1/2."), (P(a, b, F(c, 2)), "Multiply the polynomials, and collect the terms of each degree."), (P(a + 1, b + 1, c + F(1, 2)), "That is the polynomial for the sum of eˣ and f."), (P(a, a + b, F(a, 2) + c), "The product of the two terms in x also gives a term in x².")],
               f"Multiply {P(a, b, c)} by 1 + x + x²/2 and keep the terms up to x²: {n_(a)}, then ({n_(a)} {sg(b)})x, then ({n_(F(a, 2))} {sg(b)} {sg(c)})x².", est=130)


@topic("power_series_operations")
def power_series_calculus(rng, d):
    """10.15: new power series by substituting, differentiating and integrating."""
    if d == "easy":
        kind = rng.choice(["sub", "diff", "mult"])
        if kind == "sub":
            f, right, wrong, why = rng.choice([
                ("1/(1 + x²)", "1 − x² + x⁴ − x⁶ + …", [("1 + x² + x⁴ + x⁶ + …", "That is the series for 1/(1 − x²). Replace x by −x²."), ("1 − x + x² − x³ + …", "That is the series for 1/(1 + x)."), ("1 − x²/2 + x⁴/3 − x⁶/4 + …", "The geometric series has no such denominators.")], "Replace x by −x² in 1/(1 − x) = 1 + x + x² + x³ + …"),
                ("e^(−x²)", "1 − x² + x⁴/2! − x⁶/3! + …", [("1 − x² + x⁴ − x⁶ + …", "That is the series for 1/(1 + x²). The factorials are missing."), ("1 − x²/2! + x⁴/4! − x⁶/6! + …", "That is the series for cos x."), ("1 + x² + x⁴/2! + x⁶/3! + …", "Replace x by −x², not by x²: the odd powers of it are negative.")], "Replace x by −x² in eˣ = 1 + x + x²/2! + x³/3! + …"),
                ("cos(x³)", "1 − x⁶/2! + x¹²/4! − …", [("1 − x⁵/2! + x⁷/4! − …", "(x³)² is x⁶: multiply the exponents."), ("x³ − x⁹/3! + x¹⁵/5! − …", "That is the series for sin(x³)."), ("1 − x³/2! + x⁶/4! − …", "The cosine series has even powers: (x³)², then (x³)⁴.")], "Replace x by x³ in cos x = 1 − x²/2! + x⁴/4! − …")])
            return say(rng, f"What are the first terms of the Maclaurin series for {f}?", right, wrong, why)
        if kind == "diff":
            k = rng.randint(2, 5)
            cs = [nz(rng, -6, 6) for _ in range(4)]
            T = lambda ts: joined(*[(n_(c) if n == 0 else coef(c, "x" if n == 1 else f"x{sup(n)}")) for c, n in ts if c]) + " + …"
            f = T([(cs[0], 0), (cs[1], 1), (cs[2], 2), (cs[3], 3)])
            right = T([(cs[1], 0), (2 * cs[2], 1), (3 * cs[3], 2)])
            return say(rng, f"The Maclaurin series for f is {f} What are the first terms of the Maclaurin series for f′?".replace("… What", "…. What"), right,
                       [(T([(cs[1], 0), (cs[2], 1), (cs[3], 2)]), "Differentiating a power of x brings its exponent down as a factor."), (T([(cs[0], 1), (F(cs[1], 1), 2), (cs[2], 3)]), "That raises each power of x by 1. Differentiating lowers it."), (T([(cs[0], 0), (cs[1], 0), (2 * cs[2], 1), (3 * cs[3], 2)]) if cs[0] + cs[1] else T([(cs[0], 0), (2 * cs[2], 1), (3 * cs[3], 2)]), "The derivative of the constant term is 0."), (T([(cs[1], 1), (2 * cs[2], 2), (3 * cs[3], 3)]), "Each exponent goes down by 1.")],
                       "Inside its interval of convergence a power series is differentiated term by term: the derivative of cxⁿ is ncxⁿ⁻¹, and the constant term vanishes.")
        k = rng.choice([1, 2, 3])
        X = {1: "x", 2: "x²", 3: "x³"}[k]
        e = lambda n: "x" if n == 1 else f"x{sup(n)}"
        return say(rng, f"What are the first terms of the Maclaurin series for {X}·sin x?", f"{e(k + 1)} − {e(k + 3)}/3! + {e(k + 5)}/5! − …",
                   [(f"{e(k)} − {e(3 * k)}/3! + {e(5 * k)}/5! − …" if k > 1 else "x − x³/3! + x⁵/5! − …", f"That is the series for sin({X})." if k > 1 else "That is the series for sin x."), (f"{e(k + 1)} − {e(k + 3)}/{k + 3}! + {e(k + 5)}/{k + 5}! − …", "Multiplying changes the powers, not the factorials."), (f"{e(k)} − {e(k + 2)}/2! + {e(k + 4)}/4! − …", f"That is the series for {X}·cos x.")],
                   f"Multiply each term of sin x = x − x³/3! + x⁵/5! − … by {X}: every exponent goes up by {k}, and the coefficients stay as they are.")
    if d == "medium":
        kind = rng.choice(["intcoef", "arctan", "ln", "sq"])
        if kind == "sq":
            return say(rng, "Differentiating 1/(1 − x) = 1 + x + x² + x³ + … term by term gives the series for which function?", "1/(1 − x)²",
                       [("−1/(1 − x)²", "The chain rule gives a second minus sign."), ("−ln(1 − x)", "That comes from integrating the series."), ("1/(1 − x²)", "That series has even powers only."), ("x/(1 − x)²", "The derivative starts with the constant 1, so there is no factor x.")],
                       "The derivative of (1 − x)⁻¹ is (−1)(1 − x)⁻²·(−1) = 1/(1 − x)². Its series is 1 + 2x + 3x² + 4x³ + …")
        if kind == "ln":
            s = rng.choice([1, -1])
            f = "ln(1 + x)" if s > 0 else "ln(1 − x)"
            right = "x − x²/2 + x³/3 − x⁴/4 + …" if s > 0 else "−x − x²/2 − x³/3 − x⁴/4 − …"
            return say(rng, f"The series for {f} is found by integrating the series for {'1/(1 + x)' if s > 0 else '−1/(1 − x)'} term by term. What is it?", right,
                       [("1 − x + x² − x³ + …" if s > 0 else "−1 − x − x² − x³ − …", "That is the series before integrating."), ("x − x²/2! + x³/3! − x⁴/4! + …" if s > 0 else "−x − x²/2! − x³/3! − x⁴/4! − …", "Integrating xⁿ gives xⁿ⁺¹/(n + 1), with no factorial."), ("−1 + 2x − 3x² + 4x³ − …" if s > 0 else "−1 − 2x − 3x² − 4x³ − …", "That comes from differentiating the series."), (("x + x²/2 + x³/3 + x⁴/4 + …" if s > 0 else "x − x²/2 + x³/3 − x⁴/4 + …"), "Check the signs of the series that is integrated.")],
                       f"{'1/(1 + x) = 1 − x + x² − x³ + …' if s > 0 else '−1/(1 − x) = −1 − x − x² − x³ − …'} Integrating each term from 0 to x gives this series. The constant is 0, because ln 1 = 0.")
        if kind == "arctan":
            n = rng.choice([3, 5, 7])
            sg_ = {3: -1, 5: 1, 7: -1}[n]
            return val(rng, f"The series for arctan x is found by integrating 1/(1 + x²) = 1 − x² + x⁴ − x⁶ + … term by term. What is the coefficient of x{sup(n)}?", F(sg_, n),
                       [(F(-sg_, n), f"The term in x{sup(n - 1)} has the {'minus' if sg_ < 0 else 'plus'} sign."), (F(sg_, math.factorial(n)), "Integrating a power divides by the new exponent, not by its factorial."), (sg_, f"Integrate x{sup(n - 1)}: divide by {n}."), (F(sg_, n - 1), f"Divide by the new exponent, {n}."), (sg_ * (n - 1), "That comes from differentiating."), (F(sg_, n + 1), f"The term in x{sup(n)} comes from x{sup(n - 1)}.")],
                       f"The term {'−' if sg_ < 0 else ''}x{sup(n - 1)} integrates to {'−' if sg_ < 0 else ''}x{sup(n)}/{n}.", fmt=frac)
        k, n = rng.randint(2, 5), rng.randint(2, 4)
        c = rng.randint(1, 5)
        # f' = Σ, coefficient of x^n in f given f'(x) = 1/(1 − kx): k^{n-1}/n
        return val(rng, f"The function f satisfies f(0) = {c} and f′(x) = 1/(1 − {k}x) for |x| < 1/{k}. What is the coefficient of x{sup(n)} in the Maclaurin series for f?", F(k ** (n - 1), n),
                   [(k ** n, f"That is the coefficient of x{sup(n)} in the series for f′."), (k ** (n - 1), f"Integrating x{sup(n - 1)} divides by {n}." if n > 2 else "Integrating x divides by 2."), (F(k ** n, n + 1), f"That is the coefficient of x{sup(n + 1)}."), (F(k ** (n - 1), math.factorial(n)), "Integrating divides by the new exponent, not by its factorial.") if n > 2 else (F(k ** n, 2), "The power of k belongs to the series for f′, one degree lower."), (F(k ** n, n), f"The term comes from ({k}x){sup(n - 1) if n > 2 else ''}, with {'one' if n == 2 else n - 1} factor{'s' if n > 2 else ''} of {k}."), (c, "That is the constant term.")],
                   f"f′(x) = 1 + {k}x + ({k}x)² + …, so the term in x{sup(n - 1) if n > 2 else ''} is {k ** (n - 1)}x{sup(n - 1) if n > 2 else ''}. Integrating it gives {lead(F(k ** (n - 1), n), 'x' + sup(n))}.", fmt=frac, est=110)
    kind = rng.choice(["sum", "sum2", "integral", "radius"])
    if kind in ("sum", "sum2"):
        r = rng.choice([F(1, 2), F(1, 3), F(1, 4), F(2, 3)])
        if kind == "sum":
            ans = r / (1 - r) ** 2
            return val(rng, f"For |x| < 1, 1/(1 − x)² = 1 + 2x + 3x² + 4x³ + …. What is the sum of the series ∑ n·({r})ⁿ, summed from n = 1 to ∞?", ans,
                       [(1 / (1 - r) ** 2, f"That is ∑ n·({r})ⁿ⁻¹. Each power here is one higher, so multiply by {r}."), (r / (1 - r), f"That is ∑ ({r})ⁿ, without the factor n."), (1 / (1 - r), f"That is the geometric series ∑ ({r})ⁿ from n = 0."), (r * r / (1 - r) ** 2, f"Multiply by one factor of {r}, not two."), (r, "That is only the first term."), (r / (1 - r * r), "Square the whole of 1 − x.")],
                       f"With x = {r}, 1 + 2x + 3x² + … = 1/(1 − {r})² = {frac(1 / (1 - r) ** 2)}. The series asked for is x + 2x² + 3x³ + …, which is x times that: {frac(ans)}.", fmt=frac, est=140)
        q = r.denominator
        if r.numerator != 1:
            raise Degenerate
        # Σ x^n/n = −ln(1−x)
        ans = (-math.log(1 - r), ln(F(1) / (1 - r)))
        return val(rng, f"For −1 ≤ x < 1, −ln(1 − x) = x + x²/2 + x³/3 + …. What is the sum of the series ∑ 1/(n·{q}ⁿ), summed from n = 1 to ∞?", ans,
                   [((math.log(1 - r), "ln(" + frac(1 - r) + ")"), "The sum has positive terms, and the logarithm of a number less than 1 is negative."), ((math.log(q), ln(q)), f"With x = 1/{q}, 1 − x is {frac(1 - r)}, not 1/{q}."), ((float(r / (1 - r)), frac(r / (1 - r))), f"That is ∑ (1/{q})ⁿ, without the n in the denominator."), ((float(r), frac(r)), "That is only the first term."), ((math.log(1 + r), ln(1 + r)), "That sum has alternating signs."), ((math.e ** float(r) - 1, f"e^(1/{q}) − 1"), "That is the sum with n! in place of n.")],
                   f"The series is x + x²/2 + x³/3 + … at x = 1/{q}. Its sum is −ln(1 − 1/{q}) = −ln({frac(1 - r)}) = {ans[1]}.", est=130)
    if kind == "integral":
        f, terms, note = rng.choice([("e^(−x²)", [F(1), F(-1, 3), F(1, 10), F(-1, 42)], "e^(−x²) = 1 − x² + x⁴/2 − x⁶/6 + …"), ("cos(x²)", [F(1), F(-1, 10), F(1, 216)], "cos(x²) = 1 − x⁴/2 + x⁸/24 − …"), ("sin(x²)", [F(1, 3), F(-1, 42), F(1, 1320)], "sin(x²) = x² − x⁶/6 + x¹⁰/120 − …")])
        n = rng.choice([2, 3]) if len(terms) == 4 else 2
        ans = sum(terms[:n])
        raw = {"e^(−x²)": [F(1), F(-1), F(1, 2)], "cos(x²)": [F(1), F(-1, 2), F(1, 24)], "sin(x²)": [F(1), F(-1, 6), F(1, 120)]}[f]
        return val(rng, f"The first {['', '', 'two', 'three'][n]} nonzero terms of the Maclaurin series for {f} are used to approximate {the(f, 0, 1)}. What is the approximation?", ans,
                   [(sum(raw[:n]), "That is the value of the polynomial at x = 1. It has to be integrated."), (sum(abs(t) for t in terms[:n]), "The signs of the terms alternate."), (terms[0], "Only the first term has been used."), (sum(terms[:n + 1]), "That uses one term more than asked."), (terms[0] + terms[1] / 2, "Check the second term: divide by the new exponent.")],
                   f"{note} Integrating the first {['', '', 'two', 'three'][n]} terms from 0 to 1 gives " + " ".join((("+ " if t > 0 else "− ") if i else "") + frac(abs(t)) for i, t in enumerate(terms[:n])) + f" = {frac(ans)}.", fmt=frac, est=130)
    R = rng.randint(2, 6)
    op = rng.choice(["differentiated", "integrated"])
    return say(rng, f"The power series ∑ cₙxⁿ has radius of convergence {R}. It is {op} term by term. What is the radius of convergence of the new series?", f"{R}, the same as before",
               [("Greater than " + str(R), "Differentiating or integrating term by term does not change the radius."), ("Less than " + str(R), "Differentiating or integrating term by term does not change the radius."), ("It cannot be known without the coefficients cₙ", "The factors n and 1/n do not change the limit in the ratio test.")],
               f"Term by term, {'differentiating multiplies the coefficients by n' if op == 'differentiated' else 'integrating divides the coefficients by n + 1'}, and the ratio of such factors approaches 1. The radius stays {R}, although the series may behave differently at the ends of the interval.", est=80)


# =========================================================================== the courses

_SHARED = [
    ("limits_estimating", instant_rate), ("limits_estimating", limit_meaning), ("limits_algebraic", limit_procedure), ("limits_estimating", limit_sources), ("continuity", continuous_on),
    ("derivative_rules", other_trig_derivative), ("chain_rule", derivative_procedure),
    ("mvt_extrema", extreme_value), ("curve_analysis", implicit_behavior), ("curve_analysis", f_and_derivatives), ("curve_analysis", optimum_meaning),
    ("riemann_accumulation", rate_area), ("riemann_accumulation", sigma_sums), ("fundamental_theorem", trig_integrals), ("substitution", divide_or_square), ("substitution", integral_procedure),
    ("separable_equations", separable_general),
    ("integral_area_volume", area_in_y), ("integral_area_volume", area_crossings), ("integral_area_volume", section_shapes), ("integral_area_volume", disc_axis), ("integral_area_volume", disc_line), ("integral_area_volume", washer_axis), ("integral_area_volume", washer_line),
]
_BC_ONLY = [
    ("integration_techniques", integral_procedure_bc),
    ("parametric_vector", parametric_second_more), ("parametric_vector", vector_more), ("polar_calculus", polar_derivative),
    ("series_convergence", partial_sums), ("series_convergence", integral_test), ("series_convergence", comparison_tests), ("series_convergence", alternating_test), ("series_convergence", ratio_test),
    ("power_series", taylor_build), ("power_series", power_series_calculus),
]
# Units 5, 6 and 8 weigh most in AB, Units 6, 9 and 10 in BC.
_THREE_AB = {extreme_value, implicit_behavior, sigma_sums, divide_or_square, integral_procedure, washer_line}
COURSE = {
    "apcalcab": [(s, f, 3 if f in _THREE_AB else 2) for s, f in _SHARED],
    "apcalcbc": [(s, f, 2) for s, f in _SHARED] + [(s, f, 3) for s, f in _BC_ONLY],
}

# A lesson screen for each topic that the skill's lesson did not teach. The BC skills come last.
SCREENS = {
    "limits_estimating": [
        ("What a limit says", "“The limit of f(x) as x approaches 3 is 7” means: f(x) is as close to 7 as you like for every x close enough to 3, other than 3 itself. It says nothing about f(3). The velocity at one instant is such a limit. It is the number that average velocities approach as the interval shrinks.",
         ["x → 3⁺: x comes from the right, from larger numbers. x → 3⁻: from the left.", "A table, a formula, a graph or a sentence can give the limit of a function. Find each limit first, then combine them.", "The average rate from t = 2 to t = 2 + h is 12 + 5h? Then the rate at t = 2 is 12."])],
    "limits_algebraic": [
        ("Which method first?", "Substitute and look at the form. A number over a number that is not 0 is the answer. For 0/0, choose by what you see.",
         ["A polynomial over x − a: factor and cancel.", "A square root: multiply by the conjugate.", "Fractions inside a fraction: combine them into one.", "A number other than 0 over 0: compare the signs on the two sides. There is no finite limit.", "x → ∞: divide by the highest power of x."])],
    "continuity": [
        ("Continuous on an interval", "A function is continuous on an interval if it is continuous at every point of it. Polynomials, roots, exponentials, logarithms, trigonometric functions and their quotients are continuous wherever they are defined. So look for the places where the formula breaks down.",
         ["A denominator must not be 0.", "ln u needs u > 0, and √u needs u ≥ 0.", "tan x and sec x break down where cos x = 0."])],
    "derivative_rules": [
        ("Tangent, cotangent, secant, cosecant", "Write each one with sines and cosines, and the quotient rule gives its derivative. For tan x = sin x/cos x the result is (cos²x + sin²x)/cos²x = 1/cos²x.",
         ["(tan x)′ = sec²x and (cot x)′ = −csc²x.", "(sec x)′ = sec x tan x and (csc x)′ = −csc x cot x.", "The three that start with “co” have a minus sign: cos, cot, csc.", "At π/4, sec²x = 2. At π/3 it is 4."])],
    "chain_rule": [
        ("Choosing the rules", "Ask what you would do last if you had to work out f(x) for a number. That operation names the first rule: a multiplication means the product rule, a division the quotient rule, a power or a function of something the chain rule.",
         ["x²·sin(3x): product rule first, then the chain rule for sin(3x).", "(x³ + 4x)/x²: divide first. x + 4/x needs no quotient rule.", "A product of two functions has a derivative with two terms."])],
    "mvt_extrema": [
        ("The Extreme Value Theorem", "A function that is continuous on a closed interval [a, b] has an absolute maximum and an absolute minimum there. Both conditions matter: 1/x is not continuous on [−1, 1], and the interval (0, 1) is not closed.",
         ["The theorem says that the extreme values exist, not where they are.", "They can only be at a critical point or at an end.", "A critical point is where f′ is 0 or does not exist. It need not be an extremum: x³ at 0."])],
    "curve_analysis": [
        ("Three graphs: f, f′ and f″", "To tell a function from its derivative, look at the turning points. Wherever one graph has a level tangent, the graph of its derivative meets the x-axis.",
         ["f rises where f′ is above the axis.", "f is steepest where f′ turns, and there f″ is 0.", "A graph that turns at a point where the other is not 0 is not its antiderivative."]),
        ("Curves given by an equation", "For a curve such as x² − xy + y² = 12, find dy/dx by implicit differentiation. A critical point is a point on the curve where dy/dx is 0 or does not exist. Then d²y/dx² tells whether the curve bends up or down.",
         ["Numerator 0, denominator not: level tangent. Denominator 0, numerator not: vertical tangent.", "At a level tangent dy/dx = 0, so most terms of d²y/dx² vanish.", "d²y/dx² < 0 there: a relative maximum."])],
    "riemann_accumulation": [
        ("Riemann sums in short form", "Divide the interval from a to b into n equal parts. Each has width (b − a)/n, and the right end of the kth part is a + k(b − a)/n. Add width times height for k = 1 to n. As n grows, the sum approaches the integral.",
         ["From 2 to 5: width 3/n, right ends 2 + 3k/n.", "Back again: the factor 3/n is dx, and 2 + 3k/n is x. At k = n, x is 5.", "The area under a graph of a rate has the units of the amount: gallons per hour times hours."])],
    "fundamental_theorem": [
        ("Read the derivatives backward", "Every derivative you know gives an antiderivative. The four below come from tan x, cot x, sec x and csc x.",
         ["∫ sec²x dx = tan x + C and ∫ csc²x dx = −cot x + C.", "∫ sec x tan x dx = sec x + C and ∫ csc x cot x dx = −csc x + C.", "tan²x has no rule of its own: write sec²x − 1.", "(3 + sin x)/cos²x = 3 sec²x + sec x tan x. Split first, then integrate."])],
    "substitution": [
        ("Divide, or complete the square", "Two forms need rewriting before any rule fits. If the numerator has at least the degree of the denominator, divide. If the denominator is a quadratic that does not factor, complete the square.",
         ["(x² + 3)/(x + 1) = x − 1 + 4/(x + 1).", "x² + 6x + 13 = (x + 3)² + 4, so 1/(x² + 6x + 13) leads to (1/2) arctan((x + 3)/2).", "x/(x² + 4) is a substitution, 1/(x² + 4) an arctangent. Look at the numerator."])],
    "separable_equations": [
        ("The general solution", "Without an initial condition the answer is a family of functions, with one constant C. Write + C at the moment you integrate, then solve for y. What you do to y you also do to C.",
         ["dy/dx = 2xy: ln|y| = x² + C₁, so y = Ce^(x²). C is a factor.", "dy/dx = 2xy²: −1/y = x² + C, so y = −1/(x² + C). C stays inside.", "Only a product of a function of x and a function of y can be separated."])],
    "integral_area_volume": [
        ("Slices along y", "If the right and left edges of a region are easier to describe than the top and bottom, slice horizontally. The width of a slice is the right x minus the left x, both written with y, and the limits are values of y.",
         ["Between x = y² and x = y + 2: ∫ (y + 2 − y²) dy from −1 to 2.", "If two graphs change places, split the integral there and add the areas."]),
        ("Discs and washers", "Slice at right angles to the axis of revolution. A radius is the distance from the axis to an edge of the region. If the region touches the axis along a side, the slices are discs. If there is a gap, they are washers, π(R² − r²).",
         ["About the y-axis or x = c: horizontal slices, dy, and x written with y.", "About y = c: subtract c from the height, or the height from c, whichever is positive.", "Other solids: the area of a slice. Square s², semicircle πs²/8, equilateral triangle √3s²/4."])],
    "integration_techniques": [
        ("Which method?", "Look for a substitution first: is the derivative of the inside there as a factor? If not, a product of two different kinds asks for parts, and a fraction with a denominator that factors asks for partial fractions.",
         ["x·e^(x²): substitution. x·eˣ: parts.", "Degree on top at least as high as below: divide first.", "ln x and arctan x alone: parts with dv = dx."])],
    "parametric_vector": [
        ("The second derivative", "dy/dx is a function of t. To find d²y/dx², differentiate it with respect to t and divide by dx/dt once more.",
         ["d²y/dx² is not y″(t)/x″(t).", "x = t², y = t³: dy/dx = 3t/2, its derivative is 3/2, and dividing by 2t gives 3/(4t).", "Vectors are differentiated and integrated one component at a time. Add the starting vector."])],
    "polar_calculus": [
        ("Slopes on a polar curve", "Use x = r cos θ and y = r sin θ, with r a function of θ. The product rule gives dx/dθ and dy/dθ, and dy/dx is their quotient.",
         ["dx/dθ = (dr/dθ) cos θ − r sin θ and dy/dθ = (dr/dθ) sin θ + r cos θ.", "Horizontal tangent: dy/dθ = 0 and dx/dθ is not.", "dr/dθ is not the slope. With r > 0 and dr/dθ > 0 the point moves away from the pole."])],
    "series_convergence": [
        ("Integral and comparison tests", "If f is positive, continuous and decreasing, ∑ f(n) and the integral of f(x) from 1 to ∞ both converge or both diverge. A comparison uses a series you know, most often a p-series.",
         ["The value of the integral is not the sum of the series.", "Smaller than a convergent series: converges. Larger than a divergent one: diverges.", "Limit comparison: if the ratio of the terms approaches a positive number, both do the same."]),
        ("Alternating series and ratio tests", "An alternating series converges if the absolute values of its terms decrease and approach 0. The ratio test looks at the limit of |aₙ₊₁/aₙ|.",
         ["Limit less than 1: converges absolutely. Greater than 1, or ∞: diverges.", "Limit 1: no conclusion. This happens for every p-series.", "Use the ratio test for n! and for powers such as 3ⁿ."])],
    "power_series": [
        ("Taylor polynomials", "The Taylor polynomial of degree 2 for f about x = a is f(a) + f′(a)(x − a) + (f″(a)/2!)(x − a)². Near a it is close to f, so it gives approximate values.",
         ["Divide the nth derivative by n!.", "√x about 4: 2 + (x − 4)/4 − (x − 4)²/64. At x = 5 it gives 2.234, and √5 is 2.236.", "No term in x − a means f′(a) = 0."]),
        ("New series from old ones", "Inside the interval of convergence you may substitute, multiply by a power of x, differentiate and integrate term by term. The radius of convergence stays the same when you differentiate or integrate.",
         ["1/(1 + x²): put −x² for x in 1/(1 − x).", "Integrate that series to get arctan x, and the one for 1/(1 + x) to get ln(1 + x).", "Differentiate 1/(1 − x) to get 1/(1 − x)² = 1 + 2x + 3x² + …"])],
}
