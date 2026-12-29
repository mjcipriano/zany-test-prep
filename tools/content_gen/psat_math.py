"""Math families that only one of the two PSATs uses, or uses under another skill.

* The PSAT/NMSQT asks for estimates from a sample, but not what a study's design lets one conclude:
  that is SAT only (docs/fact-checks/v320-psat.md). A skill of three lessons cannot be made of the
  estimates alone, so they are among its Statistics questions: ``ps_count`` (a count in the
  population) and ``ps_mean`` (a total or a mean).
* The reading of a margin of error is among them too (``ps_margin`` for a mean, ``si_margin`` for a
  percent). College Board's papers disagree here: the framework gives it to the SAT alone, but Skills
  Insight (July 2026) and the official PSAT/NMSQT practice tests 1 and 3 have it. That a larger sample
  has a smaller margin stays with the SAT.
* The PSAT 8/9 has a line and a parabola, but no rational or radical equation, so ``ne_system``
  is among its Quadratics questions.
* The PSAT 8/9 has formulas to solve for one of their letters (``pl_formula``), without a letter in a
  denominator.
* Both ask for the solutions of a quadratic that does not factor (``qs_solve``).
"""
from __future__ import annotations

from .ap_core import F, Degenerate, by_rank, retrying, text
from .gaps_gen import ne_system, si_margin
from .util import spr

_GROUPS = [("students", "at a school", "play a team sport"), ("households", "in a town", "have a garden"),
           ("workers", "at a factory", "take the bus to work"), ("members", "of a library", "borrowed a book last month"),
           ("campers", "at a camp", "have been there before"), ("students", "at a college", "work part time"),
           ("employees", "of a company", "bring lunch from home"), ("farms", "in a county", "keep chickens")]
_CHOICES = [("students", "at a school", ("ride the bus", "come by car", "walk or cycle")),
            ("households", "in a town", ("have a dog", "have a cat but no dog", "have neither")),
            ("members", "of a gym", ("come in the morning", "come in the afternoon", "come in the evening")),
            ("subscribers", "to a magazine", ("read it in print", "read it on a phone", "read it on a computer"))]
_THINGS = [("crates of oranges", "crate", "kilograms", (12, 24)), ("bags of sand", "bag", "pounds", (30, 60)),
           ("sacks of rice", "sack", "pounds", (20, 50)), ("rolls of cable", "roll", "meters", (40, 90)),
           ("boxes of tiles", "box", "pounds", (18, 45)), ("jars of honey", "jar", "ounces", (11, 25))]
commas = lambda v: f"{int(v):,}"


def _placed(rng, right, own):
    """Three of the family's own wrong answers, with the right one in a place drawn from those they
    allow; None now and then, when that place would nearly always be the same."""
    below, above = [[o for o in own if (F(o[0].replace(",", "")) < right) is low] for low in (True, False)]
    places = [k for k in range(4) if k <= len(below) and 3 - k <= len(above)]
    if not places or len(places) == 1 and rng.random() < 0.6:
        return None
    k = rng.choice(places)
    return rng.sample(below, k) + rng.sample(above, 3 - k)


def _ask(rng, prompt, right, wrong, *, fmt, why, apart=0.15, most=None):
    """Options as text, with the right one as often the smallest as the largest (``by_rank``). An
    "about how many" question has no wrong option close enough to be about right (``apart``),
    and no count is above the number there is to count (``most``). With ``apart=0`` only the
    family's own wrong answers are used."""
    options = {}
    for value, note in wrong:
        if value > 0 and fmt(value) != fmt(right) and abs(value / F(right) - 1) >= apart:
            options.setdefault(fmt(value), note)
    if len(options) < 3:
        raise Degenerate("two wrong options are equal, or one is about right")
    chosen = _placed(rng, right, list(options.items())) or by_rank(rng, fmt(right), list(options.items())) if apart else rng.sample(list(options.items()), 3)
    if any(abs(F(option.replace(",", "")) / F(right) - 1) < apart for option, _ in chosen):
        raise Degenerate("a filler is about right")
    if most and any(F(option.replace(",", "")) > most for option, _ in chosen):
        raise Degenerate("a count above the whole")
    return text(rng, prompt, fmt(right), chosen, sub="sample_estimates", tags=["statistics", "sample"], why=why)


def _typed(prompt, value, wrong, why):
    """The question with a typed answer, and the notes for the wrong answers it can meet."""
    out = {}
    for v, note in wrong:
        if v != value:
            out.setdefault(int(v) if F(v).denominator == 1 else float(v), note)
    return spr(prompt, value, subskill="sample_estimates", explanation=why, tags=["statistics", "sample"], mistakes=list(out.items())[:4])


@retrying
def ps_count(rng, d, typed=False):
    """From a count in a random sample to a count in the population."""
    scale = "This is the count in the sample. Scale it up to the population."
    if d == "medium":
        who, place, does = rng.choice(_CHOICES)
        n = rng.choice([60, 80, 90, 120, 150])
        a, b = rng.randint(12, n // 2 - 4), rng.randint(9, n // 2 - 6)
        c, k = n - a - b, rng.choice([8, 12, 15, 20, 25])
        val = c * k
        if len({a, b, c}) < 3:
            raise Degenerate("two answers equally common")
        why = f"In the sample, {n} − {a} − {b} = {c} {does[2]}. The population is {k} times as large as the sample, so {c} × {k} = {val:,}."
        prompt = f"In a random sample of {n} of the {n * k:,} {who} {place}, {a} {does[0]}, {b} {does[1]}, and the rest {does[2]}. Based on the sample, "
        wrong = [(c, scale), (a * k, f"This is the estimate for those who {does[0]}."), (b * k, f"This is the estimate for those who {does[1]}."),
                 ((a + b) * k, "This is the estimate for the first two groups together."), (n * k - c, "This only takes the count in the sample away from the population.")]
        if typed:
            return _typed(prompt + f"how many of all the {who} would be expected to {does[2]}?", val, wrong, why)
        return _ask(rng, prompt + f"about how many of all the {who} {does[2]}?", val, wrong, fmt=commas, most=n * k, why=why)
    who, place, does = rng.choice(_GROUPS)
    n = rng.choice([40, 50, 80, 120, 150, 200])
    k = rng.choice([v for v in range(8, n - 7) if (d == "hard" or v * 20 % n == 0) and v * 2 != n])
    times = rng.choice([6, 8, 12, 15, 20, 24, 30])
    N, val = n * times, k * times
    if d == "easy":
        return _ask(rng, f"In a random sample of {n} {who} {place}, {k} {does}. The {place.split()[-1]} has {N:,} {who} in all. "
                         f"Based on the sample, about how many of them {does}?", val,
                    [(k, scale), (N - val, "This is the estimate for those who do not."), (N - k, "This only takes the count in the sample away from the population."),
                     (F(N * k, 100), f"This takes {k}% of the population. But {k} is a count out of {n}, not out of 100."),
                     (N - n, "This is how many were not in the sample."), (times, "This is how many times as large as the sample the population is.")],
                    fmt=commas, most=N, why=f"The population is {N:,} ÷ {n} = {times} times as large as the sample, and {k} × {times} = {val:,}.")
    prompt = (f"A random sample of {n} {who} was used to estimate that about {val:,} of the {N:,} {who} {place} {does}. "
              f"How many of the {who} in the sample {does}?")
    why = f"The population is {N:,} ÷ {n} = {times} times as large as the sample, so {val:,} ÷ {times} = {k} in the sample."
    wrong = [(n - k, "This is how many in the sample do not."), (times, "This is how many times as large as the sample the population is."),
             (F(val * 100, N), f"This is the percent of the {who}, not the number of them in a sample of {n}."),
             (F(val, n), f"Divide {val:,} by the {times} that the population is larger by, not by the size of the sample."),
             (F(N - val, n), f"Divide by {times}, and use the {val:,} who do, not the {N - val:,} who do not.")]
    wrong = [(v, note) for v, note in wrong if F(v).denominator == 1 and v != k]          # a count is a whole number
    if typed:
        return _typed(prompt, k, wrong, why)
    return _ask(rng, prompt, k, wrong, fmt=commas, why=why, most=n)


@retrying
def ps_mean(rng, d, typed=False):
    """From the mean of a random sample to a total or a mean of the population."""
    things, one, unit, (lo, hi) = rng.choice(_THINGS)
    if d == "hard":
        n1, n2 = rng.sample([20, 30, 40, 50, 60, 80], 2)
        m1, m2 = rng.sample(range(lo, hi + 1), 2)
        mean = F(n1 * m1 + n2 * m2, n1 + n2)
        if (mean * 10).denominator != 1 or mean * 2 == m1 + m2:
            raise Degenerate("a mean of many decimals, or the plain average of the two")
        prompt = (f"Two random samples were taken from a large shipment of {things}. The first {n1} had a mean of {m1} {unit} and "
                  f"the other {n2} had a mean of {m2} {unit}. Based on both samples together, what is the best estimate of the mean "
                  f"for the shipment, in {unit}?")
        why = f"The two samples hold {n1} × {m1} + {n2} × {m2} = {n1 * m1 + n2 * m2:,} {unit} in {n1 + n2} {things}, a mean of {n1 * m1 + n2 * m2:,} ÷ {n1 + n2} = {float(mean):g}."
        wrong = [(F(m1 + m2, 2), "This is halfway between the two means. The larger sample counts for more."),
                 (F(n1 * m2 + n2 * m1, n1 + n2), "Multiply each mean by the size of its own sample, not of the other one."),
                 (m1, "This leaves out the second sample."), (m2, "This leaves out the first sample.")]
        if typed:
            return _typed(prompt, float(mean) if mean.denominator > 1 else int(mean), [(v, note) for v, note in wrong if (F(v) * 100).denominator == 1], why)
        return _ask(rng, prompt, mean, wrong,
                   fmt=lambda v: f"{float(v):g}", why=why, apart=0)
    n, times, mean = rng.choice([20, 30, 40, 50, 60, 80]), rng.choice([10, 12, 15, 20, 30]), rng.randint(lo, hi)
    N, val = n * times, n * times * mean
    whole = lambda v: f"{float(v):,.0f}"
    if d == "easy":
        return _ask(rng, f"A random sample of {n} {things} from a shipment has a mean of {mean} {unit} per {one}. The shipment holds "
                         f"{N:,} {things} in all. Based on the sample, about how many {unit} is that in total?", val,
                    [(n * mean, f"This is the total for the {n} in the sample, not for the whole shipment."), (N + mean, "Multiply the mean by the number in the shipment. Do not add it."),
                     (N, f"This is the number in the shipment, not the {unit}."), (F(N, mean), "Multiply by the mean. Do not divide by it."),
                     (N * n, f"Multiply the {N:,} by the mean, not by the size of the sample.")],
                    fmt=whole, why=f"There are {N:,}, with about {mean} {unit} in each: {N:,} × {mean} = {val:,}.")
    return _ask(rng, f"In a random sample of {n} {things}, the total was {n * mean:,} {unit}. The shipment holds {N:,} {things} in all. Based on "
                     f"the sample, about how many {unit} is the whole shipment?", val,
                [(n * mean * n, f"The total is {n * mean:,} for {n} of them. The shipment holds {N:,}, not {n} times {n}."), (n * mean + N, "Scale the sample up. Do not add the number in the shipment."),
                 (n * mean * N, f"The {n * mean:,} {unit} are the total of the sample, not the mean. Divide by {n} first."), (N * n, f"Multiply the {N:,} by the mean, not by the size of the sample.")],
                fmt=commas, why=f"The mean is {n * mean:,} ÷ {n} = {mean} {unit}, and {N:,} × {mean} = {val:,}.")


def ps_gridin(rng, d):
    """The same questions with the answer typed in, from medium up: a count, or a mean."""
    if d == "hard" and rng.random() < 0.5:
        return ps_mean(rng, d, typed=True)
    return ps_count(rng, d, typed=True)


ps_gridin.sat_only = True          # a typed answer, as the mark is used in math_gen


@retrying
def ps_margin(rng, d):
    """What a sample mean and its margin of error say about the mean of the whole."""
    things, one, unit, (lo, hi) = rng.choice(_THINGS)
    n, ten = rng.choice([40, 50, 60, 80, 100]), rng.randint(lo * 10, hi * 10)
    off = rng.choice([v for v in range(2, 10) if v % 10])
    show = lambda tenths: f"{tenths / 10:g}"
    low, high = ten - off, ten + off
    base = (f"The mean of a random sample of {n} {things} from a large shipment is {show(ten)} {unit} per {one}, with a margin of "
            f"error of {show(off)} {unit}.")
    why = f"The mean of the whole shipment is plausibly within {show(off)} of {show(ten)}: from {show(low)} to {show(high)}."
    tags = dict(sub="margin_of_error", tags=["statistics", "margin-of-error"], why=why)
    if d == "easy":
        return text(rng, f"{base} Which range is most plausible for the mean of the whole shipment, in {unit}?",
                    f"From {show(low)} to {show(high)}",
                    rng.sample([(f"From {show(ten)} to {show(high)}", "The margin goes to both sides of the estimate."),
                                (f"From {show(low)} to {show(ten)}", "The margin goes to both sides of the estimate."),
                                (f"From {show(ten)} to {show(ten + 2 * off)}", "The margin goes to both sides of the estimate."),
                                (f"From {show(ten - 2 * off)} to {show(ten)}", "The margin goes to both sides of the estimate.")], 3), **tags)
    if d == "medium":
        right, under = rng.choice([v for v in range(low + 1, high) if v != ten]), rng.randint(0, 3)
        wrong = rng.sample(range(low - 2 * off, low - 1), under) + rng.sample(range(high + 2, high + 2 * off + 1), 3 - under)
        options = [(show(v), f"This is more than {show(off)} away from {show(ten)}.") for v in wrong]
        return text(rng, f"{base} Which of these is a plausible value for the mean of the whole shipment, in {unit}?", show(right),
                    options, **tags)
    return text(rng, f"{base} Which conclusion about the whole shipment is most appropriate?",
                f"Its mean is plausibly between {show(low)} and {show(high)} {unit}.",
                [(f"Every {one} in it holds between {show(low)} and {show(high)} {unit}.", f"The margin is about the mean, not about each {one}."),
                 (f"Its mean cannot be below {show(low)} or above {show(high)} {unit}.", "Such a mean is unlikely, not impossible."),
                 (f"Its mean is exactly {show(ten)} {unit}, as in the sample.", "The mean of a sample is an estimate.")], **tags)


@retrying
def qs_solve(rng, d):
    """The solutions of a quadratic that does not factor over the integers, root and all."""
    squarefree = lambda v: v > 1 and all(v % (k * k) for k in range(2, int(v ** 0.5) + 1))
    term = lambda v, x: "" if not v else f" {'+' if v > 0 else '−'} {'' if abs(v) == 1 and x else abs(v)}{x}"
    neg = lambda v: f"−{-v}" if v < 0 else f"{v}"
    if d == "hard":
        a, b, c = rng.randint(1, 3), rng.choice([v for v in range(-9, 10) if v % 2]), rng.choice([v for v in range(-7, 8) if v])
        k, slip = b * b - 4 * a * c, b * b + 4 * a * c
        if not squarefree(k) or slip < 2 or int(slip ** 0.5) ** 2 == slip:
            raise Degenerate("rational solutions, a root that can be simplified, or a slip that shows")
        equation = f"{a if a > 1 else ''}x²{term(b, 'x')}{term(c, '')} = 0"
        roots = lambda b, k: f"x = ({neg(-b)} ± √{k})/{2 * a}"
        sign, under = "The formula begins with −b.", "Under the root is b² − 4ac."
        right, wrong = roots(b, k), [(roots(-b, k), sign), (roots(b, slip), under), (roots(-b, slip), f"{sign} {under}")]
        why = f"By the quadratic formula, b² − 4ac = {b * b} − 4·{a}·{f'({neg(c)})' if c < 0 else c} = {k}, so {right}."
    else:
        h, k = rng.choice([v for v in range(-7, 8) if v]), rng.choice([2, 3, 5, 6, 7, 10, 11, 13, 14, 15, 17, 19])
        c = h * h - k                                             # (x − h)² = k
        slip = abs(h * h + c)
        if not c or slip < 2 or slip == k or int(slip ** 0.5) ** 2 == slip:
            raise Degenerate("no constant term, or a slip that shows")
        roots = lambda h, k: f"x = {neg(h)} ± √{k}"
        equation, right = f"x²{term(-2 * h, 'x')}{term(c, '')} = 0", roots(h, k)
        sign, under = f"The square is (x{term(-h, '')})², so x = {neg(h)} plus or minus the root.", f"Move {neg(c)} across with the opposite sign, then add {h * h}."
        wrong = [(roots(-h, k), sign), (roots(h, slip), under), (roots(-h, slip), f"{sign} {under}")]
        why = f"Complete the square: x²{term(-2 * h, 'x')} + {h * h} = {k}, so (x{term(-h, '')})² = {k} and {right}."
    return text(rng, f"What are the solutions to {equation}?", right, wrong, sub="roots", tags=["quadratics", "formula"], why=why)


_LETTERS = ["dgm", "hkn", "prt", "tuv", "wab", "qrs", "bcf", "ngh"]


@retrying
def pl_formula(rng, d):
    """A formula solved for one of its letters."""
    p, q, r = rng.choice(_LETTERS)
    if rng.random() < 0.5:
        q, r = r, q
    a, b = rng.randint(3, 9), rng.randint(2, 9)
    kind = rng.choice({"easy": ("product", "sum"), "medium": ("bracket", "line"), "hard": ("line", "over")}[d])
    if kind == "product":
        a = rng.randint(6, 48)
        rule, right = f"{p} = {a}{q}{r}", f"{r} = {p}/({a}{q})"
        wrong = [(f"{r} = {a}{q}/{p}", "This is the reciprocal."), (f"{r} = {a}{p}{q}", "Divide by what multiplies the letter; do not multiply."),
                 (f"{r} = {p} − {a}{q}", f"{r} is multiplied by {a}{q}, so divide; do not subtract."), (f"{r} = {p}{q}/{a}", f"Divide by {q} too.")]
        why = f"Divide both sides by {a}{q}: {right}."
    elif kind == "sum":
        a = rng.randint(6, 48)
        rule, right = f"{p} = {q} + {r} − {a}", f"{r} = {p} − {q} + {a}"
        wrong = [(f"{r} = {p} − {q} − {a}", f"To undo − {a}, add {a}."), (f"{r} = {p} + {q} + {a}", f"To undo + {q}, subtract {q}."),
                 (f"{r} = {p} + {q} − {a}", "Each term changes its sign when it moves across."), (f"{r} = {q} − {p} + {a}", f"{p} keeps its sign.")]
        why = f"Subtract {q} and add {a} on both sides: {right}."
    elif kind == "bracket":
        rule, right = f"{p} = {a}({q} + {r})", f"{r} = {p}/{a} − {q}"
        wrong = [(f"{r} = ({p} − {q})/{a}", f"Divide by {a} first; {q} is inside the parentheses."), (f"{r} = {p}/{a} + {q}", f"Subtract {q}; do not add it."),
                 (f"{r} = {p} − {a}{q}", f"This is {a}{r}. Divide by {a} as well."), (f"{r} = {a}{p} − {q}", f"Divide by {a}; do not multiply.")]
        why = f"Divide by {a}: {p}/{a} = {q} + {r}. Subtract {q}: {right}."
    elif kind == "line":
        rule, right = f"{a}{q} + {b}{r} = {p}", f"{r} = ({p} − {a}{q})/{b}"
        wrong = [(f"{r} = ({p} + {a}{q})/{b}", f"Subtract {a}{q}; do not add it."), (f"{r} = {p} − {a}{q}/{b}", f"Divide the whole right side by {b}."),
                 (f"{r} = ({p} − {b}{q})/{a}", f"{r} is multiplied by {b}, not by {a}."), (f"{r} = {b}({p} − {a}{q})", f"Divide by {b}; do not multiply.")]
        why = f"Subtract {a}{q}: {b}{r} = {p} − {a}{q}. Divide by {b}: {right}."
        if a == b:
            raise Degenerate("the two numbers are equal")
    else:
        rule, right = f"{p} = ({a}{r} + {q})/{b}", f"{r} = ({b}{p} − {q})/{a}"
        wrong = [(f"{r} = ({p} − {q})/{a}", f"Multiply both sides by {b} first."), (f"{r} = {b}({p} − {q})/{a}", f"Only {p} is multiplied by {b}."),
                 (f"{r} = ({b}{p} + {q})/{a}", f"Subtract {q}; do not add it."), (f"{r} = {a}({b}{p} − {q})", f"Divide by {a}; do not multiply.")]
        why = f"Multiply by {b}: {b}{p} = {a}{r} + {q}. Subtract {q} and divide by {a}: {right}."
        if a == b:
            raise Degenerate("the two numbers are equal")
    prompt = f"In the formula {rule}, the letters stand for positive numbers. Which equation gives {r} in terms of {' and '.join(sorted((p, q)))}?"
    return text(rng, prompt, right, rng.sample(wrong, 3), sub="multistep" if d == "hard" else "one_variable", tags=["linear", "formula"], why=why)


# exam -> skill -> level -> families added to those of the skill. A family named twice comes up twice as
# often: official practice tests ask for a margin of error, and for a quadratic that needs the formula,
# in two forms of three, and one family among a dozen would give a practice test one in ten.
EXTRA = {
    "psat": {"statistics": {"easy": [ps_count, ps_mean, si_margin, si_margin, ps_margin],
                            "medium": [ps_count, ps_mean, si_margin, si_margin, ps_margin, ps_margin, ps_gridin],
                            "hard": [ps_count, ps_mean, ps_margin, ps_margin, ps_gridin]},
             "quadratics": {"medium": [qs_solve, qs_solve], "hard": [qs_solve, qs_solve]}},
    "psat89": {"linear_equations": {"easy": [pl_formula], "medium": [pl_formula], "hard": [pl_formula]},
               "quadratics": {"easy": [ne_system], "medium": [ne_system, qs_solve, qs_solve], "hard": [qs_solve, qs_solve]}},
}
