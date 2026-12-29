"""Typed-answer (student-produced response) math questions for the SAT, PSAT/NMSQT and PSAT 8/9.

On those tests about a quarter of the Math questions have no options: the student types a
number (docs/fact-checks/v320-typed.md). Two kinds of family live here, every one of them
marked ``sat_only`` so that the ACT, which has no such questions, never draws one:

* ``typed_from(fn)`` turns a computed multiple-choice family into its typed counterpart. The
  numbers, the key and the explanation are the family's own. The stem is reworded for
  typing, and each wrong answer the family wrote becomes a common mistake
  (``answer.mistakes``), so a student who types it is told what went wrong.
* the ``ty_...`` functions are new, for skills whose multiple-choice families ask for an
  expression, a statement or a rounded percent, or are worded badly for typing.

Every key fits the answer field (``util.fits_field``): five characters, or six with a minus sign. A key
that does not come out that way is drawn again. ``Builder`` puts a typed question in fixed
places of every lesson and bank (``ExamPlan.typed_slots``), so the share does not depend on
how many families a skill has.
"""
from __future__ import annotations

import re
from fractions import Fraction as F
from math import gcd

from . import figures, gaps_gen as g, math_act as a, math_extra as x, math_gen as m, util
from .util import fits_field as fits
from .math_gen import NAMES, _lin as lin, _m as sh, _pm as pm, _table


# --------------------------------------------------------------------------- #
# numbers that can be typed
# --------------------------------------------------------------------------- #
def decimal(v):
    """A fraction that ends, as a decimal ("0.875"); None for one that does not end."""
    v = F(v)
    d = v.denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    if d != 1:
        return None
    s = f"{float(v):.10f}".rstrip("0").rstrip(".")
    return s


def forms(v):
    """The exact ways to write ``v``, the plainest first: a whole number, or a fraction in
    lowest terms and its decimal."""
    v = F(v)
    if v.denominator == 1:
        return [str(v.numerator)]
    out = [f"{v.numerator}/{v.denominator}"]
    if decimal(v):
        out.append(decimal(v))
    return out


def typable(v):
    """Whether some exact form of ``v`` can be typed, so the key does not rest on rounding."""
    return any(fits(t) for t in forms(v))


class NotTypable(Exception):
    """These numbers do not serve a typed question; draw again."""


def need(ok):
    if not ok:
        raise NotTypable


def redraw(fn):
    """``fn`` drawn again until its numbers serve."""
    def family(rng, d):
        for _ in range(400):
            try:
                return fn(rng, d)
            except NotTypable:
                continue
        raise RuntimeError(f"{fn.__name__}/{d}: no numbers serve")
    family.__name__, family.__doc__ = fn.__name__, fn.__doc__
    family.sat_only = True
    return family


# Stems that only make sense above a list of options, or that leave the student unsure
# what to type. No typed question may contain one (tools/tests/test_typed.py).
UNTYPED = re.compile(r"which (choice|of the following|statement|equation|expression)|the following|(?-i:\b(EXCEPT|NOT)\b)|"
                     r"approximately|about how|closest|\bround|in terms of|exact value", re.I)

_REWORD = (
    (re.compile(r"Which of the following is the solution to"), "What is the solution to"),
    (re.compile(r"^Which of the following is (?:equal|equivalent) to (.+)\?$"), r"What is the value of \1?"),
    (re.compile(r"Which of the following is the (greatest|least)"), r"What is the \1"),
    (re.compile(r"([Ww])hat is the measure of(?!.*degrees)"), r"\1hat is the measure, in degrees, of"),
    (re.compile(r"\(1x "), "(x "),
    (re.compile(r"= 1\((?=x)"), "= ("),
    (re.compile(r"What is the exact value"), "What is the value"),
)
# Slips of the older templates that a typed question would show as well.
_TIDY = (
    (re.compile(r"(?<![\w)])-(?=\d)"), "−"),                    # a hyphen used as a minus sign
    (re.compile(r"− −(?=\d)"), "+ "),
    (re.compile(r"(?<![\d.,])1(?=x\b)"), ""),
    (re.compile(r"(?<![\d/])(\d+/\d+) = \1(?![\d/])"), r"\1"),
)
_PI = re.compile(r"What is ([^?]*?),? in terms of π\?$")

_GENERIC = re.compile(r"arithmetic slip|compare your steps|can be negative|work through each step again|work the last step again|option|choice|recheck", re.I)


def number_in(text):
    """The number an option states ("−7", "3/4", "$1,200", "35%", "288π"), and its unit mark."""
    t = str(text).replace("−", "-").replace(",", "").strip()
    hit = re.fullmatch(r"(-?)(\$?)(\d*\.?\d+|\d+/\d+)?(%|π)?", t)
    if not hit or not (hit.group(3) or hit.group(4) == "π"):
        return None
    return F(hit.group(1) + (hit.group(3) or "1")), hit.group(2) + (hit.group(4) or "")


def tidy(text):
    for pat, repl in _TIDY:
        text = pat.sub(repl, text)
    return text


def reword(prompt, unit):
    for pat, repl in _REWORD:
        prompt = pat.sub(repl, prompt)
    prompt = tidy(prompt)
    if unit == "π":
        def as_k(hit):
            q = hit.group(1)
            return f"{q[0].upper()}{q[1:]}{',' if ', in' in q else ''} can be written as kπ, where k is a constant. What is the value of k?"
        prompt = _PI.sub(as_k, prompt)
    return prompt


def answer(prompt, value, why, wrong=(), *, sub, tags=(), est=85, stim=None, also=(), verify=None, written=None):
    """A typed question. ``value`` is exact. ``wrong`` holds ``(value, note)`` for common
    mistakes. ``also`` holds other right values, for "What is one possible value of x?".
    ``written`` is the key as the question writes it ("49.20"), when that is not the
    plainest form."""
    right = [F(value), *(F(v) for v in also)]
    need(all(typable(v) for v in right))
    accepted = [t for v in right for t in forms(v) if fits(t)]
    if written:
        accepted = [written, *(t for t in accepted if t != written)]
    labels = [r[0] for r in ((stim or {}).get("table") or {}).get("rows") or []] + (((stim or {}).get("figure") or {}).get("bars") or {}).get("categories", [])
    years = {str(v) for v in labels if re.fullmatch(r"(19|20)\d\d", str(v))}                    # 2023, not 2,023
    prompt, why = util.grouped(prompt, years), util.grouped(why, years)
    if F(value).denominator > 1 and not any(re.search(rf"(?<![\d./]){re.escape(t)}(?![\d/]|\.\d)", why.replace("−", "-")) for t in accepted):
        why = f"{why} In the answer field, type {accepted[0]}."                                # the explanation ends in another form
    notes = {}
    for v, note in wrong:
        v = F(v)
        if v not in right and v not in notes and note and not _GENERIC.search(note):
            notes[v] = util.a_an(util.grouped(tidy(note), years))
    body = util.spr(util.a_an(prompt), int(value) if F(value).denominator == 1 else float(value), subskill=sub,
                    explanation=util.a_an(why), accepted=accepted, est=est, stimulus=stim,
                    tags=[*(t for t in tags if t != "grid-in"), "grid-in", *(["several-answers"] if also else [])],
                    verify=verify or "answer=" + " or ".join(forms(v)[0] for v in right),
                    mistakes=[(int(v) if v.denominator == 1 else float(v), note) for v, note in list(notes.items())[:4]])
    return body


def money(v):
    """An amount of dollars as it is typed: "24.75", "29.40", "175.5" ("175.50" does not fit)."""
    v = F(v)
    if v.denominator == 1:
        return None
    s = f"{float(v):.2f}"
    s = s if fits(s) else s.rstrip("0")
    need(fits(s) and F(s) == v)
    return s


def typed_from(fn, say=None, keep=None, tell=None):
    """The typed counterpart of the multiple-choice family ``fn``.

    ``say(prompt)`` rewords what the shared rules do not cover, and ``tell(explanation)`` does
    the same for the explanation; ``keep(prompt, key)`` rejects draws that would not do (the
    family is drawn again)."""
    def family(rng, d):
        shown = util.OPTION_COUNT
        util.set_option_count(6)                    # as many of the family's own slips as it has
        try:
            body = fn(rng, d)
        finally:
            util.set_option_count(shown)
        right = next(c for c in body["choices"] if c["id"] == body["correct_choice"])
        key = number_in(right["text"])
        need(key is not None)
        value, unit = key
        prompt = reword(say(body["prompt"]) if say else body["prompt"], unit)
        need(keep is None or keep(prompt, value))
        why = tidy(tell(body["explanation"]) if tell else body["explanation"])
        if unit == "π":
            why = f"{why.rstrip()} So k = {m._m(value)}."
        if unit == "%":
            why = f"{why.rstrip()} Type {m._m(value)}."
        wrong = [(got[0], c["rationale"]) for c in body["choices"]
                 if c is not right and (got := number_in(c["text"])) and got[1] == unit]
        dollars = "$" in right["text"] or ("dollars" in prompt and "$" in prompt)
        plain = right["text"].strip().rstrip("%").replace(",", "")
        return answer(prompt, value, why, wrong, sub=body["subskill"], tags=body["tags"], est=body["estimated_time_seconds"],
                      stim=body.get("stimulus"), verify=body.get("answer_verification"),
                      written=money(value) if dollars else plain if re.fullmatch(r"\d*\.\d+", plain) and fits(plain) else None)
    family.__name__ = "ty_" + fn.__name__
    family.__doc__ = f"Typed: {fn.__doc__}"
    out = redraw(family)
    out.base = fn                                   # the family it is drawn from
    if getattr(fn, "small_space", False):
        out.small_space = True
    return out


def swap(*pairs):
    """A ``say`` that replaces text by regular expression."""
    pairs = [(re.compile(p), r) for p, r in pairs]

    def say(prompt):
        for pat, repl in pairs:
            prompt = pat.sub(repl, prompt)
        return prompt
    return say


def br(v):
    """A number after an operation sign: 5, (−5)."""
    return f"({sh(v)})" if v < 0 else sh(v)


def nz(rng, lo, hi):
    return rng.choice([v for v in range(lo, hi + 1) if v])


def quad(p, q, r, var="x"):
    """px² + qx + r without zero terms."""
    out = f"{'' if p == 1 else '−' if p == -1 else sh(p)}{var}²"
    if q:
        out += f" {'+' if q > 0 else '−'} {'' if abs(q) == 1 else abs(q)}{var}"
    return out + (f" {pm(r)}" if r else "")


# --------------------------------------------------------------------------- #
# new families: algebra and advanced math
# --------------------------------------------------------------------------- #
@redraw
def ty_one_integer(rng, d):
    """Any integer in a short range answers it: more than one right answer."""
    p, lo, n = rng.randint(2, 9), rng.randint(-9, 12), 2 if d == "easy" else 3
    q = nz(rng, -20, 20)
    left, right = p * (lo - 1) + q, p * (lo + n) + q     # lo, ..., lo + n − 1 lie strictly between
    if d == "easy":
        cut1, cut2 = lo - 1, lo + n
        prompt = f"What is one integer value of x that satisfies both x > {sh(cut1)} and x < {sh(cut2)}?"
        why = f"The integers between {sh(cut1)} and {sh(cut2)} are {m._m(lo)} and {m._m(lo + 1)}. Either one is a correct answer; type only one."
        wrong = [(cut1, f"The inequality x > {sh(cut1)} leaves out {sh(cut1)} itself."), (cut2, f"The inequality x < {sh(cut2)} leaves out {sh(cut2)} itself.")]
    else:
        prompt = f"What is one integer value of x that satisfies {sh(left)} < {lin(p, q)} < {sh(right)}?"
        all_of = ", ".join(sh(lo + i) for i in range(n - 1)) + f", and {sh(lo + n - 1)}"
        why = (f"{'Subtract' if q > 0 else 'Add'} {abs(q)} in all three parts: {sh(left - q)} < {p}x < {sh(right - q)}. Divide by {p}: "
               f"{sh(lo - 1)} < x < {sh(lo + n)}. The integers are {all_of}. Any one of them is a correct answer; type only one.")
        wrong = [(lo - 1, f"At x = {sh(lo - 1)} the middle part equals {sh(left)}, and the sign < does not allow that."),
                 (lo + n, f"At x = {sh(lo + n)} the middle part equals {sh(right)}, and the sign < does not allow that.")]
    return answer(prompt, lo, why, wrong, sub="one_variable", tags=["algebra", "inequality"], est=70, also=[lo + i for i in range(1, n)])


@redraw
def ty_one_root(rng, d):
    """One of the two solutions of a quadratic equation: either is right."""
    r, s = nz(rng, -12, 12), nz(rng, -12, 12)
    need(r != s and r + s)
    if d == "easy":
        prompt = f"What is one solution to the equation (x {pm(-r)})(x {pm(-s)}) = 0?"
        why = f"A product is 0 when one of its factors is 0. So x = {sh(r)} or x = {sh(s)}. Either one is a correct answer; type only one."
        wrong = [(-r, f"Set the factor x {pm(-r)} equal to 0 and solve: the sign changes."), (-s, f"Set the factor x {pm(-s)} equal to 0 and solve: the sign changes.")]
    elif d == "medium":
        prompt = rng.choice([f"{quad(1, -(r + s), r * s)} = 0\nWhat is one solution to the given equation?",
                             f"What is one possible value of x if {quad(1, -(r + s), 0)} = {sh(-r * s)}?"])
        why = (f"{'' if prompt.startswith('x') else f'Write the equation as {quad(1, -(r + s), r * s)} = 0. '}It factors as (x {pm(-r)})(x {pm(-s)}) = 0, "
               f"so x = {sh(r)} or x = {sh(s)}. Either one is a correct answer; type only one.")
        wrong = [(-r, "Set each factor equal to 0 and solve: the sign changes."), (-s, "Set each factor equal to 0 and solve: the sign changes."),
                 (r + s, "This is the sum of the two solutions.")]
    else:
        k = rng.choice((2, 3, 4, 5))
        need(abs(r) != 1 and gcd(abs(r), k) == 1 and typable(F(r, k)))
        # (kx − r)(x − s) = 0
        prompt = f"{quad(k, -(r + k * s), 0)} = {sh(-r * s)}\nWhat is one solution to the given equation?"
        why = (f"Write the equation as {quad(k, -(r + k * s), r * s)} = 0. It factors as ({lin(k, -r)})(x {pm(-s)}) = 0, so x = {sh(F(r, k))} or "
               f"x = {sh(s)}. Either one is a correct answer; type only one.")
        need(r + k * s)
        wrong = [(-F(r, k), "Set each factor equal to 0 and solve: the sign changes."), (-s, "Set each factor equal to 0 and solve: the sign changes."),
                 (r, f"Divide by {k} as well: the factor is {lin(k, -r)}.")]
        return answer(prompt, F(s), why, wrong, sub="roots", tags=["quadratics", "factoring"], est=110, also=[F(r, k)])
    return answer(prompt, r, why, wrong, sub="roots", tags=["quadratics", "factoring"], est=70 if d == "easy" else 95, also=[s])


@redraw
def ty_power_rule(rng, d):
    """The exponent that makes two powers equal."""
    b = rng.choice((2, 3, 5, 6, 7, 10, 11, 13))
    p, q = rng.randint(2, 12), rng.randint(2, 12)
    need(p != q)
    if d == "easy":
        var = rng.choice((str(b), "x", "a", "y"))
        note = "" if var == str(b) else f" for all positive values of {var}, where n is a constant"
        prompt = f"If {var}^{p} · {var}^{q} = {var}^n{note}, what is the value of n?"
        return answer(prompt, p + q, f"To multiply powers of the same base, add the exponents: n = {p} + {q} = {p + q}.",
                      [(p * q, "Exponents are multiplied when a power is raised to a power, not when two powers are multiplied."), (abs(p - q), "Exponents are subtracted when powers are divided.")],
                      sub="exponent_rules", tags=["exponents"], est=55)
    if d == "medium":
        r = rng.randint(2, 6)
        n = p * r - q
        need(n not in (0, 1))
        prompt = f"The expression (x^{p})^{r}/x^{q} is equivalent to x^n for all positive values of x, where n is a constant. What is the value of n?"
        return answer(prompt, n, f"A power raised to a power multiplies the exponents: (x^{p})^{r} = x^{p * r}. Dividing subtracts them: n = {p * r} − {q} = {sh(n)}.",
                      [(p + r - q, f"Multiply {p} and {r}; do not add them."), (p * r + q, "Dividing powers subtracts the exponents."), (p * r, f"Divide by x^{q} as well.")],
                      sub="exponent_rules", tags=["exponents"], est=75)
    root, inside = rng.choice((2, 3, 4, 5)), rng.randint(2, 11)
    need(inside % root)
    word = {2: "√(x^{0})", 3: "the cube root of x^{0}", 4: "the fourth root of x^{0}", 5: "the fifth root of x^{0}"}[root].format(inside)
    if rng.random() < 0.5:
        prompt = f"For all positive values of x, {word} is equal to x^n, where n is a constant. What is the value of n?"
        val, how = F(inside, root), f"A root of index {root} divides the exponent by {root}: n = {inside}/{root}{'' if gcd(inside, root) == 1 else f' = {sh(F(inside, root))}'}."
        wrong = [(F(root, inside), "The exponent inside is the numerator."), (inside - root, f"Divide the exponent by {root}; do not subtract."), (inside * root, f"The root divides the exponent by {root}; it does not multiply it.")]
    else:
        prompt = f"For all positive values of x, the product of x^{q} and {word} is equal to x^n, where n is a constant. What is the value of n?"
        val, how = q + F(inside, root), f"The root is x^({inside}/{root}). To multiply powers, add the exponents: n = {q} + {inside}/{root} = {sh(q + F(inside, root))}."
        wrong = [(q * F(inside, root), "Add the exponents; do not multiply them."), (F(inside, root), f"Include the factor x^{q}."), (q + inside, f"The root divides the exponent {inside} by {root}.")]
    return answer(prompt, val, how, wrong, sub="exponent_rules", tags=["exponents", "rational-exponents"], est=90)


@redraw
def ty_poly_combine(rng, d):
    """A coefficient of a sum, a difference or a product."""
    p1, q1, r1, p2, q2, r2 = rng.randint(2, 9), nz(rng, -9, 9), nz(rng, -12, 12), rng.randint(1, 8), nz(rng, -9, 9), nz(rng, -12, 12)
    first, second = quad(p1, q1, r1), quad(p2, q2, r2)
    if d == "easy":
        minus = rng.random() < 0.5
        s = -1 if minus else 1
        a_, b_, c_ = p1 + s * p2, q1 + s * q2, r1 + s * r2
        need(a_ not in (0, 1) and b_ and c_)
        what, val, other, mine = rng.choice((("b", b_, q1 - s * q2, (q1, q2)), ("c", c_, r1 - s * r2, (r1, r2))))
        prompt = f"The expression ({first}) {'−' if minus else '+'} ({second}) is equivalent to ax² + bx + c, where a, b, and c are constants. What is the value of {what}?"
        why = f"{'Subtract' if minus else 'Add'} like terms: {'the x-terms' if what == 'b' else 'the constants'} give {sh(mine[0])} {'−' if minus else '+'} {br(mine[1])} = {sh(val)}."
        wrong = [(other, "The minus sign applies to every term in the second parentheses." if minus else "Add the terms, keeping the sign of each."),
                 (c_ if what == "b" else b_, f"This is the value of {'c' if what == 'b' else 'b'}."), (a_, "This is the value of a.")]
        return answer(prompt, val, why, wrong, sub="operations", tags=["polynomials"], est=70)
    if d == "medium":
        k, j = nz(rng, -9, 9), nz(rng, -9, 9)
        need(k + j and k != j)
        if rng.random() < 0.5:
            prompt = f"The expression {quad(1, k + j, k * j)} is equivalent to (x {pm(k)})(x + p), where p is a constant. What is the value of p?"
            why = f"The constants multiply to {sh(k * j)}, so {sh(k)} · p = {sh(k * j)} and p = {sh(j)}. Check the middle term: {sh(k)} + {br(j)} = {sh(k + j)}."
            return answer(prompt, j, why, [(-j, f"With this sign the product of the constants would be {sh(-k * j)}."), (k + j, "This is the coefficient of x, the sum of the two constants."), (k * j, "This is the constant term, the product of the two constants.")],
                          sub="factoring", tags=["polynomials", "factoring"], est=80)
        prompt = f"The expression x {pm(k)} is a factor of x² + bx {pm(k * j)}, where b is a constant. What is the value of b?"
        why = f"The other factor must be x {pm(j)}, because {sh(k)} · {br(j)} = {sh(k * j)}. Then b = {sh(k)} + {br(j)} = {sh(k + j)}."
        return answer(prompt, k + j, why, [(j, "This is the constant in the other factor. Add the two constants to get b."), (-(k + j), "Check the signs of the two constants."), (k - j, "Add the two constants; do not subtract.")],
                      sub="factoring", tags=["polynomials", "factoring"], est=85)
    u, v, w = rng.randint(2, 6), nz(rng, -7, 7), nz(rng, -7, 7)      # (ux + v)(p1x² + wx + q1)
    top, two, one, last = u * p1, u * w + v * p1, u * q1 + v * w, v * q1
    need(two and one and abs(two) != 1 and abs(one) != 1)
    said = f"{top}x³ {'+' if two > 0 else '−'} {abs(two)}x² {'+' if one > 0 else '−'} {abs(one)}x {pm(last)}"
    prompt = f"({lin(u, v)})({'' if p1 == 1 else p1}x² + kx {pm(q1)}) = {said}\nIn the given equation, k is a constant and the equation is true for all values of x. What is the value of k?"
    why = (f"Match the x²-terms: {u}x · kx and {sh(v)} · {p1}x² give {u}k {pm(v * p1)}, which must equal {sh(two)}. So {u}k = {sh(two - v * p1)} and k = {sh(w)}. "
           f"(The x-terms agree: {u} · {br(q1)} + {br(v)} · {br(w)} = {sh(one)}.)")
    return answer(prompt, w, why, [(two, "This is the coefficient of x² in the product. Set up an equation for k."), (-w, "Check the sign when you solve for k."), (F(two, u), f"The term {sh(v)} · {p1}x² also counts toward the x²-term."), (two - v * p1, f"Divide by {u}.")],
                  sub="operations", tags=["polynomials", "coefficients"], est=120)


@redraw
def ty_one_meeting(rng, d):
    """The constant that makes a line touch a parabola at one point."""
    p, q, r, s = rng.randint(1, 3), nz(rng, -8, 8), nz(rng, -12, 12), nz(rng, -8, 8)
    b = q - s                                           # px² + bx + (r − k) = 0 has one solution
    need(b and b * b % (4 * p) == 0)
    k = r - b * b // (4 * p)
    need(k)
    prompt = f"In the xy-plane, the line y = {lin(s, 0)} + k, where k is a constant, intersects the parabola y = {quad(p, q, r)} at exactly one point. What is the value of k?"
    why = (f"Set the two equal and collect terms: {quad(p, b, 0)} + ({sh(r)} − k) = 0. One point of intersection means that the discriminant is 0: "
           f"{f'({sh(b)})' if b < 0 else b}² − 4 · {p} · ({sh(r)} − k) = 0. So {sh(r)} − k = {b * b}/{4 * p} = {b * b // (4 * p)} and k = {sh(k)}.")
    return answer(prompt, k, why, [(r - k, f"This is the value of {sh(r)} − k, not of k."), (r + b * b // (4 * p), f"Subtract from {sh(r)}: {sh(r)} − k = {b * b // (4 * p)}."), (r, "With this value of k the line and the parabola meet at x = 0 and at one more point."),
                                  (r - F(q * q, 4 * p), "This is the least value of the parabola. The line is not horizontal.")],
                  sub="nonlinear_systems", tags=["nonlinear", "discriminant"], est=130)


@redraw
def ty_square_isolated(rng, d):
    """An equation that a square root solves, with the positive solution asked for."""
    k, n = rng.randint(2, 20), rng.randint(2, 9)
    if d == "easy":
        if rng.random() < 0.5:
            need(k * k % n == 0)
            prompt, first = f"x²/{n} = {k * k // n}", f"Multiply both sides by {n}"
        else:
            prompt, first = f"{n}x² = {n * k * k}", f"Divide both sides by {n}"
        why = f"{first}: x² = {k * k}. The positive solution is x = {k}."
        wrong = [(k * k, "This is x². Take the square root as well."), (F(k * k, 2), "Take the square root; do not divide by 2.")]
        return answer(f"{prompt}\nWhat is the positive solution to the given equation?", k, why, wrong, sub="quadratic_form", tags=["nonlinear"], est=70)
    s = nz(rng, -9, 9)
    inside, val = f"x {pm(s)}", k - s
    need(k <= 12 and val > 0 and -k - s < 0 and n != k)
    why = (f"Divide by {n}: ({inside})² = {k * k}. So {inside} = {k} or {inside} = −{k}, which gives x = {sh(val)} or x = {sh(-k - s)}. "
           f"The positive solution is {sh(val)}.")
    wrong = [(k, f"This is the value of {inside}, not of x."), (k + s, f"To solve {inside} = {k}, {'subtract' if s > 0 else 'add'} {abs(s)}."),
             (k * k - s, "Take the square root before you solve for x.")]
    return answer(f"{n}({inside})² = {n * k * k}\nWhat is the positive solution to the given equation?", val, why, wrong,
                  sub="quadratic_form", tags=["nonlinear"], est=85)


@redraw
def ty_extraneous(rng, d):
    """√(ax + b) = x − c with one root that checks and one that does not."""
    c = nz(rng, -6, 6)
    r, s = c + rng.randint(1, 9), c - rng.randint(1, 9)
    p, q = r + s - 2 * c, c * c - r * s
    need(p and q and r and s)
    b = -(2 * c + p)
    need(b)
    prompt = f"√({lin(p, q)}) = x {pm(-c)}\nWhat is the solution to the given equation?"
    why = (f"Square both sides: {lin(p, q)} = {quad(1, -2 * c, c * c)}. Collect terms: {quad(1, b, c * c - q)} = 0, so (x {pm(-r)})(x {pm(-s)}) = 0. "
           f"At x = {sh(s)} the right side of the equation is {sh(s - c)}, and a square root cannot be negative. The solution is x = {sh(r)}.")
    return answer(prompt, r, why, [(s, f"This solves the squared equation, but at x = {sh(s)} the right side is negative, and a square root is not."),
                                   (r - c, f"This is the value of x {pm(-c)}, not of x."), (-r, "Check the signs of the factors.")],
                  sub="radical_equations", tags=["nonlinear", "radical", "extraneous"], est=125)


# what is measured, the unit of time, the percents per unit that are believable, the first values that are
_STARTS = (120, 150, 200, 250, 320, 400, 480, 500, 640, 750, 800, 900, 1200, 1500, 2400, 3000)
_GROW = (("the number of fish in a lake", "years", "year", (3, 29), _STARTS), ("the value, in dollars, of an investment", "years", "year", (2, 12), _STARTS[7:]),
         ("the number of members of a club", "months", "month", (2, 14), _STARTS[:12]), ("the number of downloads of an app", "weeks", "week", (5, 45), _STARTS),
         ("the population of a town", "years", "year", (2, 6), (1800, 2400, 3000, 4500, 6400, 7500, 8200)), ("the number of bacteria in a dish", "hours", "hour", (12, 48), _STARTS))
_FALL = (("the value, in dollars, of a car", "years", "year", (7, 24), (9000, 12000, 15000, 18000, 24000, 30000)), ("the mass, in grams, of a sample", "hours", "hour", (2, 45), _STARTS[:12]),
         ("the number of trees in an orchard", "years", "year", (2, 9), _STARTS[:12]), ("the amount of medicine, in milligrams, in a patient's body", "hours", "hour", (8, 42), _STARTS[:11]),
         ("the number of subscribers to a newsletter", "months", "month", (2, 13), _STARTS[3:]))


def _again(what):
    """The quantity named a second time, without its unit: "the value of the car"."""
    return re.sub(r"\ban? (?=[\w']+( body)?$)", "the ", re.sub(r", in [a-z]+,", "", what))


@redraw
def ty_growth_rate(rng, d):
    """The percent change read from the factor of an exponential function."""
    up = rng.random() < 0.5
    what, unit, one, (low, high), starts = rng.choice(_GROW if up else _FALL)
    start, r = rng.choice(starts), rng.choice([v for v in range(low, high + 1) if v % 10])
    base = decimal(F(100 + r if up else 100 - r, 100))
    prompt = (f"The function f(t) = {start}({base})^t gives {what} t {unit} after it was first measured. "
              f"By what percent does {_again(what)} {'increase' if up else 'decrease'} each {one}?")
    why = (f"Each {one} the value is multiplied by {base}, which is 1 {'+' if up else '−'} {decimal(F(r, 100))}. "
           f"So it {'increases' if up else 'decreases'} by {r}% each {one}. Type {r}.")
    whole = 100 + r if up else 100 - r
    wrong = [(whole, f"The factor {base} means {whole}% of the last value. The change is the difference from 100%."), (start, "This is the value when t = 0."),
             (F(r, 100), "The question asks for a percent. Multiply by 100.")]
    return answer(prompt, r, why, wrong, sub="growth_decay", tags=["exponential", "percent"], est=70)


@redraw
def ty_growth_constant(rng, d):
    """a or b in f(x) = a·b^x from two values of the function."""
    b, first = rng.choice((2, 3, 4, 5, 6, 10)), rng.choice((3, 4, 5, 6, 7, 8, 9, 11, 12, 15, 20, 25, 40, 50))
    if d == "medium":
        n = rng.choice((2, 3))
        prompt = f"For the function f(x) = a·b^x, where a and b are positive constants, f(0) = {first} and f({n}) = {first * b ** n}. What is the value of b?"
        why = f"f(0) = a, so a = {first}. Then {first}·b^{n} = {first * b ** n}, so b^{n} = {b ** n} and b = {b}."
        wrong = [(b ** n, f"This is b^{n}. Take the {'square' if n == 2 else 'cube'} root."), (first, "This is the value of a."),
                 (F(b ** n, n), f"b^{n} means b multiplied by itself; do not divide by {n}.")]
        return answer(prompt, b, why, wrong, sub="growth_decay", tags=["exponential", "function"], est=85)
    p = rng.choice((1, 2))
    one, two = first * b ** p, first * b ** (p + 2)
    need(two < 100000 and first != b)
    prompt = f"For the function f(x) = a·b^x, where a and b are positive constants, f({p}) = {one} and f({p + 2}) = {two}. What is the value of a?"
    why = (f"From x = {p} to x = {p + 2} the value is multiplied by b², and {two}/{one} = {b * b}, so b = {b}. Then a·{b}{'' if p == 1 else '²'} = {one}, "
           f"and a = {one}/{b ** p} = {first}.")
    wrong = [(b, "This is the value of b."), (one, f"This is f({p}). The value of a is f(0)."), (F(one, b ** (2 * p)), f"The value is multiplied by b each time x grows by 1, and b is {b}, not {b * b}.")]
    return answer(prompt, first, why, wrong, sub="growth_decay", tags=["exponential", "function"], est=110)


@redraw
def ty_growth_periods(rng, d):
    """A quantity that doubles or triples every so many hours."""
    b, p, first = rng.choice((2, 3)), rng.randint(2, 9), rng.choice((3, 4, 5, 6, 7, 8, 9, 12, 15, 20, 25, 40))
    what, unit = rng.choice((("bacteria in a dish", "hours"), ("yeast cells in a jar", "hours"), ("duckweed plants in a pond", "days"), ("cells in a sample", "days"), ("aphids on a rose bush", "days")))
    k = rng.randint(2, 5)
    prompt = f"The number of {what} {'doubles' if b == 2 else 'triples'} every {p} {unit}. There are {first} at the start. How many are there after {p * k} {unit}?"
    why = f"In {p * k} {unit} there are {p * k}/{p} = {k} periods of {p} {unit}. The number is {first} · {b}^{k} = {first * b ** k}."
    wrong = [(first * b * k, f"The number is multiplied by {b} each time, so use {b}^{k}, not {b} · {k}."), (first * b ** (k - 1), f"There are {k} periods, not {k - 1}."),
             (first * b ** (k + 1), f"There are {k} periods, not {k + 1}.")]
    return answer(prompt, first * b ** k, why, wrong, sub="growth_decay", tags=["exponential", "model"], est=90)


@redraw
def ty_growth_exponent(rng, d):
    """The time in which an exponential function grows by its stated percent."""
    what, unit, one, (_, high), starts = rng.choice(_GROW)
    start, r = rng.choice(starts), rng.choice([v for v in (1, 2, 3, 4, 5, 8, 10, 12, 15, 20, 25, 30, 40, 50) if v <= high * 3 // 2])
    base = decimal(F(100 + r, 100))
    if rng.random() < 0.5:
        n = rng.choice((2, 3, 4, 5, 6, 8, 10, 12))
        prompt = (f"The function P(t) = {start}({base})^(t/{n}) gives {what} t {unit} after it was first measured. According to the function, the value "
                  f"increases by {r}% every n {unit}, where n is a constant. What is the value of n?")
        why = f"The value is multiplied by {base}, an increase of {r}%, each time t/{n} grows by 1. That takes {n} {unit}, so n = {n}."
        wrong = [(1, f"The exponent is t/{n}, not t, so one {one} is not a full period."), (F(1, n), f"The exponent t/{n} grows by 1 when t grows by {n}."),
                 (r, f"This is the percent, not the number of {unit}.")]
        return answer(prompt, n, why, wrong, sub="growth_decay", tags=["exponential", "period"], est=100)
    n = rng.choice((2, 3, 4, 6, 12))
    need(unit == "years" and r * n <= high * 2)                 # the change in a whole year is believable too
    prompt = (f"The function P(t) = {start}({base})^({n}t) gives {what} t years after it was first measured. According to the function, the value "
              f"increases by {r}% every m months, where m is a constant. What is the value of m?")
    why = f"The value increases by {r}% each time {n}t grows by 1, which is every 1/{n} of a year. That is 12/{n} = {12 // n} month{'s' if n < 12 else ''}, so m = {12 // n}."
    wrong = [(n, f"The value increases {n} times a year, so each period is 1/{n} of a year."), (12 * n, f"Divide 12 by {n}; do not multiply."),
             (12, f"The exponent is {n}t, not t, so the period is shorter than a year.")]
    return answer(prompt, 12 // n, why, wrong, sub="growth_decay", tags=["exponential", "period"], est=110)


# --------------------------------------------------------------------------- #
# new families: problem-solving and data analysis
# --------------------------------------------------------------------------- #
_SERIES = (("Visitors to a museum", "Month", ("April", "May", "June", "July", "August"), "visitors", 20, 95, 10),
           ("Bicycles rented", "Day", ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday"), "bicycles", 12, 90, 1),
           ("Books checked out", "Week", ("Week 1", "Week 2", "Week 3", "Week 4", "Week 5"), "books", 30, 99, 2),
           ("Trees planted", "Year", ("2019", "2020", "2021", "2022", "2023"), "trees", 15, 80, 4),
           ("Meals served", "Day", ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday"), "meals", 21, 99, 5),
           ("Cars repaired", "Month", ("January", "February", "March", "April", "May"), "cars", 14, 70, 1))


def _in(when):
    """The time phrase of a row: on Monday, in April, in 2021, in Week 3."""
    return ("on " if when.endswith("day") else "in ") + when


_DID = {"visitors": "came", "bicycles": "were rented", "books": "were checked out", "trees": "were planted", "meals": "were served", "cars": "were repaired"}


def _counts(things, head):
    """What a table of a setting shows: "how many books were checked out in each of five weeks"."""
    return f"how many {things} {_DID[things]} {'on' if head == 'Day' else 'in'} each of five {head.lower()}s"


def _values(rng):
    """One of the settings with five different values."""
    title, head, whens, things, lo, hi, step = rng.choice(_SERIES)
    vals = [rng.randint(lo, hi) * step for _ in whens]
    need(len(set(vals)) == 5)
    return title, head, whens, things, vals


def _shown(title, head, whens, vals, hide=()):
    return _table(title, [head, title], [[w, "?" if k in hide else f"{v:,}"] for k, (w, v) in enumerate(zip(whens, vals))])


def _compare(shows, whens, things, vals, i, j, stim, sub, tag):
    if vals[i] < vals[j]:
        i, j = j, i
    big, small = vals[i], vals[j]
    return answer(f"Based on the {shows}, how many more {things} {_DID[things]} {_in(whens[i])} than {_in(whens[j])}?", big - small,
                  f"The {shows} shows {big:,} for {whens[i]} and {small:,} for {whens[j]}. The difference is {big:,} − {small:,} = {big - small:,}.",
                  [(big, f"This is the number for {whens[i]} alone. Subtract the number for {whens[j]}."), (big + small, "This is the sum. The question asks for the difference.")],
                  sub=sub, tags=["data", tag], est=65, stim=stim)


@redraw
def ty_table_compare(rng, d):
    """How many more on one day than on another, from a table."""
    title, head, whens, things, vals = _values(rng)
    i, j = rng.sample(range(5), 2)
    return _compare("table", whens, things, vals, i, j, _shown(title, head, whens, vals), "tables", "table")


@redraw
def ty_bar_compare(rng, d):
    """The same from a bar graph whose bars end on grid lines."""
    title, head, whens, things = rng.choice(_SERIES)[:4]
    step = rng.choice((5, 10, 20, 50))
    vals = [step * v for v in rng.sample(range(1, 11), 5)]
    i, j = rng.sample(range(5), 2)
    short = [w[:3] if w[0] in "MTWF" and w.endswith("day") or head == "Month" else w for w in whens]
    fig = figures.bar_chart(title, head, things.capitalize(), short, vals, y=(0, 10 * step, step))
    return _compare("bar graph", whens, things, vals, i, j, figures.stimulus(fig), "graphs", "graph")


@redraw
def ty_table_percent(rng, d):
    """Percent change between two rows; at the hard tier, a value found from a percent."""
    title, head, whens, things, vals = _values(rng)
    i, j, k = rng.sample(range(5), 3)
    top = max(vals)
    if d != "hard":
        i, j = sorted((i, j))
        pct, up = rng.choice((5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 60, 75, 80, 120, 125, 150)), rng.random() < 0.6
        need(up or pct < 100)
        base, new = vals[i], F(vals[i] * (100 + pct if up else 100 - pct), 100)
        need(new.denominator == 1)
        vals[j] = int(new)
        need(len(set(vals)) == 5 and vals[j] <= 2 * top)
        prompt = (f"The table shows {_counts(things, head)}. By what percent did the number {'increase' if up else 'decrease'} "
                  f"from {whens[i]} to {whens[j]}?")
        diff = abs(vals[j] - base)
        why = f"The change is {diff:,}. Divide by the first value: {diff:,}/{base:,} = {decimal(F(pct, 100))}, which is {pct}%. Type {pct}."
        wrong = [(diff, "This is the change itself. Divide it by the first value and write it as a percent."),
                 (F(100 * vals[j], base), "This compares the second value with the first. The question asks for the change."),
                 (F(100 * diff, vals[j]), "Divide by the first value, not the second."), (F(pct, 100), "The question asks for a percent. Multiply by 100.")]
        return answer(prompt, pct, why, wrong, sub="tables", tags=["data", "table", "percent"], est=95, stim=_shown(title, head, whens, vals))
    pct = rng.choice((10, 20, 25, 30, 40, 50, 60, 75, 80))
    whole = F(vals[k] * 100, pct)
    left = whole - vals[i]
    need(whole.denominator == 1 and 0 < left <= 2 * top and left not in vals)
    vals[j], left, whole = int(left), int(left), int(whole)
    prompt = f"One value in the table is missing. The value for {whens[k]} is {pct}% of the sum of the values for {whens[i]} and {whens[j]}. What is the missing value?"
    part = decimal(F(pct, 100))
    why = f"The value for {whens[k]}, {vals[k]:,}, is {pct}% of the sum, so the sum is {vals[k]:,}/{part} = {whole:,}. The value for {whens[j]} is {whole:,} − {vals[i]:,} = {left:,}."
    wrong = [(whole, f"This is the sum for {whens[i]} and {whens[j]}. Subtract the value for {whens[i]}."),
             (F(vals[k] * pct, 100), f"The value for {whens[k]} is {pct}% of the sum, so divide by {part}; do not multiply."), (abs(vals[k] - vals[i]), "This leaves out the percent.")]
    return answer(prompt, left, why, wrong, sub="tables", tags=["data", "table", "percent"], est=120, stim=_shown(title, head, whens, vals, hide=(j,)))


@redraw
def ty_table_mean(rng, d):
    """A missing value from a mean; at the hard tier, values that bring the mean to a goal."""
    title, head, whens, things, vals = _values(rng)
    need(sum(vals) % 5 == 0)
    total, mean = sum(vals), sum(vals) // 5
    if d != "hard":
        hide = rng.randrange(5)
        rest = total - vals[hide]
        prompt = f"The table shows {_counts(things, head)}, with one value missing. The mean of the five values is {mean:,}. What is the missing value?"
        why = f"The five values add up to 5 · {mean:,} = {total:,}. The four known values add up to {rest:,}. The missing value is {total:,} − {rest:,} = {vals[hide]:,}."
        wrong = [(mean, "This is the mean of the five values, not the missing value."), (F(rest, 4), "This is the mean of the four known values."), (rest, "This is the sum of the four known values.")]
        return answer(prompt, vals[hide], why, wrong, sub="tables", tags=["data", "table", "mean"], est=95, stim=_shown(title, head, whens, vals, hide=(hide,)))
    more = rng.choice((1, 2))
    goal = mean + rng.randint(1, 8) * rng.choice((1, -1)) * (5 if mean > 100 else 1)
    new = goal * (5 + more)
    val = F(new - total, more)
    need(val.denominator == 1 and val > 0 and val not in vals)
    val = int(val)
    if more == 1:
        prompt = f"The table shows five values. After one more value is added to the data set, the mean of all 6 values is {goal:,}. What is the added value?"
        end = f"The added value is {new:,} − {total:,} = {val:,}."
    else:
        prompt = f"The table shows five values. After two more values, equal to each other, are added to the data set, the mean of all 7 values is {goal:,}. What is the value of each added number?"
        end = f"The two added values make up {new:,} − {total:,} = {new - total:,}, so each is {val:,}."
    why = f"The five values add up to {total:,}. For {5 + more} values with a mean of {goal:,}, the total must be {5 + more} · {goal:,} = {new:,}. {end}"
    wrong = [(goal, f"Adding {'a value' if more == 1 else 'values'} equal to {goal:,} would leave the mean between the old mean, {mean:,}, and {goal:,}."),
             (new - total, "This is the sum of the two added values."), (new, f"This is the total that all {5 + more} values must have."), (2 * goal - mean, "The five old values count five times as much as one new value.")]
    return answer(prompt, val, why, wrong, sub="tables", tags=["data", "table", "mean"], est=120, stim=_shown(title, head, whens, vals))


@redraw
def ty_mean_table(rng, d):
    """Means that come out exactly: a list, a frequency table, two groups joined."""
    if d == "easy":
        n = rng.randint(5, 7)
        vals = [rng.randint(3, 40) for _ in range(n)]
        need(sum(vals) % n == 0 and len(set(vals)) >= n - 1 and sorted(vals)[n // 2] != sum(vals) // n)
        what = rng.choice(("the numbers of pages a student read on {n} days", "the lengths, in minutes, of {n} phone calls", "the numbers of goals {n} teams scored in a season", "the ages, in years, of {n} trees")).format(n=n)
        listed = ", ".join(map(str, vals[:-1])) + f", and {vals[-1]}"
        mean = sum(vals) // n
        return answer(f"{what[0].upper()}{what[1:]} were {listed}. What is the mean of these values?".replace("numbers of pages a student read on", "numbers of pages that a student read on"), mean,
                      f"Add the values and divide by how many there are: {sum(vals)}/{n} = {mean}.",
                      [(sum(vals), f"This is the sum. Divide it by {n}."), (sorted(vals)[n // 2] if n % 2 else F(sorted(vals)[n // 2] + sorted(vals)[n // 2 - 1], 2), "This is the median, the middle value."), (F(sum(vals), n - 1), f"There are {n} values, not {n - 1}.")],
                      sub="mean_median_mode", tags=["data", "mean"], est=75)
    if d == "medium":
        unit, one, head, shows = rng.choice((("siblings", "student", "Number of siblings", "how many siblings each of {n} students has"), ("goals", "game", "Goals scored", "how many goals were scored in each of {n} games"),
                                             ("books", "reader", "Books read", "how many books each of {n} readers finished in a month"), ("pets", "household", "Number of pets", "how many pets each of {n} households has"),
                                             ("trips", "rider", "Trips taken", "how many trips each of {n} bus riders took in a week")))
        base = rng.randint(0, 2)
        xs, ns = [base + i for i in range(5)], [rng.randint(1, 9) for _ in range(5)]
        n, total = sum(ns), sum(v * c for v, c in zip(xs, ns))
        mean = F(total, n)
        need(n in (10, 16, 20, 25) and len(decimal(mean) or "123456") <= 4 and mean != xs[2])
        prompt = f"The table shows {shows.format(n=n)}. What is the mean number of {unit} per {one}?"
        return answer(prompt, mean, f"Multiply each number of {unit} by its frequency and add: {' + '.join(f'{v}·{c}' for v, c in zip(xs, ns))} = {total}. Divide by {n}: {total}/{n} = {decimal(mean)}.",
                      [(F(sum(xs), 5), "This is the mean of the five numbers in the first column. Count each one as often as it occurs."), (F(total, 5), f"Divide by the {n} {one}s, not by the 5 rows."), (total, f"This is the total number of {unit}. Divide by {n}.")],
                      sub="mean_median_mode", tags=["data", "mean", "table"], est=100, written=decimal(mean),
                      stim=_table(f"{unit.capitalize()} per {one}", [head, "Frequency"], [[v, c] for v, c in zip(xs, ns)]))
    n1, n2 = rng.randrange(8, 32, 2), rng.randrange(8, 42, 2)
    m1, m2 = rng.randint(60, 95), rng.randint(60, 95)
    both = F(n1 * m1 + n2 * m2, n1 + n2)
    need(n1 != n2 and abs(m1 - m2) > 2 and len(decimal(both) or "123456") <= 4)
    who, second = rng.choice((("students in the morning class", "students in the afternoon class"), ("players on one team", "players on the other team"),
                              ("students in the first group", "students in the second group"), ("contestants on Saturday", "contestants on Sunday")))
    everyone = who.split()[0]
    if rng.random() < 0.5:
        prompt = f"The mean score of the {n1} {who} is {m1}. The mean score of the {n2} {second} is {m2}. What is the mean score of all {n1 + n2} {everyone}?"
        why = f"The scores add up to {n1} · {m1} + {n2} · {m2} = {n1 * m1 + n2 * m2:,}. Divide by {n1 + n2}: {decimal(both)}."
        return answer(prompt, both, why, [(F(m1 + m2, 2), "The two groups are not the same size, so the two means do not count equally."), (F(n2 * m1 + n1 * m2, n1 + n2), "Each mean goes with its own group: the sizes are switched here.")],
                      sub="mean_median_mode", tags=["data", "mean"], est=115, written=decimal(both))
    need(both.denominator == 1)
    both = int(both)                    # Python 3.12 cannot write a Fraction with ","
    prompt = f"The mean score of the {n1} {who} is {m1}. When the scores of {n2} {second} are included, the mean of all {n1 + n2} scores is {both}. What is the mean score of the {n2} {second}?"
    why = f"All {n1 + n2} scores add up to {n1 + n2} · {both} = {(n1 + n2) * both:,}. The first group's scores add up to {n1} · {m1} = {n1 * m1:,}. The rest add up to {(n1 + n2) * both - n1 * m1:,}, and {(n1 + n2) * both - n1 * m1:,}/{n2} = {m2}."
    return answer(prompt, m2, why, [(2 * both - m1, "This would be right only if the two groups were the same size."), (both, "This is the mean of all the scores."), ((n1 + n2) * both - n1 * m1, f"This is the sum of the second group's scores. Divide it by {n2}.")],
                  sub="mean_median_mode", tags=["data", "mean"], est=120)


_WAYS = (("Way to school", "Walks", "Rides", ("Grade 9", "Grade 10"), "student", "walks to school", "rides to school"),
         ("Lunch orders", "Soup", "Salad", ("Members", "Guests"), "customer", "ordered soup", "ordered salad"),
         ("Library visits", "Took a book", "Took none", ("Adults", "Children"), "visitor", "took a book", "took no book"),
         ("Race results", "Finished", "Did not finish", ("Teens", "Adults"), "runner", "finished the race", "did not finish the race"),
         ("Pet adoption", "Cat", "Dog", ("Weekday", "Weekend"), "adoption", "was of a cat", "was of a dog"))


@redraw
def ty_two_way(rng, d):
    """Counts and conditional probabilities from a two-way table, with keys that fit."""
    title, r1, r2, (c1, c2), one, did1, did2 = rng.choice(_WAYS)
    n = [[rng.randint(6, 60) for _ in range(2)] for _ in range(2)]
    row, col, total = [sum(r) for r in n], [n[0][k] + n[1][k] for k in range(2)], sum(map(sum, n))
    k = rng.randrange(2)
    group = (c1, c2)[k]

    def grid(cells):
        return _table(title, ["", c1, c2, "Total"], [[r1, *cells[0]], [r2, *cells[1]], ["Total", *cells[2]]])
    full = [[*n[0], row[0]], [*n[1], row[1]], [*col, total]]
    if d == "easy":
        full[0][k] = "?"
        prompt = f"One value in the table is missing. How many {one}s in the “{group}” column {_plural(did1)}?"
        val = n[0][k]
        why = f"The {group} column adds up to {col[k]}, so the missing value is {col[k]} − {n[1][k]} = {val}."
        wrong = [(n[1][k], "This is the other value in the same column."), (col[k] + n[1][k], "Subtract the known value from the total; do not add it."), (col[k], "This is the total for the column.")]
        return answer(prompt, val, why, wrong, sub="conditional_probability", tags=["data", "table"], est=65, stim=grid(full))
    if d == "medium":
        i = rng.randrange(2)
        did = (did1, did2)[i]
        p = F(n[i][k], col[k])
        need(len(forms(p)[0]) <= 5 and p != 1)
        prompt = f"The table summarizes {total} {one}s. If one {one} in the “{group}” column is chosen at random, what is the probability that the {one} {did}?"
        why = f"Only the “{group}” column counts: {n[i][k]} of its {col[k]}. The probability is {n[i][k]}/{col[k]}" + (f" = {sh(p)}." if p.denominator != col[k] else ".")
        wrong = [(F(n[i][k], total), f"The {one} is chosen from the “{group}” column alone, so divide by {col[k]}, not by {total}."), (F(n[i][k], row[i]), "This divides by the row total. The condition names the column."), (F(n[1 - i][k], col[k]), "This is the probability for the other row.")]
        return answer(prompt, p, why, wrong, sub="conditional_probability", tags=["data", "table", "probability"], est=90, stim=grid(full))
    p = F(n[0][k], col[k])
    need(p.denominator in (3, 4, 5, 6, 8, 10))
    blank = [["?", "?", row[0]], [n[1][0], n[1][1], row[1]], ["?", "?", total]]
    prompt = f"The table is missing four values. If one {one} in the “{group}” column is chosen at random, the probability that the {one} {did1} is {sh(p)}. How many {one}s in the “{group}” column {_plural(did1)}?"
    q = 1 - p
    why = f"In the “{group}” column, {n[1][k]} {one}s {_plural(did2)}, and they are 1 − {sh(p)} = {sh(q)} of the column. So the column has {n[1][k]} ÷ ({sh(q)}) = {col[k]} {one}s, and {col[k]} − {n[1][k]} = {n[0][k]} of them {_plural(did1)}."
    wrong = [(col[k], "This is the total for the column."), (row[0] * p, f"The probability is a part of the “{group}” column, not of the “{r1}” row."), (n[1][k] * p, f"The {n[1][k]} in the column are the other part, {sh(q)} of it.")]
    return answer(prompt, n[0][k], why, wrong, sub="conditional_probability", tags=["data", "table", "probability"], est=125, stim=grid(blank))


def _plural(did):
    """"walks to school" said of several people: "walk to school"."""
    for was, now in (("walks", "walk"), ("rides", "ride"), ("was ", "were ")):
        if did.startswith(was):
            return now + did[len(was):]
    return did


# who is asked, in general and in short; what some of them do and the others; how many there may be
_ASKED = (("students at a large high school", "students", "prefer a later start time", "prefer the present start time", (900, 3600)),
          ("residents of a town", "residents", "support building a new park", "oppose building a new park", (2000, 9900)),
          ("subscribers to a magazine", "subscribers", "read it on a phone", "read it in print", (1500, 9900)),
          ("customers of a bakery", "customers", "buy bread every week", "buy bread less often", (800, 3000)),
          ("members of a gym chain", "members", "exercise in the morning", "exercise later in the day", (2500, 9900)),
          ("employees of a hospital system", "employees", "drive to work", "come to work without a car", (1200, 9900)))


@redraw
def ty_sample(rng, d):
    """Scale a random sample up to its population, or back down."""
    who, short, yes, no, (least, most) = rng.choice(_ASKED)
    size, pop = rng.choice((40, 50, 60, 80, 100, 120, 150, 200, 250)), rng.randrange(least, most + 1, 100)
    need(size * 5 <= pop)
    got = rng.randint(size // 10, size * 9 // 10)
    est = F(got * pop, size)
    need(est.denominator == 1 and got * 2 != size)
    if d == "easy":
        prompt = f"In a random sample of {size} {who}, {got} {yes}. There are {pop:,} {short} in all. Based on the sample, what is the best estimate of the total number of {short} who {yes}?"
        why = f"The part of the sample is {got}/{size} = {decimal(F(got, size)) or sh(F(got, size))}. Apply it to all {pop:,}: {got}/{size} · {pop:,} = {int(est):,}."
        wrong = [(pop - est, f"This is the estimate for the {short} who do not."), (got, "This is the number in the sample. Scale it up to everyone."), (F(pop, size), f"This is how many times larger the whole group is. Multiply it by {got}.")]
        return answer(prompt, est, why, wrong, sub="sample_estimates", tags=["data", "inference"], est=80)
    if d == "medium":
        other = size - got
        need(got > other)
        val = F((got - other) * pop, size)
        need(val.denominator == 1)
        prompt = f"In a random sample of {size} {who}, {got} {yes} and the other {other} {no}. There are {pop:,} {short} in all. Based on the sample, how many more {short} are estimated to {yes} than to {no}?"
        why = f"In the sample the difference is {got} − {other} = {got - other}, which is {got - other}/{size} of the sample. For all {pop:,} it is {got - other}/{size} · {pop:,} = {int(val):,}."
        wrong = [(est, f"This is the estimate for those who {yes}. Subtract the estimate for the others."), (got - other, "This is the difference in the sample. Scale it up to everyone."), (pop - est, f"This is the estimate for those who {no}.")]
        return answer(prompt, val, why, wrong, sub="sample_estimates", tags=["data", "inference"], est=110)
    prompt = f"A random sample of {size} {who} was asked a question. Based on the sample, {int(est):,} of all {pop:,} {short} are estimated to {yes}. How many {short} in the sample {yes}?"
    part = decimal(F(got, size)) or sh(F(got, size))
    why = f"The estimate is {int(est):,}/{pop:,} = {part} of everyone, and the sample has the same part: {size} · {part} = {got}."
    wrong = [(size - got, "This is the number in the sample who do not."), (F(pop, size), "This is how many times larger the whole group is than the sample."),
             (F(100 * got, size), "This is the percent. Take that percent of the sample.")]
    return answer(prompt, got, why, wrong, sub="sample_estimates", tags=["data", "inference"], est=110)


@redraw
def ty_sample_percent(rng, d):
    """The same from the percent of the sample, for those who do or, at medium, do not."""
    who, short, yes, no, (least, most) = rng.choice(_ASKED)
    pct, pop = rng.choice([v for v in range(4, 97) if v % 10 and v != 50]), rng.randrange(least, most + 1, 50)
    est = F(pct * pop, 100)
    need(est.denominator == 1)
    rest = pop - est
    lead = f"In a random sample of {who}, {pct}% {yes} and the others {no}. There are {pop:,} {short} in all. Based on the sample, what is the best estimate of the number of {short} who"
    part, other = decimal(F(pct, 100)), decimal(F(100 - pct, 100))
    slips = [(F(pop, pct), f"To take {pct}% of {pop:,}, multiply by {part}; do not divide by {pct}."), (pct * pop, f"{pct}% is {part}, not {pct}.")]
    if d == "easy":
        return answer(f"{lead} {yes}?", est, f"The estimate is {pct}% of all {pop:,}: {part} · {pop:,} = {int(est):,}.",
                      [(rest, f"This is the estimate for those who {no}."), *slips], sub="sample_estimates", tags=["data", "inference", "percent"], est=75)
    return answer(f"{lead} {no}?", rest, f"In the sample {100 - pct}% {no}. The estimate is {100 - pct}% of all {pop:,}: {other} · {pop:,} = {int(rest):,}.",
                  [(est, f"This is the estimate for those who {yes}."), (abs(rest - est), "This is the difference between the two estimates."), *slips], sub="sample_estimates", tags=["data", "inference", "percent"], est=90)


@redraw
def ty_sample_total(rng, d):
    """The size of the population from a sample and an estimate."""
    who, short, yes, no, (least, most) = rng.choice(_ASKED)
    size, pop = rng.choice((40, 50, 60, 80, 100, 120, 150, 200, 250)), rng.randrange(least, most + 1, 100)
    need(size * 5 <= pop)
    got = rng.randint(size // 10, size * 9 // 10)
    est = F(got * pop, size)
    need(est.denominator == 1 and got * 2 != size)
    est = int(est)
    if d == "hard":
        prompt = f"In a random sample of {who}, {got} {yes} and {size - got} {no}. Based on the sample, {est:,} of all the {short} are estimated to {yes}. What is the best estimate of the total number of {short}?"
        lead = f"The sample has {got} + {size - got} = {size} {short}, and {got}/{size} of them {yes}."
    else:
        prompt = f"In a random sample of {size} {who}, {got} {yes}. Based on the sample, {est:,} of all the {short} are estimated to {yes}. What is the best estimate of the total number of {short}?"
        lead = f"In the sample, {got}/{size} of the {short} {yes}."
    why = f"{lead} If {got}/{size} of the total is {est:,}, the total is {est:,} · {size}/{got} = {pop:,}."
    wrong = [(pop - est, f"This is the estimate for those who {no}."), (F(est * size, size - got), f"Use the part who {yes}, {got}/{size}."),
             (F(est * got, size), f"This takes {got}/{size} of the estimate. The estimate is {got}/{size} of the total."), (est + size, "The sample is scaled up by a factor, not by adding.")]
    return answer(prompt, pop, why, wrong, sub="sample_estimates", tags=["data", "inference"], est=120)


# what y and x are; x in short, one and many; slopes, starting values and the largest x that are believable
_FITS = (("the height of a plant, in centimeters", "weeks after it was planted", "week", "weeks", ("1.2", "1.5", "1.8", "2.4", "2.5", "3.2", "3.5", "4.2"), (2, 12), 24),
         ("the cost of a taxi ride, in dollars", "miles of the ride", "mile", "miles", ("1.5", "1.8", "2.4", "2.5", "3.2", "3.5"), (3, 9), 30),
         ("the amount of water in a tank, in liters", "minutes after a pump was started", "minute", "minutes", ("2.4", "3.5", "4.5", "5.5", "6.4", "7.5"), (5, 30), 30),
         ("the total mass of a crate, in kilograms", "bottles in the crate", "bottle", "bottles", ("0.5", "0.8", "1.2", "1.5"), (2, 9), 24),
         ("the distance of a hiker from camp, in kilometers", "hours after noon", "hour", "hours", ("2.5", "3.2", "3.5", "4.2", "4.5"), (2, 12), 8))


@redraw
def ty_fit_context(rng, d):
    """Read or use a line of best fit that has a setting."""
    y_is, x_is, one, many, slopes, starts, most = rng.choice(_FITS)
    slope, start = F(rng.choice(slopes)), rng.randint(*starts)
    eq = f"y = {decimal(slope)}x + {start}"
    intro = f"A line of best fit for a set of data is {eq}, where y is {y_is}, and x is the number of {x_is}."
    if d == "easy":
        k = rng.randint(2, most // 2) * 2
        val = slope * k + start
        need(len(decimal(val)) <= 5)
        return answer(f"{intro} What value of y does the line predict when x = {k}?", val, f"Substitute x = {k}: y = {decimal(slope)} · {k} + {start} = {decimal(val)}.",
                      [(slope * k, f"Add {start} as well."), ((slope + start) * k, f"Multiply {k} by {decimal(slope)} only, and then add {start}."), (slope + start + k, f"Multiply {decimal(slope)} by {k}; do not add them.")],
                      sub="model_interpret", tags=["data", "scatterplot"], est=70, written=decimal(val) if val.denominator > 1 else None)
    if d == "medium":
        k = rng.randint(2, min(12, most))
        val = slope * k
        need(len(decimal(val)) <= 5 and val != start)
        return answer(f"{intro} According to the line, by how much does the predicted value of y increase when x increases by {k}?", val,
                      f"The slope says that y goes up by {decimal(slope)} for each additional {one}. For {k} more {many}: {k} · {decimal(slope)} = {decimal(val)}.",
                      [(val + start, f"This is the value of y at x = {k}. The increase does not include the starting value, {start}."), (slope, f"This is the increase for one {one}."), (start, "This is the value of y when x = 0.")],
                      sub="model_interpret", tags=["data", "scatterplot", "slope"], est=85, written=decimal(val) if val.denominator > 1 else None)
    k = rng.randint(2, most // 2) * 2
    y = slope * k + start
    off = F(rng.choice([v for v in range(-40, 41, 5) if v]), 10)
    seen = y + off
    need(seen > 0 and len(decimal(seen)) <= 5 and len(decimal(y)) <= 5)
    if rng.random() < 0.5:
        return answer(f"{intro} For what value of x does the line predict y = {decimal(y)}?", k, f"Set {decimal(slope)}x + {start} = {decimal(y)}. Then {decimal(slope)}x = {decimal(y - start)}, so x = {k}.",
                      [(y / slope, f"Subtract {start} before you divide."), ((y + start) / slope, f"Subtract {start} from both sides; do not add it."), (y - start, f"Divide by {decimal(slope)} as well.")],
                      sub="model_interpret", tags=["data", "scatterplot"], est=95)
    above = off > 0
    return answer(f"{intro} One data point is ({k}, {decimal(seen)}). How far {'above' if above else 'below'} the line, in units of y, is this point?", abs(off),
                  f"At x = {k} the line predicts {decimal(slope)} · {k} + {start} = {decimal(y)}. The point has y = {decimal(seen)}, so it is {decimal(max(y, seen))} − {decimal(min(y, seen))} = {decimal(abs(off))} {'above' if above else 'below'} the line.",
                  [(y, "This is the value the line predicts. Compare it with the data point."), (abs(seen - slope * k), f"The prediction includes the {start} that is added."), (seen - k, "Compare the point with the line at the same x, not y with x.")],
                  sub="model_interpret", tags=["data", "scatterplot", "residual"], est=105, written=decimal(abs(off)) if off.denominator > 1 else None)


# --------------------------------------------------------------------------- #
# the table
# --------------------------------------------------------------------------- #
T = typed_from
_YINT = swap((r"What is the y-intercept of the graph of (.+) in the xy-plane\?", r"What is the y-coordinate of the y-intercept of the graph of \1 in the xy-plane?"))
_PRICE = swap((r"What is the price per (\w+)\?", r"What is the price, in dollars, per \1?"))
_RESID = swap((r"How much greater or less is the actual y-value than the value predicted by the line at x = (\S+)\?",
               r"What is the actual y-value minus the y-value that the line predicts at x = \1?"))
_BALL = swap((r"If a sphere has a surface area of (\S+)π, what is its volume, in terms of π\?", r"A certain sphere has a surface area of \1π. What is its volume, in terms of π?"))
_ONE = lambda word: (lambda prompt, key: not re.search(rf"\b1 ({word})s\b", prompt))    # noqa: E731  "1 cups"
_WHOLE = lambda prompt, key: key.denominator == 1    # noqa: E731
_COUNTED = lambda prompt, key: not re.search(r"population of \d+ (users|views|subscribers)", prompt)    # noqa: E731
_JAR = swap((r"How many (bacteria|cells|fruit flies) in a \w+ are there", r"How many \1 are there"))
_AS_DECIMALS = lambda why: re.sub(r"\b\d+/\d+\b", lambda h: decimal(F(h.group())) or h.group(), why)    # noqa: E731


def _to_the_cent(prompt, key):
    """The amount comes out in whole cents, so the key is exact and not rounded."""
    price, *percents = [F(n) for n in re.findall(r"\d+(?:\.\d+)?", prompt)]
    for i, p in enumerate(percents):
        price *= (100 + p if "tax" in prompt and i else 100 - p) / F(100)
    return price == key

FAMILIES = {
    "linear_equations": {
        "easy": [T(m.le_distribute), T(m.le_rate_word, keep=_ONE("minute|hour|page")), T(m.le_intercepts, _YINT), T(m.le_fraction_eq)],
        "medium": [T(m.le_both_sides), T(m.le_slope_points), T(m.le_expression_value), T(m.le_intercepts)],
        "hard": [T(m.le_parallel_perp), T(m.le_expression_value), T(m.le_point_on_line), T(m.le_intercepts)],
    },
    "linear_inequalities": {
        "easy": [T(m.li_extreme_integer), T(m.li_word_max), ty_one_integer],
        "medium": [T(m.li_extreme_integer), T(m.li_word_max), T(m.li_compound), ty_one_integer],
        "hard": [T(m.li_extreme_integer), T(m.li_word_max), T(m.li_interpret)],
    },
    "systems_of_equations": {
        "easy": [T(m.sys_substitution), T(m.sys_word), T(m.sys_rate_word)],
        "medium": [T(m.sys_solve), T(m.sys_word), T(m.sys_dependent), T(m.sys_rate_word)],
        "hard": [T(m.sys_solve), T(m.sys_word), T(m.sys_solution_count), T(m.sys_dependent), T(m.sys_rate_word)],
    },
    "word_problems": {
        "easy": [T(x.wp_two_numbers), T(x.wp_consecutive), T(x.wp_rate_time), T(x.wp_age_money), T(x.wp_meeting)],
        "medium": [T(x.wp_fee_rate), T(x.wp_consecutive), T(x.wp_rate_time), T(x.wp_age_money), T(x.wp_meeting)],
        "hard": [T(x.wp_fee_rate), T(x.wp_consecutive), T(x.wp_rate_time), T(x.wp_age_money), T(x.wp_meeting)],
    },
    "absolute_value": {
        "easy": [T(x.ab_solve), T(x.ab_vertex), T(x.ab_distance_form)],
        "medium": [T(x.ab_evaluate), T(x.ab_model, keep=_ONE("gram|millimeter|degree|milliliter")), T(x.ab_vertex)],
        "hard": [T(x.ab_solve), T(x.ab_evaluate), T(x.ab_inequality), T(x.ab_vertex)],
    },
    "functions": {
        "easy": [T(m.fn_table), T(m.fn_undefined), T(m.fn_graph_point), T(m.fn_solve_input)],
        "medium": [T(m.fn_table), T(m.fn_compose_transform), T(m.fn_rate_of_change), T(m.fn_solve_input)],
        "hard": [T(m.fn_solve_input), T(m.fn_compose_transform), T(m.fn_rate_of_change), T(m.fn_graph_point)],
    },
    "quadratics": {
        "easy": [T(m.q_vertex), T(m.q_square_root), T(m.q_intercepts), ty_one_root],
        "medium": [T(m.q_roots), T(m.q_word), T(m.q_intercepts), T(m.q_square_root), ty_one_root],
        "hard": [T(m.q_roots), T(m.q_discriminant), T(m.q_projectile), T(m.q_complete_square), T(m.q_word), ty_one_root],
    },
    "exponents_radicals": {
        "easy": [T(m.ex_solve_exponential), T(m.ex_radical_ops), ty_power_rule],
        "medium": [T(m.ex_solve_exponential), ty_power_rule],
        "hard": [T(m.ex_radicals), T(m.ex_exp_expressions), ty_power_rule],
    },
    "polynomials": {
        "easy": [T(m.poly_expand), T(m.poly_evaluate), ty_poly_combine],
        "medium": [T(m.poly_evaluate), T(m.poly_zeros), ty_poly_combine],
        "hard": [T(m.poly_evaluate), T(m.poly_product_coeff), T(m.poly_divide), ty_poly_combine],
    },
    "nonlinear_equations": {
        "easy": [T(g.ne_rational), T(g.ne_radical), ty_square_isolated],
        "medium": [T(g.ne_rational, keep=lambda prompt, key: "+ 0" not in prompt), T(g.ne_system), ty_square_isolated],
        "hard": [T(g.ne_rational), T(g.ne_quartic), ty_one_meeting, ty_extraneous],
    },
    "exponential": {
        "easy": [T(x.ex_value, _JAR, keep=_COUNTED), T(x.ex_periods, keep=_COUNTED), ty_growth_rate],
        "medium": [T(x.ex_value, keep=_COUNTED), T(x.ex_periods), ty_growth_constant, ty_growth_periods],
        "hard": [ty_growth_exponent, ty_growth_constant],
    },
    "ratios_percentages_units": {
        "easy": [T(m.rp_percent_of), T(m.rp_ratio), T(m.rp_units), T(m.rp_tax_tip, tell=_AS_DECIMALS), T(m.rp_best_deal, _PRICE)],
        "medium": [T(m.rp_percent_of), T(m.rp_percent_change), T(m.rp_ratio), T(m.rp_units), T(m.rp_tax_tip)],
        "hard": [T(m.rp_percent_of, keep=_to_the_cent), T(m.rp_percent_change), T(m.rp_ratio), T(m.rp_tax_tip, keep=_to_the_cent, tell=_AS_DECIMALS), T(m.rp_best_deal)],
    },
    "proportions": {
        "easy": [T(m.pr_recipe, keep=_ONE("cup")), T(m.pr_shadow), T(m.pr_fuel), T(m.pr_similar)],
        "medium": [T(m.pr_similar), T(m.pr_inverse), T(m.pr_shadow), T(m.pr_fuel)],
        "hard": [T(m.pr_inverse), T(m.pr_similar), T(m.pr_recipe), T(m.pr_shadow), T(m.pr_fuel)],
    },
    "data_analysis": {
        "easy": [ty_table_compare, ty_bar_compare, T(m.da_mean_from_table)],
        "medium": [ty_table_percent, ty_table_mean, T(m.da_mean_from_table, keep=_WHOLE)],
        "hard": [ty_table_percent, ty_table_mean, T(m.da_read)],
    },
    "statistics": {
        "easy": [T(m.st_spread), T(m.st_missing_value), T(m.st_change_effect), ty_mean_table],
        "medium": [T(m.st_missing_value), T(m.st_frequency_table), ty_mean_table],
        "hard": [T(m.st_change_effect), T(m.st_outlier_effect), ty_mean_table],
    },
    "probability": {
        "easy": [T(m.pb_single), T(m.pb_compound), T(m.pb_table)],
        "medium": [T(m.pb_single), T(m.pb_compound), T(m.pb_expected), T(m.pb_table), T(m.pb_geometric)],
        "hard": [T(m.pb_single), T(m.pb_compound), T(m.pb_table)],
    },
    "two_way_tables": {
        "easy": [T(x.tw_count), T(x.tw_relative_freq), ty_two_way],
        "medium": [T(x.tw_count), T(x.tw_relative_freq), ty_two_way],
        "hard": [T(x.tw_count), T(x.tw_probability), ty_two_way],
    },
    "scatterplots": {
        "easy": [T(x.sp_predict), T(x.sp_line_from_points), ty_fit_context],
        "medium": [T(x.sp_residual, _RESID), ty_fit_context],
        "hard": [T(x.sp_predict), T(x.sp_line_from_points), ty_fit_context],
    },
    "statistical_inference": {"easy": [ty_sample, ty_sample_percent], "medium": [ty_sample, ty_sample_percent, ty_sample_total], "hard": [ty_sample, ty_sample_total]},
    "area_volume": {
        "easy": [T(m.av_perimeter), T(m.av_volume), T(m.av_composite), T(m.av_composite_shapes), T(m.av_solids)],
        "medium": [T(m.av_perimeter), T(m.av_volume), T(m.av_composite), T(m.av_composite_shapes), T(m.av_solids)],
        "hard": [T(m.av_perimeter), T(m.av_volume), T(m.av_composite_shapes), T(m.av_solids, _BALL)],
    },
    "circles": {
        "easy": [T(m.ci_basic), T(m.ci_reverse), T(m.ci_arc_sector), T(m.ci_tangent)],
        "medium": [T(m.ci_reverse), T(m.ci_arc_sector), T(m.ci_equation), T(m.ci_tangent), T(m.ci_inscribed_angle)],
        "hard": [T(m.ci_equation), T(m.ci_reverse), T(m.ci_arc_sector), T(m.ci_tangent)],
    },
    "right_triangles": {
        "easy": [T(m.rt_pythagorean), T(m.rt_area_perimeter), T(m.rt_similar), T(m.rt_diagonal)],
        "medium": [T(m.rt_pythagorean), T(m.rt_area_perimeter), T(m.rt_similar), T(m.rt_diagonal)],
        "hard": [T(m.rt_pythagorean), T(m.rt_similar), T(m.rt_diagonal)],
    },
    "trigonometry": {
        "easy": [T(m.tr_ratio), T(m.tr_complementary), T(m.tr_word)],
        "medium": [T(m.tr_find_side), T(m.tr_complementary), T(m.tr_word)],
        "hard": [T(m.tr_find_side), T(m.tr_inverse_word), T(m.tr_identity)],
    },
    "angles_polygons": {
        "easy": [T(a.ap_triangle), T(a.ap_pairs), T(a.ap_angle_chase)],
        "medium": [T(a.ap_transversal), T(a.ap_triangle), T(a.ap_pairs), T(a.ap_angle_chase)],
        "hard": [T(a.ap_transversal), T(a.ap_triangle), T(a.ap_polygon), T(a.ap_pairs), T(a.ap_angle_chase)],
    },
}
