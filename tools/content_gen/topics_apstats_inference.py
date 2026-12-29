"""AP Statistics, topic by topic (v3.21): Units 3 to 5. See topics_apstats.py.

P-values and tail areas are worked out from the printed numbers, never typed in; a draw whose
P-value lies close to the significance level, or an interval end that rounds to the value in
question, is drawn again.
"""
from __future__ import annotations

import math
from fractions import Fraction as F

from . import figures as G
from .ap_core import Degenerate, table
from .hard_stats import t_tail
from .stats_gen import dec
from .topics_apstats import cap, grid, num, p3, pct, say


def phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def P(v, places=3):
    """A probability as printed; one that rounds to 0 is given as a bound."""
    return dec(v, places) if v >= 0.5 * 10 ** -places else "less than " + dec(10.0 ** -places, places)


def D2(v):
    return dec(float(v), 2)


TSTAR = {9: {95: 2.262, 90: 1.833}, 11: {95: 2.201, 90: 1.796}, 15: {95: 2.131, 90: 1.753}, 19: {95: 2.093, 90: 1.729}, 24: {95: 2.064, 90: 1.711}, 35: {95: 2.030, 90: 1.690}, 48: {95: 2.011, 90: 1.677}}
ZSTAR = {90: 1.645, 95: 1.96, 99: 2.576}

# (the population, what some of them do, the size of the population)
POPS = [("adults in the county", "have a library card", 84000), ("students at the university", "come to campus by bus", 21000), ("customers of the bank", "use its app every week", 60000), ("residents of the town", "live near a park", 12000), ("employees of the hospital", "work at night", 4500)]
# two populations, and what a larger share of the first does in the data drawn here
TWO_POPS = [("twelfth graders", "ninth graders", "have a part-time job"), ("rural residents", "city residents", "own a dog"), ("evening customers", "morning customers", "order dessert"), ("homeowners", "renters", "have a garden"), ("members under 30", "members 30 and over", "use the climbing wall")]
# an experiment with two treatments: units, new, old, the good result
TRIALS2 = [("patients", "a new cream", "the usual cream", "are free of a rash after a week"), ("customers with a bill due", "a text reminder", "an email reminder", "pay on time"), ("seeds", "warm soil", "cool soil", "sprout within ten days"), ("students", "a practice quiz", "a second reading", "pass a test on a text")]


# =========================================================================== Unit 3

def estimators(rng, d):
    """Topic 3.1: biased and unbiased estimators."""
    sub, tags = "sampling_distributions", ["estimator", "bias"]
    names = ["Statistic A", "Statistic B", "Statistic C", "Statistic D"]
    if d != "hard":
        true = rng.randint(6, 30) * 5
        runs = rng.choice([1000, 2000, 5000])
        offs = [0, *rng.sample([-9, -7, -6, -5, 5, 6, 7, 9], 3)] if d == "easy" else [0, 0, *rng.sample([-7, -6, -5, 5, 6, 7], 2)]
        sds = rng.sample([2.1, 3.4, 4.6, 5.8, 7.2, 8.5], 4)
        if d == "medium":
            sds[1] = max(sds) + rng.choice([1.3, 2.4])                      # unbiased, but more variable than the best
            if min(sds[2:]) > sds[0]:
                raise Degenerate                                            # a biased one must look tempting
        rows = list(zip(offs, sds))
        rng.shuffle(rows)
        stim = table(f"{runs:,} random samples: the estimates from four statistics", ["", "Mean", "SD"], [[nm, str(true + o), dec(s, 1)] for nm, (o, s) in zip(names, rows)])
        lead = f"A population has a known mean of {true}. To compare four ways of estimating it, a computer takes {runs:,} random samples of the same size and works out four statistics from each. The table gives the mean and the standard deviation of the {runs:,} estimates from each statistic. "
        off = lambda o: f"Its estimates average {true + o}, {'above' if o > 0 else 'below'} the true mean of {true}. It is biased."
        if d == "easy":
            k = next(i for i, (o, _) in enumerate(rows) if o == 0)
            return say(rng, lead + "Which statistic appears to be an unbiased estimator of the population mean?", names[k], [(names[i], off(o)) for i, (o, _) in enumerate(rows) if o],
                       f"An unbiased estimator does not run too high or too low on average. The estimates of {names[k]} average {true}, the population mean. The standard deviation does not matter for bias.", stim, sub=sub, tags=tags)
        good = [i for i, (o, _) in enumerate(rows) if o == 0]
        k = min(good, key=lambda i: rows[i][1])
        notes = {i: (off(o) if o else f"It is unbiased, but its estimates vary more: the standard deviation is {dec(s, 1)} against {dec(rows[k][1], 1)}.") for i, (o, s) in enumerate(rows)}
        return say(rng, lead + "Which statistic is the best choice if the estimate must be unbiased and vary as little as possible?", names[k], [(names[i], notes[i]) for i in range(4) if i != k],
                   f"Two of the statistics average {true}, so they are unbiased. Of these, {names[k]} has the smaller standard deviation, {dec(rows[k][1], 1)}.", stim, sub=sub, tags=tags + ["variability"], est=90)
    N, n = rng.choice([(60, 5), (100, 4), (100, 9), (200, 9), (120, 11), (150, 5), (80, 9), (50, 4)])
    top = n * (N + 1) / (n + 1)
    s1 = math.sqrt(n * (N - n) * (N + 1) / ((n + 1) ** 2 * (n + 2)))
    s2 = 2 * math.sqrt((N + 1) * (N - n) / (12 * n))
    a, b = dec(top, 0), dec(s1, 0)
    stim = table(f"Estimates of N in 5,000 simulated samples (true N = {N})", ["Estimate", "Mean", "SD"], [["Largest number", a, b], ["Twice the mean, minus 1", str(N), dec(s2, 0)]])
    return say(rng, f"Raffle tickets are numbered from 1 to N, and N is to be estimated from a random sample of {n} tickets. Two estimates are tried in a simulation with N = {N}: the largest number in the sample, and twice the sample mean minus 1. What do the results in the table show?",
               "The largest number varies less, but it is biased: it tends to be too low",
               [("The largest number is the better estimate in both ways: it varies less, and it is unbiased", f"Its estimates average {a}, below {N}. A sample cannot hold a number above N, so this estimate cannot be too high."),
                ("Twice the mean, minus 1, is biased, because its estimates vary more from sample to sample", f"Variability is not bias. Its estimates average {N}, the true value, so it is unbiased."),
                ("Both estimates are unbiased, because tickets are chosen at random", f"Random sampling does not make every statistic unbiased: the largest number averages {a}, not {N}.")],
               f"Bias is about the mean of the estimates: {a} for the largest number and {N} for the other. Variability is about their standard deviation: {b} against {dec(s2, 0)}.", stim, sub=sub, tags=tags + ["variability"], est=110)


def phat_dist(rng, d):
    """Topic 3.2: the sampling distribution of a sample proportion and its conditions."""
    who, do, N = rng.choice(POPS)
    sub, tags = "sampling_distributions", ["proportion"]
    if d == "easy":
        p, n = rng.choice([(0.2, 100), (0.2, 400), (0.5, 100), (0.5, 400), (0.4, 150), (0.4, 600), (0.1, 225), (0.1, 900), (0.25, 300), (0.3, 189 * 1), (0.36, 144), (0.36, 576)])
        sd = math.sqrt(p * (1 - p) / n)
        if abs(round(sd, 3) - sd) > 1e-4:
            raise Degenerate
        O = lambda m, s: f"Mean {m}, standard deviation {s}"
        return say(rng, f"In fact {pct(p)} of all {who} {do}. For random samples of {n} of them, what are the mean and the standard deviation of the sampling distribution of the sample proportion?", O(p, p3(sd)),
                   [(O(dec(n * p), D2(n * p3f(sd))), "Those belong to the number in the sample, not to the proportion."), (O(p, dec(p * (1 - p) / n, 5)), "That is the variance. Take the square root."), (O(dec(n * p), p3(sd)), "The standard deviation is right. The mean of a sample proportion is p, not np.")],
                   f"The mean is p = {p}, and the standard deviation is √(p(1 − p)/n) = √({p} × {dec(1 - p)}/{n}) = {p3(sd)}.", sub=sub, tags=tags)
    if d == "medium":
        if rng.random() < 0.6:
            ten, big = rng.random() < 0.5, rng.random() < 0.5
            n = rng.choice([40, 60, 80, 120, 150, 200])
            size = rng.choice([4, 5, 6, 8]) * n if ten else rng.choice([15, 20, 30, 50]) * n
            p = rng.choice([v for v in (0.02, 0.04, 0.05, 0.08, 0.1, 0.15) if n * v < 9] if big else [v for v in (0.2, 0.3, 0.4, 0.6, 0.7) if n * v >= 10 and n * (1 - v) >= 10])
            K = {(False, False): "Both conditions are met", (True, False): "The 10% condition is not met, but the normality condition is", (False, True): "The normality condition is not met, but the 10% condition is", (True, True): "Neither condition is met"}
            fact = f"{n} is {pct(n / size)} of {size:,}, which is {'more' if ten else 'not more'} than 10%. np = {dec(n * p)} and n(1 − p) = {dec(n * (1 - p))}, which are {'not both' if big else 'both'} at least 10."
            return say(rng, f"A random sample of {n} is taken without replacement from the {size:,} {who}, of whom {pct(p)} {do}. Consider the 10% condition and the condition for an approximately normal sampling distribution of the sample proportion. Which statement is true?", K[ten, big],
                       [(K[k], fact) for k in K if k != (ten, big)], fact, sub=sub, tags=tags + ["conditions"], est=90)
        p, sd = rng.choice([(0.3, 0.02), (0.4, 0.03), (0.6, 0.025), (0.25, 0.04)])
        return say(rng, f"In fact {pct(p)} of all {who} {do}. For random samples of a certain size, the sample proportion has a standard deviation of {sd}. What does the standard deviation mean?", f"In samples of this size, the sample proportion typically differs from {p} by about {sd}",
                   [(f"In every sample of this size, the sample proportion is within {sd} of {p}", "A standard deviation is a typical distance, not a limit."), (f"In about {pct(sd)} of samples of this size, the sample proportion is equal to {p}", "It is a distance in the units of the proportion, not a percent of the samples."), (f"The proportion of all {who} who {do} changes by about {sd} from sample to sample", "The population proportion is fixed. It is the sample proportion that changes.")],
                   f"The sampling distribution is centered at {p}. Its standard deviation is the typical distance of a sample proportion from {p}.", sub=sub, tags=tags + ["interpretation"])
    p, n = rng.choice([(0.2, 400), (0.5, 400), (0.4, 600), (0.1, 900), (0.5, 100), (0.25, 300), (0.6, 150), (0.36, 576), (0.8, 100)])
    sd = math.sqrt(p * (1 - p) / n)
    z = rng.choice([1, 1.5, 2, 2.5]) * rng.choice([1, -1])
    c = p + z * sd
    if abs(round(c, 4) - c) > 1e-9:
        raise Degenerate
    up = rng.random() < 0.5
    ans = 1 - phi(z) if up else phi(z)
    a = abs(z)
    val = lambda v: round(v, 4)
    return num(rng, f"In fact {pct(p)} of all {who} {do}. A random sample of {n} of them is taken. What is the probability that the sample proportion is {'greater' if up else 'less'} than {dec(c, 4)}? (P(Z < {dec(a)}) = {dec(phi(a), 4)})", val(ans),
               [(val(1 - ans), "That is the area on the other side."), (val(2 * (1 - phi(a))), "That counts both tails."), (val(phi(a) - 0.5), "That is the area between the mean and the cutoff."), (val(2 * phi(a) - 1), "That is the area between the two values at that distance from the mean."), (0.5, "That would be the answer if the cutoff were the mean."), (val((1 - phi(a)) / 2), "The area in one tail is not halved again."), (val((1 + phi(a)) / 2), "Read the area straight from the z-score.")],
               f"The standard deviation is √({p} × {dec(1 - p)}/{n}) = {dec(sd, 4)}, so z = ({dec(c, 4)} − {p})/{dec(sd, 4)} = {dec(z)}. The area to the {'right' if up else 'left'} is {dec(val(ans), 4)}.", fmt=lambda v: dec(v, 4), lo=0.0001, hi=0.9999, sub=sub, tags=tags + ["normal"], est=120)


def p3f(v):
    return round(float(v), 3)


def prop_interval_conditions(rng, d):
    """Topic 3.3: conditions for a one-sample z interval for a proportion."""
    who, do, N = rng.choice(POPS)
    fail = rng.choice(["random", "ten", "counts", "none"])
    n = rng.choice([60, 80, 120, 150, 200])
    x = rng.choice([4, 6, 7, 8]) if fail == "counts" else rng.randint(n // 5, 3 * n // 5)
    if fail == "counts" and rng.random() < 0.5:
        x = n - x                                                        # too few failures, which is easier to miss
    size = rng.choice([4, 5, 6, 8]) * n if fail == "ten" else rng.choice([20, 30, 50, 80]) * n
    place = {"adults in the county": "the county fair", "students at the university": "the student center", "customers of the bank": "the main branch", "residents of the town": "the town market", "employees of the hospital": "the hospital cafeteria"}[who]
    how = f"A researcher asks {n} of them at {place}, choosing whoever has time to talk" if fail == "random" else f"A simple random sample of {n} of them is taken, without replacement"
    T = {"random": "The randomization condition is not met", "ten": "The 10% condition is not met", "counts": "The normality condition is not met", "none": "All of the conditions are met"}
    ok = {"random": f"The {n} were chosen at random.", "ten": f"{n} is not more than 10% of {size:,}.", "counts": f"There are {x} successes and {n - x} failures, both at least 10.", "none": ""}
    bad = {"random": f"People who happen to be at {place} were not chosen at random and may differ from the rest.", "ten": f"The sample is {pct(n / size)} of the {size:,}, and sampling without replacement needs at most 10%.", "counts": f"There are {x} successes and {n - x} failures, and both must be at least 10.", "none": f"The sample is random, {n} is not more than 10% of {size:,}, and the {x} successes and {n - x} failures are both at least 10."}
    return say(rng, f"There are {size:,} {who}. {how}, and {x} say that they {do}. A z interval is planned for the proportion of all {who} who {do}. Which statement about its conditions is true?", T[fail],
               [(T[k], ok[k] if k != "none" else bad[fail]) for k in T if k != fail], bad[fail], sub="confidence_intervals", tags=["conditions", "proportion"], est=90)


def many_intervals(rng, d):
    """Topic 3.4: what the confidence level says about intervals from many samples."""
    who, do, _ = rng.choice(POPS)
    sub, tags = "confidence_intervals", ["confidence_level"]
    if d == "hard":
        level, total = rng.choice([90, 95, 99, 80]), rng.choice([200, 300, 400, 500, 1000])
        miss = total * (100 - level) // 100
        return num(rng, f"In a class project, {total} students each take their own random sample of the same size from the {who} and make a {level}% confidence interval for the proportion who {do}. About how many of the {total} intervals would be expected not to contain the true proportion?", miss,
                   [(total - miss, "That is about how many would contain it."), (100 - level, f"That is a percent. Take it of {total}."), (0, "The method fails now and then: the level says how often it works."), (miss * 2, f"All of the {100 - level}% that miss are counted once."), (miss // 2 if miss % 2 == 0 else miss + 7, f"An interval can miss by being too high or too low, and both count."), (total // 2, "The level says how often the method works. It is not a matter of even chances."), (level, f"That is the percent that would contain it.")],
                   f"About {level}% of such intervals contain the true proportion, so about {100 - level}% do not: {dec((100 - level) / 100)} × {total} = {miss}.", fmt=lambda v: dec(float(v), 0), sub=sub, tags=tags)
    level, total = rng.choice([80, 90, 95]), 20
    p = rng.choice([0.3, 0.4, 0.5, 0.6])
    half = {80: 0.064, 90: 0.082, 95: 0.098}[level]
    for _ in range(200):
        cs = [round(rng.gauss(p, 0.05), 3) for _ in range(total)]
        missed = sum(abs(c - p) > half for c in cs)
        # a miss, or a hit, by less than can be seen would be unfair; and the share must differ from the level
        if not any(abs(abs(c - p) - half) < 0.007 or not p - 0.17 < c < p + 0.17 for c in cs) and missed in (1, 2, 3, 4) and missed != total * (100 - level) // 100:
            break
    else:
        raise Degenerate
    lo, hi = p - 0.3, p + 0.3
    rows = [G.line("", [(round(c - half, 3), k + 1), (round(c + half, 3), k + 1)], label_at="none") for k, c in enumerate(cs)]
    outs = [k + 1 for k, c in enumerate(cs) if abs(c - p) > half]
    alt = (f"{total} horizontal line segments, one for each interval, numbered from 1 at the bottom. A vertical dashed line marks the true proportion, {p}. " + f"All of the segments cross it except number{'s' if len(outs) > 1 else ''} " + ", ".join(map(str, outs)) + f". Horizontal axis: proportion, {dec(lo, 1)} to {dec(hi, 1)}.")
    fig = G.graph(f"{total} intervals from {total} random samples", "Proportion", "Sample", G.axis(lo, hi, ticks=[round(lo + 0.1 * k, 1) for k in range(7)]), G.axis(0, total + 1, ticks=[5, 10, 15, 20]), lines=rows, vlines=[{"x": p, "label": ""}], alt=alt)
    lead = f"In a simulation, {p} is the true proportion of {who} who {do}. A computer takes {total} random samples of the same size and draws a {level}% confidence interval from each. The dashed line marks {p}. "
    if d == "easy":
        return num(rng, lead + f"What percent of these {total} intervals contain the true proportion?", 100 * (total - missed) // total,
                   [(level, f"That is the percent expected over very many samples. Count the ones in this picture."), (100 * missed // total, "That is the percent that miss it."), (100, "Some of the intervals do not cross the dashed line."), (total - missed, f"That is the number of intervals. Write it as a percent of {total}."), (100 * (total - missed) // total - 5, "Count again the intervals that do not reach the dashed line."), (100 * (total - missed) // total + 5, "Count again the intervals that do not reach the dashed line.")],
                   f"{missed} of the {total} intervals do{'es' if missed == 1 else ''} not cross the dashed line, so {total - missed} contain the true proportion: {total - missed}/{total} = {100 * (total - missed) // total}%.", G.stimulus(fig), fmt=lambda v: f"{round(v)}%", lo=1, hi=100, step=5, sub=sub, tags=tags)
    share = 100 * (total - missed) // total
    return say(rng, lead + f"Here {total - missed} of the {total} intervals contain the true proportion. If the computer went on to take thousands of samples, about what percent of the intervals would contain it?", f"About {level}%, because that is how often the method works in the long run",
               [(f"About {share}%, because these {total} samples show how often the method works", f"Twenty intervals are too few to show the long-run rate, which is the confidence level."), (f"Close to 100%, because with thousands of samples the intervals become more accurate", "More intervals are drawn, but each one is still from a sample of the same size."), (f"About 50%, because each interval either contains the proportion or does not", "Two possible results need not be equally likely.")],
               f"The confidence level is the percent of intervals, over many random samples of the same size, that contain the true value. In a set of {total} the number varies.", G.stimulus(fig), sub=sub, tags=tags, est=90)


def name_parameter(rng, d):
    """Topic 3.5: the parameter and the hypotheses of a test about a proportion, in words."""
    who, do, N = rng.choice(POPS)
    n, p0 = rng.choice([150, 200, 250, 400]), rng.choice([20, 25, 30, 40, 60])
    way = rng.choice(["more", "fewer"])
    sub, tags = "significance_tests", ["hypotheses", "parameter"]
    lead = f"A report says that {p0}% of {who} {do}. A student thinks that the true figure is {'higher' if way == 'more' else 'lower'} and asks a random sample of {n} of them. "
    if d == "easy":
        return say(rng, lead + "What is the parameter in the student's test?", f"The proportion of all {who} who {do}",
                   [(f"The proportion of the {n} people in the sample who {do}", "That is a statistic. The test is about the population."), (f"The number of the {n} people in the sample who {do}", "That is a count in the sample. A parameter describes the population."), (f"The proportion of all {who} who were asked", f"That is the size of the sample as a share of the population, not the share who {do}.")],
                   f"A parameter is a number that describes the population: here, the proportion of all {who} who {do}. The sample proportion is used to test a claim about it.", sub=sub, tags=tags)
    sign, back = (">", "<") if way == "more" else ("<", ">")
    v = dec(p0 / 100)
    all_, some = f"p is the proportion of all {who} who {do}", f"p is the proportion of the {n} in the sample who {do}"
    O = lambda s, w: f"H₀: p = {v}; Hₐ: p {s} {v}, where {w}"
    return say(rng, lead + "Which hypotheses fit the student's question?", O(sign, all_),
               [(O(back, all_), f"The student thinks that the figure is {'higher' if way == 'more' else 'lower'}, and Hₐ states what the student thinks."), (O(sign, some), "The proportion in the sample will be known. Hypotheses are about the population."), (O(back, some), f"Hypotheses are about the population, and Hₐ states what the student thinks: a {'higher' if way == 'more' else 'lower'} figure.")],
               f"H₀ takes the value in the report, and Hₐ states what the student suspects. Both are about the proportion of all {who}.", sub=sub, tags=tags, est=80)


def prop_test_conditions(rng, d):
    """Topic 3.5: the normality condition of a one-sample z test uses the proportion in H₀."""
    who, do, N = rng.choice(POPS)
    sub, tags = "significance_tests", ["conditions", "proportion"]
    p0 = rng.choice([0.05, 0.08, 0.1, 0.2, 0.3, 0.9])
    n = rng.choice([50, 60, 80, 100, 120, 150, 200])
    e1, e2 = n * p0, n * (1 - p0)
    if abs(e1 - round(e1)) > 1e-9:
        raise Degenerate
    e1, e2 = round(e1), round(e2)
    ok = min(e1, e2) >= 10
    x = rng.randint(max(2, e1 - 9), min(n - 1, e1 + 9))                  # a sample that could come up if H₀ is about right
    seen = min(x, n - x) >= 10
    if x == e1 or (d == "hard" and ok == seen):                           # the observed counts must point the other way
        raise Degenerate
    exp, obs = f"{n}({p0}) = {e1} and {n}({dec(1 - p0)}) = {e2}", f"{x} and {n - x}"
    lead = f"A simple random sample of {n} of the {N:,} {who} is used to test H₀: p = {p0}, where p is the proportion of all of them who {do}. In the sample, {x} do. "
    if d == "medium":
        return say(rng, lead + "Which numbers are compared with 10 to check the normality condition of the z test?", f"{e1} and {e2}, the counts expected if H₀ is true",
                   [(f"{x} and {n - x}, the counts observed in the sample", "Observed counts are used for a confidence interval. A test starts from H₀, so it uses expected counts."), (f"{n}, the size of the sample", "Both the expected successes and the expected failures must be at least 10."), (f"{dec(N / n, 0)}, the population size divided by the sample size", "That is for the 10% condition, not for the shape.")],
                   f"The test supposes that H₀ is true, so the condition uses p₀: {exp}.", sub=sub, tags=tags)
    return grid(rng, lead + "Is the normality condition for the z test met?", ["Yes", "No"], [f"the expected counts are {e1} and {e2}", f"the observed counts are {obs}"], ("Yes" if ok else "No", f"the expected counts are {e1} and {e2}"),
                lambda v, r: (f"The expected counts are the ones to use, and {'both are' if ok else 'one of them is not'} at least 10." if "expected" in r else f"Observed counts are used for a confidence interval. For a test, use n·p₀ and n(1 − p₀): {exp}."),
                f"The test supposes that H₀ is true, so the condition uses the counts expected under H₀: {exp}. {'Both are at least 10.' if ok else 'They are not both at least 10.'}", sub=sub, tags=tags, est=90)


def tail_p(rng, d):
    """Topics 3.6 and 3.7: a P-value from a z statistic and the direction of the alternative."""
    who, do, _ = rng.choice(POPS)
    p0 = rng.choice([0.2, 0.25, 0.3, 0.4, 0.5, 0.6])
    z = rng.choice([0.8, 1.2, 1.4, 1.6, 1.8, 2.1, 2.3, 2.6]) * rng.choice([1, -1])
    a = abs(z)
    up, tail = round(phi(a), 4), round(1 - round(phi(a), 4), 4)
    if d == "easy":
        sign = ">" if z > 0 else "<"
        ans, where = tail, f"to the {'right' if z > 0 else 'left'} of z = {dec(z)}, the direction of Hₐ"
    elif d == "medium":
        sign, ans, where = "≠", round(2 * tail, 4), f"below −{dec(a)} and above {dec(a)}, because Hₐ has two directions"
    else:
        sign = "<" if z > 0 else ">"
        ans, where = up, f"to the {'left' if z > 0 else 'right'} of z = {dec(z)}, the direction of Hₐ"
    notes = [(tail, "That is the area in one tail" + (". Hₐ has two directions, so double it." if d == "medium" else f" beyond z = {dec(z)}, away from the direction of Hₐ.")), (round(2 * tail, 4), "That doubles the tail. Hₐ has only one direction."),
             (up, f"That is the area on the other side of z = {dec(z)}."), (round(tail / 2, 4), "The area is not halved."), (round(1 - tail / 2, 4), "The tail is not halved before it is taken from 1."), (round(up - 0.5, 4), f"That is the area between 0 and {dec(a)}."), (round(1 - 2 * tail, 4), f"That is the area between −{dec(a)} and {dec(a)}."), (0.05, "That is a common significance level, not a P-value from these data.")]
    end = {"easy": "", "medium": "", "hard": " The sample points away from Hₐ, so the P-value is large."}[d]
    return num(rng, f"A z test of H₀: p = {p0} against Hₐ: p {sign} {p0} is carried out, where p is the proportion of all {who} who {do}. The test statistic is z = {dec(z)}. What is the P-value? (P(Z < {dec(a)}) = {dec(up, 4)})", ans, notes,
               f"The P-value is the area {where}: {dec(ans, 4)}.{end}", fmt=lambda v: dec(v, 4), lo=0.0001, hi=0.9999, sub="significance_tests", tags=["p_value"], est=90)


def diff_phat_dist(rng, d):
    """Topic 3.9: the sampling distribution of a difference between two sample proportions."""
    a, b, do = rng.choice(TWO_POPS)
    p1, p2 = rng.choice([(0.5, 0.4), (0.6, 0.5), (0.3, 0.2), (0.4, 0.2), (0.7, 0.6), (0.5, 0.2), (0.45, 0.35), (0.25, 0.15)])
    n1, n2 = rng.choice([(100, 100), (200, 200), (100, 200), (150, 100), (400, 400), (250, 200), (300, 150)])
    v1, v2 = p1 * (1 - p1) / n1, p2 * (1 - p2) / n2
    sd, m = math.sqrt(v1 + v2), round(p1 - p2, 3)
    sub, tags = "two_proportions", ["sampling_distribution", "difference"]
    lead = f"In fact {pct(p1)} of all {a} and {pct(p2)} of all {b} {do}. Independent random samples of {n1} {a} and {n2} {b} are taken. "
    if d == "easy":
        return num(rng, lead + f"What is the mean of the sampling distribution of the difference in sample proportions, {a} minus {b}?", m,
                   [(-m, f"Subtract in the order asked for: {a} minus {b}."), (round((p1 + p2) / 2, 3), "That is the average of the two proportions, not their difference."), (round((n1 * p1 + n2 * p2) / (n1 + n2), 3), "That is the proportion in both samples together."), (0, "The mean is 0 only if the two population proportions are equal."), (n1 * p1 - n2 * p2, "That is a difference of counts."), (round(p1 + p2, 3), "Subtract the two proportions; do not add them.")],
                   f"The sample proportions are unbiased, so the mean of their difference is p₁ − p₂ = {p1} − {p2} = {dec(m)}.", fmt=lambda v: dec(v, 3), lo=-1, hi=1, sub=sub, tags=tags)
    if d == "medium":
        return num(rng, lead + "What is the standard deviation of the difference in sample proportions?", sd,
                   [(math.sqrt(v1) + math.sqrt(v2), "Add the variances first, and then take one square root."), (v1 + v2, "That is the variance. Take the square root."), (math.sqrt(abs(v1 - v2)), "The variances add, even though the proportions are subtracted."), (math.sqrt(v1), f"That is for the {a} alone."), (math.sqrt(v2), f"That is for the {b} alone."), (math.sqrt(m * (1 - m) / (n1 + n2)), "Each sample contributes its own p(1 − p)/n."), (sd * 2, "Recheck each part: p(1 − p)/n for each sample.")],
                   f"√(p₁(1 − p₁)/n₁ + p₂(1 − p₂)/n₂) = √({p1} × {dec(1 - p1)}/{n1} + {p2} × {dec(1 - p2)}/{n2}) = {dec(sd, 4)}.", fmt=lambda v: dec(v, 4), lo=0.00005, sub=sub, tags=tags, est=100)
    if rng.random() < 0.45:
        small = rng.random() < 0.5
        n1, n2, p1, p2 = rng.choice([(200, 40, 0.3, 0.15), (150, 60, 0.4, 0.1), (300, 50, 0.25, 0.08), (120, 30, 0.5, 0.2)] if small else [(200, 90, 0.3, 0.15), (150, 120, 0.4, 0.1), (300, 150, 0.25, 0.08), (120, 60, 0.5, 0.2)])
        counts = [n1 * p1, n1 * (1 - p1), n2 * p2, n2 * (1 - p2)]
        low = min(counts)
        yes, no = "Yes", "No"
        return grid(rng, f"In fact {pct(p1)} of all {a} and {pct(p2)} of all {b} {do}. Independent random samples of {n1} {a} and {n2} {b} are taken. Is the sampling distribution of the difference in sample proportions approximately normal?", [yes, no],
                    [f"the smallest of the four expected counts is {dec(low)}", f"both samples have at least 30 {'people' if 'household' not in a else 'members'}"], (yes if low >= 10 else no, f"the smallest of the four expected counts is {dec(low)}"),
                    lambda v, r: (f"Compare that count with 10: {dec(low)} is {'at least' if low >= 10 else 'less than'} 10." if "expected" in r else "A sample size of 30 is a guide for means. For proportions, the expected successes and failures in each sample must be at least 10."),
                    f"The expected counts are {', '.join(dec(c) for c in counts)}. " + ("All are at least 10, so the shape is approximately normal." if low >= 10 else f"One of them, {dec(low)}, is below 10, so a normal shape cannot be relied on."), sub=sub, tags=tags + ["conditions"], est=100)
    z = rng.choice([1, 1.5, 2, 2.5, -1, -1.5])
    c = round(m + z * sd, 3)
    zz = round((c - m) / sd, 2)
    val = lambda v: round(v, 4)
    tail = 1 - phi(zz)
    A = abs(zz)
    return num(rng, lead + f"The difference in sample proportions ({a} minus {b}) is approximately normal with a standard deviation of {dec(sd, 4)}. What is the probability that it is greater than {dec(c, 3)}? (P(Z < {dec(A)}) = {dec(phi(A), 4)})", val(tail),
               [(val(1 - tail), "That is the area on the other side."), (val(2 * (1 - phi(A))), "That counts both tails."), (val(phi(A) - 0.5), "That is the area between the mean and the cutoff."), (0.5, f"The mean of the difference is {dec(m)}, not {dec(c, 3)}."), (val(2 * phi(A) - 1), "That is the area between two values the same distance from the mean."), (val(tail / 2), "The area in one tail is not halved again.")],
               f"The mean of the difference is {p1} − {p2} = {dec(m)}, so z = ({dec(c, 3)} − {dec(m)})/{dec(sd, 4)} = {dec(zz)}. The area to the right is {dec(val(tail), 4)}.", fmt=lambda v: dec(v, 4), lo=0.0005, hi=0.9995, sub=sub, tags=tags, est=120)


def _two_props(rng):
    """Two samples: sizes, counts and the pooled test."""
    n1, n2 = rng.choice([(200, 200), (150, 250), (300, 200), (400, 250), (120, 180), (250, 250)])
    p1 = rng.choice([0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6])
    gap = rng.choice([0.02, 0.04, 0.06, 0.08, 0.1, 0.12, 0.15])
    x1, x2 = round(n1 * p1), round(n2 * (p1 - gap))
    pc = (x1 + x2) / (n1 + n2)
    z = (x1 / n1 - x2 / n2) / math.sqrt(pc * (1 - pc) * (1 / n1 + 1 / n2))
    return n1, n2, x1, x2, pc, z


def two_prop_ci(rng, d):
    """Topic 3.10: a two-sample z interval for a difference in proportions, and its conditions."""
    a, b, do = rng.choice(TWO_POPS)
    n1, n2, x1, x2, _, _ = _two_props(rng)
    p1, p2 = x1 / n1, x2 / n2
    sub, tags = "two_proportions", ["interval", "difference"]
    if abs(round(p1, 3) - p1) > 1e-9 or abs(round(p2, 3) - p2) > 1e-9:
        raise Degenerate
    level = rng.choice([90, 95, 99])
    zs = ZSTAR[level]
    se = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    m = p1 - p2
    I = lambda c, h: span(c - h, c + h, 3)
    if d == "medium":
        places = 4 if round(zs * round(se, 4), 3) == round(zs * se, 3) else 5       # enough digits for the margin shown
        pooled = math.sqrt(p1 * (1 - p1) / n1) + math.sqrt(p2 * (1 - p2) / n2)
        return say(rng, f"In independent random samples, {x1} of {n1} {a} and {x2} of {n2} {b} {do}. What is the {level}% confidence interval for the difference in population proportions, {a} minus {b}? (z* = {zs}, and the standard error is {dec(se, places)})", I(m, zs * se),
                   [(I(m, se), "Multiply the standard error by z*."), (I(m, 2 * zs * se), "Go one margin of error to each side of the difference, not two."), (I(p1, zs * se), f"The interval is centered at the difference, {dec(p1, 3)} − {dec(p2, 3)} = {dec(m, 3)}, not at {dec(p1, 3)}."), (I(-m, zs * se), f"Subtract in the order asked for: {a} minus {b}.")],
                   f"The difference is {dec(p1, 3)} − {dec(p2, 3)} = {dec(m, 3)}, and the margin of error is {zs} × {dec(se, places)} = {dec(zs * se, 3)}. The interval is {dec(m, 3)} ± {dec(zs * se, 3)}.", sub=sub, tags=tags, est=100)
    # hard: an experiment, or two random samples; which conditions have to be checked
    trial = rng.random() < 0.5
    units, new, old, good = rng.choice(TRIALS2)
    cond_t = "The treatments were assigned at random, and each group has at least 10 successes and 10 failures"
    cond_s = "The two samples are random and independent, each is at most 10% of its population, and each has at least 10 successes and 10 failures"
    if trial:
        scene = f"In an experiment, chance decides which of 300 {units} who agree to take part get {new} and which get {old}. A two-sample z interval is planned for the difference in the proportions that {good}.".replace("seeds who agree to take part", "seeds")
        right, wrong = cond_t, [(cond_s, "Nobody was sampled from two populations here. In a randomized experiment the 10% condition is not needed."), ("The treatments were assigned at random, and each group has at least 30 " + units.split(" with")[0], "A size of 30 is a guide for means. For proportions, count the successes and the failures in each group."),
                                ("The treatments were assigned at random, and the two sample proportions are at least 0.10 apart", "The size of the difference is what the interval estimates. It is not a condition.")]
        why = "In a randomized experiment the random assignment takes the place of random sampling, and the 10% condition does not apply. The counts in both groups must still be at least 10."
    else:
        scene = f"To compare the proportions of {a} and {b} who {do}, a researcher takes a sample from each population without replacement. A two-sample z interval is planned."
        right, wrong = cond_s, [(cond_t, "No treatment is assigned here. Two populations are sampled."), ("The two samples are random and independent, each is at most 10% of its population, and both have the same size", "The samples may differ in size. What matters is the number of successes and failures in each."),
                                ("The two samples are random and independent, each is at most 10% of its population, and each has at least 30 members", "A size of 30 is a guide for means. For proportions, count the successes and the failures.")]
        why = "Two samples without replacement need all three: random and independent samples, the 10% condition for each, and at least 10 successes and 10 failures in each."
    return say(rng, scene + " Which conditions have to be met?", right, wrong, why, sub=sub, tags=tags + ["conditions"], est=90)


def diff_prop_meaning(rng, d):
    """Topic 3.11: interpret an interval for a difference in proportions and judge a claim with it."""
    a, b, do = rng.choice(TWO_POPS)
    level = rng.choice([90, 95, 99])
    sub, tags = "two_proportions", ["interval", "interpretation"]
    if d == "easy":
        zero = rng.random() < 0.5
        lo, hi = (-rng.randint(1, 5), rng.randint(3, 12)) if zero else (rng.randint(1, 5), rng.randint(8, 16))
        if (lo + hi) % 2 or lo + hi == 0:
            raise Degenerate
        f = lambda v: dec(v / 100)
        return grid(rng, f"From independent random samples, a {level}% confidence interval for the difference in the proportions who {do} ({a} minus {b}) is {f(lo)} to {f(hi)}. Does it give convincing evidence that the two population proportions differ?", ["Yes", "No"],
                    [f"0 {'is' if zero else 'is not'} in the interval", f"the center of the interval, {f((lo + hi) / 2)}, is not 0"], ("No" if zero else "Yes", f"0 {'is' if zero else 'is not'} in the interval"),
                    lambda v, r: (("A difference of 0 is one of the plausible values, so a difference is not shown." if zero else "No difference, 0, is not among the plausible values, so a difference is shown.") if "is in" in r or "is not in" in r else "The center is only the difference between the samples. Look at the whole interval, which allows for chance."),
                    f"The interval holds the plausible values of the difference. " + ("Since 0 is one of them, the two proportions may be equal." if zero else "Since 0 is not one of them, there is convincing evidence of a difference."), sub=sub, tags=tags)
    lo = rng.randint(2, 8)
    hi = lo + rng.choice([6, 8, 10])
    f = lambda v: dec(v / 100)
    if d == "medium":
        O = lambda x, y: f"We are {level}% confident that the proportion who {do} is {f(lo)} to {f(hi)} higher among all {x} than among all {y}"
        return say(rng, f"From independent random samples, a {level}% confidence interval for the difference in the proportions who {do} ({a} minus {b}) is {f(lo)} to {f(hi)}. Which is a correct interpretation?", O(a, b),
                   [(O(b, a), f"The interval is for {a} minus {b}, and it is above 0, so the first proportion is the higher one."), (f"We are {level}% confident that between {f(lo)} and {f(hi)} of all {a} {do}", "The interval is about a difference between two proportions, not about one of them."), (f"We are {level}% confident that the difference between the two sample proportions is between {f(lo)} and {f(hi)}", "The difference between the samples is known. The interval estimates the difference between the populations.")],
                   f"The interval estimates the difference between the two population proportions, {a} minus {b}. All of it is above 0.", sub=sub, tags=tags, est=90)
    claim = rng.choice([v for v in range(3, hi - 1) if v != lo and abs(v - (lo + hi) / 2) >= 1])
    inside = claim > lo
    center = (lo + hi) / 2
    return grid(rng, f"From independent random samples, a {level}% confidence interval for the difference in the proportions who {do} ({a} minus {b}) is {f(lo)} to {f(hi)}. A writer claims that the proportion is more than {f(claim)} higher among {a}. Does the interval give convincing evidence for the claim?", ["Yes", "No"],
                [(r1 := f"some of the plausible values in the interval are {f(claim)} or less" if inside else f"every plausible value in the interval is greater than {f(claim)}"), f"the difference between the samples is {f(center)}, " + ("more" if center > claim else "less") + f" than {f(claim)}"], ("No" if inside else "Yes", r1),
                lambda v, r: ((f"Values such as {f(lo)} are plausible, so the claim is not established." if inside else f"Even the lowest plausible value, {f(lo)}, is greater than {f(claim)}, so the claim is supported.") if "in the interval" in r else "The difference between two samples does not allow for chance. The whole interval has to agree with the claim."),
                f"The claim is supported only if the whole interval lies above {f(claim)}. It runs from {f(lo)} to {f(hi)}.", sub=sub, tags=tags + ["claim"], est=100)


def two_prop_test_setup(rng, d):
    """Topic 3.12: hypotheses, procedure and conditions for a test of two proportions."""
    sub, tags = "two_proportions", ["hypotheses"]
    units, new, old, good = rng.choice(TRIALS2)
    a, b, do = rng.choice(TWO_POPS)
    if d == "easy":
        two = rng.random() < 0.5
        lead = f"A researcher wonders whether the proportion who {do} is {'different' if two else 'higher'} among {a} {'and' if two else 'than'} among {b}, and takes a random sample from each group. Let p₁ be the proportion of all {a} who {do}, and p₂ the proportion of all {b}. "
        S = "≠" if two else ">"
        wrong = [(f"H₀: p₁ {S} p₂; Hₐ: p₁ = p₂", "The null hypothesis states that there is no difference."), (f"H₀: p₁ = p₂; Hₐ: p₁ {'>' if two else '≠'} p₂", "The question names no direction." if two else "The question names a direction: higher among the first group."), (f"H₀: p₁ = p₂; Hₐ: p₁ < p₂", "The question names no direction." if two else "That is the other direction: p₁ is for " + a + ".")]
        return say(rng, lead + "Which hypotheses fit the question?", f"H₀: p₁ = p₂; Hₐ: p₁ {S} p₂", wrong, "H₀ states that the two population proportions are equal. " + ("“Different” names no direction, so Hₐ uses ≠." if two else f"“Higher among {a}” means p₁ > p₂."), sub=sub, tags=tags)
    if d == "medium":
        n1, n2, x1, x2 = rng.choice([(40, 60, 9, 11), (50, 50, 12, 8), (80, 40, 14, 10), (60, 90, 18, 12), (70, 50, 16, 8), (40, 80, 7, 11), (30, 60, 5, 13), (25, 75, 4, 16), (30, 50, 4, 12)])
    else:
        n1, n2 = rng.choice([30, 40, 50, 60, 80]), rng.choice([40, 50, 60, 80, 90, 120])
        x1, x2 = rng.randint(6, n1 // 3), rng.randint(6, n2 // 3)
    pc = F(x1 + x2, n1 + n2)
    exp = [n1 * pc, n1 * (1 - pc), n2 * pc, n2 * (1 - pc)]
    E = ", ".join(dec(float(v), 1) for v in exp)
    lead = f"Chance decides which of {n1 + n2} {units} get {new} ({n1}) and which get {old} ({n2}). Of these, {x1} with {new} and {x2} with {old} {good}. "
    if d == "medium":
        return num(rng, lead + f"A test of equal proportions uses the combined proportion. How many with {new} would be expected to be among those that {good}, if the two proportions are equal?".replace("How many with", "If the two proportions are equal, how many of those with").replace(" would be expected to be among those that " + good + ", if the two proportions are equal?", f" would be expected to {_infinitive(good)}?"), float(exp[0]),
                   [(x1, "That is the observed number. The expected number uses the combined proportion."), (float(exp[2]), f"That is the expected number for {old}."), ((x1 + x2) / 2, f"The groups differ in size, so the {x1 + x2} are not split in half."), (float(exp[1]), f"That is the number expected not to."), (x1 + x2, "That is the number in both groups together."), (n1 / 2, "The combined proportion is not one half.")],
                   f"The combined proportion is ({x1} + {x2})/({n1} + {n2}) = {p3(pc)}. For the {n1} with {new}: {n1} × {p3(pc)} {'=' if (1000 * pc).denominator == 1 and (10 * exp[0]).denominator == 1 else '≈'} {dec(float(exp[0]), 1)}.", fmt=lambda v: dec(v, 1), sub=sub, tags=["pooled", "conditions"], est=100)
    ok = min(exp) >= 10
    k = exp.index(min(exp))
    low = dec(float(exp[k]), 1)
    obs = min(x1, n1 - x1, x2, n2 - x2)
    if abs(float(exp[k]) - 10) < 0.3 or (obs >= 10) == ok:
        raise Degenerate
    r1, r2 = f"the smallest of the four counts expected with the combined proportion is {low}", f"the smallest of the four observed counts is {obs}"
    return grid(rng, lead + "A two-sample z test of equal proportions is planned. Is its normality condition met?", ["Yes", "No"], [r1, r2], ("Yes" if ok else "No", r1),
                lambda v, r: (f"Compare that count with 10: {low} is {'at least' if ok else 'less than'} 10." if "expected" in r else f"The test supposes equal proportions, so it uses the combined proportion, {p3(pc)}, for both groups. The smallest expected count is {low}."),
                f"The combined proportion is {x1 + x2}/{n1 + n2} = {p3(pc)}, and the expected counts are {E}. {'All are at least 10.' if ok else f'One of them, {low}, is less than 10.'}", sub=sub, tags=["pooled", "conditions"], est=110)


def _infinitive(clause):
    return {"are free of a rash after a week": "be free of a rash after a week"}.get(clause, clause)


def two_prop_conclude(rng, d):
    """Topic 3.13: carry out and interpret a test for a difference in proportions."""
    a, b, do = rng.choice(TWO_POPS)
    n1, n2, x1, x2, pc, z = _two_props(rng)
    pv = 1 - phi(z)
    if not 0.0015 < pv < 0.3 or 0.035 < pv < 0.065:
        raise Degenerate
    reject = pv < 0.05
    sub, tags = "two_proportions", ["test", "conclusion"]
    lead = f"In independent random samples, {x1} of {n1} {a} and {x2} of {n2} {b} {do}. "
    claim = f"the proportion of all {a} who {do} is greater than that of all {b}"
    if d == "easy":
        return grid(rng, lead + f"A test of H₀: p₁ = p₂ against Hₐ: p₁ > p₂, where p₁ is for {a}, gives a P-value of {P(pv)}. What should be concluded at α = 0.05?", [f"There is convincing evidence that {claim}", f"There is not convincing evidence that {claim}"],
                    [f"{P(pv)} is {'less' if reject else 'greater'} than 0.05", f"{dec(x1 / n1, 3)} is greater than {dec(x2 / n2, 3)}"], (f"There is {'' if reject else 'not '}convincing evidence that {claim}", f"{P(pv)} is {'less' if reject else 'greater'} than 0.05"),
                    lambda v, r: ("A small P-value is evidence for Hₐ, and a large one is not." if "0.05" in r else "The sample proportions alone do not settle it: two samples nearly always differ a little. Compare the P-value with α."),
                    f"The P-value, {P(pv)}, is {'less' if reject else 'greater'} than 0.05, so H₀ is {'rejected' if reject else 'not rejected'}.", sub=sub, tags=tags)
    if d == "medium":
        diff = dec(x1 / n1 - x2 / n2, 3)
        return say(rng, lead + f"The difference in sample proportions is {diff}. A test of H₀: p₁ = p₂ against Hₐ: p₁ > p₂, where p₁ is for {a}, gives a P-value of {P(pv)}. Which is a correct interpretation of the P-value?", f"If the two population proportions were equal, the probability of a sample difference of {diff} or more would be {P(pv)}",
                   [(f"Given these samples, the probability that the two population proportions are equal is {P(pv)}, and the probability that the first is greater is {dec(1 - pv, 3)}", "The P-value is worked out by supposing that they are equal. It is not the probability that they are."), (f"If the first population proportion were {diff} greater, the probability of these samples would be {P(pv)}", "The P-value supposes H₀: no difference between the populations."), (f"If the samples were taken again, the probability of a difference other than {diff} would be {P(pv)}", "It is the probability of a difference at least this large, if H₀ is true.")],
                   f"The P-value supposes that H₀ is true, so that p₁ = p₂. It is the probability of a difference at least as large as the one observed, {diff}.", sub=sub, tags=["test", "p_value"], est=90)
    units, new, old, good = rng.choice(TRIALS2)
    n = rng.choice([150, 200, 250])
    x1, x2 = round(n * rng.choice([0.5, 0.55, 0.6, 0.65])), 0
    x2 = x1 - round(n * rng.choice([0.03, 0.04, 0.12, 0.15]))
    pc = (x1 + x2) / (2 * n)
    z = (x1 - x2) / n / math.sqrt(2 * pc * (1 - pc) / n)
    big = z > 1.645
    if abs(z - 1.645) < 0.25:
        raise Degenerate
    wrongz = (x1 - x2) / n / math.sqrt(pc * (1 - pc) / n)
    O = lambda v, e: f"z = {D2(v)}, and there is {'' if e else 'not '}convincing evidence that {new} raises the proportion"
    fact = f"The combined proportion is {x1 + x2}/{2 * n} = {p3(pc)} and the standard error is √({p3(pc)} × {p3(1 - pc)} × (1/{n} + 1/{n})) = {dec(z and (x1 - x2) / n / z, 4)}."
    if (wrongz > 1.645) == big and rng.random() < 0.5 and not big:
        raise Degenerate
    return say(rng, f"Chance decides which of {2 * n} {units} get {new} and which get {old}, {n} in each group. {x1} with {new} and {x2} with {old} {good}. For a one-sided test of equal proportions at α = 0.05, the critical value is z = 1.645. What does the test show?", O(z, big),
               [(O(z, not big), f"{D2(z)} is {'greater' if big else 'less'} than 1.645. A larger z is stronger evidence."), (O(wrongz, big), "Both groups contribute to the standard error: use 1/n₁ + 1/n₂."), (O(wrongz, not big), "Both groups contribute to the standard error, and a z beyond the critical value is evidence against H₀.")],
               f"{fact} z = ({dec(x1 / n, 3)} − {dec(x2 / n, 3)}) ÷ {dec((x1 - x2) / n / z, 4)} = {D2(z)}, which is {'greater' if big else 'less'} than 1.645.", sub=sub, tags=["test", "experiment"], est=130)


CHI_TABLE = {1: (2.71, 3.84, 5.02, 6.63), 2: (4.61, 5.99, 7.38, 9.21), 3: (6.25, 7.81, 9.35, 11.34), 4: (7.78, 9.49, 11.14, 13.28), 6: (10.64, 12.59, 14.45, 16.81), 8: (13.36, 15.51, 17.53, 20.09)}
CHI_TAILS = ("0.10", "0.05", "0.025", "0.01")
CHI_SCENES = [("age group", "favorite kind of music"), ("region", "main source of heat"), ("kind of job", "way of getting to work"), ("grade", "choice of language class"), ("size of household", "kind of pet")]


def chi_table(rng, d):
    """Topics 3.14 and 3.15: chi-square distributions, and a P-value from the table."""
    sub, tags = "conclusions", ["chi_square", "p_value"]
    v1, v2 = rng.choice(CHI_SCENES)
    if d == "easy":
        q, a, wrong, why = rng.choice([
            ("Which describes the shape of a chi-square distribution with 3 degrees of freedom?", "Skewed to the right, with no values below 0", [("Symmetric, with its center at 0", "That describes a t or a standard normal distribution."), ("Skewed to the left, with no values above 3", "The long tail is on the right, and values can be greater than 3."), ("Uniform, with every value from 0 to 3 equally likely", "Large values are rarer than small ones.")], "A chi-square statistic adds squares, so it cannot be negative. Large values are possible but rare, which gives a long right tail."),
            ("As the degrees of freedom increase, how does the shape of a chi-square distribution change?", "It becomes less skewed", [("It becomes more skewed to the right", "It is the other way around: the skew is strongest with few degrees of freedom."), ("It becomes more skewed to the left", "It is always skewed to the right, but less and less."), ("It stays the same and moves to the left", "The distribution moves to the right, and its shape changes.")], "With more degrees of freedom the long right tail matters less, and the curve looks more symmetric."),
            ("In a chi-square test, which values of the statistic are evidence against the null hypothesis?", "Only large values, in the right tail", [("Only values near 0, in the left tail", "A value near 0 means that the observed counts are close to the expected ones."), ("Very large and very small values, in both tails", "A small value means a close match with H₀. It is not evidence against it."), ("Only negative values, below the center", "A chi-square statistic cannot be negative.")], "The statistic grows as the observed counts move away from the expected ones, in either direction."),
            ("A chi-square statistic comes out as 0. What does this say about the two-way table?", "Every observed count equals its expected count", [("Every observed count is 0", "The statistic uses differences between observed and expected counts."), ("The two variables are strongly associated", "A strong association gives a large statistic."), ("The table has 0 degrees of freedom", "The degrees of freedom depend on the number of rows and columns.")], "Each cell adds (observed − expected)² ÷ expected. The sum is 0 only if every difference is 0."),
        ])
        return say(rng, q, a, wrong, why, sub=sub, tags=["chi_square", "distribution"])
    r, c = rng.choice([(2, 2), (2, 3), (2, 4), (3, 3), (2, 5), (3, 4), (4, 3), (3, 5), (5, 2)])
    df = (r - 1) * (c - 1)
    row = CHI_TABLE[df]
    k = rng.randrange(5)                                                    # which gap of the table the statistic falls in
    lo, hi = ((row[0] * 0.7, row[0]) if k == 0 else (row[3], row[3] * 1.4) if k == 4 else (row[k - 1], row[k]))
    x = round(lo + (hi - lo) * rng.uniform(0.3, 0.7), 1)
    words = ["Greater than 0.10", "Between 0.05 and 0.10", "Between 0.025 and 0.05", "Between 0.01 and 0.025", "Less than 0.01"]
    dfs = [q for q in sorted({df, r * c - 1, r + c - 2, r - 1, c - 1, 1, 2, 3, 4, 6, 8}) if q in CHI_TABLE]
    near = [df] + [q for q in dfs if q != df]
    show = sorted(near[:1] + sorted(near[1:], key=lambda q: abs(q - df))[:3])
    stim = table("Chi-square critical values, by the area to the right", ["df", *CHI_TAILS], [[str(q), *(f"{v:.2f}" for v in CHI_TABLE[q])] for q in show])
    lead = f"A chi-square test of independence for {v1} ({r} categories) and {v2} ({c} categories) gives χ² = {x}. The table gives critical values. "
    if d == "medium":
        note = lambda j: f"Read the row for {df} degree{'s' if df > 1 else ''} of freedom: {x} is " + (f"below {row[0]:.2f}." if k == 0 else f"above {row[3]:.2f}." if k == 4 else f"between {row[k - 1]:.2f} and {row[k]:.2f}.")
        others = sorted((j for j in range(5) if j != k), key=lambda j: abs(j - k))[:4]
        return say(rng, lead + "What does the table show about the P-value?", words[k], [(words[j], note(j)) for j in others],
                   f"df = ({r} − 1)({c} − 1) = {df}. In that row {note(0).split(': ', 1)[1]} The areas at the top of the table then show that the P-value is {words[k][0].lower() + words[k][1:]}.", stim, sub=sub, tags=tags, est=90)
    yes = x > row[1]
    alt = [q for q in show if q != df and (x > CHI_TABLE[q][1]) != yes]
    if not alt:
        raise Degenerate                                                    # a wrong row must lead to the wrong conclusion
    q = alt[0]
    V = {True: f"There is convincing evidence of an association between {v1} and {v2}", False: f"There is not convincing evidence of an association between {v1} and {v2}"}
    R = lambda g: f"{x} is {'greater' if x > CHI_TABLE[g][1] else 'less'} than the critical value {CHI_TABLE[g][1]:.2f}, with df = {g}"
    slip = f"{x} is greater than 0.05, the significance level"
    return say(rng, lead + "What should be concluded at α = 0.05?", f"{V[yes]}, because {R(df)}.",
               [(f"{V[not yes]}, because {R(q)}.", f"There are (rows − 1)(columns − 1) = ({r} − 1)({c} − 1) = {df}, the degrees of freedom."), (f"{V[not yes]}, because {R(df)}.", "A statistic beyond the critical value is evidence of an association; one below it is not."), (f"{V[yes]}, because {slip}.", "It is the P-value that is compared with 0.05. The statistic is compared with the critical value.")],
               f"df = ({r} − 1)({c} − 1) = {df}, and {R(df).split(', with')[0]}, so H₀ is {'rejected' if yes else 'not rejected'}.", stim, sub=sub, tags=["chi_square", "conclusion"], est=110)



# =========================================================================== Unit 4

# (what is measured, the population, unit, means, standard deviations)
ONE_MEAN = [("waiting time", "riders of the bus line", "minutes", (8, 16), (2.4, 3.2, 4.0)), ("weight", "melons in the field", "pounds", (6, 14), (1.2, 1.8, 2.4)), ("length", "trout in the lake", "inches", (10, 18), (1.5, 2.1, 2.7)), ("daily homework time", "students at the school", "minutes", (50, 90), (15, 18, 24))]
# (scene, first minus second, what is measured, unit, what a positive mean difference would show)
MATCHED = [("Each of {n} typists types the same page on an old keyboard and on a new one, in random order.", "old minus new", "typing time", "seconds", "typists are faster on the new keyboard", ("old", "new")), ("Each of {n} runners runs 400 meters in old shoes and in new shoes, in random order.", "old minus new", "running time", "seconds", "runners are faster in the new shoes", ("old", "new")),
           ("Each of {n} patients rates a pain from 0 to 100 before and after a treatment.", "before minus after", "pain rating", "points", "the pain is less after the treatment", ("before", "after")), ("Each of {n} volunteers takes a memory test with music and in silence, in random order.", "silence minus music", "score", "points", "volunteers remember more in silence", ("silence", "music"))]
# two independent groups: names, what is measured, unit, means, standard deviations
TWO_MEAN = [("commuters who drive", "commuters who take the train", "travel time", "minutes", ((38, 33), (42, 36), (35, 31)), ((9, 12), (8, 10), (12, 9))), ("apples from the east orchard", "apples from the west orchard", "weight", "grams", ((172, 165), (168, 160), (181, 175)), ((15, 18), (20, 16), (12, 18))),
            ("twelfth graders", "ninth graders", "time spent on homework in a day", "minutes", ((84, 75), (78, 70), (90, 82)), ((24, 20), (18, 21), (25, 28))), ("batteries of brand A", "batteries of brand B", "lifetime", "hours", ((46, 43), (52, 48), (41, 39)), ((6, 5), (8, 7), (5, 6)))]


def N1(v):
    return dec(float(v), 1)


def fixed(v, places=2):
    """A number with all its decimal places, for the ends of an interval: 1.40 to 7.00."""
    v = round(float(v) + math.copysign(1e-9, v), places) or 0.0
    return f"{v:.{places}f}".replace("-", "−")


def span(a, b, places=2):
    return f"{fixed(a, places)} to {fixed(b, places)}"


def paired_interval(rng, d):
    """Topic 4.2: a one-sample t interval for a population mean difference."""
    scene, order, what, unit, shows, (one, two) = rng.choice(MATCHED)
    sub, tags = "t_intervals", ["paired", "interval"]
    if d == "easy":
        n = 5
        diffs = [rng.randint(-3, 9) for _ in range(n)]
        diffs[-1] += (-sum(diffs)) % n
        base = [rng.randint(40, 75) for _ in range(n)]
        if sum(diffs) == 0 or diffs[-1] > 12 or len(set(diffs)) < 4:
            raise Degenerate
        first = [b + v for b, v in zip(base, diffs)] if order.startswith(one) else base
        second = [a - v for a, v in zip(first, diffs)]
        m = F(sum(diffs), n)
        stim = table(f"{cap(what)}, in {unit}", ["Person", cap(one), cap(two)], [[str(i + 1), str(a), str(b)] for i, (a, b) in enumerate(zip(first, second))])
        size = [abs(v) for v in diffs]
        return num(rng, scene.format(n=n) + f" The table gives the results. What is the point estimate of the population mean difference, {order}?", m,
                   [(-m, f"Subtract in the order asked for: {order}."), (sum(diffs), f"That is the sum of the differences. Divide it by {n}."), (F(sum(size), n), "Keep the sign of each difference when you average them."), (sorted(diffs)[n // 2], "That is the median of the differences."), (max(diffs), "That is the largest difference."), (m + 1, "Find the five differences again, each with its sign, and average them."), (m - 1, "Find the five differences again, each with its sign, and average them."), (F(sum(diffs), n - 1), f"Divide by the {n} pairs, not by {n - 1}.")],
                   "The differences are " + ", ".join(dec(v) for v in diffs) + f". Their mean is {sum(diffs)}/{n} = {N1(m)}.".replace("-", "−"), stim, fmt=N1, sub=sub, tags=tags, est=100)
    df = rng.choice([9, 15, 24, 35, 48])
    n, level = df + 1, rng.choice([90, 95])
    t = TSTAR[df][level]
    m, s = rng.choice([1.2, 1.8, 2.4, 3.1, 4.2]), rng.choice([2.5, 3.6, 4.8, 6.4])
    se = s / math.sqrt(n)
    I = lambda c, h: span(c - h, c + h)
    if d == "medium":
        return say(rng, scene.format(n=n) + f" The {n} differences ({order}) have a mean of {m} {unit} and a standard deviation of {s} {unit}, with no strong skewness or outliers. What is the {level}% confidence interval for the population mean difference? (t* = {t} for {df} degrees of freedom)", I(m, t * se),
                   [(I(m, se), "Multiply the standard error by t*."), (I(m, t * s), f"Use the standard error, {s}/√{n}, not the standard deviation."), (I(m, t * s / n), f"Divide by √{n}, not by {n}."), (I(0, t * se), "Center the interval at the mean of the differences, not at 0.")],
                   f"The standard error is {s}/√{n} = {dec(se, 3)}, and the margin of error is {t} × {dec(se, 3)} = {D2(t * se)}. The interval is {m} ± {D2(t * se)}.", sub=sub, tags=tags, est=100)
    s1 = rng.choice([9.4, 11.2, 13.5])
    s2 = round(s1 + rng.choice([-1.3, -0.8, 0.9, 1.4]), 1)
    both = math.sqrt(s1 * s1 / n + s2 * s2 / n)
    if abs(math.sqrt(s1 * s1 + s2 * s2) / math.sqrt(n) / s - 1) < 0.25:
        raise Degenerate                                               # a wrong interval next to the right one
    return say(rng, scene.format(n=n) + f" The standard deviation of the {n} results is {s1} {unit} for “{one}” and {s2} {unit} for “{two}”. The {n} differences ({order}) have a mean of {m} {unit} and a standard deviation of {s} {unit}. Which is a {level}% confidence interval for the mean difference? (t* = {t} for {df} degrees of freedom)", I(m, t * se),
               [(I(m, t * both), f"That treats the two lists as independent samples. The same {scene.split('Each of {n} ')[1].split()[0]} gave both, so use the {n} differences."), (I(m, t * s1 / math.sqrt(n)), f"That uses the standard deviation for “{one}” alone. Use that of the differences, {s}."), (I(m, t * math.sqrt(s1 * s1 + s2 * s2) / n), "Work with the one list of differences, and divide its standard deviation by √n.")],
               f"The results come in pairs, so only the differences are used: standard error {s}/√{n} = {dec(se, 3)}, margin of error {t} × {dec(se, 3)} = {D2(t * se)}. Results of the same person go together, which is why the differences vary less than the two lists.", sub=sub, tags=tags, est=130)


def mean_interval_meaning(rng, d):
    """Topic 4.3: what a t interval says about a mean or a mean difference."""
    level = rng.choice([90, 95, 99])
    sub, tags = "t_intervals", ["interval", "interpretation"]
    if d == "easy":
        what, pop, unit, (lo_, hi_), sds = rng.choice(ONE_MEAN)
        m = rng.randint(lo_, hi_) + rng.choice([0, 0.4, 0.6])
        h = rng.choice([0.6, 0.8, 1.2]) if hi_ < 40 else rng.choice([3.2, 4.4])
        a, b = fixed(m - h, 1), fixed(m + h, 1)
        return say(rng, f"From a random sample, a {level}% confidence interval for the mean {what} of the {pop} is {a} to {b} {unit}. Which is a correct interpretation?", f"We are {level}% confident that the mean {what} of all the {pop} is between {a} and {b} {unit}",
                   [(f"{level}% of all the {pop} have a {what} between {a} and {b} {unit}", "The interval is about the mean, not about single values. Single values are far more spread out."), (f"We are {level}% confident that the mean {what} in this one random sample of the {pop} is between {a} and {b} {unit}", "The sample mean is known: it is the center of the interval."), (f"{level}% of all random samples of this size would have a mean {what} that lies between {a} and {b} {unit}", "Other samples give other intervals. The level says how many of those contain the population mean.")],
                   "The interval estimates the population mean. The confidence is in the method that produced it.", sub=sub, tags=tags)
    scene, order, what, unit, shows, _ = rng.choice(MATCHED)
    n = rng.choice([12, 16, 20, 25, 36])
    if d == "medium":
        zero = rng.random() < 0.5
        a, b = (-rng.randint(2, 9) / 10, rng.randint(12, 30) / 10) if zero else (rng.randint(2, 9) / 10, rng.randint(22, 45) / 10)
        r1 = f"0 {'is' if zero else 'is not'} between {fixed(a, 1)} and {fixed(b, 1)}"
        r2 = f"most of the values in the interval are greater than 0" if zero else f"the interval is {N1(b - a)} {unit} wide"
        return grid(rng, scene.format(n=n) + f" A {level}% confidence interval for the mean difference in {what} ({order}) is {span(a, b, 1)} {unit}. Does it give convincing evidence of a difference, on average?", ["Yes", "No"], [r1, r2], ("No" if zero else "Yes", r1),
                    lambda v, r: (("A mean difference of 0 is among the plausible values, so a difference is not shown." if zero else "A mean difference of 0 is not plausible, so a difference is shown.") if r == r1 else ("Every value in the interval is plausible, 0 among them." if zero else "The width shows how precise the estimate is, not whether there is a difference.")),
                    "The interval holds the plausible values of the mean difference. " + ("Since 0 is one of them, there may be no difference." if zero else f"All of them are above 0: {shows}, on average."), sub=sub, tags=tags + ["paired"], est=90)
    a = rng.randint(11, 30) / 10
    b = a + rng.choice([1.6, 2.0, 2.4])
    c = rng.choice([1, 2, 3])
    inside = c >= a
    if not a < b or c >= b - 0.3 or abs(c - a) < 0.1 or abs((a + b) / 2 - c) < 0.1:
        raise Degenerate
    r1 = f"some of the plausible values are {c} or less" if inside else f"even the lowest plausible value, {fixed(a, 1)}, is greater than {c}"
    r2 = f"the mean of the {n} differences is {N1((a + b) / 2)}, which is {'more' if (a + b) / 2 > c else 'less'} than {c}"
    return grid(rng, scene.format(n=n) + f" A {level}% confidence interval for the mean difference in {what} ({order}) is {span(a, b, 1)} {unit}. Is there convincing evidence that the mean difference is more than {c} {unit if c > 1 else unit[:-1]}?", ["Yes", "No"], [r1, r2], ("No" if inside else "Yes", r1),
                lambda v, r: ((f"The interval starts at {fixed(a, 1)}, so a mean difference of {c} is still plausible." if inside else f"The whole interval lies above {c}, so the claim is supported.") if r == r1 else "The mean of the sample does not allow for chance. Look at the whole interval."),
                f"The claim needs the whole interval to lie above {c}. The interval runs from {span(a, b, 1)}.", sub=sub, tags=tags + ["claim"], est=100)


def mean_test_setup(rng, d):
    """Topic 4.4: hypotheses, procedure and conditions for a mean or a mean difference."""
    scene, order, what, unit, shows, (one, two) = rng.choice(MATCHED)
    n = rng.choice([12, 15, 18, 20, 25])
    lead = scene.format(n=n)
    sub, tags = "t_tests", ["paired"]
    if d == "easy":
        flip = rng.random() < 0.5                                       # the order of subtraction decides the direction
        name = f"{two} minus {one}" if (order.startswith(one)) == flip else f"{one} minus {two}"
        pos = name == order
        S, B = (">", "<") if pos else ("<", ">")
        return say(rng, lead + f" The question is whether {shows}, on average. Let μ be the population mean of the differences, {name}. Which hypotheses fit the question?", f"H₀: μ = 0; Hₐ: μ {S} 0",
                   [(f"H₀: μ = 0; Hₐ: μ {B} 0", f"With the differences taken as {name}, that would mean the opposite."), (f"H₀: μ {S} 0; Hₐ: μ = 0", "The null hypothesis states that there is no difference on average."), ("H₀: μ = 0; Hₐ: μ ≠ 0", "The question names a direction, so Hₐ has one too.")],
                   f"H₀ states a mean difference of 0. If {shows}, the differences ({name}) tend to be {'positive' if pos else 'negative'}, so Hₐ is μ {S} 0.", sub=sub, tags=tags + ["hypotheses"])
    if d == "medium":
        who = lead.split(f"Each of {n} ")[1].split()[0]
        pair = rng.random() < 0.55
        split = {"typists": "types a page on an old keyboard and the other half on a new one", "runners": "runs 400 meters in old shoes and the other half in new shoes", "patients": "rates a pain from 0 to 100 after the usual care and the other half after a new treatment", "volunteers": "takes a memory test with music and the other half in silence"}[who]
        goal = {"typists": "the new keyboard is faster", "runners": "the new shoes are faster", "patients": "the pain is less with the new treatment", "volunteers": "volunteers remember more in silence"}[who]
        T = {"pair": f"A one-sample t test on the {n} differences, with {n - 1} degrees of freedom", "two": f"A two-sample t test on two groups of {n} results, with {n - 1} to {2 * n - 2} degrees of freedom",
             "all": f"A one-sample t test on all {2 * n} results, with {2 * n - 1} degrees of freedom", "z": f"A two-sample z test on two groups of {n} results, with no degrees of freedom"}
        text = lead + f" A test is planned of whether {shows}, on average." if pair else f"Chance splits {2 * n} {who} into two groups of {n}. One half {split}. A test is planned of whether {goal}, on average."
        notes = {"pair": f"There are no pairs here: each of the {2 * n} {who} gives one result, and the two groups are independent.", "two": f"The two lists are not independent: the same {who} gave both.",
                 "all": f"The question compares two {'results of each person' if pair else 'groups'}. One list of all {2 * n} results loses that.", "z": "The results are measurements, not yes or no. A z test is for proportions."}
        key = "pair" if pair else "two"
        return say(rng, text + " Which test is appropriate, and with how many degrees of freedom?", T[key], [(T[k], notes[k]) for k in T if k != key],
                   (f"Each of the {n} {who} gives two results, so the data are one sample of {n} differences. df = {n} − 1 = {n - 1}." if pair else
                    f"Each of the {2 * n} {who} gives one result, in one of two independent groups. The degrees of freedom lie between {n} − 1 = {n - 1} and {n} + {n} − 2 = {2 * n - 2}."), sub=sub, tags=tags + ["procedure"], est=80)
    odd = rng.choice(["differences", one, two])
    g = {"differences": f"the {n} differences", one: f"the {n} results for “{one}”", two: f"the {n} results for “{two}”"}
    bad = "are strongly skewed, with an outlier"
    fine = "show no strong skewness and no outliers"
    text = f" Dot plots show that {g[odd]} {bad}, while " + " and ".join(g[k] for k in g if k != odd) + f" {fine}."
    ok = odd != "differences"
    r1 = f"the {n} differences {'show no strong skewness or outliers' if ok else 'are strongly skewed, with an outlier'}"
    r2 = f"the results for “{one if odd == 'differences' else odd}” {'are strongly skewed, with an outlier' if ok else 'show no strong skewness or outliers'}"
    return grid(rng, lead + f" A t test of the mean difference is planned.{text} Is the condition on the shape of the data met?", ["Yes", "No"], [r1, r2], ("Yes" if ok else "No", r1),
                lambda v, r: ((f"With {n} pairs, fewer than 30, the differences must be free of strong skewness and outliers, and they {'are' if ok else 'are not'}.") if r == r1 else "The test uses only the differences. The shape of each separate list does not matter."),
                f"There are {n} pairs, fewer than 30, so the {n} differences must show no strong skewness or outliers. The two separate lists need not be checked.", sub=sub, tags=tags + ["conditions"], est=100)


def mean_conclude(rng, d):
    """Topic 4.5: carry out and interpret a one-sample t test."""
    what, pop, unit, (lo, hi), sds = rng.choice(ONE_MEAN)
    mu, s = rng.randint(lo, hi), rng.choice(sds)
    df = rng.choice([15, 24, 35, 48])
    n = df + 1
    t = rng.choice([0.9, 1.1, 1.3, 2.1, 2.4, 2.8, 3.1]) * rng.choice([1, -1])
    m = round(mu + t * s / math.sqrt(n), 2)
    t = (m - mu) / (s / math.sqrt(n))
    pv = t_tail(abs(t), df)
    more = t > 0
    word, S = ("greater", ">") if more else ("less", "<")
    sub, tags = "t_tests", ["test", "conclusion"]
    claim = f"the mean {what} of all the {pop} is {word} than {mu} {unit}"
    if 0.03 < pv < 0.07:
        raise Degenerate
    reject = pv < 0.05
    lead = f"A random sample of {n} of the {pop} has a mean {what} of {D2(m)} {unit}. "
    test = f"A t test of H₀: μ = {mu} against Hₐ: μ {S} {mu} "
    if d == "easy":
        r1 = f"the P-value, {P(pv)}, is {'less' if reject else 'greater'} than 0.05"
        r2 = f"the sample mean, {D2(m)}, is {word} than {mu}"
        return grid(rng, lead + test + f"gives a P-value of {P(pv)}. What should be concluded at α = 0.05?", [f"There is convincing evidence that {claim}", f"There is not convincing evidence that {claim}"], [r1, r2], (f"There is {'' if reject else 'not '}convincing evidence that {claim}", r1),
                    lambda v, r: (f"A P-value below α is evidence for Hₐ, and one above it is not." if r == r1 else "Sample means vary, so a sample mean on that side of the claim is not enough. Compare the P-value with α."),
                    f"{P(pv)} is {'less' if reject else 'greater'} than 0.05, so H₀ is {'rejected' if reject else 'not rejected'}.", sub=sub, tags=tags)
    if d == "medium":
        return say(rng, lead + test + f"gives a P-value of {P(pv)}. Which is a correct interpretation of the P-value?", f"If the population mean were {mu} {unit}, a sample mean of {D2(m)} {unit} or {'more' if more else 'less'} would occur with probability {P(pv)}",
                   [(f"If the sample mean is {D2(m)} {unit}, the population mean is {mu} {unit} with probability {P(pv)}", "The P-value is worked out by supposing that H₀ is true. It is not the probability of H₀."), (f"If the population mean were {D2(m)} {unit}, a sample mean of {mu} {unit} or {'less' if more else 'more'} would occur with probability {P(pv)}", f"The P-value supposes H₀, which gives the population mean as {mu}."), (f"If H₀ is rejected, the decision is wrong with probability {P(pv)}, whatever the population mean", "The P-value is not the probability of a wrong decision.")],
                   f"The P-value supposes that H₀ is true: a mean of {mu}. It is the probability of a sample mean at least as far in the direction of Hₐ as {D2(m)}.", sub=sub, tags=["test", "p_value"], est=90)
    crit = TSTAR[df][90]
    if abs(abs(t) - crit) < 0.25:
        raise Degenerate
    big = abs(t) > crit
    wrong_t = (m - mu) / s
    O = lambda v, e: f"t = {D2(v)}, and there is {'' if e else 'not '}convincing evidence for Hₐ"
    if D2(wrong_t) == D2(t):
        raise Degenerate
    return say(rng, lead + f"The sample standard deviation is {s} {unit}. For a test of H₀: μ = {mu} against Hₐ: μ {S} {mu} at α = 0.05, the critical value with {df} degrees of freedom is t = {'' if more else '−'}{crit:.3f}. What does the test show?", O(t, big),
               [(O(t, not big), f"{D2(t)} is {'beyond' if big else 'not beyond'} the critical value in the direction of Hₐ."), (O(wrong_t, big), f"Divide by the standard error, {s}/√{n} = {dec(s / math.sqrt(n), 3)}, not by {s}."), (O(wrong_t, not big), f"Divide by the standard error, {s}/√{n}, and then compare with the critical value.")],
               f"t = ({D2(m)} − {mu}) ÷ ({s}/√{n}) = {D2(t)}, which is {'beyond' if big else 'not beyond'} {'' if more else '−'}{crit:.3f}. H₀ is {'rejected' if big else 'not rejected'}.", sub=sub, tags=["test", "test_statistic"], est=120)


def diff_mean_dist(rng, d):
    """Topic 4.6: the sampling distribution of a difference between two sample means."""
    a, b, what, unit, means, sds = rng.choice(TWO_MEAN)
    (m1, m2), (s1, s2) = rng.choice(means), rng.choice(sds)
    n1, n2 = rng.choice([(36, 36), (40, 50), (64, 36), (100, 80), (50, 40), (81, 64)])
    sd = math.sqrt(s1 * s1 / n1 + s2 * s2 / n2)
    sub, tags = "two_means", ["sampling_distribution", "difference"]
    lead = f"The {what} of all {a} has a mean of {m1} {unit} and a standard deviation of {s1}. For all {b} the mean is {m2} and the standard deviation {s2}. Independent random samples of {n1} {a} and {n2} {b} are taken. "
    if d == "easy":
        O = lambda m, s: f"Mean {m}, standard deviation {D2(s)}"
        plus = s1 / math.sqrt(n1) + s2 / math.sqrt(n2)
        return say(rng, lead + f"What are the mean and the standard deviation of the difference in sample means, {a} minus {b}?", O(m1 - m2, sd),
                   [(O(m1 - m2, plus), "The mean is right. Add the two variances, s²/n, and take one square root; the standard deviations do not add."), (O(0, sd), f"The mean is the difference of the population means, {m1} − {m2}. It is 0 only if they are equal."), (O(m1 - m2, math.sqrt(s1 * s1 + s2 * s2)), "Divide each variance by its sample size.")],
                   f"The mean is {m1} − {m2} = {m1 - m2}. The standard deviation is √({s1}²/{n1} + {s2}²/{n2}) = {D2(sd)}.", sub=sub, tags=tags, est=100)
    if d == "medium":
        k = rng.randrange(4)
        n1, n2, norm = [(12, 15, True), (45, 60, False), (12, 50, False), (40, 14, False)][k]
        ok = norm or min(n1, n2) >= 30
        shape = "Both populations are approximately normal" if norm else "Both populations are skewed to the right"
        r1 = "both populations are approximately normal" if norm else f"both samples have at least 30 {a.split()[0]}" if ok else f"one of the samples has only {min(n1, n2)} values, and its population is skewed"
        if a.split()[0] != b.split()[0]:
            r1 = r1.replace(a.split()[0], "values")
        r2 = f"the two samples together have {n1 + n2} values, and only the total number counts"
        return grid(rng, f"The mean {what} of random samples of {n1} {a} and {n2} {b} is to be compared. {shape}. Is the sampling distribution of the difference in sample means approximately normal?", ["Yes", "No"] if ok else ["Yes", "Not necessarily"], [r1, r2], ("Yes" if ok else "Not necessarily", r1),
                    lambda v, r: ("That is the right thing to look at, and it leads to the other answer." if r == r1 else "The total does not decide it. Each sample must be large, at least 30, or come from a normal population."),
                    ("Normal populations give a normal sampling distribution for samples of any size." if norm else "With at least 30 values in each sample, the difference in means is approximately normal, although the populations are skewed." if ok else f"Skewed populations need at least 30 values in each sample. Here one has {min(n1, n2)}."), sub=sub, tags=tags + ["conditions"], est=90)
    z = rng.choice([1, 1.5, 2, -1, -1.5, -2, 2.5])
    c = round(m1 - m2 + z * sd, 1)
    if abs(c) == 1:                                         # "1 minutes"
        raise Degenerate
    zz = round((c - (m1 - m2)) / sd, 2)
    A = abs(zz)
    tail = round(1 - phi(zz), 3)
    return num(rng, lead + f"The difference in sample means ({a} minus {b}) has a standard deviation of {dec(sd, 3)} {unit}. What is the probability that the difference is more than {dec(c, 1)} {unit}? (P(Z < {dec(A)}) = {dec(phi(A), 3)})", tail,
               [(round(1 - tail, 3), "That is the area on the other side."), (round(2 * (1 - phi(A)), 3), "That counts both tails."), (round(phi(A) - 0.5, 3), "That is the area between the mean and the cutoff."), (round(2 * phi(A) - 1, 3), "That is the area between two values the same distance from the mean."), (0.5, f"The mean of the difference is {m1 - m2}, not {dec(c, 1)}."), (round(tail / 2, 3), "The area in one tail is not halved again.")],
               f"The mean of the difference is {m1} − {m2} = {m1 - m2}, so z = ({dec(c, 1)} − {m1 - m2})/{dec(sd, 3)} = {dec(zz)}. The area to the right is {dec(tail, 3)}.", fmt=lambda v: dec(v, 3), lo=0.0005, hi=0.9995, sub=sub, tags=tags, est=130)


def t_star(df, tail=0.025):
    """The t value with area ``tail`` to its right, to three places."""
    lo, hi = 0.5, 15.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if t_tail(mid, df) > tail else (lo, mid)
    return round(lo, 3)


def two_mean_interval(rng, d):
    """Topic 4.7: a two-sample t interval for a difference in means."""
    a, b, what, unit, means, sds = rng.choice(TWO_MEAN)
    (m1, m2), (s1, s2) = rng.choice(means), rng.choice(sds)
    sub, tags = "two_means", ["interval", "difference"]
    if d == "easy":
        n1, n2 = rng.choice([(12, 20), (15, 24), (10, 18), (22, 14), (30, 16), (25, 12), (18, 28)])
        low, top = min(n1, n2) - 1, n1 + n2 - 2
        good = round(low + (top - low) * rng.uniform(0.35, 0.8), 1)
        N = lambda v: f"{v:.1f}"
        wrong = [(round(low - rng.uniform(1.5, 3.5), 1), f"The degrees of freedom are never less than those of the smaller sample, {min(n1, n2)} − 1 = {low}."), (round(top + rng.uniform(1.2, 3.5), 1), f"The degrees of freedom are never more than {n1} + {n2} − 2 = {top}."), (round(top + rng.uniform(4.5, 8), 1), f"The degrees of freedom are never more than {n1} + {n2} − 2 = {top}."), (round(low - rng.uniform(4, 5.5), 1), f"The degrees of freedom are never less than those of the smaller sample, {min(n1, n2)} − 1 = {low}."), (round(top * 2.1, 1), f"The degrees of freedom are never more than {n1} + {n2} − 2 = {top}.")]
        return say(rng, f"A two-sample t interval compares the mean {what} of {n1} {a} and {n2} {b}. Technology finds the degrees of freedom. Which could be the number that it gives?", N(good),
                   [(N(v), note) for v, note in rng.sample(wrong, 3)],
                   f"For two samples the degrees of freedom lie between the smaller of n₁ − 1 and n₂ − 1, here {low}, and n₁ + n₂ − 2, here {top}. They need not be a whole number.", sub=sub, tags=["degrees_of_freedom", "difference"])
    if d == "medium":
        n1, n2 = rng.choice([(25, 25), (36, 36), (49, 36), (40, 50), (64, 49)])
        v1, v2 = s1 * s1 / n1, s2 * s2 / n2
        se = math.sqrt(v1 + v2)
        t = t_star((v1 + v2) ** 2 / (v1 * v1 / (n1 - 1) + v2 * v2 / (n2 - 1)))
        I = lambda c, h: span(c - h, c + h)
        m = m1 - m2
        return say(rng, f"In independent random samples, {n1} {a} have a mean {what} of {m1} {unit} (s = {s1}), and {n2} {b} have a mean of {m2} {unit} (s = {s2}). What is the 95% confidence interval for the difference in population means, {a} minus {b}? (t* = {t:.3f})", I(m, t * se),
                   [(I(m, se), "Multiply the standard error by t*."), (I(m, t * (s1 / math.sqrt(n1) + s2 / math.sqrt(n2))), "Add the variances s²/n and take one square root. Standard errors do not add."), (I(-m, t * se), f"Subtract in the order asked for: {a} minus {b}."), (I(m, t * math.sqrt((s1 * s1 + s2 * s2) / (n1 + n2))), "Each variance is divided by its own sample size.")],
                   f"The standard error is √({s1}²/{n1} + {s2}²/{n2}) = {dec(se, 3)}, and the margin of error is {t:.3f} × {dec(se, 3)} = {D2(t * se)}. The interval is {m} ± {D2(t * se)}.", sub=sub, tags=tags, est=130)
    fail = rng.choice(["random", "ten", "shape", "none"])
    n1, n2 = rng.choice([(40, 50), (45, 60), (50, 35)]) if fail != "shape" else rng.choice([(40, 14), (50, 12), (45, 16)])
    big = [rng.choice([20, 30, 40]) * n for n in (n1, n2)]
    if fail == "ten":
        big[1] = n2 * rng.choice([4, 5, 6])
    how = f"The {n1} and the {n2} were those easiest to reach, and none were chosen by chance" if fail == "random" else "Both are simple random samples, taken without replacement and independently"
    view = f"The sample of {n2} is strongly skewed, with an outlier, and the other is roughly symmetric" if fail == "shape" else "Both samples are somewhat skewed to the right"
    T = {"random": "The randomization condition is not met", "ten": "The 10% condition is not met", "shape": "The sample data condition is not met", "none": "All of the conditions are met"}
    ok = {"random": "Both samples were chosen at random, and independently.", "ten": f"{n1} is not more than 10% of {big[0]:,}, and {n2} is not more than 10% of {big[1]:,}.", "shape": "Both samples have at least 30 values, so some skewness does no harm."}
    bad = {"random": "The units easiest to reach may differ from the rest. Both samples have to be random.", "ten": f"The second sample is {pct(n2 / big[1])} of the {big[1]:,} {b}. Each sample may be at most 10% of its own population.", "shape": f"One sample has only {n2} values, fewer than 30, and it is strongly skewed with an outlier.",
           "none": f"Both samples are random and independent, each is at most 10% of its population, and each has at least 30 values."}
    if fail == "shape":
        ok["shape"] = ""
    return say(rng, f"The mean {what} of {n1} of {big[0]:,} {a} is compared with that of {n2} of {big[1]:,} {b}. {how}. {view}. Which statement about the conditions for a two-sample t interval is true?", T[fail], [(T[k], ok.get(k) or bad[fail]) for k in T if k != fail], bad[fail], sub=sub, tags=tags + ["conditions"], est=110)


def diff_mean_meaning(rng, d):
    """Topic 4.8: interpret an interval for a difference in means and judge a claim with it."""
    a, b, what, unit, means, sds = rng.choice(TWO_MEAN)
    level = rng.choice([90, 95, 99])
    sub, tags = "two_means", ["interval", "interpretation"]
    head = lambda lo, hi: f"From independent random samples, a {level}% confidence interval for the difference in mean {what} ({a} minus {b}) is {span(lo, hi, 1)} {unit}. "
    if d == "easy":
        zero = rng.random() < 0.5
        lo, hi = (-rng.randint(4, 25) / 10, rng.randint(26, 70) / 10) if zero else (rng.randint(4, 25) / 10, rng.randint(40, 90) / 10)
        r1 = f"0 {'is' if zero else 'is not'} in the interval"
        r2 = f"the interval is centered at {D2((lo + hi) / 2)}, not at 0"
        return grid(rng, head(lo, hi) + "Does it give convincing evidence that the two population means differ?", ["Yes", "No"], [r1, r2], ("No" if zero else "Yes", r1),
                    lambda v, r: (("A difference of 0 is among the plausible values." if zero else "A difference of 0 is not among the plausible values.") if r == r1 else "The center is only the difference between the samples. Look at the whole interval."),
                    "The interval holds the plausible values of the difference. " + ("Since 0 is one of them, the two means may be equal." if zero else "Since 0 is not one of them, there is convincing evidence of a difference."), sub=sub, tags=tags)
    lo = rng.randint(8, 30) / 10
    hi = lo + rng.choice([2.4, 3.0, 4.2, 5.0])
    if d == "medium":
        O = lambda x, y: f"We are {level}% confident that the mean {what} of all {x} is {span(lo, hi, 1)} {unit} greater than that of all {y}"
        return say(rng, head(lo, hi) + "Which is a correct interpretation?", O(a, b),
                   [(O(b, a), f"The interval is for {a} minus {b}, and it is above 0, so the first mean is the greater one."), (f"We are {level}% confident that the {what} of any one of the {a} is {span(lo, hi, 1)} {unit} greater than that of any one of the {b}", "The interval is about the difference between two means, not between two single values."), (f"We are {level}% confident that the difference between the two sample means is {span(lo, hi, 1)} {unit}", "The difference between the sample means is known. The interval estimates the difference between the population means.")],
                   f"The interval estimates the difference between the population means, {a} minus {b}. All of it is above 0.", sub=sub, tags=tags, est=90)
    c = rng.choice([1, 2, 3, 4, 5])
    if c >= hi - 0.4 or abs(c - lo) < 0.15 or abs((lo + hi) / 2 - c) < 0.15:
        raise Degenerate
    inside = c > lo
    r1 = f"some of the plausible values in the interval are {c} or less" if inside else f"every plausible value in the interval is greater than {c}"
    r2 = f"the difference between the sample means is {D2((lo + hi) / 2)}, {'more' if (lo + hi) / 2 > c else 'less'} than {c}"
    return grid(rng, head(lo, hi) + f"A report claims that the mean for {a} is more than {c} {unit if c > 1 else unit[:-1]} greater. Does the interval give convincing evidence for the claim?", ["Yes", "No"], [r1, r2], ("No" if inside else "Yes", r1),
                lambda v, r: ((f"The interval starts at {fixed(lo, 1)}, so a difference of {c} is still plausible." if inside else f"The lowest plausible value, {fixed(lo, 1)}, is already greater than {c}.") if r == r1 else "The difference between two samples does not allow for chance. The whole interval has to agree with the claim."),
                f"The claim is supported only if the whole interval lies above {c}. It runs from {span(lo, hi, 1)}.", sub=sub, tags=tags + ["claim"], est=100)


def two_mean_test_setup(rng, d):
    """Topic 4.9: hypotheses and procedure for a difference between two means."""
    a, b, what, unit, _, _ = rng.choice(TWO_MEAN)
    sub, tags = "two_means", ["hypotheses", "difference"]
    n1, n2 = rng.choice([(40, 50), (45, 35), (60, 60), (32, 48)])
    if d == "easy":
        two = rng.random() < 0.5
        first = rng.random() < 0.5
        x, y = (a, b) if first else (b, a)
        S, B = (">", "<") if first else ("<", ">")
        lead = f"A researcher asks whether the mean {what} of all {a} is {'different from' if two else 'greater than'} that of all {b}, and takes a random sample of each. Let μ₁ be the mean for all {x} and μ₂ the mean for all {y}. "
        right = "H₀: μ₁ = μ₂; Hₐ: μ₁ ≠ μ₂" if two else f"H₀: μ₁ = μ₂; Hₐ: μ₁ {S} μ₂"
        wrong = [("H₀: μ₁ = μ₂; Hₐ: μ₁ > μ₂", "The question names no direction."), ("H₀: μ₁ = μ₂; Hₐ: μ₁ < μ₂", "The question names no direction."), ("H₀: x̄₁ = x̄₂; Hₐ: x̄₁ ≠ x̄₂", "Hypotheses are about population means, not sample means.")] if two else \
                [(f"H₀: μ₁ = μ₂; Hₐ: μ₁ {B} μ₂", f"μ₁ is the mean for {x}. Check which mean would be the greater one."), (f"H₀: x̄₁ = x̄₂; Hₐ: x̄₁ {S} x̄₂", "Hypotheses are about population means, not sample means."), (f"H₀: μ₁ {S} μ₂; Hₐ: μ₁ = μ₂", "The null hypothesis states that there is no difference.")]
        return say(rng, lead + "Which hypotheses fit the question?", right, wrong, "H₀ states that the two population means are equal. " + ("“Different” names no direction." if two else f"The question is whether the mean for {a} is greater, and that mean is {'μ₁' if first else 'μ₂'}."), sub=sub, tags=tags)
    if d == "medium":
        T = {"t": "A two-sample t test for a difference between population means", "pair": "A one-sample t test for a population mean difference", "z": "A two-sample z test for a difference between population proportions", "chi": "A chi-square test for homogeneity of two populations"}
        key = rng.choice(["t", "t", "t", "z", "chi"])
        cut = {"minutes": "60 minutes", "grams": "170 grams", "hours": "45 hours"}[unit]
        how = {"t": f"The {what} of each is measured in {unit}, and the two means are to be compared", "z": f"For each it is noted only whether the {what} is more than {cut} or not, and the two shares are to be compared",
               "chi": f"For each the {what} is noted as low, medium or high, and the two distributions are to be compared"}[key]
        notes = {"t": "That is for a measurement on each unit. Here each unit is only put into a category.", "pair": f"That needs pairs. No value in one sample belongs with a value in the other.",
                 "z": f"That is for a yes-or-no variable. " + (f"Here each unit gives a measurement in {unit}." if key == "t" else "Here there are three categories."), "chi": "That is for a categorical variable. Here each unit gives a number." if key == "t" else "With two categories and a question about one share, compare the two proportions. A chi-square test is for comparing whole distributions."}
        wrong = [(T[k], notes[k]) for k in T if k != key and not (key == "z" and k == "chi")] + ([("A one-sample z test for a population proportion", "There are two samples and two proportions to compare.")] if key == "z" else [])
        return say(rng, f"Independent random samples of {n1} {a} and {n2} {b} are taken. {how}. Which test is appropriate?", T[key], wrong,
                   {"t": "One quantitative variable is measured on two independent samples, and the population standard deviations are not known: a two-sample t test.", "z": "A yes-or-no variable in two independent samples calls for a two-sample z test for proportions.",
                    "chi": "A categorical variable with three categories, in separate samples from two populations, calls for a chi-square test for homogeneity."}[key], sub=sub, tags=["procedure", "difference"], est=75)
    trial = rng.random() < 0.5
    cond_t = "The treatments were assigned at random, and each group has at least 30 values or shows no strong skewness or outliers"
    cond_s = "The samples are random and independent, each is at most 10% of its population, and each has at least 30 values or shows no strong skewness or outliers"
    if trial:
        lead = f"Eighty volunteers are split at random between two diets, and the weight lost by each is measured. A two-sample t test of the difference in means is planned."
        lead = rng.choice([lead, "Sixty volunteers are split at random between two kinds of glasses, and the reading speed of each is measured. A two-sample t test of the difference in means is planned.", "Ninety plants are split at random between two kinds of light, and the height of each after a month is measured. A two-sample t test of the difference in means is planned."])
        right, other, why = cond_t, cond_s, "In a randomized experiment, random assignment takes the place of random sampling, and the 10% condition does not apply. The shape still has to be checked in both groups."
        note = "Nobody was sampled from two populations here. In a randomized experiment the 10% condition is not needed."
        more = [("The treatments were assigned at random, and each group has at least 10 successes and 10 failures", "Successes and failures are counted for proportions. Here each unit gives a measurement."), ("The treatments were assigned at random, and the two groups have the same standard deviation", "The two-sample t test does not need equal standard deviations.")]
    else:
        lead = f"Samples of {n1} of the {a} and {n2} of the {b} are taken without replacement, and the {what} is measured. A two-sample t test of the difference in means is planned."
        right, other, why = cond_s, cond_t, "Two samples without replacement need random and independent samples, the 10% condition for each population, and large samples or data with no strong skewness or outliers."
        note = "No treatment is assigned here. Two populations are sampled."
        more = [("The samples are random and independent, each is at most 10% of its population, and each has at least 10 successes and 10 failures", "Successes and failures are counted for proportions. Here each unit gives a measurement."), ("The samples are random and independent, each is at most 10% of its population, and the two have the same standard deviation", "The two-sample t test does not need equal standard deviations.")]
    return say(rng, lead + " Which conditions have to be met?", right, [(other, note), *more], why, sub=sub, tags=["conditions", "difference"], est=100)


def two_mean_conclude(rng, d):
    """Topic 4.10: carry out and interpret a two-sample t test."""
    a, b, what, unit, means, sds = rng.choice(TWO_MEAN)
    (m1, m2), (s1, s2) = rng.choice(means), rng.choice(sds)
    n1, n2 = rng.choice([(20, 25), (30, 30), (36, 45), (40, 32), (18, 22), (50, 60)])
    v1, v2 = s1 * s1 / n1, s2 * s2 / n2
    se = math.sqrt(v1 + v2)
    t = (m1 - m2) / se
    df = (v1 + v2) ** 2 / (v1 * v1 / (n1 - 1) + v2 * v2 / (n2 - 1))
    pv = t_tail(t, df)
    if 0.03 < pv < 0.07 or pv > 0.3 or pv < 0.0006:
        raise Degenerate
    reject = pv < 0.05
    sub, tags = "two_means", ["test", "difference"]
    lead = f"In independent random samples, {n1} {a} have a mean {what} of {m1} {unit} (s = {s1}), and {n2} {b} have a mean of {m2} {unit} (s = {s2}). "
    test = f"A test of H₀: μ₁ = μ₂ against Hₐ: μ₁ > μ₂, where μ₁ is for {a}, "
    claim = f"the mean {what} of all {a} is greater than that of all {b}"
    if d == "easy":
        r1 = f"{P(pv)} is {'less' if reject else 'greater'} than 0.05"
        r2 = f"{m1} is greater than {m2}"
        return grid(rng, lead + test + f"gives t = {D2(t)} and a P-value of {P(pv)}. What should be concluded at α = 0.05?", [f"There is convincing evidence that {claim}", f"There is not convincing evidence that {claim}"], [r1, r2], (f"There is {'' if reject else 'not '}convincing evidence that {claim}", r1),
                    lambda v, r: ("A P-value below α is evidence for Hₐ, and one above it is not." if r == r1 else "Two sample means nearly always differ a little. Compare the P-value with α."), f"{P(pv)} is {'less' if reject else 'greater'} than 0.05, so H₀ is {'rejected' if reject else 'not rejected'}.", sub=sub, tags=tags + ["conclusion"])
    diff = m1 - m2
    if d == "medium":
        return say(rng, lead + test + f"gives a P-value of {P(pv)}. Which is a correct interpretation of the P-value?", f"If the two population means were equal, sample means that differ by {diff} {unit} or more in this direction would occur with probability {P(pv)}",
                   [(f"Given these samples, the probability that the two population means are equal is {P(pv)}, and the probability that the first is greater is {dec(1 - pv, 3)}", "The P-value supposes that the means are equal. It is not the probability that they are."), (f"If the first population mean were {diff} {unit} greater, sample means like these would occur with probability {P(pv)}", "The P-value supposes H₀: no difference between the population means."), (f"In a proportion {P(pv)} of all pairs of samples, the first sample mean is greater than the second", "The P-value is about differences at least as large as this one, if H₀ is true.")],
                   f"The P-value supposes that H₀ is true, so that μ₁ = μ₂. It is the probability of a difference in sample means of at least {diff} {unit} in the direction of Hₐ.", sub=sub, tags=["test", "p_value"], est=100)
    crit = {17: 1.740, 19: 1.729, 29: 1.699, 31: 1.696, 35: 1.690, 49: 1.677}[min(n1, n2) - 1]
    if abs(t - crit) < 0.2:
        raise Degenerate
    big = t > crit
    bad = diff / (s1 / math.sqrt(n1) + s2 / math.sqrt(n2))
    if (bad > crit) != big or D2(bad) == D2(t):
        raise Degenerate
    O = lambda v, e: f"t = {D2(v)}, and there is {'' if e else 'not '}convincing evidence that μ₁ is greater"
    return say(rng, lead + f"H₀: μ₁ = μ₂ is tested against Hₐ: μ₁ > μ₂ at α = 0.05, where μ₁ is for {a}. With the smaller of n₁ − 1 and n₂ − 1, {min(n1, n2) - 1}, as degrees of freedom, the critical value is t = {crit:.3f}. What does the test show?", O(t, big),
               [(O(t, not big), f"{D2(t)} is {'greater' if big else 'less'} than {crit:.3f}. A larger t is stronger evidence for Hₐ."), (O(bad, big), "The two standard errors do not add. Add the variances s²/n and take one square root."), (O(bad, not big), "Add the variances s²/n, take one square root, and then compare t with the critical value.")],
               f"The standard error is √({s1}²/{n1} + {s2}²/{n2}) = {dec(se, 3)}, so t = ({m1} − {m2})/{dec(se, 3)} = {D2(t)}, which is {'greater' if big else 'less'} than {crit:.3f}.", sub=sub, tags=tags + ["test_statistic"], est=130)


# =========================================================================== Unit 5

# (line, x and its range in the data, meaning of the intercept, does it make sense, the reason, a false or beside-the-point reason with its note)
INTERCEPTS = [
    ("predicted weight (pounds) = −170 + 4.8(height)", "height, from 58 to 76 inches", "for adults", "a height of 0 inches", False, "no adult is 0 inches tall, and a weight cannot be negative", "the slope is positive and the intercept is negative", "A line can have any combination of signs. What matters is whether x = 0 makes sense."),
    ("predicted final score = 52 + 4.1(hours of review)", "hours of review, from 0 to 9", "for students in a class", "0 hours of review", True, "some students in the data reviewed for 0 hours", "the slope is less than the intercept", "The sizes of the two numbers do not decide it. Look at x = 0."),
    ("predicted price ($1,000s) = 31 − 1.9(age)", "age, from 0 to 12 years", "for cars of one model", "an age of 0 years", True, "the data include cars that are new", "the price falls as the age rises", "The slope does not decide it. Look at x = 0."),
    ("predicted height (feet) = 14 + 1.6(age)", "age, from 25 to 60 years", "for oak trees in a park", "an age of 0 years", False, "0 years is far outside the data, and a new tree is not 14 feet tall", "the line predicts a height that is greater than 0", "A positive prediction can still be nonsense. A newly planted seed is not 14 feet tall."),
    ("predicted time (minutes) = 6 + 2.3(distance)", "distance, from 0.2 to 8 miles", "for deliveries by bicycle", "a distance of 0 miles", True, "0 miles is close to the data, and packing and parking take some time on any trip", "every delivery takes at least a few minutes on the road", "The question is about x = 0. The intercept is the predicted time that does not depend on distance."),
    ("predicted heart rate = 188 − 0.9(age)", "age, from 40 to 70 years", "for the highest heart rate of runners", "an age of 0 years", False, "0 years is far outside the data, and newborns do not run", "the heart rate cannot fall as the age rises", "It does fall in these data. The trouble is with x = 0."),
    ("predicted heating cost ($) = 210 − 3(temperature)", "outdoor temperature, from −5 to 55 °F", "for one house in a month", "a temperature of 0 °F", True, "0 °F is within the range of the data", "the cost is greatest at the lowest temperature", "That is true of these data, but it does not decide whether x = 0 makes sense."),
    ("predicted yield (bushels) = −12 + 9(rainfall)", "rainfall, from 6 to 20 inches", "for fields in a season", "a rainfall of 0 inches", False, "0 inches is outside the data, and a yield cannot be negative", "the yield rises with more rain", "That is true of these data, but it does not decide whether x = 0 makes sense."),
]


def intercept_sense(rng, d):
    """Topic 5.5: does the y-intercept have a sensible meaning in context?"""
    line, xs, who, zero, ok, why, beside, note = rng.choice(INTERCEPTS)
    a = line.split(" = ")[1].split(" ")[0]
    sub, tags = "regression", ["intercept", "interpretation"]
    lead = f"This least-squares line is {who}: {line}. The data cover {xs}. "
    yname = line.split(" = ")[0].removeprefix("predicted ").split(" (")[0]
    if d == "medium":
        V = [f"Yes: {a} is a sensible prediction for {zero}", f"No: {a} is not a sensible prediction for {zero}"]
        return grid(rng, lead + "Does the y-intercept have a reasonable interpretation in context?", V, [why, beside], (V[0] if ok else V[1], why),
                    lambda v, r: ("That reason leads to the other answer." if r == why else note), f"The y-intercept is the predicted {yname} for {zero}. It {'makes sense here' if ok else 'does not make sense here'}, because {why}.", sub=sub, tags=tags, est=90)
    raise Degenerate


# (y, x, unit of x, lowest and highest x in the data, values outside that range)
RANGES = [("the time to walk a trail", "its length", "miles", 2, 9, (0.5, 14, 18, 25)), ("the price of a used phone", "its age", "months", 6, 36, (1, 2, 60, 84)), ("the weight of a puppy", "its age", "weeks", 8, 26, (1, 3, 52, 104)), ("the cost of a wedding", "the number of guests", "guests", 40, 180, (5, 12, 300, 500)), ("the height of a corn plant", "the days since planting", "days", 14, 60, (3, 6, 120, 200)), ("the electricity a house uses in a day", "the outdoor temperature", "°F", 65, 98, (10, 30, 115, 125))]


def prediction_range(rng, d):
    """Topic 5.3: interpolation and extrapolation."""
    y, x, unit, lo, hi, outs = rng.choice(RANGES)
    sub, tags = "regression", ["extrapolation"]
    lead = f"A least-squares line for predicting {y} from {x} was found from data with values from {lo} to {hi} {unit}. "
    U = lambda v: f"1 {unit[:-1]}" if v == 1 else f"{v} {unit}"
    inside = sorted(rng.sample(range(lo + 1, hi), 3))
    if d == "easy":
        out = rng.choice(outs)
        return say(rng, lead + "For which value would a prediction be an extrapolation?", U(out), [(U(v), f"{v} is between {lo} and {hi}, so a prediction there is an interpolation.") for v in inside],
                   f"Extrapolation means predicting for a value of x outside the range of the data. {out} is {'above' if out > hi else 'below'} the range from {lo} to {hi}.", sub=sub, tags=tags)
    near = rng.choice(inside)
    if d == "medium":
        return say(rng, lead + "For which value is the prediction from the line the most trustworthy?", U(near),
                   [(U(v), f"{v} is {'above' if v > hi else 'below'} the range of the data. The pattern may be different there.") for v in rng.sample(outs, 3)],
                   f"The line describes the pattern from {lo} to {hi}. Of the four values, only {near} is inside that range.", sub=sub, tags=tags)
    raise Degenerate


COURSE = {"apstats": [
    ("stat_sampling_dist", estimators, 4), ("stat_sampling_dist", phat_dist, {"easy": 4, "medium": 5, "hard": 4}),
    ("stat_ci_proportion", prop_interval_conditions, {"medium": 6}), ("stat_ci_proportion", many_intervals, 4),
    ("stat_test_proportion", name_parameter, {"easy": 4, "medium": 4}), ("stat_test_proportion", prop_test_conditions, {"medium": 3, "hard": 4}), ("stat_test_proportion", tail_p, 3),
    ("stat_two_proportions", diff_phat_dist, 4), ("stat_two_proportions", two_prop_ci, {"medium": 4, "hard": 4}), ("stat_two_proportions", diff_prop_meaning, 3),
    ("stat_two_proportions", two_prop_test_setup, 3), ("stat_two_proportions", two_prop_conclude, 3),
    ("stat_chi_square", chi_table, 4),
    ("stat_t_intervals", paired_interval, 3), ("stat_t_intervals", mean_interval_meaning, 3), ("stat_t_intervals", diff_mean_dist, 3), ("stat_t_intervals", two_mean_interval, 4), ("stat_t_intervals", diff_mean_meaning, 3),
    ("stat_t_tests", mean_test_setup, 3), ("stat_t_tests", mean_conclude, 3), ("stat_t_tests", two_mean_test_setup, 3), ("stat_t_tests", two_mean_conclude, 3),
    ("stat_regression", intercept_sense, {"medium": 6}), ("stat_regression", prediction_range, {"easy": 3, "medium": 3}),
]}

# the label of a family's questions, for skills.yaml (scaffold_exams.py)
for _sub, _fns in {"sampling_distributions": [estimators, phat_dist], "confidence_intervals": [prop_interval_conditions, many_intervals], "significance_tests": [name_parameter, prop_test_conditions, tail_p],
                   "two_proportions": [diff_phat_dist, two_prop_ci, diff_prop_meaning, two_prop_test_setup, two_prop_conclude], "conclusions": [chi_table], "t_intervals": [paired_interval, mean_interval_meaning],
                   "t_tests": [mean_test_setup, mean_conclude], "two_means": [diff_mean_dist, two_mean_interval, diff_mean_meaning, two_mean_test_setup, two_mean_conclude], "regression": [intercept_sense, prediction_range]}.items():
    for _fn in _fns:
        _fn.sub = _sub
