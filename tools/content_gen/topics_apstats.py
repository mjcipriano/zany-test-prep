"""AP Statistics, topic by topic (v3.21): Units 1 and 2 of the course that starts in fall 2026.

Each family is written for one topic of the course description, named in its first line, so that
``content/coverage/apstats.json`` can count the questions a topic has. Units 3 to 5 are in
``topics_apstats_inference.py``, the hand-written questions in ``topics_apstats_sets.py``.

All data and studies are invented. Numbers are worked out by the code that draws them, and a
second time from the printed question in ``tools/tests/test_topics_apstats.py``.
"""
from __future__ import annotations

import itertools
import math
import statistics
from fractions import Fraction as F

from . import figures as G
from .ap_core import Degenerate, table
from .ap_data import ask, both_ways
from .stats_gen import dec, spread
from .util import count as many

TAG = "by-topic"


def say(rng, prompt, right, wrong, why, stim=None, *, sub, tags=(), est=75):
    """A question whose options are words."""
    if stim and stim["type"] == "figure":                  # the duplicate check counts any other minus sign as six characters
        stim["figure"]["alt"] = stim["figure"]["alt"].replace("−", "-")
    return ask(rng, prompt, right, wrong, why, stim, rank=False, tag=TAG, sub=sub, tags=["statistics", *tags], est=est,
               qtype="multiple_choice" if stim is None else "data_interpretation")


def num(rng, prompt, value, wrong, why, stim=None, *, fmt=None, sub, tags=(), lo=None, hi=None, step=1, est=80):
    """A question whose answer is a number. ``wrong`` holds (value, note) pairs; those outside ``lo`` to
    ``hi`` are left out, and three are taken so that the answer is as likely to be the least as the greatest."""
    fmt = fmt or (lambda v: dec(float(v)))
    return say(rng, prompt, fmt(value), spread(rng, value, wrong, fmt, lo, hi, step), why, stim, sub=sub, tags=tags, est=est)


def grid(rng, prompt, verdicts, reasons, right, note, why, stim=None, **kw):
    """Verdict and reason, each verdict beside each reason."""
    key, wrong = both_ways(verdicts, reasons, *right, note)
    return say(rng, prompt, key + ".", [(o + ".", n) for o, n in wrong], why, stim, **kw)


def p3(v):
    return dec(float(v), 3)


def frac(v):
    v = F(v)
    return f"{v.numerator}/{v.denominator}"


def pct(v):
    return dec(100 * float(v), 1) + "%"


def cap(s):
    return s[0].upper() + s[1:]


def listed(items, last="and"):
    items = [str(i) for i in items]
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + f" {last} {items[-1]}"


# =========================================================================== Unit 1

# (who records what, the things, one of them, categorical, discrete, continuous, digits that are labels, one more quantitative variable)
RECORDS = [
    ("A park ranger", "80 campsites", "a campsite", "the kind of ground: grass, gravel or sand", "the number of tents that fit on it", "its distance from the water tap, in feet", "the site number painted on its post", "the time it takes to walk there from the gate"),
    ("A clinic", "150 visits", "a visit", "the reason for the visit", "the number of people in the waiting room", "the time from arrival to seeing a nurse", "the ZIP code of the patient's home", "the patient's temperature, in degrees"),
    ("A library", "200 books", "a book", "the language it is written in", "the number of times it was borrowed last year", "its weight, in ounces", "the number on its bar code", "its height, in inches"),
    ("A soccer league", "45 players", "a player", "the position the player plays", "the number of goals scored this season", "the time the player takes to run 40 yards", "the number on the player's shirt", "the player's height, in inches"),
    ("A bakery", "90 loaves of bread", "a loaf of bread", "the kind of flour used", "the number of seeds on the crust", "its volume, in cubic inches", "the batch number stamped on its wrapper", "its weight, in ounces"),
    ("A city", "300 street trees", "a street tree", "its species", "the number of dead branches", "the distance around its trunk, in inches", "the number on the tag nailed to it", "its height, in feet"),
    ("An airport", "120 flights", "a flight", "the city it flies to", "the number of empty seats", "the amount of fuel it burns, in gallons", "its flight number", "the weight of the luggage on board"),
    ("A help desk", "500 phone calls", "a phone call", "the kind of problem the caller has", "the number of times the caller is put on hold", "the length of the call, in minutes", "the area code of the caller", "the time the caller waits for an answer"),
]


def variable_kinds(rng, d):
    """Topic 1.2: observational units; categorical, discrete and continuous variables."""
    who, things, one, cat, disc, cont, code, more = rng.choice(RECORDS)
    show = [cat, disc, cont, code]
    rng.shuffle(show)
    lead = f"{who} records these facts about each of {things}: {'; '.join(show)}. "
    bare = lambda v: v.split(",")[0].split(":")[0]                     # without the unit or the list of values
    sub, tags = "data_and_variables", ["variables"]
    if d == "easy":
        if rng.random() < 0.5:
            return say(rng, lead + "What is one observational unit in these data?", cap(one),
                       [(cap(cat.split(":")[0]), "That is a variable, recorded for each unit."), (cap(disc), "That is a variable, recorded for each unit."), (cap(things), f"That is the whole group. One observational unit is {one}.")],
                       f"An observational unit is an item from which data are collected. Each fact is recorded for {one}.", sub=sub, tags=tags)
        return say(rng, lead + "Which statement about the variables is correct?", f"{cap(bare(disc))} is quantitative, and {bare(cat)} is categorical",
                   [(f"{cap(bare(cat))} is quantitative, and {bare(disc)} is categorical", "It is the other way around: a count is a number, and a kind is a label."), (f"{cap(disc)} and {code} are both quantitative", f"The digits in {code} are only a label. An average of them would mean nothing."), (f"{cap(bare(cont))} and {bare(cat)} are both categorical", "A measurement with a unit is quantitative.")],
                   "A quantitative variable is a count or a measurement. A categorical variable puts each unit into a group.", sub=sub, tags=tags)
    if d == "medium":
        first = rng.random() < 0.5
        right, other = (cont, disc) if first else (disc, cont)
        kind = "continuous" if first else "discrete"
        return say(rng, lead + f"Which of the variables is quantitative and {kind}?", cap(right),
                   [(cap(other), "That is quantitative, but " + ("it is a count, so it is discrete." if first else "it is a measurement that can take any value in an interval, so it is continuous.")), (cap(cat), "That names a group, so it is categorical."), (cap(code), "Its digits are a label, so it is categorical.")],
                   ("A continuous variable is measured and can take any value in an interval." if first else "A discrete variable takes values that can be listed, such as counts: 0, 1, 2 and so on."), sub=sub, tags=tags)
    if rng.random() < 0.5:
        return say(rng, lead + "Which of the variables is categorical although it is written with digits?", cap(code),
                   [(cap(disc), "That counts something, so it is quantitative: its values can be added and averaged."), (cap(cont), "That is a measurement, so it is quantitative."), (cap(cat), "That is categorical, but it is not written with digits.")],
                   "Digits do not make a variable quantitative. These digits only name or label a unit: their average would mean nothing.", sub=sub, tags=tags)
    # the number that only names a unit is categorical too, so another measurement takes its place in the list
    lead = f"{who} records these facts about each of {things}: {'; '.join(more if v == code else v for v in show)}. "
    return say(rng, lead + "The values of one variable are to be shown in a bar chart, with a bar for each category. Which variable is it?", cap(cat),
               [(cap(cont), "Values of a continuous variable are put into intervals and shown in a histogram."), (cap(more), "That is a measurement: it is shown in a histogram, dotplot or stemplot."), (cap(disc), "That is a count, so it is quantitative: its values are numbers in order, not categories.")],
               "A bar chart shows how many units fall in each category of a categorical variable.", sub=sub, tags=tags)


# (what was asked of whom, the people, one of them, what they do, categories in order)
CHOICES = [
    ("the main way {n} commuters get to work", "commuters", "travel by", ("Car", "Bus", "Bike", "Train")),
    ("the season {n} students like best", "students", "chose", ("Summer", "Fall", "Winter", "Spring")),
    ("the size of drink that {n} customers ordered", "customers", "ordered", ("Small", "Medium", "Large", "Extra")),
    ("the part that failed in {n} phones brought in for repair", "phones", "had a failed", ("Screen", "Battery", "Speaker", "Camera")),
    ("the pet that {n} families adopted at a shelter", "families", "adopted a", ("Dog", "Cat", "Rabbit", "Bird")),
]
SHARES = [(45, 30, 15, 10), (40, 25, 20, 15), (50, 20, 20, 10), (35, 30, 25, 10), (55, 25, 15, 5), (30, 25, 25, 20), (60, 20, 15, 5)]


def _choice(rng):
    what, who, verb, cats = rng.choice(CHOICES)
    shares = list(rng.choice(SHARES))
    rng.shuffle(shares)
    return what, who, verb, cats, shares


def category_table(rng, d):
    """Topic 1.3: frequency and relative frequency tables for one categorical variable."""
    what, who, verb, cats, shares = _choice(rng)
    n = rng.choice([40, 60, 80, 120, 200, 300, 400])
    if any(n * s % 100 for s in shares):
        raise Degenerate
    counts = [n * s // 100 for s in shares]
    i = rng.randrange(4)
    sub, tags = "categorical_data", ["frequency_table"]
    does = lambda c: f"{verb} {c.lower()}"
    if d == "easy":
        stim = table(cap(what.format(n=n)), ["Category", "Frequency"], [[c, str(k)] for c, k in zip(cats, counts)])
        j = (i + 1) % 4
        return num(rng, f"The frequency table shows {what.format(n=n)}. What is the relative frequency of “{cats[i]}”?", F(counts[i], n),
                   [(F(counts[i], n - counts[i]), f"Divide by all {n}, not by the {n - counts[i]} in the other categories."), (F(1, 4), "The four categories are not equally common."), (1 - F(counts[i], n), f"That is the share of all the other categories."), (F(counts[j], n), f"That is the relative frequency of “{cats[j]}”."), (F(counts[i], max(counts)) if counts[i] < max(counts) else F(2, 1), "Divide by the total, not by the largest frequency.")],
                   f"Relative frequency = frequency ÷ total = {counts[i]}/{n} = {p3(F(counts[i], n))}.", stim, fmt=p3, hi=1, sub=sub, tags=tags)
    if d == "medium":
        cells = [dec(s / 100) if k != i else "?" for k, s in enumerate(shares)]
        stim = table(f"Relative frequencies, {n} {who}", ["Category", "Relative frequency"], [[c, v] for c, v in zip(cats, cells)])
        rest = 100 - shares[i]
        return num(rng, f"The table shows {what.format(n=n)}, as relative frequencies. One is missing. How many of the {n} {who} are in the category “{cats[i]}”?", counts[i],
                   [(n * rest // 100, f"That is the number in the other three categories."), (shares[i], f"That is the missing percent. Take it of {n}."), (n // 4, "The four categories need not have the same number."), (max(c for k, c in enumerate(counts) if k != i), "That is the number in the largest of the categories shown."), (n - shares[i], f"Turn the missing share into a number of {who} first."), (min(c for k, c in enumerate(counts) if k != i), "That is the number in the smallest of the categories shown.")],
                   f"Relative frequencies add to 1, so the missing one is 1 − {dec(rest / 100)} = {dec(shares[i] / 100)}. {dec(shares[i] / 100)} of {n} is {counts[i]}.", stim, fmt=lambda v: dec(float(v), 0), hi=n, sub=sub, tags=tags)
    # hard: two groups of different sizes; the count and the share point to different groups
    n1, n2 = rng.choice([(400, 100), (300, 120), (500, 200), (400, 160), (600, 240)])
    a, b = list(rng.choice(SHARES)), list(rng.choice(SHARES))
    rng.shuffle(a)
    rng.shuffle(b)
    if any(n1 * s % 100 for s in a) or any(n2 * s % 100 for s in b):
        raise Degenerate
    A, B = [n1 * s // 100 for s in a], [n2 * s // 100 for s in b]
    g1, g2 = rng.choice([("Town A", "Town B"), ("2015", "2025"), ("North", "South")])
    tricky = [k for k in range(4) if b[k] > a[k] and B[k] < A[k]]
    lower = [k for k in range(4) if b[k] < a[k]]
    if not tricky or not lower:
        raise Degenerate
    k, m = rng.choice(tricky), rng.choice(lower)
    stim = table(f"{cap(who)} in two groups: number in each category", ["Category", g1, g2], [[c, str(x), str(y)] for c, x, y in zip(cats, A, B)] + [["Total", str(n1), str(n2)]])
    share = lambda c, hi, lo: f"“{c}” makes up a greater share of the {who} in the {hi} column than in the {lo} column."
    return say(rng, f"The table gives the number of {who} in each category for two groups. Which statement do the data support?", share(cats[k], g2, g1),
               [(share(cats[k], g1, g2), f"{A[k]} is more than {B[k]}, but the groups differ in size: {A[k]}/{n1} = {p3(F(A[k], n1))} and {B[k]}/{n2} = {p3(F(B[k], n2))}."), (share(cats[m], g2, g1), f"{A[m]}/{n1} = {p3(F(A[m], n1))} and {B[m]}/{n2} = {p3(F(B[m], n2))}, so the share is greater in the {g1} column."),
                (f"The two groups cannot be compared, because the {g1} column has more {who}.", "Relative frequencies allow groups of different sizes to be compared.")],
               f"Compare shares, not counts: {B[k]}/{n2} = {p3(F(B[k], n2))} for {g2} and {A[k]}/{n1} = {p3(F(A[k], n1))} for {g1}.", stim, sub=sub, tags=tags, est=100)


def bar_pie(rng, d):
    """Topic 1.4: bar charts and pie charts for one categorical variable."""
    what, who, verb, cats, shares = _choice(rng)
    sub, tags = "categorical_data", ["bar_chart"]
    if d == "easy":
        counts = [s // 5 for s in shares]
        n = sum(counts)
        fig = G.bar_chart(cap(what.format(n=n)), "", f"Number of {who}", cats, counts, y=(0, max(counts) + 1, 1))
        i, j = rng.sample(range(4), 2)
        return num(rng, f"The bar chart shows {what.format(n=n)}. What proportion of the {n} {who} are in the category “{cats[i]}”?", F(counts[i], n),
                   [(F(counts[i], n - counts[i]), f"Divide by all {n}, the sum of the four bars."), (F(1, 4), "The bars have different heights, so the shares are not equal."), (1 - F(counts[i], n), "That is the proportion in the other three categories."), (F(counts[j], n), f"That is the proportion for “{cats[j]}”."), (F(counts[i], 10), f"The bars add to {n}, not to 10."), (F(counts[i] + 1, n), f"Read the bar again: its height is {counts[i]}.")],
                   f"The bar for “{cats[i]}” has a height of {counts[i]}, and the four bars add to {n}: {counts[i]}/{n} = {p3(F(counts[i], n))}.", G.stimulus(fig), fmt=p3, hi=1, sub=sub, tags=tags)
    if d == "medium":
        n1, n2 = rng.choice([(200, 80), (300, 100), (400, 120), (160, 60), (500, 140)])
        a, b = list(rng.choice(SHARES)), list(rng.choice(SHARES))
        rng.shuffle(a)
        rng.shuffle(b)
        g1, g2 = rng.choice([("Weekday", "Weekend"), ("Town A", "Town B"), ("Adults", "Teens")])
        i = rng.randrange(4)
        if n1 * a[i] % 100 or n2 * b[i] % 100 or a[i] == b[i]:
            raise Degenerate
        x, y = n1 * a[i] // 100, n2 * b[i] // 100
        if x == y:
            raise Degenerate
        fig = G.bar_chart(f"Share of each category, {g1} and {g2}", "", "Relative frequency", cats, [(g1, [s / 100 for s in a]), (g2, [s / 100 for s in b])], y=(0, 0.7, 0.1))
        return num(rng, f"The bar chart compares two samples of {who}: {n1} in the group “{g1}” and {n2} in the group “{g2}”. How many {who} in the group “{g2}” are in the category “{cats[i]}”?", y,
                   [(n2 * a[i] / 100, f"That uses the bar for “{g1}”."), (x, f"That is the number in the group “{g1}”."), (b[i], f"That is the percent. Take it of {n2}."), (n1 * b[i] / 100, f"That takes the share of {n1}, the size of the other group."), (n2 - y, f"That is the number in the other three categories."), ((n1 + n2) * b[i] / 100, f"The share is of the {n2} in this group, not of both groups together.")],
                   f"The bar for “{g2}” in the category “{cats[i]}” has a height of {dec(b[i] / 100)}, and {dec(b[i] / 100)} of {n2} is {y}.", G.stimulus(fig), fmt=lambda v: dec(float(v), 0), sub=sub, tags=tags)
    if rng.random() < 0.5:
        # an axis that does not start at zero
        base = rng.choice([40, 60, 80, 100])
        hs = rng.sample([2, 4, 6, 8, 10, 12, 14, 16], 4)
        i, j = rng.choice([(p, q) for p in range(4) for q in range(4) if hs[p] in (2 * hs[q], 3 * hs[q], 4 * hs[q])] or [(None, None)])
        if i is None:
            raise Degenerate
        times = {2: "twice", 3: "three times", 4: "four times"}[hs[i] // hs[j]]
        counts = [base + h for h in hs]
        fig = G.bar_chart(cap(what.format(n=sum(counts))), "", f"Number of {who}", cats, counts, y=(base, base + 16, 2))
        return say(rng, f"The bar chart shows {what.format(n=sum(counts))}. The bar for “{cats[i]}” is {times} as tall as the bar for “{cats[j]}”. A reporter writes that “{cats[i]}” was {times} as common as “{cats[j]}”. Is the reporter right?",
                   f"No: the counts are {counts[i]} and {counts[j]}, and the vertical axis starts at {base}, not at 0",
                   [(f"Yes: the heights of the bars show how the counts compare, and one bar is {times} as tall", f"That would hold only if the axis started at 0. Here it starts at {base}."), (f"No: bar charts show categories, so two bars can never be compared", "Bars can be compared by reading their values on the axis."), (f"Yes: the counts are {hs[i]} and {hs[j]}, read from the bottom of each bar", f"The bottom of the bars is {base}, not 0, so the counts are {counts[i]} and {counts[j]}.")],
                   f"Read the axis: {counts[i]} is only about {dec(counts[i] / counts[j], 2)} times {counts[j]}. Cutting off the bottom of the axis exaggerates differences.", G.stimulus(fig), sub=sub, tags=tags + ["misleading_graph"], est=90)
    tiers = rng.choice([(50, 25, 12.5, 12.5), (50, 30, 10, 10), (75, 10, 10, 5), (40, 40, 10, 10), (25, 25, 25, 25), (60, 20, 10, 10)])
    order = list(tiers)
    rng.shuffle(order)
    n = rng.choice([200, 400, 800])
    if len(set(tiers)) == 1:
        raise Degenerate
    counts = [int(n * s / 100) for s in order]
    fig = G.sectors(list(zip(cats, counts)), percent=False, caption=cap(what.format(n=n)))
    L = lambda v: ", ".join(f"{c} {k}" for c, k in zip(cats, v))
    hi = counts.index(max(counts))
    swap = list(counts)
    q = min(range(4), key=lambda k: counts[k])
    swap[hi], swap[q] = swap[q], swap[hi]
    step = n // 20
    flat = [c - 2 * step if k == hi else c + (2 * step if k == q else 0) for k, c in enumerate(counts)]
    even = [n // 4 + (step if k == hi else -step if k == q else 0) for k in range(4)]
    return say(rng, f"The pie chart shows {what.format(n=n)}, with no numbers. Which set of frequencies could it show?", L(counts),
               [(L(swap), f"The largest slice is “{cats[hi]}”, so it must have the largest frequency."), (L(even), "These frequencies are nearly equal, but the slices clearly are not."), (L(flat), f"Compare the slice for “{cats[hi]}” with the whole circle: it should be {dec(100 * counts[hi] / n, 1)}% of it.")],
               "The area of each slice is its share of the circle: " + ", ".join(f"“{c}” {dec(100 * k / n, 1)}%" for c, k in zip(cats, counts)) + ".", G.stimulus(fig), sub=sub, tags=["pie_chart"], est=90)


# (what, unit, low stem, high stem, singular)
STEMS = [("the ages, in years, of {n} people in a swimming class", "years", 2, 7, "ages"), ("the scores of {n} students on a test", "points", 4, 9, "scores"), ("the numbers of minutes {n} customers spent in a store", "minutes", 0, 5, "times"),
         ("the high temperatures, in °F, on {n} days in a desert town", "°F", 6, 11, "temperatures"), ("the numbers of pages in {n} short books", "pages", 3, 9, "page counts")]


def _values(rng, lo, hi, n, skew):
    mid = {"right": lo + 1, "left": hi - 1, "flat": (lo + hi) / 2}[skew]
    out = []
    while len(out) < n:
        v = round(rng.gauss(mid * 10 + 5, 9 if skew != "flat" else 12))
        if lo * 10 <= v < (hi + 1) * 10 and out.count(v) < 2:
            out.append(v)
    if skew != "flat" and rng.random() < 0.6:
        out[0] = (hi * 10 + rng.randint(2, 9)) if skew == "right" else lo * 10 + rng.randint(0, 6)
    return sorted(out)


def _stem_rows(vals):
    lo, hi = vals[0] // 10, vals[-1] // 10
    return [[str(s), " ".join(str(v % 10) for v in vals if v // 10 == s) or "(none)"] for s in range(lo, hi + 1)]


def _median(v):
    n = len(v)
    return F(v[n // 2]) if n % 2 else F(v[n // 2 - 1] + v[n // 2], 2)


def _quartiles(v):
    n = len(v)
    return _median(v[:n // 2]), _median(v[(n + 1) // 2:])


def stemplot(rng, d):
    """Topic 1.5: read a stem-and-leaf plot."""
    what, unit, lo, hi, name = rng.choice(STEMS)
    n = rng.choice([11, 12, 13, 14, 15])
    vals = _values(rng, lo, hi, n, rng.choice(["right", "left", "flat"]))
    if vals[-1] // 10 - vals[0] // 10 < 3:
        raise Degenerate
    ex = rng.choice(vals)
    stim = table(f"{cap(what.format(n=n))}. Key: {ex // 10} | {ex % 10} stands for {ex}.", ["Stem", "Leaves"], _stem_rows(vals))
    sub, tags = "quantitative_graphs", ["stemplot"]
    D = lambda v: dec(float(v), 2)
    if d == "easy":
        cut = 10 * rng.randint(vals[0] // 10 + 1, vals[-1] // 10)
        k = sum(v >= cut for v in vals)
        row = sum(v // 10 == cut // 10 for v in vals)
        if k in (0, n):
            raise Degenerate
        return num(rng, f"The stem-and-leaf plot shows {what.format(n=n)}. How many of the {name} are {cut} or more?", k,
                   [(n - k, f"That is the number below {cut}."), (row, f"That is only the row with stem {cut // 10}. Count the rows below it as well."), (k - row, f"The row with stem {cut // 10} counts too: its first possible value is {cut}."), (vals[-1] // 10 - cut // 10 + 1, "That is the number of rows. Count the leaves."), (n, "That is the number of all the leaves."), (k + 1, "Count the leaves again: one was counted twice."), (k - 1, "Count the leaves again: one was missed.")],
                   f"Every leaf in the rows with stems {cut // 10} and up stands for one value of {cut} or more: there {'is' if k == 1 else 'are'} {k}.", stim, fmt=lambda v: str(int(v)), lo=0, sub=sub, tags=tags)
    med = _median(vals)
    q1, q3 = _quartiles(vals)
    if d == "medium":
        return num(rng, f"The stem-and-leaf plot shows {what.format(n=n)}. What is the median, in {unit}?", med,
                   [(F(sum(vals), n), "That is the mean."), (F(vals[0] + vals[-1], 2), "That is halfway between the smallest and the largest value."), (med % 10 if med >= 10 else med + 10, "That is only the leaf. Put the stem in front of it."), (F(vals[max(0, n // 2 - 2)]), "Count again from the smallest value to the middle one."), (F(vals[min(n - 1, n // 2 + 2)]), "Count again from the smallest value to the middle one."), (q3, "That is the third quartile."), (q1, "That is the first quartile.")],
                   (f"There are {n} leaves, so the median is number {n // 2 + 1} in order: {D(med)}." if n % 2 else f"There are {n} leaves, so the median is halfway between numbers {n // 2} and {n // 2 + 1} in order, {vals[n // 2 - 1]} and {vals[n // 2]}: {D(med)}."), stim, fmt=D, sub=sub, tags=tags + ["median"])
    iqr = q3 - q1
    low, high = q1 - F(3, 2) * iqr, q3 + F(3, 2) * iqr
    if iqr == 0 or any(v in (low, high) for v in vals):
        raise Degenerate
    outs = [v for v in vals if v < low or v > high]
    if len(outs) > 2 or (not outs and rng.random() < 0.7):
        raise Degenerate
    right = "None of them" if not outs else f"Only {outs[0]}" if len(outs) == 1 else f"Both {outs[0]} and {outs[1]}"
    ends = [f"Only {vals[0]}", f"Only {vals[-1]}", f"Both {vals[0]} and {vals[-1]}", "None of them"]
    out = lambda v: v < low or v > high
    say_ = lambda v: f"{v} is {'outside' if out(v) else 'inside'} the fences"
    notes = {o: f"{say_(vals[0])}, and {say_(vals[-1])}." for o in ends}
    if right not in ends:
        raise Degenerate
    return say(rng, f"The stem-and-leaf plot shows {what.format(n=n)}. The quartiles are {D(q1)} and {D(q3)}. By the 1.5 × IQR rule, which of the {name} are outliers?", right, [(o, cap(notes[o])) for o in ends if o != right],
               f"IQR = {D(q3)} − {D(q1)} = {D(iqr)}, so the fences are {D(q1)} − 1.5({D(iqr)}) = {D(low)} and {D(q3)} + 1.5({D(iqr)}) = {D(high)}. " + ("No value is outside them." if not outs else f"{listed(outs)} {'is' if len(outs) == 1 else 'are'} outside them."), stim, sub=sub, tags=tags + ["outliers"], est=110)


HISTS = [("the ages of {n} members of a chess club", "Age (years)", "members", 10, 10), ("the times {n} students took to finish a puzzle", "Time (minutes)", "students", 0, 10), ("the prices of {n} used textbooks", "Price (dollars)", "books", 20, 10),
         ("the weights of {n} dogs at a shelter", "Weight (pounds)", "dogs", 10, 10), ("the scores of {n} teams at a contest", "Score (points)", "teams", 40, 10)]


def hist_build(rng, d):
    """Topic 1.5: what the bars of a histogram stand for, and what other intervals would do."""
    what, xl, who, start, w = rng.choice(HISTS)
    sub, tags = "quantitative_graphs", ["histogram"]
    if d != "hard":
        bins = 5 if d == "easy" else 4
        n = rng.choice([14, 15, 16])
        vals = sorted(rng.randint(start, start + bins * w - 1) for _ in range(n))
        k = rng.randrange(1, bins)
        edge = start + k * w
        if edge not in vals:
            vals[rng.randrange(n)] = edge                    # one value on an edge, so that the rule matters
            vals.sort()
        counts = [sum(start + i * w <= v < start + (i + 1) * w for v in vals) for i in range(bins)]
        if min(counts) == 0 or len(set(counts)) < 3:
            raise Degenerate
        upper = [sum(start + i * w < v <= start + (i + 1) * w for v in vals) for i in range(bins)]
        lead = f"Here are {what.format(n=n)}, in order: {', '.join(map(str, vals))}. A histogram is drawn with intervals of width {w} that start at {start}. Each interval includes its left end but not its right end. "
        if d == "easy":
            i = rng.choice([k, k - 1])
            a, b = start + i * w, start + (i + 1) * w
            if upper[i] == counts[i]:
                raise Degenerate
            return num(rng, lead + f"How tall is the bar from {a} to {b}, in {who}?", counts[i],
                       [(upper[i], f"That counts {b} and leaves out {a}. The left end of the interval is included."), (sum(a <= v <= b for v in vals), f"The value {b} belongs to the next interval."), (sum(a < v < b for v in vals), f"The value {a} belongs to this interval."), (counts[i] / n * 100, "That is a percent."), (sum(counts[:i + 1]), f"That counts every value below {b}."), (counts[i] + 2, "Count the values in the interval again."), (counts[i] + 1, "Count the values in the interval again.")],
                       f"The values from {a} up to, but not including, {b} are {listed(v for v in vals if a <= v < b)}: {counts[i]} of them.", fmt=lambda v: dec(float(v), 0), sub=sub, tags=tags)
        S = lambda v: ", ".join(map(str, v))
        rev = counts[::-1]
        even = [n // bins + (1 if i < n % bins else 0) for i in range(bins)]
        run = list(itertools.accumulate(counts))
        opts = [(S(upper), "That puts a value on an edge into the interval on its left. Each interval includes its left end."), (S(rev), "That lists the bars from right to left."), (S(run), "Those are running totals. A bar shows only the values in its own interval."), (S(even), "The bars are not equally tall: count the values in each interval.")]
        return say(rng, lead + "What are the heights of the bars, from left to right?", S(counts), [o for o in opts if o[0] != S(counts)],
                   "Count the values in each interval: " + "; ".join(f"{start + i * w} to {start + (i + 1) * w}: {c}" for i, c in enumerate(counts)) + ".", sub=sub, tags=tags)
    half = w // 2
    small = [rng.randint(0, 7) for _ in range(8)]
    if min(small) > 0 or small.count(0) > 2 or small[0] == 0 or small[-1] == 0 or sum(small) < 20:
        raise Degenerate
    big = [small[2 * i] + small[2 * i + 1] for i in range(4)]
    if min(big) == 0 or len(set(big)) < 3:
        raise Degenerate
    n = sum(small)
    edges = [start + i * half for i in range(9)]
    fig = G.histogram(cap(what.format(n=n)), xl, f"Number of {who}", edges, small, y=(0, 8, 1))
    S = lambda v: ", ".join(dec(float(x), 1) for x in v)
    means = [F(b, 2) for b in big]
    tall = [max(small[2 * i], small[2 * i + 1]) for i in range(4)]
    odd = [small[2 * i] for i in range(4)]
    other = [small[0], small[1] + small[2], small[3] + small[4], small[5] + small[6] + small[7]]
    opts = [(S(means), "A bar of the new graph holds all the values of the two old ones: add the heights, do not average them."), (S(tall), "That keeps the taller bar of each pair. The new bar holds both."), (S(other), f"The new intervals start at {start}, so the first one joins the first two bars."), (S(odd), "That leaves out every second bar.")]
    return say(rng, f"The histogram shows {what.format(n=n)}, with intervals of width {half}. It is drawn again with intervals of width {w} that also start at {start}. What are the heights of the new bars, from left to right?", S(big), [o for o in opts if o[0] != S(big)],
               "Each new interval joins two old ones, so add the heights in pairs: " + "; ".join(f"{small[2 * i]} + {small[2 * i + 1]} = {big[i]}" for i in range(4)) + f". The gap that the narrow intervals show at {', '.join(f'{edges[i]} to {edges[i + 1]}' for i in range(8) if small[i] == 0)} disappears.", G.stimulus(fig), sub=sub, tags=tags + ["interval_width"], est=100)


# (what a dot is, caption, axis title)
DOT_SCENES = [("the number of hours that each of {n} volunteers worked in a week", "Hours worked in a week", "Hours"), ("the number of emails that {n} workers received in an hour", "Emails received in an hour", "Emails"),
              ("the ages of {n} children at a museum", "Ages of children at a museum", "Age (years)"), ("the number of miles that {n} runners ran last week", "Miles run last week", "Miles"), ("the number of points that a team scored in {n} quarters", "Points scored in a quarter", "Points")]


def _dots(rng, kind):
    """(data, facts) for a dot plot on 0 to 20 with one clear shape."""
    if kind == "clusters":
        a, b = rng.randint(2, 4), rng.randint(14, 17)
        left = [a + rng.choice([-1, 0, 0, 1, 1]) for _ in range(rng.randint(8, 10))]
        right = [b + rng.choice([-1, 0, 0, 1, 1]) for _ in range(rng.randint(8, 10))]
        return sorted(left + right), (a, b)
    if kind == "even":
        c = rng.randint(8, 12)
        half = [1, 1, 1, 2, 2, 3, 4]
        return sorted([c] * rng.choice([3, 5]) + [c - v for v in half] + [c + v for v in half]), (c,)
    base = [2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 6, 6, 7, 8]
    shift = rng.choice([-1, 0, 1])
    vals = [v + shift for v in rng.sample(base, 15)]
    far = rng.randint(15, 19)
    vals = sorted(vals) + [far]
    if kind == "left":
        vals = sorted(20 - v for v in vals)
        far = 20 - far
    return vals, (far,)


def describe_dots(rng, d):
    """Topic 1.6: shape, center, variability and unusual features of a distribution."""
    what, caption, xl = rng.choice(DOT_SCENES)
    kind = rng.choice(["clusters", "right", "left"] if d != "medium" else ["even", "right", "left"])
    vals, facts = _dots(rng, kind)
    if max(vals.count(v) for v in vals) > 6:
        raise Degenerate
    n = len(vals)
    fig = G.dot_plot(caption, xl, vals, (0, 20, 2))
    lead = f"The dot plot shows {what.format(n=n)}. "
    sub, tags = "shape", ["dot_plot", "describing"]
    med = _median(vals)
    M = dec(float(med), 1)
    if d == "easy":
        gaps = [(a, b) for a, b in zip(sorted(set(vals)), sorted(set(vals))[1:]) if b - a >= 4]
        if len(gaps) != 1:
            raise Degenerate
        a, b = gaps[0]
        T = lambda p, q: f"Between {p} and {q}"
        cols = sorted(set(vals))
        joined = [(p, q) for p, q in zip(cols, cols[2:]) if q - p <= 4 and (p, q) != (a, b) and not (p < b and q > a)]
        wrong = [(T(p, q), f"There are dots between {p} and {q}.") for p, q in joined]
        wrong.append((T(cols[0], cols[-1]), "That is the whole range of the data."))
        return say(rng, lead + "Where is there a gap in the distribution?", T(a, b), wrong, f"A gap is a stretch of values with no data. There are no dots between {a} and {b}.", G.stimulus(fig), sub=sub, tags=tags)
    if d == "medium":
        far = facts[0]
        mid = (vals[0] + vals[-1]) / 2
        shape = {"even": "Roughly symmetric", "right": "Skewed to the right", "left": "Skewed to the left"}
        feat = "no unusual values" if kind == "even" else f"one unusual value at {far}"
        O = lambda s, c, f: f"{s}, with a median of {dec(float(c), 1)} and {f}"
        wrong_shape = {"even": "right", "right": "left", "left": "right"}[kind]
        off = vals[-1] if kind == "even" else mid
        other_feat = f"one unusual value at {vals[-1]}" if kind == "even" else "no unusual values"
        return say(rng, lead + "Which describes the distribution?", O(shape[kind], med, feat),
                   [(O(shape[wrong_shape], med, feat), "Skewed means that one tail is longer: to the right if the long tail is toward the large values." if kind != "even" else "The two sides mirror each other, so neither tail is longer."),
                    (O(shape[kind], off, feat), f"Count the dots: with {n} values, half are at or below {M} and half at or above it." + (" That number is halfway along the axis from end to end." if kind != "even" else " That is the largest value.")),
                    (O(shape[kind if kind == "even" else "even"], med, other_feat), (f"{vals[-1]} is the largest value, but it is next to the others and no farther from the center than {vals[0]}." if kind == "even" else f"The value at {far} stands far from the rest, and it makes one tail long."))],
                   f"Shape: {shape[kind].lower()}. Center: the median is {M}. Unusual features: {'none' if kind == 'even' else f'the value at {far}, far from the rest'}.", G.stimulus(fig), sub=sub, tags=tags, est=90)
    if kind == "clusters":
        a, b = facts
        mean = F(sum(vals), n)
        lo = max(v for v in vals if v < 10)
        hi = min(v for v in vals if v > 10)
        return say(rng, lead + "Which description says the most about the distribution?", f"There are two clusters, one around {a} and one around {b}, with a gap from {lo} to {hi}",
                   [(f"The mean is about {dec(float(mean), 0)}, so a typical value is about {dec(float(mean), 0)}", f"No value lies near {dec(float(mean), 0)}. With two clusters, one number for the center hides the shape."),
                    (f"The values run from {vals[0]} to {vals[-1]}, so they are spread about evenly over the whole of that range", "The range is right, but the values are not spread evenly: there is a wide gap in the middle."),
                    (f"There is one peak around {a}, and the values around {b} are outliers", f"About half of the values are around {b}. A cluster that size is not a set of outliers.")],
                   "A description covers shape, center, variability and unusual features. Here the two clusters and the gap between them are what stands out.", G.stimulus(fig), sub=sub, tags=tags + ["clusters"], est=90)
    far = facts[0]
    side = kind
    return grid(rng, lead + "Which measures of center and variability describe a typical value and the spread best?", ["The median and the interquartile range", "The mean and the standard deviation"],
                [f"the distribution is skewed to the {side}, with an unusual value at {far}", "the distribution is roughly symmetric, with no gaps and no unusual values on either side"], ("The median and the interquartile range", f"the distribution is skewed to the {side}, with an unusual value at {far}"),
                lambda v, r: (f"The description fits, but the mean and the standard deviation are pulled by the value at {far}." if "skewed" in r else f"The measures are right for these data, but the distribution is not symmetric: look at the value at {far}." if "median" in v else f"The distribution is not symmetric: the value at {far} makes one tail long, and it pulls the mean and the standard deviation."),
                f"The long tail and the value at {far} pull the mean and the standard deviation. The median and the IQR are resistant.", G.stimulus(fig), sub=sub, tags=tags + ["resistant"], est=90)


TWO_SD = [("times, in minutes, that customers waited", "minutes"), ("weights, in ounces, of a crop of melons", "ounces"), ("scores of the students in a course", "points"), ("daily sales, in dollars, at a stand", "dollars")]


def two_outlier_rules(rng, d):
    """Topic 1.7: outliers by the 1.5 × IQR rule and by the 2 standard deviation rule."""
    what, unit = rng.choice(TWO_SD)
    sub, tags = "variability", ["outliers"]
    m, s = rng.randint(50, 90), rng.choice([4, 5, 6, 8])
    if d == "medium":
        z = [rng.choice([2.5, 3, -2.5, -3]), rng.choice([1.5, 1.75]), rng.choice([-1.5, -1.75]), rng.choice([1, -1])]
        vals = [m + k * s for k in z]
        N = lambda v: dec(v, 1)
        return say(rng, f"The {what} have a mean of {m} and a standard deviation of {s}. Suppose that a value more than 2 standard deviations from the mean is called an outlier. Which value is an outlier?", N(vals[0]),
                   [(N(v), f"{N(v)} is {dec(abs(k))} standard deviation{'s' if abs(k) != 1 else ''} from the mean, which is not more than 2.") for v, k in zip(vals[1:], z[1:])],
                   f"The limits are {m} − 2({s}) = {m - 2 * s} and {m} + 2({s}) = {m + 2 * s}. Only {N(vals[0])} is outside them.", sub=sub, tags=tags)
    q1 = m - rng.randint(2, 7)
    q3 = m + rng.randint(1, 7)
    iqr = q3 - q1
    f1, f2 = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    l1, l2 = m - 2 * s, m + 2 * s
    x = rng.choice([rng.randint(m + s, m + 4 * s), rng.randint(max(1, m - 4 * s), m - s)])
    want = rng.choice([(True, True), (True, False), (False, True), (False, False)])       # each rule and each verdict as often
    if (x < f1 or x > f2, x < l1 or x > l2) != want:
        raise Degenerate
    if min(abs(x - t) for t in (f1, f2, l1, l2)) < 1 or iqr < 4 or s < 0.55 * iqr:            # an SD that fits the quartiles
        raise Degenerate
    a, b = want
    O = {(True, True): "By both rules", (True, False): "By the 1.5 × IQR rule only", (False, True): "By the 2 standard deviation rule only", (False, False): "By neither rule"}
    fact = f"1.5 × IQR: the fences are {dec(f1)} and {dec(f2)}, and {x} is {'outside' if a else 'inside'} them. 2 standard deviations: the limits are {l1} and {l2}, and {x} is {'outside' if b else 'inside'} them."
    return say(rng, f"The table summarizes the {what}. One of the values is {x}. By which rule is it an outlier: more than 1.5 × IQR beyond a quartile, or more than 2 standard deviations from the mean?", O[a, b],
               [(O[k], f"The IQR rule {'marks' if a else 'does not mark'} {x}, and the 2 standard deviation rule {'marks' if b else 'does not mark'} it.") for k in O if k != (a, b)], fact,
               table("Summary", ["Mean", "SD", "Q1", "Q3"], [[str(m), str(s), str(q1), str(q3)]]), sub=sub, tags=tags, est=110)


BOX_SCENES = [("the delivery times of a restaurant", "Time (min)", "times"), ("the prices of the books in a store", "Price (dollars)", "prices"), ("the ages of the people at a concert", "Age (years)", "ages"), ("the lengths of the calls to an office", "Length (min)", "lengths"),
              ("the weights of the dogs at a clinic", "Weight (pounds)", "weights")]


def box_shape(rng, d):
    """Topic 1.8: boxplots with outliers, and what their shape says about the mean."""
    what, xl, name = rng.choice(BOX_SCENES)
    lo, hi = 0, 80
    sub, tags = "shape", ["box_plot"]
    way = rng.choice(["right", "left"])
    q1 = rng.choice([10, 15, 20])
    med, q3 = q1 + 5, q1 + 5 + rng.choice([10, 15])
    low, top = q1 - 5, q3 + rng.choice([10, 15])
    fence = q3 + 1.5 * (q3 - q1)
    outs = [v for v in range(int(fence) + 5 - int(fence) % 5, hi + 1, 5)]
    if top > fence or not outs:
        raise Degenerate
    out = rng.choice(outs[:3])
    five = [low, q1, med, q3, top]
    flip = lambda v: lo + hi - v
    if way == "left":
        five, out = sorted(flip(v) for v in five), flip(out)
    low, q1, med, q3, top = five
    fig = G.boxplot(cap(what), xl, [("", five, [out])], (lo, hi, 10))
    lead = f"The box plot summarizes {what}. "
    end, far = (top, "largest") if way == "right" else (low, "smallest")
    if d == "easy":
        return num(rng, lead + f"What is the {far} value that is not an outlier?", end,
                   [(out, "The circle marks an outlier."), (q3, "That is the third quartile, an end of the box."), (q1, "That is the first quartile, an end of the box."), (med, "That is the median."), (low if way == "right" else top, f"That is the other end of the plot.")],
                   f"The whiskers reach the most extreme values that are not outliers. The {'right' if way == 'right' else 'left'} whisker ends at {end}, and the circle at {out} is an outlier.", G.stimulus(fig), fmt=lambda v: dec(float(v), 0), step=5, sub="variability", tags=tags + ["outliers"])
    if d == "medium":
        more, less = ("greater", "less") if way == "right" else ("less", "greater")
        return grid(rng, lead + "How does the mean most likely compare with the median?", [f"The mean is {more} than the median", f"The mean is {less} than the median"],
                    [f"the tail and the outlier are on the side of the {'large' if way == 'right' else 'small'} values", "half of the values lie below the median and half of them lie above it"], (f"The mean is {more} than the median", f"the tail and the outlier are on the side of the {'large' if way == 'right' else 'small'} values"),
                    lambda v, r: ("The tail is on that side, and it pulls the mean toward itself, not away." if "tail" in r else "That is true of any distribution, so it cannot say where the mean lies. The long tail and the outlier can."), f"The distribution is skewed to the {way}. The mean is pulled toward the long tail and the outlier; the median is not.", G.stimulus(fig), sub=sub, tags=tags + ["mean_median"], est=90)
    # hard: from a list to the ends of the whiskers
    n = 11
    base = sorted(rng.sample(range(20, 45), n - 1))
    big = rng.randint(58, 80)
    data = base + [big]
    a, b = _quartiles(data)
    r = b - a
    f1, f2 = a - F(3, 2) * r, b + F(3, 2) * r
    if big <= f2 or data[-2] > f2 or data[0] < f1 or f1 < 1 or data[0] == f1 or (2 * f1).denominator > 1:
        raise Degenerate
    N = lambda v: dec(float(v), 2)
    O = lambda p, q: f"From {N(p)} to {N(q)}"
    return say(rng, f"Here are 11 {name}, in order: {', '.join(map(str, data))}. A box plot of them shows any outlier (by the 1.5 × IQR rule) as a separate mark. Between which two values do the whiskers run, from end to end?", O(data[0], data[-2]),
               [(O(data[0], big), f"{big} is above the fence at {N(f2)}, so it is marked separately and the whisker stops before it."), (O(f1, f2), "Those are the fences. A whisker ends at a value in the data, not at the fence."), (O(a, b), "Those are the quartiles, the ends of the box.")],
               f"Q1 = {N(a)} and Q3 = {N(b)}, so the fences are {N(f1)} and {N(f2)}. Only {big} is outside them. The whiskers end at the most extreme values that are not outliers, {data[0]} and {data[-2]}.", sub="variability", tags=tags + ["outliers"], est=120)


GROUPS2 = [("Morning", "Evening", "waiting times, in minutes, at a bank", "times"), ("Brand A", "Brand B", "lifetimes, in hours, of two brands of battery", "lifetimes"), ("Team 1", "Team 2", "scores of two teams", "scores"), ("Route 1", "Route 2", "travel times, in minutes, on two routes to work", "times")]


def compare_stems(rng, d):
    """Topic 1.9: compare two distributions in a back-to-back stem-and-leaf plot."""
    g1, g2, what, name = rng.choice(GROUPS2)
    n = 11
    a = sorted(min(69, max(20, round(rng.gauss(rng.choice([33, 45, 55]), rng.choice([4, 10]))))) for _ in range(n))
    b = sorted(min(69, max(20, round(rng.gauss(rng.choice([33, 45, 55]), rng.choice([4, 10]))))) for _ in range(n))
    stems = range(min(a[0], b[0]) // 10, max(a[-1], b[-1]) // 10 + 1)
    if any(sum(v // 10 == s for v in x) > 7 for x in (a, b) for s in stems) or len(stems) < 3:
        raise Degenerate
    L = lambda v, s, back: " ".join(sorted((str(x % 10) for x in v if x // 10 == s), reverse=back)) or "–"
    ex = rng.choice([v for v in b if v % 10 != 4] or [None])
    if ex is None:                                          # the key shows two different leaves
        raise Degenerate
    wide = max(sum(v // 10 == s for v in a) for s in stems)
    back = lambda s: "\u2007 " * (wide - max(1, sum(v // 10 == s for v in a))) + L(a, s, True)      # the leaves stand against the stem
    stim = table(f"Back-to-back stemplot of {what}. Key: 4 | {ex // 10} | {ex % 10} stands for {ex // 10}4 in {g1} and {ex} in {g2}.", [g1, "Stem", g2], [[back(s), str(s), L(b, s, False)] for s in stems])
    ma, mb = _median(a), _median(b)
    (a1, a3), (b1, b3) = _quartiles(a), _quartiles(b)
    ia, ib = a3 - a1, b3 - b1
    ra, rb = a[-1] - a[0], b[-1] - b[0]
    sub, tags = "comparing_groups", ["stemplot", "comparing"]
    if d == "easy":
        cut = 10 * rng.choice(list(stems)[1:])
        x, y = sum(v >= cut for v in a), sum(v >= cut for v in b)
        if x == y or 0 in (x, y):
            raise Degenerate
        return num(rng, f"The back-to-back stem-and-leaf plot shows the {what}, {n} in each group. How many of the {name} for {g1} are {cut} or more?", x,
                   [(y, f"That is the number for {g2}, on the right."), (x + y, "That counts both groups."), (n - x, f"That is the number below {cut}."), (sum(v // 10 == cut // 10 for v in a), f"That is only the row with stem {cut // 10}."), (sum(v >= cut + 10 for v in a), f"The row with stem {cut // 10} counts too."), (x + 1, "Count the leaves again."), (n, "That is the size of the group.")],
                   f"The leaves for {g1} are to the left of the stems. In the rows with stems {cut // 10} and up there {'is' if x == 1 else 'are'} {x}.", stim, fmt=lambda v: str(int(v)), sub=sub, tags=tags)
    spread_a, spread_b = statistics.stdev(a), statistics.stdev(b)
    if ma == mb or abs(ia - ib) < 3 or ra == rb or not (ia > ib) == (ra > rb) == (spread_a > spread_b):        # every measure of spread agrees
        raise Degenerate
    hi, lo = (g1, g2) if ma > mb else (g2, g1)
    wide, thin = (g1, g2) if ia > ib else (g2, g1)
    N = lambda v: dec(float(v), 1)
    if d == "medium":
        diff = abs(ma - mb)
        return num(rng, f"The back-to-back stem-and-leaf plot shows the {what}, {n} in each group. How much greater is the median for {hi} than the median for {lo}?", diff,
                   [(abs(F(sum(a), n) - F(sum(b), n)), "That is the difference between the means."), (abs(a[-1] - b[-1]), "That compares the largest values."), (abs(a[0] - b[0]), "That compares the smallest values."), (max(ma, mb), f"That is the median for {hi}. Subtract the median for {lo}."), (abs(a3 - b3), "That compares the third quartiles."), (diff + 2, f"With {n} values, the median is the 6th in order. Count again."), (diff + 5, f"With {n} values, the median is the 6th in order. Count again."), (diff - 1 if diff > 1 else diff + 3, f"With {n} values, the median is the 6th in order. Count again.")],
                   f"With {n} values, the median is the 6th in order: {N(ma)} for {g1} and {N(mb)} for {g2}. The difference is {N(diff)}.", stim, fmt=N, lo=0, sub=sub, tags=tags)
    O = lambda c, v: f"The median is greater for {c}, and the {name} vary more for {v}."
    notes = f"The medians are {N(ma)} for {g1} and {N(mb)} for {g2}. The interquartile ranges are {N(ia)} and {N(ib)}, and the ranges {ra} and {rb}."
    return say(rng, f"The back-to-back stem-and-leaf plot shows the {what}, {n} in each group. Which statement compares the two groups correctly?", O(hi, wide),
               [(O(lo, wide), f"The variability is right, but the medians are {N(ma)} for {g1} and {N(mb)} for {g2}."), (O(hi, thin), f"The centers are right, but the IQRs are {N(ia)} for {g1} and {N(ib)} for {g2}."), (O(lo, thin), "Both parts are the wrong way around. Find the median and the IQR of each group.")],
               notes, stim, sub=sub, tags=tags, est=110)


# (scene, units, one unit, explanatory variable, response variable, a fact kept the same or recorded, factor levels or None)
STUDIES = [
    ("A gardener has 60 pots with one bean plant each. Chance decides which plants get plain water, which get weak plant food and which get strong plant food. All the pots stand in the same greenhouse. After a month each plant is weighed.", "a pot with one bean plant", "the strength of the plant food", "the weight of the plant after a month", "the greenhouse where the pots stand"),
    ("A swim club has 40 volunteers. Chance decides which of them warm up for 5 minutes and which for 15 minutes. All use the same pool. Then each swims 100 yards and is timed.", "a volunteer swimmer", "the length of the warm-up", "the time for 100 yards", "the pool that the swimmers use"),
    ("A baker makes 48 loaves from the same flour. Chance decides which loaves are baked at 350°F, 375°F or 400°F. The height of each loaf is then measured.", "a loaf", "the oven temperature", "the height of the loaf", "the kind of flour"),
    ("A phone company sends bills to 900 customers. Chance decides who gets a reminder by text, who gets one by email and who gets none. The company records whether each customer pays on time.", "a customer", "the kind of reminder", "whether the bill is paid on time", "the month of the bill"),
    ("A trainer works with 36 dogs of one breed. Chance decides which dogs learn a command with food rewards and which with praise. The number of sessions each dog needs is recorded.", "a dog", "the kind of reward", "the number of sessions needed", "the breed of the dogs"),
    ("A school has 24 sections of one math course. Chance decides which sections hand in homework on paper and which hand it in online. The mean test score of each section is recorded.", "a section of the course", "the way homework is handed in", "the mean test score of the section", "the course that is taught"),
]
FACTORS = [("light: low, medium or high", "water: once or twice a day", "seedlings"), ("oven temperature: 350°F or 400°F", "baking time: 20, 25, 30 or 35 minutes", "cakes"), ("dose: 10, 20 or 30 milligrams", "time of day: morning, noon or night", "volunteers"), ("sole: soft or firm", "track: grass, clay or rubber", "runners"), ("price: $5, $6, $7 or $8", "package: red, blue or green", "test shoppers")]


def design_parts(rng, d):
    """Topic 1.10: experimental units, explanatory and response variables, treatments."""
    sub, tags = "study_design", ["experiment"]
    if d == "hard":
        f1, f2, units = rng.choice(FACTORS)
        count = lambda f: len(f.split(": ")[1].replace(" or ", ", ").split(", "))
        a, b = count(f1), count(f2)
        if "once or twice" in f2:
            b = 2
        t = a * b
        per = rng.choice([5, 8, 10, 12, 15])
        n = t * per
        return num(rng, f"An experiment with {n} {units} has two explanatory variables. The first is {f1}. The second is {f2}. Every combination is used, and the {units} are divided equally among the treatments by chance. How many {units} get each treatment?", per,
                   [(F(n, a + b), f"There are {a} × {b} = {t} combinations, not {a} + {b}."), (F(n, a), f"That is the number for each value of the first variable. Each of these groups is divided again by the second."), (F(n, b), "That is the number for each value of the second variable. Each of these groups is divided again by the first."), (F(n, 2), "There are two explanatory variables, but each has several values."), (t, "That is the number of treatments."), (per + 2, f"Divide {n} by the number of combinations, {t}.")],
                   f"A treatment is a combination of one value of each variable: {a} × {b} = {t} treatments. {n} ÷ {t} = {per}.", fmt=lambda v: dec(float(v), 1), sub=sub, tags=tags + ["treatments"])
    scene, one, x, y, same = rng.choice(STUDIES)
    kinds = {"the experimental unit": (one, "The experimental unit is what a treatment is assigned to."), "the explanatory variable": (x, "The explanatory variable is the one whose values are assigned."), "the response variable": (y, "The response variable is measured after the treatment.")}
    k = rng.choice(["the response variable", "the explanatory variable"] if d == "easy" else ["the experimental unit", "the explanatory variable", "the response variable"])
    notes = {one: "That is an experimental unit: a treatment is assigned to it.", x: "That is the explanatory variable: chance decided which value each unit got.", y: "That is the response variable: it is measured at the end.", same: "That is kept the same for every unit. It is neither assigned nor measured as a result."}
    right = kinds[k][0]
    if d == "easy":
        return say(rng, f"{scene} What is {k}?", cap(right), [(cap(o), notes[o]) for o in (one, x, y, same) if o != right], kinds[k][1] + f" Here it is {right}.", sub=sub, tags=tags)
    pairs = [(a_, b_) for a_ in (one, x, y, same) for b_ in (one, x, y, same) if a_ != b_]
    if k == "the experimental unit":
        ask_ = "Which pair names the experimental unit and the response variable, in that order?"
        good = (one, y)
        wrong = [(x, y), (one, x), (y, one)]
        note = {(x, y): "The first is the explanatory variable, not the unit.", (one, x): "The second is the explanatory variable, not the response.", (y, one): "Those are in the wrong order."}
    else:
        ask_ = "Which pair names the explanatory variable and the response variable, in that order?"
        good = (x, y)
        wrong = [(y, x), (x, same), (same, y)]
        note = {(y, x): "Those are in the wrong order.", (x, same): "The second is kept the same for every unit, so it is not a response.", (same, y): "The first is kept the same for every unit, so it cannot explain a difference."}
    P = lambda p: f"{cap(p[0])}; {p[1]}"
    return say(rng, f"{scene} {ask_}", P(good), [(P(w), note[w]) for w in wrong], f"Chance assigned {x} to each unit ({one}), and {y} was measured afterward.", sub=sub, tags=tags)


# (scene, what is estimated, direction, reason, a reason that points the other way, note)
WAYS = [
    ("A magazine about cooking asks its readers how many meals a week they cook at home. 3,000 readers reply.", "the mean number of meals that all adults in the country cook at home", "too high", "readers of a cooking magazine probably cook more than other adults", "readers of a cooking magazine probably cook less than other adults", "The people reached are not like adults in general."),
    ("Students are asked in a face-to-face interview with the principal how many times they were late this month.", "the mean number of times that students were late", "too low", "students may give a smaller number to avoid looking bad", "students may give a larger number to avoid looking bad", "Answers that are not private tend toward what sounds good."),
    ("To learn how many hours a week students study, a teacher asks 40 students who are in the library on a Saturday morning.", "the mean number of hours that all the students at the school study", "too high", "students who come in on a Saturday probably study more than others", "students who come in on a Saturday probably study less than others", "The students who were easy to find are not like the rest on the very thing asked."),
    ("A theater mails a survey to 1,000 random ticket buyers. The 90 who answer include most of those who wrote complaints.", "the proportion of ticket buyers who were unhappy", "too high", "unhappy buyers were more likely to send the survey back", "unhappy buyers were less likely to send the survey back", "Only 9% replied, and those who replied differ from the rest on the very thing asked."),
    ("A town counts the cars on Main Street from 7 to 9 a.m. on school days to find how many use it in a typical hour of the week.", "the mean number of cars in an hour, day and night, all week", "too high", "many people drive to work or to school at those hours", "few people drive to work or to school at those hours", "The hours chosen are not like the other hours of the week."),
    ("A gym asks everyone who renews a membership whether the gym is worth its price.", "the proportion of all who joined last year who think it was worth its price", "too high", "those who thought it was not worth the price have left", "those who thought it was worth the price have left", "People who did not renew never get the question."),
    ("A scale at a packing plant shows 2 ounces less than the true weight. Fifty random boxes are weighed on it.", "the mean weight of the boxes", "too low", "every weight that is recorded is less than the true one", "every weight that is recorded is more than the true one", "The boxes are a random sample, but each measurement is off in the same direction."),
    ("A website for a new phone asks visitors who own one to rate it, and shows the ratings of the 500 people who chose to answer. The page is headed “Tell the world why you love it!”", "the mean rating of all owners", "too high", "the heading invites people who are pleased with the phone", "the heading invites people who are disappointed with the phone", "Those who answer chose to, and the wording pushes them one way."),
    ("A survey asks, “Do you agree that every child deserves safe playgrounds, and so taxes should rise slightly?”", "the proportion who favor higher taxes for playgrounds", "too high", "the question gives a reason to say yes before it asks", "the question gives a reason to say no before it asks", "The wording leads people toward one answer."),
    ("To study how long light bulbs last, a store asks customers to bring back any bulb that burned out within a month and records how many hours each one lasted.", "the mean lifetime of the store's bulbs", "too low", "bulbs that last a long time are never brought back", "bulbs that fail early are never brought back", "Only the short lifetimes get into the data."),
]


def bias_way(rng, d):
    """Topic 1.12: which way a flaw in collecting data pushes the estimate."""
    scene, est, way, good, bad, note = rng.choice(WAYS)
    other = "too low" if way == "too high" else "too high"
    V = {w: f"It is likely to be {w}" for w in (way, other)}
    def notes(v, r):
        if r == good:
            return f"The reason is right, but it pushes the estimate the other way. {note}"
        return f"The direction is right, but this reason would push the estimate the other way. {note}" if way in v else f"This is not what happened here, so the conclusion does not follow. {note}"
    return grid(rng, f"{scene} The results are used to estimate {est}. How is the estimate likely to differ from the truth?", list(V.values()), [good, bad], (V[way], good), notes,
                f"{note} The estimate is probably {way}.", sub="bias", tags=["bias"], est=80)


# (scene, a change that helps, why; three that do not, with notes)
FIXES = [
    ("A city wants to know what share of its adults use the library. A worker asks 200 people who are leaving the library.", "Ask 200 adults chosen at random from a list of all the city's adults", "Then people who never go to the library can be chosen as well.",
     [("Ask 2,000 people who are leaving the library", "A larger sample of library users still leaves out everyone who does not go."), ("Ask 200 people leaving the library, chosen at random", "The choice is random, but only from people who use the library."), ("Ask the same question at the library on several different days", "Every day the people there are library users.")]),
    ("A company emails a survey about working hours to 500 employees chosen at random. Only 60 reply, and a manager thinks that the busiest ones did not.", "Remind those who did not reply, and give them paid time to answer", "The trouble is that chosen people did not answer. Getting their answers is the remedy.",
     [("Email the survey to 500 more employees and add their replies to the first 60", "The busiest of those will not reply either."), ("Report the 60 replies together with a 95% confidence interval", "A margin of error allows for chance, not for who failed to reply."), ("Choose the 60 replies again at random from the ones that came in", "The replies that are missing would still be missing.")]),
    ("A survey asks students, “Don't you agree that the new schedule wastes time?” It goes to a random sample, and nearly everyone answers.", "Ask, “Do you prefer the new schedule or the old one?”", "The sample is sound. The wording pushes students toward one answer, so the wording must change.",
     [("Send the same question to every student at the school", "Everyone would then get the same leading question."), ("Divide the students by grade and take a random sample in each", "The sample was not the problem."), ("Add a line that asks students to answer honestly", "The question still names the answer that is wanted.")]),
    ("A radio show asks listeners to call and say whether they support a new tax. Of 900 callers, 80% are against it.", "Call people chosen at random from all the residents, and keep trying those who do not answer", "Listeners who choose to call differ from residents in general. Random selection takes that choice away.",
     [("Leave the line open for a week, so that more listeners can call", "The callers would still choose themselves."), ("Count only one call from each phone number", "That stops repeats, but the callers still choose themselves."), ("Ask callers for their age and report each age group separately", "Within each age group the callers still choose themselves.")]),
    ("To estimate how many hours a night teenagers sleep, a researcher asks a random sample of 300 teenagers to guess how long they slept each night last month.", "Have the same teenagers wear a device that records sleep for a month", "The sample is random. The answers are poor because people cannot recall a month of nights, so the measurement must change.",
     [("Ask a random sample of 3,000 teenagers for their guesses", "More guesses do not make the guesses accurate."), ("Take the sample separately at each of several schools", "The sample was not the problem."), ("Ask parents to guess how long their teenagers slept", "Parents would have to guess as well.")]),
    ("A researcher studies the prices of homes in a county with a list of the homes for sale at one agency, which sells mostly large houses. She takes a random sample from that list.", "Take the sample from the county's records of every home", "The list leaves out part of the population. A better list is needed, not a better choice from this one.",
     [("Take a larger random sample from the agency's list", "The other homes would still have no chance."), ("Use every home on the agency's list", "The other homes in the county would still be missing."), ("Use the median price and not the mean", "The median of an unrepresentative sample is off as well.")]),
]


def bias_fix(rng, d):
    """Topic 1.12: which change removes a source of bias."""
    scene, good, why, wrong = rng.choice(FIXES)
    return say(rng, f"{scene} Which change would do the most to reduce the bias?", good, wrong, why, sub="bias", tags=["bias", "remedy"], est=80)


# =========================================================================== Unit 2

# (the first variable, its groups, the second variable, its categories, the things)
TWO_VARS = [("grade", ("Grade 9", "Grade 12"), "way of getting to school", ("Bus", "Car", "Walk"), "students"), ("age", ("Under 40", "40 and over"), "way of reading the news", ("Print", "Phone", "Computer"), "readers"),
            ("place", ("City", "Country"), "pet", ("Dog", "Cat", "None"), "households"), ("shift", ("Day", "Night"), "result of delivery", ("On time", "Late", "Lost"), "orders"),
            ("kind of plan", ("Monthly", "Yearly"), "rating", ("Good", "Fair", "Poor"), "members")]
_FILLS = ({"fill": "accent", "solid": True}, {"fill": "accent", "hatch": True}, {"fill": "surface"})
_LOOKS = ("solid", "striped", "unshaded")


def strips(caption, groups, cats, shares, widths=None):
    """Segmented bars, or a mosaic plot when ``widths`` (percents that add to 100) are given.
    ``shares[g]`` holds the percents of the categories in group g, from the bottom up."""
    x0, x1, top, high = 44.0, 292.0, 8.0, 150.0
    els, said = [], []
    for t in range(0, 101, 20):
        y = top + high * (1 - t / 100)
        els.append(G.segment((x0 - 4, y), (x1, y), stroke="muted"))
        els.append(G.text(x0 - 8, y, f"{t}%", anchor="end", size="s", weight="normal"))
    span, gap = x1 - x0, 2.0 if widths else 40.0
    room = span - gap * (len(groups) - 1) - (0 if widths else 40)
    x = x0 + (2 if widths else 20)
    room -= 2 if widths else 0
    for g, name in enumerate(groups):
        w = room * (widths[g] / 100 if widths else 1 / len(groups))
        base = 0
        for c, s in enumerate(shares[g]):
            els.append(G.rect(round(x, 1), round(top + high * (1 - (base + s) / 100), 1), round(w, 1), round(high * s / 100, 1), stroke="ink", **_FILLS[c]))
            base += s
        els.append(G.text(round(x + w / 2, 1), top + high + 14, name + (f" {widths[g]}%" if widths else ""), size="s"))
        said.append(f"{name}" + (f" ({widths[g]}% of all, shown by the width of its column)" if widths else "") + ": " + ", ".join(f"{cat} {s}%" for cat, s in zip(cats, shares[g])))
        x += w + gap
    y = top + high + 34
    x = x0
    for c, cat in enumerate(cats):
        els.append(G.rect(round(x, 1), y - 6, 14, 12, stroke="ink", **_FILLS[c]))
        els.append(G.text(round(x + 19, 1), y, cat, anchor="start", size="s", weight="normal"))
        x += 19 + G.text_width(cat, 10.5) + 16
    kind = "a mosaic plot: the columns together make up all the units" if widths else "a segmented bar chart: each bar adds to 100%"
    alt = "; ".join(said) + f". These are the parts of {kind}. From the bottom up, the parts are " + listed(f"{cat} ({look})" for cat, look in zip(cats, _LOOKS)) + "."
    return G.diagram(els, alt=alt, height=y + 12, caption=caption)


def _splits(rng):
    a = rng.choice([(50, 30, 20), (40, 40, 20), (60, 30, 10), (30, 50, 20), (20, 30, 50), (40, 20, 40), (70, 20, 10), (30, 40, 30), (50, 10, 40)])
    return list(a)


def two_way_graph(rng, d):
    """Topic 2.1: segmented bar charts and mosaic plots of two categorical variables."""
    v1, groups, v2, cats, things = rng.choice(TWO_VARS)
    a, b = _splits(rng), _splits(rng)
    sub, tags = "two_categorical", ["association"]
    if d == "easy":
        if a == b:
            raise Degenerate
        fig = strips(f"{cap(v2)} by {v1}", groups, cats, [a, b])
        g, c = rng.randrange(2), rng.choice([1, 1, 2])
        s = (a, b)[g]
        if len({s[c], (a, b)[1 - g][c], sum(s[:c + 1]), s[0]}) < 4 and c == 1:
            raise Degenerate
        return num(rng, f"The segmented bar chart shows how the {things} in each of two groups are divided by {v2}. What percent of the {things} in the group “{groups[g]}” are in the category “{cats[c]}”?", s[c],
                   [(sum(s[:c + 1]), f"That is where the part for “{cats[c]}” ends. Subtract where it begins, {sum(s[:c])}%."), ((a, b)[1 - g][c], f"That is the percent for “{groups[1 - g]}”."), (sum(s[:c]), f"That is where the part for “{cats[c]}” begins. Subtract it from where the part ends."), (s[0], f"That is the percent for “{cats[0]}”."), *([(s[1], f"That is the percent for “{cats[1]}”.")] if c == 2 else []), (100 - s[c], f"That is the percent in the other categories."), (s[2], f"That is the percent for “{cats[2]}”.")],
                   f"The part for “{cats[c]}” runs from {sum(s[:c])}% to {sum(s[:c + 1])}%, so it is {s[c]}% of the bar.", G.stimulus(fig), fmt=lambda v: f"{round(v)}%", lo=1, hi=99, step=10, sub=sub, tags=tags + ["segmented_bars"])
    if d == "medium":
        linked = rng.random() < 0.5
        if not linked:
            b = list(a)
        elif max(abs(p - q) for p, q in zip(a, b)) < 20:
            raise Degenerate
        n1, n2 = rng.choice([(120, 200), (150, 90), (300, 180), (80, 140)])
        fig = strips(f"{cap(v2)} by {v1} ({n1} and {n2} {things})", groups, cats, [a, b])
        yes, no = f"There is an association between {v1} and {v2}", f"There is no association between {v1} and {v2}"
        same, differ = "each category takes up the same share of both bars", "the categories take up different shares of the two bars"
        tall, uneven = "both bars have the same total height", "each bar is divided into parts of different sizes"
        fact = "; ".join(f"{cat} {p}% and {q}%" for cat, p, q in zip(cats, a, b))
        opts = {f"{yes}, because {differ}.": f"They do not: {fact}.", f"{no}, because {same}.": f"They do not: {fact}.",
                f"{no}, because {tall}.": "Every bar in a segmented bar chart adds to 100%, whatever the data. Compare the parts.", f"{yes}, because {uneven}.": "That says only that some categories are more common than others. Compare the two bars with each other."}
        key = f"{yes}, because {differ}." if linked else f"{no}, because {same}."
        return say(rng, f"The segmented bar chart shows {things} in two groups, divided by {v2}. What does the graph show about these {things}?", key, [(o, n) for o, n in opts.items() if o != key],
                   f"Two variables are associated if the shares differ from group to group. Here they are {fact}.", G.stimulus(fig), sub=sub, tags=tags + ["segmented_bars"], est=90)
    w = rng.choice([20, 30, 40, 60, 70, 80])
    fig = strips(f"{cap(v2)} by {v1}: a mosaic plot", groups, cats, [a, b], [w, 100 - w])
    c, g = rng.randrange(3), rng.randrange(2)
    W, S = (w, 100 - w), (a, b)
    joint = [F(W[k] * S[k][c], 10000) for k in range(2)]
    P = lambda v: dec(float(v), 2)
    lead = f"The mosaic plot shows {v1} and {v2} for a sample of {things}. The width of a column is the share of the {things} in that group, and the height of a part is a share of its column. "
    if a[c] == b[c]:
        raise Degenerate
    if rng.random() < 0.5:
        return num(rng, lead + f"What proportion of all the {things} are in the group “{groups[g]}” and in the category “{cats[c]}”?", joint[g],
                   [(F(S[g][c], 100), f"That is the share of the column “{groups[g]}” only. Multiply by the width of the column."), (F(W[g], 100), "That is the width of the column, the share of the whole group."), (sum(joint), f"That is the share of all {things} in the category “{cats[c]}”, in either group."), (joint[1 - g], f"That is the share for the group “{groups[1 - g]}”."), (joint[g] / sum(joint), f"That is the share of those in the category “{cats[c]}”, not of all."), (F(W[g] + S[g][c], 200), "Multiply the two shares; do not average them.")],
                   f"The column is {dec(W[g] / 100)} of all, and the part is {dec(S[g][c] / 100)} of the column: {dec(W[g] / 100)} × {dec(S[g][c] / 100)} = {P(joint[g])}.", G.stimulus(fig), fmt=P, lo=0.001, hi=0.999, sub=sub, tags=tags + ["mosaic_plot"], est=100)
    big = 0 if joint[0] > joint[1] else 1
    tall = 0 if a[c] > b[c] else 1
    if big == tall or joint[0] == joint[1]:
        raise Degenerate
    O = lambda x, y: f"A greater share of the group “{groups[x]}” is in the category “{cats[c]}”, but more of all the {things} in that category are from “{groups[y]}”."
    return say(rng, lead + "Which statement does the plot support?", O(tall, big),
               [(O(big, tall), f"The part for “{cats[c]}” is taller in the column “{groups[tall]}”, and its area is greater in the column “{groups[big]}”."), (f"A greater share of the group “{groups[big]}” is in the category “{cats[c]}”, and more of all the {things} in that category are from “{groups[big]}”.", f"The area is greater there, but the share of the group is the height: {S[big][c]}% against {S[tall][c]}%."),
                (f"A greater share of the group “{groups[tall]}” is in the category “{cats[c]}”, and more of all the {things} in that category are from “{groups[tall]}”.", f"The height is greater there, but the number is the area: {P(joint[tall])} of all against {P(joint[big])}.")],
               f"Height shows the share of a group: {S[tall][c]}% against {S[big][c]}%. Area shows the share of all: {dec(W[big] / 100)} × {dec(S[big][c] / 100)} = {P(joint[big])} against {dec(W[tall] / 100)} × {dec(S[tall][c] / 100)} = {P(joint[tall])}.", G.stimulus(fig), sub=sub, tags=tags + ["mosaic_plot"], est=120)


# (chance process, the event in one trial, percent)
CHANCE = [("A basketball player makes {p}% of her three-point shots.", "a made shot", "a missed shot"), ("In a city, {p}% of adults have a library card.", "an adult with a card", "an adult without one"), ("A machine seals {p}% of its bags badly.", "a badly sealed bag", "a well sealed bag"), ("A seed company says that {p}% of its seeds fail to sprout.", "a seed that fails", "a seed that sprouts")]


def simulate(rng, d):
    """Topic 2.3: estimate probabilities with a simulation; the law of large numbers."""
    sub, tags = "simulation", ["simulation"]
    if d == "easy":
        m, runs = rng.choice([4, 5, 6]), rng.choice([50, 100, 200])
        p = rng.choice([0.3, 0.4, 0.5, 0.6])
        res = [sum(rng.random() < p for _ in range(m)) for _ in range(runs)]
        cells = [res.count(k) for k in range(m + 1)]
        k = rng.randrange(1, m)
        up = sum(cells[k:])
        if min(cells[k], cells[k - 1]) == 0:
            raise Degenerate
        scene, things, name = rng.choice([("A basketball player makes {p}% of her three-point shots.", "shots", "made shots"), ("A spinner lands on red {p}% of the time.", "spins", "reds"), ("A traffic light is green {p}% of the times that a driver reaches it.", "trips", "green lights")])
        stim = table(f"Results of {runs} simulated sets of {m} {things}", [cap(name), "Sets"], [[str(i), str(c)] for i, c in enumerate(cells)])
        return num(rng, f"{scene.format(p=dec(100 * p, 0))} A computer simulates {runs} sets of {m} {things}. The table shows how many sets had each number of {name}. What is the estimated probability of at least {k} {name if k > 1 else name[:-1]} in {m} {things}?", F(up, runs),
                   [(F(cells[k], runs), f"That counts only the sets with exactly {k}. “At least {k}” includes the larger numbers."), (F(up - cells[k], runs), f"“At least {k}” includes {k} itself."), (1 - F(up, runs), f"That is the share of the sets with fewer than {k}."), (F(sum(cells[:k + 1]), runs), f"That is the share of the sets with at most {k}."), (F(k, m), f"That is one result, {k} out of {m}, not how often such results came up.")],
                   f"The sets with {k} or more number " + " + ".join(str(c) for c in cells[k:]) + (f" = {up}" if len(cells[k:]) > 1 else "") + f", so the estimate is {up}/{runs} = {p3(F(up, runs))}.", stim, fmt=p3, lo=0.001, hi=0.999, sub=sub, tags=tags)
    if d == "medium":
        scene, hit, miss = rng.choice(CHANCE)
        if rng.random() < 0.5:
            t = rng.choice([1, 2, 3, 4, 6, 7])
            p = 10 * t
            span = lambda a, b: f"{a}" if a == b else f"{a} and {b}" if b == a + 1 else f"{a} to {b}"
            O = lambda a, b, c, e, tail="": f"Let {span(a, b)} stand for {hit} and {span(c, e)} for {miss}{tail}"
            right = O(0, t - 1, t, 9)
            wrong = [(O(0, t, t + 1, 9), f"That gives {t + 1} of the 10 digits to {hit}: a probability of {dec((t + 1) / 10)}, not {dec(t / 10)}."), (O(1, t, t + 1, 9, ", and skip 0"), f"With 0 skipped there are 9 digits, and {t}/9 is {p3(F(t, 9))}, not {dec(t / 10)}."), (f"Let even digits stand for {hit} and odd digits for {miss}", f"That gives a probability of 0.5, not {dec(t / 10)}.")]
            q = f"How can one digit from 0 to 9, chosen at random by a computer, stand for one trial?"
            why = f"{t} of the 10 equally likely digits must stand for {hit}, because {t}/10 = {p}%."
        else:
            p = rng.choice([5, 12, 15, 24, 35, 45, 65, 85])
            two = lambda v: f"{v:02d}"
            O = lambda a, b, c, e, tail="": f"Let {two(a)} to {two(b)} stand for {hit} and {two(c)} to {two(e)} for {miss}{tail}"
            right = O(0, p - 1, p, 99)
            wrong = [(O(0, p, p + 1, 99), f"From 00 to {two(p)} there are {p + 1} numbers, not {p}."), (O(1, p, p + 1, 99, ", and skip 00"), f"With 00 skipped there are 99 numbers, and {p}/99 is not exactly {p}%."), (O(0, 99 - p, 100 - p, 99), f"That gives {100 - p} of the 100 numbers to {hit}.")]
            q = "How can a two-digit number from 00 to 99, chosen at random by a computer, stand for one trial?"
            why = f"There are 100 equally likely numbers from 00 to 99, and {p} of them, 00 to {two(p - 1)}, must stand for {hit}."
        return say(rng, f"{scene.format(p=p)} A student plans a simulation. {q}", right, wrong, why, sub=sub, tags=tags + ["random_digits"], est=80)
    small, large = rng.choice([(10, 100), (20, 200), (10, 1000), (25, 400), (15, 300)])
    kind = rng.choice(["coin", "die", "spinner"])
    lead, what, near, tight, far = {"coin": ("A fair coin is tossed", "heads", 50, "between 45% and 55%", "more than 60%"), "die": ("A fair die is rolled", "even", 50, "between 45% and 55%", "more than 65%"),
                                    "spinner": ("A spinner that is one fifth red is spun", "red", 20, "between 15% and 25%", "more than 35%")}[kind]
    unit = {"coin": "tosses", "die": "rolls", "spinner": "spins"}[kind]
    if rng.random() < 0.25:
        run = rng.randint(5, 8)
        q = {"coin": f"A fair coin has just landed heads {run} times in a row.", "die": f"A fair die has shown an odd number {run} times in a row.", "spinner": f"A spinner that is one fifth red has not landed on red for the last {run + 8} spins."}[kind]
        nxt = {"coin": "tails on the next toss", "die": "an even number on the next roll", "spinner": "red on the next spin"}[kind]
        pr = {"coin": "1/2", "die": "1/2", "spinner": "1/5"}[kind]
        return say(rng, f"{q} A student says, “By the law of large numbers, the probability of {nxt} is now greater than {pr}.” What is wrong with this claim?", f"The trials are independent, so the probability is still {pr}; the law is about proportions over many trials",
                   [(f"The law works only after 100 trials, so the probability of {nxt} will rise later", "No number of trials changes the probability of a single trial."), (f"The results so far show that the probability is less than {pr}, not greater", f"The {kind} is known to be {'fair' if kind != 'spinner' else 'one fifth red'}. A run like this happens by chance."), ("The law says that every long run must be followed by an equal run the other way", "The law promises nothing about the next few trials. The proportion settles because later trials outnumber the run.")],
                   "Independent trials have no memory. The proportion of successes approaches the probability over many trials, because a run at the start matters less and less.", sub=sub, tags=tags + ["law_of_large_numbers"], est=90)
    wide = rng.random() < 0.5
    ev = far if wide else tight
    first, second = (small, large) if wide else (large, small)
    return grid(rng, f"{lead} {small} times in one game and {large} times in another. In which game is it more likely that {ev} of the results are {what}?", [f"In the game with {small} {unit}", f"In the game with {large} {unit}"],
                ["proportions vary more when there are fewer trials", "proportions vary more when there are more trials"], (f"In the game with {first} {unit}", "proportions vary more when there are fewer trials"),
                lambda v, r: (f"The reason is right, but the event is that the proportion is {'far from' if wide else 'close to'} {near}%." if "fewer" in r else "It is the other way around: with more trials the proportion settles near the probability."),
                f"By the law of large numbers, the proportion gets closer to {near}% as the number of trials grows. A proportion {'far from' if wide else 'close to'} {near}% is more likely with {first} {unit}.", sub=sub, tags=tags + ["law_of_large_numbers"], est=90)


def sample_space(rng, d):
    """Topic 2.4: probabilities of events from a list of equally likely outcomes, and complements."""
    sub, tags = "probability_rules", ["sample_space"]
    if d == "easy":
        n = rng.choice([12, 15, 20, 24, 25, 30, 40])
        k = rng.choice([3, 4, 5, 6, 7, 8])
        a = rng.randint(n // 3, 2 * n // 3)
        want, not_ = rng.choice([(f"a multiple of {k}", False), (f"a multiple of {k}", True), (f"greater than {a}", False), (f"at least {a}", False)])
        hit = {"a": [v for v in range(1, n + 1) if v % k == 0], "g": [v for v in range(1, n + 1) if v > a]}["a" if "multiple" in want else "g"]
        if want.startswith("at least"):
            hit = [a] + hit
        good = n - len(hit) if not_ else len(hit)
        near = {f"greater than {a}": (F(n - a + 1, n), f"{a} is not greater than {a}."), f"at least {a}": (F(n - a, n), f"“At least {a}” includes {a}.")}.get(want, (F(len(hit), n) if not_ else F(k, n), f"That is the probability of a multiple of {k}." if not_ else f"There are {len(hit)} multiples of {k}, not {k}."))
        return num(rng, f"Tickets are numbered from 1 to {n}, and one is drawn at random. What is the probability that its number is {'not ' if not_ else ''}{want}?", F(good, n),
                   [near, (F(n - good, n), "That is the probability of the opposite event."), (F(1, n), "That is the probability of one single ticket. Count all the tickets that qualify."), (F(good + 1, n), f"Count again: {good} ticket{'s qualify' if good != 1 else ' qualifies'}."), (F(good - 1, n), f"Count again: {good} ticket{'s qualify' if good != 1 else ' qualifies'}."), (F(1, 2), "The two results need not be equally likely. Count the tickets.")],
                   f"All {n} tickets are equally likely, and {good} of them qualify" + (f" ({n} − {len(hit)} = {good})" if not_ else "") + f". The probability is {good}/{n}" + (f" = {frac(F(good, n))}." if F(good, n).denominator != n else "."), fmt=frac, lo=F(1, 1000), hi=F(999, 1000), sub=sub, tags=tags)
    outs = list(itertools.product(range(1, 7), repeat=2))
    s = rng.randint(3, 11)
    events = [(f"the sum of the two numbers is {s}", lambda x, y: x + y == s), (f"the sum of the two numbers is at least {s}", lambda x, y: x + y >= s), ("the two numbers are different", lambda x, y: x != y), ("at least one of the numbers is 6", lambda x, y: 6 in (x, y)), ("the two numbers differ by 1", lambda x, y: abs(x - y) == 1),
              ("the product of the two numbers is odd", lambda x, y: x * y % 2 == 1), ("both numbers are greater than 4", lambda x, y: min(x, y) > 4), (f"neither number is greater than {s // 2 + 1}" if s < 10 else "neither number is a 6", (lambda x, y: max(x, y) <= s // 2 + 1) if s < 10 else (lambda x, y: 6 not in (x, y)))]
    if d == "medium":
        name, ok = rng.choice(events)
        good = sum(ok(x, y) for x, y in outs)
        pairs = len({tuple(sorted(o)) for o in outs if ok(*o)})
        sums = len({x + y for x, y in outs if ok(x, y)})
        return num(rng, f"Two fair dice are rolled. What is the probability that {name}?", F(good, 36),
                   [(F(pairs, 21), "The 21 unordered pairs are not equally likely: 2 and 5 can happen in two ways, 3 and 3 in one."), (F(pairs, 36), f"Count each order separately: a 2 on one die and a 5 on the other can happen in two ways."), (F(sums, 11), "The 11 possible sums are not equally likely. Count outcomes out of 36."), (1 - F(good, 36), "That is the probability of the opposite event."), (F(good + 1, 36), "Count the outcomes again, in order, for each number on the first die."), (F(good, 12), "There are 6 × 6 = 36 outcomes, not 12."), (F(good - 1, 36), "Count the outcomes again, in order, for each number on the first die.")],
                   f"There are 6 × 6 = 36 equally likely outcomes, and {good} of them qualify: {good}/36" + (f" = {frac(F(good, 36))}." if F(good, 36).denominator != 36 else "."), fmt=frac, lo=F(1, 1000), hi=F(999, 1000), sub=sub, tags=tags)
    raise Degenerate


# (who or what is chosen, right pair, wrong pairs with an outcome in both)
EXCLUSIVE = [
    ("One student is chosen at random at a high school.", ("The student is in ninth grade", "The student is in eleventh grade"), [("The student is in ninth grade", "The student plays the piano", "A ninth grader can play the piano."), ("The student rides a bus", "The student lives on Oak Street", "Someone who lives there can ride a bus."), ("The student has a brother", "The student has a sister", "Many people have both.")]),
    ("A fair die is rolled once.", ("The number is even", "The number is 5"), [("The number is even", "The number is greater than 3", "4 and 6 are both."), ("The number is less than 4", "The number is odd", "1 and 3 are both."), ("The number is 6", "The number is a multiple of 3", "6 is a multiple of 3.")]),
    ("One card is drawn from a standard deck.", ("The card is a heart", "The card is black"), [("The card is a heart", "The card is a queen", "The queen of hearts is both."), ("The card is red", "The card is a diamond", "Every diamond is red."), ("The card is black", "The card is an ace", "There are two black aces.")]),
    ("One flight is chosen at random from an airport's records.", ("The flight left early", "The flight left more than an hour late"), [("The flight left early", "The flight arrived late", "Strong winds can delay a flight that left early."), ("The flight was full", "The flight left on time", "A full flight can leave on time."), ("The flight went to Denver", "The flight left in the morning", "A morning flight can go to Denver.")]),
    ("One day of last year is chosen at random.", ("The day was in January", "The day was in July"), [("The day was in January", "It snowed that day", "It can snow in January."), ("The day was a Monday", "The day was in July", "July has Mondays."), ("The day was a holiday", "The day was a Friday", "A holiday can fall on a Friday.")]),
    ("One household is chosen at random in a town.", ("The household has no children", "The household has at least two children"), [("The household has no car", "The household has a dog", "A household can have a dog and no car."), ("The household has at least one child", "The household has at least two children", "A household with two children has at least one."), ("The household rents its home", "The household has a garden", "A rented home can have a garden.")]),
]


def exclusive(rng, d):
    """Topic 2.5: mutually exclusive events and joint probability."""
    sub, tags = "probability_rules", ["mutually_exclusive"]
    if d == "easy":
        scene, good, bad = rng.choice(EXCLUSIVE)
        O = lambda a, b: f"{a}. {b}."
        return say(rng, f"{scene} Which two events are mutually exclusive?", O(*good), [(O(a, b), note) for a, b, note in bad], "Mutually exclusive events cannot happen together: the probability of both is 0.", sub=sub, tags=tags)
    who, x, y, z = rng.choice([("books in a library", "is a novel", "is a cookbook", "novels or cookbooks"), ("visitors at a museum", "came by bus", "came on foot", "by bus or on foot"), ("orders at a café", "was paid in cash", "was paid by phone", "in cash or by phone"), ("cars in a lot", "is red", "is silver", "red or silver")])
    one = {"books in a library": "book", "visitors at a museum": "visitor", "orders at a café": "order", "cars in a lot": "car"}[who]
    if d == "medium":
        a, b = rng.sample([0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45], 2)
        lead = f"One of the {who} is chosen at random. The probability that the {one} {x} is {a}, and the probability that the {one} {y} is {b}. No {one} can be both. "
        ans, q = (a + b, f"What is the probability that the {one} {x} or {y}?") if rng.random() < 0.5 else (1 - a - b, f"What is the probability that the {one} is neither?")
        return num(rng, lead + q, ans,
                   [(a + b - a * b, "That subtracts the probability of both as if the events were independent. Here it is 0."), (1 - a - b if ans == a + b else a + b, "That is the probability of neither." if ans == a + b else "That is the probability of one or the other."), (a * b, "Multiplying gives the probability of both for independent events. Here both cannot happen."), ((1 - a) * (1 - b), "That treats the events as independent."), (abs(a - b), "Add the two probabilities; do not subtract them."), (1 - a * b, "The probability of both is 0, not the product.")],
                   f"The events are mutually exclusive, so P(both) = 0 and P(one or the other) = {a} + {b} = {dec(a + b)}." + ("" if ans == a + b else f" The probability of neither is 1 − {dec(a + b)} = {dec(ans)}."), fmt=p3, lo=0.001, hi=0.999, sub=sub, tags=tags)
    kind = rng.choice(["independent", "exclusive", "neither"])
    a, b = rng.choice([0.2, 0.3, 0.4, 0.5]), rng.choice([0.2, 0.25, 0.4, 0.5])
    both = {"independent": a * b, "exclusive": 0.0, "neither": rng.choice([v for v in (0.05, 0.1, 0.15) if abs(v - a * b) > 0.01 and v < min(a, b)])}[kind]
    u = a + b - both
    if u >= 0.98 or a == b:
        raise Degenerate
    O = {"independent": "Independent, but not mutually exclusive", "exclusive": "Mutually exclusive, but not independent", "neither": "Neither mutually exclusive nor independent", "both": "Both mutually exclusive and independent"}
    facts = f"P(A and B) = {a} + {b} − {dec(u, 3)} = {dec(both, 3)}, and P(A) × P(B) = {dec(a * b, 3)}."
    return say(rng, f"For two events, P(A) = {a}, P(B) = {b} and P(A or B) = {dec(u, 3)}. How are the events A and B related?", O[kind],
               [(O[k], facts + (" Mutually exclusive events with probabilities above 0 cannot be independent: if one happens, the other cannot." if k == "both" else " Compare the first number with 0 and with the second.")) for k in O if k != kind],
               facts + {"independent": " The two are equal, so the events are independent. They can happen together, so they are not mutually exclusive.", "exclusive": " The events cannot happen together, so they are mutually exclusive. If one happens, the other has probability 0, so they are not independent.", "neither": " The first is not 0, so the events can happen together. It is not equal to the second, so they are not independent."}[kind], sub=sub, tags=tags + ["independence"], est=100)


CUMS = ["the number of repairs a shop makes in a day", "the number of goals in a game", "the number of pets in a randomly chosen home", "the number of late buses on a school day", "the number of typing errors on a page"]


def cumulative(rng, d):
    """Topic 2.8: a cumulative probability distribution."""
    what = rng.choice(CUMS)
    w = rng.choice([(2, 5, 6, 4, 3), (4, 6, 5, 3, 2), (1, 4, 8, 5, 2), (6, 5, 4, 3, 2), (3, 3, 7, 5, 2), (2, 3, 5, 7, 3)])
    p = [F(v, 20) for v in w]
    c = list(itertools.accumulate(p))
    stim = table(f"Cumulative probabilities for X, {what}", ["x"] + [str(i) for i in range(5)], [["P(X ≤ x)"] + [dec(float(v)) for v in c]])
    sub, tags = "probability_distributions", ["cumulative"]
    lead = f"X is {what}. The table gives the cumulative probabilities. "
    P = lambda v: dec(float(v))
    k = rng.choice([1, 2, 3])
    if d == "easy":
        return num(rng, lead + f"What is the probability that X is greater than {k}?", 1 - c[k],
                   [(c[k], f"That is the probability of at most {k}. Subtract it from 1."), (1 - c[k - 1], f"“More than {k}” leaves out {k} itself."), (c[k + 1] if k < 4 else F(1), f"That is the probability of at most {k + 1}."), (c[k] - c[k - 1], f"That is the probability of exactly {k}."), (c[k - 1], f"That is the probability of fewer than {k}.")],
                   f"P(X > {k}) = 1 − P(X ≤ {k}) = 1 − {P(c[k])} = {P(1 - c[k])}.", stim, fmt=P, lo=0.001, hi=0.999, sub=sub, tags=tags)
    if d == "medium":
        return num(rng, lead + f"What is P(X = {k})?", p[k],
                   [(c[k], f"That is P(X ≤ {k}). It includes the smaller values."), (1 - c[k], f"That is P(X > {k})."), (c[k + 1] - c[k], f"That is P(X = {k + 1})."), (p[k - 1], f"That is P(X = {k - 1})."), (F(1, 5), "The five values need not be equally likely."), (c[k - 1], f"That is P(X ≤ {k - 1}). Subtract it from P(X ≤ {k}).")],
                   f"P(X = {k}) = P(X ≤ {k}) − P(X ≤ {k - 1}) = {P(c[k])} − {P(c[k - 1])} = {P(p[k])}.", stim, fmt=P, lo=0.001, hi=0.999, sub=sub, tags=tags)
    if rng.random() < 0.5:
        a, b = rng.choice([(0, 2), (1, 3), (0, 3), (1, 4), (2, 4)])
        return num(rng, lead + f"What is P({a} < X ≤ {b})?", c[b] - c[a],
                   [(c[b], f"That is P(X ≤ {b}). Take away the values up to {a}."), (c[b] - (c[a - 1] if a else 0), f"X > {a} leaves out {a} itself."), (c[b - 1] - c[a], f"X ≤ {b} includes {b}."), (c[b] + c[a], "Subtract the two cumulative probabilities; do not add them."), (p[b], f"That is P(X = {b}) alone."), (1 - c[b] + c[a], "That is the probability of all the other values.")],
                   f"P({a} < X ≤ {b}) = P(X ≤ {b}) − P(X ≤ {a}) = {P(c[b])} − {P(c[a])} = {P(c[b] - c[a])}.", stim, fmt=P, lo=0.001, hi=0.999, sub=sub, tags=tags)
    mean = sum(i * v for i, v in enumerate(p))
    return num(rng, lead + "What is the mean of X?", mean,
               [(sum(i * v for i, v in enumerate(c)), "Those are cumulative probabilities. First find P(X = x) for each value by subtracting."), (2, "The mean weights each value by its probability. It is not the middle value."), (F(sum(c), 5), "That is the average of the entries in the table. Find P(X = x) for each value first."), (p.index(max(p)), "That is the most likely value."), (sum((i + 1) * v for i, v in enumerate(p)), "The first value is 0, not 1."), (mean / 5, "Do not divide by the number of values. The probabilities already do the averaging.")],
               "The probabilities of 0 to 4 are " + ", ".join(P(v) for v in p) + ". The mean is " + " + ".join(f"{i}({P(v)})" for i, v in enumerate(p) if i) + f" = {P(mean)}.", stim, fmt=P, lo=0.01, hi=4, sub="expected_value", tags=tags + ["mean"], est=110)


def build_distribution(rng, d):
    """Topic 2.8: find the distribution of a random variable from the rules of probability."""
    sub, tags = "probability_distributions", ["random_variable", "construct"]
    if d == "easy":
        sets = []
        vals = [0, 1, 2, 3]
        good = rng.choice([(10, 40, 30, 20), (5, 25, 45, 25), (20, 35, 35, 10), (15, 15, 50, 20), (25, 25, 25, 25), (0, 30, 60, 10)])
        T = lambda v: "; ".join(f"P({x}) = {dec(q / 100)}" for x, q in zip(vals, v))
        g = list(good)
        over = [g[0] + 10, *g[1:]] if rng.random() < 0.5 else [g[0], g[1], g[2], g[3] + 10]
        under = [g[0], g[1] - 5, g[2] - 10, g[3]] if g[2] > 10 else [g[0], g[1] - 10, g[2], g[3]]
        neg = [-10, g[1] + 10, g[2], 100 - g[1] - 10 - g[2] + 10]
        S = lambda v: dec(sum(v) / 100)
        return say(rng, f"A random variable X can take the values 0, 1, 2 and 3. Which could be its probability distribution?", T(g),
                   [(T(over), f"These add to {S(over)}, not 1."), (T(under), f"These add to {S(under)}, not 1."), (T(neg).replace("-", "−"), "A probability cannot be negative.")],
                   "Every probability must be from 0 to 1, and together they must add to 1.", sub=sub, tags=tags)
    if d == "medium":
        a, n = rng.choice([(1, 4), (1, 5), (2, 5), (3, 4), (3, 10), (1, 3)])
        q = F(a, n)
        k = rng.randrange(3)
        dist = [(1 - q) ** 2, 2 * q * (1 - q), q ** 2]
        return num(rng, f"A spinner has {n} equal parts, and {a} of them {'is' if a == 1 else 'are'} red. It is spun twice. Let X be the number of times it lands on red. What is P(X = {k})?", dist[k],
                   [(q * (1 - q), "Red can come on the first spin or on the second: count both orders." if k == 1 else "That is the probability of one red in one given order."), (dist[(k + 1) % 3], f"That is P(X = {(k + 1) % 3})."), (dist[(k + 2) % 3], f"That is P(X = {(k + 2) % 3})."), (F(1, 3), "The three values of X are not equally likely."), (q if k else 1 - q, "That is the probability for one spin."), (1 - dist[k], f"That is the probability that X is not {k}.")],
                   f"On each spin P(red) = {frac(q)} and P(not red) = {frac(1 - q)}. " + {0: f"P(X = 0) = ({frac(1 - q)})({frac(1 - q)}) = {frac(dist[0])}.", 1: f"One red can come first or second: P(X = 1) = 2({frac(q)})({frac(1 - q)}) = {frac(dist[1])}.", 2: f"P(X = 2) = ({frac(q)})({frac(q)}) = {frac(dist[2])}."}[k], fmt=frac, lo=F(1, 100), hi=F(99, 100), sub=sub, tags=tags)
    r, b = rng.randint(2, 5), rng.randint(2, 5)
    n = r + b
    if r == b and rng.random() < 0.7:
        raise Degenerate
    dist = [F(b * (b - 1), n * (n - 1)), F(2 * r * b, n * (n - 1)), F(r * (r - 1), n * (n - 1))]
    thing, x, y = rng.choice([("pens", "blue", "black"), ("cans", "dented", "sound"), ("tickets", "winning", "losing"), ("batteries", "dead", "good")])
    if rng.random() < 0.5:
        return num(rng, f"A box holds {r} {x} and {b} {y} {thing}. Two are taken at random without replacement. Let X be the number of {x} {thing} taken. What is P(X = 1)?", dist[1],
                   [(dist[1] / 2, f"The {x} one can come first or second: count both orders."), (F(2 * r * b, n * n), "That is for drawing with replacement. After the first draw only " + f"{n - 1} are left."), (F(r, n), "That is the probability for one draw."), (dist[0], "That is P(X = 0)."), (dist[2], "That is P(X = 2)."), (1 - dist[1], "That is the probability that X is not 1.")],
                   f"P(X = 1) = ({r}/{n})({b}/{n - 1}) + ({b}/{n})({r}/{n - 1}) = {frac(dist[1])}.", fmt=frac, lo=F(1, 100), hi=F(99, 100), sub=sub, tags=tags + ["without_replacement"], est=100)
    mean = F(2 * r, n)
    return num(rng, f"A box holds {r} {x} and {b} {y} {thing}. Two are taken at random without replacement. Let X be the number of {x} {thing} taken. What is the mean of X?", mean,
               [(1, "The three values are not equally likely, so the mean is not simply the middle one."), (dist[1], "That is P(X = 1). The mean also needs 2 × P(X = 2)."), (dist[1] + dist[2], "That is P(X ≥ 1). Multiply P(X = 2) by 2."), (F(r, n), "That is the mean for one draw."), (dist[1] / 2 + 2 * dist[2], f"Find P(X = 1) again: the {x} one can come first or second."), (2 * dist[1] + dist[2], "Multiply each probability by its own value of X.")],
               f"P(X = 1) = {frac(dist[1])} and P(X = 2) = {frac(dist[2])}. The mean is 1 × {frac(dist[1])} + 2 × {frac(dist[2])} = {frac(mean) if mean.denominator > 1 else mean}.", fmt=lambda v: frac(v) if F(v).denominator > 1 else str(F(v)), sub="expected_value", tags=tags + ["without_replacement", "mean"], est=120)


NORMALS = [("The weights of the oranges at a farm", "grams", (180, 200), (10, 15, 20)), ("The times that callers wait for a help desk", "seconds", (90, 120), (10, 20)), ("The lengths of the trout in a lake", "millimeters", (300, 340), (20, 30)), ("The scores on a national test", "points", (500, 520), (80, 100))]
Z = {80: 0.842, 90: 1.282, 95: 1.645, 97.5: 1.960, 99: 2.326, 99.5: 2.576}


def normal_extremes(rng, d):
    """Topic 2.11: the values that cut off a given area of a normal distribution."""
    what, unit, mus, sds = rng.choice(NORMALS)
    mu, sd = rng.choice(mus), rng.choice(sds)
    sub, tags = "normal_inverse", ["normal", "inverse"]
    lead = f"{what} are approximately normally distributed with a mean of {mu} {unit} and a standard deviation of {sd} {unit}. "
    N = lambda v: dec(v, 1)
    if d == "medium":
        top = rng.random() < 0.5
        p = rng.choice([80, 90, 95, 99])
        z = Z[p]
        x = mu + (z if top else -z) * sd
        word = {"grams": ("heaviest", "lightest"), "seconds": ("longest", "shortest"), "millimeters": ("longest", "shortest"), "points": ("highest", "lowest")}[unit][0 if top else 1]
        return num(rng, lead + f"What value separates the {word} {100 - p}% from the rest, in {unit}? (P(Z < {z}) = {p / 100:g})", x,
                   [(mu - (z if top else -z) * sd, f"That cuts off the {100 - p}% at the other end."), (mu + (1 if top else -1) * z, f"Multiply z by the standard deviation, {sd}."), (mu + (1 if top else -1) * p / 100 * sd, f"{p / 100:g} is an area, not a z-score."), (mu + (1 if top else -1) * sd, "That is one standard deviation from the mean, which cuts off about 16%."), (mu + (1 if top else -1) * 2 * z * sd, "Go z standard deviations from the mean, not 2z."), (mu, "Half of the values lie on each side of the mean.")],
                   f"The {word} {100 - p}% lie {'above' if top else 'below'} the {_th(p if top else 100 - p)} percentile, where z = {'' if top else '−'}{z}. The value is {mu} {'+' if top else '−'} {z}({sd}) = {N(x)}.", fmt=N, sub=sub, tags=tags, est=90)
    if rng.random() < 0.6:
        mid, a, b = rng.choice([(90, 90, 95), (95, 95, 97.5), (99, 99, 99.5), (80, 80, 90)])
        z, bad = Z[b], Z[a]
        I = lambda k: f"{N(mu - k * sd)} to {N(mu + k * sd)}"
        return say(rng, lead + f"Between which two values, the same distance from the mean, do the middle {mid}% lie, in {unit}? (P(Z < {bad}) = {a / 100:g} and P(Z < {z}) = {b / 100:g})", I(z),
                   [(I(bad), f"That leaves {dec(100 - a, 1)}% in each tail, {dec(200 - 2 * a, 1)}% in all. The middle {mid}% leaves {dec(100 - b, 1)}% in each tail."), (f"{N(mu - z * sd)} to {N(mu)}", "That is only the lower half of the interval."), (I(mid / 100), f"{mid / 100:g} is an area, not a z-score."), (I(2 * z), "Go z standard deviations to each side of the mean, not 2z.")],
                   f"The other {100 - mid}% is split between the two tails, {dec(100 - b, 1)}% in each, so z = ±{z}. {mu} ± {z}({sd}) gives {I(z)}.", sub=sub, tags=tags + ["both_tails"], est=110)
    who1, who2 = rng.sample(["Kim", "Raj", "Tess", "Omar", "Lena"], 2)
    m2, s2 = rng.choice([(60, 8), (24, 5), (70, 6)])
    z1, z2 = rng.sample([0.5, 1, 1.5, 2, -0.5, 1.2], 2)
    m1, s1 = rng.choice([(500, 100), (150, 20), (100, 15)])
    pc = lambda z: round(100 * 0.5 * (1 + math.erf(z / math.sqrt(2))))
    best, worst = (who1, who2) if z1 > z2 else (who2, who1)
    low, high = sorted((pc(z1), pc(z2)))
    return say(rng, f"Scores on two tests are approximately normally distributed. Test A has a mean of {m1} and a standard deviation of {s1}. {who1} scored at the {_th(pc(z1))} percentile of Test A. Test B has a mean of {m2} and a standard deviation of {s2}. {who2} scored {dec(m2 + z2 * s2, 1)} on Test B. Who did better compared with others who took the same test? (P(Z < {dec(z2)}) = {pc(z2) / 100:g})", f"{best}, who is at the {_th(high)} percentile against the {_th(low)}",
               [(f"{worst}, who is at the {_th(high)} percentile against the {_th(low)}", f"{who2} is at the {_th(pc(z2))} percentile and {who1} at the {_th(pc(z1))}."), (f"{who1}, because the mean of Test A is higher than the mean of Test B", "The means of two different tests say nothing about where one person stands."),
                (f"{who2}, because {dec(m2 + z2 * s2, 1)} is " + ("above" if z2 > 0 else "below") + f" the mean of Test B, {m2}", "Being above or below the mean does not settle it. Compare the percentiles.")],
               f"{who2}'s z-score is ({dec(m2 + z2 * s2, 1)} − {m2})/{s2} = {dec(z2)}, which is the {_th(pc(z2))} percentile. {who1} is at the {_th(pc(z1))}.", sub="normal_probability", tags=["normal", "percentile"], est=110)


def _th(k):
    return f"{k}{'th' if 10 <= k % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(k % 10, 'th')}"


# (new treatment, old one, what is counted, unit, the units)
TRIALS = [("a new feed", "the usual feed", "ounces of weight gained", "ounces", "chicks"), ("a quiet room", "a noisy room", "words remembered from a list", "words", "volunteers"), ("a long warm-up", "a short warm-up", "inches jumped", "inches", "volunteers"), ("a review game", "a review sheet", "points on a quiz", "points", "students")]


def randomization(rng, d):
    """Topic 2.12: a randomization distribution for a difference between two treatments."""
    new, old, noun, unit, who = rng.choice(TRIALS)
    m = rng.choice([10, 12])
    runs = 50
    pool = [rng.randint(10, 30) for _ in range(2 * m)]
    sims = []
    for _ in range(runs):
        rng.shuffle(pool)
        sims.append(math.floor((sum(pool[:m]) - sum(pool[m:])) / m + 0.5))
    if max(sims.count(v) for v in sims) > 12 or len(set(sims)) < 7 or abs(sum(sims)) > 0.4 * runs:
        raise Degenerate
    small = d == "hard" and rng.random() < 0.5
    choices = [x for x in range(1, 12) if (0 < sum(s >= x for s in sims) <= 2 if small or d != "hard" and rng.random() < 0.4 else 5 <= sum(s >= x for s in sims) <= 14)]
    if not choices:
        raise Degenerate
    x = rng.choice(choices)
    up = sum(s >= x for s in sims)
    lo, hi = min(sims + [-1]) - 1, max(sims + [x]) + 1
    step = 1 if hi - lo <= 14 else 2
    lo, hi = lo - lo % step, hi + hi % step
    fig = G.dot_plot(f"Differences in {runs} random reassignments", f"Difference in means ({unit})", sims, (lo, hi, step))
    lead = (f"In an experiment, {2 * m} {who} are split at random between {new} and {old}. The mean number of {noun} is {x} greater with {new}. "
            f"To see what chance alone could do, a computer keeps the {2 * m} results and reassigns them to the two groups at random {runs} times. "
            f"The dot plot shows the difference in means ({new} minus {old}, rounded) each time. ")
    sub, tags = "sampling_distributions", ["randomization_distribution"]
    if d == "easy":
        if rng.random() < 0.5:
            return say(rng, lead + "What does one dot stand for?", "The difference in means after one random reassignment",
                       [(f"The result of one of the {2 * m} {who}", f"Each dot is a difference of two means, worked out from all {2 * m} results."), (f"The difference between two {who}, one from each group", "Each dot uses all the results, not only two of them."), (f"The difference in means in one new experiment with {2 * m} other {who}", "No new data are collected. The same results are dealt out again.")],
                       f"The computer deals the {2 * m} results out again {runs} times. Each deal gives one difference in means, and one dot.", G.stimulus(fig), sub=sub, tags=tags)
        return say(rng, lead + "Why is the dot plot centered near 0?", "The groups are made by chance alone, so neither group is favored",
                   [(f"The experiment showed that {new} has no effect", f"The experiment gave a difference of {x}. The plot shows what chance alone would give."), (f"Every difference is measured from the mean of the group with {old}", "Each dot is one group's mean minus the other's."), ("The differences are rounded, and rounding turns a difference of less than 2 into 0", f"Rounding goes to the nearest whole number, so a difference of 1 stays 1. The dots at 0 number only {sims.count(0)} of {runs}.")],
                   "Random reassignment treats both groups alike. Positive and negative differences are equally likely, so they center at 0.", G.stimulus(fig), sub=sub, tags=tags)
    est = F(up, runs)
    if d == "medium":
        return num(rng, lead + f"Based on the dot plot, what is the estimated probability that chance alone would give a difference of {x} or more?", est,
                   [(F(sims.count(x), runs), f"That counts only the dots at exactly {x}."), (F(up - sims.count(x), runs), f"“{x} or more” includes the dots at {x}."), (1 - est, f"That is the share of the dots below {x}."), (F(up, 2 * m), f"Divide by the {runs} reassignments, not by the {2 * m} {who}."), (F(sum(abs(s) >= x for s in sims), runs), "That counts both directions. The question asks about one."), (F(sum(s >= x - 1 for s in sims), runs), f"Start counting at {x}, not at {x - 1}."), (F(1, 2), "That is the share on one side of 0.")],
                   f"{up} of the {runs} dots {'is' if up == 1 else 'are'} at {x} or more: {up}/{runs} = {dec(float(est))}.", G.stimulus(fig), fmt=lambda v: dec(float(v)), lo=0.0001, hi=0.9999, sub=sub, tags=tags, est=90)
    strong = est <= F(1, 20)
    P = dec(float(est))
    yes, no = f"There is convincing evidence that {new} raises the mean", f"There is not convincing evidence that {new} raises the mean"
    rare, common = f"a difference of {x} or more came up in only {many(up, 'reassignments')} of {runs}", f"a difference of {x} or more came up in {many(up, 'reassignments')} of {runs}, which is not rare"
    if strong:
        opts = {f"{yes}, because {rare}.": "", f"{no}, because {rare}.": "A difference that chance rarely gives is evidence that something other than chance is at work.", f"{no}, because the dot plot is centered at 0.": "The plot is centered at 0 by design. What matters is how far out the observed difference lies.", f"{yes}, because more than half of the dots are not at 0.": "Chance alone gives differences other than 0 all the time."}
        key = f"{yes}, because {rare}."
    else:
        opts = {f"{no}, because {common}.": "", f"{yes}, because {common}.": "If chance alone often gives such a difference, the difference is no evidence of an effect.", f"{yes}, because the observed difference, {x}, is greater than 0.": "Chance alone gives a positive difference about half of the time.", f"{no}, because the dot plot is centered at 0.": "The plot is centered at 0 by design. What matters is how far out the observed difference lies."}
        key = f"{no}, because {common}."
    return say(rng, lead + "Use a significance level of 0.05. What should be concluded?", key, [(o, n) for o, n in opts.items() if o != key],
               f"Chance alone gave {x} or more in {up} of {runs} reassignments, an estimated probability of {P}. " + (f"That is {'less than' if est < F(1, 20) else 'no more than'} 0.05, so chance is not a convincing explanation." if strong else "That is greater than 0.05, so chance is a reasonable explanation."), G.stimulus(fig), sub=sub, tags=tags, est=120)


# =========================================================================== the course

COURSE = {"apstats": [
    ("stat_describing", variable_kinds, 4), ("stat_describing", category_table, 4), ("stat_describing", bar_pie, 4), ("stat_describing", stemplot, 3), ("stat_describing", hist_build, 3),
    ("stat_describing", describe_dots, 3), ("stat_describing", two_outlier_rules, {"medium": 3, "hard": 4}), ("stat_describing", box_shape, 3), ("stat_describing", compare_stems, 3),
    ("stat_sampling", bias_way, {"medium": 6}), ("stat_sampling", bias_fix, {"hard": 5}), ("stat_experiments", design_parts, 4),
    ("stat_probability", two_way_graph, 5), ("stat_probability", simulate, 4), ("stat_probability", sample_space, {"easy": 4, "medium": 4}), ("stat_probability", exclusive, 4),
    ("stat_random_variables", cumulative, 3), ("stat_random_variables", build_distribution, 3), ("stat_normal", normal_extremes, {"medium": 4, "hard": 4}), ("stat_sampling_dist", randomization, 4),
]}

# the label of a family's questions, for skills.yaml (scaffold_exams.py)
for _sub, _fns in {"data_and_variables": [variable_kinds], "categorical_data": [category_table, bar_pie], "quantitative_graphs": [stemplot, hist_build], "shape": [describe_dots, box_shape], "variability": [two_outlier_rules],
                   "comparing_groups": [compare_stems], "bias": [bias_way, bias_fix], "study_design": [design_parts], "two_categorical": [two_way_graph], "simulation": [simulate], "probability_rules": [sample_space, exclusive],
                   "probability_distributions": [cumulative, build_distribution], "normal_inverse": [normal_extremes], "sampling_distributions": [randomization]}.items():
    for _fn in _fns:
        _fn.sub = _sub
