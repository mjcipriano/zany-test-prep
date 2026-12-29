"""AP Physics 1, topic by topic: what the official list has and the course had not, or hardly.

The list is in content/coverage/apphysics1.json. ``COURSE`` holds computed families, ``SETS``
single questions written by hand, ``SCREENS`` the lesson screens that teach these topics
(see topics.py). g is 10 m/s², as in the rest of the course. Every key of a computed family is
worked out again from the printed question in tools/tests/test_topics_physics.py.
"""
from __future__ import annotations

import functools
import math
from fractions import Fraction as Fr

from . import figures as F
from .ap_core import Degenerate, table
from .ap_data import ask as _ask
from .history_sets import table as _source
from .physics_figures import n_
from .physics_figures import u_ as _u
from .util import mc

G = "Use g = 10 m/s²."
WATER = "The density of water is 1,000 kg/m³."
TRIG = {37: (0.6, 0.8), 53: (0.8, 0.6), 30: (0.5, 0.87)}                 # degrees: (sin, cos)
GIVEN = {a: f"(sin {a}° = {s}, cos {a}° = {c})" for a, (s, c) in TRIG.items()}


# ------------------------------------------------------------------ helpers
def r3(v):
    """Three significant figures, or the whole number."""
    v = float(v)
    if abs(v - round(v)) < 1e-9 or not v:
        return round(v)
    return round(v + math.copysign(1e-9, v), max(0, 2 - math.floor(math.log10(abs(v)))))       # a half rounds up


_FACTORS = ((2, "That is twice the answer. Look for a factor of ½ left out, or a 2 used twice."), (0.5, "That is half of the answer. Look for a factor of ½ too many."),
            (3, "That is three times the answer. Put the numbers into the equation again, one at a time."), (0.25, "That is one fourth of the answer. Look for a factor of ½ used twice."))


def amount(rng, prompt, val, unit, wrong, why, *, sub, stim=None, est=90, exact=True, pads=True):
    """A question whose answer is a number with a unit. ``wrong`` holds ``(value, note)``, best first;
    one that is equal to the answer, or prints the same, is dropped. Three are taken so that the answer
    is as likely to be the smallest option as the largest; where the slips of a family all lie on one
    side of it, twice or half of the answer stands in for the other side (``pads=False`` where that would be absurd)."""
    val = float(val)
    u_ = lambda v, unit: f"{n_(v)}%" if unit == "%" else "1 day" if unit == "days" and v == 1 else _u(v, unit)
    if exact and abs(r3(val) - val) > 1e-9:
        raise Degenerate("an answer with too many figures")
    seen, near, sides = {u_(r3(val), unit)}, [val], ([], [])
    want = rng.randrange(4)                                   # how many wrong answers are to lie below the right one
    for place, (v, note) in enumerate([*wrong, *((val * k, note) for k, note in _FACTORS if val and pads)]):
        s, side = u_(r3(v), unit), sides[float(v) > val]
        if s in seen or any(abs(float(v) - u) <= 0.03 * abs(u) for u in near) or (unit == "%" and float(v) > 100):
            continue
        if place >= len(wrong) and len(side) >= max(2, 3 - want if float(v) > val else want):
            continue
        seen.add(s)
        near.append(float(v))
        side.append((s, note))
    below, above = sides
    fits = [k for k in range(4) if k <= len(below) and 3 - k <= len(above)]
    if not fits:
        raise Degenerate("too few different wrong answers")
    k = min(fits, key=lambda n: (abs(n - want), n))
    return ask(rng, prompt, u_(r3(val), unit), below[:k] + above[:3 - k], why, sub=sub, stim=stim, est=est, rank=False)


def ask(rng, prompt, right, wrong, why, *, sub, stim=None, est=90, rank=True):
    return _ask(rng, prompt, right, wrong, why, stim, est=est, rank=rank, tag="by-topic", sub=sub,
                qtype="data_interpretation" if stim else "multiple_choice")


def two_by_two(rng, prompt, firsts, seconds, not_first, not_second, why, *, sub, stim=None, est=90, join=" and "):
    """Each first part with each second part. The first of each pair is right."""
    note = lambda a, b: " ".join(n for n, bad in ((not_first, a != firsts[0]), (not_second, b != seconds[0])) if bad)
    options = [(f"{a}{join}{b}", note(a, b)) for a in firsts for b in seconds]
    return ask(rng, prompt, options[0][0], options[1:], why, sub=sub, stim=stim, est=est, rank=False)


def in_order(prompt, options, right, notes, why, *, sub, stim=None, est=90):
    """Options with an order of their own (Graph 1 to Graph 4), kept in that order."""
    return mc(prompt, list(options), list(options).index(right), ["Correct." if o == right else notes[o] for o in options],
              subskill=sub, explanation=why, qtype="data_interpretation" if stim else "multiple_choice", est=est, tags=["by-topic"], stimulus=stim)


def _shown(fig):
    """A figure as a stimulus, its description with a plain hyphen for a minus sign (as in physics_figures.py)."""
    fig["alt"] = fig["alt"].replace("−", "-")
    return F.stimulus(fig)


def signs(*values):
    """5 − 8 + 3, from the numbers with their signs."""
    out = n_(values[0])
    for v in values[1:]:
        out += f" {'−' if v < 0 else '+'} {n_(abs(v))}"
    return out


# ------------------------------------------------------------------ Unit 1
WALKS = [("An ant walks along a ruler. The numbers on the ruler grow to the right, and right is the positive direction.", "right", "left", "cm", range(2, 21)),
         ("A drone flies along a straight street that runs east and west. East is the positive direction.", "east", "west", "m", range(20, 181, 10)),
         ("An elevator moves in its shaft. Up is the positive direction.", "up", "down", "m", range(3, 34, 3))]


def one_line(rng, d):
    """1.1: vectors along one line; signs, displacement against distance, a missing component."""
    scene, plus, minus, unit, sizes = rng.choice(WALKS)
    a, b, c = rng.sample(sizes, 3)
    disp, dist = a - b + c, a + b + c
    if not disp or abs(disp) in (a, b, c) or a == b:
        raise Degenerate
    trip = f"{scene} It goes {a} {unit} {plus}, then {b} {unit} {minus}, and then {c} {unit} {plus}."
    if d == "easy":
        return amount(rng, f"{trip} What is its displacement for the whole trip?", disp, unit,
                      [(-disp, f"Check the signs: {plus} is positive and {minus} is negative."), (dist, "That is the distance traveled. Moves in opposite directions partly cancel in a displacement."),
                       (a - b, "That leaves out the last part of the trip."), (a + b - c, f"The last part is {plus} again, so it counts as positive."), (c - b, "That leaves out the first part of the trip.")],
                      f"With {plus} positive, the parts are {signs(a, -b, c)} = {n_(disp)} {unit}.", sub="vectors_one_dimension", est=60)
    if d == "medium":
        return two_by_two(rng, f"{trip} What are the distance it travels and its displacement?", (f"{dist} {unit}", f"{abs(disp)} {unit}"), (f"{n_(disp)} {unit}", f"{n_(-disp)} {unit}"),
                          "Distance has no direction: add the lengths of all three parts.", f"Displacement has a sign, and {plus} is positive.",
                          f"The distance is {a} + {b} + {c} = {dist} {unit}. The displacement is {signs(a, -b, c)} = {n_(disp)} {unit}: it ends {abs(disp)} {unit} to the "
                          f"{plus if disp > 0 else minus} of its start.".replace("to the up of", "above").replace("to the down of", "below").replace("to the east of", "east of").replace("to the west of", "west of"),
                          sub="vectors_one_dimension", est=70, join=" of distance and a displacement of ")
    kind = rng.choice(["force", "velocity"])
    if kind == "force":
        f1, f2, net = rng.randrange(4, 25), -rng.randrange(4, 25), rng.choice([-9, -8, -7, -6, -5, 5, 6, 7, 8, 9])
        f3 = net - f1 - f2
        if not f3 or abs(f3) > 30 or f1 == -f2 or f3 == net:
            raise Degenerate
        return amount(rng, f"Three forces act on a cart along the x-axis. Two of them are {n_(f1)} N and {n_(f2)} N; the signs show their directions. The vector sum of all three is {n_(net)} N. "
                           "What is the third force?", f3, "N",
                      [(-f3, "Subtract the two known forces from the sum, not the other way around."), (net - f1 + f2, "Taking away a negative force adds it."), (net + f1 + f2, "The third force is what the two known ones lack, not the total of all the numbers."),
                       (f1 + f2, "That is the sum of the two forces that are given."), (net, "That is the sum of all three.")],
                      f"The third force is {n_(net)} − {n_(f1)} − ({n_(f2)}) = {signs(net, -f1, -f2)} = {n_(f3)} N.", sub="vectors_one_dimension", est=90)
    v1, v2 = rng.choice([-12, -10, -9, -8, -6, 6, 8, 9, 10, 12]), rng.choice([-7, -5, -4, -3, 3, 4, 5, 7])
    if v1 * v2 > 0:
        raise Degenerate
    dv = v2 - v1
    return amount(rng, f"A puck slides along the x-axis with a velocity of {n_(v1)} m/s, is struck, and then has a velocity of {n_(v2)} m/s. What single velocity vector must be added to the first "
                       "velocity to give the second?", dv, "m/s",
                  [(-dv, "That is the first velocity minus the second. The change is the second minus the first."), (v1 + v2, "That adds the two velocities. Ask what must be added to the first to reach the second."),
                   (-(v1 + v2), "That adds the two sizes with the signs mixed up."), (v2, "Added to the first velocity, that would not cancel the motion the puck had."), (-v1, "That would only bring the puck to rest.")],
                  f"{n_(v1)} + Δv = {n_(v2)}, so Δv = {n_(v2)} − ({n_(v1)}) = {n_(dv)} m/s.", sub="vectors_one_dimension", est=90)


# what the rider does, who, where, the moving frame, the frame that is asked about, its speeds and the rider's
RIDERS = [("walks", "a passenger", "along the aisle", "a train", "ground", range(12, 31), (1, 1.5, 2)), ("walks", "a traveler", "along it", "a moving walkway", "floor", (0.8, 1, 1.2), (1.3, 1.5, 1.6, 1.8)),
          ("runs", "a sailor", "along the deck", "a ship", "water", range(5, 11), (2, 2.5, 3, 4)), ("rolls", "a toy car", "along it", "a sheet of paper", "table", (0.2, 0.3, 0.4), (0.5, 0.6, 0.7))]


def moving_frame(rng, d):
    """1.4: velocities seen by a moving observer, along one line."""
    if d == "easy":
        verb, who, on, name, ground, us, vs = rng.choice(RIDERS)
        u, v = rng.choice(us), rng.choice(vs)
        same = rng.random() < 0.5
        val = u + v if same else abs(u - v)
        why = (f"The two velocities point the same way: {n_(u)} + {n_(v)} = {n_(val)} m/s." if same else
               f"The two velocities point opposite ways: {n_(max(u, v))} − {n_(min(u, v))} = {n_(val)} m/s.")
        moving, rider, name, who = name, who, "the " + name.split(" ", 1)[1].split(" that")[0].replace("moving ", ""), "the " + who.split(" ", 1)[1]
        return amount(rng, f"{moving[0].upper() + moving[1:]} moves at {n_(u)} m/s relative to the {ground}. {rider[0].upper() + rider[1:]} {verb} {on} at {n_(v)} m/s relative to {name}, "
                           f"{'in the direction in which ' + name + ' moves' if same else 'against the direction in which ' + name + ' moves'}. How fast does {who} move relative to the {ground}?", val, "m/s",
                      [(abs(u - v) if same else u + v, "The two velocities point the same way, so they add." if same else "The two velocities point opposite ways, so one is subtracted."),
                       (u, f"That is the velocity of {name} alone."), (v, f"That is the velocity relative to {name}, not relative to the {ground}."), (u + 2 * v if same else abs(u - 2 * v), "Count the second velocity once."),
                       (r3(u * v), "Velocities along a line are added or subtracted, not multiplied.")], why, sub="relative_velocity", est=60)
    if d == "medium":
        a, b = rng.sample(range(8, 34), 2)
        same = rng.random() < 0.5
        if abs(a - b) < 3:
            raise Degenerate
        vb = b if same else -b
        rel = a - vb
        return amount(rng, f"On a straight road, Car A drives east at {a} m/s and Car B drives {'east' if same else 'west'} at {b} m/s. East is positive. What is the velocity of Car A as the driver of Car B measures it?", rel, "m/s",
                      [(vb - a, "That is the velocity of Car B as seen from Car A."), (a + vb, "Subtract the velocity of the observer; do not add it."), (-(a + vb), "Subtract the velocity of the observer from the velocity of the car that is watched."), (a, "That is the velocity relative to the road.")],
                      f"Relative velocity = velocity of A − velocity of the observer = {a} − ({n_(vb)}) = {n_(rel)} m/s.", sub="relative_velocity", est=75)
    v2 = rng.randrange(14, 29)
    v1 = v2 + rng.choice([4, 5, 6, 8, 10])
    t = rng.choice([10, 12, 15, 20, 25, 30, 40])
    gap = (v1 - v2) * t
    if v1 > 36:
        raise Degenerate
    lead = f"A truck drives along a straight road at {v2} m/s. A car {gap} m behind it follows in the same direction at {v1} m/s. Both speeds are measured relative to the road and stay the same."
    if rng.random() < 0.5:
        return amount(rng, f"{lead} How long does the car take to reach the truck?", t, "s",
                      [(gap / (v1 + v2), "Seen from the truck, the car comes closer at the difference of the speeds, not at the sum."), (gap / v1, "The truck does not wait. Use the speed of the car relative to the truck."), (gap / v2, "That is the time the truck takes to cover that distance."), (2 * t, "The gap closes at a constant rate; there is no factor of 2.")],
                      f"In the frame of the truck, the car moves at {v1} − {v2} = {v1 - v2} m/s. It closes {gap} m in {gap} ÷ {v1 - v2} = {t} s.", sub="relative_velocity", est=90)
    return amount(rng, f"{lead} How far does the car travel along the road before it reaches the truck?", v1 * t, "m",
                  [(gap, "That is how far the car moves relative to the truck. The road is another frame."), (v2 * t, "That is how far the truck travels in that time."), (r3(v1 * gap / v2), "The time is the gap divided by the difference of the speeds."), (gap + v1 * t, "The gap is already part of what the car drives.")],
                  f"In the frame of the truck, the car closes {gap} m at {v1 - v2} m/s, which takes {t} s. In the frame of the road it then drives {v1}({t}) = {n_(v1 * t)} m.", sub="relative_velocity", est=110)


# Shapes for small sketches: points from (0, 0) to (1, 1), or down to −1 where the quantity is negative.
def _wave(f):
    return [(i / 24, f(i / 24)) for i in range(25)]


SKETCH = {"flat": ("level, above zero", [(0, .6), (1, .6)]), "zero": ("along the axis, at zero all the time", [(0, 0), (1, 0)]), "low": ("level, below zero", [(0, -.6), (1, -.6)]),
          "up": ("a straight line that rises from zero", [(0, 0), (1, .85)]), "down": ("a straight line that falls from a positive value to zero at the end", [(0, .85), (1, 0)]),
          "cross": ("a straight line that falls from a positive value, crosses zero halfway and ends below zero", [(0, .8), (1, -.8)]), "rise": ("a straight line that rises from a negative value, crosses zero halfway and ends above zero", [(0, -.8), (1, .8)]),
          "flat-down": ("level, above zero, then a straight fall to zero at the end", [(0, .7), (.5, .7), (1, 0)]), "up-flat": ("a straight rise from zero, then level", [(0, 0), (.5, .75), (1, .75)]),
          "flat-low": ("level, above zero, then a sudden drop to a level part below zero", [(0, .6), (.5, .6), (.5, -.6), (1, -.6)]), "zero-low": ("along the axis at zero, then level, below zero", [(0, 0), (.5, 0), (.5, -.6), (1, -.6)]),
          "zero-high": ("along the axis at zero, then level, above zero", [(0, 0), (.5, 0), (.5, .6), (1, .6)]), "high-zero": ("level, above zero, then along the axis at zero", [(0, .6), (.5, .6), (.5, 0), (1, 0)]),
          "steeper": ("a curve that starts at zero and rises more and more steeply", _wave(lambda t: .9 * t * t)), "flatter": ("a curve that starts at zero, rises steeply and then levels off", _wave(lambda t: .85 * (1 - (1 - t) ** 2))),
          "hump": ("a curve that rises from zero to a highest point halfway and comes back to zero", _wave(lambda t: 3.4 * t * (1 - t))), "bowl": ("a curve that falls from a positive value to a lowest point at zero halfway and rises back", _wave(lambda t: 3.4 * (t - .5) ** 2)),
          "line-curve": ("a straight rise from zero, then a curve that levels off", [(0, 0), (.25, .25), (.5, .5)] + [(.5 + i / 16, .5 + .25 * (1 - (1 - i / 8) ** 2)) for i in range(1, 9)]),
          "curve-line": ("a curve that rises more and more steeply from zero, then a straight rise", [(i / 16, .25 * (i / 8) ** 2) for i in range(9)] + [(.75, .5), (1, .75)]),
          "decay": ("a curve that falls steeply from a positive value and levels off toward zero", _wave(lambda t: .9 * math.exp(-3.2 * t))), "level-off": ("a curve that rises steeply from zero and levels off below a fixed value", _wave(lambda t: .8 * (1 - math.exp(-3.5 * t))))}


def sketches(names, across, along="t"):
    """Four small graphs, numbered 1 to 4, on one canvas."""
    els, words = [], []
    for i, name in enumerate(names):
        x0, y0 = 34 + 150 * (i % 2), 58 + 112 * (i // 2)
        low = min(y for _, y in SKETCH[name][1]) < 0
        base = y0 if low else y0 + 32
        tall = 36 if low else 66
        els += [F.arrow((x0, y0 + 40), (x0, y0 - 40), stroke="ink"), F.arrow((x0, base), (x0 + 104, base), stroke="ink"),
                F.text(x0 - 4, y0 - 34, across, anchor="end", size="s"), F.text(x0 + 100, base + 10, along, size="s"),
                F.text(x0 + 52, y0 - 46, f"Graph {i + 1}", size="s", weight="bold"),
                F.polyline([(round(x0 + 92 * x, 1), round(base - tall * y, 1)) for x, y in SKETCH[name][1]], stroke="accent", line_width=2.4)]
        words.append(f"Graph {i + 1}: {SKETCH[name][0]}")
    return _shown(F.diagram(els, alt=". ".join(words) + f". Each sketch has {across} on the vertical axis and {along} on the horizontal axis.", height=216))


# tier: (story, quantity in words, letter, right sketch, [(wrong sketch, note), three or more], explanation)
STORIES = {
    "easy": [("A cart rolls along a level track at a constant velocity. Then the brakes slow it down at a constant rate until it stops.", "velocity", "v", "flat-down", [("up-flat", "That cart starts from rest and speeds up first."), ("line-curve", "That is the shape of its position graph."), ("high-zero", "That cart would stop in an instant."), ("down", "That cart brakes from the start.")],
              "A constant velocity is a level line. Slowing at a constant rate is a straight line down to zero."),
             ("A train starts from rest and speeds up at a constant rate.", "position", "x", "steeper", [("up", "A straight line means a constant velocity."), ("flatter", "That train is slowing down: the slope gets smaller."), ("flat", "That train is not moving.")],
              "The slope of a position graph is the velocity. It starts at zero and grows, so the curve gets steeper and steeper."),
             ("A stone is dropped from a bridge. Down is the positive direction, and there is no air resistance.", "acceleration", "a", "flat", [("up", "The velocity grows like that. The acceleration does not change."), ("zero", "Then the stone would not speed up."), ("steeper", "The distance fallen grows like that.")],
              "Gravity gives the stone the same acceleration, g, all the way down."),
             ("A cart rolls along a level track at a constant velocity in the positive direction.", "acceleration", "a", "zero", [("flat", "A constant positive acceleration would make it go faster and faster."), ("up", "Its position grows like that, not its acceleration."), ("low", "That would slow it down.")],
              "A constant velocity means no acceleration.")],
    "medium": [("A ball is thrown straight up and caught at the same height. Up is the positive direction, and there is no air resistance.", "velocity", "v", "cross", [("hump", "That is the height of the ball, not its velocity."), ("low", "That is its acceleration: constant and downward."), ("bowl", "That shape is the speed squared, which has no sign. The velocity changes sign at the top."), ("rise", "That would be right if down were positive.")],
                "The velocity starts upward, falls at a constant rate, passes zero at the top and ends as large as it began, downward."),
               ("A ball is thrown straight up and caught at the same height. Up is the positive direction, and there is no air resistance.", "height", "y", "hump", [("cross", "That is the velocity of the ball."), ("up-flat", "The ball does not stay up."), ("bowl", "That is lowest halfway through. The ball is highest then."), ("steeper", "The ball slows on the way up and comes back down.")],
                "The ball rises more and more slowly, turns, and falls faster and faster: a curve with its highest point halfway."),
               ("A car starts from rest at a light, speeds up at a constant rate, and then drives on at the speed it has reached.", "position", "x", "curve-line", [("up-flat", "That is its velocity."), ("line-curve", "That car drives at a steady speed first and then slows down."), ("steeper", "That car goes on speeding up."), ("flatter", "That car slows down all the way.")],
                "While the car speeds up, the slope of its position graph grows. Afterward the slope stays the same."),
               ("A puck slides over ice at a constant velocity and then onto rough concrete, where it slows at a constant rate. It is moving in the positive direction.", "acceleration", "a", "zero-low", [("flat-down", "That is its velocity."), ("high-zero", "On the ice it does not accelerate."), ("zero-high", "Slowing down while moving in the positive direction means a negative acceleration.")],
                "On the ice the acceleration is zero. On the concrete it is constant and points against the motion, so it is negative.")],
    "hard": [("A sky diver steps out of a hovering helicopter and falls until air resistance balances the weight. Down is the positive direction.", "acceleration", "a", "decay", [("level-off", "That is the velocity, which levels off at the terminal speed."), ("flat", "That is a fall without air."), ("up", "The net force shrinks as the air resistance grows, so the acceleration does too.")],
              "The acceleration starts at g. As the speed grows, so does the air resistance; the net force shrinks to zero, and the acceleration with it."),
             ("A sky diver steps out of a hovering helicopter and falls until air resistance balances the weight. Down is the positive direction.", "velocity", "v", "level-off", [("decay", "That is the acceleration, which falls to zero."), ("up", "That is a fall without air."), ("steeper", "The acceleration shrinks during the fall, so the slope cannot grow."), ("flat", "The diver starts from rest.")],
              "The slope of the velocity graph is the acceleration. It starts at g and shrinks to zero, so the curve levels off."),
             ("A cart rolls up a smooth ramp, slows, stops for an instant and rolls back to where it began. Up the ramp is the positive direction.", "acceleration", "a", "low", [("cross", "That is its velocity."), ("flat-low", "The acceleration does not change when the cart turns around: gravity pulls it down the ramp all the time."), ("bowl", "It is not zero at the highest point. The velocity is.")],
              "Along a smooth ramp the acceleration is g sin θ down the ramp on the way up, at the top and on the way back."),
             ("The velocity of a cart on a track is negative at first and rises at a constant rate to an equal positive value.", "position", "x", "bowl", [("rise", "That is its velocity."), ("hump", "That cart moves in the positive direction first and then comes back."), ("steeper", "That cart moves in the positive direction all the time.")],
              "The slope of the position graph is the velocity. It is negative, then zero halfway, then positive: the curve falls, turns and rises.")]}


def which_graph(rng, d):
    """1.3: which of four sketches shows the motion?"""
    story, what, letter, right, wrong, why = rng.choice(STORIES[d])
    chosen = [(right, None)] + rng.sample(wrong, 3)
    rng.shuffle(chosen)
    names = [f"Graph {i + 1}" for i in range(4)]
    notes = {n: note for n, (_, note) in zip(names, chosen)}
    key = next(n for n, (s, _) in zip(names, chosen) if s == right)
    return in_order(f"{story} Which of the four sketches could show the {what} {letter} as a function of time t?", names, key, notes, why, sub="motion_graphs", stim=sketches([s for s, _ in chosen], letter), est=75)


# ------------------------------------------------------------------ Unit 2
def patient(fn):
    """For a family that keeps few of its draws: more tries than ap_core.retrying allows."""
    @functools.wraps(fn)
    def family(rng, d):
        for _ in range(600):
            try:
                return fn(rng, d)
            except Degenerate:
                pass
        return fn(rng, d)
    return family


@patient
def balance_point(rng, d):
    """2.1: the center of mass of three or four small objects, on a line and in a plane."""
    ms = [rng.randrange(1, 7) for _ in range(3)]
    M = sum(ms)
    if d == "easy":
        x = [0] + sorted(rng.sample(range(1, 11), 2))
        cm = Fr(sum(m * p for m, p in zip(ms, x)), M)
        if cm.denominator not in (1, 2) or len(set(ms)) < 2 or cm in x:
            raise Degenerate
        return amount(rng, f"Three small objects lie on a line: {ms[0]} kg at x = 0, {ms[1]} kg at x = {x[1]} m and {ms[2]} kg at x = {x[2]} m. Where is the center of mass of the three?", cm, "m",
                      [(sum(x) / 3, "That is the mean of the positions. Each position counts in proportion to the mass there."), (x[2] / 2, "That is halfway along the line. The masses are not spread evenly."),
                       (Fr(sum(m * p for m, p in zip(ms, x)), ms[1] + ms[2]), "The object at x = 0 adds nothing on top, but its mass belongs to the total underneath."), (x[1], "The middle object is not at the balance point.")],
                      f"x = ({ms[0]}(0) + {ms[1]}({x[1]}) + {ms[2]}({x[2]})) ÷ {M} = {n_(cm)} m.", sub="center_of_mass", est=80)
    a, b = rng.randrange(2, 13), rng.randrange(2, 13)
    X, Y = Fr(ms[1] * a, M), Fr(ms[2] * b, M)
    pair = lambda p, q: f"({n_(r3(p))} m, {n_(r3(q))} m)"
    if d == "medium":
        if X.denominator > 2 or Y.denominator > 2 or X == Y or a == b or ms[1] == ms[2]:
            raise Degenerate
        wrong = [(pair(Y, X), "The two coordinates are switched."), (pair(Fr(a, 3), Fr(b, 3)), "Each object counts in proportion to its mass."), (pair(Fr(a, 2), Fr(b, 2)), "That is the middle of the rectangle, whatever the masses are."),
                 (pair(Fr(ms[1] * a, ms[0] + ms[1]), Fr(ms[2] * b, ms[0] + ms[2])), "Divide by the total mass of all three objects, for both coordinates.")]
        return ask(rng, f"Three small objects lie on a table: {ms[0]} kg at the origin, {ms[1]} kg at x = {a} m on the x-axis and {ms[2]} kg at y = {b} m on the y-axis. Where is the center of mass (x, y) of the three?",
                   pair(X, Y), wrong, f"Work out each coordinate by itself, over the total mass of {M} kg: x = {ms[1]}({a}) ÷ {M} = {n_(X)} m and y = {ms[2]}({b}) ÷ {M} = {n_(Y)} m.", sub="center_of_mass", est=100)
    m3 = rng.randrange(1, 7)
    x3, y3 = Fr(-ms[0] * a, m3), Fr(-ms[1] * b, m3)
    if x3.denominator > 2 or y3.denominator > 2 or x3 == y3 or abs(x3) > 15 or abs(y3) > 15 or m3 in ms[:2] or a == b:
        raise Degenerate
    return ask(rng, f"A {ms[0]} kg object lies on the x-axis at x = {a} m, and a {ms[1]} kg object on the y-axis at y = {b} m. Where must a {m3} kg object be placed so that the center of mass of the three is at the origin?", pair(x3, y3),
               [(pair(-x3, -y3), "On that side it would pull the center of mass farther from the origin."), (pair(y3, x3), "The two coordinates are switched."), (pair(-a, -b), f"That would balance objects of equal mass. This one has {m3} kg."),
                (pair(Fr(-m3 * a, ms[0]), Fr(-m3 * b, ms[1])), "The ratio of the masses is upside down: a heavier object goes closer to the origin.")],
               f"Each sum of mass times coordinate must be zero. {ms[0]}({a}) + {m3 if m3 != 1 else ''}x = 0 gives x = {n_(x3)} m, and {ms[1]}({b}) + {m3 if m3 != 1 else ''}y = 0 gives y = {n_(y3)} m.", sub="center_of_mass", est=120)


def hung_by_ropes(rng, d):
    """2.4: forces in balance, in two directions."""
    if d == "easy":
        a, b, c = rng.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17)])
        k = rng.choice([1, 2, 3, 5, 10]) if a == 3 else rng.choice([1, 2, 5])
        p, q = rng.sample([a * k, b * k], 2)
        return amount(rng, f"A ring lies at rest on a smooth table while three ropes pull on it. One pulls north with {p} N and one pulls east with {q} N. How hard does the third rope pull?", c * k, "N",
                      [(p + q, "The first two pulls are at a right angle, so they do not simply add."), (abs(p - q), "Subtract forces only when they point in opposite directions."), (max(p, q), "The third rope has to balance both of the others."), (r3((p + q) / 2), "Forces are not averaged. Combine the two pulls as vectors.")],
                      f"The net force is zero, so the third pull is as large as the first two together: √({p}² + {q}²) = {c * k} N, toward the southwest.", sub="equilibrium", est=75)
    ang = rng.choice([37, 53])
    s_, c_ = TRIG[ang]
    W = rng.choice([12, 18, 24, 30, 36, 48, 60, 72, 90, 96, 120, 180, 240])
    if d == "medium":
        T = W / (2 * s_)
        return amount(rng, f"A lamp that weighs {W} N hangs at rest from two ropes of equal length. Each rope makes an angle of {ang}° with the horizontal ceiling. What is the tension in each rope? {GIVEN[ang]}", T, "N",
                      [(W / 2, "Only the upward part of each tension holds the lamp up, so each tension is more than half of the weight."), (W / (2 * c_), "The angle is measured from the ceiling, so the upward part is T sin θ."), (W / s_, "There are two ropes, and each carries half of the weight."),
                       (W * s_ / 2, "Divide by the sine: a rope pulls harder than the part of the pull that points up."), (W, "Each rope carries half of the weight, with only a part of its pull.")],
                      f"The upward parts of the two tensions balance the weight: 2T({s_}) = {W}, so T = {n_(r3(T))} N. The sideways parts cancel.", sub="equilibrium", est=100)
    T, H = W / s_, W * c_ / s_
    side = rng.random() < 0.5
    val = H if side else T
    return amount(rng, f"A lamp that weighs {W} N hangs at rest from a ring. A rope runs from the ring up to the ceiling, at {ang}° above the horizontal, and a second rope runs level from the ring to the wall. "
                       f"What is the tension in the {'level' if side else 'slanted'} rope? {GIVEN[ang]}", val, "N",
                  [(T if side else H, f"That is the tension in the {'slanted' if side else 'level'} rope."), (W, "The slanted rope also pulls sideways, so neither rope simply carries the weight."), (W * s_ / c_, "The upward part of the slanted tension is T sin θ, and it equals the weight."),
                   (W * c_ if side else W * s_, "The weight is a part of the slanted tension, not the other way around."), (W / c_, "The angle is measured from the horizontal, so the upward part uses the sine.")],
                  f"Up and down: T({s_}) = {W}, so T = {n_(r3(T))} N in the slanted rope." + (f" Sideways: the level rope balances T({c_}) = {n_(r3(H))} N." if side else " The level rope pulls only sideways and holds up nothing."), sub="equilibrium", est=120)


def pushed_in_a_row(rng, d):
    """2.3: blocks that push on one another, and push back just as hard."""
    a, b, c = rng.sample(range(1, 9), 3)
    acc = rng.choice([1, 1.5, 2, 2.5, 3, 4])
    if d == "easy":
        return amount(rng, f"Block A ({a} kg) and Block B ({b} kg) stand side by side on a smooth floor. A hand pushes on A, A pushes on B, and the two speed up together at {n_(acc)} m/s². Block A pushes on Block B with {n_(b * acc)} N. With what force does Block B push on Block A?", b * acc, "N",
                      [(a * acc, "That is the net force on Block A: the push of the hand minus the push of Block B."), ((a + b) * acc, "That is the push of the hand."), (0, "Block B pushes back on Block A. Forces come in pairs."), (r3(b * acc / 2), "The two pushes are equal in size, whether the blocks move or not.")],
                      f"By Newton's third law the two blocks push on each other equally hard: {n_(b * acc)} N, in opposite directions. The masses and the acceleration do not matter for that.", sub="force_concepts", est=70)
    if d == "medium":
        F_ = (a + b) * acc
        return amount(rng, f"Block A ({a} kg) and Block B ({b} kg) stand side by side on a smooth floor. A hand pushes on Block A with a level force of {n_(F_)} N, and the two speed up together. With what force does Block B push back on Block A?", b * acc, "N",
                      [(F_, "The hand's push does not pass on in full. A part of it accelerates Block A."), (a * acc, "That is the net force on Block A. The push of Block B equals the push that Block B gets."), (F_ / 2, "The blocks have different masses, so the push is not halved."), (0, "Block A pushes on Block B, so Block B pushes back.")],
                      f"Together: a = {n_(F_)} ÷ {a + b} = {n_(acc)} m/s². Block A must push on Block B with ({b})({n_(acc)}) = {n_(b * acc)} N, and Block B pushes back just as hard.", sub="force_concepts", est=100)
    F_ = (a + b + c) * acc
    first = rng.random() < 0.5
    val = (b + c) * acc if first else c * acc
    ask_ = "Block B push back on Block A" if first else "Block C push back on Block B"
    return amount(rng, f"Blocks A ({a} kg), B ({b} kg) and C ({c} kg) stand in a row on a smooth floor and touch. A hand pushes on Block A, toward the others, with a level force of {n_(F_)} N. With what force does {ask_}?", val, "N",
                  [(c * acc if first else (b + c) * acc, "That is the force between Blocks B and C." if first else "That is the force between Blocks A and B, which has to accelerate two blocks."), (F_, "A part of the hand's push accelerates the blocks before that point."), (b * acc, "That is the net force on Block B alone."), (a * acc, "That is the net force on Block A alone."), (r3(F_ / 3), "The blocks have different masses, so the push is not shared equally.")],
                  f"Together: a = {n_(F_)} ÷ {a + b + c} = {n_(acc)} m/s². " + (f"Block A must push Blocks B and C with ({b} + {c})({n_(acc)}) = {n_(val)} N" if first else f"Block B must push Block C with ({c})({n_(acc)}) = {n_(val)} N") + ", and it is pushed back just as hard.", sub="force_concepts", est=120)


def felt_weight(rng, d):
    """2.6: apparent weight."""
    m = rng.choice([40, 50, 60, 70, 80])
    a = rng.choice([1, 1.5, 2, 2.5, 3, 4])
    if d in ("easy", "medium"):
        if d == "easy":
            up = rng.random() < 0.5
            how = f"accelerates {'upward' if up else 'downward'} at {n_(a)} m/s²"
        else:
            going, change = rng.choice([("up", "faster"), ("up", "slower"), ("down", "faster"), ("down", "slower")])
            up = (going == "up") == (change == "faster")
            how = f"is moving {going} and {'speeding up' if change == 'faster' else 'slowing down'} at {n_(a)} m/s²"
        N = m * (10 + a) if up else m * (10 - a)
        other = m * (10 - a) if up else m * (10 + a)
        return amount(rng, f"A {m} kg person stands on a scale in an elevator that {how}. What does the scale read, in newtons? {G}", N, "N",
                      [(other, f"The acceleration points {'up' if up else 'down'}, so the scale must push with {'more' if up else 'less'} than the weight."), (m * 10, "That is the weight. The scale reads the push N, and the forces are not balanced here."), (m * a, "That is the net force on the person."), (m * (10 + 2 * a if up else 10 - 2 * a), "The net force is ma, counted once.")],
                      ("" if d == "easy" else f"{'Speeding up' if change == 'faster' else 'Slowing down'} on the way {going} means an acceleration that points {'up' if up else 'down'}. ")
                      + f"N − mg = ma with up positive, so N = {m}(10 {'+' if up else '−'} {n_(a)}) = {n_(N)} N.", sub="apparent_weight", est=70 if d == "easy" else 90, pads=False)
    num, den = rng.choice([(3, 4), (1, 2), (4, 5), (6, 5), (5, 4), (3, 2), (7, 10), (13, 10), (3, 5), (7, 5), (9, 10), (11, 10)])
    acc = abs(Fr(num, den) - 1) * 10
    up = num > den
    alt = Fr(num, den) * 10
    if alt == acc:
        alt = Fr(num, den) * 20
    say = {(3, 4): "three fourths", (1, 2): "one half", (4, 5): "four fifths", (3, 5): "three fifths", (6, 5): "6/5", (5, 4): "5/4", (3, 2): "3/2", (7, 5): "7/5", (7, 10): "70%", (13, 10): "130%", (9, 10): "90%", (11, 10): "110%"}[num, den]
    return two_by_two(rng, f"A student stands on a scale in an elevator. While the elevator is changing its speed, the scale reads {say} of what it reads when the elevator is at rest. What is the acceleration of the elevator? {G}",
                      (f"{n_(acc)} m/s²", f"{n_(alt)} m/s²"), ("up", "down") if up else ("down", "up"), "The acceleration comes from the difference between the reading and the weight, not from the reading itself." if alt != Fr(num, den) * 20 else "The difference between the reading and the weight is ma.",
                      f"The scale pushes with {'more' if up else 'less'} than the weight, so the net force points {'up' if up else 'down'}.",
                      f"The reading is N = {n_(Fr(num, den))}mg, so the net force is {n_(abs(Fr(num, den) - 1))}mg and the acceleration is {n_(abs(Fr(num, den) - 1))}(10) = {n_(acc)} m/s², {'up' if up else 'down'}. "
                      f"The elevator is either speeding up on its way {'up' if up else 'down'} or slowing on its way {'down' if up else 'up'}.", sub="apparent_weight", est=110, join=", ")


def friction_graph(ms_, mk, m, top):
    fs, fk = ms_ * m * 10, mk * m * 10
    step = next(s for s in (5, 10, 20, 25, 50) if top / s <= 8 and top % s == 0)
    return _shown(F.graph(f"Friction force on a {m} kg crate", "Pull (N)", "Friction (N)", (0, top, step), (0, math.ceil(fs / step + .5) * step, step),
                              lines=[F.line("", [(0, 0), (fs, fs), (fs, fk), (top, fk)], label_at="none")],
                              alt=f"Friction rises in a straight line from 0 N at a pull of 0 N to {n_(fs)} N at a pull of {n_(fs)} N, drops at once to {n_(fk)} N, and stays at {n_(fk)} N up to a pull of {n_(top)} N."))


def hold_or_slide(rng, d):
    """2.7: static friction is as large as it needs to be, up to a limit."""
    m = rng.choice([5, 10, 20, 25] if d == "hard" else [5, 10, 20, 25, 40])
    ms_, mk = rng.choice([(0.5, 0.3), (0.4, 0.2), (0.6, 0.4), (0.5, 0.4), (0.8, 0.5), (0.4, 0.3), (0.6, 0.5)])
    W, fs, fk = m * 10, ms_ * m * 10, mk * m * 10
    lead = f"A {m} kg crate is at rest on a level floor. Between the crate and the floor the coefficient of static friction is {ms_} and the coefficient of kinetic friction is {mk}."
    if d == "easy":
        P = rng.choice([p for p in range(5, int(fs)) if p % 5 == 0 and p < fs and p != fk] or [0])
        if not P:
            raise Degenerate
        return amount(rng, f"{lead} Someone pushes it with a level force of {P} N, and it does not move. How large is the friction force on the crate? {G}", P, "N",
                      [(fs, "That is the greatest force that static friction can supply. Here it does not need so much."), (fk, "That is the friction on a crate that slides."), (W, "That is the weight of the crate."), (fs - P, "That is how much harder one could push before the crate slips."), (P + fk, "Only one kind of friction acts at a time.")],
                      f"The crate stays at rest, so the net force is zero and friction equals the push: {P} N. The limit, {ms_}({W}) = {n_(fs)} N, is not reached.", sub="static_friction", est=75)
    if d == "medium":
        P = rng.choice([p for p in range(5, 2 * int(fs), 5) if abs(p - fs) >= 5 and p != fk])
        slides = P > fs
        opts = [(f"It {'slides' if slides else 'stays at rest'}, and friction is {n_(fk if slides else P)} N", None), (f"It {'slides' if slides else 'stays at rest'}, and friction is {n_(P if slides else fs)} N", "Once it slides, friction no longer matches the push. It is μₖN." if slides else "That is the limit of static friction. Friction only matches the push."),
                (f"It {'stays at rest' if slides else 'slides'}, and friction is {n_(P if slides else fk)} N", f"The push is {'more' if slides else 'less'} than the limit of static friction, {n_(fs)} N."),
                (f"It {'stays at rest' if slides else 'slides'}, and friction is {n_(fs)} N", f"The push is {'more' if slides else 'less'} than the limit of static friction, {n_(fs)} N, so the crate {'does not hold' if slides else 'holds'}.")]
        return ask(rng, f"{lead} Someone pushes it with a level force of {P} N. What happens? {G}", opts[0][0], opts[1:],
                   f"Static friction can reach {ms_}({W}) = {n_(fs)} N. A push of {P} N is " + (f"more, so the crate slides, and kinetic friction is {mk}({W}) = {n_(fk)} N." if slides else f"less, so friction matches the push: {P} N."), sub="static_friction", est=100, rank=False)
    top = next(t for t in (40, 60, 80, 100, 140, 160, 200, 250, 300, 400) if t >= 1.3 * fs)
    stim = friction_graph(ms_, mk, m, top)
    intro = f"Students pull a {m} kg crate along a level floor with a slowly growing horizontal force and record the friction force on it, as the graph shows."
    kind = rng.choice(["mus", "muk", "acc"])
    if kind == "acc":
        P = rng.choice([p for p in range(int(fs) + 5, top + 1, 5)])
        a = (P - fk) / m
        return amount(rng, f"{intro} What is the acceleration of the crate at the moment when the pull is {P} N?", a, "m/s²",
                      [(P / m, "Friction still acts on the sliding crate. Subtract it first."), ((P - fs) / m, "The crate already slides, so the friction is the lower value on the graph."), (fk / m, "That uses the friction force alone. The net force is the pull minus the friction."), ((P + fk) / m, "Friction points against the pull."), (0, "The crate is past the point where it began to slip.")],
                      f"The crate slides at that pull, so the friction is {n_(fk)} N. The net force is {P} − {n_(fk)} = {n_(P - fk)} N, and a = {n_(P - fk)} ÷ {m} = {n_(r3(a))} m/s².", sub="static_friction", stim=stim, est=110)
    val, other, what, f_ = (ms_, mk, "static", fs) if kind == "mus" else (mk, ms_, "kinetic", fk)
    return amount(rng, f"{intro} What is the coefficient of {what} friction? {G}", val, "",
                  [(other, f"That is the coefficient of {'kinetic' if what == 'static' else 'static'} friction."), (1, "That is the slope of the first part of the graph, where friction only matches the pull."), (f_ / m, "Divide the friction force by the normal force, mg, not by the mass."), (r3((ms_ + mk) / 2), "Static and kinetic friction each have their own value on the graph."), (ms_ - mk, "That is the difference of the two coefficients."), (r3(mk / ms_), "That is the ratio of the two friction forces. Compare the force with the normal force.")],
                  (f"The crate slips when friction reaches its greatest value, {n_(fs)} N." if kind == "mus" else f"Once the crate slides, friction stays at {n_(fk)} N.") + f" Divided by the normal force, {W} N, that is {val}.", sub="static_friction", stim=stim, est=100)


CURVES = [(6, 24, 1.5, 2), (10, 50, 2, 1.5), (8, 20, 3.2, 2.4), (12, 48, 3, 4), (6, 9, 4, 3), (12, 60, 2.4, 1), (12, 30, 4.8, 2), (12, 24, 6, 2.5), (6, 30, 1.2, 0.5), (8, 16, 4, 3), (15, 75, 3, 4), (12, 60, 2.4, 1.8), (15, 50, 4.5, 6), (10, 20, 5, 1.2), (20, 100, 4, 3), (18, 60, 5.4, 7.2)]


def speeding_on_a_curve(rng, d):
    """2.9: tangential and net acceleration on a circular path."""
    v, r, ac, at = rng.choice([c for c in CURVES if c[3] <= 6])
    thing = rng.choice(["motorcycle", "car", "cyclist"] if v <= 10 and at <= 1.5 else ["motorcycle", "race car"])
    if d == "easy":
        t = rng.choice([2, 4, 5, 10])
        v2 = v + at * t
        if v2 * v2 / r > (4 if thing == "cyclist" else 14) or v2 != int(v2):
            raise Degenerate
        return amount(rng, f"A {thing} goes around a circular track of radius {r} m. In {t} s its speed grows steadily from {v} m/s to {int(v2)} m/s. What is its tangential acceleration, the part of the acceleration along the direction of motion?", at, "m/s²",
                      [(ac, "That is the centripetal acceleration at the start, v²/r. It points toward the center."), (r3(v2 * v2 / r), "That is the centripetal acceleration at the end, v²/r. It points toward the center."), (v2 / t, "Use the change in speed, not the speed at the end."), (v2 - v, "That is the change in speed. Divide it by the time.")],
                      f"The tangential acceleration is the rate at which the speed changes: ({int(v2)} − {v}) ÷ {t} = {n_(at)} m/s². The radius does not matter for it.", sub="circular_motion", est=75)
    if d == "medium":
        net = math.hypot(ac, at)
        return amount(rng, f"A {thing} goes around a circular track of radius {r} m. At one moment its speed is {v} m/s and is growing at {n_(at)} m/s². What is the size of its acceleration at that moment?", net, "m/s²",
                      [(ac, "That is the part toward the center alone. The speed is changing as well."), (at, "That is the part along the motion alone. The direction is changing as well."), (ac + at, "The two parts are at a right angle, so they combine by the Pythagorean theorem."), (abs(ac - at), "The two parts are at a right angle. They neither add nor subtract as plain numbers.")],
                      f"Toward the center: v²/r = {v}² ÷ {r} = {n_(ac)} m/s². Along the motion: {n_(at)} m/s². At a right angle they make √({n_(ac)}² + {n_(at)}²) = {n_(r3(net))} m/s².", sub="circular_motion", est=100)
    side = rng.choice(["north", "east", "south", "west"])
    ring = ["north", "east", "south", "west"]                               # clockwise, seen from above
    cw, faster = rng.random() < 0.5, rng.random() < 0.5
    i = ring.index(side)
    center, ahead = ring[(i + 2) % 4], ring[(i + 1) % 4 if cw else (i - 1) % 4]
    behind = ring[(ring.index(ahead) + 2) % 4]
    along = ahead if faster else behind
    diag = lambda p, q: "Toward the " + (p + q if p in ("north", "south") else q + p)
    return ask(rng, f"Seen from above, a car drives {'clockwise' if cw else 'counterclockwise'} around a level circular track and is {'speeding up' if faster else 'slowing down'}. At the moment when it is at the {side}ernmost point of the track, in which direction does its acceleration point?",
               diag(center, along), [(diag(center, ring[(ring.index(along) + 2) % 4]), f"The car is moving {ahead} there and {'speeding up' if faster else 'slowing down'}, so one part of the acceleration points {along}."), (diag(side, along), f"One part of the acceleration points toward the center of the track, which lies to the {center}."),
                                     (diag(side, ring[(ring.index(along) + 2) % 4]), f"The center lies to the {center}, and the car is moving {ahead} there while {'speeding up' if faster else 'slowing down'}.")],
               f"At that point the car moves {ahead}. One part of the acceleration points to the center, {center}. The other points {'along' if faster else 'against'} the motion, {along}, because the car is {'speeding up' if faster else 'slowing down'}. Together they point between the two.", sub="circular_motion", est=110, rank=False)


def bank_for_a_speed(rng, d):
    """2.9: a banked curve that needs no friction, and a ball that swings round as a conical pendulum."""
    if d == "easy":
        v, r = rng.choice([(10, 40), (20, 80), (15, 30), (30, 90), (12, 36), (10, 25), (20, 50), (12, 24), (15, 45), (30, 120), (25, 125), (18, 54), (20, 100), (24, 72), (16, 64)])
        t = v * v / (10 * r)
        return amount(rng, f"A curve in a road has a radius of {r} m. It is to be banked so that a car at {v} m/s needs no friction on it. What must the tangent of the bank angle be? {G}", t, "",
                      [(r3(1 / t), "Upside down: tan θ = v²/(rg)."), (r3(v / r), "The speed is squared, and g belongs underneath with the radius."), (r3(v * v / r), "Divide by g as well."), (r3(v / (10 * r)), "The speed is squared in v²/(rg)."), (2 * t, "There is no factor of 2 in v²/(rg)."), (t / 2, "There is no factor of ½ in v²/(rg).")],
                      f"The inward part of the normal force turns the car and the upward part holds it up, so tan θ = v²/(rg) = {v}² ÷ ({r} × 10) = {n_(r3(t))}.", sub="banked_curves", est=90)
    if d == "medium":
        ang, (s_, c_) = rng.choice([(37, TRIG[37]), (53, TRIG[53])])
        m = rng.choice([0.4, 0.6, 0.8, 1.2, 1.6, 2, 2.4, 3])
        T, F_ = m * 10 / c_, m * 10 * s_ / c_
        return amount(rng, f"A {n_(m)} kg ball on a light string swings around in a level circle, and the string makes an angle of {ang}° with the vertical. What is the size of the net force on the ball? {GIVEN[ang]} {G}", F_, "N",
                      [(T, "That is the tension in the string. Its upward part is canceled by the weight."), (m * 10, "That is the weight. It is balanced by the upward part of the tension."), (r3(m * 10 * c_ / s_), "The tangent is upside down. The angle is measured from the vertical."), (m * 10 * s_, "The weight is the upward part of the tension, so divide by the cosine to find the tension first."), (0, "The ball moves in a circle, so it is accelerating.")],
                      f"Up and down: T({c_}) = {n_(m * 10)} N, so T = {n_(r3(T))} N. The net force is the inward part of the tension, {n_(r3(T))}({s_}) = {n_(r3(F_))} N.", sub="banked_curves", est=110)
    k = rng.choice([2, 3, Fr(1, 2), Fr(3, 2)])
    r = rng.choice([40, 50, 60, 80, 90, 100])
    sq = k * k
    x = rng.choice(["radius", "tan"])
    vname = {2: "twice", 3: "three times", Fr(1, 2): "half", Fr(3, 2): "one and a half times"}[k]
    say = lambda q: f"{n_(r3(q))} times"
    wrong = [(say(k), "The speed is squared in v²/(rg)."), (say(1 / sq), "Upside down: a faster road needs a wider curve." if x == "radius" else "Upside down: a faster road needs a steeper bank."), (say(1 / k), "The speed is squared, and it stands on top."), (say(2 * k) if 2 * k != sq else say(6 * k), "The factor belongs to v², so square it; do not double it."),
             (say(sq * k), "The speed is squared in v²/(rg), not cubed."), (say(2 * sq), "There is no factor of 2 in v²/(rg)."), (say(sq / 2), "There is no factor of ½ in v²/(rg).")]
    return ask(rng, f"A road curve of radius {r} m is banked so that cars at speed v need no friction on it. Engineers plan a second curve for cars at {vname} that speed, again without friction, "
               + (f"with the same bank angle. The radius of the second curve must be how many times {r} m?" if x == "radius" else "with the same radius. The tangent of its bank angle must be how many times that of the first?"), say(sq), wrong,
               f"Without friction tan θ = v²/(rg). With the {'angle' if x == 'radius' else 'radius'} unchanged, the {'radius' if x == 'radius' else 'tangent'} grows as v²: ({n_(k)})² = {n_(r3(sq))}.", sub="banked_curves", est=100)


def moons_of_one_planet(rng, d):
    """2.9: Kepler's third law from a table."""
    r0, T0 = rng.choice([100, 150, 200, 250, 300]), rng.choice([0.5, 1, 1.5, 2, 3])
    ks = [1, 4, 9, 16]
    names = rng.sample(["Ada", "Bree", "Cole", "Dune", "Etta", "Finn", "Gale", "Hope"], 4)
    if d == "easy":
        order = rng.sample(ks[:3] + [6], 4)
        stim = table("Moons in circular orbits around one planet", ["Moon", "Radius of orbit (thousand km)"], [[n, f"{r0 * k:,}"] for n, k in zip(names, order)])
        long = rng.random() < 0.5
        want = max(order) if long else min(order)
        key = names[order.index(want)]
        return ask(rng, f"The table gives the radii of the orbits of four moons of one planet. Which moon {'takes the longest time to go around the planet' if long else 'moves with the greatest speed'}?", key,
                   [(n, ("Its orbit is not the widest. The wider the orbit, the longer the period." if long else "Its orbit is not the closest. The closer the orbit, the greater the speed.")) for n in names if n != key],
                   ("T² is proportional to r³, so the moon in the widest orbit has the longest period." if long else "In a circular orbit v = √(GM/r), so the moon closest to the planet is the fastest."), sub="orbits", stim=stim, est=60, rank=False)
    if d == "medium":
        a, b = rng.choice([(1, 4), (4, 1), (1, 9), (9, 1)])
        ta, tb = T0 * round(a ** 1.5), T0 * round(b ** 1.5)
        k = Fr(b, a)
        return amount(rng, f"Two moons go around the same planet in circles. Moon {names[0]} has an orbit of radius {r0 * a:,} thousand km and a period of {n_(ta)} day{"s" if ta != 1 else ""}. The orbit of Moon {names[1]} has a radius of {r0 * b:,} thousand km. What is the period of Moon {names[1]}?", tb, "days",
                      [(r3(ta * k), "The period is not proportional to the radius: T² goes as r³."), (r3(ta * float(k) ** 2), "T² goes as r³, so T goes as r to the power 3/2, not as r²."), (r3(ta * float(k) ** 0.5), "That takes the root of r alone. T² goes as r³."), (r3(ta * float(k) ** 3), "That is T² going as r³ with the root left out."), (ta, "The period depends on the radius of the orbit.")],
                      f"T² is proportional to r³. The radius is {k if k > 1 else f'1/{1 / k}'} {'times' if k > 1 else 'of'} that of the first orbit, so T is multiplied by {k if k > 1 else f'(1/{1 / k})'}^(3/2), which is {round(float(k) ** 1.5) if k > 1 else f'1/{round(float(1 / k) ** 1.5)}'}: {n_(tb)} day{'s' if tb != 1 else ''}.", sub="orbits", est=100)
    order = rng.sample(ks, 4)
    T = {k: T0 * round(k ** 1.5) for k in ks}
    odd = rng.choice(ks[1:]) if rng.random() < 0.9 else 1
    T[odd] = T0 * {1: 2, 4: rng.choice([4, 16]), 9: rng.choice([9, 18]), 16: rng.choice([32, 16])}[odd]
    stim = table("Four objects in circular orbits", ["Object", "r (thousand km)", "T (days)"], [[n, f"{r0 * k:,}", n_(T[k])] for n, k in zip(names, order)])
    key = names[order.index(odd)]
    base = rng.choice([k for k in ks if k != odd])
    return ask(rng, "Three of the four objects in the table go around the same planet in circles. The other goes around a different planet. Which one is it?", key,
               [(n, f"Its T² ÷ r³ is the same as for two of the others.") for n in names if n != key],
               f"For orbits around one planet T²/r³ is the same. With the radius {r0:,} thousand km as the unit, three of the objects give T²/r³ = {n_(r3(T0 ** 2))}, and {key} gives {n_(T[odd])}² ÷ {odd}³ = {n_(r3(T[odd] ** 2 / odd ** 3))}.", sub="orbits", stim=stim, est=130, rank=False)


# Small force diagrams: name -> [(angle, length, label)], angle counterclockwise from "to the right".
FORCES = {"Fg": "the weight", "FN": "the normal force", "Ff": "friction", "FT": "the tension", "Fp": "the push", "Fd": "the air resistance"}
_WAY = {0: "right", 90: "up", 180: "left", 270: "down", 37: "up and to the right, along the ramp", 217: "down and to the left, along the ramp", 127: "up and to the left, at a right angle to the ramp"}


def four_diagrams(cases):
    """Four free-body diagrams, numbered 1 to 4, each on a dot."""
    els, words = [F.segment((150, 4), (150, 286), stroke="muted", line_width=1), F.segment((4, 145), (296, 145), stroke="muted", line_width=1)], []
    for i, arrows in enumerate(cases):
        cx, cy = 80 + 150 * (i % 2), 76 + 145 * (i // 2)
        els += [F.text(cx - 76, cy - 64, f"Diagram {i + 1}", anchor="start", size="s", weight="bold")]
        beside = len({a for a, _, _ in arrows}) < len(arrows)                 # two forces the same way are drawn side by side
        els += [F.force((cx + (7 - 14 * k if beside else 0), cy), a, n, lab) for k, (a, n, lab) in enumerate(arrows)]
        els += [F.circle(cx, cy, 9 if beside else 4, fill="ink", solid=True)]
        sizes = sorted({n for _, n, _ in arrows}, reverse=True)
        if len(arrows) == 1:
            said = f"{arrows[0][2]} {_WAY[arrows[0][0]]}, and no other arrow"
        elif len(sizes) == 1:
            said = " and ".join(f"{lab} {_WAY[a]}" for a, _, lab in arrows) + ", equally long"
        else:
            rank = {n: "longest" if n == sizes[0] else "shortest" if n == sizes[-1] else "in between" for n in sizes}
            said = "; ".join(f"{lab} {_WAY[a]} ({rank[n]})" for a, n, lab in arrows)
        words.append(f"Diagram {i + 1}: {said}")
    return _shown(F.diagram(els, alt=". ".join(words) + ". All arrows start on a dot, and longer arrows mean greater forces.", height=290))


L, S, XS = 46, 32, 20
# tier: (situation, right diagram, [(wrong diagram, note)], explanation)
DIAGRAMS = {
    "easy": [("A book lies at rest on a level table.", [(90, L, "FN"), (270, L, "Fg")], [([(90, S, "FN"), (270, L, "Fg")], "With a smaller push from the table, the book would accelerate downward."), ([(270, L, "Fg")], "The table pushes up on the book; otherwise it would fall."), ([(90, L, "Fg"), (270, L, "FN")], "The labels are switched: the weight points down.")],
              "Two forces act on the book, its weight and the normal force from the table. The book is at rest, so they are equal in size."),
             ("A rope pulls a crate to the right over a rough, level floor. The crate moves at a constant velocity.", [(90, L, "FN"), (270, L, "Fg"), (0, S, "FT"), (180, S, "Ff")], [([(90, L, "FN"), (270, L, "Fg"), (0, L, "FT"), (180, XS, "Ff")], "With a greater pull than friction the crate would speed up."), ([(90, L, "FN"), (270, L, "Fg"), (0, S, "FT")], "The floor is rough, so friction acts to the left."), ([(90, L, "FN"), (270, L, "Fg"), (0, XS, "FT"), (180, S, "Ff")], "With more friction than pull the crate would slow down.")],
              "A constant velocity means no net force. The pull and the friction are equal, and so are the weight and the normal force."),
             ("A ball has left the hand that threw it and is still rising. Air resistance is negligible.", [(270, L, "Fg")], [([(270, S, "Fg"), (90, L, "Fp")], "Nothing pushes the ball up any more. It rises because it already has an upward velocity."), ([(90, L, "Fp")], "Gravity acts on the ball all the time, and the hand no longer does."), ([(270, L, "Fg"), (90, L, "Fp")], "Balanced forces would leave the velocity unchanged, but the ball is slowing.")],
              "Only gravity acts on the ball. The upward velocity is left over from the throw; it is not a force.")],
    "medium": [("A sled slides to the right over rough, level snow. Nothing pushes or pulls it any more.", [(90, L, "FN"), (270, L, "Fg"), (180, S, "Ff")], [([(90, L, "FN"), (270, L, "Fg"), (0, S, "Fp")], "Motion to the right needs no force to the right. Friction, to the left, slows the sled."), ([(90, L, "FN"), (270, L, "Fg"), (0, S, "Fp"), (180, S, "Ff")], "Nothing pushes the sled any more. It keeps moving because of its inertia."), ([(90, L, "FN"), (270, L, "Fg")], "The snow is rough, so friction acts against the motion.")],
                "Friction points against the motion, and no force points along it: that is why the sled slows down."),
               ("A block slides down a smooth ramp that rises to the right.", [(127, 37, "FN"), (270, L, "Fg")], [([(90, L, "FN"), (270, L, "Fg")], "The normal force is at a right angle to the ramp, not straight up."), ([(127, 37, "FN"), (270, L, "Fg"), (217, S, "Fp")], "Nothing pushes the block along the ramp. A part of its weight pulls it down, and that is already in Fg."), ([(127, 37, "FN"), (270, L, "Fg"), (37, S, "Ff")], "The ramp is smooth, so there is no friction.")],
                "Two forces act: the weight, straight down, and the normal force, at a right angle to the ramp. The part of the weight along the ramp is not an extra force."),
               ("A sky diver falls straight down and is still speeding up.", [(90, S, "Fd"), (270, L, "Fg")], [([(90, L, "Fd"), (270, L, "Fg")], "Equal forces belong to the terminal speed, when the diver no longer speeds up."), ([(90, L, "Fd"), (270, S, "Fg")], "Then the net force would point up, and the diver would slow down."), ([(270, L, "Fg")], "Air resistance acts on a falling diver.")],
                "The diver speeds up downward, so the weight is greater than the air resistance."),
               ("A block slides up a rough ramp that rises to the right, after a push that has ended.", [(127, 37, "FN"), (270, L, "Fg"), (217, XS, "Ff")], [([(127, 37, "FN"), (270, L, "Fg"), (37, XS, "Ff")], "Friction points against the motion. The block moves up the ramp, so friction points down it."), ([(127, 37, "FN"), (270, L, "Fg"), (37, S, "Fp"), (217, XS, "Ff")], "The push has ended. The block keeps moving because of its inertia."), ([(90, L, "FN"), (270, L, "Fg"), (217, XS, "Ff")], "The normal force is at a right angle to the ramp.")],
                "The block still moves up, so kinetic friction points down the ramp. No force pushes the block up any more.")],
    "hard": [("A crate rides on the floor of an elevator that is moving down and slowing.", [(90, L, "FN"), (270, S, "Fg")], [([(90, S, "FN"), (270, L, "Fg")], "Slowing on the way down means an upward acceleration, so the upward force is the larger one."), ([(90, L, "FN"), (270, L, "Fg")], "Balanced forces would leave the velocity unchanged. The crate is slowing."), ([(270, L, "Fg")], "The floor still pushes on the crate.")],
              "Moving down and slowing means that the acceleration points up. So the normal force is greater than the weight."),
             ("A roller-coaster car is upside down at the top of a loop and is moving faster than it must to stay on the track.", [(270, S, "Fg"), (270, L, "FN")], [([(270, S, "Fg"), (90, L, "FN")], "The track is above the car at that point, so it can only push the car down."), ([(270, S, "Fg"), (90, L, "Fp")], "No force pushes the car outward. Both real forces point down, toward the center."), ([(270, L, "Fg")], "Moving faster than the least speed, the car is pressed against the track, which pushes back.")],
              "At the top of the loop the track is above the car and pushes it down. The weight points down as well, and together they supply the centripetal force."),
             ("A book is held against a wall by a level push to the right and does not slide.", [(0, L, "Fp"), (180, L, "FN"), (90, S, "Ff"), (270, S, "Fg")], [([(0, L, "Fp"), (180, L, "FN"), (270, S, "Fg")], "Something must hold the book up: friction from the wall."), ([(0, L, "Fp"), (180, L, "FN"), (270, S, "Ff"), (90, S, "Fg")], "The labels are switched: the weight points down, and friction holds the book up."), ([(0, L, "Fp"), (180, S, "FN"), (90, S, "Ff"), (270, S, "Fg")], "The book does not accelerate into the wall, so the push and the normal force are equal.")],
              "Left and right, the wall's normal force balances the push. Up and down, static friction balances the weight.")]}


def which_forces(rng, d):
    """2.2: which of four free-body diagrams fits?"""
    story, right, wrong, why = rng.choice(DIAGRAMS[d])
    cases = [(right, None)] + rng.sample(wrong, 3)
    rng.shuffle(cases)
    names = [f"Diagram {i + 1}" for i in range(4)]
    key = names[[c is right for c, _ in cases].index(True)]
    used = [lab for lab in FORCES if any(lab == a[2] for c, _ in cases for a in c)]
    legend = "; ".join(f"{lab} is {FORCES[lab]}" for lab in used)
    thing = {"rope": "crate", "sky": "sky diver", "roller-coaster": "car"}.get(story.split()[1], story.split()[1])
    return in_order(f"{story} Which of the four diagrams shows the forces on the {thing}? ({legend}.)", names, key, {n: note for n, (_, note) in zip(names, cases)}, why, sub="force_concepts", stim=four_diagrams([c for c, _ in cases]), est=80)


# ------------------------------------------------------------------ Unit 3
def whose_kinetic_energy(rng, d):
    """3.1: kinetic energy compared, seen from another frame, and gained between two speeds."""
    if d == "easy":
        things = rng.sample(["A cart", "A ball", "A crate", "A drone", "A sled", "A robot"], 4)
        rows = [(t, rng.randrange(1, 13), rng.randrange(1, 13)) for t in things]
        K = [m * v * v / 2 for _, m, v in rows]
        top = max(K)
        p = [m * v for _, m, v in rows]
        if sorted(K)[-2] > 0.93 * top or p.index(max(p)) == K.index(top) or p.count(max(p)) > 1:
            raise Degenerate
        key = K.index(top)
        note = lambda i: ("It has the greatest momentum, but" if p[i] == max(p) else "It has the greatest mass, but" if rows[i][1] == max(r[1] for r in rows) else "It has the greatest speed, but" if rows[i][2] == max(r[2] for r in rows) else "Its") \
            + f" {'its ' if p[i] == max(p) or rows[i][1] == max(r[1] for r in rows) or rows[i][2] == max(r[2] for r in rows) else ''}kinetic energy is ½({rows[i][1]})({rows[i][2]})² = {n_(K[i])} J."
        return ask(rng, "The table gives the mass and the speed of four objects. Which one has the greatest kinetic energy?", rows[key][0], [(rows[i][0], note(i)) for i in range(4) if i != key],
                   f"K = ½mv² gives {', '.join(n_(k) for k in K[:3])} and {n_(K[3])} J, in the order of the table. The speed is squared, so it counts for more than the mass.", sub="kinetic_energy",
                   stim=table("Four moving objects", ["Object", "Mass (kg)", "Speed (m/s)"], [[t, str(m), str(v)] for t, m, v in rows]), est=75, rank=False)
    if d == "medium":
        m, v, V = rng.choice([1, 2, 4, 5, 10, 50, 60, 80]), rng.choice([1, 2, 3]), rng.choice([4, 5, 8, 9, 10, 12, 20])
        what = f"A {m} kg passenger walks" if m >= 50 else f"A {m} kg suitcase rolls"
        same = rng.random() < 0.6
        rel = V + v if same else V - v
        K = m * rel * rel / 2
        return amount(rng, f"{what} through a train at {v} m/s relative to the train, toward the {'front' if same else 'back'}. The train moves at {V} m/s relative to the ground. What is the kinetic energy of the "
                           f"{'passenger' if m >= 50 else 'suitcase'} for an observer who stands on the ground?", K, "J",
                      [(m * v * v / 2, "That is the kinetic energy for an observer on the train."), (m * V * V / 2, "That leaves out the motion relative to the train."), (m * (V * V + v * v) / 2, "Combine the velocities first, then square."), (m * (V - v if same else V + v) ** 2 / 2, f"The {'passenger' if m >= 50 else 'suitcase'} moves {'with' if same else 'against'} the train, so {'add' if same else 'subtract'} the speeds."), (m * rel * rel, "Kinetic energy is ½mv².")],
                      f"Relative to the ground the speed is {V} {'+' if same else '−'} {v} = {rel} m/s, so K = ½({m})({rel})² = {n_(K)} J. Kinetic energy depends on the frame of the observer.", sub="kinetic_energy", est=90)
    p, q = rng.choice([(1, 2), (1, 3), (1, 4), (2, 3), (1, 5), (2, 4), (3, 4), (2, 5), (3, 5)])
    W = rng.choice([4, 5, 6, 8, 10, 12, 20])
    need = Fr(q * q - p * p, p * p) * W
    if need.denominator > 2:
        raise Degenerate
    v0 = rng.choice([1, 2, 3]) * p
    v1 = v0 * q // p
    return amount(rng, f"A net force does {W} J of work and brings a cart from rest to {v0} m/s. How much more net work is needed to bring it from {v0} m/s to {v1} m/s?", need, "J",
                  [(Fr(q * q, p * p) * W, "That is the work from rest. The first part has already been done."), (Fr(q - p, p) * W, "Kinetic energy grows with the square of the speed, not in step with the speed."), (W, "Equal steps in speed do not take equal work: K depends on v²."), (Fr(q, p) * W, "Kinetic energy depends on the square of the speed."), (Fr((q - p) ** 2, p * p) * W, "Square each speed first, then subtract.")],
                  f"At {v1} m/s the kinetic energy is ({v1}/{v0})² = {n_(r3(Fr(q * q, p * p)))} times {W} J, or {n_(Fr(q * q, p * p) * W)} J. The cart already has {W} J, so {n_(need)} J more is needed.", sub="kinetic_energy", est=100)


def which_path(rng, d):
    """3.2: work that depends on the path and work that does not."""
    if d == "easy":
        m, h = rng.choice([2, 4, 5, 10, 20, 30]), rng.choice([1, 1.5, 2, 3])
        L_ = h * rng.choice([2, 2.5, 3, 4])
        return amount(rng, f"A {m} kg box is pushed up a ramp that is {n_(L_)} m long and {n_(h)} m high. How much work does the gravitational force do on the box on the way up? {G}", -m * 10 * h, "J",
                      [(m * 10 * h, "Gravity points down while the box goes up, so its work is negative."), (-m * 10 * L_, "Only the change in height counts for gravity, not the length of the path."), (0, "Gravity would do no work on a level path. This one climbs."), (m * 10 * L_, "Use the height, and mind the direction of gravity."), (-m * h, "The weight is mg, not m.")],
                      f"The work of gravity depends only on the change in height: −mgh = −({m})(10)({n_(h)}) = {n_(-m * 10 * h)} J, whatever the length of the ramp.", sub="work", est=70)
    if d == "medium":
        a, b, c = rng.choice([(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 6, 10), (9, 12, 15), (4, 3, 5)])
        f = rng.choice([10, 20, 25, 30, 40, 50])
        ask_diff = rng.random() < 0.5
        val = f * (a + b - c) if ask_diff else f * (a + b)
        lead = f"A crate can be pushed across a level warehouse floor straight from one corner to the opposite one, {c} m, or along the two walls, {a} m and then {b} m. The friction force on it is {f} N on either path."
        return amount(rng, f"{lead} {'How much more energy is lost to friction along the walls than on the straight path?' if ask_diff else 'How much energy is lost to friction along the walls?'}", val, "J",
                      [(f * c, "That is the loss on the straight path."), (0, "That would hold for a force whose work depends only on the start and the end, such as gravity. Friction acts along the whole path."), (f * (a + b) if ask_diff else f * (a + b - c), "That is the whole loss along the walls." if ask_diff else "That is the difference between the two paths."), (f * abs(b - a), "Friction takes energy on both parts of the path; the two losses add."), (f * max(a, b), "Friction acts along both walls.")],
                      f"Friction takes force × length of the path: {f}({a} + {b}) = {f * (a + b)} J along the walls" + (f" and {f}({c}) = {f * c} J on the straight path, a difference of {val} J." if ask_diff else ". The straight path would lose less."), sub="work", est=90)
    K0, f, L_ = rng.choice([40, 50, 60, 80, 90, 100, 120]), rng.choice([2, 3, 4, 5, 6, 8]), rng.choice([2, 2.5, 3, 4, 5])
    left = K0 - 2 * f * L_
    if left < 0.15 * K0 or left == f * L_:
        raise Degenerate
    return amount(rng, f"A block starts up a rough ramp with {K0} J of kinetic energy. It slides {n_(L_)} m along the ramp, stops for an instant, and slides back to its starting point. The friction force is {f} N all the time. What is its kinetic energy when it is back?", left, "J",
                  [(K0, "Gravity gives back what it took, but friction does not."), (K0 - f * L_, "Friction acts on the way down as well as on the way up."), (0, "The block stopped at the top. On the way back gravity speeds it up again."), (2 * f * L_, "That is the energy lost to friction."), (K0 + 2 * f * L_, "Friction takes energy on both parts of the trip.")],
                  f"Gravity does no net work on a round trip. Friction does −{f}({n_(L_)}) = −{n_(f * L_)} J on the way up and the same on the way down, so {K0} − {n_(2 * f * L_)} = {n_(left)} J is left.", sub="work", est=110)


def far_from_the_planet(rng, d):
    """3.3: gravitational potential energy −Gm₁m₂/r, and the sum over pairs."""
    k = rng.choice([2, 3, 4, 5])
    U = rng.choice([12, 24, 30, 36, 40, 48, 60, 80, 90, 120, 180, 240])
    if d == "easy":
        out = rng.random() < 0.6
        val = Fr(-U, k) if out else -U * k
        if Fr(val).denominator > 2:
            raise Degenerate
        r = rng.choice([10, 12, 20, 24, 30, 60])
        r1, r2 = (r, r * k) if out else (r * k, r)
        return amount(rng, f"The gravitational potential energy of a probe and a planet is −{U} GJ when the probe is {r1} thousand km from the center of the planet. The energy is taken as zero at an infinite distance. What is it when the probe is {r2} thousand km from the center?", val, "GJ",
                      [(-U * k if out else Fr(-U, k), "U = −Gm₁m₂/r: at a greater distance it is closer to zero." if out else "U = −Gm₁m₂/r: at a smaller distance it is farther below zero."), (r3(Fr(-U, k * k)) if out else -U * k * k, "The force goes as 1/r². The potential energy goes as 1/r."), (-val, "With zero at an infinite distance, the potential energy is negative everywhere closer."), (-U, "The potential energy changes with the distance.")],
                      f"U = −Gm₁m₂/r. The distance is {k} times as {'large' if out else 'small'}, so U is −{U} {'÷' if out else '×'} {k} = {n_(val)} GJ.".replace("times as small", "times smaller"), sub="gravitational_potential_energy", est=80)
    if d == "medium":
        near, far = -U * 1, Fr(-U, k)
        if far.denominator > 1:
            raise Degenerate
        r = rng.choice([10, 12, 20, 24, 30])
        gain = far - near
        fall = rng.random() < 0.5
        if fall:
            return amount(rng, f"A rock is at rest {r * k} thousand km from the center of a planet with no air, where the gravitational potential energy of the rock and the planet is {n_(far)} GJ. (It is zero at an infinite distance.) The rock falls toward the planet. What is its kinetic energy when it is {r} thousand km from the center?", gain, "GJ",
                          [(U, "That is the size of the potential energy at the end. The rock did not start from an infinite distance."), (-far, "That is the size of the potential energy at the start."), (U - far, "Subtract the two potential energies with their signs."), (Fr(U, 2) if Fr(U, 2) != gain else U * 2, "The gain in kinetic energy is the drop in potential energy.")],
                          f"At {r} thousand km the potential energy is {k} times as far below zero: {n_(near)} GJ. It has dropped by {n_(gain)} GJ, and that is the kinetic energy.", sub="gravitational_potential_energy", est=110)
        return amount(rng, f"The gravitational potential energy of a probe and a planet is {n_(near)} GJ when the probe is {r} thousand km from the center of the planet. (It is zero at an infinite distance.) By how much does it change when the probe moves out to {r * k} thousand km?", gain, "GJ",
                      [(-gain, "The probe climbs away from the planet, so the potential energy rises."), (far, "That is the potential energy at the end, not the change."), (U, "It would rise by that much only if the probe went infinitely far away."), (U * (k - 1), "The energy goes as 1/r, so it comes closer to zero as the distance grows.")],
                      f"At {k} times the distance U = −{U} ÷ {k} = {n_(far)} GJ. The change is {n_(far)} − ({n_(near)}) = +{n_(gain)} GJ.".replace("+", ""), sub="gravitational_potential_energy", est=100)
    a, b, c = sorted(rng.choice([(1, 1, 2), (1, 2, 2), (1, 1, 3), (1, 2, 3), (2, 2, 3), (1, 1, 1), (2, 2, 2), (1, 3, 3), (1, 1, 4)]), key=lambda _: rng.random())
    line = rng.random() < 0.5
    pairs = [a * b, b * c, Fr(a * c, 2) if line else a * c]
    tot = sum(pairs)
    co = lambda x: "" if x == 1 else n_(x) if Fr(x).denominator == 1 else f"{Fr(x).numerator}"
    say = lambda x, p="d": f"−{co(x)}Gm²/{'(' + str(Fr(x).denominator) + 'd)' if Fr(x).denominator > 1 else p}"
    name = lambda x: "m" if x == 1 else f"{x}m"
    where = f"lie on a line{'' if a == b == c else ' in that order'}, each a distance d from the next" if line else "lie at the corners of an equilateral triangle with sides of length d"
    wrong = [(say(tot).lstrip("−"), "With zero at an infinite distance, the potential energy of masses that attract each other is negative."), (say(a * b + b * c), "Count every pair, the first and the third mass as well."), (say(a * b + b * c + a * c), "The two outer masses are 2d apart, so their pair counts half as much.") if line else (say(a * b + b * c + Fr(a * c, 2)), "All three pairs are a distance d apart."),
             (say(a * b * c if a * b * c != tot else a + b + c), "Multiply the masses two at a time, one term for each pair, and add the terms."), (say(tot, "d²"), "The potential energy of a pair goes as 1/d. The force goes as 1/d².")]
    wrong = [w for w in wrong if w[0] != say(tot)]
    return ask(rng, f"Three small spheres{f', each of mass {name(a)},' if a == b == c else f' with masses {name(a)}, {name(b)} and {name(c)}'} {where}. What is the gravitational potential energy of the three-sphere system, taken as zero when the spheres are infinitely far apart?", say(tot), wrong[:1] + wrong[2:3] + wrong[1:2] + wrong[3:],
               f"Add −Gm₁m₂/r for each of the three pairs. In units of Gm²/d the terms are {n_(-pairs[0])}, {n_(-pairs[1])} and {n_(-pairs[2])}" + (" (the outer two are 2d apart)" if line else "") + f". The sum is {say(tot)}.", sub="gravitational_potential_energy", est=120, rank=False)


# ------------------------------------------------------------------ Unit 4
def _pt(rng):
    """Momentum against time: straight pieces with corners on the grid."""
    for _ in range(3000):
        durs = [rng.choice([1, 2, 2, 3, 4]) for _ in range(rng.choice([3, 4]))]
        if not 6 <= sum(durs) <= 10:
            continue
        ps, forces = [rng.choice([-4, -2, 0, 2, 4, 6])], []
        for dt in durs:
            f = rng.choice([-4, -3, -2, -1, 0, 1, 2, 3, 4])
            ps.append(ps[-1] + f * dt)
            forces.append(f)
        if all(p % 2 == 0 and -8 <= p <= 12 for p in ps) and all(a != b for a, b in zip(forces, forces[1:])) and forces.count(0) <= 1:
            times = [0]
            for dt in durs:
                times.append(times[-1] + dt)
            return times, ps, forces
    raise Degenerate


def momentum_graph(rng, d):
    """4.2: the slope of a momentum–time graph is the net force."""
    times, ps, fs = _pt(rng)
    thing = rng.choice(["cart", "puck", "sled", "toy car"])
    lo, hi = min(0, min(ps)), max(ps)
    lo, hi = lo - lo % 2, max(hi, lo + 8)
    stim = _shown(F.graph(f"Momentum of a {thing}", "Time (s)", "Momentum (kg·m/s)", (0, times[-1], 1), (lo, hi, 2), lines=[F.line("", list(zip(times, ps)))]))
    lead = f"The graph shows the momentum of a {thing} that moves along a straight track."
    if d == "easy":
        i = rng.choice([k for k, f in enumerate(fs) if f])
        a, b, dt = times[i], times[i + 1], times[i + 1] - times[i]
        return amount(rng, f"{lead} What is the net force on the {thing} from t = {a} s to t = {b} s?", fs[i], "N",
                      [(-fs[i], "Check whether the momentum rises or falls during that interval."), (ps[i + 1] - ps[i], "That is the change in momentum. Divide it by the time taken."), (ps[i + 1], "That is the momentum at the end of the interval."), *((f, "That is the slope of another part of the graph.") for f in fs if f != fs[i]), ((ps[i] + ps[i + 1]) * dt / 2, "The net force is the slope of this graph, not the area under it.")],
                      f"The net force is the rate at which the momentum changes, the slope of the graph: ({n_(ps[i + 1])} − {n_(ps[i])}) ÷ ({b} − {a}) = {n_(fs[i])} N.".replace("− −", "+ "), sub="impulse", stim=stim, est=75)
    if d == "medium":
        size = [abs(f) for f in fs]
        if len(fs) != 4 or size.count(max(size)) > 1:
            raise Degenerate
        i = size.index(max(size))
        big = max(range(4), key=lambda k: max(abs(ps[k]), abs(ps[k + 1])))
        iv = [f"From t = {times[k]} s to t = {times[k + 1]} s" for k in range(4)]
        return in_order(f"{lead} During which interval is the size of the net force on the {thing} greatest?", iv, iv[i],
                        {iv[k]: ("The momentum does not change there, so the net force is zero." if not fs[k] else f"There the slope is {n_(fs[k])} N." + (" The momentum is large there, but the force depends on how fast it changes." if k == big else "")) for k in range(4)},
                        f"The net force is the slope of the graph. The steepest part, up or down, has a slope of {n_(fs[i])} N.", sub="impulse", stim=stim, est=80)
    m = rng.choice([2, 4, 5])
    T = times[-1]
    if rng.random() < 0.5:
        i = rng.choice([k for k, f in enumerate(fs) if f])
        a = Fr(fs[i], m)
        return amount(rng, f"{lead} Its mass is {m} kg. What is its acceleration from t = {times[i]} s to t = {times[i + 1]} s?", a, "m/s²",
                      [(fs[i], "That is the net force, the slope of the graph. Divide it by the mass."), (-a, "Check whether the momentum rises or falls during that interval."), (Fr(ps[i + 1], m), "That is the velocity at the end of the interval."), (Fr(ps[i + 1] - ps[i], m), "That is the change in velocity. Divide it by the time taken."), (fs[i] * m, "Divide the net force by the mass; do not multiply.")],
                      f"The slope is the net force, {n_(fs[i])} N. Then a = F/m = {n_(fs[i])} ÷ {m} = {n_(a)} m/s².", sub="impulse", stim=stim, est=100)
    avg = Fr(ps[-1] - ps[0], T)
    if avg.denominator not in (1, 2, 4, 5) or not avg:
        raise Degenerate
    return amount(rng, f"{lead} What is the average net force on the {thing} from t = 0 to t = {T} s?", avg, "N",
                  [(-avg, "Subtract the first momentum from the last one."), (Fr(sum(fs), len(fs)), "The parts last different times, so their slopes cannot simply be averaged."), (Fr(ps[-1], T), "Use the change in momentum, not the last reading."), (ps[-1] - ps[0], "That is the change in momentum. Divide it by the time."), (max(fs, key=abs), "That is the net force during one part only.")],
                  f"The average net force is the whole change in momentum over the whole time: ({n_(ps[-1])} − {n_(ps[0])}) ÷ {T} = {n_(avg)} N.".replace("− −", "+ "), sub="impulse", stim=stim, est=100)


def two_directions(rng, d):
    """4.3: momentum is conserved in each direction by itself."""
    if d == "easy":
        m1, m2 = rng.sample([1, 2, 3, 4, 5, 6], 2)
        v1, vy = rng.randrange(4, 13), rng.randrange(1, 7)
        u2 = Fr(m1 * vy, m2)
        if u2.denominator > 2 or u2 == vy or vy * (m1 + m2) >= m2 * v1:    # a heavy puck is not turned that far aside: the energy would not reach
            raise Degenerate
        way, back = rng.choice([("north", "south"), ("south", "north")])
        return amount(rng, f"On an air table, a {m1} kg puck moves east at {v1} m/s and hits a {m2} kg puck at rest, off center. Afterward the {m1} kg puck has a {way}ward velocity component of {vy} m/s, besides its eastward one. How large is the {back}ward velocity component of the {m2} kg puck?", u2, "m/s",
                      [(vy, "The two momenta are equal and opposite, not the two velocities. The masses differ."), (Fr(m2 * vy, m1), "The ratio of the masses is upside down: the heavier puck gets the smaller velocity."), (m1 * vy, "That is the momentum. Divide it by the mass of the second puck."), (Fr(m1 * v1, m2), "That uses the eastward momentum. North and south are separate from it."), (0, f"There was no momentum north or south before, so the two parts must cancel.")],
                      f"Before the hit there is no momentum north or south, so afterward the two parts cancel: {m1}({vy}) = {m2 if m2 != 1 else ''}u, and u = {n_(u2)} m/s.", sub="two_dimensional_collisions", est=100)
    if d == "medium":
        a, b, c = rng.choice([(3, 4, 5), (4, 3, 5), (6, 8, 10), (5, 12, 13), (12, 5, 13), (8, 6, 10), (9, 12, 15), (12, 9, 15), (8, 15, 17)])
        k = rng.choice([1, 2, 3, 4])
        pe, pn, p = a * k, b * k, c * k
        m1, m2 = rng.choice([(m, n) for m in range(1, 7) for n in range(1, 7) if pe % m == 0 and pn % n == 0 and 1 <= pe // m <= 12 and 1 <= pn // n <= 12] or [(0, 0)])
        if not m1 or Fr(p, m1 + m2).denominator not in (1, 2, 5):
            raise Degenerate
        V = Fr(p, m1 + m2)
        return amount(rng, f"On a smooth, level sheet of ice, a {m1} kg lump of clay moving east at {pe // m1} m/s and a {m2} kg lump moving north at {pn // m2} m/s collide and stick together. How fast do they move afterward?", V, "m/s",
                      [(Fr(pe + pn, m1 + m2), "The two momenta are at a right angle, so they do not simply add."), (Fr(abs(pe - pn), m1 + m2), "The momenta point east and north, not in opposite directions."), (p, "That is the size of the total momentum. Divide it by the total mass."), (r3(math.hypot(pe // m1, pn // m2)), "Momenta, not velocities, are combined."), (Fr(max(pe, pn), m1 + m2), "Both lumps bring momentum.")],
                      f"Momentum: {pe} kg·m/s east and {pn} kg·m/s north, together √({pe}² + {pn}²) = {p} kg·m/s. The total mass is {m1 + m2} kg, so v = {p} ÷ {m1 + m2} = {n_(V)} m/s.", sub="two_dimensional_collisions", est=120)
    m1, m2 = rng.sample([1, 2, 3, 4, 5], 2)
    v0 = rng.randrange(4, 13)
    A, B = rng.choice([(37, 53), (53, 37), (30, 45), (45, 30), (20, 60), (60, 20), (30, 60), (25, 50)])
    sine = lambda x: math.sin(math.radians(x))
    if m2 * sine(B) ** 2 + m1 * sine(A) ** 2 > m2 * sine(A + B) ** 2:       # more kinetic energy afterward than before
        raise Degenerate
    t = lambda m, f, x, w: f"{'' if m == 1 else m}{w} {f} {x}°"
    eq = lambda f, g, sgn: f"{m1 * v0} = {t(m1, f, A, 'u')} + {t(m2, f, B, 'w')} and 0 = {t(m1, g, A, 'u')} {sgn} {t(m2, g, B, 'w')}"
    vel = f"{v0} = u + w and 0 = u sin {A}° − w sin {B}°"
    return ask(rng, f"On an air table, a {m1} kg puck moving at {v0} m/s along the +x direction hits a {m2} kg puck at rest. Afterward the {m1} kg puck moves with speed u at {A}° above the x-axis, and the {m2} kg puck with speed w at {B}° below it. Which pair of equations gives u and w? (Speeds are in m/s.)", eq("cos", "sin", "−"),
               [(eq("sin", "cos", "−"), "The parts along x use the cosine, because the angles are measured from the x-axis."), (eq("cos", "sin", "+"), "One puck goes above the axis and the other below, so their y-parts have opposite signs."), (vel, "Momentum is conserved, not velocity: each velocity is multiplied by its mass."),
                (f"{m1 * v0} = {'' if m1 == 1 else m1}u + {'' if m2 == 1 else m2}w and 0 = {'' if m1 == 1 else m1}u − {'' if m2 == 1 else m2}w", "Each velocity has a part along x and a part along y. Use the angles.")],
               f"Momentum is conserved along x and along y separately. Along x, {m1}({v0}) = {m1 * v0} kg·m/s is shared by the cosine parts. Along y the total was zero, and the two sine parts point opposite ways.", sub="two_dimensional_collisions", est=120, rank=False)


def table_of_collisions(rng, d):
    """4.4: elastic or not, from the velocities before and after."""
    m1, m2, v = rng.choice([(1, 1, 6), (1, 1, 8), (2, 1, 6), (2, 1, 3), (1, 2, 6), (3, 1, 4), (3, 1, 8), (1, 3, 8), (1, 3, 4), (2, 2, 5), (4, 1, 5), (1, 4, 10), (3, 2, 5), (2, 3, 10)])
    ve1, stick = Fr((m1 - m2) * v, m1 + m2), Fr(m1 * v, m1 + m2)
    pool = [x / Fr(2) for x in range(-20, 21)]
    after = lambda a: Fr(m1 * (v - a), m2)
    pool = [a for a in pool if ve1 < a < stick and after(a).denominator in (1, 2)]
    if ve1.denominator > 2 or stick.denominator > 2 or len(pool) < 2:
        raise Degenerate
    trials = [ve1, stick] + rng.sample(pool, 2)
    order = rng.sample(trials, 4)
    names = [f"Trial {i + 1}" for i in range(4)]
    K = lambda a: Fr(m1) * a * a / 2 + Fr(m2) * after(a) ** 2 / 2
    K0 = Fr(m1 * v * v, 2)
    stim = table("Carts 1 and 2 after four collisions (m/s, right is positive)", ["Trial", "Cart 1", "Cart 2"], [[str(i + 1), n_(a), n_(after(a))] for i, a in enumerate(order)])
    lead = f"In four trials, Cart 1 ({m1} kg) moves to the right at {v} m/s on a smooth track and hits Cart 2 ({m2} kg), which is at rest. The table shows the velocities afterward."
    if d == "hard":
        i = rng.choice([k for k in range(4) if order[k] != ve1])
        lost = K0 - K(order[i])
        if lost.denominator > 4 or abs(r3(lost) - float(lost)) > 1e-9:
            raise Degenerate
        return amount(rng, f"{lead} How much kinetic energy is lost in {names[i]}?", lost, "J",
                      [(K(order[i]), "That is the kinetic energy left after the collision."), (0, "The momentum is the same before and after, but the kinetic energy is not."), (K0, "That is the kinetic energy before the collision. The carts still move afterward."), (K0 - Fr(m1) * order[i] ** 2 / 2, "Cart 2 has kinetic energy as well."), (abs(Fr(m1 * v) - Fr(m1) * order[i]), "That is a change in momentum, not in energy."), (2 * lost, "Kinetic energy is ½mv².")],
                      f"Before: ½({m1})({v})² = {n_(K0)} J. After {names[i]}: ½({m1})({n_(abs(order[i]))})² + ½({m2})({n_(after(order[i]))})² = {n_(K(order[i]))} J. The difference is {n_(lost)} J.", sub="elastic_collisions", stim=stim, est=120)
    want, word = (stick, "perfectly inelastic") if d == "easy" else (ve1, "elastic")
    key = names[order.index(want)]
    notes = {n: (f"Afterward the carts move apart at {n_(after(a) - a)} m/s, so they did not stick together." if d == "easy" else
                 f"Afterward the kinetic energy is {n_(r3(K(a)))} J. Before the collision it was {n_(r3(K0))} J.") for n, a in zip(names, order)}
    return in_order(f"{lead} In which trial was the collision {word}?", names, key, notes,
                    (f"In a perfectly inelastic collision the carts stick together, so they have the same velocity afterward: {n_(stick)} m/s in {key}." if d == "easy" else
                     f"All four trials conserve momentum. In an elastic collision the kinetic energy is the same as well: before, ½({m1})({v})² = {n_(K0)} J, and in {key} ½({m1})({n_(abs(ve1))})² + ½({m2})({n_(after(ve1))})² = {n_(K(ve1))} J."),
                    sub="elastic_collisions", stim=stim, est=60 if d == "easy" else 130)


# ------------------------------------------------------------------ Unit 5
def points_on_a_wheel(rng, d):
    """5.2: from the angle, the angular speed and the angular acceleration to a point on the wheel."""
    if d == "easy":
        r, th = rng.choice([0.2, 0.25, 0.3, 0.4, 0.5, 1.5, 2]), rng.choice([3, 4, 5, 6, 8, 10, 12, 15, 20])
        half = rng.random() < 0.5
        s = r * th * (0.5 if half else 1)
        where = "halfway between the axle and the rim" if half else "on the rim"
        return amount(rng, f"A wheel of radius {r} m turns through {th} rad about a fixed axle. How far does a point {where} travel?", s, "m",
                      [(r * th if half else r * th / 2, "Halfway out, the distance from the axle is half of the radius." if half else "The point is a full radius from the axle."), (th, "That is the angle in radians. Multiply it by the distance from the axle."), (r3(th / r), "s = rθ is a product."), (r3(r * th * 6.28 * (0.5 if half else 1)), "The angle is already in radians; there is no 2π to add."), (r3(2 * r * th), "Use the radius, not the diameter.")],
                      f"s = rθ, with r the distance of the point from the axle: ({n_(r / 2 if half else r)})({th}) = {n_(r3(s))} m.", sub="linear_and_angular", est=65)
    if d == "medium":
        r1, r2 = rng.sample([2, 3, 4, 5, 6, 8, 10, 12, 15, 20], 2)
        w1 = rng.choice([2, 3, 4, 5, 6, 8, 10, 12, 15, 20])
        w2 = Fr(r1 * w1, r2)
        if w2.denominator > 2 or w2 == w1:
            raise Degenerate
        how = rng.choice(["are joined by a belt that does not slip", "touch at their rims and turn without slipping"])
        return amount(rng, f"Two wheels, of radius {r1} cm and {r2} cm, {how}. The {r1} cm wheel turns at {w1} rad/s. What is the angular speed of the {r2} cm wheel?", w2, "rad/s",
                      [(w1, "The rims move at the same linear speed, not at the same angular speed."), (r3(Fr(r2 * w1, r1)), "The ratio is upside down: the larger wheel turns more slowly."), (r3(Fr(r1 * r1 * w1, r2 * r2)), "The angular speeds are in the ratio of the radii, not of their squares."), (r3(r1 * w1), "That is the speed of the rims in cm/s. Divide it by the radius of the second wheel.")],
                      f"Both rims move at the same linear speed: r₁ω₁ = r₂ω₂, so ω₂ = ({r1})({w1}) ÷ {r2} = {n_(w2)} rad/s.", sub="linear_and_angular", est=85)
    r, al, t = rng.choice([0.1, 0.2, 0.25, 0.3, 0.4, 0.5]), rng.choice([1, 2, 3, 4, 5]), rng.choice([2, 3, 4])
    w = al * t
    ac = r * w * w
    return amount(rng, f"A wheel of radius {r} m starts from rest and turns faster and faster, with a constant angular acceleration of {al} rad/s². What is the centripetal acceleration of a point on its rim after {t} s?", ac, "m/s²",
                  [(r * al, "That is the tangential acceleration, rα, which points along the motion."), (r * w, "That is the linear speed of the point, in m/s."), (w * w, "Multiply by the radius: a = rω²."), (r3(r * w * w / 2), "There is no factor of ½ in rω²."), (r3(w * w / r), "In terms of ω, the centripetal acceleration is rω², not ω²/r."), (r * al * al * t, "The angular speed αt is squared as a whole.")],
                  f"After {t} s, ω = αt = {w} rad/s. The centripetal acceleration is rω² = ({r})({w})² = {n_(r3(ac))} m/s².", sub="linear_and_angular", est=100)


def moved_axis(rng, d):
    """5.4: the parallel axis theorem, once and twice."""
    M = rng.choice([0.5, 1, 2, 3, 4, 5, 6])
    if d == "easy":
        I0, x = rng.choice([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 1, 2]), rng.choice([0.1, 0.2, 0.3, 0.4, 0.5, 1])
        I = I0 + M * x * x
        return amount(rng, f"A {n_(M)} kg object has a rotational inertia of {I0} kg·m² about an axis through its center of mass. What is its rotational inertia about a parallel axis {x} m away?", I, "kg·m²",
                      [(r3(M * x * x), "Add the rotational inertia about the center of mass."), (r3(I0 + M * x), "The distance is squared: Md²."), (I0, "The rotational inertia is smallest about the center of mass and grows as the axis moves away."), (abs(r3(I0 - M * x * x)), "Moving the axis away from the center of mass adds to the rotational inertia."), (r3(I0 + M * x * x / 2), "The added term is Md², with no factor of ½.")],
                      f"I = I_cm + Md² = {I0} + ({n_(M)})({x})² = {n_(r3(I))} kg·m².", sub="parallel_axis", est=70)
    if d == "medium":
        M, x = rng.choice([0.5, 1, 1.5, 2, 2.5, 3]), rng.choice([0.3, 0.4, 0.5, 0.6])
        I0 = r3(M * rng.choice([0.02, 0.04, 0.05, 0.06, 0.08, 0.1]))
        I = I0 + M * x * x
        if abs(r3(I) - I) > 1e-9:
            raise Degenerate
        thing = rng.choice(["bat", "wrench", "paddle", "hammer"])
        return amount(rng, f"A {n_(M)} kg {thing} has a rotational inertia of {n_(r3(I))} kg·m² about an axis through its handle. Its center of mass is {x} m from that axis. What is its rotational inertia about a parallel axis through its center of mass?", I0, "kg·m²",
                      [(r3(I + M * x * x), "The rotational inertia is smallest about the center of mass, so subtract Md²."), (r3(M * x * x), "That is the part that comes from moving the axis."), (I, "The rotational inertia changes when the axis moves."), (r3(I - M * x) if I > M * x else r3(I / 2), "The distance is squared: Md²."), (r3(I - M * x * x / 2), "The term is Md², with no factor of ½.")],
                      f"I = I_cm + Md², so I_cm = {n_(r3(I))} − ({n_(M)})({x})² = {I0} kg·m².", sub="parallel_axis", est=85)
    x1, x2 = rng.sample([0.1, 0.2, 0.3, 0.4, 0.5, 0.6], 2)
    I0 = rng.choice([0.2, 0.3, 0.4, 0.5, 1, 2])
    A, B = I0 + M * x1 * x1, I0 + M * x2 * x2
    if abs(r3(A) - A) > 1e-9:
        raise Degenerate
    return amount(rng, f"A {n_(M)} kg object has a rotational inertia of {n_(r3(A))} kg·m² about an axis A that is {x1} m from its center of mass. Axis B is parallel to A and {x2} m from the center of mass, on the other side of it. What is the rotational inertia about axis B?", B, "kg·m²",
                  [(r3(A + M * (x1 + x2) ** 2), "The theorem starts from the axis through the center of mass, not from any other axis."), (r3(A + M * x2 * x2), "First go back from A to the center of mass; that takes Md² away."), (I0, "That is the rotational inertia about the center of mass."), (r3(I0 + M * (x1 + x2) ** 2), "The distance to use is the one from the center of mass to B."), (A, "The two axes are at different distances from the center of mass."), (r3(A * x2 / x1), "Only the part Md² depends on the distance.")],
                  f"Go through the center of mass: I_cm = {n_(r3(A))} − ({n_(M)})({x1})² = {I0} kg·m². Then I_B = {I0} + ({n_(M)})({x2})² = {n_(r3(B))} kg·m².", sub="parallel_axis", est=120)


# ------------------------------------------------------------------ Unit 6
def torque_angle_graph(rng, d):
    """6.2: the work of a torque is the area under its graph against the angle."""
    tau = rng.choice([4, 6, 8, 10, 12])
    a, b = rng.choice([(2, 6), (3, 6), (4, 6), (4, 8), (6, 8), (6, 10), (4, 10), (2, 8)])
    fall = rng.random() < 0.5
    pts = [(0, tau), (a, tau), (b, 0)] if fall else [(0, 0), (b - a, tau), (b, tau)]
    flat, slope = tau * a, Fr(tau * (b - a), 2)
    total = flat + slope
    thing = rng.choice(["wheel", "drum", "turntable", "flywheel"])
    stim = _shown(F.graph(f"Net torque on a {thing}", "Angle (rad)", "Torque (N·m)", (0, b, 1), (0, tau + 2, 2), lines=[F.line("", pts)]))
    lead = f"The graph shows the net torque on a {thing}, which turns about a fixed axle, plotted against the angle through which it has turned."
    if d == "easy":
        x0, x1 = (0, a) if fall else (b - a, b)
        return amount(rng, f"{lead} How much work does the torque do from {x0} rad to {x1} rad?", flat, "J",
                      [(tau, "That is the torque. Multiply it by the angle."), (total, "That is the work over the whole graph."), (Fr(flat, 2), "Under a level line the area is a rectangle, with no factor of ½."), (r3(Fr(tau, a)), "Work is torque times angle, not torque divided by angle."), (tau * x1 if x1 != a else tau * b, "Use the angle turned in that part, not the reading at its end." if x1 != a else "The torque is level only up to that angle.")],
                      f"Work is the area under the graph: ({tau} N·m)({x1 - x0} rad) = {flat} J.", sub="torque_work", stim=stim, est=65)
    if d == "medium":
        return amount(rng, f"{lead} How much work does the torque do from 0 to {b} rad?", total, "J",
                      [(tau * b, "That uses the greatest torque for the whole angle."), (flat, "Add the area under the slanted part as well."), (slope, "Add the area under the level part as well."), (Fr(tau * b, 2), "The graph is not a single triangle."), (flat + 2 * slope if flat + 2 * slope != tau * b else Fr(total, 2), "Under the slanted part the area is a triangle: half of base times height.")],
                      f"Work is the area under the graph: a rectangle of {tau} × {a} = {flat} J and a triangle of ½({b - a})({tau}) = {n_(slope)} J, together {n_(total)} J.", sub="torque_work", stim=stim, est=90)
    I, w = rng.choice([(i, w) for i in (0.25, 0.5, 1, 1.5, 2, 3, 4, 5, 6, 8) for w in range(2, 21) if abs(i * w * w / 2 - total) < 1e-9] or [(0, 0)])
    if not I:
        raise Degenerate
    return amount(rng, f"{lead} Its rotational inertia is {n_(I)} kg·m², and it starts from rest. What is its angular speed when it has turned through {b} rad?", w, "rad/s",
                  [(w * w, "That is the square of the angular speed."), (r3(math.sqrt(float(total) / I)), "Rotational kinetic energy is ½Iω², so ω² = 2W/I."), (r3(float(total) / I), "Set the work equal to ½Iω² and take the square root."), (r3(math.sqrt(2 * tau * b / I)), "The torque is not at its greatest value for the whole angle."), (r3(math.sqrt(2 * flat / I)), "Count the area under the slanted part as well.")],
                  f"The work is the area under the graph, {flat} + {n_(slope)} = {n_(total)} J. It becomes rotational kinetic energy: {n_(total)} = ½({n_(I)})ω², so ω = {w} rad/s.", sub="torque_work", stim=stim, est=120)


# Name, what stands before MR² in its rotational inertia, as printed.
ROUND = {"solid disk": (Fr(1, 2), "½"), "hoop": (Fr(1), ""), "solid ball": (Fr(2, 5), "⅖"), "hollow ball": (Fr(2, 3), "⅔")}


def slipping_graph(rng, d):
    """6.5: the speed of the center and Rω meet, and from then on the object rolls without slipping."""
    shape = rng.choice(["solid disk", "hoop", "solid ball"])
    beta, sign = ROUND[shape]
    spun = shape != "solid ball" and rng.random() < 0.4                      # set down spinning, or thrown without spin
    share = beta / (1 + beta) if spun else 1 / (1 + beta)                    # angular momentum about the point of contact
    v0 = rng.choice([v for v in range(2, 13) if (v * share).denominator == 1])
    v = int(v0 * share)
    t1 = rng.choice([1, 2, 3, 4])
    end = t1 + rng.choice([1, 2, 3])
    mu = float(v if spun else v0 - v) / (10 * t1)                            # friction gives the center its change in speed
    if not 0.05 <= mu <= 0.6:
        raise Degenerate
    falls, rises = [(0, v0), (t1, v), (end, v)], [(0, 0), (t1, v), (end, v)]
    step = 1 if v0 <= 8 else 2
    stim = _shown(F.graph(f"A {shape} on a level floor", "Time (s)", "Speed (m/s)", (0, end, 1), (0, math.ceil((v0 + 1) / step) * step, step),
                          lines=[F.line("Speed v of the center", rises if spun else falls), F.line("Rω", falls if spun else rises, dashed=True)], legend=True))
    how = f"A {shape} of radius R is set down on a level floor while it spins in place." if spun else f"A {shape} of radius R is thrown so that it slides along a level floor, at first without turning."
    lead = f"{how} The graph shows the speed v of its center and the product of R and its angular speed ω."
    if d == "easy":
        if rng.random() < 0.5:
            return amount(rng, f"{lead} At what time does it stop slipping?", t1, "s",
                          [(0, "At the start v and Rω are far apart, so it slips."), (end, "The two lines have met before that."), (r3(t1 / 2), "At that time v and Rω are still different."), (t1 + 1 if t1 + 1 != end else t1 + 0.5, "The two lines have met before that.")],
                          f"Rolling without slipping means v = Rω. The two lines meet at t = {t1} s.", sub="rolling", stim=stim, est=60)
        return amount(rng, f"{lead} At what speed does its center move once it rolls without slipping?", v, "m/s",
                      [(v0, "That is one of the speeds at the start, while it slips."), (0, "It rolls on: both lines stay level above zero."), (r3(v0 / 2) if v0 != 2 * v else r3(v / 2), "Read the height at which the two lines meet."), (v0 - v, "That is by how much one of the speeds changes."), (v + 1, "Read the height at which the two lines meet.")],
                      f"Rolling without slipping means v = Rω. The two lines meet at {v} m/s and stay there.", sub="rolling", stim=stim, est=60)
    if d == "medium":
        R = rng.choice([0.1, 0.2, 0.25, 0.4, 0.5])
        return amount(rng, f"{lead.replace('of radius R', f'of radius R = {R} m')} What is its angular speed when it no longer slips?", r3(v / R), "rad/s",
                      [(r3(v0 / R), "That uses the speed at the start, while it slips."), (v, "That is Rω. Divide it by R."), (r3(v * R), "ω is v divided by R, not multiplied by it."), (r3((v0 - v) / R), "Use the speed at which the lines meet, not the change in speed."), (r3(2 * v / R), "ω = v/R, with the radius and not the diameter.")],
                      f"The two lines meet at {v} m/s. From then on Rω = {v} m/s, so ω = {v} ÷ {R} = {n_(r3(v / R))} rad/s.", sub="rolling", stim=stim, est=80)
    h = Fr(v * v) * (1 + beta) / 20
    if not Fr(1, 10) <= h <= 6:
        raise Degenerate
    return amount(rng, f"{lead} It then rolls without slipping up a ramp. How high does its center rise? Its rotational inertia is {sign}MR². Use g = 10 m/s².", r3(h), "m",
                  [(r3(v * v / 20), "That leaves out the rotational kinetic energy, which also turns into potential energy."), (r3(v0 * v0 / 20), "That uses the speed at the start, and leaves out the rotation."), (r3(Fr(v * v) * beta / 20), "That counts only the rotational kinetic energy."), (r3(Fr(v0 * v0) * (1 + beta) / 20), "At the start the object slips. Use the speed at which the lines meet."), (r3(2 * h), "Both kinetic energies have a factor of ½.")],
                  f"It rolls at v = {v} m/s. Energy: Mgh = ½Mv² + ½({sign}MR²)(v/R)², so h = {n_(r3(float(1 + beta)))} × {v}² ÷ 20 = {n_(r3(h))} m.", sub="rolling", stim=stim, est=130)


def rolling_bars(rng, d):
    """6.5: how a rolling object shares out its kinetic energy."""
    shape = rng.choice(list(ROUND))
    beta, sign = ROUND[shape]
    unit = rng.choice([1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 16, 20, 25, 30, 40, 50])
    kt, kr = beta.denominator * unit, beta.numerator * unit
    if not 4 <= kt <= 90:
        raise Degenerate
    step = next(x for x in (1, 2, 5, 10) if kt / x <= 9)
    if kr % step or kt % step:
        raise Degenerate
    stim = _shown(F.bar_chart("Kinetic energy at the foot of a ramp", "", "Energy (J)", ["Translational", "Rotational"], [kt, kr], y=(0, kt + step, step)))
    if d == "easy":
        return amount(rng, "A round object is let go from rest and rolls down a ramp without slipping. The bar chart shows its two kinds of kinetic energy at the foot of the ramp. How much gravitational potential energy did the object and Earth lose?", kt + kr, "J",
                      [(kt, "That is the translational part alone."), (kr, "That is the rotational part alone."), (kt - kr, "Add the two kinds of kinetic energy; do not subtract them."), (kt + 2 * kr, "Count each kind of kinetic energy once."), (r3((kt + kr) / 2), "Each bar is already an amount of energy. There is no further factor of ½."), (2 * kt + kr, "Count each kind of kinetic energy once.")],
                      f"Without slipping, friction takes no energy. The potential energy lost is the whole kinetic energy: {kt} + {kr} = {kt + kr} J.", sub="rolling", stim=stim, est=60)
    if d == "medium":
        why = {k: f"For a {k} the rotational part is {ROUND[k][1] or 'equal to'}{' of' if ROUND[k][1] else ''} the translational part." for k in ROUND}
        name = lambda k: f"A {k}, I = {ROUND[k][1]}MR²"
        return ask(rng, "A round object of mass M and radius R rolls down a ramp without slipping. The bar chart shows its two kinds of kinetic energy at the foot of the ramp. Which object could it be?", name(shape), [(name(k), why[k]) for k in ROUND if k != shape],
                   f"With ω = v/R, the rotational part ½Iω² is I/(MR²) times ½Mv². Here it is {kr} ÷ {kt} = {n_(r3(beta))}, so I = {sign}MR².", sub="rolling", stim=stim, est=90, rank=False)
    m = rng.choice([0.2, 0.4, 0.5, 0.8, 1, 2, 2.5, 4, 5])
    smooth = rng.random() < 0.5
    h = Fr(kt if smooth else kt + kr) / (Fr(str(m)) * 10)
    if not Fr(1, 5) <= h <= 5:
        raise Degenerate
    lead = f"A {n_(m)} kg round object rolls down a ramp from rest without slipping. The bar chart shows its two kinds of kinetic energy at the foot of the ramp."
    other = Fr(kt + kr if smooth else kt) / (Fr(str(m)) * 10)
    if smooth:
        return amount(rng, f"{lead} It then goes up a second ramp that has no friction at all. How high does its center rise? Use g = 10 m/s².", r3(h), "m",
                      [(r3(other), "On a smooth ramp nothing slows the turning. The rotational part stays with the object."), (r3(Fr(kr) / (Fr(str(m)) * 10)), "The rotational part is the one that does not change on a smooth ramp."), (r3(Fr(kt - kr) / (Fr(str(m)) * 10)), "The two parts are not subtracted. The turning goes on as before."), (r3(h / 2), "The bar is already an amount of energy. There is no further factor of ½.")],
                      f"Without friction there is no torque about the center, so the object keeps turning at the same rate. Only the translational {kt} J become potential energy: h = {kt} ÷ ({n_(m)} × 10) = {n_(r3(h))} m.", sub="rolling", stim=stim, est=120)
    return amount(rng, f"{lead} Through what vertical distance did its center move down the ramp? Use g = 10 m/s².", r3(h), "m",
                  [(r3(other), "That counts only the translational part."), (r3(Fr(kr) / (Fr(str(m)) * 10)), "That counts only the rotational part."), (r3(Fr(kt - kr) / (Fr(str(m)) * 10)), "Add the two parts; do not subtract them."), (r3(2 * h), "The bars are already amounts of energy, so mgh is equal to their sum.")],
                  f"The potential energy lost is the whole kinetic energy, {kt} + {kr} = {kt + kr} J. So h = {kt + kr} ÷ ({n_(m)} × 10) = {n_(r3(h))} m.", sub="rolling", stim=stim, est=100)


def straight_past(rng, d):
    """6.3: the angular momentum of an object that moves in a straight line."""
    m, v = rng.choice([0.2, 0.4, 0.5, 1, 2, 3, 4, 60, 70, 80]), rng.randrange(2, 13)
    if m >= 60 and v > 8:
        raise Degenerate
    who = {True: f"A {m} kg skater glides", False: f"A {n_(m)} kg puck slides"}[m >= 60]
    noun = "skater" if m >= 60 else "puck"
    dist = rng.choice([0.5, 1, 1.5, 2, 3, 4])
    L_ = m * v * dist
    if d == "easy":
        return amount(rng, f"{who} in a straight line at {v} m/s over smooth ice. The line passes {n_(dist)} m from a post. What is the angular momentum of the {noun} about the post at the point closest to it?", L_, "kg·m²/s",
                      [(m * v, "That is the linear momentum. Multiply it by the distance from the post."), (0, f"An object need not go in a circle to have angular momentum about a point."), (m * v * dist * dist, "The distance counts once in L = mvr. It is squared in the rotational inertia."), (r3(m * v / dist), "Multiply by the distance."), (r3(m * v * v * dist / 2), "That mixes in kinetic energy. L = mvr.")],
                      f"At the closest point the velocity is at a right angle to the line from the post, so L = mvr = ({n_(m)})({v})({n_(dist)}) = {n_(r3(L_))} kg·m²/s.", sub="angular_momentum", est=70)
    if d == "medium":
        ang = rng.choice([30, 37, 53])
        s_, c_ = {30: (0.5, 0.87), 37: (0.6, 0.8), 53: (0.8, 0.6)}[ang]
        r = rng.choice([2, 4, 5, 10])
        L2 = m * v * r * s_
        return amount(rng, f"{who} in a straight line at {v} m/s over smooth ice. At one moment the {noun} is {r} m from a post, and the velocity makes an angle of {ang}° with the line from the post to the {noun}. What is the angular momentum of the {noun} about the post? {GIVEN[ang]}", L2, "kg·m²/s",
                      [(m * v * r, "Only the part of the velocity at a right angle to the line from the post counts."), (r3(m * v * r * c_), "That uses the part of the velocity that points straight away from the post."), (r3(m * v * s_), "Multiply by the distance from the post."), (0, "Only motion straight toward the post or straight away from it has no angular momentum about it.")],
                      f"L = mvr sin θ = ({n_(m)})({v})({r})({s_}) = {n_(r3(L2))} kg·m²/s. It stays the same as the {noun} glides on, because r sin θ is the distance of the path from the post.", sub="angular_momentum", est=100)
    m = rng.choice([0.1, 0.2, 0.4, 0.5, 1, 2])
    I, l, v = rng.choice([0.1, 0.2, 0.3, 0.4, 0.5, 0.8, 1, 1.5, 2, 3]), rng.choice([0.5, 1, 2]), rng.choice([4, 5, 6, 8, 10, 12, 15, 20])
    tot = I + m * l * l
    w = m * v * l / tot
    if abs(r3(w) - w) > 1e-9 or w * l > 0.8 * v:
        raise Degenerate
    return amount(rng, f"A thin rod lies at rest on smooth ice, held by a pivot at one end. Its rotational inertia about the pivot is {n_(I)} kg·m². A {n_(m)} kg puck sliding at {v} m/s, at a right angle to the rod, hits it {n_(l)} m from the pivot and sticks. What is the angular speed of the rod afterward?", w, "rad/s",
                  [(r3(m * v * l / I), "The puck turns with the rod and adds its own rotational inertia, md²."), (r3(v / l), "The rod has to be set turning, so the puck slows down."), (r3(m * v / tot), "The angular momentum of the puck about the pivot is mvd."), (r3(m * v * l), "That is the angular momentum. Divide it by the total rotational inertia."), (r3(math.sqrt(m * v * v / tot)), "Kinetic energy is lost when the puck sticks. Angular momentum about the pivot is conserved.")],
                  f"About the pivot, L = mvd = ({n_(m)})({v})({n_(l)}) = {n_(r3(m * v * l))} kg·m²/s before and after. The total rotational inertia is {n_(I)} + ({n_(m)})({n_(l)})² = {n_(r3(tot))} kg·m², so ω = {n_(w)} rad/s.", sub="angular_momentum", est=120)


def getting_away(rng, d):
    """6.6: escape speed."""
    if d == "easy":
        v = rng.choice([2, 3, 4, 5, 6, 7, 8, 10])
        ask_out = rng.random() < 0.6          # the question gives √2 = 1.414, so that is what the numbers use
        val = r3(v * 1.414) if ask_out else r3(v / 1.414)
        if ask_out:
            return amount(rng, f"A satellite moves around a planet in a circle at {v} km/s. Its engine fires for a moment and speeds it up. What speed does it need, at that distance, to escape from the planet? (√2 = 1.414)", val, "km/s",
                          [(2 * v, "Escaping takes twice the kinetic energy, not twice the speed."), (v, "At that speed it stays in the circle."), (4 * v, "That would be sixteen times the kinetic energy. Escaping takes twice as much."), (r3(1.2 * v), "That is not enough: the total energy would still be negative, and the orbit would be an ellipse.")],
                          f"In a circular orbit K = GMm/(2r). To escape, K must reach GMm/r, twice as much. The speed goes as the square root: 1.414 × {v} = {val} km/s.", sub="orbits", est=80, exact=False)
        return amount(rng, f"At a certain distance from a planet the escape speed is {v} km/s. What is the speed of a satellite in a circular orbit at that distance? (√2 = 1.414)", val, "km/s",
                      [(v / 2, "The kinetic energy is half as large, not the speed."), (v, "At that speed it would escape."), (r3(v * 1.414), "The ratio is upside down: staying in orbit takes less speed than escaping."), (v / 4, "The kinetic energy is half as large, so the speed is smaller by the square root of 2.")],
                      f"A circular orbit has K = GMm/(2r), and escape takes K = GMm/r. Half of the kinetic energy means 1/√2 of the speed: {v} ÷ 1.414 = {val} km/s.", sub="orbits", est=80, exact=False)
    if d == "medium":
        M_, R_, root = rng.choice([(4, 1, 2), (9, 1, 3), (8, 2, 2), (1, 4, Fr(1, 2)), (2, 8, Fr(1, 2)), (18, 2, 3), (9, 4, Fr(3, 2)), (16, 4, 2), (4, 9, Fr(2, 3)), (1, 9, Fr(1, 3)), (3, 12, Fr(1, 2)), (12, 3, 2)])
        v = rng.choice([6, 9, 12, 15, 18, 24, 30])
        val = v * root
        if Fr(val).denominator > 2:
            raise Degenerate
        w = lambda k: "the same" if k == 1 else f"{k} times the"
        q = Fr(M_, R_)
        desc = f"{w(M_)} mass and {w(R_)} radius" if R_ != 1 else f"{w(M_)} mass and the same radius"
        desc = desc.replace("the same mass and", "the same mass and")
        return amount(rng, f"The escape speed from the surface of a planet is {v} km/s. A second planet has {desc}. What is the escape speed from its surface?", val, "km/s",
                      [(v * q, "Escape speed goes as the square root of M/R."), (v * Fr(R_, M_), "The ratio is upside down, and there is a square root."), (Fr(v) / root, "The ratio is upside down: more mass raises the escape speed, and a larger radius lowers it."), (r3(v * math.sqrt(M_)), "The radius counts as well."), (r3(v * math.sqrt(M_ * R_)), "A larger radius lowers the escape speed: v = √(2GM/R)."), (v, "The two changes do not cancel here.")],
                      f"v = √(2GM/R). M/R is {q} times that of the first planet, so the escape speed is √{q if q.denominator == 1 else '(' + str(q) + ')'} = {root} times {v} km/s, or {n_(val)} km/s.", sub="orbits", est=100)
    a, b, c = rng.choice([(9, 12, 15), (5, 12, 13), (6, 8, 10), (8, 15, 17), (12, 16, 20), (12, 9, 15), (12, 5, 13), (8, 6, 10), (10, 24, 26), (16, 12, 20), (15, 8, 17), (7, 24, 25)])
    return amount(rng, f"The escape speed from the surface of a planet with no air is {b} km/s. A probe is launched straight up from the surface at {c} km/s, and its engine is then off. How fast does it move when it is very far away?", a, "km/s",
                  [(c - b, "Energies subtract, and they go as the squares of the speeds."), (0, f"It would be left with no speed if it had been launched at exactly {b} km/s."), (c, "Gravity slows it all the way out."), (r3(math.sqrt(c * c + b * b)), "Climbing takes kinetic energy away; it does not add any."), (b, "That is the speed needed just to get away."), (a * a, "That is the square of the speed.")],
                  f"Climbing all the way out costs ½m({b})². What is left is ½mv² = ½m({c}² − {b}²), so v = √({c * c} − {b * b}) = {a} km/s.", sub="orbits", est=120, pads=False)


# ------------------------------------------------------------------ Unit 7
def restoring_force(rng, d):
    """7.1: what makes a motion simple harmonic."""
    if d == "easy":
        k = rng.choice([1, 1.5, 2, 2.5, 3, 4, 5])
        x1, x2 = rng.sample([2, 3, 4, 5, 6, 8, 10], 2)
        s1 = rng.choice([1, -1])
        s2 = rng.choice([1, -1])
        F1, F2 = -k * x1 * s1, -k * x2 * s2
        if F1 != int(F1) or F2 != int(F2) or abs(F1) == abs(F2):
            raise Degenerate
        return amount(rng, f"An object moves in simple harmonic motion about x = 0. At x = {n_(s1 * x1)} cm the net force on it is {n_(F1)} N. What is the net force on it at x = {n_(s2 * x2)} cm?", F2, "N",
                      [(-F2, "The force always points back toward x = 0."), (F1, "The force grows in proportion to the distance from x = 0."), (-F1, "The force grows in proportion to the distance from x = 0."), (r3(F2 * x2 / x1), "The force is proportional to the displacement, not to its square."), (r3(F1 * x1 / x2 * (1 if s1 == s2 else -1)), "The ratio is upside down: farther out, the force is larger.")],
                      f"The restoring force is F = −kx. Its size is {n_(abs(F1))} ÷ {x1} = {n_(k)} N for each centimeter, so at {x2} cm it is {n_(abs(F2))} N, and it points back toward x = 0: {n_(F2)} N.", sub="defining_shm", est=75)
    if d == "medium":
        k, a = rng.choice([1, 2, 3, 4, 5]), rng.choice([2, 3, 4, 6])
        kinds = {"right": ([2 * k * a, k * a, -k * a, -2 * k * a], None), "const": ([2 * a, 2 * a, -2 * a, -2 * a], "The force points back but has the same size everywhere. It must grow in proportion to the displacement."),
                 "away": ([-2 * k * a, -k * a, k * a, 2 * k * a], "The force points away from x = 0 and pushes the object farther out."), "square": ([4 * a, a, -a, -4 * a], "At twice the displacement the force is four times as large. It must be twice as large."),
                 "one": ([2 * k * a, k * a, k * a, 2 * k * a], "On the right side the force points away from x = 0."), "off": ([3 * a, 2 * a, 0, -a], "The force is zero at x = 1 cm, so x = 0 is not the equilibrium position.")}
        chosen = ["right"] + rng.sample([q for q in kinds if q != "right"], 3)
        rng.shuffle(chosen)
        names = ["P", "Q", "R", "S"]
        if len({tuple(kinds[c][0]) for c in chosen}) < 4:
            raise Degenerate
        opts = [f"Object {n}" for n in names]
        stim = table("Net force on four objects (N) at four positions x", ["Object", "−2 cm", "−1 cm", "1 cm", "2 cm"], [[n, *(n_(f) for f in kinds[c][0])] for n, c in zip(names, chosen)])
        key = opts[chosen.index("right")]
        return in_order("The table shows the net force on four objects at four positions. Which object can move in simple harmonic motion about x = 0?", opts, key, {o: kinds[c][1] for o, c in zip(opts, chosen)},
                        "In simple harmonic motion F = −kx: the net force points back toward x = 0, and at twice the displacement it is twice as large.", sub="defining_shm", stim=stim, est=90)
    L0, x, y = rng.choice([20, 25, 30, 40]), rng.choice([4, 5, 6, 8, 10]), rng.choice([2, 3, 4, 5, 6])
    if y >= x:
        raise Degenerate
    eq = L0 + x
    kind = rng.choice(["highest", "ratio", "force"])
    m = rng.choice([0.2, 0.4, 0.5, 1, 2])
    lead = f"A light spring is {L0} cm long when nothing hangs on it. With a {n_(m)} kg block hanging at rest it is {eq} cm long. The block is pulled down until the spring is {eq + y} cm long and is let go."
    if kind == "highest":
        return amount(rng, f"{lead} How long is the spring when the block is at the highest point of its motion?", eq - y, "cm",
                      [(L0, "The block swings equally far to both sides of the position where it hangs at rest, not up to the relaxed length."), (eq, "That is the equilibrium position, the middle of the motion."), (L0 - y, "Measure the amplitude from the equilibrium position, not from the relaxed length."), (eq + y, "That is the lowest point.")],
                      f"The motion is centered on the equilibrium position, {eq} cm, where the net force is zero. The amplitude is {eq + y} − {eq} = {y} cm, so the shortest length is {eq} − {y} = {eq - y} cm.", sub="defining_shm", est=110)
    W = m * 10
    net = W * Fr(y, x)
    if kind == "force":
        return amount(rng, f"{lead} What is the size of the net force on the block just after it is let go? {G}", net, "N",
                      [(W * (1 + y / x), "That is the pull of the spring. The weight cancels a part of it."), (W, "That is the weight. The spring pulls harder than that now."), (r3(W * x / y), "The ratio is upside down: the net force is to the weight as the extra stretch is to the first stretch."), (W * 2 * y / x, "Count the extra stretch once."), (r3(W * y / eq), f"Compare the extra stretch with the first stretch, {x} cm, not with the length of the spring.")],
                      f"The first {x} cm of stretch balance the weight, {n_(W)} N. The extra {y} cm add {y}/{x} of that: {n_(r3(net))} N, directed back toward equilibrium.", sub="defining_shm", est=120)
    return amount(rng, f"{lead} What is the size of the acceleration of the block just after it is let go? {G}", 10 * Fr(y, x), "m/s²",
                  [(10, "That is free fall. The spring is pulling on the block."), (r3(10 * (1 + y / x)), "Subtract the weight from the pull of the spring first."), (0, "The block is at rest for an instant, but the forces on it are not balanced."), (r3(10 * x / y), "The ratio is upside down: the net force is to the weight as the extra stretch is to the first stretch."), (r3(10 * y / eq), f"Compare the extra stretch with the first stretch, {x} cm, not with the length of the spring.")],
                  f"The first {x} cm of stretch balance the weight mg. The extra {y} cm give a net force of ({y}/{x})mg, so a = ({y}/{x})(10) = {n_(r3(10 * y / x))} m/s².", sub="defining_shm", est=120)


SHM = {"cos": ("a wave that starts at its highest value", lambda t: math.cos(2 * math.pi * t)), "-cos": ("a wave that starts at its lowest value", lambda t: -math.cos(2 * math.pi * t)),
       "sin": ("a wave that starts at zero and rises first", lambda t: math.sin(2 * math.pi * t)), "-sin": ("a wave that starts at zero and falls first", lambda t: -math.sin(2 * math.pi * t))}
for _k, (_words, _f) in SHM.items():
    SKETCH[_k] = (_words, [(i / 24, round(.85 * _f(i / 24), 3)) for i in range(25)])
_NEXT = {"cos": "-sin", "-sin": "-cos", "-cos": "sin", "sin": "cos"}                 # the derivative of each
_START = {"cos": "It is let go from rest at its greatest positive displacement at t = 0.", "-cos": "It is let go from rest at its greatest negative displacement at t = 0.",
          "sin": "At t = 0 it passes through equilibrium, moving in the positive direction.", "-sin": "At t = 0 it passes through equilibrium, moving in the negative direction."}


def which_wave(rng, d):
    """7.3: position, velocity and acceleration in simple harmonic motion, as sketches."""
    x = rng.choice(list(SHM))
    v, a = _NEXT[x], _NEXT[_NEXT[x]]
    what, letter, key = {"easy": ("position", "x", x), "medium": ("velocity", "v", v), "hard": rng.choice([("acceleration", "a", a), ("net force on it", "F", a)])}[d]
    order = rng.sample(list(SHM), 4)
    names = [f"Graph {i + 1}" for i in range(4)]
    at = {"cos": "at its greatest positive value", "-cos": "at its greatest negative value", "sin": "at zero and rises first", "-sin": "at zero and falls first"}
    notes = {}
    for n, o in zip(names, order):
        role = "position" if o == x else "velocity" if o == v else "acceleration" if o == a else ""
        notes[n] = f"That graph starts {at[o]}." + (f" It could show the {role}." if role and o != key else " Neither the position nor the velocity nor the acceleration of this block starts like that." if not role else "")
    why = {"easy": f"The position starts {at[x]}.", "medium": "The velocity is the slope of the position graph. " + (f"At a turning point it is zero, and the block then moves back toward equilibrium, so the velocity {'falls' if v == '-sin' else 'rises'} from zero." if x in ("cos", "-cos") else f"The block passes equilibrium at its greatest speed, moving in the {'positive' if v == 'cos' else 'negative'} direction."),
           "hard": "The net force, and with it the acceleration, points back toward equilibrium and grows with the displacement. So its graph is the position graph turned upside down."}[d]
    return in_order(f"A block on a spring moves back and forth on a smooth, level table. {_START[x]} Which of the four sketches could show {'the' if 'force' in what else 'its'} {what} as a function of time t?", names, names[order.index(key)], notes, why, sub="shm_graphs", stim=sketches(order, letter), est=80)


# ------------------------------------------------------------------ Unit 8
def density_from_samples(rng, d):
    """8.1: density as a slope, in a mixture and in a hollow object."""
    if d == "easy":
        p, q = rng.sample([Fr(1, 2), Fr(4, 5), 1, Fr(3, 2), 2, Fr(5, 2), 3, 4, 5, 8], 2)
        top = 10
        hi = max(p, q) * top
        step = next(s for s in (1, 2, 5, 10, 20) if hi / s <= 8)
        yhi = math.ceil(hi / step) * step
        if max(p, q) / min(p, q) < Fr(7, 5):
            raise Degenerate
        stim = _shown(F.graph("Samples of two materials", "Volume (cm³)", "Mass (g)", (0, top, 2), (0, yhi, step), lines=[F.line("A", [(0, 0), (top, float(p * top))]), F.line("B", [(0, 0), (top, float(q * top))], dashed=True)]))
        which = rng.choice("AB")
        val, other = (p, q) if which == "A" else (q, p)
        return amount(rng, f"Students measure the mass and the volume of samples of two materials, A and B, and plot them. What is the density of Material {which}?", val, "g/cm³",
                      [(other, f"That is the density of Material {'B' if which == 'A' else 'A'}."), (r3(1 / val), "Density is mass divided by volume, not volume divided by mass."), (val * top, "That is the mass of a 10 cm³ sample. Divide it by the volume."), (val * 2, "Read the mass and the volume at the same point of the line."), (val / 2, "Read the mass and the volume at the same point of the line.")],
                      f"Density is mass over volume, the slope of the line: at 10 cm³ the mass is {n_(val * top)} g, and {n_(val * top)} ÷ 10 = {n_(val)} g/cm³.", sub="density", stim=stim, est=65)
    if d == "medium":
        (na, ra), (nb, rb) = rng.sample([("alcohol", 800), ("cooking oil", 900), ("water", 1000), ("salt water", 1100), ("glycerin", 1200), ("syrup", 1300)], 2)
        if ra == rb:
            raise Degenerate
        va, vb = rng.sample([1, 2, 3, 4, 5, 6], 2)
        rho = Fr(va * ra + vb * rb, va + vb)
        if rho.denominator != 1:
            raise Degenerate
        by_volume = rng.random() < 0.6
        if by_volume:
            return amount(rng, f"A tank holds {va} m³ of a liquid of density {ra:,} kg/m³. Then {vb} m³ of a liquid of density {rb:,} kg/m³ is added, and the two mix without any change in the total volume. What is the density of the mixture?", int(rho), "kg/m³",
                          [((ra + rb) / 2, "The volumes are not equal, so the densities do not count equally."), (Fr(vb * ra + va * rb, va + vb), "The volumes are switched: each density goes with its own volume."), (ra + rb, "Densities do not add. Add the masses, then divide by the total volume."), (ra, "The liquid that was added has another density."), (rb, "The liquid that was there first has another density.")],
                          f"The mass is {va}({ra:,}) + {vb}({rb:,}) = {va * ra + vb * rb:,} kg in {va + vb} m³, so the density is {int(rho):,} kg/m³.", sub="density", est=90, pads=False)
        ma, mb = va * ra, vb * rb
        return amount(rng, f"A sealed box with a volume of {va + vb} m³ holds {va} m³ of a liquid of density {ra:,} kg/m³ and is filled up with a liquid of density {rb:,} kg/m³. The two do not mix. What is the total mass of the liquids?", ma + mb, "kg",
                      [(int((ra + rb) / 2 * (va + vb)), "The volumes are not equal, so the mean of the densities does not count."), (vb * ra + va * rb, "The volumes are switched: each density goes with its own volume."), (ma, "The second liquid has mass as well."), ((ra + rb) * (va + vb), "Each liquid fills only its own part of the box.")],
                      f"The second liquid fills {vb} m³. The mass is {va}({ra:,}) + {vb}({rb:,}) = {ma + mb:,} kg.", sub="density", est=85)
    name, rho = rng.choice([("aluminum", 2.7), ("steel", 7.8), ("brass", 8.6), ("glass", 2.5)])
    solid = rng.choice([20, 40, 50, 60, 80, 100, 200])
    hollow = rng.choice([10, 20, 30, 40, 50, 60, 100])
    mass, V = rho * solid, solid + hollow
    if hollow == solid or mass != int(mass):
        raise Degenerate
    floats = mass < V
    if rng.random() < 0.6:
        return amount(rng, f"A closed, hollow {name} ball has a volume of {V} cm³ and a mass of {n_(mass)} g. The density of {name} is {rho} g/cm³. What is the volume of the empty space inside? Ignore the mass of the air.", hollow, "cm³",
                      [(solid, f"That is the volume of the {name} itself."), (V, "That is the volume of the whole ball."), (r3(abs(V - mass)), "Divide the mass by the density first; a mass and a volume cannot be subtracted."), (r3(mass / V * 10), f"That starts from the mean density of the ball. Find the volume of the {name} itself first."), (V + solid, f"The {name} is a part of the volume of the ball, so subtract.")],
                      f"The {name} takes up {n_(mass)} ÷ {rho} = {solid} cm³. The rest, {V} − {solid} = {hollow} cm³, is empty.", sub="density", est=100)
    dens = mass / V
    return ask(rng, f"A closed, hollow {name} ball has a volume of {V} cm³ and a mass of {n_(mass)} g. The density of {name} is {rho} g/cm³, and the density of water is 1 g/cm³. What happens when the ball is let go under water?",
               f"It {'rises' if floats else 'sinks'}, because its mean density is {n_(r3(dens))} g/cm³", [(f"It sinks, because {name} is denser than water", f"What counts is the mean density of the whole ball, with its empty space: {n_(r3(dens))} g/cm³.") if floats else (f"It rises, because it is hollow", f"Being hollow is not enough. The mean density of the whole ball is {n_(r3(dens))} g/cm³, more than that of water."),
                (f"It {'sinks' if floats else 'rises'}, because its mean density is {n_(r3(dens))} g/cm³", f"An object with a mean density {'below' if floats else 'above'} that of water {'rises' if floats else 'sinks'}."), ("It stays where it is, because the water pushes on it from all sides", "The push from below is greater than the push from above, and the difference is not equal to the weight here.")],
               f"The mean density is {n_(mass)} ÷ {V} = {n_(r3(dens))} g/cm³. That is {'less' if floats else 'more'} than the density of water, so the buoyant force is {'greater' if floats else 'smaller'} than the weight.", sub="density", est=90, rank=False)


def let_go_under_water(rng, d):
    """8.3: Newton's second law with a buoyant force."""
    vol = rng.choice([1, 2, 3, 4, 5, 8, 10])                              # liters: 1 L of water has a mass of 1 kg
    if d == "easy":
        m = rng.choice([0.5, 1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10, 12, 15, 20])
        if m == vol or not 0.2 < m / vol < 6:
            raise Degenerate
        net = abs(vol - m) * 10
        up = vol > m
        return two_by_two(rng, f"An object with a mass of {n_(m)} kg and a volume of {vol / 1000:g} m³ is held completely under water and then let go. What is the net force on it at that moment, before it has any speed? {WATER} {G}", (f"{n_(net)} N", f"{n_(vol * 10) if net != vol * 10 and vol * 10 != net else n_(m * 10)} N"), ("upward", "downward") if up else ("downward", "upward"),
                          "That is a single force. Subtract the weight from the buoyant force to find the net force.", f"The buoyant force is {vol * 10} N and the weight {n_(m * 10)} N; the larger one decides the direction.",
                          f"The buoyant force is (1,000)({vol / 1000:g})(10) = {vol * 10} N up, and the weight is {n_(m * 10)} N down. The net force is {n_(net)} N {'up' if up else 'down'}.", sub="buoyancy", est=80, join=", ")
    if d == "medium":
        ratio = rng.choice([Fr(1, 2), Fr(4, 5), Fr(2, 5), Fr(5, 8), Fr(5, 4), 2, Fr(5, 2), 4, 5, Fr(5, 3), Fr(1, 4)])
        m = ratio * vol
        a = abs(vol - m) * 10 / m
        if Fr(m).denominator not in (1, 2, 5, 10) or a.denominator not in (1, 2, 5) if isinstance(a, Fr) else False:
            raise Degenerate
        up = m < vol
        return amount(rng, f"An object with a mass of {n_(m)} kg and a volume of {vol / 1000:g} m³ is held completely under water and then let go. What is the size of its acceleration at that moment? Ignore the drag of the water. {WATER} {G}", a, "m/s²",
                      [(10, "The water pushes up on the object, so it does not fall freely."), (r3(vol * 10 / m), "That uses the buoyant force alone. Subtract the weight."), (abs(vol - m) * 10, "That is the net force. Divide it by the mass."), (r3(abs(vol - m) * 10 / vol), "Divide by the mass of the object, not by the mass of the water it pushes aside."), (r3((vol + m) * 10 / m), "The two forces point in opposite directions.")],
                      f"Buoyant force: {vol * 10} N up. Weight: {n_(m * 10)} N down. The net force of {n_(abs(vol - m) * 10)} N gives a = {n_(abs(vol - m) * 10)} ÷ {n_(m)} = {n_(a)} m/s², {'up' if up else 'down'}.", sub="buoyancy", est=100)
    f1 = rng.choice([30, 40, 45, 54, 56, 60, 63, 66, 72, 75, 80])
    rho = rng.choice([800, 900, 1100, 1200, 1250, 750, 600])
    f2 = Fr(f1 * 1000, rho)
    if f2 >= 100 or f2.denominator not in (1, 2) or f2 == f1:
        raise Degenerate
    if rng.random() < 0.5:
        return amount(rng, f"A block floats in water with {f1}% of its volume under the surface. In a second liquid, of density {rho:,} kg/m³, what percent of its volume is under the surface? {WATER}", f2, "%",
                      [(Fr(f1 * rho, 1000), "A less dense liquid must be pushed aside in a larger volume: the ratio is upside down." if rho < 1000 else "In a denser liquid the block floats higher: the ratio is upside down."), (f1, "The weight of the liquid pushed aside is the same, but its volume is not."), (100 - f2, "That is the part above the surface."), (100 - f1, "That is the part above the water.")],
                      f"The block must push aside its own weight of either liquid. {f1}% of the volume × 1,000 = p × {rho:,}, so p = {n_(f2)}%.", sub="buoyancy", est=100)
    return amount(rng, f"A block floats in water with {f1}% of its volume under the surface. In a second liquid {n_(f2)}% of its volume is under the surface. What is the density of the second liquid? {WATER}", rho, "kg/m³",
                  [(r3(1000 * f2 / f1), "The ratio is upside down: where less of the block is under the surface, the liquid is denser."), (f1 * 10, "That is the density of the block."), (int(f2 * 10), "That would be the density of the block if the second liquid were water."), (1000, "The block floats at a different height, so the densities differ."), (int(1000 + 10 * (f1 - f2)), "The densities are in the inverse ratio of the two percents. Their difference does not count."), (r3(1000 * (100 - f2) / (100 - f1)), "That compares the parts above the surface. What counts is the part that pushes liquid aside.")],
                  f"The block pushes aside its own weight of either liquid: {f1} × 1,000 = {n_(f2)} × ρ, so ρ = {rho:,} kg/m³.", sub="buoyancy", est=100, pads=False)


def pipe_that_climbs(rng, d):
    """8.4: Bernoulli's equation when the height changes."""
    h = rng.choice([2, 3, 4, 5, 6, 8, 10, 12])
    v = rng.choice([1, 1.5, 2, 3])
    if d == "easy":
        return two_by_two(rng, f"Water flows steadily up through a vertical pipe that has the same width all the way. Compare a point {h} m higher with a point at the bottom. How do the speed and the pressure of the water there compare?", ("The speed is the same", "The speed is lower"), ("the pressure is lower", "the pressure is the same"),
                          "The same volume must pass each point every second, and the pipe has the same width, so the speed cannot change.", "Lifting the water takes energy, and with the speed unchanged it comes from a drop in pressure.",
                          f"By continuity the speed is the same. In Bernoulli's equation ρgh grows by (1,000)(10)({h}) Pa, so the pressure is {h * 10} kPa lower at the upper point.", sub="bernoulli", est=75)
    P1 = rng.choice([150, 200, 250, 300, 350, 400])
    if d == "medium":
        up = rng.random() < 0.6
        P2 = P1 - 10 * h if up else P1 + 10 * h
        return amount(rng, f"Water flows at {n_(v)} m/s through a pipe of constant width. At one point its pressure is {P1} kPa. What is its pressure at a point {h} m {'higher' if up else 'lower'}? {WATER} {G}", P2, "kPa",
                      [(P1 + 10 * h if up else P1 - 10 * h, f"Pressure {'falls as the water rises' if up else 'rises as the water goes down'}."), (P1, "The speed stays the same, but the height changes."), (P1 - 5 * h if up else P1 + 5 * h, "The term is ρgh, with no factor of ½."), (P1 - 20 * h if up else P1 + 20 * h, "The term is ρgh, with no factor of 2."), (P1 - h if up else P1 + h, "Each meter of height is worth 10 kPa: (1,000)(10)(1) = 10,000 Pa."), (r3(P1 - v * v / 2) if up else r3(P1 + v * v / 2), "The speed does not change in a pipe of constant width. The height does.")],
                      f"The speed is the same at both points, so only the height counts: ΔP = ρgh = (1,000)(10)({h}) = {h * 10000:,} Pa, and P = {P1} {'−' if up else '+'} {h * 10} = {P2} kPa.", sub="bernoulli", est=90, pads=False)
    k = rng.choice([2, 3])
    v = rng.choice([1, 2, 3])
    dv = Fr(v * v * (k * k - 1), 2)
    P2 = P1 + 10 * h - dv
    return amount(rng, f"Water flows at {v} m/s through a pipe on an upper floor of a building, where the pressure is {P1} kPa. The pipe goes down {h} m to the ground floor and is there only 1/{k} as large in cross-sectional area. What is the pressure on the ground floor? {WATER} {G}", P2, "kPa",
                  [(P1 + 10 * h, "The water also speeds up in the narrower pipe, which lowers the pressure."), (P1 - 10 * h - dv, "Going down raises the pressure."), (P1 + 10 * h + dv, "Faster water has a lower pressure, so that term is subtracted."), (P1 - dv, "The water also comes down, which raises the pressure."), (P1 + 10 * h - 2 * dv, "The kinetic term is ½ρv²."), (P1 + 10 * h - Fr((k * v - v) ** 2, 2), "Square each speed first, then subtract."), (P1 + 20 * h - dv, "The term for the height is ρgh, with no factor of 2.")],
                  f"Continuity: v₂ = {k}({v}) = {k * v} m/s. Going down {h} m adds {10 * h} kPa. Speeding up takes ½(1,000)({k * v}² − {v}²) = {n_(dv * 1000)} Pa. P = {P1} + {10 * h} − {n_(dv)} = {n_(P2)} kPa.", sub="bernoulli", est=130, pads=False)


COURSE = {"apphysics1": [
    ("motion_1d", one_line, 2), ("motion_1d", moving_frame, 3), ("motion_1d", which_graph, {"easy": 3, "medium": 3, "hard": 3}),
    ("newtons_laws", balance_point, 2), ("newtons_laws", hung_by_ropes, 3), ("newtons_laws", pushed_in_a_row, 2), ("newtons_laws", felt_weight, 2), ("newtons_laws", which_forces, {"easy": 2, "medium": 3, "hard": 3}),
    ("friction_inclines", hold_or_slide, 3),
    ("circular_gravity", speeding_on_a_curve, 2), ("circular_gravity", bank_for_a_speed, 2), ("circular_gravity", moons_of_one_planet, 2),
    ("work_power", whose_kinetic_energy, 3), ("work_power", which_path, 2),
    ("energy_conservation", far_from_the_planet, 3),
    ("impulse_momentum", momentum_graph, 2),
    ("collisions", two_directions, 3), ("collisions", table_of_collisions, 3),
    ("rotational_dynamics", points_on_a_wheel, 2), ("rotational_dynamics", moved_axis, 2),
    ("rotational_energy", torque_angle_graph, 3), ("rotational_energy", slipping_graph, 3), ("rotational_energy", rolling_bars, 3),
    ("angular_momentum_orbits", straight_past, 2), ("angular_momentum_orbits", getting_away, 3),
    ("shm_period", restoring_force, 2), ("shm_energy", which_wave, 2),
    ("pressure_buoyancy", density_from_samples, 2), ("pressure_buoyancy", let_go_under_water, 2),
    ("fluid_flow", pipe_that_climbs, 2)]}
# The subskill of each family, for skills.yaml (scaffold_exams.py).
for _fn, _sub in ((one_line, "vectors_one_dimension"), (moving_frame, "relative_velocity"), (which_graph, "motion_graphs"), (balance_point, "center_of_mass"), (hung_by_ropes, "equilibrium"), (felt_weight, "apparent_weight"), (pushed_in_a_row, "force_concepts"),
                  (which_forces, "force_concepts"), (hold_or_slide, "static_friction"), (speeding_on_a_curve, "circular_motion"), (bank_for_a_speed, "banked_curves"), (moons_of_one_planet, "orbits"), (whose_kinetic_energy, "kinetic_energy"),
                  (which_path, "work"), (far_from_the_planet, "gravitational_potential_energy"), (momentum_graph, "impulse"), (two_directions, "two_dimensional_collisions"), (table_of_collisions, "elastic_collisions"), (points_on_a_wheel, "linear_and_angular"),
                  (moved_axis, "parallel_axis"), (torque_angle_graph, "torque_work"), (slipping_graph, "rolling"), (rolling_bars, "rolling"), (straight_past, "angular_momentum"), (getting_away, "orbits"), (restoring_force, "defining_shm"), (which_wave, "shm_graphs"),
                  (density_from_samples, "density"), (let_go_under_water, "buoyancy"), (pipe_that_climbs, "bernoulli")):
    _fn.sub = _sub


# ------------------------------------------------------------------ single questions, written by hand
def one(name, tier, skill, sub, prompt, right, wrong, why, source=None):
    return {"id": name, "difficulty": tier, "source": source, "questions": [(skill, sub, prompt, right, wrong, why)]}


# Mean distance from Jupiter and period of its four largest moons (docs/fact-checks/v321-apphysics1.md).
JUPITER = _source("Four moons of Jupiter", ["Moon", "r (thousand km)", "T (days)"], [["Io", "422", "1.77"], ["Europa", "671", "3.55"], ["Ganymede", "1,070", "7.16"], ["Callisto", "1,883", "16.7"]])
ONE_LINE, TWO_D = "vectors_one_dimension", "two_dimensional_collisions"

SETS = {"apphysics1": [
    # 1.1 scalars and vectors in one dimension
    one("sign-and-size", "easy", "motion_1d", ONE_LINE, "Cart A moves along the x-axis with a velocity of −8 m/s, and Cart B with a velocity of 3 m/s. Which statement compares them correctly?",
        "Cart A is faster and moves in the opposite direction", [("Cart B is faster, because 3 is greater than −8", "The speed is the size of the velocity, without its sign: 8 m/s against 3 m/s."), ("Cart A is slowing down, because its velocity is negative", "The sign gives the direction. Whether a cart slows down depends on its acceleration."), ("Cart B is faster and moves in the opposite direction", "They do move in opposite directions, but 8 m/s is the greater speed.")],
        "In one dimension the sign of a velocity gives its direction and the number its size. Cart A moves at 8 m/s in the negative direction."),
    one("which-can-be-negative", "medium", "motion_1d", ONE_LINE, "For a runner on a straight track, which pair of quantities can both be negative?",
        "The displacement and the velocity", [("The distance and the displacement", "A distance traveled has no direction and only grows. The displacement can be negative."), ("The speed and the acceleration", "A speed is the size of a velocity, so it is never below zero."), ("The time taken and the velocity", "A time interval has no direction. Only the velocity can be negative.")],
        "Displacement and velocity are vectors. Along a line their direction shows as a sign. Distance, speed and time have size only."),
    one("opposite-changes", "hard", "motion_1d", ONE_LINE, "Two pucks slide along the x-axis. In the same time, the velocity of Puck 1 changes from 2 m/s to 6 m/s, and that of Puck 2 from −6 m/s to −10 m/s. Which statement about the changes in velocity is correct?",
        "They are equal in size and opposite in direction", [("They are equal, because both pucks speed up by 4 m/s", "Both speeds grow by 4 m/s, but one change points in the positive direction and the other in the negative."), ("The change is greater for Puck 2, because it is faster", "The change is the last velocity minus the first: 4 m/s in size for both."), ("Only Puck 1 speeds up, so only its velocity changes", "Puck 2 goes from 6 m/s to 10 m/s in the negative direction, so it speeds up as well.")],
        "Puck 1: 6 − 2 = 4 m/s. Puck 2: −10 − (−6) = −4 m/s. Both speeds grow by 4 m/s, in opposite directions."),
    # 1.4 reference frames
    one("ball-on-a-train", "medium", "motion_1d", "relative_velocity", "A train moves along a straight track at a constant velocity. A passenger drops a ball from rest in the passenger's own hand. Where does the ball land, and what does an observer beside the track see?",
        "Below the hand; the observer sees the ball move forward as it falls", [("Behind the hand; the observer sees the ball fall straight down", "The ball keeps the forward velocity that it had with the train, so it stays under the hand."), ("Below the hand; the observer sees the ball fall straight down", "It lands below the hand, but beside the track its forward velocity shows: the path is a curve."), ("Behind the hand; the observer sees the ball move forward as it falls", "Nothing slows the ball along the track, so it does not fall behind.")],
        "The ball has the forward velocity of the train when it is let go. The passenger sees it fall straight down; from the ground it also moves forward."),
    one("same-acceleration", "hard", "motion_1d", "relative_velocity", "A car speeds up from 10 m/s to 16 m/s in 3 s, measured from the ground. A bus drives past in the same direction at a constant 5 m/s. What are the final velocity and the acceleration of the car as measured from the bus?",
        "11 m/s and 2 m/s²", [("16 m/s and 2 m/s²", "Seen from the bus, 5 m/s of the velocity is missing."), ("11 m/s and 0.33 m/s²", "Both velocities of the car are 5 m/s smaller from the bus, so the change is still 6 m/s."), ("21 m/s and 2 m/s²", "The bus moves the same way as the car, so its velocity is subtracted.")],
        "From the bus the car goes from 5 m/s to 11 m/s. The change is 6 m/s in 3 s, 2 m/s², the same as from the ground. All inertial observers measure the same acceleration."),
    one("whose-speed", "easy", "motion_1d", "relative_velocity", "Two cars drive side by side on a highway, in the same direction, both at 25 m/s. What does the driver of one car measure for the velocity of the other car?",
        "0 m/s", [("25 m/s", "That is its velocity relative to the road."), ("50 m/s", "The velocities would add if the cars drove toward each other."), ("−25 m/s", "That is how the road seems to move past the car.")],
        "Relative to the first car, the second one stays in the same place: 25 − 25 = 0 m/s."),
    # 2.1 systems
    one("inside-or-outside", "medium", "newtons_laws", "systems", "A tow truck pulls a car along a level road with a cable. Take the truck, the cable and the car together as one system. Which force can change the velocity of the center of mass of this system?",
        "The friction of the road on the tires", [("The pull of the cable on the car", "The cable belongs to the system. It pulls back on the truck just as hard, so the two pulls cancel."), ("The pull of the car on the cable", "Both belong to the system, and forces inside a system come in canceling pairs."), ("The push of the engine on the wheels of the truck", "Engine and wheels are both parts of the system. They need the road to push against.")],
        "Only a force from outside can accelerate the center of mass. Of these, only the road is outside the system."),
    one("treat-as-an-object", "easy", "newtons_laws", "systems", "In which of these problems can a bicycle and its rider be treated as one single object?",
        "Finding how far they coast on a level road before they stop", [("Finding the force that the rider's foot exerts on a pedal", "That force acts between two parts of the system, so the parts must be looked at one by one."), ("Finding how fast the wheels turn at a given speed", "The wheels move differently from the rest, so the inside of the system matters."), ("Finding the tension in the chain when the rider speeds up", "The chain is inside the system, and so is the force in it.")],
        "A system can be treated as one object when what happens between its parts does not matter. For coasting, only the total mass and the outside forces count."),
    # 2.2 forces
    one("no-force-on-itself", "medium", "newtons_laws", "force_concepts", "A student sits in a wagon on level ground and pushes hard against its front wall from the inside. The wagon does not move. Why not?",
        "The push on the wall and the push back on the student cancel within the wagon and student", [("The push is smaller than the weight of the wagon and the student", "The weight is vertical. Even a very hard push from the inside would not move the wagon."), ("The push of the wall on the student is greater than the push of the student", "The two pushes are always equal in size."), ("The student's push acts on the ground and not on the wagon", "The push does act on the wagon. An equal push acts on the student, who sits in it.")],
        "A system cannot exert a net force on itself. The two pushes are both inside the system of wagon and student, and they are equal and opposite."),
    # 2.3 Newton's third law
    one("hanging-chain", "easy", "newtons_laws", "force_concepts", "A heavy chain hangs at rest from a hook in the ceiling. Where in the chain is the tension greatest?",
        "At the top, next to the hook", [("At the bottom end", "Nothing hangs below the bottom end, so the tension there is zero."), ("It is the same all along the chain", "That holds for a string of negligible mass. Each link of this chain also holds up the links below it."), ("In the middle", "The middle holds up only the lower half of the chain.")],
        "At each point the tension holds up the part of the chain below that point. At the top that is the whole chain."),
    one("skaters-push-off", "medium", "newtons_laws", "force_concepts", "Two skaters at rest on smooth ice, one of 80 kg and one of 50 kg, push against each other with their hands. How do the forces on them and their accelerations compare during the push?",
        "The forces are equal, and the lighter skater has the greater acceleration", [("The forces are equal, and so are the accelerations", "a = F/m: the same force gives the smaller mass the greater acceleration."), ("The force on the lighter skater is greater, and so is the acceleration", "The two forces are the two sides of one interaction, so they are equal in size."), ("The heavier skater pushes harder, so the lighter one feels no force to push back with", "Neither can push without being pushed back just as hard.")],
        "By Newton's third law the forces are equal and opposite. Each acceleration is force divided by mass, so the 50 kg skater accelerates more."),
    one("falling-stone-pulls", "easy", "newtons_laws", "force_concepts", "Earth pulls a falling 2 kg stone down with a force of 20 N. How large is the force that the stone exerts on Earth?",
        "20 N", [("0 N", "Every force is one side of an interaction. The stone pulls Earth upward."), ("Much less than 20 N", "The two forces are equal. What differs is the effect: Earth's acceleration is far too small to notice."), ("Slightly less than 20 N", "The two forces are equal whether the stone falls or lies on the ground.")],
        "The gravitational forces that the stone and Earth exert on each other are a third-law pair, equal in size and opposite in direction."),
    one("book-in-an-elevator", "hard", "newtons_laws", "force_concepts", "A book lies on the floor of an elevator that is speeding up as it goes up. Which two forces must be equal in size?",
        "The push of the floor on the book and the push of the book on the floor", [("The push of the floor on the book and the weight of the book", "The book accelerates upward, so the push of the floor is the greater one."), ("The weight of the book and the push of the book on the floor", "The book presses on the floor with more than its weight while it speeds up."), ("The upward push of the cable on the elevator and the weight of the elevator", "The elevator accelerates upward too, so the pull of the cable must be greater than the weight.")],
        "A third-law pair is equal in size however the objects move. Forces that act on one object balance only when it does not accelerate."),
    one("tug-of-war", "hard", "newtons_laws", "force_concepts", "Two teams pull on the ends of a light rope, and Team A drags Team B toward itself at a growing speed. What makes Team A win?",
        "The ground pushes on Team A with more friction than on Team B", [("Team A pulls on the rope harder than Team B does", "A light rope pulls just as hard at both ends, whoever wins."), ("Team B pulls on Team A with less force than Team A pulls on Team B", "Through the rope the two teams exert equal forces on each other."), ("Team A has the greater mass, so the rope pulls on it less", "The rope pulls equally hard on both. Mass helps only by letting the shoes grip harder.")],
        "The pull of the rope is the same on both teams. What differs is the friction from the ground, the outside force that accelerates the two teams together."),
    one("pull-on-your-own-boat", "medium", "newtons_laws", "force_concepts", "A fisher sits in a small boat on a calm lake and pulls on a rope. In which case does the boat begin to move?",
        "The other end of the rope is tied to a tree on the shore", [("The other end of the rope is tied to the front of the same boat", "Fisher, rope and boat are then one system, and forces inside a system cannot move it."), ("The other end of the rope is held by a friend in the same boat", "The friend is part of the system. The pulls on the two people cancel."), ("The rope is tied to the front of the boat and is pulled twice as hard", "However hard the pull is, the boat pulls back on the fisher just as hard.")],
        "To move the center of mass of the boat and fisher, a force from outside is needed. The tree, through the rope, supplies it."),
    # 2.4 Newton's first law
    one("one-direction-balanced", "medium", "newtons_laws", "equilibrium", "A puck slides east over smooth ice at a constant velocity. Then a steady wind pushes it toward the north. What happens to its velocity while the wind blows?",
        "The part toward the east stays the same, and a part toward the north grows", [("It turns toward the north at once, and the part toward the east is lost", "No force acts against the eastward motion, so that part of the velocity stays."), ("The part toward the east shrinks while the part toward the north grows", "A force toward the north changes only the northward part of the velocity."), ("It keeps its direction, but the puck speeds up toward the east", "The force has no part toward the east.")],
        "The forces are balanced in the direction east to west and not in the direction north to south. The velocity changes only in the direction of the net force."),
    one("steady-means-balanced", "easy", "newtons_laws", "equilibrium", "A cable lifts a 500 kg load straight up at a constant 2 m/s. How does the tension in the cable compare with the weight of the load?",
        "They are equal, because the velocity does not change", [("The tension is greater, because the load moves up", "A greater tension would make the load go faster and faster. Its velocity is constant."), ("The weight is greater, because the load is so heavy", "Then the load would slow down on its way up."), ("The tension is greater by 1,000 N, the mass times the speed", "Mass times speed is a momentum, not a force. A constant velocity needs no net force.")],
        "A constant velocity means no acceleration, so the net force is zero and the two forces balance."),
    # 2.6 gravitational force and apparent weight
    one("orbit-weightless", "medium", "newtons_laws", "apparent_weight", "Astronauts float inside a space station that circles Earth 400 km above the ground. Why do they appear weightless?",
        "They and the station fall together, so no surface pushes on them", [("Gravity is almost zero at that height", "At 400 km the pull is still about nine tenths as strong as on the ground. Without it the station would not stay in orbit."), ("The pull of Earth is canceled by an outward force of the orbit", "No outward force acts. The pull of Earth is what bends the path into a circle."), ("There is no air in space to press them down", "Weight has nothing to do with air pressure, and the station is full of air.")],
        "Apparent weight is the push of a surface. Gravity is the only force on the astronauts and on the station, and it gives both the same acceleration."),
    one("inertial-or-gravitational", "hard", "newtons_laws", "apparent_weight", "Which experiment measures the inertial mass of a block, and not its gravitational mass?",
        "Pushing it over a smooth table with a known force and measuring its acceleration", [("Hanging it from a spring scale and reading its weight", "That uses the pull of gravity on the block, so it gives the gravitational mass."), ("Balancing it against known masses on a two-pan balance", "The balance compares two pulls of gravity, so it gives the gravitational mass."), ("Letting it fall in a vacuum and timing the fall", "Every object falls alike there, so this does not measure any mass.")],
        "Inertial mass is how strongly an object resists a change in its motion: m = F/a. Experiments find that it is equal to the gravitational mass."),
    one("closed-box-in-space", "hard", "newtons_laws", "apparent_weight", "An astronaut in a closed cabin drops a ball. It speeds up toward the floor at 10 m/s². Which statement describes what the astronaut can conclude?",
        "The cabin may stand on Earth, or it may speed up at 10 m/s² far from any planet", [("The cabin must stand on Earth, because only gravity makes things fall", "If the cabin accelerates upward, its floor comes up to the ball in just the same way."), ("The cabin must be speeding up in space, because the ball does not float", "On the ground the ball would fall in just the same way."), ("The cabin must be moving at a constant velocity far from any planet", "Then the ball would float beside the astronaut.")],
        "By the equivalence principle, no experiment inside the cabin tells a gravitational field from an acceleration of the cabin."),
    one("scale-in-free-fall", "easy", "newtons_laws", "apparent_weight", "On an amusement ride, a seat with a scale on it falls freely with a 600 N rider. What does the scale read during the fall?",
        "0 N", [("600 N", "The scale reads its push on the rider. In free fall it does not have to hold the rider up."), ("More than 600 N", "The rider speeds up downward, which needs less push from below, not more."), ("Less than 600 N, but not zero", "That would fit a slower acceleration. In free fall gravity alone accelerates the rider.")],
        "Rider and scale both fall with acceleration g. Gravity alone gives the rider this acceleration, so the scale does not push at all."),
    # 2.7 friction
    one("friction-moves-things", "medium", "friction_inclines", "static_friction", "A crate stands on the flat bed of a truck. The truck speeds up on a level road, and the crate stays in place on the bed. What is true of the friction force on the crate?",
        "It points forward and gives the crate its acceleration", [("It points backward, because friction always acts against the motion", "Friction acts against sliding between two surfaces. Without it the crate would slide back, so it points forward."), ("It is zero, because the crate does not slide", "Without static friction the crate would be left behind."), ("It points forward and equals the coefficient of static friction times the weight", "That is only the greatest possible value. Friction is as large as the acceleration of the crate requires.")],
        "The only horizontal force on the crate is static friction from the bed. It points forward, with the size ma."),
    one("wide-or-narrow-side", "easy", "friction_inclines", "static_friction", "A brick slides over a table, first on its widest side and then on its narrowest side. The sides are equally rough. How does the friction force compare?",
        "It is the same, because the normal force is the same", [("It is greater on the widest side, because more surface touches", "On the wide side each bit of surface is pressed less hard, and the total comes out the same."), ("It is greater on the narrowest side, because the pressure is higher", "The pressure is higher, but on a smaller area, and the total comes out the same."), ("It is zero on the narrowest side, because so little surface touches", "The normal force is as large as before, so there is friction.")],
        "Kinetic friction is μN. Neither the coefficient nor the normal force depends on how large the area of contact is."),
    # 2.9 circular motion and Kepler's third law
    one("jupiter-line", "hard", "circular_gravity", "orbits", "The table gives the radius r of the orbit and the period T of four moons of Jupiter. Which graph of these data is a straight line through the origin?",
        "T² against r³", [("T against r", "From Io to Callisto r grows by a factor of 4.5 and T by a factor of 9.4, so this graph curves."), ("T² against r²", "That is the same as T against r, and the period grows faster than the radius."), ("T³ against r²", "The powers are switched. The period grows faster than the radius, so T needs the smaller power.")],
        "Gravity supplies the centripetal force: GMm/r² = m(4π²r/T²), so T² = (4π²/GM)r³. The slope gives the mass of Jupiter.", JUPITER),
    one("truck-on-a-bank", "easy", "circular_gravity", "banked_curves", "A car takes a banked curve at just the speed for which no friction is needed. A loaded truck with ten times the mass comes next. At what speed does the truck need no friction on the same curve?",
        "At the same speed, because the mass cancels", [("At a lower speed, because it has more inertia", "The normal force is ten times as great as well, so the mass cancels."), ("At a higher speed, because it presses harder on the road", "It presses harder, but it also needs ten times the force toward the center."), ("At no speed, because its weight pulls it down the bank", "At the right speed the inward part of the normal force is just enough for any mass.")],
        "tan θ = v²/(rg) does not contain the mass."),
    one("cone-swings-faster", "medium", "circular_gravity", "banked_curves", "A ball on a string swings around in a level circle, with the string at an angle to the vertical. The hand speeds the ball up, and it then moves in a higher, wider circle. How have the angle and the tension changed?",
        "The angle and the tension are both greater", [("The angle is greater, and the tension is the same", "The upward part of the tension must still equal the weight. At a greater angle that takes a greater tension."), ("The angle is the same, and the tension is greater", "With the same angle the ball would stay in the same circle."), ("The angle is greater, and the tension is smaller", "More of the tension points inward now, and its upward part must still hold up the ball.")],
        "The upward part of the tension equals the weight: T cos θ = mg. As θ grows, cos θ shrinks, so T must grow. The inward part grows too, as the faster motion needs."),
    # 3.3 potential energy
    one("choose-the-zero", "easy", "energy_conservation", "gravitational_potential_energy", "Two students find the potential energy of a 1 kg ball and Earth. One sets U = 0 at the floor and the other at the table top, 1 m higher. The ball falls from the table to the floor. On what do the two agree?",
        "On the change in U during the fall", [("On the value of U at the start of the fall", "The first gets 10 J and the second 0 J."), ("On the value of U at the end of the fall", "The first gets 0 J and the second −10 J."), ("On nothing, because each has a different zero", "The zero moves both values by the same amount, so their difference does not change.")],
        "Where U is zero is a choice. Only differences in U matter, and both students find that it falls by 10 J."),
    one("two-moons-far-away", "medium", "energy_conservation", "gravitational_potential_energy", "The gravitational potential energy of two stars is taken as zero when they are infinitely far apart. What happens to it as the stars move closer together?",
        "It falls farther and farther below zero", [("It rises above zero as the pull between them grows", "The pull does grow, but it points inward. Moving along with a force lowers the potential energy."), ("It rises toward zero from below", "That happens when the stars move apart."), ("It stays at zero, because the energy of the stars is conserved", "The total energy is conserved. Potential energy turns into kinetic energy as the stars fall together.")],
        "U = −Gm₁m₂/r. As r shrinks, U becomes more negative, and the kinetic energy of the stars grows by the same amount."),
    # 4.3 and 4.4 collisions
    one("harder-glancing-hit", "hard", "collisions", TWO_D, "Puck A slides east and hits Puck B, which is at rest, off center. Afterward A moves partly north and B partly south. The collision is repeated, and this time A leaves with twice the northward momentum. What is true of B this time?",
        "Its southward momentum is twice as large as before", [("Its southward momentum is half as large as before", "The two momenta must cancel in the direction north to south, so they grow together."), ("Its southward momentum is the same as before", "The total is zero in that direction. If one part doubles, the other must double too."), ("Its southward velocity is twice as large only if the pucks have equal masses", "The mass of B does not change, so twice the momentum is twice the velocity, whatever the masses are.")],
        "Before the hit there is no momentum north or south. So afterward the southward momentum of B always equals the northward momentum of A."),
    one("where-the-energy-goes", "medium", "collisions", "elastic_collisions", "Two cars collide and lock together. The kinetic energy afterward is less than before. Where has the rest gone?",
        "Into bent metal, thermal energy and sound", [("Into the momentum of the wreck", "Momentum is another quantity. It is the same before and after, and energy cannot turn into it."), ("Into the potential energy of the two cars", "The road is level, and bent metal does not spring back."), ("Nowhere: in a collision energy is not conserved", "Energy is always conserved. In an inelastic collision only the kinetic energy is not.")],
        "Nonconservative forces do the work of bending the metal. Total energy is conserved, but part of it is no longer kinetic energy."),
    # 5.2, 5.4, 5.5
    one("two-children-on-a-ride", "easy", "rotational_dynamics", "linear_and_angular", "Two children ride on a merry-go-round, one at the rim and one halfway to the center. How do their motions compare?",
        "They have the same angular speed, and the child at the rim has twice the linear speed", [("They have the same linear speed, and the child at the rim has twice the angular speed", "The ride turns as a whole, so both turn through the same angle in the same time."), ("They have the same angular speed and the same linear speed", "In each turn the child at the rim goes around a circle twice as large."), ("The child at the rim has twice the angular speed and twice the linear speed", "The angular speed is the same for every point of a rigid object.")],
        "Every point of a rigid object has the same ω. The linear speed v = rω is proportional to the distance from the axis."),
    one("four-axes", "easy", "rotational_dynamics", "parallel_axis", "A uniform rod can be turned about four parallel axes at right angles to it: at one end, one fourth of the way in, one third of the way in, and in the middle. About which axis is its rotational inertia smallest?",
        "The one in the middle", [("The one at the end", "There most of the mass is far from the axis, and the rotational inertia is the largest of the four."), ("The one a fourth of the way in", "Moving the axis on toward the center of mass still lowers the rotational inertia."), ("The one a third of the way in", "The middle is the center of mass, and no parallel axis can do better.")],
        "By I = I_cm + Md², the rotational inertia is smallest for the axis through the center of mass, where d = 0."),
    one("disk-about-its-rim", "hard", "rotational_dynamics", "parallel_axis", "A uniform disk of mass M and radius R has I = ½MR² about its center. What is its rotational inertia about a parallel axis through a point on its rim?",
        "3MR²/2", [("MR²/2", "Moving the axis away from the center of mass adds Md²."), ("MR²", "That is the added term Md² alone, with d = R."), ("5MR²/2", "The added term is Md² with d = R, not 2MR².")],
        "The new axis is a distance d = R from the center of mass, so I = ½MR² + MR²."),
    one("turning-but-falling", "medium", "torque_equilibrium", "equilibrium", "A spinning stick is thrown into the air. It moves in an arc and turns at a constant rate. Air resistance is negligible. Which statement is correct?",
        "The net force on it is not zero, but the net torque about its center of mass is zero", [("Both the net force and the net torque about its center of mass are zero", "The path is an arc, so the velocity of the center changes: gravity is a net force."), ("The net force on it is zero, but the net torque about its center of mass is not", "Gravity acts on the stick, and a constant rate of turning means that no net torque acts."), ("Neither the net force nor the net torque about its center of mass is zero", "With a net torque it would turn faster or slower. Its rate of turning is constant.")],
        "Gravity acts at the center of mass, so it accelerates the stick but has no torque about that point. An object can be in rotational equilibrium without being in translational equilibrium."),
    one("lever-arm-of-a-pull", "medium", "torque_equilibrium", "torque", "A rope is tied to the end of a wrench and pulls with a fixed force. In which direction must it pull to give the greatest torque about the bolt?",
        "At a right angle to the handle", [("Along the handle, away from the bolt", "The line of the force then runs through the bolt, so the lever arm is zero."), ("At 45° to the handle", "Only a part of the force, about 0.7 of it, turns the wrench."), ("The direction does not matter", "The force acts at the same point, but the lever arm changes with its direction.")],
        "τ = rF sin θ is greatest at θ = 90°, where the lever arm is the full length of the handle."),
    # 6.1 to 6.4
    one("spinning-in-place", "easy", "rotational_energy", "rotational_energy", "A heavy wheel spins fast on a fixed axle. Its center of mass stays in one place. Does the wheel have kinetic energy?",
        "Yes, because the parts of the wheel move even though its center does not", [("No, because kinetic energy is ½mv² and the center of mass has no speed", "That is the translational part only. The rim and the spokes are moving."), ("No, because the velocities on opposite sides of the wheel cancel", "Velocities have directions and can cancel. Kinetic energies have no direction and add."), ("Yes, but only while a torque is turning the wheel", "A torque changes the kinetic energy. The wheel keeps it when the torque is gone.")],
        "Adding up ½mv² for every bit of the wheel gives ½Iω²."),
    one("same-torque-same-angle", "medium", "rotational_energy", "torque_work", "The same constant net torque turns two wheels, each from rest, through the same angle. Wheel 2 has the greater rotational inertia. How do their kinetic energies compare afterward?",
        "They are equal, because the same work is done on both", [("Wheel 1 has more, because it turns faster", "It does turn faster, but it has the smaller rotational inertia. The work done on both is the same."), ("Wheel 2 has more, because it has the greater rotational inertia", "It has more rotational inertia, but it turns more slowly. The work done on both is the same."), ("Wheel 2 has more, because the torque acts on it for a longer time", "The longer time gives it more angular momentum. Work depends on the angle.")],
        "The work of the torque is τθ, the same for both. All of it becomes rotational kinetic energy."),
    one("straight-line-momentum", "medium", "angular_momentum_orbits", "angular_momentum", "A car drives along a straight road at a constant velocity. A tree stands beside the road. What happens to the angular momentum of the car about the tree as it comes closer, passes and drives away?",
        "It stays the same, because its lever arm does not change", [("It is zero, because the car does not turn", "An object that moves past a point has angular momentum about it: mv times the distance of the road from the tree."), ("It grows as the car comes closer and shrinks as the car drives away", "The distance r shrinks, but the angle between r and v grows, and r sin θ stays the same."), ("It shrinks as the car comes closer and grows as the car drives away", "The lever arm is the distance from the tree to the road, and that does not change.")],
        "L = mvr sin θ, and r sin θ is the distance of the tree from the road. No net torque acts on the car, so its angular momentum is constant."),
    one("walking-to-the-center", "medium", "angular_momentum_orbits", "angular_momentum", "A child walks from the rim of a freely turning merry-go-round toward its center. Friction at the axle is negligible. What happens to the angular speed and the angular momentum of the system of child and merry-go-round?",
        "The angular speed grows, and the angular momentum stays the same", [("Both grow", "No outside torque acts, so the angular momentum cannot change."), ("Both stay the same", "The rotational inertia shrinks as the child comes closer to the axis, so ω must grow."), ("The angular speed stays the same, and the angular momentum shrinks", "The angular momentum changes only if something outside exerts a torque.")],
        "L = Iω is constant. As mass moves closer to the axis, I falls and ω rises."),
    # 6.5 rolling and slipping
    one("bowling-ball-slides", "medium", "rotational_energy", "rolling", "A bowling ball is thrown down a lane so that it slides at first without turning. What does friction do to it while it slides?",
        "It slows the ball down and makes it turn faster", [("It speeds the ball up and makes it turn faster", "Friction points against the sliding, backward, so the center of the ball slows."), ("It slows the ball down and has no effect on its turning", "Friction acts at the bottom of the ball, away from the center, so it exerts a torque."), ("It has no effect, because the ball rolls freely", "The ball does not roll yet. It slides, and kinetic friction acts.")],
        "Kinetic friction points backward at the point of contact. It reduces the linear speed, and its torque about the center increases the angular speed until the ball rolls without slipping."),
    one("spinning-wheel-set-down", "hard", "rotational_energy", "rolling", "A wheel spins in place in the air. It is lowered onto a level floor and let go, and at first it slips. What happens to its linear speed, its angular speed and its mechanical energy while it slips?",
        "Its linear speed grows, its angular speed falls, and mechanical energy is lost", [("Its linear speed grows, its angular speed falls, and no mechanical energy is lost", "While the surfaces slide over each other, kinetic friction turns mechanical energy into thermal energy."), ("Its linear speed and its angular speed both grow, and mechanical energy is lost", "The torque of friction acts against the spin, so the angular speed falls."), ("Its linear speed stays at zero, its angular speed falls, and mechanical energy is lost", "Friction from the floor is a net force on the wheel, so its center speeds up.")],
        "At the bottom the rim slides backward over the floor, so friction on the wheel points forward. It speeds up the center, slows the spin and takes energy until the wheel rolls without slipping."),
    one("friction-without-loss", "medium", "rotational_energy", "rolling", "A ball rolls down a ramp without slipping. Static friction acts on it all the way. How much mechanical energy does this friction turn into thermal energy?",
        "None, because the point of contact does not slide", [("The friction force times the length of the ramp", "That holds for a block that slides. The point of the ball that touches the ramp is at rest at each moment."), ("Half of the friction force times the length of the ramp", "The ball does not slide at all, so no part of that work is lost."), ("All of the energy that the ball has in its turning", "The turning energy is still mechanical energy.")],
        "In ideal rolling, the surfaces do not slide over each other, so friction dissipates no energy. It only turns some of the energy into rotation."),
    one("up-a-smooth-hill", "hard", "rotational_energy", "rolling", "A ball rolls without slipping along a level floor and comes to a hill that has no friction at all. What does it do on the way up?",
        "It rises and slows, but keeps turning at the same rate", [("It rises and slows, and turns more and more slowly", "Slowing the spin takes a torque about the center, and without friction there is none."), ("It rises as high as it would if it rolled up a rough hill", "On a rough hill the energy of the turning also goes into height. Here it stays in the turning."), ("It stops turning at once and slides up the hill", "Nothing acts to stop the turning.")],
        "Without friction no torque acts about the center, so ω stays the same. Only the translational kinetic energy becomes potential energy, and the ball no longer rolls without slipping."),
    one("when-slipping-stops", "medium", "rotational_energy", "rolling", "A ball of radius R slides and turns on a level floor. Its center moves at speed v, and its angular speed is ω. How can one tell that it no longer slips?",
        "v is equal to Rω", [("v is greater than Rω", "Then the bottom of the ball still slides forward over the floor."), ("v is less than Rω", "Then the bottom of the ball slides backward: it spins too fast for its speed."), ("v is equal to ω", "One is in meters per second and the other in radians per second. The radius ties them together.")],
        "At the bottom, the turning carries the surface of the ball backward at Rω, and the center carries it forward at v. When the two are equal, the point of contact is at rest."),
    one("car-skids", "easy", "rotational_energy", "rolling", "A driver brakes so hard that the wheels of the car lock and slide over the road without turning. How is this different from braking with wheels that keep rolling without slipping?",
        "The tires slide, so friction between tire and road turns energy into heat there", [("The tires slide, so there is no longer any friction force on them", "Kinetic friction acts on the sliding tires. It is what stops the car."), ("The car keeps its kinetic energy, because the wheels no longer turn", "The car slows down, so it loses kinetic energy."), ("The linear speed of the car is still the radius times the angular speed of the wheels", "The locked wheels have no angular speed, while the car still moves.")],
        "When a wheel slips, its linear and angular speeds are no longer tied together, and kinetic friction at the road takes energy out of the system."),
    # 6.6 satellites
    one("what-stays-in-an-ellipse", "easy", "angular_momentum_orbits", "orbits", "A satellite moves around a planet in an ellipse. Gravity is the only force on it. Which quantities stay the same all the way around?",
        "Its angular momentum and the total mechanical energy", [("Its kinetic energy and its potential energy", "The satellite is faster when it is closer. The two energies change, and only their sum stays the same."), ("Its speed and the size of the force on it", "Both change with the distance from the planet."), ("Its linear momentum and its kinetic energy", "The direction and the size of its velocity change all the time.")],
        "Gravity points toward the planet, so it exerts no torque about it: L is constant. Gravity is conservative, so K + U is constant."),
    one("sign-of-the-total", "medium", "angular_momentum_orbits", "orbits", "The potential energy of a probe and a planet is taken as zero at an infinite distance. At one moment the kinetic energy of the probe is 30 GJ and the potential energy is −40 GJ. Its engine is off. What will the probe do?",
        "It will stay near the planet, because its total energy is below zero", [("It will escape, because its kinetic energy is above zero", "To get infinitely far away, it would have to gain 40 GJ of potential energy, and it has only 30 GJ to give."), ("It will stay near the planet, because its potential energy is below zero", "The potential energy is below zero for every probe, even for one that escapes. The total decides."), ("It will escape, because the energies do not cancel", "They would have to add up to zero or more.")],
        "The total energy is 30 − 40 = −10 GJ. A probe can get away only if the total is zero or more."),
    one("heavier-probe-escapes", "easy", "angular_momentum_orbits", "orbits", "The escape speed from the surface of a planet is 6 km/s for a 100 kg probe. What is it for a 400 kg probe?",
        "6 km/s", [("3 km/s", "The mass of the probe cancels: both its kinetic energy and its potential energy are proportional to it."), ("12 km/s", "The heavier probe needs four times the energy, but it has that energy at the same speed."), ("24 km/s", "Escape speed does not depend on the mass of the probe.")],
        "½mv² = GMm/r gives v = √(2GM/r). The mass m of the probe cancels."),
    # 7.1 simple harmonic motion
    one("bouncing-ball", "medium", "shm_period", "defining_shm", "A ball bounces up and down on a hard floor and always comes back to the same height. Why is this not simple harmonic motion?",
        "Between bounces the net force on the ball does not depend on its position", [("It does not repeat itself", "The motion is periodic. But not every periodic motion is simple harmonic."), ("The ball moves up and down and not from side to side", "A block on a vertical spring moves up and down in simple harmonic motion."), ("The ball has no kinetic energy at the top of its path", "A simple harmonic oscillator has none at its turning points either.")],
        "Simple harmonic motion needs a restoring force proportional to the displacement from equilibrium. In the air, the force on the ball is mg at every height."),
    one("why-small-swings", "hard", "shm_period", "defining_shm", "A pendulum moves in simple harmonic motion only as long as its swings are small. Why?",
        "Only for small angles is the restoring torque proportional to the angle", [("Only for small angles does the string keep its length", "The string is just as long at every angle."), ("At large angles gravity no longer pulls the ball back toward the lowest point", "Gravity pulls it back at every angle, and at larger angles with a greater torque."), ("Only for small angles is the mechanical energy conserved", "Without air resistance it is conserved at every angle.")],
        "The restoring torque is mgL sin θ. For small angles sin θ is nearly equal to θ in radians, so the torque is proportional to the displacement."),
    one("find-the-equilibrium", "easy", "shm_period", "defining_shm", "A block hangs from a spring and moves up and down. Where is its equilibrium position?",
        "Where the pull of the spring is equal to the weight", [("Where the block is at rest for an instant", "At those points, the highest and the lowest, the net force is greatest."), ("Where the spring has its relaxed length", "There the spring does not pull at all, and the weight is a net force."), ("At the lowest point of the motion", "There the spring pulls with more than the weight.")],
        "An equilibrium position is a place where the net force is zero. The block moves through it with its greatest speed."),
    # 8.1 fluids and density
    one("solid-liquid-gas", "easy", "pressure_buoyancy", "density", "A gas is much easier to compress than a liquid. What explains this?",
        "The molecules of a gas are far apart, while those of a liquid are close together", [("The molecules of a gas are softer than those of a liquid", "The molecules are not what gets smaller. The space between them does."), ("The molecules of a gas attract each other more strongly", "In a gas the forces between the molecules are weak. They matter much more in a liquid."), ("A gas has no mass, while a liquid has", "A gas has mass. Air at room temperature has more than 1 kg in each cubic meter.")],
        "How a substance behaves comes from how its atoms or molecules interact. In a liquid they nearly touch, so there is hardly any space to take away."),
    one("ideal-fluid", "medium", "pressure_buoyancy", "density", "Water in a pipe is often treated as an ideal fluid. Which two things does this model leave out?",
        "Changes in its density and friction within the water", [("Its mass and its weight", "An ideal fluid has mass and weight. Its pressure grows with depth because of them."), ("Changes in its pressure and in its speed", "These are just what the model is used to find."), ("Its volume and its shape", "The volume of an ideal fluid is fixed, and it takes the shape of its container like any fluid.")],
        "An ideal fluid is incompressible, so its density does not change, and it has no viscosity, so no energy is lost to friction within it."),
    one("cut-in-half", "easy", "pressure_buoyancy", "density", "A uniform block of plastic floats in water. It is sawed into two unequal pieces. What do the pieces do in the water?",
        "Both float, with the same fraction under water as the whole block", [("The larger piece sinks, and the smaller one floats", "The larger piece is heavier, but it also pushes aside more water. Its density has not changed."), ("Both float, with a smaller fraction of the smaller piece under water", "The fraction under water depends only on the density, and both pieces have the same."), ("Both sink, because the block has lost its shape", "The shape does not matter for a solid block. The density does.")],
        "Density is mass over volume, and it is the same for every piece of a uniform material. The fraction under water is ρ(block)/ρ(water)."),
    # 8.2 to 8.4
    one("straw", "medium", "pressure_buoyancy", "pressure", "A person drinks water through a straw. What pushes the water up the straw?",
        "The air pressure on the water in the glass, which is greater than the pressure in the mouth", [("The low pressure in the mouth, which pulls the water up", "A low pressure does not pull. The greater pressure on the other side pushes."), ("The buoyant force on the water in the straw", "That would hold the water at the level in the glass, not raise it above."), ("The difference in density between the water in the straw and in the glass", "It is the same water with the same density.")],
        "A fluid flows because of a difference in pressure. Lowering the pressure in the mouth lets the pressure of the air on the glass push the water up."),
    one("sinking-stone", "hard", "pressure_buoyancy", "buoyancy", "A stone sinks through deep water. After a moment it falls at a constant speed. How large is the drag force of the water on it then?",
        "Equal to its weight minus the buoyant force", [("Equal to its weight", "The buoyant force also points up and carries a part of the weight."), ("Equal to the buoyant force", "Both point up. Together they balance the weight, but they need not be equal."), ("Zero, because its speed is constant", "A constant speed means that the forces balance, not that one of them is missing.")],
        "At a constant velocity the net force is zero. Up: buoyant force and drag. Down: the weight. So drag = weight − buoyant force."),
    one("hose-pointed-up", "medium", "fluid_flow", "continuity", "Water leaves a hose that points straight up. A camera shows that the stream gets wider as it rises. Air resistance is negligible. Why does it?",
        "The water slows as it rises, so the same flow needs a larger area", [("The water speeds up as it rises, so it spreads out", "Gravity slows the water on its way up."), ("The pressure in the stream grows as it rises, and pushes it apart", "The stream is open to the air, so its pressure is that of the air all the way."), ("The volume of the water grows as it rises", "Water hardly changes its volume. The same volume passes each height every second.")],
        "The same volume must pass each height every second, Av = constant. As gravity lowers v, the area A grows. In a falling stream it is the other way around."),
]}

SCREENS = {
    "motion_1d": [("Signs, and who is measuring", "Along a line, a sign shows a direction: −8 m/s is faster than 3 m/s and points the other way. A velocity also depends on the observer. Subtract the velocity of the observer from the velocity of the object, signs included.",
                   ["Displacement: add the moves with their signs. Distance: add their lengths.", "Car at 25 m/s east, seen from a car at 20 m/s west: 25 − (−20) = 45 m/s.", "Observers that move at different constant velocities measure the same acceleration."])],
    "newtons_laws": [("Forces between, balanced, felt", "The two forces of a third-law pair act on two different objects and are always equal. Two forces on one object are equal only if the object does not accelerate. The weight you feel is the push of the floor, N = m(g + a) with up positive.",
                      ["Forces inside a system cannot move its center of mass.", "Ropes at an angle: only T sin θ holds the load up. Balance each direction by itself.", "Falling freely, a person has weight but feels none.", "Center of mass in a plane: work out x and y separately."])],
    "friction_inclines": [("How large is static friction?", "Static friction is as large as it needs to be to prevent sliding, up to a limit of μₛN. First compare the push with the limit. Below it, friction equals the push. Above it, the object slides and friction drops to μₖN.",
                           ["Push 30 N, limit 50 N: friction is 30 N, not 50 N.", "Push 60 N, limit 50 N: it slides, and friction is μₖN.", "Friction can point forward: it moves a crate along with a truck that speeds up."])],
    "circular_gravity": [("Speeding up on a curve", "On a curve the acceleration has two parts at a right angle. Toward the center: v²/r, because the direction changes. Along the motion: the rate at which the speed changes. Combine them by the Pythagorean theorem.",
                          ["Speeding up: the second part points forward. Slowing: backward.", "Bank with no friction: tan θ = v²/(rg). The mass cancels.", "Moons of one planet: T²/r³ is the same for all of them."])],
    "work_power": [("Does the path matter?", "The work of gravity depends only on the change in height. Friction takes energy along the whole path, so a longer path costs more, and a round trip costs twice.",
                    ["Up a ramp or straight up: gravity does −mgh.", "Out and back over a rough floor: gravity 0, friction −2fd.", "Kinetic energy depends on the observer: use the speed relative to that observer."])],
    "energy_conservation": [("Potential energy far from a planet", "mgh works only near the ground. In general U = −Gm₁m₂/r, with zero at an infinite distance. Closer means farther below zero. Moving out, U rises toward zero.",
                             ["Twice the distance: U is half as far below zero.", "Only changes in U matter, so the zero is yours to choose.", "Three objects: add −Gm₁m₂/r for each of the three pairs."])],
    "impulse_momentum": [("Momentum against time", "On a graph of momentum against time, the slope is the net force. A level part means no net force, however large the momentum is. The average net force is the whole change in momentum over the whole time.",
                          ["From 2 to 8 kg·m/s in 3 s: the net force is 2 N.", "Force–time graph: area gives Δp. Momentum–time graph: slope gives F."])],
    "collisions": [("Two directions, and elastic or not", "Momentum is conserved in each direction by itself. Write one equation for x and one for y, and use sines and cosines for slanted velocities. To tell whether a collision is elastic, compare the total kinetic energy before and after.",
                    ["Nothing moved north at first: afterward north and south parts cancel.", "Stuck together: perfectly inelastic, one common velocity.", "Same total K before and after: elastic. Less: inelastic."])],
    "rotational_dynamics": [("Points on a wheel, and moving the axis", "All points of a rigid object share ω and α. A point at distance r from the axis has s = rθ, v = rω and tangential acceleration rα. An axis through the center of mass gives the least rotational inertia. A parallel axis a distance d away adds Md².",
                             ["Belt or touching rims: r₁ω₁ = r₂ω₂.", "I = I_cm + Md². From one outside axis to another, go through the center of mass."])],
    "rotational_energy": [("Slipping, and torque against angle", "When a ball rolls without slipping, v = Rω and friction takes no energy. When it slips, v and Rω differ, and kinetic friction takes energy until they agree. The area under a graph of torque against angle is work.",
                           ["Thrown without spin: friction slows the ball and makes it turn.", "Spinning in place, then set down: friction speeds it up and slows the spin.", "Work of a torque from rest: area = ½Iω²."])],
    "angular_momentum_orbits": [("Passing a point, and getting away", "Something that moves in a straight line has angular momentum about a point beside its path: L = mvr sin θ, or mv times the distance of the path from the point. A satellite gets away for good when K + U reaches zero: v = √(2GM/r).",
                                 ["Escape speed is √2 times the speed of a circular orbit there. The mass of the satellite does not matter.", "Total below zero: it stays. Zero or more: it escapes.", "Leaving faster than needed: v far away = √(v² − v_esc²)."])],
    "shm_period": [("What makes it simple harmonic?", "The net force must point back toward the equilibrium position and grow in proportion to the displacement, F = −kx. At equilibrium the net force is zero. For a block on a hanging spring that is where the spring's pull equals the weight.",
                    ["Twice as far out: twice the force, the other way from the displacement.", "A bouncing ball repeats, but its force is constant: not SHM.", "A pendulum only for small angles, where sin θ is nearly θ."])],
    "pressure_buoyancy": [("Density, and what happens when you let go", "Density is mass over volume, the slope of a graph of mass against volume. For a mixture or a hollow object, find the total mass and the total volume first. Let go under water, an object has a net force of buoyant force minus weight.",
                           ["Net force ÷ the object's mass gives its acceleration.", "Floating in two liquids: percent under × density is the same in both.", "An ideal fluid cannot be compressed and has no friction inside."])],
    "fluid_flow": [("A pipe that climbs", "In a pipe of constant width the speed cannot change, so only the height counts: the pressure falls by ρgh, 10 kPa for each meter of water. If the pipe also narrows, take off the change in ½ρv² as well.",
                    ["Up and narrower: both lower the pressure.", "Down and narrower: the height raises it, the speed lowers it.", "A stream in open air: its pressure is that of the air."])],
}
