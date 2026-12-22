"""Hard-tier questions for AP Statistics (docs/gap-report.md, B; docs/gaps/apstats.md).

The course's own hard items were one formula each. These ask what the revised course
(2026-27) weights most: judging a design, choosing a procedure, checking conditions,
interpreting intervals, P-values, errors and power in context, and working backward from a
result to a sample size, a mean or a standard deviation.

Every study here is invented. Nothing is asked that the revision removed (goodness of fit,
combining random variables, the geometric distribution, inference for slopes, influential
points). Families whose options are the same four statements ask about each of them in turn,
so no statement is always right. Keys are worked out again in
``tools/tests/test_hard_stats.py``.
"""
from __future__ import annotations

import math
from fractions import Fraction as F

from . import figures as G
from .ap_core import Degenerate, dec, nz, table
from .ap_data import both_ways
from .hard_calc import n_, say, val
from .hard_tasks import hard


def two_by_two(rng, prompt, verdicts, reasons, right, note, why, stim=None, **kw):
    """'Verdict, because reason' with every verdict beside every reason."""
    key, wrong = both_ways(verdicts, reasons, *right, note)
    return say(rng, prompt, key, wrong, why, stim, **kw)


def mean(v):
    return F(sum(v), len(v))


def pct(x, places=1):
    return dec(100 * float(x), places) + "%"


# =========================================================================== Unit 1

THINGS = [("The weights, in grams, of {n} plums", "plum"), ("The waiting times, in minutes, of {n} callers", "caller"), ("The scores of {n} students on a quiz", "student"),
          ("The numbers of pages in {n} library books", "book"), ("The heights, in centimeters, of {n} seedlings", "seedling"), ("The prices, in dollars, of {n} used bicycles", "bicycle")]


def change_center_spread(rng, d):
    """What one change to a data set does to the mean and to the standard deviation."""
    intro, one = rng.choice(THINGS)
    n = 7
    m0 = rng.randint(20, 60)
    devs = sorted(rng.sample([v for v in range(-14, 15) if v], n - 1))
    devs.append(-sum(devs))
    if abs(devs[-1]) > 16 or len(set(devs)) < n or 0 in devs:
        raise Degenerate
    data = sorted(m0 + v for v in devs)
    if data[0] < 3:
        raise Degenerate
    kind = rng.choice(["top", "bottom", "all", "mean", "pair", "scale", "low"])
    c = rng.randint(3, 9)
    if kind == "top":
        what, new = f"The largest value was recorded wrongly. It should be {data[-1] + 2 * c}.", data[:-1] + [data[-1] + 2 * c]
    elif kind == "bottom":
        up = min(c, m0 - data[0] - 1)
        if up < 3:
            raise Degenerate
        what, new = f"The smallest value was recorded wrongly. It should be {data[0] + up}.", [data[0] + up] + data[1:]
    elif kind == "low":
        if data[0] <= c + 1:
            raise Degenerate
        what, new = f"The smallest value was recorded wrongly. It should be {data[0] - c}.", [data[0] - c] + data[1:]
    elif kind == "all":
        s = rng.choice([1, -1])
        if data[0] - c < 1:
            s = 1
        what, new = f"Every value was recorded {c} too {'low' if s > 0 else 'high'}, and all of them are corrected.", [v + s * c for v in data]
    elif kind == "mean":
        what, new = f"One more {one} is added to the list, with a value of {m0}.", data + [m0]
    elif kind == "pair":
        e = max(abs(v) for v in devs) + rng.randint(1, 4)
        if m0 - e < 1:
            raise Degenerate
        what, new = f"Two more values are added to the list: {m0 - e} and {m0 + e}.", data + [m0 - e, m0 + e]
    else:
        what, new = "Every value is doubled.", [2 * v for v in data]
    var = lambda v: F(sum((x - mean(v)) ** 2 for x in v), len(v) - 1)
    say_ = lambda a, b: "increases" if b > a else "decreases" if b < a else "stays the same"
    A, B = say_(mean(data), mean(new)), say_(var(data), var(new))
    opts = ["increases", "decreases", "stays the same"]
    A2, B2 = rng.choice([o for o in opts if o != A]), rng.choice([o for o in opts if o != B])
    O = lambda a, b: f"The mean {a}, and the standard deviation {b}."
    na = f"The sum of the values goes from {sum(data)} to {sum(new)}, for {len(new)} values." if len(new) == n else f"The mean of the first {n} values is {m0}. Compare the added values with it."
    nb = {"stays the same": "Every value moves by the same amount, so the distances from the mean do not change.", "increases": "The values now lie farther from the mean on average.", "decreases": "The values now lie closer to the mean on average."}[B]
    return say(rng, f"{intro.format(n=n)} are {', '.join(map(str, data[:-1]))} and {data[-1]}. Their mean is {m0}. {what} How do the mean and the standard deviation change?", O(A, B),
               [(O(A, B2), nb), (O(A2, B), na), (O(A2, B2), "Work out both: the balance point of the values, and their typical distance from it.")],
               f"The mean {'is still ' + str(m0) if A == 'stays the same' else 'goes from ' + str(m0) + ' to ' + dec(float(mean(new)), 2)}. {nb}")


def missing_mean(rng, d):
    """Work with totals: means of groups of different sizes."""
    if rng.random() < 0.5:
        a, b = rng.sample([8, 10, 12, 15, 20, 24, 30], 2)
        m1, m2 = rng.randint(20, 90), rng.randint(20, 90)
        m = F(a * m1 + b * m2, a + b)
        if m.denominator > 2 or m1 == m2:
            raise Degenerate
        g1, g2, what = rng.choice([("morning", "evening", "minutes spent in the gym"), ("ninth-grade", "tenth-grade", "minutes of homework"), ("weekday", "weekend", "dollars spent at a cafe")])
        who = {"morning": "members", "ninth-grade": "students", "weekday": "customers"}[g1]
        return val(rng, f"For a group of {a + b} {who}, the mean number of {what} is {n_(m)}. The {a} {g1} {who} in the group have a mean of {m1}. What is the mean for the other {b}, the {g2} {who}?", m2,
                   [(2 * m - m1, "The two groups have different sizes, so the overall mean is not halfway between their means."), (m, "That is the mean of the whole group."), (F(m + m1, 2), "Work with totals: mean times number of people."), (F((a + b) * m - a * m1, a + b), f"Divide the remaining total by {b}."), (F((a + b) * m - a * m1, a), f"Divide the remaining total by {b}, not by {a}."), (F(b * m1 + a * m, a + b), "The weights belong to the other groups."), (abs(m - m1), "Means do not subtract. Totals do.")],
                   f"The total for everyone is {a + b}·{n_(m)} = {n_((a + b) * m)}. The {g1} group accounts for {a}·{m1} = {a * m1}. The rest, {n_((a + b) * m - a * m1)}, divided by {b} gives {m2}.", fmt=lambda v: dec(float(v), 1))
    n, m1 = rng.randint(6, 15), rng.randint(20, 70)
    step = nz(rng, -4, 4)
    m2 = m1 + step
    x = n * m1 - (n - 1) * m2
    if x <= 0 or x in (m1, m2):
        raise Degenerate
    return val(rng, f"The mean of {n} measurements is {m1}. One of them is found to be an error and is removed. The mean of the remaining {n - 1} is {m2}. What was the value that was removed?", x,
               [(m1 - step, "One value changes the mean by far more than its own share."), (m1 + step * (n - 1), "Check the direction: removing a low value raises the mean."), (n * m1 - n * m2 + m1 if n * m1 - n * m2 + m1 != x else m1, f"After the removal there are {n - 1} values."), (m2, "That is the mean of the values that remain."), (abs(step), "That is the change in the mean."), (m1 - step * n, f"The remaining total is {n - 1}·{m2}."), (n * abs(step), "Work with totals: mean times number of values."), (m1 - step * (n + 1), f"The mean was taken over {n} values before the removal and {n - 1} after it.")],
               f"The total was {n}·{m1} = {n * m1}, and afterward it is {n - 1}·{m2} = {(n - 1) * m2}. The difference is {x}.")


BOXES = [("Commute time (min)", "commute times", ("Bus", "Train"), "riders"), ("Delivery time (min)", "delivery times", ("Shop A", "Shop B"), "orders"), ("Battery life (h)", "battery lives", ("Brand X", "Brand Y"), "batteries"),
         ("Race time (min)", "race times", ("Team 1", "Team 2"), "runners"), ("Wait (min)", "waits", ("Clinic", "Hospital"), "patients")]


def compare_boxplots(rng, d):
    """What two boxplots show, and what they cannot."""
    xl, what, (a, b), who = rng.choice(BOXES)
    kind = rng.choice(["iqr", "quarter", "three", "range"])
    five = lambda: sorted(rng.sample(range(5, 70, 5), 5))
    for _ in range(3000):
        s, t = five(), five()
        iqr = lambda v: v[3] - v[1]
        rg = lambda v: v[4] - v[0]
        ok = {"iqr": iqr(s) < iqr(t) and rg(s) > rg(t), "range": rg(s) < rg(t) and iqr(s) > iqr(t), "quarter": s[3] == t[4], "three": s[1] == t[2] and s[2] > t[2]}[kind]
        # The wrong statements must be false for these two.
        if ok and s[2] - s[1] > s[3] - s[2] and s[4] - s[3] > s[1] - s[0] + 5 and iqr(s) != iqr(t) and rg(s) != rg(t):
            break
    else:
        raise Degenerate
    true = {"iqr": f"The middle half of the {what} is less spread out for {a} than for {b}.", "range": f"The {what} for {a} cover a smaller range than those for {b}.",
            "quarter": f"About one quarter of the {what} for {a} are at or above the largest value for {b}.", "three": f"About three quarters of the {what} for {a} are at or above the median for {b}."}
    right = true[kind]
    wrong = [(f"For {a}, the upper whisker holds more values than the lower whisker.", "Each whisker holds about a quarter of the values. A longer whisker means more spread, not more values."),
             (f"For {a}, the longer part of the box holds more values than the shorter part.", "Each part of the box holds about a quarter of the values, whatever its length.")]
    if kind in ("iqr", "range"):
        other = (f"The {what} for {a} have both a smaller range and a smaller interquartile range than those for {b}.", "Compare the lengths of the boxes and the distances between the ends of the whiskers separately.")
    elif kind == "quarter":
        other = (f"About three quarters of the {what} for {a} are at or above the largest value for {b}.", f"The third quartile for {a} is level with the largest value for {b}. Only a quarter of the values are above a third quartile.")
    else:
        other = (f"About one quarter of the {what} for {a} are at or above the median for {b}.", f"The first quartile for {a} is level with that median, and three quarters of the values are above a first quartile.")
    fig = G.boxplot(f"{xl[0].upper() + xl[1:]}", xl, [(a, s), (b, t)], (0, 70, 10))
    Q = lambda v: f"{v[1]} to {v[3]}"
    whys = {"iqr": f"The box for {a} runs from {Q(s)} and the box for {b} from {Q(t)}. The interquartile ranges are {iqr(s)} and {iqr(t)}, although the full range is greater for {a}.",
            "range": f"The ranges are {rg(s)} for {a} and {rg(t)} for {b}, although the box for {a} is the longer one.",
            "quarter": f"The third quartile for {a} is {s[3]}, which is also the largest value for {b}. About a quarter of the values are above the third quartile.",
            "three": f"The first quartile for {a} is {s[1]}, which is also the median for {b}. About three quarters of the values are above the first quartile."}
    return say(rng, f"The boxplots summarize the {what} of two large groups of {who}. Which statement do the boxplots support?", right, wrong + [other], whys[kind], G.stimulus(fig))


def z_two_facts(rng, d):
    """Two z-scores fix a mean and a standard deviation."""
    sd = rng.choice([4, 6, 8, 10, 12, 20])
    mu = rng.randint(6, 30) * 5
    many = lambda z: f"{n_(abs(z))} standard deviation{'' if abs(z) == 1 else 's'}"
    z1, z2 = rng.sample([-2, -1.5, -1, -0.5, 0.5, 1, 1.5, 2, 2.5], 2)
    x1, x2 = mu + z1 * sd, mu + z2 * sd
    if x1 % 1 or x2 % 1 or min(x1, x2) <= 0:
        raise Degenerate
    x1, x2 = int(x1), int(x2)
    if rng.random() < 0.6:
        want, ans = rng.choice([("mean", mu), ("standard deviation", sd)])
        what = rng.choice(["On an aptitude test", "In a set of reaction times, in milliseconds", "In a list of house prices, in thousands of dollars", "Among the lengths, in millimeters, of a sample of shells"])
        wrong = [(F(x1 + x2, 2), "The mean is halfway only if the two z-scores are opposite."), (abs(x1 - x2), "Divide the difference by the difference of the z-scores."), (sd if want == "mean" else mu, f"That is the {'standard deviation' if want == 'mean' else 'mean'}."), (x1 + z1 * sd, "Subtract z times the standard deviation from the value."), (abs(F(x1 - x2) / (F(z1) + F(z2))) if z1 + z2 else 2 * sd, "Subtract the z-scores, do not add them."), (x2 + z2 * sd, "Subtract z times the standard deviation from the value."), (2 * sd if want != "mean" else mu + sd, "Check both equations with this value."), (F(sd, 2) if want != "mean" else mu - sd, "Check both equations with this value.")]
        wrong = [(v, note) for v, note in wrong if v > 0]
        return val(rng, f"{what}, the value {x1} has a z-score of {n_(z1)} and the value {x2} has a z-score of {n_(z2)}. What is the {want}?", ans, wrong,
                   f"The two values are {abs(x1 - x2)} apart and {many(z1 - z2)} apart, so the standard deviation is {f"{abs(x1 - x2)}/{n_(abs(z1 - z2))} = {sd}" if abs(z1 - z2) != 1 else sd}. The mean is {x1} − ({n_(z1)})({sd}) = {mu}.", fmt=lambda v: dec(float(v), 1).replace("-", "−"))
    sd2, mu2 = rng.choice([30, 40, 50, 80, 100]), rng.choice([300, 400, 500, 600])
    y = mu2 + z1 * sd2
    if y % 1 or sd2 == sd or abs(z1) == 1:
        raise Degenerate
    who = rng.choice(["Dana", "Lee", "Robin", "Sam", "Avery"])
    return val(rng, f"{who} scored {x1} on a first test, where the mean was {mu} and the standard deviation {sd}, and {int(y)} on a second test, where the mean was {mu2}. Compared with everyone who took each test, {who} did equally well on both. What was the standard deviation on the second test?", sd2,
               [(sd, "Equal z-scores do not need equal standard deviations."), (abs(int(y) - mu2), f"Divide the distance from the mean by the z-score, {n_(z1)}."), (abs(x1 - mu), "That is the distance from the mean on the first test."), (F(sd * mu2, mu), "Standard deviations do not scale with the means."), (abs(y - mu2) * abs(z1), "Divide by the z-score, do not multiply."), (2 * sd2, "Set the two z-scores equal and solve."), (F(sd * int(y), x1), "Compare distances from the mean, not the scores themselves.")],
               f"The z-score on the first test is ({x1} − {mu})/{sd} = {n_(z1)}. On the second, ({int(y)} − {mu2})/s = {n_(z1)}, so s = {n_(int(y) - mu2)}/{n_(z1)} = {sd2}.", fmt=lambda v: dec(float(v), 1))


def z_best(rng, d):
    """Relative standing when low values are good."""
    low = rng.random() < 0.6
    names = rng.sample(["Ana", "Ben", "Cho", "Dev", "Eli", "Fay", "Gus", "Hal"], 4)
    zs = rng.sample([-2.5, -2, -1.5, -1, -0.5, 0.5, 1, 1.5, 2, 2.5], 4)
    rows, zt = [], []
    for nm, z in zip(names, zs):
        sd, mu = rng.choice([2, 4, 6, 8, 10]), rng.randint(30, 90)
        rows.append([nm, dec(mu + z * sd, 1), str(mu), str(sd)])
        zt.append(z)
    best = names[zs.index(min(zs) if low else max(zs))]
    far = names[zs.index(max(zs) if low else min(zs))]
    diff = [F(r[1]) - F(r[2]) for r in rows]
    raw = names[diff.index(min(diff) if low else max(diff))]
    if raw == best or sum(1 for z in zs if (z < 0) == low) < 2:
        raise Degenerate                        # the distance in raw units must mislead, and two candidates must be plausible
    ctx = "Four swimmers raced in different events. The table gives each swimmer's time, in seconds, with the mean and the standard deviation of the times in that event. Lower times are better" if low else "Four students took tests in different subjects. The table gives each student's score, with the mean and the standard deviation of the scores on that test. Higher scores are better"
    note = lambda nm: (f"{nm}'s z-score is {n_(zs[names.index(nm)])}." + (f" That is the {'fewest seconds' if low else 'most points'} relative to the mean, but the spread of the {'times' if low else 'scores'} matters too." if nm == raw else " That is the worst standing of the four." if nm == far else ""))
    return say(rng, f"{ctx}. Relative to the others in the same {'event' if low else 'test'}, who did best?", best, [(nm, note(nm)) for nm in names if nm != best],
               "The z-scores are " + ", ".join(f"{nm} {n_(z)}" for nm, z in zip(names, zs)) + f". The {'lowest' if low else 'highest'} belongs to {best}.",
               table("Results", ["Name", "Time" if low else "Score", "Mean", "SD"], rows))


TAIL = {-2: 2.5, -1: 16, 0: 50, 1: 84, 2: 97.5}


def normal_unknown(rng, d):
    """The empirical rule run backward."""
    sd, mu = rng.choice([2, 4, 5, 6, 8, 10, 12]), rng.randint(8, 40) * 5
    what, unit = rng.choice([("The weights of boxes of cereal", "grams"), ("The lengths of a species of fish", "millimeters"), ("The times to assemble a chair", "minutes"), ("The diameters of apples from an orchard", "millimeters")])
    if rng.random() < 0.55:
        z1, z2 = sorted(rng.sample([-2, -1, 0, 1, 2], 2))
        x1, x2 = mu + z1 * sd, mu + z2 * sd
        if z1 + z2 == 0:
            raise Degenerate
        below, above = TAIL[z1], 100 - TAIL[z2]
        want, ans = rng.choice([("mean", mu), ("standard deviation", sd)])
        if 0 in (z1, z2) and want == "mean":
            raise Degenerate
        gap = z2 - z1
        return val(rng, f"{what} are approximately normally distributed. About {dec(below)}% are less than {x1} {unit}, and about {dec(above)}% are greater than {x2} {unit}. Using the empirical rule (68–95–99.7), what is the {want}, in {unit}?", ans,
                   [(F(x1 + x2, 2), "The two values are not equally far from the mean."), (x2 - x1, f"The two values are {gap} standard deviations apart.") if gap > 1 else (2 * sd, "The two values are one standard deviation apart."), (F(x2 - x1, gap + 1), "Count the standard deviations between the two values."), (sd if want == "mean" else mu, f"That is the {'standard deviation' if want == 'mean' else 'mean'}."), (mu + sd if want == "mean" else F(x2 - x1, gap + 2), "Check both percents with this value."), (mu - sd if want == "mean" else 2 * sd, "Check both percents with this value."), (x1 if want == "mean" else 3 * sd, "Check both percents with this value.")],
                   f"{x1} is {'the mean' if z1 == 0 else f'{abs(z1)} standard deviation{chr(115) if abs(z1) > 1 else str()} ' + ('below' if z1 < 0 else 'above') + ' the mean'}, and {x2} is {'the mean' if z2 == 0 else f'{abs(z2)} standard deviation{chr(115) if abs(z2) > 1 else str()} ' + ('below' if z2 < 0 else 'above') + ' the mean'}. So {gap} standard deviation{'s' if gap > 1 else ''} equal{'s' if gap == 1 else ''} {x2 - x1}: the standard deviation is {sd} and the mean is {mu}.", fmt=lambda v: dec(float(v), 1))
    limit = mu
    z, p = rng.choice([(1, 16), (2, 2.5)])
    ans = limit + z * sd
    lowside = rng.random() < 0.6
    if not lowside:
        ans = limit - z * sd
    return val(rng, f"A machine fills bags with weights that are approximately normally distributed with a standard deviation of {sd} grams. Its mean can be adjusted. To what mean, in grams, should it be set so that about {dec(p)}% of the bags weigh {'less' if lowside else 'more'} than {limit} grams? Use the empirical rule (68–95–99.7).", ans,
               [(limit, f"Then half of the bags would weigh {'less' if lowside else 'more'} than {limit} grams."), (2 * limit - ans, "Check the direction in which the mean must move."), (limit + (3 - z) * sd * (1 if lowside else -1), f"About {dec(100 - TAIL[3 - z])}% would then be on the wrong side of {limit} grams."), (limit + 3 * sd * (1 if lowside else -1), "That leaves only about 0.15% beyond the limit."), (limit + z * (1 if lowside else -1), "Multiply the number of standard deviations by their size."), (limit + F(sd, 2) * (1 if lowside else -1), "Half a standard deviation is not enough."), (2 * limit - (limit + (3 - z) * sd * (1 if lowside else -1)), "Check the direction in which the mean must move.")],
               f"About {dec(p)}% of a normal distribution lies more than {z} standard deviation{'s' if z > 1 else ''} {'below' if lowside else 'above'} the mean. So {limit} must be {z}·{sd} = {z * sd} grams {'below' if lowside else 'above'} the mean, which is {ans}.", fmt=lambda v: dec(float(v), 1))


def normal_conditional(rng, d):
    """Combine empirical-rule regions: a share of a share."""
    sd, mu = rng.choice([5, 10, 15, 20]), rng.randint(10, 40) * 10
    cum = {-3: .0015, -2: .025, -1: .16, 0: .5, 1: .84, 2: .975, 3: .9985}
    a, b = rng.choice([(0, 1), (0, 2), (-1, 0), (-1, 1), (1, 2), (-1, 2), (-2, 0)])
    p1, p2 = 1 - cum[a], 1 - cum[b]
    ans = p2 / p1
    A, B = mu + a * sd, mu + b * sd
    what, unit, noun = rng.choice([("The lifetimes of a type of bulb", "hours", "bulbs"), ("The weights of the pumpkins at a farm", "ounces", "pumpkins"), ("The daily takings of a food cart", "dollars", "days")])
    P = lambda v: (100 * v, pct(v))
    cands = [(p2, f"That is the share of all {noun}. Divide by the share above {A}."), (p1, f"That is the share of all {noun} above {A}."), (p1 - p2, f"That is the share of all {noun} between {A} and {B}."), (1 - ans, f"That is the share that stays below {B}."), ((p1 - p2) / 1.0 / (1 - p2), f"The group in question is the {noun} above {A}."), (p1 * p2, "The two events are not independent: one is part of the other."), (1 - p2, f"That is the share of all {noun} below {B}.")]
    return val(rng, f"{what} are approximately normally distributed with a mean of {mu} {unit} and a standard deviation of {sd} {unit}. Of the {noun} above {A} {unit}, about what percent are above {B} {unit}? Use the empirical rule (68–95–99.7).", P(ans), [(P(v), n) for v, n in cands],
               f"About {pct(p1)} of all {noun} are above {A} and about {pct(p2)} are above {B}. The share asked for is {dec(100 * p2, 2)}/{dec(100 * p1, 2)}, about {pct(ans)}.")


# (scene, what is estimated, "too high"/"too low", the reason, a false reason, its note, why)
FLAWS = [
    ("A gym wants to know how many times a week its members exercise. For three days a worker asks the first 100 members who come through the door.", "the mean number of visits a week", "too high", "members who come often are more likely to be there on those days", "members who come rarely are more likely to be there on those days", "Someone who comes every day is there on all three days. Someone who comes once a month is probably not there at all."),
    ("A teacher asks students to raise a hand in class if they have ever copied homework.", "the proportion who have copied homework", "too low", "students may not admit it in front of the teacher", "students may claim it to impress the teacher", "People tend to hide behavior that reflects badly on them when their answers are not private."),
    ("A town mails a survey about its new bus service to 2,000 random households. The 240 that reply are mostly angry about the changes.", "the proportion of households that are unhappy", "too high", "people with strong complaints are more likely to reply", "people with no opinion are more likely to reply", "Only 12% replied. Those who are content have less reason to send the form back."),
    ("To estimate the mean size of households in a city, a researcher takes a random sample of students from its schools and asks how many people live in each student's home.", "the mean household size", "too high", "homes without children cannot be chosen, and they tend to be small", "homes with many children cannot be chosen, and they tend to be large", "A home with no children has no student to be sampled, and a home with several has several chances."),
    ("A biologist nets fish with a net whose holes let fish shorter than 10 cm slip through, and measures every fish that is caught.", "the mean length of fish in the lake", "too high", "the shortest fish have no chance of being caught", "the longest fish have no chance of being caught", "The sample leaves out the short end of the population."),
    ("A phone survey calls random home landline numbers between 9 a.m. and 3 p.m. on weekdays and asks adults how many hours a week they work.", "the mean number of hours worked", "too low", "people with full-time jobs are less likely to answer then", "people without jobs are less likely to answer then", "Those who are at home on weekday mornings work fewer hours on average."),
    ("A website for runners posts a poll that asks how far its visitors ran last week, and the results are used to describe adults in the whole country.", "the mean distance run by adults", "too high", "visitors to the site are more likely than other adults to run", "visitors to the site are less likely than other adults to run", "The people who see the poll are not like adults in general."),
    ("A dentist asks patients, face to face, how many times they flossed last week.", "the mean number of times patients floss", "too high", "patients may name a larger number to please the dentist", "patients may name a smaller number to please the dentist", "The answer that sounds good to the person who asks is the larger one."),
    ("A survey asks, “Since a longer school day would cost taxpayers millions, do you support one?”", "the proportion who support a longer school day", "too low", "the wording names a cost and pushes people toward no", "the wording names a benefit and pushes people toward yes", "The question gives a reason against before it asks."),
]


def bias_direction(rng, d):
    """Which way a flaw pushes an estimate, and why."""
    scene, est, way, reason, false, note = rng.choice(FLAWS)
    other = "too low" if way == "too high" else "too high"
    notes = lambda v, r: (note if r == false else f"The reason is right, but it pushes the estimate the other way. {note}")
    return two_by_two(rng, f"{scene} The results are used to estimate {est}. How is the estimate likely to differ from the true value?", [f"It is probably {way}", f"It is probably {other}"], [reason, false], (f"It is probably {way}", reason), notes, note)


PLANS = [
    ("A district has 12 elementary schools, 5 middle schools and 3 high schools. It wants to estimate the mean number of hours of sleep of its students from a sample of 300, and sleep differs a great deal between young children and teenagers.",
     "Take separate random samples from the elementary, middle and high schools",
     [("Choose one of the 20 schools at random and survey 300 students chosen at random from it", "All the students would come from one level, so the result depends on which school is drawn."), ("Survey the first 100 students to arrive at one school of each level that offers to take part", "Neither the schools nor the students are chosen at random."), ("Choose 300 students at random from all those whose parents answered an earlier survey", "Families that answer surveys may differ from the rest.")],
     "Sleep varies between levels and much less within a level. Sampling each level separately (a stratified sample) makes sure that all are represented and lowers the variability of the estimate."),
    ("A hotel chain wants to survey guests in person at its 60 hotels, which are spread over 9 states. All the hotels attract the same mix of guests, and travel is the main expense.",
     "Choose 6 hotels at random and survey every guest staying there on one night",
     [("Take a random sample of 5 guests from each of the 60 hotels on one night", "This works statistically, but interviewers must travel to all 60 hotels."), ("Survey every guest at the 6 hotels that lie closest to the main office", "The hotels are chosen for convenience, not at random."), ("Leave survey cards at all 60 hotels and use those that guests hand in", "Guests choose themselves, and those with strong opinions are more likely to reply.")],
     "Each hotel is like a small copy of the whole population, so whole hotels can be sampled at random (a cluster sample), which cuts the travel."),
    ("An orchard has 40 rows of trees that run down a hill, with 50 trees in each row. The soil is dry at the top and wet at the bottom, which affects the yield. The owner wants to estimate the mean yield from a sample of 200 trees.",
     "Divide the hill into 5 bands by height and choose 40 trees at random in each",
     [("Use every tree in the 4 rows that stand nearest to the road and are the easiest to reach", "The rows are chosen for convenience, not at random. Rows near a road may differ from the rest."), ("Choose the lowest band of the hill, where picking is easy, and use 200 trees at random there", "The trees at the bottom stand in the wettest soil and are not like the others."), ("Let each of 10 pickers choose 20 trees that look typical", "A person's idea of a typical tree is not a random choice.")],
     "Yield changes with height. Sampling every band at random makes sure that dry and wet soil are represented in proportion and lowers the variability of the estimate."),
    ("A magazine has the names of all 8,000 subscribers in one computer file and wants a sample of 200 for a short email survey. Nothing is known in advance about how opinions differ.",
     "Number the subscribers and let the computer pick 200 different numbers at random",
     [("Take the first 200 subscribers in the file, which lists the oldest accounts first", "People who subscribed long ago may differ from those who joined recently."), ("Email all 8,000 subscribers and use the first 200 answers that come in", "Those who answer first choose themselves."), ("Print a link to the survey in the next issue and use the first 200 answers", "Only people who read that page and choose to answer are counted.")],
     "With a full list and nothing known about groups, a simple random sample is easy to take and gives every group of 200 the same chance."),
]


def sampling_plan(rng, d):
    """Choose the plan that suits the population."""
    scene, right, wrong, why = rng.choice(PLANS)
    q = "Which plan suits this purpose best" if "travel" in scene else "Which plan would give the most trustworthy estimate"
    return say(rng, f"{scene} {q}?", right, wrong, why)


# (scene, units, "their" chooser, blocking variable, treatment, first block, second block)
BLOCKS = [
    ("A farm tests two feeds on 40 calves, 20 newly born and 20 six months old. Growth depends strongly on age.", "calves", "Let the owner of each calf choose one of the two feeds, and compare the mean growth", "age", "feed", "newborn calves", "older calves"),
    ("A coach tests two training plans on 60 runners, 30 of them beginners and 30 experienced. Running time depends strongly on experience.", "runners", "Let each runner choose one of the two plans, and compare the mean running times", "experience", "training plan", "beginners", "experienced runners"),
    ("A gardener tests two fertilizers on 24 tomato plots, 12 in full sun and 12 in shade. Yield depends strongly on sunlight.", "plots", "Use the first fertilizer for a season on all the plots and the second in the season after", "sunlight", "fertilizer", "sunny plots", "shaded plots"),
    ("A clinic tests two sleep aids on 80 patients, 40 who drink coffee every day and 40 who drink none. Sleep depends strongly on coffee.", "patients", "Let each patient choose one of the two sleep aids, and compare the mean hours of sleep", "coffee drinking", "sleep aid", "coffee drinkers", "patients who drink none"),
]


def blocking(rng, d):
    """Block by the variable that affects the response; know what that achieves."""
    scene, units, chooser, var, treat, a, b = rng.choice(BLOCKS)
    if rng.random() < 0.5:
        return say(rng, f"{scene} Which design best separates the effect of the {treat} from the effect of {var}?", f"Among the {a} and among the {b}, assign half at random to each {treat}",
                   [(f"Give one {treat} to all of the {a} and the other {treat} to all of the {b}, and compare the two groups", f"Then the effect of the {treat} cannot be told apart from the effect of {var}."),
                    (chooser, "Nothing is assigned at random. " + ("Weather differs from one season to the next." if units == "plots" else f"Those who choose one {treat} may differ in other ways from those who choose the other.")),
                    (f"Assign the first half of the {units} to be listed to one {treat} and the rest to the other", "The order of a list is not a random assignment.")],
                   f"This is a randomized block design. Random assignment within each group balances other variables, and comparing within groups removes the variation that comes from {var}.")
    people = units in ("runners", "patients")
    return say(rng, f"{scene} The {units} are first separated by {var}, and within each group half are assigned at random to each {treat}. What is the main advantage over assigning all the {units} at random without forming groups?", f"Variation due to {var} is separated from the effect of the {treat}.",
               [(f"The results can be extended to all {units}, and not only to those that are in the study.", "That depends on how the sample was chosen, not on how the treatments were assigned."), (f"Random assignment is no longer needed, because the {units} in a group are alike.", "Treatments are still assigned at random within each group. The units may differ in many other ways."),
                (f"The {units} no longer know which {treat} they were given, so they expect no effect." if people else f"A control group is no longer needed, because {var} is known.", "That is blinding, a separate matter." if people else "Whether there is a control group has nothing to do with forming blocks.")],
               f"Blocking puts {units} that are alike in {var} together, so variation from {var} does not hide or exaggerate the effect of the {treat}.")


SCOPE = [
    ("adults in the city", "adults", "a daily walk", "take a walk every day", "lower resting heart rates", "a list of the city's residents", "an advertisement in a local newspaper"),
    ("students at the university", "students", "a tutoring program", "attend a tutoring program", "higher grades", "the university's list of students", "a notice on a dormitory door"),
    ("employees of the company", "employees", "a standing desk", "use a standing desk", "fewer backaches", "the company's payroll list", "a message to one office"),
    ("dogs in the county", "dogs", "a new food", "get a new food", "healthier teeth", "the county's license records", "a poster at one veterinary clinic"),
]


def scope_of_inference(rng, d):
    """Two questions: chosen at random? assigned at random?"""
    pop, who, treat, verb, result, lst, ad = rng.choice(SCOPE)
    sel, asg = rng.random() < 0.5, rng.random() < 0.5
    n = rng.choice([80, 120, 200, 300])
    people = "dogs" if who == "dogs" else who
    get = f"{n} {people} are chosen at random from {lst}" if sel else f"{n} {people} are enrolled through {ad}"
    if who == "dogs":
        do = f"A coin flip decides for each dog whether it gets the new food" if asg else "Each owner decides whether the dog gets the new food"
    else:
        do = f"A coin flip decides for each person whether to {verb}" if asg else f"Each person decides whether to {verb}"
    group = pop
    cause = lambda c: f"{treat[0].upper() + treat[1:]} causes {result}" if c else f"{treat[0].upper() + treat[1:]} is associated with {result}"
    reach = lambda s: f"among all {group}" if s else f"among {people} like those in the study"
    O = lambda s, c: f"{cause(c)} {reach(s)}."
    na, ns = ("The treatments were assigned at random, so cause can be claimed." if asg else "The treatment was not assigned at random, so other differences between the groups could explain the result."), (f"The {people} were a random sample, so the result extends to the population." if sel else f"The {people} were not a random sample, so the result should not be extended to all {group}.")
    return say(rng, f"To study {pop}, {get}. {do}. After six months the group with {treat} has significantly {result}. Which is the strongest conclusion that the design supports?", O(sel, asg),
               [(O(sel, not asg), na), (O(not sel, asg), ns), (O(not sel, not asg), f"{na} {ns}")], f"{na} {ns}", est=100)


# =========================================================================== Unit 2

def reverse_conditional(rng, d):
    """From P(signal | state) to P(state | signal)."""
    base, hit, false = rng.choice([1, 2, 4, 5, 10, 20]), rng.choice([80, 90, 95, 75]), rng.choice([2, 4, 5, 10, 20])
    N = 10000
    a = N * base // 100
    tp, fp = a * hit // 100, (N - a) * false // 100
    ans = F(tp, tp + fp)
    thing, state, flag = rng.choice([("A scanner checks parts on an assembly line", "defective", "flags"), ("A filter sorts incoming email", "spam", "flags"), ("A test screens blood donations", "infected", "flags"), ("A camera checks apples on a belt", "bruised", "flags")])
    noun = {"A sc": "parts", "A fi": "messages", "A te": "donations", "A ca": "apples"}[thing[:4]]
    P = lambda v: (float(round(100 * float(v))), pct(v, 0))
    if min(abs(float(ans) - v / 100) for v in (hit, base, false)) < 0.02:
        raise Degenerate
    return val(rng, f"{thing}. About {base}% of the {noun} are {state}. The device {flag} {hit}% of the {noun} that are {state} and {false}% of those that are not. About what percent of the {noun} it {flag} are actually {state}?", P(ans),
               [(P(F(hit, 100)), f"That is the percent of {state} {noun} that are flagged. The question reverses the condition."), (P(F(100 - false, 100)), f"That is the percent of the other {noun} that pass."), (P(F(tp, N)), f"That is the percent of all {noun} that are both {state} and flagged."), (P(F(tp + fp, N)), f"That is the percent of all {noun} that are flagged."), (P(F(hit, hit + false)), f"The two rates apply to groups of very different sizes."), (P(1 - ans), f"That is the percent of flagged {noun} that are not {state}."), (P(F(base, 100)), f"That is the percent of all {noun} that are {state}.")],
               f"Of {N:,} {noun}, {a:,} are {state} and {tp:,} of these are flagged. Of the other {N - a:,}, {fp:,} are flagged. So {tp:,} of {tp + fp:,} flagged {noun} are {state}, about {pct(ans)}.")


def independence_table(rng, d):
    """What count would make two variables independent?"""
    r1, r2 = rng.choice([(60, 90), (80, 120), (50, 150), (40, 60), (120, 180), (100, 150), (70, 130)])
    share = rng.choice([F(1, 5), F(3, 10), F(2, 5), F(1, 4), F(3, 5), F(3, 4)])
    a, b = r1 * share, r2 * share
    if a.denominator > 1 or b.denominator > 1:
        raise Degenerate
    a, b = int(a), int(b)
    g, (x, y), (u, v) = rng.choice([("Student", ("Junior", "Senior"), ("Has a job", "No job")), ("Pet", ("Cat", "Dog"), ("Insured", "Not insured")), ("Shop", ("Downtown", "Mall"), ("Open Sunday", "Closed Sunday")), ("Plant", ("Fern", "Cactus"), ("Flowered", "Did not"))])
    if rng.random() < 0.5:
        return val(rng, f"In the table, one count is missing. For what value of the missing count would the two variables be independent?", b,
                   [(a, "Equal counts are not equal proportions: the rows have different totals."), (r2 - r1 + a, "The rows must have the same proportions, not the same differences."), (F(r2, 2), "Independence does not mean that each row splits in half."), (r2 - b, f"That is the count for {v}."), (r1 - a, f"That is the count for {x} and {v}."), (F(a * r1, r2) if a * r1 % r2 == 0 else a + 5, "The ratio of the row totals is upside down."), (b + 10, "Compare the proportions in the two rows."), (b + r2 // 10, "Compare the proportions in the two rows.")],
                   f"In the first row the proportion for {u} is {a}/{r1} = {n_(share)}. For independence the second row needs the same proportion: {n_(share)}·{r2} = {b}.",
                   table("Counts", [g, u, "Total"], [[x, str(a), str(r1)], [y, "?", str(r2)]]))
    shift = rng.choice([0, 0, rng.choice([-10, 10, 15, -15])])
    b2 = b + shift
    if not 5 <= b2 <= r2 - 5:
        raise Degenerate
    p1, p2 = F(a, r1), F(b2, r2)
    ind = p1 == p2
    R = [f"the proportion with “{u}” is {'the same' if ind else 'different'} in the two rows", f"the number with “{u}” is {'the same' if a == b2 else 'different'} in the two rows"]
    if a == b2:
        raise Degenerate
    alt = f"the proportion with “{u}” is {'different' if ind else 'the same'} in the two rows"
    V = ["Yes, they are independent", "No, they are not independent"]
    right = V[0] if ind else V[1]
    other = V[1] if ind else V[0]
    fact = f"The proportions are {a}/{r1} = {dec(float(p1), 3)} and {b2}/{r2} = {dec(float(p2), 3)}."
    return say(rng, f"One of the {r1 + r2} in the table is chosen at random. Are the events “{x}” and “{u}” independent?", f"{right}, because {R[0]}.",
               [(f"{other}, because {R[1]}." if ind else f"{other}, because {alt}.", f"Independence is about proportions, not counts. {fact}" if ind else fact), (f"{other}, because {alt}." if ind else f"{other}, because the two events can happen together.", fact if ind else f"Overlapping events can be independent or not. {fact}"), (f"{right}, because the two events cannot happen together.", f"They can: {a} of the {r1 + r2} are in both.")],
               f"{fact} Knowing the row {'does not change' if ind else 'changes'} the probability of “{u}”.", table("Counts", [g, u, v, "Total"], [[x, str(a), str(r1 - a), str(r1)], [y, str(b2), str(r2 - b2), str(r2)]]))


def union_backward(rng, d):
    """A union and a conditional probability, solved for what is missing."""
    pa, pb_a = rng.choice([20, 25, 30, 40, 50, 60]), rng.choice([10, 20, 25, 30, 40, 50, 60, 75, 80])
    both = F(pa * pb_a, 10000)
    pb = F(rng.randint(3, 14) * 5, 100)
    A = F(pa, 100)
    union = A + pb - both
    if both >= pb or union >= 1 or both == A * pb or (1000 * both).denominator > 1:
        raise Degenerate
    D = lambda v: dec(float(v), 3)
    possible = lambda pairs: [(v, note) for v, note in pairs if 0 < v < 1]
    c1, c2, who = rng.choice([("owns a bicycle", "owns a car", "adults in a town"), ("plays a sport", "plays an instrument", "students at a school"), ("reads the news online", "reads a printed newspaper", "voters in a county")])
    lead = f"One of the {who} is chosen at random. Let A be the event that the person {c1} and B the event that the person {c2}."
    if rng.random() < 0.55:
        return val(rng, f"{lead} If P(A) = {D(A)}, P(A or B) = {D(union)} and P(B | A) = {D(F(pb_a, 100))}, what is P(B)?", pb,
                   possible([(union - A, "P(B) includes the people for whom both are true."), (both, "That is P(A and B)."), (F(pb_a, 100), "That is P(B | A), the probability of B among those in A only."), (union - A + F(pb_a, 100), "Multiply the conditional probability by P(A) before you use it."), (pb - both if pb - both != union - A else 1 - union, "P(B) includes the people for whom both are true."), (1 - A, "That is the probability that A does not happen."), (A + union - both if A + union - both < 1 else 1 - pb, "Solve P(A or B) = P(A) + P(B) − P(A and B) for P(B).")]),
                   f"P(A and B) = {D(A)}·{D(F(pb_a, 100))} = {D(both)}. From P(A or B) = P(A) + P(B) − P(A and B), P(B) = {D(union)} − {D(A)} + {D(both)} = {D(pb)}.", fmt=D)
    ans = both / pb
    if ans.denominator not in (1, 2, 4, 5, 8, 10, 20, 25, 40, 50, 100, 125, 200):
        raise Degenerate
    return val(rng, f"{lead} If P(A) = {D(A)}, P(B) = {D(pb)} and P(B | A) = {D(F(pb_a, 100))}, what is P(A | B)?", ans,
               possible([(F(pb_a, 100), "That is P(B | A). The question asks for P(A | B)."), (both, "That is P(A and B)."), (A, "The two events are not independent, so the condition matters."), (union, "That is P(A or B)."), (1 - ans, "That is the probability that A does not happen, given B."), (A * pb, "That would be P(A and B) if the events were independent."), (pb, "That is P(B).")]),
               f"P(A and B) = {D(A)}·{D(F(pb_a, 100))} = {D(both)}, and P(A | B) = {D(both)}/{D(pb)} = {D(ans)}.", fmt=D)


def rv_missing(rng, d):
    """Two unknown probabilities, two facts: the total and the mean."""
    xs = rng.choice([[0, 1, 2, 3], [1, 2, 3, 4], [0, 1, 2, 4], [0, 2, 4, 6], [0, 5, 10, 20]])
    cuts = sorted(rng.sample(range(1, 10), 3))
    w = [b - a for a, b in zip([0, *cuts], [*cuts, 10])]
    p = [F(v, 10) for v in w]
    i, j = sorted(rng.sample(range(4), 2))
    mu = sum(x * q for x, q in zip(xs, p))
    left = p[i] + p[j]
    if p[i] == p[j]:
        raise Degenerate
    want = rng.choice([i, j])
    oth = i if want == j else j
    known = sum(x * q for k, (x, q) in enumerate(zip(xs, p)) if k not in (i, j))
    what = rng.choice(["The number of repairs, X, that a shop makes on a random day", "The number of prizes, X, won on a random ticket", "The number of guests, X, at a random table"])
    cells = [("?" if k in (i, j) else dec(float(q))) for k, q in enumerate(p)]
    return val(rng, f"{what}, has the distribution in the table, with two probabilities missing. The mean of X is {dec(float(mu), 2)}. What is P(X = {xs[want]})?", p[want],
               [(p[oth], f"That is P(X = {xs[oth]})."), (left, "That is the sum of the two missing probabilities."), (left / 2, "The two missing probabilities need not be equal: use the mean."), (F(1, 4), "The four outcomes are not equally likely."), (p[want] + F(1, 10), "Check that the products add to the mean."), (p[want] - F(1, 10), "Check that the products add to the mean."), (p[want] + F(1, 20), "Check that the products add to the mean.")],
               f"The missing probabilities add to {dec(float(left))}. Their products with x must add to {dec(float(mu), 2)} − {dec(float(known), 2)} = {dec(float(mu - known), 2)}. Solving {xs[i]}a + {xs[j]}b = {dec(float(mu - known), 2)} with a + b = {dec(float(left))} gives P(X = {xs[want]}) = {dec(float(p[want]))}.",
               table("Distribution of X", ["x", "P(X = x)"], [[str(x), c] for x, c in zip(xs, cells)]), fmt=lambda v: dec(float(v), 3))


def rv_price(rng, d):
    """Set a price from an expected value."""
    N = rng.choice([200, 400, 500, 1000])
    big, small = rng.choice([200, 300, 500, 600]), rng.choice([20, 25, 40, 50])
    k = rng.choice([4, 5, 8, 10])
    ev = F(big + k * small, N)
    gain = F(rng.choice([1, 2, 3, 4]), 2)
    price = ev + gain
    if (price * 20).denominator > 1:
        raise Degenerate
    D = lambda v: f"${float(v):,.2f}"
    who = rng.choice(["A school band", "A volunteer fire company", "A library", "A youth theater"])
    return val(rng, f"{who} will sell {N} raffle tickets. One ticket wins ${big} and {k} others win ${small} each. What price for each ticket makes the expected profit {D(gain)} a ticket, if every ticket is sold?", price,
               [(ev, "At that price the expected profit is $0."), (gain, "The price must also cover the prizes."), (F(big + small, N) + gain, f"There are {k} of the smaller prizes."), (F(big + k * small, k + 1), "That is the mean prize among the winning tickets."), (F(big + k * small, N) * 2 + gain, "The prizes are paid once."), (gain - ev if gain > ev else ev * 2, "Add the expected prize to the profit, do not subtract it."), (F(big, N) + gain, "The smaller prizes count too.")],
               f"The expected prize for one ticket is ({big} + {k}·{small})/{N} = {D(ev)}. Adding a profit of {D(gain)} gives a price of {D(price)}.", fmt=D)


RV_MEAN = [("the number of children in a randomly chosen household in a town", "households", "children in it"), ("the number of typing errors on a randomly chosen page of a long manuscript", "pages", "errors on it"), ("the number of goals in a randomly chosen game of a league", "games", "goals in it"),
           ("the number of cars that a randomly chosen household in a county owns", "households", "cars")]


def rv_meaning_hard(rng, d):
    """A mean and a standard deviation of a count, in words."""
    what, noun, items = rng.choice(RV_MEAN)
    mu, sd = rng.choice([1.4, 1.7, 2.3, 2.6, 2.8, 3.2]), rng.choice([0.9, 1.1, 1.2, 1.3])
    unit = items.split()[0]
    st = {
        "mean": (f"Over a very large number of {noun}, the average number of {unit} is close to {mu}.", f"That describes a mean of {mu}."),
        "sd": (f"The number of {unit} typically differs from {mu} by about {sd}.", f"That describes the standard deviation, {sd}."),
        "most": (f"More {noun} have {round(mu)} {unit} than any other number.", "That describes the most likely value. The mean does not tell which value that is."),
        "half": (f"Half of the {noun} have more than {mu} {unit}, and half have fewer.", "That describes a median. The mean need not split the distribution in half."),
        "range": (f"No {noun[:-1]} has a number of {unit} more than {sd} away from {mu}.", f"That treats the standard deviation as a limit. Many values are farther than {sd} from the mean."),
    }
    ask_, key = rng.choice([(f"the mean, {mu}", "mean"), (f"the standard deviation, {sd}", "sd")])
    others = [k for k in st if k != key]
    if key == "mean":
        others = ["sd", "most", "half"]
    else:
        others = ["mean", "range", rng.choice(["most", "half"])]
    return say(rng, f"The random variable X is {what}. X has a mean of {mu} and a standard deviation of {sd}. Which statement interprets {ask_}?", st[key][0], [st[k] for k in others],
               f"The mean is the long-run average, and the standard deviation is a typical distance from it. Neither says anything about a single value for certain.")


def binomial_backward(rng, d):
    """From the mean and the standard deviation to n and p."""
    q = rng.choice([F(1, 5), F(1, 4), F(2, 5), F(3, 5), F(3, 4), F(4, 5), F(1, 2), F(9, 10), F(1, 10)])
    n = rng.choice([25, 36, 48, 50, 64, 75, 80, 100, 144, 150, 225, 400])
    p = 1 - q
    mu, var = n * p, n * p * q
    r = math.isqrt(int(var)) if var.denominator == 1 else 0
    if var.denominator > 1 or r * r != var or mu.denominator > 1:
        raise Degenerate
    want, ans = rng.choice([("p", p), ("n", F(n))])
    what = rng.choice(["the number of seeds that sprout in a tray", "the number of free throws a player makes in a practice session", "the number of customers in a sample who pay by card"])
    D = lambda v: dec(float(v), 2)
    if want == "p":
        wrong = [(q, "The variance divided by the mean is 1 − p."), (F(r) / mu, "Square the standard deviation first."), (F(r * r) / mu / 2, "The variance divided by the mean is 1 − p."), (1 - F(r) / mu, "Square the standard deviation first."), (F(1, 2), "Success and failure need not be equally likely."), (p * q, "That is the variance divided by n."), ((1 + p) / 2, "Check it: np(1 − p) should equal the variance."), (p / 2, "Check it: np(1 − p) should equal the variance.")]
    else:
        wrong = [(mu + var, "Find p first: 1 − p is the variance divided by the mean."), (mu / q, "Divide the mean by p, not by 1 − p."), (mu * r, "Find p first: 1 − p is the variance divided by the mean."), (2 * mu, "That would need p = 0.5."), (mu * mu / var if (mu * mu / var).denominator < 5 else n + 10, "Find p first: 1 − p is the variance divided by the mean."), (F(n, 2), "Check it: np should equal the mean."), (2 * n, "Check it: np should equal the mean.")]
    return val(rng, f"A binomial random variable X is {what}. It has a mean of {n_(mu)} and a standard deviation of {r}. What is the value of {want}, the {'probability of success on each trial' if want == 'p' else 'number of trials'}?", ans, wrong,
               f"The mean is np = {n_(mu)} and the variance is np(1 − p) = {r * r}. Dividing, 1 − p = {r * r}/{n_(mu)} = {D(q)}, so p = {D(p)} and n = {n_(mu)}/{D(p)} = {n}.", fmt=D)


SETTINGS = [
    ("The number of sixes in 20 rolls of a fair die", None),
    ("The number of the next 15 births at a hospital that are on a Monday, if every day is equally likely and births are independent", None),
    ("The number of heads when a bent coin that lands heads 60% of the time is tossed 12 times", None),
    ("The number of correct answers when a student guesses at random on 10 questions with 4 choices each", None),
    ("The number of rolls of a fair die until the first six appears", "The number of trials is not fixed in advance."),
    ("The number of coin tosses needed to get 5 heads with a fair coin", "The number of trials is not fixed in advance."),
    ("The number of aces in 5 cards dealt from a standard deck without replacement", "Each card dealt changes the chance for the next, and 5 is not small beside 52."),
    ("The number of girls in a committee of 4 chosen at random from 6 girls and 5 boys", "Each choice changes the chance for the next, and 4 is not small beside 11."),
    ("The number of days in the next 10 on which it rains, when a rainy day is often followed by another", "The trials are not independent."),
    ("The number of free throws a tiring player makes in 30 tries, with the chance of success falling as the player tires", "The probability of success is not the same for every trial."),
    ("The number of made shots in 12 tries, 6 from close range and 6 from far away", "The probability of success is not the same for every trial."),
    ("The total number of points when a fair die is rolled 10 times", "Each roll has six outcomes that are added. Nothing is counted as a success or a failure."),
]


def binomial_setting(rng, d):
    """Three settings break a condition each; one meets them all."""
    good, bad = [s for s in SETTINGS if s[1] is None], [s for s in SETTINGS if s[1]]
    if rng.random() < 0.6:
        right = rng.choice(good)
        wrong = {}
        for s in rng.sample(bad, len(bad)):
            wrong.setdefault(s[1], s)
        return say(rng, "Which random variable has a binomial distribution?", right[0], list(wrong.values())[:4], "The number of trials is fixed, each trial is a success or a failure, the trials are independent, and the probability of success is the same for all of them.")
    s = rng.choice(bad)
    reasons = {"The number of trials is not fixed in advance.": "The number of trials is not fixed.", "Each card dealt changes the chance for the next, and 5 is not small beside 52.": "The trials are not independent.", "Each choice changes the chance for the next, and 4 is not small beside 11.": "The trials are not independent.",
               "The trials are not independent.": "The trials are not independent.", "The probability of success is not the same for every trial.": "The probability of success changes from trial to trial.", "Each roll has six outcomes that are added. Nothing is counted as a success or a failure.": "The variable does not count successes."}
    allr = ["The number of trials is not fixed.", "The trials are not independent.", "The probability of success changes from trial to trial.", "The variable does not count successes."]
    notes = ["The number of trials is known before the first one.", "One trial does not affect the others here.", "Each trial has the same probability of success.", "The variable is a number of successes."]
    r = reasons[s[1]]
    if s[1].startswith("Each c") or "rainy" in s[0]:                    # without independence the chance also moves from trial to trial: one of the two at a time
        opts = [(o, n) for o, n in zip(allr, notes) if o not in (r, allr[2])] + [("The probability of success is not known.", "It can be worked out or estimated. A binomial variable does not need p to be known.")]
    elif r == allr[2]:
        opts = [(o, n) for o, n in zip(allr, notes) if o not in (r, allr[1])] + [("The probability of success is not 0.5.", "A binomial variable may have any probability of success.")]
    else:
        opts = [(o, n) for o, n in zip(allr, notes) if o != r]
    if "until" in s[0] or "needed" in s[0]:
        opts = [(o, "This variable counts trials, not successes, because the trials go on until a goal is reached. The missing condition is a fixed number of trials.") if o == allr[3] else (o, n) for o, n in opts if o != allr[3]] + [("The probability of success is not 0.5." if "die" in s[0] else "The number of trials is too small.", "A binomial variable may have any probability of success." if "die" in s[0] else "A binomial variable may have any fixed number of trials.")]
    return say(rng, f"{s[0]}: why is this not a binomial random variable?", r, opts, s[1] + " A binomial variable counts the successes in a fixed number of independent trials with one probability of success.")


def binomial_surprise(rng, d):
    """How far is the count from what the claim predicts?"""
    n, p = rng.choice([(100, F(1, 2)), (400, F(1, 2)), (100, F(1, 5)), (400, F(1, 5)), (100, F(4, 5)), (225, F(1, 5)), (150, F(2, 5)), (300, F(1, 4)), (100, F(9, 10)), (900, F(1, 10)), (600, F(2, 5)), (64, F(1, 2)), (144, F(1, 2))])
    mu, var = n * p, n * p * (1 - p)
    sd = math.isqrt(int(var))
    if var.denominator > 1 or sd * sd != var:
        raise Degenerate
    big = rng.random() < 0.5
    z = rng.choice([2.5, 3, 3.5] if big else [0.5, 1]) * rng.choice([1, -1])
    x = F(mu) + F(z) * sd
    if x.denominator > 1 or not 0 < x < n:
        raise Degenerate
    claim, count = rng.choice([("A seed company claims that {p}% of its seeds sprout. In a random sample of {n} seeds, {x} sprout.", "sprout"), ("A game's box says that players win {p}% of the time. In {n} games, there are {x} wins.", "win"), ("A shop claims that {p}% of its orders arrive the next day. In a random sample of {n} orders, {x} do.", "arrive")])
    side = "above" if z > 0 else "below"
    Z = n_(abs(z))
    O = lambda a, s: f"{a}, because the count is {s} the expected {n_(mu)}."
    yes, no = "Yes", "No"
    r = f"{Z} standard deviation{'' if abs(z) == 1 else 's'} {side}"
    far = f"{dec(abs(float(x - mu)) / float(var), 2)} standard deviations {side}"
    if dec(abs(float(x - mu)) / float(var), 2) in ("0", "1", Z):
        raise Degenerate
    right = yes if big else no
    return say(rng, claim.format(p=n_(100 * p), n=n, x=n_(x)) + " Is this result surprising if the claim is true?", O(right, r),
               [(O(no if big else yes, r), "A count more than about 2 standard deviations from the mean is unusual. A smaller distance is not."), (O(no if big else yes, far), f"The standard deviation is √({n_(var)}) = {sd}, not {n_(var)}."), (O(right, far), f"The standard deviation is √({n_(var)}) = {sd}, not {n_(var)}.")],
               f"If the claim is true, the mean is {n}·{dec(float(p))} = {n_(mu)} and the standard deviation is √({n_(mu)}·{dec(float(1 - p))}) = {sd}. The count {n_(x)} is {n_(abs(x - mu))} away, or {Z} standard deviation{'' if abs(z) == 1 else 's'}, which is {'unusual' if big else 'ordinary variation'}.")


def se_size(rng, d):
    """The sample size behind a standard deviation."""
    if rng.random() < 0.5:
        s, n = rng.choice([12, 15, 18, 20, 24, 30, 36, 40]), rng.choice([16, 25, 36, 64, 100, 144])
        se = F(s, math.isqrt(n))
        if se.denominator not in (1, 2, 4, 5):
            raise Degenerate
        what = rng.choice(["the weights of parcels, in ounces,", "the ages of members of a large club, in years,", "the lengths of phone calls, in minutes,"])
        return val(rng, f"In a population, {what} have a standard deviation of {s}. For random samples of size n, the sampling distribution of the sample mean has a standard deviation of {n_(se)}. What is n?", n,
                   [(math.isqrt(n), "That is √n. Square it."), (F(s) / se / 2, "The standard deviation of the sample mean is σ/√n."), (s * se, "Divide the two standard deviations, do not multiply them."), (F(n, 2), "Substitute it in σ/√n to check."), (2 * n, "Substitute it in σ/√n to check."), (n * n if n < 40 else 4 * n, "Square the ratio of the standard deviations once."), (n - 1, "The formula uses n, not n − 1.")],
                   f"{s}/√n = {n_(se)}, so √n = {s}/{n_(se)} = {math.isqrt(n)} and n = {n}.", fmt=lambda v: dec(float(v), 1))
    n, k = rng.choice([25, 40, 50, 60, 80, 100, 120]), rng.choice([2, 3, 4, 5])
    frac_ = {2: "half", 3: "one third", 4: "one fourth", 5: "one fifth"}[k]
    stat = rng.choice(["sample mean", "sample proportion"])
    return val(rng, f"For random samples of size {n} from a very large population, the sampling distribution of the {stat} has a certain standard deviation. What sample size would make that standard deviation {frac_} as large?", n * k * k,
               [(n * k, f"The standard deviation depends on √n, so n must grow by a factor of {k}²."), (F(n, k), "A smaller sample gives a larger standard deviation."), (F(n, k * k), "A smaller sample gives a larger standard deviation."), (n + k * k, "Multiply the sample size by a factor; do not add to it."), (n * k * k * k, f"The factor for n is {k}², not {k}³."), (n * n if n * n != n * k * k else n * n + n, "The factor does not depend on n."), (n * (k * k + 1), f"The factor for n is exactly {k}²."), (2 * n * k * k, f"The factor for n is exactly {k}².")],
               f"The standard deviation is proportional to 1/√n. To divide it by {k}, multiply n by {k}² = {k * k}: {n}·{k * k} = {n * k * k}.", fmt=lambda v: dec(float(v), 1))


def mean_not_one(rng, d):
    """A probability for a mean, not for one value."""
    n = rng.choice([4, 9, 16, 25, 36, 64, 100])
    r = math.isqrt(n)
    se = rng.choice([1, 2, 3, 4, 5])
    s, mu = se * r, rng.randint(10, 60) * 5
    z = rng.choice([-2, -1, 1, 2])
    x = mu + z * se
    up = rng.random() < 0.5
    cum = TAIL[z]
    ans = 100 - cum if up else cum
    what, unit = rng.choice([("The weights of a kind of melon", "ounces"), ("The scores on a placement test", "points"), ("The lifetimes of a kind of battery", "hours")])
    P = lambda v: (v, dec(v, 1) + "%")
    phi = lambda t: 50 * (1 + math.erf(t / math.sqrt(2)))
    one = phi(z / r)
    one = 100 - one if up else one
    return val(rng, f"{what} are approximately normally distributed with a mean of {mu} {unit} and a standard deviation of {s} {unit}. In about what percent of random samples of size {n} is the sample mean {'greater' if up else 'less'} than {x} {unit}? Use the empirical rule (68–95–99.7).", P(ans),
               [(P(round(one, 1)), f"That is the percent of single values. The sample mean has a standard deviation of {s}/√{n} = {se}."), (P(100 - ans), f"That is the percent of samples with a mean {'less' if up else 'greater'} than {x}."), (P(50), f"{x} is not the mean of the sampling distribution."), (P({2.5: 5, 16: 32, 84: 68, 97.5: 95}[ans]), "That treats the two tails together. The question asks about one side."), (P({2.5: 16, 16: 2.5, 84: 97.5, 97.5: 84}[ans]), f"{x} is {abs(z)} standard deviation{'s' if abs(z) > 1 else ''} of the sample mean from {mu}."), (P(0.15) if ans < 50 else P(99.85), f"{x} is {abs(z)} standard deviation{'s' if abs(z) > 1 else ''} of the sample mean from {mu}.")],
               f"The sample mean has a mean of {mu} and a standard deviation of {s}/√{n} = {se}. {x} is {abs(z)} of these {'above' if z > 0 else 'below'} {mu}, so about {dec(ans, 1)}% of samples have a mean {'greater' if up else 'less'} than {x}.")


def sampling_shape(rng, d):
    """Shape and spread of a sampling distribution, for a small and a large sample."""
    n = rng.choice([4, 9, 36, 100, 144])
    way = rng.choice(["right", "left"])
    if way == "right":
        s, mu = rng.choice([12, 18, 24, 30, 36, 60]), rng.randint(20, 80)
        what = rng.choice(["The amounts, in dollars, spent by customers at a store", "The times, in minutes, that visitors stay at a website", "The incomes, in thousands of dollars, of workers in a county"])
    else:
        s, mu = rng.choice([9, 12, 15, 18]), rng.randint(74, 84)
        what = rng.choice(["The scores, out of 100, on an easy test", "The ages, in years, at death of people in a country", "The percents of lessons attended by the students of a college"])
    r = math.isqrt(n)
    if s % r:
        raise Degenerate
    big = n >= 30
    shape = ("approximately normal", f"skewed to the {way}")
    f = shape if big else shape[::-1]
    O = lambda a, b: f"It is {a}, with a standard deviation of {n_(b)}."
    return say(rng, f"{what} have a distribution that is strongly skewed to the {way}, with a mean of {mu} and a standard deviation of {s}. Which describes the sampling distribution of the mean of random samples of size {n}?", O(f[0], F(s, r)),
               [(O(f[0], s), f"The standard deviation of the sample mean is {s}/√{n}."), (O(f[1], F(s, r)), "The central limit theorem needs a large sample, commonly at least 30." if not big else f"A sample of {n} is large enough for the central limit theorem, whatever the shape of the population."), (O(f[1], s), f"Check both the shape for samples of size {n} and the standard deviation, {s}/√{n}.")],
               f"The standard deviation is {s}/√{n} = {n_(F(s, r))}. With n = {n}, " + ("the sample is large, and the central limit theorem makes the distribution approximately normal." if big else f"the sample is small, so the sampling distribution keeps some of the skewness of the population."))


# =========================================================================== Unit 3

CLAIMS = [("adults in the state", "favor a new stadium"), ("students at the college", "live on campus"), ("households in the county", "own a dog"), ("customers of the bank", "use its app every week"), ("drivers in the city", "have been in a crash")]


def margin(z, ph, n):
    """The margin of error for a proportion, as printed (three decimals)."""
    ph = float(ph)
    return F(round(1000 * z * math.sqrt(ph * (1 - ph) / n)), 1000)


def interval_backward(rng, d):
    """From a printed interval to what produced it."""
    n = rng.choice([100, 200, 300, 400, 500, 600, 800, 900])
    ph = F(rng.randint(3, 17), 20)
    me = margin(1.96, ph, n)
    lo, hi = ph - me, ph + me
    pop, verb = rng.choice(CLAIMS)
    D = lambda v: dec(float(v), 3)
    kind = rng.choice(["count", "level", "size"])
    if kind == "count":
        x = ph * n
        if x.denominator > 1:
            raise Degenerate
        return val(rng, f"A 95% confidence interval for the proportion of {pop} who {verb} is {D(lo)} to {D(hi)}. It comes from a random sample of {n}. How many people in the sample {verb}?", x,
                   [(round(lo * n), "That uses the lower end of the interval. The sample proportion is in the middle."), (round(hi * n), "That uses the upper end of the interval. The sample proportion is in the middle."), (round(2 * me * n), "That uses the width of the interval."), (n - x, f"That is the number who do not {verb}."), (round(F(95, 100) * n), "95% is the confidence level, not a share of the sample."), (round(me * n), "That uses the margin of error."), (F(n, 2), "Find the sample proportion from the interval.")],
                   f"The sample proportion is the middle of the interval, ({D(lo)} + {D(hi)})/2 = {D(ph)}. Then {D(ph)}·{n} = {n_(x)}.", fmt=lambda v: dec(float(v), 0))
    if kind == "size":
        k = rng.choice([2, 3])
        if (me * 1000 / k).denominator > 1:
            raise Degenerate
        width = 2 * me
        return val(rng, f"A 95% confidence interval for the proportion of {pop} who {verb} is {D(lo)} to {D(hi)}. It comes from a random sample of {n}. If a new sample gave the same sample proportion, about how large would it have to be for the margin of error to be {D(me / k)}?", n * k * k,
                   [(n * k, f"The margin of error depends on √n, so n must grow by a factor of {k}²."), (n * k * k * 4, f"The margin of error is half the width of the interval, {D(me)}, not {D(width)}."), (F(n, k * k), "A smaller sample gives a larger margin of error."), (F(n, k), "A smaller sample gives a larger margin of error."), (n * k * k * k, f"The factor for n is {k}²."), (2 * n * k, f"The factor for n is {k}² = {k * k}.") if k == 3 else (6 * n, "The factor for n is 2² = 4."), (n + n // k, "Work out the factor from the two margins of error.")],
                   f"The margin of error is ({D(hi)} − {D(lo)})/2 = {D(me)}. To divide it by {k}, multiply n by {k}² = {k * k}: {n * k * k}.", fmt=lambda v: dec(float(v), 0))
    z, lev = rng.choice([(1.645, 90), (2.576, 99)])
    new = float(me) * z / 1.96
    R = lambda c, e: (float(c) - e, f"{float(c) - e:.3f} to {float(c) + e:.3f}")
    c = float(ph)
    if c - new <= 0.02 or c + 2 * float(me) >= 0.99:
        raise Degenerate
    opts = [(R(ph, float(me) * 1.96 / z), f"The interval must get {'narrower' if lev < 95 else 'wider'} when the confidence level {'falls' if lev < 95 else 'rises'}."), (R(ph, float(me)), "The critical value changes with the confidence level."), (R(ph, float(me) * lev / 95), "The margin of error is proportional to the critical value, not to the confidence level."), (R(ph, 2 * new), "The margin of error is half the width of the interval."), (R(lo, new), "The middle of the interval is the sample proportion, and it stays the same.")]
    seen, wrong = {R(ph, new)[1]}, []
    for (v, t), note in opts:
        if t not in seen:
            seen.add(t)
            wrong.append((t, note))
    return say(rng, f"A 95% confidence interval for the proportion of {pop} who {verb} is {D(lo)} to {D(hi)}. The critical value for 95% is z* = 1.96, and for {lev}% it is z* = {z}. What is the {lev}% confidence interval from the same sample?", R(ph, new)[1], wrong,
               f"The sample proportion is {D(ph)} and the margin of error {D(me)} = 1.96·SE, so SE = {float(me) / 1.96:.4f}. The new margin is {z}·SE = {new:.3f}.")


def confidence_meaning(rng, d):
    """The level describes the method; the interval describes the parameter."""
    pop, verb = rng.choice(CLAIMS)
    lev = rng.choice([90, 95, 99])
    n = rng.choice([200, 400, 500, 800])
    ph = rng.randint(30, 65)
    me = round(100 * margin({90: 1.645, 95: 1.96, 99: 2.576}[lev], F(ph, 100), n))
    lo, hi = ph - me, ph + me
    I = f"0.{lo} to 0.{hi}"
    T = {
        "level": (f"In repeated samples of this size, about {lev}% of the intervals made this way would contain the true proportion.", "That describes the confidence level: how often the method works."),
        "interval": (rng.choice([f"We are {lev}% confident that between 0.{lo} and 0.{hi} of all {pop} {verb}.", f"We are {lev}% confident that the interval from 0.{lo} to 0.{hi} contains the true proportion of all {pop} who {verb}."]), "That interprets this one interval. The confidence level describes the method that produced it."),
        "samples": (f"In repeated samples of this size, about {lev}% of the sample proportions would lie between 0.{lo} and 0.{hi}.", "The interval is about the population proportion. Other samples have their own proportions and their own intervals."),
        "prob": (f"The probability that the true proportion of {pop} who {verb} lies between 0.{lo} and 0.{hi} is 0.{lev}.", "The true proportion is a fixed number, and it is either in this interval or not. The chance belongs to the method."),
        "people": (f"About {lev}% of all {pop} {verb}, with a margin of error that reaches from 0.{lo} to 0.{hi}.", "The confidence level is not a percent of the population."),
    }
    key = rng.choice(["level", "interval"])
    q = f"What does the {lev}% confidence level mean?" if key == "level" else "Which is a correct interpretation of this interval?"
    others = ["samples", "prob", "interval" if key == "level" else "people"]
    if key == "interval":
        others = ["samples", "prob", "people"]
    return say(rng, f"From a random sample of {n} {pop}, a {lev}% confidence interval for the proportion who {verb} is {I}. {q}", T[key][0], [T[k] for k in others],
               "The parameter is fixed, and the interval varies from sample to sample. " + (f"The method captures the parameter in about {lev}% of samples." if key == "level" else f"We state confidence in this interval because the method captures the parameter in about {lev}% of samples."))


def interval_claim(rng, d):
    """Does the interval support a claim about the population?"""
    pop, verb = rng.choice(CLAIMS)
    target = rng.choice([25, 30, 40, 50, 60, 75])
    inside = rng.random() < 0.5
    ph = target + (rng.choice([1, 2, 3]) if inside else rng.choice([6, 7, 8]))
    me = rng.choice([4, 5])
    lo, hi = ph - me, ph + me
    word = {25: "a quarter", 30: "30%", 40: "40%", 50: "half", 60: "60%", 75: "three quarters"}[target]
    lv = rng.choice([90, 95, 99])
    r_in, r_out, r_ph = f"the interval includes values of 0.{target} and below", f"every value in the interval is greater than 0.{target}", f"the sample proportion is greater than 0.{target}"
    yes, no = "Yes", "No"
    right = f"{no}, because {r_in}." if inside else f"{yes}, because {r_out}."
    wrong = [(f"{yes}, because {r_ph}.", "The sample proportion alone does not allow for sampling variability. Look at the whole interval."), (f"{yes}, because {r_out}.", f"The interval begins at 0.{lo}.")] if inside else [(f"{no}, because {r_in}.", f"The interval begins at 0.{lo}."), (f"{no}, because a sample cannot give evidence about all {pop}.", "A random sample can: the interval allows for sampling variability.")]
    wrong.append((f"{no}, because the confidence level is only {lv}%, not 100%.", f"No interval from a sample has a confidence level of 100%. Evidence at the {lv}% level can still be convincing.") if not inside else (f"{no}, because the interval does not include 0.{target}.", f"0.{target} lies between 0.{lo} and 0.{hi}."))
    return say(rng, f"From a random sample, a {lv}% confidence interval for the proportion of {pop} who {verb} is 0.{lo} to 0.{hi}. The conditions for the procedure are met. Does the interval give convincing evidence that more than {word} of all {pop} {verb}?", right, wrong,
               f"The values in the interval are the plausible ones. " + (f"Some of them, from 0.{lo} to 0.{target}, are not greater than 0.{target}, so the claim is not established." if inside else f"All of them are greater than 0.{target}."))


def p_value_meaning(rng, d):
    """What a P-value is a probability of."""
    pop, verb = rng.choice(CLAIMS)
    p0 = rng.choice([20, 25, 30, 40, 50, 60])
    up = rng.random() < 0.6
    ph = p0 + (rng.choice([3, 4, 5]) if up else -rng.choice([3, 4, 5]))
    n = rng.choice([200, 300, 400, 500])
    tail = (1 - math.erf(abs(ph - p0) / 100 / math.sqrt(p0 * (100 - p0) / 10000 / n) / math.sqrt(2))) / 2
    P = f"{tail:.2f}"
    if not 0.015 <= tail <= 0.3:
        raise Degenerate
    more = "greater" if up else "less"
    st = [(f"If the true proportion were 0.{p0}, there would be a {P} probability of a sample proportion of 0.{ph} or {'more' if up else 'less'}.", ""),
          (f"If the sample proportion is 0.{ph}, there is a {P} probability that the true proportion is 0.{p0}.", "A P-value is computed by assuming that H₀ is true. It is not the probability of H₀."),
          (f"If the true proportion were 0.{p0}, there would be a {P} probability of a sample proportion of exactly 0.{ph}.", "The P-value includes every result at least as extreme as the one observed."),
          (f"If the true proportion were 0.{ph}, there would be a {P} probability of a sample proportion of 0.{p0} or {'less' if up else 'more'}.", "The P-value assumes that H₀ is true, and H₀ gives the value 0." + str(p0) + "."),
          (f"If H₀ is rejected, there is a {P} probability that the true proportion is not {more} than 0.{p0}.", "The P-value is not the probability that a decision is wrong.")]
    return say(rng, f"To test H₀: p = 0.{p0} against Hₐ: p {'>' if up else '<'} 0.{p0}, where p is the proportion of all {pop} who {verb}, a random sample of {n} is taken. The sample proportion is 0.{ph}, and the P-value is {P}. Which is the correct interpretation of the P-value?", st[0][0], st[1:],
               f"The P-value starts from H₀, that p = 0.{p0}, and gives the probability of a sample proportion at least as far in the direction of Hₐ as 0.{ph}.")


# (scene, H0 in words, Ha in words, action if Ha is believed, action otherwise)
ERRORS = [
    ("A school will replace its math software if there is convincing evidence that more than 30% of students cannot open it at home.", "more than 30% of students cannot open it", "30% or fewer cannot open it", "replaces the software", "keeps the software"),
    ("A toy maker will stop a machine if there is convincing evidence that more than 2% of its toys are faulty.", "more than 2% of the toys are faulty", "2% or fewer of the toys are faulty", "stops the machine", "keeps the machine running"),
    ("A city will add buses to a route if there is convincing evidence that more than 40% of riders have to stand.", "more than 40% of riders have to stand", "40% or fewer have to stand", "adds buses", "adds no buses"),
    ("A clinic will adopt a new reminder system if there is convincing evidence that fewer than 15% of patients miss visits with it.", "fewer than 15% of patients miss visits with it", "15% or more miss visits with it", "adopts the system", "does not adopt the system"),
    ("A park will close a trail if there is convincing evidence that more than 10% of its trees are diseased.", "more than 10% of the trees are diseased", "10% or fewer of the trees are diseased", "closes the trail", "leaves the trail open"),
]


def error_in_context(rng, d):
    """Each error is a decision and a truth that do not match."""
    scene, ha, h0, act, rest = rng.choice(ERRORS)
    who = scene.split(" will ")[0].replace("A ", "The ", 1)
    O = lambda a, t: f"{who} {a}, and in fact {t}."
    k = rng.choice(["I", "II"])
    right, note = (O(act, h0), "") if k == "I" else (O(rest, ha), "")
    opts = [(O(act, h0), "That is a Type I error: H₀ is rejected although it is true."), (O(rest, ha), "That is a Type II error: H₀ is not rejected although it is false."), (O(act, ha), "That decision is correct: H₀ is false, and it is rejected."), (O(rest, h0), "That decision is correct: H₀ is true, and it is not rejected.")]
    return say(rng, f"{scene} A random sample is taken and a significance test is carried out. Which describes a Type {k} error?", right, [o for o in opts if o[0] != right],
               f"Hₐ is that {ha}. " + ("A Type I error is to find convincing evidence for Hₐ when it is not true." if k == "I" else "A Type II error is to fail to find convincing evidence for Hₐ when it is true."))


def power_change(rng, d):
    """What raises power, and at what price."""
    p0 = rng.choice([20, 30, 40, 50, 60])
    n, a = rng.choice([100, 150, 200]), rng.choice([("0.05", "0.01", "0.10")])
    tr = p0 + rng.choice([4, 5, 6])
    scene = f"A test of H₀: p = 0.{p0} against Hₐ: p > 0.{p0} is planned with a random sample of {n} and a significance level of α = {a[0]}. Suppose that the true value of p is 0.{tr}."
    bigger, smaller = f"A sample of {4 * n} instead of {n}", f"A sample of {n // 2} instead of {n}"
    upa, downa = f"A significance level of {a[2]} instead of {a[0]}", f"A significance level of {a[1]} instead of {a[0]}"
    near, far = f"A true value of p of 0.{p0 + 2} instead of 0.{tr}", f"A true value of p of 0.{tr + 4} instead of 0.{tr}"
    kind = rng.choice(["up", "down", "free"])
    N = {bigger: "A larger sample raises the power.", smaller: "A smaller sample lowers the power.", upa: "A larger α makes it easier to reject H₀, which raises the power.", downa: "A smaller α makes it harder to reject H₀, which lowers the power.", near: "A true value closer to the one in H₀ is harder to detect, which lowers the power.", far: "A true value farther from the one in H₀ is easier to detect, which raises the power."}
    if kind == "free":
        right = bigger
        wrong = [(upa, "That lowers the probability of a Type II error, but it raises the probability of a Type I error, which is α."), (downa, "That lowers the probability of a Type I error and raises the probability of a Type II error."), (smaller, "A smaller sample raises the probability of a Type II error.")]
        return say(rng, f"{scene} Which change to the plan would lower the probability of a Type II error without raising the probability of a Type I error?", right, wrong, "The probability of a Type I error is α, which stays the same. A larger sample lowers the standard error, so the test detects the difference more often: the power rises and the probability of a Type II error falls.")
    ups, downs = [bigger, upa, far], [smaller, downa, near]
    right = rng.choice(ups if kind == "up" else downs)
    return say(rng, f"{scene} Which of these, with nothing else changed, would make the power of the test {'greater' if kind == 'up' else 'less'}?", right, [(o, N[o]) for o in (downs if kind == "up" else ups)],
               f"{N[right]} Power is the probability of rejecting H₀ when it is false.")


TWO_GROUPS = [("adults under 30", "adults 30 and older", "rent their homes"), ("city residents", "rural residents", "own a bicycle"), ("ninth graders", "twelfth graders", "eat breakfast every day"), ("weekday visitors", "weekend visitors", "buy a guidebook")]


def two_prop_interval(rng, d):
    """Read direction and size from an interval for a difference."""
    a, b, verb = rng.choice(TWO_GROUPS)
    neg = rng.random() < 0.5
    lo = rng.randint(2, 9)
    hi = lo + rng.randint(5, 12)
    lev = rng.choice([90, 95, 99])
    f = lambda v: f"{v / 100:.2f}"
    I = f"−{f(hi)} to −{f(lo)}" if neg else f"{f(lo)} to {f(hi)}"
    O = lambda x, y, kind: f"The proportion who {verb} is {f(lo)} to {f(hi)} {kind} among {x} than among {y}."
    more = O(b, a, "higher") if neg else O(a, b, "higher")
    less = O(a, b, "higher") if neg else O(b, a, "higher")
    lead, trail = (b, a) if neg else (a, b)
    return say(rng, f"Independent random samples are taken from two populations. Let p₁ be the proportion of {a} who {verb}, and p₂ the proportion of {b} who do. A {lev}% confidence interval for p₁ − p₂ is {I}. Which conclusion does the interval support, with {lev}% confidence?", more,
               [(less, f"Check the order of subtraction: p₁ − p₂ is {'negative' if neg else 'positive'} throughout the interval."), (f"The proportion who {verb} may well be the same among {a} and among {b}, because samples vary.", "The interval does not contain 0, so equal proportions are not plausible."), (f"Between {f(lo)} and {f(hi)} of the {lead} {verb}, more than for the {trail}.", "The interval estimates a difference between two proportions, not one of the proportions.")],
               f"Every value of p₁ − p₂ in the interval is {'negative, so p₂ is greater' if neg else 'positive, so p₁ is greater'}, by between {f(lo)} and {f(hi)}.")


def two_prop_setup(rng, d):
    """Pooled for the test of equality, separate for the interval."""
    n1, n2 = rng.sample([100, 150, 200, 250, 300, 400], 2)
    p1, p2 = rng.sample([20, 24, 30, 36, 40, 44, 50, 56, 60], 2)
    x1, x2 = F(n1 * p1, 100), F(n2 * p2, 100)
    pooled = (x1 + x2) / (n1 + n2)
    if x1.denominator > 1 or x2.denominator > 1 or (pooled * 1000).denominator > 1 or abs(p1 - p2) < 6 or pooled == F(p1 + p2, 200):
        raise Degenerate
    D = lambda v: dec(float(v), 3)
    P, A, B = D(pooled), D(F(p1, 100)), D(F(p2, 100))
    q = lambda v: D(1 - F(v))
    test = f"√({P}·{q(pooled)}·(1/{n1} + 1/{n2}))"
    ci = f"√({A}·{q(F(p1, 100))}/{n1} + {B}·{q(F(p2, 100))}/{n2})"
    avg = D(F(p1 + p2, 200))
    w_avg = f"√({avg}·{q(F(p1 + p2, 200))}·(1/{n1} + 1/{n2}))"
    w_sum = f"√({P}·{q(pooled)}/{n1 + n2})"
    a, b, verb = rng.choice(TWO_GROUPS)
    se = lambda t: sum(v * (1 - v) / size for v, size in t)
    a_, b_, m_ = F(p1, 100), F(p2, 100), F(p1 + p2, 200)
    same, apart, middle = se([(pooled, n1), (pooled, n2)]), se([(a_, n1), (b_, n2)]), se([(m_, n1), (m_, n2)])
    if min(abs(middle / same - 1), abs(middle / apart - 1), abs(same / apart - 1)) < 0.01:
        raise Degenerate                        # two of the expressions would have nearly the same value
    isTest = rng.random() < 0.5
    purpose = "the test statistic for H₀: p₁ = p₂" if isTest else "a confidence interval for p₁ − p₂"
    right = test if isTest else ci
    wrong = [(ci if isTest else test, "The test assumes that p₁ = p₂, so the two samples are combined to estimate one common proportion." if isTest else "An interval does not assume that the proportions are equal, so each sample keeps its own."), (w_avg, "The combined proportion weights the samples by size. It is not the average of the two proportions." if isTest else "An interval uses each sample proportion with its own sample size."), (w_sum, "Each sample contributes its own variability: use 1/n₁ + 1/n₂, not 1/(n₁ + n₂)." if isTest else "Each sample contributes its own variability, with its own proportion and size.")]
    return say(rng, f"In independent random samples, {n_(x1)} of {n1} {a} and {n_(x2)} of {n2} {b} {verb}. Which expression is the standard error used for {purpose}?", right, wrong,
               (f"Under H₀ the proportions are equal. The combined estimate is ({n_(x1)} + {n_(x2)})/({n1} + {n2}) = {P}, and it is used for both samples." if isTest else f"The sample proportions are {A} and {B}. Their variances, p̂(1 − p̂)/n, are worked out separately and added."))


CHI = [("students", "grade level", ("Ninth", "Twelfth"), "favorite season", "the school"), ("shoppers", "type of store", ("Grocery", "Hardware"), "way of paying", "the town"), ("patients", "clinic", ("North", "South"), "rating of care", "the county"), ("birds", "habitat", ("Marsh", "Field"), "type of nest", "the reserve")]


def chi_design(rng, d):
    """Homogeneity or independence: it depends on how the data were collected."""
    who, var, (a, b), resp, place = rng.choice(CHI)
    one = rng.random() < 0.5
    n = rng.choice([200, 300, 400])
    how = f"One random sample of {n} {who} is taken from {place}, and each is classified by {var} ({a} or {b}) and by {resp} (four categories)." if one else f"Separate random samples of {n // 2} {who} are taken for each {var} ({a} and {b}) in {place}, and each of the {who} is classified by {resp} (four categories)."
    ind = f"{var} and {resp} are independent among {who} in {place}"
    hom = f"the distribution of {resp} is the same for each {var}"
    O = lambda t, h, df: f"A test for {t}, with {df} degrees of freedom. H₀: {h}."
    T = ("independence", ind) if one else ("homogeneity", hom)
    U = ("homogeneity", hom) if one else ("independence", ind)
    return say(rng, f"{how} Which chi-square test is appropriate?", O(*T, 3),
               [(O(*U, 3), f"There is {'one sample, classified in two ways' if one else 'a separate sample for each ' + var}. That calls for a test for {T[0]}."), (O(*T, 4 if rng.random() < .5 else 7), "The degrees of freedom are (rows − 1)(columns − 1) = 1·3."), (O(T[0], f"{var} and {resp} are associated among {who} in {place}" if one else f"the distribution of {resp} differs for each {var}", 3), "The null hypothesis states that there is no association or difference.")],
               f"{'One sample is classified by two variables, so the question is whether they are independent' if one else 'A separate sample is taken from each population, so the question is whether the distributions are the same'}. The table has 2 rows and 4 columns, which gives (2 − 1)(4 − 1) = 3 degrees of freedom.")


def chi_two_by_two(rng, d):
    """Compute the statistic for a small table and compare it with a critical value."""
    n = rng.choice([50, 100])
    a, b = rng.randint(4, n // 10 * 9 // 2 * 2 // 2 + 10), rng.randint(4, n // 2)
    if a == b or (a + b) % 10 and (a + b) % 4:
        raise Degenerate
    e = F(a + b, 2)
    if e.denominator > 1 or e < 5 or n - e < 5 or a >= n or b >= n:
        raise Degenerate
    chi = 2 * (a - e) ** 2 / e + 2 * (a - e) ** 2 / (n - e)
    half = (a - e) ** 2 / e + (a - e) ** 2 / (n - e)
    if abs(chi - F(384, 100)) < F(1, 4) or chi > 25 or chi < F(1, 10):
        raise Degenerate
    who, var, (x, y), _, _ = rng.choice(CHI)
    yes = chi > F(384, 100)
    D = lambda v: dec(float(v), 2)
    if D(half) == D(chi):
        raise Degenerate
    noun = {"students": ("Plays a sport", "Does not"), "shoppers": ("Has a coupon", "Does not"), "patients": ("Returned", "Did not"), "birds": ("Banded", "Not banded")}[who]
    O = lambda c, r: f"χ² = {D(c)}, and there {'is' if r else 'is not'} convincing evidence of a difference."
    return say(rng, f"Random samples of {n} {who} are taken for each {var}, with the results in the table. The critical value of chi-square for 1 degree of freedom at α = 0.05 is 3.84. What does the chi-square test show?", O(chi, yes),
               [(O(chi, not yes), f"Compare the statistic with 3.84: a larger value is evidence against H₀."), (O(half, yes), "Add the contributions of all four cells."), (O(half, not yes), "Add the contributions of all four cells, then compare the sum with 3.84.")],
               f"The expected counts are {n_(e)} and {n_(n - e)} in each row. Every observed count is {n_(abs(a - e))} away from its expected count, so χ² = 2·{n_((a - e) ** 2)}/{n_(e)} + 2·{n_((a - e) ** 2)}/{n_(n - e)} = {D(chi)}, which is {'greater' if yes else 'less'} than 3.84.",
               table("Observed counts", [var.split()[-1].capitalize(), *noun], [[x, str(a), str(n - a)], [y, str(b), str(n - b)]]))


# =========================================================================== Unit 4

PROCS = {
    "paired": "One-sample t interval for a mean difference",
    "two": "Two-sample t interval for a difference of means",
    "prop": "One-sample z interval for a proportion",
    "twoprop": "Two-sample z interval for a difference of proportions",
    "mean": "One-sample t interval for a mean",
}
PROC_NOTES = {
    "paired": "That needs two measurements on each unit, or matched pairs, and works with their differences.",
    "two": "That needs one numerical measurement on each unit in two independent groups.",
    "prop": "That is for one group and a yes-or-no variable.",
    "twoprop": "That is for a yes-or-no variable in two independent groups.",
    "mean": "That is for one numerical measurement on each unit in a single group.",
}
SCENES = [
    ("paired", "Forty typists each type one page on keyboard A and one on keyboard B, in random order. How much faster is one keyboard than the other, on average?"),
    ("paired", "The reaction times of 25 drivers are measured before and after a night without sleep. By how much does the mean reaction time change?"),
    ("paired", "In each of 30 sets of twins, one twin is assigned at random to a new diet and the other to the usual diet. How much does the diet change mean weight loss?"),
    ("paired", "On 35 randomly chosen days, a shop records the number of customers before noon and the number after noon. How large is the mean difference between the two?"),
    ("two", "Sixty volunteers are split at random into two groups. One group types a page on keyboard A and the other on keyboard B. How much faster is one keyboard, on average?"),
    ("two", "The weights of 45 randomly chosen apples from one orchard and 50 from another are recorded. By how much do the mean weights in the two orchards differ?"),
    ("two", "A random sample of 80 nurses and a separate random sample of 70 teachers report how many hours they slept. How far apart are the mean hours of sleep?"),
    ("twoprop", "Of 200 randomly chosen commuters who drive and 150 who take the train, 48 and 51 say that they are satisfied. How much do the satisfaction rates differ?"),
    ("twoprop", "Three hundred seeds are split at random between two soils, and the number that sprout in each is counted. By how much do the sprouting rates differ?"),
    ("prop", "In a random sample of 500 packages from a warehouse, 35 are damaged. What percent of all its packages are damaged?"),
    ("prop", "A random sample of 400 voters is asked whether each voted in the last town election. What share of all voters did?"),
    ("mean", "The battery life of 40 randomly chosen phones of one model is measured in hours. How long does the battery last, on average?"),
    ("mean", "A random sample of 60 customers is timed from joining the line to being served. How long is the average wait?"),
]


def choose_interval(rng, d):
    """Name the procedure from a description."""
    k = rng.choice(["paired", "paired", "two", "twoprop", "prop", "mean"])
    scene = rng.choice([s for kk, s in SCENES if kk == k])
    near = {"paired": ["two", "mean" if "changes" in scene else "twoprop", "prop"], "two": ["paired", "twoprop", "mean"], "twoprop": ["two", "prop", "paired"], "prop": ["mean", "twoprop", "paired"], "mean": ["prop", "paired", "two"]}[k]
    why = {"paired": "Each unit (or matched pair) gives two measurements that belong together, so the analysis uses the one sample of differences.", "two": "A numerical variable is measured once on each unit in two groups that have nothing to do with each other.", "twoprop": "The variable has two categories, and the two groups are independent.", "prop": "There is one sample, and each unit is either in the category or not.", "mean": "There is one sample, and each unit gives one number."}[k]
    return say(rng, f"{scene} Which procedure should be used to estimate the answer?", PROCS[k], [(PROCS[o], PROC_NOTES[o]) for o in near], why)


def t_conditions(rng, d):
    """Exactly one condition fails, or none does."""
    fail = rng.choice(["random", "ten", "shape", "none"])
    n = rng.choice([40, 45, 50, 60]) if fail != "shape" else rng.choice([9, 12, 15])
    small = fail != "shape" and rng.random() < 0.5
    if small:
        n = rng.choice([12, 15, 18])
    N = rng.choice([4, 5, 6]) * n if fail == "ten" else rng.choice([50, 80, 100]) * n
    what, unit, place = rng.choice([("weight of the pumpkins", "pumpkins", "in the field"), ("age of the members", "members", "in the club"), ("length of the trout", "trout", "in the hatchery"), ("price of the books", "books", "in the warehouse")])
    how = {"random": f"The first {n} {unit} that come to hand are measured"}.get(fail, f"A simple random sample of {n} {unit} is taken without replacement")
    shape = "A dotplot of the sample is strongly skewed, with one high outlier." if fail == "shape" else ("A dotplot of the sample shows no strong skewness and no outliers." if n < 30 else "A dotplot of the sample is skewed to the right.")
    opts = {"random": ("The random condition is not met", f"The {n} {unit} are a random sample."), "ten": ("The 10% condition is not met", f"{n} is no more than 10% of {N:,}."), "shape": ("The normality condition is not met", "With n = " + str(n) + (", at least 30, skewness in the sample is no obstacle." if n >= 30 else ", less than 30, the sample must show no strong skewness or outliers, and it shows none.")), "none": ("All of the conditions are met", "")}
    fault = {"random": f"The {n} {unit} were not chosen at random, so they may differ from the rest.", "ten": f"The sample is {pct(F(n, N), 0)} of the {N:,} {unit}. Sampling without replacement needs at most 10%.", "shape": f"With only {n} values, strong skewness and an outlier rule out a t procedure.", "none": f"The sample is random, {n} is less than 10% of {N:,}, and " + ("n is at least 30." if n >= 30 else "the small sample shows no strong skewness or outliers.")}[fail]
    wrong = [(opts[k][0], opts[k][1] if k != "none" else fault) for k in opts if k != fail]
    return say(rng, f"A t interval is planned for the mean {what} {place}. There are {N:,} {unit} {place}. {how}. {shape} Which statement about the conditions for the interval is true?", opts[fail][0], wrong, fault)


def t_interval_backward(rng, d):
    """From a t interval to the sample standard deviation, or to a new interval."""
    n, t = rng.choice([(9, 2.306), (16, 2.131), (25, 2.064), (36, 2.030), (64, 1.998), (100, 1.984)])
    r = math.isqrt(n)
    s = rng.randint(31, 149) / 10
    me = round(t * s / r, 2)
    m_ = rng.randint(30, 90)
    lo, hi = round(m_ - me, 2), round(m_ + me, 2)
    D = lambda v: f"{float(v):.1f}"
    what = rng.choice(["hours of battery life", "minutes to finish a puzzle", "ounces of milk in a pail", "pages read in a week"])
    ans = round(me * r / t, 1)
    return val(rng, f"From a random sample of size {n}, a 95% confidence interval for the mean number of {what} is {dec(lo, 2)} to {dec(hi, 2)}. The critical value is t* = {t:.3f}. What is the standard deviation of the sample, to the nearest tenth?", ans,
               [(round(2 * me * r / t, 1), "The margin of error is half the width of the interval."), (round(me / t, 1), "That is the standard error, s/√n. Multiply by √n."), (round(me * n / t, 1), f"The standard error is s/√{n}, not s/{n}."), (round(me, 1), "That is the margin of error."), (round(me * r, 1), "Divide the margin of error by t* first."), (round(me * t * r, 1), "Divide the margin of error by t*, do not multiply."), (round(me * math.sqrt(r) / t, 1), f"Multiply by √{n} = {r}.")],
               f"The margin of error is ({dec(hi, 2)} − {dec(lo, 2)})/2 = {dec(me, 2)}. It equals t*·s/√n, so s = {dec(me, 2)}·{r}/{t:.3f} ≈ {D(ans)}.", fmt=D)


def t_which_smallest(rng, d):
    """Four studies, one null value: which gives the strongest evidence?"""
    mu = rng.randint(4, 16) * 5
    names = ["Study 1", "Study 2", "Study 3", "Study 4"]
    rows, ts, gaps = [], [], []
    for nm in names:
        n = rng.choice([25, 36, 49, 64, 100])
        s = rng.choice([4, 6, 8, 10, 12])
        g = rng.choice([1, 2, 3, 4])
        rows.append([nm, str(mu + g), str(s), str(n)])
        ts.append(g * math.sqrt(n) / s)
        gaps.append((g, n, -s))
    order = sorted(ts)
    big = rng.random() < 0.6
    k = ts.index(max(ts) if big else min(ts))
    if order[3] - order[2] < 0.35 or order[1] - order[0] < 0.35:
        raise Degenerate
    # The largest gap alone, or the largest sample alone, must not give the answer away.
    lead = {max(range(4), key=lambda i: gaps[i][0]) if big else min(range(4), key=lambda i: gaps[i][0]), max(range(4), key=lambda i: gaps[i][1]) if big else min(range(4), key=lambda i: gaps[i][1])}
    if lead == {k}:
        raise Degenerate
    return say(rng, f"Four studies each test H₀: μ = {mu} against Hₐ: μ > {mu} with a t test on a random sample of their own. The table gives the sample mean, the sample standard deviation and the sample size. Which study has the {'smallest' if big else 'largest'} P-value?", names[k],
               [(names[i], f"Its test statistic is t = ({rows[i][1]} − {mu})/({rows[i][2]}/√{rows[i][3]}) = {dec(ts[i], 2)}.") for i in range(4) if i != k],
               "The statistics are t = " + ", ".join(dec(t, 2) for t in ts) + f" in order. The {'greatest t gives the smallest' if big else 'least t gives the largest'} P-value, since each sample is large enough for the degrees of freedom to matter little.",
               table("Results", ["Study", "Mean", "SD", "n"], rows))


def interval_and_test(rng, d):
    """A two-sided test read from an interval."""
    lev, al = rng.choice([(95, "0.05"), (99, "0.01"), (90, "0.10")])
    lo = rng.randint(20, 80) + rng.choice([0, .2, .5, .8])
    w = rng.choice([2.4, 3.6, 5, 6.2])
    hi = round(lo + w, 1)
    inside = rng.random() < 0.5
    mu = math.floor(lo) + (1 if inside else rng.choice([-1, -2])) if inside or rng.random() < 0.5 else math.ceil(hi) + 1
    if inside != (lo < mu < hi) or abs(mu - lo) < .15 or abs(mu - hi) < .15:
        raise Degenerate
    what = rng.choice(["the mean weight, in ounces, of loaves from a bakery", "the mean wait, in minutes, at a clinic", "the mean score on a trial exam"])
    r1, r2 = f"{mu} is in the interval", f"{mu} is not in the interval"
    rej, no = f"H₀ is rejected, and the P-value is less than {al}", f"H₀ is not rejected, and the P-value is greater than {al}"
    rt, rf = (r1, r2) if inside else (r2, r1)
    V, W = (no, rej) if inside else (rej, no)
    O = lambda v, r: f"{v}, because {r}."
    return say(rng, f"A {lev}% t confidence interval for {what} is {dec(lo, 1)} to {dec(hi, 1)}. The same data are used for a two-sided test of H₀: μ = {mu} at α = {al}. What is the result?", O(V, rt),
               [(O(W, rt), f"The values inside a {lev}% interval are those that a two-sided test at α = {al} does not reject."), (O(W, "0 is not in the interval"), f"The value to look for is the one in H₀, {mu}."), (O(V, rf), f"The interval runs from {dec(lo, 1)} to {dec(hi, 1)}.")],
               f"The interval holds the plausible values of μ. {mu} is {'one of them, so the test does not reject H₀' if inside else 'not one of them, so the test rejects H₀'} at α = {al} = 1 − 0.{lev}.")


# =========================================================================== Unit 5

def correlation_changes(rng, d):
    """What a change of units, a swap or a reversal does to r."""
    r = rng.choice([-1, 1]) * rng.choice([0.4, 0.5, 0.6, 0.7, 0.8, 0.9])
    x, y, ux, uy = rng.choice([("the length of a trail", "the time to walk it", "miles", "hours"), ("the height of a tree", "the width of its trunk", "feet", "inches")] if r > 0 else [("the depth of a pond", "the temperature at the bottom", "feet", "degrees"), ("the age of a car", "its price", "years", "hundreds of dollars")])
    ch, ans, why = rng.choice([
        (f"Every value of x is converted to another unit by multiplying it by {n_(rng.choice([1.6, 0.3, 12, 2.5]))}.", r, "A change of units leaves the z-scores as they were, so r does not change."),
        ("The two variables are exchanged, so that x becomes y and y becomes x.", r, "The correlation treats the two variables alike."),
        (f"Every value of y is subtracted from {rng.choice([100, 200, 500])}, and the differences are used in place of y.", -r, "Subtracting from a constant turns high values into low ones. The strength stays the same and the direction is reversed."),
        (f"{rng.choice([5, 10, 20])} is added to every value of x, and every value of y is multiplied by {rng.choice([2, 3, 10])}.", r, "Adding a constant or multiplying by a positive one leaves the z-scores as they were."),
        ("Every value of x is multiplied by −1.", -r, "The sign of every z-score of x is reversed. The strength stays the same and the direction is reversed."),
    ])
    return val(rng, f"For a set of data, the correlation between x, {x} in {ux}, and y, {y} in {uy}, is r = {n_(r)}. {ch} What is the correlation for the new data?", ans,
               [(-ans, "Ask whether high values of one variable still go with high values of the other."), (r * r if ans > 0 else -r * r, "That squares r. Nothing here calls for the square."), (round(1 - abs(r), 1) * (1 if ans > 0 else -1) if abs(r) != 0.5 else 0.75, "Subtracting y from a constant does not subtract r from 1."), (0, "The relationship is still there."), (1 if ans > 0 else -1, "The points are no closer to a line than before."), (r * r if ans < 0 else -r * r, "That squares r. Nothing here calls for the square.")],
               f"{why} The new correlation is {n_(ans)}.", fmt=lambda v: dec(float(v), 2).replace("-", "−"))


CORR = [
    ("In a sample of 60 towns, the number of fire stations and the number of house fires in a year have a correlation of 0.86. An editorial says that building fire stations leads to more fires.", "Larger towns have both more fire stations and more houses that can burn", ["Fire stations are usually built in the parts of a town where the fewest houses are found", "A correlation of 0.86 is too weak to describe a pattern in 60 towns", "The number of fires is a count, and counts cannot be used in a correlation"], ["That says nothing about why towns with more stations have more fires.", "0.86 is a strong correlation. Strength is not the problem.", "Counts are quantitative and can be used."]),
    ("Among 200 employees, the number of cups of coffee drunk in a day and the number of errors at work have a correlation of 0.55. A manager says that coffee causes errors.", "Employees with too little sleep may both drink more coffee and make more errors", ["Employees who drink coffee may be a random sample of all employees of the company", "The number of errors is a whole number, and coffee can be measured in parts of a cup", "The coffee may be drunk early in the day, before most of the errors are made"], ["That would not give another explanation of the link.", "Whole numbers can be used in a correlation.", "That order in time fits the manager's claim. It does not weaken it."]),
    ("For 40 children aged 5 to 12, shoe size and score on a reading test have a correlation of 0.78. A blog says that large feet help children read.", "Older children have both larger feet and more practice in reading", ["Children with small feet may read as many books at home as those with large feet", "Shoe size and reading score are measured in different units", "The sample leaves out adults, whose feet are larger and who read better than children"], ["That would not produce a link between shoe size and score.", "A correlation does not depend on units.", "The claim is about children."]),
    ("Over 25 summers, the number of sunglasses sold and the number of people treated for heat stroke in a city have a correlation of 0.81. A reporter says that sunglasses are dangerous.", "Hot, bright summers raise both the sales and the number of cases", ["Cool, cloudy summers raise the sales and lower the number of cases", "Twenty-five summers are an odd number, so the correlation cannot be exact", "People who have been treated for heat stroke may be too ill to buy sunglasses"], ["That would make the correlation negative.", "Any number of pairs can be used.", "That would weaken the link, not produce it."]),
]


def corr_explanation(rng, d):
    """Find the third variable that explains both."""
    scene, right, wrong, notes = rng.choice(CORR)
    return say(rng, f"{scene} Which is the best reason to doubt the claim?", right, list(zip(wrong, notes)), f"{right}. A variable that affects both can produce a correlation without one causing the other.")


def line_from_summary(rng, d):
    """Build the least-squares line from summary statistics, then use it."""
    r = rng.choice([-1, 1]) * F(rng.choice([4, 5, 6, 8, 9]), 10)
    sx, sy = rng.choice([2, 4, 5, 10]), rng.choice([4, 6, 8, 10, 12, 15, 20])
    b = r * sy / sx
    xb, yb = rng.randint(5, 30), rng.randint(40, 120)
    k = rng.choice([1, 2, 3, -1, -2])
    x = xb + k * (sx if rng.random() < 0.4 else 1) * rng.choice([1, 2])
    ans = yb + b * (x - xb)
    if (100 * b).denominator > 1 or abs(b) == 1 or x <= 0 or ans.denominator > 100 or sx == sy:
        raise Degenerate
    D = lambda v: dec(float(v), 2).replace("-", "−")
    if rng.random() < 0.35:
        # r² and the direction give r, then the slope
        r2 = r * r
        return val(rng, f"For a set of data, a least-squares line explains {n_(100 * r2)}% of the variation in y, and y tends to {'increase' if r > 0 else 'decrease'} as x increases. The standard deviation of x is {sx} and that of y is {sy}. What is the slope of the line?", b,
                   [(r2 * sy / sx * (1 if r > 0 else -1), "Take the square root of r² first."), (r * sx / sy, "The slope is r times the standard deviation of y over that of x."), (-b, "The direction of the relationship gives the sign of the slope."), (r, "That is the correlation. Multiply it by the ratio of the standard deviations."), (F(sy, sx) * (1 if r > 0 else -1), "Multiply by r as well."), (r * sy, "Divide by the standard deviation of x."), (r2, "That is r². The slope also needs the two standard deviations.")],
                   f"r² = {D(r2)} and the relationship is {'positive' if r > 0 else 'negative'}, so r = {D(r)}. The slope is r·(s of y)/(s of x) = {D(r)}·{sy}/{sx} = {D(b)}.", fmt=D)
    return val(rng, f"For a set of data, x has a mean of {xb} and a standard deviation of {sx}, and y has a mean of {yb} and a standard deviation of {sy}. The correlation is {D(r)}. What does the least-squares line predict for y when x = {x}?", ans,
               [(yb + F(sy, sx) * (x - xb), "Multiply the ratio of the standard deviations by r."), (yb + r * F(sx, sy) * (x - xb), "The slope is r times the standard deviation of y over that of x."), (yb - b * (x - xb), "Check the sign of the change."), (yb + r * (x - xb), "The slope is r·(s of y)/(s of x), not r."), (b * x, "The line passes through the point of the two means, not through the origin."), (yb, f"That is the prediction at x = {xb}."), (yb + b * x, "Multiply the slope by the distance of x from its mean.")],
               f"The slope is {D(r)}·{sy}/{sx} = {D(b)}, and the line passes through ({xb}, {yb}). x = {x} is {n_(abs(x - xb))} {'above' if x > xb else 'below'} the mean, so the prediction is {yb} {'+' if b * (x - xb) >= 0 else '−'} {D(abs(b * (x - xb)))} = {D(ans)}.", fmt=D)


REGS = [
    ("the number of hours a tutor works with a student, x, and the rise in the student's test score, y, in points", "hour", "tutoring", "points", "the rise in score", (2.4, 3.1, 1.8), (4, 6, 9), 10),
    ("the area of an apartment, x, in square meters, and its monthly rent, y, in dollars", "square meter", "area", "dollars", "the rent", (14.5, 12.8, 16.2), (310, 250, 420), 60),
    ("the age of a tree, x, in years, and its height, y, in feet", "year", "age", "feet", "the height", (1.3, 1.7, 0.9), (4, 6, 8), 20),
    ("the number of miles a car has been driven, x, in thousands, and its price, y, in hundreds of dollars", "thousand miles", "mileage", "hundred dollars", "the price", (-1.4, -1.1, -2.2), (240, 210, 260), 50),
]


def regression_meaning(rng, d):
    """Slope, intercept, r² and a residual: four numbers, four statements."""
    what, ux, xn, uy, yn, slopes, ints, x0 = rng.choice(REGS)
    b, a = rng.choice(slopes), rng.choice(ints)
    r2 = rng.choice([58, 64, 71, 77, 83])
    res = rng.choice([2.5, 3.5, 4.2, 6.1]) * rng.choice([1, -1])
    s = {
        "the slope": (f"Each extra {ux} goes with a predicted value of y that is {n_(abs(b))} {uy} {'higher' if b > 0 else 'lower'}.", "That describes the slope."),
        "r²": (f"The line accounts for {r2}% of the variation in {yn} from one observation to another.", f"That describes r², 0.{r2}."),
        "the residual": (f"The observed value of y is {n_(abs(res))} {uy} {'higher' if res > 0 else 'lower'} than the line predicts.", "That describes the residual at one point."),
        "the y-intercept": (f"The predicted value of y is {a} {uy} for an observation in which x is 0.", "That describes the intercept."),
    }
    k = rng.choice(list(s))
    name = {"the slope": "the number " + n_(b), "r²": f"r² = 0.{r2}", "the residual": f"the residual, {n_(res)}", "the y-intercept": f"the number {a}"}[k]
    line = f"ŷ = {a} {'+' if b > 0 else '−'} {n_(abs(b))}x"
    return say(rng, f"A least-squares line relates {what}. Its equation is {line}, with r² = 0.{r2}. At x = {x0} the residual is {n_(res)}. Which statement interprets {name}?", s[k][0], [s[o] for o in s if o != k],
               {"the slope": "The coefficient of x is the change in the predicted value for each unit of x.", "r²": "r² is the proportion of the variation in y that the linear relationship with x accounts for.", "the residual": "A residual is the observed value minus the predicted value.", "the y-intercept": "The constant term is the predicted value at x = 0, which may or may not make sense in context."}[k])


def residual_backward(rng, d):
    """Use a residual to find an actual value, an input or a coefficient."""
    b, a = nz(rng, -6, 8), rng.randint(20, 90)
    x, res = rng.randint(3, 15), nz(rng, -9, 9)
    pred = a + b * x
    if pred + res <= 0 or pred <= 0 or abs(b) == 1:
        raise Degenerate
    y = pred + res
    line = f"ŷ = {a} {'+' if b > 0 else '−'} {abs(b)}x"
    kind = rng.choice(["input", "slope", "actual"])
    if kind == "input":
        return val(rng, f"A least-squares line is {line}. One observation has y = {y} and a residual of {n_(res)}. What is its value of x?", x,
                   [(F(y - a, b), f"That uses the observed y. The line gives the predicted value, {y} − ({n_(res)})."), (F(y + res - a, b), "The residual is observed minus predicted, so subtract it from y."), (pred, "That is the predicted y. Solve for x."), (x + 1, "Check: the prediction plus the residual should be the observed y."), (x - 1, "Check: the prediction plus the residual should be the observed y."), (F(y, abs(b)), "Subtract the constant before you divide."), (x + 2, "Check: the prediction plus the residual should be the observed y.")],
                   f"The predicted value is {y} − ({n_(res)}) = {pred}. Then {a} {'+' if b > 0 else '−'} {abs(b)}x = {pred} gives x = {x}.", fmt=lambda v: dec(float(v), 2).replace("-", "−"))
    if kind == "slope":
        return val(rng, f"A least-squares line has the equation ŷ = {a} + bx. The observation ({x}, {y}) has a residual of {n_(res)}. What is the value of b?", b,
                   [(F(y - a, x), "The line does not pass through this point. Find the predicted value first."), (F(y + res - a, x), "The residual is observed minus predicted, so subtract it from y."), (F(pred, x), "Subtract the constant before you divide."), (-b, "Check the sign."), (b + 1, "Check: the prediction plus the residual should be the observed y."), (b - 1, "Check: the prediction plus the residual should be the observed y."), (pred - a, "Divide by the value of x at the end.")],
                   f"The predicted value is {y} − ({n_(res)}) = {pred}. So {a} + {x}b = {pred}, and b = {n_(b)}.", fmt=lambda v: dec(float(v), 2).replace("-", "−"))
    x2 = x + rng.randint(2, 6)
    res2 = nz(rng, -9, 9)
    p2 = a + b * x2
    if res2 == res or p2 <= 0:
        raise Degenerate
    diff = (p2 + res2) - y
    return val(rng, f"A least-squares line is {line}. The observation at x = {x} has a residual of {n_(res)}, and the one at x = {x2} has a residual of {n_(res2)}. By how much does the observed y change from the first to the second?", diff,
               [(p2 - pred, "That is the change in the predicted value. The residuals differ too."), (res2 - res, "That is the change in the residual. The predicted value changes too."), (p2 - pred - (res2 - res), "The observed value is the predicted value plus the residual."), (-diff, "Subtract the first value from the second."), (b, "That is the change in the prediction for one unit of x."), (p2 - pred + res2 + res, "Subtract the first residual, do not add it."), (p2 + res2, "That is the second observed value.")],
               f"The prediction changes by {n_(b)}·{x2 - x} = {n_(p2 - pred)} and the residual by {n_(res2)} − ({n_(res)}) = {n_(res2 - res)}. Together the observed y changes by {n_(diff)}.", fmt=lambda v: dec(float(v), 2).replace("-", "−"))


hard("apstats",
     ("stat_describing", change_center_spread, 2), ("stat_describing", missing_mean, 1), ("stat_describing", compare_boxplots, 2),
     ("stat_standardizing", z_two_facts, 2), ("stat_standardizing", z_best, 1),
     ("stat_normal", normal_unknown, 2), ("stat_normal", normal_conditional, 1),
     ("stat_sampling", bias_direction, 3), ("stat_sampling", sampling_plan, 2),
     ("stat_experiments", blocking, 2), ("stat_experiments", scope_of_inference, 3),
     ("stat_probability", reverse_conditional, 1), ("stat_probability", independence_table, 2), ("stat_probability", union_backward, 1),
     ("stat_random_variables", rv_missing, 1), ("stat_random_variables", rv_price, 1), ("stat_random_variables", rv_meaning_hard, 2),
     ("stat_binomial", binomial_backward, 1), ("stat_binomial", binomial_setting, 2), ("stat_binomial", binomial_surprise, 1),
     ("stat_sampling_dist", se_size, 1), ("stat_sampling_dist", mean_not_one, 1), ("stat_sampling_dist", sampling_shape, 1),
     ("stat_ci_proportion", interval_backward, 2), ("stat_ci_proportion", confidence_meaning, 2), ("stat_ci_proportion", interval_claim, 1),
     ("stat_test_proportion", p_value_meaning, 2), ("stat_test_proportion", error_in_context, 2), ("stat_test_proportion", power_change, 2),
     ("stat_two_proportions", two_prop_interval, 2), ("stat_two_proportions", two_prop_setup, 2),
     ("stat_chi_square", chi_design, 2), ("stat_chi_square", chi_two_by_two, 2),
     ("stat_t_intervals", choose_interval, 3), ("stat_t_intervals", t_conditions, 2), ("stat_t_intervals", t_interval_backward, 1),
     ("stat_t_tests", t_which_smallest, 2), ("stat_t_tests", interval_and_test, 2),
     ("stat_correlation", correlation_changes, 2), ("stat_correlation", corr_explanation, 2),
     ("stat_regression", line_from_summary, 2), ("stat_regression", regression_meaning, 2), ("stat_regression", residual_backward, 1))
