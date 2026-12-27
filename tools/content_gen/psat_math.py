"""Math families that only one of the two PSATs uses, or uses under another skill.

* The PSAT/NMSQT asks for estimates from a sample, but not for a margin of error and not what a
  study's design lets one conclude: those are SAT only (docs/fact-checks/v320-psat.md). A skill
  of three lessons cannot be made of the estimates alone, so they are among its Statistics
  questions: ``ps_count`` (a count in the population) and ``ps_mean`` (a total or a mean).
* The PSAT 8/9 has a line and a parabola, but no rational or radical equation, so ``ne_system``
  is among its Quadratics questions.
"""
from __future__ import annotations

from .ap_core import F, Degenerate, by_rank, retrying, text
from .gaps_gen import ne_system
from .util import spr

_GROUPS = [("a school", "students", "play a team sport"), ("a town", "households", "have a garden"),
           ("a factory", "workers", "take the bus to work"), ("a library", "members", "borrowed a book last month"),
           ("a camp", "campers", "have been there before"), ("a college", "students", "work part time"),
           ("a company", "employees", "bring lunch from home"), ("a county", "farms", "keep chickens")]
_CHOICES = [("a school", "students", "how they get to school", ("ride the bus", "come by car", "walk or cycle")),
            ("a town", "households", "which pet they keep", ("have a dog", "have a cat but no dog", "have neither")),
            ("a gym", "members", "when they come most often", ("come in the morning", "come in the afternoon", "come in the evening")),
            ("a theater", "subscribers", "what they like best", ("prefer comedies", "prefer musicals", "prefer dramas"))]
_THINGS = [("crates of oranges", "crate", "kilograms", (12, 24)), ("bags of sand", "bag", "pounds", (30, 60)),
           ("sacks of rice", "sack", "pounds", (20, 50)), ("rolls of cable", "roll", "meters", (40, 90)),
           ("boxes of tiles", "box", "pounds", (18, 45)), ("jars of honey", "jar", "ounces", (11, 25))]
commas = lambda v: f"{int(v):,}"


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
    chosen = by_rank(rng, fmt(right), list(options.items())) if apart else rng.sample(list(options.items()), 3)
    if any(abs(F(option.replace(",", "")) / F(right) - 1) < apart for option, _ in chosen):
        raise Degenerate("a filler is about right")
    if most and any(F(option.replace(",", "")) > most for option, _ in chosen):
        raise Degenerate("a count above the whole")
    return text(rng, prompt, fmt(right), chosen, sub="sample_estimates", tags=["statistics", "sample"], why=why)


@retrying
def ps_count(rng, d, typed=False):
    """From a count in a random sample to a count in the population."""
    if d == "medium":
        place, who, what, does = rng.choice(_CHOICES)
        n = rng.choice([60, 80, 90, 120, 150])
        a, b = rng.randint(12, n // 2 - 4), rng.randint(9, n // 2 - 6)
        c, k = n - a - b, rng.choice([8, 12, 15, 20, 25])
        val = c * k
        if len({a, b, c}) < 3:
            raise Degenerate("two answers equally common")
        why = f"In the sample, {n} − {a} − {b} = {c} {does[2]}. The population is {k} times the sample, so about {c} × {k} = {val:,}."
        prompt = (f"In a random sample of {n} of the {n * k:,} {who} of {place}, {a} {does[0]}, {b} {does[1]}, and the rest "
                  f"{does[2]}. Based on the sample, about how many of all the {who} {does[2]}?")
        if typed:
            return spr(prompt, val, subskill="sample_estimates", explanation=why, tags=["statistics", "sample"])
        return _ask(rng, prompt, val,
                   [(c, "That is the count in the sample; scale it up to the population."), (a * k, f"That is the estimate for those who {does[0]}."),
                    (b * k, f"That is the estimate for those who {does[1]}."), ((a + b) * k, "That is the estimate for the first two groups together.")],
                   fmt=commas, most=n * k, why=why)
    place, who, does = rng.choice(_GROUPS)
    n = rng.choice([40, 50, 80, 120, 150, 200])
    k = rng.choice([v for v in range(8, n - 7) if (d == "hard" or v * 20 % n == 0) and v * 2 != n])
    times = rng.choice([6, 8, 12, 15, 20, 24, 30])
    N, val = n * times, k * times
    if d == "easy":
        return _ask(rng, f"In a random sample of {n} {who} of {place}, {k} {does}. The {place.split()[-1]} has {N:,} {who} in all. "
                        f"Based on the sample, about how many of them {does}?", val,
                   [(k, "That is the count in the sample; scale it up to the population."), (N - val, "That is the estimate for those who do not."),
                    (N - n, "That is how many were not in the sample."), (N // k, "Multiply the population by the share of the sample; do not divide by the count."),
                    (val // 2, "Check the share: the count over the size of the sample.")],
                   fmt=commas, most=N,
                   why=f"{k}/{n} of {N:,} is {val:,}.")
    prompt = (f"A random sample of {n} {who} was used to estimate that about {val:,} of the {N:,} {who} of {place} {does}. "
              f"How many of the {who} in the sample {does}?")
    why = f"The population is {N:,} ÷ {n} = {times} times the sample, so {val:,} ÷ {times} = {k} in the sample."
    if typed:
        return spr(prompt, k, subskill="sample_estimates", explanation=why, tags=["statistics", "sample"])
    return _ask(rng, prompt, k,
               [(n - k, "That is how many in the sample do not."), (F(val, n), "Divide the estimate by how many times larger the population is, not by the size of the sample."),
                (times, "That is how many times larger the population is than the sample."), (k + times, "Divide; do not add the two results.")],
                   fmt=lambda v: f"{float(v):g}", why=why, most=n)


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
        why = f"The samples hold {n1} × {m1} + {n2} × {m2} = {n1 * m1 + n2 * m2} {unit} in {n1 + n2}, a mean of {float(mean):g}."
        if typed:
            return spr(prompt, float(mean), subskill="sample_estimates", explanation=why, tags=["statistics", "sample"])
        return _ask(rng, prompt, mean,
                   [(F(m1 + m2, 2), "The samples differ in size, so the larger one counts for more."),
                    (F(n1 * m2 + n2 * m1, n1 + n2), "Each mean goes with the size of its own sample."),
                    (m1, "That leaves out the second sample."), (m2, "That leaves out the first sample.")],
                   fmt=lambda v: f"{float(v):g}", why=why, apart=0)
    n, times, mean = rng.choice([20, 25, 40, 50]), rng.choice([10, 12, 15, 20, 30]), rng.randint(lo, hi)
    N, val = n * times, n * times * mean
    if d == "easy":
        return _ask(rng, f"A random sample of {things} from a shipment has a mean of {mean} {unit} per {one}. The shipment holds "
                        f"{N:,} in all. Based on the sample, about how many {unit} is that in total?", val,
                   [(N + mean, "Multiply the mean by the number in the shipment."), (F(N, mean), "Multiply by the mean; do not divide by it."),
                    (N, f"That is the number in the shipment, not the {unit}."), (val // 2, "Use the whole mean.")],
                   fmt=lambda v: f"{float(v):,.0f}",
                   why=f"{N:,} × {mean} = {val:,}.")
    return _ask(rng, f"In a random sample of {n} {things}, the total was {n * mean:,} {unit}. The shipment holds {N:,} in all. Based on "
                    f"the sample, about how many {unit} is the whole shipment?", val,
               [(n * mean * n, "Divide by the size of the sample first, to find the mean of one."), (n * mean + N, "Scale the sample up; do not add."),
                (N * mean // 2, "Check the mean: the total of the sample divided by its size."), (n * mean * 2, "The shipment is more than twice the size of the sample.")],
                   fmt=commas,
               why=f"The mean is {n * mean:,} ÷ {n} = {mean} {unit}, and {N:,} × {mean} = {val:,}.")


def ps_gridin(rng, d):
    """The same questions with the answer typed in, from medium up: a count, or a mean."""
    if d == "hard" and rng.random() < 0.5:
        return ps_mean(rng, d, typed=True)
    return ps_count(rng, d, typed=True)


ps_gridin.sat_only = True          # a typed answer, as the mark is used in math_gen


# exam -> skill -> level -> families added to those of the skill
EXTRA = {
    "psat": {"statistics": {"easy": [ps_count, ps_mean], "medium": [ps_count, ps_mean, ps_gridin],
                            "hard": [ps_count, ps_mean, ps_gridin]}},
    "psat89": {"quadratics": {"easy": [ne_system], "medium": [ne_system]}},
}
