"""Graph families for AP Statistics.

Histograms, dot plots, box plots, normal curves, the graph of a discrete
probability distribution, dot plots of simulated results, scatterplots,
lines of best fit and residual plots. The kinds of graph follow the course
description that takes effect with the May 2027 exam (topics 1.5, 1.7, 1.8,
2.8, 2.11, 2.12 and 5.1 to 5.5): cumulative frequency graphs, influential
points and transformations are no longer in it, so nothing here asks for them.

Every family draws its figure with the builders in ``figures.py`` and works
its answer out from the numbers the figure is drawn from. The families are
registered in ``stats_gen.FAMILIES``; ``FIGURE_FAMILIES`` lists them for the
stress test, the second computation and the preview fixture
(``tools/audit/stats_figures.py``).

Conventions, as in ``physics_figures``: ``fn(rng, difficulty) -> body``; four
options; the three tiers of a family ask different things of the figure; a
draw whose numbers would make two options equal raises ``Degenerate`` and is
drawn again. Quartiles are the medians of the lower and upper halves, with
the median left out of both when the count is odd (``figures.five_number``).
"""
from __future__ import annotations

import functools
import math
import re
from fractions import Fraction

from . import figures as F
from .ap_core import Degenerate, numeric_values, retrying
from .physics_figures import _RESIDUALS, ask, mixed, n_  # noqa: F401  (mixed is used by stats_gen)

FIGURE_FAMILIES = []
# a number that was only filled in, with no slip that leads to it
_FILLED_IN = re.compile(r"^Close, but not|check each step of the calculation|check the decimal point")


def family(fn):
    """Register a figure family: redraw degenerate draws, tag the body and
    write the figure's description with ASCII minus signs."""
    drawn = retrying(fn)

    @functools.wraps(fn)
    def run(rng, d):
        body = drawn(rng, d)
        if fn.__name__ in ("sf_boxplot", "sf_dotplot", "sf_histogram", "sf_normal", "sf_simulation"):       # the ACT's: every wrong answer has its reason
            for _ in range(40):
                if not any(_FILLED_IN.search(c.get("rationale") or "") for c in body["choices"]):
                    break
                body = drawn(rng, d)
        fig = body["stimulus"]["figure"]
        fig["alt"] = fig["alt"].replace("−", "-")
        for tag in ("statistics", "figure", "graph", "fig:" + fn.__name__):
            if tag not in body["tags"]:
                body["tags"].append(tag)
        return body
    FIGURE_FAMILIES.append(run)
    return run


def _pc(v) -> str:
    return f"{n_(v)}%"


_ONE = {"points": "point", "minutes": "minute", "hours": "hour", "pounds": "pound", "seconds": "second", "years": "year",
        "grams": "gram", "dollars": "dollar", "units": "unit", "kilojoules": "kilojoule"}


def _u(v, unit) -> str:
    """A number with its unit; one of something takes the singular ("1 point per hour")."""
    first, _, rest = unit.partition(" ")
    if abs(float(v)) == 1 and first in _ONE:
        unit = _ONE[first] + (" " + rest if rest else "")
    return f"{n_(v)} {unit}"


def _capped(body, top):
    """Draw again if an option is a number above ``top`` (a probability above 1, more heads than tosses)."""
    values = numeric_values([c["text"] for c in body["choices"]])
    if values and len(values) == 4 and max(values) > top + 1e-9:
        raise Degenerate("an option out of range")
    return body


def _ordinal(k: int) -> str:
    if 10 <= k % 100 <= 20:
        return f"{k}th"
    return f"{k}{ {1: 'st', 2: 'nd', 3: 'rd'}.get(k % 10, 'th') }"


def _tidy(v, places=2) -> bool:
    """True when ``v`` has at most ``places`` decimal places."""
    return abs(round(float(v), places) - float(v)) < 1e-9


def _apart(body, margin):
    """Draw again if a wrong number is within ``margin`` of the right one: an
    "about how many" question must not offer a second answer that is about right."""
    values = numeric_values([c["text"] for c in body["choices"]])
    if values and len(values) == 4:                       # the course has four choices; a fifth would be padding
        right = next(v for v, c in zip(values, body["choices"]) if c["id"] == body["correct_choice"])
        if sum(abs(v - right) < margin for v in values) > 1:
            raise Degenerate("two options close together")
    return body


def _gain(pts):
    """The share of the variation in y that a bend would explain beyond a straight line."""
    n = len(pts)
    mx, my = sum(x for x, _ in pts) / n, sum(y for _, y in pts) / n
    sxx = sum((x - mx) ** 2 for x, _ in pts)
    b = sum((x - mx) * (y - my) for x, y in pts) / sxx
    res = [(x, y - my - b * (x - mx)) for x, y in pts]
    sq = [(x - mx) ** 2 for x, _ in pts]
    msq = sum(sq) / n
    b2 = sum((x - mx) * (q - msq) for (x, _), q in zip(pts, sq)) / sxx
    bend = [q - msq - b2 * (x - mx) for (x, _), q in zip(pts, sq)]          # the squared term, with the line taken out
    num = sum(e * c for (_, e), c in zip(res, bend))
    den = sum(c * c for c in bend) * sum((y - my) ** 2 for _, y in pts)
    return num * num / den if den else 0.0


def _middle(lo, hi):
    """Positions (counted from 1) of the middle value, or the two middle
    values, of the values in places ``lo`` to ``hi`` of an ordered list."""
    n = hi - lo + 1
    return [lo + n // 2] if n % 2 else [lo + n // 2 - 1, lo + n // 2]


# --------------------------------------------------------------------------- histograms

# (what the histogram shows, caption, axis title, unit, the things counted, "a commute time", starts, widths)
_HIST = [
    ("the commute times of {n} employees of a company", "Commute times of employees", "Commute time (minutes)", "minutes",
     "employees", "a commute time", [0, 10], [5, 10]),
    ("the scores of {n} students on a chemistry test", "Scores on a chemistry test", "Score (points)", "points",
     "students", "a score", [30], [10]),
    ("the weights of {n} pumpkins at a farm stand", "Weights of pumpkins", "Weight (pounds)", "pounds",
     "pumpkins", "a weight", [4, 6], [2, 4]),
    ("the lengths of {n} songs on a playlist", "Lengths of songs", "Length (seconds)", "seconds",
     "songs", "a length", [120, 150], [30]),
    ("the ages of {n} members of a hiking club", "Ages of club members", "Age (years)", "years",
     "members", "an age", [10, 20], [10]),
    ("the battery lives of {n} phones in a test", "Battery lives of phones", "Battery life (hours)", "hours",
     "phones", "a battery life", [8, 10], [2]),
    ("the heights of {n} sunflowers in a garden", "Heights of sunflowers", "Height (cm)", "cm",
     "sunflowers", "a height", [100, 120], [20]),
    ("the times {n} runners took to finish a 5 km race", "Finishing times in a 5 km race", "Time (minutes)", "minutes",
     "runners", "a time", [15, 20], [5]),
]

# Counts by interval. Every total is 20, 25, 40 or 50 and no bar is taller
# than 16, so each height can be read against grid lines one or two apart.
_SHAPES = {
    "right": [[6, 9, 5, 3, 1, 1], [10, 14, 8, 5, 2, 1], [5, 7, 4, 2, 1, 1], [12, 16, 10, 7, 3, 2], [9, 12, 8, 6, 3, 2],
              [8, 6, 5, 3, 2, 1], [14, 11, 6, 5, 3, 1], [7, 5, 4, 2, 1, 1], [16, 13, 9, 6, 4, 2]],
    "sym": [[1, 4, 8, 7, 4, 1], [2, 6, 12, 12, 6, 2], [1, 3, 6, 6, 3, 1], [3, 8, 14, 14, 8, 3], [2, 5, 11, 5, 2],
            [3, 9, 16, 9, 3], [1, 4, 7, 8, 4, 1], [2, 7, 12, 11, 6, 2]],
    "bimodal": [[3, 7, 2, 2, 7, 4], [5, 12, 4, 3, 11, 5], [6, 14, 5, 4, 14, 7], [2, 6, 2, 1, 6, 3]],
    "uniform": [[4, 4, 5, 4, 4, 4], [7, 6, 7, 7, 6, 7], [8, 9, 8, 8, 9, 8], [3, 4, 3, 3, 4, 3]],
}
_SHAPE_NAME = {"right": "Skewed to the right", "left": "Skewed to the left", "sym": "Roughly symmetric with a single peak",
               "bimodal": "Bimodal, with two separate peaks", "uniform": "Roughly uniform"}
_SHAPE_NOTE = {"right": "A distribution skewed to the right has its long tail toward the larger values.",
               "left": "A distribution skewed to the left has its long tail toward the smaller values.",
               "sym": "A symmetric, single-peaked distribution has one tall middle with the bars falling away alike on both sides.",
               "bimodal": "A bimodal distribution has two tall groups of bars with a dip between them.",
               "uniform": "A uniform distribution has bars of about the same height all the way across."}
_SHAPE_WHY = {"right": "The tallest bars are at the left and the bars trail off toward the larger values, so the long tail is on the right.",
              "left": "The tallest bars are at the right and the bars trail off toward the smaller values, so the long tail is on the left.",
              "sym": "There is one peak in the middle and the bars fall away in about the same way on both sides.",
              "bimodal": "There are two tall groups of bars with much shorter bars between them.",
              "uniform": "All the bars are about the same height."}


def _hist(rng, shapes=("right", "left", "sym", "bimodal", "uniform")):
    shape = rng.choice(list(shapes))
    counts = list(rng.choice(_SHAPES["right" if shape == "left" else shape]))
    if shape == "left" or (shape != "right" and rng.random() < 0.5):
        counts.reverse()
    ctx = rng.choice(_HIST)
    lo, w = rng.choice(ctx[6]), rng.choice(ctx[7])
    edges = [lo + i * w for i in range(len(counts) + 1)]
    top = max(counts)
    y = (0, top if top <= 10 else 2 * math.ceil(top / 2), 1 if top <= 10 else 2)
    fig = F.histogram(ctx[1], ctx[2], f"Number of {ctx[4]}", edges, counts, y=y)
    return shape, counts, edges, ctx, fig


def _bin_of(counts, k):
    """The interval that holds the k-th smallest value."""
    seen = 0
    for i, c in enumerate(counts):
        seen += c
        if k <= seen:
            return i
    raise ValueError(k)


def _bin_question(rng, fig, intro, counts, edges, unit, places, name, prompt, lead, *, sub, tags):
    """Which interval holds the value(s) in ``places``: the median or a quartile."""
    bins = {_bin_of(counts, k) for k in places}
    if len(bins) > 1:
        raise Degenerate("the middle falls between two bars")
    j = bins.pop()
    n = sum(counts)
    iv = lambda i: f"{edges[i]} to {edges[i + 1]} {unit}"
    modal = max(range(len(counts)), key=lambda i: counts[i])
    wrong = []
    for i in range(len(counts)):
        if i == j:
            continue
        upto = sum(counts[:i + 1])
        if i == modal:
            note = f"That is the tallest bar. The {name} is found by counting values in order, wherever the tallest bar is."
        elif i < j:
            note = f"The bars up to {edges[i + 1]} {unit} hold only {upto} of the {n} values, so the {name} has not been reached yet."
        else:
            note = f"The bars before {edges[i]} {unit} already hold {sum(counts[:i])} of the {n} values, so the {name} comes earlier."
        wrong.append((iv(i), note))
    which = (f"the {_ordinal(places[0])} value" if len(places) == 1 else
             f"halfway between the {_ordinal(places[0])} and {_ordinal(places[1])} values")
    before = sum(counts[:j])
    return ask(rng, fig, intro + " " + prompt, iv(j), wrong, sub=sub, tags=tags,
               why=f"{lead} {which}, counting from the smallest. The bars before {edges[j]} {unit} hold {before} values and the bar "
                   f"from {edges[j]} to {edges[j + 1]} {unit} brings the count to {before + counts[j]}, so the {name} is in that interval.")


def _hist_share(rng, fig, intro, counts, edges, ctx, i, j, *, percent, sub, tags):
    """How many, or what percent, of the values are in the bars ``i`` to ``j - 1``."""
    unit, things, a_value = ctx[3], ctx[4], ctx[5]
    n, k = sum(counts), sum(counts[i:j])
    if i == 0:
        words, others = f"less than {edges[j]} {unit}", f"at least {edges[j]} {unit}"
    elif j == len(counts):
        words, others = f"at least {edges[i]} {unit}", f"less than {edges[i]} {unit}"
    else:
        words, others = f"at least {edges[i]} {unit} but less than {edges[j]} {unit}", "outside that range"
    alts = [(n - k, f"That counts the {things} with {a_value} {'of ' if others != 'outside that range' else ''}{others}."),
            (counts[i], f"That is one bar only. Add every bar for {a_value} of {words}."),
            (counts[j - 1], f"That is one bar only. Add every bar for {a_value} of {words}.")]
    if i > 0:
        alts.append((k + counts[i - 1], f"The bar that ends at {edges[i]} {unit} holds values less than {edges[i]}, so it is not included."))
        alts.append((sum(counts[i:]), f"That counts everything from {edges[i]} {unit} up, past {edges[j]}.") if j < len(counts) else
                    (k - counts[i], f"The bar that starts at {edges[i]} {unit} is included."))
    if j < len(counts):
        alts.append((k + counts[j], f"The bar that starts at {edges[j]} {unit} holds values of {edges[j]} or more, so it is not included."))
        if i == 0:
            alts.append((k - counts[j - 1], f"The bar that ends at {edges[j]} {unit} is included."))
    added = " + ".join(str(c) for c in counts[i:j]) + (f" = {k}" if j - i > 1 else "")
    if not percent:
        return ask(rng, fig, f"{intro} How many of the {things} had {a_value} of {words}?", n_(k),
                   [(n_(v), note) for v, note in alts if 0 < v != k] + [(n_(n), f"That is all {n} of the {things}.")],
                   sub=sub, tags=tags, why=f"Add the heights of the bars for {words}: {added}.")
    pct = Fraction(100 * k, n)
    wrong = [(_pc(Fraction(100 * v, n)), note + " Then divide by the total.") for v, note in alts if 0 < v != k and v < n]
    if Fraction(k) != pct:
        wrong.insert(1, (_pc(k), f"That is the number of {things}. Divide it by the total, {n}, for the percent."))
    return ask(rng, fig, f"{intro} What percent of the {things} had {a_value} of {words}?", _pc(pct), wrong, sub=sub, tags=tags,
               why=f"The bars for {words} hold {added} of the {n} {things}, and {k}/{n} = {_pc(pct)}.")


@family
def sf_histogram(rng, d):
    """A histogram: counts and shape; the median's interval and a percent; a quartile's interval and a percent in a range."""
    sub, tags = "shape", ["histogram"]
    if d == "easy" and rng.random() < 0.4:
        shape, counts, edges, ctx, fig = _hist(rng)
        intro = f"The histogram shows {ctx[0].format(n=sum(counts))}."
        return ask(rng, fig, intro + " Which best describes the shape of the distribution?", _SHAPE_NAME[shape],
                   [(_SHAPE_NAME[s], _SHAPE_NOTE[s]) for s in _SHAPE_NAME if s != shape], sub=sub, tags=tags + ["shape"],
                   why=_SHAPE_WHY[shape])
    shape, counts, edges, ctx, fig = _hist(rng)
    n, unit, last = sum(counts), ctx[3], len(counts)
    intro = (f"The histogram shows {ctx[0].format(n=n)}. Each bar includes its left endpoint but not its right endpoint.")
    if d == "easy":
        i = rng.randrange(1, last)
        lo_side = rng.random() < 0.5
        return _hist_share(rng, fig, intro, counts, edges, ctx, 0 if lo_side else i, i if lo_side else last, percent=False,
                           sub="center", tags=tags + ["reading"])
    if d == "medium":
        if rng.random() < 0.55:
            return _bin_question(rng, fig, intro, counts, edges, unit, _middle(1, n), "median",
                                 f"Which interval contains the median of the {n} values?",
                                 f"With {n} values in order, the median is", sub="center", tags=tags + ["median"])
        i = rng.randrange(2, last - 1)
        lo_side = rng.random() < 0.5
        return _hist_share(rng, fig, intro, counts, edges, ctx, 0 if lo_side else i, i if lo_side else last, percent=True,
                           sub="center", tags=tags + ["percent"])
    if rng.random() < 0.55:
        first = rng.random() < 0.5
        half = n // 2
        places = _middle(1, half) if first else _middle(n - half + 1, n)
        name = "first quartile" if first else "third quartile"
        lead = (f"The {name} is the median of the {'smallest' if first else 'largest'} {half} values, which is")
        return _bin_question(rng, fig, intro, counts, edges, unit, places, name,
                             f"Which interval contains the {name} ({'Q1' if first else 'Q3'}) of the {n} values?", lead,
                             sub="variability", tags=tags + ["quartiles"])
    i = rng.randrange(1, last - 2)
    j = rng.randrange(i + 2, last)
    return _hist_share(rng, fig, intro, counts, edges, ctx, i, j, percent=True, sub="center", tags=tags + ["percent"])


# --------------------------------------------------------------------------- dot plots

# (what each dot is, caption, axis title, unit, lowest and highest value on the axis)
_DOTS = [
    ("the number of books that each of {n} students read last month", "Books read last month", "Number of books", "books", 0, 9),
    ("the scores of {n} students on a 10-point quiz", "Scores on a 10-point quiz", "Score (points)", "points", 1, 10),
    ("the number of goals a hockey team scored in each of {n} games", "Goals scored in a game", "Number of goals", "goals", 0, 9),
    ("the hours of sleep that {n} students reported for one night", "Hours of sleep", "Sleep (hours)", "hours", 2, 11),
    ("the number of pull-ups completed by each of {n} students", "Pull-ups completed", "Number of pull-ups", "pull-ups", 0, 12),
    ("the number of text messages that {n} people sent in one hour", "Text messages sent in an hour", "Number of messages",
     "messages", 0, 12),
    ("the ages of the {n} children at a birthday party", "Ages of children at a party", "Age (years)", "years", 2, 12),
]


def _dots(rng, n, *, far=False):
    ctx = rng.choice(_DOTS)
    lo, hi = ctx[4], ctx[5]
    c = rng.randint(lo + 2, hi - (4 if far else 2))
    vals = [min(hi, max(lo, c + rng.choice([-2, -1, -1, 0, 0, 0, 1, 1, 2]))) for _ in range(n - (1 if far else 0))]
    if far:
        vals.append(hi if rng.random() < 0.75 or c - lo < 4 else lo)
    vals.sort()
    if max(vals.count(v) for v in vals) > 6 or len(set(vals)) < 4:
        raise Degenerate("a tall or narrow dot plot")
    return ctx, vals, F.dot_plot(ctx[1], ctx[2], vals, (lo, hi, 1))


def _mean_of(vals):
    return Fraction(sum(vals), len(vals))


def _modes(vals):
    top = max(vals.count(v) for v in vals)
    return [v for v in sorted(set(vals)) if vals.count(v) == top]


@family
def sf_dotplot(rng, d):
    """A dot plot: median or range; mean or interquartile range; the 1.5 × IQR fences."""
    tags = ["dot_plot"]
    if d == "easy":
        n = rng.choice([9, 11, 13])
        ctx, vals, fig = _dots(rng, n)
        unit, intro = ctx[3], f"The dot plot shows {ctx[0].format(n=n)}."
        med, mean, modes = vals[n // 2], _mean_of(vals), _modes(vals)
        if rng.random() < 0.6:
            wrong = [(Fraction(vals[0] + vals[-1], 2), "That is halfway between the smallest and largest values, not the middle value in order."),
                     ((n + 1) // 2, f"That is the place of the median in the ordered list (the {_ordinal((n + 1) // 2)} dot), not its value."),
                     (med + 1, "Count the dots in order from the left: the median is the middle one."),
                     (med - 1, "Count the dots in order from the left: the median is the middle one.")]
            if _tidy(mean, 1):
                wrong.insert(0, (mean, "That is the mean. The median is the middle value in order."))
            if len(modes) == 1:
                wrong.insert(0, (modes[0], "That is the value with the most dots (the mode), not the middle value."))
            return ask(rng, fig, intro + " What is the median?", n_(med), [(n_(v), note) for v, note in wrong if v >= 0],
                       sub="center", tags=tags + ["median"],
                       why=f"There are {n} dots, so the median is the {_ordinal((n + 1) // 2)} dot counting from either end. "
                           f"It is at {med}.")
        rng_ = vals[-1] - vals[0]
        q = F.five_number(vals)
        wrong = [(vals[-1], "That is the largest value. The range is the largest value minus the smallest."),
                 (len(set(vals)), "That is the number of columns of dots. The range is the largest value minus the smallest."),
                 (rng_ + 1, "The range is the largest value minus the smallest, with nothing added."),
                 (q[3] - q[1], "That is the interquartile range, the spread of the middle half only."),
                 (n, "That is the number of dots.")]
        return ask(rng, fig, intro + " What is the range of the data?", n_(rng_), [(n_(v), note) for v, note in wrong],
                   sub="variability", tags=tags + ["range"],
                   why=f"The largest value is {vals[-1]} and the smallest is {vals[0]}: {vals[-1]} − {vals[0]} = {rng_}.")
    if d == "medium":
        n = rng.choice([8, 10, 12])
        ctx, vals, fig = _dots(rng, n)
        unit, intro = ctx[3], f"The dot plot shows {ctx[0].format(n=n)}."
        lo, q1, med, q3, hi = F.five_number(vals)
        if rng.random() < 0.5:
            mean, total, cols = _mean_of(vals), sum(vals), sorted(set(vals))
            if not _tidy(mean, 1):
                raise Degenerate("an untidy mean")
            wrong = [(med, "That is the median. For the mean, add all the values and divide by how many there are."),
                     (Fraction(lo + hi, 2), "That is halfway between the smallest and largest values. Every dot counts toward the mean.")]
            if len(_modes(vals)) == 1:
                wrong.append((_modes(vals)[0], "That is the value with the most dots (the mode)."))
            for v, note in ((Fraction(sum(cols), len(cols)), "Each dot counts once: a column of three dots adds its value three times."),
                            (Fraction(total, len(cols)), f"Divide the total by the number of dots, {n}, not by the number of columns.")):
                if _tidy(v, 1):
                    wrong.append((v, note))
            again = "Add the values again, counting every dot once, and divide by the number of dots."
            wrong += [(mean - Fraction(1, 2), again), (mean + Fraction(1, 2), again), (mean - 1, again), (mean + 1, again)]
            listed = " + ".join(f"{vals.count(v)}({v})" for v in cols)
            return ask(rng, fig, intro + " What is the mean?", n_(mean), [(n_(v), note) for v, note in wrong],
                       sub="center", tags=tags + ["mean"],
                       why=f"The total is {listed} = {total}, and {total} ÷ {n} = {n_(mean)}.")
        iqr = q3 - q1
        if iqr == 0:
            raise Degenerate("no spread in the middle half")
        wrong = [(hi - lo, "That is the range. The interquartile range is Q3 − Q1."), (q3, "That is Q3. Subtract Q1 from it."),
                 (med - q1, "That is the median minus Q1. The interquartile range is Q3 − Q1."),
                 (q3 - med, "That is Q3 minus the median. The interquartile range is Q3 − Q1."),
                 (1.5 * iqr, "That is 1.5 times the interquartile range, the distance to a fence."), (q1, "That is Q1. Subtract it from Q3."),
                 (iqr - Fraction(1, 2), "Count to the middle of each half again."), (iqr - 1, "Count to the middle of each half again."),
                 (iqr + Fraction(1, 2), "Count to the middle of each half again.")]
        half = n // 2
        return ask(rng, fig, intro + " What is the interquartile range (IQR)?", n_(iqr),
                   [(n_(v), note) for v, note in wrong if v > 0], sub="variability", tags=tags + ["iqr"],
                   why=f"Q1 is the median of the smallest {half} values, {n_(q1)}, and Q3 is the median of the largest {half}, "
                       f"{n_(q3)}. IQR = {n_(q3)} − {n_(q1)} = {n_(iqr)}.")
    n = rng.choice([10, 11, 12, 13])
    ctx, vals, fig = _dots(rng, n, far=rng.random() < 0.7)
    unit, intro = ctx[3], f"The dot plot shows {ctx[0].format(n=n)}."
    lo, q1, med, q3, hi = F.five_number(vals)
    iqr = q3 - q1
    if iqr == 0:
        raise Degenerate("no spread in the middle half")
    half = n // 2
    found = (f"Q1 is the median of the smallest {half} values, {n_(q1)}, and Q3 is the median of the largest {half}, {n_(q3)}, "
             f"so IQR = {n_(iqr)}.")
    if rng.random() < 0.6:
        fence = q3 + 1.5 * iqr
        wrong = [(q3 + iqr, "Multiply the interquartile range by 1.5 before adding it to Q3."),
                 (hi + 1.5 * iqr, "Measure from Q3, not from the largest value."),
                 (med + 1.5 * iqr, "Measure from Q3, not from the median."), (q3 + 1.5 * (hi - lo), "Use the interquartile range, not the range."),
                 (1.5 * iqr, "That is 1.5 × IQR. Add it to Q3."), (q3 + 3 * iqr, "The rule uses 1.5 × IQR, not 3 × IQR."),
                 (q1 + 1.5 * iqr, "Measure from Q3, not from Q1.")]
        return ask(rng, fig, intro + " By the 1.5 × IQR rule, a value in this data set is an outlier on the high side if it is greater "
                                     "than what number?", n_(fence), [(n_(v), note) for v, note in wrong], sub="variability",
                   tags=tags + ["outliers"], why=f"{found} The upper fence is Q3 + 1.5(IQR) = {n_(q3)} + 1.5({n_(iqr)}) = {n_(fence)}.")
    fence = q1 - 1.5 * iqr
    wrong = [(q1 - iqr, "Multiply the interquartile range by 1.5 before subtracting it from Q1."),
             (lo - 1.5 * iqr, "Measure from Q1, not from the smallest value."),
             (med - 1.5 * iqr, "Measure from Q1, not from the median."), (q1 + 1.5 * iqr, "The low fence is below Q1: subtract."),
             (1.5 * iqr, "That is 1.5 × IQR. Subtract it from Q1."), (q3 - 1.5 * iqr, "Measure from Q1, not from Q3."),
             (q1 - 3 * iqr, "The rule uses 1.5 × IQR, not 3 × IQR.")]
    return ask(rng, fig, intro + " By the 1.5 × IQR rule, a value in this data set is an outlier on the low side if it is less than "
                                 "what number?", n_(fence), [(n_(v), note) for v, note in wrong], sub="variability",
               tags=tags + ["outliers"], why=f"{found} The lower fence is Q1 − 1.5(IQR) = {n_(q1)} − 1.5({n_(iqr)}) = {n_(fence)}.")


# --------------------------------------------------------------------------- box plots

# (what is compared, caption, axis title, unit, the two groups, "delivery times", "delivery time", low, high, step)
_BOX = [
    ("the delivery times for orders from two pizza shops", "Delivery times", "Time (minutes)", "minutes", ("Shop A", "Shop B"),
     "delivery times", "delivery time", 10, 60, 5),
    ("the scores of two classes on the same test", "Test scores", "Score (points)", "points", ("Class 1", "Class 2"),
     "scores", "score", 40, 100, 5),
    ("the battery lives of two brands of flashlight", "Battery lives", "Battery life (hours)", "hours", ("Brand X", "Brand Y"),
     "battery lives", "battery life", 0, 40, 4),
    ("the weights of the apples picked in two orchards", "Weights of apples", "Weight (grams)", "grams", ("East orchard", "West orchard"),
     "weights", "weight", 100, 200, 10),
    ("the commute times of workers who drive and workers who take the train", "Commute times", "Time (minutes)", "minutes",
     ("Drivers", "Train riders"), "commute times", "commute time", 10, 70, 5),
    ("the heights of the seedlings grown under two kinds of lamp", "Heights of seedlings", "Height (cm)", "cm", ("Lamp P", "Lamp Q"),
     "heights", "height", 0, 30, 3),
]


def _five(rng, lo, hi, step):
    k = (hi - lo) // step
    for _ in range(200):
        c = sorted(rng.sample(range(k + 1), 5))
        if c[4] - c[0] >= 5 and c[3] - c[1] >= 2:
            return tuple(lo + step * v for v in c)
    raise Degenerate("box plot")


def _box_easy(rng, ctx, intro, s, fig):
    unit, values = ctx[3], ctx[5]
    lo, q1, med, q3, hi = s
    form = rng.choice(["median", "iqr", "range", "percent", "percent"])
    if form == "median":
        wrong = [(q1, "That is the first quartile, the left end of the box."), (q3, "That is the third quartile, the right end of the box."),
                 (Fraction(lo + hi, 2), "That is halfway between the ends of the whiskers. The median is the line inside the box."),
                 (Fraction(q1 + q3, 2), "That is the middle of the box. The median is the line drawn inside it.")]
        return ask(rng, fig, intro + f" What is the median of the {values}?", _u(med, unit), [(_u(v, unit), n) for v, n in wrong],
                   sub="center", tags=["box_plot", "median"], why=f"The line inside the box marks the median, {med} {unit}.")
    if form == "iqr":
        wrong = [(hi - lo, "That is the range, from whisker end to whisker end."), (q3, "That is Q3. Subtract Q1 from it."),
                 (med - q1, "That is the median minus Q1. Use the whole box: Q3 − Q1."), (q3 - med, "That is Q3 minus the median. Use the whole box: Q3 − Q1."),
                 (hi - q3, "That is the length of the right whisker."), (q1 - lo, "That is the length of the left whisker.")]
        return ask(rng, fig, intro + f" What is the interquartile range (IQR) of the {values}?", _u(q3 - q1, unit),
                   [(_u(v, unit), n) for v, n in wrong], sub="variability", tags=["box_plot", "iqr"],
                   why=f"The box runs from Q1 = {q1} to Q3 = {q3}, so IQR = {q3} − {q1} = {q3 - q1} {unit}.")
    if form == "range":
        wrong = [(q3 - q1, "That is the interquartile range, the length of the box."), (hi, "That is the maximum. Subtract the minimum."),
                 (hi - med, "That is the maximum minus the median."), (q3 - lo, "Measure to the end of the right whisker, not to the end of the box."),
                 (hi - q1, "Measure from the end of the left whisker, not from the box.")]
        return ask(rng, fig, intro + f" What is the range of the {values}?", _u(hi - lo, unit), [(_u(v, unit), n) for v, n in wrong],
                   sub="variability", tags=["box_plot", "range"],
                   why=f"The whiskers end at {lo} and {hi}, so the range is {hi} − {lo} = {hi - lo} {unit}.")
    a, b, pct, words = rng.choice([
        (q1, hi, 75, f"greater than {q1} {unit}"), (lo, q3, 75, f"less than {q3} {unit}"), (q1, q3, 50, f"between {q1} and {q3} {unit}"),
        (lo, med, 50, f"less than {med} {unit}"), (med, hi, 50, f"greater than {med} {unit}"), (q3, hi, 25, f"greater than {q3} {unit}"),
        (lo, q1, 25, f"less than {q1} {unit}"), (med, q3, 25, f"between {med} and {q3} {unit}"), (q1, med, 25, f"between {q1} and {med} {unit}")])
    by_length = round(100 * (b - a) / (hi - lo))
    wrong = [(p, "Each of the four parts of a box plot (two whiskers and two halves of the box) holds about a quarter of the values.")
             for p in (25, 50, 75) if p != pct]
    wrong.append((by_length, "That compares lengths along the axis. A longer part of a box plot is more spread out; it does not hold more values."))
    wrong.append((100 - by_length, "Each of the four parts of a box plot holds about 25% of the values, however long it is."))
    return _apart(ask(rng, fig, intro + f" About what percent of the {values} are {words}?", _pc(pct),
                      [(_pc(v), n) for v, n in wrong if 0 < v < 100], sub="variability", tags=["box_plot", "quartiles"],
                      why=f"The quartiles cut the data into four parts of about 25% each. The {values} {words} take up "
                          f"{pct // 25} of those parts: about {pct}%."), 8)


def _box_statements(ctx, pairs):
    """Statements comparing two box plots: (text, whether it must be true, why)."""
    values, value = ctx[5], ctx[6]
    out = []
    for (pn, p), (qn, q) in pairs:
        pr, qr, pi, qi = p[4] - p[0], q[4] - q[0], p[3] - p[1], q[3] - q[1]
        out += [
            ("quartile", f"At least 75% of the {values} for {pn} are greater than the median {value} for {qn}", p[1] > q[2],
             f"The first quartile for {pn} is {p[1]} and the median for {qn} is {q[2]}. At least 75% of the {values} for {pn} are "
             f"at least {p[1]}" + (f", which is above {q[2]}." if p[1] > q[2] else f", but that is not above {q[2]}.")),
            ("quartile", f"At least half of the {values} for {pn} are greater than the third quartile for {qn}", p[2] > q[3],
             f"The median for {pn} is {p[2]} and the third quartile for {qn} is {q[3]}. At least half of the {values} for {pn} "
             f"are at least {p[2]}" + (f", which is above {q[3]}." if p[2] > q[3] else f", but that is not above {q[3]}.")),
            ("quartile", f"Every {value} for {pn} is greater than the median {value} for {qn}", p[0] > q[2],
             f"The smallest {value} for {pn} is {p[0]} and the median for {qn} is {q[2]}."),
            ("spread", f"The range of the {values} is greater for {pn} than for {qn}", pr > qr,
             f"The ranges are {p[4]} − {p[0]} = {pr} for {pn} and {q[4]} − {q[0]} = {qr} for {qn}."),
            ("spread", f"The interquartile range of the {values} is greater for {pn} than for {qn}", pi > qi,
             f"The interquartile ranges are {p[3]} − {p[1]} = {pi} for {pn} and {q[3]} − {q[1]} = {qi} for {qn}."),
            ("quartile", f"At least 25% of the {values} for {pn} are less than the smallest {value} for {qn}", p[1] < q[0],
             f"The first quartile for {pn} is {p[1]} and the smallest {value} for {qn} is {q[0]}. At least 25% of the {values} "
             f"for {pn} are at most {p[1]}" + (f", which is below {q[0]}." if p[1] < q[0] else f", but that is not below {q[0]}.")),
        ]
    return out


@family
def sf_boxplot(rng, d):
    """Box plots: read one; compare the medians or spreads of two; say which comparison must be true."""
    ctx = rng.choice(_BOX)
    unit, (na, nb), values, lo, hi, step = ctx[3], ctx[4], ctx[5], ctx[7], ctx[8], ctx[9]
    if d == "easy":
        s = _five(rng, lo, hi, step)
        who = rng.choice([na, nb])
        fig = F.boxplot(f"{ctx[1]}: {who}", ctx[2], [("", s)], (lo, hi, step))
        return _box_easy(rng, ctx, f"The box plot summarizes the {values} for {who}.", s, fig)
    a, b = _five(rng, lo, hi, step), _five(rng, lo, hi, step)
    fig = F.boxplot(ctx[1], ctx[2], [(na, a), (nb, b)], (lo, hi, step))
    intro = f"The box plots summarize {ctx[0]}."
    if d == "medium":
        if rng.random() < 0.5:
            if a[2] == b[2]:
                raise Degenerate("equal medians")
            (pn, p), (qn, q) = ((na, a), (nb, b)) if a[2] > b[2] else ((nb, b), (na, a))
            right = p[2] - q[2]
            wrong = [(abs(p[3] - q[3]), "That compares the third quartiles. The median is the line inside each box."),
                     (abs(p[4] - q[4]), "That compares the maximums. The median is the line inside each box."),
                     (abs(p[1] - q[1]), "That compares the first quartiles. The median is the line inside each box."),
                     (p[2], f"That is the median for {pn}. Subtract the median for {qn}."),
                     (abs((p[3] - p[1]) - (q[3] - q[1])), "That compares the interquartile ranges, not the medians."),
                     (abs(p[0] - q[0]), "That compares the minimums. The median is the line inside each box.")]
            return ask(rng, fig, intro + f" How much greater is the median for {pn} than the median for {qn}?", _u(right, unit),
                       [(_u(v, unit), n) for v, n in wrong if v > 0], sub="center", tags=["box_plot", "median", "comparing"],
                       why=f"The medians are {p[2]} for {pn} and {q[2]} for {qn}: {p[2]} − {q[2]} = {right} {unit}.")
        ia, ib = a[3] - a[1], b[3] - b[1]
        if ia == ib:
            raise Degenerate("equal interquartile ranges")
        (pn, p, pi), (qn, q, qi) = ((na, a, ia), (nb, b, ib)) if ia > ib else ((nb, b, ib), (na, a, ia))
        wrong = [(abs((p[4] - p[0]) - (q[4] - q[0])), "That compares the ranges. The interquartile range is the length of the box."),
                 (abs(p[2] - q[2]), "That compares the medians, not the spreads."), (pi, f"That is the interquartile range for {pn}. Subtract the one for {qn}."),
                 (abs(p[3] - q[3]), "That compares the third quartiles. Find Q3 − Q1 for each group first."),
                 (qi, f"That is the interquartile range for {qn}."), (pi + qi, "Subtract the interquartile ranges; do not add them.")]
        return ask(rng, fig, intro + f" How much greater is the interquartile range for {pn} than for {qn}?", _u(pi - qi, unit),
                   [(_u(v, unit), n) for v, n in wrong if v > 0], sub="variability", tags=["box_plot", "iqr", "comparing"],
                   why=f"IQR for {pn} = {p[3]} − {p[1]} = {pi}; IQR for {qn} = {q[3]} − {q[1]} = {qi}. The difference is "
                       f"{pi - qi} {unit}.")
    stmts = _box_statements(ctx, [((na, a), (nb, b)), ((nb, b), (na, a))])
    true = [s for s in stmts if s[2]]
    false = [s for s in stmts if not s[2]]
    strong = [s for s in true if s[0] == "quartile"]
    if not true or len(false) < 3:
        raise Degenerate("no statement to choose")
    kind, text_, _, why = rng.choice(strong if strong and rng.random() < 0.75 else true)
    return ask(rng, fig, intro + " Which statement must be true?", text_, [(s[1], s[3]) for s in false],
               sub="variability", tags=["box_plot", "comparing"], est=110, why=why)


# --------------------------------------------------------------------------- normal curves

# (subject, caption, axis title, unit, "weights", "weight", the things, [(mean, SD)])
_NORMAL = [
    ("The weights of the bags of flour that a machine fills", "Weights of bags of flour", "Weight (grams)", "grams", "weights",
     "weight", "bags", [(500, 5), (1000, 10), (750, 20)]),
    ("The heights of the adult women in a town", "Heights of adult women", "Height (cm)", "cm", "heights", "height", "women",
     [(162, 6), (165, 5), (160, 7)]),
    ("The lifetimes of a brand of light bulb", "Lifetimes of light bulbs", "Lifetime (hours)", "hours", "lifetimes", "lifetime",
     "bulbs", [(1200, 100), (1500, 50), (900, 60)]),
    ("The scores of the students who took a placement test", "Scores on a placement test", "Score (points)", "points", "scores",
     "score", "students", [(500, 100), (70, 8), (150, 20)]),
    ("The commute times of the workers at a factory", "Commute times of workers", "Time (minutes)", "minutes", "commute times",
     "commute time", "workers", [(30, 4), (40, 5), (24, 3)]),
    ("The volumes of juice in the bottles that a machine fills", "Volumes of juice in bottles", "Volume (mL)", "mL", "volumes",
     "volume", "bottles", [(355, 3), (500, 4), (250, 2)]),
]
_BELOW = {None: 0, -2: 2.5, -1: 16, 0: 50, 1: 84, 2: 97.5}           # percent below the mean plus z standard deviations
_PLAIN = [(-1, 1), (-2, 2), (None, 0), (0, None), (0, 1), (-1, 0), (1, None), (None, -1)]
_MIXED = [(-2, 1), (-1, 2), (None, 1), (-1, None), (None, 2), (-2, None), (0, 2), (-2, 0), (1, 2), (-2, -1), (2, None), (None, -2)]
_RULE_PCTS = [0.15, 2.5, 5, 13.5, 16, 32, 34, 47.5, 50, 68, 81.5, 84, 95, 97.5, 99.7]
# the part of the curve that holds each of these percents, for the note on a wrong answer
_RULE_PART = {0.15: "beyond 3 standard deviations on one side of the mean", 2.5: "beyond 2 standard deviations on one side of the mean",
              5: "beyond 2 standard deviations, on both sides of the mean together", 13.5: "between 1 and 2 standard deviations on one side of the mean",
              16: "beyond 1 standard deviation on one side of the mean", 32: "beyond 1 standard deviation, on both sides of the mean together",
              34: "between the mean and 1 standard deviation on one side", 47.5: "between the mean and 2 standard deviations on one side",
              50: "on one side of the mean", 68: "within 1 standard deviation of the mean, on both sides",
              81.5: "from 1 standard deviation on one side of the mean to 2 on the other",
              84: "that is left when one tail beyond 1 standard deviation is taken away", 95: "within 2 standard deviations of the mean, on both sides",
              97.5: "that is left when one tail beyond 2 standard deviations is taken away", 99.7: "within 3 standard deviations of the mean, on both sides"}


def _area(a, b):
    return (100 if b is None else _BELOW[b]) - _BELOW[a]


def _normal(rng, shade=None):
    ctx = rng.choice(_NORMAL)
    mu, sd = rng.choice(ctx[7])
    lo, hi = mu - 3.5 * sd, mu + 3.5 * sd
    ticks = [mu + k * sd for k in range(-3, 4)]
    said = f"Bell-shaped curve with its peak above {mu}; tick marks at {', '.join(str(t) for t in ticks)} on the horizontal axis, {ctx[2]}."
    regions = []
    if shade:
        a, b = shade
        x0, x1 = (lo if a is None else mu + a * sd), (hi if b is None else mu + b * sd)
        regions = [F.under("curve", x0, x1)]
        said += (f" The area under the curve is shaded " + (f"to the left of {n_(x1)}." if a is None else f"to the right of {n_(x0)}."
                                                             if b is None else f"from {n_(x0)} to {n_(x1)}."))
    fig = F.graph(ctx[1], ctx[2], "", F.axis(lo, hi, ticks=ticks), F.axis(0, 1.12, ticks=[0]),
                  lines=[F.fn("curve", lambda x: math.exp(-((x - mu) / sd) ** 2 / 2), lo, hi, n=40, label_at="none")],
                  regions=regions, grid=False, alt=said)
    return ctx, mu, sd, fig


def _region_words(a, b, mu, sd, unit):
    if a is None:
        return f"less than {n_(mu + b * sd)} {unit}"
    if b is None:
        return f"greater than {n_(mu + a * sd)} {unit}"
    return f"between {n_(mu + a * sd)} and {n_(mu + b * sd)} {unit}"


def _rule_wrong(pct):
    """Other percents the 68–95–99.7 rule can give, the likeliest slips first."""
    first = [100 - pct, pct * 2, pct / 2, 100 - pct * 2, (100 - pct) / 2]
    rest = sorted((p for p in _RULE_PCTS), key=lambda p: abs(p - pct))
    out = []
    for p in first + rest:
        if p in _RULE_PCTS and p != pct and p not in out:
            out.append(p)
    return out


def _rule_why(a, b, mu, sd, unit):
    def z(k):
        return "the mean" if k == 0 else f"{abs(k)} standard deviation{'s' if abs(k) > 1 else ''} {'above' if k > 0 else 'below'} the mean"
    if a is None or b is None:
        k = b if a is None else a
        side = "below" if a is None else "above"
        return (f"{n_(mu + k * sd)} {unit} is {z(k)}. " +
                ("Half of a normal distribution lies on each side of the mean." if k == 0 else
                 f"By the rule, {_pc(68 if abs(k) == 1 else 95)} of the values are within {abs(k)} standard deviation{'s' if abs(k) > 1 else ''} "
                 f"of the mean, which leaves {_pc((100 - (68 if abs(k) == 1 else 95)) / 2)} in each tail; the part {side} "
                 f"{n_(mu + k * sd)} is {_pc(_area(a, b))}."))
    return (f"{n_(mu + a * sd)} {unit} is {z(a)} and {n_(mu + b * sd)} {unit} is {z(b)}. About 34% of the values lie between the mean "
            f"and one standard deviation on either side, and about 13.5% between one and two, so the part between them is {_pc(_area(a, b))}.")


@family
def sf_normal(rng, d):
    """A normal curve and the 68–95–99.7 rule: a shaded percent; a count; reading the mean and SD off the axis."""
    tags = ["normal", "empirical_rule"]
    if d == "hard" and rng.random() < 0.4:
        ctx, mu, sd, fig = _normal(rng)
        unit = ctx[3]
        z = rng.choice([-2, -1, 1, 2])
        pct = _BELOW[z]
        place = {-3: "0.15th", -2: "2.5th", -1: "16th", 0: "50th", 1: "84th", 2: "97.5th", 3: "99.85th"}
        wrong = [(mu + k * sd, "That is the mean, the 50th percentile." if k == 0 else
                  f"That is {abs(k)} standard deviation{'s' if abs(k) > 1 else ''} {'above' if k > 0 else 'below'} the mean, about the "
                  f"{place[k]} percentile.") for k in range(-3, 4) if k != z]
        return ask(rng, fig, f"{ctx[0]} are approximately normally distributed, as the graph shows. The tick marks on the horizontal "
                             f"axis are one standard deviation apart, with the mean at the center. About what {ctx[5]} is at the "
                             f"{_ordinal(int(pct)) if pct == int(pct) else str(pct) + 'th'} percentile?", _u(mu + z * sd, unit),
                   [(_u(v, unit), n) for v, n in wrong], sub="normal_inverse", tags=tags + ["percentile"],
                   why=f"The mean is {mu} {unit} and the tick marks are {sd} {unit} apart. About {_pc(pct)} of a normal distribution "
                       f"lies below the value {abs(z)} standard deviation{'s' if abs(z) > 1 else ''} {'above' if z > 0 else 'below'} "
                       f"the mean, which is {n_(mu + z * sd)} {unit}.")
    a, b = rng.choice(_PLAIN * 2 + _MIXED if d == "easy" else _PLAIN + _MIXED * 2 if d == "hard" else _PLAIN + _MIXED)
    ctx, mu, sd, fig = _normal(rng, shade=None if d == "hard" else (a, b))
    unit, pct = ctx[3], _area(a, b)
    words = _region_words(a, b, mu, sd, unit)
    why = _rule_why(a, b, mu, sd, unit)
    part = lambda p: f"That is the part {_RULE_PART[p]}."
    if d == "easy":
        return _apart(ask(rng, fig, f"{ctx[0]} are approximately normally distributed with mean {n_(mu)} {unit} and standard deviation "
                             f"{sd} {unit}. Using the empirical rule (68–95–99.7), about what percent of the {ctx[4]} are {words}, "
                             f"the shaded part of the graph?", _pc(pct),
                   [(_pc(p), "That is the part that is not shaded." if p == 100 - pct else part(p)) for p in _rule_wrong(pct)],
                   sub="empirical_rule", tags=tags, why=why), 1.5)
    if d == "medium":
        total = rng.choice([200, 400, 800, 1000, 2000])
        k = pct * total / 100
        wrong = [(p * total / 100, "That is the number in the part that is not shaded." if p == 100 - pct else
                  f"That is {_pc(p)} of {n_(total)}, the part {_RULE_PART[p]}.")
                 for p in _rule_wrong(pct)]
        wrong.insert(2, (pct, f"That is the percent. Take that percent of the {n_(total)} {ctx[6]}."))
        return _apart(ask(rng, fig, f"{ctx[0]} are approximately normally distributed with mean {n_(mu)} {unit} and standard deviation "
                             f"{sd} {unit}. Using the empirical rule (68–95–99.7), about how many of {n_(total)} randomly chosen "
                             f"{ctx[6]} would be expected to have a {ctx[5]} {words}, the shaded part of the graph?", n_(k),
                   [(n_(v), n) for v, n in wrong if _tidy(v, 0) and 0 < v < total], sub="normal_probability", tags=tags + ["count"],
                   why=f"{why} {_pc(pct)} of {n_(total)} is {n_(k)}."), 0.015 * total)
    return _apart(ask(rng, fig, f"{ctx[0]} are approximately normally distributed, as the graph shows. The tick marks on the horizontal axis "
                         f"are one standard deviation apart, with the mean at the center. Using the empirical rule (68–95–99.7), "
                         f"about what percent of the {ctx[4]} are {words}?", _pc(pct),
               [(_pc(p), part(p)) for p in _rule_wrong(pct)], sub="normal_probability", tags=tags + ["reading"],
               why=f"The mean is {n_(mu)} {unit} and the tick marks are {sd} {unit} apart. {why}"), 1.5)


# --------------------------------------------------------------------------- a discrete probability distribution

# (what X counts, caption, axis title, smallest value)
_RV = [
    ("the number of defective bulbs in a randomly chosen pack of four", "Defective bulbs in a pack", "Number of defective bulbs", 0),
    ("the number of cars a dealer sells on a randomly chosen day", "Cars sold in a day", "Number of cars sold", 0),
    ("the number of goals a team scores in a randomly chosen match", "Goals scored in a match", "Number of goals", 0),
    ("the number of people in a randomly chosen car entering a parking garage", "People in a car", "Number of people", 1),
    ("the number of pets in a randomly chosen household in a town", "Pets in a household", "Number of pets", 0),
    ("the number of items a randomly chosen customer buys at a kiosk", "Items bought by a customer", "Number of items", 1),
    ("the number of calls a help desk receives in a randomly chosen minute", "Calls received in a minute", "Number of calls", 0),
]


def _rv(rng):
    ctx = rng.choice(_RV)
    for _ in range(400):
        cuts = sorted(rng.sample(range(1, 20), 4))
        parts = [b - a for a, b in zip([0] + cuts, cuts + [20])]
        if max(parts) <= 9 and len(set(parts)) >= 3:
            break
    else:
        raise Degenerate("distribution")
    xs = [ctx[3] + i for i in range(5)]
    return ctx, xs, [Fraction(p, 20) for p in parts]


def _rv_fig(ctx, xs, ps, hide=None):
    shown = [0 if i == hide else round(float(p), 2) for i, p in enumerate(ps)]
    top = max(0.3, math.ceil(max(shown) * 10 - 1e-9) / 10)
    said = "; ".join(f"{x}: {'not shown' if i == hide else f'{float(p):.2f}'}" for i, (x, p) in enumerate(zip(xs, ps)))
    alt = (f"{said}. These are the heights of the bars of a probability distribution. Vertical axis: Probability, 0 to {n_(top)}. "
           f"Horizontal axis: {ctx[2]}.")
    # ticks every 0.1: labels of two decimals crowd the axis title, and a bar at 0.35 reads clearly halfway between two lines
    return F.bar_chart(ctx[1], ctx[2], "Probability", xs, shown, y=(0, top, 0.1), alt=alt)


def _p2(v) -> str:
    return f"{float(v):.2f}"


@family
def sf_probdist(rng, d):
    """The graph of a probability distribution: a probability; the expected value; the expected value with one bar missing."""
    tags = ["random_variable", "probability_distribution"]
    ctx, xs, ps = _rv(rng)
    intro = f"Let X be {ctx[0]}. The graph shows the probability distribution of X."
    mean = sum(x * p for x, p in zip(xs, ps))
    if d == "easy":
        i = rng.randrange(1, 4)
        k = xs[i]
        form = rng.choice(["at least", "at most", "more than", "fewer than"])
        take = {"at least": lambda x: x >= k, "at most": lambda x: x <= k, "more than": lambda x: x > k, "fewer than": lambda x: x < k}
        right = sum(p for x, p in zip(xs, ps) if take[form](x))
        twin = {"at least": "more than", "more than": "at least", "at most": "fewer than", "fewer than": "at most"}[form]
        near = sum(p for x, p in zip(xs, ps) if take[twin](x))
        symbol = {"at least": "≥", "at most": "≤", "more than": ">", "fewer than": "<"}[form]
        wrong = [(1 - right, f"That is the probability of the opposite event, that X is not {form} {k}."),
                 (near, f"“{form.capitalize()} {k}” {'includes' if form in ('at least', 'at most') else 'does not include'} X = {k} itself."),
                 (ps[i], f"That is P(X = {k}) alone. Add the bars for every value that is {form} {k}."),
                 (1 - near, f"That is the probability that X is not {twin} {k}.")]
        used = [x for x in xs if take[form](x)]
        return _capped(ask(rng, _rv_fig(ctx, xs, ps), f"{intro} What is the probability that X is {form} {k}?", _p2(right),
                           [(_p2(v), n) for v, n in wrong if 0 < v < 1], sub="expected_value", tags=tags + ["probability"],
                           why=f"P(X {symbol} {k}) = " + " + ".join(_p2(p) for x, p in zip(xs, ps) if take[form](x)) +
                               f" = {_p2(right)}, the sum of the bars for X = {', '.join(map(str, used))}."), 1)
    if d == "medium":
        mode = xs[max(range(5), key=lambda i: ps[i])]
        wrong = [(mode, "That is the most likely value. The expected value weights every value by its probability."),
                 (Fraction(sum(xs), 5), "That is the plain average of the possible values. Weight each one by its probability."),
                 (mean + 1, "Multiply each value of X, not its place in the list, by its probability."),
                 (mean - 1, "Multiply each value of X, not its place in the list, by its probability."),
                 (mean / 5, "Do not divide by the number of values: the probabilities already do the averaging."),
                 (max(ps), "That is the largest probability, not a value of X.")]
        return _capped(ask(rng, _rv_fig(ctx, xs, ps), f"{intro} What is the expected value (mean) of X?", _p2(mean),
                           [(_p2(v), n) for v, n in wrong if 0 < v <= xs[-1]], sub="expected_value", tags=tags + ["expected_value"],
                           why="E(X) = " + " + ".join(f"{x}({_p2(p)})" for x, p in zip(xs, ps)) + f" = {_p2(mean)}."), xs[-1])
    hide = rng.choice([i for i in range(5) if xs[i] >= 1])
    k, pk = xs[hide], ps[hide]
    shown_sum = sum(x * p for i, (x, p) in enumerate(zip(xs, ps)) if i != hide)
    wrong = [(shown_sum, f"That leaves out X = {k}. Its probability is what remains when the other bars are subtracted from 1."),
             (pk, f"That is P(X = {k}). Use it to finish the expected value."),
             (shown_sum / (1 - pk), "The missing bar has its own probability; do not rescale the bars that are shown."),
             (shown_sum + k, f"Multiply {k} by its probability, {_p2(pk)}, before adding it."),
             (mean + 1, "Multiply each value of X, not its place in the list, by its probability."),
             (mean / 2, "Add value times probability over all five values.")]
    return _capped(ask(rng, _rv_fig(ctx, xs, ps, hide), f"{intro} The bar for X = {k} has been left off the graph. What is the expected value "
                                                         f"(mean) of X?", _p2(mean), [(_p2(v), n) for v, n in wrong if 0 < v <= xs[-1] and _tidy(v, 2)],
               sub="expected_value", tags=tags + ["expected_value", "missing"], est=110,
               why=f"The probabilities add to 1, so P(X = {k}) = 1 − " +
                   " − ".join(_p2(p) for i, p in enumerate(ps) if i != hide) + f" = {_p2(pk)}. Then E(X) = " +
                   " + ".join(f"{x}({_p2(p)})" for x, p in zip(xs, ps)) + f" = {_p2(mean)}."), xs[-1])


# --------------------------------------------------------------------------- simulated results

# (the claim, what was observed, what the simulation repeats, n, p, which tail, axis title, caption, what is counted)
_SIM = [
    ("A student suspects that a coin lands heads more than half the time.", "In {n} tosses it lands heads {x} times.",
     "{n} tosses of a fair coin", 20, Fraction(1, 2), "high", "Number of heads in 20 tosses", "Heads in simulated sets of 20 tosses", "heads"),
    ("A basketball player has made 60% of her free throws. She changes her technique and wants to know whether she has improved.",
     "She then makes {x} of {n} free throws.", "{n} free throws by a player who makes 60% of them", 20, Fraction(3, 5), "high",
     "Number of shots made out of 20", "Shots made in simulated sets of 20", "shots made"),
    ("A company says that 30% of its scratch-off cards win a prize. A customer suspects that the true figure is lower.",
     "Of {n} cards the customer buys, {x} win.", "{n} cards when 30% of all cards win", 20, Fraction(3, 10), "low",
     "Number of winning cards out of 20", "Winning cards in simulated sets of 20", "winning cards"),
    ("A player suspects that a die shows a six more often than one roll in six.", "In {n} rolls it shows a six {x} times.",
     "{n} rolls of a fair die", 30, Fraction(1, 6), "high", "Number of sixes in 30 rolls", "Sixes in simulated sets of 30 rolls", "sixes"),
    ("A delivery service says that 80% of its orders arrive on time. A shop owner suspects that the true figure is lower.",
     "Of {n} randomly chosen orders, {x} arrive on time.", "{n} orders when 80% of all orders arrive on time", 25, Fraction(4, 5), "low",
     "Number of on-time orders out of 25", "On-time orders in simulated samples of 25", "on-time orders"),
    ("A seed company says that 40% of a wildflower's seeds sprout. A gardener suspects that the true figure is higher.",
     "Of {n} seeds the gardener plants, {x} sprout.", "{n} seeds when 40% of all seeds sprout", 20, Fraction(2, 5), "high",
     "Number of seeds that sprout out of 20", "Sprouting seeds in simulated sets of 20", "sprouting seeds"),
]


def _sim(rng):
    ctx = rng.choice(_SIM)
    n, p, runs = ctx[3], ctx[4], rng.choice([40, 50])
    sims = sorted(sum(rng.random() < p for _ in range(n)) for _ in range(runs))
    if max(sims.count(v) for v in sims) > 12 or len(set(sims)) < 6:
        raise Degenerate("a tall or narrow dot plot")
    return ctx, n, int(n * p), runs, sims


def _sim_fig(ctx, sims, x=None):
    lo = min(sims + ([x] if x is not None else [])) - 1
    hi = max(sims + ([x] if x is not None else [])) + 1
    return F.dot_plot(ctx[7], ctx[6], sims, (max(lo, 0), hi, 1))


@family
def sf_simulation(rng, d):
    """A dot plot of simulated results: count a tail; estimate a probability; find the cutoff or a two-sided probability."""
    tags = ["simulation"]
    ctx, n, mean, runs, sims = _sim(rng)
    high, what = ctx[5] == "high", ctx[8]
    tail = (lambda c: sum(v >= c for v in sims)) if high else (lambda c: sum(v <= c for v in sims))
    edge = "or more" if high else "or fewer"
    setup = (f"To see what chance alone would do, the result of {ctx[2].format(n=n)} is simulated {runs} times. The dot plot shows "
             f"the number of {what} in each of the {runs} simulated sets.")
    if d == "hard" and rng.random() < 0.5:
        limit = runs // 20                                  # 5% of the simulated sets
        cut = (min(c for c in range(mean, n + 2) if tail(c) <= limit) if high else
               max(c for c in range(-1, mean + 1) if tail(c) <= limit))
        if not 0 < cut < n:
            raise Degenerate("no clear cutoff")
        step = 1 if high else -1
        wrong = [(cut - step, f"{tail(cut - step)} of the {runs} simulated sets had {cut - step} {edge}, which is more than 5% of them."),
                 (cut + step, f"{cut + step} would be convincing, but {cut} already is: {f'only {tail(cut)}' if tail(cut) else 'none'} of the {runs} sets had {cut} {edge}."),
                 (cut - 2 * step, f"{tail(cut - 2 * step)} of the {runs} simulated sets had {cut - 2 * step} {edge}, which is more than 5% of them."),
                 (cut + 2 * step, f"{cut + 2 * step} would be convincing, but it is not the {'smallest' if high else 'largest'} such number."),
                 (sims[-1] if high else sims[0], f"That is the most extreme simulated result. Count how many sets had each number {edge}."),
                 (mean, f"That is the number expected by chance alone, the center of the dot plot.")]
        return _capped(ask(rng, _sim_fig(ctx, sims), f"{ctx[0]} {setup} Suppose a result counts as convincing evidence when the "
                                                      f"simulation gives an estimated probability of 0.05 or less of a result at least "
                                                      f"that {'large' if high else 'small'}. What is the {'smallest' if high else 'largest'} "
                                                      f"number of {what} that would be convincing?",
                           n_(cut), [(n_(v), note) for v, note in wrong if 0 <= v <= n], sub="sampling_distributions",
                           tags=tags + ["cutoff"], est=120,
                   why=f"5% of {runs} simulated sets is {n_(runs / 20)}. {tail(cut)} of the sets had {cut} {edge} "
                       f"({n_(Fraction(tail(cut), runs))}), but {tail(cut - step)} had {cut - step} {edge} "
                       f"({n_(Fraction(tail(cut - step), runs))}), so {cut} is the {'smallest' if high else 'largest'} convincing number."), n)
    most = 12 if d == "easy" else 8                    # the easy tier counts a fuller tail
    pool = [c for c in (range(mean + 1, n + 1) if high else range(0, mean)) if (3 if d == "easy" else 1) <= tail(c) <= most]
    if not pool:
        raise Degenerate("no observed value in the tail")
    x = rng.choice(pool)
    k, exact = tail(x), sims.count(x)
    fig = _sim_fig(ctx, sims, x)
    story = f"{ctx[0]} {ctx[1].format(n=n, x=x)} {setup}"
    if d == "easy":
        wrong = [(exact, f"That is the number of sets with exactly {x}. Count the sets with {x} {edge}."),
                 (k - exact, f"Include the sets with exactly {x}."), (runs - k, f"That counts the sets on the other side of {x}."),
                 (tail(x - 1 if high else x + 1), f"Start counting at {x}, not at {x - 1 if high else x + 1}."),
                 (x, f"That is the observed number of {what}, not a count of simulated sets."),
                 (tail(x + 2 if high else x - 2), f"Start counting at {x}, not at {x + 2 if high else x - 2}."),
                 (k - 1, "Count the dots again: one has been missed."), (k + 1, "Count the dots again: one has been counted twice."),
                 (runs - k + exact, f"That counts the sets on the other side of {x}, and {x} itself.")]
        return ask(rng, fig, f"{story} In how many of the {runs} simulated sets was the number of {what} {x} {edge}?", n_(k),
                   [(n_(v), note) for v, note in wrong if v > 0], sub="sampling_distributions", tags=tags + ["counting"],
                   why=f"Count the dots at {x} and {'to its right' if high else 'to its left'}: there are {k}.")
    share = Fraction(k, runs)
    if d == "medium":
        wrong = [(Fraction(exact, runs), f"That uses only the sets with exactly {x}. Count the sets with {x} {edge}."),
                 (Fraction(k - exact, runs), f"Include the sets with exactly {x}."),
                 (Fraction(x, n), f"That is the observed proportion, {x} out of {n}. The question asks how often chance alone gives a result that extreme."),
                 (1 - share, f"That is the share of simulated sets on the other side of {x}."),
                 (Fraction(k, n), f"Divide the {k} sets by the number of simulated sets, {runs}, not by {n}."),
                 (Fraction(k, 100), f"That writes {k} as hundredths. There are {runs} sets, not 100."),
                 (Fraction(tail(x + 2 if high else x - 2), runs), f"Start counting at {x}, not at {x + 2 if high else x - 2}."),
                 (Fraction(tail(x - 1 if high else x + 1), runs), f"Start counting at {x}, not at {x - 1 if high else x + 1}.")]
        return _capped(ask(rng, fig, f"{story} Based on the simulation, what is the estimated probability of getting {x} {edge} {what} "
                                     f"by chance alone?", n_(share), [(n_(v), note) for v, note in wrong if 0 < v < 1],
                           sub="sampling_distributions", tags=tags + ["estimated_probability"],
                           why=f"{k} of the {runs} simulated sets had {x} {edge} {what}, and {k}/{runs} = {n_(share)}."), 1)
    gap = abs(x - mean)
    both = sum(abs(v - mean) >= gap for v in sims)
    if both == k:
        raise Degenerate("nothing in the other tail")
    wrong = [(share, f"That counts only the sets with {x} {edge}. Results at least {gap} {'below' if high else 'above'} {mean} are as far from it."),
             (Fraction(exact, runs), f"That uses only the sets with exactly {x}."), (1 - Fraction(both, runs), "That is the share of sets closer to the expected number."),
             (Fraction(both - k, runs), f"That counts only the tail on the other side of {mean}."),
             (Fraction(2 * k, runs), "Count the other tail from the dot plot; it need not match the first."),
             (Fraction(both, n), f"Divide by the number of simulated sets, {runs}, not by {n}.")]
    return _capped(ask(rng, fig, f"{story} Chance alone would give {mean} {what} on average. Based on the simulation, what is the estimated "
                         f"probability of a result at least as far from {mean}, in either direction, as the observed {x}?",
               n_(Fraction(both, runs)), [(n_(v), note) for v, note in wrong if 0 < v < 1 and v != Fraction(both, runs)],
               sub="sampling_distributions", tags=tags + ["two_sided"], est=120,
               why=f"{x} is {gap} from {mean}. The simulated sets with {mean + gap} or more number "
                   f"{sum(v >= mean + gap for v in sims)} and those with {mean - gap} or fewer number "
                   f"{sum(v <= mean - gap for v in sims)}: {both} of {runs}, or {n_(Fraction(both, runs))}."), 1)


# --------------------------------------------------------------------------- scatterplots

def _r(pts):
    n = len(pts)
    mx, my = sum(x for x, _ in pts) / n, sum(y for _, y in pts) / n
    sxx = sum((x - mx) ** 2 for x, _ in pts)
    syy = sum((y - my) ** 2 for _, y in pts)
    if sxx == 0 or syy == 0:
        return 0.0
    return sum((x - mx) * (y - my) for x, y in pts) / math.sqrt(sxx * syy)


def _lsq(pts):
    """(intercept, slope) of the least-squares line of the points."""
    n = len(pts)
    mx, my = sum(x for x, _ in pts) / n, sum(y for _, y in pts) / n
    b = sum((x - mx) * (y - my) for x, y in pts) / sum((x - mx) ** 2 for x, _ in pts)
    return my - b * mx, b


def _off(line, p):
    return abs(p[1] - line[0] - line[1] * p[0])


def _cloud(rng, target, n=10, tol=0.03):
    """``n`` whole-number points on a 1-to-12 grid whose correlation is within ``tol`` of ``target``."""
    for _ in range(3000):
        xs = sorted(rng.sample(range(1, 13), n))
        spread = rng.choice([0.5, 1, 1.5, 2, 3, 4, 5] if target else [3, 4, 5])
        slope = rng.choice([0.5, 0.7, 0.9]) * (1 if target >= 0 else -1) if target else 0
        pts = [(x, round(6.5 + slope * (x - 6.5) + rng.uniform(-spread, spread))) for x in xs]
        if all(1 <= y <= 12 for _, y in pts) and abs(_r(pts) - target) <= tol:
            return pts
    raise Degenerate("no cloud with that correlation")


def _bend(rng, rising):
    """Ten points that follow a clear curve."""
    power = rng.choice([3, 3.5, 4])
    early = rng.random() < 0.5                              # most of the change comes early, or late
    xs = sorted(rng.sample(range(1, 13), 10))
    pts = []
    for x in xs:
        t = (x - 1) / 11
        f = 1 - (1 - t) ** power if early else t ** power
        y = 1 + 11 * (f if rising else 1 - f)
        pts.append((x, max(1, min(12, round(y + rng.choice([-0.4, 0, 0, 0.4]))))))
    if _gain(pts) < 0.14:
        raise Degenerate("the bend is too slight to see")
    return pts


def _scatter_fig(pts, labeled=()):
    names = dict(labeled)
    alt = (f"Scatterplot of {len(pts)} points: " + ", ".join(f"({x}, {y})" + (f" labeled {names[(x, y)]}" if (x, y) in names else "")
                                                             for x, y in pts) + ". Horizontal axis: x, 0 to 13. Vertical axis: y, 0 to 13.")
    points = [F.point(x, y, names.get((x, y), ""), color="accent") for x, y in pts]
    return F.graph("Scatterplot of y against x", "x", "y", (0, 13, 1), (0, 13, 1), points=points, alt=alt)


_FORMS = {"pos": "Positive and linear", "neg": "Negative and linear", "pos_curve": "Positive and curved (nonlinear)",
          "neg_curve": "Negative and curved (nonlinear)", "none": "No clear association"}
_FORM_NOTE = {"pos": "A positive linear association has points rising along a straight line.",
              "neg": "A negative linear association has points falling along a straight line.",
              "pos_curve": "A positive curved association rises, but along a bend, not a straight line.",
              "neg_curve": "A negative curved association falls, but along a bend, not a straight line.",
              "none": "With no association the points show no upward or downward drift at all."}


@family
def sf_scatter(rng, d):
    """A scatterplot: its direction and form; the nearest correlation; the point that departs from the pattern."""
    tags = ["scatterplot"]
    intro = "The scatterplot shows the values of two quantitative variables, x and y, for a sample."
    if d == "easy":
        form = rng.choice(list(_FORMS))
        pts = (_cloud(rng, 0.96, tol=0.035) if form == "pos" else _cloud(rng, -0.96, tol=0.035) if form == "neg" else
               _cloud(rng, 0, tol=0.06) if form == "none" else _bend(rng, form == "pos_curve"))
        if (form in ("pos", "neg") and _gain(pts) > 0.015) or (form == "none" and _gain(pts) > 0.1):
            raise Degenerate("a pattern with a bend in it")
        why = {"pos": "The points rise from left to right and stay close to a straight line.",
               "neg": "The points fall from left to right and stay close to a straight line.",
               "pos_curve": "The points rise from left to right, but along a clear bend and not a straight line.",
               "neg_curve": "The points fall from left to right, but along a clear bend and not a straight line.",
               "none": "The points show no upward or downward drift: knowing x says almost nothing about y."}[form]
        return ask(rng, _scatter_fig(pts), intro + " Which best describes the association between x and y?", _FORMS[form],
                   [(_FORMS[f], _FORM_NOTE[f]) for f in _FORMS if f != form], sub="scatterplots", tags=tags + ["form"], why=why)
    if d == "medium":
        target = rng.choice([0.95, -0.95, 0.6, -0.6])
        pts = _cloud(rng, target, n=rng.choice([10, 11, 12]))
        show = lambda v: f"r = {n_(v)}"
        other = 0.6 if abs(target) == 0.95 else 0.95
        sign = 1 if target > 0 else -1
        wrong = [(show(-target), f"The points {'rise' if sign > 0 else 'fall'} from left to right, so r is {'positive' if sign > 0 else 'negative'}."),
                 (show(sign * other), "The closer the points lie to a straight line, the closer r is to 1 or −1." if other == 0.95 else
                  "These points lie very close to a straight line, so r is close to 1 or −1."),
                 (show(-sign * other), f"The points {'rise' if sign > 0 else 'fall'} from left to right, so r is {'positive' if sign > 0 else 'negative'}.")]
        return ask(rng, _scatter_fig(pts), intro + " Which value is closest to the correlation r?", show(target), wrong,
                   sub="correlation", tags=tags + ["correlation"],
                   why=f"The points {'rise' if sign > 0 else 'fall'} from left to right, so r is {'positive' if sign > 0 else 'negative'}, and they "
                       f"{'lie very close to a straight line' if abs(target) == 0.95 else 'are loosely scattered about a line'}. "
                       f"The correlation of the plotted points is {_r(pts):.2f}.".replace("-", "−"))
    sign = rng.choice([1, -1])
    for _ in range(400):
        xs = sorted(rng.sample(range(1, 13), 9))
        base = rng.choice([1, 2]) if sign > 0 else rng.choice([11, 12])
        slope = rng.choice([0.75, 1]) * sign
        pts = [(x, round(base + slope * (x - 1) + rng.choice([-0.3, 0, 0.3]))) for x in xs]
        odd = rng.choice(xs[1:-1])
        line_y = base + slope * (odd - 1)
        off = rng.choice([-1, 1]) * rng.choice([4, 5])
        if not (1 <= line_y + off <= 12 and all(1 <= y <= 12 for _, y in pts)):
            continue
        pts = [(x, round(line_y + off) if x == odd else y) for x, y in pts]
        stray = next(p for p in pts if p[0] == odd)
        marked = sorted(rng.sample([p for p in pts if p != stray], 3) + [stray])
        # the stray point must stand out however the pattern is judged: from the line
        # through the other eight points, and from the line through all nine
        if all(_off(line, stray) >= 2.5 * max(_off(line, p) for p in pts if p != stray) and _off(line, stray) >= 2.5
               for line in (_lsq([p for p in pts if p != stray]), _lsq(pts))):
            break
    else:
        raise Degenerate("no pattern with one stray point")
    letters = dict(zip(marked, "ABCD"))
    notes = {pts[0]: "It is at the left end of the pattern, but it lies along the same line as the other points.",
             pts[-1]: "It is at the right end of the pattern, but it lies along the same line as the other points."}
    return ask(rng, _scatter_fig(pts, labeled=letters.items()),
               intro + " Four of the points are labeled. Which labeled point departs most from the overall pattern of the data?",
               f"Point {letters[stray]}",
               [(f"Point {letters[p]}", notes.get(p, "It lies along the same line as the other points.")) for p in marked if p != stray],
               sub="scatterplots", tags=tags + ["unusual_point"],
               why=f"The other points lie close to a line that {'rises' if sign > 0 else 'falls'} from left to right. Point "
                   f"{letters[stray]} at ({stray[0]}, {stray[1]}) is far {'above' if off > 0 else 'below'} that line. A point at an end "
                   f"of the pattern is not unusual if it follows the pattern.")


# --------------------------------------------------------------------------- lines of best fit and residual plots

# (explanatory, response, caption, x axis, y axis, x unit, y unit, x step, slopes, intercepts, the cases)
_FITS = [
    ("hours studied", "test score", "Test score and hours studied", "Hours studied", "Test score (points)", "hour", "points",
     1, [4, 5, 6, 8], [40, 44, 50], "students"),
    ("age", "height of a tree", "Height and age of trees", "Age (years)", "Height (m)", "year", "m", 2, [Fraction(1, 2), 1, Fraction(3, 2)], [1, 2, 3], "trees"),
    ("distance", "taxi fare", "Taxi fare and distance", "Distance (km)", "Fare (dollars)", "km", "dollars", 2,
     [Fraction(3, 2), 2, Fraction(5, 2)], [3, 4, 5], "taxi rides"),
    ("advertising", "weekly sales", "Weekly sales and advertising", "Advertising (hundreds of dollars)", "Weekly sales (units)",
     "hundred dollars", "units", 1, [10, 15, 20], [20, 30, 40], "weeks"),
    ("age", "value of a used car", "Value and age of used cars", "Age (years)", "Value (thousands of dollars)", "year",
     "thousand dollars", 1, [-2, Fraction(-3, 2), -1], [18, 20, 24], "used cars"),
    ("outdoor temperature", "daily heating cost", "Heating cost and outdoor temperature", "Temperature (°C)", "Heating cost (dollars)",
     "°C", "dollars", 4, [Fraction(-1, 2), -1, Fraction(-3, 4)], [24, 28, 32], "winter days"),
    ("time on a treadmill", "energy used", "Energy used and time on a treadmill", "Time (minutes)", "Energy used (kilojoules)",
     "minute", "kilojoules", 5, [30, 40, 50], [0, 50, 100], "workouts"),
]


def _fit(rng):
    """Six points about a line that is exactly their least-squares line."""
    ctx = rng.choice(_FITS)
    xstep, b1, b0 = ctx[7], Fraction(rng.choice(ctx[8])), Fraction(rng.choice(ctx[9]))
    xs = [xstep * i for i in range(1, 7)]
    line = lambda x: b0 + b1 * x
    ends = [line(0), line(xs[-1])]
    span = max(ends) - min(ends)
    step = next((Fraction(s) for s in (Fraction(1, 2), 1, 2, 4, 5, 10, 20, 25, 50, 100, 200, 250, 500) if 3 <= span / Fraction(s) <= 7), None)
    if step is None:
        raise Degenerate("no scale for the line")
    sign = rng.choice([1, -1])
    res = [r * sign for r in rng.choice(_RESIDUALS)]
    if rng.random() < 0.5:
        res.reverse()
    unit = step / 5 * rng.choice([1, 2])
    ys = [line(x) + unit * r for x, r in zip(xs, res)]
    lo = step * math.floor(min(ys + ends) / step)
    hi = step * math.ceil(max(ys + ends) / step)
    if lo < 0:
        raise Degenerate("a point below zero")
    fig = F.scatter_plot(ctx[2], ctx[3], ctx[4], (0, xs[-1], xstep), (float(lo), float(hi), float(step)),
                         [(x, float(y)) for x, y in zip(xs, ys)], fit=("", [(0, float(ends[0])), (xs[-1], float(ends[1]))]))
    return ctx, xs, ys, b0, b1, step, fig


_RESID_SHAPES = {
    "fits": [[1, -2, 2, -1, -1, 2, -2, 1], [-1, 2, 1, -2, -2, 1, 2, -1], [1, -2, -1, 2, 2, -1, -2, 1], [2, -3, 2, -1, -1, 2, -3, 2]],   # no sum, trend or bend
    "curve": [[3, 1, -1, -2, -2, -1, 1, 3], [3, 2, -1, -2, -3, -1, 1, 3], [2, 1, -1, -2, -2, -1, 1, 2]],
    "low": [[2, 3, 2, 3, 3, 2, 3, 2], [3, 2, 2, 3, 2, 3, 3, 2], [2, 2, 3, 3, 2, 3, 2, 3]],
    "flat": [[-3, -2, -2, -1, 1, 2, 2, 3], [-3, -3, -2, -1, 1, 1, 2, 3], [-3, -2, -1, -1, 1, 2, 3, 3]],
}
_RESID_TEXT = {
    "fits": "The line fits well: the residuals are scattered above and below zero with no pattern",
    "curve": "A straight line is the wrong model: the residuals follow a curve",
    "low": "The line is too low: nearly all the residuals are positive",
    "high": "The line is too high: nearly all the residuals are negative",
    "flat": "The slope of the line is too small: the residuals climb steadily from negative to positive",
    "steep": "The slope of the line is too large: the residuals drop steadily from positive to negative",
}
_RESID_NOTE = {
    "fits": "Residuals from a line that fits are a mix of positive and negative values with no pattern from left to right.",
    "curve": "A curved residual plot bends: the residuals are on one side of zero at both ends and on the other side in the middle.",
    "low": "A line that is too low leaves the points above it, so the residuals (observed minus predicted) are positive.",
    "high": "A line that is too high leaves the points below it, so the residuals (observed minus predicted) are negative.",
    "flat": "If the slope were too small, the points would fall below the line at the left and above it at the right.",
    "steep": "If the slope were too large, the points would lie above the line at the left and below it at the right.",
}


def _resid_fig(ctx, xs, res, top, step):
    alt = ("Residual plot of 8 points: " + ", ".join(f"({x}, {n_(r)})" for x, r in zip(xs, res)) +
           f". A horizontal line marks a residual of 0. Horizontal axis: {ctx[3]}. Vertical axis: Residual, {n_(-top)} to {n_(top)}.")
    return F.graph(f"Residuals: {ctx[2][0].lower() + ctx[2][1:]}", ctx[3], f"Residual ({ctx[6]})", (0, xs[-1], ctx[7]),
                   (float(-top), float(top), float(step)), points=[F.point(x, float(r), color="accent") for x, r in zip(xs, res)],
                   hlines=[{"y": 0, "label": ""}], alt=alt)


@family
def sf_regression(rng, d):
    """A line of best fit: a prediction or the slope; a residual; what a residual plot shows, or an observed value from one."""
    tags = ["regression"]
    if d == "hard":
        ctx = rng.choice(_FITS)
        xstep = ctx[7]
        xs = [xstep * i for i in range(1, 9)]
        b1, b0 = Fraction(rng.choice(ctx[8])), Fraction(rng.choice(ctx[9]))
        unit = rng.choice([1, 2] if abs(b1) >= 4 else [Fraction(1, 2), 1])
        if rng.random() < 0.55:
            shape = rng.choice(["fits", "curve", "low", "high", "flat", "steep"])
            base = list(rng.choice(_RESID_SHAPES[{"high": "low", "steep": "flat"}.get(shape, shape)]))
            if shape in ("high", "steep") or (shape in ("fits", "curve") and rng.random() < 0.5):
                base = [-v for v in base]
            res = [unit * v for v in base]
            fig = _resid_fig(ctx, xs, res, 4 * unit, unit)
            return ask(rng, fig, f"A student draws a line by eye through a scatterplot of {ctx[1]} against {ctx[0]} and then plots "
                                 f"the residuals, each observed value minus the value on the line. Which conclusion does the "
                                 f"residual plot support?", _RESID_TEXT[shape],
                       [(_RESID_TEXT[s], _RESID_NOTE[s]) for s in _RESID_TEXT if s != shape], sub="regression",
                       tags=tags + ["residual_plot"], est=100, why=_RESID_NOTE[shape] + " That is what this plot shows.")
        base = list(rng.choice(_RESID_SHAPES["fits"]))
        if rng.random() < 0.5:
            base = [-v for v in base]
        res = [unit * v for v in base]
        i = rng.randrange(8)
        x, e = xs[i], res[i]
        pred = b0 + b1 * x
        if pred + e <= 0 or pred - e <= 0:
            raise Degenerate("a value below zero")
        yu = ctx[6]
        eq = f"predicted {ctx[1]} = {n_(b0)} {'+' if b1 > 0 else '−'} {'' if abs(b1) == 1 else n_(abs(b1))}({ctx[0]})"
        wrong = [(pred, "That is the predicted value. The observed value is the prediction plus the residual."),
                 (pred - e, "A residual is observed minus predicted, so observed = predicted + residual."),
                 (b0 + e, f"Put {ctx[0]} = {x} into the equation before adding the residual."),
                 (pred + 2 * e, "Add the residual once."), (b0 + b1 * x + e + b1 * xstep, f"Read the residual and the prediction at {x}, not at the next point."),
                 (abs(e), "That is the size of the residual, not the observed value.")]
        return ask(rng, _resid_fig(ctx, xs, res, 3 * unit, unit),
                   f"A least-squares line for predicting {ctx[1]} ({yu}) from {ctx[0]} is {eq}. The graph is the residual plot for "
                   f"the eight {ctx[10]} in the data. What was the observed {ctx[1]} for the point with {ctx[3][0].lower() + ctx[3][1:]} equal to {x}?",
                   _u(pred + e, yu), [(_u(v, yu), note) for v, note in wrong if v > 0], sub="regression",
                   tags=tags + ["residual_plot", "residual"], est=120,
                   why=f"The predicted value is {n_(b0)} {'+' if b1 > 0 else '−'} {'' if abs(b1) == 1 else n_(abs(b1))}({x}) = {n_(pred)} and the residual at {x} "
                       f"is {n_(e)}. Observed = predicted + residual = {n_(pred + e)} {yu}.")
    ctx, xs, ys, b0, b1, step, fig = _fit(rng)
    line = lambda x: b0 + b1 * x
    yu, xu = ctx[6], ctx[5]
    intro = f"The scatterplot shows {ctx[1]} and {ctx[0]} for six {ctx[10]}, with the least-squares line."
    if d == "easy":
        if rng.random() < 0.5:
            readable = [x for x in xs if (line(x) / (step / 2)).denominator == 1]
            if not readable:
                raise Degenerate("no prediction on a grid line")
            x = rng.choice(readable)
            y = ys[xs.index(x)]
            wrong = [(line(x + ctx[7]), f"Read the line above {x}, not above {x + ctx[7]}."), (line(x - ctx[7]), f"Read the line above {x}, not above {x - ctx[7]}."),
                     (line(x) + step, "Read the height of the line against the vertical scale."), (line(x) - step, "Read the height of the line against the vertical scale.")]
            if y != line(x):
                wrong.insert(0, (y, f"That is the observed value for the data point at {x}. The prediction is the height of the line."))
            return ask(rng, fig, f"{intro} According to the line, what is the predicted {ctx[1]} when {ctx[3][0].lower() + ctx[3][1:]} is {x}?", _u(line(x), yu),
                       [(_u(v, yu), note) for v, note in wrong if v > 0], sub="regression", tags=tags + ["prediction"],
                       why=f"Above {x} on the horizontal axis, the line is at a height of {n_(line(x))} {yu}.")
        rate = f"{yu} per {xu}"
        far = xs[-1]
        wrong = [(1 / b1, "Slope is rise over run: the change in the vertical quantity divided by the change in the horizontal one."),
                 (line(far) / far, "Use two points on the line; one reading divided by its position works only for a line through the origin."),
                 (line(far) - line(0), "That is the whole rise or fall of the line. Divide it by the run."), (-b1, "Check whether the line rises or falls from left to right."),
                 (b1 * 2, "Divide the change in height between two points on the line by the distance between them."),
                 (b1 / 2, "Divide the change in height between two points on the line by the distance between them."),
                 (b0, "That is where the line meets the vertical axis, not its slope.")]
        return ask(rng, fig, f"{intro} What is the slope of the line?", _u(b1, rate), [(_u(v, rate), note) for v, note in wrong if _tidy(v, 3)],
                   sub="regression", tags=tags + ["slope"],
                   why=f"The line passes through (0, {n_(line(0))}) and ({far}, {n_(line(far))}), so its slope is "
                       f"({n_(line(far))} − {n_(line(0))}) ÷ {far} = {_u(b1, rate)}.")
    pool = [i for i, x in enumerate(xs) if ys[i] != line(x) and (line(x) / (step / 2)).denominator == 1]
    if not pool:
        raise Degenerate("no point off the line above a readable height")
    i = rng.choice(pool)
    x, y, pred = xs[i], ys[i], line(xs[i])
    e = y - pred
    wrong = [(-e, "A residual is the observed value minus the predicted value, in that order."),
             (pred, "That is the predicted value. Subtract it from the observed value."), (y, "That is the observed value. Subtract the predicted value from it."),
             (2 * e, "Read the height of the line above the point's position and subtract it from the observed value."),
             (-2 * e, "A residual is the observed value minus the predicted value, in that order."), (e / 2, "Read the height of the line carefully and subtract."),
             (y - b0, "Subtract the height of the line above this point, not the line's height at zero.")]
    return ask(rng, fig, f"{intro} One of the data points is ({x}, {n_(y)}). What is the residual for this point?", _u(e, yu),
               [(_u(v, yu), note) for v, note in wrong], sub="regression", tags=tags + ["residual"],
               why=f"Above {x}, the line predicts {n_(pred)} {yu}. Residual = observed − predicted = {n_(y)} − {n_(pred)} = {_u(e, yu)}.")
