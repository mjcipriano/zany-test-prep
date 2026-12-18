"""Map families for AP Human Geography.

Thematic maps of an invented country (a choropleth map, a dot map, a map of
graduated circles and an isoline map) and a reference map with a scale bar
and a grid, for the map skills of Unit 1: reading each kind of map, knowing
what it can and cannot show, and using scale and direction.

The maps are of invented places on purpose. A map of a real country would
need its real outline and real figures, each checked against a source; these
questions test reading a map, which an invented one does as well. Maps of
real places (for the history courses, say) are not drawn.

A map is a ``diagram`` put together from the elements of ``figures.py``, so
the app needs nothing new to draw it. Every answer is worked out from the
numbers the map is drawn from. ``FIGURE_FAMILIES`` lists the families for the
stress test, the second computation and the preview fixture
(``tools/audit/map_figures.py``). Conventions as in ``physics_figures``.
"""
from __future__ import annotations

import functools
import json
import math
import random
import zlib
from fractions import Fraction
from pathlib import Path

from . import figures as F
from .ap_core import Degenerate, retrying, text
from .physics_figures import ask, mixed, n_  # noqa: F401  (mixed is used by hug_gen)

FIGURE_FAMILIES = []
W = F.W
_PROVINCES = [["Arden", "Brask", "Corvo", "Delm", "Eskar", "Farrow"], ["Almar", "Borth", "Cade", "Dunmor", "Elva", "Fenn"],
              ["Aster", "Brine", "Calder", "Dray", "Emble", "Forde"], ["Anwick", "Belm", "Crag", "Dorn", "Edris", "Fallow"]]
_COUNTRIES = ["Marrow", "Tessmar", "Velmora", "Kellin", "Norlund"]


def family(fn):
    drawn = retrying(fn)

    @functools.wraps(fn)
    def run(rng, d):
        body = drawn(rng, d)
        fig = body["stimulus"]["figure"]
        fig["alt"] = fig["alt"].replace("−", "-")
        for tag in ("human_geography", "figure", "diagram", "map", "fig:" + fn.__name__):
            if tag not in body["tags"]:
                body["tags"].append(tag)
        return body
    FIGURE_FAMILIES.append(run)
    return run


# --------------------------------------------------------------------------- an invented country of six provinces

def _country(rng, salt, top=10.0, bottom=160.0):
    """Six provinces in two rows of three, with borders that wander a little: ``([(name, corners)], jitter)``.

    The names come from ``rng``. The wander comes from ``jitter``, a generator seeded by the names and by
    ``salt`` (what the map shows), so that two maps showing the same thing are the same drawing and not two
    questions that differ only in the wobble of a border."""
    names = rng.choice(_PROVINCES)
    jit = random.Random(zlib.crc32(repr((names, salt)).encode()))
    xs, ys = [14, 104, 196, 286], [top, (top + bottom) / 2, bottom]
    pt = [[(x + jit.uniform(-9, 9) if 0 < i < 3 else x + jit.uniform(-5, 5), y + jit.uniform(-8, 8) if j == 1 else y + jit.uniform(0, 6) * (1 if j == 0 else -1))
           for i, x in enumerate(xs)] for j, y in enumerate(ys)]
    pt = [[(round(x, 1), round(y, 1)) for x, y in row] for row in pt]
    out = []
    for j in range(2):
        for i in range(3):
            out.append((names[j * 3 + i], [pt[j][i], pt[j][i + 1], pt[j + 1][i + 1], pt[j + 1][i]]))
    return out, jit


def _centre(corners):
    return (round(sum(x for x, _ in corners) / len(corners), 1), round(sum(y for _, y in corners) / len(corners), 1))


def _name_at(corners):
    """Where a province's name goes when its middle is taken: under its northern border, which slopes,
    so the name is hung from the lowest point of the border above it."""
    (x0, y0), (x1, y1) = corners[0], corners[1]
    cx = _centre(corners)[0]
    edge = lambda x: y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return (cx, round(max(edge(cx - 26), edge(cx + 26)) + 13, 1))


def _inside(p, corners, margin=0.0):
    """Whether p lies inside a convex four-sided province, at least ``margin`` from every border."""
    sign = 0
    for (x0, y0), (x1, y1) in zip(corners, corners[1:] + corners[:1]):
        cross = (x1 - x0) * (p[1] - y0) - (y1 - y0) * (p[0] - x0)
        dist = cross / math.hypot(x1 - x0, y1 - y0)
        if abs(dist) < margin:
            return False
        if sign == 0:
            sign = 1 if dist > 0 else -1
        elif (dist > 0) != (sign > 0):
            return False
    return True


def _north(x=282.0, y=178.0):
    return [F.arrow((x, y + 14), (x, y - 8), line_width=1.6), F.text(x, y + 22, "N", size="s")]


# --------------------------------------------------------------------------- a choropleth map

# (what is mapped, its unit as the legend writes it, the two class boundaries)
_RATES = [("population density", "people per km²", (50, 150)), ("the share of people who live in cities", "% of people", (40, 70)),
          ("the share of workers employed in farming", "% of workers", (10, 30)), ("the share of homes with internet access", "% of homes", (50, 80)),
          ("the number of doctors for every 10,000 people", "doctors per 10,000 people", (10, 30)), ("the share of people aged 65 or older", "% of people", (10, 20))]
_SHADES = [{"fill": "surface"}, {"fill": "accent"}, {"fill": "accent", "solid": True}]          # lightest to darkest


def _classes(unit, cuts):
    lo, hi = cuts
    return [f"Under {lo}", f"{lo} to {hi - 1}", f"{hi} or more"]


def _legend(labels, y, title):
    els = [F.text(14, y, title, anchor="start", size="s", weight="normal")]
    x = 14.0
    for label, shade in zip(labels, _SHADES):
        els.append(F.rect(x, y + 9, 16, 11, stroke="ink", line_width=1, **shade))
        els.append(F.text(x + 21, y + 15, label, anchor="start", size="s", weight="normal"))
        x += 30 + F.text_width(label, 10.5, False) + 10
    return els


def _choropleth(rng, levels=None):
    what, unit, cuts = rng.choice(_RATES)
    levels = levels or [rng.randrange(3) for _ in range(6)]
    provinces, _ = _country(rng, (what, levels))
    labels = _classes(unit, cuts)
    els = [F.polygon(c, name, stroke="ink", line_width=1.4, **_SHADES[k]) for (name, c), k in zip(provinces, levels)]
    els += _legend(labels, 170, unit[0].upper() + unit[1:])
    names = [n for n, _ in provinces]
    alt = ("; ".join(f"{n}: {labels[k]}" for n, k in zip(names, levels)) + f". These are the classes by which the six provinces of a map of {what} "
           f"({unit}) are shaded, as its key shows; stronger shading means a higher value. Top row, west to east: {', '.join(names[:3])}. "
           f"Bottom row, west to east: {', '.join(names[3:])}.")
    return what, unit, cuts, names, levels, labels, F.diagram(els, alt=alt, height=198, caption=f"{what[0].upper() + what[1:]} by province")


@family
def mf_choropleth(rng, d):
    """A choropleth map: find the highest or lowest province; count the provinces in a class; say what the map supports."""
    country = rng.choice(_COUNTRIES)
    tags = ["choropleth"]
    if d == "easy":
        top = rng.random() < 0.5
        levels = [rng.choice([0, 1]) if top else rng.choice([1, 2]) for _ in range(6)]
        levels[rng.randrange(6)] = 2 if top else 0
        what, unit, cuts, names, levels, labels, fig = _choropleth(rng, levels)
        right = names[levels.index(2 if top else 0)]
        return ask(rng, fig, f"The map shows {what} in the six provinces of {country}. Which province is in the "
                             f"{'highest' if top else 'lowest'} class?", right,
                   [(n, f"{n} is shaded for the class “{labels[k]}”.") for n, k in zip(names, levels) if n != right],
                   sub="maps", tags=tags + ["reading"],
                   why=f"The key gives the {'strongest shading' if top else 'unshaded box'} to the class “{labels[2 if top else 0]}”, and {right} is the "
                       f"only province {'shaded that strongly' if top else 'left unshaded'}.")
    what, unit, cuts, names, levels, labels, fig = _choropleth(rng)
    intro = f"The map shows {what} in the six provinces of {country}."
    if d == "medium":
        k = rng.choice([1, 2])
        count = sum(v >= k for v in levels)
        if not 1 <= count <= 5:
            raise Degenerate("all or none")
        notes = {sum(v == k for v in levels): f"That counts only the class “{labels[k]}”; the class above it counts too.",
                 sum(v >= 1 for v in levels): f"That includes the class “{labels[1]}”, which is below {cuts[1]}.",
                 6 - count: f"That counts the provinces below {cuts[k - 1]}."}
        below = rng.choice([b for b in range(4) if count - b >= 0 and count + 3 - b <= 6])   # the options are four counts in a row
        wrong = [(n_(v), notes.get(v, "Use the key: count the provinces in every class that is at or above the value.")) for v in range(count - below, count - below + 4) if v != count]
        return text(rng, f"{intro} In how many provinces is the value {cuts[k - 1]} or more?", n_(count), wrong, sub="maps",
                    tags=tags + ["counting"], stim=F.stimulus(fig),
                    why=(f"Only the class “{labels[2]}” is {cuts[1]} or more." if k == 2 else
                         f"The classes “{labels[1]}” and “{labels[2]}” are both {cuts[0]} or more.")
                    + f" The provinces shaded that way are {', '.join(n for n, v in zip(names, levels) if v >= k)}: {count} in all.")
    hi = [n for n, v in zip(names, levels) if v == 2]
    mid = [n for n, v in zip(names, levels) if v == 1]
    lo = [n for n, v in zip(names, levels) if v == 0]
    if not hi or not lo or not mid or max(len(hi), len(mid), len(lo)) < 2:
        raise Degenerate("the three classes are not all there, or none holds two provinces")
    a, c, b = rng.choice(hi), rng.choice(lo), rng.choice(mid)
    t1, t2 = rng.sample(next(g for g in (hi, mid, lo) if len(g) >= 2), 2)
    ratio = Fraction(cuts[1], cuts[0])
    times = {2: "twice", 3: "three times"}.get(ratio)
    form = rng.choice(["times", "times", "top", "bottom"] if times else ["top", "bottom"])
    if form == "times":
        right = f"{a} has more than {times} the value of {c}"
        why = (f"{a} is in the class “{labels[2]}” and {c} in “{labels[0]}”, so the value for {a} is at least {cuts[1]} and the value for "
               f"{c} is below {cuts[0]}: more than {times} as great.")
    else:
        x, y, kx, ky = (a, b, 2, 1) if form == "top" else (b, c, 1, 0)
        right = rng.choice([f"{x} has a higher value than {y}", f"The value for {x} is higher than the value for {y}"])
        why = f"{x} is in the class “{labels[kx]}” and {y} in “{labels[ky]}”, and every value in the first class is above every value in the second."
    lower, upper = (b, a) if form == "bottom" else (c, b)
    wrong = [(f"{t1} and {t2} have the same value", "Two provinces in one class can differ by anything up to the width of the class."),
             (f"More people live in {a} than in {c}", f"The map shows a rate ({unit}), not a total: a small province can have a high rate and few people."),
             # a comparison the wrong way up, of another pair than the right answer's (its own reverse would point to it)
             (rng.choice([f"{lower} has a higher value than {upper}", f"The value for {lower} is higher than the value for {upper}"]),
              f"The key puts {lower} in a lower class than {upper}."),
             (f"{a} has more than twice the value of {b}", f"{b} could be just under {cuts[1]} and {a} just over it."),
             (f"{b} has more than twice the value of {c}", f"{c} could be just under {cuts[0]} and {b} just over it."),
             (f"Every town in {a} has a higher value than every town in {c}", "The shading gives one figure for a whole province and hides the differences within it.")]
    return ask(rng, fig, f"{intro} Which statement does the map support?", right, wrong, sub="maps", tags=tags + ["inference"], est=110,
               why=why + " A choropleth map gives one class for each area: it cannot show totals, exact values or differences within a province.")


# --------------------------------------------------------------------------- a dot map

def _scatter(rng, corners, count):
    """``count`` points inside a province, clear of its borders, of its name and of each other."""
    nx, ny = _name_at(corners)
    xs, ys = [x for x, _ in corners], [y for _, y in corners]
    pts = []
    for _ in range(4000):
        if len(pts) == count:
            return pts
        p = (rng.uniform(min(xs), max(xs)), rng.uniform(min(ys), max(ys)))
        if not _inside(p, corners, 6) or (abs(p[0] - nx) < 28 and abs(p[1] - ny) < 10):
            continue
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) >= 8.5 for q in pts):
            pts.append((round(p[0], 1), round(p[1], 1)))
    raise Degenerate("no room for the dots")


_DOTS = {"people": "where people live", "dairy cows": "where dairy cows are raised", "hectares of wheat": "where wheat is grown",
         "pigs": "where pigs are raised"}


def _dot_map(rng, total=None):
    total = total or rng.choice([20, 25, 40, 50])
    for _ in range(200):
        cuts = sorted(rng.sample(range(1, total), 5))
        counts = [b - a for a, b in zip([0] + cuts, cuts + [total])]
        if max(counts) <= 14 and len(set(counts)) >= 5:
            break
    else:
        raise Degenerate("no spread of dots")
    each = rng.choice([1000, 2000, 5000, 10000, 20000])
    what = rng.choice(list(_DOTS))
    provinces, jit = _country(rng, (what, each, counts))
    els, said = [], []
    for (name, corners), k in zip(provinces, counts):
        els.append(F.polygon(corners, name, stroke="ink", line_width=1.4, fill="surface", label_at=_name_at(corners)))
        els.append(F.dots(_scatter(jit, corners, k), r=2.6, fill="accent"))
        said.append(f"{name}: {k} dot{'' if k == 1 else 's'}")
    els += [F.dots([(20, 180)], r=2.6, fill="accent"), F.text(28, 180, f"1 dot = {each:,} {what}", anchor="start", size="s", weight="normal")]
    names = [n for n, _ in provinces]
    alt = ("; ".join(said) + f". Each dot on this map stands for {each:,} {what}; the dots are spread inside six provinces. Top row, west "
           f"to east: {', '.join(names[:3])}. Bottom row, west to east: {', '.join(names[3:])}.")
    return names, counts, each, what, F.diagram(els, alt=alt, height=192, caption=f"{what[0].upper() + what[1:]} by province")


@family
def mf_dot_map(rng, d):
    """A dot distribution map: the number in one province; the difference between two; one province's share of the whole."""
    names, counts, each, what, fig = _dot_map(rng)
    country = rng.choice(_COUNTRIES)
    tags = ["dot_map"]
    intro = f"The dot distribution map shows {_DOTS[what]} in the six provinces of {country}. Each dot stands for {each:,} {what}."
    num = lambda v: f"{int(v):,}"
    if d == "easy":
        i = rng.randrange(6)
        v = counts[i] * each
        wrong = [(counts[i], "That is the number of dots. Multiply it by what one dot stands for."), ((counts[i] + 1) * each, "Count the dots in the province again."),
                 ((counts[i] - 1) * each, "Count the dots in the province again."), (counts[(i + 1) % 6] * each, f"Those are the dots in {names[(i + 1) % 6]}."),
                 (v * 10, "Check the number of zeros."), (v // 10, "Check the number of zeros."), ((counts[i] + 2) * each, "Count the dots in the province again.")]
        return ask(rng, fig, f"{intro} About how many {what} are there in {names[i]}?", num(v), [(num(w), note) for w, note in wrong if w > 0 and w != v],
                   sub="maps", tags=tags + ["reading"], why=f"{names[i]} has {counts[i]} dots: {counts[i]} × {each:,} = {num(v)}.")
    if d == "medium":
        i, j = rng.sample(range(6), 2)
        if counts[i] == counts[j]:
            raise Degenerate("the two provinces have the same number of dots")
        if counts[i] < counts[j]:
            i, j = j, i
        diff = (counts[i] - counts[j]) * each
        wrong = [(counts[i] - counts[j], "That is the difference in dots. Multiply it by what one dot stands for."), (counts[i] * each, f"That is the number in {names[i]}."),
                 ((counts[i] + counts[j]) * each, "Subtract the two numbers; do not add them."), (counts[j] * each, f"That is the number in {names[j]}."),
                 (diff + each, "Count the dots in each province again."), (diff - each, "Count the dots in each province again."), (diff * 10, "Check the number of zeros.")]
        return ask(rng, fig, f"{intro} About how many more {what} are there in {names[i]} than in {names[j]}?", num(diff),
                   [(num(w), note) for w, note in wrong if w > 0 and w != diff], sub="maps", tags=tags + ["comparing"],
                   why=f"{names[i]} has {counts[i]} dots and {names[j]} has {counts[j]}: a difference of {counts[i] - counts[j]} dots, or "
                       f"{counts[i] - counts[j]} × {each:,} = {num(diff)}.")
    total = sum(counts)
    i = rng.randrange(6)
    share = Fraction(100 * counts[i], total)
    pc = lambda v: f"{n_(v)}%"
    wrong = [(Fraction(counts[i]), f"That is the number of dots in {names[i]}. Divide it by the {total} dots on the whole map."),
             (Fraction(100 * counts[i], total - counts[i]), f"Divide by all {total} dots, the dots of {names[i]} included."),
             (100 - share, f"That is the share outside {names[i]}."), (Fraction(100 * (counts[i] + 1), total), "Count the dots again."),
             (Fraction(100 * (counts[i] - 1), total), "Count the dots again."), (share * 2, "Divide the province's dots by the dots on the whole map.")]
    return ask(rng, fig, f"{intro} The map has {total} dots in all. About what percent of the country's {what} are in {names[i]}?", pc(share),
               [(pc(w), note) for w, note in wrong if 0 < w < 100 and w != share and (w * 10).denominator == 1], sub="maps",
               tags=tags + ["share"], est=110, why=f"{names[i]} has {counts[i]} of the {total} dots: {counts[i]}/{total} = {pc(share)}.")


# --------------------------------------------------------------------------- scale and direction

_TOWNS = ["Avon", "Brill", "Carrow", "Dunmore", "Eskdale", "Farley", "Garth", "Holme", "Irby", "Kelso"]
_COMPASS = {(0, -1): "North", (1, -1): "Northeast", (1, 0): "East", (1, 1): "Southeast", (0, 1): "South", (-1, 1): "Southwest",
            (-1, 0): "West", (-1, -1): "Northwest"}
_STEP = 25.0                                                 # one grid square on the canvas


def _town_map(rng, pair):
    """Five towns on the corners of a grid, two of them placed ``pair`` squares apart (east, south)."""
    unit = rng.choice([5, 10, 20, 25, 50, 100])              # kilometers to a grid square
    cols, rows = 10, 6
    names = rng.sample(_TOWNS, 5)
    x0, y0 = 25.0, 12.0

    def name_box(name, p):
        """Where a town's name is written: to the right of its circle and a little above, or to the left near the east edge."""
        x, y, w = x0 + p[0] * _STEP, y0 + p[1] * _STEP, F.text_width(name, 10.5, True)
        return (x - 7 - w, y - 15, x - 7, y - 1) if p[0] >= cols - 2 else (x + 7, y - 15, x + 7 + w, y - 1)

    def clear(spots):
        """No name runs into another name or lies over another town."""
        boxes = [name_box(n, p) for n, p in zip(names, spots)]
        for i, a in enumerate(boxes):
            for j, b in enumerate(boxes):
                if i < j and a[0] < b[2] + 5 and b[0] < a[2] + 5 and a[1] < b[3] and b[1] < a[3]:
                    return False
                x, y = x0 + spots[j][0] * _STEP, y0 + spots[j][1] * _STEP
                if i != j and a[0] - 6 < x < a[2] + 6 and a[1] - 5 < y < a[3] + 5:
                    return False
        return True

    for _ in range(500):
        dx, dy = pair
        ax, ay = rng.randint(max(1, 1 - dx), min(cols - 1, cols - 1 - dx)), rng.randint(max(1, 1 - dy), min(rows - 1, rows - 1 - dy))
        spots = [(ax, ay), (ax + dx, ay + dy)]
        while len(spots) < 5:
            p = (rng.randint(1, cols - 1), rng.randint(1, rows - 1))
            if all(abs(p[0] - q[0]) + abs(p[1] - q[1]) >= 3 for q in spots):
                spots.append(p)
        if all(1 <= x <= cols - 1 and 1 <= y <= rows - 1 for x, y in spots) and clear(spots):
            break
    else:
        raise Degenerate("no room for the towns")
    at = lambda p: (x0 + p[0] * _STEP, y0 + p[1] * _STEP)
    els = [F.rect(x0, y0, cols * _STEP, rows * _STEP, stroke="ink", line_width=1.4, fill="surface")]
    els += [F.segment((x0 + i * _STEP, y0), (x0 + i * _STEP, y0 + rows * _STEP), stroke="muted", line_width=0.6) for i in range(1, cols)]
    els += [F.segment((x0, y0 + j * _STEP), (x0 + cols * _STEP, y0 + j * _STEP), stroke="muted", line_width=0.6) for j in range(1, rows)]
    for name, p in zip(names, spots):
        x, y = at(p)
        els.append(F.circle(x, y, 3.6, fill="accent", solid=True))
        left = p[0] >= cols - 2
        els.append(F.text(x + (-7 if left else 7), y - 8, name, anchor="end" if left else "start", size="s", halo=True))
    by = y0 + rows * _STEP + 16
    els += [F.segment((x0, by), (x0 + 2 * _STEP, by), stroke="ink", line_width=2), F.segment((x0, by - 4), (x0, by + 4), stroke="ink", line_width=1.4),
            F.segment((x0 + _STEP, by - 3), (x0 + _STEP, by + 3), stroke="ink", line_width=1.2),
            F.segment((x0 + 2 * _STEP, by - 4), (x0 + 2 * _STEP, by + 4), stroke="ink", line_width=1.4),
            F.text(x0, by + 12, "0", size="s", weight="normal"), F.text(x0 + _STEP, by + 12, f"{unit}", size="s", weight="normal"),
            F.text(x0 + 2 * _STEP, by + 12, f"{2 * unit}", size="s", weight="normal"),
            F.text(x0 + 2 * _STEP + F.text_width(f"{2 * unit}", 10.5, False) / 2 + 4, by + 12, "km", anchor="start", size="s", weight="normal")]
    els += _north(270, by - 4)
    sq = lambda k: f"{k} square{'' if k == 1 else 's'}"
    alt = ("; ".join(f"{n} is {sq(p[0])} east and {sq(p[1])} south of the map's northwest corner" for n, p in zip(names, spots))
           + f". Each square of this map's grid is {unit} km on a side, as its scale bar shows; north is at the top.")
    return names, spots, unit, F.diagram(els, alt=alt, height=by + 30, caption="A map with a grid and a scale bar")


@family
def mf_scale(rng, d):
    """A map with a grid and a scale bar: a direction; a distance along the grid; a straight-line distance across it."""
    tags = ["map_scale"]
    km = lambda v: f"{n_(v)} km"
    if d == "easy":
        step = rng.choice(list(_COMPASS))
        k = rng.choice([1, 2, 3])
        names, spots, unit, fig = _town_map(rng, (step[0] * k, step[1] * k))
        right = _COMPASS[step]
        back = _COMPASS[(-step[0], -step[1])]
        order = list(_COMPASS.values())
        near = [order[(order.index(right) + t) % 8] for t in (1, -1, 2, -2, 3)]
        return ask(rng, fig, f"The map has north at the top. In which direction does a traveler go on a straight path from {names[0]} "
                             f"to {names[1]}?", right,
                   [(back, f"That is the direction from {names[1]} to {names[0]}.")] + [(w, "North is at the top of the map, so east is to the right and west to the left.") for w in near],
                   sub="maps", tags=tags + ["direction"],
                   why=f"{names[1]} lies to the {right.lower()} of {names[0]} on the map, and north is at the top.")
    if d == "medium":
        k = rng.choice([2, 3, 4, 5, 6])
        east = rng.random() < 0.6
        names, spots, unit, fig = _town_map(rng, (k, 0) if east else (0, min(k, 4)))
        k = k if east else min(k, 4)
        v = k * unit
        wrong = [(k, "That is the number of grid squares. Multiply by the distance each square stands for."), ((k + 1) * unit, "Count the squares between the two towns again."),
                 ((k - 1) * unit, "Count the squares between the two towns again."), (2 * v, f"The whole scale bar is {2 * unit} km, but one grid square is {unit} km."),
                 (Fraction(v, 2), f"One grid square is {unit} km, as the scale bar shows."), ((k + 2) * unit, "Count the squares between the two towns again.")]
        return ask(rng, fig, f"Each square of the map's grid is {unit} km on a side, as the scale bar shows. What is the straight-line "
                             f"distance from {names[0]} to {names[1]}?", km(v), [(km(w), note) for w, note in wrong if w > 0 and w != v],
                   sub="maps", tags=tags + ["distance"], why=f"The towns are {k} grid squares apart, and {k} × {unit} km = {km(v)}.")
    if rng.random() < 0.5:
        k = rng.choice([1, 2])                               # centimeters to a grid square on the printed map
        names, spots, unit, fig = _town_map(rng, (rng.choice([2, 3, 4]), rng.choice([-1, 1, 2])))
        cm = unit * 100000 // k
        ratio = lambda v: f"1 : {int(v):,}"
        wrong = [(unit * 1000 // k, "That turns the kilometers into meters. Both sides of a ratio are in one unit: centimeters here."),
                 (cm * 10, "There are 100,000 centimeters in a kilometer, not a million."), (cm // 10, "There are 100,000 centimeters in a kilometer."),
                 (cm * 2, f"The whole scale bar is two squares long and stands for {2 * unit} km; one square stands for {unit} km."),
                 (cm * k * k if k > 1 else cm // 2, f"A square is {k} cm wide: divide the distance it stands for by {k}." if k > 1 else "One square is 1 cm wide and stands for the first number on the bar."),
                 (unit * 100 // k if unit * 100 % k == 0 else unit * 100, "Change the kilometers into centimeters: multiply by 100,000.")]
        return ask(rng, fig, f"On the printed map, each grid square is {k} cm wide. Using the scale bar, what is the scale of the map "
                             f"written as a ratio?", ratio(cm), [(ratio(w), note) for w, note in wrong if w != cm and w >= 10],
                   sub="maps", tags=tags + ["ratio"], est=120,
                   why=f"The scale bar shows that one grid square stands for {unit} km, and a square is {k} cm wide, so 1 cm stands for "
                       f"{n_(Fraction(unit, k))} km. One kilometer is 100,000 cm, so 1 cm on the map is {int(cm):,} cm on the ground: 1 : {int(cm):,}.")
    a, b, c = rng.choice([(3, 4, 5), (4, 3, 5)])
    sx, sy = rng.choice([1, -1]), rng.choice([1, -1])
    names, spots, unit, fig = _town_map(rng, (a * sx, b * sy))
    v = c * unit
    wrong = [((a + b) * unit, "That is the distance along the grid lines. A straight path cuts across the squares."),
             (max(a, b) * unit, "That is only the longer of the two legs. Use both, with the Pythagorean theorem."),
             (min(a, b) * unit, "That is only the shorter of the two legs."), (c, "That is the number of squares along the straight path. Multiply by the distance each stands for."),
             ((c + 1) * unit, "Use the Pythagorean theorem on the two legs."), (a * b * unit, "Square the two legs, add them, and take the square root."),
             (2 * v, f"The whole scale bar is {2 * unit} km, but one grid square is {unit} km.")]
    return ask(rng, fig, f"Each square of the map's grid is {unit} km on a side, as the scale bar shows. A straight road runs "
                         f"from {names[0]} to {names[1]}, across the grid. How long is the road?", km(v), [(km(w), note) for w, note in wrong if w != v],
               sub="maps", tags=tags + ["distance", "diagonal"], est=120,
               why=f"The towns are {a} squares apart east to west and {b} squares apart north to south. The straight path is the "
                   f"hypotenuse: √({a}² + {b}²) = {c} squares, and {c} × {unit} km = {km(v)}.")


# --------------------------------------------------------------------------- kinds of thematic map

_KINDS = {
    "choropleth": ("Choropleth map", "It gives each province a single class, so it hides the differences inside a province",
                   "The rate or share of something in each area, such as the percentage of people who live in cities"),
    "dot": ("Dot distribution map", "Where dots crowd together they merge and cannot be counted, and a dot does not mark an exact place",
            "Where something is found and where it is clustered, such as where a country's cattle are raised"),
    "graduated": ("Graduated symbol map", "Large symbols overlap and cover their neighbors, and their sizes are hard to compare exactly",
                  "The total amount of something at each place, such as the number of passengers using each airport"),
    "isoline": ("Isoline map", "Values between the lines have to be estimated, since the lines are drawn from a limited number of measurements",
                "How a quantity changes continuously across a surface, such as rainfall or elevation"),
    "cartogram": ("Cartogram", "Shapes and positions are distorted, so a place can be hard to recognize and to find",
                  "How places compare in one quantity, such as population, with each place drawn at a size in proportion to it"),
}


_LOOKS = {"choropleth": "A choropleth map shades each area by the class its value falls in",
          "dot": "A dot distribution map scatters dots that each stand for a fixed number",
          "graduated": "A graduated symbol map draws a symbol at each place, larger where the total is larger",
          "isoline": "An isoline map draws lines that join places with the same value",
          "cartogram": "A cartogram redraws each place at a size that matches its value, not its land area"}


def _graduated(rng):
    sizes = [rng.choice([4, 6, 8, 11, 14]) for _ in range(6)]
    if len(set(sizes)) < 3:
        raise Degenerate("the circles are too alike")
    provinces, _ = _country(rng, sizes)
    els = [F.polygon(c, stroke="ink", line_width=1.4, fill="surface") for _, c in provinces]
    for (name, c), r in zip(provinces, sizes):
        cx, cy = _centre(c)
        els += [F.circle(cx, cy + 6, r, fill="accent", solid=True), F.text(*_name_at(c), name, size="s")]
    els += [F.circle(22, 180, 4, fill="accent", solid=True), F.text(30, 180, "small city", anchor="start", size="s", weight="normal"),
            F.circle(118, 180, 11, fill="accent", solid=True), F.text(133, 180, "large city", anchor="start", size="s", weight="normal")]
    alt = ("Circles of radius " + ", ".join(str(r) for r in sizes) + " stand at the centers of six provinces: " + ", ".join(n for n, _ in provinces)
           + ". A key shows that a larger circle means a larger city.")
    return F.diagram(els, alt=alt, height=196, caption="The largest city of each province")


def _cartogram(rng):
    """Six provinces as blocks whose areas are in proportion to their populations, in the two rows of the country."""
    pops = [rng.choice([1, 2, 3, 4, 6, 8, 9, 12]) for _ in range(6)]
    if len(set(pops)) < 4 or max(pops) < 6:
        raise Degenerate("the blocks are too alike")
    names = rng.choice(_PROVINCES)
    side = lambda p: round(17 * math.sqrt(p), 1)                     # area in proportion to population
    els, y = [], 12.0
    for row in (0, 1):
        row_names, row_pops = names[row * 3:row * 3 + 3], pops[row * 3:row * 3 + 3]
        sides = [side(p) for p in row_pops]
        slots = [max(sd, F.text_width(n, 10.5, True) + 6) for sd, n in zip(sides, row_names)]     # a name needs room under a small block
        x = (W - sum(slots) - 20) / 2
        tall = max(sides)
        for name, sd, slot in zip(row_names, sides, slots):
            els.append(F.rect(round(x + (slot - sd) / 2, 1), round(y + tall - sd, 1), sd, sd, stroke="ink", line_width=1.4, fill="accent"))
            els.append(F.text(round(x + slot / 2, 1), round(y + tall + 9, 1), name, size="s"))
            x += slot + 10
        y += tall + 26
    els.append(F.text(150, round(y + 4, 1), "Area of each block shows the number of people", size="s", weight="normal"))
    alt = ("Blocks of area " + ", ".join(str(p) for p in pops) + " stand for six provinces: " + ", ".join(names)
           + ". The blocks are squares in two rows of three; a note says that the area of each shows its number of people, in millions.")
    return F.diagram(els, alt=alt, height=round(y + 16, 1), caption="The provinces by population")


_SPOTS = {"northwest": (110, 66), "north": (150, 62), "northeast": (190, 66), "southwest": (110, 104), "south": (150, 108), "southeast": (190, 104)}


def _isolines(rng):
    """Closed lines of equal value around a high point. The map is fixed by its values and by where the high point lies."""
    where = rng.choice(list(_SPOTS))
    cx, cy = _SPOTS[where]
    base, step = rng.choice([(200, 200), (400, 200), (500, 250), (10, 5), (600, 300)])
    unit = "mm of rain a year" if base >= 200 else "°C in July"
    els = [F.rect(14, 10, 272, 150, stroke="ink", line_width=1.4, fill="surface")]
    said = []
    for i, (rx, ry) in enumerate([(88, 48), (66, 36), (44, 24), (22, 12)]):
        value = base + i * step
        els.append(F.ellipse(cx, cy, rx, ry, stroke="accent", line_width=1.4))
        els.append(F.text(cx, cy + (ry if i % 2 else -ry), f"{value:,}", size="s", halo=True))   # by turns above and below: side by side they run together
        said.append(f"{value:,}")
    els.append(F.text(150, 176, f"Lines join places with the same value ({unit})", size="s", weight="normal"))
    alt = ("Closed lines labelled " + ", ".join(said) + f", one inside another, rising toward a high point in the {where} of the map; each "
           f"joins places with the same value ({unit}).")
    return F.diagram(els, alt=alt, height=190, caption=f"{'Rainfall' if base >= 200 else 'July temperature'} in a region")


@family
def mf_map_type(rng, d):
    """Five kinds of thematic map: name the kind; say what it is suited to show; name its weakness."""
    kind = rng.choice(list(_KINDS))
    fig = {"choropleth": lambda: _choropleth(rng)[-1], "dot": lambda: _dot_map(rng)[-1], "graduated": lambda: _graduated(rng),
           "isoline": lambda: _isolines(rng),
           "cartogram": lambda: _cartogram(rng)}[kind]()
    col = {"easy": 0, "medium": 2, "hard": 1}[d]
    prompt = {"easy": "Which kind of thematic map is shown?", "medium": "Which kind of information is a map of this type best suited to show?",
              "hard": "Which is a weakness of this type of map?"}[d]
    name = _KINDS[kind][0].lower()
    return ask(rng, fig, prompt, _KINDS[kind][col],
               [(_KINDS[k][col], f"{_LOOKS[k]}. This map does not." if d == "easy" else
                 f"That belongs to {'an' if _KINDS[k][0][0] in 'AI' else 'a'} {_KINDS[k][0].lower()}.") for k in _KINDS if k != kind], sub="maps", tags=["map_types", kind], est=90 if d == "easy" else 100,
               why={"choropleth": "Each area is shaded according to the class its value falls in",
                    "dot": "Each dot stands for a fixed number of the thing mapped and is placed roughly where it is found",
                    "graduated": "A symbol at each place is drawn larger where the total there is larger",
                    "isoline": "Each line joins places that have the same value",
                    "cartogram": "Each place is drawn at a size that matches its value, whatever its real area"}[kind] + f": {'an' if name[0] in 'ai' else 'a'} {name}."
                   + {"easy": "", "medium": f" It is suited to this: {_KINDS[kind][2][0].lower() + _KINDS[kind][2][1:]}.",
                      "hard": f" Its weakness: {_KINDS[kind][1][0].lower() + _KINDS[kind][1][1:]}."}[d])


# --------------------------------------------------------------------------- maps of real places: who belongs to what

# Outlines: tools/content_gen/data/map_outlines.json, made from Natural Earth (public domain) by
# tools/make_map_outlines.py, which says what the data leaves out. Borders are today's.
_OUTLINES = json.loads((Path(__file__).parent / "data" / "map_outlines.json").read_text(encoding="utf-8"))["regions"]
REAL_FAMILIES = []

# Members as each organization's own site listed them in December 2026 (european-union.europa.eu, nato.int,
# asean.org, au.int). A change of membership means a change here and in the copy kept by tools/audit/map_figures.py.
EU = {"Austria", "Belgium", "Bulgaria", "Croatia", "Cyprus", "Czechia", "Denmark", "Estonia", "Finland", "France", "Germany", "Greece",
      "Hungary", "Ireland", "Italy", "Latvia", "Lithuania", "Luxembourg", "Malta", "Netherlands", "Poland", "Portugal", "Romania",
      "Slovakia", "Slovenia", "Spain", "Sweden"}
NATO = {"Albania", "Belgium", "Bulgaria", "Canada", "Croatia", "Czechia", "Denmark", "Estonia", "Finland", "France", "Germany", "Greece",
        "Hungary", "Iceland", "Italy", "Latvia", "Lithuania", "Luxembourg", "Montenegro", "Netherlands", "North Macedonia", "Norway",
        "Poland", "Portugal", "Romania", "Slovakia", "Slovenia", "Spain", "Sweden", "Türkiye", "United Kingdom", "United States"}
ASEAN = {"Brunei", "Cambodia", "Indonesia", "Laos", "Malaysia", "Myanmar", "Philippines", "Singapore", "Thailand", "Timor-Leste", "Vietnam"}
AU = {"Algeria", "Angola", "Benin", "Botswana", "Burkina Faso", "Burundi", "Cabo Verde", "Cameroon", "Central African Republic", "Chad",
      "Comoros", "Republic of the Congo", "Côte d'Ivoire", "DR Congo", "Djibouti", "Egypt", "Equatorial Guinea", "Eritrea", "Eswatini",
      "Ethiopia", "Gabon", "Gambia", "Ghana", "Guinea", "Guinea-Bissau", "Kenya", "Lesotho", "Liberia", "Libya", "Madagascar", "Malawi",
      "Mali", "Mauritania", "Mauritius", "Morocco", "Mozambique", "Namibia", "Niger", "Nigeria", "Rwanda", "Western Sahara",
      "São Tomé and Príncipe", "Senegal", "Seychelles", "Sierra Leone", "Somalia", "South Africa", "South Sudan", "Sudan", "Tanzania",
      "Togo", "Tunisia", "Uganda", "Zambia", "Zimbabwe"}
ARCTIC = {"Canada", "Denmark", "Finland", "Iceland", "Norway", "Russia", "Sweden", "United States"}     # arctic-council.org
assert (len(EU), len(NATO), len(ASEAN), len(AU), len(ARCTIC)) == (27, 32, 11, 55, 8)

# key: (name as an answer, short name, region drawn, members, what kind of body it is, why a map of other states is not its map)
_ORGS = {
    "EU": ("The European Union (EU)", "the European Union", "europe", EU,
           "An economic and political union whose members share a single market",
           "The European Union is a union of European states, and Norway, the United Kingdom and Türkiye are not in it"),
    "NATO": ("The North Atlantic Treaty Organization (NATO)", "NATO", "europe", NATO,
             "A military alliance whose members agree to defend one another",
             "NATO's members are in Europe and North America; Austria, Ireland and Switzerland are not among them"),
    "ASEAN": ("The Association of Southeast Asian Nations (ASEAN)", "ASEAN", "southeast_asia", ASEAN,
              "A regional association for cooperation among the states of Southeast Asia",
              "ASEAN's members are the states of Southeast Asia"),
    "AU": ("The African Union", "the African Union", "africa", AU,
           "A continental union that promotes unity among the states of Africa",
           "The African Union's members are the states of Africa"),
    "ARCTIC": ("The Arctic Council", "the Arctic Council", "arctic", ARCTIC,
               "A forum for cooperation among the eight states with land in the Arctic",
               "The Arctic Council has eight members, the states with land in the Arctic"),
}
_OTHER_ORGS = [("Mercosur", "Mercosur is a trade bloc of South American states"),
               ("The Organization of the Petroleum Exporting Countries (OPEC)", "OPEC's members are oil exporters, most of them in the Middle East and Africa"),
               ("The World Trade Organization (WTO)", "Most of the world's states belong to the World Trade Organization, on every continent"),
               ("The United Nations (UN)", "Nearly every state in the world belongs to the United Nations")]
_OTHER_KINDS = [("A group of oil-exporting states that coordinates how much they produce", "That describes OPEC, whose members are spread over several continents."),
                ("A trade bloc of South American states with a common market", "That describes Mercosur.")]
# where a letter goes: (longitude, latitude) well inside a state large enough to hold one
_ANCHOR = {
    "europe": {"Spain": (-3.7, 40.2), "France": (2.5, 47.0), "Germany": (10.3, 51.0), "Poland": (19.4, 52.1), "Sweden": (15.3, 61.5),
               "Finland": (26.0, 63.0), "Romania": (25.0, 45.9), "Norway": (8.5, 61.0), "United Kingdom": (-1.5, 52.8),
               "Türkiye": (33.0, 39.0), "Ukraine": (31.5, 49.0), "Belarus": (28.0, 53.5), "Switzerland": (8.2, 46.8),
               "Serbia": (20.8, 44.0), "Austria": (14.2, 47.6), "Ireland": (-8.0, 53.2)},
    "southeast_asia": {"Myanmar": (96.2, 21.5), "Thailand": (101.0, 15.8), "Vietnam": (108.0, 13.8), "Laos": (102.5, 19.6),
                       "Cambodia": (104.9, 12.6), "Indonesia": (113.8, -0.8), "Philippines": (121.3, 16.8), "China": (104.0, 26.0),
                       "India": (93.5, 25.5), "Papua New Guinea": (144.0, -6.5)},
}
_ZOOM = {"europe": 0.84, "southeast_asia": 1.0, "africa": 0.9, "arctic": 0.9, "usa_1861": 1.0}
_REGION = {"europe": "Europe", "southeast_asia": "Southeast Asia", "africa": "Africa", "arctic": "the Arctic",
           "usa_1861": "the United States in 1861"}
_AS_OF = 2026


def real(fn):
    drawn = family(fn)
    FIGURE_FAMILIES.remove(drawn)                                    # these have a checker of their own shape; listed apart
    REAL_FAMILIES.append(drawn)
    return drawn


def _place(region, lon, lat):
    R, z = _OUTLINES[region], _ZOOM[region]
    return (round((W - R["width"] * z) / 2 + (lon - R["west"]) * R["k"] * R["scale"] * z, 1), round(4 + (R["north"] - lat) * R["scale"] * z, 1))


def _anchored(region):
    """The states of a region on which a letter may stand."""
    return list(_OUTLINES[region].get("anchors") or _ANCHOR[region])


def _spot(region, name):
    """Where the letter for a state stands on the canvas."""
    R, z = _OUTLINES[region], _ZOOM[region]
    if "anchors" in R:                                               # regions with a projection of their own carry their anchors
        x, y = R["anchors"][name]
        return (round((W - R["width"] * z) / 2 + x * z, 1), round(4 + y * z, 1))
    return _place(region, *_ANCHOR[region][name])


def _real_map(region, members, letters=(), what="Members"):
    """A region with the members of an organization shaded and letters set on some states.

    Every outline in the data is drawn, in the data's order (states by name, each state's outlines largest first)."""
    R, z = _OUTLINES[region], _ZOOM[region]
    ox = (W - R["width"] * z) / 2
    shown = set(R["countries"])
    els = []
    for name, outlines in R["countries"].items():
        style = {"fill": "accent"} if name in members else {"fill": "surface"}
        for pts in outlines:
            els.append(F.polygon([(round(ox + x * z, 1), round(4 + y * z, 1)) for x, y in pts], stroke="ink", line_width=0.7, **style))
    for letter, name in letters:
        x, y = _spot(region, name)
        els.append(F.text(x, y, letter))                           # no plate behind it: a plate would hide the shading of a small state
    if "pole" in R:
        px, py = round(ox + R["pole"][0] * z, 1), round(4 + R["pole"][1] * z, 1)
        els += [F.circle(px, py, 1.6, fill="ink", solid=True), F.text(px, py - 8, "North Pole", size="s", weight="normal")]
    ky = round(4 + R["height"] * z + 14, 1)
    second = round(35 + F.text_width(what, 10.5, False) + 22, 1)     # the second key starts after the words of the first
    els += [F.rect(14, ky - 6, 16, 11, stroke="ink", line_width=1, fill="accent"), F.text(35, ky, what, anchor="start", size="s", weight="normal"),
            F.rect(second, ky - 6, 16, 11, stroke="ink", line_width=1, fill="surface"),
            F.text(second + 21, ky, "Not members", anchor="start", size="s", weight="normal")]
    inside = sorted(members & shown)
    hidden = sorted(members - shown)
    lead = "; ".join(f"{letter} marks {name} ({'shaded' if name in members else 'not shaded'})" for letter, name in letters)
    alt = ((lead + ". " if lead else "") + "Shaded: " + ", ".join(inside) + f". This map of {_REGION[region]} draws each state in outline "
           "with today's borders and shades some of them; a key calls the shaded states members."
           + (f" Too small to show at this scale, or outside the frame: {', '.join(hidden)}." if hidden else ""))
    if "pole" in R:
        alt += " The map looks down on the North Pole, which is marked at its middle."
    return F.diagram(els, alt=alt, height=ky + 12, caption=f"{_REGION[region][0].upper()}{_REGION[region][1:]}, {_AS_OF}")


def _lettered(rng, names):
    names = list(names)
    rng.shuffle(names)
    return list(zip("ABCD", names))


@real
def mf_org_map(rng, d):
    """Members of a supranational organization on a map of real states: name the organization, or read which
    lettered state is in it; tell the EU's map from NATO's, say what the organization is for, or find the state
    that left; find the state that is in one of the two European organizations and not in the other."""
    tags = ["supranational", "real_map"]
    labelled = lambda region, pool: [n for n in _anchored(region) if n in pool]
    if d == "easy":
        if rng.random() < 0.45:
            key = rng.choice(list(_ORGS))
            name, short, region, members, _, _ = _ORGS[key]
            fig = _real_map(region, members)
            rivals = [v for k, v in _ORGS.items() if k != key and not {key, k} == {"EU", "NATO"}]     # telling those two apart is the next tier
            wrong = [(v[0], v[5] + ".") for v in rivals] + [(n, note + ".") for n, note in _OTHER_ORGS]
            return ask(rng, fig, "The shaded states on the map are the members of which organization?", name, wrong, sub="maps",
                       tags=tags + ["which"], why=f"The shaded states are the {_REGION[region]}an members of {short}." if region == "europe" else
                       f"The shaded states are the members of {short}: " + {"AU": "every state of Africa.", "ASEAN": "the states of Southeast Asia.",
                                                                           "ARCTIC": "the eight states with land in the Arctic."}[key])
        key = rng.choice(["EU", "NATO", "ASEAN", "ARCTIC"])
        name, short, region, members, _, _ = _ORGS[key]
        small = {"Switzerland", "Serbia", "Austria", "Ireland", "Iceland"}     # a letter all but covers these: not for a question read off the shading
        ins, outs = labelled(region, members - small), labelled(region, set(_anchored(region)) - members - small)
        want_member = rng.random() < 0.5 and len(outs) >= 3         # NATO leaves only two large states of Europe outside it
        picks = [rng.choice(ins)] + rng.sample(outs, 3) if want_member else rng.sample(ins, 3) + [rng.choice(outs)]
        letters = _lettered(rng, picks)
        fig = _real_map(region, members, letters)
        right = next(l for l, n in letters if (n in members) == want_member)
        return ask(rng, fig, f"The map shades the members of {short} in {_AS_OF}. Which lettered state is "
                             f"{'a member' if want_member else 'not a member'}?", right,
                   [(l, f"{l} is on a state that is {'shaded: a member' if n in members else 'not shaded: not a member'}.") for l, n in letters if l != right],
                   sub="maps", tags=tags + ["reading"],
                   why=f"{right} is the only letter on a state that is {'shaded' if want_member else 'left unshaded'}, and the key calls the shaded states members.")
    if d == "medium":
        form = rng.choice(["pair", "kind", "kind", "left"])
        if form == "pair":
            key = rng.choice(["EU", "NATO"])
            other = "NATO" if key == "EU" else "EU"
            fig = _real_map("europe", _ORGS[key][3])
            extra = rng.sample(_OTHER_ORGS + [(_ORGS["ASEAN"][0], _ORGS["ASEAN"][5]), (_ORGS["AU"][0], _ORGS["AU"][5])], 2)
            return ask(rng, fig, "Two organizations named in this course have most of their members in Europe, and the map shades the "
                                 "members of one of them. Which organization is it?", _ORGS[key][0],
                       [(_ORGS[other][0], _ORGS[other][5] + ": compare them with the map.")] + [(n, note + ".") for n, note in extra],
                       sub="maps", tags=tags + ["pair"], est=110,
                       why=("Ireland and Austria are shaded, and Norway, the United Kingdom and Türkiye are not: the European Union."
                            if key == "EU" else
                            "Norway, the United Kingdom and Türkiye are shaded, and Ireland and Austria are not: NATO, here its European members."))
        if form == "kind":
            key = rng.choice(list(_ORGS))
            name, short, region, members, kind, _ = _ORGS[key]
            fig = _real_map(region, members)
            wrong = [(v[4], f"That describes {v[1]}, whose members are not the states shaded here.") for k, v in _ORGS.items() if k != key] + _OTHER_KINDS
            return ask(rng, fig, "The shaded states are the members of one organization. Which description fits that organization?", kind,
                       wrong, sub="maps", tags=tags + ["purpose"], est=110, why=f"The map shades the members of {short}. {kind}: that is {short}.")
        members = EU
        picks = ["United Kingdom"] + rng.sample(["Norway", "Switzerland", "Türkiye", "Ukraine", "Belarus", "Serbia"], 3)
        letters = _lettered(rng, picks)
        fig = _real_map("europe", members, letters)
        right = next(l for l, n in letters if n == "United Kingdom")
        return ask(rng, fig, f"The map shades the members of the European Union in {_AS_OF}. Which lettered state was a member until 2020?",
                   right, [(l, f"{l} marks {n}, which has never been a member of the European Union.") for l, n in letters if l != right],
                   sub="maps", tags=tags + ["left"], est=110,
                   why=f"{right} marks the United Kingdom, which left the European Union at the end of January 2020. The other three "
                       "lettered states have never been members.")
    neither = ["Switzerland", "Ukraine", "Belarus", "Serbia"]
    if rng.random() < 0.5:
        shown, asked, one = "EU", "NATO", rng.choice(["Norway", "United Kingdom", "Türkiye"])
    else:
        shown, asked, one = "NATO", "EU", rng.choice(["Austria", "Ireland"])
    letters = _lettered(rng, [one] + rng.sample(neither, 3))
    fig = _real_map("europe", _ORGS[shown][3], letters, what="Members" if shown == "EU" else "Members (in Europe)")
    right = next(l for l, n in letters if n == one)
    return ask(rng, fig, f"The map shades the {'members of the European Union' if shown == 'EU' else 'European members of NATO'} in {_AS_OF}. "
                         f"Which lettered state, though not shaded, is a member of {_ORGS[asked][1]}?", right,
               [(l, f"{l} marks {n}, which belongs to neither the European Union nor NATO.") for l, n in letters if l != right],
               sub="maps", tags=tags + ["both"], est=120,
               why=f"{right} marks {one}, which is in {_ORGS[asked][1]} but not in {_ORGS[shown][1]}. "
                   f"{', '.join(n for _, n in sorted(letters) if n != one)} belong to neither.")


# --------------------------------------------------------------------------- maps of real places for the history courses

# Only maps whose borders are right for their date are drawn. Two are: the United States of 1861, built from
# today's state outlines by joining what was then one (tools/make_map_outlines.py says how), and Europe since
# 1993, whose borders the outlines have. A map of 1648, 1815, 1914 or the Cold War needs borders this data lacks.
HISTORY_FAMILIES = []
_LEVEL = [{"fill": "surface"}, {"fill": "accent"}, {"fill": "accent", "solid": True}]
_LEVEL_WORD = ["Not shaded", "Lightly shaded", "Strongly shaded"]


def history(*course_tags):
    def wrap(fn):
        drawn = retrying(fn)

        @functools.wraps(fn)
        def run(rng, d):
            body = drawn(rng, d)
            for tag in (*course_tags, "figure", "diagram", "map", "real_map", "fig:" + fn.__name__):
                if tag not in body["tags"]:
                    body["tags"].append(tag)
            return body
        HISTORY_FAMILIES.append(run)
        return run
    return wrap


def _class_map(region, levels, key, caption, letters=(), names=()):
    """A region with each state at one of three strengths of shading, a key for the strengths in use, letters on
    some states and names on others. Outlines are drawn in the data's order, as in ``_real_map``."""
    R, z = _OUTLINES[region], _ZOOM[region]
    ox = (W - R["width"] * z) / 2
    els = []
    for name, outlines in R["countries"].items():
        for pts in outlines:
            els.append(F.polygon([(round(ox + x * z, 1), round(4 + y * z, 1)) for x, y in pts], stroke="ink", line_width=0.7,
                                 **_LEVEL[levels.get(name, 0)]))
    for letter, name in letters:
        els.append(F.text(*_spot(region, name), letter))
    for name in names:
        els.append(F.text(*_spot(region, name), name, size="s", weight="normal"))
    x, y = 14.0, round(4 + R["height"] * z + 14, 1)
    for level, words in key:
        wide = 21 + F.text_width(words, 10.5, False)
        if x > 14 and x + wide > W - 8:                               # the next entry starts a new line of the key
            x, y = 14.0, y + 16
        els += [F.rect(x, y - 6, 16, 11, stroke="ink", line_width=1, **_LEVEL[level]),
                F.text(x + 21, y, words, anchor="start", size="s", weight="normal")]
        x = round(x + wide + 18, 1)
    lead = "; ".join(f"{letter} marks {name}" for letter, name in letters)
    parts = [f"{_LEVEL_WORD[lv]} ({words}): " + ", ".join(sorted(n for n in R["countries"] if levels.get(n, 0) == lv)) for lv, words in key]
    alt = (lead + ". " if lead else "") + ". ".join(parts) + "." + ("".join(f" The area named {n} on the map is not shaded." for n in names))
    return F.diagram(els, alt=alt, height=y + 12, caption=caption)


# The United States in 1861. Dates of secession as the National Park Service and the Library of Congress give them.
CONFEDERACY = {"South Carolina": "December 1860", "Mississippi": "January 1861", "Florida": "January 1861", "Alabama": "January 1861",
               "Georgia": "January 1861", "Louisiana": "January 1861", "Texas": "February 1861", "Virginia": "April 1861",
               "Arkansas": "May 1861", "North Carolina": "May 1861", "Tennessee": "June 1861"}
AFTER_SUMTER = {"Virginia", "Arkansas", "North Carolina", "Tennessee"}         # seceded after the attack of April 12, 1861
BORDER_STATES = {"Delaware", "Kentucky", "Maryland", "Missouri"}               # slave states that stayed in the Union


def _usa(shaded=True, letters=()):
    states = [n for n in _OUTLINES["usa_1861"]["countries"] if n != "Territories"]
    levels = {n: 2 if n in CONFEDERACY else 1 if n in BORDER_STATES else 0 for n in states} if shaded else {}
    key = [(2, "Seceded, 1860–61"), (1, "Slave states that did not"), (0, "Free states")] if shaded else []
    fig = _class_map("usa_1861", levels, key, "The United States in 1861", letters, names=["Territories"])
    if not shaded:
        fig["alt"] = ("; ".join(f"{letter} marks {name}" for letter, name in letters) + ". This map of the United States in 1861 draws the 34 "
                      "states in outline, none shaded, and the western territories as one area named Territories.")
    return fig


@history("apush", "period_5")
def mf_union_1861(rng, d):
    """The states in 1861: what a shading means, or which lettered state seceded; which lettered state was a
    slave state that stayed in the Union; which seceded only after Fort Sumter, or before Lincoln took office."""
    tags = ["civil_war", "secession"]
    free = [n for n in _anchored("usa_1861") if n not in CONFEDERACY and n not in BORDER_STATES and n != "Territories"]
    south = [n for n in _anchored("usa_1861") if n in CONFEDERACY]
    border = [n for n in _anchored("usa_1861") if n in BORDER_STATES]
    if d == "easy":
        if rng.random() < 0.4:
            which = rng.choice([2, 1])
            fig = _usa()
            meanings = {2: "They declared that they had left the Union and formed the Confederacy",
                        1: "They allowed slavery but did not leave the Union"}
            wrong = [(meanings[3 - which], f"That is true of the {'lightly' if which == 2 else 'strongly'} shaded states: see the key."),
                     ("They had abolished slavery before the war and stayed in the Union", "Those are the free states, which the map leaves unshaded."),
                     ("They were territories that had not yet been admitted as states", "The territories are the area in the west named on the map."),
                     ("They voted for Abraham Lincoln in the election of 1860", "All of Lincoln's electoral votes came from free states."),
                     ("They were admitted to the Union during the war", "Kansas had just been admitted; West Virginia and Nevada came during the war, and none is shaded this way.")]
            return ask(rng, fig, f"The map shows the United States in 1861. What is true of the {'strongly' if which == 2 else 'lightly'} "
                                 f"shaded states?", meanings[which], wrong, sub="maps", tags=tags + ["key"],
                       why=(f"The key gives the strong shading to the eleven states that seceded in 1860 and 1861; they formed the Confederacy."
                            if which == 2 else "The key gives the light shading to Delaware, Kentucky, Maryland and Missouri, the slave states "
                                               "that stayed in the Union, often called the border states."))
        want = rng.choice(["seceded", "free"])
        pool = south if want == "seceded" else free
        rest = (free + border) if want == "seceded" else south + border
        letters = _lettered(rng, [rng.choice(pool)] + rng.sample(rest, 3))
        fig = _usa(letters=letters)
        right = next(l for l, n in letters if n in pool)
        say = lambda n: "seceded" if n in CONFEDERACY else "a slave state that stayed in the Union" if n in BORDER_STATES else "a free state"
        return ask(rng, fig, f"The map shows the United States in 1861. According to its key, which lettered state "
                             f"{'seceded' if want == 'seceded' else 'was a free state'}?", right,
                   [(l, f"The key shows {n} as {say(n)}.") for l, n in letters if l != right], sub="maps", tags=tags + ["reading"],
                   why=f"{right} marks {dict(letters)[right]}, which the key shows as {say(dict(letters)[right])}.")
    if d == "medium":
        one = rng.choice(border)
        letters = _lettered(rng, [one] + rng.sample(south, 2) + [rng.choice(free)])
        fig = _usa(shaded=False, letters=letters)
        right = next(l for l, n in letters if n == one)
        return ask(rng, fig, "The map shows the United States in 1861, without shading. Which lettered state allowed slavery but stayed "
                             "in the Union?", right,
                   [(l, f"{l} marks {n}, which {'seceded in ' + CONFEDERACY[n] if n in CONFEDERACY else 'was a free state'}.") for l, n in letters if l != right],
                   sub="maps", tags=tags + ["border_states"], est=110,
                   why=f"{right} marks {one}, one of the four slave states that did not secede (Delaware, Kentucky, Maryland and Missouri).")
    late = rng.random() < 0.5
    one = rng.choice(sorted(AFTER_SUMTER) if late else sorted(set(south) - AFTER_SUMTER))
    others = rng.sample(sorted(set(south) - AFTER_SUMTER) if late else sorted(AFTER_SUMTER), 3)
    letters = _lettered(rng, [one] + others)
    fig = _usa(shaded=False, letters=letters)
    right = next(l for l, n in letters if n == one)
    return ask(rng, fig, "The map shows the United States in 1861, without shading. All four lettered states joined the Confederacy. "
                         + ("Which of them seceded only after the attack on Fort Sumter in April 1861?" if late else
                            "Which of them had seceded before Abraham Lincoln took office in March 1861?"), right,
               [(l, f"{l} marks {n}, which seceded in {CONFEDERACY[n]}.") for l, n in letters if l != right], sub="maps",
               tags=tags + ["upper_south" if late else "lower_south"], est=120,
               why=f"{right} marks {one}, which seceded in {CONFEDERACY[one]}. Seven states of the Lower South left before Lincoln's "
                   "inauguration; Virginia, Arkansas, North Carolina and Tennessee left after Fort Sumter and Lincoln's call for troops.")


# The European Union's growth. Years of accession as the Council of the European Union lists them (consilium.europa.eu).
EU_JOINED = {"Belgium": 1958, "France": 1958, "Germany": 1958, "Italy": 1958, "Luxembourg": 1958, "Netherlands": 1958, "Denmark": 1973,
             "Ireland": 1973, "Greece": 1981, "Portugal": 1986, "Spain": 1986, "Austria": 1995, "Finland": 1995, "Sweden": 1995,
             "Cyprus": 2004, "Czechia": 2004, "Estonia": 2004, "Hungary": 2004, "Latvia": 2004, "Lithuania": 2004, "Malta": 2004,
             "Poland": 2004, "Slovakia": 2004, "Slovenia": 2004, "Bulgaria": 2007, "Romania": 2007, "Croatia": 2013}
assert set(EU_JOINED) == EU


def _eu(letters=(), two=True):
    drawn = _OUTLINES["europe"]["countries"]
    levels = {n: (2 if EU_JOINED[n] >= 2004 else 1) if two else 1 for n in EU_JOINED if n in drawn}
    key = [(1, "Members before 2004"), (2, "Joined 2004–2013"), (0, "Not members")] if two else [(1, "Members"), (0, "Not members")]
    return _class_map("europe", levels, key, f"The European Union, {_AS_OF}", letters)


@history("european_history", "unit_9")
def mf_eu_growth(rng, d):
    """The European Union's growth on a map of today's Europe: which lettered state joined in the eastern
    enlargement; which lettered member joined when; why the states that joined from 2004 joined then."""
    tags = ["european_union", "enlargement"]
    spot = set(_anchored("europe"))
    old = sorted(n for n in spot if n in EU and EU_JOINED[n] < 2004 and n not in ("Austria", "Ireland"))      # those two are too small for a letter read off shading
    new = sorted(n for n in spot if n in EU and EU_JOINED[n] >= 2004)
    out = sorted(n for n in spot if n not in EU and n not in ("Switzerland", "Serbia"))
    if d == "easy":
        want_new = rng.random() < 0.5
        picks = [rng.choice(new), rng.choice(old), rng.choice(old + [None]) or rng.choice(out), rng.choice(out)] if want_new else \
                [rng.choice(old), rng.choice(new), rng.choice(new), rng.choice(out)]
        if len(set(picks)) < 4 or (want_new and sum(n in new for n in picks) != 1):
            raise Degenerate("a state drawn twice")
        letters = _lettered(rng, picks)
        fig = _eu(letters)
        target = new if want_new else old
        right = next(l for l, n in letters if n in target)
        say = lambda n: "not a member" if n not in EU else "a member that joined between 2004 and 2013" if EU_JOINED[n] >= 2004 else "a member since before 2004"
        return ask(rng, fig, f"The map shows the European Union in {_AS_OF}. According to its key, which lettered state "
                             f"{'joined between 2004 and 2013' if want_new else 'was a member before 2004'}?", right,
                   [(l, f"The key shows {n} as {say(n)}.") for l, n in letters if l != right], sub="maps", tags=tags + ["reading"],
                   why=f"{right} marks {dict(letters)[right]}, which the key shows as {say(dict(letters)[right])}.")
    if d == "medium":
        form = rng.choice(["founder", "1995", "east"])
        if form == "founder":
            one, rest = rng.choice(["France", "Germany"]), ["Spain", "Sweden", "Finland", "Poland", "Romania"]
            ask_ = "Which of them was one of the six states that founded the European Economic Community, the Union's forerunner, in the 1950s?"
            why = f"{one} signed the Treaty of Rome in 1957 with five others" + (" (as West Germany)" if one == "Germany" else "") + "."
        elif form == "1995":
            one, rest = rng.choice(["Sweden", "Finland"]), ["France", "Germany", "Spain", "Poland", "Romania"]
            ask_ = "Which of them, neutral during the Cold War, joined in 1995, soon after the Cold War ended?"
            why = f"{one} joined in 1995 with Austria; all three had stayed outside the Cold War alliances."
        else:
            one, rest = rng.choice(["Poland", "Romania"]), ["France", "Germany", "Spain", "Sweden", "Finland"]
            ask_ = "Which of them had a communist government until 1989 and joined in the enlargements of 2004 and 2007?"
            why = f"{one} joined in {EU_JOINED[one]}, after the fall of its communist government in 1989."
        letters = _lettered(rng, [one] + rng.sample(rest, 3))
        fig = _eu(letters, two=False)
        right = next(l for l, n in letters if n == one)
        return ask(rng, fig, f"The map shades the members of the European Union in {_AS_OF}. All four lettered states are members. {ask_}",
                   right, [(l, f"{l} marks {n}, which joined in {EU_JOINED[n]}" + (" as a founder." if EU_JOINED[n] == 1958 else "."))
                           for l, n in letters if l != right], sub="maps", tags=tags + [form], est=120, why=f"{right} marks {one}. {why}")
    form = rng.choice(["order", "order", "order", "left", "left", "cause"])
    if form == "order":
        latest = rng.random() < 0.5
        picks = rng.sample(["France", "Spain", "Sweden", "Poland", "Romania"], 4)                   # one from each of four rounds
        one = (max if latest else min)(picks, key=EU_JOINED.get)
        letters = _lettered(rng, picks)
        fig = _eu(letters, two=False)
        right = next(l for l, n in letters if n == one)
        return ask(rng, fig, f"The map shades the members of the European Union in {_AS_OF}. All four lettered states are members. Which of "
                             f"them joined {'most recently' if latest else 'first'}?", right,
                   [(l, f"{l} marks {n}, which joined in {EU_JOINED[n]}.") for l, n in letters if l != right], sub="maps",
                   tags=tags + ["order"], est=120, why=f"{right} marks {one}, which joined in {EU_JOINED[one]}. The others joined in "
                   + ", ".join(f"{EU_JOINED[n]} ({n})" for n in sorted(picks, key=EU_JOINED.get) if n != one) + ".")
    if form == "left":
        letters = _lettered(rng, ["United Kingdom"] + rng.sample(["Norway", "Türkiye", "Ukraine", "Belarus"], 3))
        fig = _eu(letters, two=False)
        right = next(l for l, n in letters if n == "United Kingdom")
        return ask(rng, fig, f"The map shades the members of the European Union in {_AS_OF}. None of the four lettered states is a member. "
                             "Which of them joined in 1973 and left in 2020?", right,
                   [(l, f"{l} marks {n}, which has never been a member.") for l, n in letters if l != right], sub="maps", tags=tags + ["left"],
                   est=120, why=f"{right} marks the United Kingdom, which joined in 1973 with Denmark and Ireland and left at the end of January 2020.")
    fig = _eu()
    right = "Most had been communist states until 1989–1991 and could apply only after that"
    wrong = [("Most had left the Union during the Cold War and were readmitted once it ended", "No state had left: these states had never been members."),
             ("Most had been members of NATO since 1949 and were admitted to the Union last", "None of them was in NATO before 1999; most had been in the Warsaw Pact or inside the Soviet Union."),
             ("Most had refused membership until the euro replaced their own currencies", "Joining the Union comes before adopting the euro, not after."),
             ("Most were neutral states that joined once the Soviet Union allowed them to", "The neutral states (Austria, Finland, Sweden) joined in 1995 and are in the lighter class."),
             ("Most had been colonies of the earlier members and joined on gaining independence", "These are European states; none was a colony of the earlier members.")]
    return ask(rng, fig, f"The map shows the European Union in {_AS_OF}. Which statement best explains why the strongly shaded states joined "
                         "later than the lightly shaded ones?", right, wrong, sub="maps", tags=tags + ["cause"], est=120,
               why="Eight of the ten states that joined in 2004, and Bulgaria and Romania in 2007, had been communist states or Soviet "
                   "republics. They applied after 1989 and were admitted once they met the Union's political and economic conditions.")
