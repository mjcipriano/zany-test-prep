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
import math  # noqa: E402

from .ap_core import retrying  # noqa: E402
from .math_act import _n, _need, _nums, _nz, _texts  # noqa: E402
from .util import bracket, joined, term  # noqa: E402

_ROWS = "(Rows are separated by semicolons.)"


def _mat(rows):
    return "[" + "; ".join(" ".join(v if isinstance(v, str) else m(v) for v in r) for r in rows) + "]"


def _vec(w):
    return f"⟨{m(w[0])}, {m(w[1])}⟩"


@retrying
def mv_arithmetic(rng, d):
    """Matrix sums (easy), with factors (medium), and equations between matrices (hard)."""
    tags, sub = ["matrices"], "matrix_operations"
    A = [[_nz(rng, -6, 9) for _ in range(2)] for _ in range(2)]
    B = [[_nz(rng, -6, 9) for _ in range(2)] for _ in range(2)]
    i, j = rng.randrange(2), rng.randrange(2)
    pos = f"row {i + 1}, column {j + 1}"
    a, b = A[i][j], B[i][j]
    if d == "easy":
        plus = rng.random() < 0.5
        s = 1 if plus else -1
        val = a + s * b
        return _nums(rng, f"If A = {_mat(A)} and B = {_mat(B)}, what is the entry in {pos} of A {'+' if plus else '−'} B? {_ROWS}", val, [
            (a - s * b, f"That {'subtracts' if plus else 'adds'} the entry of B."), (A[j][i] + s * B[j][i] if i != j else A[1 - i][1 - j] + s * B[1 - i][1 - j], f"That is the entry in row {(j if i != j else 1 - i) + 1}, column {(i if i != j else 1 - j) + 1}."),
            (a * b, "The entries are multiplied there. They have to be " + ("added." if plus else "subtracted.")), (A[i][1 - j] + s * B[i][1 - j], f"That is the entry in row {i + 1}, column {2 - j}."), (a, "That is the entry of A alone."), (b, "That is the entry of B alone.")],
            f"Matrices are {'added' if plus else 'subtracted'} entry by entry. In {pos}, A has {m(a)} and B has {m(b)}: {m(a)} {'+' if plus else '−'} {bracket(b)} = {m(val)}.", sub=sub, tags=tags, est=60, signed=True)
    if d == "medium":
        k, q = rng.randint(2, 5), rng.choice([-3, -2, -1, 1, 2, 3])
        val = k * a + q * b
        ask = joined(term(k, "A"), term(q, "B"))
        return _nums(rng, f"If A = {_mat(A)} and B = {_mat(B)}, what is the entry in {pos} of {ask}? {_ROWS}", val, [
            (k * (a + q * b) if q in (1, -1) else k * a + (b if q > 0 else -b), f"The factor {k} belongs to A only." if q in (1, -1) else f"The entry of B has to be multiplied by {abs(q)} too."),
            (a + q * b, f"The entry of A has to be multiplied by {k} first."), (k * a - q * b, f"The second term is {'added' if q > 0 else 'subtracted'}: {joined(m(k * a), m(q * b))}."),
            (k * A[1 - i][1 - j] + q * B[1 - i][1 - j], f"That is the entry in row {2 - i}, column {2 - j}."), (k * A[j][i] + q * B[j][i] if i != j else k * A[i][1 - j] + q * B[i][1 - j], f"That is the entry in row {(j if i != j else i) + 1}, column {(i if i != j else 1 - j) + 1}."), (k * a, "That is the entry of the first term alone.")],
            f"Multiply each entry by its factor, and then combine. In {pos}: {k} · {bracket(a)} {'+' if q > 0 else '−'} {f'{abs(q)} · ' if abs(q) > 1 else ''}{bracket(b)} = {joined(m(k * a), m(q * b))} = {m(val)}.", sub=sub, tags=tags, est=75, signed=True)
    if rng.random() < 0.5:
        k, x = rng.randint(2, 5), _nz(rng, -6, 8)
        C = [[k * A[r][c] + B[r][c] for c in range(2)] for r in range(2)]
        C[i][j] = k * x + b
        A[i][j] = "x"
        tot = C[i][j]
        return _nums(rng, f"If A = {_mat(A)}, B = {_mat(B)}, and {k}A + B = {_mat(C)}, what is the value of x? {_ROWS}", x, [
            (tot - b, f"That is {k}x. Divide by {k}."), (F(tot + b, k), f"{m(b)} is added to {k}x, so subtract it from {m(tot)}."), (F(tot, k), f"The entry of B, {m(b)}, has to be subtracted before dividing."),
            (F(tot, k) - b if tot % k == 0 else None, f"Subtract {m(b)} before dividing by {k}, not after."), (tot - b - k, f"{k} multiplies x, so divide by it; do not subtract it."), (tot, f"That is the entry of {k}A + B, not of A.")],
            f"Compare the entries in {pos}: {k}x {sg(b)} = {m(tot)}. So {k}x = {m(tot - b)} and x = {m(x)}.", sub=sub, tags=tags, est=95, signed=True, qtype="multi_step_math")
    x, y = _nz(rng, -5, 9), _nz(rng, -5, 9)
    p, q = rng.randint(1, 3), rng.randint(1, 3)
    r, s, t = _nz(rng, -6, 9), _nz(rng, -6, 9), rng.choice([("x", x), ("y", y)])
    _need(x != y)
    one, two = p * x + q * y, x - y
    val, other = (x, y) if t[0] == "x" else (y, x)
    first = joined(term(p, "x"), term(q, "y"))
    return _nums(rng, f"The matrices [{first}, {m(r)}; {m(s)}, x − y] and [{m(one)}, {m(r)}; {m(s)}, {m(two)}] are equal. What is the value of {t[0]}? {_ROWS}", val, [
        (other, f"That is the value of {'y' if t[0] == 'x' else 'x'}."), (one, f"That is the value of {first}."), (two, "That is the value of x − y."),
        (val * (p + q), f"That is {p + q}{t[0]}. Divide by {p + q}."), (F(one + two, 2) if t[0] == "x" else F(one - two, 2), "Adding or subtracting the two equations as they stand does not remove a letter: the coefficients are not alike." if (p, q) != (1, 1) else None),
        (x + y, "That is the sum of x and y.")],
        f"Equal matrices have equal entries in every place: {first} = {m(one)} and x − y = {m(two)}. From the second, x = y {sg(two)}. Put this into the first: {term(p + q, 'y')} = {m(one - p * two)}, so y = {m(y)} and x = {m(x)}.", sub=sub, tags=tags, est=110, signed=True, qtype="multi_step_math")


@retrying
def mv_product(rng, d):
    """Sizes of products (easy), one entry (medium), a matrix times a column, or a square (hard)."""
    sub = "matrix_products"
    if d == "easy":
        r, c, c2 = rng.randint(1, 5), rng.randint(2, 5), rng.randint(1, 5)
        _need(r != c2, r != c, c != c2)
        size = lambda a, b: f"{a} × {b}"
        return _texts(rng, f"Matrix A has {count(r, 'rows')} and {count(c, 'columns')}, and matrix B has {count(c, 'rows')} and {count(c2, 'columns')}. What is the size of the product AB, with the number of rows given first?", size(r, c2), [
            (size(c2, r), "The number of rows comes from A, and the number of columns comes from B."), (size(c, c), f"The two {c}s have to match, and then they drop out."),
            (size(r, c), "That is the size of A."), (size(c, c2), "That is the size of B."), (size(r * c, c * c2), "The numbers of rows and columns are not multiplied.")],
            f"A is {r} × {c} and B is {c} × {c2}. The inner numbers match, so the product exists, and the outer numbers give its size: {r} × {c2}.", sub=sub, tags=["matrices", "dimensions"], est=60)
    A = [[rng.randint(-4, 6) for _ in range(2)] for _ in range(2)]
    B = [[rng.randint(-4, 6) for _ in range(2)] for _ in range(2)]
    i, j = rng.randrange(2), rng.randrange(2)
    dot = lambda X, Y, r, c: X[r][0] * Y[0][c] + X[r][1] * Y[1][c]
    _need(all(v for row in (*A, *B) for v in row))
    work = lambda X, Y, r, c: f"{m(X[r][0])} · {bracket(Y[0][c])} + {bracket(X[r][1])} · {bracket(Y[1][c])}"
    if d == "medium":
        val = dot(A, B, i, j)
        return _nums(rng, f"If A = {_mat(A)} and B = {_mat(B)}, what is the entry in row {i + 1}, column {j + 1} of the product AB? {_ROWS}", val, [
            (A[i][j] * B[i][j], "Entries in the same place are not multiplied. Use a whole row of A and a whole column of B."), (dot(B, A, i, j), "That is the entry of BA. The order of the two matrices matters."),
            (A[i][0] * B[0][j], "A second product has to be added."), (A[i][1] * B[1][j], "A first product has to be added."),
            (A[i][0] * B[j][0] + A[i][1] * B[j][1], f"That uses row {j + 1} of B. Use column {j + 1} of B."), (A[i][0] * B[0][j] - A[i][1] * B[1][j], "The two products are added, not subtracted.")],
            f"Multiply row {i + 1} of A by column {j + 1} of B, and add: {work(A, B, i, j)} = {m(val)}.", sub=sub, tags=["matrices"], est=85, signed=True)
    if rng.random() < 0.6:
        v = [_nz(rng, -5, 6), _nz(rng, -5, 6)]
        col = [[v[0]], [v[1]]]
        out = [dot(A, col, 0, 0), dot(A, col, 1, 0)]
        _need(out[0] != out[1])
        show = lambda a, b: f"[{m(a)}; {m(b)}]"
        return _texts(rng, f"If A = {_mat(A)} and v = {show(*v)}, what is the product Av? The entries of v and of the answers are given from top to bottom. {_ROWS}", show(*out), [
            (show(out[1], out[0]), "The two entries have changed places. The top entry comes from row 1 of A."), (show(A[0][0] * v[0], A[1][1] * v[1]), "Each entry is a sum of two products, one for each entry of v."),
            (show(A[0][0] * v[0] + A[1][0] * v[1], A[0][1] * v[0] + A[1][1] * v[1]), "That uses the columns of A. Use its rows."), (show(A[0][0] * v[0] - A[0][1] * v[1], A[1][0] * v[0] - A[1][1] * v[1]), "The two products in each row are added, not subtracted."),
            (show((A[0][0] + A[0][1]) * v[0], (A[1][0] + A[1][1]) * v[1]), "Each entry of a row is multiplied by its own entry of v.")],
            f"Multiply each row of A by v. Row 1: {work(A, col, 0, 0)} = {m(out[0])}. Row 2: {work(A, col, 1, 0)} = {m(out[1])}. So Av = {show(*out)}.", sub=sub, tags=["matrices"], est=100, qtype="multi_step_math")
    val = dot(A, A, i, j)
    return _nums(rng, f"If A = {_mat(A)}, what is the entry in row {i + 1}, column {j + 1} of A², the product of A with itself? {_ROWS}", val, [
        (A[i][j] ** 2, "Squaring a matrix does not square its entries one by one."), (2 * A[i][j], "That is the entry of A + A."), (A[i][0] * A[0][j], "A second product has to be added."), (A[i][1] * A[1][j], "A first product has to be added."),
        (A[i][0] ** 2 + A[i][1] ** 2 if i != j else A[i][0] * A[i][0] + A[i][1] * A[i][1], f"That multiplies row {i + 1} by itself. Multiply it by column {j + 1}."), (A[i][0] * A[0][j] - A[i][1] * A[1][j], "The two products are added, not subtracted.")],
        f"Multiply row {i + 1} of A by column {j + 1} of A, and add: {work(A, A, i, j)} = {m(val)}.", sub=sub, tags=["matrices"], est=95, signed=True, qtype="multi_step_math")


@retrying
def mv_determinant(rng, d):
    """Determinants of 2 × 2 matrices: one (easy), back to an entry (medium), zero, or of a multiple (hard)."""
    tags, sub = ["matrices", "determinant"], "determinants"
    a, b, c, e = (_nz(rng, -6, 7) for _ in range(4))
    rule = "The determinant of [a b; c d] is ad − bc."
    if d == "easy":
        val = a * e - b * c
        return _nums(rng, f"What is the determinant of the matrix {_mat([[a, b], [c, e]])}? {_ROWS}", val, [
            (a * e + b * c, f"The second product, {bracket(b)} · {bracket(c)}, is subtracted, not added."), (b * c - a * e, f"The subtraction is the wrong way round: the product {bracket(a)} · {bracket(e)} comes first."),
            (a * b - c * e, "That multiplies along the rows. Multiply along the diagonals."), (a * c - b * e, "That multiplies along the columns. Multiply along the diagonals."), (a * e, f"The other product, {bracket(b)} · {bracket(c)}, has to be subtracted."), (a + e, "That adds the entries of the main diagonal.")],
            f"{rule} Here it is {bracket(a)} · {bracket(e)} − {bracket(b)} · {bracket(c)} = {m(a * e)} − {bracket(b * c)} = {m(val)}.", sub=sub, tags=tags, est=65, signed=True)
    if d == "medium":
        _need(abs(a) > 1)
        D = a * e - b * c
        _need(D, e != D)
        return _nums(rng, f"The determinant of the matrix {_mat([[a, b], [c, 'x']])} is {m(D)}. What is the value of x? {_ROWS}", e, [
            (F(D - b * c, a), f"The product {bracket(b)} · {bracket(c)} is subtracted in the determinant, so add it to {m(D)}."), (D + b * c, f"That is {m(a)}x. Divide by {m(a)}."), (F(D, a), f"The product {bracket(b)} · {bracket(c)} counts too."),
            (F(b * c, a), f"That would make the determinant 0, not {m(D)}."), (-e, f"{m(a)}x is {m(a * e)}, so x is {m(e)}, not {m(-e)}."), (D + b * c - a, f"{m(a)} multiplies x, so divide by it; do not subtract it.")],
            f"{rule} So {term(a, 'x')} − {bracket(b)} · {bracket(c)} = {m(D)}, which gives {term(a, 'x')} = {m(D + b * c)} and x = {m(e)}.", sub=sub, tags=tags, est=85, signed=True)
    if rng.random() < 0.4:
        D, k = _nz(rng, -9, 12), rng.choice([2, 3, 4, 5])
        val = k * k * D
        return _nums(rng, f"The determinant of a 2 × 2 matrix A is {m(D)}. What is the determinant of {k}A, the matrix in which every entry of A is multiplied by {k}?", val, [
            (k * D, f"Each of the two products in the determinant contains two entries, so the factor {k} counts twice."), (D, "Multiplying the entries changes the determinant."), (k ** 4 * D, f"Each product contains two entries, not four, so the factor is {k}²."),
            (D + k, f"The entries are multiplied by {k}; {k} is not added."), (2 * k * D if k != 2 else 8 * D, f"The factor is {k} · {k} = {k * k}.")],
            f"{rule} In {k}A it is ({k}a)({k}d) − ({k}b)({k}c) = {k * k}(ad − bc). So it is {k * k} · {bracket(D)} = {m(val)}.", sub=sub, tags=tags, est=90, signed=True, qtype="multi_step_math")
    k = _nz(rng, -9, 12)
    _need(a * k % b == 0, abs(a) > 1, abs(b) > 1, a != b)
    c = a * k // b                                       # a·k − b·c = 0
    _need(abs(c) <= 15, c != a, k not in (a, b, c))
    if rng.random() < 0.5:
        ask, lead = f"For what value of k does the matrix {_mat([[a, b], [c, 'k']])} have no inverse? {_ROWS}", "A matrix has no inverse when its determinant is 0."
    else:
        p = rng.randint(2, 20)
        q = _nz(rng, -12, 20)
        _need(F(q) * a != F(p) * c)
        ask = f"For what value of k does the system of equations {joined(term(a, 'x'), term(b, 'y'))} = {_n(p)} and {joined(term(c, 'x'), 'ky')} = {_n(q)} have no solution?"
        lead = "When the determinant of the coefficients is 0, the two lines have the same slope, and here they are not the same line, so they never meet."
    return _nums(rng, ask, k, [
        (-k, f"{m(a)}k is equal to {bracket(b)} · {bracket(c)}, not to its opposite."), (b * c, f"That is {m(a)}k. Divide by {m(a)}."), (F(a * c, b), f"The product {bracket(b)} · {bracket(c)} goes with {m(a)}k. That multiplies {m(a)} and {m(c)}."), (F(a * b, c), f"The product {bracket(b)} · {bracket(c)} goes with {m(a)}k. That multiplies {m(a)} and {m(b)}."),
        (c + b - a, "The determinant uses products of entries, not sums."), (F(a, b * c), "That is upside down.")],
        f"{lead} So {m(a)}k − {bracket(b)} · {bracket(c)} = 0, which gives {m(a)}k = {m(b * c)} and k = {m(k)}.", sub=sub, tags=tags, est=105, signed=True, qtype="multi_step_math")


@retrying
def mv_vectors(rng, d):
    """Vector sums (easy), with factors (medium), the length of a combination (hard)."""
    u, v = [_nz(rng, -6, 7), _nz(rng, -6, 7)], [_nz(rng, -6, 7), _nz(rng, -6, 7)]
    if d == "easy":
        plus = rng.random() < 0.5
        s = 1 if plus else -1
        w = [u[0] + s * v[0], u[1] + s * v[1]]
        _need(w[0] != w[1])
        return _texts(rng, f"If u = {_vec(u)} and v = {_vec(v)}, what is u {'+' if plus else '−'} v?", _vec(w), [
            (_vec([u[0] - s * v[0], u[1] - s * v[1]]), f"That is u {'−' if plus else '+'} v."), (_vec([w[1], w[0]]), "The two components have changed places."), (_vec([w[0], u[1] - s * v[1]]), f"The second components are {'added' if plus else 'subtracted'} too."),
            (_vec([u[0] * v[0], u[1] * v[1]]), f"The components are {'added' if plus else 'subtracted'}, not multiplied."), (_vec([-w[0], -w[1]]), "That is v − u." if not plus else "Both signs are reversed.")],
            f"Combine the first components, {m(u[0])} {'+' if plus else '−'} {bracket(v[0])} = {m(w[0])}, and the second, {m(u[1])} {'+' if plus else '−'} {bracket(v[1])} = {m(w[1])}.", sub="vectors", tags=["vectors"], est=55)
    if d == "medium":
        a, b = rng.randint(2, 4), rng.choice([-3, -2, -1, 1, 2, 3])
        w = [a * u[0] + b * v[0], a * u[1] + b * v[1]]
        _need(w[0] != w[1])
        return _texts(rng, f"If u = {_vec(u)} and v = {_vec(v)}, what is {joined(term(a, 'u'), term(b, 'v'))}?", _vec(w), [
            (_vec([u[0] + b * v[0], u[1] + b * v[1]]), f"u has to be multiplied by {a} first."), (_vec([a * u[0] - b * v[0], a * u[1] - b * v[1]]), f"The second vector is {'added' if b > 0 else 'subtracted'}."),
            (_vec([a * (u[0] + v[0]), a * (u[1] + v[1])]) if b != a else None, f"The factor {a} belongs to u only."), (_vec([w[1], w[0]]), "The two components have changed places."),
            (_vec([w[0], a * u[1] - b * v[1]]), f"In the second component, {m(b)} · {bracket(v[1])} is {m(b * v[1])}."), (_vec([a * u[0] + b * v[0], u[1] + v[1]]), "The factors multiply the second components too.")],
            f"First components: {a} · {bracket(u[0])} {'+' if b > 0 else '−'} {f'{abs(b)} · ' if abs(b) > 1 else ''}{bracket(v[0])} = {m(w[0])}. Second components: {a} · {bracket(u[1])} {'+' if b > 0 else '−'} {f'{abs(b)} · ' if abs(b) > 1 else ''}{bracket(v[1])} = {m(w[1])}.", sub="vectors", tags=["vectors"], est=75)
    p, q, h = rng.choice([(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (6, 8, 10), (8, 6, 10), (8, 15, 17), (15, 8, 17), (9, 12, 15), (12, 9, 15)])
    w = [p * rng.choice([1, -1]), q * rng.choice([1, -1])]
    a, s = rng.choice([1, 1, 2, 3]), rng.choice([1, -1])
    v = [s * (w[0] - a * u[0]), s * (w[1] - a * u[1])]
    _need(v[0], v[1], max(map(abs, v)) <= 20)
    what = f"{'' if a == 1 else a}u {'+' if s > 0 else '−'} v"
    size = lambda x, y: math.sqrt(x * x + y * y)
    other = [a * u[0] - s * v[0], a * u[1] - s * v[1]]
    return _nums(rng, f"If u = {_vec(u)} and v = {_vec(v)}, what is the magnitude of the vector {what}?", h, [
        (p + q, "The components are not added. Square them, add the squares, and take the square root."), (h * h, "That is the square of the magnitude. Take its square root."), (abs(p - q), "The components are not subtracted. Square them, add the squares, and take the square root."),
        (int(size(*other)) if size(*other).is_integer() else None, f"That is the magnitude of {'' if a == 1 else a}u {'−' if s > 0 else '+'} v."), (max(p, q), "That is only one of the components."), (abs(w[0] + w[1]), "The components are not added. Square them, add the squares, and take the square root.")],
        f"{what} = {_vec(w)}. Its magnitude is √({bracket(w[0])}² + {bracket(w[1])}²) = √{h * h} = {h}.", sub="vectors", tags=["vectors", "magnitude"], est=100, qtype="multi_step_math")


@retrying
def mv_systems(rng, d):
    """Matrices and vectors in a situation: a total (easy), a position (medium), a position from two others (hard)."""
    if d == "easy":
        a = [rng.randint(5, 40) for _ in range(3)]
        things, p = rng.choice([(("sandwiches", "salads", "drinks"), [rng.randint(6, 9), rng.randint(4, 8), rng.randint(2, 3)]), (("pens", "notebooks", "folders"), [rng.randint(1, 2), rng.randint(3, 6), rng.randint(2, 4)]),
                                (("adult", "student", "child"), [rng.randint(10, 15), rng.randint(7, 9), rng.randint(4, 6)])])
        _need(len(set(a)) == 3, len(set(p)) == 3)
        val = sum(x * y for x, y in zip(a, p))
        sold = f"{a[0]} {things[0]}, {a[1]} {things[1]}, and {a[2]} {things[2]}"
        lead = f"A theater sells {a[0]} adult tickets, {a[1]} student tickets, and {a[2]} child tickets" if things[0] == "adult" else f"A store sells {sold}"
        return _nums(rng, f"{lead}, for ${p[0]}, ${p[1]}, and ${p[2]} each, in that order. The income is the product of the row matrix [{a[0]} {a[1]} {a[2]}] and the column matrix [{p[0]}; {p[1]}; {p[2]}]. What is the income, in dollars? {_ROWS}", val, [
            (sum(a) * sum(p), "Each number is multiplied by its own price, not by the sum of the prices."), (a[0] * p[0] + a[1] * p[1], "The third product is missing."), (a[0] * p[2] + a[1] * p[1] + a[2] * p[0], "The prices have been matched in the reverse order."),
            (sum(a) + sum(p), "Each number is multiplied by its price, not added to it."), (round(sum(a) * sum(p) / 3), "The average price does not work, because the three numbers sold are not equal.")],
            f"Multiply each number by its price, and add: {a[0]} · {p[0]} + {a[1]} · {p[1]} + {a[2]} · {p[2]} = {a[0] * p[0]} + {a[1] * p[1]} + {a[2] * p[2]} = {_n(val)}.", sub="matrix_products", tags=["matrices", "context"], est=75)
    s, w = [_nz(rng, -8, 8), _nz(rng, -8, 8)], [_nz(rng, -5, 5), _nz(rng, -5, 5)]
    at = lambda t: [s[0] + t * w[0], s[1] + t * w[1]]
    point = lambda q: f"({m(q[0])}, {m(q[1])})"
    if d == "medium":
        t = rng.randint(2, 6)
        end = at(t)
        _need(end[0] != end[1], w[0] != w[1])
        return _texts(rng, f"A robot on a coordinate grid starts at the point {point(s)} and moves with the constant velocity {_vec(w)}, in units per second. At what point is it after {t} seconds?", point(end), [
            (point(at(1)), "That is where it is after 1 second."), (point([t * w[0], t * w[1]]), "That is how far it has moved in each direction. Add this to the starting point."), (point([end[1], end[0]]), "The two coordinates have changed places."),
            (point([s[0] + t * w[1], s[1] + t * w[0]]), "The first component of the velocity changes x, and the second changes y."), (point(at(-t)), "The robot moves with the velocity, not against it."), (point([t * (s[0] + w[0]), t * (s[1] + w[1])]), f"Only the velocity is multiplied by {t}, not the starting point.")],
            f"In {t} seconds it moves {t} · {_vec(w)} = {_vec([t * w[0], t * w[1]])}. Add this to the starting point: ({joined(m(s[0]), m(t * w[0]))}, {joined(m(s[1]), m(t * w[1]))}) = {point(end)}.", sub="vectors", tags=["vectors", "context"], est=80)
    t1 = rng.randint(1, 4)
    t2 = t1 + rng.randint(2, 4)
    t3 = t2 + rng.randint(1, 5)
    p1, p2, p3 = at(t1), at(t2), at(t3)
    step = [t2 - t1, t3 - t2]
    _need(step[0] != step[1], p3[0] != p3[1], max(map(abs, p3)) <= 40)
    move = [p2[0] - p1[0], p2[1] - p1[1]]
    return _texts(rng, f"A robot moves on a coordinate grid with a constant velocity. It is at the point {point(p1)} after {count(t1, 'seconds')} and at the point {point(p2)} after {t2} seconds. At what point is it after {t3} seconds?", point(p3), [
        (point([p2[0] + move[0], p2[1] + move[1]]), f"That is where it is {step[0]} seconds after the second point, at {t2 + step[0]} seconds."), (point([p2[0] + step[1] * move[0], p2[1] + step[1] * move[1]]), f"{_vec(move)} is the movement in {step[0]} seconds. Divide it by {step[0]} to find the velocity."),
        (point([t3 * w[0], t3 * w[1]]), "That leaves out the starting point, which is not (0, 0)."), (point([p2[0] + t3 * w[0], p2[1] + t3 * w[1]]), f"From the second point only {t3} − {t2} = {count(step[1], 'seconds')} go by."), (point([p3[1], p3[0]]), "The two coordinates have changed places.")],
        f"In {step[0]} seconds it moves {_vec(move)}, so the velocity is {_vec(w)}. In the next {count(step[1], 'seconds')} it moves {_vec([step[1] * w[0], step[1] * w[1]])}, from {point(p2)} to {point(p3)}.", sub="vectors", tags=["vectors", "context"], est=110, qtype="multi_step_math")


FAMILIES = table_of(
    ("nonlinear_equations", [ne_rational, ne_radical, ne_system, ne_expressions, ne_quartic]),
    ("statistical_inference", [si_margin, si_estimate, si_generalize, si_design, si_compare]),
    ("matrices_vectors", [mv_arithmetic, mv_product, mv_determinant, mv_vectors, mv_systems]),
)
