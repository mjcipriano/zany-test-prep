"""Question families for AP Statistics (the framework that starts with the May 2027 exam).

Five units, split into topics. Answers a student would read from technology
(normal areas, critical values, P-values) are given in the question, so every
item can be done with a four-function calculator.
"""
from __future__ import annotations

import math

from .ap_core import dec, table, table_of, text
from .concept_gen import topic
from .util import units

T = ["statistics"]


def nq(rng, prompt, val, wrong, *, places=2, unit="", sub, why, tags=(), stim=None, pre="", prob=False):
    """Numeric multiple choice with a fixed number of decimal places. With ``prob``, the
    answer is a probability and every option offered lies between 0 and 1."""
    def fmt(v):
        if pre == "$":
            return f"{'−' if round(v, 2) < 0 else ''}${abs(v):.2f}"
        return f"{pre}{dec(v, places)}{unit}".replace("-", "−")
    right, seen, opts = fmt(val), set(), []
    seen.add(right)
    spare = [(val * k, "Recheck the set-up and the arithmetic.") for k in (2, 0.5, 1.5, 0.75, 3, 1.25)]
    spare += [(val + k, "Recheck the set-up and the arithmetic.") for k in (1, -1, 2, 10)]
    if prob:
        wrong = [(v, note) for v, note in wrong if 0 < v < 1]
        spare = [(v, "Recheck which values of the variable qualify.") for v in
                 (val / 2, (1 + val) / 2, val * 0.75, 1 - val, val * 1.25, val * 0.6, (2 + val) / 3) if 0 < v < 1]
    cands = list(wrong) + spare
    # Wrong answers fall on both sides of the right one, so left alone it is
    # rarely the largest or the smallest choice. Now and then, use only the
    # candidates on one side (never a negative or above-1 value the family did
    # not supply itself).
    u = rng.random()
    if u < 0.24:
        def fits(v):
            return (v < val if u < 0.16 else v > val) and not (val > 0 and v <= 0) and not (0 < val < 1 and v >= 1)
        side, got = [], {right}
        for v, note in [c for c in cands if fits(c[0])]:
            if fmt(v) not in got:
                got.add(fmt(v))
                side.append((v, note))
        if len(side) >= 3:
            cands = side[:3]
    for v, note in cands:
        s = fmt(v)
        if s not in seen:
            seen.add(s)
            opts.append((s, note))
        if len(opts) == 4:
            break
    return text(rng, prompt, right, opts, sub=sub, why=why, tags=T + list(tags), stim=stim)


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
        return nq(rng, f"What is the median of this data set? {listing}", med,
                  [(mean, "That is the mean."), (data[n // 2 - 1], "Find the middle of the ordered list."),
                   (data[-1] - data[0], "That is the range.")],
                  sub="center", tags=["median"], why=f"The data are in order, so the median is the middle value: {dec(med)}.")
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
    return text(rng, f"Ana scored {dec(a)} on a test with mean {mu} and standard deviation {sigma}, and {dec(b)} on a second "
                     f"test with mean {m2} and standard deviation {s2}. On which test did she do better relative to the other "
                     f"test-takers?", f"On {better}, because her z-score there is higher",
                [(f"On {'the second test' if z1 > z2 else 'the first test'}, because her z-score there is higher", "Compute both z-scores."),
                 ("On the first test, because the raw score is higher", "Raw scores on different scales cannot be compared directly."),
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
                  [(sd + b if ask_sd else mean, "Adding a constant shifts the center but not the spread."),
                   (sd * b if ask_sd else mean * b, "The scores are shifted, not rescaled.")],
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
    """Percentiles and cumulative relative frequency."""
    n = rng.choice([20, 25, 40, 50])
    below = rng.randint(n // 5, n - 2)
    while (100 * below) % n:           # keep the percentile a whole number (n = 40 would give 52.5)
        below = rng.randint(n // 5, n - 2)
    pct = 100 * below / n
    if d == "easy":
        return nq(rng, f"In a class of {n} students, {below} students scored lower than Sam. What is Sam's percentile?",
                  pct, [(100 - pct, "A percentile is the percent of values below."), (below, "Convert the count to a percent."),
                        (100 * (below + 1) / n, "Count only the values below Sam's.")],
                  places=0, sub="percentiles", tags=["percentile"], why=f"{below}/{n} = {dec(pct, 0)}% of scores are lower, so Sam is at percentile {dec(pct, 0)}.")
    p = rng.choice([10, 20, 25, 60, 75, 80, 90])
    if d == "medium":
        return nq(rng, f"A runner's time is at the {p}th percentile of {n * 10} finishing times. About how many runners had "
                       f"times less than hers?", n * 10 * p / 100,
                  [(n * 10 * (100 - p) / 100, "A percentile counts the values below."), (p, "Take that percent of the group.")],
                  places=0, sub="percentiles", tags=["percentile"], why=f"{p}% of {n * 10} is {dec(n * p / 10, 0)}.")
    return text(rng, f"On an exam, Lee's score is at the {p}th percentile. Which statement is correct?",
                f"About {p}% of the scores are below Lee's score",
                [(f"Lee answered {p}% of the questions correctly", "A percentile compares with other people, not with the total marks."),
                 (f"About {p}% of the scores are above Lee's score", "A percentile gives the percent below."),
                 (f"Lee's score is {p}% of the highest score", "A percentile is a position in the distribution.")],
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
                  [(1 - p, "That is the area to the right."), (z, "That is the z-score, not a probability."), (2 * p - 1, "That is the area between −z and z.")],
                  places=4, sub="normal_probability", tags=["normal"], why=f"z = ({dec(x)} − {mu})/{sigma} = {dec(z)}, so the probability is {dec(p, 4)}.")
    if d == "medium":
        left = rng.random() < 0.5
        xx = mu - z * sigma if left else x
        return nq(rng, base + f"What is P(X {'<' if left else '>'} {dec(xx)})? {given}", 1 - p,
                  [(p, "Use the complement, or symmetry."), (z, "That is the z-score."), (2 * (1 - p), "That is both tails.")],
                  places=4, sub="normal_probability", tags=["normal"],
                  why=f"z = {dec(-z if left else z)}. By {'symmetry' if left else 'the complement rule'}, the area is 1 − {dec(p, 4)} = {dec(1 - p, 4)}.")
    return nq(rng, base + f"What is P({dec(mu - z * sigma)} < X < {dec(x)})? {given}", 2 * p - 1,
              [(p, "Subtract the area in the left tail."), (1 - p, "That is one tail."), (2 * (1 - p), "That is the area outside the interval.")],
              places=4, sub="normal_probability", tags=["normal"],
              why=f"The limits are z = ±{dec(z)}. Area between = {dec(p, 4)} − (1 − {dec(p, 4)}) = {dec(2 * p - 1, 4)}.")


def sn_inverse(rng, d):
    """Finding a value from a percentile."""
    mu, sigma = rng.choice([70, 100, 500, 1200]), rng.choice([6, 10, 15, 100])
    pct, z = rng.choice([(90, 1.28), (95, 1.645), (80, 0.84), (97.5, 1.96), (75, 0.67)])
    if d != "easy" and rng.random() < 0.5:
        pct, z = 100 - pct, -z
    x = mu + z * sigma
    if d == "hard":
        return nq(rng, f"A machine fills bags with a mean of {mu} g, and the weights are normally distributed. If {dec(pct, 1)}% "
                       f"of bags weigh less than {dec(x, 2)} g, what is the standard deviation? (The {dec(pct, 1)}th percentile of the "
                       f"standard normal distribution is z = {dec(z, 3)}.)", sigma,
                  [(abs(x - mu), "Divide the distance from the mean by z."), (sigma * abs(z), "Divide by z, do not multiply.")],
                  places=1, unit=" g", sub="normal_inverse", tags=["normal"],
                  why=f"{dec(x, 2)} = {mu} + ({dec(z, 3)})σ, so σ = {dec(x - mu, 2)}/{dec(z, 3)} ≈ {dec(sigma, 1)} g.")
    return nq(rng, f"Scores are normally distributed with mean {mu} and standard deviation {sigma}. What score is at the "
                   f"{dec(pct, 1)}th percentile? (The {dec(pct, 1)}th percentile of the standard normal distribution is z = {dec(z, 3)}.)",
              x, [(mu - z * sigma, "Check the sign of z: above the mean for a percentile over 50."), (mu + z, "Multiply z by the standard deviation."),
                  (mu * (1 + z / 10), "Use x = mean + z·SD.")],
              places=2, sub="normal_inverse", tags=["normal"], why=f"x = mean + z·SD = {mu} + ({dec(z, 3)})({sigma}) = {dec(x, 2)}.")


# --------------------------------------------------------------------------- Unit 2: probability

def pr_rules(rng, d):
    """Addition and complement rules."""
    a, b = rng.choice([0.2, 0.3, 0.4, 0.5]), rng.choice([0.25, 0.35, 0.45, 0.6])
    if d == "easy":
        return nq(rng, f"The probability that it rains tomorrow is {a}. What is the probability that it does not rain?", 1 - a,
                  [(a, "Use the complement."), (1 + a, "A probability cannot exceed 1.")], sub="probability_rules", tags=["complement"],
                  why=f"P(not A) = 1 − P(A) = {dec(1 - a)}.")
    both = round(rng.choice([0.05, 0.1, 0.15]) if d == "medium" else a * b, 4)
    if d == "medium":
        return nq(rng, f"P(A) = {a}, P(B) = {b} and P(A and B) = {both}. What is P(A or B)?", a + b - both,
                  [(a + b, "Subtract the overlap, which was counted twice."), (a * b, "That would be P(A and B) for independent events."),
                   (a + b + both, "Subtract the overlap.")], sub="probability_rules", tags=["addition_rule"],
                  why=f"P(A or B) = {a} + {b} − {both} = {dec(a + b - both)}.")
    return nq(rng, f"Events A and B are independent, with P(A) = {a} and P(B) = {b}. What is P(A or B)?", a + b - a * b,
              [(a + b, "Independent events can both happen; subtract P(A and B)."), (a * b, "That is P(A and B)."),
               (1 - a * b, "That is the probability that not both occur.")], places=3, sub="probability_rules", tags=["addition_rule", "independence"],
              why=f"P(A and B) = ({a})({b}) = {dec(a * b, 3)}, so P(A or B) = {a} + {b} − {dec(a * b, 3)} = {dec(a + b - a * b, 3)}.")


def pr_conditional(rng, d):
    """Conditional probability from a two-way table."""
    a, b, c, e = (rng.randint(10, 60) for _ in range(4))
    rows, cols = rng.choice([(("Juniors", "Seniors"), ("Bus", "Car")), (("Morning shift", "Night shift"), ("Defective", "Not defective")),
                             (("Treatment", "Placebo"), ("Improved", "Did not improve"))])
    stim = table("Counts", ["", cols[0], cols[1], "Total"],
                 [[rows[0], a, b, a + b], [rows[1], c, e, c + e], ["Total", a + c, b + e, a + b + c + e]])
    n = a + b + c + e
    if d == "easy":
        return nq(rng, f"One person or item is chosen at random from the table. What is the probability it is in the "
                       f"'{cols[0]}' column?", (a + c) / n,
                  [(a / n, "Use the column total."), ((a + b) / n, "That is a row total."), (a / (a + c), "Divide by the grand total.")],
                  places=3, sub="conditional_probability", tags=["two_way_table"], stim=stim, why=f"{a + c}/{n} = {dec((a + c) / n, 3)}.")
    if d == "medium":
        return nq(rng, f"Given that a randomly chosen entry is in the '{rows[0]}' row, what is the probability it is in the "
                       f"'{cols[0]}' column?", a / (a + b),
                  [(a / n, "Condition on the row: divide by the row total."), (a / (a + c), "That conditions on the column."),
                   ((a + b) / n, "That is the probability of the row.")],
                  places=3, sub="conditional_probability", tags=["two_way_table"], stim=stim,
                  why=f"P({cols[0]} | {rows[0]}) = {a}/{a + b} = {dec(a / (a + b), 3)}.")
    p1, p2 = a / (a + b), (a + c) / n
    indep = abs(p1 - p2) < 0.005
    return text(rng, f"Are the events '{rows[0]}' and '{cols[0]}' independent for these data?",
                (f"Yes, because P({cols[0]} | {rows[0]}) = P({cols[0]})" if indep else
                 f"No, because P({cols[0]} | {rows[0]}) = {dec(p1, 3)} but P({cols[0]}) = {dec(p2, 3)}"),
                [(f"Yes, because P({cols[0]} | {rows[0]}) = {dec(p1, 3)} is less than 1", "Independence compares the conditional and unconditional probabilities."),
                 ("No, because the two events can occur together", "That shows they are not mutually exclusive."),
                 ("Yes, because the row totals are different", "Row totals do not decide independence.")],
                sub="conditional_probability", tags=T + ["independence"], stim=stim,
                why=f"P({cols[0]} | {rows[0]}) = {a}/{a + b} = {dec(p1, 3)}; P({cols[0]}) = {a + c}/{n} = {dec(p2, 3)}. "
                    f"Events are independent only when these are equal.")


def pr_multiply(rng, d):
    """Multiplication rule, with and without replacement."""
    if d == "easy":
        p, k = rng.choice([0.5, 0.6, 0.8, 0.9]), rng.choice([2, 3])
        return nq(rng, f"A machine works on any given day with probability {p}, independently from day to day. What is the "
                       f"probability it works on each of the next {k} days?", p ** k,
                  [(p * k, "Multiply the probabilities; do not add them."), (p, "All the days must be included."), (1 - p ** k, "That is the complement.")],
                  places=3, sub="multiplication_rule", tags=["independence"], why=f"({p})^{k} = {dec(p ** k, 3)}.")
    r, b = rng.randint(3, 6), rng.randint(3, 6)
    n = r + b
    if d == "medium":
        val = r / n * (r - 1) / (n - 1)
        return nq(rng, f"A bag holds {r} red and {b} blue marbles. Two are drawn without replacement. What is the probability "
                       f"that both are red?", val,
                  [((r / n) ** 2, "Without replacement, the second draw has one fewer red and one fewer marble."),
                   (r / n, "Both draws must be red."), (2 * r / n, "Multiply, do not add.")],
                  places=3, sub="multiplication_rule", tags=["conditional"], why=f"({r}/{n})({r - 1}/{n - 1}) = {dec(val, 3)}.")
    p, k = rng.choice([0.1, 0.2, 0.25, 0.3]), rng.choice([3, 4, 5])
    return nq(rng, f"Each ticket wins a prize with probability {p}, independently. If you buy {k} tickets, what is the "
                   f"probability that at least one wins?", 1 - (1 - p) ** k,
              [(p * k, "Adding overcounts the cases with more than one winner."), ((1 - p) ** k, "That is the probability that none wins."),
               (p ** k, "That is the probability that all win.")],
              places=3, sub="multiplication_rule", tags=["at_least_one"], why=f"1 − P(none) = 1 − ({dec(1 - p)})^{k} = {dec(1 - (1 - p) ** k, 3)}.")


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
    cost = rng.choice([1, 2, 3])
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
               ("the number of minutes a bus runs late on a trip", "6.8", "4.5", "minutes", "trip")]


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
    ("Counting the heads in 20 tosses of a fair coin", "Yes", "Fixed number of independent trials, two outcomes, constant probability."),
    ("Counting how many of 15 randomly dialed households answer, when each answers with probability 0.3", "Yes",
     "Fixed number of independent trials with the same success probability."),
    ("Counting the tosses needed to get the first head", "No: the number of trials is not fixed", "A binomial setting has a fixed number of trials."),
    ("Counting the aces in 5 cards dealt from one deck without replacement", "No: the trials are not independent",
     "Each card dealt changes the probabilities for the next."),
    ("Recording the total shown when 10 dice are rolled", "No: each trial has more than two outcomes of interest", "A sum is not a count of successes."),
    ("Counting the free throws made in 12 attempts by a player who makes 80%, independently", "Yes", "Fixed n, independent trials, constant p."),
    ("Counting defective items among 8 chosen from a box of 10 without replacement", "No: the trials are not independent",
     "Sampling a large share of a small population without replacement breaks independence."),
    ("Counting the days until it next rains", "No: the number of trials is not fixed", "The count of trials is itself the random quantity."),
    ("Counting correct guesses on a 25-question true/false quiz answered at random", "Yes", "25 independent trials, each with probability 0.5."),
]


def bi_setting(rng, d):
    """Recognizing a binomial setting; mean and SD of a count."""
    if d == "easy":
        return pick(rng, BINOM_SETTINGS, "{x}. Is this a binomial setting?", sub="binomial", tags=["binomial"],
                    note="Check: fixed number of trials, independence, two outcomes, constant probability.")
    n, p = rng.choice([(20, 0.5), (50, 0.2), (100, 0.1), (25, 0.4), (40, 0.25), (80, 0.75), (36, 0.5)])
    if d == "medium":
        return nq(rng, f"X is binomial with n = {n} and p = {p}. What is the mean of X?", n * p,
                  [(n * p * (1 - p), "That is the variance."), (math.sqrt(n * p * (1 - p)), "That is the standard deviation."), (n * (1 - p), "Multiply n by p.")],
                  sub="binomial", tags=["binomial", "mean"], why=f"Mean = np = ({n})({p}) = {dec(n * p)}.")
    return nq(rng, f"X is binomial with n = {n} and p = {p}. What is the standard deviation of X?", math.sqrt(n * p * (1 - p)),
              [(n * p * (1 - p), "Take the square root."), (n * p, "That is the mean."), (math.sqrt(n * p), "Include the factor (1 − p).")],
              sub="binomial", tags=["binomial", "sd"], why=f"SD = √(np(1 − p)) = √({dec(n * p * (1 - p), 3)}) = {dec(math.sqrt(n * p * (1 - p)))}.")


def bi_prob(rng, d):
    """Binomial probabilities for small n."""
    n = rng.choice([3, 4, 5])
    p = rng.choice([0.2, 0.25, 0.4, 0.5, 0.6])
    b = lambda k: math.comb(n, k) * p ** k * (1 - p) ** (n - k)
    if d == "easy":
        return nq(rng, f"A spinner lands on red with probability {p}. In {n} independent spins, what is the probability that it "
                       f"lands on red every time?", p ** n,
                  [(p * n, "Multiply the probabilities."), ((1 - p) ** n, "That is the probability of no reds."), (p, "Include every spin.")],
                  places=4, sub="binomial", tags=["binomial"], why=f"({p})^{n} = {dec(p ** n, 4)}.")
    if d == "medium":
        k = rng.randint(1, n - 1)
        return nq(rng, f"X is binomial with n = {n} and p = {p}. What is P(X = {k})?", b(k),
                  [(p ** k * (1 - p) ** (n - k), f"Multiply by the number of ways to place the successes, C({n},{k}) = {math.comb(n, k)}."),
                   (math.comb(n, k) * p ** k, "Include the failures."), (k / n, "Use the binomial formula.")],
                  places=4, sub="binomial", tags=["binomial"],
                  why=f"C({n},{k})({p})^{k}({dec(1 - p)})^{n - k} = {math.comb(n, k)} × {dec(p ** k * (1 - p) ** (n - k), 5)} = {dec(b(k), 4)}.")
    return nq(rng, f"X is binomial with n = {n} and p = {p}. What is P(X ≥ 1)?", 1 - b(0),
              [(b(1), "That is P(X = 1) only."), (b(0), "That is P(X = 0)."), (n * p if n * p < 1 else p, "Use the complement of no successes.")],
              places=4, sub="binomial", tags=["binomial", "at_least_one"], why=f"1 − P(X = 0) = 1 − ({dec(1 - p)})^{n} = {dec(1 - b(0), 4)}.")


def bi_normal(rng, d):
    """Shape of a binomial distribution and the large-counts check."""
    n, p = rng.choice([(100, 0.5), (200, 0.1), (50, 0.04), (30, 0.1), (400, 0.02), (60, 0.5), (500, 0.3), (20, 0.5), (1000, 0.005)])
    ok = n * p >= 10 and n * (1 - p) >= 10
    if d == "easy":
        return nq(rng, f"In a binomial setting with n = {n} and p = {p}, what is the expected number of failures?", n * (1 - p),
                  [(n * p, "That is the expected number of successes."), (n, "Multiply by 1 − p.")], sub="binomial", tags=["binomial", "large_counts"],
                  why=f"n(1 − p) = ({n})({dec(1 - p, 3)}) = {dec(n * (1 - p))}.")
    right = ("Yes: np and n(1 − p) are both at least 10" if ok else "No: np and n(1 − p) are not both at least 10")
    if d == "medium":
        return text(rng, f"X is binomial with n = {n} and p = {p}. Can the distribution of X be treated as approximately normal?",
                    right, [("No: np and n(1 − p) are not both at least 10" if ok else "Yes: np and n(1 − p) are both at least 10", "Compute both counts."),
                            ("Yes: n is at least 30", "For counts and proportions the check is on np and n(1 − p)."),
                            ("No: a binomial distribution is never approximately normal", "It is when both expected counts are large.")],
                    sub="binomial", tags=T + ["binomial", "large_counts"],
                    why=f"np = {dec(n * p)} and n(1 − p) = {dec(n * (1 - p))}.")
    shape = ("approximately symmetric" if ok or p == 0.5 else "skewed right" if p < 0.5 else "skewed left")
    return text(rng, f"X is binomial with n = {n} and p = {p}. Which best describes the shape of its distribution?",
                cap_first(shape), [(cap_first(s), "Compare p with 0.5 and check the expected counts.") for s in
                                   ("approximately symmetric", "skewed right", "skewed left", "uniform") if s != shape],
                sub="binomial", tags=T + ["binomial", "shape"],
                why=f"np = {dec(n * p)}, n(1 − p) = {dec(n * (1 - p))}. With p {'equal to' if p == 0.5 else 'below' if p < 0.5 else 'above'} 0.5 "
                    f"the distribution is {shape}.")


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


def sm_concepts(rng, d):
    """Parameters, statistics, bias and variability."""
    if d == "easy":
        value, what, kind = rng.choice([
            ("In a poll of 800 voters, 54% favor a measure", "54%", "A statistic"), ("The mean height of all students at a school is 165 cm", "165 cm", "A parameter"),
            ("A sample of 40 batteries lasts 9.2 hours on average", "9.2 hours", "A statistic"), ("Of all the cars a plant made last year, 2% needed repair", "2%", "A parameter"),
            ("A random sample of 50 trees has a mean diameter of 31 cm", "31 cm", "A statistic"), ("The census found that 61% of all households own a pet", "61%", "A parameter")])
        return text(rng, f"{value}. Is the value {what} a parameter or a statistic?", kind,
                    [("A parameter" if kind == "A statistic" else "A statistic", "Ask whether it describes the whole population or a sample."),
                     ("A random variable", "The stated value is a fixed number."), ("A standard error", "It is a mean or a proportion.")],
                    sub="sampling_distributions", tags=T + ["parameter_statistic"],
                    why="A parameter describes a population; a statistic describes a sample.")
    if d == "medium":
        return pick(rng, BIAS_STATS, "{x}, is biased or unbiased?", sub="sampling_distributions", tags=["bias"],
                    note="An estimator is unbiased when its sampling distribution is centered at the parameter.",
                    labels=["Unbiased", "Biased: it tends to be too low", "Biased: it tends to be too high", "Biased: its direction depends on the sample size"])
    q, a, why, wrong = rng.choice([
        ("A researcher quadruples the size of a random sample. What happens to the sampling distribution of the sample mean?",
         "Its center stays the same and its standard deviation is halved", "SD = σ/√n: four times the sample size halves it. The mean stays at μ.",
         ["Its center and its standard deviation are both halved", "Its center stays the same and its standard deviation is divided by 4", "Its bias is reduced"]),
        ("What does the sampling distribution of a sample proportion describe?",
         "The values the sample proportion takes over all possible samples of the same size",
         "A sampling distribution is the distribution of a statistic across repeated samples.",
         ["The values of the variable for the individuals in one sample", "The values of the variable for every individual in the population",
          "The proportion of samples that are biased"]),
        ("A poll of 400 people and a poll of 1,600 people are taken from the same population by the same method. How do their sample proportions compare?",
         "Both are unbiased, and the larger poll's proportion varies half as much",
         "Sample size affects variability, not bias: √(p(1 − p)/n) is halved when n is multiplied by 4.",
         ["The larger poll is less biased, with the same variability", "The larger poll's proportion varies one-quarter as much",
          "They have the same variability, because the population is the same"]),
        ("A population is 2 million people and another is 200 million. Random samples of 1,000 are taken from each. How does the variability of the two sample proportions compare, if the true proportions are equal?",
         "It is about the same, because variability depends on the sample size, not the population size",
         "When the sample is a small fraction of the population, the standard deviation depends only on p and n.",
         ["The sample from the larger population varies much more", "The sample from the smaller population varies much more",
          "It cannot be compared without a census"]),
        ("A statistic is used to estimate a parameter. What does it mean to say the statistic has low variability but high bias?",
         "Its values from different samples are close together but centered away from the parameter",
         "Bias is about where the sampling distribution is centered; variability is about how spread out it is.",
         ["Its values are spread out but centered on the parameter", "Its values are close together and centered on the parameter",
          "Its values change with the size of the population"]),
        ("Individual test scores have standard deviation 10. Which is more likely: one randomly chosen score more than 5 points above the mean, or the mean of 25 randomly chosen scores more than 5 points above the mean?",
         "The single score, because means of samples vary less than individuals",
         "The mean of 25 scores has standard deviation 10/√25 = 2, so 5 points is 2.5 standard deviations away; for one score it is only 0.5.",
         ["The sample mean, because it uses more data", "They are equally likely, because the population is the same",
          "It cannot be determined without the population mean"])])
    return text(rng, q, a, [(w, "Separate the center (bias) of a sampling distribution from its spread (variability).") for w in wrong],
                sub="sampling_distributions", tags=T + ["variability"], why=why)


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
    base = f"In a random sample of {n} adults, {dec(ph * n, 0)} support a proposal. "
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


def ci_interpret(rng, d):
    """What a confidence interval and a confidence level mean."""
    lo = rng.choice([0.31, 0.42, 0.55, 0.18, 0.63])
    hi = round(lo + rng.choice([0.06, 0.08, 0.1]), 2)
    conf = rng.choice([90, 95, 99])
    thing = rng.choice(["voters in a city who favor a new park", "students at a university who commute", "adults in a state who exercise daily"])
    if d == "easy":
        return nq(rng, f"A confidence interval for a proportion is {lo} to {hi}. What is the margin of error?", (hi - lo) / 2,
                  [(hi - lo, "That is the width; the margin is half of it."), ((hi + lo) / 2, "That is the point estimate.")],
                  places=3, sub="confidence_intervals", tags=["margin_of_error"], why=f"({hi} − {lo})/2 = {dec((hi - lo) / 2, 3)}.")
    if d == "medium":
        return text(rng, f"A {conf}% confidence interval for the proportion of {thing} is {lo} to {hi}. Which is a correct interpretation?",
                    f"We are {conf}% confident that the true proportion of all {thing} is between {lo} and {hi}",
                    [(f"{conf}% of all {thing.split(' who ')[0]} are between {lo} and {hi}", "The interval is about a proportion, not about individuals."),
                     (f"There is a {conf}% probability that the sample proportion is between {lo} and {hi}", "The sample proportion is known and is at the center."),
                     (f"{conf}% of all samples will give a proportion between {lo} and {hi}", "Other samples give other intervals.")],
                    sub="confidence_intervals", tags=T + ["interpretation"],
                    why="The interval estimates the population proportion; the confidence is in the method that produced it.")
    change, effect, why = rng.choice([
        ("the confidence level is raised with the same data", "The interval becomes wider", "More confidence needs a larger critical value."),
        ("the sample size is increased, with the same sample proportion and confidence level", "The interval becomes narrower", "The standard error shrinks as n grows."),
        ("the confidence level is lowered with the same data", "The interval becomes narrower", "A smaller critical value gives a smaller margin."),
        ("the sample size is cut to a quarter, with the same sample proportion and confidence level", "The interval becomes twice as wide", "The standard error doubles when n is divided by 4.")])
    return text(rng, f"What happens to a confidence interval for a proportion if {change}?", effect,
                [(o, "Think about the critical value and the standard error.") for o in
                 ("The interval becomes wider", "The interval becomes narrower", "The interval becomes twice as wide", "The interval does not change",
                  "The center of the interval moves") if o != effect][:4],
                sub="confidence_intervals", tags=T + ["margin_of_error"], why=why)


def ci_size(rng, d):
    """Conditions and sample size for a proportion interval."""
    if d == "easy":
        n, ph = rng.choice([(40, 0.1), (200, 0.3), (50, 0.9), (500, 0.04), (30, 0.5), (1000, 0.02), (25, 0.2)])
        ok = n * ph >= 10 and n * (1 - ph) >= 10
        return text(rng, f"A random sample of {n} has a sample proportion of {ph}. Is the large-counts condition for a z interval met?",
                    (f"Yes: there are {dec(n * ph, 0)} successes and {dec(n * (1 - ph), 0)} failures" if ok else
                     f"No: there are {dec(n * ph, 0)} successes and {dec(n * (1 - ph), 0)} failures"),
                    [((f"No: there are {dec(n * ph, 0)} successes and {dec(n * (1 - ph), 0)} failures" if ok else
                       f"Yes: there are {dec(n * ph, 0)} successes and {dec(n * (1 - ph), 0)} failures"), "Both counts must be at least 10."),
                     (f"Yes: the sample size is {n}" if n >= 30 else f"No: the sample size is only {n}", "The check is on the counts of successes and failures."),
                     ("It cannot be checked without the population size", "The counts come from the sample.")],
                    sub="confidence_intervals", tags=T + ["conditions"], why="Both the number of successes and the number of failures must be at least 10.")
    me = rng.choice([0.02, 0.04, 0.05, 0.1])
    z = 1.96 if d == "hard" else 2
    n = math.ceil(z * z * 0.25 / (me * me))
    return nq(rng, f"A pollster wants a margin of error of at most {me} at 95% confidence, using p̂ = 0.5 to be safe "
                   f"(z* = {z}). What is the smallest sample size that works?", n,
              [(math.ceil(z * 0.5 / me), "Square the ratio z*/ME."), (math.ceil(z * z * 0.25 / me), "Square the margin of error too."),
               (math.ceil(0.25 / (me * me)), "Include z*².")],
              places=0, sub="confidence_intervals", tags=["sample_size"],
              why=f"n ≥ (z*)²(0.5)(0.5)/ME² = ({z})²(0.25)/({me})² = {dec(z * z * 0.25 / (me * me), 2)}, so round up to {n}.")


def tp_stat(rng, d):
    """Hypotheses and the test statistic for one proportion."""
    p0, n = rng.choice([(0.5, 100), (0.5, 400), (0.2, 400), (0.4, 600), (0.25, 300), (0.1, 900), (0.8, 400)])
    se0 = math.sqrt(p0 * (1 - p0) / n)
    z = rng.choice([-2.5, -2, -1.5, 1, 1.5, 2, 2.5])
    ph = p0 + z * se0
    claim = rng.choice(["more than", "fewer than", "a different proportion from"])
    alt = {"more than": f"p > {p0}", "fewer than": f"p < {p0}", "a different proportion from": f"p ≠ {p0}"}[claim]
    if d == "easy":
        return text(rng, f"A company claims {dec(p0 * 100, 0)}% of its customers are satisfied. A researcher suspects that "
                         f"{claim} {dec(p0 * 100, 0)}% are. Which hypotheses should be tested?", f"H₀: p = {p0}; Hₐ: {alt}",
                    [(f"H₀: {alt}; Hₐ: p = {p0}", "The null hypothesis states equality."),
                     (f"H₀: p̂ = {p0}; Hₐ: p̂ {alt[2]} {p0}", "Hypotheses are about the population parameter p, not the sample statistic."),
                     (f"H₀: p = {p0}; Hₐ: {'p < ' + str(p0) if claim == 'more than' else 'p > ' + str(p0)}", "Match the alternative to the researcher's suspicion.")],
                    sub="significance_tests", tags=T + ["hypotheses"], why="The null states the claimed value; the alternative states what the researcher suspects.")
    if d == "medium":
        return nq(rng, f"To test H₀: p = {p0}, a random sample of {n} gives p̂ = {dec(ph, 4)}. What is the z test statistic?", z,
                  [(-z, "Subtract the hypothesized value from the sample proportion."), ((ph - p0) / math.sqrt(ph * (1 - ph) / n), "Use p₀ in the standard error for a test."),
                   (ph - p0, "Divide by the standard error.")],
                  sub="significance_tests", tags=["test_statistic"],
                  why=f"z = (p̂ − p₀)/√(p₀(1 − p₀)/n) = ({dec(ph, 4)} − {p0})/{dec(se0, 4)} = {dec(z)}.")
    return nq(rng, f"To test H₀: p = {p0}, a random sample of {n} is taken. What is the standard deviation of p̂ used in the test "
                   f"statistic?", se0, [(math.sqrt(ph * (1 - ph) / n), "A test uses the hypothesized p₀, not p̂."), (p0 * (1 - p0) / n, "Take the square root."),
                                        (math.sqrt(n * p0 * (1 - p0)), "That is the SD of the count.")],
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
                 (f"The observed result would occur in {dec(pval * 100, 1)}% of all samples, whatever the truth", "It is computed assuming H₀ is true.")],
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


def tp_errors(rng, d):
    """Type I and Type II errors, significance level and power."""
    if d != "hard":
        items = ERRORS if d == "medium" else [e for e in ERRORS if "correct" not in e[1]]
        return pick(rng, items, "{x}. What has occurred?", sub="significance_tests", tags=["errors"],
                    note="Type I: rejecting a true H₀. Type II: failing to reject a false H₀.",
                    labels=["A Type I error", "A Type II error", "A correct decision", "A sampling bias"])
    q, a, why, wrong = rng.choice([
        ("What is the probability of a Type I error when H₀ is true?", "The significance level, α", "α is the chance of rejecting a true null.",
         ["The P-value", "The power of the test", "1 − α"]),
        ("What is the power of a test?", "The probability of rejecting H₀ when a particular alternative is true", "Power = 1 − P(Type II error).",
         ["The probability of rejecting H₀ when H₀ is true", "The probability that H₀ is true", "The significance level, α"]),
        ("Which change increases the power of a test, with everything else the same?", "Increasing the sample size", "A larger sample makes a real effect easier to detect.",
         ["Decreasing the significance level", "Using a smaller sample", "Decreasing the true effect size"]),
        ("If the significance level is lowered from 0.05 to 0.01 with the same data, what happens?", "A Type I error becomes less likely and a Type II error more likely",
         "Demanding stronger evidence protects against false alarms at the cost of missing real effects.",
         ["Both kinds of error become less likely", "A Type I error becomes more likely and a Type II error less likely", "Neither probability changes"])])
    return text(rng, q, a, [(w, "Review the definitions of α, Type II error and power.") for w in wrong],
                sub="significance_tests", tags=T + ["errors", "power"], why=why)


def p2_interval(rng, d):
    """Two-proportion estimates."""
    n1, n2 = rng.choice([(100, 100), (200, 200), (400, 400), (150, 250), (500, 500)])
    p1, p2 = rng.choice([(0.6, 0.5), (0.4, 0.3), (0.5, 0.4), (0.3, 0.2), (0.7, 0.5), (0.45, 0.4)])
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
                 ("The two population proportions are equal", "An interval cannot prove equality."),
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
    i, j = rng.randrange(2), rng.randrange(3)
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
             ("The six cells of the table have equal expected counts", "Expected counts follow the row and column totals; they need not be equal."),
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
                [(f"Given these data, the probability that {a} and {b} are independent in the population is {dec(p, 3)}", "A P-value is computed assuming the null hypothesis; it is not the chance that it is true."),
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
        return text(rng, base + "Which hypotheses test whether the treatment has a higher improvement rate?", "H₀: p₁ = p₂; Hₐ: p₁ > p₂",
                    [("H₀: p₁ > p₂; Hₐ: p₁ = p₂", "The null hypothesis is the statement of no difference."),
                     ("H₀: p̂₁ = p̂₂; Hₐ: p̂₁ > p̂₂", "Hypotheses are about population parameters."), ("H₀: p₁ = p₂; Hₐ: p₁ < p₂", "Match the alternative to the question.")],
                    sub="two_proportions", tags=T + ["hypotheses"], why="No difference is the null; the suspected improvement is the alternative.")
    if d == "medium":
        return nq(rng, base + "What is the pooled (combined) sample proportion used in the test?", pc,
                  [(x1 / n, "Combine both groups."), ((x1 - x2) / n, "That is the difference."), ((x1 + x2) / n, "Divide by the total number of subjects.")],
                  places=3, sub="two_proportions", tags=["pooled"], why=f"({x1} + {x2})/({n} + {n}) = {dec(pc, 3)}.")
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
        ("the proportions of smokers in two cities, from separate random samples", "A two-sample z procedure for a difference in proportions", "Two independent samples and a categorical variable."),
        ("the mean reaction time before and after caffeine, measured on the same people", "A paired t procedure for a mean difference", "Paired quantitative data."),
        ("the mean salaries of graduates of two colleges, from separate random samples", "A two-sample t procedure for a difference in means", "Two independent samples and a quantitative variable."),
        ("the proportion of voters who favor a candidate, from one random sample", "A one-sample z procedure for a proportion", "One sample and a categorical variable."),
        ("the mean weight of apples from one orchard, from one random sample", "A one-sample t procedure for a mean", "One sample and a quantitative variable.")])
    opts = ["A two-sample z procedure for a difference in proportions", "A paired t procedure for a mean difference",
            "A two-sample t procedure for a difference in means", "A one-sample z procedure for a proportion", "A one-sample t procedure for a mean"]
    wrong = [o for o in opts if o != proc]
    rng.shuffle(wrong)
    return text(rng, f"A researcher wants to compare or estimate {setting}. Which inference procedure is appropriate?", proc,
                [(w, "Decide: proportions or means? One sample, two samples or pairs?") for w in wrong[:3]],
                sub="choosing_procedures", tags=T + ["procedure"], why=why)


# --------------------------------------------------------------------------- Unit 4: means

TSTAR = {8: 2.306, 15: 2.131, 24: 2.064, 35: 2.030, 48: 2.011, 63: 1.998, 99: 1.984}


def _mean(rng):
    n = rng.choice([9, 16, 25, 36, 49, 64, 100])
    return n, rng.choice([50, 72, 120, 15.5, 8.2]), rng.choice([3, 6, 9, 12, 2.4])


def tm_interval(rng, d):
    """One-sample t interval for a mean."""
    n, xbar, s = _mean(rng)
    se, t = s / math.sqrt(n), TSTAR[n - 1]
    base = f"A random sample of {n} items has mean {xbar} and standard deviation {s}. "
    if d == "easy":
        return nq(rng, base + "What is the standard error of the sample mean?", se,
                  [(s, "Divide by the square root of the sample size."), (s / n, "Divide by √n, not n."), (s / math.sqrt(n - 1), "Use √n.")],
                  places=3, sub="t_intervals", tags=["standard_error"], why=f"s/√n = {s}/√{n} = {dec(se, 3)}.")
    if d == "medium":
        return nq(rng, base + f"What is the margin of error of a 95% confidence interval for the population mean? (t* = {t} for {n - 1} degrees of freedom)",
                  t * se, [(se, "Multiply by t*."), (t * s, "Use the standard error, s/√n."), (1.96 * se, "Use the t critical value given.")],
                  places=3, sub="t_intervals", tags=["margin_of_error"], why=f"t*·s/√n = ({t})({dec(se, 3)}) = {dec(t * se, 3)}.")
    me = t * se
    return text(rng, base + f"Which is the 95% confidence interval for the population mean? (t* = {t})", f"{dec(xbar - me, 2)} to {dec(xbar + me, 2)}",
                [(f"{dec(xbar - se, 2)} to {dec(xbar + se, 2)}", "Multiply the standard error by t*."),
                 (f"{dec(xbar - t * s, 2)} to {dec(xbar + t * s, 2)}", "Use the standard error s/√n, not s."),
                 (f"{dec(xbar - 2 * me, 2)} to {dec(xbar + 2 * me, 2)}", "Add and subtract one margin of error.")],
                sub="t_intervals", tags=T + ["interval"],
                why=f"Margin of error: t*·SE = ({t})({dec(se, 3)}) = {dec(me, 3)}. The interval is {xbar} ± {dec(me, 2)}.")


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
    q, a, why, wrong = rng.choice([
        ("Why is a t distribution, not the standard normal distribution, used for inference about a mean when σ is unknown?",
         "Estimating σ with the sample standard deviation adds variability, which the heavier tails of t account for",
         "Replacing σ with s introduces extra uncertainty; t distributions have heavier tails.",
         ["The sample mean is a biased estimator", "The population is never normal", "The t distribution has a smaller spread than the normal"]),
        ("How does a t distribution change as its degrees of freedom increase?", "It becomes closer to the standard normal distribution",
         "With more data, s estimates σ better, so the extra tail area shrinks.",
         ["Its tails become heavier", "Its center moves to the right", "It becomes more skewed"]),
        ("For the same confidence level, how does the critical value t* with 9 degrees of freedom compare with z*?", "t* is larger than z*",
         "Heavier tails push the critical value outward, widening the interval.", ["t* is smaller than z*", "They are equal", "t* is negative while z* is positive"]),
        ("A sample of 12 measurements comes from a population known to be normally distributed. Which statement is correct?",
         "A t procedure is appropriate even though the sample is small", "When the population is normal, t procedures are valid for any sample size.",
         ["No procedure is valid with fewer than 30 observations", "A z procedure must be used because the population is normal", "The central limit theorem is required"]),
        ("Which condition is most important for a t interval to estimate a population mean without bias?", "The data come from a random sample of the population",
         "Without random selection, no formula can correct a biased sample.", ["The sample has more than 100 observations", "The sample standard deviation is small",
                                                                                 "The sample mean is a whole number"]),
        ("Two samples from the same population have sizes 10 and 40. Other things equal, which gives the wider 95% t interval, and why?",
         "The sample of 10, because its standard error and its critical value are both larger", "A smaller n raises s/√n and also raises t*.",
         ["The sample of 40, because it has more data", "They are the same width, because the confidence level is the same", "The sample of 10, only because t* is larger"])])
    return text(rng, q, a, [(w, "Review how t procedures work.") for w in wrong], sub="t_procedures", tags=T + ["t_distribution"], why=why)


def tm_width(rng, d):
    """What makes an interval for a mean wider or narrower."""
    n, xbar, s = _mean(rng)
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
    n, _, s = _mean(rng)
    mu0 = rng.choice([50, 100, 12, 30])
    t = rng.choice([-2.5, -2, -1.5, 1.5, 2, 2.5, 3])
    xbar = mu0 + t * s / math.sqrt(n)
    if d == "easy":
        return text(rng, f"A label says a bag contains {mu0} g on average. An inspector suspects the true mean is less. Which hypotheses apply?",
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


def tt_two(rng, d):
    """Two-sample t procedures."""
    n1, n2 = rng.choice([(25, 25), (36, 64), (16, 16), (100, 100), (49, 49)])
    x1, x2 = rng.choice([(52, 48), (75, 70), (12.5, 11), (130, 124)])
    s1, s2 = rng.choice([(6, 8), (5, 5), (3, 4), (10, 12)])
    se = math.sqrt(s1 * s1 / n1 + s2 * s2 / n2)
    base = (f"Two independent random samples: group 1 has n = {n1}, mean {x1}, SD {s1}; group 2 has n = {n2}, mean {x2}, SD {s2}. ")
    if d == "easy":
        return nq(rng, base + "What is the point estimate of μ₁ − μ₂?", x1 - x2,
                  [(x2 - x1, "Subtract in the stated order."), ((x1 + x2) / 2, "Take the difference of the sample means.")],
                  sub="two_means", tags=["difference"], why=f"{x1} − {x2} = {dec(x1 - x2)}.")
    if d == "medium":
        return nq(rng, base + "What is the standard error of the difference in sample means?", se,
                  [(s1 / math.sqrt(n1) + s2 / math.sqrt(n2), "Add the variances of the two means, then take one square root."),
                   (math.sqrt(s1 * s1 + s2 * s2), "Divide each variance by its sample size."), (se * se, "Take the square root.")],
                  places=3, sub="two_means", tags=["standard_error"], why=f"√({s1}²/{n1} + {s2}²/{n2}) = {dec(se, 3)}.")
    return nq(rng, base + f"The standard error of the difference is {dec(se, 3)}. What is the t statistic for testing H₀: μ₁ = μ₂?",
              (x1 - x2) / se, [(x1 - x2, "Divide by the standard error."), ((x1 - x2) * se, "Divide, do not multiply."), ((x1 - x2) / (s1 + s2), "Use the standard error of the difference.")],
              sub="two_means", tags=["test_statistic"], why=f"t = ({x1} − {x2})/{dec(se, 3)} = {dec((x1 - x2) / se)}.")


def tt_conclude(rng, d):
    """Conclusions and scope of inference for tests about means."""
    if d == "easy":
        return tp_conclude(rng, "easy")
    if d == "medium":
        t, df = rng.choice([(2.4, 20), (0.8, 15), (3.1, 40), (1.2, 30), (2.9, 12)])
        big = t > 2.1
        return text(rng, f"A two-sided t test has t = {t} with {df} degrees of freedom. For this df, values beyond about ±2.1 give "
                         f"P < 0.05. What is the conclusion at α = 0.05?",
                    "Reject H₀: the sample mean is significantly different from the hypothesized value" if big else
                    "Fail to reject H₀: the difference could plausibly be due to chance",
                    [("Fail to reject H₀: the difference could plausibly be due to chance" if big else
                      "Reject H₀: the sample mean is significantly different from the hypothesized value", "Compare |t| with the critical value."),
                     ("Accept H₀ as proved", "A test cannot prove H₀."), ("The test is invalid because t is positive", "The sign only shows direction.")],
                    sub="t_tests", tags=T + ["conclusion"], why=f"|t| = {t} is {'beyond' if big else 'inside'} ±2.1.")
    design, cause, pop = rng.choice([
        ("Volunteers were randomly assigned to two diets", True, False), ("Random samples of two existing groups were compared", False, True),
        ("A random sample of patients was randomly assigned to two treatments", True, True), ("Students who chose tutoring were compared with those who did not", False, False)])
    right = (("A causal conclusion is justified" if cause else "A causal conclusion is not justified") +
             (", and it can be generalized to the population sampled" if pop else ", and it applies only to subjects like those studied"))
    wrong = [("A causal conclusion is not justified" if cause else "A causal conclusion is justified") +
             (", and it can be generalized to the population sampled" if pop else ", and it applies only to subjects like those studied"),
             ("A causal conclusion is justified" if cause else "A causal conclusion is not justified") +
             (", and it applies only to subjects like those studied" if pop else ", and it can be generalized to the population sampled"),
             "No conclusion of any kind can be drawn"]
    return text(rng, f"{design}, and the difference in means was statistically significant. What can be concluded?", right,
                [(w, "Random assignment supports causation; random sampling supports generalizing.") for w in wrong],
                sub="t_tests", tags=T + ["scope_of_inference"], why="Random assignment allows cause-and-effect conclusions; random selection allows generalizing to the population.")


# --------------------------------------------------------------------------- Unit 5: regression

CORR = [
    ("Hours studied and exam score, for students in one class", "Positive", "More study tends to go with higher scores."),
    ("The age of a used car and its resale price", "Negative", "Older cars tend to sell for less."),
    ("A person's height and the last digit of their phone number", "Close to zero", "The two have nothing to do with each other."),
    ("Outdoor temperature and a home's heating bill", "Negative", "Warmer weather means less heating."),
    ("The number of pages in a book and its weight", "Positive", "Longer books tend to weigh more."),
    ("Altitude and air pressure", "Negative", "Pressure falls as altitude rises."),
    ("Adults' shoe size and their income", "Close to zero", "There is no reason for these to be related."),
    ("The speed of a car and its stopping distance", "Positive", "Faster cars need more distance to stop."),
    ("Hours of television watched per day and hours spent on other activities", "Negative", "Time spent on one leaves less for the others."),
    ("The diameter of a tree and its height", "Positive", "Larger trees tend to be both wider and taller."),
]


def rc_direction(rng, d):
    """Direction and strength of association; properties of r."""
    if d == "easy":
        return pick(rng, CORR, "{x}. What sign would you expect for the correlation between these two variables?", sub="correlation",
                    tags=["correlation"], note="Ask whether one variable tends to rise or fall as the other rises.",
                    labels=["Positive", "Negative", "Close to zero", "Greater than 1"])
    if d == "medium":
        rs = rng.sample([-0.95, -0.7, -0.3, 0.1, 0.45, 0.8, 0.9], 4)
        best = max(rs, key=abs)
        return text(rng, "Which correlation indicates the strongest linear relationship? " + ", ".join(dec(r) for r in rs),
                    dec(best), [(dec(r), "Strength depends on how close r is to 1 or −1, not on its sign.") for r in rs if r != best],
                    sub="correlation", tags=T + ["correlation", "strength"], why=f"|{dec(best)}| is the largest, so it shows the strongest linear relationship.")
    q, a, why, wrong = rng.choice([
        ("The heights of a group of people are converted from inches to centimeters. What happens to the correlation between height and weight?",
         "It does not change", "r has no units and is unaffected by changes of scale.", ["It is multiplied by 2.54", "It is divided by 2.54", "It changes sign"]),
        ("Two variables have a correlation of r = 0. Which statement must be true?", "There is no linear relationship between them",
         "r measures only linear association; a curved relationship is still possible.", ["There is no relationship of any kind", "One variable causes the other", "The data contain an error"]),
        ("A study finds r = 0.9 between ice cream sales and drownings. What is the best conclusion?",
         "The two are strongly associated, possibly because both rise in hot weather", "Correlation does not show causation; a third variable may drive both.",
         ["Ice cream causes drowning", "Drownings cause ice cream sales", "The correlation must be a mistake"]),
        ("If the explanatory and response variables are swapped, what happens to r?", "It stays the same", "r treats the two variables symmetrically.",
         ["It changes sign", "It becomes 1/r", "It becomes r²"])])
    return text(rng, q, a, [(w, "Recall the properties of the correlation coefficient.") for w in wrong], sub="correlation", tags=T + ["correlation", "properties"], why=why)


def rc_r2(rng, d):
    """r and r²."""
    r = rng.choice([0.5, 0.6, 0.7, 0.8, 0.9, -0.5, -0.6, -0.8, -0.9])
    if d == "easy":
        return nq(rng, f"The correlation between two variables is r = {r}. What is r²?", r * r,
                  [(abs(r), "Square the correlation."), (2 * abs(r) if 2 * abs(r) != r * r else 0.1, "Square, do not double."), (-r * r, "A square is not negative.")],
                  sub="r_squared", tags=["r_squared"], why=f"({r})² = {dec(r * r)}.")
    if d == "medium":
        return text(rng, f"A least-squares regression of sales on advertising has r² = {dec(r * r)}. Which interpretation is correct?",
                    f"About {dec(r * r * 100, 0)}% of the variation in sales is accounted for by the linear relationship with advertising",
                    [(f"About {dec(r * r * 100, 0)}% of the data points lie on the line", "r² is about variation explained, not points on the line."),
                     (f"Sales rise by {dec(r * r, 2)} for each unit of advertising", "That would be the slope."),
                     (f"The correlation is {dec(r * r)}", "The correlation is the square root of r², with the sign of the slope.")],
                    sub="r_squared", tags=T + ["r_squared", "interpretation"], why="r² is the proportion of variation in the response explained by the linear model.")
    neg = r < 0
    return nq(rng, f"A least-squares line has a {'negative' if neg else 'positive'} slope and r² = {dec(r * r)}. What is the correlation r?", r,
              [(-r, "r has the same sign as the slope."), (r * r, "Take the square root."), (-(r * r) if neg else r * r / 2, "Take the square root and attach the slope's sign.")],
              sub="r_squared", tags=["r_squared", "correlation"], why=f"r = {'−' if neg else ''}√{dec(r * r)} = {dec(r)}, matching the sign of the slope.")


def rc_plot(rng, d):
    """Describing a scatterplot."""
    if d == "hard":
        q, a, why, wrong = rng.choice([
            ("A scatterplot shows a strong curved pattern, yet the correlation is close to 0. How can both be true?",
             "The correlation measures only linear association", "A curve that rises and then falls can have r near 0.",
             ["The correlation was calculated incorrectly", "A strong pattern always gives r near 1", "The variables must be categorical"]),
            ("Data for many cities show that cities with more police officers have more crime. What is the most reasonable explanation?",
             "A third variable, city size, increases both", "Larger cities have more officers and more crime; the association is not causal.",
             ["Police officers cause crime", "The correlation must be negative", "The data must be from a biased sample"]),
            ("A scatterplot of salary against years of experience shows two separate clusters, one for each of two job types. What should an analyst do first?",
             "Examine the relationship within each job type separately", "Combining distinct groups can create or hide an association.",
             ["Report the overall correlation only", "Delete the smaller cluster", "Swap the explanatory and response variables"]),
            ("The correlation between height in inches and weight in pounds for a group is 0.7. What is the correlation between height in centimeters and weight in kilograms?",
             "0.7", "Changing units does not change r.", ["0.7 × 2.54", "0.7 ÷ 2.2", "It cannot be determined"]),
            ("A newspaper reports that 'the correlation between gender and income is 0.4'. What is wrong with this statement?",
             "Correlation requires two quantitative variables, and gender is categorical", "r is defined only for quantitative variables.",
             ["A correlation cannot be as large as 0.4", "Income cannot be a response variable", "Nothing is wrong with it"])])
        return text(rng, q, a, [(w, "Recall what correlation does and does not measure.") for w in wrong], sub="scatterplots", tags=T + ["scatterplot"], why=why)
    q, a, why, wrong = rng.choice([
        ("A scatterplot shows points falling close to a line that rises from left to right. How should the association be described?",
         "Positive, linear and strong", "Tight clustering around a rising line.", ["Negative, linear and strong", "Positive, nonlinear and weak", "No association"]),
        ("A scatterplot shows a loose cloud of points drifting downward from left to right. How should the association be described?",
         "Negative, roughly linear and weak", "The trend is downward but the points are widely scattered.", ["Positive, linear and weak", "Negative, linear and strong", "No association"]),
        ("A scatterplot shows points that rise steeply and then level off in a curve. How should the association be described?",
         "Positive and nonlinear", "The pattern is curved, not straight.", ["Positive and linear", "Negative and linear", "No association"]),
        ("In a study of whether fertilizer amount affects crop yield, which variable goes on the horizontal axis of a scatterplot?",
         "Fertilizer amount, the explanatory variable", "The explanatory variable is plotted on the x-axis.", ["Crop yield, the response variable", "Either one: it makes no difference to the regression line", "Time"]),
        ("One point in a scatterplot lies far from the pattern of the other points. What is it called?",
         "An unusual point that should be investigated, not automatically deleted", "Unusual observations may be errors or real, important cases.",
         ["A lurking variable", "A residual plot", "A parameter"]),
        ("A scatterplot of weight against height for adults shows a clear upward trend. What is the response variable?", "Weight",
         "The response is the variable being explained or predicted.", ["Height", "The slope", "The correlation"])])
    return text(rng, q, a, [(w, "Describe direction, form and strength, and identify the roles of the variables.") for w in wrong],
                sub="scatterplots", tags=T + ["scatterplot"], why=why)


CONTEXTS = [("hours studied", "exam score", "points", "hour", 40, 5, (2, 9)), ("advertising (thousands of dollars)", "weekly sales", "units", "thousand dollars", 120, 15, (2, 10)),
            ("age (years)", "height of a tree", "feet", "year", 3, 1.5, (2, 20)), ("temperature (°C)", "ice cream cones sold", "cones", "degree", 20, 8, (15, 35)),
            ("distance (miles)", "taxi fare", "dollars", "mile", 3, 2.5, (1, 12)), ("engine size (liters)", "fuel used per 100 km", "liters", "liter", 4, 2, (1, 5))]


def rg_predict(rng, d):
    """Predictions and residuals from a least-squares line."""
    xname, yname, unit, per, a, b, (lo, hi) = rng.choice(CONTEXTS)
    x = rng.randint(lo, hi)
    yhat = a + b * x
    eq = f"predicted {yname} = {a} + {b}({xname.split(' (')[0]})"
    if d == "easy":
        return nq(rng, f"A least-squares line is {eq}. What is the predicted {yname} when {xname.split(' (')[0]} is {x}?", yhat,
                  [(a + b, "Multiply the slope by the x-value."), (b * x, "Add the intercept."), ((a + b) * x, "Multiply only the slope by x.")],
                  sub="regression", tags=["prediction"], why=f"{a} + {b}({x}) = {dec(yhat)} {unit}.")
    resid = rng.choice([-6, -4, -2.5, 3, 5, 7.5])
    y = yhat + resid
    if d == "medium":
        return nq(rng, f"A least-squares line is {eq}. An observation has {xname.split(' (')[0]} = {x} and actual {yname} = {dec(y)}. What is its residual?",
                  resid, [(-resid, "Residual = actual − predicted."), (y, "Subtract the predicted value."), (yhat, "That is the predicted value.")],
                  sub="regression", tags=["residual"], why=f"Predicted = {dec(yhat)}; residual = {dec(y)} − {dec(yhat)} = {dec(resid)}.")
    over = resid < 0
    return text(rng, f"A least-squares line is {eq}. An observation with {xname.split(' (')[0]} = {x} has a residual of {dec(resid)}. What does this mean?",
                f"The actual {yname} was {dec(abs(resid))} {unit} {'less' if over else 'more'} than the line predicted",
                [(f"The actual {yname} was {dec(abs(resid))} {unit} {'more' if over else 'less'} than the line predicted", "Residual = actual − predicted."),
                 (f"The predicted {yname} was {dec(abs(resid))} {unit}", "The residual is the prediction error."),
                 (f"The slope of the line is {dec(resid)}", "A residual belongs to one point.")],
                sub="regression", tags=T + ["residual", "interpretation"], why="A negative residual means the point lies below the line; a positive one, above.")


def rg_slope(rng, d):
    """Interpreting slope and intercept; extrapolation."""
    xname, yname, unit, per, a, b, (lo, hi) = rng.choice(CONTEXTS)
    xs = xname.split(" (")[0]
    eq = f"predicted {yname} = {a} + {b}({xs})"
    if d == "easy":
        return text(rng, f"A least-squares line is {eq}. What is the correct interpretation of the slope?",
                    f"For each additional {per}, the predicted {yname} increases by {b} {unit}",
                    [(f"For each additional {per}, the predicted {yname} increases by {a} {unit}", "That number is the intercept."),
                     (f"When {xs} is 0, the predicted {yname} is {b} {unit}", "That describes an intercept."),
                     (f"For each additional {unit[:-1] if unit.endswith('s') else unit} of {yname}, {xs} increases by {b}", "The slope is change in y per unit of x.")],
                    sub="regression", tags=T + ["slope"], why="The slope is the predicted change in the response for a one-unit increase in the explanatory variable.")
    if d == "medium":
        k = rng.choice([2, 3, 4, 5])
        return nq(rng, f"A least-squares line is {eq}. By how much does the predicted {yname} change when {xs} increases by {k}?", b * k,
                  [(a + b * k, "The intercept does not affect the change."), (b, "Multiply the slope by the change in x."), (a * k, "Use the slope.")],
                  unit=f" {unit}", sub="regression", tags=["slope"], why=f"{b} × {k} = {dec(b * k)} {unit}.")
    far = hi * rng.choice([5, 10])
    return text(rng, f"A least-squares line, {eq}, was fitted to data with {xs} between {lo} and {hi}. Why should it not be used "
                     f"to predict {yname} when {xs} is {far}?",
                "That value is far outside the data, and the linear pattern may not continue (extrapolation)",
                [("The residual at that value is too large", "No observation exists there, so there is no residual."),
                 ("The slope would become negative", "The equation's slope does not change."), ("The correlation is not exactly 1", "That alone does not prevent predictions within the data range.")],
                sub="regression", tags=T + ["extrapolation"], why="Predicting beyond the range of the explanatory variable is extrapolation and is unreliable.")


def rg_line(rng, d):
    """Properties of the least-squares line and residual plots."""
    if d == "easy":
        xb, yb = rng.randint(5, 30), rng.randint(40, 90)
        b = rng.choice([1.5, 2, 3, 0.5])
        return nq(rng, f"A least-squares line has slope {b}. The mean of x is {xb} and the mean of y is {yb}. What is the y-intercept?",
                  yb - b * xb, [(yb + b * xb, "Subtract: a = ȳ − b·x̄."), (yb, "The line passes through (x̄, ȳ); solve for the intercept."), (yb / xb, "Use a = ȳ − b·x̄.")],
                  sub="regression", tags=["intercept"], why=f"The line passes through (x̄, ȳ): a = {yb} − {b}({xb}) = {dec(yb - b * xb)}.")
    if d == "medium":
        # The course finds slopes and r with technology (5.5.A.2 to 5.5.A.4), so none is worked out from r, s_x and s_y.
        xb, yb = rng.randint(8, 30), rng.randint(50, 120)
        b, k = rng.choice([-4, -3, -2, -1.5, 1.5, 2, 2.5, 3, 4]), rng.choice([2, 4, 6, 8]) * rng.choice([-1, 1])
        x = xb + k
        if x <= 0:
            x, k = xb - k, -k
        neg = dec(b).replace("-", "−")
        return nq(rng, f"A least-squares line has slope {neg}. The mean of x is {xb} and the mean of y is {yb}. "
                       f"What does the line predict for y when x = {x}?", yb + b * k,
                  [(yb - b * k, f"Check the direction: the slope is {neg}, and x is {abs(k)} {'above' if k > 0 else 'below'} its mean."),
                   (yb + b * x, "Multiply the slope by the distance of x from its mean, not by x."), (yb + k, "Multiply the distance from the mean by the slope."),
                   (yb, "That is the prediction at the mean of x.")],
                  sub="regression", tags=["prediction", "point_of_means"], why=f"The line passes through ({xb}, {yb}). x = {x} is {abs(k)} {'above' if k > 0 else 'below'} the mean, "
                  f"so the prediction is {yb} {'+' if b * k > 0 else '−'} {dec(abs(b))}({abs(k)}) = {dec(yb + b * k)}.")
    q, a, why, wrong = rng.choice([
        ("A residual plot shows a clear curved (U-shaped) pattern. What does this indicate?", "A linear model is not appropriate for the data",
         "Residuals from a good linear fit show no pattern.", ["The linear model fits well", "The correlation is exactly 0", "The slope is negative"]),
        ("A residual plot shows points scattered randomly above and below zero with no pattern. What does this indicate?", "A linear model is appropriate for the data",
         "Random scatter means the line captures the pattern.", ["A curved model is needed", "The correlation is 1", "There is an outlier"]),
        ("What does the least-squares regression line minimize?", "The sum of the squared residuals", "That is the definition of least squares.",
         ["The sum of the residuals", "The number of points off the line", "The correlation"]),
        ("What is the sum of the residuals from a least-squares regression line?", "Zero", "Positive and negative residuals balance for the least-squares line.",
         ["One", "The slope", "It depends on the correlation"])])
    return text(rng, q, a, [(w, "Review what residuals show about a model.") for w in wrong], sub="regression", tags=T + ["residual_plot"], why=why)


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
""", prefix="st_samp", tags=["collecting_data"])
# (no overlaps: each sampling method and each kind of bias is distinct)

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
                    overlap=("experiment ~ random assignment, control group; blocking ~ matched pairs design; "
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
    ("stat_binomial", [bi_setting, bi_prob, bi_normal]),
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
