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
from .hard_calc import n_, par, say, val
from .hard_tasks import hard
from .util import joined, term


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
          ("The numbers of pages in {n} picture books", "book"), ("The heights, in centimeters, of {n} seedlings", "seedling"), ("The prices, in dollars, of {n} used bicycles", "bicycle")]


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
        m1 = rng.randint(30, 80)
        m2 = m1 + nz(rng, -25, 25)
        m = F(a * m1 + b * m2, a + b)
        if m.denominator > 2 or m2 < 15 or abs(m1 - m2) < 5:
            raise Degenerate
        g1, g2, what = rng.choice([("morning", "evening", "minutes spent in the gym"), ("ninth-grade", "tenth-grade", "minutes of homework"), ("weekday", "weekend", "dollars spent at a restaurant")])
        who = {"morning": "members", "ninth-grade": "students", "weekday": "customers"}[g1]
        return val(rng, f"For a group of {a + b} {who}, the mean number of {what} is {n_(m)}. The {a} {g1} {who} in the group have a mean of {m1}. What is the mean for the other {b}, the {g2} {who}?", m2,
                   [(2 * m - m1, "The two groups have different sizes, so the overall mean is not halfway between their means."), (m, "That is the mean of the whole group."), (F(m + m1, 2), "Work with totals: mean times number of people."), (F((a + b) * m - a * m1, a), f"Divide the remaining total by {b}, not by {a}."), (F(b * m1 + a * m, a + b), "The weights belong to the other groups."), (F((a + b) * m - b * m1, a), f"The mean of {m1} belongs to {a} {who}, not to {b}.")],
                   f"The total for everyone is {a + b}·{n_(m)} = {n_((a + b) * m)}. The {g1} group accounts for {a}·{m1} = {a * m1}. The rest, {n_((a + b) * m - a * m1)}, divided by {b} gives {m2}.", fmt=lambda v: dec(float(v), 1))
    n, m1 = rng.randint(6, 15), rng.randint(20, 70)
    step = nz(rng, -4, 4)
    m2 = m1 + step
    x = n * m1 - (n - 1) * m2
    if x <= 0 or x in (m1, m2):
        raise Degenerate
    wrong = [(m1 - step, "One value changes the mean by far more than its own share."), (m1 + step * (n - 1), f"Check the direction: the mean {'rises' if step > 0 else 'falls'} when a {'low' if step > 0 else 'high'} value is removed."), (m1 - step * n, f"After the removal there are {n - 1} values, so the remaining total is {n - 1}·{m2}."), (m2, "That is the mean of the values that remain."), (n * abs(step), f"That multiplies the change in the mean by {n}. Compare the two totals."), (m1, "That is the mean before the removal. Removing a value equal to the mean would not change it.")]
    return val(rng, f"The mean of {n} measurements is {m1}. One of them is found to be an error and is removed. The mean of the remaining {n - 1} is {m2}. What was the value that was removed?", x, [(v, t) for v, t in wrong if v > 0],
               f"The total was {n}·{m1} = {n * m1}, and afterward it is {n - 1}·{m2} = {(n - 1) * m2}. The difference is {x}.")


BOXES = [("Commute time (min)", "commute times", ("Line 1", "Line 2"), "riders"), ("Delivery time (min)", "delivery times", ("Shop A", "Shop B"), "orders"), ("Battery life (h)", "battery lives", ("Brand X", "Brand Y"), "batteries"),
         ("Race time (min)", "race times", ("Team 1", "Team 2"), "runners"), ("Wait (min)", "waits", ("Clinic A", "Clinic B"), "patients")]


def compare_boxplots(rng, d):
    """What two boxplots show, and what they cannot."""
    xl, what, (a, b), who = rng.choice(BOXES)
    kind = rng.choice(["iqr", "quarter", "three", "range", "whiskers"])
    five = lambda: sorted(rng.sample(range(5, 70, 5), 5))
    iqr = lambda v: v[3] - v[1]
    rg = lambda v: v[4] - v[0]
    for _ in range(3000):
        s, t = five(), five()
        ok = {"iqr": iqr(s) < iqr(t) and rg(s) > rg(t), "range": rg(s) < rg(t) and iqr(s) > iqr(t), "quarter": s[3] == t[4], "three": s[1] == t[2] and s[2] > t[2], "whiskers": iqr(s) > iqr(t) and rg(s) > rg(t)}[kind]
        # The wrong statements must be false for these two.
        if ok and s[2] - s[1] > s[3] - s[2] and s[4] - s[3] > s[1] - s[0] + 5 and iqr(s) != iqr(t) and rg(s) != rg(t):
            break
    else:
        raise Degenerate
    box, reach = f"The middle half of the {what} is less spread out for {a} than for {b}.", f"The {what} for {a} cover a smaller range than those for {b}."
    true = {"iqr": box, "range": reach, "whiskers": f"For {a}, the two whiskers hold about the same number of values, although the upper one is longer.",
            "quarter": f"About one quarter of the {what} for {a} are at or above the largest value for {b}.", "three": f"About three quarters of the {what} for {a} are at or above the median for {b}."}
    wrong = [(f"For {a}, the longer part of the box holds more values than the shorter part.", "Each part of the box holds about a quarter of the values, whatever its length.")]
    if kind == "whiskers":
        wrong += [(box, f"The boxes show the opposite: the interquartile ranges are {iqr(s)} for {a} and {iqr(t)} for {b}."), (reach, f"From end to end the plots show the opposite: the ranges are {rg(s)} for {a} and {rg(t)} for {b}.")]
    else:
        wrong.append((f"For {a}, the upper whisker holds more values than the lower whisker.", "Each whisker holds about a quarter of the values. A longer whisker means more spread, not more values."))
    if kind in ("iqr", "range"):
        wrong.append((f"The {what} for {a} have both a smaller range and a smaller interquartile range than those for {b}.", "Compare the lengths of the boxes and the distances between the ends of the whiskers separately."))
    elif kind == "quarter":
        wrong.append((f"About three quarters of the {what} for {a} are at or above the largest value for {b}.", f"The third quartile for {a} is level with the largest value for {b}. Only a quarter of the values are above a third quartile."))
    elif kind == "three":
        wrong.append((f"About one quarter of the {what} for {a} are at or above the median for {b}.", f"The first quartile for {a} is level with that median, and three quarters of the values are above a first quartile."))
    fig = G.boxplot(f"{xl[0].upper() + xl[1:]}", xl, [(a, s), (b, t)], (0, 70, 10))
    Q = lambda v: f"{v[1]} to {v[3]}"
    whys = {"iqr": f"The box for {a} runs from {Q(s)} and the box for {b} from {Q(t)}. The interquartile ranges are {iqr(s)} and {iqr(t)}, although the full range is greater for {a}.",
            "range": f"The ranges are {rg(s)} for {a} and {rg(t)} for {b}, although the box for {a} is the longer one.",
            "whiskers": "The five numbers of a boxplot cut the data into quarters, so each whisker holds about a quarter of the values. A longer whisker shows that its quarter is more spread out.",
            "quarter": f"The third quartile for {a} is {s[3]}, which is also the largest value for {b}. About a quarter of the values are above the third quartile.",
            "three": f"The first quartile for {a} is {s[1]}, which is also the median for {b}. About three quarters of the values are above the first quartile."}
    return say(rng, f"The boxplots summarize the {what} of two large groups of {who}. Which statement do the boxplots support?", true[kind], wrong, whys[kind], G.stimulus(fig))


def z_two_facts(rng, d):
    """Two z-scores fix a mean and a standard deviation."""
    many = lambda z: f"{n_(abs(z))} standard deviation{'' if abs(z) == 1 else 's'}"
    z1, z2 = rng.sample([-2, -1.5, -1, -0.5, 0.5, 1, 1.5, 2, 2.5], 2)
    if rng.random() < 0.6:
        what, mus, sds = rng.choice([("On an aptitude test", range(60, 125, 5), [8, 10, 12, 20]), ("In a set of reaction times, in milliseconds", range(220, 330, 10), [20, 30, 40]),
                                     ("In a list of monthly electric bills, in dollars", range(90, 165, 5), [10, 12, 20, 30]), ("Among the lengths, in millimeters, of a sample of shells", range(40, 85, 5), [4, 6, 8, 10])])
        mu, sd = rng.choice(mus), rng.choice(sds)
        x1, x2 = int(mu + z1 * sd), int(mu + z2 * sd)
        want, ans = rng.choice([("mean", mu), ("standard deviation", sd)])
        gap = abs(x1 - x2)
        if want == "mean":
            wrong = [(F(x1 + x2, 2), "The mean is halfway only if the two z-scores are opposite."), (x1 + z1 * sd, f"{x1} is {many(z1)} {'above' if z1 > 0 else 'below'} the mean, so the mean lies on the other side of it."), (x2 + z2 * sd, f"{x2} is {many(z2)} {'above' if z2 > 0 else 'below'} the mean, so the mean lies on the other side of it."), (x1 - z2 * sd, f"The z-score {n_(z2)} belongs to {x2}, not to {x1}."), (x2 - z1 * sd, f"The z-score {n_(z1)} belongs to {x1}, not to {x2}.")]
        else:
            wrong = [(gap, "That is the distance between the two values. Divide it by the difference of the z-scores.")]
            if z1 + z2:
                wrong.append((gap / abs(z1 + z2), "Subtract the z-scores, do not add them."))
            wrong += [(gap / abs(z), f"The two values are not {many(z)} apart. Subtract one z-score from the other.") for z in (z1, z2)]
            wrong += [(abs(x / z), "Divide the distance from the mean by the z-score, not the value itself.") for x, z in ((x1, z1), (x2, z2))]
            wrong = [(v, t) for v, t in wrong if v <= 5 * sd]
        return val(rng, f"{what}, the value {x1} has a z-score of {n_(z1)} and the value {x2} has a z-score of {n_(z2)}. What is the {want}?", ans, wrong,
                   f"The two values are {gap} apart and {many(z1 - z2)} apart, so the standard deviation is {f"{gap}/{n_(abs(z1 - z2))} = {sd}" if abs(z1 - z2) != 1 else sd}. The mean is {x1} − ({n_(z1)})({sd}) = {mu}.", fmt=lambda v: dec(float(v), 1).replace("-", "−"))
    sd, mu = rng.choice([4, 6, 8, 10, 12]), rng.randint(6, 16) * 5
    x1 = int(mu + z1 * sd)
    sd2, mu2 = rng.choice([30, 40, 50, 80, 100]), rng.choice([300, 400, 500, 600])
    y = mu2 + z1 * sd2
    if y % 1 or abs(z1) == 1 or x1 <= 0 or mu < 3 * sd:
        raise Degenerate
    who = rng.choice(["Dana", "Lee", "Robin", "Sam", "Avery"])
    return val(rng, f"{who} scored {x1} on a first test, where the mean was {mu} and the standard deviation {sd}, and {int(y)} on a second test, where the mean was {mu2}. Compared with everyone who took each test, {who} did equally well on both. What was the standard deviation on the second test?", sd2,
               [(sd, "Equal z-scores do not need equal standard deviations."), (abs(int(y) - mu2), f"Divide the distance from the mean by the z-score, {n_(z1)}."), (F(sd * mu2, mu), "Standard deviations do not scale with the means."), (abs(y - mu2) * abs(z1), "Divide by the z-score, do not multiply."), (F(sd * int(y), x1), "Compare distances from the mean, not the scores themselves.")],
               f"The z-score on the first test is ({x1} − {mu})/{sd} = {n_(z1)}. On the second, ({int(y)} − {mu2})/s = {n_(z1)}, so s = {n_(int(y) - mu2)}/{n_(z1)} = {sd2}.", fmt=lambda v: dec(float(v), 1))


def z_best(rng, d):
    """Relative standing when low values are good."""
    low = rng.random() < 0.6
    names = rng.sample(["Ana", "Ben", "Cho", "Dev", "Eli", "Fay", "Gus", "Hal"], 4)
    end = min if low else max
    for _ in range(3000):
        zs = rng.sample([-2.5, -2, -1.5, -1, -0.5, 0.5, 1, 1.5, 2, 2.5], 4)
        # Swimming times vary by a small part of their mean; test scores by more.
        spread = [(rng.randint(50, 130), rng.choice([2, 4, 6, 8])) if low else (rng.randint(55, 75), rng.choice([4, 6, 8, 10])) for _ in zs]
        diff = [z * sd for z, (_, sd) in zip(zs, spread)]
        # The distance in raw units must mislead, and three candidates must be on the good side of the mean.
        if diff.index(end(diff)) != zs.index(end(zs)) and sum((z < 0) == low for z in zs) >= 3 and not (low and any(12 * sd > mu for mu, sd in spread)):
            break
    else:
        raise Degenerate
    rows = [[nm, dec(mu + z * sd, 1), str(mu), str(sd)] for nm, z, (mu, sd) in zip(names, zs, spread)]
    best, raw = names[zs.index(end(zs))], names[diff.index(end(diff))]
    far = names[zs.index(max(zs) if low else min(zs))]
    ctx = "Four swimmers raced in different events. The table gives each swimmer's time, in seconds, with the mean and the standard deviation of the times in that event. Lower times are better" if low else "Four students took tests in different subjects. The table gives each student's score, with the mean and the standard deviation of the scores on that test. Higher scores are better"
    note = lambda nm: (f"{nm}'s z-score is {n_(zs[names.index(nm)])}." + (f" That is the {'fewest seconds' if low else 'most points'} relative to the mean, but the spread of the {'times' if low else 'scores'} matters too." if nm == raw else " That is the worst standing of the four." if nm == far else ""))
    return say(rng, f"{ctx}. Relative to the others in the same {'event' if low else 'test'}, who did best?", best, [(nm, note(nm)) for nm in names if nm != best],
               "The z-scores are " + ", ".join(f"{nm} {n_(z)}" for nm, z in zip(names, zs)) + f". The {'lowest' if low else 'highest'} belongs to {best}.",
               table("Results", ["Name", "Time" if low else "Score", "Mean", "SD"], rows))


TAIL = {-3: 0.15, -2: 2.5, -1: 16, 0: 50, 1: 84, 2: 97.5, 3: 99.85}


def normal_unknown(rng, d):
    """The empirical rule run backward."""
    sds = lambda k: f"{k} standard deviation{'' if k == 1 else 's'}"
    if rng.random() < 0.55:
        what, unit, mus, spreads = rng.choice([("The weights of boxes of cereal", "grams", range(300, 605, 5), [4, 5, 6, 8, 10, 12]), ("The lengths of the fish in a hatchery", "millimeters", range(120, 255, 5), [6, 8, 10, 12]),
                                               ("The times to assemble a cabinet", "minutes", range(50, 95, 5), [4, 5, 6, 8, 10]), ("The diameters of the apples from an orchard", "millimeters", range(65, 90, 5), [4, 5, 6])])
        sd, mu = rng.choice(spreads), rng.choice(mus)
        z1, z2 = sorted(rng.sample([-2, -1, 0, 1, 2], 2))
        x1, x2 = mu + z1 * sd, mu + z2 * sd
        below, above = TAIL[z1], 100 - TAIL[z2]
        gap = z2 - z1
        want, ans = rng.choice([("mean", mu), ("standard deviation", sd)])
        if want == "mean" and (0 in (z1, z2) or z1 + z2 == 0) or want != "mean" and gap == 1:
            raise Degenerate
        place = lambda z: "at the mean" if z == 0 else f"{sds(abs(z))} {'below' if z < 0 else 'above'} the mean"
        if want == "mean":
            wrong = [(F(x1 + x2, 2), "The two values are not equally far from the mean.")]
            for x, z, text in ((x1, z1, f"About {dec(below)}% below {x1}"), (x2, z2, f"About {dec(above)}% above {x2}")):
                wrong += [(x + z * sd, f"{text} puts it {place(z)}, so the mean lies on the other side."), (x - (3 - abs(z)) * (1 if z > 0 else -1) * sd, f"{text} puts it {sds(abs(z))} from the mean, not {3 - abs(z)}.")]
        else:
            wrong = [(F(x2 - x1, k), (f"That is the distance between the two values, which are {gap} standard deviations apart." if k == 1 else f"The two values are {gap} standard deviations apart, not {k}: {x1} is {place(z1)} and {x2} is {place(z2)}.")) for k in range(1, 6) if k != gap]
        return val(rng, f"{what} are approximately normally distributed. About {dec(below)}% are less than {x1} {unit}, and about {dec(above)}% are greater than {x2} {unit}. Using the empirical rule (68–95–99.7), what is the {want}, in {unit}?", ans, wrong,
                   f"{x1} is {place(z1).removeprefix('at ')}, and {x2} is {place(z2).removeprefix('at ')}. So {sds(gap)} equal{'s' if gap == 1 else ''} {x2 - x1}: the standard deviation is {sd} and the mean is {mu}.", fmt=lambda v: dec(float(v), 1))
    limit, sd = rng.randint(10, 38) * 25, rng.choice([2, 4, 5, 6, 8, 10, 12])
    z, p = rng.choice([(1, 16), (2, 2.5)])
    lowside = rng.random() < 0.6
    way = 1 if lowside else -1
    ans = limit + way * z * sd
    share = lambda mu: dec(TAIL[round((limit - mu) / sd)] if lowside else 100 - TAIL[round((limit - mu) / sd)], 2)
    word = "less" if lowside else "more"
    return val(rng, f"A machine fills bags with weights that are approximately normally distributed with a standard deviation of {sd} grams. Its mean can be adjusted. To what mean, in grams, should it be set so that about {dec(p)}% of the bags weigh {word} than {limit} grams? Use the empirical rule (68–95–99.7).", ans,
               [(limit, f"Then half of the bags would weigh {word} than {limit} grams.")] + [(limit + k * sd, f"Then about {share(limit + k * sd)}% of the bags would weigh {word} than {limit} grams.") for k in (-2, -1, 1, 2, 3 * way)] + [(limit + z * way, f"{z} is a number of standard deviations. Multiply it by {sd} grams.")],
               f"About {dec(p)}% of a normal distribution lies more than {sds(z)} {'below' if lowside else 'above'} the mean. So {limit} must be {z}·{sd} = {z * sd} grams {'below' if lowside else 'above'} the mean, which is {ans}.", fmt=lambda v: dec(float(v), 1))


def normal_conditional(rng, d):
    """Combine empirical-rule regions: a share of a share."""
    what, unit, noun, mus, sds = rng.choice([("The lifetimes of a type of bulb", "hours", "bulbs", range(800, 1550, 50), [50, 100]), ("The weights of the pumpkins at a farm", "ounces", "pumpkins", range(180, 310, 10), [20, 30, 40]), ("The daily takings of a food cart", "dollars", "days", range(400, 950, 50), [50, 100])])
    sd, mu = rng.choice(sds), rng.choice(mus)
    cum = {-3: .0015, -2: .025, -1: .16, 0: .5, 1: .84, 2: .975, 3: .9985}
    a, b = rng.choice([(0, 1), (0, 2), (-1, 0), (-1, 1), (1, 2), (-1, 2), (-2, 0)])
    p1, p2 = 1 - cum[a], 1 - cum[b]
    ans = p2 / p1
    A, B = f"{mu + a * sd:,}", f"{mu + b * sd:,}"
    P = lambda v: (100 * v, pct(v))
    cands = [(p2, f"That is the share of all {noun}. Divide by the share above {A}."), (p1, f"That is the share of all {noun} above {A}."), (p1 - p2, f"That is the share of all {noun} between {A} and {B}."), (1 - ans, f"That is the share that stays below {B}."), ((p1 - p2) / 1.0 / (1 - p2), f"The group in question is the {noun} above {A}."), (p1 * p2, "The two events are not independent: one is part of the other."), (1 - p2, f"That is the share of all {noun} below {B}.")]
    return val(rng, f"{what} are approximately normally distributed with a mean of {mu:,} {unit} and a standard deviation of {sd} {unit}. Of the {noun} above {A} {unit}, about what percent are above {B} {unit}? Use the empirical rule (68–95–99.7).", P(ans), [(P(v), n) for v, n in cands],
               f"About {pct(p1)} of all {noun} are above {A} and about {pct(p2)} are above {B}. The share asked for is {dec(100 * p2, 2)}/{dec(100 * p1, 2)}, about {pct(ans)}.")


# (scene, what is estimated, "too high"/"too low", the reason, a false reason, its note, why)
FLAWS = [
    ("A gym wants to know how many times a week its members exercise there. For three days a worker asks the first 100 members who come through the door.", "the mean number of visits a week", "too high", "members who come often are more likely to be there on those days", "members who come rarely are more likely to be there on those days", "Someone who comes every day is there on all three days. Someone who comes once a month is probably not there at all."),
    ("A teacher asks students to raise a hand in class if they have ever copied homework.", "the proportion who have copied homework", "too low", "students may not admit it in front of the teacher", "students may claim it to impress the teacher", "People tend to hide behavior that reflects badly on them when their answers are not private."),
    ("A town mails a survey about its new bus service to 2,000 random households. The 240 that reply are mostly angry about the changes.", "the proportion of households that are unhappy", "too high", "people with strong complaints are more likely to reply", "people with no opinion are more likely to reply", "Only 12% replied. Those who are content have less reason to send the form back."),
    ("A researcher takes a random sample of students from a city's schools and asks how many people live in each student's home.", "the mean number of people in a household in the city", "too high", "homes without children cannot be chosen, and they tend to be small", "homes with many children cannot be chosen, and they tend to be large", "A home with no children has no student to be sampled, and a home with several has several chances."),
    ("A biologist nets fish with a net whose holes let fish shorter than 10 cm slip through, and measures every fish that is caught.", "the mean length of fish in the lake", "too high", "the shortest fish have no chance of being caught", "the longest fish have no chance of being caught", "The sample leaves out the short end of the population."),
    ("A phone survey calls random home landline numbers between 9 a.m. and 3 p.m. on weekdays and asks adults how many hours a week they work.", "the mean number of hours that adults work", "too low", "people with full-time jobs are less likely to answer then", "people without jobs are less likely to answer then", "Those who are at home at that time of day work fewer hours on average."),
    ("A website for runners posts a poll that asks how far its visitors ran last week.", "the mean distance run last week by all adults in the country", "too high", "visitors to the site are more likely than other adults to run", "visitors to the site are less likely than other adults to run", "The people who see the poll are not like adults in general."),
    ("A dentist asks patients, face to face, how many times they flossed last week.", "the mean number of times patients flossed", "too high", "patients may name a larger number to please the dentist", "patients may name a smaller number to please the dentist", "The answer that sounds good to the person who asks is the larger one."),
    ("A survey asks, “Since a longer school day would cost taxpayers millions, do you support one?”", "the proportion who support a longer school day", "too low", "the wording names a cost and pushes people toward no", "the wording names a benefit and pushes people toward yes", "The question gives a reason against before it asks."),
]


def bias_direction(rng, d):
    """Which way a flaw pushes an estimate, and why."""
    scene, est, way, reason, false, note = rng.choice(FLAWS)
    other = "too low" if way == "too high" else "too high"
    def notes(v, r):
        if r == reason:
            return f"The reason is right, but it pushes the estimate the other way. {note}"
        return f"The direction is right, but this is not the reason, and it would push the estimate the other way. {note}" if way in v else f"The reason does not hold here, so the conclusion does not follow. {note}"
    return two_by_two(rng, f"{scene} The results are used to estimate {est}. How is the estimate likely to differ from the true value?", [f"It is probably {way}", f"It is probably {other}"], [reason, false], (f"It is probably {way}", reason), notes, f"{note} That makes the estimate {way}.")


PLANS = [
    ("A district has 12 elementary schools, 5 middle schools and 3 high schools. It wants to estimate the mean number of hours of sleep of its students from a sample of 300, and sleep differs a great deal between young children and teenagers.",
     "Take a separate random sample from each of the three levels, in proportion to its enrollment",
     [("Choose one of the 20 schools at random and survey 300 students chosen at random from it", "All the students would come from one level, so the result depends on which school is drawn."), ("Survey the first 100 students to arrive at one school of each level that offers to take part", "Neither the schools nor the students are chosen at random."), ("Choose 300 students at random from all those whose parents answered an earlier survey", "Families that answer surveys may differ from the rest.")],
     "Sleep varies between levels and much less within a level. Sampling each level separately (a stratified sample) makes sure that all are represented and lowers the variability of the estimate."),
    ("A hotel chain wants to estimate the percent of its guests who are traveling for work, from interviews at its 60 hotels, which are spread over 9 states. All the hotels attract the same mix of guests, and the cost of sending interviewers to a hotel has to be kept low.",
     "Choose 6 hotels at random and interview every guest staying there on one night",
     [("Take a random sample of 5 guests from each of the 60 hotels on one night", "The estimate would be good, but interviewers must be sent to all 60 hotels."), ("Choose 6 hotels at random and interview the first guests who stop to talk in the lobby", "The hotels are chosen at random, but the guests are not. Those in a hurry, who may be there for work, would be missed."), ("Leave survey cards at all 60 hotels and use those that guests hand in", "Guests choose themselves, and those who reply may differ from the rest.")],
     "Each hotel is like a small copy of the whole population, so whole hotels can be sampled at random (a cluster sample), which cuts the travel."),
    ("An orchard has 40 rows of trees that run down a hill, with 50 trees in each row. The soil is dry at the top and wet at the bottom, which affects the yield. The owner wants to estimate the mean yield from a sample of 200 trees.",
     "Divide the slope into 5 equal bands from top to bottom and choose 40 trees at random in each",
     [("Use every tree in the 4 rows that stand nearest to the road and are the easiest to reach", "The rows are chosen for convenience, not at random. Rows near a road may differ from the rest."), ("Choose 200 trees at random from the lowest part of the hill, where picking is easiest", "The trees at the bottom stand in the wettest soil and are not like the others."), ("Let each of 10 pickers walk the whole hill and choose 20 trees that look typical", "A person's idea of a typical tree is not a random choice.")],
     "Yield changes with height on the slope. Sampling every band at random makes sure that dry and wet soil are represented in proportion and lowers the variability of the estimate."),
    ("A magazine wants to estimate the percent of its 8,000 subscribers who would pay for a digital edition, from emails to a sample of 200. All the names are in one computer file. Nothing is known in advance about which subscribers would pay.",
     "Number the subscribers and let the computer pick 200 different numbers at random",
     [("Take the first 200 subscribers in the file, which lists the oldest accounts first", "People who subscribed long ago may differ from those who joined recently."), ("Email all 8,000 subscribers and use the first 200 answers that come in", "Those who answer first choose themselves."), ("Choose 200 at random from the subscribers who have written to the editor", "People who write to an editor may hold stronger opinions. The others have no chance of being chosen.")],
     "With a full list and nothing known about groups that differ, a simple random sample is easy to take and gives every group of 200 the same chance."),
]


def sampling_plan(rng, d):
    """Choose the plan that suits the population."""
    scene, right, wrong, why = rng.choice(PLANS)
    q = "Which plan would give a trustworthy estimate at a low cost" if "cost" in scene else "Which plan would give the most trustworthy estimate"
    return say(rng, f"{scene} {q}?", right, wrong, why)


# (scene, units, an assignment that is not random, its note, blocking variable, treatment,
# first block, second block, number of units, response)
BLOCKS = [
    ("A farm tests two feeds on 40 calves, 20 newly born and 20 six months old. Growth depends strongly on age.", "calves", "Let the farmer choose a feed for each calf by how strong it looks, and compare the mean growth", "Nothing is assigned at random, and strong calves may grow faster on any feed.", "age", "feed", "newborn calves", "older calves", 40, "growth"),
    ("A coach tests two training plans on 60 runners, 30 of them beginners and 30 experienced. Running time depends strongly on experience.", "runners", "Let each runner choose one of the two plans, and compare the mean running times", "Nothing is assigned at random. Those who choose one plan may differ in other ways from those who choose the other.", "experience", "training plan", "beginners", "experienced runners", 60, "running time"),
    ("A gardener tests two fertilizers on 24 tomato plots, 12 in full sun and 12 in shade. Yield depends strongly on sunlight.", "plots", "Let the gardener choose a fertilizer for each plot by how rich the soil looks, and compare the mean yields", "Nothing is assigned at random, and rich soil may raise the yield with any fertilizer.", "sunlight", "fertilizer", "sunny plots", "shaded plots", 24, "yield"),
    ("A clinic tests two sleep aids on 80 patients, 40 who drink coffee every day and 40 who drink none. Hours of sleep depend strongly on coffee.", "patients", "Let each patient choose one of the two sleep aids, and compare the mean hours of sleep", "Nothing is assigned at random. Those who choose one sleep aid may differ in other ways from those who choose the other.", "coffee drinking", "sleep aid", "coffee drinkers", "patients who drink none", 80, "sleep"),
]


def blocking(rng, d):
    """Block by the variable that affects the response; know what that achieves."""
    scene, units, chooser, not_random, var, treat, a, b, n, resp = rng.choice(BLOCKS)
    if rng.random() < 0.5:
        return say(rng, f"{scene} Which design best separates the effect of the {treat} from the effect of {var}?", f"Among the {a} and among the {b}, assign half at random to each {treat}",
                   [(f"Give one {treat} to all of the {a} and the other {treat} to all of the {b}, and compare the two groups", f"Then the effect of the {treat} cannot be told apart from the effect of {var}."), (chooser, not_random),
                    (f"Assign {n // 2} of the {n} {units} at random to one {treat} and the rest to the other, without regard to {var}", f"This is a sound experiment, but by chance one {treat} may get more of the {a}, and the variation due to {var} stays in the comparison.")],
                   f"This is a randomized block design. Random assignment within each group balances other variables, and comparing within groups removes the variation that comes from {var}.")
    return say(rng, f"{scene} The {units} are first separated by {var}, and within each group half are assigned at random to each {treat}. What is the main advantage over assigning all the {units} at random without forming groups?", f"Variation due to {var} is separated from the effect of the {treat}.",
               [(f"The results can be extended to all {units}, and not only to those that are in the study.", "That depends on how the sample was chosen, not on how the treatments were assigned."), (f"The {units} that get one {treat} are alike in every way to those that get the other.", f"The design makes the two groups match in {var}. Random assignment balances other variables only roughly."),
                (f"The study can also show that a difference in {var} causes a difference in {resp}.", f"The {units} were not assigned to a level of {var}. It is used to form the groups and is not a treatment.")],
               f"Blocking puts {units} that are alike in {var} together, so variation from {var} does not hide or exaggerate the effect of the {treat}.")


SCOPE = [
    ("adults in the city", "adults", "Walking every day", "that walked every day", "take a walk every day", "lower resting heart rates", "a list of the city's residents", "an advertisement in a local newspaper"),
    ("students at the university", "students", "The tutoring program", "that attended the tutoring program", "attend a tutoring program", "higher grades", "the university's list of students", "a notice on a dormitory door"),
    ("employees of the company", "employees", "Using a standing desk", "that used standing desks", "use a standing desk", "fewer backaches", "the company's payroll list", "a message to one office"),
    ("dogs in the county", "dogs", "The new food", "that got the new food", "get a new food", "healthier teeth", "the county's license records", "a poster at one veterinary clinic"),
]


def scope_of_inference(rng, d):
    """Two questions: chosen at random? assigned at random?"""
    pop, who, treat, group, verb, result, lst, ad = rng.choice(SCOPE)
    sel, asg = rng.random() < 0.5, rng.random() < 0.5
    n = rng.choice([80, 120, 200, 300])
    and_all = "and all of their owners agree to take part" if who == "dogs" else "and all of them take part"
    get = f"{n} {who} are chosen at random from {lst}, {and_all}" if sel else f"{n} {who} are enrolled through {ad}"
    if who == "dogs":
        do = "A coin flip decides for each dog whether it gets a new food" if asg else "Each owner decides whether the dog gets a new food"
    else:
        do = f"A coin flip decides for each person whether to {verb}" if asg else f"Each person decides whether to {verb}"
    O = lambda s, c: f"{treat} {'causes' if c else 'is associated with'} {result} among {f'all {pop}' if s else f'{who} like those in the study'}."
    na, ns = ("The treatments were assigned at random, so cause can be claimed." if asg else "The treatment was not assigned at random, so other differences between the groups could explain the result."), (f"The {who} were a random sample, so the result extends to the population." if sel else f"The {who} were not a random sample, so the result should not be extended to all {pop}.")
    return say(rng, f"To study {pop}, {get}. {do}. After six months the group {group} has significantly {result}. Which is the strongest conclusion that the design supports?", O(sel, asg),
               [(O(sel, not asg), na), (O(not sel, asg), ns), (O(not sel, not asg), f"{na} {ns}")], f"{na} {ns}", est=100)


# =========================================================================== Unit 2

def reverse_conditional(rng, d):
    """From P(signal | state) to P(state | signal)."""
    thing, state, noun, it, bases, falses = rng.choice([("A scanner checks parts on an assembly line", "defective", "parts", "The scanner", [1, 2, 4, 5], [2, 4, 5, 10]), ("A filter checks incoming email", "spam", "messages", "The filter", [20, 30, 40], [2, 4, 5, 10]),
                                                        ("A test screens blood donations", "infected", "donations", "The test", [1, 2], [2, 4, 5]), ("A camera checks apples on a belt", "bruised", "apples", "The camera", [4, 5, 10, 20], [4, 5, 10, 20])])
    base, hit, false = rng.choice(bases), rng.choice([80, 90, 95, 75]), rng.choice(falses)
    N = 10000
    a = N * base // 100
    tp, fp = a * hit // 100, (N - a) * false // 100
    ans = F(tp, tp + fp)
    P = lambda v: (float(round(100 * float(v))), pct(v, 0))
    if min(abs(float(ans) - v / 100) for v in (hit, base, false)) < 0.02:
        raise Degenerate
    return val(rng, f"{thing}. About {base}% of the {noun} are {state}. {it} flags {hit}% of the {noun} that are {state} and {false}% of those that are not. About what percent of the {noun} it flags are actually {state}?", P(ans),
               [(P(F(hit, 100)), f"That is the percent of {state} {noun} that are flagged. The question reverses the condition."), (P(F(100 - false, 100)), f"That is the percent of the other {noun} that pass."), (P(F(tp, N)), f"That is the percent of all {noun} that are both {state} and flagged."), (P(F(tp + fp, N)), f"That is the percent of all {noun} that are flagged."), (P(F(hit, hit + false)), f"That treats the two groups as if they were the same size. Only {base}% of the {noun} are {state}."), (P(1 - ans), f"That is the percent of flagged {noun} that are not {state}."), (P(F(base, 100)), f"That is the percent of all {noun} that are {state}.")],
               f"Of {N:,} {noun}, {a:,} are {state} and {tp:,} of these are flagged. Of the other {N - a:,}, {fp:,} are flagged. So {tp:,} of {tp + fp:,} flagged {noun} are {state}, about {pct(ans)}.")


def independence_table(rng, d):
    """What count would make two variables independent?"""
    r1, r2 = rng.choice([(60, 90), (80, 120), (50, 150), (40, 60), (120, 180), (100, 150), (70, 130)])[::rng.choice([1, -1])]
    share = rng.choice([F(1, 5), F(3, 10), F(2, 5), F(1, 4), F(3, 5), F(3, 4)])
    a, b = r1 * share, r2 * share
    if a.denominator > 1 or b.denominator > 1:
        raise Degenerate
    a, b = int(a), int(b)
    g, (x, y), (u, v), noun = rng.choice([("Student", ("Junior", "Senior"), ("Has a job", "No job"), "students"), ("Pet", ("Cat", "Dog"), ("Insured", "Not insured"), "pets"), ("Shop", ("Downtown", "Mall"), ("Open Sunday", "Closed Sunday"), "shops"), ("Plant", ("Fern", "Cactus"), ("Flowered", "Did not"), "plants")])
    if rng.random() < 0.5:
        wrong = [(F(a), "Equal counts are not equal proportions: the rows have different totals."), (F(r2 - r1 + a), "The rows must have the same proportions, not the same differences."), (F(r2, 2), "Independence does not mean that each row splits in half."), (F(r2 - b), f"That is the count for {y} that would not be “{u}”."), (F(r1 - a), f"That is the count for {x} that is not “{u}”."), (F(a * r1, r2), "The ratio of the row totals is upside down."), (F(a * r2, r1 + r2), f"The proportion in the first row is {a}/{r1}. Its total is {r1}, not {r1 + r2}."), (F(r2 - a), "That takes a count in one row from the total of the other.")]
        return val(rng, f"In the table, one count is missing. For what value of the missing count would the two variables be independent?", b, [(w, t) for w, t in wrong if w.denominator == 1 and 0 < w < r2],
                   f"In the first row the proportion for “{u}” is {a}/{r1} = {n_(share)}. For independence the second row needs the same proportion: {n_(share)}·{r2} = {b}.",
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
    return say(rng, f"One of the {r1 + r2} {noun} in the table is chosen at random. Are the events “{x}” and “{u}” independent?", f"{right}, because {R[0]}.",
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
                   possible([(union - A, "P(B) includes the people for whom both are true."), (both, "That is P(A and B)."), (F(pb_a, 100), "That is P(B | A), the probability of B among those in A only."), (union - A + F(pb_a, 100), "Multiply the conditional probability by P(A) before you use it."), (1 - union, "That is the probability that neither A nor B happens."), (1 - A, "That is the probability that A does not happen."), (1 - pb, "That is the probability that B does not happen.")]),
                   f"P(A and B) = {D(A)}·{D(F(pb_a, 100))} = {D(both)}. From P(A or B) = P(A) + P(B) − P(A and B), P(B) = {D(union)} − {D(A)} + {D(both)} = {D(pb)}.", fmt=D)
    ans = both / pb
    if ans.denominator not in (1, 2, 4, 5, 8, 10, 20, 25, 40, 50, 100, 125, 200):
        raise Degenerate
    return val(rng, f"{lead} If P(A) = {D(A)}, P(B) = {D(pb)} and P(B | A) = {D(F(pb_a, 100))}, what is P(A | B)?", ans,
               possible([(F(pb_a, 100), "That is P(B | A). The question asks for P(A | B)."), (both, "That is P(A and B)."), (A, "The two events are not independent, so the condition matters."), (union, "That is P(A or B)."), (1 - ans, "That is the probability that A does not happen, given B."), (A * pb, "That would be P(A and B) if the events were independent."), (pb, "That is P(B).")]),
               f"P(A and B) = {D(A)}·{D(F(pb_a, 100))} = {D(both)}, and P(A | B) = {D(both)}/{D(pb)} = {D(ans)}.", fmt=D)


def rv_missing(rng, d):
    """Two unknown probabilities, two facts: the total and the mean."""
    what, xs = rng.choice([("The number of repairs, X, that a shop makes on a random day,", rng.choice([[0, 1, 2, 3], [1, 2, 3, 4], [0, 1, 2, 4]])), ("The prize, X, in dollars, for one spin of a wheel at a fair", rng.choice([[0, 2, 4, 6], [0, 5, 10, 20], [1, 2, 5, 10]])),
                           ("The number of guests, X, at a random table in a restaurant", rng.choice([[1, 2, 3, 4], [2, 3, 4, 6]]))])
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
    cells = [("?" if k in (i, j) else dec(float(q))) for k, q in enumerate(p)]
    X, Y, ans = xs[want], xs[oth], p[want]
    wrong = [(p[oth], f"That is P(X = {Y})."), (left / 2, "The two missing probabilities need not be equal: use the mean."), (left, "That is the sum of the two missing probabilities.")]
    if X:
        wrong.append(((mu - known) / X, f"That gives {X} the whole of the missing part of the mean. P(X = {Y}) contributes to it too."))
    # Any other split of the missing probability gives another mean.
    wrong += [(v, f"Then P(X = {Y}) would be {dec(float(left - v), 3)} and the mean would be {dec(float(known + X * v + Y * (left - v)), 3)}.") for v in (ans + F(1, 10), ans - F(1, 10), ans + F(1, 20), ans - F(1, 20)) if 0 < v < left]
    wrong = [(v, t) for v, t in wrong if 0 < v < 1 and (1000 * v).denominator == 1]
    return val(rng, f"{what} has the distribution in the table, with two probabilities missing. The mean of X is {dec(float(mu), 2)}. What is P(X = {X})?", ans, wrong,
               f"The missing probabilities add to {dec(float(left))}. Their products with x must add to {dec(float(mu), 2)} − {dec(float(known), 2)} = {dec(float(mu - known), 2)}. Solving {joined(term(xs[i], 'a'), term(xs[j], 'b'))} = {dec(float(mu - known), 2)} with a + b = {dec(float(left))} gives P(X = {X}) = {dec(float(ans))}.",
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
    return val(rng, f"{who} will sell {N:,} raffle tickets. One ticket wins ${big} and {k} others win ${small} each. What price for each ticket makes the expected profit {D(gain)} a ticket, if every ticket is sold?", price,
               [(ev, "At that price the expected profit is $0."), (F(k * big + small, N) + gain, f"One ticket wins ${big} and {k} win ${small}, not the other way around."), (F(big + small, N) + gain, f"There are {k} of the smaller prizes."), (ev + 2 * gain, f"That is {D(2 * gain)} more than the expected prize. The profit is to be {D(gain)}."), (F((k + 1) * big, N) + gain, f"Only one ticket wins ${big}. The other {k} win ${small}."), (F(big, N) + gain, "The smaller prizes count too.")],
               f"The expected prize for one ticket is ({big} + {k}·{small})/{N:,} = {D(ev)}. Adding a profit of {D(gain)} gives a price of {D(price)}.", fmt=D)


# (X, units, items, plausible means, plausible standard deviations)
RV_MEAN = [("the number of children in a randomly chosen family that uses a day camp", "families", "children in it", (1.6, 1.8, 2.3), (0.8, 0.9, 1.1)), ("the number of typing errors on a randomly chosen page of a long manuscript", "pages", "errors on it", (1.4, 1.7, 2.3, 2.6), (1.2, 1.3, 1.5)),
           ("the number of goals in a randomly chosen game of a league", "games", "goals in it", (2.6, 2.8, 3.2), (1.5, 1.6, 1.7)), ("the number of cars that a randomly chosen household in a county owns", "households", "cars", (1.7, 1.8, 2.2), (0.9, 1.1))]


def rv_meaning_hard(rng, d):
    """A mean and a standard deviation of a count, in words."""
    what, noun, items, means, sds = rng.choice(RV_MEAN)
    mu, sd = rng.choice(means), rng.choice(sds)
    unit = items.split()[0]
    one = {"families": "family", "pages": "page", "games": "game", "households": "household"}[noun]
    st = {
        "mean": (f"Over a very large number of {noun}, the average number of {unit} is close to {mu}.", f"That describes a mean of {mu}."),
        "sd": (f"The number of {unit} typically differs from {mu} by about {sd}.", f"That describes the standard deviation, {sd}."),
        "most": (f"More {noun} have {round(mu)} {unit} than any other number.", "That describes the most likely value. The mean does not tell which value that is."),
        "half": (f"Half of the {noun} have more than {mu} {unit}, and half have fewer.", "That describes a median. The mean need not split the distribution in half."),
        "range": (f"No {one} has a number of {unit} more than {sd} away from {mu}.", f"That treats the standard deviation as a limit. Many values are farther than {sd} from the mean."),
        "steps": (f"The number of {unit} changes by about {sd} from one {one} to the next.", f"The standard deviation measures the distance from the mean, {mu}, not the distance between one value and the next."),
    }
    ask_, key = rng.choice([(f"the mean, {mu}", "mean"), (f"the standard deviation, {sd}", "sd")])
    others = ["sd", "most", "half"] if key == "mean" else ["mean", "range", "steps"]
    return say(rng, f"The random variable X is {what}. X has a mean of {mu} and a standard deviation of {sd}. Which statement interprets {ask_}?", st[key][0], [st[k] for k in others],
               f"The mean is the long-run average, and the standard deviation is a typical distance from it. Neither says anything about a single value for certain.")


def binomial_backward(rng, d):
    """From the mean and the standard deviation to n and p."""
    q = rng.choice([F(1, 5), F(1, 4), F(2, 5), F(3, 5), F(3, 4), F(4, 5), F(9, 10), F(1, 10)])
    n = rng.choice([25, 36, 48, 50, 64, 75, 80, 100, 144, 150, 225, 400])
    p = 1 - q
    mu, var = n * p, n * p * q
    r = math.isqrt(int(var)) if var.denominator == 1 else 0
    if var.denominator > 1 or r * r != var or mu.denominator > 1:
        raise Degenerate
    want, ans = rng.choice([("p", p), ("n", F(n))])
    what = rng.choice(["the number of voters in a random sample who favor a new park", "the number of parts in a random sample that pass inspection", "the number of customers in a random sample who pay by card"])
    D = lambda v: dec(float(v), 2)
    if want == "p":
        wrong = [(q, "The variance divided by the mean is 1 − p."), (F(r) / mu, "That is the standard deviation divided by the mean. Square the standard deviation first."), (1 - F(r) / mu, "Square the standard deviation first, then divide by the mean."), (F(1, 2), f"Then n would be {n_(2 * mu)} and the standard deviation √({n_(mu / 2)}), not {r}."), (p * q, "That is the variance divided by n."), (1 - p * q, "p(1 − p) is the variance divided by n. Divide the variance by the mean instead.")]
    else:
        wrong = [(mu / q, "Divide the mean by p, not by 1 − p."), (mu + var, "Find p first: 1 − p is the variance divided by the mean."), (2 * mu, "That would need p = 0.5."), (mu * r, "That multiplies the mean by the standard deviation. Use them to find p first."), (F(round(mu * mu / (mu - r))), "That divides the standard deviation by the mean to get 1 − p. Square it first.")]
        wrong = [(v, t) for v, t in wrong if v.denominator == 1]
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
    # Each claim has percents that someone could make.
    claim, ps = rng.choice([("A seed company claims that {p}% of its seeds sprout. In a random sample of {n} seeds, {x} sprout.", (F(3, 4), F(4, 5), F(9, 10))), ("A game's box says that players win {p}% of the time. In {n} games, there are {x} wins.", (F(1, 10), F(1, 5), F(1, 4), F(2, 5))),
                            ("A shop claims that {p}% of its orders arrive the next day. In a random sample of {n} orders, {x} do.", (F(3, 4), F(4, 5), F(9, 10))), ("A town reports that {p}% of its households compost. In a random sample of {n} households, {x} do.", (F(1, 5), F(1, 4), F(2, 5), F(1, 2)))])
    n, p = rng.choice([64, 100, 144, 150, 225, 300, 400, 600, 900]), rng.choice(ps)
    mu, var = n * p, n * p * (1 - p)
    sd = math.isqrt(int(var))
    if var.denominator > 1 or sd * sd != var:
        raise Degenerate
    big = rng.random() < 0.5
    z = rng.choice([2.5, 3, 3.5] if big else [0.5, 1]) * rng.choice([1, -1])
    x = F(mu) + F(z) * sd
    if x.denominator > 1 or not 0 < x < n:
        raise Degenerate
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
               [(O(no if big else yes, r), "A count more than about 2 standard deviations from the mean is unusual. A smaller distance is not."), (O(no if big else yes, far), f"The standard deviation is √({n_(var)}) = {sd}, not {n_(var)}. {Z} standard deviation{' is' if abs(z) == 1 else 's are'} {'unusual' if big else 'ordinary variation'}."), (O(right, far), f"The standard deviation is √({n_(var)}) = {sd}, not {n_(var)}.")],
               f"If the claim is true, the mean is {n}·{dec(float(p))} = {n_(mu)} and the standard deviation is √({n_(mu)}·{dec(float(1 - p))}) = {sd}. The count {n_(x)} is {n_(abs(x - mu))} away, or {Z} standard deviation{'' if abs(z) == 1 else 's'}, which is {'unusual' if big else 'ordinary variation'}.")


def se_size(rng, d):
    """The sample size behind a standard deviation."""
    if rng.random() < 0.6:
        what, ss = rng.choice([("the weights of parcels, in ounces,", (18, 20, 24, 30, 36, 40)), ("the ages of members of a large club, in years,", (12, 15, 18)), ("the lengths of phone calls, in minutes,", (6, 9, 12))])
        s, n = rng.choice(ss), rng.choice([16, 25, 36, 64, 100, 144])
        se = F(s, math.isqrt(n))
        if se.denominator not in (1, 2, 4, 5) or se == 1:
            raise Degenerate
        wrong = [(F(math.isqrt(n)), "That is √n. Square it."), (s * se, "Divide the two standard deviations, do not multiply them."), (F(s * s) / se, f"Square the whole ratio {s}/{n_(se)}, not only {s}."), (F(4 * n), f"With that sample size the standard deviation would be {n_(se / 2)}."), (F(n, 4), f"With that sample size the standard deviation would be {n_(2 * se)}.")]
        return val(rng, f"In a population, {what} have a standard deviation of {s}. For random samples of size n, the sampling distribution of the sample mean has a standard deviation of {n_(se)}. What is n?", n, [(v, t) for v, t in wrong if v.denominator == 1 and v > 1],
                   f"{s}/√n = {n_(se)}, so √n = {s}/{n_(se)} = {math.isqrt(n)} and n = {n}.", fmt=lambda v: dec(float(v), 1))
    n, k = rng.choice([25, 40, 50, 60, 80, 100, 120]), rng.choice([2, 3, 4, 5])
    frac_ = {2: "half", 3: "one third", 4: "one fourth", 5: "one fifth"}[k]
    stat = rng.choice(["sample mean", "sample proportion"])
    wrong = [(F(n * k), f"The standard deviation depends on √n, so n must grow by a factor of {k}²."), (F(n, k), "A smaller sample gives a larger standard deviation."), (F(n * k ** 3), f"The factor for n is {k}², not {k}³."), (F(n * k ** 4), f"The factor for n is {k}² = {k * k}, not {k * k}²."), (F(2 * n * k), f"The factor for n is {k}² = {k * k}, not 2·{k}.")]
    return val(rng, f"For random samples of size {n} from a very large population, the sampling distribution of the {stat} has a certain standard deviation. What sample size would make that standard deviation {frac_} as large?", n * k * k, [(v, t) for v, t in wrong if v.denominator == 1 and v <= 40 * n],
               f"The standard deviation is proportional to 1/√n. To divide it by {k}, multiply n by {k}² = {k * k}: {n}·{k * k} = {n * k * k:,}.", fmt=lambda v: f"{int(v):,}")


def mean_not_one(rng, d):
    """A probability for a mean, not for one value. The numbers are chosen so that the usual
    mistakes (σ in place of σ/√n, or σ/n) also land on a whole number of standard deviations."""
    n, z = rng.choice([(4, 2), (4, 2), (4, 1), (9, 3), (9, 1)])
    z *= rng.choice([1, -1])
    r = math.isqrt(n)
    se = rng.choice([2, 3, 4, 5])
    if se % r and abs(z) == 1:
        raise Degenerate                        # σ/n is offered as a mistake: keep it whole
    s, mu = se * r, rng.randint(14, 60) * 5
    x = mu + z * se
    up = rng.random() < 0.5
    side, off = ("greater", "less") if up else ("less", "greater")
    share = lambda k: 100 - TAIL[k] if up else TAIL[k]
    ans = share(z)
    what, unit = rng.choice([("The weights of a kind of melon", "ounces"), ("The scores on a placement test", "points"), ("The lifetimes of a kind of battery", "hours")])
    P = lambda v: (float(v), dec(v, 2) + "%")
    sds = lambda k: f"{abs(k)} standard deviation{'' if abs(k) == 1 else 's'}"
    miss = z // r if z % r == 0 else None        # what σ itself would give
    wrong = [(P(100 - ans), f"That is the percent of samples with a mean {off} than {x}.")]
    wrong.append((P(share(miss)), f"That is the percent of single values. The standard deviation of the sample mean is {s}/√{n} = {se}, not {s}.") if miss is not None else (P(share(z * r)), f"The standard deviation of the sample mean is {s}/√{n} = {se}, not {s}/{n} = {n_(F(s, n))}."))
    wrong += [(P(share(k)), f"{x} is {sds(z)} of the sample mean from {mu}, not {abs(k)}.") for k in (1, -1, 2, -2, 3, -3) if k * z > 0]
    both = 2 * min(ans, 100 - ans)
    wrong.append((P(both if ans < 50 else 100 - both), "That treats the two tails together. The question asks about one side."))
    return val(rng, f"{what} are normally distributed with a mean of {mu} {unit} and a standard deviation of {s} {unit}. In about what percent of random samples of size {n} is the sample mean {side} than {x} {unit}? Use the empirical rule (68–95–99.7).", P(ans), wrong,
               f"The sample mean has a mean of {mu} and a standard deviation of {s}/√{n} = {se}. {x} is {abs(z)} of these {'above' if z > 0 else 'below'} {mu}, so about {dec(ans, 2)}% of samples have a mean {side} than {x}.")


def sampling_shape(rng, d):
    """Shape and spread of a sampling distribution, for a small and a large sample."""
    n = rng.choice([4, 9, 36, 100, 144])
    way = rng.choice(["right", "left"])
    if way == "right":                          # amounts that cannot be negative: skewed right when σ is about as large as μ
        s, mu = rng.choice([18, 24, 30, 36, 60]), rng.randint(20, 80)
        what = rng.choice(["The amounts, in dollars, spent by customers at a store", "The times, in minutes, that patients wait in an emergency room", "The distances, in miles, that packages travel to a small post office"])
        if not 0.7 * mu <= s <= 1.3 * mu:
            raise Degenerate
    else:                                       # a ceiling near the mean
        s, mu = rng.choice([12, 15, 18]), rng.randint(80, 86)
        what = rng.choice(["The scores, out of 100, on an easy test", "The percents of lessons attended by the students of a college"])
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

CLAIMS = [("adults in the state", "favor a new stadium"), ("students at the college", "live on campus"), ("residents of the county", "own a dog"), ("customers of the bank", "use its app every week"), ("drivers in the city", "have been in a crash")]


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
        return val(rng, f"A 95% confidence interval for the proportion of {pop} who {verb} is {D(lo)} to {D(hi)}. It comes from a random sample of {n}. How many {pop.split()[0]} in the sample {verb}?", x,
                   [(round(lo * n), "That uses the lower end of the interval. The sample proportion is in the middle."), (round(hi * n), "That uses the upper end of the interval. The sample proportion is in the middle."), (n - x, f"That is the number who do not {verb}."), (round(F(95, 100) * n), "95% is the confidence level, not a share of the sample."), (round(F(95, 100) * x), "That takes 95% of the count. The confidence level does not multiply it."), (F(n, 2), "Find the sample proportion from the interval.")],
                   f"The sample proportion is the middle of the interval, ({D(lo)} + {D(hi)})/2 = {D(ph)}. Then {D(ph)}·{n} = {n_(x)}.", fmt=lambda v: dec(float(v), 0))
    if kind == "size":
        k = rng.choice([2, 3])
        if (me * 1000 / k).denominator > 1:
            raise Degenerate
        width = 2 * me
        wrong = [(F(n * k), f"The margin of error depends on √n, so n must grow by a factor of {k}²."), (F(n * k * k * 4), f"The margin of error is half the width of the interval, {D(me)}, not {D(width)}."), (F(n, k), "A smaller sample gives a larger margin of error."), (F(n * k ** 3), f"The factor for n is {k}², not {k}³."), (F(2 * n * k), f"The factor for n is {k}² = {k * k}, not 2·{k}.")]
        return val(rng, f"A 95% confidence interval for the proportion of {pop} who {verb} is {D(lo)} to {D(hi)}. It comes from a random sample of {n}. If a new sample gave the same sample proportion, about how large would it have to be for the margin of error to be {D(me / k)}?", n * k * k, [(v, t) for v, t in wrong if v.denominator == 1],
                   f"The margin of error is ({D(hi)} − {D(lo)})/2 = {D(me)}. To divide it by {k}, multiply n by {k}² = {k * k}: {n * k * k:,}.", fmt=lambda v: f"{int(v):,}")
    z, lev = rng.choice([(1.645, 90), (2.576, 99)])
    new = float(me) * z / 1.96
    R = lambda c, e: (float(c) - e, f"{float(c) - e:.3f} to {float(c) + e:.3f}")
    c = float(ph)
    if c - 2 * new <= 0.01 or c + 2 * new >= 0.99:
        raise Degenerate
    opts = [(R(ph, float(me) * 1.96 / z), f"The interval must get {'narrower' if lev < 95 else 'wider'} when the confidence level {'falls' if lev < 95 else 'rises'}."), (R(ph, float(me) * lev / 95), "The margin of error is proportional to the critical value, not to the confidence level."), (R(ph, 2 * new), "The margin of error is half the width of the interval."), (R(lo, new), "The middle of the interval is the sample proportion, and it stays the same.")]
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
    if inside:
        right = f"No, because the interval includes values of 0.{target} and below."
        wrong = [(f"Yes, because the sample proportion is greater than 0.{target}.", "The sample proportion alone does not allow for sampling variability. Look at the whole interval."),
                 (f"Yes, because most of the values in the interval are greater than 0.{target}.", f"Values from 0.{lo} to 0.{target} are plausible too. The whole interval would have to lie above 0.{target}."), (f"No, because the interval does not include 0.{target}.", f"0.{target} lies between 0.{lo} and 0.{hi}.")]
    else:
        right = f"Yes, because every value in the interval is greater than 0.{target}."
        wrong = [("Yes, because the interval does not include 0.", f"The value in the claim is 0.{target}, not 0. An interval such as 0.10 to 0.20 does not include 0 either."), (f"No, because a sample cannot give evidence about all {pop}.", "A random sample can: the interval allows for sampling variability."),
                 (f"No, because the confidence level is only {lv}%, not 100%.", f"No interval from a sample has a confidence level of 100%. Evidence at the {lv}% level can still be convincing.")]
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


TWO_GROUPS = [("adults under 30", "adults 30 and older", "rent their homes"), ("ninth graders", "twelfth graders", "eat breakfast every day"), ("city residents", "rural residents", "own a bicycle"), ("weekday visitors", "weekend visitors", "buy a guidebook")]
ONE_WAY = ("rent their homes", "eat breakfast every day")       # the first group of the pair has the higher proportion


def two_prop_interval(rng, d):
    """Read direction and size from an interval for a difference."""
    a, b, verb = rng.choice(TWO_GROUPS)
    neg = rng.random() < 0.5
    if neg and verb in ONE_WAY:
        a, b = b, a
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
               [(less, f"Check the order of subtraction: p₁ − p₂ is {'negative' if neg else 'positive'} throughout the interval."), (f"The proportion who {verb} may well be the same among {a} and among {b}, because samples vary.", "The interval does not contain 0, so equal proportions are not plausible."), (f"The proportion of {lead} who {verb} is between {f(lo)} and {f(hi)}, which is higher than the proportion of {trail}.", "The interval estimates a difference between two proportions, not one of the proportions.")],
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
    if verb in ONE_WAY and p1 < p2:
        a, b = b, a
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


CHI = [("students", "grade level", ("Ninth", "Twelfth"), "favorite season", "the school"), ("shoppers", "type of store", ("Grocery", "Hardware"), "payment method", "the town"), ("patients", "clinic", ("North", "South"), "satisfaction level", "the county"), ("birds", "habitat", ("Marsh", "Field"), "type of nest", "the reserve")]


def chi_design(rng, d):
    """Homogeneity or independence: it depends on how the data were collected."""
    who, var, (a, b), resp, place = rng.choice(CHI)
    one = rng.random() < 0.5
    n = rng.choice([200, 300, 400])
    sort = f"{var} ({a.lower() if var != 'clinic' else a} or {b.lower() if var != 'clinic' else b})"
    how = f"One random sample of {n} {who} is taken from {place}, and each is classified by {sort} and by {resp} (four categories)." if one else f"Two separate random samples of {n // 2} {who} are taken in {place}, one for each {sort.replace(" or ", " and ")}, and each of the {who} is classified by {resp} (four categories)."
    ind = f"{var} and {resp} are independent among {who} in {place}"
    hom = f"the distribution of {resp} is the same for each {var}"
    O = lambda t, h, df: f"A test for {t}, with {df} degrees of freedom. H₀: {h}."
    T = ("independence", ind) if one else ("homogeneity", hom)
    U = ("homogeneity", hom) if one else ("independence", ind)
    df, slip = rng.choice([(4, "The number of categories is 4, but the degrees of freedom are (rows − 1)(columns − 1) = 1·3."), (7, "The table has 8 cells, but the degrees of freedom are (rows − 1)(columns − 1) = 1·3, not 8 − 1.")])
    return say(rng, f"{how} Which chi-square test is appropriate?", O(*T, 3),
               [(O(*U, 3), f"There is {'one sample, classified in two ways' if one else 'a separate sample for each ' + var}. That calls for a test for {T[0]}."), (O(*T, df), slip), (O(T[0], f"{var} and {resp} are associated among {who} in {place}" if one else f"the distribution of {resp} is not the same for each {var}", 3), "That is the alternative hypothesis. The null hypothesis states that there is no association or difference.")],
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
    if abs(chi - F(384, 100)) < F(1, 4) or chi > 25 or chi < F(3, 4):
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
    ("paired", "On 35 randomly chosen days, a shop records the number of customers before noon and the number after noon. How many more customers come after noon than before, on average?"),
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


# (mean of what, units, place, a sample that is not random)
T_SCENES = [("weight of the pumpkins", "pumpkins", "in the field", "The {n} pumpkins nearest the gate are weighed"), ("age of the members", "members", "in the club", "The {n} members who come to one meeting are asked"),
            ("length of the trout", "trout", "in the hatchery", "The {n} trout that are easiest to net are measured"), ("price of the books", "books", "in the warehouse", "The {n} books on the shelf by the door are checked")]


def t_conditions(rng, d):
    """Exactly one condition fails, or none does."""
    fail = rng.choice(["random", "ten", "shape", "none"])
    n = rng.choice([40, 45, 50, 60]) if fail != "shape" else rng.choice([9, 12, 15])
    small = fail != "shape" and rng.random() < 0.5
    if small:
        n = rng.choice([12, 15, 18])
    N = rng.choice([4, 5, 6]) * n if fail == "ten" else rng.choice([20, 30, 50]) * n
    what, unit, place, easy = rng.choice(T_SCENES)
    how = easy.format(n=n) if fail == "random" else f"A simple random sample of {n} {unit} is taken without replacement"
    shape = "A dotplot of the sample is strongly skewed, with one high outlier." if fail == "shape" else ("A dotplot of the sample shows no strong skewness and no outliers." if n < 30 else "A dotplot of the sample is skewed to the right.")
    opts = {"random": ("The random condition is not met", f"The {n} {unit} are a random sample."), "ten": ("The 10% condition is not met", f"{n} is no more than 10% of {N:,}."), "shape": ("The normality condition is not met", "With n = " + str(n) + (", at least 30, skewness in the sample is no obstacle." if n >= 30 else ", less than 30, the sample must show no strong skewness or outliers, and it shows none.")), "none": ("All of the conditions are met", "")}
    fault = {"random": f"The {n} {unit} were not chosen at random, so they may differ from the rest.", "ten": f"The sample is {pct(F(n, N), 0)} of the {N:,} {unit}. Sampling without replacement needs at most 10%.", "shape": f"With only {n} values, strong skewness and an outlier rule out a t procedure.", "none": f"The sample is random, {n} is less than 10% of {N:,}, and " + ("n is at least 30." if n >= 30 else "the small sample shows no strong skewness or outliers.")}[fail]
    wrong = [(opts[k][0], opts[k][1] if k != "none" else fault) for k in opts if k != fail]
    return say(rng, f"A t interval is planned for the mean {what} {place}. There are {N:,} {unit} {place}. {how}. {shape} Which statement about the conditions for the interval is true?", opts[fail][0], wrong, fault)


def t_interval_backward(rng, d):
    """From a t interval to the sample standard deviation, or to a new interval."""
    n, t = rng.choice([(9, 2.306), (16, 2.131), (25, 2.064), (36, 2.030), (64, 1.998), (100, 1.984)])
    r = math.isqrt(n)
    what, means, (low, high) = rng.choice([("hours of battery life", (30, 60), (31, 99)), ("minutes to finish a puzzle", (40, 90), (81, 199)), ("pages read in a week", (60, 90), (251, 449)), ("minutes of exercise in a day", (35, 60), (121, 249))])
    s = rng.randint(low, high) / 10
    me = round(t * s / r, 2)
    m_ = rng.randint(*means)
    lo, hi = round(m_ - me, 2), round(m_ + me, 2)
    if lo <= 5:
        raise Degenerate
    D = lambda v: f"{float(v):.1f}"
    ans = round(me * r / t, 1)
    return val(rng, f"From a random sample of size {n}, a 95% confidence interval for the mean number of {what} is {dec(lo, 2)} to {dec(hi, 2)}. The critical value is t* = {t:.3f}. What is the standard deviation of the sample, to the nearest tenth?", ans,
               [(round(2 * me * r / t, 1), "The margin of error is half the width of the interval."), (round(me / t, 1), f"That is the standard error, s/√n. Multiply by √{n} = {r}."), (round(me * n / t, 1), f"The standard error is s/√{n}, not s/{n}."), (round(me, 1), "That is the margin of error."), (round(me * r, 1), "Divide the margin of error by t* first."), (round(me * t, 1), f"The margin of error is t*·s/√{n}. Divide by t* and multiply by {r}."), (round(me * r / 1.96, 1) if n < 30 else round(me * t * r, 1), "That uses z* = 1.96. The interval was made with the t* that is given." if n < 30 else "Divide the margin of error by t*, do not multiply.")],
               f"The margin of error is ({dec(hi, 2)} − {dec(lo, 2)})/2 = {dec(me, 2)}. It equals t*·s/√n, so s = {dec(me, 2)}·{r}/{t:.3f} ≈ {D(ans)}.", fmt=D)


def t_tail(t, df):
    """P(T > t) for t > 0: Simpson's rule on the density from 0 to t."""
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    f = lambda u: c * (1 + u * u / df) ** (-(df + 1) / 2)
    m = 200
    h = t / m
    return 0.5 - h / 3 * (f(0) + f(t) + sum((4 if i % 2 else 2) * f(i * h) for i in range(1, m)))


def t_which_smallest(rng, d):
    """Four studies, one null value: which gives the strongest evidence?"""
    mu = rng.randint(4, 16) * 5
    names = ["Study 1", "Study 2", "Study 3", "Study 4"]
    rows, ts, ps, gaps = [], [], [], []
    for nm in names:
        n = rng.choice([25, 36, 49, 64, 100])
        s = rng.choice([4, 6, 8, 10, 12])
        g = rng.choice([1, 2, 3, 4])
        rows.append([nm, str(mu + g), str(s), str(n)])
        ts.append(g * math.sqrt(n) / s)
        ps.append(t_tail(ts[-1], n - 1))
        gaps.append((g, n, -s))
    order, p = sorted(ts), sorted(ps)
    big = rng.random() < 0.6
    k = ts.index(max(ts) if big else min(ts))
    if order[3] - order[2] < 0.35 or order[1] - order[0] < 0.35:
        raise Degenerate
    # The samples differ in size: the greatest t must also have the least P-value, by a clear factor.
    if ps[k] != (p[0] if big else p[3]) or (p[1] < 1.5 * p[0] if big else p[3] < 1.3 * p[2]):
        raise Degenerate
    # The largest gap alone, or the largest sample alone, must not give the answer away.
    lead = {max(range(4), key=lambda i: gaps[i][0]) if big else min(range(4), key=lambda i: gaps[i][0]), max(range(4), key=lambda i: gaps[i][1]) if big else min(range(4), key=lambda i: gaps[i][1])}
    if lead == {k}:
        raise Degenerate
    return say(rng, f"Four studies each test H₀: μ = {mu} against Hₐ: μ > {mu} with a t test on a random sample of their own. The table gives the sample mean, the sample standard deviation and the sample size. Which study has the {'smallest' if big else 'largest'} P-value?", names[k],
               [(names[i], f"Its test statistic is t = ({rows[i][1]} − {mu})/({rows[i][2]}/√{rows[i][3]}) = {dec(ts[i], 2)}.") for i in range(4) if i != k],
               "The statistics are t = " + ", ".join(dec(t, 2) for t in ts) + f" in order. The {'greatest t gives the smallest' if big else 'least t gives the largest'} P-value here. The degrees of freedom differ, but with samples of 25 or more that changes the P-values far less than the gaps between these values of t.",
               table("Results", ["Study", "Mean", "SD", "n"], rows))


def interval_and_test(rng, d):
    """A two-sided test read from an interval."""
    lev, al = rng.choice([(95, "0.05"), (99, "0.01"), (90, "0.10")])
    what, base, w = rng.choice([("the mean weight, in ounces, of loaves from a bakery", (18, 28), rng.choice([1.6, 2.4, 3.2])), ("the mean wait, in minutes, at a clinic", (20, 50), rng.choice([3.6, 5, 6.2, 8.4])), ("the mean score on a trial exam", (60, 80), rng.choice([2.4, 3.6, 5, 6.2]))])
    lo = rng.randint(*base) + rng.choice([0, .2, .5, .8])
    hi = round(lo + w, 1)
    inside = rng.random() < 0.5
    mu = math.floor(lo) + (1 if inside else rng.choice([-1, -2])) if inside or rng.random() < 0.5 else math.ceil(hi) + 1
    if inside != (lo < mu < hi) or abs(mu - lo) < .15 or abs(mu - hi) < .15:
        raise Degenerate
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
    x, y, ux, uy, unit, by = rng.choice([("the length of a trail", "the time to walk it", "miles", "hours", "kilometers", 1.6), ("the height of a tree", "the width of its trunk", "feet", "inches", "meters", 0.3)] if r > 0 else [("the depth of a pond", "the temperature at the bottom", "feet", "degrees", "meters", 0.3), ("the age of a car", "its price", "years", "hundreds of dollars", "months", 12)])
    times, plus, const = rng.choice([2, 3, 10]), rng.choice([5, 10, 20]), rng.choice([100, 200, 500])
    squares = "That squares r. Nothing here calls for the square."
    ch, ans, why, more = rng.choice([
        (f"Every value of x is converted from {ux} to {unit} by multiplying it by {n_(by)}.", r, "A change of units leaves the z-scores as they were, so r does not change.", [(r * by, f"The values of x are multiplied by {n_(by)}. Their z-scores, and r, are not.")]),
        ("The two variables are exchanged, so that x becomes y and y becomes x.", r, "The correlation treats the two variables alike.", []),
        (f"Every value of y is subtracted from {const}, and the differences are used in place of y.", -r, "Subtracting from a constant turns high values into low ones. The strength stays the same and the direction is reversed.", [((1 - abs(r)) * (1 if r > 0 else -1), f"The values of y are subtracted from {const}. Nothing is subtracted from 1.")]),
        (f"{plus} is added to every value of x, and every value of y is multiplied by {times}.", r, "Adding a constant or multiplying by a positive one leaves the z-scores as they were.", [(r / times, f"The values of y are multiplied by {times}. Their z-scores, and r, are not.")]),
        ("Every value of x is multiplied by −1.", -r, "The sign of every z-score of x is reversed. The strength stays the same and the direction is reversed.", []),
    ])
    flip = "Adding, or multiplying by a positive number, does not reverse the direction." if "added" in ch or "converted" in ch else "High values of one variable still go with high values of the other, and low with low." if ans == r and r > 0 else "High values of one variable still go with low values of the other." if ans == r else "The direction is reversed: high values of the changed variable were low values before."
    return val(rng, f"For a set of data, the correlation between x, {x} in {ux}, and y, {y} in {uy}, is r = {n_(r)}. {ch} What is the correlation for the new data?", ans,
               [(-ans, flip)] + [(v, t) for v, t in more if abs(v) < 1] + [(r * r, squares), (-r * r, squares), (1 if ans > 0 else -1, "The points lie no closer to a line than before.")],
               f"{why} The new correlation is {n_(ans)}.", fmt=lambda v: dec(float(v), 2).replace("-", "−"))


# Each has a cause of one variable only, something that would give a negative correlation, and a misreading of r.
CORR = [
    ("In a sample of 60 towns, the number of fire stations and the number of house fires in a year have a correlation of 0.86. An editorial says that building fire stations leads to more fires.", "Larger towns have both more fire stations and more houses that can burn", ["Towns with old wiring may have more house fires, however many stations they have", "Richer towns may build more fire stations and have fewer house fires", "A correlation of 0.86 is too weak to show that the two numbers are linked"], ["That is a cause of fires only. It does not explain why towns with more stations have more fires.", "That would tend to make the correlation negative.", "0.86 is a strong correlation. The question is what causes the link, not whether there is one."]),
    ("In a sample of 200 employees, the number of cups of coffee drunk in a day and the number of errors at work have a correlation of 0.55. A manager says that coffee causes errors.", "Employees with too little sleep may both drink more coffee and make more errors", ["Employees who are new to a job may make more errors, however much coffee they drink", "Careful employees may drink more coffee and make fewer errors", "The correlation would be different if the coffee were measured in ounces, not in cups"], ["That is a cause of errors only. It does not explain why those who drink more coffee make more errors.", "That would tend to make the correlation negative.", "A correlation does not depend on the units."]),
    ("For 40 children aged 5 to 12, shoe size and score on a reading test have a correlation of 0.78. A blog says that large feet help children read.", "Older children have both larger feet and more practice in reading", ["Children who own many books may read better, whatever the size of their feet", "Children who play a lot of sports may have larger feet and spend less time reading", "Shoe size and reading score are measured in different units, so they cannot be compared"], ["That is a cause of high scores only. It does not explain why children with larger feet read better.", "That would tend to make the correlation negative.", "A correlation does not depend on units, and the two variables may have different ones."]),
    ("Over 25 summers, the number of sunglasses sold and the number of people treated for heat stroke in a city have a correlation of 0.81. A reporter says that sunglasses are dangerous.", "Hot, bright summers raise both the sales and the number of cases", ["Summers with a power failure may bring more cases, whatever the sales of sunglasses", "In recent summers sales may have been higher and, with better warnings, cases fewer", "A correlation of 0.81 means that 81% of the people who were treated wore sunglasses"], ["That is a cause of heat stroke only. It does not explain why the cases rise with the sales.", "That would tend to make the correlation negative.", "A correlation measures the strength of a linear relationship. It is not a percent of people."]),
]


def corr_explanation(rng, d):
    """Find the third variable that explains both."""
    scene, right, wrong, notes = rng.choice(CORR)
    return say(rng, f"{scene} Which is the best reason to doubt the claim?", right, list(zip(wrong, notes)), f"{right}. A variable that affects both can produce a correlation without one causing the other.")


def line_from_summary(rng, d):
    """Use the point of means: find the slope from it and the intercept, or go from it to an observation. The course
    leaves slopes and r to technology (5.5.A.2 to 5.5.A.4), so neither is worked out from standard deviations."""
    b = rng.choice([-1, 1]) * rng.choice([F(1, 2), F(3, 2), F(2), F(5, 2), F(3), F(4)])
    xb, yb = rng.randint(8, 30), rng.randint(50, 140)
    k = rng.choice([-10, -8, -6, -4, 4, 6, 8, 10])
    x, step = xb + k, b * k
    if x <= 0 or x == xb:
        raise Degenerate
    D = lambda v: dec(float(v), 2).replace("-", "−")
    side = f"{abs(k)} {'above' if k > 0 else 'below'} the mean"
    move = f"{'+' if step > 0 else '−'} {D(abs(step))}"
    if rng.random() < 0.5:
        a = yb - b * xb
        ans = yb + step
        if a == 0 or abs(a) > 150:
            raise Degenerate
        wrong = [(F(yb * x, xb), "That takes ȳ ÷ x̄ as the slope, which works only for a line through the origin. Use the intercept."),
                 (yb - step, f"Check the direction: the slope is {D(b)}, and x is {side}."),
                 (a + step, f"Start at the intercept with all of x, or at the mean with the distance from it. This mixes the two."),
                 (yb + b * x, "From the point of means, multiply the slope by the distance of x from its mean."), (yb, f"That is the prediction at x = {xb}.")]
        return val(rng, f"A least-squares line has a y-intercept of {D(a)}. The mean of x is {xb} and the mean of y is {yb}. What does the line predict for y when x = {x}?", ans,
                   [(v, t) for v, t in wrong if abs(v - yb) <= 5 * abs(step) + 20 and (100 * v).denominator == 1],
                   f"The line passes through the point of means, so its slope is ({yb} − {par(a)})/{xb} = {D(b)}. x = {x} is {side}, so the prediction is {yb} {move} = {D(ans)}.", fmt=D)
    e = nz(rng, -9, 9)
    if abs(e) in (abs(step), 1):
        raise Degenerate
    ans = yb + step + e
    wrong = [(yb + step - e, "Residual = observed − predicted, so the observed value is the prediction plus the residual."), (yb + step, "That is the prediction. Add the residual."),
             (yb + e, "The residual is measured from the line, not from the mean of y."), (yb - step + e, f"Check the direction: the slope is {D(b)}, and x is {side}."),
             (yb + b * x + e, "Multiply the slope by the distance of x from its mean, not by x.")]
    return val(rng, f"A least-squares line has a slope of {D(b)}. The mean of x is {xb} and the mean of y is {yb}. An observation with x = {x} has a residual of {n_(e)}. What is its value of y?", ans,
               [(v, t) for v, t in wrong if abs(v - yb) <= 5 * abs(step) + 20],
               f"The line passes through ({xb}, {yb}). x = {x} is {side}, so the prediction is {yb} {move} = {D(yb + step)}. The observed value is {D(yb + step)} {'+' if e > 0 else '−'} {abs(e)} = {D(ans)}.", fmt=D)


# x and y in full, one unit of x, x at 0, y in short, units of y, slopes, intercepts, an x, sizes of the residual
REGS = [
    ("the number of hours a tutor works with a student, x, and the gain in the student's test score, y, in points", "hour of tutoring", "0 hours of tutoring", "score gain", "{} points", (2.4, 3.1, 1.8), (4, 6, 9), 10, (2.5, 3.5, 4.2, 6.1)),
    ("the area of an apartment, x, in square meters, and its monthly rent, y, in dollars", "square meter", "an area of 0", "rent", "${}", (14.5, 12.8, 16.2), (310, 250, 420), 60, (25, 48, 61, 85)),
    ("the number of years since a tree was planted, x, and its height, y, in feet", "year", "0 years", "height", "{} feet", (1.3, 1.7, 0.9), (4, 6, 8), 20, (2.5, 3.5, 4.2)),
    ("the number of miles a car has been driven, x, in thousands, and its price, y, in dollars", "thousand miles", "0 miles", "price", "${}", (-140, -110, -220), (24000, 21000, 26000), 50, (250, 350, 420, 610)),
]


def regression_meaning(rng, d):
    """Slope, intercept, r² and a residual. Every option uses the number asked about, so
    that it cannot be found by looking for the number."""
    what, step, zero, yn, form, slopes, ints, x0, sizes = rng.choice(REGS)
    b, a = rng.choice(slopes), rng.choice(ints)
    r2 = rng.choice([58, 64, 71, 77, 83])
    res = rng.choice(sizes) * rng.choice([1, -1])
    Y = lambda v: form.format(f"{abs(v):,.2f}" if "$" in form and v % 1 else f"{abs(v):,}")
    up, down = ("rises", "falls") if b > 0 else ("falls", "rises")
    side, back = ("higher", "lower") if res > 0 else ("lower", "higher")
    s = {
        "the slope": (f"The predicted {yn} {up} by {Y(b)} for each extra {step}.", [(f"The predicted {yn} is {Y(b)} for {zero}.", "That would describe the constant term, the prediction at x = 0."), (f"The observed {yn} {up} by exactly {Y(b)} for each extra {step}.", "The line gives predicted values. The observations scatter around it."), (f"The predicted {yn} {up} by {Y(b)} in all from the smallest x to the largest.", "The slope is the change for one unit of x, not for the whole range.")]),
        "r²": (f"The line accounts for {r2}% of the variation in the {yn}.", [(f"The line passes through {r2}% of the points on the scatterplot.", "r² says nothing about how many points lie on the line. There may be none."), (f"The predicted {yn} is correct for {r2}% of the observations.", "r² is a share of the variation, not a share of correct predictions."), (f"The correlation between x and y is {'' if b > 0 else '−'}0.{r2}.", f"That is r², the square of the correlation.")]),
        "the residual": (f"At x = {x0}, the observed {yn} is {Y(res)} {side} than the line predicts.", [(f"At x = {x0}, the observed {yn} is {Y(res)} {back} than the line predicts.", f"The residual is observed minus predicted, and it is {'positive' if res > 0 else 'negative'}."), (f"At x = {x0}, the observed {yn} is {Y(res)} {side} than the mean {yn}.", "A residual is measured from the line, not from the mean of y."), (f"At x = {x0}, the predicted {yn} is {Y(res)} {side} than the mean {yn}.", "A residual compares an observed value with the predicted one.")]),
        "the y-intercept": (f"The predicted {yn} is {Y(a)} for {zero}.", [(f"The predicted {yn} {up} by {Y(a)} for each extra {step}.", "That would describe the coefficient of x."), (f"The mean {yn} of all the observations is {Y(a)}.", "The mean of y is the prediction at the mean of x, not at x = 0."), (f"The smallest {yn} among the observations is {Y(a)}.", "The constant term is a prediction. No observation needs to have that value.")]),
    }
    k = rng.choice(list(s))
    neg = lambda v: f"{v:,}".replace("-", "−")
    name = {"the slope": "the number " + neg(b), "r²": f"r² = 0.{r2}", "the residual": f"the residual, {neg(res)}", "the y-intercept": f"the number {a:,}"}[k]
    line = f"ŷ = {a:,} {'+' if b > 0 else '−'} {abs(b)}x"
    return say(rng, f"A least-squares line relates {what}. Its equation is {line}, with r² = 0.{r2}. At x = {x0} the residual is {neg(res)}. Which statement interprets {name}?", s[k][0], s[k][1],
               {"the slope": "The coefficient of x is the change in the predicted value for each unit of x.", "r²": "r² is the proportion of the variation in y that the linear relationship with x accounts for.", "the residual": "A residual is the observed value minus the predicted value.", "the y-intercept": "The constant term is the predicted value at x = 0, which may or may not make sense in context."}[k])


def residual_backward(rng, d):
    """Use a residual to find an actual value, an input or a coefficient."""
    b, a = nz(rng, -6, 8), rng.randint(20, 90)
    x = rng.randint(3, 15)
    kind = rng.choice(["input", "slope", "actual"])
    # In the first two kinds the residual is a multiple of the divisor, so that the mistakes are whole numbers like the answer.
    res = nz(rng, -9, 9) if kind == "actual" else (abs(b) if kind == "input" else x) * nz(rng, -2, 2)
    pred = a + b * x
    y = pred + res
    if y <= 0 or pred <= 0 or abs(b) == 1 or abs(res) > 12:
        raise Degenerate
    line = f"ŷ = {a} {'+' if b > 0 else '−'} {abs(b)}x"
    twice = "The residual is observed minus predicted, so the predicted value is y minus the residual, not y plus it."
    if kind == "input":
        wrong = [(F(y - a, b), f"That uses the observed y. The line gives the predicted value, {y} − {par(res)}."), (F(y + res - a, b), twice), (F(pred - res - a, b), "That subtracts the residual from y twice."), (F(pred, abs(b)), f"Take the constant, {a}, into account before you divide."), (F(y, abs(b)), "That uses neither the residual nor the constant.")]
        return val(rng, f"A least-squares line is {line}. One observation has y = {y} and a residual of {n_(res)}. What is its value of x?", x, [(v, t) for v, t in wrong if v > 0],
                   f"The predicted value is {y} − {par(res)} = {pred}. Then {a} {'+' if b > 0 else '−'} {abs(b)}x = {pred} gives x = {x}.", fmt=lambda v: dec(float(v), 2).replace("-", "−"))
    if kind == "slope":
        return val(rng, f"A least-squares line has the equation ŷ = {a} + bx. The observation ({x}, {y}) has a residual of {n_(res)}. What is the value of b?", b,
                   [(F(y - a, x), "The line does not pass through this point. Find the predicted value first."), (F(y + res - a, x), twice), (F(pred - res - a, x), "That subtracts the residual from y twice."), (F(pred, x), f"Subtract the constant, {a}, before you divide.")],
                   f"The predicted value is {y} − {par(res)} = {pred}. So {a} + {x}b = {pred}, and b = {n_(b)}.", fmt=lambda v: dec(float(v), 2).replace("-", "−"))
    x2 = x + rng.randint(2, 6)
    res2 = nz(rng, -9, 9)
    p2 = a + b * x2
    if res2 == res or p2 <= 0:
        raise Degenerate
    diff = (p2 + res2) - y
    return val(rng, f"A least-squares line is {line}. The observation at x = {x} has a residual of {n_(res)}, and the one at x = {x2} has a residual of {n_(res2)}. By how much does the observed y change from the first to the second?", diff,
               [(p2 - pred, "That is the change in the predicted value. The residuals differ too."), (p2 - pred - (res2 - res), "The observed value is the predicted value plus the residual, not minus it."), (p2 - pred + res2 + res, "Subtract the first residual, do not add it."), (p2 - pred + res2, f"The first observation has a residual too, {n_(res)}."), (p2 - pred - res, f"The second observation has a residual too, {n_(res2)}."), (b + res2 - res, f"The prediction changes by {n_(b)} for each unit of x, and x changes by {x2 - x}.")],
               f"The prediction changes by {n_(b)}·{x2 - x} = {n_(p2 - pred)} and the residual by {n_(res2)} − {par(res)} = {n_(res2 - res)}. Together the observed y changes by {n_(diff)}.", fmt=lambda v: dec(float(v), 2).replace("-", "−"))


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
