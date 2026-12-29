"""Question families for AP Statistics (the framework that starts with the May 2027 exam).

Five units, split into topics. Answers a student would read from technology
(normal areas, critical values, P-values) are given in the question, so every
item can be done with a four-function calculator.
"""
from __future__ import annotations

import math
from fractions import Fraction as F

from . import ap_core
from .ap_core import sup, table, table_of, text
from .concept_gen import topic
from .util import one as single, units

T = ["statistics"]


def dec(x, places=2):
    """A decimal string without trailing zeros. A half rounds up: 0.03125 to four places is 0.0313."""
    return ap_core.dec(x + math.copysign(10.0 ** -(places + 6), x), places).replace("-", "−")


def spread(rng, val, wrong, fmt, lo=None, hi=None, step=1):
    """Three wrong answers for a number, chosen so that the right one is as likely to be the smallest
    option as the largest. ``wrong`` holds (value, note) pairs. Where a side has too few of them, a slip
    of a factor or of the decimal point fills it now and then. Nothing is offered outside ``lo`` to ``hi``, and a
    filler is a multiple of ``step``: nobody can read 51% off a chart marked in tens."""
    right = fmt(val)
    whole = "." not in right
    sides, seen = ([], []), {right}

    def add(v, note, top):
        if (lo is not None and v < lo) or (hi is not None and v > hi) or v == val or fmt(v) in seen:
            return
        if lo is None and not (whole and "." not in fmt(v)) and abs(v - val) < 0.02 * abs(val):       # 0.99 beside 1.00 would be a trap, not a mistake
            return
        if lo is not None and hi is not None and lo > 0 and fmt(v) in ("0", "1", "0%", "100%"):       # rounds to an end of the range
            return
        side = sides[v > val]
        if len(side) < top:
            seen.add(fmt(v))
            side.append((fmt(v), note))
    for v, note in wrong:
        add(v, note, 9)
    own = [k for k in range(4) if k <= len(sides[0]) and 3 - k <= len(sides[1])]
    n_own = len(sides[0]), len(sides[1])
    if not own or rng.random() < 0.45:
        for f, note in ((2, "That is twice the answer: check each step."), (0.5, "That is half the answer: check each step."), (0.1, "That is ten times too small: check the decimal point."),
                        (1.5, "That is too large: check each step."), (0.75, "That is too small: check each step."), (0.25, "That is a quarter of the answer: check each step."), (3, "That is three times the answer: check each step."), (1.25, "That is a little too large: check the last step.")):
            v = val * f
            if not whole or abs(v / step - round(v / step)) < 1e-9:
                add(v, note, 3)
        if whole:
            for k in (1, -1, 2, -2, 3, -3):
                if lo is not None or val + k * step > 0 or val <= 0:
                    add(val + k * step, "That is close, but not what the numbers give: check the last step.", 3)
        own = [k for k in range(4) if k <= len(sides[0]) and 3 - k <= len(sides[1])]
    if not own:
        raise ap_core.Degenerate(f"too few wrong answers for {right}")
    k = rng.choice(own)
    out = []
    for side, want, first in ((sides[0], k, n_own[0]), (sides[1], 3 - k, n_own[1])):        # the family's own come before the fillers
        mine = side[:first]
        out += rng.sample(mine, want) if want <= len(mine) else mine + side[first:first + want - len(mine)]
    return out


def nq(rng, prompt, val, wrong, *, places=2, unit="", sub, why, tags=(), stim=None, pre="", prob=False, top=None):
    """Numeric multiple choice with a fixed number of decimal places. With ``prob``, the
    answer is a probability and every option offered lies between 0 and 1. ``top`` is the
    largest value the answer could have (100 for a percentile)."""
    def fmt(v):
        if pre == "$":
            return f"{'−' if round(v, 2) < 0 else ''}${abs(v):.2f}"
        n = dec(v, places)
        return f"{pre}{n}{' ' + single(unit[1:]) if n in ('1', '−1') and unit.startswith(' ') else unit}"
    lo, hi = (1e-9, 1 - 1e-9) if prob else (None, top)
    return text(rng, prompt, fmt(val), spread(rng, val, wrong, fmt, lo, hi), sub=sub, why=why, tags=T + list(tags), stim=stim)


def pick(rng, items, prompt, *, sub, tags, note, labels=None, stim=None):
    """Classify: ``items`` are (subject, answer, why); wrong options are the other answers."""
    subject, right, why = rng.choice(items)
    others = [o for o in dict.fromkeys(list(labels or []) + [a for _, a, _ in items]) if o != right]
    rng.shuffle(others)
    return text(rng, prompt.format(x=subject), right, [(o, note) for o in others[:4]],
                sub=sub, why=why, tags=T + list(tags), stim=stim)


def phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


# --------------------------------------------------------------------------- Unit 1: one-variable data

SHAPES = [
    ("Most houses in a town sell for moderate prices, but a few mansions sell for many times more", "Skewed right",
     "A few very large values stretch the right tail."),
    ("Most students score high on an easy quiz, but a few score very low", "Skewed left",
     "A few very small values stretch the left tail."),
    ("The heights of adult women cluster around the middle and tail off evenly on both sides", "Roughly symmetric",
     "The two sides of the distribution mirror each other."),
    ("Household incomes in a city: most are modest and a small number are extremely high", "Skewed right",
     "The long tail is on the side of the high incomes."),
    ("The ages at which people retire: most retire in their sixties, while a few retire much younger", "Skewed left",
     "The long tail is on the side of the low values."),
    ("A fair die is rolled 6,000 times and each face comes up about 1,000 times", "Roughly uniform",
     "Every value occurs about equally often."),
    ("The times between customers arriving at a shop: usually short, occasionally very long", "Skewed right",
     "The occasional long gaps form a right tail."),
    ("The eruption lengths of a geyser cluster around 2 minutes and around 4.5 minutes", "Bimodal",
     "There are two separate peaks."),
    ("Scores on a very hard test: most are low, with a handful of high scores", "Skewed right",
     "The few high scores stretch the right tail."),
    ("The weights of bags filled by a well-adjusted machine pile up around the target and fall off evenly", "Roughly symmetric",
     "The distribution has one peak with matching tails."),
    ("A class is half kindergartners and half their parents, and everyone's height is recorded", "Bimodal",
     "Two distinct groups produce two peaks."),
    ("The last digits of telephone numbers in a directory", "Roughly uniform", "Each digit is about equally likely."),
]
SHAPE_LABELS = ["Skewed right", "Skewed left", "Roughly symmetric", "Roughly uniform", "Bimodal"]


def sd_shape(rng, d):
    """Shape of a distribution, and what it does to the mean and median."""
    if d == "easy":
        return pick(rng, SHAPES, "{x}. Which best describes the shape of this distribution?", sub="shape",
                    tags=["shape"], note="Look at where the long tail or the peaks are.", labels=SHAPE_LABELS)
    skewed = [s for s in SHAPES if s[1].startswith("Skewed")]
    subject, shape, why = rng.choice(skewed)
    right_tail = shape == "Skewed right"
    if d == "medium":
        return text(rng, f"{subject}. How do the mean and the median of this distribution most likely compare?",
                    "The mean is greater than the median" if right_tail else "The mean is less than the median",
                    [("The mean is less than the median" if right_tail else "The mean is greater than the median",
                      "The mean is pulled toward the long tail."),
                     ("The mean equals the median", "That is expected only for a symmetric distribution."),
                     ("They cannot be compared without the standard deviation", "The direction of the skew is enough.")],
                    sub="shape", tags=T + ["shape", "center"],
                    why=f"{why} The mean is pulled toward the tail; the median resists it.")
    return text(rng, f"{subject}. Which pair of statistics is the most appropriate summary of center and variability?",
                "The median and the interquartile range",
                [("The mean and the standard deviation", "Both are pulled by the extreme values in the tail."),
                 ("The mean and the range", "Both are sensitive to extreme values."),
                 ("The mode and the standard deviation", "The standard deviation is sensitive to extreme values.")],
                sub="shape", tags=T + ["shape", "resistant"],
                why="For a skewed distribution, use resistant measures: the median and the IQR.")


def sd_center(rng, d):
    """Mean and median of a small data set."""
    n = rng.choice([5, 6, 7] if d != "hard" else [6, 8])
    data = [rng.randint(2, 20) for _ in range(n)]
    data[-1] += (-sum(data)) % n          # make the mean a whole number
    data.sort()
    mean = sum(data) / n
    med = data[n // 2] if n % 2 else (data[n // 2 - 1] + data[n // 2]) / 2
    listing = ", ".join(map(str, data))
    if d == "easy":
        low = data[n // 2 - 1]
        return nq(rng, f"What is the median of this data set? {listing}", med,
                  [(mean, "That is the mean."),
                   (low, "That is only one of the two middle values. The median is halfway between them." if n % 2 == 0 else
                    f"That is number {n // 2} in order. With {n} values, the middle one is number {n // 2 + 1}."),
                   (data[-1] - data[0], "That is the range.")],
                  sub="center", tags=["median"],
                  why=(f"The data are in order, so the median is the middle value: {dec(med)}." if n % 2 else
                       f"The data are in order. With {n} values, the median is halfway between the two in the middle, "
                       f"{low} and {data[n // 2]}: {dec(med)}."))
    if d == "medium":
        return nq(rng, f"What is the mean of this data set? {listing}", mean,
                  [(med, "That is the median."), (sum(data) / (n - 1), "Divide by the number of values."),
                   (sum(data), "Divide the total by the number of values.")],
                  sub="center", tags=["mean"], why=f"The sum is {sum(data)} and there are {n} values: {sum(data)}/{n} = {dec(mean)}.")
    big = data[-1] + n * rng.choice([5, 8, 10])
    new = data[:-1] + [big]
    new_mean = sum(new) / n
    return nq(rng, f"A data set is {listing}. The largest value is replaced by {big}. By how much does the mean increase?",
              new_mean - mean,
              [(big - data[-1], "That is the change in one value; the mean spreads it over all the values."),
               (0, "The median is unchanged, but the mean is not."), (new_mean, "That is the new mean, not the increase.")],
              sub="center", tags=["mean", "outlier"],
              why=f"The total rises by {big - data[-1]}, so the mean rises by {big - data[-1]}/{n} = {dec(new_mean - mean)}. "
                  f"The median does not change.")


def sd_spread(rng, d):
    """Range, IQR and the 1.5 × IQR rule from a five-number summary."""
    q1 = rng.randint(20, 40)
    iqr = rng.choice([8, 10, 12, 16, 20])
    q3, med = q1 + iqr, q1 + rng.randint(3, iqr - 3)
    lo, hi = q1 - rng.randint(5, 15), q3 + rng.randint(5, 15)
    stim = table("Five-number summary", ["Minimum", "Q1", "Median", "Q3", "Maximum"], [[lo, q1, med, q3, hi]])
    if d == "easy":
        return nq(rng, "What is the interquartile range of the data summarized in the table?", iqr,
                  [(hi - lo, "That is the range."), (med - q1, "The IQR is Q3 − Q1."), (q3 - med, "The IQR is Q3 − Q1.")],
                  sub="variability", tags=["iqr"], stim=stim, why=f"IQR = Q3 − Q1 = {q3} − {q1} = {iqr}.")
    fence = q3 + 1.5 * iqr
    if d == "medium":
        return nq(rng, "Using the 1.5 × IQR rule, a value is an outlier on the high side if it is greater than what number?",
                  fence, [(q3 + iqr, "Multiply the IQR by 1.5."), (hi + 1.5 * iqr, "Start from Q3, not the maximum."),
                          (med + 1.5 * iqr, "Start from Q3, not the median.")],
                  sub="variability", tags=["outliers"], stim=stim,
                  why=f"Upper fence = Q3 + 1.5(IQR) = {q3} + 1.5({iqr}) = {dec(fence)}.")
    low_fence = q1 - 1.5 * iqr
    cand = rng.choice([lo - rng.randint(0, 6), hi + rng.randint(0, 6), q1 - iqr, q3 + 2 * iqr])
    out = cand < low_fence or cand > fence
    return text(rng, f"A new value of {cand} is recorded. By the 1.5 × IQR rule, is it an outlier?",
                (f"Yes, because it is outside the interval from {dec(low_fence)} to {dec(fence)}" if out else
                 f"No, because it is inside the interval from {dec(low_fence)} to {dec(fence)}"),
                [((f"No, because it is inside the interval from {dec(low_fence)} to {dec(fence)}" if out else
                   f"Yes, because it is outside the interval from {dec(low_fence)} to {dec(fence)}"),
                  "Compare the value with the two fences."),
                 (f"Yes, because it is outside the interval from {q1} to {q3}", "Values outside the quartiles are common."),
                 (f"No, because it is within {iqr * 3} of the median", "The rule measures from the quartiles.")],
                sub="variability", tags=T + ["outliers"], stim=stim,
                why=f"The fences are {q1} − 1.5({iqr}) = {dec(low_fence)} and {q3} + 1.5({iqr}) = {dec(fence)}; "
                    f"{cand} is {'outside' if out else 'inside'} them.")


def sz_zscore(rng, d):
    """Standardized scores."""
    mu, sigma = rng.choice([50, 70, 100, 500]), rng.choice([5, 8, 10, 20])
    z = rng.choice([-2, -1.5, -1, -0.5, 0.5, 1, 1.5, 2, 2.5])
    x = mu + z * sigma
    if d == "easy":
        return nq(rng, f"A distribution has mean {mu} and standard deviation {sigma}. What is the z-score of the value {dec(x)}?",
                  z, [(-z, "Subtract the mean from the value, not the reverse."), (x - mu, "Divide the difference by the standard deviation."),
                      (x / sigma, "Subtract the mean first.")],
                  sub="z_scores", tags=["z_score"], why=f"z = (x − mean)/SD = ({dec(x)} − {mu})/{sigma} = {dec(z)}.")
    if d == "medium":
        return nq(rng, f"A distribution has mean {mu} and standard deviation {sigma}. Which value has a z-score of {dec(z)}?",
                  x, [(mu - z * sigma, "A positive z-score is above the mean; a negative one is below."), (mu + z, "Multiply z by the standard deviation."),
                      (z * sigma, "Add the mean.")],
                  sub="z_scores", tags=["z_score"], why=f"x = mean + z·SD = {mu} + ({dec(z)})({sigma}) = {dec(x)}.")
    m2, s2 = rng.choice([20, 30, 60]), rng.choice([2, 4, 6])
    z1, z2 = rng.sample([0.5, 1, 1.5, 2, 2.5], 2)
    a, b = mu + z1 * sigma, m2 + z2 * s2
    better = "the first test" if z1 > z2 else "the second test"
    raw = "the first test" if a > b else "the second test"
    return text(rng, f"Ana scored {dec(a)} on a test with mean {mu} and standard deviation {sigma}, and {dec(b)} on a second "
                     f"test with mean {m2} and standard deviation {s2}. On which test did she do better relative to the other "
                     f"test-takers?", f"On {better}, because her z-score there is higher",
                [(f"On {'the second test' if z1 > z2 else 'the first test'}, because her z-score there is higher", "Compute both z-scores."),
                 (f"On {raw}, because the score itself is higher there", "Scores on two different scales cannot be compared directly."),
                 ("Equally well, because both scores are above the mean", "Compare how many standard deviations above.")],
                sub="z_scores", tags=T + ["z_score", "compare"],
                why=f"z = ({dec(a)} − {mu})/{sigma} = {dec(z1)} on the first and ({dec(b)} − {m2})/{s2} = {dec(z2)} on the second.")


def sz_transform(rng, d):
    """How adding or multiplying changes center and variability."""
    mean, sd = rng.randint(40, 80), rng.randint(4, 12)
    a, b = rng.choice([2, 3, 5, 10]), rng.choice([5, 10, 20, 32])
    if d == "easy":
        ask_sd = rng.random() < 0.5
        return nq(rng, f"A set of scores has mean {mean} and standard deviation {sd}. If {b} points are added to every score, "
                       f"what is the new {'standard deviation' if ask_sd else 'mean'}?", sd if ask_sd else mean + b,
                  ([(sd + b, "Adding a constant shifts the center but not the spread."), (mean + b, "That is the new mean."), (sd * b, "The scores are shifted, not rescaled."), (mean, "That is the old mean."),
                    (b, "That is the number of points added.")] if ask_sd else
                   [(mean, "Every score is raised, so the mean rises too."), (mean - b, "The points are added, not taken away."), (mean + sd, f"Add the {b} points, not the standard deviation."), (sd, "That is the standard deviation, which does not change."),
                    (mean + 2 * b, "Each score is raised once.")]),
                  sub="transformations", tags=["transform"],
                  why=f"Adding {b} moves every score by {b}: the mean becomes {mean + b} and the standard deviation stays {sd}.")
    if d == "medium":
        ask_sd = rng.random() < 0.5
        return nq(rng, f"A set of measurements has mean {mean} and standard deviation {sd}. If every measurement is multiplied "
                       f"by {a}, what is the new {'standard deviation' if ask_sd else 'mean'}?", (sd if ask_sd else mean) * a,
                  [(sd if ask_sd else mean, "Multiplying rescales both center and spread."),
                   ((sd if ask_sd else mean) + a, "The values are multiplied, not shifted."),
                   ((sd if ask_sd else mean) * a * a, "Only the variance is multiplied by the square.")],
                  sub="transformations", tags=["transform"],
                  why=f"Multiplying by {a} multiplies the mean and the standard deviation by {a}.")
    ask_sd = rng.random() < 0.5
    return nq(rng, f"Temperatures have mean {mean} and standard deviation {sd} in one unit. They are converted with "
                   f"new = {a}(old) + {b}. What is the {'standard deviation' if ask_sd else 'mean'} in the new unit?",
              a * sd if ask_sd else a * mean + b,
              [(a * sd + b if ask_sd else a * mean, "The added constant shifts the mean only."),
               (sd if ask_sd else mean + b, "Apply the multiplier as well."), (a * a * sd if ask_sd else a * (mean + b), "Apply the formula in order.")],
              sub="transformations", tags=["transform"],
              why=f"Mean: {a}({mean}) + {b} = {a * mean + b}. Standard deviation: {a}({sd}) = {a * sd}; adding {b} does not change spread.")


def sz_percentile(rng, d):
    """Percentiles: the percent of the values at or below a value (1.7.A.6)."""
    n = rng.choice([20, 25, 50])
    upto = rng.randint(n // 5 + 1, n - 2)
    pct = 100 // n * upto
    if d == "easy":
        return nq(rng, f"In a class of {n} students, {upto} have a quiz score that is Sam's score or lower, counting Sam. "
                       f"At what percentile is Sam's score?",
                  pct, [(100 - pct, "That is the percent of the scores above Sam's. A percentile looks down, not up."),
                        (upto, f"That is a number of students. Write it as a percent of the {n} in the class."),
                        (100 // n * (upto - 1), "Sam's own score counts: a percentile is the percent of values at or below it.")],
                  places=0, top=100, sub="percentiles", tags=["percentile"],
                  why=f"A percentile is the percent of values at or below a value: {upto}/{n} = {pct}%, so Sam's score is at percentile {pct}.")
    p = rng.choice([10, 20, 25, 60, 75, 80, 90])
    if d == "medium":
        total = rng.choice([200, 300, 400, 500, 600, 800])
        return nq(rng, f"A runner's time is at the {p}th percentile of {total} finishing times. About how many of the times "
                       f"were less than or equal to hers?", total * p / 100,
                  [(total * (100 - p) / 100, "That is about how many times were longer than hers."), (p, f"Take {p}% of the {total} times."),
                   (total * p / 1000, "Check the decimal point when you take the percent.")],
                  places=0, top=total, sub="percentiles", tags=["percentile"], why=f"{p}% of {total} is {dec(total * p / 100, 0)}.")
    return text(rng, f"On an exam, Lee's score is at the {p}th percentile. Which statement is correct?",
                f"About {p}% of the scores are at or below Lee's score",
                [(f"Lee answered about {p}% of the questions on the exam correctly", "A percentile compares Lee with other people, not with the total marks."),
                 (f"About {p}% of the scores are above Lee's score", "A percentile gives the percent at or below a score."),
                 (f"Lee's score is about {p}% of the highest score", "A percentile is a position in the distribution, not a share of the top score.")],
                sub="percentiles", tags=T + ["percentile"], why="A percentile is the percent of the distribution at or below a value.")


def sn_empirical(rng, d):
    """The 68-95-99.7 rule."""
    mu, sigma = rng.choice([60, 100, 170, 500]), rng.choice([5, 10, 15, 20])
    if d == "easy":
        k, pct = rng.choice([(1, 68), (2, 95), (3, 99.7)])
        return nq(rng, f"A distribution is approximately normal with mean {mu} and standard deviation {sigma}. About what "
                       f"percent of the values are between {mu - k * sigma} and {mu + k * sigma}?", pct,
                  [(p, "Count how many standard deviations the limits are from the mean.") for p in (68, 95, 99.7, 50, 34) if p != pct],
                  places=1, unit="%", sub="empirical_rule", tags=["normal"],
                  why=f"The limits are {k} standard deviation{'s' if k > 1 else ''} either side of the mean: about {pct}%.")
    lo, hi, pct, how = rng.choice([(0, 1, 34, "half of 68%"), (0, 2, 47.5, "half of 95%"), (1, 2, 13.5, "(95% − 68%)/2"),
                                   (-1, 2, 81.5, "34% + 47.5%"), (-2, 1, 81.5, "47.5% + 34%")])
    if d == "medium":
        return nq(rng, f"A distribution is approximately normal with mean {mu} and standard deviation {sigma}. About what "
                       f"percent of the values are between {mu + lo * sigma} and {mu + hi * sigma}?", pct,
                  [(p, "Split the 68% and 95% bands into their halves.") for p in (34, 47.5, 13.5, 81.5, 68, 95) if p != pct],
                  places=1, unit="%", sub="empirical_rule", tags=["normal"], why=f"Using the 68–95–99.7 rule: {how} = {pct}%.")
    k, pct, how = rng.choice([(1, 16, "(100% − 68%)/2"), (2, 2.5, "(100% − 95%)/2"), (3, 0.15, "(100% − 99.7%)/2")])
    above = rng.random() < 0.5
    edge = mu + k * sigma if above else mu - k * sigma
    return nq(rng, f"A distribution is approximately normal with mean {mu} and standard deviation {sigma}. About what percent "
                   f"of the values are {'greater' if above else 'less'} than {edge}?", pct,
              [(p, "Take the percent outside the band and halve it.") for p in (16, 2.5, 0.15, 32, 5, 84) if p != pct],
              places=2, unit="%", sub="empirical_rule", tags=["normal"], why=f"{edge} is {k} SD from the mean; one tail is {how} = {pct}%.")


def sn_prob(rng, d):
    """Normal probabilities from a given standard-normal area."""
    mu, sigma = rng.choice([50, 64, 100, 250]), rng.choice([4, 5, 8, 10])
    z = rng.choice([0.5, 0.8, 1, 1.2, 1.5, 1.8, 2])
    p = round(phi(z), 4)
    given = f"(For a standard normal variable, P(Z < {dec(z)}) = {dec(p, 4)}.)"
    x = mu + z * sigma
    base = f"X is normally distributed with mean {mu} and standard deviation {sigma}. "
    if d == "easy":
        return nq(rng, base + f"What is P(X < {dec(x)})? {given}", p,
                  [(1 - p, "That is the area to the right."), (z, "That is the z-score, not a probability."), (2 * p - 1, "That is the area between −z and z."),
                   (p - 0.5, "That is the area between the mean and this value. Add the half below the mean."), ((1 + p) / 2, "Read the area straight from the z-score. Nothing is added to it.")],
                  places=4, prob=True, sub="normal_probability", tags=["normal"], why=f"z = ({dec(x)} − {mu})/{sigma} = {dec(z)}, so the probability is {dec(p, 4)}.")
    if d == "medium":
        left = rng.random() < 0.5
        xx = mu - z * sigma if left else x
        return nq(rng, base + f"What is P(X {'<' if left else '>'} {dec(xx)})? {given}", 1 - p,
                  [(p, f"That is the area on the other side of z = {dec(-z if left else z)}."), (z, "That is the z-score, not a probability."), (2 * (1 - p), "That is both tails."),
                   (p - 0.5, "That is the area between the mean and this value."), (2 * p - 1, "That is the area between −z and z."), ((1 - p) / 2, "The tail is not halved.")],
                  places=4, prob=True, sub="normal_probability", tags=["normal"],
                  why=f"z = {dec(-z if left else z)}. By {'symmetry' if left else 'the complement rule'}, the area is 1 − {dec(p, 4)} = {dec(1 - p, 4)}.")
    return nq(rng, base + f"What is P({dec(mu - z * sigma)} < X < {dec(x)})? {given}", 2 * p - 1,
              [(p, "Subtract the area in the left tail."), (1 - p, "That is one tail."), (2 * (1 - p), "That is the area outside the interval."), (p - 0.5, "That is only the half of the interval above the mean."),
               ((1 + p) / 2, f"Take away both tails, each of area {dec(1 - p, 4)}.")],
              places=4, prob=True, sub="normal_probability", tags=["normal"],
              why=f"The limits are z = ±{dec(z)}. Area between = {dec(p, 4)} − (1 − {dec(p, 4)}) = {dec(2 * p - 1, 4)}.")


def sn_inverse(rng, d):
    """Finding a value from a percentile."""
    mu, sigma = rng.choice([(70, 6), (70, 10), (100, 10), (100, 12), (500, 40), (500, 100), (1200, 100)])          # no negative weights or scores
    pct, z = rng.choice([(90, 1.28), (95, 1.645), (80, 0.84), (97.5, 1.96), (75, 0.67)])
    if d != "easy" and rng.random() < 0.5:
        pct, z = 100 - pct, -z
    x = mu + z * sigma
    if d == "hard":
        return nq(rng, f"The fruits of one kind of plant have a mean weight of {mu} g, and the weights are normally distributed. If {dec(pct, 1)}% "
                       f"of them weigh less than {dec(x, 2)} g, what is the standard deviation? (The {dec(pct, 1)}th percentile of the "
                       f"standard normal distribution is z = {dec(z, 3)}.)", sigma,
                  [(abs(x - mu), "That is the distance from the mean. Divide it by z."), (abs(x - mu) * abs(z), "Divide the distance by z, do not multiply."), (abs(x - mu) / (pct / 100), "Divide by the z-score, not by the percentile."),
                   (abs(x / z), "Take the distance from the mean, not the weight itself."), (abs(x - mu) * 2, "One distance, divided by z, gives the standard deviation.")],
                  places=1, unit=" g", sub="normal_inverse", tags=["normal"],
                  why=f"{dec(x, 2)} = {mu} + ({dec(z, 3)})σ, so σ = {dec(x - mu, 2)}/{dec(z, 3)} ≈ {dec(sigma, 1)} g.")
    return nq(rng, f"Scores are normally distributed with mean {mu} and standard deviation {sigma}. What score is at the "
                   f"{dec(pct, 1)}th percentile? (The {dec(pct, 1)}th percentile of the standard normal distribution is z = {dec(z, 3)}.)",
              x, [(mu - z * sigma, "Check the sign of z: above the mean for a percentile over 50."), (mu + z, "Multiply z by the standard deviation."),
                  (mu * (1 + z / 10), "Use x = mean + z·SD.")],
              places=2, sub="normal_inverse", tags=["normal"], why=f"x = mean + z·SD = {mu} + ({dec(z, 3)})({sigma}) = {dec(x, 2)}.")


# --------------------------------------------------------------------------- Unit 2: probability

_BAGS = [("A bag holds {} red, {} blue and {} green marbles.", "marble", ("red", "blue", "green")),
         ("A drawer holds {} black, {} white and {} gray socks.", "sock", ("black", "white", "gray")),
         ("A box holds {} round, {} square and {} oval buttons.", "button", ("round", "square", "oval")),
         ("A parking lot holds {} red, {} white and {} silver cars.", "car", ("red", "white", "silver"))]
_BOTH = [("students at a school", "student", "plays a sport", "is in the band"), ("adults in a town", "adult", "owns a bicycle", "owns a car"),
         ("customers of a café", "customer", "orders a drink", "orders a snack"), ("homes in a county", "home", "has a garage", "has a garden")]
_EITHER = [("Two smoke alarms work independently of each other. In a fire, the first sounds with probability {a} and the second with probability {b}.",
            "at least one alarm sounds", ((0.9, 0.8), (0.95, 0.9), (0.8, 0.7), (0.9, 0.7))),
           ("On a school day the bus is late with probability {a}. Independently of that, it rains with probability {b}.",
            "at least one of these happens on a school day", ((0.2, 0.1), (0.3, 0.2), (0.15, 0.2), (0.1, 0.4))),
           ("Two players take one free throw each. The first makes it with probability {a} and the second, independently, with probability {b}.",
            "at least one of the two shots goes in", ((0.7, 0.6), (0.8, 0.5), (0.6, 0.5), (0.9, 0.6)))]


def pr_rules(rng, d):
    """Equally likely outcomes and complements; the addition rule; a union of independent events."""
    if d == "easy":
        scene, one, names = rng.choice(_BAGS)
        counts = rng.sample(range(3, 13), 3)
        n = sum(counts)
        i, j, k = rng.sample(range(3), 3)
        x, y, z = counts[i], counts[j], counts[k]
        lead = scene.format(*counts) + f" One {one} is chosen at random. What is the probability that it is "
        if rng.random() < 0.5:
            return nq(rng, lead + f"not {names[i]}?", (n - x) / n,
                      [(x / n, f"That is the probability that it is {names[i]}. Subtract it from 1."),
                       (y / n, f"That counts only the {names[j]} ones. The {names[k]} ones are not {names[i]} either."),
                       (2 / 3, "The three kinds are not equally likely: count each kind.")],
                      places=3, prob=True, sub="probability_rules", tags=["complement"],
                      why=f"{n - x} of the {n} are not {names[i]}: 1 − {x}/{n} = {n - x}/{n} = {dec((n - x) / n, 3)}.")
        return nq(rng, lead + f"{names[i]}?", x / n,
                  [(1 / 3, "The three kinds are not equally likely: count each kind."), (x / (n - x), f"Divide by all {n}, not by the {n - x} others."),
                   (1 - x / n, f"That is the probability that it is not {names[i]}.")],
                  places=3, prob=True, sub="probability_rules", tags=["equally_likely"],
                  why=f"All {n} are equally likely to be chosen, and {x} of them are {names[i]}: {x}/{n} = {dec(x / n, 3)}.")
    if d == "medium":
        a, b, both = rng.choice([(a, b, c) for a in (0.2, 0.3, 0.4, 0.5) for b in (0.25, 0.35, 0.45, 0.6) for c in (0.05, 0.1, 0.15) if a + b - c < 0.99])
        things, one, first, second = rng.choice(_BOTH)
        ans = a + b - both
        return nq(rng, f"One of the {things} is chosen at random. The probability that the {one} {first} is {a}, the probability that the "
                       f"{one} {second} is {b}, and the probability of both is {both}. What is the probability that the {one} {first} or "
                       f"{second} (or both)?", ans,
                  [(a + b, "Those for whom both are true are counted twice. Subtract them once."),
                   (ans - both, "That leaves out those for whom both are true."), (1 - ans, "That is the probability of neither."),
                   (a * b, "Multiplying gives the probability of both, and only for independent events.")],
                  prob=True, sub="probability_rules", tags=["addition_rule"], why=f"P(A or B) = P(A) + P(B) − P(A and B) = {a} + {b} − {both} = {dec(ans)}.")
    scene, what, pairs = rng.choice(_EITHER)
    a, b = rng.choice(pairs)
    ans = a + b - a * b
    return nq(rng, scene.format(a=a, b=b) + f" What is the probability that {what}?", ans,
              [(a * b, "That is the probability of both."), (a + b - 2 * a * b, "That is the probability of exactly one of the two. Both together count too."),
               (1 - a * b, "That is the probability that they do not both happen."), (1 - ans, "That is the probability of neither."),
               (a + b, "Both can happen together, so subtract the probability of both.")],
              places=3, prob=True, sub="probability_rules", tags=["addition_rule", "independence"],
              why=f"P(both) = ({a})({b}) = {dec(a * b, 3)}, so P(at least one) = {a} + {b} − {dec(a * b, 3)} = {dec(ans, 3)}.")


# (column heading, the one chosen, rows, columns); each row and column is (label, words after "the chosen one")
_TWO_WAY = [("Year", "student", (("Junior", "is a junior"), ("Senior", "is a senior")), (("Bus", "comes to school by bus"), ("Car", "comes to school by car"))),
            ("Shift", "part", (("Morning", "was made on the morning shift"), ("Night", "was made on the night shift")), (("Faulty", "is faulty"), ("Sound", "is not faulty"))),
            ("Group", "patient", (("Drug", "was given the drug"), ("Placebo", "was given the placebo")), (("Improved", "improved"), ("Did not", "did not improve"))),
            ("Plan", "member", (("Monthly", "has a monthly plan"), ("Yearly", "has a yearly plan")), (("Renewed", "renewed"), ("Left", "did not renew"))),
            ("Place", "shop", (("Downtown", "is downtown"), ("Mall", "is in the mall")), (("Open", "is open on Sundays"), ("Closed", "is closed on Sundays")))]


def pr_conditional(rng, d):
    """Joint, marginal and conditional proportions from a two-way table, and what they say about association."""
    head, one, rows, cols = rng.choice(_TWO_WAY)
    (r1, is1), (r2, is2) = rows
    a, b, c, e = (rng.randint(10, 60) for _ in range(4))
    if d == "hard":
        # The row with fewer in the first column must have the higher proportion there, so that counts mislead.
        while not (a < c and a / (a + b) > c / (c + e) + 0.08):
            a, b, c, e = (rng.randint(10, 60) for _ in range(4))
        if rng.random() < 0.5:
            (r1, is1), (r2, is2), a, b, c, e = (r2, is2), (r1, is1), c, e, a, b
    n = a + b + c + e
    if d != "hard" or (r1, r2) == (rows[0][0], rows[1][0]):
        body = [[r1, a, b, a + b], [r2, c, e, c + e]]
    else:
        body = [[r2, c, e, c + e], [r1, a, b, a + b]]
    stim = table(f"{n} {one}s", [head, cols[0][0], cols[1][0], "Total"], body + [["Total", a + c, b + e, n]])
    j = rng.randrange(2)
    x, y = (a, c) if j == 0 else (b, e)                        # the counts of the two rows in the column asked about
    what = cols[j][1]
    who = lambda v: f"one of those for which the table says “{v}”"
    if d == "easy":
        if rng.random() < 0.5:
            return nq(rng, f"One of the {n} {one}s in the table is chosen at random. What is the probability that the {one} {what}?", (x + y) / n,
                      [(x / n, f"That leaves out the {y} in the other row."), (y / n, f"That leaves out the {x} in the other row."),
                       (x / (x + y), f"Divide by all {n} {one}s, not by the total of the column.")],
                      places=3, prob=True, sub="conditional_probability", tags=["two_way_table", "marginal"], stim=stim,
                      why=f"The column total is {x + y}, so the probability is {x + y}/{n} = {dec((x + y) / n, 3)}.")
        return nq(rng, f"One of the {n} {one}s in the table is chosen at random. What is the probability that the {one} {is1} and {what}?", x / n,
                  [(x / (a + b), f"That is the share among those in the row “{r1}”. Divide by all {n}."),
                   (x / (x + y), f"That is the share of the column “{cols[j][0]}”. Divide by all {n}."),
                   ((x + y) / n, "Only one cell of the table meets both conditions.")],
                  places=3, prob=True, sub="conditional_probability", tags=["two_way_table", "joint"], stim=stim,
                  why=f"{x} of the {n} {one}s meet both conditions: {x}/{n} = {dec(x / n, 3)}.")
    if d == "medium":
        if rng.random() < 0.5:
            return nq(rng, f"One of the {n} {one}s in the table is chosen at random. Given that the {one} {is1}, what is the probability that the {one} {what}?", x / (a + b),
                      [(x / n, f"The condition limits the group to the row “{r1}”: divide by {a + b}."), (x / (x + y), f"That turns the condition around: it starts from the column “{cols[j][0]}”."),
                       ((x + y) / n, f"That is the probability for all {one}s, with no condition.")],
                      places=3, prob=True, sub="conditional_probability", tags=["two_way_table", "conditional"], stim=stim,
                      why=f"Of the {a + b} in the row “{r1}”, {x} are in the column “{cols[j][0]}”: {x}/{a + b} = {dec(x / (a + b), 3)}.")
        return nq(rng, f"One of the {n} {one}s in the table is chosen at random. Given that the {one} {what}, what is the probability that the {one} {is1}?", x / (x + y),
                  [(x / n, f"The condition limits the group to the column “{cols[j][0]}”: divide by {x + y}."), (x / (a + b), f"That turns the condition around: it starts from the row “{r1}”."),
                   ((a + b) / n, f"That is the probability for all {one}s, with no condition.")],
                  places=3, prob=True, sub="conditional_probability", tags=["two_way_table", "conditional"], stim=stim,
                  why=f"Of the {x + y} in the column “{cols[j][0]}”, {x} are in the row “{r1}”: {x}/{x + y} = {dec(x / (x + y), 3)}.")
    if a >= c:
        (r1, a, b), (r2, c, e) = (r2, c, e), (r1, a, b)
    p1, p2 = a / (a + b), c / (c + e)
    col = cols[0][0]
    rate = f"the proportions with “{col}” are {dec(p1)} for “{r1}” and {dec(p2)} for “{r2}”"
    size = f"the counts with “{col}” are {a} for “{r1}” and {c} for “{r2}”"
    return text(rng, f"In which row of the table is a {one} more likely to be in the column “{col}”?", f"“{r1}”, because {rate}",
                [(f"“{r2}”, because {size}", f"The two rows have different totals, {a + b} and {c + e}. Compare proportions, not counts."),
                 (f"Neither, because each of the two rows has some {one}s in the column “{col}” and some in the column “{cols[1][0]}”", "The question is whether the proportions differ, and they do."),
                 (f"“{r1}”, because its row total, {a + b}, is less than {c + e}, the total for “{r2}”", "The row is right, but not for this reason: a small row can have a low proportion too.")],
                sub="conditional_probability", tags=T + ["association"], stim=stim,
                why=f"{a}/{a + b} = {dec(p1)} for “{r1}” and {c}/{c + e} = {dec(p2)} for “{r2}”. The proportions differ, so the two variables are associated in these data.")


def pr_multiply(rng, d):
    """Multiplication rule, with and without replacement."""
    if d == "easy":
        p, k = rng.choice([0.5, 0.6, 0.8, 0.9]), rng.choice([2, 3])
        return nq(rng, f"A machine works on any given day with probability {p}, independently from day to day. What is the "
                       f"probability it works on each of the next {k} days?", p ** k,
                  [(p * k, "Multiply the probabilities; do not add them."), (p, "That is the probability for one day only."), (1 - p ** k, "That is the probability that it fails on at least one day."),
                   ((1 - p) ** k, "That is the probability that it fails every day.")],
                  places=3, prob=True, sub="multiplication_rule", tags=["independence"], why=f"({p}){sup(k)} = {dec(p ** k, 3)}.")
    r, b = rng.randint(3, 6), rng.randint(3, 6)
    n = r + b
    if d == "medium":
        val = r / n * (r - 1) / (n - 1)
        return nq(rng, f"A bag holds {r} red and {b} blue marbles. Two are drawn without replacement. What is the probability "
                       f"that both are red?", val,
                  [((r / n) ** 2, "Without replacement, the second draw has one fewer red and one fewer marble."),
                   (r / n, "That is the probability for the first draw only."), (r / n * b / (n - 1), "That is the probability of a red one and then a blue one.")],
                  places=3, prob=True, sub="multiplication_rule", tags=["conditional"], why=f"({r}/{n})({r - 1}/{n - 1}) = {dec(val, 3)}.")
    p, k = rng.choice([0.1, 0.2, 0.25, 0.3]), rng.choice([3, 4, 5])
    return nq(rng, f"Each ticket wins a prize with probability {p}, independently. If you buy {k} tickets, what is the "
                   f"probability that at least one wins?", 1 - (1 - p) ** k,
              [(p * k, "Adding overcounts the cases with more than one winner."), ((1 - p) ** k, "That is the probability that none wins."),
               (p ** k, "That is the probability that all win.")],
              places=3, prob=True, sub="multiplication_rule", tags=["at_least_one"], why=f"1 − P(none) = 1 − ({dec(1 - p)}){sup(k)} = {dec(1 - (1 - p) ** k, 3)}.")


def rv_expected(rng, d):
    """Mean of a discrete random variable."""
    vals = sorted(rng.sample([0, 1, 2, 5, 10, 20], 3))
    probs = rng.choice([(0.5, 0.3, 0.2), (0.2, 0.5, 0.3), (0.6, 0.3, 0.1), (0.25, 0.5, 0.25), (0.1, 0.4, 0.5)])
    ev = sum(v * p for v, p in zip(vals, probs))
    stim = table("Probability distribution of X", ["x"] + [str(v) for v in vals], [["P(X = x)"] + [dec(p) for p in probs]])
    if d == "easy":
        return nq(rng, "What is the expected value of X?", ev,
                  [(sum(vals) / 3, "Weight each value by its probability."), (vals[probs.index(max(probs))], "That is the most likely value."),
                   (sum(vals), "Multiply each value by its probability, then add.")], sub="expected_value", tags=["random_variable"], stim=stim,
                  why="E(X) = " + " + ".join(f"{v}({dec(p)})" for v, p in zip(vals, probs)) + f" = {dec(ev)}.")
    cost = rng.choice([c for c in (1, 2, 3) if abs(c - ev) > 0.05])                     # a fair game has nothing to work out
    if d == "medium":
        return nq(rng, f"X is the prize, in dollars, in a game that costs ${cost} to play. What is the expected net gain per play?",
                  ev - cost, [(ev, "Subtract the cost of playing."), (cost - ev, "Net gain is winnings minus cost."), (ev + cost, "Subtract the cost.")],
                  pre="$", sub="expected_value", tags=["random_variable"], stim=stim, why=f"E(X) = {dec(ev)}, so the net gain is {dec(ev)} − {cost} = {dec(ev - cost)} {units(round(ev - cost, 2), 'dollars')}.")
    var = sum((v - ev) ** 2 * p for v, p in zip(vals, probs))
    return nq(rng, "What is the standard deviation of X?", math.sqrt(var),
              [(var, "Take the square root of the variance."), (ev, "That is the mean."), ((vals[-1] - vals[0]) / 2, "Weight the squared deviations by the probabilities.")],
              sub="expected_value", tags=["random_variable", "sd"], stim=stim,
              why=f"E(X) = {dec(ev)}. Variance = Σ(x − {dec(ev)})²·P(x) = {dec(var, 3)}, so SD = {dec(math.sqrt(var))}.")


_RV_COUNTS = [("the number of customers in line at a bakery when a shopper arrives", "customers in line"),
              ("the number of goals a team scores in a match", "goals"),
              ("the number of defective bulbs in a box of four", "defective bulbs"),
              ("the number of calls a help desk receives in one minute", "calls"),
              ("the number of cars a randomly chosen household owns", "cars"),
              ("the number of free throws a player makes in four attempts", "free throws made")]
_RV_PROBS = [(0.1, 0.2, 0.4, 0.2, 0.1), (0.05, 0.25, 0.35, 0.25, 0.1), (0.3, 0.3, 0.2, 0.15, 0.05),
             (0.15, 0.35, 0.25, 0.15, 0.1), (0.2, 0.25, 0.3, 0.15, 0.1), (0.4, 0.25, 0.2, 0.1, 0.05)]


def rv_table_prob(rng, d):
    """Probabilities read from the distribution of a discrete random variable (Topic 2.8 of the revised course).
    This and ``rv_meaning`` took the place of linear transformations and sums of random variables, which the
    revision for 2026-27 removed."""
    what, noun = rng.choice(_RV_COUNTS)
    probs = rng.choice(_RV_PROBS)

    def stim(hide=None):
        return table(f"Probability distribution of X, {what}", ["x"] + [str(x) for x in range(5)],
                     [["P(X = x)"] + ["?" if i == hide else dec(p) for i, p in enumerate(probs)]])
    if d == "easy":
        k = rng.randrange(5)
        return nq(rng, f"X is {what}. One probability is missing from the table. What is P(X = {k})?", probs[k],
                  [(1 - probs[k], "That is the sum of the other four. Subtract it from 1."),
                   (0.2, "The five values need not be equally likely."),
                   (min(p for i, p in enumerate(probs) if i != k) / 2, "The five probabilities must add to 1.")],
                  prob=True, sub="probability_distributions", tags=["random_variable", "table"], stim=stim(k),
                  why="The probabilities add to 1: 1 − (" + " + ".join(dec(p) for i, p in enumerate(probs) if i != k)
                      + f") = {dec(probs[k])}.")
    if d == "medium":
        k = rng.choice([1, 2, 3])
        if rng.random() < 0.5:
            val, words = sum(probs[k:]), f"at least {k}"
            other = (sum(probs[k + 1:]), f"“At least {k}” includes {k} itself.")
            why = " + ".join(dec(p) for p in probs[k:])
        else:
            val, words = sum(probs[:k + 1]), f"at most {k}"
            other = (sum(probs[:k]), f"“At most {k}” includes {k} itself.")
            why = " + ".join(dec(p) for p in probs[:k + 1])
        return nq(rng, f"X is {what}. What is the probability that X is {words}?", val,
                  [other, (probs[k], f"Add the probability of every value that is {words}."),
                   (1 - val, "That is the probability of the other values.")],
                  prob=True, sub="probability_distributions", tags=["random_variable", "table"], stim=stim(),
                  why=f"P(X is {words}) = {why} = {dec(val)}.")
    if rng.random() < 0.5:
        a = rng.choice([0, 1])
        b = a + 2
        val = sum(probs[a + 1:b + 1])
        return nq(rng, f"X is {what}. What is the probability that X is more than {a} but no more than {b}?", val,
                  [(sum(probs[a:b + 1]), f"“More than {a}” leaves out {a}."), (sum(probs[a + 1:b]), f"“No more than {b}” includes {b}."),
                   (1 - val, "That is the probability of the other values.")],
                  prob=True, sub="probability_distributions", tags=["random_variable", "table"], stim=stim(),
                  why=f"The values {a + 1} and {b} qualify: {dec(probs[a + 1])} + {dec(probs[b])} = {dec(val)}.")
    k = rng.choice([2, 3])
    top, bottom = sum(probs[k:]), 1 - probs[0]
    return nq(rng, f"X is {what}. Given that X is at least 1, what is the probability that X is at least {k}?", top / bottom,
              [(top, "Divide by the probability of the condition, P(X ≥ 1)."), (top * bottom, "Divide by P(X ≥ 1); do not multiply."),
               (sum(probs[k + 1:]) / bottom, f"“At least {k}” includes {k} itself.")],
              places=3, prob=True, sub="probability_distributions", tags=["random_variable", "table", "conditional"], stim=stim(),
              why=f"P(X ≥ {k} | X ≥ 1) = P(X ≥ {k}) ÷ P(X ≥ 1) = {dec(top)} ÷ {dec(bottom)} = {dec(top / bottom, 3)}.")


_RV_MEANING = [("the number of customers who come to a food truck in an hour", "12.4", "3.1", "customers", "hour"),
               ("the number of points a player scores in a game", "18.6", "5.2", "points", "game"),
               ("the number of emails a clerk receives in a day", "46.5", "8.3", "emails", "day"),
               ("the number of eggs a flock lays in a day", "21.3", "2.4", "eggs", "day"),
               ("the number of riders who get on a bus at one stop", "6.8", "2.5", "riders", "trip")]


def rv_meaning(rng, d):
    """What the mean and standard deviation of a random variable say in context (Topic 2.9)."""
    what, mu, sd, unit, per = rng.choice(_RV_MEANING)
    lead = f"X is {what}. "
    if d == "easy":
        return text(rng, lead + f"The expected value of X is {mu}. Which interpretation is correct?",
                    f"Over a great many {per}s, X would average about {mu} {unit}",
                    [(f"In the next {per}, X will be {mu} {unit}", "An expected value describes the long run, not one outcome."),
                     (f"{mu} {unit} is the single most likely value of X in any one {per}", "The most likely value is the mode; the expected value is an average."),
                     (f"X is above {mu} in half of all {per}s", "That describes a median."),
                     (f"X stays close to {mu} {unit} in every {per}", "The mean says nothing about how much X varies.")],
                    sub="interpretation", tags=["random_variable", "interpretation"],
                    why="The expected value of a random variable is its mean: the long-run average over many repetitions.")
    if d == "medium":
        return text(rng, lead + f"X has mean {mu} and standard deviation {sd}. Which interpretation of the standard deviation is correct?",
                    f"X typically differs from {mu} by about {sd} {unit}",
                    [(f"X is never more than {sd} {unit} away from {mu}", "A standard deviation is a typical distance, not a limit."),
                     (f"The largest and smallest possible values of X are {sd} {unit} apart", "That would be the range."),
                     (f"The mean of X changes by {sd} {unit} from one {per} to the next", "The mean of X is fixed; X itself varies."),
                     (f"In {sd}% of {per}s, X is exactly {mu}", "A standard deviation is in the units of X, not a percent.")],
                    sub="interpretation", tags=["random_variable", "interpretation", "sd"],
                    why="The standard deviation is the typical distance between a value of X and the mean.")
    if rng.random() < 0.5:
        return text(rng, lead + f"The expected value of X is {mu}. A student objects that X is always a whole number, so "
                                f"{mu} must be a mistake. Which reply is correct?",
                    "An expected value is a long-run average, so it need not be a value X can take",
                    [("The student is right: an expected value must be one of the possible values", "An average of whole numbers need not be whole."),
                     (f"The expected value should be rounded to the nearest whole number of {unit} before it is reported", "Rounding would misstate the long-run average."),
                     ("The probabilities in the distribution must not add to 1", "A fractional mean says nothing about the probabilities."),
                     ("X must be a continuous random variable", "Counts are discrete; their mean can still be a fraction.")],
                    sub="interpretation", tags=["random_variable", "interpretation"],
                    why="The mean of a discrete random variable is a weighted average of its values, which is often not one of them.")
    return text(rng, f"Y is another random variable with the same mean as X, {mu}, and a larger standard deviation. " + lead
                     + "What does this say about Y?",
                f"Single values of Y tend to fall farther from {mu} than single values of X do",
                [("Over the long run, Y averages more than X", "The means are equal, so the long-run averages are equal."),
                 (f"Y is above {mu} more often than X is", "A larger spread does not make values above the mean more common."),
                 ("Y takes more distinct values than X", "Spread measures distance from the mean, not the number of values."),
                 (f"Y cannot be a count of {unit}", "Any random variable has a standard deviation.")],
                sub="interpretation", tags=["random_variable", "interpretation", "sd"],
                why="Equal means give equal long-run averages; the larger standard deviation means values lie farther from the mean.")


BINOM_SETTINGS = [
    ("Counting the heads in 20 tosses of a fair coin", "Yes: every condition is met", "Fixed number of independent trials, two outcomes, constant probability."),
    ("Counting how many of 15 randomly dialed households answer, when each answers with probability 0.3", "Yes: every condition is met",
     "Fixed number of independent trials with the same success probability."),
    ("Counting the tosses needed to get the first head", "No: the number of trials is not fixed", "A binomial setting has a fixed number of trials."),
    ("Counting the aces in 5 cards dealt from one deck without replacement", "No: the trials are not independent",
     "Each card dealt changes the probabilities for the next."),
    ("Recording the total shown when 10 dice are rolled", "No: each trial has more than two outcomes of interest", "A sum is not a count of successes."),
    ("Counting the free throws made in 12 attempts by a player who makes 80%, independently", "Yes: every condition is met", "Fixed n, independent trials, constant p."),
    ("Counting defective items among 8 chosen from a box of 10 without replacement", "No: the trials are not independent",
     "Sampling a large share of a small population without replacement breaks independence."),
    ("Counting the tickets bought until the first one that wins, when each wins with probability 0.1, independently", "No: the number of trials is not fixed", "The count of trials is itself the random quantity."),
    ("Counting correct guesses on a 25-question true/false quiz answered at random", "Yes: every condition is met", "25 independent trials, each with probability 0.5."),
]


def bi_setting(rng, d):
    """Recognizing a binomial setting; mean and SD of a count."""
    if d == "easy":
        return pick(rng, BINOM_SETTINGS, "{x}. Is this a binomial setting?", sub="binomial", tags=["binomial"],
                    note="Check the four conditions one at a time: a fixed number of trials, two outcomes, independence, the same probability.")
    n, p = rng.choice([(20, 0.5), (50, 0.2), (100, 0.1), (25, 0.4), (40, 0.25), (80, 0.75), (36, 0.5)])
    if d == "medium":
        return nq(rng, f"X is binomial with n = {n} and p = {p}. What is the mean of X?", n * p,
                  [(n * p * (1 - p), "That is the variance."), (math.sqrt(n * p * (1 - p)), "That is the standard deviation."), (n * (1 - p), "Multiply n by p.")],
                  sub="binomial", tags=["binomial", "mean"], why=f"Mean = np = ({n})({p}) = {dec(n * p)}.")
    return nq(rng, f"X is binomial with n = {n} and p = {p}. What is the standard deviation of X?", math.sqrt(n * p * (1 - p)),
              [(n * p * (1 - p), "Take the square root."), (n * p, "That is the mean."), (math.sqrt(n * p), "Include the factor (1 − p).")],
              sub="binomial", tags=["binomial", "sd"], why=f"SD = √(np(1 − p)) = √({dec(n * p * (1 - p), 3)}) = {dec(math.sqrt(n * p * (1 - p)))}.")


_BI_PARTS = [("Each battery from a factory is faulty with probability {p}, independently of the others. In a pack of {n}", "batteries are faulty", (0.05, 0.1, 0.2)),
             ("A player makes each free throw with probability {p}, independently of the others. In {n} free throws", "are made", (0.6, 0.7, 0.75, 0.8)),
             ("Each seed of a kind sprouts with probability {p}, independently of the others. Of {n} seeds", "sprout", (0.6, 0.75, 0.8, 0.9)),
             ("Each caller to a radio show gets on the air with probability {p}, independently of the others. Of {n} callers", "get on the air", (0.1, 0.2, 0.25))]


def bi_prob(rng, d):
    """Binomial probabilities for small n: all successes; exactly k; at least 2 or at most 1."""
    n = rng.choice([3, 4, 5])
    p = rng.choice([0.2, 0.25, 0.4, 0.5, 0.6])
    b = lambda k: math.comb(n, k) * p ** k * (1 - p) ** (n - k)
    if d == "easy":
        return nq(rng, f"A spinner lands on red with probability {p}. In {n} independent spins, what is the probability that it "
                       f"lands on red every time?", p ** n,
                  [(p * n, "Multiply the probabilities; do not add them."), ((1 - p) ** n, "That is the probability of no reds."), (p, "That is the probability for one spin."),
                   (1 - (1 - p) ** n, "That is the probability of at least one red.")],
                  places=4, prob=True, sub="binomial", tags=["binomial"], why=f"({p}){sup(n)} = {dec(p ** n, 4)}.")
    if d == "medium":
        k = rng.randint(1, n - 1)
        return nq(rng, f"X is binomial with n = {n} and p = {p}. What is P(X = {k})?", b(k),
                  [(p ** k * (1 - p) ** (n - k), f"Multiply by the number of ways to place the successes, C({n}, {k}) = {math.comb(n, k)}."),
                   (math.comb(n, k) * p ** k, f"Include the {n - k} failure{'s' if n - k > 1 else ''}."), (k / n, "That is the proportion of successes, not its probability."),
                   (sum(b(i) for i in range(k + 1)), f"That is P(X ≤ {k})."), (sum(b(i) for i in range(k, n + 1)), f"That is P(X ≥ {k}).")],
                  places=4, prob=True, sub="binomial", tags=["binomial"],
                  why=f"C({n}, {k})({p}){sup(k)}({dec(1 - p)}){sup(n - k)} = {math.comb(n, k)} × {dec(p ** k * (1 - p) ** (n - k), 5)} = {dec(b(k), 4)}.")
    scene, verb, ps = rng.choice(_BI_PARTS)
    n, p = rng.choice([5, 6, 8, 10]), rng.choice(ps)
    q = dec(1 - p)
    none, one = (1 - p) ** n, n * p * (1 - p) ** (n - 1)
    every, but = p ** n, n * p ** (n - 1) * (1 - p)
    lead = scene.format(p=p, n=n)
    if p < 0.5:
        ans = 1 - none - one
        return nq(rng, f"{lead}, what is the probability that at least 2 {verb}?", ans,
                  [(1 - none, "That is the probability of at least 1. Take away P(X = 1) as well."), (none + one, "That is the probability of at most 1."),
                   (1 - none - one - b_(n, p, 2), "That leaves out exactly 2, and “at least 2” includes it."), (b_(n, p, 2), "That is the probability of exactly 2.")],
                  places=3, prob=True, sub="binomial", tags=["binomial", "complement"],
                  why=f"P(X ≥ 2) = 1 − P(X = 0) − P(X = 1) = 1 − ({q}){sup(n)} − {n}({p})({q}){sup(n - 1)} ≈ 1 − {dec(none, 5)} − {dec(one, 5)} ≈ {dec(ans, 3)}.")
    ans = every + but
    return nq(rng, f"{lead}, what is the probability that at least {n - 1} {verb}?", ans,
              [(every, f"That is the probability that all {n} do. Add P(X = {n - 1})."), (but, f"That is the probability of exactly {n - 1}. Add P(X = {n})."),
               (1 - ans, f"That is the probability of fewer than {n - 1}."), (p ** (n - 1), "That leaves out where the one failure falls and how likely it is.")],
              places=3, prob=True, sub="binomial", tags=["binomial", "complement"],
              why=f"P(X ≥ {n - 1}) = P(X = {n - 1}) + P(X = {n}) = {n}({p}){sup(n - 1)}({q}) + ({p}){sup(n)} ≈ {dec(but, 5)} + {dec(every, 5)} ≈ {dec(ans, 3)}.")


def b_(n, p, k):
    return math.comb(n, k) * p ** k * (1 - p) ** (n - k)


# (what X counts, the trials, "orders arrive late", "sets of 40 orders", n, chance of a trial going the way that is told,
#  how it is told, whether X counts the other outcome)
_BI_WORDS = [("the number of orders that arrive late among {n} orders", "Each order from a store arrives on time with probability {q}, independently of the others.", "orders", 40, 0.85, 0.15),
             ("the number of missed free throws in {n} tries", "A player makes each free throw with probability {q}, independently of the others.", "tries", 50, 0.8, 0.2),
             ("the number of seeds that fail to sprout among {n} seeds", "Each seed of a kind sprouts with probability {q}, independently of the others.", "seeds", 60, 0.9, 0.1),
             ("the number of wrong answers on a quiz of {n} questions", "A student answers each question correctly with probability {q}, independently of the others.", "questions", 30, 0.7, 0.3),
             ("the number of guests who do not come among {n} guests invited", "Each guest who is invited comes with probability {q}, independently of the others.", "guests", 48, 0.75, 0.25)]


def bi_meaning(rng, d):
    """Which outcome is the success; the mean and standard deviation in context; a probability from a simulation (2.10.C and 2.10.D)."""
    what, how, unit, n, q, p = rng.choice(_BI_WORDS)
    what = what.format(n=n)
    if d == "easy":
        return text(rng, how.format(q=q) + f" X is {what}. X is a binomial random variable. What are n and p?", f"n = {n} and p = {p}",
                    [(f"n = {n} and p = {q}", f"X counts the other outcome, so the success here has probability 1 − {q}."),
                     (f"n = {dec(n * p)} and p = {p}", f"{dec(n * p)} is the mean, np. The number of trials is {n}."),
                     (f"n = {dec(n * p)} and p = {q}", f"The number of trials is {n}, and X counts the outcome with probability 1 − {q}.")],
                    sub="binomial", tags=T + ["binomial", "parameters"],
                    why=f"There are {n} trials, and a success is the outcome that X counts. Its probability is 1 − {q} = {p}.")
    mu, sd = n * p, math.sqrt(n * p * q)
    if d == "medium":
        ask_mean = rng.random() < 0.5
        lead = how.format(q=q) + f" X is {what}. X has a mean of {dec(mu)} and a standard deviation of about {dec(sd, 1)}. "
        if ask_mean:
            return text(rng, lead + "Which statement interprets the mean?", f"Over many sets of {n} {unit}, the average value of X would be close to {dec(mu)}",
                        [(f"In the next set of {n} {unit}, the value of X will be {dec(mu)}", "The mean describes the long run, not one set."),
                         (f"In about half of all sets of {n} {unit}, the value of X would turn out to be greater than {dec(mu)}", "That describes a median. The mean is the long-run average."),
                         (f"In every set of {n} {unit}, the value of X is at most {dec(mu)}", f"X can be any whole number from 0 to {n}. The mean does not limit it.")],
                        sub="binomial", tags=T + ["binomial", "interpretation"], why=f"The mean, np = {n}({p}) = {dec(mu)}, is the long-run average of X over many sets of {n} {unit}.")
        return text(rng, lead + "Which statement interprets the standard deviation?", f"In sets of {n} {unit}, X typically differs from {dec(mu)} by about {dec(sd, 1)}",
                    [(f"In every set of {n} {unit}, X is within {dec(sd, 1)} of {dec(mu)}", "The standard deviation is a typical distance from the mean, not a limit."),
                     (f"From one set of {n} {unit} to the next one, the value of X changes by {dec(sd, 1)}, up or down", "It measures distance from the mean, not from one value to the next."),
                     (f"In {dec(sd, 1)}% of sets of {n} {unit}, X equals {dec(mu)}", "The standard deviation has the units of X. It is not a percent of the sets.")],
                    sub="binomial", tags=T + ["binomial", "interpretation", "sd"], why=f"√(np(1 − p)) = √({dec(mu)}·{q}) ≈ {dec(sd, 1)} is the typical distance of X from its mean, {dec(mu)}.")
    # hard: X in small sets, simulated 200 times
    m = rng.choice([8, 10, 12])
    runs = 200
    small = what.replace(str(n), str(m))
    sims = [sum(rng.random() < p for _ in range(m)) for _ in range(runs)]
    top = max(sims)
    k = rng.choice([v for v in range(1, top) if 6 <= sum(x >= v for x in sims) <= 150] or [1])
    counts = [sims.count(v) for v in range(top + 1)]
    cut = 4 if top > 4 else top
    k = min(k, cut)
    heads = [str(v) for v in range(cut)] + ([f"{cut} or more"] if top > cut else [str(cut)])
    cells = counts[:cut] + [sum(counts[cut:])]
    up = sum(cells[k:])
    ans = up / runs
    stim = table(f"X in {runs} simulated sets of {m} {unit}", ["X", "Sets"], [[h, str(c)] for h, c in zip(heads, cells)])
    return nq(rng, how.format(q=q) + f" X is {small}. A student simulates {runs} sets of {m} {unit}. The table shows how often each value of X came up. "
                                     f"Based on the simulation, what is the estimated probability that X is at least {k}?", ans,
              [(cells[k] / runs, f"That uses only the sets in one row. Add every row from {k} up."), ((up - cells[k]) / runs, f"“At least {k}” includes {k} itself."),
               (1 - ans, f"That is the share of the sets with fewer than {k}."), (up / runs / 2, f"Divide {up} by the {runs} sets."), (k / m, f"That is {k} out of {m}, one possible result. The question asks how often such results came up.")],
              places=3, prob=True, sub="binomial", tags=["binomial", "simulation"], stim=stim,
              why=f"X was {k} or more in " + " + ".join(str(c) for c in cells[k:]) + f"{f' = {up}' if len(cells[k:]) > 1 else ''} of the {runs} sets: {up}/{runs} = {dec(ans, 3)}.")


def cap_first(s):
    return s[0].upper() + s[1:]


def sm_proportion(rng, d):
    """Sampling distribution of a sample proportion."""
    p, n = rng.choice([(0.5, 100), (0.2, 400), (0.4, 600), (0.1, 900), (0.5, 400), (0.3, 2100), (0.2, 100), (0.36, 144)])
    se = math.sqrt(p * (1 - p) / n)
    if d == "easy":
        return nq(rng, f"In a large population, {dec(p * 100, 0)}% have a certain trait. For random samples of size {n}, what is the "
                       f"mean of the sampling distribution of the sample proportion?", p,
                  [(p * n, "That is the expected count."), (se, "That is the standard deviation."), (1 - p, "The mean equals the population proportion.")],
                  places=3, sub="sampling_distributions", tags=["proportion"], why=f"The sample proportion is unbiased: its mean is p = {p}.")
    if d == "medium":
        return nq(rng, f"In a large population, {dec(p * 100, 0)}% have a certain trait. For random samples of size {n}, what is the "
                       f"standard deviation of the sample proportion?", se,
                  [(p * (1 - p) / n, "Take the square root."), (math.sqrt(n * p * (1 - p)), "That is the SD of the count."), (math.sqrt(p / n), "Include the factor (1 − p).")],
                  places=4, sub="sampling_distributions", tags=["proportion"], why=f"√(p(1 − p)/n) = √(({p})({dec(1 - p)})/{n}) = {dec(se, 4)}.")
    return nq(rng, f"A sample proportion from samples of size {n} has standard deviation {dec(se, 4)}. About what sample size "
                   f"would cut that standard deviation in half?", 4 * n,
              [(2 * n, "The SD shrinks with the square root of n."), (n / 2, "A larger sample is needed."), (n * n, "Quadruple the sample size.")],
              places=0, sub="sampling_distributions", tags=["proportion", "sample_size"], why=f"The SD is proportional to 1/√n, so halving it needs 4 times the sample: {4 * n}.")


def sm_mean(rng, d):
    """Sampling distribution of a sample mean."""
    mu, sigma, n = rng.choice([(100, 15, 25), (70, 12, 36), (500, 100, 100), (50, 8, 16), (20, 6, 9), (250, 40, 64), (12, 3, 36)])
    se = sigma / math.sqrt(n)
    if d == "easy":
        return nq(rng, f"A population has mean {mu} and standard deviation {sigma}. For random samples of size {n}, what is the "
                       f"standard deviation of the sample mean?", se,
                  [(sigma, "Averages vary less than individuals."), (sigma / n, "Divide by the square root of n."), (sigma * math.sqrt(n), "Divide, do not multiply.")],
                  sub="sampling_distributions", tags=["mean"], why=f"σ/√n = {sigma}/√{n} = {dec(se)}.")
    if d == "medium":
        k = rng.choice([1, 2])
        return nq(rng, f"A population has mean {mu} and standard deviation {sigma}. For random samples of size {n}, the sample "
                       f"mean is approximately normal. About what percent of sample means fall between {dec(mu - k * se)} and "
                       f"{dec(mu + k * se)}?", 68 if k == 1 else 95,
                  [(p, "Use the standard deviation of the sample mean, σ/√n.") for p in (68, 95, 99.7, 50) if p != (68 if k == 1 else 95)],
                  places=1, unit="%", sub="sampling_distributions", tags=["mean", "normal"],
                  why=f"SD of the mean = {sigma}/√{n} = {dec(se)}; the limits are {k} such SD from {mu}.")
    return text(rng, f"A population is strongly skewed right with mean {mu}. Which statement about the sampling distribution of "
                     f"the mean for random samples of size {n * 4} is correct?",
                f"It is approximately normal with mean {mu}",
                [(f"It is skewed right with mean {mu}, like the population", "For large samples the central limit theorem applies."),
                 (f"It is approximately normal with mean {dec(mu / math.sqrt(n * 4))}", "The mean of the sample means equals the population mean."),
                 ("Its shape cannot be known without the population's standard deviation", "The central limit theorem gives the shape.")],
                sub="sampling_distributions", tags=T + ["central_limit_theorem"],
                why="By the central limit theorem, means of large random samples are approximately normal whatever the population's shape.")


BIAS_STATS = [
    ("The sample mean, as an estimator of the population mean", "Unbiased", "Its sampling distribution is centered at the population mean."),
    ("The sample proportion, as an estimator of the population proportion", "Unbiased", "Its sampling distribution is centered at p."),
    ("The sample maximum, as an estimator of the population maximum", "Biased: it tends to be too low", "A sample can never exceed the population maximum."),
    ("The sample range, as an estimator of the population range", "Biased: it tends to be too low", "A sample rarely contains both extremes."),
    ("The sample minimum, as an estimator of the population minimum", "Biased: it tends to be too high", "A sample can never go below the population minimum."),
]


# (question, answer, why, wrong answers with their notes)
_SAMPLING_IDEAS = [
    ("A researcher quadruples the size of a random sample. What happens to the sampling distribution of the sample mean?",
     "Its center stays the same and its standard deviation is halved", "The standard deviation is σ/√n: four times the sample size halves it. The mean stays at μ.",
     [("Its center and its standard deviation are both halved", "The center is the population mean, whatever the sample size."),
      ("Its center stays the same and its standard deviation is divided by 4", "The standard deviation depends on √n, and √4 = 2."),
      ("Its center moves closer to the population mean", "The center is already at the population mean. A larger sample changes the spread.")]),
    ("What does the sampling distribution of a sample proportion describe?",
     "The values the sample proportion takes over all possible samples of the same size", "A sampling distribution is the distribution of a statistic across repeated samples.",
     [("The values of the variable for the individuals in one sample", "That is the distribution of one sample."),
      ("The values of the variable for every individual in the population", "That is the distribution of the population."),
      ("The proportion of all possible samples that give a biased estimate", "Bias belongs to a method, not to some of its samples.")]),
    ("A poll of 400 people and a poll of 1,600 people are taken from the same population by the same random method. How do their sample proportions compare?",
     "Both are unbiased, and the larger poll's proportion varies half as much", "Sample size affects variability, not bias: √(p(1 − p)/n) is halved when n is multiplied by 4.",
     [("The larger poll is less biased, and both proportions vary equally", "It is the other way around: the bias is the same and the variability is not."),
      ("Both are unbiased, and the larger poll's proportion varies one-quarter as much", "The standard deviation depends on √n, and √4 = 2."),
      ("Both are unbiased, and they vary equally because the population is the same", "The variability depends on the sample size as well.")]),
    ("One city has 200,000 adults and another has 2 million. A random sample of 1,000 adults is taken from each. The true proportions are equal. How does the variability of the two sample proportions compare?",
     "It is about the same, because it depends on the sample size and not on the population size", "When a sample is a small part of the population, the standard deviation, √(p(1 − p)/n), depends only on p and n.",
     [("It is much greater in the larger city, because more adults are left out", "How many are left out does not matter as long as the sample is a small part of the population."),
      ("It is much greater in the smaller city, because it has fewer adults to choose from", "Both samples are far below 10% of their populations, so the population sizes hardly matter."),
      ("It is ten times as great in the larger city, because it has ten times as many adults", "The population size is not in the formula √(p(1 − p)/n).")]),
    ("A statistic is used to estimate a parameter. What does it mean to say the statistic has low variability but high bias?",
     "Its values from different samples are close together but centered away from the parameter", "Bias is about where the sampling distribution is centered; variability is about how spread out it is.",
     [("Its values from different samples are spread out but centered at the parameter", "That is high variability and no bias."),
      ("Its values from different samples are close together and centered at the parameter", "That is low variability and no bias."),
      ("Its values from different samples are spread out and centered away from the parameter", "That is high variability and high bias.")]),
    ("Test scores in a large population are normally distributed with standard deviation 10. Which is more likely: one randomly chosen score more than 5 points above the mean, or a random sample of 25 scores with a mean more than 5 points above the mean?",
     "The single score, because the means of samples vary less than single scores", "The mean of 25 scores has standard deviation 10/√25 = 2, so 5 points is 2.5 standard deviations away; for one score it is only 0.5.",
     [("The sample mean, because it is based on more scores", "More scores make the sample mean stay closer to the population mean."),
      ("Neither, because both are centered at the same population mean", "The centers are the same, but the spreads are not: 10 for one score and 2 for the mean."),
      ("The sample mean, because 25 scores add up to more than one score does", "A mean is a total divided by 25. It varies less than a single score.")]),
]


def sm_concepts(rng, d):
    """Parameters, statistics, bias and variability."""
    if d == "easy":
        value, what, kind = rng.choice([
            ("In a poll of 800 voters, 54% favor a measure", "54%", "A statistic"), ("The mean height of all the students at a school is 65 inches", "65 inches", "A parameter"),
            ("A sample of 40 batteries lasts 9.2 hours on average", "9.2 hours", "A statistic"), ("Of all the cars a plant made last year, 2% needed repair", "2%", "A parameter"),
            ("A random sample of 50 trees has a mean diameter of 12 inches", "12 inches", "A statistic"), ("A town counted all of its households and found that 61% own a pet", "61%", "A parameter")])
        return text(rng, f"{value}. Is the value {what} a parameter or a statistic?", kind,
                    [("A parameter" if kind == "A statistic" else "A statistic", "Ask whether it describes the whole population or a sample."),
                     ("A random variable", "The stated value is a fixed number."), ("A standard error", "It is a mean or a proportion.")],
                    sub="sampling_distributions", tags=T + ["parameter_statistic"],
                    why="A parameter describes a population; a statistic describes a sample.")
    if d == "medium":
        return pick(rng, BIAS_STATS, "{x}, is biased or unbiased?", sub="sampling_distributions", tags=["bias"],
                    note="Ask where the values from many samples would be centered: at the parameter, below it or above it?",
                    labels=["Unbiased", "Biased: it tends to be too low", "Biased: it tends to be too high", "Biased: its direction depends on the sample size"])
    q, a, why, wrong = rng.choice(_SAMPLING_IDEAS)
    return text(rng, q, a, wrong, sub="sampling_distributions", tags=T + ["variability"], why=why)


# --------------------------------------------------------------------------- Unit 3: proportions

ZSTAR = [(90, 1.645), (95, 1.96), (99, 2.576)]


def _prop(rng):
    return rng.choice([(0.5, 400), (0.4, 600), (0.2, 400), (0.6, 150), (0.3, 2100), (0.8, 100), (0.5, 100), (0.25, 300), (0.1, 900)])


def ci_prop(rng, d):
    """One-sample z interval for a proportion."""
    ph, n = _prop(rng)
    conf, z = rng.choice(ZSTAR)
    se = math.sqrt(ph * (1 - ph) / n)
    me = z * se
    who, do = rng.choice([("adults in a state", "support a proposal"), ("students at a large university", "live off campus"), ("customers of a phone company", "plan to switch"),
                          ("households in a county", "recycle glass")])
    base = f"In a random sample of {n} {who}, {dec(ph * n, 0)} {do}. "
    if d == "easy":
        return nq(rng, base + "What is the standard error of the sample proportion?", se,
                  [(ph, "That is the sample proportion."), (ph * (1 - ph) / n, "Take the square root."), (math.sqrt(ph / n), "Include the factor (1 − p̂).")],
                  places=4, sub="confidence_intervals", tags=["proportion", "standard_error"],
                  why=f"p̂ = {dec(ph)}; SE = √(({dec(ph)})({dec(1 - ph)})/{n}) = {dec(se, 4)}.")
    if d == "medium":
        return nq(rng, base + f"What is the margin of error of a {conf}% confidence interval for the population proportion? (z* = {z})",
                  me, [(se, "Multiply the standard error by z*."), (z * ph * (1 - ph) / n, "Take the square root inside the standard error."),
                       (2 * me, "That is the full width of the interval.")],
                  places=3, sub="confidence_intervals", tags=["proportion", "margin_of_error"],
                  why=f"ME = z*·SE = ({z})({dec(se, 4)}) = {dec(me, 3)}.")
    lo, hi = ph - me, ph + me
    return text(rng, base + f"Which is the {conf}% confidence interval for the population proportion? (z* = {z})",
                f"{dec(lo, 3)} to {dec(hi, 3)}",
                [(f"{dec(ph - se, 3)} to {dec(ph + se, 3)}", "Multiply the standard error by z*."),
                 (f"{dec(ph - me / 2, 3)} to {dec(ph + me / 2, 3)}", "Add and subtract the whole margin of error."),
                 (f"{dec(ph, 3)} to {dec(hi, 3)}", "The interval is centered at the sample proportion.")],
                sub="confidence_intervals", tags=T + ["proportion", "interval"],
                why=f"Margin of error: z*·SE = ({z})({dec(se, 4)}) = {dec(me, 3)}. The interval is {dec(ph)} ± {dec(me, 3)}.")


_CI_THINGS = [("voters in a city", "favor a new park"), ("students at a university", "commute"), ("adults in a state", "exercise daily"), ("households in a county", "have solar panels")]
# (the change, the effect, why, wrong answers with their notes)
_CI_CHANGES = [
    ("the confidence level is raised, with the same data", "It becomes wider", "More confidence needs a larger critical value, which makes the margin of error larger.",
     [("It becomes narrower", "A higher level needs a larger critical value, so the margin grows."), ("It stays the same width", "The data are the same, but the critical value is not."),
      ("It moves so that its center is higher", "The center is the sample proportion, which has not changed.")]),
    ("the confidence level is lowered, with the same data", "It becomes narrower", "A smaller critical value gives a smaller margin of error.",
     [("It becomes wider", "A lower level needs a smaller critical value, so the margin shrinks."), ("It stays the same width", "The data are the same, but the critical value is not."),
      ("It moves so that its center is lower", "The center is the sample proportion, which has not changed.")]),
    ("the sample size is larger, with the same sample proportion and confidence level", "It becomes narrower", "The standard error, √(p̂(1 − p̂)/n), shrinks as n grows.",
     [("It becomes wider", "A larger sample gives a smaller standard error, not a larger one."), ("It stays the same width", "The standard error depends on the sample size."),
      ("It moves so that its center is higher", "The center is the sample proportion, which is the same.")]),
    ("the sample size is a quarter as large, with the same sample proportion and confidence level", "It becomes twice as wide", "The width is proportional to 1/√n. With n divided by 4, √n is divided by 2 and the width doubles.",
     [("It becomes four times as wide", "The width depends on √n, not on n."), ("It becomes half as wide", "A smaller sample gives a wider interval, not a narrower one."),
      ("It stays the same width", "The standard error depends on the sample size.")]),
    ("the sample size is four times as large, with the same sample proportion and confidence level", "It becomes half as wide", "The width is proportional to 1/√n. With 4 times the sample, √n doubles and the width is halved.",
     [("It becomes a quarter as wide", "The width depends on √n, not on n."), ("It becomes twice as wide", "A larger sample gives a narrower interval, not a wider one."),
      ("It stays the same width", "The standard error depends on the sample size.")]),
    ("the sample size is nine times as large, with the same sample proportion and confidence level", "It becomes a third as wide", "The width is proportional to 1/√n. With 9 times the sample, √n is 3 times as large and the width is a third.",
     [("It becomes a ninth as wide", "The width depends on √n, not on n."), ("It becomes three times as wide", "A larger sample gives a narrower interval, not a wider one."),
      ("It stays the same width", "The standard error depends on the sample size.")]),
]


def ci_interpret(rng, d):
    """What a confidence interval says, and what changes its width."""
    lo = rng.choice([0.31, 0.42, 0.55, 0.18, 0.63])
    hi = round(lo + rng.choice([0.06, 0.08, 0.1]), 2)
    conf = rng.choice([90, 95, 99])
    who, do = rng.choice(_CI_THINGS)
    if d == "easy":
        return nq(rng, f"A confidence interval for the proportion of {who} who {do} is {lo} to {dec(hi)}. What is the margin of error?", (hi - lo) / 2,
                  [(hi - lo, "That is the width; the margin is half of it."), ((hi + lo) / 2, "That is the sample proportion, the center of the interval."),
                   (hi, "That is the upper end of the interval.")],
                  places=3, prob=True, sub="confidence_intervals", tags=["margin_of_error"], why=f"The margin of error is half the width: ({dec(hi)} − {lo})/2 = {dec((hi - lo) / 2, 3)}.")
    if d == "medium":
        return text(rng, f"From a random sample, a {conf}% confidence interval for the proportion of {who} who {do} is {lo} to {dec(hi)}. Which is a correct interpretation?",
                    f"We are {conf}% confident that the proportion of all {who} who {do} is between {lo} and {dec(hi)}",
                    [(f"We are {conf}% confident that the proportion of people in this sample who {do} is between {lo} and {dec(hi)}", "The sample proportion is known: it is the center of the interval. The interval estimates the population."),
                     (f"{conf}% of all random samples of this size would give a sample proportion between {lo} and {dec(hi)}", "Other samples give other intervals. This one does not describe their proportions."),
                     (f"There is a {conf}% probability that the proportion of all {who} who {do} is between {lo} and {dec(hi)}", f"The population proportion is a fixed number, inside this interval or not. The {conf}% says how often the method works.")],
                    sub="confidence_intervals", tags=T + ["interpretation"],
                    why="The interval estimates the population proportion; the confidence is in the method that produced it.")
    change, effect, why, wrong = rng.choice(_CI_CHANGES)
    return text(rng, f"A confidence interval for the proportion of {who} who {do} is made from a random sample. How would the interval be different if {change}?", effect, wrong,
                sub="confidence_intervals", tags=T + ["margin_of_error"], why=why)


def ci_size(rng, d):
    """The large-counts condition, and the sample size for a margin of error."""
    if d == "easy":
        n, ph = rng.choice([(40, 0.1), (200, 0.3), (50, 0.9), (500, 0.04), (30, 0.5), (1000, 0.02), (25, 0.2), (60, 0.25), (150, 0.96), (80, 0.35)])
        ok = n * ph >= 10 and n * (1 - ph) >= 10
        return text(rng, f"A random sample of {n} has a sample proportion of {ph}. Is the large-counts condition for a z interval met?",
                    (f"Yes: there are {dec(n * ph, 0)} successes and {dec(n * (1 - ph), 0)} failures" if ok else
                     f"No: there are {dec(n * ph, 0)} successes and {dec(n * (1 - ph), 0)} failures"),
                    [((f"No: there are {dec(n * ph, 0)} successes and {dec(n * (1 - ph), 0)} failures" if ok else
                       f"Yes: there are {dec(n * ph, 0)} successes and {dec(n * (1 - ph), 0)} failures"), "Both counts must be at least 10."),
                     (f"Yes: the sample size, {n}, is at least 30" if n >= 30 else f"No: the sample size, {n}, is less than 30", "That check is for means. For a proportion, count the successes and the failures."),
                     ("It cannot be checked, because the size of the population is not given", "The population size matters for the 10% condition. The counts come from the sample.")],
                    sub="confidence_intervals", tags=T + ["conditions"], why="Both the number of successes and the number of failures must be at least 10.")
    me, z = rng.choice([F(2, 100), F(3, 100), F(4, 100), F(5, 100), F(1, 10)]), F(196, 100)
    p = F(1, 2) if d == "medium" else rng.choice([F(1, 10), F(2, 10), F(3, 10), F(7, 10), F(8, 10)])
    exact = z * z * p * (1 - p) / (me * me)                  # exact fractions: 1.96²·0.25/0.02² is 2,401, not a little more
    n = math.ceil(exact)
    shown = f"{float(me):g}"
    if d == "medium":
        return nq(rng, f"A pollster wants a margin of error of at most {shown} at 95% confidence, and uses p̂ = 0.5 to be safe "
                       f"(z* = 1.96). What is the smallest sample size that works?", n,
                  [(math.ceil(z * p / me), "Square the ratio z*/ME."), (math.ceil(exact * me), "Square the margin of error too."),
                   (math.ceil(p * p / (me * me)), "Include the square of z*."), (4 * n, "p̂(1 − p̂) is 0.25 here, not 1.")],
                  places=0, sub="confidence_intervals", tags=["sample_size"],
                  why=f"n ≥ (z*)²·p̂(1 − p̂)/ME² = (1.96)²(0.25)/({shown})² {'=' if (100 * exact).denominator == 1 else '≈'} {dec(exact)}, so n is {n}" + ("." if exact.denominator == 1 else ", rounded up."))
    safe = math.ceil(z * z / 4 / (me * me))
    return nq(rng, f"An earlier survey put a proportion at {float(p):g}. A new survey is to estimate it with a margin of error of at most {shown} at 95% "
                   f"confidence (z* = 1.96). Using the earlier value for p̂, what is the smallest sample size that works?", n,
              [(safe, f"That uses p̂ = 0.5. The earlier value, {float(p):g}, allows a smaller sample."), (math.ceil(z * z * p / (me * me)), f"Include the factor 1 − p̂ = {float(1 - p):g}."),
               (math.ceil(p * (1 - p) / (me * me)), "Include the square of z*."), (math.ceil(z * p * (1 - p) / (me * me)), "z* is squared as well."), (math.ceil(exact * me), "Square the margin of error too.")],
              places=0, sub="confidence_intervals", tags=["sample_size"],
              why=f"n ≥ (z*)²·p̂(1 − p̂)/ME² = (1.96)²({float(p):g})({float(1 - p):g})/({shown})² {'=' if (100 * exact).denominator == 1 else '≈'} {dec(exact)}, so n is {n}" + ("." if exact.denominator == 1 else ", rounded up."))


def tp_stat(rng, d):
    """Hypotheses and the test statistic for one proportion."""
    p0, n = rng.choice([(0.5, 100), (0.5, 400), (0.2, 400), (0.4, 600), (0.25, 300), (0.1, 900), (0.8, 400)])
    se0 = math.sqrt(p0 * (1 - p0) / n)
    z = rng.choice([-2.5, -2, -1.5, 1, 1.5, 2, 2.5])
    ph = p0 + z * se0
    claim = rng.choice(["more", "fewer", "other"])
    pc = f"{dec(p0 * 100, 0)}%"
    alt = {"more": f"p > {p0}", "fewer": f"p < {p0}", "other": f"p ≠ {p0}"}[claim]
    if d == "easy":
        who, do = rng.choice([("its customers", "are satisfied"), ("its parcels", "arrive the next day"), ("its bulbs", "last more than a year")])
        doubt = {"more": f"more than {pc} do", "fewer": f"fewer than {pc} do", "other": f"the true percent is not {pc}"}[claim]
        if do.startswith("are"):
            doubt = doubt.replace(" do", " are")
        return text(rng, f"A company claims that {pc} of {who} {do}. A researcher suspects that {doubt}. "
                         f"Which hypotheses should be tested?", f"H₀: p = {p0}; Hₐ: {alt}",
                    [(f"H₀: {alt}; Hₐ: p = {p0}", "The null hypothesis states equality."),
                     (f"H₀: p̂ = {p0}; Hₐ: p̂ {alt[2]} {p0}", "Hypotheses are about the population parameter p, not the sample statistic."),
                     (f"H₀: p = {p0}; Hₐ: {'p < ' + str(p0) if claim == 'more' else 'p > ' + str(p0)}", "Match the alternative to the researcher's suspicion.")],
                    sub="significance_tests", tags=T + ["hypotheses"], why="The null states the claimed value; the alternative states what the researcher suspects.")
    if d == "medium":
        return nq(rng, f"To test H₀: p = {p0}, a random sample of {n} gives p̂ = {dec(ph, 4)}. What is the z test statistic?", z,
                  [(-z, "Subtract the hypothesized value from the sample proportion, not the reverse."), ((ph - p0) / math.sqrt(ph * (1 - ph) / n), "Use p₀ in the standard error for a test."),
                   (ph - p0, "Divide by the standard error.")],
                  sub="significance_tests", tags=["test_statistic"],
                  why=f"z = (p̂ − p₀)/√(p₀(1 − p₀)/n) = ({dec(ph, 4)} − {p0})/{dec(se0, 4)} = {dec(z)}.")
    return nq(rng, f"To test H₀: p = {p0}, a random sample of {n} is taken. What is the standard deviation of p̂ used in the test "
                   f"statistic?", se0, [(p0 * (1 - p0) / n, "Take the square root."), (math.sqrt(p0 / n), "Include the factor 1 − p₀."),
                                        (math.sqrt(n * p0 * (1 - p0)), "That is the standard deviation of the count, not of the proportion."), (math.sqrt(p0 * (1 - p0)) / n, "Divide by √n, not by n.")],
              places=4, sub="significance_tests", tags=["test_statistic"], why=f"√(p₀(1 − p₀)/n) = √(({p0})({dec(1 - p0)})/{n}) = {dec(se0, 4)}.")


def tp_conclude(rng, d):
    """P-values and conclusions."""
    alpha = rng.choice([0.01, 0.05, 0.10])
    pval = rng.choice([0.003, 0.021, 0.034, 0.048, 0.062, 0.089, 0.15, 0.27, 0.008])
    reject = pval < alpha
    claim = rng.choice(["the proportion of defective parts is greater than 0.02", "fewer than half of residents support the plan",
                        "the mean wait is longer than 10 minutes", "the new drug raises the recovery rate"])
    if d == "easy":
        return text(rng, f"A test gives a P-value of {pval}. At the α = {alpha} significance level, what is the decision?",
                    "Reject H₀" if reject else "Fail to reject H₀",
                    [("Fail to reject H₀" if reject else "Reject H₀", "Compare the P-value with α."), ("Accept H₀ as true", "A test never proves the null hypothesis."),
                     ("Reject Hₐ", "Decisions are stated about H₀.")],
                    sub="significance_tests", tags=T + ["p_value"], why=f"{pval} is {'less' if reject else 'not less'} than {alpha}.")
    if d == "medium":
        return text(rng, f"The alternative hypothesis is that {claim}. The P-value is {pval} and α = {alpha}. Which conclusion is correct?",
                    (f"There is convincing evidence that {claim}" if reject else f"There is not convincing evidence that {claim}"),
                    [((f"There is not convincing evidence that {claim}" if reject else f"There is convincing evidence that {claim}"), "Compare the P-value with α."),
                     (f"It has been proved that {claim}" if reject else "The null hypothesis has been proved true", "A test gives evidence, not proof."),
                     (f"The probability that the null hypothesis is true is {pval}", "A P-value is computed assuming the null hypothesis is true.")],
                    sub="significance_tests", tags=T + ["conclusion"],
                    why=f"P = {pval} is {'below' if reject else 'not below'} α = {alpha}, so we {'reject' if reject else 'fail to reject'} H₀.")
    return text(rng, f"A significance test gives a P-value of {pval}. Which is a correct interpretation?",
                f"If the null hypothesis were true, results at least as extreme as those observed would occur with probability {pval}",
                [(f"The probability that the null hypothesis is true is {pval}", "The P-value assumes the null hypothesis; it is not its probability."),
                 (f"The probability that the alternative hypothesis is true is {dec(1 - pval, 3)}", "A P-value is not the probability of a hypothesis."),
                 (f"The observed result, or one more extreme, would occur in {dec(pval * 100, 1)}% of all samples, whether the null hypothesis is true or false", "It is computed assuming that H₀ is true.")],
                sub="significance_tests", tags=T + ["p_value", "interpretation"],
                why="A P-value is the probability, computed assuming H₀ is true, of a result at least as extreme as the one observed.")


ERRORS = [
    ("A court convicts a defendant who is in fact innocent (H₀: the defendant is innocent)", "A Type I error", "H₀ was true and was rejected."),
    ("A test concludes a safe bridge is unsafe (H₀: the bridge is safe)", "A Type I error", "A true null hypothesis was rejected."),
    ("A screening test fails to detect a disease that is present (H₀: the patient is healthy)", "A Type II error", "H₀ was false and was not rejected."),
    ("A quality check passes a shipment whose defect rate really is too high (H₀: the defect rate is acceptable)", "A Type II error",
     "A false null hypothesis was not rejected."),
    ("A study concludes a new fertilizer raises yields when it has no effect (H₀: no effect)", "A Type I error", "The null was true but was rejected."),
    ("A study finds no convincing evidence that a tutoring program works, though it does (H₀: no effect)", "A Type II error", "The effect was real but was missed."),
    ("A test rejects H₀ when H₀ is false", "A correct decision", "Rejecting a false null is what a test is for."),
    ("A test fails to reject H₀ when H₀ is true", "A correct decision", "No error is made."),
    ("A smoke alarm sounds when there is no fire (H₀: no fire)", "A Type I error", "A false alarm rejects a true null."),
    ("A smoke alarm stays silent during a fire (H₀: no fire)", "A Type II error", "The alarm failed to reject a false null."),
]


_ERROR_IDEAS = [
    ("Before any data are collected, what is the probability that a test makes a Type I error if H₀ is true?", "The significance level, α", "α is the chance of rejecting a null hypothesis that is true.",
     [("The P-value of the test", "The P-value is known only after the data are in. It is compared with α."), ("The power of the test", "Power is about rejecting H₀ when it is false."),
      ("1 − α, one minus the significance level", "That is the probability of not rejecting H₀ when it is true.")]),
    ("What is the power of a test?", "The probability of rejecting H₀ when a certain alternative is true", "Power = 1 − P(Type II error).",
     [("The probability of rejecting H₀ when H₀ is true", "That is α, the probability of a Type I error."), ("The probability that H₀ is false, given the data", "No test gives the probability of a hypothesis."),
      ("The probability of not rejecting H₀ when it is false", "That is the probability of a Type II error. Power is 1 minus it.")]),
    ("A test has a power of 0.85 against a certain alternative. If that alternative is true, what is the probability of a Type II error?", "0.15, because it is 1 minus the power", "Power is the probability of rejecting a false H₀, and a Type II error is not rejecting it.",
     [("0.85, because it is the same as the power", "Power is the probability of the right decision, not of the error."), ("0.05, because it is the significance level", "The significance level is the probability of a Type I error."),
      ("It cannot be found without the P-value", "It follows from the power alone.")]),
    ("If the significance level is lowered from 0.05 to 0.01 before the data are collected, how do the probabilities of the two errors change?", "A Type I error becomes less likely and a Type II error more likely",
     "Demanding stronger evidence protects against false alarms at the cost of missing real effects.",
     [("Both kinds of error become less likely", "Only a larger sample can lower one without raising the other."), ("A Type I error becomes more likely and a Type II error less likely", "It is the other way around: α is the probability of a Type I error."),
      ("Neither probability changes, because the sample is the same", "α is the probability of a Type I error, and it was lowered.")]),
    ("A drug with serious side effects will be approved if a test finds convincing evidence that it works (H₀: it does not work). Why might regulators choose α = 0.01 and not α = 0.10?", "To make it less likely that a drug that does not work is approved",
     "Approving a useless drug is a Type I error, and α is its probability.",
     [("To make it less likely that a drug that works is turned down", "That is a Type II error. A smaller α makes it more likely."), ("To make the test more likely to detect a drug that works", "A smaller α lowers the power."),
      ("To make the P-value of the test smaller", "The P-value comes from the data and does not depend on α.")]),
    ("A test looks for a rare but dangerous fault in elevators (H₀: there is no fault). A missed fault would be far worse than an extra inspection. Which choice fits that concern?", "A larger significance level, such as 0.10",
     "Missing a fault is a Type II error. A larger α makes it less likely, at the cost of more false alarms.",
     [("A smaller significance level, such as 0.01", "That makes false alarms rarer and missed faults more likely."), ("A smaller sample, tested at the same level", "A smaller sample raises the probability of a Type II error."),
      ("A significance level equal to the P-value", "α is chosen before the data are collected.")]),
]


def tp_errors(rng, d):
    """Type I and Type II errors, significance level and power."""
    if d != "hard":
        items = ERRORS if d == "medium" else [e for e in ERRORS if "correct" not in e[1]]
        return pick(rng, items, "{x}. What has occurred?", sub="significance_tests", tags=["errors"],
                    note="Type I: rejecting a true H₀. Type II: failing to reject a false H₀.",
                    labels=["A Type I error", "A Type II error", "A correct decision", "A sampling bias"])
    q, a, why, wrong = rng.choice(_ERROR_IDEAS)
    return text(rng, q, a, wrong, sub="significance_tests", tags=T + ["errors", "power"], why=why)


def p2_interval(rng, d):
    """Two-proportion estimates."""
    n1, n2, p1, p2 = rng.choice([(a, b, p, q) for a, b in ((100, 100), (200, 200), (400, 400), (150, 250), (500, 500)) for p, q in ((0.6, 0.5), (0.4, 0.3), (0.5, 0.4), (0.3, 0.2), (0.7, 0.5), (0.45, 0.4))
                                 if abs(a * p - round(a * p)) < 1e-9 and abs(b * q - round(b * q)) < 1e-9])          # whole numbers of people
    se = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    base = (f"In random samples, {dec(p1 * n1, 0)} of {n1} urban residents and {dec(p2 * n2, 0)} of {n2} rural residents "
            f"favor a policy. ")
    if d == "easy":
        return nq(rng, base + "What is the difference in sample proportions, urban minus rural?", p1 - p2,
                  [(p2 - p1, "Subtract in the stated order."), ((p1 * n1 - p2 * n2) / (n1 + n2), "Compute each proportion first."), (p1, "Subtract the rural proportion.")],
                  places=3, sub="two_proportions", tags=["difference"], why=f"{dec(p1)} − {dec(p2)} = {dec(p1 - p2, 3)}.")
    if d == "medium":
        return nq(rng, base + "What is the standard error of the difference in sample proportions?", se,
                  [(math.sqrt(p1 * (1 - p1) / n1) + math.sqrt(p2 * (1 - p2) / n2), "Add the variances, then take one square root."),
                   (math.sqrt(p1 * (1 - p1) / n1), "Include both samples."), (se * se, "Take the square root.")],
                  places=4, sub="two_proportions", tags=["standard_error"],
                  why=f"√(({dec(p1)})({dec(1 - p1)})/{n1} + ({dec(p2)})({dec(1 - p2)})/{n2}) = {dec(se, 4)}.")
    me = 1.96 * se
    lo, hi = p1 - p2 - me, p1 - p2 + me
    covers = lo < 0 < hi
    if round(lo, 3) == 0 or round(hi, 3) == 0:
        # An end that prints as 0 cannot be called above or below zero: draw again.
        return p2_interval(rng, d)
    return text(rng, base + f"The 95% confidence interval for the difference in population proportions (urban − rural) is "
                            f"{dec(lo, 3)} to {dec(hi, 3)}. What does it suggest?",
                ("Zero is in the interval, so a difference between the groups is not clearly shown" if covers else
                 "The interval is entirely above zero, so there is convincing evidence that the urban proportion is higher"),
                [(("The interval is entirely above zero, so there is convincing evidence that the urban proportion is higher" if covers else
                   "Zero is in the interval, so a difference between the groups is not clearly shown"), "Check whether 0 lies between the limits."),
                 ("The two population proportions are equal, because two samples always differ a little by chance", "An interval cannot prove equality."),
                 ("95% of urban residents favor the policy more than rural residents do", "The interval is about the difference in proportions.")],
                sub="two_proportions", tags=T + ["interval", "interpretation"],
                why=f"The interval {'contains' if covers else 'does not contain'} 0, the value that would mean no difference.")


# --------------------------------------------------------------------------- #
# chi-square tests for two-way tables (Topics 3.14 and 3.15 of the revised course)
# --------------------------------------------------------------------------- #
# (row heading, two row names, three column names, units, first variable, second variable, the two groups)
_CS = [
    ("Grade", ("Grade 9", "Grade 12"), ("Pizza", "Salad", "Wrap"), "students", "grade", "lunch choice",
     "ninth graders and of twelfth graders"),
    ("Region", ("Coast", "Inland"), ("Car", "Bus", "Bike"), "workers", "region", "way of getting to work",
     "workers on the coast and of workers inland"),
    ("Plan", ("Monthly", "Yearly"), ("Poor", "Fair", "Good"), "subscribers", "type of plan", "rating of the service",
     "monthly subscribers and of yearly subscribers"),
    ("Bed", ("Raised", "Ground"), ("Healthy", "Damaged", "Dead"), "seedlings", "type of bed", "condition after a frost",
     "seedlings in raised beds and of seedlings in ground beds"),
    ("Shift", ("Day", "Night"), ("15 min", "30 min", "45 min"), "employees", "shift", "preferred length of break",
     "day-shift employees and of night-shift employees"),
]
# Row and column totals of a table of 200 whose expected counts are whole numbers.
_CS_MARGINS = [((80, 120), (50, 60, 90)), ((100, 100), (40, 60, 100)), ((60, 140), (50, 70, 80)),
               ((120, 80), (60, 60, 80)), ((100, 100), (50, 70, 80)), ((80, 120), (40, 70, 90))]
# Tables of 60: (row totals, column totals, observed counts). The first three have an
# expected count below 5 although every observed count is 5 or more; the last three have
# every expected count above 5 although one observed count is 4. No expected count is exactly 5: the course description
# says "greater than 5" in 3.14.D.1.iii and "at least 5" in its advice for the exam.
_CS_SMALL = [((20, 40), (10, 20, 30), ((5, 6, 9), (5, 14, 21))), ((15, 45), (12, 18, 30), ((5, 5, 5), (7, 13, 25))),
             ((24, 36), (10, 20, 30), ((5, 8, 11), (5, 12, 19))), ((30, 30), (14, 18, 28), ((10, 8, 12), (4, 10, 16))),
             ((30, 30), (12, 18, 30), ((8, 7, 15), (4, 11, 15))), ((24, 36), (15, 20, 25), ((4, 9, 11), (11, 11, 14)))]
# (chi-square statistic, P-value) with 2 degrees of freedom
_CS_PVALUES = [(1.2, 0.549), (2.9, 0.235), (4.1, 0.129), (5.2, 0.074), (6.4, 0.041), (7.8, 0.020), (9.6, 0.008), (11.3, 0.004)]


def _cs_draw(rng):
    """A context and a two-by-three table of 200 with its expected counts."""
    ctx = rng.choice(_CS)
    rows, cols = rng.choice(_CS_MARGINS)
    n = sum(rows)
    exp = [[r * c // n for c in cols] for r in rows]
    while True:
        d1, d2 = rng.choice([-9, -7, -6, -5, -4, 4, 5, 6, 7, 9]), rng.choice([-8, -6, -5, -3, 3, 5, 6, 8])
        d = (d1, d2, -d1 - d2)
        obs = [[exp[0][j] + d[j] for j in range(3)], [exp[1][j] - d[j] for j in range(3)]]
        if d[2] != 0 and len({abs(x) for x in d}) == 3 and min(min(r) for r in obs) >= 8:
            return ctx, rows, cols, n, exp, obs


def _cs_stim(ctx, rows, cols, cells, caption, totals=True):
    head = [ctx[0]] + list(ctx[2]) + (["Total"] if totals else [])
    body = [[ctx[1][i]] + [str(v) for v in cells[i]] + ([str(rows[i])] if totals else []) for i in range(2)]
    if totals:
        body.append(["Total"] + [str(c) for c in cols] + [str(sum(rows))])
    return table(caption, head, body)


def cs_counts(rng, d):
    """Expected counts, a cell's contribution, and the large-counts condition."""
    if d == "hard":
        ctx = rng.choice(_CS)
        rows, cols, obs = rng.choice(_CS_SMALL)
        n, units = sum(rows), ctx[3]
        exp = {(i, j): rows[i] * cols[j] / n for i in range(2) for j in range(3)}
        (i, j), low = min(exp.items(), key=lambda kv: kv[1])
        cell = f"{ctx[1][i]}, {ctx[2][j]}"
        stim = _cs_stim(ctx, rows, cols, obs, f"{n} {units} by {ctx[4]} and {ctx[5]}")
        ask = (f"A chi-square test is planned for these {n} {units}, a random sample. Is the condition about the "
               f"size of the counts met?")
        if low < 5:
            return text(rng, ask, f"No: the expected count for {cell} is {dec(low, 1)}, which is below 5",
                        [("Yes: every observed count in the table is at least 5, as the condition requires", "The condition is about expected counts, not observed counts."),
                         (f"Yes: the table holds more than 30 {units}, which is enough for a chi-square test", "The condition is about each expected count, not the total."),
                         ("No: the two row totals are not equal, as a chi-square test requires them to be", "Row totals may differ; the expected counts are what matter."),
                         ("Yes: all six expected counts work out to 5 or more", "Work out the smallest: smallest row total × smallest column total ÷ the table total.")],
                        sub="conditions", tags=["chi_square", "conditions"], stim=stim,
                        why=f"The smallest expected count is {rows[i]} × {cols[j]} ÷ {n} = {dec(low, 1)}, below 5, so the "
                            f"condition is not met, although every observed count is at least 5.")
        a, b = next((r, c) for r in range(2) for c in range(3) if obs[r][c] < 5)
        return text(rng, ask, f"Yes: the smallest expected count, for {cell}, is {dec(low, 1)}, which is at least 5",
                    [(f"No: the observed count for {ctx[1][a]}, {ctx[2][b]} is {obs[a][b]}, which is below 5",
                      "The condition is about expected counts, not observed counts."),
                     (f"No: the table holds fewer than 100 {units}, too few for a chi-square test", "No total is required; each expected count must be at least 5."),
                     ("No: the three column totals are not equal, as a chi-square test requires them to be", "Column totals may differ; the expected counts are what matter."),
                     ("No: an expected count may not be larger than the observed count in its cell", "Expected counts may be larger or smaller than observed counts.")],
                    sub="conditions", tags=["chi_square", "conditions"], stim=stim,
                    why=f"The smallest expected count is {rows[i]} × {cols[j]} ÷ {n} = {dec(low, 1)}. All six are at least 5, "
                        f"so the condition is met, although one observed count is {obs[a][b]}.")
    ctx, rows, cols, n, exp, obs = _cs_draw(rng)
    i, j = rng.choice([(i, j) for i in range(2) for j in range(3) if (obs[i][j] - exp[i][j]) ** 2 / exp[i][j] >= 0.1])      # not so small that rounding decides
    cell, e, o = f"{ctx[1][i]}, {ctx[2][j]}", exp[i][j], obs[i][j]
    stim = _cs_stim(ctx, rows, cols, obs, f"{n} {ctx[3]} by {ctx[4]} and {ctx[5]}")
    if d == "easy":
        return nq(rng, f"If {ctx[4]} and {ctx[5]} are not associated, what is the expected count for {cell}?", e,
                  [(o, "That is the observed count."), (n / 6, "The hypothesis does not say that the six cells are equal."),
                   (cols[j] / 2, "The rows are not the same size: use row total × column total ÷ table total."),
                   (rows[i] / 3, "The columns are not the same size: use row total × column total ÷ table total.")],
                  places=1, sub="expected_counts", tags=["chi_square", "expected"], stim=stim,
                  why=f"Expected count = row total × column total ÷ table total = {rows[i]} × {cols[j]} ÷ {n} = {e}.")
    part = (o - e) ** 2 / e
    return nq(rng, f"A chi-square test asks whether {ctx[4]} and {ctx[5]} are associated. What does the cell {cell} "
                   f"contribute to the chi-square statistic?", part,
              [((o - e) ** 2, "Divide the squared difference by the expected count."),
               ((o - e) ** 2 / o, "Divide by the expected count, not the observed count."),
               (abs(o - e) / e, "Square the difference before dividing."), (abs(o - e), "That is the difference; square it and divide by the expected count.")],
              places=2, sub="expected_counts", tags=["chi_square", "statistic"], stim=stim,
              why=f"Expected = {rows[i]} × {cols[j]} ÷ {n} = {e}. Contribution = ({o} − {e})² ÷ {e} = {dec(part)}.")


def cs_setup(rng, d):
    """Degrees of freedom, which chi-square test, and its null hypothesis."""
    ctx = rng.choice(_CS)
    units, a, b, groups = ctx[3], ctx[4], ctx[5], ctx[6]
    if d == "easy":
        r, c = rng.choice([(2, 3), (2, 4), (3, 3), (3, 4), (2, 5), (4, 4), (3, 5)])
        return nq(rng, f"A two-way table classifies a random sample of {units} by {a} ({r} categories) and {b} "
                       f"({c} categories). How many degrees of freedom does the chi-square test have?", (r - 1) * (c - 1),
                  [(r * c - 1, "Use (rows − 1) × (columns − 1)."), (r * c, "That is the number of cells."),
                   (r + c - 2, "Multiply (rows − 1) by (columns − 1); do not add them."), ((r - 1) * c, "Subtract 1 from the columns as well.")],
                  places=0, sub="choosing_a_test", tags=["chi_square", "df"],
                  why=f"df = (rows − 1)(columns − 1) = ({r} − 1)({c} − 1) = {(r - 1) * (c - 1)}.")
    one = rng.random() < 0.5
    design = (f"One random sample of 200 {units} is taken, and each is classified by {a} and by {b} (three categories)."
              if one else
              f"Separate random samples of {groups} are taken, and each of the {units} is classified by {b} (three categories).")
    if d == "medium":
        right = "A chi-square test for independence" if one else "A chi-square test for homogeneity"
        other = "A chi-square test for homogeneity" if one else "A chi-square test for independence"
        note = ("One sample classified on two variables calls for a test of independence." if one else
                "Separate samples from each group call for a test of homogeneity.")
        return text(rng, design + " Which test fits this design?", right,
                    [(other, note), ("A two-sample t test for a difference in means", "The data are counts in categories, not measurements."),
                     ("A one-sample z test for a proportion", "There are three categories and two groups, not one proportion."),
                     ("A matched-pairs t test", "Nothing is paired, and the data are categories.")],
                    sub="choosing_a_test", tags=["chi_square", "design"], why=note)
    right = (f"In the population, {a} and {b} are independent" if one else
             f"The distribution of {b} is the same in the two populations")
    wrong = [(f"In the population, {a} and {b} are associated", "That is the alternative; the null hypothesis says there is no association."),
             (f"The mean {b} is the same for every {a}", "The variables are categorical, so there are no means."),
             ("In the population, the six cells of the table would all have equal expected counts", "Expected counts follow the row and column totals; they need not be equal."),
             (f"In the sample, the distribution of {b} is the same in each row", "Hypotheses are about populations, not the sample.")]
    return text(rng, design + " Which is the null hypothesis of the chi-square test?", right, wrong,
                sub="choosing_a_test", tags=["chi_square", "hypotheses"],
                why=("A test of independence starts from no association between the two variables in the population." if one else
                     "A test of homogeneity starts from the same distribution of the response in each population."))


def cs_conclude(rng, d):
    """Conclusions, the meaning of the P-value, and the cell that matters most."""
    if d == "hard":
        ctx, rows, cols, n, exp, obs = _cs_draw(rng)
        part = {(i, j): (obs[i][j] - exp[i][j]) ** 2 / exp[i][j] for i in range(2) for j in range(3)}
        order = sorted(part, key=part.get, reverse=True)
        if part[order[0]] - part[order[1]] < 0.15:
            return cs_conclude(rng, d)
        name = lambda ij: f"{ctx[1][ij[0]]}, {ctx[2][ij[1]]}"
        top = order[0]
        partner = (1 - top[0], top[1])                                    # same difference, larger expected count
        biggest = max(part, key=lambda ij: obs[ij[0]][ij[1]])            # the largest observed count
        wrong, seen = [], {top}
        for ij, note in [(partner, "The difference is the same size there, but it is divided by a larger expected count."),
                         (biggest, "A large count is not a large departure from what was expected.")] + \
                        [(ij, "Compare (observed − expected)² ÷ expected for each cell.") for ij in order[1:]]:
            if ij not in seen:
                seen.add(ij)
                wrong.append((name(ij), note))
        cells = [[f"{obs[i][j]} ({exp[i][j]})" for j in range(3)] for i in range(2)]
        stim = _cs_stim(ctx, rows, cols, cells, "Observed counts, with expected counts in parentheses", totals=False)
        return text(rng, f"A chi-square test of {ctx[4]} and {ctx[5]} gives a small P-value. Which cell contributes the "
                         f"most to the chi-square statistic?", name(top), wrong[:4],
                    sub="conclusions", tags=["chi_square", "follow_up"], stim=stim,
                    why=f"For {name(top)}, ({obs[top[0]][top[1]]} − {exp[top[0]][top[1]]})² ÷ {exp[top[0]][top[1]]} = "
                        f"{dec(part[top])}, the largest of the six contributions.")
    ctx = rng.choice(_CS)
    a, b = ctx[4], ctx[5]
    stat, p = rng.choice(_CS_PVALUES)
    lead = (f"A chi-square test for independence of {a} and {b}, from a random sample of {ctx[3]}, gives "
            f"χ² = {dec(stat, 1)} with 2 degrees of freedom and a P-value of {dec(p, 3)}. ")
    if d == "easy":
        reject = p < 0.05
        yes = f"Reject the null hypothesis: there is convincing evidence that {a} and {b} are associated"
        no = f"Do not reject the null hypothesis: there is not convincing evidence that {a} and {b} are associated"
        return text(rng, lead + "At the 0.05 level, what should be concluded?", yes if reject else no,
                    [(no if reject else yes, "Compare the P-value with 0.05."),
                     (f"Accept the null hypothesis: there is convincing evidence that {a} and {b} are independent", "A test cannot prove the null hypothesis."),
                     (f"Reject the null hypothesis: there is convincing evidence that {a} causes differences in {b}", "An association in a sample survey does not show cause."),
                     (f"Reject the null hypothesis: there is convincing evidence that {a} and {b} are independent", "Rejecting the null hypothesis is evidence against independence.")],
                    sub="conclusions", tags=["chi_square", "conclusion"],
                    why=f"The P-value {dec(p, 3)} is {'less' if reject else 'greater'} than 0.05, so the null hypothesis of no "
                        f"association is {'rejected' if reject else 'not rejected'}.")
    return text(rng, lead + "Which is a correct interpretation of the P-value?",
                f"If {a} and {b} were independent, a statistic of {dec(stat, 1)} or more would occur with probability {dec(p, 3)}",
                [(f"Given these data, the probability that {a} and {b} are independent is {dec(p, 3)}, and the probability that they are associated is {dec(1 - p, 3)}", "A P-value is computed assuming the null hypothesis; it is not the chance that it is true."),
                 (f"Given these data, the probability that {a} and {b} are associated in the population is {dec(1 - p, 3)}", "A P-value is not the probability of either hypothesis."),
                 (f"A proportion {dec(p, 3)} of the {ctx[3]} in the sample do not fit the pattern of an association", "The P-value describes the statistic, not individuals."),
                 (f"If {a} and {b} were associated, a statistic of {dec(stat, 1)} or less would occur with probability {dec(p, 3)}", "The P-value assumes independence and counts statistics this large or larger.")],
                sub="conclusions", tags=["chi_square", "p_value"],
                why="A P-value is the probability, computed assuming the null hypothesis, of a statistic at least as extreme as the one observed.")


def p2_test(rng, d):
    """Pooled two-proportion z test."""
    n = rng.choice([100, 200, 400])
    x1, x2 = rng.choice([(60, 40), (55, 45), (30, 20), (48, 32), (70, 50)])
    x1, x2 = x1 * n // 100, x2 * n // 100
    pc = (x1 + x2) / (2 * n)
    se = math.sqrt(pc * (1 - pc) * 2 / n)
    z = (x1 - x2) / n / se
    base = f"In an experiment, {x1} of {n} subjects given a new treatment improve, and {x2} of {n} given a placebo improve. "
    if d == "easy":
        first = rng.random() < 0.5                      # which group is number 1: the direction has to be read, not assumed
        up, down = ("H₀: p₁ = p₂; Hₐ: p₁ > p₂", "H₀: p₁ = p₂; Hₐ: p₁ < p₂")
        right, other = (up, down) if first else (down, up)
        names = ("the treatment", "the placebo") if first else ("the placebo", "the treatment")
        sign = right[-4]
        return text(rng, base + f"Let p₁ be the proportion of all such subjects who would improve with {names[0]}, and p₂ the proportion with {names[1]}. "
                                f"Which hypotheses test whether the treatment works better than the placebo?", right,
                    [(f"H₀: p₁ {sign} p₂; Hₐ: p₁ = p₂", "The null hypothesis is the statement of no difference."),
                     (f"H₀: p̂₁ = p̂₂; Hₐ: p̂₁ {sign} p̂₂", "Hypotheses are about the population proportions, not the sample proportions."),
                     (other, f"p₁ belongs to {names[0]}. Check which proportion would be greater if the treatment works.")],
                    sub="two_proportions", tags=T + ["hypotheses"], why=f"No difference is the null hypothesis. If the treatment works better, the proportion for the treatment, {'p₁' if first else 'p₂'}, is the greater one.")
    if d == "medium":
        return nq(rng, base + "What is the pooled (combined) sample proportion used in the test?", pc,
                  [(x1 / n, "That is the proportion for the treatment alone. Combine both groups."), ((x1 - x2) / n, "That is the difference between the two proportions."),
                   (x2 / n, "That is the proportion for the placebo alone. Combine both groups."), ((x1 + x2) / n, f"Divide by all {2 * n} subjects.")],
                  places=3, prob=True, sub="two_proportions", tags=["pooled"], why=f"({x1} + {x2})/({n} + {n}) = {dec(pc, 3)}.")
    return nq(rng, base + f"Using the pooled proportion {dec(pc, 3)}, what is the z test statistic?", z,
              [((x1 - x2) / n, "Divide the difference by its standard error."), (z / math.sqrt(2), "Both samples contribute to the standard error."),
               (z * 2, "Recheck the standard error.")],
              sub="two_proportions", tags=["test_statistic"],
              why=f"SE = √({dec(pc, 3)}·{dec(1 - pc, 3)}·(1/{n} + 1/{n})) = {dec(se, 5)}; z = {dec((x1 - x2) / n, 3)}/{dec(se, 5)} = {dec(z)}.")


DESIGNS2 = [
    ("Two brands of battery are compared by testing a random sample of each brand", "Two independent samples", "The two samples are selected separately."),
    ("Each of 30 patients has blood pressure measured before and after a treatment", "Paired data", "Each subject gives two related measurements."),
    ("Volunteers are randomly split into two groups; one group gets a drug and the other a placebo", "Two independent samples",
     "Random assignment creates two separate groups."),
    ("Twenty pairs of twins: one twin in each pair is randomly assigned a new diet", "Paired data", "The observations come in matched pairs."),
    ("Each driver is timed on the same course with tire A and then with tire B, in random order", "Paired data", "The same driver is measured twice."),
    ("A sample of men and a separate sample of women are asked how long they sleep", "Two independent samples", "The groups are sampled independently."),
    ("The proportion of all customers who return an item is estimated from one random sample", "One sample", "There is a single sample and a single parameter."),
    ("Each of 15 students takes a test in the morning and a parallel test in the afternoon", "Paired data", "Each student provides two scores."),
]


def p2_design(rng, d):
    """Which procedure fits the data."""
    labels = ["Two independent samples", "Paired data", "One sample", "A census"]
    if d != "hard":
        return pick(rng, DESIGNS2 if d == "medium" else [x for x in DESIGNS2 if x[1] != "One sample"],
                    "{x}. How are these data structured?", sub="choosing_procedures", tags=["design"],
                    note="Ask whether each observation in one group is linked to one in the other.", labels=labels)
    setting, proc, why = rng.choice([
        ("compare the proportions of smokers in two cities, from separate random samples", "A two-sample z procedure for a difference in proportions", "Two independent samples and a categorical variable."),
        ("compare the mean reaction times before and after caffeine, measured on the same people", "A paired t procedure for a mean difference", "Paired quantitative data."),
        ("compare the mean salaries of graduates of two colleges, from separate random samples", "A two-sample t procedure for a difference in means", "Two independent samples and a quantitative variable."),
        ("estimate the proportion of voters who favor a candidate, from one random sample", "A one-sample z procedure for a proportion", "One sample and a categorical variable."),
        ("estimate the mean weight of apples from one orchard, from one random sample", "A one-sample t procedure for a mean", "One sample and a quantitative variable.")])
    opts = ["A two-sample z procedure for a difference in proportions", "A paired t procedure for a mean difference",
            "A two-sample t procedure for a difference in means", "A one-sample z procedure for a proportion", "A one-sample t procedure for a mean"]
    needs = dict(zip(opts, ("That compares proportions: a yes-or-no variable in two independent groups.", "That needs two measurements on each unit, or matched pairs.",
                            "That compares means: a measured variable in two independent groups.", "That is for one group and a yes-or-no variable.", "That is for one group and a measured variable.")))
    wrong = [o for o in opts if o != proc and not (proc == opts[1] and o == opts[4])]          # a paired t is a one-sample t, of the differences
    rng.shuffle(wrong)
    return text(rng, f"A researcher wants to {setting}. Which inference procedure is appropriate?", proc,
                [(w, needs[w]) for w in wrong[:3]],
                sub="choosing_procedures", tags=T + ["procedure"], why=why)


# --------------------------------------------------------------------------- Unit 4: means

TSTAR = {8: 2.306, 15: 2.131, 24: 2.064, 35: 2.030, 48: 2.011, 63: 1.998, 99: 1.984}


# (what is measured, "in minutes", means, standard deviations)
_MEASURED = [("the waiting times of {n} randomly chosen patients", "minutes", (18, 24.5, 31), (6, 8, 9)), ("the weights of {n} apples chosen at random from an orchard", "grams", (152, 168, 175.5), (12, 18, 20)),
             ("the commute times of {n} randomly chosen workers", "minutes", (22.4, 28, 35), (6, 9, 10)), ("the lengths of {n} songs chosen at random from a large library", "seconds", (198, 215, 232), (24, 30, 36)),
             ("the lifetimes of {n} randomly chosen batteries", "hours", (38.5, 42, 55), (3, 4.5, 6)), ("the heights of {n} randomly chosen seedlings", "centimeters", (12.6, 15.5, 18), (2.4, 3, 3.6))]


def _mean(rng):
    """(n, sample mean, sample standard deviation, a sentence that states them)."""
    n = rng.choice([9, 16, 25, 36, 49, 64, 100])
    what, unit, means, sds = rng.choice(_MEASURED)
    xbar, s = rng.choice(means), rng.choice(sds)
    return n, xbar, s, f"{cap_first(what.format(n=n))} have a mean of {xbar} {unit} and a standard deviation of {s} {unit}. "


def tm_interval(rng, d):
    """One-sample t interval for a mean."""
    n, xbar, s, base = _mean(rng)
    se, t = s / math.sqrt(n), TSTAR[n - 1]
    if d == "easy":
        return nq(rng, base + "What is the standard error of the sample mean?", se,
                  [(s, "Divide by the square root of the sample size."), (s / n, "Divide by √n, not by n."), (s / math.sqrt(n - 1), f"The n − 1 is used in finding s and the degrees of freedom. Here divide by √{n}.")],
                  places=3, sub="t_intervals", tags=["standard_error"], why=f"s/√n = {s}/√{n} = {dec(se, 3)}.")
    if d == "medium":
        return nq(rng, base + f"What is the margin of error of a 95% confidence interval for the population mean? (t* = {t} for {n - 1} degrees of freedom)",
                  t * se, [(se, "Multiply by t*."), (t * s, "Use the standard error, s/√n."), (1.96 * se, "Use the t critical value given.")],
                  places=3, sub="t_intervals", tags=["margin_of_error"], why=f"t*·s/√n = {t} × {s}/√{n} = {dec(t * se, 3)}.")
    me = t * se
    return text(rng, base + f"Which is the 95% confidence interval for the population mean? (t* = {t})", f"{dec(xbar - me, 2)} to {dec(xbar + me, 2)}",
                [(f"{dec(xbar - se, 2)} to {dec(xbar + se, 2)}", "Multiply the standard error by t*."),
                 (f"{dec(xbar - t * s, 2)} to {dec(xbar + t * s, 2)}", "Use the standard error s/√n, not s."),
                 (f"{dec(xbar - 2 * me, 2)} to {dec(xbar + 2 * me, 2)}", "Add and subtract one margin of error.")],
                sub="t_intervals", tags=T + ["interval"],
                why=f"Margin of error: t*·s/√n = {t} × {s}/√{n} = {dec(me, 3)}. The interval is {xbar} ± {dec(me, 2)}.")


_T_IDEAS = [
    ("Why is a t distribution, and not the standard normal distribution, used for inference about a mean when σ is unknown?",
     "Estimating σ with the sample standard deviation adds variability, which the heavier tails of t account for", "Replacing σ with s introduces extra uncertainty; t distributions have heavier tails.",
     [("The sample mean is a biased estimator when σ is unknown, and the t distribution corrects the bias", "The sample mean is unbiased whether σ is known or not."),
      ("Populations with an unknown σ are never normal, and the t distribution allows for any shape", "A population can be normal with an unknown σ, and small samples still need data without strong skewness."),
      ("The t distribution has a smaller spread than the normal, which makes the interval narrower", "It has a larger spread, which makes the interval wider.")]),
    ("How does a t distribution change as its degrees of freedom increase?", "It becomes closer to the standard normal distribution", "With more data, s estimates σ better, so the extra area in the tails shrinks.",
     [("Its tails become heavier than before", "The tails become lighter: with more data, s is a better estimate of σ."), ("Its center moves to the right, away from 0", "Every t distribution is centered at 0."),
      ("It becomes more strongly skewed to the right", "Every t distribution is symmetric. Chi-square distributions are skewed to the right.")]),
    ("For the same confidence level, how does the critical value t* with 9 degrees of freedom compare with z*?", "t* is larger than z*, so the interval is wider", "Heavier tails push the critical value outward, which widens the interval.",
     [("t* is smaller than z*, so the interval is narrower", "The t distribution has heavier tails, so the middle 95% reaches farther out."), ("They are equal, because both distributions are centered at 0", "The centers agree, but the spreads do not."),
      ("t* is larger than z*, so the interval is narrower", "A larger critical value makes the margin of error larger.")]),
    ("A random sample of 12 measurements comes from a population known to be normally distributed, with σ unknown. Which statement is correct?", "A t procedure is appropriate even though the sample is small", "When the population is normal, t procedures are valid for any sample size.",
     [("No procedure is valid with fewer than 30 observations", "A size of 30 matters only when the shape of the population is not known to be normal."), ("A z procedure must be used because the population is normal", "σ is unknown, so s is used, and that calls for t."),
      ("A t procedure is valid only if the central limit theorem applies", "The theorem is needed when the population is not normal.")]),
    ("Which condition most protects an estimate of a population mean from bias?", "The data come from a random sample of the population", "Without random selection, no formula can correct a biased sample.",
     [("The sample has more than 100 observations", "A large sample chosen badly is still biased."), ("The sample standard deviation is small", "That makes the interval narrow, wherever it is centered."), ("The sample is less than 10% of the population", "That keeps the observations close to independent. It does not remove bias.")]),
    ("Two random samples from the same population have sizes 10 and 40, with about the same standard deviation. Which gives the wider 95% t interval, and why?", "The sample of 10, because its standard error and its critical value are both larger", "A smaller n raises s/√n and also raises t*.",
     [("The sample of 40, because it has more data to spread out", "More data make the standard error smaller."), ("Neither, because the confidence level is the same", "The level is the same, but t* and the standard error depend on n."),
      ("The sample of 10, only because its critical value is larger", "t* is larger, but s/√n is larger too, and by more.")]),
    ("A 95% confidence interval for the mean commute time of a city's workers is 26 to 32 minutes. Which value is not a plausible population mean, according to the interval?", "33 minutes, because it is outside the interval", "The interval holds the plausible values of the population mean at this confidence level.",
     [("27 minutes, because it is not the center of the interval", "Every value inside the interval is plausible, not only the center."), ("31 minutes, because it is close to an end of the interval", "31 is inside the interval, so it is plausible."),
      ("None, because any mean is possible for a sample", "The question is about the population mean. Values outside the interval are not plausible at this level.")]),
]


def tm_conditions(rng, d):
    """Degrees of freedom and when t procedures are safe."""
    if d == "easy":
        n = rng.randint(8, 60)
        return nq(rng, f"A one-sample t procedure uses a sample of size {n}. How many degrees of freedom does it have?", n - 1,
                  [(n, "Subtract 1."), (n - 2, "For one sample, df = n − 1."), (n + 1, "Subtract 1.")], places=0, sub="t_procedures", tags=["df"], why=f"df = n − 1 = {n - 1}.")
    if d == "medium":
        n, look, ok, why = rng.choice([
            (12, "a dotplot that is roughly symmetric with no outliers", True, "A small sample is fine when the data show no strong skew or outliers."),
            (10, "a dotplot with one extreme outlier", False, "With a small sample, an outlier makes t procedures unreliable."),
            (15, "a histogram that is strongly skewed right", False, "A small, strongly skewed sample does not support a normal model."),
            (80, "a histogram that is clearly skewed right", True, "With a large sample the central limit theorem makes the sample mean approximately normal."),
            (45, "a boxplot that is moderately skewed", True, "The sample is large enough for the central limit theorem."),
            (8, "a boxplot that is roughly symmetric with no outliers", True, "No strong skew or outliers are visible.")])
        return text(rng, f"A random sample of {n} measurements has {look}. Is it reasonable to use a t procedure for the mean?",
                    ("Yes" if ok else "No") + (", because the sample is large" if ok and n >= 30 else ", because the data show no strong skew or outliers" if ok else
                                               ", because the sample is small and the data are not close to normal"),
                    [(("No, because the sample is small and the data are not close to normal" if ok else "Yes, because the data were collected at random"),
                      "Check the sample size together with the shape of the data."),
                     ("Yes, because t procedures work for any data", "Small samples need data without strong skew or outliers."),
                     ("No, because the population standard deviation is unknown", "That is exactly when t procedures are used.")],
                    sub="t_procedures", tags=T + ["conditions"], why=why)
    q, a, why, wrong = rng.choice(_T_IDEAS)
    return text(rng, q, a, wrong, sub="t_procedures", tags=T + ["t_distribution"], why=why)


def tm_width(rng, d):
    """What makes an interval for a mean wider or narrower."""
    n, xbar, s, _ = _mean(rng)
    if d == "easy":
        lo = rng.choice([41.2, 67.5, 12.4, 103.0])
        w = rng.choice([3.6, 5.0, 8.4])
        return nq(rng, f"A confidence interval for a mean is {lo} to {dec(lo + w, 1)}. What is the sample mean?", lo + w / 2,
                  [(w / 2, "That is the margin of error."), (lo + w, "The mean is at the center."), (w, "That is the width.")],
                  sub="t_intervals", tags=["point_estimate"], why=f"The sample mean is the midpoint: ({lo} + {dec(lo + w, 1)})/2 = {dec(lo + w / 2)}.")
    if d == "medium":
        return nq(rng, f"A sample of {n} gives a standard error of {dec(s / math.sqrt(n), 3)} for the mean. With the same standard "
                       f"deviation, what would the standard error be for a sample of {4 * n}?", s / math.sqrt(4 * n),
                  [(s / math.sqrt(n) / 4, "The standard error depends on √n."), (s / math.sqrt(n) * 2, "A larger sample gives a smaller standard error."),
                   (s / math.sqrt(n), "The sample size changed.")],
                  places=3, sub="t_intervals", tags=["sample_size"], why=f"Four times the sample halves the standard error: {dec(s / math.sqrt(4 * n), 3)}.")
    mu0 = xbar + rng.choice([-1, 1]) * rng.choice([0.5, 1, 2, 4])
    me = TSTAR[n - 1] * s / math.sqrt(n)
    inside = abs(mu0 - xbar) < me
    return text(rng, f"A 95% confidence interval for a mean is {dec(xbar - me, 2)} to {dec(xbar + me, 2)}. What does it imply about a "
                     f"two-sided test of H₀: μ = {dec(mu0)} at α = 0.05?",
                (f"H₀ would not be rejected, because {dec(mu0)} is in the interval" if inside else f"H₀ would be rejected, because {dec(mu0)} is not in the interval"),
                [((f"H₀ would be rejected, because {dec(mu0)} is not in the interval" if inside else f"H₀ would not be rejected, because {dec(mu0)} is in the interval"),
                  "Check whether the hypothesized value lies between the limits."),
                 ("Nothing, because intervals and tests are unrelated", "A 95% interval contains exactly the values a two-sided 5% test would not reject."),
                 ("H₀ would be rejected, because the interval does not contain 0", "The hypothesized value is not 0.")],
                sub="t_intervals", tags=T + ["interval_test_link"], why="Values inside a 95% interval are those not rejected by a two-sided test at α = 0.05.")


def tt_stat(rng, d):
    """One-sample and paired t statistics."""
    n = rng.choice([9, 16, 25, 36, 49, 64, 100])
    mu0 = rng.choice([50, 100, 12, 30])
    s = rng.choice([1.2, 2.4, 3] if mu0 == 12 else [3, 6, 9] if mu0 == 30 else [6, 9, 12])
    t = rng.choice([-2.5, -2, -1.5, 1.5, 2, 2.5, 3])
    xbar = mu0 + t * s / math.sqrt(n)
    if d == "easy":
        return text(rng, f"A label says that bags of a snack contain {mu0} grams on average. An inspector suspects that the true mean is less. Which hypotheses should be tested?",
                    f"H₀: μ = {mu0}; Hₐ: μ < {mu0}",
                    [(f"H₀: μ < {mu0}; Hₐ: μ = {mu0}", "The null hypothesis states equality."), (f"H₀: x̄ = {mu0}; Hₐ: x̄ < {mu0}", "Hypotheses concern the population mean μ."),
                     (f"H₀: μ = {mu0}; Hₐ: μ > {mu0}", "Match the alternative to the suspicion.")],
                    sub="t_tests", tags=T + ["hypotheses"], why="The null is the claimed mean; the alternative is the inspector's suspicion.")
    if d == "medium":
        return nq(rng, f"To test H₀: μ = {mu0}, a random sample of {n} has mean {dec(xbar, 3)} and standard deviation {s}. What is the t statistic?",
                  t, [(-t, "Subtract the hypothesized mean from the sample mean."), ((xbar - mu0) / s, "Divide by the standard error, s/√n."), (xbar - mu0, "Divide by the standard error.")],
                  sub="t_tests", tags=["test_statistic"], why=f"t = ({dec(xbar, 3)} − {mu0})/({s}/√{n}) = {dec(t)}.")
    dbar, sd = rng.choice([(2.0, 3.0), (1.5, 2.0), (4.0, 6.0), (0.9, 1.2)])
    return nq(rng, f"For {n} matched pairs, the differences (after − before) have mean {dbar} and standard deviation {sd}. What is "
                   f"the t statistic for testing a mean difference of 0?", dbar / (sd / math.sqrt(n)),
              [(dbar / sd, "Divide by the standard error, s/√n."), (dbar / (sd / n), "Use √n."), (dbar * math.sqrt(n), "Divide by the standard deviation of the differences.")],
              sub="t_tests", tags=["paired"], why=f"t = {dbar}/({sd}/√{n}) = {dec(dbar / (sd / math.sqrt(n)))}, with {n - 1} degrees of freedom.")


# (the two groups, short names, what is measured, unit, means, standard deviations)
_TWO_MEANS = [("commuters who drive", "commuters who take the train", "drivers", "train riders", "commute time", "minutes", ((35, 31), (28.5, 26), (42, 37)), ((6, 8), (9, 12), (10, 12))),
              ("apples from an east orchard", "apples from a west orchard", "east", "west", "weight", "grams", ((168, 164), (175, 170), (159, 151)), ((12, 15), (18, 20), (15, 20))),
              ("batteries of brand A", "batteries of brand B", "A", "B", "lifetime", "hours", ((52, 48), (41.5, 40), (46, 43)), ((3, 4), (5, 5), (6, 8))),
              ("ninth graders", "twelfth graders", "ninth", "twelfth", "time spent on homework in a day", "minutes", ((75, 70), (62, 55), (84, 80)), ((20, 24), (15, 20), (10, 12)))]


def tt_two(rng, d):
    """Two-sample t procedures."""
    n1, n2 = rng.choice([(25, 25), (36, 64), (16, 16), (100, 100), (49, 49), (64, 36)])
    g1, g2, short1, short2, what, unit, means, sds = rng.choice(_TWO_MEANS)
    (x1, x2), (s1, s2) = rng.choice(means), rng.choice(sds)
    if rng.random() < 0.5:                                # either group may be the first one, and the difference may be negative
        g1, g2, short1, short2, x1, x2 = g2, g1, short2, short1, x2, x1
    se = math.sqrt(s1 * s1 / n1 + s2 * s2 / n2)
    base = (f"In independent random samples, {n1} {g1} have a mean {what} of {x1} {unit} (s₁ = {s1}), and {n2} {g2} have a mean of {x2} {unit} (s₂ = {s2}). ")
    if d == "easy":
        return nq(rng, base + f"What is the point estimate of μ₁ − μ₂, the difference in population means ({short1} minus {short2})?", x1 - x2,
                  [(x2 - x1, f"Subtract in the order asked for: {short1} minus {short2}."), ((x1 + x2) / 2, "That is the average of the two means, not their difference."), (s1 - s2, "That is the difference of the standard deviations.")],
                  sub="two_means", tags=["difference"], why=f"{x1} − {x2} = {dec(x1 - x2)}.")
    if d == "medium":
        return nq(rng, base + "What is the standard error of the difference in sample means?", se,
                  [(s1 / math.sqrt(n1) + s2 / math.sqrt(n2), "Add the variances of the two means, then take one square root."),
                   (math.sqrt(s1 * s1 + s2 * s2), "Divide each variance by its sample size."), (se * se, "Take the square root."),
                   (math.sqrt((s1 * s1 + s2 * s2) / (n1 + n2)), "Each variance is divided by its own sample size, not by the total.")],
                  places=3, sub="two_means", tags=["standard_error"], why=f"√({s1}²/{n1} + {s2}²/{n2}) = {dec(se, 3)}.")
    return nq(rng, base + "What is the t statistic for testing H₀: μ₁ = μ₂?",
              (x1 - x2) / se, [((x2 - x1) / se, "Subtract in the order of the hypotheses: group 1 minus group 2."), ((x1 - x2) / (s1 / math.sqrt(n1) + s2 / math.sqrt(n2)), "Add the variances of the two means and then take the square root. Standard errors do not add."),
                               ((x1 - x2) / math.sqrt(s1 * s1 + s2 * s2), "Divide each variance by its sample size first."), ((x1 - x2) / (se * se), "Take the square root of the sum before you divide.")],
              sub="two_means", tags=["test_statistic"], why=f"The standard error is √({s1}²/{n1} + {s2}²/{n2}) = {dec(se, 3)}, so t = ({x1} − {x2})/{dec(se, 3)} = {dec((x1 - x2) / se)}.")


def tt_conclude(rng, d):
    """Conclusions and scope of inference for tests about means."""
    if d == "easy":
        return tp_conclude(rng, "easy")
    if d == "medium":
        t, df = rng.choice([(2.4, 20), (0.8, 15), (3.1, 40), (1.2, 30), (2.9, 12), (1.9, 24), (2.2, 10), (2.6, 35)])
        crit = {10: 2.228, 12: 2.179, 15: 2.131, 20: 2.086, 24: 2.064, 30: 2.042, 35: 2.030, 40: 2.021}[df]
        big = t > crit
        return text(rng, f"A two-sided test about a mean gives t = {t} with {df} degrees of freedom. For {df} degrees of freedom, 5% of the "
                         f"t distribution lies beyond ±{crit}. What is the conclusion at α = 0.05?",
                    "Reject H₀: the sample mean is significantly different from the hypothesized value" if big else
                    "Fail to reject H₀: the difference could plausibly be due to chance",
                    [("Fail to reject H₀: the difference could plausibly be due to chance" if big else
                      "Reject H₀: the sample mean is significantly different from the hypothesized value", "Compare |t| with the critical value."),
                     ("Accept H₀: the test shows that the population mean equals the hypothesized value", "A test cannot prove H₀."),
                     ("Reject H₀: the probability that H₀ is true is less than 0.05", "A test does not give the probability that H₀ is true.")],
                    sub="t_tests", tags=T + ["conclusion"], why=f"{t} is {'beyond' if big else 'not beyond'} the critical value {crit}, so the P-value is {'less' if big else 'greater'} than 0.05.")
    design, cause, pop = rng.choice([
        ("Volunteers were assigned at random to one of two diets", True, False), ("Random samples of a city's bus riders and of its drivers were compared", False, True),
        ("A random sample of a clinic's patients was split at random between two treatments", True, True), ("Members of a gym who chose a class were compared with members who chose another", False, False),
        ("A random sample of a company's employees was split at random between two schedules", True, True), ("Volunteers who already meditate were compared with volunteers who do not", False, False),
        ("Players who answered an advertisement were assigned at random to one of two drills", True, False), ("Random samples of the residents of two towns were compared", False, True)])
    say = lambda c, p: (("The treatments caused the difference" if c else "The groups differ, but the cause is not shown") +
                        (", and the result applies to the population that was sampled" if p else ", and the result applies only to people like those in the study"))
    chance = "The treatments were assigned at random, so cause can be claimed." if cause else "Nothing was assigned at random, so other differences between the groups could be the cause."
    reach = "The people studied were a random sample, so the result extends to the population." if pop else "The people studied were not a random sample, so the result does not extend to everyone."
    return text(rng, f"{design}, and the difference in means was statistically significant. What can be concluded?", say(cause, pop),
                [(say(not cause, pop), chance), (say(cause, not pop), reach), (say(not cause, not pop), f"{chance} {reach}")],
                sub="t_tests", tags=T + ["scope_of_inference"], why=f"{chance} {reach}")


# --------------------------------------------------------------------------- Unit 5: regression

CORR = [
    ("Hours studied and exam score, for students in one class", "Positive", "More study tends to go with higher scores."),
    ("The age of a used car and its resale price", "Negative", "Older cars tend to sell for less."),
    ("A person's height and the last digit of their phone number", "Close to zero", "The two have nothing to do with each other."),
    ("Outdoor temperature and a home's heating bill", "Negative", "Warmer weather means less heating."),
    ("The number of pages in a book and its weight", "Positive", "Longer books tend to weigh more."),
    ("Altitude and air pressure", "Negative", "Pressure falls as altitude rises."),
    ("The day of the month on which adults were born and their income", "Close to zero", "There is no reason for these to be related."),
    ("The speed of a car and its stopping distance", "Positive", "Faster cars need more distance to stop."),
    ("Hours of television watched per day and hours spent on other activities", "Negative", "Time spent on one leaves less for the others."),
    ("The diameter of a tree and its height", "Positive", "Larger trees tend to be both wider and taller."),
]


_R_IDEAS = [
    ("The heights of a group of people are converted from inches to centimeters. What happens to the correlation between height and weight?", "It does not change", "r has no units and is not affected by a change of units.",
     [("It is multiplied by 2.54", "The heights are multiplied by 2.54. Their z-scores, and r, are not."), ("It is divided by 2.54", "The heights change, but their z-scores, and r, do not."), ("It gets closer to 1", "The points lie no closer to a line than before.")]),
    ("Two quantitative variables have a correlation of r = 0. Which statement must be true?", "There is no linear association between them", "r measures only linear association; a curved relationship is still possible.",
     [("There is no association of any kind between them", "A strong curved pattern can have r = 0."), ("Their scatterplot shows a horizontal line of points", "Points scattered with no pattern, or along a curve, can also have r = 0."), ("Knowing one of them never helps to predict the other", "If the pattern is curved, it does help.")]),
    ("Over a summer, daily ice cream sales and daily drownings at a beach have a correlation of 0.9. Which conclusion fits best?", "The two are strongly associated, possibly because both rise in hot weather", "Correlation does not show causation; a third variable may drive both.",
     [("Selling less ice cream would lower the number of drownings", "That treats the association as cause and effect."), ("About 90% of the drownings happened after ice cream was eaten", "A correlation is not a percent of events."), ("The two cannot be associated, because neither causes the other", "Two variables can be associated without one causing the other.")]),
    ("If the explanatory and response variables trade places, what happens to r?", "It stays the same", "r treats the two variables alike.",
     [("It changes sign", "A rising pattern still rises when the axes are exchanged."), ("It becomes 1/r", "The slope of the regression line changes, but r does not."), ("It becomes r²", "Nothing is squared when the axes are exchanged.")]),
    ("The correlation between x and y is 0.97. A student concludes that a line must be the right model. What should be checked before agreeing?", "The scatterplot or the residual plot, because points on a curve can have r near 1", "A value of r close to 1 does not show that the form is linear.",
     [("Nothing more, because r near 1 means that the points follow a line", "Points that rise along a gentle curve can also give r near 1."), ("The units of x and y, because r would be smaller in other units", "r does not depend on the units."), ("The mean of y, because r is close to 1 only when it is large", "r does not depend on the size of the means.")]),
]


def rc_direction(rng, d):
    """Direction and strength of association; properties of r."""
    if d == "easy":
        return pick(rng, CORR, "{x}. What sign would you expect for the correlation between these two variables?", sub="correlation",
                    tags=["correlation"], note="Ask whether one variable tends to rise or fall as the other rises.",
                    labels=["Positive", "Negative", "Close to zero", "Impossible to say without units"])
    if d == "medium":
        rs = rng.sample([-0.95, -0.7, -0.3, 0.1, 0.45, 0.8, 0.9], 4)
        best = max(rs, key=abs)
        return text(rng, "Which correlation indicates the strongest linear relationship? " + ", ".join(dec(r) for r in rs),
                    dec(best), [(dec(r), "Strength depends on how close r is to 1 or −1, not on its sign.") for r in rs if r != best],
                    sub="correlation", tags=T + ["correlation", "strength"], why=f"|{dec(best)}| is the largest, so it shows the strongest linear relationship.")
    q, a, why, wrong = rng.choice(_R_IDEAS)
    return text(rng, q, a, wrong, sub="correlation", tags=T + ["correlation", "properties"], why=why)


def rc_r2(rng, d):
    """r and r²."""
    r = rng.choice([0.5, 0.6, 0.7, 0.8, 0.9, -0.5, -0.6, -0.8, -0.9])
    if d == "easy":
        return nq(rng, f"The correlation between two variables is r = {r}. What is r²?", r * r,
                  [(abs(r), "Square the correlation."), (2 * abs(r) if 2 * abs(r) != r * r else 0.1, "Square, do not double."), (-r * r, "A square is not negative.")],
                  sub="r_squared", tags=["r_squared"], why=f"({r})² = {dec(r * r)}.")
    if d == "medium":
        y, x = rng.choice([("crop yield", "rainfall"), ("fuel use", "vehicle weight"), ("exam score", "hours of study"), ("heating cost", "outdoor temperature"), ("plant height", "hours of light")])
        return text(rng, f"A least-squares regression of {y} on {x} has r² = {dec(r * r)}. Which interpretation is correct?",
                    f"About {dec(r * r * 100, 0)}% of the variation in {y} is accounted for by the linear relationship with {x}",
                    [(f"About {dec(r * r * 100, 0)}% of the points on the scatterplot lie on the least-squares line for {y} and {x}", "r² is about variation explained, not about points on the line."),
                     (f"The predicted {y} changes by {dec(r * r, 2)} for each increase of 1 unit in {x}", "That would be the slope."),
                     (f"The correlation between {y} and {x} is {dec(r * r)}", "That is the square of the correlation.")],
                    sub="r_squared", tags=T + ["r_squared", "interpretation"], why="r² is the proportion of variation in the response explained by the linear model.")
    neg = r < 0
    return nq(rng, f"A least-squares line has a {'negative' if neg else 'positive'} slope and r² = {dec(r * r)}. What is the correlation r?", r,
              [(-r, "r has the same sign as the slope."), (r * r, "Take the square root."), (-(r * r) if neg else r * r / 2, "Take the square root and attach the slope's sign.")],
              sub="r_squared", tags=["r_squared", "correlation"], why=f"r = {'−' if neg else ''}√{dec(r * r)} = {dec(r)}, matching the sign of the slope.")


_PLOTS = {
    "easy": [
        ("A scatterplot shows points close to a line that rises from left to right. How should the association be described?", "Positive, linear and strong", "Tight clustering around a rising line.",
         [("Negative, linear and strong", "A negative association falls from left to right."), ("Positive, nonlinear and strong", "The points follow a line, not a curve."), ("Positive, linear and weak", "Points close to the line show a strong association.")]),
        ("A scatterplot shows a loose cloud of points that drifts downward from left to right. How should the association be described?", "Negative, roughly linear and weak", "The trend is downward but the points are widely scattered.",
         [("Positive, roughly linear and weak", "A positive association rises from left to right."), ("Negative, roughly linear and strong", "In a strong association the points lie close to the pattern."), ("No association, because the points are scattered", "The points are scattered, but they still drift downward.")]),
        ("A scatterplot shows points that rise steeply and then level off along a curve. How should the association be described?", "Positive and nonlinear", "The points rise, but along a curve and not a line.",
         [("Positive and linear", "A pattern that levels off is not a line."), ("Negative and nonlinear", "The points rise throughout, so the association is positive."), ("No association", "There is a clear pattern, although it is not a line.")]),
        ("A study asks whether the amount of fertilizer affects crop yield. Which variable goes on the horizontal axis of the scatterplot?", "Fertilizer amount, the explanatory variable", "The explanatory variable is plotted on the x-axis.",
         [("Crop yield, the response variable", "The response variable goes on the vertical axis."), ("Crop yield, the explanatory variable", "The yield is what the study tries to explain."), ("Fertilizer amount, the response variable", "The amount is chosen by the researchers. It is the explanatory variable.")]),
        ("A scatterplot of weight against height for adults shows an upward trend. Which is the response variable, and where is it plotted?", "Weight, on the vertical axis", "“Weight against height” puts weight, the response, on the y-axis.",
         [("Height, on the vertical axis", "“Weight against height” means that height is on the horizontal axis."), ("Weight, on the horizontal axis", "The response variable goes on the vertical axis."), ("Height, on the horizontal axis", "Height is there, but it is the explanatory variable.")]),
    ],
    "medium": [
        ("One point in a scatterplot lies far from the pattern of the others. What should an analyst do with it?", "Find out how it came about, and mention it in the description", "An unusual point may be an error or a real and important case.",
         [("Delete it, because it does not fit the pattern", "A point is removed only if it turns out to be an error."), ("Ignore it, because one point cannot matter", "One point far from the rest can change r a good deal."), ("Move it to the nearest place on the line", "Data are never changed to fit a model.")]),
        ("A scatterplot of price against age for 40 used cars shows points that fall closely along a line, except for one old car with a very high price. Which description is best?", "A strong, negative, linear association with one unusual point", "Direction, form, strength and unusual features are all part of a description.",
         [("A weak, negative, linear association, because one point is far from the line", "The other 39 points still follow the line closely."), ("A strong, positive, linear association with one unusual point", "The price falls as the age rises, so the association is negative."), ("No association, because one point does not fit", "One point does not undo the pattern of the other 39.")]),
        ("In a scatterplot of test score against hours of sleep for 60 students, which statement would describe a positive association in context?", "Students who slept longer tended to have higher scores", "A positive association means that higher values of one variable tend to go with higher values of the other.",
         [("Every student who slept longer had a higher score", "An association is a tendency. It need not hold for every pair."), ("Sleeping longer raises a student's score", "A scatterplot of an observational study does not show cause."), ("The students slept for more hours than the points they scored", "The two variables are not compared with each other in size.")]),
        ("A scatterplot of fuel efficiency against weight for cars shows a negative association. Which statement follows?", "Heavier cars tended to have lower fuel efficiency", "In a negative association, higher values of one variable tend to go with lower values of the other.",
         [("Heavier cars tended to have higher fuel efficiency", "That would be a positive association."), ("The fuel efficiency of some cars is below zero", "“Negative” describes the direction of the pattern, not the sign of the values."), ("The weight of a car has no connection with its fuel efficiency", "A negative association is a connection.")]),
        ("The points in one scatterplot lie much closer to a falling line than the points in a second scatterplot lie to a rising line. Which association is stronger?", "The first, because its points lie closer to a line", "Strength is about how closely the points follow the pattern. The direction does not matter.",
         [("The second, because its association is positive", "The sign gives the direction, not the strength."), ("The second, because its points are more spread out", "More scatter about the line means a weaker association."), ("Neither, because the directions are different", "Strengths can be compared whatever the directions.")]),
    ],
    "hard": [
        ("A scatterplot shows a strong curved pattern, yet the correlation is close to 0. How can both be true?", "The correlation measures only linear association", "A curve that rises and then falls can have r near 0.",
         [("The correlation must have been calculated wrongly", "The calculation can be right: r misses curved patterns."), ("A strong pattern always has a correlation close to 0", "A strong linear pattern has r near 1 or −1."), ("The variables must be categorical", "A scatterplot needs two quantitative variables.")]),
        ("Data for many cities show that cities with more police officers have more crimes. What is the most reasonable explanation?", "Larger cities have both more officers and more crimes", "City size is a third variable that affects both; the association does not show cause.",
         [("Hiring more officers causes more crimes", "An association does not show cause. City size explains both."), ("The number of crimes and officers cannot be associated", "They are associated in the data. The question is why."), ("The correlation must be negative, since officers prevent crimes", "The data show a positive association, whatever officers do in one city.")]),
        ("A scatterplot of salary against years of experience shows two separate clusters, one for each of two kinds of job. What should an analyst do first?", "Look at the association within each kind of job", "Combining distinct groups can create or hide an association.",
         [("Report one correlation for all the points together", "One number for both groups can hide what happens in each."), ("Leave out the cluster with fewer points", "Real data are not removed because they form a group."), ("Exchange the explanatory and response variables", "The two clusters would still be there.")]),
        ("The correlation between height in inches and weight in pounds for a group is 0.7. What is the correlation between height in centimeters and weight in kilograms?", "0.7, because r has no units", "Changing units does not change r.",
         [("0.7 × 2.54, because each height is multiplied by 2.54", "That would be more than 1, which no correlation can be."), ("0.7 ÷ 2.2, because each weight is divided by about 2.2", "The z-scores of the weights do not change, so r does not."), ("0.7², because both units change", "Nothing here is squared.")]),
        ("A newspaper reports that “the correlation between eye color and income is 0.4.” What is wrong with this statement?", "Correlation needs two quantitative variables, and eye color is categorical", "r is defined only for two quantitative variables.",
         [("A correlation of 0.4 is too small to be reported", "Any value from −1 to 1 can be reported."), ("Income cannot be used as a response variable", "It can: the trouble is with eye color."), ("A correlation must be given as a percent", "r is a number from −1 to 1, not a percent.")]),
    ]}


def rc_plot(rng, d):
    """Describing a scatterplot, and what an association does and does not show."""
    q, a, why, wrong = rng.choice(_PLOTS[d])
    return text(rng, q, a, wrong, sub="scatterplots", tags=T + ["scatterplot"], why=why)


# (x, y, unit of y, one unit of x, intercept, slope, range of x in the data, sizes of a residual, x far outside the data)
CONTEXTS = [("hours studied", "exam score", "points", "hour", 40, 5, (2, 9), (-6, -4, 3, 5), (25, 40)),
            ("advertising (hundreds of dollars)", "weekly revenue", "dollars", "hundred dollars", 1200, 150, (2, 10), (-90, -60, 50, 80), (50, 80)),
            ("age (years)", "height of a tree", "feet", "year", 3, 1.5, (2, 20), (-2.5, -1.5, 2, 2.5), (100, 150)),
            ("temperature (°F)", "number of ice cream cones sold", "cones", "degree", 12, 2, (60, 95), (-12, -9, 7, 14), (0, 10)),
            ("distance (miles)", "taxi fare", "dollars", "mile", 3, 2.5, (1, 12), (-1.5, -0.5, 1.5, 2), (60, 100)),
            ("size (hundreds of square feet)", "monthly rent", "dollars", "hundred square feet", 300, 90, (5, 20), (-75, -40, 35, 60), (80, 120))]
_ONE_OF = {"points": "point", "units": "unit", "feet": "foot", "cones": "cone", "dollars": "dollar"}


def rg_predict(rng, d):
    """Predictions and residuals from a least-squares line."""
    xname, yname, unit, per, a, b, (lo, hi), sizes, _ = rng.choice(CONTEXTS)
    x = rng.randint(lo, hi)
    yhat = a + b * x
    eq = f"predicted {yname} = {a} + {b}({xname.split(' (')[0]})"
    if d == "easy":
        return nq(rng, f"A least-squares line is {eq}. What is the predicted {yname} when {xname.split(' (')[0]} is {x}?", yhat,
                  [(a + b, "Multiply the slope by the x-value."), (b * x, "Add the intercept."), ((a + b) * x, "Multiply only the slope by x.")],
                  sub="regression", tags=["prediction"], why=f"{a} + {b}({x}) = {dec(yhat)} {unit}.")
    resid = rng.choice(sizes)                           # small beside the values of y, and a whole number for a count
    y = yhat + resid
    if d == "medium":
        return nq(rng, f"A least-squares line is {eq}. An observation has {xname.split(' (')[0]} = {x} and actual {yname} = {dec(y)}. What is its residual?",
                  resid, [(-resid, "Residual = actual − predicted."), (y, "Subtract the predicted value."), (yhat, "That is the predicted value.")],
                  sub="regression", tags=["residual"], why=f"Predicted = {dec(yhat)}; residual = {dec(y)} − {dec(yhat)} = {dec(resid)}.")
    over = resid < 0
    size = units(abs(resid), unit)
    return text(rng, f"A least-squares line is {eq}. An observation with {xname.split(' (')[0]} = {x} has a residual of {dec(resid)}. What does this mean?",
                f"The actual {yname} was {dec(abs(resid))} {size} {'less' if over else 'more'} than the line predicted",
                [(f"The actual {yname} was {dec(abs(resid))} {size} {'more' if over else 'less'} than the line predicted", "Residual = actual − predicted."),
                 (f"The {yname} predicted by the line was {dec(abs(resid))} {size}", "The residual is the distance from the prediction, not the prediction."),
                 (f"The predicted {yname} changes by {dec(resid)} for each extra {per}", "That would describe a slope. A residual belongs to one observation.")],
                sub="regression", tags=T + ["residual", "interpretation"], why="A negative residual means the point lies below the line; a positive one, above.")


def rg_slope(rng, d):
    """Interpreting slope and intercept; extrapolation."""
    xname, yname, unit, per, a, b, (lo, hi), _, far = rng.choice(CONTEXTS)
    xs = xname.split(" (")[0]
    eq = f"predicted {yname} = {a} + {b}({xs})"
    if d == "easy":
        return text(rng, f"A least-squares line is {eq}. What is the correct interpretation of the slope?",
                    f"For each additional {per}, the predicted {yname} increases by {b} {unit}",
                    [(f"For each additional {per}, the predicted {yname} increases by {a} {unit}", "That number is the intercept."),
                     (f"When {xs} is 0, the predicted {yname} is {b} {unit}", "That describes an intercept."),
                     (f"For each additional {_ONE_OF[unit]} of {yname}, the predicted {xs} increases by {b}", "The slope is change in y per unit of x.")],
                    sub="regression", tags=T + ["slope"], why="The slope is the predicted change in the response for a one-unit increase in the explanatory variable.")
    if d == "medium":
        k = rng.choice([2, 3, 4, 5])
        return nq(rng, f"A least-squares line is {eq}. By how much does the predicted {yname} change when {xs} increases by {k}?", b * k,
                  [(a + b * k, "The intercept does not affect the change."), (b, "Multiply the slope by the change in x."), (a * k, "Use the slope.")],
                  unit=f" {unit}", sub="regression", tags=["slope"], why=f"{b} × {k} = {dec(b * k)} {unit}.")
    far = rng.choice(far)
    return text(rng, f"A least-squares line, {eq}, was fitted to data with {xs} between {lo} and {hi}. Why should it not be used "
                     f"to predict {yname} when {xs} is {far}?",
                "It is far outside the range of the data, where the linear pattern may not continue",
                [("The residual at that value is known to be too large for the line to be of any use", "There is no observation there, so there is no residual."),
                 ("The slope of the line changes sign outside the range of the data, so the answer is wrong", "The equation has one slope everywhere. The trouble is that the pattern may not hold there."),
                 ("The correlation is not exactly 1, so the line predicts nothing", "Predictions inside the range of the data are reasonable without r = 1.")],
                sub="regression", tags=T + ["extrapolation"], why="Predicting beyond the range of the explanatory variable is extrapolation and is unreliable.")


_LINE_IDEAS = [
    ("The residual plot for a least-squares line shows a clear U shape. What does this show?", "A linear model is not appropriate for the data", "Residuals from a good linear fit show no pattern.",
     [("The linear model is appropriate, because the pattern is clear", "A clear pattern left in the residuals is what the line failed to explain."), ("The correlation between the variables is 0", "Data along a curve can have r far from 0."), ("The slope of the least-squares line is negative", "The residual plot does not show the slope.")]),
    ("The residual plot for a least-squares line shows points scattered above and below zero with no pattern. What does this show?", "A linear model is appropriate for the data", "Scatter with no pattern means that the line has captured the form of the relationship.",
     [("A curved model is needed, because the points do not line up", "Residuals should not line up. A curved pattern in them would call for a curved model."), ("There is no association between the two variables", "It is the residuals that have no pattern, not the original data."), ("The correlation is close to 0", "The residual plot of a strong linear association also shows no pattern.")]),
    ("Which quantity does the least-squares regression line make as small as possible?", "The sum of the squared residuals", "That is the definition of least squares.",
     [("The sum of the residuals", "That sum is 0 for this line and for many others."), ("The number of points that are not on the line", "The line may miss every point."), ("The largest single residual", "All the residuals count, each one squared.")]),
    ("The least-squares line is found for 30 points, and the 30 residuals are added up. What is their sum?", "0, because positive and negative residuals balance", "The least-squares line passes through (x̄, ȳ), and its residuals always add to 0.",
     [("The smallest value possible, but not 0", "It is the sum of the squared residuals that is as small as possible."), ("The slope of the line, because each residual depends on it", "The slope and the sum of the residuals are not connected."), ("Any number, because it depends on the correlation", "For a least-squares line the sum is 0 whatever the correlation.")]),
    ("In a residual plot, the points are close to zero on the left and spread farther from zero toward the right. What does this say about predictions from the line?", "They tend to be less accurate for large values of x", "The size of the residuals shows how far the predictions miss.",
     [("They tend to be less accurate for small values of x", "The residuals are smallest there, so the predictions are closest there."), ("They are equally accurate for all values of x", "The spread of the residuals grows from left to right."), ("They are always too high for large values of x", "The points lie on both sides of zero, so some predictions are too high and some too low.")]),
]


def rg_line(rng, d):
    """Properties of the least-squares line and residual plots."""
    if d == "easy":
        xb, yb = rng.randint(5, 30), rng.randint(40, 90)
        b = rng.choice([1.5, 2, 3, 0.5])
        return nq(rng, f"A least-squares line has a slope of {b}. The mean of x is {xb} and the mean of y is {yb}. What is the y-intercept?",
                  yb - b * xb, [(yb + b * xb, "Subtract: a = ȳ − b·x̄."), (yb, "The line passes through (x̄, ȳ); solve for the intercept."), (yb / xb, "Use a = ȳ − b·x̄.")],
                  sub="regression", tags=["intercept"], why=f"The line passes through (x̄, ȳ): a = {yb} − {b}({xb}) = {dec(yb - b * xb)}.")
    if d == "medium":
        # The course finds slopes and r with technology (5.5.A.2 to 5.5.A.4), so none is worked out from r, s_x and s_y.
        xb, yb = rng.randint(8, 30), rng.randint(50, 120)
        b, k = rng.choice([-4, -3, -2, -1.5, 1.5, 2, 2.5, 3, 4]), rng.choice([2, 4, 6, 8]) * rng.choice([-1, 1])
        x = xb + k
        if x <= 0:
            x, k = xb - k, -k
        neg = dec(b)
        return nq(rng, f"A least-squares line has a slope of {neg}. The mean of x is {xb} and the mean of y is {yb}. "
                       f"What does the line predict for y when x = {x}?", yb + b * k,
                  [(yb - b * k, f"Check the direction: the slope is {neg}, and x is {abs(k)} {'above' if k > 0 else 'below'} its mean."),
                   (yb + b * x, "Multiply the slope by the distance of x from its mean, not by x."), (yb + k, "Multiply the distance from the mean by the slope."),
                   (yb, "That is the prediction at the mean of x.")],
                  sub="regression", tags=["prediction", "point_of_means"], why=f"The line passes through ({xb}, {yb}). x = {x} is {abs(k)} {'above' if k > 0 else 'below'} the mean, "
                  f"so the prediction is {yb} {'+' if b * k > 0 else '−'} {dec(abs(b))}({abs(k)}) = {dec(yb + b * k)}.")
    q, a, why, wrong = rng.choice(_LINE_IDEAS)
    return text(rng, q, a, wrong, sub="regression", tags=T + ["residual_plot"], why=why)


# --------------------------------------------------------------------------- concept tables (Unit 1: collecting data)

SAMPLING = topic("stat_sampling", "Sampling Methods & Bias",
                 "How a sample is chosen decides what it can tell you. Random selection lets a sample speak for its population; "
                 "a badly chosen sample is biased however large it is.", """
simple random sample | a sample chosen so that every group of the same size is equally likely to be selected | A school puts all 900 student names in a list and uses a random number generator to pick 50. | A club draws 10 of its 80 members' names from a well-mixed hat. | random
stratified random sample | a sample made by dividing the population into similar groups and taking a random sample from each group | A school randomly selects 20 students from each of its four grade levels. | A pollster randomly samples 100 voters from each region of a state. | random
cluster sample | a sample made by randomly choosing whole groups and including everyone in the chosen groups | A district randomly picks 5 of its 60 classrooms and surveys every student in those rooms. | An airline randomly selects 8 flights and questions every passenger on them. | random
systematic sample | a sample made by choosing a random starting point and then taking every k-th individual | An inspector starts at a random item and then checks every 25th item off the line. | A researcher starts with a random name and takes every 10th name on an alphabetical list. | random
convenience sample | a sample made up of the individuals who are easiest to reach | A student surveys the first 30 people who walk into the cafeteria. | A reporter interviews shoppers outside the store nearest her office. | biased
voluntary response sample | a sample of people who choose themselves by responding to a general invitation | A website posts a poll and counts whoever clicks to vote. | A radio host asks listeners to call in with their opinion. | biased
undercoverage | a flaw in which some part of the population has little or no chance of being chosen | A telephone survey of landlines cannot reach households that have only mobile phones. | A survey sent only to email addresses misses residents without internet access. | error
nonresponse bias | bias that arises when selected individuals cannot be reached or refuse to take part | Of 1,000 randomly chosen households mailed a survey, only 150 return it. | Many of the randomly selected employees ignore repeated requests to complete a questionnaire. | error
response bias | bias that arises when the wording of a question or the interview setting leads people to give inaccurate answers | A survey asks, "Do you agree that the wasteful new stadium should be canceled?" | Students are asked by their own teacher, face to face, whether they have ever cheated. | error
census | a study that collects data from every individual in the population | A principal records the grade point average of every student in the school. | A small company asks all 42 of its employees about their commute. | other
""", prefix="st_samp", tags=["collecting_data"],
                 # A poll of whoever is near, or whoever answers, also leaves people without a chance to be chosen.
                 overlap="undercoverage ~ convenience sample, voluntary response sample")

EXPERIMENTS = topic("stat_experiments", "Experiments & Observational Studies",
                    "An experiment imposes a treatment; an observational study only watches. Random assignment is what lets an "
                    "experiment show cause and effect.", """
observational study | a study that records data on individuals without trying to influence them | Researchers compare the health records of people who already drink coffee with those who do not. | A scientist tracks which students choose to eat breakfast and then notes their grades. | type
experiment | a study in which the researcher deliberately imposes treatments on individuals to observe their responses | Researchers decide which volunteers will take a new vitamin and which will not, then compare the health of the two groups. | A farmer applies a different fertilizer to each of three sets of plots and compares the yields. | type
confounding | a situation in which the effects of two variables on the response cannot be separated | People who take vitamins also tend to exercise more, so it is unclear which one improves their health. | Students who take a prep course are also more motivated, so higher scores may not be due to the course. | problem
placebo effect | a response to a dummy treatment caused by the expectation of being treated | Patients given a sugar pill report less pain because they believe it is medicine. | Volunteers who drink decaffeinated coffee, thinking it has caffeine, say they feel more alert. | problem
control group | a group that receives no treatment or a baseline treatment so that there is something to compare with | In a drug trial, one group receives the standard medicine while another receives the new one. | Some plots are left unfertilized to compare with the fertilized plots. | principle
random assignment | using chance to decide which experimental units receive which treatment | A coin flip decides whether each volunteer gets the new drug or the placebo. | A computer shuffles 60 plants into three treatment groups. | principle
blocking | grouping similar experimental units first and then randomly assigning treatments within each group | Because men and women may respond differently, researchers randomly assign treatments separately among the men and among the women. | Fields are grouped by soil type, and both seed varieties are randomly assigned within each soil type. | principle
double-blind experiment | an experiment in which neither the subjects nor the people who measure the response know who received which treatment | Neither the patients nor the nurses recording symptoms know which pills are the placebo. | Tasters and the staff who serve them are not told which cola is in each cup. | principle
matched pairs design | a design that compares two treatments using pairs of similar units, or the same unit measured twice | Each runner tries both brands of shoe, in random order, and the times are compared. | Twins are split so that one of each pair gets each treatment. | principle
replication | using enough experimental units in each treatment group to tell real differences from chance variation | A trial assigns 200 patients, not 2, to each treatment. | Each fertilizer is applied to 30 plots instead of a single plot. | principle
""", prefix="st_exp", tags=["collecting_data"],
                    # Every scene in which treatments are assigned is an experiment, whatever else it shows.
                    overlap=("experiment ~ random assignment, control group, blocking, double-blind experiment, matched pairs design, "
                             "replication; blocking ~ matched pairs design, random assignment; "
                             "observational study ~ confounding; random assignment ~ control group, "
                             "matched pairs design; double-blind experiment ~ placebo effect"))


from . import stats_figures as _sf  # noqa: E402  (graph families; they come last in a list)

# One slot that draws from the three displays of one-variable data, so that a
# lesson on describing data shows a graph in one question out of four.
sf_data_displays = _sf.mixed("sf_data_displays", _sf.sf_histogram, _sf.sf_dotplot, _sf.sf_boxplot)

FAMILIES = table_of(
    # Unit 1
    ("stat_describing", [sd_shape, sd_center, sd_spread, sf_data_displays]),
    ("stat_standardizing", [sz_zscore, sz_transform, sz_percentile]),
    ("stat_normal", [sn_empirical, sn_prob, sn_inverse, _sf.sf_normal]),
    SAMPLING,
    EXPERIMENTS,
    # Unit 2
    ("stat_probability", [pr_rules, pr_conditional, pr_multiply]),
    ("stat_random_variables", [rv_expected, rv_table_prob, rv_meaning, _sf.sf_probdist]),
    ("stat_binomial", [bi_setting, bi_prob, bi_meaning]),
    ("stat_sampling_dist", [sm_proportion, sm_mean, sm_concepts, _sf.sf_simulation]),
    # Unit 3
    ("stat_ci_proportion", [ci_prop, ci_interpret, ci_size]),
    ("stat_test_proportion", [tp_stat, tp_conclude, tp_errors]),
    ("stat_two_proportions", [p2_interval, p2_test, p2_design]),
    ("stat_chi_square", [cs_counts, cs_setup, cs_conclude]),
    # Unit 4
    ("stat_t_intervals", [tm_interval, tm_conditions, tm_width]),
    ("stat_t_tests", [tt_stat, tt_two, tt_conclude]),
    # Unit 5
    ("stat_correlation", [rc_direction, rc_r2, rc_plot, _sf.sf_scatter]),
    ("stat_regression", [rg_predict, rg_slope, rg_line, _sf.sf_regression]),
)
