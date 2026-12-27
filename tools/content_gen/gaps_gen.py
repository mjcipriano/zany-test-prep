"""Families that fill gaps in the SAT and ACT blueprints.

* ``nonlinear_equations`` — rational and radical equations, line–parabola
  systems, rational expressions (SAT Advanced Math; ACT algebra).
* ``statistical_inference`` — margin of error, estimating from a sample, what a
  study's design lets you conclude (SAT Problem-Solving & Data Analysis).
* ``matrices_vectors`` — matrix arithmetic, determinants and vectors (ACT
  Number & Quantity).

Text families bring four distractors so they work with the ACT's five choices.
"""
from __future__ import annotations

from .ap_core import F, coef, m, nz, num, pick, poly, sg, table_of, text
from .rw_gen import by_length
from .util import count, factor, plugged, shifted


# --------------------------------------------------------------------------- #
# nonlinear_equations
# --------------------------------------------------------------------------- #
def ne_rational(rng, d):
    """Solve rational equations (watching for extraneous roots)."""
    b = nz(rng, -6, 6)
    if d == "easy":
        c = nz(rng, -5, 5)
        q = nz(rng, -6, 6)
        a = c * q
        val = b + q
        return num(rng, f"What value of x satisfies {m(a)}/{factor(-b)} = {m(c)}?", val,
                   [(b - q, "Multiply both sides by the denominator, then solve; check the sign."), (q, "Add the shift back: x − b equals the quotient."),
                    (b, "That value makes the denominator zero."), (a * c + b, "Divide by c; do not multiply.")],
                   sub="rational_equations", tags=["rational-equation"],
                   why=f"{shifted(-b)} = ({m(a)})/({m(c)}) = {m(q)}, so x = {m(val)}.")
    if d == "medium":
        c = rng.choice([2, 3, 4, -2, -3])
        x = rng.choice([v for v in range(-8, 9) if v != b])
        a = c * (x - b) - x
        return num(rng, f"What value of x satisfies {factor(a)} / {factor(-b)} = {m(c)}?", x,
                   [(b, "That value makes the denominator zero."), (-x if x else 1, "Check the signs when collecting terms."),
                    (F(a + c * b, c + 1) if c != -1 else x + 2, "Subtract x from cx when collecting terms."), (a - c * b, "Divide by the coefficient of x.")],
                   sub="rational_equations", tags=["rational-equation"],
                   why=f"{shifted(a)} = {coef(c, f'({shifted(-b)})')} gives {coef(c - 1, 'x')} = {m(a + c * b)}{'' if c == 2 else f', so x = {m(x)}'}.")
    a = rng.choice([v for v in range(2, 8)])
    r = rng.choice([v for v in range(-6, 7) if v not in (a, 0)])
    # x²/(x − a) = (px + q)/(x − a) with roots a (extraneous) and r
    p, q = a + r, -a * r
    return num(rng, f"What is the solution of x²/(x − {a}) = ({poly([p, q])})/(x − {a})?", r,
               [(a, "That value makes the denominators zero, so it is extraneous."), (p, "Solve x² = px + q by factoring."),
                (-r if r else 1, "Check the signs of the factors."), (a + abs(r) + 1, "Factor x² − px − q.")],
               sub="rational_equations", tags=["rational-equation", "extraneous"],
               why=f"Equating numerators: {poly([1, -p, -q])} = 0 factors as (x − {a})(x {sg(-r)}) = 0. x = {a} is "
                   f"excluded, leaving x = {m(r)}.")


def ne_radical(rng, d):
    """Solve radical equations."""
    if d == "easy":
        b, a = rng.randint(2, 9), nz(rng, -9, 12)
        val = b * b - a
        return num(rng, f"What value of x satisfies √{factor(a)} = {b}?", val,
                   [(b - a, "Square both sides first."), (b * b + a, "Subtract the constant after squaring."), (b * b, "Undo the constant inside the radical."),
                    (2 * b - a, "Squaring is not doubling.")],
                   sub="radical_equations", tags=["radical-equation"], why=f"Squaring gives {shifted(a)} = {b * b}, so x = {m(val)}.")
    # √(x + k) = x − c with roots r (valid, r ≥ c) and s (extraneous, s < c)
    c = rng.randint(1, 5)
    # r is at least two above c. One above would make s = c, and x = c is a real
    # solution (both sides are 0), so the equation would have two.
    r = c + 1 + rng.randint(1, 4)
    # (x − c)² = x + k must hold at r and s: sum of roots = 2c + 1 -> s = 2c + 1 − r
    s = 2 * c + 1 - r
    k = (r - c) ** 2 - r
    if d == "medium":
        return num(rng, f"What is the solution of √{factor(k)} = x − {c}?", r,
                   [(s, "Check this value in the original equation: the right side would be negative."), (c, "Square both sides and solve the quadratic."),
                    (r + s, "That is the sum of the candidates; only one checks."), (r * s if r * s not in (r, s) else r + 2, "Solve by factoring, then check each candidate.")],
                   sub="radical_equations", tags=["radical-equation", "extraneous"],
                   why=f"Squaring gives {poly([1, -(2 * c + 1), c * c - k])} = 0, with candidates {m(s)} and {r}. Only x = {r} "
                       f"makes the right side non-negative and satisfies the original equation.")
    return text(rng, f"How many real solutions does √{factor(k)} = x − {c} have?", "Exactly one",
                [("None", "One of the candidates from squaring does check."), ("Exactly two", "One candidate is extraneous: it makes x − c negative."),
                 ("Exactly three", "Squaring produces a quadratic, which has at most two roots."), ("Infinitely many", "The equation reduces to a quadratic.")],
                sub="radical_equations", tags=["radical-equation", "extraneous"],
                why=f"Squaring gives candidates x = {m(s)} and x = {r}. Substituting, x = {m(s)} makes the right side "
                    f"{m(s - c)}, which a square root cannot equal, so only x = {r} works.")


def ne_system(rng, d):
    """Line–parabola systems."""
    r1, r2 = sorted(rng.sample(range(-5, 7), 2))
    mm, k = nz(rng, -4, 4), rng.randint(-6, 6)
    b, c = mm - (r1 + r2), r1 * r2 + k          # x² + bx + c = mx + k at r1, r2
    quad, line = poly([1, b, c]), poly([mm, k])
    if d == "easy":
        return text(rng, f"The graphs of y = {quad} and y = {line} intersect at two points. What are the "
                         f"x-coordinates of those points?", f"{m(r1)} and {m(r2)}",
                    [(f"{m(-r2)} and {m(-r1)}", "Solve each factor for x; mind the signs."), (f"{m(r1)} only", "The quadratic has two roots."),
                     (f"{m(r1 + r2)} and {m(r1 * r2)}", "Those are the sum and product of the roots."), (f"{m(r1 + 1)} and {m(r2 + 1)}", "Set the two expressions equal and factor.")],
                    sub="nonlinear_systems", tags=["systems", "quadratic"],
                    why=f"Setting them equal gives {poly([1, -(r1 + r2), r1 * r2])} = 0, so x = {m(r1)} or x = {m(r2)}.")
    if d == "medium":
        y = mm * r2 + k
        return num(rng, f"The system y = {quad} and y = {line} has two solutions (x, y). What is the value of y "
                        f"at the solution with the greater x-value?", y,
                   [(mm * r1 + k, "That is y at the solution with the smaller x-value."), (r2, "That is the x-coordinate."), (r1 * r2, "Substitute the x-value into either equation.")],
                   sub="nonlinear_systems", tags=["systems", "quadratic"],
                   why=f"The x-values are {m(r1)} and {m(r2)}; at x = {m(r2)}, y = {plugged([mm, k], r2)} = {m(y)}.")
    mm = nz(rng, -4, 4) * 2
    val = F(-mm * mm, 4)
    return num(rng, f"For what value of k does the line y = {coef(mm, 'x')} + k intersect the parabola y = x² at "
                    f"exactly one point?", val,
               [(-val, "The discriminant m² + 4k must be zero."), (F(-mm, 2), "Set the discriminant of x² − mx − k equal to zero."),
                (0, "With k = 0 the line meets the parabola twice."), (F(-mm * mm, 2), "Divide by 4.")],
               sub="nonlinear_systems", tags=["systems", "discriminant"],
               why=f"x² − ({m(mm)})x − k = 0 has one solution when {mm * mm} + 4k = 0, so k = {m(val)}.")


def ne_expressions(rng, d):
    """Equivalent rational expressions. The wrong answers come in shorter and longer forms
    than the right one (rw_gen.by_length), so the right one is not picked by its size."""
    a, b = rng.sample([v for v in range(-7, 8) if v], 2)
    sub, tags = "rational_expressions", ["rational-expression"]
    if d == "easy":
        right = f"x {sg(a)}"
        wrong = [(f"x {sg(-a)}", "The difference of squares factors as (x − a)(x + a); the other factor remains."),
                 (f"x − {a * a}", "Factor the numerator before canceling."),
                 (f"x² {sg(a)}", "The numerator's degree drops by one after canceling."), (f"x {sg(a * a)}", "Use a, not a²."),
                 ("x", "Only the common factor cancels; the constant in the other factor stays."),
                 *([(f"{abs(a)}x", "The remaining factor is a sum or difference, not a product.")] if abs(a) > 1 else [])]
        return text(rng, f"Which expression is equivalent to (x² − {a * a}) / (x {sg(-a)}) for x ≠ {m(a)}?", right,
                    by_length(rng, right, [], wrong), sub=sub, tags=tags,
                    why=f"x² − {a * a} = (x {sg(-a)})(x {sg(a)}); canceling leaves x {sg(a)}.")
    if d == "medium":
        den = f"(x {sg(a)})(x {sg(b)})"
        right = f"({poly([2, a + b])}) / ({den})"
        wrong = [(f"2 / ({poly([2, a + b])})", "Fractions are not added by adding denominators."),
                 (f"2 / ({den})", "Each numerator is multiplied by the other denominator."),
                 (f"({poly([1, a + b])}) / ({den})", "Both fractions contribute an x to the numerator."),
                 (f"1 / ({poly([2, a + b])})", "Use a common denominator."),
                 (f"({poly([2, a + b])}) / ((x {sg(a)}) + (x {sg(b)}))", "The common denominator is the product of the "
                                                                         "denominators, not their sum."),
                 (f"({poly([1, a + b, a * b])}) / ({den})", "This multiplies the two denominators to make the numerator; "
                                                            "add the two cross products instead."),
                 (f"({poly([2, a + b])}) / (2{den})", "The two copies of the common denominator are not added.")]
        return text(rng, f"Which expression is equivalent to 1/(x {sg(a)}) + 1/(x {sg(b)})?", right,
                    by_length(rng, right, [], wrong), sub=sub, tags=tags,
                    why=f"With the common denominator, the numerator is (x {sg(b)}) + (x {sg(a)}) = {poly([2, a + b])}.")
    c = nz(rng, -6, 6)
    while c in (a, b, -a, -b):
        c = nz(rng, -9, 9)
    right = f"(x {sg(b)}) / (x {sg(c)})"
    wrong = [(f"(x {sg(a)}) / (x {sg(c)})", "The common factor is (x + a); it cancels."),
             (f"(x {sg(b)}) / (x {sg(a)})", "Factor the denominator fully."),
             (f"{m(F(b, c))}", "Only common factors cancel, not terms."),
             (f"(x {sg(-b)}) / (x {sg(-c)})", "Check the signs in each factor."),
             (f"({poly([1, a + b])}) / ({poly([1, a + c])})", "The numerator and denominator must be factored; "
                                                              "x² does not cancel against part of a sum.")]
    return text(rng, f"Which expression is equivalent to ({poly([1, a + b, a * b])}) / ({poly([1, a + c, a * c])})?",
                right, by_length(rng, right, [], wrong), sub=sub, tags=[*tags, "factoring"],
                why=f"Numerator = (x {sg(a)})(x {sg(b)}); denominator = (x {sg(a)})(x {sg(c)}). Cancel (x {sg(a)}).")


def ne_quartic(rng, d):
    """Equations in quadratic form and absolute-value quadratics."""
    p, q = sorted(rng.sample(range(1, 7), 2))
    if d == "easy":
        k = rng.randint(2, 12)
        val = k * k
        return num(rng, f"What is the positive solution of x² = {val}?", k,
                   [(val, "Take the square root."), (F(val, 2), "A square root is not half."), (-k, "The question asks for the positive solution.")],
                   sub="quadratic_form", tags=["nonlinear"], why=f"x = ±{k}; the positive solution is {k}.")
    eq = f"x⁴ − {p * p + q * q}x² + {p * p * q * q} = 0"
    if d == "medium":
        return num(rng, f"How many real solutions does {eq} have?", 4,
                   [(2, "Each positive value of x² gives two values of x."), (1, "Let u = x² and factor."), (3, "Both values of x² are positive."), (0, "The equation factors over the integers.")],
                   sub="quadratic_form", tags=["nonlinear", "quadratic-form"],
                   why=f"With u = x²: (u − {p * p})(u − {q * q}) = 0, so x = ±{p} or x = ±{q}: four solutions.")
    return num(rng, f"What is the sum of the positive solutions of {eq}?", p + q,
               [(p * p + q * q, "Those are the values of x²; take square roots."), (0, "That is the sum of all four solutions."), (p * q, "Add the positive roots."),
                (2 * (p + q), "Count each positive root once.")],
               sub="quadratic_form", tags=["nonlinear", "quadratic-form"],
               why=f"With u = x²: u = {p * p} or u = {q * q}, so the positive solutions are {p} and {q}.")


# --------------------------------------------------------------------------- #
# statistical_inference
# --------------------------------------------------------------------------- #
_POP = [("students at a large university", "university's students", "student"),
        ("registered voters in a city", "city's registered voters", "voter"),
        ("adults in a county", "county's adults", "adult"),
        ("customers of a streaming service", "service's customers", "customer"),
        ("employees of a hospital system", "hospital system's employees", "employee"),
        ("households in a town", "town's households", "household"),
        ("members of a gym chain", "chain's members", "member"),
        ("drivers licensed in a state", "state's licensed drivers", "driver")]
_TOPIC = ["support extending library hours", "prefer the new logo", "exercise at least three times a week",
          "favor a later start time", "plan to buy an electric car", "read at least one book a month",
          "use public transit weekly", "are satisfied with the service"]


def si_margin(rng, d):
    """Interpret a margin of error."""
    pop, poss, _ = rng.choice(_POP)
    topic = rng.choice(_TOPIC)
    p, me = rng.randint(22, 78), rng.randint(2, 6)
    base = (f"In a random sample of {pop}, {p}% {topic}. The margin of error for the estimate is {me} "
            f"percentage points.")
    if d == "easy":
        return text(rng, f"{base} Which is the most plausible range for the percentage of all the {poss} who "
                         f"{topic}?", f"Between {p - me}% and {p + me}%",
                    [(f"Between {p}% and {p + me}%", "The margin of error extends on both sides of the estimate."),
                     (f"Between {p - 2 * me}% and {p}%", "The interval is centered on the estimate."),
                     (f"Exactly {p}%", "A sample gives an estimate, not the exact population value."),
                     (f"Between {me}% and {p}%", "Add and subtract the margin of error from the estimate.")],
                    sub="margin_of_error", tags=["inference", "margin-of-error"],
                    why=f"Estimate ± margin of error: {p}% − {me} to {p}% + {me}.")
    if d == "medium":
        hi = p + me + rng.randint(2, 8)
        return text(rng, f"{base} Which conclusion is best supported?",
                    f"It is unlikely that {hi}% of all the {poss} {topic}.",
                    [(f"Exactly {p}% of all the {poss} {topic}.", "A sample estimate is not exact."),
                     (f"At least {p + me}% of all the {poss} {topic}.", "The plausible values run from below the estimate to above it."),
                     (f"The survey proves that most people everywhere {topic}.", "The sample represents only the population it was drawn from."),
                     (f"{me}% of the sample gave incorrect answers.", "The margin of error measures sampling variability, not mistakes.")],
                    sub="margin_of_error", tags=["inference", "margin-of-error"],
                    why=f"Plausible values lie between {p - me}% and {p + me}%; {hi}% falls outside that range.")
    return text(rng, f"{base} A second random sample from the same population will be four times as large. "
                     f"Compared with the first, the second sample's margin of error will most likely be",
                "smaller, because larger samples vary less.",
                [("larger, because more people are included.", "More data makes an estimate more precise, not less."),
                 ("the same, because the population has not changed.", "The margin of error depends on the sample size."),
                 ("four times as large.", "A larger sample reduces the margin of error."),
                 ("zero, because the sample is large.", "Only a census removes sampling variability.")],
                sub="margin_of_error", tags=["inference", "sample-size"],
                why="The margin of error shrinks as the sample size grows (roughly with the square root of the size).")


def si_estimate(rng, d):
    """Estimate a population count from a sample."""
    # 600 to 20,000 members: too few for all the adults of a county or the drivers of a state
    pop, poss, one = rng.choice([p for p in _POP if "county" not in p[0] and "state" not in p[0]])
    topic = rng.choice(_TOPIC)
    n = rng.choice([50, 80, 100, 120, 150, 200, 250])
    k = rng.choice([v for v in range(10, n - 9) if (v * 100) % n == 0 or d != "easy"])
    N = n * rng.choice([12, 20, 24, 30, 40, 50, 60, 80])
    val = N * k // n
    if d == "hard":
        me = rng.choice([3, 4, 5])
        pct = F(k * 100, n)
        return text(rng, f"In a random sample of {n} {pop}, {k} {topic}. The margin of error is {me} percentage "
                         f"points, and the population has {N:,} members. Which is the most plausible range for the "
                         f"number in the population who {topic}?",
                    f"About {round(N * (pct - me) / 100):,} to {round(N * (pct + me) / 100):,}",
                    [(f"About {val - me:,} to {val + me:,}", "The margin of error is in percentage points of the population, not single members."),
                     (f"About {k - me} to {k + me}", "Scale the sample result up to the population."),
                     (f"Exactly {val:,}", "An estimate from a sample comes with a margin of error."),
                     (f"About {round(N * me / 100):,} to {val:,}", "Apply the margin on both sides of the estimate.")],
                    sub="sample_estimates", tags=["inference", "estimate"],
                    why=f"The sample proportion is {float(pct):g}%; {float(pct - me):g}% to {float(pct + me):g}% of {N:,} is the range shown.")
    return num(rng, f"In a random sample of {n} {pop}, {k} {topic}. The population has {N:,} members. Based on the "
                    f"sample, about how many members of the population {topic}?", val,
               [(k, "That is the count in the sample; scale it up."), (N - val, "That estimates those who do not."), (N * n // k if k else N, "Multiply by k/n, not n/k."),
                (val // 2 if val // 2 != k else val + n, "Use the sample proportion k/n.")],
               sub="sample_estimates", tags=["inference", "estimate"], fmt=lambda v: f"{int(v):,}",
               why=f"{k}/{n} of {N:,} is {val:,}.")


def si_generalize(rng, d):
    """To whom do a sample's results apply?"""
    pop, poss, one = rng.choice(_POP)
    topic = rng.choice(_TOPIC)
    if d == "easy":
        return text(rng, f"A researcher surveys a random sample of {pop} and finds that most of them {topic}. To "
                         f"which group can the result most reasonably be generalized?", f"All {pop}",
                    [("Only the people who were surveyed", "Random sampling lets the result extend to the population sampled."),
                     ("All people in the country", "The sample represents only the population it was drawn from."),
                     (f"All people who {topic}", "The population was defined before the survey, not by its answers."),
                     ("No group at all", "A random sample supports generalizing to its population.")],
                    sub="generalization", tags=["inference", "sampling"],
                    why="Results from a random sample generalize to the population from which the sample was drawn.")
    if d == "medium":
        return text(rng, f"To learn whether {pop} {topic}, a researcher surveys the first 60 people who answer an "
                         f"online poll. Why might the result not represent the population?",
                    "People who choose to respond may differ from those who do not.",
                    [("Sixty people is too small a sample to support any conclusion at all.", "Size is not the main flaw; how the sample was chosen is."),
                     ("A survey is not able to measure what people actually think.", "Surveys are a standard way to measure opinions."),
                     ("The poll was conducted online instead of in person or by phone.", "The medium matters less than the fact that respondents selected themselves."),
                     ("A random sample such as this one is always biased in some way.", "Random selection is what prevents this kind of bias; this sample was not random.")],
                    sub="generalization", tags=["inference", "bias"],
                    why="A voluntary-response sample is not random: those who opt in can differ systematically from the population.")
    return text(rng, f"A researcher wants to estimate the proportion of {pop} who {topic}. Which sampling method "
                     f"is most likely to give a representative sample?",
                f"Selecting {one}s at random from a complete list of the population",
                [(f"Surveying {one}s who volunteer after seeing an advertisement", "Volunteers select themselves and may differ from others."),
                 (f"Surveying the first 100 {one}s the researcher happens to meet", "A convenience sample may miss parts of the population."),
                 (f"Surveying only {one}s who are known to have strong opinions", "That deliberately skews the sample."),
                 (f"Surveying {one}s recommended by earlier respondents", "Referrals tend to resemble the people who made them.")],
                sub="generalization", tags=["inference", "sampling"],
                why="Random selection from the whole population gives every member the same chance of being chosen.")


_TREAT = [("a new study app", "quiz scores"), ("a daily walking program", "resting heart rate"), ("a new fertilizer", "plant height"),
          ("a tutoring program", "test scores"), ("a later school start time", "attendance"), ("a reading program", "reading speed"),
          ("a sleep-tracking device", "hours of sleep"), ("a new training schedule", "race times")]


def si_design(rng, d):
    """Observational studies vs experiments."""
    t, out = rng.choice(_TREAT)
    if d == "easy":
        return text(rng, f"Researchers randomly assign 200 volunteers to use {t} or not, then compare the groups' "
                         f"{out}. What does random assignment make possible?",
                    f"Concluding that {t} caused any difference in {out} for these volunteers",
                    [(f"Generalizing the result about {t} to every person in the country", "That would need a random sample of the country."),
                     (f"Guaranteeing that the two groups end up with identical {out}", "Random assignment balances groups; it does not fix the outcome."),
                     (f"Removing the need for a comparison group that does not use {t}", "The comparison group is what the treatment is judged against."),
                     (f"Proving an effect on {out} without collecting any data", "Data are still required.")],
                    sub="study_design", tags=["inference", "experiment"],
                    why="Random assignment balances other factors across the groups, so a difference can be attributed to the treatment.")
    if d == "medium":
        return text(rng, f"A study finds that people who use {t} tend to have better {out} than people who do not. "
                         f"Participants chose for themselves whether to use it. Which conclusion is supported?",
                    f"Using {t} is associated with better {out}.",
                    [(f"Using {t} causes better {out}.", "Without random assignment, other differences between the groups could explain the result."),
                     (f"Better {out} cause people to use {t}.", "The study cannot establish the direction of any effect."),
                     (f"{t.capitalize()} has no effect on {out}.", "An association was observed; its cause is simply not established."),
                     (f"Everyone who uses {t} will have better {out}.", "A tendency in a group is not a guarantee for each person.")],
                    sub="study_design", tags=["inference", "observational"],
                    why="An observational study can show an association but cannot establish cause and effect.")
    return text(rng, f"Researchers want to conclude that {t} causes a change in {out} among all students at a "
                     f"school. Which design supports that conclusion?",
                "Randomly select students from the school, then randomly assign them to use it or not",
                [("Ask every student whether they already use it, then compare the users with the non-users", "Self-chosen groups can differ in other ways."),
                 ("Randomly select students from the school, then record which of them already use it", "That supports generalizing, but not a causal claim."),
                 ("Ask for volunteers from the school, then let each one choose a group to join", "Neither the sample nor the assignment is random."),
                 ("Compare this school's results with those of a nearby school that does not use it", "The schools may differ in many ways.")],
                sub="study_design", tags=["inference", "experiment"],
                why="Random selection supports generalizing to the school; random assignment supports a causal conclusion.")


def si_compare(rng, d):
    """Compare estimates and sample statistics."""
    a, b = rng.randint(30, 60), rng.randint(30, 60)
    me = rng.randint(2, 5)
    topic = rng.choice(_TOPIC)
    if d == "easy":
        n1, n2 = rng.sample([100, 200, 400, 800, 1600, 2500], 2)
        big, small = ("A", "B") if n1 > n2 else ("B", "A")
        right = f"Sample {big}'s, because it is larger"
        same, none, less = "Sample size affects how close an estimate is likely to be.", "Random samples can estimate a population.", "Estimates from smaller samples vary more."
        wrong = by_length(rng, right, [], [
            ("Both are equally close", same, "both"), ("Both are equally close, because both samples are random", same, "both"),
            ("Neither can be close", none, "neither"), ("Neither, because samples cannot estimate a population", none, "neither"),
            (f"Sample {small}'s, as it is smaller", less, "small"), (f"Sample {small}'s, because a smaller sample is easier to check", less, "small"),
            (f"Sample {small}'s, because it has fewer unusual people", less, "few")])
        return text(rng, f"Two random samples are taken from the same population to estimate the percentage who "
                         f"{topic}: Sample A has {n1} people and Sample B has {n2}. Which estimate is likely to be "
                         f"closer to the true percentage?", right, wrong,
                    sub="sample_estimates", tags=["inference", "sample-size"],
                    why="Larger random samples give estimates that vary less from the true value.")
    if d == "medium":
        b = a + rng.choice([-1, 1]) * (rng.randint(1, 2 * me - 1) if rng.random() < 0.5 else rng.randint(2 * me + 1, 2 * me + 8))
        overlap = abs(a - b) <= 2 * me
        top, low = (1, 2) if a > b else (2, 1)
        unclear = "The data do not show a clear difference between the two groups."
        right = unclear if overlap else f"The percentage is likely higher in the group with {max(a, b)}%."
        ranges = "Compare the two plausible ranges: do they overlap?"
        sure = "The ranges overlap, so the data do not settle which is higher." if overlap else "An estimate from a sample is never certain."
        equal, lower, normal = "Estimates from samples are not exact.", "Check which estimate is larger.", "A margin of error is a normal feature of sampling."
        gap = f"{abs(a - b)} point{'s' if abs(a - b) > 1 else ''}"
        pool = [(f"Group {top} is certainly higher.", sure, "certain"), (f"The percentage is certainly higher in the group with {max(a, b)}%, by exactly {gap}.", sure, "certain"),
                ("The two percentages are equal.", equal, "equal"), ("The two population percentages are exactly equal, because both samples were random.", equal, "equal"),
                (f"Group {low} is likely higher.", lower, "lower"), (f"The percentage is likely higher in the group with {min(a, b)}%, once the margin of error is counted.", lower, "lower"),
                ("The surveys were flawed.", normal, "flawed"), ("The margin of error shows that something was wrong with both of the surveys.", normal, "flawed")]
        if not overlap:
            pool += [("The data show no clear difference.", ranges, "unclear"), (unclear, ranges, "unclear")]
        return text(rng, f"In two random samples, {a}% of Group 1 and {b}% of Group 2 {topic}. Each estimate has a "
                         f"margin of error of {me} percentage points. Which conclusion is best supported?", right, by_length(rng, right, [], pool),
                    sub="margin_of_error", tags=["inference", "comparison"],
                    why=f"The plausible ranges are {a - me}%–{a + me}% and {b - me}%–{b + me}%, which "
                        f"{'overlap' if overlap else 'do not overlap'}.")
    mean = rng.randint(40, 90)
    right = f"It is probably close to {mean} grams, but need not equal it."
    exact, above, use, each = ("A sample mean estimates the population mean; it rarely equals it exactly.", "Nothing indicates that the sample mean is too low.",
                               "A random sample does support an estimate.", "A mean does not describe each individual item.")
    wrong = by_length(rng, right, [], [
        (f"It is exactly {mean} grams.", exact, "exact"), (f"It is exactly {mean} grams, because the sample was chosen at random.", exact, "exact"),
        (f"It must be greater than {mean} grams.", above, "above"), (f"It must be greater than {mean} grams, because the run has more items than the sample.", above, "above"),
        ("Nothing can be said about it.", use, "nothing"), ("Nothing can be said about it unless every item in the run is weighed.", use, "nothing"),
        (f"Every item has a mass of {mean} grams.", each, "every"), (f"Every item in the run has a mass of {mean} grams, the same as the sample mean.", each, "every")])
    return text(rng, f"A random sample of 400 items from a production run has a mean mass of {mean} grams. Which "
                     f"statement about the mean mass of all items in the run is most appropriate?", right, wrong,
                sub="sample_estimates", tags=["inference", "mean"],
                why="A statistic from a random sample is a reasonable estimate of the population value, with some uncertainty.")


# --------------------------------------------------------------------------- #
# matrices_vectors
# --------------------------------------------------------------------------- #
def _mat(rows):
    return "[" + "; ".join(" ".join(m(v) for v in r) for r in rows) + "]"


def mv_arithmetic(rng, d):
    """Matrix sums and scalar multiples."""
    A = [[rng.randint(-6, 9) for _ in range(2)] for _ in range(2)]
    B = [[rng.randint(-6, 9) for _ in range(2)] for _ in range(2)]
    i, j = rng.randrange(2), rng.randrange(2)
    pos = f"row {i + 1}, column {j + 1}"
    note = " (Rows are separated by semicolons.)"
    if d == "easy":
        val = A[i][j] + B[i][j]
        return num(rng, f"If A = {_mat(A)} and B = {_mat(B)}, what is the entry in {pos} of A + B?{note}", val,
                   [(A[i][j] - B[i][j], "Add corresponding entries."), (A[i][j] * B[i][j], "Matrix addition adds entries; it does not multiply them."),
                    (A[j][i] + B[j][i], "Use the stated row and column."), (A[i][j], "Add B's entry.")],
                   sub="matrix_operations", tags=["matrices"], why=f"{m(A[i][j])} + ({m(B[i][j])}) = {m(val)}.")
    k, q = nz(rng, 2, 5), nz(rng, -3, 3)
    if d == "medium":
        val = k * A[i][j] - B[i][j]
        return num(rng, f"If A = {_mat(A)} and B = {_mat(B)}, what is the entry in {pos} of {k}A − B?{note}", val,
                   [(k * (A[i][j] - B[i][j]), "Only A is multiplied by the scalar."), (k * A[i][j] + B[i][j], "Subtract B's entry."),
                    (A[i][j] - B[i][j], "Multiply A's entry by the scalar first."), (k * A[j][i] - B[j][i], "Use the stated row and column.")],
                   sub="matrix_operations", tags=["matrices"], why=f"{k}({m(A[i][j])}) − ({m(B[i][j])}) = {m(val)}.")
    x = rng.randint(-5, 6)
    tot = k * x + B[i][j]
    return num(rng, f"The entry in {pos} of A is x, and the entry in {pos} of B is {m(B[i][j])}. If the entry in "
                    f"{pos} of {k}A + B is {m(tot)}, what is x?", x,
               [(tot - B[i][j], "Divide by the scalar after subtracting."), (F(tot, k), "Subtract B's entry before dividing."), (-x if x else 1, "Check the signs."),
                (tot + B[i][j], "Subtract B's entry.")],
               sub="matrix_operations", tags=["matrices"], why=f"{k}x + ({m(B[i][j])}) = {m(tot)}, so x = {m(x)}.")


def mv_product(rng, d):
    """Matrix products and dimensions."""
    if d == "easy":
        r, c, c2 = rng.randint(1, 4), rng.randint(1, 4), rng.randint(1, 4)
        return text(rng, f"Matrix A has {count(r, 'rows')} and {count(c, 'columns')}, and matrix B has {count(c, 'rows')} and {count(c2, 'columns')}. What "
                         f"are the dimensions of the product AB?", f"{r} × {c2}",
                    [(f"{c} × {c}", "The inner dimensions match and disappear."), (f"{c2} × {r}", "Rows come from A and columns from B."),
                     (f"{r * c} × {c * c2}", "Dimensions are not multiplied."), ("The product is not defined", "A's columns equal B's rows, so the product exists."),
                     (f"{r + c} × {c + c2}", "Dimensions are not added.")],
                    sub="matrix_products", tags=["matrices", "dimensions"],
                    why=f"A {r} × {c} matrix times a {c} × {c2} matrix is {r} × {c2}.")
    A = [[rng.randint(-4, 6) for _ in range(2)] for _ in range(2)]
    B = [[rng.randint(-4, 6) for _ in range(2)] for _ in range(2)]
    i, j = rng.randrange(2), rng.randrange(2)
    val = A[i][0] * B[0][j] + A[i][1] * B[1][j]
    if d == "medium":
        return num(rng, f"If A = {_mat(A)} and B = {_mat(B)}, what is the entry in row {i + 1}, column {j + 1} of "
                        f"AB? (Rows are separated by semicolons.)", val,
                   [(A[i][j] * B[i][j], "Matrix multiplication is not entry-by-entry."), (B[i][0] * A[0][j] + B[i][1] * A[1][j], "That is the entry of BA."),
                    (A[i][0] * B[0][j], "Add the second product as well."), (A[i][0] + B[0][j] + A[i][1] + B[1][j], "Multiply, then add.")],
                   sub="matrix_products", tags=["matrices"],
                   why=f"Row {i + 1} of A times column {j + 1} of B: ({m(A[i][0])})({m(B[0][j])}) + ({m(A[i][1])})({m(B[1][j])}) = {m(val)}.")
    v = [nz(rng, -5, 6), nz(rng, -5, 6)]
    out = [A[0][0] * v[0] + A[0][1] * v[1], A[1][0] * v[0] + A[1][1] * v[1]]
    return text(rng, f"If A = {_mat(A)} (rows separated by semicolons) and v is the column vector with entries "
                     f"{m(v[0])} and {m(v[1])}, what are the entries of Av?", f"{m(out[0])} and {m(out[1])}",
                [(f"{m(out[1])} and {m(out[0])}", "Keep the rows in order."), (f"{m(A[0][0] * v[0])} and {m(A[1][1] * v[1])}", "Each entry is a full row-times-column sum."),
                 (f"{m(A[0][0] * v[0] + A[1][0] * v[1])} and {m(A[0][1] * v[0] + A[1][1] * v[1])}", "Use A's rows, not its columns."),
                 (f"{m(out[0] + 1)} and {m(out[1] - 1)}", "Recompute each row-times-column product.")],
                sub="matrix_products", tags=["matrices"],
                why=f"First entry: ({m(A[0][0])})({m(v[0])}) + ({m(A[0][1])})({m(v[1])}) = {m(out[0])}; second: {m(out[1])}.")


def mv_determinant(rng, d):
    """Determinants of 2 × 2 matrices."""
    a, b, c, dd = (nz(rng, -6, 7) for _ in range(4))
    if d != "hard":
        val = a * dd - b * c
        q = "determinant" if d == "easy" else "determinant"
        return num(rng, f"What is the {q} of the matrix {_mat([[a, b], [c, dd]])}? (Rows are separated by "
                        f"semicolons.)", val,
                   [(a * dd + b * c, "Subtract the product of the other diagonal."), (a * b - c * dd, "Multiply along the diagonals."),
                    (b * c - a * dd, "The main diagonal's product comes first."), (a + dd, "That is the trace.")],
                   sub="determinants", tags=["matrices", "determinant"], why=f"ad − bc = ({m(a)})({m(dd)}) − ({m(b)})({m(c)}) = {m(val)}.")
    k = nz(rng, -5, 6)
    a = rng.choice([1, 2, 3, -1, -2])
    b = a * rng.choice([1, 2, 3])
    # det [[a, b], [c, k]] = 0 with c chosen so k is the integer answer: a·k = b·c
    c = a * rng.choice([1, 2, -1, 3])
    k = b * c // a
    return num(rng, f"For what value of k does the matrix [{m(a)} {m(b)}; {m(c)} k] "
                    f"have a determinant of 0? (Rows are separated by semicolons.)", k,
               [(-k if k else 1, "Set ak − bc = 0 and solve."), (b * c, "Divide by a."), (F(a, b * c) if b * c else 0, "Solve ak = bc for k."), (b + c - a, "Use the products of the diagonals.")],
               sub="determinants", tags=["matrices", "determinant"], why=f"({m(a)})k − ({m(b)})({m(c)}) = 0 gives k = {m(k)}.")


def mv_vectors(rng, d):
    """Vector sums, scalar multiples and magnitudes."""
    u, v = [nz(rng, -6, 7), nz(rng, -6, 7)], [nz(rng, -6, 7), nz(rng, -6, 7)]
    V = lambda w: f"⟨{m(w[0])}, {m(w[1])}⟩"
    if d == "easy":
        s = [u[0] + v[0], u[1] + v[1]]
        return text(rng, f"If u = {V(u)} and v = {V(v)}, what is u + v?", V(s),
                    [(V([u[0] - v[0], u[1] - v[1]]), "Add corresponding components."), (V([u[0] * v[0], u[1] * v[1]]), "Vector addition adds components."),
                     (V([s[1], s[0]]), "Keep the components in order."), (V([u[0] + v[1], u[1] + v[0]]), "Add x to x and y to y."), (V([s[0] + 1, s[1]]), "Recheck the arithmetic.")],
                    sub="vectors", tags=["vectors"], why=f"⟨{m(u[0])} + ({m(v[0])}), {m(u[1])} + ({m(v[1])})⟩ = {V(s)}.")
    if d == "medium":
        a, b = nz(rng, 2, 4), nz(rng, -3, 3)
        s = [a * u[0] + b * v[0], a * u[1] + b * v[1]]
        return text(rng, f"If u = {V(u)} and v = {V(v)}, what is {a}u {sg(b)}v?".replace("1v", "v"), V(s),
                    [(V([u[0] + b * v[0], u[1] + b * v[1]]), "Multiply u by its scalar."), (V([a * u[0] - b * v[0], a * u[1] - b * v[1]]), "Check the sign of the second scalar."),
                     (V([a * (u[0] + v[0]), a * (u[1] + v[1])]), "Each vector has its own scalar."), (V([s[1], s[0]]), "Keep the components in order."),
                     (V([s[0], s[1] + a]), "Recheck the arithmetic.")],
                    sub="vectors", tags=["vectors"], why=f"Scale each vector, then add components: {V(s)}.")
    p, q, h = rng.choice([(3, 4, 5), (5, 12, 13), (6, 8, 10), (8, 15, 17), (7, 24, 25), (9, 12, 15)])
    w = [p * rng.choice([1, -1]), q * rng.choice([1, -1])]
    return num(rng, f"What is the magnitude of the vector {V(w)}?", h,
               [(p + q, "Magnitude is √(x² + y²), not the sum of the components."), (abs(w[0] + w[1]) or 1, "Square each component before adding."),
                (p * p + q * q, "Take the square root."), (max(p, q), "Both components contribute.")],
               sub="vectors", tags=["vectors", "magnitude"], why=f"√({p * p} + {q * q}) = √{h * h} = {h}.")


def mv_systems(rng, d):
    """Matrices and vectors in context."""
    if d == "easy":
        a = [rng.randint(2, 9) for _ in range(3)]
        p = [rng.randint(2, 12) for _ in range(3)]
        val = sum(x * y for x, y in zip(a, p))
        return num(rng, f"A shop sells {a[0]}, {a[1]} and {a[2]} units of three items at prices of ${p[0]}, ${p[1]} "
                        f"and ${p[2]} each. The total revenue is the product of the row matrix [{a[0]} {a[1]} {a[2]}] "
                        f"and the column matrix of prices. What is the total revenue, in dollars?", val,
                   [(sum(a) * sum(p), "Multiply matching entries, then add."), (sum(a) + sum(p), "Multiply quantities by prices."), (a[0] * p[0], "Include all three items.")],
                   sub="matrix_products", tags=["matrices", "context"],
                   why=" + ".join(f"{x}·{y}" for x, y in zip(a, p)) + f" = {val}.")
    u = [nz(rng, -6, 7), nz(rng, -6, 7)]
    if d == "medium":
        k = nz(rng, -4, 4)
        while abs(k) == 1:
            k = nz(rng, -4, 4)
        V = lambda w: f"⟨{m(w[0])}, {m(w[1])}⟩"
        return text(rng, f"Which vector is parallel to {V(u)}?", V([k * u[0], k * u[1]]),
                    [(V([u[1], u[0]]), "Swapping components changes the direction."), (V([k * u[0], u[1]]), "Both components must be multiplied by the same number."),
                     (V([u[0] + k, u[1] + k]), "Adding the same number to each component changes the direction."), (V([-u[1], u[0]]), "That vector is perpendicular."),
                     (V([k * u[0], -k * u[1]]), "Both components need the same multiplier, sign included.")],
                    sub="vectors", tags=["vectors", "parallel"], why=f"Parallel vectors are scalar multiples: {k}·{V(u)}.")
    start = [rng.randint(-5, 6), rng.randint(-5, 6)]
    t = rng.randint(2, 5)
    end = [start[0] + t * u[0], start[1] + t * u[1]]
    return text(rng, f"An object starts at the point ({m(start[0])}, {m(start[1])}) and moves with velocity vector "
                     f"⟨{m(u[0])}, {m(u[1])}⟩ units per second. Where is it after {t} seconds?", f"({m(end[0])}, {m(end[1])})",
                [(f"({m(start[0] + u[0])}, {m(start[1] + u[1])})", "Multiply the velocity by the elapsed time."), (f"({m(t * u[0])}, {m(t * u[1])})", "Add the displacement to the starting point."),
                 (f"({m(end[1])}, {m(end[0])})", "Keep the coordinates in order."), (f"({m(start[0] + t)}, {m(start[1] + t)})", "Use the velocity components."),
                 (f"({m(start[0] - t * u[0])}, {m(start[1] - t * u[1])})", "Add the displacement; do not subtract it.")],
                sub="vectors", tags=["vectors", "context"],
                why=f"Position = start + t·velocity = ({m(start[0])} + {t}({m(u[0])}), {m(start[1])} + {t}({m(u[1])})).")


FAMILIES = table_of(
    ("nonlinear_equations", [ne_rational, ne_radical, ne_system, ne_expressions, ne_quartic]),
    ("statistical_inference", [si_margin, si_estimate, si_generalize, si_design, si_compare]),
    ("matrices_vectors", [mv_arithmetic, mv_product, mv_determinant, mv_vectors, mv_systems]),
)
