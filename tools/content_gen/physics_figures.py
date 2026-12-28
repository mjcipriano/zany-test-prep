"""Graph and diagram families for AP Physics 1.

Every family draws its figure with the builders in ``figures.py`` and computes
its answer from the same numbers the figure is drawn from. The families are
registered in ``physics_gen.FAMILIES`` (this module holds no table of its
own); ``FIGURE_FAMILIES`` lists them for the stress test, the independent
check and the preview fixture (``tools/audit/physics_figures.py``).

Conventions: ``fn(rng, difficulty) -> body``; four options; the three tiers
of a family ask different things of the figure; a draw whose numbers would
make two options equal raises ``Degenerate`` and is drawn again. g is
10 m/s², as in the rest of the course, and a prompt that needs it says so.
The description (``alt``) of every figure starts with its data, because the
duplicate check reads the first characters of the figure, and uses a plain
hyphen for a minus sign (any other character outside ASCII counts as six
there).
"""
from __future__ import annotations

import functools
import math
import re
from fractions import Fraction

from . import figures as F, util
from .ap_core import Degenerate, by_rank, numeric_values, retrying, text

G = 10
USE_G = "Use g = 10 m/s²."
RHO_W = 1000
TRIG = {30: (0.5, 0.87), 37: (0.6, 0.8), 53: (0.8, 0.6)}  # angle: (sin, cos), as physics_gen.INCLINE
FIGURE_FAMILIES = []


# --------------------------------------------------------------------------- helpers

def n_(v) -> str:
    """A number as a student reads it: 3, −2, 2.5, 0.125, 1,200."""
    v = round(float(v), 3)
    s = f"{int(v):,}" if v == int(v) else f"{v:.3f}".rstrip("0").rstrip(".")
    return s.replace("-", "−")


def u_(v, unit) -> str:
    """A number with its unit: 12 m/s, 0.5π cm/s."""
    return f"{n_(v)}{'' if unit.startswith('π') else ' '}{unit}".strip()


def _one_pi(text) -> str:
    """π cm/s, not 1π cm/s. Done last, because by_rank compares options by their numbers."""
    return re.sub(r"(?<![\d.,])1(?=π)", "", str(text))


def family(kind):
    """Register a figure family. ``kind`` is "graph" or "diagram" (a tag).
    The wrapper redraws degenerate draws, tags the body with the family's
    own name (a mixed slot in the course table stamps its own) and writes the
    figure's description with ASCII minus signs."""
    def deco(fn):
        drawn = retrying(fn)

        @functools.wraps(fn)
        def run(rng, d):
            body = drawn(rng, d)
            fig = body["stimulus"]["figure"]
            fig["alt"] = fig["alt"].replace("−", "-")
            for tag in ("figure", kind, "fig:" + fn.__name__):
                if tag not in body["tags"]:
                    body["tags"].append(tag)
            return body
        FIGURE_FAMILIES.append(run)
        return run
    return deco


def mixed(name, *fns):
    """One slot of a skill's family list that draws from several figure
    families, so a lesson shows one figure in four whichever of them it is."""
    def fn(rng, d):
        return rng.choice(fns)(rng, d)
    fn.__name__ = name
    fn.parts = fns
    return fn


def ask(rng, fig, prompt, right, wrong, *, sub, why, tags=(), est=90, spare=()):
    """A question over text options. Options that are one number in one unit
    go through ``by_rank``; others are taken in a shuffled order. Fewer than
    three distinct wrong options is a degenerate draw. ``spare`` holds tidy
    wrong options to trade in when all three chosen are longer than the right
    answer (a round answer among unround ones gives itself away)."""
    right = str(right)
    seen, opts = {right}, []
    for w, note in wrong:
        w = str(w)
        if w not in seen:
            seen.add(w)
            opts.append((w, note))
    if len(opts) < 3:
        raise Degenerate(prompt)
    if numeric_values([right] + [o for o, _ in opts]) is None:
        chosen = rng.sample(opts, min(len(opts), util.OPTION_COUNT - 1))     # not one number in one unit: no rank to spread
    else:
        chosen = by_rank(rng, right, opts)
        taken = {right} | {o for o, _ in chosen}
        if all(len(o) > len(right) for o, _ in chosen) and rng.random() < 0.75:
            longest = max(chosen, key=lambda t: len(t[0]))
            value = lambda o: numeric_values([o])[0]
            side = value(longest[0]) < value(right)          # trade on the same side, so the answer keeps its rank
            short = [t for t in spare if t[0] not in taken and len(t[0]) <= len(right) and (value(t[0]) < value(right)) == side]
            if short:
                chosen = [t for t in chosen if t is not longest] + [rng.choice(short[:4])]
    return text(rng, prompt, _one_pi(right), [(_one_pi(o), note) for o, note in chosen], sub=sub, why=_one_pi(why), est=est, tags=list(tags), stim=F.stimulus(fig))


# What a wrong answer says that is the right one times a plain factor, or a step away from it.
_SLIPS = {2: "That is twice the answer. Look for a factor of ½ left out, or a 2 used twice.",
          0.5: "That is half of the answer. Look for a factor of ½ too many.",
          4: "That is four times the answer. Look for a square that was left out, or a 2 used twice.",
          0.25: "That is one fourth of the answer. Look for a factor of ½ used twice.",
          0.1: "That is one tenth of the answer. Check the decimal point, and whether g was left out.",
          0.2: "That is one fifth of the answer. Read the two axes again before you divide.",
          3: "That is three times the answer. Read the values from the figure again.",
          1.5: "That is one and a half times the answer. Read the values from the figure again."}
_READ = "Close, but a value was misread. Read the figure again, tick by tick."


def askq(rng, fig, prompt, val, unit, wrong, *, sub, why, tags=(), est=90):
    """A question whose answer is a number with a unit. ``wrong`` is
    ``(value, note)``; a wrong value equal to the right one is dropped, and
    so is a wrong value of zero that a formula happened to give."""
    v0 = float(val)
    opts = [(u_(v, unit), note) for v, note in wrong if abs(float(v) - v0) > 1e-9 and (float(v) != 0 or v0 <= 0)]
    if v0 <= 0:                                           # by_rank fills a short side only for a positive answer
        step = 1 if v0 == int(v0) else 0.5
        opts += [(u_(v0 + k * step, unit), "Close, but a value was misread. Check each reading and its sign against the figure.") for k in (1, -1, 2, -2, 3, -3)]
        spare = []
    else:                                                 # and it has nothing below a small whole number
        opts += [(u_(v0 * k, unit), _SLIPS[k]) for k in (0.5, 0.25, 0.1)]
        spare = [(u_(v, unit), next((note for k, note in _SLIPS.items() if abs(v - v0 * k) < 1e-9), _READ))
                 for v in (v0 * 2, v0 / 2, v0 * 3, v0 + 1, v0 - 1, v0 * 4, v0 + 2, v0 - 2, v0 * 1.5, v0 - 3, v0 / 4, v0 / 5, v0 - 0.5, v0 + 0.5)
                 if v > 0 and abs(v - v0) > 1e-9]
    return ask(rng, fig, prompt, u_(val, unit), opts, sub=sub, why=why, tags=tags, est=est, spare=spare)


def _iv(a, b) -> str:
    return f"From t = {n_(a)} s to t = {n_(b)} s"


def _axis_for(values, step, *, floor0=True, pad=0):
    """(lo, hi, step) covering ``values`` on multiples of ``step``."""
    lo = math.floor(min(values) / step) * step
    hi = math.ceil(max(values) / step) * step + pad
    if floor0:
        lo = min(lo, 0)
    if hi <= lo:
        hi = lo + 2 * step
    while (hi - lo) / step < 4:
        hi += step
    return (lo, hi, step)


def _interp(pts, t):
    """The value at ``t`` of the straight lines through ``pts``."""
    for (t0, y0), (t1, y1) in zip(pts, pts[1:]):
        if t0 <= t <= t1 and t1 > t0:
            return y0 + Fraction(y1 - y0) * Fraction(t - t0) / Fraction(t1 - t0)
    raise ValueError(t)


def _signed_area(pts, a, b):
    """Signed area between the straight lines through ``pts`` and the axis, and
    the unsigned area, from ``a`` to ``b`` (exact)."""
    signed = total = Fraction(0)
    for (t0, y0), (t1, y1) in zip(pts, pts[1:]):
        lo, hi = max(t0, a), min(t1, b)
        if hi <= lo:
            continue
        ya, yb = _interp([(t0, y0), (t1, y1)], lo), _interp([(t0, y0), (t1, y1)], hi)
        if ya * yb < 0:                                    # crosses the axis inside the piece
            tc = lo + (hi - lo) * ya / (ya - yb)
            parts = [ya * (tc - lo) / 2, yb * (hi - tc) / 2]
        else:
            parts = [(ya + yb) * (hi - lo) / 2]
        signed += sum(parts)
        total += sum(abs(p) for p in parts)
    return signed, total


# --------------------------------------------------------------------------- Unit 1: motion graphs

_MOVERS = ["cart", "toy car", "robot", "glider"]


def _xt(rng, segments=None):
    """A position-time graph of straight pieces: times, positions (even
    whole numbers, so every corner is on a grid line) and the velocities."""
    for _ in range(2000):
        n = segments or rng.choice([3, 4])
        durs = [rng.choice([1, 2, 2, 3]) for _ in range(n)]
        if not 6 <= sum(durs) <= 10:
            continue
        xs, vels = [rng.choice([-4, -2, 0, 0, 2, 4])], []
        for dt in durs:
            dx = rng.choice([-8, -6, -4, -2, 0, 2, 4, 6, 8])
            xs.append(xs[-1] + dx)
            vels.append(Fraction(dx, dt))
        if any(v.denominator > 2 for v in vels) or not all(-8 <= x <= 12 for x in xs):
            continue
        if len(set(vels)) < n or any(a == b for a, b in zip(vels, vels[1:])):
            continue
        times = [0]
        for dt in durs:
            times.append(times[-1] + dt)
        return times, xs, vels
    raise Degenerate("position graph")


def _xt_fig(thing, times, xs):
    return F.graph(f"Position of a {thing}", "Time (s)", "Position (m)", (0, times[-1], 1), _axis_for(xs, 2),
                   lines=[F.line("", list(zip(times, xs)))])


@family("graph")
def pf_position_time(rng, d):
    """A position-time graph: velocity as slope, greatest speed, turning round, distance."""
    thing = rng.choice(_MOVERS)
    intro = f"The graph shows the position of a {thing} that moves along a straight track. "
    sub, tags = "motion_graphs", ["kinematics", "position_time"]
    if d == "easy":
        times, xs, vels = _xt(rng)
        i = rng.choice([k for k, v in enumerate(vels) if v != 0])
        a, b, v = times[i], times[i + 1], vels[i]
        dx = xs[i + 1] - xs[i]
        wrong = [(-v, "Check whether the line rises or falls during that interval."),
                 (dx, "That is the change in position. Divide it by the time taken."),
                 (Fraction(1) / v, "Slope is the change in position divided by the change in time, not the other way up."),
                 (xs[i + 1], "That is the position at the end of the interval, not a velocity.")]
        if b and xs[i + 1]:
            wrong.append((Fraction(xs[i + 1], b), "Use the change in position and the change in time, not the readings themselves."))
        wrong += [(o, "That is the slope of a different part of the graph.") for o in vels if o not in (v, 0)]
        return askq(rng, _xt_fig(thing, times, xs), intro + f"What is the {thing}'s velocity from t = {a} s to t = {b} s?",
                    v, "m/s", wrong, sub=sub, tags=tags,
                    why=f"Velocity is the slope of the position-time graph: ({n_(xs[i + 1])} − {n_(xs[i])}) m ÷ ({b} − {a}) s = "
                        f"{n_(v)} m/s.".replace("− −", "+ "))
    if d == "medium":
        if rng.random() < 0.5:
            times, xs, vels = _xt(rng, 4)
            speeds = [abs(v) for v in vels]
            top = max(speeds)
            if speeds.count(top) > 1:
                raise Degenerate("two fastest")
            i = speeds.index(top)
            ivs = [_iv(times[k], times[k + 1]) for k in range(4)]
            notes = {k: ("The line is level there, so the " + thing + " is at rest." if vels[k] == 0 else
                         f"There the slope is {n_(vels[k])} m/s, a speed of {n_(abs(vels[k]))} m/s; a steeper part exists.")
                     for k in range(4)}
            return ask(rng, _xt_fig(thing, times, xs), intro + f"During which interval is the {thing}'s speed greatest?", ivs[i],
                       [(ivs[k], notes[k]) for k in range(4) if k != i], sub=sub, tags=tags,
                       why=f"Speed is the steepness of the position-time graph, whichever way it slopes. The steepest part is "
                           f"{ivs[i][0].lower() + ivs[i][1:]}, where the slope is {n_(vels[i])} m/s.")
        times, xs, vels = _xt(rng)
        turns = [k for k in range(1, len(vels)) if vels[k - 1] * vels[k] < 0]
        if len(turns) != 1 or 0 in vels:
            raise Degenerate("turns")
        t = times[turns[0]]
        wrong = [(tk, "The slope changes there but keeps its sign, so the direction of motion does not change.")
                 for tk in times[1:-1] if tk != t]
        wrong += [(tk, "The line keeps going the same way through that time.") for tk in range(1, times[-1]) if tk not in times]
        return ask(rng, _xt_fig(thing, times, xs), intro + f"At what time does the {thing} reverse its direction of motion?",
                   f"t = {t} s", [(f"t = {w} s", note) for w, note in wrong], sub=sub, tags=tags,
                   why=f"The {thing} reverses where the slope of the position-time graph changes sign. Before t = {t} s the "
                       f"slope is {n_(vels[turns[0] - 1])} m/s and after it the slope is {n_(vels[turns[0]])} m/s.")
    times, xs, vels = _xt(rng)
    if not any(a * b < 0 for a, b in zip(vels, vels[1:])) and not (min(vels) < 0 < max(vels)):
        raise Degenerate("no turn")
    T = times[-1]
    dist = sum(abs(b - a) for a, b in zip(xs, xs[1:]))
    disp = xs[-1] - xs[0]
    if rng.random() < 0.5:
        return askq(rng, _xt_fig(thing, times, xs), intro + f"What total distance does the {thing} travel from t = 0 to t = {T} s?",
                    dist, "m",
                    [(abs(disp), "That is the size of the displacement. The distance counts the path in both directions."),
                     (abs(xs[-1]), "That is the final position, not the distance covered."),
                     (max(xs) - min(xs), "That is the gap between the two extreme positions; some ground is covered more than once."),
                     (dist + abs(xs[0]), "Count only the changes in position, not the starting position itself."),
                     (dist - 2, "Add the size of every change in position."), (dist + 2, "Add the size of every change in position.")],
                    sub=sub, tags=tags + ["distance"],
                    why="Add the sizes of the changes in position on each straight part: "
                        + " + ".join(n_(abs(b - a)) for a, b in zip(xs, xs[1:]) if b != a) + f" = {n_(dist)} m.")
    avg = Fraction(disp, T)
    if avg.denominator not in (1, 2, 4, 5, 8, 10):
        raise Degenerate("average")
    mean = sum(vels) / len(vels)
    return askq(rng, _xt_fig(thing, times, xs), intro + f"What is the {thing}'s average velocity from t = 0 to t = {T} s?",
                avg, "m/s",
                [(Fraction(dist, T), "That is the average speed: total distance, not displacement, divided by the time."),
                 (mean, "The parts last different times, so their velocities cannot simply be averaged."),
                 (Fraction(xs[-1], T), "Use the change in position, not the final position."),
                 (-avg, "Displacement is the final position minus the first one."),
                 (disp, "That is the displacement. Divide it by the time."),
                 (max(vels, key=abs), "That is the velocity during one part only.")],
                sub=sub, tags=tags + ["average"],
                why=f"Average velocity is displacement divided by time: ({n_(xs[-1])} − {n_(xs[0])}) m ÷ {T} s = {n_(avg)} m/s."
                    .replace("− −", "+ "))


def _vt(rng, *, crossings, lo=-8, hi=12, pieces=None):
    """A velocity-time graph of straight pieces with corners on grid lines
    (even velocities, whole seconds). ``crossings`` is how many times the
    line must cross the time axis; every crossing falls on a whole second."""
    for _ in range(4000):
        n = pieces or rng.choice([3, 4])
        durs = [rng.choice([1, 2, 2, 3]) for _ in range(n)]
        if not 6 <= sum(durs) <= 10:
            continue
        vs, accs = [rng.choice(range(max(lo, -6), 9, 2))], []
        for dt in durs:
            a = rng.choice([-4, -3, -2, -1, 0, 0, 1, 2, 3, 4])
            vs.append(vs[-1] + a * dt)
            accs.append(a)
        if any(v % 2 or not lo <= v <= hi for v in vs) or any(a == b for a, b in zip(accs, accs[1:])):
            continue
        if sum(1 for a in accs if a) < 2:
            continue
        times = [0]
        for dt in durs:
            times.append(times[-1] + dt)
        cross, ok = [], True
        for k in range(n):
            v0, v1 = vs[k], vs[k + 1]
            if v0 * v1 < 0:
                if v0 % accs[k]:
                    ok = False
                cross.append(times[k] + Fraction(-v0, accs[k]))
            if v0 == 0 and v1 == 0:
                ok = False                                  # at rest for a while: "when does it reverse" has no single answer
        for k in range(1, n):                               # a corner on the axis: a crossing if the sign changes across it
            if vs[k] == 0:
                if vs[k - 1] * vs[k + 1] < 0:
                    cross.append(Fraction(times[k]))
                else:
                    ok = False                              # touches the axis and turns back
        if vs[0] == 0 or vs[-1] == 0 or not ok or len(cross) != crossings:
            continue
        return times, vs, accs, sorted(cross)
    raise Degenerate("velocity graph")


def _vt_fig(caption, times, vs, y_label="Velocity (m/s)"):
    return F.graph(caption, "Time (s)", y_label, (0, times[-1], 1), _axis_for(vs, 2), lines=[F.line("", list(zip(times, vs)))])


@family("graph")
def pf_velocity_time(rng, d):
    """A velocity-time graph: acceleration as slope, displacement as area, reversal."""
    thing = rng.choice(_MOVERS)
    intro = f"The graph shows the velocity of a {thing} that moves along a straight track. "
    sub, tags = "motion_graphs", ["kinematics", "velocity_time"]
    if d == "easy":
        times, vs, accs, _ = _vt(rng, crossings=rng.choice([0, 0, 1]))
        i = rng.choice([k for k, a in enumerate(accs) if a])
        a, t0, t1 = accs[i], times[i], times[i + 1]
        wrong = [(-a, "Check whether the line rises or falls during that interval."),
                 (vs[i + 1] - vs[i], "That is the change in velocity. Divide it by the time taken."),
                 (Fraction(1, a), "Slope is the change in velocity divided by the change in time, not the other way up."),
                 (vs[i + 1], "That is the velocity at the end of the interval, not an acceleration.")]
        if vs[i + 1]:
            wrong.append((Fraction(vs[i + 1], t1), "Use the change in velocity and the change in time, not the readings themselves."))
        wrong += [(o, "That is the slope of a different part of the graph.") for o in accs if o not in (a, 0)]
        return askq(rng, _vt_fig(f"Velocity of a {thing}", times, vs), intro + f"What is the {thing}'s acceleration from "
                    f"t = {t0} s to t = {t1} s?", a, "m/s²", wrong, sub=sub, tags=tags,
                    why=f"Acceleration is the slope of the velocity-time graph: ({n_(vs[i + 1])} − {n_(vs[i])}) m/s ÷ "
                        f"({t1} − {t0}) s = {n_(a)} m/s².".replace("− −", "+ "))
    pts = None
    if d == "medium":
        times, vs, accs, _ = _vt(rng, crossings=0, lo=0)
        pts = list(zip(times, vs))
        spans = [(i, j) for i in range(len(times)) for j in range(i + 1, len(times)) if any(accs[i:j]) and j - i <= 2]
        i, j = rng.choice(spans)
        t0, t1 = times[i], times[j]
        area = _signed_area(pts, t0, t1)[0]
        wrong = [(vs[j] * (t1 - t0), "That uses the final velocity for the whole interval. Find the area under the line."),
                 (vs[i] * (t1 - t0), "That uses the first velocity for the whole interval. Find the area under the line."),
                 (max(vs[i:j + 1]) * (t1 - t0), "That uses the greatest velocity for the whole interval."),
                 (abs(vs[j] - vs[i]) * (t1 - t0), "That multiplies the change in velocity by the time; the area reaches down to the time axis."),
                 (area / 2, "Add the whole area between the line and the time axis."),
                 (vs[j] * t1, "Use the length of the interval, not the clock reading at its end."),
                 (area + (t1 - t0), "Add the areas of the rectangles and triangles under the line."),
                 (area - (t1 - t0), "Add the areas of the rectangles and triangles under the line.")]
        return askq(rng, _vt_fig(f"Velocity of a {thing}", times, vs), intro + f"What is the {thing}'s displacement from "
                    f"t = {t0} s to t = {t1} s?", area, "m", wrong, sub=sub, tags=tags + ["area"],
                    why=f"Displacement is the area between the velocity-time graph and the time axis. From t = {t0} s to "
                        f"t = {t1} s that area is {n_(area)} m.")
    times, vs, accs, cross = _vt(rng, crossings=1)
    pts, T, tc = list(zip(times, vs)), times[-1], cross[0]
    fig = _vt_fig(f"Velocity of a {thing}", times, vs)
    signed, total = _signed_area(pts, 0, T)
    first = _signed_area(pts, 0, tc)[0]
    kind = rng.choice(["reverse", "displacement", "distance"])
    if kind == "reverse":
        wrong = [(tk, "The acceleration changes there. The direction of motion changes where the velocity changes sign.")
                 for tk in times[1:-1] if tk != tc]
        wrong += [(tk, "The velocity has the same sign just before and just after that time.") for tk in range(1, T) if tk != tc
                  and tk not in times]
        return ask(rng, fig, intro + f"At what time does the {thing} reverse its direction of motion?", f"t = {n_(tc)} s",
                   [(f"t = {n_(w)} s", note) for w, note in wrong], sub=sub, tags=tags + ["direction"],
                   why=f"The {thing} reverses when its velocity changes sign, which is where the graph crosses the time axis: "
                       f"t = {n_(tc)} s.")
    if kind == "displacement":
        return askq(rng, fig, intro + f"What is the {thing}'s displacement from t = 0 to t = {T} s?", signed, "m",
                    [(total, "That is the total distance. Area below the time axis counts as negative displacement."),
                     (first, "That is the displacement up to the moment the velocity changes sign."),
                     (signed - first, "That is the displacement after the velocity changes sign only."),
                     (-signed, "Area above the time axis is positive and area below it is negative."),
                     (vs[-1] * T, "That uses the final velocity for the whole time. Find the areas instead."),
                     (signed + 2, "Find the area of each triangle and rectangle, with its sign."),
                     (signed - 2, "Find the area of each triangle and rectangle, with its sign.")],
                    sub=sub, tags=tags + ["area"],
                    why=f"Displacement is the signed area: {n_(first)} m up to t = {n_(tc)} s and {n_(signed - first)} m after "
                        f"it, a total of {n_(signed)} m.")
    return askq(rng, fig, intro + f"What total distance does the {thing} travel from t = 0 to t = {T} s?", total, "m",
                [(abs(signed), "That is the size of the displacement. For distance, the areas above and below the axis both count as positive."),
                 (abs(first), "That is the distance up to the moment the velocity changes sign."),
                 (abs(signed - first), "That is the distance after the velocity changes sign only."),
                 (max(abs(v) for v in vs) * T, "That uses the greatest speed for the whole time."),
                 (total + 2, "Add the sizes of the areas above and below the time axis."),
                 (total - 2, "Add the sizes of the areas above and below the time axis.")],
                sub=sub, tags=tags + ["area", "distance"],
                why=f"Distance is the total area between the graph and the time axis, counted as positive on both sides: "
                    f"{n_(abs(first))} m + {n_(abs(signed - first))} m = {n_(total)} m.")


def _at(rng):
    """An acceleration-time graph of three level pieces."""
    for _ in range(2000):
        durs = [rng.choice([1, 2, 2, 3]) for _ in range(3)]
        accs = [rng.choice([-4, -3, -2, -1, 0, 1, 2, 3, 4]) for _ in range(3)]
        if not 5 <= sum(durs) <= 9 or any(a == b for a, b in zip(accs, accs[1:])) or accs.count(0) > 1:
            continue
        if not (min(accs) < 0 < max(accs)):
            continue
        times = [0, durs[0], durs[0] + durs[1], sum(durs)]
        return times, accs
    raise Degenerate("acceleration graph")


def _at_fig(thing, times, accs):
    pts = []
    for k, a in enumerate(accs):
        pts += [(times[k], a), (times[k + 1], a)]
    return F.graph(f"Acceleration of a {thing}", "Time (s)", "Acceleration (m/s²)", (0, times[-1], 1), (-4, 4, 1),
                   lines=[F.line("", pts)])


@family("graph")
def pf_accel_time(rng, d):
    """An acceleration-time graph: change in velocity as area."""
    thing = rng.choice(_MOVERS)
    times, accs = _at(rng)
    fig = _at_fig(thing, times, accs)
    intro = f"The graph shows the acceleration of a {thing} that moves along a straight track. "
    sub, tags = "motion_graphs", ["kinematics", "acceleration_time"]
    dvs = [a * (times[k + 1] - times[k]) for k, a in enumerate(accs)]
    T = times[-1]
    if d == "easy":
        i = rng.choice([k for k, a in enumerate(accs) if a])
        a, t0, t1 = accs[i], times[i], times[i + 1]
        wrong = [(a, "That is the acceleration. Multiply it by the length of the interval."),
                 (Fraction(a, t1 - t0), "The change in velocity is acceleration multiplied by time: the area, not a quotient."),
                 (-dvs[i], "Check whether the acceleration is positive or negative during that interval."),
                 (Fraction(dvs[i], 2), "The area under a level line is a rectangle, with no factor of one half."),
                 (a * t1, "Use the length of the interval, not the clock reading at its end.")]
        wrong += [(o, "That is the area for a different interval.") for o in dvs if o]
        wrong += [(dvs[i] + 1, "Multiply the acceleration by the length of the interval."), (dvs[i] - 1, "Multiply the acceleration by the length of the interval.")]
        return askq(rng, fig, intro + f"By how much does the {thing}'s velocity change from t = {t0} s to t = {t1} s?",
                    dvs[i], "m/s", wrong, sub=sub, tags=tags,
                    why=f"The change in velocity is the area under the acceleration-time graph: ({n_(a)} m/s²)({t1 - t0} s) = "
                        f"{n_(dvs[i])} m/s.")
    v0 = rng.choice([-6, -4, -2, 0, 2, 4, 6, 8])
    vs = [v0]
    for dv in dvs:
        vs.append(vs[-1] + dv)
    at0 = "is at rest" if v0 == 0 else f"has a velocity of {n_(v0)} m/s"
    if d == "medium":
        return askq(rng, fig, intro + f"The {thing} {at0} at t = 0. What is its velocity at t = {T} s?", vs[-1], "m/s",
                    [(sum(dvs), "That is the change in velocity. Add it to the velocity at t = 0."),
                     (v0 + sum(abs(x) for x in dvs), "Area below the time axis lowers the velocity; do not add it."),
                     (v0 + accs[-1] * T, "The acceleration changes; add the area of each rectangle."),
                     (v0 + sum(accs), "Multiply each acceleration by the time it lasts before adding."),
                     (v0 - sum(dvs), "Area above the time axis raises the velocity and area below it lowers the velocity."),
                     (vs[-1] + 2, "Add the area of each rectangle, with its sign, to the starting velocity."),
                     (vs[-1] - 2, "Add the area of each rectangle, with its sign, to the starting velocity.")],
                    sub=sub, tags=tags + ["area"],
                    why=f"Each rectangle's area is a change in velocity: " + ", ".join(f"{n_(x)} m/s" for x in dvs)
                        + f". Starting from {n_(v0)} m/s, the velocity at t = {T} s is {n_(vs[-1])} m/s.")
    speeds = [abs(v) for v in vs]
    top = max(speeds)
    if speeds.count(top) > 1 or speeds.index(top) in (0, 3):
        raise Degenerate("greatest speed at an end")
    return askq(rng, fig, intro + f"The {thing} {at0} at t = 0. What is the greatest speed it reaches during the {T} s shown?",
                top, "m/s",
                [(speeds[-1], "That is its speed at the end. Follow the velocity through each interval."),
                 (abs(v0) + sum(abs(x) for x in dvs), "Areas above and below the time axis change the velocity in opposite directions."),
                 (max(abs(x) for x in dvs), "That is the largest change in velocity; it is added to the velocity the " + thing + " already has."),
                 (abs(v0), "That is its speed at the start."),
                 (max(abs(a) for a in accs), "That is the largest acceleration, not a speed."),
                 (top + 2, "Find the velocity at the end of each interval and compare their sizes."),
                 (top - 2, "Find the velocity at the end of each interval and compare their sizes.")],
                sub=sub, tags=tags + ["area", "speed"],
                why=f"Adding each rectangle's area in turn gives velocities of " + ", ".join(n_(v) for v in vs)
                    + f" m/s at t = " + ", ".join(str(t) for t in times) + f" s. The largest in size is {n_(top)} m/s.")


# --------------------------------------------------------------------------- Unit 2: free-body diagrams

FORCE_KEY = {"FN": "the normal force", "Fg": "the gravitational force (the weight)", "Ff": "the friction force",
             "FT": "the tension force"}


def _key(*labels):
    """A sentence that says what the force names in a diagram stand for."""
    said = [f"{lab} is {FORCE_KEY[lab]}" for lab in labels]
    return "In the diagram, " + (", ".join(said[:-1]) + " and " + said[-1] if len(said) > 1 else said[0]) + ". "


def _tidy_wrong(wrong, places=1):
    """Keep the wrong values that are as round as the right answers are
    (a square root that does not come out would give itself away)."""
    return [(v, note) for v, note in wrong if abs(round(float(v), places) - float(v)) < 1e-9]


@family("diagram")
def pf_fbd_net(rng, d):
    """A free-body diagram with the size of every force: net force, acceleration, equilibrium."""
    sub, tags = "newtons_second_law", ["forces", "net_force"]
    if d == "easy":
        thing = rng.choice(["crate", "box", "sled", "trunk"])
        m = rng.choice([2, 3, 4, 5, 6, 8])
        a, b = rng.sample(range(6, 62, 2), 2)                      # pulls to the right and to the left
        big, small = max(a, b), min(a, b)
        way, other = ("to the right", "to the left") if a > b else ("to the left", "to the right")
        fig = F.free_body([(f"{m * G} N", 90, m * G), (f"{m * G} N", 270, m * G), (f"{a} N", 0, a), (f"{b} N", 180, b)],
                          body=f"{m} kg", surface="floor")
        net = big - small
        wrong = [(f"{net} N {other}", "The larger horizontal force decides the direction of the net force."),
                 (f"{big + small} N {way}", "Forces in opposite directions are subtracted, not added."),
                 (f"{big} N {way}", "The force in the other direction takes away from this one."),
                 (f"{small} N {other}", "That is the smaller force alone; subtract it from the larger one."),
                 (f"{n_(net / 2)} N {way}", "Subtract the opposing forces; nothing is halved."),
                 (f"{net + m * G} N {way}", "The vertical forces cancel each other and do not add to the horizontal ones.")]
        return ask(rng, fig, f"The diagram shows every force on a {m} kg {thing} on a level floor. Each arrow is labeled with "
                             f"the size of its force. What is the net force on the {thing}?", f"{net} N {way}", wrong,
                   sub=sub, tags=tags,
                   why=f"The upward and downward forces cancel ({m * G} N each). Horizontally, {big} N − {small} N = {net} N, "
                       f"{way}, the direction of the larger force.")
    if d == "medium":
        m = rng.choice([2, 4, 6, 8, 10])
        acc = rng.choice([Fraction(1, 2), 1, Fraction(3, 2), 2, Fraction(5, 2), 3, Fraction(7, 2), Fraction(9, 2)])
        if (m * Fraction(acc)).denominator != 1:
            raise Degenerate("net force off the whole newtons")
        net = int(m * acc)
        if rng.random() < 0.5:
            thing = rng.choice(["crate", "box", "sled", "trunk"])
            b = rng.choice(range(4, 40, 2))
            a = b + net
            fig = F.free_body([(f"{m * G} N", 90, m * G), (f"{m * G} N", 270, m * G), (f"{a} N", 0, a), (f"{b} N", 180, b)],
                              body=f"{m} kg", surface="floor")
            wrong = [(Fraction(a, m), f"That uses the {a} N force alone. Subtract the opposing {b} N force first."),
                     (Fraction(a + b, m), "Forces in opposite directions are subtracted, not added."),
                     (Fraction(net, m * G), "Divide the net force by the mass, not by the weight."),
                     (net, "That is the net force in newtons. Divide it by the mass."),
                     (Fraction(m, net), "Acceleration is net force divided by mass, not mass divided by net force."),
                     (Fraction(b, m), f"That uses the {b} N force alone.")]
            return askq(rng, fig, f"The diagram shows every force on a {m} kg {thing} on a level floor. Each arrow is labeled "
                                  f"with the size of its force. What is the magnitude of the {thing}'s acceleration?", acc, "m/s²",
                        _tidy_wrong(wrong), sub=sub, tags=tags + ["acceleration"],
                        why=f"The vertical forces cancel. The net force is {a} N − {b} N = {net} N, so a = F_net/m = "
                            f"{net}/{m} = {n_(acc)} m/s².")
        thing = rng.choice(["bucket", "crate", "lamp", "elevator car"])
        up = rng.random() < 0.6
        t = m * G + net if up else m * G - net
        if t <= 0:
            raise Degenerate("tension")
        fig = F.free_body([(f"{t} N", 90, t), (f"{m * G} N", 270, m * G)], body=f"{m} kg")
        wrong = [(Fraction(t, m), "That uses the upward force alone. Subtract the weight first."),
                 (Fraction(t + m * G, m), "Forces in opposite directions are subtracted, not added."),
                 (G, "That would be free fall. The cable also pulls on it."),
                 (Fraction(net, m * G), "Divide the net force by the mass, not by the weight."),
                 (net, "That is the net force in newtons. Divide it by the mass."),
                 (Fraction(m, net), "Acceleration is net force divided by mass, not mass divided by net force.")]
        return askq(rng, fig, f"A {m} kg {thing} hangs from a cable. The diagram shows the two forces on it, each labeled "
                              f"with its size. What is the magnitude of the {thing}'s acceleration?", acc, "m/s²", _tidy_wrong(wrong),
                    sub=sub, tags=tags + ["acceleration"],
                    why=f"The net force is the difference between the two forces: {max(t, m * G)} N − {min(t, m * G)} N = "
                        f"{net} N, {'upward' if up else 'downward'}. Then a = F_net/m = {net}/{m} = {n_(acc)} m/s².")
    # hard: forces along both axes on a puck seen from above; is it in equilibrium?
    k = rng.choice([2, 5, 10])
    if rng.random() < 0.3:
        nx = ny = 0
    else:
        nx, ny = rng.choice([(3, 4), (4, 3), (6, 8), (8, 6), (5, 12), (12, 5), (3, 0), (0, 4), (6, 0), (0, 8)])
        nx, ny = nx * k * rng.choice([1, -1]), ny * k * rng.choice([1, -1])
        if max(abs(nx), abs(ny)) > 60:
            nx, ny = nx // k, ny // k
    left, down = rng.choice(range(10, 50, 5)), rng.choice(range(10, 50, 5))
    right_, up_ = left + nx, down + ny
    if min(right_, up_) <= 0:
        raise Degenerate("sizes")
    fig = F.free_body([(f"{up_} N", 90, up_), (f"{down} N", 270, down), (f"{right_} N", 0, right_), (f"{left} N", 180, left)],
                      shape="dot")
    net = math.hypot(nx, ny)
    yes = "Yes: the net force on it is zero"
    no = lambda v: f"No: the net force on it is {n_(v)} N"
    prompt = ("A puck slides on a level sheet of ice with negligible friction. The diagram shows the puck from above, with "
              "every horizontal force on it; each arrow is labeled with the size of its force. Is the puck in equilibrium?")
    total = up_ + down + right_ + left
    if net == 0:
        wrong = [(no(total), "Forces in opposite directions cancel; they are not all added together."),
                 (no(right_ + left), "The two forces along that line point in opposite directions, so they cancel."),
                 (no(abs(right_ - up_) or up_), "Compare each force with the one opposite to it, not with the one beside it."),
                 (no(up_ + down), "The two forces along that line point in opposite directions, so they cancel.")]
        return ask(rng, fig, prompt, yes, wrong, sub=sub, tags=tags + ["equilibrium"],
                   why=f"Each force is canceled by an equal force in the opposite direction ({right_} N with {left} N, and "
                       f"{up_} N with {down} N), so the net force is zero and the puck is in equilibrium.")
    wrong = [(yes, "The forces along at least one line do not cancel, so a net force remains."),
             (no(abs(nx) + abs(ny)), "The two leftover forces are at right angles; combine them with the Pythagorean theorem."),
             (no(total), "Forces in opposite directions are subtracted first; they are not all added together."),
             (no(abs(nx) or abs(ny)), "That is the leftover force along one line only; there is one along the other line too."),
             (no(abs(ny) or abs(nx)), "That is the leftover force along one line only; there is one along the other line too."),
             (no(net / 2), "Subtract the opposing forces, then combine the two leftover forces."),
             (no(net * 2), "Subtract the opposing forces, then combine the two leftover forces.")]
    return ask(rng, fig, prompt, no(net), wrong, sub=sub, tags=tags + ["equilibrium"],
               why=f"Along one line the leftover force is {abs(nx)} N and along the other it is {abs(ny)} N. "
                   + (f"At right angles these combine to √({abs(nx)}² + {abs(ny)}²) = {n_(net)} N" if nx and ny else
                      f"The net force is {n_(net)} N") + ", which is not zero, so the puck is not in equilibrium.")


# scene: (sentence, surface ("floor", None or "ramp"), shape, moving-direction words, forces by kind)
def _scene(rng):
    th = rng.choice([30, 37, 53])
    c = TRIG[th][1]
    scenes = [
        ("pull", "A {t} is pulled to the right by a level rope across a rough floor at constant speed.", "floor", "box",
         {"FN": (90, 2), "Fg": (270, 2), "FT": (0, 1.3), "Ff": (180, 1.3)}, rng.choice(["crate", "sled", "trunk"])),
        ("down", "A {t} slides down a rough ramp.", th, "box",
         {"FN": (90 + th, 2 * c), "Fg": (270, 2), "Ff": (th, 0.8)}, rng.choice(["block", "crate", "box"])),
        ("rest", "A {t} stays at rest on a rough ramp.", th, "box",
         {"FN": (90 + th, 2 * c), "Fg": (270, 2), "Ff": (th, 2 * TRIG[th][0])}, rng.choice(["block", "crate", "box"])),
        ("slow", "A {t} slides to the right across a rough level floor and slows down. Nothing is pushing or pulling it "
                 "along the floor.", "floor", "box",
         {"FN": (90, 2), "Fg": (270, 2), "Ff": (180, 1.2)}, rng.choice(["crate", "box", "book"])),
        ("tow", "A {t} is pulled up a rough ramp at constant speed by a rope parallel to the ramp.", th, "box",
         {"FN": (90 + th, 2 * c), "Fg": (270, 2), "FT": (th, 1.9), "Ff": (th + 180, 0.6)}, rng.choice(["sled", "crate", "cart"])),
    ]
    key, sentence, surface, shape, forces, thing = rng.choice(scenes)
    return key, sentence.format(t=thing), surface, shape, forces, thing, th


def _dir_words(angle, th):
    a = angle % 360
    if a in (0, 90, 180, 270):
        return {0: "to the right", 90: "straight up", 180: "to the left", 270: "straight down"}[a]
    if a == th:
        return "up the ramp"
    if a == th + 180:
        return "down the ramp"
    if a == 90 + th:
        return "away from the ramp, at a right angle to it"
    return "into the ramp, at a right angle to it"


_KIND_WORDS = {"FN": "A normal force", "Fg": "A gravitational force", "Ff": "A friction force", "FT": "A tension force"}


@family("diagram")
def pf_fbd_missing(rng, d):
    """A free-body diagram with a fault: a missing force, a force drawn the wrong way, a force that does not exist."""
    sub, tags = "force_concepts", ["forces", "free_body"]
    if d == "easy":
        key, sentence, surface, shape, forces, thing, th = _scene(rng)
        gone = rng.choice(list(forces))
        shown = {k: v for k, v in forces.items() if k != gone}
        fig = F.free_body([(k, a, s) for k, (a, s) in shown.items()], surface=surface, shape=shape)
        opt = lambda k: f"{_KIND_WORDS[k]} that points {_dir_words(forces[k][0], th)}"
        wrong = [(opt(k), f"That force is already in the diagram, labeled {k}.") for k in shown]
        moving = {"pull": "to the right", "down": "down the ramp", "slow": "to the right", "tow": "up the ramp"}.get(key)
        if moving and not (gone in ("FT",) and key in ("pull", "tow")):
            wrong.append((f"A force of motion that points {moving}", "Motion is not a force. Every force on the " + thing
                          + " is a push or pull from another object."))
        into = "straight down" if surface == "floor" else "into the ramp, at a right angle to it"
        if gone != "FN":
            wrong.append((f"A normal force that points {into}", f"That force acts on the surface, not on the {thing}."))
        else:
            wrong.append((f"A normal force that points {into}", f"The surface pushes the {thing} away from itself, not into itself."))
        return ask(rng, fig, f"{sentence} A student draws the diagram of the forces on the {thing} but leaves one force out. "
                             + _key(*shown) + "Which force is missing?", opt(gone), wrong, sub=sub, tags=tags,
                   why=f"The forces on the {thing} are " + ", ".join(f"{FORCE_KEY[k]} ({k})" for k in forces)
                       + f". The diagram lacks {FORCE_KEY[gone]}, which points {_dir_words(forces[gone][0], th)}.")
    if d == "medium":
        while True:
            key, sentence, surface, shape, forces, thing, th = _scene(rng)
            faults = []
            if surface != "floor":
                faults += [("FN", 90, "A normal force is at a right angle to the surface. On a ramp that is not straight up."),
                           ("Fg", 270 + th, "Gravity pulls straight down, toward the Earth, whatever the slope of the surface.")]
            if key in ("down", "slow"):
                faults.append(("Ff", forces["Ff"][0] + 180, "Kinetic friction points opposite to the direction of sliding."))
            if key == "rest":
                faults.append(("Ff", forces["Ff"][0] + 180, "Static friction must point up the ramp to hold the block against "
                                                             "the pull of gravity down the ramp."))
            if faults:                                      # the level pull has no fault that can be drawn without two arrows overlapping
                faults.append((None, None, ""))
                break
        bad, angle, reason = rng.choice(faults)
        drawn = {k: ((angle % 360, s) if k == bad else (a, s)) for k, (a, s) in forces.items()}
        fig = F.free_body([(k, a, s) for k, (a, s) in drawn.items()], surface=surface, shape=shape)
        name = lambda k: f"{k}, {FORCE_KEY[k]}"
        none = "None of them: every arrow points the right way"
        options = [name(k) for k in forces] + [none]
        right = name(bad) if bad else none
        notes = {name(k): f"{k} points {_dir_words(forces[k][0], th)}, as it should." for k in forces}
        notes[none] = "One arrow points the wrong way. Check each force's direction against its cause."
        return ask(rng, fig, f"{sentence} A student draws this diagram of the forces on the {thing}. " + _key(*forces)
                             + "Which force, if any, is drawn in the wrong direction?", right,
                   [(o, notes[o]) for o in options if o != right], sub=sub, tags=tags,
                   why=(reason + f" In the diagram {bad} points {_dir_words(angle % 360, th)}; it should point "
                        f"{_dir_words(forces[bad][0], th)}.") if bad else
                       "Each force points as it should: " + "; ".join(f"{k} {_dir_words(forces[k][0], th)}" for k in forces) + ".")
    # hard: an arrow for a force that does not exist
    th = rng.choice([30, 37, 53])
    scenes = [
        ("A {t} slides to the right across a rough level floor after a shove. The hand is no longer touching it.", "floor", "box",
         {"FN": (90, 2), "Fg": (270, 2), "Ff": (180, 1.1)}, 0, rng.choice(["crate", "box", "book"]), "to the right"),
        ("A {t} glides to the right at constant velocity across level ice with negligible friction.", "floor", "box",
         {"FN": (90, 2), "Fg": (270, 2)}, 0, rng.choice(["puck", "curling stone", "sled"]), "to the right"),
        ("A {t} thrown straight up is still on its way up. Air resistance is negligible.", None, "dot",
         {"Fg": (270, 2)}, 90, rng.choice(["ball", "stone", "set of keys"]), "upward"),
        ("A {t} slides up a rough ramp after a shove. The hand is no longer touching it.", th, "box",
         {"FN": (90 + th, 2 * TRIG[th][1]), "Fg": (270, 2), "Ff": (th + 180, 0.8)}, th, rng.choice(["block", "crate", "box"]),
         "up the ramp"),
    ]
    sentence, surface, shape, forces, ahead, thing, way = rng.choice(scenes)
    sentence = sentence.format(t=thing)
    extra = rng.random() < 0.6
    drawn = dict(forces)
    if extra:
        drawn["F"] = (ahead, 1.4)
    fig = F.free_body([(k, a, s) for k, (a, s) in drawn.items()], surface=surface, shape=shape)
    remove = f"Remove F, because nothing pushes the {thing} {way} any more"
    keep = "Make no change, because every force is already shown correctly"
    add = f"Add a force F that points {way}, the direction of the motion"
    if extra:
        right = remove
        wrong = [(keep, f"After release nothing touches the {thing} to push it {way}. An object keeps moving without a forward force."),
                 (f"Lengthen F until it is longer than the force that opposes it", "F does not exist at all, so no length is right for it."),
                 ("Remove Fg, because gravity does not act on a moving object", "Gravity acts on every object near the Earth, moving or not.")]
        if "Ff" in forces:
            wrong.append((f"Turn Ff round so that it points {way}, the way the {thing} moves", "Kinetic friction opposes the sliding, so Ff already points the right way."))
        else:
            wrong.append((f"Add a second force, equal to F, that points the opposite way", "The fault is F itself, a force with no object to exert it."))
        why = (f"Every force needs an object that exerts it. After release nothing pushes the {thing} {way}, so F does not "
               f"exist; the {thing} keeps moving because of its inertia. The other forces are drawn correctly.")
    else:
        right = keep
        wrong = [(add, f"Nothing touches the {thing} to push it {way}. It keeps moving because of its inertia, not because of a force."),
                 ("Remove Fg, because gravity does not act on a moving object", "Gravity acts on every object near the Earth, moving or not.")]
        if "Ff" in forces:
            wrong.append((f"Turn Ff round so that it points {way}, the way the {thing} moves", "Kinetic friction opposes the sliding, so Ff already points the right way."))
        if "FN" in forces:
            wrong.append(("Remove FN, because a surface pushes only on objects at rest", "A surface pushes on any object pressed against it."))
        else:
            wrong.append((f"Add a normal force that points {way}, along the motion", f"No surface touches the {thing}, so there is no normal force."))
        wrong.append((f"Add a force of inertia that points {way}, along the motion", "Inertia is a property of the object, not a force on it."))
        why = (f"The diagram already shows every force on the {thing}: " + ", ".join(f"{FORCE_KEY.get(k, k)} ({k})" for k in forces)
               + f". No force points {way}; the {thing} keeps moving because of its inertia.")
    labels = [k for k in drawn if k in FORCE_KEY]
    return ask(rng, fig, f"{sentence} A student draws this diagram of the forces on the {thing}. " + _key(*labels)
                         + ("F is a force the student has added. " if extra else "")
                         + "Which change, if any, makes the diagram correct?", right, wrong, sub=sub, tags=tags + ["inertia"], why=why)


def _dg(elements, alt, height, caption=None):
    return F.diagram(elements, alt=alt.replace("−", "-"), height=height, caption=caption)


@family("diagram")
def pf_fbd_two_block(rng, d):
    """Two blocks joined by a string: acceleration of the system, tension in the string."""
    sub, tags = "systems", ["forces", "systems"]
    if d != "hard" and rng.random() < 0.5:
        # two blocks on a frictionless floor, the right-hand one pulled by a force
        m1, m2 = rng.choice([1, 2, 3, 4, 5, 6]), rng.choice([1, 2, 3, 4, 5, 6])
        a = rng.choice([1, 2, 3, 4, 5, Fraction(1, 2), Fraction(3, 2), Fraction(5, 2), Fraction(7, 2)])
        pull = (m1 + m2) * a
        if m1 == m2 or Fraction(pull).denominator != 1 or Fraction(m1 * a).denominator != 1:
            raise Degenerate("masses")
        pull = int(pull)
        fig = _dg([F.segment((16, 100), (284, 100), line_width=2.2),
                   F.rect(40, 70, 56, 30, f"{m1} kg", fill="muted"), F.rect(140, 70, 56, 30, f"{m2} kg", fill="muted"),
                   F.segment((96, 85), (140, 85)), F.force((196, 85), 0, 44, f"{pull} N")],
                  f"{m1} kg block on the left and {m2} kg block on the right, side by side on a level floor and joined by a "
                  f"level string. An arrow labeled {pull} N pulls the {m2} kg block to the right, away from the other block.", 118)
        lead = ("Two blocks joined by a light string rest on a level floor with negligible friction. A horizontal force "
                "pulls the right-hand block, as the diagram shows. ")
        if d == "easy":
            return askq(rng, fig, lead + "What is the acceleration of the blocks?", a, "m/s²",
                        _tidy_wrong([(Fraction(pull, m2), "The force has to accelerate both blocks, not only the one it touches."),
                                     (Fraction(pull, m1), "The force has to accelerate both blocks; divide by the total mass."),
                                     (pull, "That is the force in newtons. Divide it by the total mass."),
                                     (Fraction(pull, (m1 + m2) * G), "Divide by the total mass, not by the total weight."),
                                     (Fraction(pull, abs(m2 - m1)), "Add the masses; do not subtract them.")]),
                        sub=sub, tags=tags, why=f"The blocks move together, so a = F/(m₁ + m₂) = {pull}/({m1} + {m2}) = {n_(a)} m/s².")
        return askq(rng, fig, lead + "What is the tension in the string between the blocks?", m1 * a, "N",
                    [(pull, "The string only has to accelerate the left-hand block, so its tension is less than the applied force."),
                     (m2 * a, f"That is the net force on the {m2} kg block. The string pulls the {m1} kg block."),
                     (Fraction(pull, 2), "The force is shared in proportion to the masses, not equally."),
                     (m1 * G, "That is the left-hand block's weight, which the floor supports."),
                     (pull + m1 * a, "The tension is the net force on the left-hand block alone.")],
                    sub=sub, tags=tags + ["tension"],
                    why=f"Both blocks accelerate at a = {pull}/({m1} + {m2}) = {n_(a)} m/s². The string is the only horizontal "
                        f"force on the {m1} kg block, so T = ({m1})({n_(a)}) = {n_(m1 * a)} N.")
    # a block on a table joined over a pulley to a hanging block
    for _ in range(200):
        m1, m2 = rng.choice([1, 2, 3, 4, 6, 8]), rng.choice([1, 2, 3, 4, 6])
        if d == "hard":
            a = Fraction(rng.choice([1, 2, 3, 4]))
            f = m2 * G - (m1 + m2) * a
        else:
            f, a = 0, Fraction(m2 * G, m1 + m2)
        if a.denominator <= 2 and f >= 0 and (d != "hard" or f >= 2):
            break
    else:
        raise Degenerate("masses")
    els = [F.segment((20, 80), (196, 80), line_width=2.2), F.segment((36, 80), (36, 150)), F.segment((196, 80), (196, 150)),
           F.rect(64, 50, 56, 30, f"{m1} kg", fill="muted"), F.segment((120, 65), (204, 65)), F.circle(204, 73, 8),
           F.segment((196, 80), (204, 73)), F.segment((212, 73), (212, 108)), F.rect(190, 108, 44, 30, f"{m2} kg", fill="muted")]
    alt = (f"{m1} kg block on a level table, " + (f"with an arrow labeled {n_(f)} N pointing left on it, " if f else "")
           + f"{m2} kg block hanging: a string runs level from the block on the table to a pulley at the table's edge and "
             f"then straight down to the hanging block.")
    if f:
        els.append(F.force((64, 65), 180, 30, f"{n_(f)} N"))
    fig = _dg(els, alt, 156)
    lead = (f"A block on a level table is joined by a light string over a light pulley that turns freely to a hanging block, as the "
            f"diagram shows. " + (f"The arrow shows the friction force on the block on the table. " if f else
                                  "Friction between the block and the table is negligible. "))
    t = m1 * a + f
    if d == "easy" or (d == "hard" and rng.random() < 0.5):
        return askq(rng, fig, lead + f"What is the magnitude of the acceleration of the blocks? {USE_G}", a, "m/s²",
                    [(G, "The hanging block is not in free fall: the string holds it back."),
                     (Fraction(m2 * G - f, m1), "The net force accelerates both blocks; divide by the total mass."),
                     (Fraction(m2 * G, m1 + m2) if f else Fraction(m1 * G, m1 + m2),
                      "Subtract the friction force from the hanging block's weight." if f else "The weight that drives the motion is the hanging block's."),
                     (Fraction(abs(m2 - m1) * G, m1 + m2), "The block on the table does not pull against the hanging block with its weight."),
                     (Fraction(m2 * G - f, m2), "The net force accelerates both blocks; divide by the total mass."),
                     (Fraction(m2 * G + f, m1 + m2), "Friction opposes the motion, so it is subtracted.")],
                    sub=sub, tags=tags,
                    why=f"Treat the two blocks as one system. The net force along the string is "
                        + (f"({m2})(10) − {n_(f)} = {n_(m2 * G - f)} N" if f else f"the hanging block's weight, ({m2})(10) = {m2 * G} N")
                        + f", and it accelerates {m1} + {m2} = {m1 + m2} kg: a = {n_(a)} m/s².")
    return askq(rng, fig, lead + f"What is the tension in the string? {USE_G}", t, "N",
                [(m2 * G, "The tension equals the hanging block's weight only if that block is not accelerating."),
                 (m1 * G, "That is the weight of the block on the table, which the table supports."),
                 (m1 * a, "The string must also overcome the friction force on the block it pulls."),
                 (m2 * a, "That is the net force on the hanging block, not the tension."),
                 (m2 * G - f, "That is the net force on the whole system."),
                 ((m1 + m2) * a, "That is the net force on the whole system."),
                 (m2 * G + m2 * a, "The hanging block accelerates downward, so the tension is less than its weight.")],
                sub=sub, tags=tags + ["tension"],
                why=f"The system's acceleration is {n_(a)} m/s². For the hanging block, ({m2})(10) − T = ({m2})({n_(a)}), so "
                    f"T = {n_(t)} N." + (f" (For the block on the table, T − {n_(f)} = ({m1})({n_(a)}) gives the same value.)" if f else
                                         f" (For the block on the table, T = ({m1})({n_(a)}) gives the same value.)"))


@family("diagram")
def pf_fbd_incline(rng, d):
    """A free-body diagram of a block on a ramp: normal force, acceleration, coefficient of friction."""
    sub, tags = "inclines", ["forces", "incline"]
    th = rng.choice([30, 37, 53] if d != "hard" else [37, 53])
    s, c = TRIG[th]
    m = rng.choice([2, 4, 5, 6, 8, 10])
    w = m * G
    trig = f"(sin {th}° = {s} and cos {th}° = {c}.) {USE_G}"
    if d == "easy":
        rough = rng.random() < 0.5
        forces = [("FN", 90 + th, w * c), ("Fg", 270, w)] + ([("Ff", th, w * s)] if rough else [])
        fig = F.free_body(forces, body=f"{m} kg", surface=th)
        return askq(rng, fig, f"The diagram shows the forces on a {m} kg block "
                              + ("that stays at rest on a rough ramp. " if rough else "that slides down a ramp with negligible friction. ")
                              + _key(*[f[0] for f in forces]) + f"What is the size of the normal force? {trig}", w * c, "N",
                    _tidy_wrong([(w, "That is the block's weight. Only the part of it at a right angle to the ramp is balanced by the normal force."),
                                 (w * s, "That is the part of the weight along the ramp. The normal force balances the part at a right angle to it."),
                                 (m * c, "The weight is mg, so include g."), (w / c, "Multiply the weight by cos θ; do not divide by it."),
                                 (w * c / 2, "The normal force is the whole of mg cos θ."), (w * (1 - c), "Multiply the weight by cos θ; do not subtract."),
                                 (m, "That is the mass in kilograms, not a force.")]),
                    sub=sub, tags=tags + ["normal_force"],
                    why=f"At a right angle to the ramp the block does not accelerate, so FN = mg cos θ = ({m})(10)({c}) = "
                        f"{n_(w * c)} N.")
    if d == "medium":
        a = rng.choice([x for x in (1, 2, 3, 4, 5, 6) if x < G * s])
        f = m * (G * s - a)
        fig = F.free_body([("FN", 90 + th, w * c), ("Fg", 270, w), (f"{n_(f)} N", th, f)], body=f"{m} kg", surface=th)
        return askq(rng, fig, f"The diagram shows the forces on a {m} kg block that slides down a rough ramp. " + _key("FN", "Fg")
                              + f"The friction force is labeled with its size. What is the block's acceleration? {trig}", a, "m/s²",
                    [(G * s, "That ignores friction. Subtract the friction force from the part of the weight along the ramp."),
                     (Fraction(w - f).limit_denominator(100) / m, "Only the part of the weight along the ramp, mg sin θ, pulls the block down it."),
                     (G * c - Fraction(f).limit_denominator(100) / m, "The part of the weight along the ramp is mg sin θ, not mg cos θ."),
                     (G * s + Fraction(f).limit_denominator(100) / m, "Friction opposes the sliding, so it is subtracted."),
                     (Fraction(f).limit_denominator(100) / m, "That is the friction force divided by the mass. Use the net force along the ramp."),
                     (G, "That would be free fall.")],
                    sub=sub, tags=tags + ["acceleration"],
                    why=f"Along the ramp, mg sin θ − Ff = ma: ({m})(10)({s}) − {n_(f)} = {n_(w * s - f)} N, so a = "
                        f"{n_(w * s - f)}/{m} = {a} m/s².")
    a = rng.choice([x for x in ((1, 2, 3, 4, 5) if th == 37 else (2, 3.5, 5, 6.5))])
    mu = (G * s - a) / (G * c)
    fig = F.free_body([("FN", 90 + th, w * c), ("Fg", 270, w), ("Ff", th, mu * w * c)], body=f"{m} kg", surface=th)
    return askq(rng, fig, f"The diagram shows the forces on a {m} kg block that slides down a rough ramp with an acceleration of "
                          f"{n_(a)} m/s². " + _key("FN", "Fg", "Ff") + f"What is the coefficient of kinetic friction between the "
                          f"block and the ramp? {trig}", mu, "",
                [((G * s - a) / G, "Divide the friction force by the normal force, mg cos θ, not by the weight."),
                 (a / (G * c), "Friction is what is left of mg sin θ after the net force ma is taken away."),
                 (s / c, "That is tan θ, the value for sliding at constant speed. This block accelerates."),
                 ((G * s - a) / (G * s), "Divide the friction force by the normal force, mg cos θ."),
                 (a / G, "That compares the acceleration with g; the coefficient is friction divided by normal force."),
                 (mu * 2, "Find Ff = mg sin θ − ma, then divide by FN = mg cos θ."), (mu / 2, "Find Ff = mg sin θ − ma, then divide by FN = mg cos θ.")],
                sub=sub, tags=tags + ["friction"],
                why=f"Along the ramp, mg sin θ − Ff = ma, so Ff = ({m})(10)({s}) − ({m})({n_(a)}) = {n_(w * s - m * a)} N. "
                    f"FN = mg cos θ = {n_(w * c)} N. μ = Ff/FN = {n_(mu)}.")


@family("diagram")
def pf_fbd_angle(rng, d):
    """A block pulled along a floor by a rope at an angle: components, normal force, acceleration."""
    sub, tags = "friction", ["forces", "components"]
    th = rng.choice([37, 53])
    s, c = TRIG[th]
    for _ in range(200):
        m = rng.choice([4, 5, 6, 8, 10, 12])
        p = rng.choice([10, 20, 30, 40, 50, 60])
        w = m * G
        px, py = round(p * c), round(p * s)
        acc = rng.choice([Fraction(1, 2), 1, Fraction(3, 2), 2, Fraction(5, 2), 3])
        f = px - m * acc
        if w - py >= 10 and (d != "hard" or (f >= 2 and f == int(f))):
            break
    else:
        raise Degenerate("pull")
    n = w - py
    forces = [("FN", 90, n), ("Fg", 270, w), (f"{p} N", th, p)]
    if d == "hard":
        forces.append((f"{n_(f)} N", 180, float(f)))
    fig = F.free_body(forces, body=f"{m} kg", surface="floor")
    fig["elements"] += [F.segment((175, 112), (216, 112), stroke="muted", dashed=True, line_width=1.2),
                        F.arc(150, 112, 44, 0, th, f"{th}°", stroke="muted")]
    fig["alt"] = (f"{p} N pull at {th}° above the horizontal, up and to the right; FN points straight up; Fg points straight down"
                  + (f"; {n_(f)} N points to the left" if d == "hard" else "")
                  + f". These are the forces on the box marked {m} kg, which rests on a level surface. The {th}° angle between "
                    f"the pull and the horizontal is marked.")
    if F.validate(fig):
        raise ValueError(F.validate(fig))
    lead = (f"A {m} kg crate on a level floor is pulled by a rope at {th}° above the horizontal. The diagram shows the forces on "
            f"the crate; the pull is labeled with its size. " + _key("FN", "Fg"))
    trig = f"(sin {th}° = {s} and cos {th}° = {c}.)"
    if d == "easy":
        which = rng.choice(["horizontal", "vertical"])
        val, other = (px, py) if which == "horizontal" else (py, px)
        return askq(rng, fig, lead + f"What is the {which} component of the pull? {trig}", val, "N",
                    _tidy_wrong([(other, f"That is the {'vertical' if which == 'horizontal' else 'horizontal'} component."),
                                 (p, "That is the whole pull. A component is smaller than the force itself."),
                                 (p / (c if which == 'horizontal' else s), "Multiply by the cosine or sine; do not divide by it."),
                                 (p * (s / c if which == "horizontal" else c / s), "Use the sine or cosine of the angle, not their ratio."),
                                 (val / 2, "Multiply the pull by the cosine or the sine of the angle."),
                                 (p - val, "A component is the force multiplied by a sine or cosine, not what is left after subtracting.")]),
                    sub=sub, tags=tags,
                    why=f"The {which} component is F {'cos' if which == 'horizontal' else 'sin'} θ = ({p})"
                        f"({c if which == 'horizontal' else s}) = {val} N.")
    if d == "medium":
        return askq(rng, fig, lead + f"Friction is negligible. What is the size of the normal force on the crate? {trig} {USE_G}",
                    n, "N",
                    [(w, "The rope pulls partly upward, so the floor supports less than the full weight."),
                     (w + py, "The upward part of the pull reduces the normal force; it does not add to it."),
                     (w - px, "The part of the pull that lifts the crate is F sin θ, not F cos θ."),
                     (w - p, "Only the vertical component of the pull, F sin θ, acts against the weight."),
                     (py, "That is the vertical component of the pull, not the normal force."),
                     (w + p, "Only the vertical component of the pull matters, and it reduces the normal force.")],
                    sub=sub, tags=tags + ["normal_force"],
                    why=f"Vertically the crate does not accelerate: FN + F sin θ = mg, so FN = ({m})(10) − ({p})({s}) = {n} N.")
    return askq(rng, fig, lead + f"The friction force is also labeled with its size. What is the crate's acceleration? {trig}",
                acc, "m/s²",
                [(Fraction(p - f) / m, "Only the horizontal component of the pull, F cos θ, moves the crate along the floor."),
                 (Fraction(px, m), "Subtract the friction force from the horizontal component of the pull."),
                 (Fraction(px + f) / m, "Friction opposes the motion, so it is subtracted."),
                 (abs(Fraction(py - f)) / m, "The component along the floor is F cos θ, not F sin θ."),
                 (Fraction(px - f) / G, "Divide the net force by the mass."),
                 (px - f, "That is the net force in newtons. Divide it by the mass.")],
                sub=sub, tags=tags + ["acceleration"],
                why=f"Horizontally, F cos θ − Ff = ma: ({p})({c}) − {n_(f)} = {n_(px - f)} N, so a = {n_(px - f)}/{m} = "
                    f"{n_(acc)} m/s².")


@family("diagram")
def pf_fbd_loop(rng, d):
    """An object at the top or the bottom of a vertical circle, with the forces on it."""
    sub, tags = "vertical_circles", ["forces", "circular_motion"]
    car = rng.random() < 0.5
    thing, push, lab = ("roller-coaster car", "the normal force from the track", "FN") if car else \
                       ("bucket", "the tension in the rope", "FT")
    for _ in range(400):
        m = rng.choice([1, 2, 4, 5] if not car else [100, 200, 400, 500])
        r = rng.choice([Fraction(1, 2), Fraction(4, 5), 1, Fraction(5, 4), Fraction(3, 2), 2] if not car else [8, 10, 12, 16, 20])
        v = rng.choice([2, 3, 4, 5, 6, 8] if not car else [10, 12, 14, 15, 16, 20])
        top = rng.random() < 0.5
        w = m * G
        fc = Fraction(m * v * v) / r                       # net force toward the center
        other = fc - w if top else fc + w                  # the track's push or the rope's pull
        if fc.denominator == 1 and other > 0 and other != w and fc <= (4 if car else 6) * w:
            break
    else:
        raise Degenerate("loop")
    fc, other = int(fc), int(other)
    known = d != "hard"                                    # the size of the push or pull is on the diagram
    lo = f"{n_(other)} N" if known else lab
    lw = f"{n_(w)} N" if known else "Fg"
    big = max(other, w)
    length = lambda x: round(22 + 34 * x / big, 1)
    els = [F.circle(150, 110, 62, dashed=not car), F.circle(150, 110, 2.5, fill="ink", solid=True),
           F.text(8, 12, f"radius {n_(r)} m", anchor="start", size="s")]
    if top:
        els += [F.rect(110, 49 if car else 41, 80, 14, fill="muted"),
                F.force((121, 63 if car else 55), 270, length(other), lo), F.force((179, 63 if car else 55), 270, length(w), lw)]
    else:
        els += [F.rect(120, 157 if car else 165, 60, 14, fill="muted"),
                F.force((150, 157 if car else 165), 90, length(other), lo), F.force((150, 171 if car else 179), 270, length(w), lw)]
    if not car:
        els.insert(2, F.segment((150, 110), (150, 55 if top else 165)))
    where = "top" if top else "bottom"
    path = "inside of a circular loop of track" if car else "vertical circle on the end of a rope"
    alt = (f"{lo} and {lw} arrows on a {thing} at the {where} of a vertical circle of radius {n_(r)} m. "
           + (f"Both arrows point straight down, toward the center of the circle: {lo} is {push} and {lw} is the weight."
              if top else f"{lo}, {push}, points straight up, toward the center of the circle; {lw}, the weight, points straight down.")
           + f" The {thing} moves around the {path}.")
    fig = _dg(els, alt, 236)
    names = (f"The forces on it are labeled with their sizes: {push} ({n_(other)} N) and its weight ({n_(w)} N). " if known else
             f"{lab} is {push} and Fg is the {thing}'s weight. ")
    lead = f"A {m} kg {thing} moves around the {path}. The diagram shows it at the {where} of the circle. " + names
    if d == "easy":
        way, opp = "toward the center of the circle", "away from the center of the circle"
        wrongv = other + w if not top else abs(other - w)
        return ask(rng, fig, lead + f"What is the net force on the {thing} at this point?", f"{n_(fc)} N, {way}",
                   [(f"{n_(fc)} N, {opp}", "The net force on an object moving in a circle points toward the center."),
                    (f"{n_(wrongv)} N, {way}", "Both forces point toward the center here, so they add." if top else
                     "The two forces point in opposite directions here, so they are subtracted."),
                    (f"{n_(other)} N, {way}", "The weight also acts on it."),
                    (f"{n_(w)} N, {way if top else opp}", f"{push.capitalize()} also acts on it."),
                    (f"{n_(fc / 2)} N, {way}", "Add or subtract the two forces; nothing is halved.")],
                   sub=sub, tags=tags,
                   why=(f"Both forces point down, toward the center, so they add: {n_(other)} N + {n_(w)} N = {n_(fc)} N." if top else
                        f"The upward force is larger: {n_(other)} N − {n_(w)} N = {n_(fc)} N, upward, toward the center."))
    if d == "medium":
        wrong = [(Fraction(fc) * r / m, "That is v². Take the square root."),
                 (Fraction(fc, m), "That is the centripetal acceleration, v²/r. Multiply by r and take the square root."),
                 (math.sqrt(Fraction(other) * r / m), f"Use the net force toward the center, not {push} alone."),
                 (math.sqrt(Fraction(w) * r / m), "Use the net force toward the center, not the weight alone."),
                 (math.sqrt(Fraction(abs(other - w) if top else other + w) * r / m),
                  "Both forces point toward the center here, so they add." if top else "The forces point in opposite directions here, so subtract them."),
                 (v * 2, "Set the net force toward the center equal to mv²/r."), (Fraction(v, 2), "Set the net force toward the center equal to mv²/r.")]
        return askq(rng, fig, lead + f"What is the {thing}'s speed at this point?", v, "m/s", _tidy_wrong(wrong),
                    sub=sub, tags=tags + ["speed"],
                    why=f"The net force toward the center is {n_(other)} N {'+' if top else '−'} {n_(w)} N = {n_(fc)} N, and it equals mv²/r. "
                        f"So v² = ({fc})({n_(r)})/{m} = {v * v}, and v = {v} m/s.")
    return askq(rng, fig, lead + f"At this point its speed is {v} m/s. What is the size of {push}? {USE_G}", other, "N",
                [(fc, "That is the net force, mv²/r. The weight is part of it." if top else "That is the net force, mv²/r. The upward force must also support the weight."),
                 (fc + w if top else fc - w, "At the top the weight helps to supply the centripetal force, so it is subtracted." if top else
                  "At the bottom the upward force must exceed the weight by mv²/r."),
                 (w, f"That is the weight. The {thing} is accelerating, so the forces are not balanced."),
                 (Fraction(m * v) / r, "The centripetal force is mv²/r; the speed is squared."),
                 (Fraction(m * v * v), "Divide mv² by the radius."),
                 (other * 2, "Write the net force toward the center as mv²/r."), (Fraction(other, 2), "Write the net force toward the center as mv²/r.")],
                sub=sub, tags=tags + ["net_force"],
                why=(f"At the top both forces point toward the center: {lab} + mg = mv²/r, so {lab} = ({m})({v})²/{n_(r)} − "
                     f"({m})(10) = {n_(other)} N." if top else
                     f"At the bottom {lab} points toward the center and the weight away from it: {lab} − mg = mv²/r, so "
                     f"{lab} = ({m})({v})²/{n_(r)} + ({m})(10) = {n_(other)} N."))


# --------------------------------------------------------------------------- Unit 3: work and energy

def _fx(rng, negative=False):
    """A force-position graph of straight pieces with a level part: points."""
    for _ in range(2000):
        f1, f2 = rng.choice([4, 8, 12, 16, 20]), rng.choice([4, 8, 12, 16])
        d = [rng.choice([1, 2, 3, 4]) for _ in range(3)]
        shape = rng.choice(["step", "ramp_flat", "flat_ramp", "trapezoid"]) if not negative else "reverse"
        if shape == "step" and f1 != f2:
            pts = [(0, f1), (d[0], f1), (d[0], f2), (d[0] + d[1], f2)]
        elif shape == "ramp_flat":
            pts = [(0, 0), (d[0], f1), (d[0] + d[1], f1)]
        elif shape == "flat_ramp":
            pts = [(0, f1), (d[0], f1), (d[0] + d[1], 0)]
        elif shape == "trapezoid":
            pts = [(0, 0), (d[0], f1), (d[0] + d[1], f1), (sum(d), 0)]
        elif shape == "reverse":
            pts = [(0, f1), (d[0], f1), (d[0] + 2, -f2), (d[0] + 2 + d[1], -f2)]     # crosses zero on a whole number when f1 = f2
            if f1 != f2:
                continue
        else:
            continue
        if not 4 <= pts[-1][0] <= 10:
            continue
        return shape, pts
    raise Degenerate("force graph")


@family("graph")
def pf_force_position(rng, d):
    """A force-position graph: work as the area under it."""
    thing = rng.choice(["cart", "crate", "sled", "box"])
    sub, tags = ("work_energy_theorem" if d == "hard" else "work"), ["energy", "work", "area"]
    shape, pts = _fx(rng, negative=(d == "hard" and rng.random() < 0.5))
    X = pts[-1][0]
    fig = F.graph(f"Force on a {thing}", "Position (m)", "Force (N)", (0, X, 1), _axis_for([p[1] for p in pts], 4),
                  lines=[F.line("", pts)])
    intro = (f"The graph shows the net force on a {thing} as it moves along a straight, level track, plotted against its "
             f"position. ")
    total = _signed_area(pts, 0, X)[0]
    if d == "easy":
        flats = [(a, b) for a, b in zip(pts, pts[1:]) if a[1] == b[1] and a[1] and b[0] > a[0]]
        (x0, f), (x1, _) = rng.choice(flats)
        w = f * (x1 - x0)
        return askq(rng, fig, intro + f"How much work does the force do on the {thing} from x = {x0} m to x = {x1} m?", w, "J",
                    [(f, "That is the force. Multiply it by the distance moved."), (Fraction(w, 2), "The area under a level line is a rectangle, with no factor of one half."),
                     (f * x1, "Use the distance moved, not the position at the end."), (Fraction(f, x1 - x0), "Work is force multiplied by distance, not divided by it."),
                     (total, "That is the work over the whole graph, not over this interval."), (w + f, "Multiply the force by the distance moved.")],
                    sub=sub, tags=tags, why=f"Work is the area under the force-position graph: ({f} N)({x1 - x0} m) = {w} J.")
    peak = max(abs(p[1]) for p in pts)
    rect = sum(max(abs(a[1]), abs(b[1])) * (b[0] - a[0]) for a, b in zip(pts, pts[1:]))
    if d == "medium":
        return askq(rng, fig, intro + f"How much work does the force do on the {thing} from x = 0 to x = {X} m?", total, "J",
                    [(peak * X, "That treats the force as its greatest value all the way. Find the area under the line."),
                     (rect, "The area under a sloping line is a triangle: half of base times height."),
                     (total / 2, "Add the whole area under the line."), (peak, "That is the greatest force. Work is the area under the line."),
                     (total + peak, "Add the areas of the rectangles and triangles under the line."),
                     (pts[-2][1] * X if pts[-2][1] else total * 2, "The force changes; find the area piece by piece.")],
                    sub=sub, tags=tags,
                    why=f"Work is the area under the force-position graph. Adding its rectangles and triangles gives {n_(total)} J.")
    if shape == "reverse":
        pos = _signed_area(pts, 0, X)[1]
        up = (pos + total) / 2
        return askq(rng, fig, intro + f"By how much does the {thing}'s kinetic energy change from x = 0 to x = {X} m?", total, "J",
                    [(pos, "Work done by a force in the negative direction is negative; it is subtracted."),
                     (up, "That is the work done while the force is positive only."),
                     (total - up, "That is the work done while the force is negative only."),
                     (-total, "Area above the axis is positive work and area below it is negative work."),
                     (total + 4, "Find each area with its sign and add."), (total - 4, "Find each area with its sign and add.")],
                    sub=sub, tags=tags + ["work_energy"],
                    why=f"The change in kinetic energy equals the net work, the signed area: {n_(up)} J above the axis and "
                        f"{n_(total - up)} J below it, a total of {n_(total)} J.")
    opts = [(m, math.isqrt(int(2 * total / m))) for m in (1, 2, 4, 5, 8, 10, 16, 20, 25, 40, 50)
            if (2 * total / m).denominator == 1 and math.isqrt(int(2 * total / m)) ** 2 == 2 * total / m]
    if not opts:
        raise Degenerate("speed")
    m, v = rng.choice(opts)
    wrong = [(total / m, "That is W/m. Set the work equal to ½mv² and solve for v."), (2 * total / m, "That is v². Take the square root."),
             (math.sqrt(total / m), "The kinetic energy is ½mv², so v² = 2W/m."), (total, "That is the work in joules, not a speed."),
             (v * 2, "Set the work equal to ½mv²."), (Fraction(v, 2), "Set the work equal to ½mv².")]
    return askq(rng, fig, intro + f"The {thing} has a mass of {m} kg and starts from rest at x = 0. What is its speed at "
                                  f"x = {X} m?", v, "m/s", _tidy_wrong(wrong), sub=sub, tags=tags + ["work_energy"],
                why=f"The work done is the area under the graph, {n_(total)} J, and it becomes kinetic energy: ½({m})v² = "
                    f"{n_(total)}, so v = {v} m/s.")


@family("graph")
def pf_spring_graph(rng, d):
    """A spring's force-extension line: spring constant as slope, stored energy as area."""
    k = rng.choice([10, 20, 30, 40, 50, 60, 80, 100, 120, 150, 200, 250, 300, 400, 500])
    step = k // 10
    fig = F.graph("Force needed to stretch a spring", "Extension (m)", "Force (N)", (0, 0.5, 0.1), (0, 5 * step, step),
                  lines=[F.line("", [(0, 0), (0.5, 5 * step)])])
    intro = "The graph shows the force needed to hold a spring stretched, plotted against the spring's extension. "
    sub, tags = "spring_energy", ["energy", "springs"]
    if d == "easy" and rng.random() < 0.5:
        x = rng.choice([0.6, 0.7, 0.8, 0.9, 1])
        return askq(rng, fig, intro + f"The spring keeps to the same straight line beyond the graph. What force is needed to hold "
                                      f"it at an extension of {n_(x)} m?", k * x, "N",
                    [(5 * step, "That is the force at 0.5 m, the largest extension shown. The force keeps growing in proportion."),
                     (5 * step + x, "The force is proportional to the extension: multiply, do not add."),
                     (k, "That is the force for an extension of 1 m only." if x != 1 else "Read the slope of the line: the force for each meter of extension."),
                     (k * x / 2, "The force is kx. The factor of one half belongs to the stored energy."),
                     (k * x * x, "The force is proportional to the extension, not to its square."), (k * x * 2, "Use the slope of the line: F = kx.")],
                    sub=sub, tags=tags + ["slope"],
                    why=f"The line through the origin has slope {step * 2} N ÷ 0.2 m = {k} N/m, so at {n_(x)} m the force is "
                        f"({k})({n_(x)}) = {n_(k * x)} N.")
    if d == "easy":
        return askq(rng, fig, intro + "What is the spring constant?", k, "N/m",
                    [(5 * step, "That is the force at the largest extension shown. Divide a force by its extension."),
                     (Fraction(5 * step) / 4, "The spring constant is the slope, force divided by extension. It is not an area."),
                     (k / 2, "The slope of the line is rise over run, with no factor of one half."),
                     (k / 10, "The extensions are tenths of a meter; check the decimal point."),
                     (k * 10, "The extensions are tenths of a meter; check the decimal point."), (k * 2, "Divide a force on the line by the extension at that point.")],
                    sub=sub, tags=tags + ["slope"],
                    why=f"The spring constant is the slope of the line: for example {step * 2} N ÷ 0.2 m = {k} N/m.")
    if d == "medium":
        x = rng.choice([0.1, 0.2, 0.3, 0.4, 0.5])
        u = k * x * x / 2
        return askq(rng, fig, intro + f"How much work is needed to stretch the spring from its natural length to an extension "
                                      f"of {x} m?", u, "J",
                    [(k * x * x, "The area under the line is a triangle: half of base times height."),
                     (k * x, "That is the force at that extension, in newtons, not the work."),
                     (k * x / 2, "The work is ½kx²; the extension is squared."), (k / 2 * x * 10, "Check the decimal point of the extension."),
                     (u * 2 + 1, "Find the area of the triangle under the line."), (u / 2, "Find the area of the triangle under the line.")],
                    sub=sub, tags=tags + ["area"],
                    why=f"The work is the area under the line up to {x} m, a triangle: ½({x} m)({n_(k * x)} N) = {n_(u)} J.")
    x1, x2 = sorted(rng.sample([0.1, 0.2, 0.3, 0.4, 0.5], 2))
    w = k * (x2 * x2 - x1 * x1) / 2
    return askq(rng, fig, intro + f"How much work is needed to stretch the spring from an extension of {x1} m to an extension "
                                  f"of {x2} m?", w, "J",
                [(k * (x2 - x1) ** 2 / 2, "The work is not ½k(Δx)²: the force is already above zero at the start. Find the area between the two extensions."),
                 (k * x2 * x2 / 2, "That is the work from the natural length. Subtract the work up to the first extension."),
                 (k * x2 * (x2 - x1), "That uses the final force for the whole stretch; the area is a trapezoid."),
                 (k * x1 * (x2 - x1), "That uses the first force for the whole stretch; the area is a trapezoid."),
                 (k * (x2 - x1), "That is the change in force, in newtons, not the work."),
                 (k * (x2 * x2 - x1 * x1), "The area of a trapezoid uses the average of the two forces.")],
                sub=sub, tags=tags + ["area"],
                why=f"The work is the area under the line between the two extensions, a trapezoid: ½({n_(k * x1)} N + "
                    f"{n_(k * x2)} N)({n_(x2 - x1)} m) = {n_(w)} J.")


@family("graph")
def pf_energy_bars(rng, d):
    """An energy bar chart at two moments: totals, energy dissipated, a speed or a height."""
    sub, tags = ("energy_dissipation" if d == "medium" else "energy_conservation"), ["energy", "conservation"]
    for _ in range(500):
        before = [rng.choice([0, 0, 10, 20, 30, 40, 50, 60]) for _ in range(3)]
        after = [rng.choice([0, 0, 10, 20, 30, 40, 50, 60]) for _ in range(3)]
        e0, e1 = sum(before), sum(after)
        lost = e0 - e1
        if 40 <= e0 <= 120 and before != after and after[0] > 0 and (lost >= 10 if d == "medium" else lost in (0, 10, 20)) \
                and len({e0, e1, max(before), max(after)}) >= 3:
            break
    else:
        raise Degenerate("bars")
    top = max(before + after)
    fig = F.bar_chart("Energy of a block, a spring and the Earth", "", "Energy (J)", ["K", "Ug", "Us"],
                      [("Before", before), ("After", after)], y=(0, max(top, 40) + (10 if top % 20 else 0), 10))
    intro = ("A block attached to a spring moves on a track. The bar chart shows the kinetic energy K, the gravitational "
             "potential energy Ug and the spring potential energy Us of the system of the block, the spring and the Earth at two "
             "moments, labeled Before and After. ")
    if d == "easy":
        when, tot, oth, bars = rng.choice([("Before", e0, e1, before), ("After", e1, e0, after)])
        return askq(rng, fig, intro + f"What is the total mechanical energy of the system at the moment labeled {when}?", tot, "J",
                    [(max(bars), "That is the largest single bar. Add all three kinds of energy."),
                     (oth, "That is the total at the other moment."), (e0 + e1, "Add the three bars for one moment only."),
                     (tot - min(b for b in bars if b) if len([b for b in bars if b]) > 1 else tot + 10, "Add all three bars for that moment."),
                     (bars[0], "That is the kinetic energy alone."), (tot + 10, "Add the three bars for that moment.")],
                    sub=sub, tags=tags,
                    why=f"The mechanical energy is K + Ug + Us. At the moment labeled {when} that is {bars[0]} + {bars[1]} + "
                        f"{bars[2]} = {tot} J.")
    if d == "medium":
        return askq(rng, fig, intro + "How much mechanical energy has been converted to thermal energy between the two moments?",
                    lost, "J",
                    [(e1, "That is the mechanical energy that remains."), (e0, "That is the mechanical energy at the start."),
                     (abs(after[0] - before[0]), "That is the change in kinetic energy alone."),
                     (e0 + e1, "Subtract the total after from the total before."),
                     (abs(max(before) - max(after)), "Compare the totals, not the largest bars."),
                     (lost + 10, "Subtract the total after from the total before."), (lost / 2, "Subtract the total after from the total before.")],
                    sub=sub, tags=tags + ["thermal"],
                    why=f"The total mechanical energy falls from {e0} J to {e1} J. The missing {lost} J has become thermal "
                        f"energy, because the total energy is conserved.")
    k_after, ug_after = after[0], after[1]
    forms = []
    for m in (0.2, 0.5, 1, 2, 4, 5, 8, 10, 20, 25, 40):
        v2 = Fraction(2 * k_after) / Fraction(m).limit_denominator(10)
        if v2.denominator == 1 and math.isqrt(int(v2)) ** 2 == v2 and 1 <= math.isqrt(int(v2)) <= 20:
            forms.append(("speed", m, math.isqrt(int(v2))))
        h = Fraction(ug_after) / (Fraction(m).limit_denominator(10) * G)
        if ug_after and h.denominator in (1, 2, 4, 5) and h <= 20 and m >= 0.5:
            forms.append(("height", m, h))
    if not forms:
        raise Degenerate("no round speed or height")
    kind, m, val = rng.choice(forms)
    if kind == "speed":
        wrong = [(Fraction(k_after) / Fraction(m).limit_denominator(10), "That is K/m. Use K = ½mv² and take the square root."),
                 (Fraction(2 * k_after) / Fraction(m).limit_denominator(10), "That is v². Take the square root."),
                 (math.sqrt(2 * e1 / m), "Only the kinetic energy bar gives the speed."),
                 (math.sqrt(2 * before[0] / m) if before[0] else val * 2, "Use the kinetic energy at the moment labeled After."),
                 (math.sqrt(k_after / m), "K = ½mv², so v² = 2K/m."), (k_after, "That is the kinetic energy in joules, not a speed.")]
        return askq(rng, fig, intro + f"The block's mass is {n_(m)} kg. What is the block's speed at the moment labeled After?",
                    val, "m/s", _tidy_wrong(wrong), sub=sub, tags=tags + ["speed"],
                    why=f"At that moment K = {k_after} J. From K = ½mv², v² = 2({k_after})/{n_(m)} = {val * val}, so v = {val} m/s.")
    wrong = [(Fraction(ug_after) / Fraction(m).limit_denominator(10), "Ug = mgh, so divide by g as well as by the mass."),
             (Fraction(before[1]) / (Fraction(m).limit_denominator(10) * G) if before[1] else val * 2, "Use the gravitational potential energy at the moment labeled After."),
             (Fraction(e1) / (Fraction(m).limit_denominator(10) * G), "Only the Ug bar depends on the height."),
             (Fraction(ug_after, G), "Ug = mgh, so divide by the mass as well."), (val * 2, "Use Ug = mgh."), (val / 2, "Use Ug = mgh.")]
    return askq(rng, fig, intro + f"The block's mass is {n_(m)} kg, and Ug is zero at the level of the floor. How high above the "
                                  f"floor is the block at the moment labeled After? {USE_G}", val, "m", _tidy_wrong(wrong, 2),
                sub=sub, tags=tags + ["height"],
                why=f"At that moment Ug = {ug_after} J. From Ug = mgh, h = {ug_after}/(({n_(m)})(10)) = {n_(val)} m.")


def _well(rng):
    """A potential-energy well on x = 0..8: values at each whole x, the
    index of the minimum, a total energy E met exactly once on each side, and
    the two turning points."""
    for _ in range(3000):
        mi = rng.choice([3, 4, 5])
        us = [0] * 9
        us[mi] = rng.choice([0, 2])
        for i in range(mi - 1, -1, -1):
            us[i] = us[i + 1] + rng.choice([2, 2, 4])
        for i in range(mi + 1, 9):
            us[i] = us[i - 1] + rng.choice([2, 2, 4])
        if max(us) > 16:
            continue
        common = sorted(set(us[:mi]) & set(us[mi + 1:]))
        if not common:
            continue
        e = rng.choice(common)
        xl, xr = us[:mi].index(e), mi + 1 + us[mi + 1:].index(e)
        if xr - xl < 3:
            continue
        return us, mi, e, xl, xr
    raise Degenerate("well")


@family("graph")
def pf_potential_curve(rng, d):
    """A potential-energy curve with a total-energy line: kinetic energy, turning points, direction of force."""
    us, mi, e, xl, xr = _well(rng)
    sub, tags = "energy_conservation", ["energy", "potential_energy"]
    intro = (f"The curve shows the potential energy U of a system as a function of the position x of an object that moves "
             f"along a line. The dashed line marks the system's total mechanical energy, {e} J, which stays constant. ")
    top = max(us) + (2 if max(us) % 4 else 0)

    def fig(points=()):
        return F.curve("Potential energy of a system", "Position x (m)", "Energy (J)", (0, 8, 1), (0, max(top, e + 2), 2),
                       [("U", list(enumerate(us)))], hlines=[{"y": e, "label": "E"}], points=list(points),
                       alt_first="U in joules at x = 0, 1, 2, 3, 4, 5, 6, 7 and 8 m: " + ", ".join(str(u) for u in us)
                                 + ". A smooth curve joins these values.")
    if d == "easy":
        a = rng.choice([x for x in range(xl + 1, xr) if us[x] != e - us[x]])
        k = e - us[a]
        return askq(rng, fig(), intro + f"What is the object's kinetic energy when it is at x = {a} m?", k, "J",
                    [(us[a], "That is the potential energy there. The kinetic energy is what is left of the total."),
                     (e, "That is the total energy. Subtract the potential energy at that position."),
                     (e + us[a], "Kinetic and potential energy add up to the total; subtract, do not add."),
                     (e - us[mi], "That is the kinetic energy at the bottom of the curve, not at this position."),
                     (us[a] - us[mi], "Measure the potential energy from the axis and subtract it from the total."),
                     (k + 2, "Read U at that position and subtract it from the total energy."), (k + 4, "Read U at that position and subtract it from the total energy.")],
                    sub=sub, tags=tags + ["kinetic_energy"],
                    why=f"K = E − U. At x = {a} m the curve reads U = {us[a]} J, so K = {e} − {us[a]} = {k} J.")
    if d == "medium":
        rng_ = lambda a, b: f"Between x = {a} m and x = {b} m"
        wrong = [(rng_(0, 8), "Where U would be greater than the total energy the kinetic energy would be negative, which cannot happen."),
                 (rng_(xl, mi), "The object passes the lowest point of the curve and climbs the other side until U equals the total energy."),
                 (rng_(mi, xr), "The object passes the lowest point of the curve and climbs the other side until U equals the total energy."),
                 (rng_(xl + 1, xr - 1), "The object stops where U equals the total energy, which is where the curve meets the dashed line."),
                 (rng_(max(xl - 1, 0), min(xr + 1, 8)), "Beyond the points where the curve meets the dashed line, U would exceed the total energy.")]
        return ask(rng, fig(), intro + "Between which two positions does the object move back and forth?", rng_(xl, xr), wrong,
                   sub=sub, tags=tags + ["turning_points"],
                   why=f"The object can only be where U is no greater than the total energy. The curve meets the dashed line at "
                       f"x = {xl} m and x = {xr} m; there K = 0 and the object turns back.")
    a = rng.choice([x for x in range(xl + 1, xr)])
    p = [F.point(a, us[a], "P")]
    plus = "In the +x direction, because U decreases as x increases there"
    minus = "In the −x direction, because U increases as x increases there"
    none = "No force acts on it there, because the U curve is level there"
    if a == mi:
        right = none
        wrong = [(plus, "At P the curve is at its lowest point; U neither rises nor falls there."),
                 (minus, "At P the curve is at its lowest point; U neither rises nor falls there."),
                 ("In the +x direction, because U is at its smallest value there", "The force depends on the slope of the curve, not on the value of U."),
                 ("In the −x direction, because U is at its smallest value there", "The force depends on the slope of the curve, not on the value of U.")]
        why = "The force is the negative of the slope of the U curve. At P the curve is level (its lowest point), so the force is zero."
    elif a < mi:
        right = plus
        wrong = [(minus, "At P the curve falls as x increases; it does not rise."),
                 ("In the −x direction, because U decreases as x increases there", "The force points toward lower potential energy, which here is toward larger x."),
                 (none, "The curve slopes at P, so there is a force."),
                 ("No force acts on it there, because the total energy is constant", "A constant total energy does not mean zero force: energy moves between kinetic and potential.")]
        why = ("The force is the negative of the slope of the U curve, so it points toward lower potential energy. At P the "
               "curve falls as x increases, so the force is in the +x direction.")
    else:
        right = minus
        wrong = [(plus, "At P the curve rises as x increases; it does not fall."),
                 ("In the +x direction, because U increases as x increases there", "The force points toward lower potential energy, which here is toward smaller x."),
                 (none, "The curve slopes at P, so there is a force."),
                 ("No force acts on it there, because the total energy is constant", "A constant total energy does not mean zero force: energy moves between kinetic and potential.")]
        why = ("The force is the negative of the slope of the U curve, so it points toward lower potential energy. At P the "
               "curve rises as x increases, so the force is in the −x direction.")
    return ask(rng, fig(p), intro + f"Point P is on the curve at x = {a} m. In which direction is the force on the object when "
                                    f"it is at P?", right, wrong, sub=sub, tags=tags + ["force"], why=why)


# --------------------------------------------------------------------------- Unit 4: momentum

@family("graph")
def pf_force_time(rng, d):
    """A force-time graph: impulse as the area under it."""
    thing = rng.choice(["cart", "puck", "sled", "ball"])
    sub, tags = "impulse", ["momentum", "impulse", "area"]
    for _ in range(500):
        f1, f2 = rng.choice([4, 6, 8, 10, 12, 20]), rng.choice([2, 4, 6, 8])
        t = [rng.choice([1, 2, 3]) for _ in range(3)]
        shape = rng.choice(["step", "triangle", "trapezoid", "ramp_flat"] if d != "easy" else ["step", "trapezoid", "ramp_flat", "flat_ramp"])
        pts = {"step": [(0, f1), (t[0], f1), (t[0], f2), (t[0] + t[1], f2)],
               "triangle": [(0, 0), (t[0], f1), (t[0] + t[1], 0)],
               "trapezoid": [(0, 0), (t[0], f1), (t[0] + t[1], f1), (sum(t), 0)],
               "ramp_flat": [(0, 0), (t[0], f1), (t[0] + t[1], f1)],
               "flat_ramp": [(0, f1), (t[0], f1), (t[0] + t[1], 0)]}[shape]
        if (shape != "step" or f1 != f2) and 3 <= pts[-1][0] <= 8:
            break
    T = pts[-1][0]
    fig = F.graph(f"Force on a {thing}", "Time (s)", "Force (N)", (0, T, 1), _axis_for([p[1] for p in pts], 2 if f1 <= 12 else 4),
                  lines=[F.line("", pts)])
    intro = f"The graph shows the net force on a {thing} that moves along a straight track, plotted against time. "
    total = _signed_area(pts, 0, T)[0]
    peak = max(p[1] for p in pts)
    if d == "easy":
        flats = [(a, b) for a, b in zip(pts, pts[1:]) if a[1] == b[1] and a[1] and b[0] > a[0]]
        (t0, f), (t1, _) = rng.choice(flats)
        j = f * (t1 - t0)
        return askq(rng, fig, intro + f"What impulse does the force give the {thing} from t = {t0} s to t = {t1} s?", j, "N·s",
                    [(f, "That is the force. Multiply it by the time for which it acts."), (Fraction(j, 2), "The area under a level line is a rectangle, with no factor of one half."),
                     (f * t1, "Use the length of the interval, not the clock reading at its end."), (Fraction(f, t1 - t0), "Impulse is force multiplied by time, not divided by it."),
                     (total, "That is the impulse over the whole graph, not over this interval."), (j + f, "Multiply the force by the time for which it acts.")],
                    sub=sub, tags=tags, why=f"Impulse is the area under the force-time graph: ({f} N)({t1 - t0} s) = {j} N·s.")
    rect = sum(max(a[1], b[1]) * (b[0] - a[0]) for a, b in zip(pts, pts[1:]))
    if d == "medium":
        return askq(rng, fig, intro + f"By how much does the {thing}'s momentum change from t = 0 to t = {T} s?", total, "kg·m/s",
                    [(peak * T, "That treats the force as its greatest value all the time. Find the area under the line."),
                     (rect, "The area under a sloping line is a triangle: half of base times height."),
                     (total / 2, "Add the whole area under the line."), (peak, "That is the greatest force. The change in momentum is the area under the line."),
                     (Fraction(peak, T), "The change in momentum is the area under the line, not its slope."),
                     (total + peak, "Add the areas of the rectangles and triangles under the line.")],
                    sub=sub, tags=tags,
                    why=f"The change in momentum equals the impulse, the area under the force-time graph: {n_(total)} N·s = "
                        f"{n_(total)} kg·m/s.")
    ms = [m for m in (1, 2, 4, 5, 8, 10) if (total / m).denominator <= 2 and total / m <= 12]
    if not ms:
        raise Degenerate("mass")
    m = rng.choice(ms)
    dv = total / m
    v0 = rng.choice([2, 3, 4, 5, 6, 8])
    same = rng.random() < 0.5
    vf = v0 + dv if same else v0 - dv
    wrong = [(v0 - dv if same else v0 + dv, "Check the direction of the force against the direction of motion."),
             (dv if same else -dv, "That is the change in velocity. Add it to the velocity the " + thing + " already has."),
             (v0 + total if same else v0 - total, "Divide the impulse by the mass to get the change in velocity."),
             (v0 + Fraction(peak * T, m) if same else v0 - Fraction(peak * T, m), "The impulse is the area under the line, not the greatest force times the whole time."),
             (v0 + Fraction(rect, m) if same else v0 - Fraction(rect, m), "The area under a sloping line is a triangle: half of base times height."),
             (v0, "The force changes the velocity."), (vf + 1, "Add impulse ÷ mass to the starting velocity, with its sign."), (vf - 1, "Add impulse ÷ mass to the starting velocity, with its sign.")]
    return askq(rng, fig, intro + f"The {thing} has a mass of {m} kg and moves at {v0} m/s in the +x direction at t = 0. The "
                                  f"force acts in the {'+x' if same else '−x'} direction. What is the {thing}'s velocity at t = {T} s?",
                vf, "m/s", wrong, sub=sub, tags=tags + ["velocity"],
                why=f"The impulse is the area under the graph, {n_(total)} N·s, so the velocity changes by {n_(total)}/{m} = "
                    f"{n_(dv)} m/s, in the {'+x' if same else '−x'} direction: {v0} {'+' if same else '−'} {n_(dv)} = {n_(vf)} m/s.")


def _cart_row(y, label, carts):
    """One row of a collision diagram: a track with carts ``(x, mass, v)``;
    ``v`` is a velocity (an arrow, or the words "at rest") or "?"."""
    els = [F.text(8, y + 7, label, anchor="start", size="s"), F.segment((16, y + 68), (284, y + 68), line_width=2.2)]
    for x, m, v in carts:
        els.append(F.rect(x, y + 44, 60, 24, f"{n_(m)} kg", fill="muted"))
        cx = x + 30
        if v == "?":
            els.append(F.text(cx, y + 30, "v = ?", size="s"))
        elif v == 0:
            els.append(F.text(cx, y + 30, "at rest", size="s", weight="normal"))
        else:
            a, b = ((cx - 24, y + 36), (cx + 24, y + 36)) if v > 0 else ((cx + 24, y + 36), (cx - 24, y + 36))
            els.append(F.arrow(a, b, f"{n_(abs(v))} m/s", label_offset=(0, -10), stroke="accent"))
    return els


def _said(m, v):
    if v == "?":
        return f"{n_(m)} kg cart, velocity not given"
    if v == 0:
        return f"{n_(m)} kg cart at rest"
    return f"{n_(m)} kg cart moving {'right' if v > 0 else 'left'} at {n_(abs(v))} m/s"


@family("diagram")
def pf_collision_carts(rng, d):
    """Two carts before and after a collision, with velocity arrows: momentum and its conservation."""
    sub, tags = "collisions", ["momentum", "collisions"]
    for _ in range(2000):
        m1, m2 = rng.choice([1, 2, 3, 4, 5, 6]), rng.choice([1, 2, 3, 4, 5, 6])
        v1, v2 = rng.choice([2, 3, 4, 5, 6, 8]), rng.choice([-6, -4, -3, -2, 0, 0, 1, 2])
        if v2 >= v1:
            continue
        p = m1 * v1 + m2 * v2
        vf = Fraction(p, m1 + m2)
        if d == "easy" and p != 0 and (v2 != 0 or rng.random() < 0.3):
            break
        if d == "medium" and vf.denominator <= 2 and vf != 0:
            break
        if d == "hard":
            va = rng.choice([-3, -2, -1, 0, 1, 2, 3])                       # cart A's velocity afterwards
            vb = Fraction(p - m1 * va, m2)
            ke0, ke1 = m1 * v1 * v1 + m2 * v2 * v2, m1 * va * va + m2 * vb * vb
            if vb.denominator <= 2 and vb > va and ke1 <= ke0 and vb != 0 and va < v1 and vb != v2:
                break
    else:
        raise Degenerate("carts")
    before = [(40, m1, v1), (190, m2, v2)]
    lead = "Two carts on a level track with negligible friction collide. Take to the right as the positive direction. "
    if d == "easy":
        fig = _dg(_cart_row(0, "Before the collision", before), f"{_said(m1, v1)}, on the left, and {_said(m2, v2)}, on the right, "
                  "on a level track before they collide. Each moving cart has an arrow above it labeled with its speed.", 84)
        return askq(rng, fig, "The diagram shows two carts on a level track before they collide. Take to the right as the "
                              "positive direction. What is the total momentum of the two carts?", p, "kg·m/s",
                    [(m1 * v1 + m2 * abs(v2), "Momentum has a direction: a cart moving to the left has negative momentum."),
                     (m1 * v1, "Include the momentum of both carts."), ((m1 + m2) * (v1 + v2), "Multiply each mass by its own velocity, then add."),
                     (m1 * v1 - m2 * v2, "Add the two momenta, each with its sign."), (v1 + v2, "Momentum is mass times velocity."),
                     (m1 * v2 + m2 * v1, "Multiply each mass by its own velocity."), (-p, "To the right is positive.")],
                    sub=sub, tags=tags,
                    why=f"Total momentum = ({m1})({v1}) + ({m2})({n_(v2)}) = {n_(p)} kg·m/s.")
    if d == "medium":
        els = _cart_row(0, "Before the collision", before) + [F.text(8, 95, "After the collision", anchor="start", size="s"),
                                                             F.segment((16, 156), (284, 156), line_width=2.2),
                                                             F.rect(90, 132, 60, 24, f"{m1} kg", fill="muted"),
                                                             F.rect(150, 132, 60, 24, f"{m2} kg", fill="muted"),
                                                             F.text(150, 118, "v = ?", size="s")]
        fig = _dg(els, f"Before: {_said(m1, v1)}, on the left, and {_said(m2, v2)}, on the right. After: the two carts are "
                       f"joined and move together; their velocity is marked v = ?.", 172)
        return askq(rng, fig, lead + "The carts stick together, as the diagram shows. What is their velocity after the collision?",
                    vf, "m/s",
                    [(Fraction(v1 + v2, 2), "Momentum, not velocity, is shared: weight each velocity by its cart's mass."),
                     (Fraction(m1 * v1 + m2 * abs(v2), m1 + m2), "A cart moving to the left has negative momentum."),
                     (Fraction(m1 * v1, m1 + m2), "Include the momentum of both carts before the collision."),
                     (Fraction(p, m1), "The joined carts have a mass of m₁ + m₂."), (Fraction(p, m2), "The joined carts have a mass of m₁ + m₂."),
                     (p, "That is the total momentum. Divide it by the total mass."), (-vf, "To the right is positive.")],
                    sub=sub, tags=tags + ["inelastic"],
                    why=f"Momentum is conserved: ({m1})({v1}) + ({m2})({n_(v2)}) = {n_(p)} kg·m/s = ({m1} + {m2})v, so v = "
                        f"{n_(vf)} m/s.")
    fig = _dg(_cart_row(0, "Before the collision", before) + _cart_row(88, "After the collision", [(40, m1, va), (190, m2, "?")]),
              f"Before: {_said(m1, v1)}, on the left, and {_said(m2, v2)}, on the right. After: {_said(m1, va)} and "
              f"{_said(m2, '?')}.", 172)
    return askq(rng, fig, lead + f"The carts bounce apart, as the diagram shows. What is the velocity of the right-hand cart "
                                 f"after the collision?", vb, "m/s",
                [(Fraction(p, m2), f"The {m1} kg cart still has momentum after the collision; subtract it first." if va else "Check the sign of each cart's momentum before the collision."),
                 (Fraction(p + m1 * va, m2), "Subtract the other cart's final momentum from the total; do not add it."),
                 (Fraction(m1 * v1 + m2 * abs(v2) - m1 * va, m2), "A cart moving to the left has negative momentum."),
                 (Fraction(p - m1 * va, m1), f"Divide by the mass of the cart asked about, {m2} kg." if m1 != m2 else "Recheck each cart's momentum."),
                 (v1 + v2 - va, "Momentum, not velocity, is conserved: include the masses."),
                 (-vb, "To the right is positive."), (vb + 1, "Total momentum is the same before and after."), (vb - 1, "Total momentum is the same before and after.")],
                sub=sub, tags=tags + ["conservation"],
                why=f"Momentum before: ({m1})({v1}) + ({m2})({n_(v2)}) = {n_(p)} kg·m/s. After: ({m1})({n_(va)}) + ({m2})v = "
                    f"{n_(p)}, so v = {n_(vb)} m/s.")


# --------------------------------------------------------------------------- Unit 5: torque and rotation

def _beam_fig(length, pivot, forces):
    """A beam marked in meters on a pivot, with forces ``(position, size or
    name, "up" | "down")`` drawn as arrows that start on the beam."""
    unit = 228 / length
    x_of = lambda pos: round(36 + pos * unit, 1)
    els = [F.rect(24, 62, 252, 18, fill="muted")]
    for i in range(length + 1):
        els.append(F.segment((x_of(i), 62), (x_of(i), 66), line_width=1.2))
        els.append(F.text(x_of(i), 73, str(i), size="xs"))
    px = x_of(pivot)
    els += [F.polygon([(px, 80), (px - 9, 98), (px + 9, 98)], fill="ink", solid=True),
            F.segment((px - 22, 98), (px + 22, 98), line_width=2.2)]
    sizes = [f[1] for f in forces if not isinstance(f[1], str)]
    big = max(sizes) if sizes else 1
    said = []
    for pos, size, way in forces:
        label = size if isinstance(size, str) else f"{n_(size)} N"
        length_px = 30 if isinstance(size, str) else round(22 + 16 * size / big, 1)
        els.append(F.force((x_of(pos), 62 if way == "up" else 80), 90 if way == "up" else 270, length_px, label))
        said.append(f"{label} {way} at {pos} m")
    alt = (f"{'; '.join(said)}. These forces act on a level beam marked in meters from 0 to {length}, drawn as arrows; the beam "
           f"rests on a pivot under its {pivot} m mark.")
    return _dg(els, alt, 150)


def _beam(rng, n, *, mixed_ways=True):
    """A beam, a pivot and ``n`` forces at whole-meter marks at least 2 m apart
    on each side of the beam."""
    for _ in range(2000):
        length = rng.choice([6, 8, 10])
        pivot = rng.choice(range(2, length - 1))
        spots = rng.sample([x for x in range(0, length + 1) if x != pivot], n)
        ways = [rng.choice(["down", "down", "up"]) if mixed_ways else "down" for _ in spots]
        ok = True
        for i in range(n):
            for j in range(i + 1, n):
                if ways[i] == ways[j] and abs(spots[i] - spots[j]) < 2:
                    ok = False
        if any(w == "down" and abs(s - pivot) < 2 and s != pivot for s, w in zip(spots, ways)) and length == 10:
            ok = False                                   # the pivot's base would crowd a downward arrow's name
        sizes = rng.sample([5, 10, 15, 20, 25, 30, 40, 50, 60], n)
        if ok:
            return length, pivot, sorted(zip(spots, sizes, ways))
    raise Degenerate("beam")


def _torque(pivot, pos, size, way):
    """Counterclockwise positive: an upward force to the right of the pivot turns the beam counterclockwise."""
    return (pos - pivot) * size * (1 if way == "up" else -1)


@family("diagram")
def pf_beam(rng, d):
    """A beam on a pivot with forces at marked distances: torque, net torque, balance."""
    sub, tags = ("equilibrium" if d == "hard" else "torque"), ["rotation", "torque"]
    lead = "The diagram shows a light beam, marked in meters, that can turn about a pivot. "
    if d == "easy":
        length, pivot, forces = _beam(rng, 2)
        pos, size, way = rng.choice(forces)
        arm = abs(pos - pivot)
        other = next(f for f in forces if f[0] != pos)
        return askq(rng, _beam_fig(length, pivot, forces), lead + f"What is the magnitude of the torque that the {size} N force "
                    f"exerts about the pivot?", size * arm, "N·m",
                    [(size * pos if pos else size * length, "Measure the distance from the pivot, not from the end of the beam."),
                     (size, "That is the force. Multiply it by its distance from the pivot."),
                     (Fraction(size, arm), "Torque is force multiplied by distance, not divided by it."),
                     (other[1] * abs(other[0] - pivot), f"That is the torque of the {other[1]} N force."),
                     (size * length, "Use the distance from the pivot to the force, not the length of the beam."),
                     (size * (arm + 1), "Count the meters between the pivot and the force.")],
                    sub=sub, tags=tags,
                    why=f"The force acts {arm} m from the pivot, at a right angle to the beam, so its torque is ({size} N)"
                        f"({arm} m) = {size * arm} N·m.")
    if d == "medium":
        length, pivot, forces = _beam(rng, rng.choice([2, 3]))
        net = sum(_torque(pivot, *f) for f in forces)
        if net == 0:
            raise Degenerate("balanced")
        turn = lambda t: "counterclockwise" if t > 0 else "clockwise"
        gross = sum(abs(_torque(pivot, *f)) for f in forces)
        naive = sum(f[0] * f[1] * (1 if f[2] == "up" else -1) for f in forces)
        first = _torque(pivot, *forces[0])
        wrong = [(f"{abs(net)} N·m {turn(-net)}", "Work out which way each force turns the beam about the pivot."),
                 (f"{gross} N·m {turn(net)}", "Torques that turn the beam opposite ways are subtracted."),
                 (f"{gross} N·m {turn(-net)}", "Torques that turn the beam opposite ways are subtracted."),
                 (f"{abs(first)} N·m {turn(first)}", "That is the torque of one force only."),
                 (f"{abs(naive) or gross + 10} N·m {turn(naive or net)}", "Measure each distance from the pivot, not from the end of the beam."),
                 (f"{n_(abs(net) / 2)} N·m {turn(net)}", "Add the torques with their signs; nothing is halved.")]
        if gross == abs(net):
            wrong = wrong[:1] + wrong[3:] + [(f"{abs(net) * 2} N·m {turn(net)}", "Multiply each force by its distance from the pivot, then add."),
                                             (f"{abs(net) * 2} N·m {turn(-net)}", "Multiply each force by its distance from the pivot, then add.")]
        return ask(rng, _beam_fig(length, pivot, forces), lead + "What is the net torque on the beam about the pivot?",
                   f"{abs(net)} N·m {turn(net)}", wrong, sub=sub, tags=tags + ["net_torque"],
                   why="Taking counterclockwise as positive, the torques are "
                       + ", ".join(f"{n_(_torque(pivot, *f))} N·m ({f[1]} N at {abs(f[0] - pivot)} m)" for f in forces)
                       + f". Their sum is {n_(net)} N·m: {abs(net)} N·m {turn(net)}.")
    for _ in range(400):
        length, pivot, forces = _beam(rng, rng.choice([1, 2]), mixed_ways=False)
        spot = rng.choice([x for x in range(0, length + 1) if x != pivot and all(abs(x - f[0]) >= 2 for f in forces)] or [None])
        if spot is None:
            continue
        net = sum(_torque(pivot, *f) for f in forces)                  # the known forces all push down
        need = Fraction(net, spot - pivot)                             # a downward F at spot: -(spot - pivot)F + net = 0
        if need > 0 and need.denominator <= 2 and need <= 120 and all(need != f[1] for f in forces):
            break
    else:
        raise Degenerate("balance")
    fig = _beam_fig(length, pivot, sorted(forces + [(spot, "F", "down")]))
    arm = abs(spot - pivot)
    gross = sum(abs(_torque(pivot, *f)) for f in forces)
    return askq(rng, fig, lead + "The beam is balanced and at rest. What is the size of the force F?", need, "N",
                [(sum(f[1] for f in forces), "Balance the torques, not the forces: distance from the pivot matters."),
                 (abs(net), "That is the torque F must supply. Divide it by F's distance from the pivot."),
                 (Fraction(gross, arm), "Forces on opposite sides of the pivot turn the beam opposite ways."),
                 (Fraction(abs(net), max(spot, 1)), "Measure F's distance from the pivot, not from the end of the beam."),
                 (abs(net) * arm, "Divide the torque by the distance; do not multiply."),
                 (need * 2, "Set the clockwise torques equal to the counterclockwise torques."), (need / 2, "Set the clockwise torques equal to the counterclockwise torques.")],
                sub=sub, tags=tags + ["equilibrium"],
                why="For balance the torques about the pivot add to zero. The labeled forces give "
                    + " and ".join(f"({f[1]} N)({abs(f[0] - pivot)} m) = {abs(_torque(pivot, *f))} N·m {'counterclockwise' if _torque(pivot, *f) > 0 else 'clockwise'}"
                                   for f in forces)
                    + f", so F must supply {abs(net)} N·m the other way at {arm} m from the pivot: F = {abs(net)}/{arm} = {n_(need)} N.")


_SPINNERS = ["wheel", "turntable", "fan", "flywheel"]


@family("graph")
def pf_omega_time(rng, d):
    """An angular velocity-time graph: angular acceleration, angle turned, torque."""
    thing = rng.choice(_SPINNERS)
    times, ws, alphas, _ = _vt(rng, crossings=0, lo=0)
    fig = _vt_fig(f"Angular velocity of a {thing}", times, ws, "Angular velocity (rad/s)")
    intro = f"The graph shows the angular velocity of a {thing} that turns about a fixed axle. "
    sub, tags = ("rotational_dynamics" if d == "hard" else "rotational_kinematics"), ["rotation", "angular_velocity"]
    i = rng.choice([k for k, a in enumerate(alphas) if a])
    a, t0, t1 = alphas[i], times[i], times[i + 1]
    if d == "easy":
        wrong = [(-a, "Check whether the line rises or falls during that interval."),
                 (ws[i + 1] - ws[i], "That is the change in angular velocity. Divide it by the time taken."),
                 (Fraction(1, a), "Slope is the change in angular velocity divided by the change in time, not the other way up."),
                 (ws[i + 1], "That is the angular velocity at the end of the interval.")]
        wrong += [(o, "That is the slope of a different part of the graph.") for o in alphas if o not in (a, 0)]
        return askq(rng, fig, intro + f"What is the {thing}'s angular acceleration from t = {t0} s to t = {t1} s?", a, "rad/s²",
                    wrong, sub=sub, tags=tags,
                    why=f"Angular acceleration is the slope of the graph: ({ws[i + 1]} − {ws[i]}) rad/s ÷ ({t1} − {t0}) s = "
                        f"{n_(a)} rad/s².")
    if d == "medium":
        pts = list(zip(times, ws))
        j = rng.choice([k for k in range(i + 1, len(times)) if k - i <= 2])
        t1 = times[j]
        area = _signed_area(pts, t0, t1)[0]
        return askq(rng, fig, intro + f"Through what angle does the {thing} turn from t = {t0} s to t = {t1} s?", area, "rad",
                    [(ws[j] * (t1 - t0), "That uses the final angular velocity for the whole interval. Find the area under the line."),
                     (ws[i] * (t1 - t0), "That uses the first angular velocity for the whole interval. Find the area under the line."),
                     (abs(ws[j] - ws[i]) * (t1 - t0), "The area reaches down to the time axis, not only between the two readings."),
                     (area / 2, "Add the whole area between the line and the time axis."),
                     (ws[j] * t1, "Use the length of the interval, not the clock reading at its end."),
                     (area + (t1 - t0), "Add the areas of the rectangles and triangles under the line.")],
                    sub=sub, tags=tags + ["area"],
                    why=f"The angle turned is the area under the angular velocity-time graph. From t = {t0} s to t = {t1} s "
                        f"that area is {n_(area)} rad.")
    inertia = rng.choice([Fraction(1, 2), 2, 3, 4, 5, Fraction(5, 2)])
    tau = inertia * abs(a)
    return askq(rng, fig, intro + f"The {thing}'s rotational inertia is {n_(inertia)} kg·m². What is the magnitude of the net "
                                  f"torque on it from t = {t0} s to t = {t1} s?", tau, "N·m",
                [(inertia * abs(ws[i + 1] - ws[i]), "Use the angular acceleration, the slope, not the change in angular velocity."),
                 (inertia * ws[i + 1], "Torque is rotational inertia times angular acceleration, not times angular velocity."),
                 (inertia * ws[i], "Torque is rotational inertia times angular acceleration, not times angular velocity."),
                 (Fraction(abs(a)) / inertia, "Multiply the rotational inertia by the angular acceleration."),
                 (abs(a), "That is the angular acceleration. Multiply it by the rotational inertia."),
                 (tau * 2, "Net torque = Iα, with α the slope of the graph."), (tau / 2, "Net torque = Iα, with α the slope of the graph.")],
                sub=sub, tags=tags + ["torque"],
                why=f"The angular acceleration is the slope, {n_(a)} rad/s². Net torque = Iα = ({n_(inertia)})({n_(abs(a))}) = "
                    f"{n_(tau)} N·m.")


# --------------------------------------------------------------------------- Unit 6: angular momentum

@family("graph")
def pf_angular_momentum_graph(rng, d):
    """Angular momentum against time (slope is net torque) and torque against time (area is angular impulse)."""
    thing = rng.choice(["disk", "wheel", "turntable", "flywheel"])
    sub, tags = ("angular_impulse" if d == "hard" else "angular_momentum"), ["rotation", "angular_momentum"]
    if d == "hard":
        times, taus = _at(rng)
        pts = []
        for k, a in enumerate(taus):
            pts += [(times[k], a), (times[k + 1], a)]
        fig = F.graph(f"Net torque on a {thing}", "Time (s)", "Torque (N·m)", (0, times[-1], 1), (-4, 4, 1), lines=[F.line("", pts)])
        dls = [a * (times[k + 1] - times[k]) for k, a in enumerate(taus)]
        l0 = rng.choice([4, 6, 8, 10, 12])
        lf = l0 + sum(dls)
        T = times[-1]
        return askq(rng, fig, f"The graph shows the net torque on a {thing} that turns about a fixed axle. At t = 0 the {thing}'s "
                              f"angular momentum is {l0} kg·m²/s, in the positive direction. What is its angular momentum at "
                              f"t = {T} s?", lf, "kg·m²/s",
                    [(sum(dls), "That is the change in angular momentum. Add it to the angular momentum at t = 0."),
                     (l0 + sum(abs(x) for x in dls), "A negative torque lowers the angular momentum; do not add its area."),
                     (l0 + taus[-1] * T, "The torque changes; add the area of each rectangle."),
                     (l0 + sum(taus), "Multiply each torque by the time it lasts before adding."),
                     (l0 - sum(dls), "Area above the time axis raises the angular momentum and area below it lowers it."),
                     (lf + 2, "Add the area of each rectangle, with its sign."), (lf - 2, "Add the area of each rectangle, with its sign.")],
                    sub=sub, tags=tags + ["angular_impulse"],
                    why="The area under a torque-time graph is the change in angular momentum. The rectangles give "
                        + ", ".join(n_(x) for x in dls) + f" kg·m²/s, so the angular momentum goes from {l0} to {n_(lf)} kg·m²/s.")
    times, ls, taus, _ = _vt(rng, crossings=0, lo=0, pieces=4 if d == "medium" else None)
    fig = _vt_fig(f"Angular momentum of a {thing}", times, ls, "Angular momentum (kg·m²/s)")
    intro = f"The graph shows the angular momentum of a {thing} that turns about a fixed axle. "
    if d == "easy":
        i = rng.choice([k for k, a in enumerate(taus) if a])
        a, t0, t1 = taus[i], times[i], times[i + 1]
        wrong = [(-a, "Check whether the line rises or falls during that interval."),
                 (ls[i + 1] - ls[i], "That is the change in angular momentum. Divide it by the time taken."),
                 (Fraction(1, a), "Net torque is the change in angular momentum divided by the time, not the other way up."),
                 (ls[i + 1], "That is the angular momentum at the end of the interval.")]
        wrong += [(o, "That is the slope of a different part of the graph.") for o in taus if o not in (a, 0)]
        return askq(rng, fig, intro + f"What is the net torque on the {thing} from t = {t0} s to t = {t1} s?", a, "N·m", wrong,
                    sub=sub, tags=tags + ["torque"],
                    why=f"Net torque is the slope of the angular momentum-time graph: ({ls[i + 1]} − {ls[i]}) kg·m²/s ÷ "
                        f"({t1} − {t0}) s = {n_(a)} N·m.")
    sizes = [abs(a) for a in taus]
    zero = 0 in taus and rng.random() < 0.4
    target = 0 if zero else max(sizes)
    if sizes.count(target) > 1:
        raise Degenerate("tie")
    i = sizes.index(target)
    ivs = [_iv(times[k], times[k + 1]) for k in range(4)]
    note = lambda k: (f"There the slope is {n_(taus[k])} N·m." if taus[k] else "There the line is level, so the net torque is zero.")
    return ask(rng, fig, intro + ("During which interval is the net torque on the " + thing + " zero?" if zero else
                                  f"During which interval is the magnitude of the net torque on the {thing} greatest?"),
               ivs[i], [(ivs[k], note(k)) for k in range(4) if k != i], sub=sub, tags=tags + ["torque"],
               why="Net torque is the slope of the angular momentum-time graph. "
                   + (f"The line is level {ivs[i][0].lower() + ivs[i][1:]}, so the net torque is zero there." if zero else
                      f"The steepest part is {ivs[i][0].lower() + ivs[i][1:]}, where the slope is {n_(taus[i])} N·m."))


# --------------------------------------------------------------------------- Unit 7: oscillations

def _wave(rng):
    """A position-time curve for two cycles of simple harmonic motion:
    amplitude (cm), period (s), the starting quarter and the figure."""
    amp = rng.choice([2, 3, 4, 5, 6, 8, 10])
    period = rng.choice([Fraction(2, 5), Fraction(4, 5), Fraction(6, 5), 2, 4, 8])
    start = rng.choice([0, 1, 2, 3])                       # quarter-cycles past the positive extreme at t = 0
    quarter = Fraction(period) / 4
    f = lambda t: amp * math.cos(2 * math.pi * (t / float(period)) + start * math.pi / 2)
    marks = [(k * quarter, [amp, 0, -amp, 0][(k + start) % 4]) for k in range(9)]
    step = 1 if amp <= 5 else 2
    fig = F.curve("Position of an oscillating block", "Time (s)", "Position (cm)", F.axis(0, float(2 * period), float(quarter)),
                  (-amp, amp, step), [("", f, {"n": 48})],
                  alt_first="Position in cm at t = " + ", ".join(n_(t) for t, _ in marks) + " s: " + ", ".join(n_(x) for _, x in marks)
                            + ". A smooth wave passes through these points and turns round at the largest and smallest of them.")
    return amp, Fraction(period), marks, fig


@family("graph")
def pf_shm_position(rng, d):
    """A position-time curve for simple harmonic motion: amplitude, period, where the speed is greatest."""
    amp, period, marks, fig = _wave(rng)
    intro = ("A block on a spring oscillates on a level surface with negligible friction. The graph shows the block's "
             "position, measured from its equilibrium position, for two complete cycles. ")
    sub, tags = "shm_data", ["oscillations", "graph"]
    if d == "easy":
        if rng.random() < 0.5:
            return askq(rng, fig, intro + "What is the amplitude of the motion?", amp, "cm",
                        [(2 * amp, "That is the distance between the two extremes. Amplitude is measured from equilibrium."),
                         (Fraction(amp, 2), "Amplitude is the greatest distance from equilibrium."),
                         (4 * amp, "That is the distance covered in one whole cycle."), (float(period), "That number is the period, in seconds."),
                         (amp + 1, "Read the greatest position the curve reaches."), (amp - 1, "Read the greatest position the curve reaches.")],
                        sub=sub, tags=tags,
                        why=f"The curve swings between +{amp} cm and −{amp} cm, so the amplitude is {amp} cm.")
        return askq(rng, fig, intro + "What is the period of the motion?", period, "s",
                    [(period / 2, "That is the time from one extreme to the other: half a cycle."),
                     (period / 4, "That is a quarter of a cycle."), (2 * period, "That is the time for the two cycles shown."),
                     (1 / period, "That is the frequency, in hertz."), (period * 3 / 4, "A full cycle brings the block back to the same position moving the same way."),
                     (period * 3 / 2, "A full cycle brings the block back to the same position moving the same way.")],
                    sub=sub, tags=tags,
                    why=f"One complete cycle, for example from one peak of the curve to the next, takes {n_(period)} s.")
    zeros = [t for t, x in marks if x == 0]
    highs = [t for t, x in marks if x == amp]
    lows = [t for t, x in marks if x == -amp]
    tt = lambda t: f"t = {n_(t)} s"
    if d == "medium":
        if rng.random() < 0.4:
            f = 1 / period
            return askq(rng, fig, intro + "What is the frequency of the motion?", f, "Hz",
                        [(period, "That number is the period. Frequency is its reciprocal."), (2 / period, "Use the time for one whole cycle."),
                         (1 / (2 * period), "The graph shows two cycles; use the time for one."), (f * 4, "Use the time for one whole cycle, not a quarter of one."),
                         (amp, "That number is the amplitude, in centimeters.")],
                        sub=sub, tags=tags + ["frequency"], why=f"The period is {n_(period)} s, so f = 1/T = {n_(f)} Hz.")
        right = rng.choice(zeros)
        wrong = [(tt(t), "There the block is at an extreme of its motion, where it stops for an instant.") for t in rng.sample(highs + lows, 3)]
        return ask(rng, fig, intro + "At which of these times is the block's speed greatest?", tt(right), wrong,
                   sub=sub, tags=tags + ["speed"],
                   why=f"The speed is greatest where the position-time curve is steepest, which is where the block passes "
                       f"through equilibrium (position zero). Of the times listed, that is {tt(right)}.")
    if rng.random() < 0.5:
        vmax = 2 * amp / period
        if vmax.denominator not in (1, 2, 4, 5):
            raise Degenerate("maximum speed does not come out")
        return askq(rng, fig, intro + "What is the block's maximum speed?", vmax, "π cm/s",
                    [(amp / period, "The angular frequency is 2π/T, so the maximum speed is 2πA/T."),
                     (4 * amp / period, "The maximum speed is Aω, with ω = 2π/T."), (2 * amp * period, "Divide by the period; do not multiply by it."),
                     (2 * amp / (2 * period), "Use the time for one cycle, not for the two cycles shown."),
                     (amp, "Multiply the amplitude by the angular frequency, 2π/T.")],
                    sub=sub, tags=tags + ["speed"],
                    why=f"The maximum speed is Aω = A(2π/T) = ({amp})(2π)/{n_(period)} = {u_(vmax, 'π cm/s')}.")
    right = rng.choice(lows)
    wrong = [(tt(t), "There the block is at its greatest positive position, so its acceleration is greatest in the −x direction.") for t in highs]
    wrong += [(tt(t), "There the block passes through equilibrium, where its acceleration is zero.") for t in zeros]
    return ask(rng, fig, intro + "At which of these times is the block's acceleration greatest in the +x direction?", tt(right),
               wrong, sub=sub, tags=tags + ["acceleration"],
               why=f"The spring force, and so the acceleration, points toward equilibrium and is greatest at the extremes. It "
                   f"is in the +x direction when the block is at its most negative position, −{amp} cm, as it is at {tt(right)}.")


@family("graph")
def pf_shm_energy(rng, d):
    """Potential energy against position for an oscillator, with its total energy: amplitude, kinetic energy, spring constant."""
    e, amp = rng.choice([(2, 0.1), (2, 0.2), (4, 0.1), (4, 0.2), (4, 0.4), (8, 0.1), (8, 0.2), (8, 0.4), (16, 0.2), (16, 0.4),
                         (2, 0.5), (4, 0.5), (8, 0.5), (16, 0.5), (32, 0.4), (32, 0.2)])
    k = 2 * e / amp ** 2
    half = amp / 2
    fig = F.curve("Energy of a block on a spring", "Position (m)", "Energy (J)", F.axis(-amp, amp, half), (0, e, e / 4),
                  [("U", lambda x: k * x * x / 2)], hlines=[{"y": e, "label": "E"}],
                  alt_first=f"U is {n_(e)} J at x = -{n_(amp)} m and at x = {n_(amp)} m, {n_(e / 4)} J at x = -{n_(half)} m and at "
                            f"x = {n_(half)} m, and 0 at x = 0: a curve shaped like a bowl. The dashed line E is level at {n_(e)} J.")
    intro = ("A block on a spring oscillates on a level surface with negligible friction. Curve U shows the spring potential "
             "energy as a function of the block's position, and the dashed line E shows the total mechanical energy. ")
    sub, tags = "shm_energy", ["oscillations", "energy"]
    if d == "easy":
        if rng.random() < 0.5:
            return askq(rng, fig, intro + "What is the amplitude of the oscillation?", amp, "m",
                        [(2 * amp, "That is the distance between the two turning points. Amplitude is measured from equilibrium."),
                         (half, "The block turns back where the potential energy equals the total energy."),
                         (e, "That number is the total energy, in joules."), (amp / 4, "The block turns back where curve U meets line E."),
                         (amp * 4, "The block turns back where curve U meets line E.")],
                        sub=sub, tags=tags,
                        why=f"The block turns back where all its energy is potential, where curve U meets line E: x = ±{n_(amp)} m. "
                            f"The amplitude is {n_(amp)} m.")
        return askq(rng, fig, intro + "What is the block's kinetic energy as it passes through x = 0?", e, "J",
                    [(e / 2, "At x = 0 the potential energy is zero, so all the energy is kinetic."),
                     (e / 4, "At x = 0 the potential energy is zero, so all the energy is kinetic."),
                     (e * 2, "The kinetic energy cannot be more than the total energy."), (e * 3 / 4, "That is the kinetic energy half-way to a turning point.")],
                    sub=sub, tags=tags + ["kinetic_energy"],
                    why=f"K = E − U. At x = 0 the curve reads U = 0, so K = {n_(e)} J, the whole of the energy.")
    if d == "medium":
        side = rng.choice([1, -1])
        return askq(rng, fig, intro + f"What is the block's kinetic energy when it is at x = {n_(side * half)} m?", e * 3 / 4, "J",
                    [(e / 4, "That is the potential energy there. The kinetic energy is the rest of the total."),
                     (e / 2, "Half-way to the turning point the potential energy is a quarter of the total, not half."),
                     (e, "That is the total energy. Subtract the potential energy at that position."),
                     (e * 5 / 4, "Kinetic and potential energy add up to the total; subtract, do not add.")],
                    sub=sub, tags=tags + ["kinetic_energy"],
                    why=f"K = E − U. At x = {n_(side * half)} m the curve reads U = {n_(e / 4)} J, so K = {n_(e)} − {n_(e / 4)} = "
                        f"{n_(e * 3 / 4)} J.")
    if rng.random() < 0.5:
        return askq(rng, fig, intro + "What is the spring constant?", k, "N/m",
                    _tidy_wrong([(e / amp ** 2, "At the turning point E = ½kA², so k = 2E/A²."), (2 * e / amp, "The amplitude is squared: k = 2E/A²."),
                                 (e / amp, "At the turning point E = ½kA², so k = 2E/A²."), (4 * e / amp ** 2, "At the turning point E = ½kA², so k = 2E/A²."),
                                 (2 * e * amp ** 2, "Divide by A²; do not multiply by it."), (k / 4, "Use the amplitude, where U equals E, not half of it.")], 2),
                    sub=sub, tags=tags + ["spring_constant"],
                    why=f"At a turning point all the energy is potential: ½kA² = E, so k = 2E/A² = 2({n_(e)})/({n_(amp)})² = {n_(k)} N/m.")
    ms = [(m, math.isqrt(int(2 * e / m))) for m in (0.25, 0.5, 1, 2, 4, 8, 16) if 2 * e / m == math.isqrt(int(2 * e / m)) ** 2]
    m, v = rng.choice(ms)
    return askq(rng, fig, intro + f"The block's mass is {n_(m)} kg. What is its speed as it passes through x = 0?", v, "m/s",
                _tidy_wrong([(e / m, "That is E/m. Use ½mv² = E and take the square root."), (2 * e / m, "That is v². Take the square root."),
                             (math.sqrt(e / m), "At x = 0 all the energy is kinetic: ½mv² = E, so v² = 2E/m."),
                             (math.sqrt(2 * e * 3 / 4 / m), "At x = 0 the potential energy is zero, so the kinetic energy is the whole of E."),
                             (v * 2, "At x = 0 all the energy is kinetic: ½mv² = E."), (v / 2, "At x = 0 all the energy is kinetic: ½mv² = E.")]),
                sub=sub, tags=tags + ["speed"],
                why=f"At x = 0 the potential energy is zero, so ½mv² = {n_(e)} J. Then v² = 2({n_(e)})/{n_(m)} = {v * v} and v = {v} m/s.")


# --------------------------------------------------------------------------- Unit 8: fluids

RHO_WATER = "The density of water is 1,000 kg/m³."


def _tank(depth, layers, marks):
    """An open tank ``depth`` meters deep with a depth scale beside it.
    ``layers`` is ``[(name, thickness in meters, palette color)]`` from the top;
    ``marks`` is ``[(letter, depth in meters, x)]``."""
    unit = 120 / depth
    y_of = lambda h: round(30 + h * unit, 1)
    els, top = [], 0
    for name, thick, color in layers:
        els.append(F.rect(91, y_of(top), 158, round(thick * unit, 1), fill=color, stroke="none"))
        els.append(F.text(226, y_of(top + thick) - 10, name, size="s"))
        top += thick
    els += [F.segment((91, 30), (249, 30), stroke="accent"), F.polyline([(90, 14), (90, 150), (250, 150), (250, 14)], line_width=2.2),
            F.segment((66, 30), (66, 150)), F.text(52, 12, "depth (m)", size="xs")]
    for h in range(depth + 1):
        els += [F.segment((61, y_of(h)), (66, y_of(h)), line_width=1.2), F.text(50, y_of(h), str(h), size="xs")]
    for letter, h, x in marks:
        els += [F.dots([(x, y_of(h))], r=3.5, fill="ink"), F.text(x + 12, y_of(h), letter)]
    return els


@family("diagram")
def pf_fluid_tank(rng, d):
    """A tank of liquid with marked depths: pressure from depth."""
    sub, tags = "pressure", ["fluids", "pressure"]
    depth = rng.choice([4, 5, 6])
    ha, hb = sorted(rng.sample(range(1, depth + 1), 2))
    if d == "hard":
        d1 = rng.choice(range(1, depth - 1))
        if hb <= d1:
            raise Degenerate("B must be in the lower liquid")
        rho1 = rng.choice([600, 800, 900])
        fig = _dg(_tank(depth, [("oil", d1, "amber"), ("water", depth - d1, "accent")], [("B", hb, 170)]),
                  f"{d1} m of oil on top of {depth - d1} m of water in an open tank; point B is {hb} m below the top surface, in "
                  f"the water. A depth scale beside the tank is marked every meter, from 0 at the top surface to {depth} at the "
                  f"bottom.", 164)
        p = (rho1 * G * d1 + RHO_W * G * (hb - d1)) / 1000
        return askq(rng, fig, f"An open tank holds a layer of oil, of density {rho1} kg/m³, floating on water. The diagram shows the "
                              f"two layers and a depth scale. By how much is the pressure at point B greater than the pressure of "
                              f"the air at the top surface? {RHO_WATER} {USE_G}", p, "kPa",
                    [(RHO_W * G * hb / 1000, "The top layer is oil, which is less dense than water."),
                     (rho1 * G * hb / 1000, "Below the oil the liquid is water, which is denser."),
                     (RHO_W * G * (hb - d1) / 1000, "The oil above the water also presses down."),
                     (rho1 * G * d1 / 1000, "That is the pressure added by the oil alone."),
                     ((rho1 + RHO_W) / 2 * G * hb / 1000, "Add the pressure from each layer; the densities are not simply averaged unless the layers are equally thick."),
                     (p + 100, "The question asks for the pressure above that of the air, so the air's pressure is not added.")],
                    sub=sub, tags=tags + ["layers"],
                    why=f"Each layer adds ρgh. The oil adds ({rho1})(10)({d1}) = {n_(rho1 * G * d1)} Pa and the {hb - d1} m of water "
                        f"above B adds (1,000)(10)({hb - d1}) = {n_(RHO_W * G * (hb - d1))} Pa: {n_(p)} kPa in all.")
    rho = rng.choice([800, 1000, 1000, 1200, 1500])
    name = "water" if rho == 1000 else "liquid"
    fig = _dg(_tank(depth, [(name, depth, "accent")], [("A", ha, 140), ("B", hb, 195)]),
              f"A at {ha} m and B at {hb} m below the surface of the {name} in an open tank {depth} m deep. A depth scale beside "
              f"the tank is marked every meter, from 0 at the surface to {depth} at the bottom.", 164)
    lead = (f"An open tank holds {'water' if rho == 1000 else f'a liquid of density {n_(rho)} kg/m³'}. The diagram shows two "
            f"points in the {name} and a depth scale. ")
    dens = RHO_WATER + " " if rho == 1000 else ""
    if d == "easy":
        letter, h = rng.choice([("A", ha), ("B", hb)])
        p = rho * G * h / 1000
        return askq(rng, fig, lead + f"By how much is the pressure at point {letter} greater than the pressure at the surface? "
                                     f"{dens}{USE_G}", p, "kPa",
                    [(rho * G * (depth - h) / 1000 if depth != 2 * h else p + 10, "Use the depth below the surface, not the height above the bottom."),
                     (rho * G * depth / 1000, "Use the depth of the point, not the depth of the whole tank."),
                     (rho * h / 1000, "The pressure is ρgh; include g."), (p * 10, "1 kPa is 1,000 Pa; check the conversion."),
                     (rho * G * (hb if letter == "A" else ha) / 1000, "That is for the other point.")],
                    sub=sub, tags=tags,
                    why=f"The pressure rises by ρgh below the surface: ({n_(rho)})(10)({h}) = {n_(rho * G * h)} Pa = {n_(p)} kPa.")
    if rng.random() < 0.5:
        p = 100 + rho * G * hb / 1000
        return askq(rng, fig, lead + f"The air above the tank is at a pressure of 100 kPa. What is the absolute pressure at "
                                     f"point B? {dens}{USE_G}", p, "kPa",
                    [(p - 100, "That is the pressure added by the liquid. The air presses on the surface as well."),
                     (100 + rho * G * (depth - hb) / 1000 if depth != 2 * hb else p + 10, "Use the depth below the surface, not the height above the bottom."),
                     (100 - rho * G * hb / 1000, "Pressure increases with depth."), (100 + rho * G * depth / 1000, "Use the depth of point B, not the depth of the tank."),
                     (100 + rho * G * ha / 1000, "That is the absolute pressure at point A.")],
                    sub=sub, tags=tags + ["absolute"],
                    why=f"P = P₀ + ρgh = 100 kPa + ({n_(rho)})(10)({hb}) Pa = 100 kPa + {n_(rho * G * hb / 1000)} kPa = {n_(p)} kPa.")
    dp = rho * G * (hb - ha) / 1000
    return askq(rng, fig, lead + f"By how much is the pressure at point B greater than the pressure at point A? {dens}{USE_G}",
                dp, "kPa",
                [(rho * G * hb / 1000, "That compares point B with the surface, not with point A."),
                 (rho * G * (ha + hb) / 1000, "Subtract the depths; do not add them."),
                 (rho * G * ha / 1000, "That compares point A with the surface."),
                 (rho * (hb - ha) / 1000, "The pressure difference is ρgΔh; include g."),
                 (dp + 100, "The air's pressure acts at both points, so it cancels in the difference.")],
                sub=sub, tags=tags + ["difference"],
                why=f"Only the difference in depth matters: ΔP = ρgΔh = ({n_(rho)})(10)({hb} − {ha}) = "
                    f"{n_(rho * G * (hb - ha))} Pa = {n_(dp)} kPa.")


@family("diagram")
def pf_buoyancy_block(rng, d):
    """A block floating in or held under water: density, buoyant force, tension."""
    sub, tags = "buoyancy", ["fluids", "buoyancy"]
    walls = [F.polyline([(60, 14), (60, 150), (240, 150), (240, 14)], line_width=2.2)]
    if d == "hard":
        vol = rng.choice([1, 2, 3, 4, 5])                       # thousandths of a cubic meter
        b = RHO_W * G * vol // 1000
        hang = rng.random() < 0.5
        m = rng.choice([x for x in ([2, 3, 4, 5, 6, 8, 10] if hang else [0.5, 1, 2, 3, 4]) if (x * G > b) == hang and x * G != b])
        w = m * G
        t = abs(w - b)
        els = [F.rect(61, 50, 178, 100, fill="accent", stroke="none"), F.segment((61, 50), (239, 50), stroke="accent")] + walls
        els.append(F.text(212, 140, "water", size="s"))
        if hang:
            els += [F.segment((120, 8), (180, 8), line_width=2.6), F.segment((150, 8), (150, 84)), F.rect(122, 84, 56, 34, f"{n_(m)} kg", fill="surface")]
            alt = (f"{n_(m)} kg block hanging on a string from a support above an open tank of water. The whole block is below "
                   f"the water's surface and does not touch the bottom.")
        else:
            els += [F.segment((150, 110), (150, 150)), F.rect(122, 76, 56, 34, f"{n_(m)} kg", fill="surface")]
            alt = (f"{n_(m)} kg block held below the surface of the water in an open tank by a string tied to the bottom of the "
                   f"tank. The whole block is under water.")
        fig = _dg(els, alt, 160)
        return askq(rng, fig, f"A {n_(m)} kg block of volume {n_(vol / 1000)} m³ is held at rest, completely under water, by a string"
                              + (" from above" if hang else " tied to the bottom of the tank")
                              + f", as the diagram shows. What is the tension in the string? {RHO_WATER} {USE_G}", t, "N",
                    [(w, "That is the block's weight. The water pushes up on the block as well."),
                     (b, "That is the buoyant force. The string supplies only the difference between it and the weight."),
                     (w + b, "The buoyant force and the weight point in opposite directions, so they are subtracted."),
                     (RHO_W * vol / 1000, "That is the mass of water displaced, in kilograms. Multiply by g for the buoyant force."),
                     (t * 2, "Balance the three forces: tension, weight and buoyant force."), (t / 2, "Balance the three forces: tension, weight and buoyant force.")],
                    sub=sub, tags=tags + ["tension"],
                    why=f"The buoyant force is ρ(water)gV = (1,000)(10)({n_(vol / 1000)}) = {b} N upward and the weight is "
                        f"({n_(m)})(10) = {n_(w)} N downward. The string makes up the difference: T = {n_(t)} N, "
                        f"{'upward' if hang else 'downward'}.")
    total = rng.choice([5, 8, 10, 20, 25])
    below = rng.choice([x for x in range(1, total) if (x * 1000 / total) % 25 == 0 and 0.15 <= x / total <= 0.9])
    above = total - below
    ys = 70
    bottom = ys + round(60 * below / total, 1)
    top = bottom - 60
    els = [F.rect(61, ys, 178, 150 - ys, fill="accent", stroke="none"), F.segment((61, ys), (239, ys), stroke="accent")] + walls
    els += [F.rect(100, top, 70, 60, fill="surface"), F.segment((176, top), (184, top), line_width=1.2),
            F.segment((176, ys), (184, ys), line_width=1.2), F.segment((176, bottom), (184, bottom), line_width=1.2),
            F.segment((180, top), (180, bottom), line_width=1.2),
            F.text(206, round((top + ys) / 2, 1), f"{above} cm", size="s", halo=True),
            F.text(206, round((ys + bottom) / 2, 1), f"{below} cm", size="s", halo=True), F.text(212, 140, "water", size="s")]
    fig = _dg(els, f"{above} cm of a block's height is above the water and {below} cm of it is below the water: a rectangular "
                   f"block {total} cm tall floats upright in an open tank of water.", 160)
    lead = "A rectangular block floats at rest in water, as the diagram shows. "
    if d == "easy":
        rho = RHO_W * below / total
        return askq(rng, fig, lead + f"What is the density of the block? {RHO_WATER}", rho, "kg/m³",
                    [(RHO_W * above / total, "The fraction under water, not the fraction above it, equals the ratio of the densities."),
                     (RHO_W * below / above if above else rho * 2, "Compare the part under water with the whole height, not with the part above the water."),
                     (RHO_W, "A block as dense as water would float with none of it above the surface."),
                     (RHO_W * total / below, "A floating block is less dense than the water."),
                     (rho / 10, "Multiply the fraction under water by 1,000 kg/m³.")],
                    sub=sub, tags=tags + ["density"],
                    why=f"A floating object displaces its own weight of water, so the fraction of it under water equals the ratio "
                        f"of the densities: {below}/{total} of 1,000 kg/m³ = {n_(rho)} kg/m³.")
    area = rng.choice([0.01, 0.02, 0.05, 0.1, 0.2])
    b = RHO_W * G * area * below / 100
    if rng.random() < 0.5:
        return askq(rng, fig, lead + f"The block's base has an area of {area} m². What is the buoyant force on the block? "
                                     f"{RHO_WATER} {USE_G}", b, "N",
                    [(RHO_W * G * area * total / 100, "Only the part of the block under water displaces water."),
                     (RHO_W * G * area * above / 100, "Use the depth of the part under water, not the height above it."),
                     (RHO_W * area * below / 100, "That is the mass of water displaced, in kilograms. Multiply by g."),
                     (b * 100, "Change the centimeters to meters."), (b / 10, "The buoyant force is ρgV for the water displaced.")],
                    sub=sub, tags=tags,
                    why=f"The block displaces a volume ({area} m²)({below / 100} m) = {n_(area * below / 100)} m³ of water, so the "
                        f"buoyant force is ρgV = (1,000)(10)({n_(area * below / 100)}) = {n_(b)} N.")
    return askq(rng, fig, lead + f"The block's base has an area of {area} m². What is the mass of the block? {RHO_WATER}",
                b / G, "kg",
                [(RHO_W * area * total / 100, "That would be the mass of a block of water of the whole height. Only the part under water counts."),
                 (RHO_W * area * above / 100, "Use the depth of the part under water, not the height above it."),
                 (b, "That is the buoyant force in newtons. The mass is that weight divided by g."),
                 (b / G * 100, "Change the centimeters to meters."), (b / G / 10, "A floating block's mass equals the mass of the water it displaces.")],
                sub=sub, tags=tags + ["mass"],
                why=f"A floating block has the same mass as the water it displaces: (1,000 kg/m³)({area} m²)({below / 100} m) = "
                    f"{n_(b / G)} kg.")


@family("graph")
def pf_pressure_depth(rng, d):
    """Pressure against depth in a liquid: a straight line whose slope is ρg."""
    sub, tags = "pressure", ["fluids", "pressure", "slope"]
    for _ in range(400):
        if d == "hard":
            p0, slope = rng.choice([20, 40, 60, 80]), rng.choice([2, 4, 5, 6, 8, 12, 15, 16, 20])
        else:
            p0, slope = rng.choice([100, 100, 120, 140, 160]), rng.choice([8, 10, 12, 14, 15, 16, 20])
        top = p0 + 10 * slope
        step = 20 if top - (0 if d == "hard" else p0) <= 200 else 40
        on = [x for x in range(1, 11) if (p0 + slope * x) % step == 0]
        if len(on) >= 2 and p0 % step == 0:
            break
    else:
        raise Degenerate("grid")
    lo = 0 if d == "hard" else p0
    hi = math.ceil(top / step) * step
    d1, d2 = on[0], on[-1]
    fig = F.graph("Pressure in a liquid", "Depth (m)", "Pressure (kPa)", (0, 10, 1), (lo, hi, step),
                  lines=[F.line("", [(0, p0), (10, top)])], points=[F.point(d1, p0 + slope * d1), F.point(d2, p0 + slope * d2)])
    if d == "easy":
        dd = rng.choice(on)
        intro = ("A sensor measures the pressure at different depths in a liquid in a closed tank; the gas above the liquid is "
                 "kept at a steady pressure. The graph shows the results. ")
        return askq(rng, fig, intro + f"By how much is the pressure at a depth of {dd} m greater than the pressure at the surface "
                                      f"of the liquid?", slope * dd, "kPa",
                    [(p0 + slope * dd, "That is the pressure at that depth. Subtract the pressure at the surface, where the depth is zero."),
                     (p0, "That is the pressure at the surface."), (slope, "That is the increase for each meter of depth."),
                     (slope * 10, "That is the increase over the whole 10 m shown."), (slope * dd + step, "Subtract the reading at depth 0 from the reading at that depth.")],
                    sub=sub, tags=tags,
                    why=f"The line reads {p0 + slope * dd} kPa at {dd} m and {p0} kPa at the surface, a difference of {slope * dd} kPa.")
    if d == "medium":
        intro = ("A sensor measures the pressure at different depths in a liquid in a closed tank; the gas above the liquid is "
                 "kept at a steady pressure. The graph shows the results. ")
        rho = slope * 1000 / G
        return askq(rng, fig, intro + f"What is the density of the liquid? {USE_G}", rho, "kg/m³",
                    [((p0 + slope * d2) * 1000 / (G * d2), "Use the change in pressure with depth (the slope), not the pressure itself: the line does not start at zero."),
                     (slope * 1000, "The slope of the line is ρg; divide by g."), (slope * 10, "The pressures are in kilopascals: 1 kPa is 1,000 Pa."),
                     (p0 * 1000 / G / 10, "The reading at the surface is the pressure of the gas above the liquid; it does not give the density."),
                     (rho / 2, "The slope of the line is ρg."), (rho * 2, "The slope of the line is ρg.")],
                    sub=sub, tags=tags + ["density"],
                    why=f"P = P₀ + ρgh, so the slope of the line is ρg. The slope is ({p0 + slope * d2} − {p0 + slope * d1}) kPa ÷ "
                        f"({d2} − {d1}) m = {slope} kPa/m = {n_(slope * 1000)} Pa/m, and ρ = {n_(slope * 1000)}/10 = {n_(rho)} kg/m³.")
    intro = ("A probe on another planet lowers a pressure sensor into a lake of water. The graph shows the pressure it measures at "
             "different depths. ")
    return askq(rng, fig, intro + f"What is the acceleration due to gravity on this planet? {RHO_WATER}", slope, "m/s²",
                [(G, "That is the value on Earth. The slope of this line gives ρg for this planet."),
                 ((p0 + slope * d2) / d2, "Use the change in pressure with depth (the slope), not the pressure itself: the line does not start at zero."),
                 (slope * 10, "The slope is ρg with ρ = 1,000 kg/m³ and pressures in kilopascals; check the powers of ten."),
                 (slope / 10, "The slope is ρg with ρ = 1,000 kg/m³ and pressures in kilopascals; check the powers of ten."),
                 (p0 / 10, "The reading at the surface is the pressure of the planet's atmosphere; it does not give g.")],
                sub=sub, tags=tags + ["gravity"],
                why=f"P = P₀ + ρgh, so the slope of the line is ρg. The slope is ({p0 + slope * d2} − {p0 + slope * d1}) kPa ÷ "
                    f"({d2} − {d1}) m = {slope} kPa/m = {n_(slope * 1000)} Pa/m, so g = {n_(slope * 1000)}/1,000 = {slope} m/s².")


@family("diagram")
def pf_pipe(rng, d):
    """Water in a pipe that narrows: continuity, and Bernoulli's equation for a level pipe."""
    sub, tags = ("bernoulli" if d == "hard" else "continuity"), ["fluids", "flow"]
    ratio = rng.choice([2, 3, 4]) if d != "medium" else rng.choice([2, 3, 4]) ** 2
    v1 = rng.choice([Fraction(1, 2), 1, Fraction(3, 2), 2, 3])
    v2 = v1 * ratio
    if v2 > 30:
        raise Degenerate("speed")
    if d == "medium":
        k = math.isqrt(ratio)
        small = rng.choice([1, 2, 3, 4, 5])
        wide, narrow = f"diameter {small * k} cm", f"diameter {small} cm"
    else:
        small = rng.choice([2, 3, 4, 5, 6, 10])
        wide, narrow = f"area {small * ratio} cm²", f"area {small} cm²"
    els = [F.polygon([(20, 46), (120, 46), (170, 68), (280, 68), (280, 94), (170, 94), (120, 116), (20, 116)], fill="accent"),
           F.arrow((40, 81), (104, 81)), F.arrow((190, 81), (262, 81)),
           F.text(70, 32, wide, size="s"), F.text(70, 130, f"v = {n_(v1)} m/s", size="s"),
           F.text(225, 54, narrow, size="s"), F.text(225, 108, "v = ?", size="s")]
    fig = _dg(els, f"{wide} and v = {n_(v1)} m/s in the wide part; {narrow} and v = ? in the narrow part. A level pipe narrows "
                   f"from left to right, and arrows show the water flowing from the wide part into the narrow part.", 144)
    lead = ("Water flows steadily through a level pipe that narrows, filling it completely. The diagram, which is not drawn to "
            f"scale, gives the {'diameter' if d == 'medium' else 'cross-sectional area'} of each part of the pipe and the speed "
            "of the water in the wide part. ")
    if d == "easy":
        return askq(rng, fig, lead + "What is the speed of the water in the narrow part?", v2, "m/s",
                    [(v1 / ratio, "The water speeds up where the pipe narrows; it does not slow down."),
                     (v1, "The same volume must pass each point every second, so the speed changes with the area."),
                     (v1 * (ratio - 1), "Use A₁v₁ = A₂v₂: multiply by the ratio of the areas."),
                     (v1 * ratio * ratio, "The speed is inversely proportional to the area, not to its square."),
                     (v1 + ratio, "Use A₁v₁ = A₂v₂.")],
                    sub=sub, tags=tags + ["continuity"],
                    why=f"The flow rate is the same in both parts: A₁v₁ = A₂v₂, so v₂ = ({small * ratio})({n_(v1)})/{small} = {n_(v2)} m/s.")
    if d == "medium":
        return askq(rng, fig, lead + "How fast does the water move through the narrow part?", v2, "m/s",
                    [(v1 * k, "The area depends on the square of the diameter, so the speed rises by the square of the ratio."),
                     (v1 / ratio, "The water speeds up where the pipe narrows."), (v1 / k, "The water speeds up where the pipe narrows."),
                     (v1, "The same volume must pass each point every second, so the speed changes with the area."),
                     (v1 * ratio * k, "The area depends on the square of the diameter, not on its cube.")],
                    sub=sub, tags=tags + ["continuity"],
                    why=f"A₁v₁ = A₂v₂, and area is proportional to diameter squared. The diameter falls by a factor of {k}, so the "
                        f"area falls by a factor of {ratio} and the speed rises to ({ratio})({n_(v1)}) = {n_(v2)} m/s.")
    dp = RHO_W * (v2 * v2 - v1 * v1) / 2 / 1000
    if len(n_(dp).replace(".", "").strip("0")) > 3:       # 16.875 kPa is more than a student should have to say
        raise Degenerate("unround pressure")
    return askq(rng, fig, lead + f"By how much is the pressure in the narrow part lower than the pressure in the wide part? "
                                 f"{RHO_WATER}", dp, "kPa",
                [(RHO_W * (v2 - v1) ** 2 / 2 / 1000, "Subtract the squares of the speeds, not the speeds themselves."),
                 (RHO_W * v2 * v2 / 2 / 1000, "The water in the wide part is moving too; subtract ½ρv₁²."),
                 (RHO_W * (v2 * v2 - v1 * v1) / 1000, "Each term of Bernoulli's equation is ½ρv²."),
                 (RHO_W * (v2 * v2 + v1 * v1) / 2 / 1000, "The pressure difference comes from the difference of the two ½ρv² terms."),
                 (RHO_W * (v1 * v1 * ratio - v1 * v1) / 2 / 1000, "Find the speed in the narrow part from A₁v₁ = A₂v₂ first, then square it.")],
                sub=sub, tags=tags + ["bernoulli"],
                why=f"Continuity gives v₂ = ({ratio})({n_(v1)}) = {n_(v2)} m/s. For a level pipe, P₁ − P₂ = ½ρ(v₂² − v₁²) = "
                    f"½(1,000)({n_(v2 * v2)} − {n_(v1 * v1)}) = {n_(dp * 1000)} Pa = {n_(dp)} kPa.")


# --------------------------------------------------------------------------- experimental data: best-fit lines

_RESIDUALS = [[1, -2, 1, 0, 0, 0], [0, 1, -2, 1, 0, 0], [0, 0, 1, -2, 1, 0], [0, 0, 0, 1, -2, 1], [1, -1, -1, 1, 0, 0],
              [0, 1, -1, -1, 1, 0], [0, 0, 1, -1, -1, 1], [1, -2, 0, 2, -1, 0], [0, 1, -2, 0, 2, -1], [1, -1, 0, -1, 1, 0],
              [0, 1, -1, 0, -1, 1], [1, -2, 1, 1, -2, 1], [1, -2, 2, -2, 1, 0], [0, 1, -2, 2, -2, 1]]


def _fit_fig(rng, caption, x_label, y_label, x_step, slope, intercept):
    """Six measured points scattered about the line y = intercept + slope x,
    at x = 1 to 6 steps, and that line. The scatter is built from second
    differences, which leave both the mean and the trend of the residuals at
    zero, so the line drawn is exactly the least-squares line of the points."""
    slope, intercept = Fraction(slope), Fraction(intercept)
    xs = [Fraction(x_step) * i for i in range(1, 7)]
    top_line = intercept + slope * xs[-1]
    grid = [intercept + slope * x for x in [0] + xs]
    for step in (50, 40, 30, 25, 20, 15, 12, 10, 8, 6, 5, 4, 3, Fraction(5, 2), 2, 1, Fraction(1, 2), Fraction(2, 5), Fraction(1, 4),
                 Fraction(1, 5), Fraction(1, 10)):
        if sum(1 for v in grid if (v / Fraction(step)).denominator == 1) >= 3 and 3 <= top_line / step <= 8:
            break
    else:
        raise Degenerate("no grid for the line")
    sign = rng.choice([1, -1])
    res = [r * sign for r in rng.choice(_RESIDUALS)]
    if rng.random() < 0.5:
        res = res[::-1]
    unit = Fraction(step) / 5
    ys = [intercept + slope * x + unit * r for x, r in zip(xs, res)]
    hi = max(max(ys), top_line)
    y_top = Fraction(step) * math.ceil(hi / step)
    if min(ys) < 0:
        raise Degenerate("a point below the axis")
    return F.scatter_plot(caption, x_label, y_label, (0, float(xs[-1]), float(x_step)), (0, float(y_top), float(step)),
                          [(float(x), float(y)) for x, y in zip(xs, ys)], fit=("", [(0, float(intercept)), (float(xs[-1]), float(top_line))]))


def _raw_fig(caption, x_label, y_label, xs, f):
    """Six measured points that follow a curve, with no line drawn."""
    ys = [round(f(x), 3) for x in xs]
    top = max(ys)
    step = next(s for s in (0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50) if top / s <= 8)
    gap = round(xs[1] - xs[0], 3)
    return F.scatter_plot(caption, x_label, y_label, (0, xs[-1], gap), (0, round(step * math.ceil(top / step - 1e-9), 3), step),
                          list(zip(xs, ys)))


_LINEAR = {"sqrt": ("{Y}² against {X}", ["{Y} against {X}²", "{Y} against 1/{X}", "{Y}² against 1/{X}", "{Y} against {X}"]),
           "square": ("{Y} against {X}²", ["{Y}² against {X}", "{Y} against √{X}", "{Y} against 1/{X}", "{Y}² against {X}²"]),
           "inverse": ("{Y} against 1/{X}", ["{Y} against {X}²", "{Y}² against {X}", "{Y} against √{X}", "{Y}² against 1/{X}"]),
           "inverse_square": ("{Y} against 1/{X}²", ["{Y} against 1/{X}", "{Y} against {X}²", "{Y}² against {X}", "{Y} against √{X}"]),
           "inverse_sqrt": ("{Y}² against 1/{X}", ["{Y} against 1/{X}", "{Y}² against {X}", "{Y} against {X}²", "{Y} against √{X}"])}


def _linearize(rng, variants, *, sub, tags):
    """Curved raw data: which quantities to plot for a straight line through the origin."""
    story, caption, x_label, y_label, X, Y, kind, xs, f, law = rng.choice(variants)
    stretch = rng.choice([1, 2, 0.5, 1.5])                 # the same law measured over a different range
    xs = [round(x * stretch, 3) for x in xs]
    fig = _raw_fig(caption, x_label, y_label, xs, f)
    right, wrong = _LINEAR[kind]
    fmt = lambda t: t.format(X=X, Y=Y)
    return ask(rng, fig, story + " The graph shows their results, which do not lie on a straight line. Which of these graphs of "
                                 "the same measurements would be a straight line through the origin?", fmt(right),
               [(fmt(w), f"Since {law}, that graph would still be curved.") for w in wrong], sub=sub, tags=list(tags) + ["linearization"],
               why=f"Theory gives {law}. Plotting {fmt(right)} therefore gives a straight line through the origin.")


def _slope_wrong(slope, intercept, x_last, unit_note):
    top = intercept + slope * x_last
    return [(1 / Fraction(slope), "Slope is rise over run: the change in the vertical quantity divided by the change in the horizontal one."),
            (Fraction(top) / x_last, "Use two points on the line and divide the change in one quantity by the change in the other; "
                                     "a single reading divided by its position works only for a line through the origin."),
            (top - intercept, "That is the rise of the line across the whole graph. Divide it by the run."),
            (slope * 2, "Divide the rise between two points on the line by the run between the same two points."),
            (Fraction(slope) / 2, "Divide the rise between two points on the line by the run between the same two points."),
            (intercept, "That is where the line meets the vertical axis, not its slope.")]


@family("graph")
def pf_lab_cart(rng, d):
    """Force against acceleration for a cart: the slope is its mass, the intercept the friction force."""
    sub, tags = "newtons_second_law", ["forces", "experiment", "best_fit"]
    if d == "hard":
        return _linearize(rng, [
            ("Students pull carts of different total mass m along a level track with the same constant force and measure the "
             "acceleration a of each.", "Acceleration of carts pulled by one force", "Mass m (kg)", "Acceleration a (m/s²)", "m", "a",
             "inverse", [0.5, 1, 1.5, 2, 2.5, 3], lambda m: 6 / m, "a = F/m with F constant"),
            ("A puck on a string moves in a horizontal circle of fixed radius on an air table. Students measure the tension F in "
             "the string for six speeds v.", "Tension for a puck moving in a circle", "Speed v (m/s)", "Tension F (N)", "v", "F",
             "square", [1, 2, 3, 4, 5, 6], lambda v: 0.4 * v * v, "F = mv²/r with m and r constant"),
            ("A puck on a string moves in a horizontal circle on an air table, always at the same speed. Students measure the "
             "tension F in the string for six radii r.", "Tension for a puck moving in a circle", "Radius r (m)", "Tension F (N)", "r", "F",
             "inverse", [0.2, 0.4, 0.6, 0.8, 1, 1.2], lambda r: 0.8 / r, "F = mv²/r with m and v constant"),
        ], sub=sub, tags=tags)
    m = rng.choice([Fraction(1, 2), 1, Fraction(3, 2), 2, Fraction(5, 2), 3])
    f = rng.choice([0, 1, 2, 3]) if d == "easy" else rng.choice([1, 2, 3, 4])
    if f == m:
        raise Degenerate("slope equals intercept")
    fig = _fit_fig(rng, "Pulling force and acceleration of a cart", "Acceleration (m/s²)", "Pulling force (N)", 1, m, f)
    intro = ("Students pull a cart along a level track with a force sensor and measure its acceleration for six different pulling "
             "forces. The graph shows their measurements and the best-fit line. ")
    if d == "easy":
        return askq(rng, fig, intro + "What is the slope of the best-fit line?", m, "N per m/s²", _slope_wrong(m, f, 6, ""),
                    sub=sub, tags=tags,
                    why=f"The line passes through (0, {n_(f)}) and (6, {n_(f + 6 * m)}), so its slope is ({n_(f + 6 * m)} − {n_(f)}) N ÷ "
                        f"6 m/s² = {n_(m)} N per m/s².")
    law = (f"Newton's second law for the cart is F − f = ma, so F = ma + f: the slope of the line is the cart's mass and its "
           f"vertical intercept is the friction force f.")
    if rng.random() < 0.5:
        return ask(rng, fig, intro + "What does the slope of the best-fit line represent, and what is its value?",
                   f"The mass of the cart, {n_(m)} kg",
                   [(f"The mass of the cart, {n_(1 / m)} kg", "The slope is the change in force divided by the change in acceleration, not the other way up."),
                    (f"The friction force on the cart, {n_(m)} N", "The friction force is the vertical intercept, the pull needed before the cart accelerates at all."),
                    (f"The acceleration of the cart, {n_(m)} m/s²", "Acceleration is on the horizontal axis; it is not the slope."),
                    (f"The weight of the cart, {n_(m * G)} N", "Force divided by acceleration is a mass, not a weight."),
                    (f"The mass of the cart, {n_(m * 2)} kg", "Divide the change in force between two points on the line by the change in acceleration.")],
                   sub=sub, tags=tags + ["slope"],
                   why=law + f" The slope is ({n_(f + 6 * m)} − {n_(f)}) N ÷ 6 m/s² = {n_(m)} kg.")
    return ask(rng, fig, intro + "What does the vertical intercept of the best-fit line represent, and what is its value?",
               f"The friction force on the cart, {n_(f)} N",
               [(f"The mass of the cart, {n_(f)} kg", "The mass is the slope of the line. The intercept is a force."),
                (f"The friction force on the cart, {n_(m)} N", "That number is the slope. Read where the line meets the vertical axis."),
                (f"The weight of the cart, {n_(f)} N", "The weight acts vertically and is balanced by the track; it does not appear on this graph."),
                (f"The net force on the cart, {n_(f)} N", "At zero acceleration the net force is zero: the pull just balances friction."),
                (f"The friction force on the cart, {n_(f + m)} N", "That is the pull at an acceleration of 1 m/s². Read the line at zero acceleration.")],
               sub=sub, tags=tags + ["intercept"],
               why=law + f" The line meets the vertical axis at {n_(f)} N.")


@family("graph")
def pf_lab_motion(rng, d):
    """Distance against time squared for a cart starting from rest: the slope is half the acceleration."""
    sub, tags = "motion_graphs", ["kinematics", "experiment", "best_fit"]
    if d == "hard":
        return _linearize(rng, [
            ("A cart starts from rest and rolls down a ramp with constant acceleration. Students record its distance x from the "
             "start at six times t.", "Distance of a cart from its start", "Time t (s)", "Distance x (m)", "t", "x",
             "square", [1, 2, 3, 4, 5, 6], lambda t: 0.25 * t * t, "x = ½at² for motion from rest"),
            ("A cart starts from rest and rolls down a ramp with constant acceleration. Students record its speed v at six "
             "distances x from the start.", "Speed of a cart on a ramp", "Distance x (m)", "Speed v (m/s)", "x", "v",
             "sqrt", [0.5, 1, 1.5, 2, 2.5, 3], lambda x: math.sqrt(2 * x), "v² = 2ax for motion from rest"),
            ("Students drop a ball from rest from six heights h and time its fall t to the floor. Air resistance is negligible.",
             "Time for a ball to fall", "Height h (m)", "Time of fall t (s)", "h", "t",
             "sqrt", [0.5, 1, 1.5, 2, 2.5, 3], lambda h: math.sqrt(h / 5), "h = ½gt²"),
        ], sub=sub, tags=tags)
    half = rng.choice([Fraction(1, 4), Fraction(1, 2), Fraction(3, 4), 1, Fraction(3, 2), 2])
    a = 2 * half
    fig = _fit_fig(rng, "Distance of a cart and the square of the time", "Time squared (s²)", "Distance (m)", 1, half, 0)
    intro = ("A cart starts from rest and rolls down a ramp. Students record its distance from the start at six times and plot "
             "the distance against the square of the time. The graph shows their points and the best-fit line. ")
    if d == "easy":
        return askq(rng, fig, intro + "What is the slope of the best-fit line?", half, "m/s²", _slope_wrong(half, 0, 6, ""),
                    sub=sub, tags=tags,
                    why=f"The line passes through (0, 0) and (6, {n_(6 * half)}), so its slope is {n_(6 * half)} m ÷ 6 s² = "
                        f"{n_(half)} m/s².")
    return ask(rng, fig, intro + "What does the slope of the best-fit line represent, and what is the cart's acceleration a?",
               f"It equals a/2, so a = {n_(a)} m/s²",
               [(f"It equals a, so a = {n_(half)} m/s²", "For motion from rest x = ½at², so the slope of x against t² is ½a, not a."),
                (f"It equals 2a, so a = {n_(half / 2)} m/s²", "For motion from rest x = ½at², so the slope is half of a."),
                (f"It equals a/2, so a = {n_(half / 2)} m/s²", "If the slope is ½a, then a is twice the slope."),
                (f"It equals a/2, so a = {n_(half)} m/s²", "If the slope is ½a, then a is twice the slope."),
                (f"It equals 2a, so a = {n_(a)} m/s²", "For motion from rest x = ½at², so the slope is half of a, not twice a."),
                (f"It equals a, so a = {n_(a * 2)} m/s²", "For motion from rest x = ½at², so the slope of x against t² is ½a.")],
               sub=sub, tags=tags + ["slope"],
               why=f"For motion from rest x = ½at², so a graph of x against t² has slope ½a. The slope is {n_(6 * half)} m ÷ 6 s² = "
                   f"{n_(half)} m/s², so a = {n_(a)} m/s².")


@family("graph")
def pf_lab_period(rng, d):
    """Period squared against length for a pendulum: the slope is 4π²/g."""
    sub, tags = "pendulum", ["oscillations", "experiment", "best_fit"]
    if d == "hard":
        return _linearize(rng, [
            ("Students time the swings of a simple pendulum and find its period T for six lengths L.", "Period of a pendulum",
             "Length L (m)", "Period T (s)", "L", "T", "sqrt", [0.2, 0.4, 0.6, 0.8, 1, 1.2], lambda x: 2.0 * math.sqrt(x),
             "T = 2π√(L/g)"),
            ("Students hang six different masses m in turn on the same spring and time the period T of each oscillation.",
             "Period of a mass on a spring", "Mass m (kg)", "Period T (s)", "m", "T", "sqrt", [0.1, 0.2, 0.3, 0.4, 0.5, 0.6],
             lambda x: 2 * math.pi * math.sqrt(x / 20), "T = 2π√(m/k) with k constant"),
            ("Students attach the same block in turn to six springs of different spring constant k and time the period T of each "
             "oscillation.", "Period of a block on different springs", "Spring constant k (N/m)", "Period T (s)", "k", "T",
             "inverse_sqrt", [10, 20, 30, 40, 50, 60], lambda x: 2 * math.pi * math.sqrt(0.5 / x), "T = 2π√(m/k) with m constant"),
        ], sub="period_frequency", tags=tags)
    slope = rng.choice([1, 2, 4, 5, 8, 10, 16, 20])
    g = Fraction(4, slope)
    fig = _fit_fig(rng, "Period squared and length of a pendulum", "Length (m)", "Period squared (s²)", Fraction(1, 5), slope, 0)
    intro = ("In a laboratory on another planet, students time a simple pendulum of six different lengths and plot the square "
             "of its period against its length. The graph shows their points and the best-fit line. ")
    top = slope * Fraction(6, 5)
    if d == "easy":
        return askq(rng, fig, intro + "What is the slope of the best-fit line?", slope, "s²/m", _slope_wrong(slope, 0, Fraction(6, 5), ""),
                    sub=sub, tags=tags,
                    why=f"The line passes through (0, 0) and (1.2, {n_(top)}), so its slope is {n_(top)} s² ÷ 1.2 m = {n_(slope)} s²/m.")
    gs = lambda v: f"g = {u_(v, 'π² m/s²')}"
    return ask(rng, fig, intro + "What does the slope of the best-fit line equal, and what is the acceleration due to gravity g "
                                 "on this planet?", f"It equals 4π²/g, so {gs(g)}",
               [(f"It equals g/4π², so {gs(slope * 4)}", "T = 2π√(L/g) gives T² = (4π²/g)L, so the slope is 4π²/g."),
                (f"It equals g/4π², so {gs(g)}", "T = 2π√(L/g) gives T² = (4π²/g)L, so the slope is 4π²/g."),
                (f"It equals 4π²/g, so {gs(Fraction(slope, 4))}", "If the slope is 4π²/g, then g = 4π² ÷ slope."),
                (f"It equals 2π/g, so g = {u_(Fraction(2, slope), 'π m/s²')}", "Squaring T = 2π√(L/g) gives 4π²/g, not 2π/g."),
                (f"It equals 4π²/g, so {gs(g * 2)}", "If the slope is 4π²/g, then g = 4π² ÷ slope."),
                (f"It equals 4π²/g, so {gs(g / 2)}", "If the slope is 4π²/g, then g = 4π² ÷ slope.")],
               sub=sub, tags=tags + ["slope"],
               why=f"T = 2π√(L/g), so T² = (4π²/g)L: a graph of T² against L has slope 4π²/g. The slope is {n_(top)} s² ÷ 1.2 m = "
                   f"{n_(slope)} s²/m, so g = 4π²/{n_(slope)} = {n_(g)}π² m/s².")


@family("graph")
def pf_lab_tank(rng, d):
    """Exit speed squared against depth for water leaving a hole in a tank: the slope is 2g."""
    sub, tags = ("flow_rate" if d == "hard" else "bernoulli"), ["fluids", "experiment", "best_fit"]
    if d == "hard":
        return _linearize(rng, [
            ("Water runs out of a small hole in the side of a tall open tank. Students measure the speed v of the water leaving "
             "the hole when the water's surface is a height h above the hole, for six values of h.", "Speed of water leaving a tank",
             "Height h (m)", "Speed v (m/s)", "h", "v", "sqrt", [0.1, 0.2, 0.3, 0.4, 0.5, 0.6], lambda h: math.sqrt(20 * h),
             "v² = 2gh"),
            ("Water is pumped at the same volume flow rate through six pipes of different diameter d. Students measure the speed "
             "v of the water in each pipe.", "Speed of water in pipes", "Diameter d (cm)", "Speed v (m/s)", "d", "v",
             "inverse_square", [1, 2, 3, 4, 5, 6], lambda x: 36 / (x * x), "v = Q/A and A is proportional to d²"),
            ("Water is pumped at the same volume flow rate through six pipes of different cross-sectional area A. Students "
             "measure the speed v of the water in each pipe.", "Speed of water in pipes", "Area A (cm²)", "Speed v (m/s)", "A", "v",
             "inverse", [2, 4, 6, 8, 10, 12], lambda x: 24 / x, "v = Q/A with Q constant"),
        ], sub=sub, tags=tags)
    g = rng.choice([2, 4, 5, 8, 10, 12, 15])
    slope = 2 * g
    fig = _fit_fig(rng, "Speed squared of water leaving a tank", "Height of surface above hole (m)", "Speed squared (m²/s²)",
                   Fraction(1, 10), slope, 0)
    intro = ("In a laboratory on another planet, water runs out of a small hole in the side of a tall open tank. Students "
             "measure the speed of the water leaving the hole for six heights of the water's surface above the hole, and plot "
             "the square of the speed against that height. The graph shows their points and the best-fit line. ")
    top = slope * Fraction(6, 10)
    if d == "easy":
        return askq(rng, fig, intro + "What is the slope of the best-fit line?", slope, "m/s²", _slope_wrong(slope, 0, Fraction(6, 10), ""),
                    sub=sub, tags=tags,
                    why=f"The line passes through (0, 0) and (0.6, {n_(top)}), so its slope is {n_(top)} m²/s² ÷ 0.6 m = {n_(slope)} m/s².")
    return ask(rng, fig, intro + "What does the slope of the best-fit line equal, and what is the acceleration due to gravity g on "
                                 "this planet?", f"It equals 2g, so g = {n_(g)} m/s²",
               [(f"It equals g, so g = {n_(slope)} m/s²", "Bernoulli's equation gives v² = 2gh, so the slope of v² against h is 2g."),
                (f"It equals g/2, so g = {n_(slope * 2)} m/s²", "Bernoulli's equation gives v² = 2gh, so the slope is 2g."),
                (f"It equals 2g, so g = {n_(slope * 2)} m/s²", "If the slope is 2g, then g is half of the slope."),
                (f"It equals 2g, so g = {n_(Fraction(g, 2))} m/s²", "If the slope is 2g, then g is half of the slope."),
                (f"It equals g/2, so g = {n_(Fraction(g, 2))} m/s²", "Bernoulli's equation gives v² = 2gh, so the slope is 2g."),
                (f"It equals g, so g = {n_(Fraction(g, 2))} m/s²", "Bernoulli's equation gives v² = 2gh, so the slope of v² against h is 2g.")],
               sub=sub, tags=tags + ["slope"],
               why=f"Between the surface and the hole, Bernoulli's equation gives ρgh = ½ρv², so v² = 2gh: a graph of v² against h "
                   f"has slope 2g. The slope is {n_(top)} m²/s² ÷ 0.6 m = {n_(slope)} m/s², so g = {n_(g)} m/s².")
