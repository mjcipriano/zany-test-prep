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
import math
import random
import zlib
from fractions import Fraction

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
}


_LOOKS = {"choropleth": "A choropleth map shades each area by the class its value falls in",
          "dot": "A dot distribution map scatters dots that each stand for a fixed number",
          "graduated": "A graduated symbol map draws a symbol at each place, larger where the total is larger",
          "isoline": "An isoline map draws lines that join places with the same value"}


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
    """Four kinds of thematic map: name the kind; say what it is suited to show; name its weakness."""
    kind = rng.choice(list(_KINDS))
    fig = {"choropleth": lambda: _choropleth(rng)[-1], "dot": lambda: _dot_map(rng)[-1], "graduated": lambda: _graduated(rng),
           "isoline": lambda: _isolines(rng)}[kind]()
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
                    "isoline": "Each line joins places that have the same value"}[kind] + f": {'an' if name[0] in 'ai' else 'a'} {name}."
                   + {"easy": "", "medium": f" It is suited to this: {_KINDS[kind][2][0].lower() + _KINDS[kind][2][1:]}.",
                      "hard": f" Its weakness: {_KINDS[kind][1][0].lower() + _KINDS[kind][1][1:]}."}[d])
