"""Question families for AP Physics 1 (algebra-based mechanics and fluids).

Skills follow the topics within each course unit. Every family is ``fn(rng, difficulty) -> body`` and
mixes calculation with the qualitative reasoning the exam leans on. Numbers
are chosen so answers come out clean with g = 10 m/s², which each prompt
states when it matters.
"""
from __future__ import annotations

import functools
import re

from .ap_core import Item, authored, dec, num, sig, table, table_of, text
from .util import term

G = 10
USE_G = "Use g = 10 m/s²."
THINGS = ["cart", "crate", "block", "sled", "box"]
INCLINE = {30: (0.5, 0.87), 37: (0.6, 0.8), 53: (0.8, 0.6)}  # angle: (sin, cos)


def _u(unit):
    """Format a quantity with its unit: 12 m/s, −2.5 m/s², 0.4π s."""
    def fmt(v):
        if isinstance(v, str):
            return v
        v = float(v)
        # three significant figures, or four when that is the exact value (61.25)
        r = sig(v, 4) if sig(v, 4) == sig(v, 7) else sig(v, 3)
        s = dec(r if abs(v) < 100 else round(v, 2 if round(v, 2) == sig(v, 7) else 1), 5).replace("-", "−")
        return f"{s}{'' if unit == '%' else ' '}{unit}".strip()
    return fmt


# What a wrong answer that is the right one times a plain factor says about the slip.
_SLIPS = {2: "That is twice the answer. Look for a factor of ½ left out, or a 2 used twice.",
          0.5: "That is half of the answer. Look for a factor of ½ too many.",
          4: "That is four times the answer. Look for a 2 that was squared, or a square that was left out.",
          0.25: "That is one fourth of the answer. Look for a 2 that was squared, or a factor of ½ used twice.",
          10: "That is ten times the answer. Check the decimal point, and whether g was used once too often.",
          0.1: "That is one tenth of the answer. Check the decimal point, and whether g was left out.",
          3: "That is three times the answer. Put the numbers into the equation again, one at a time."}


def q(rng, prompt, val, unit, wrong, **kw):
    """Numeric multiple choice with a unit on every option.

    When computed distractors collide, the spares are scaled copies of the
    answer (a slipped factor of 2 or 10), never the small ± offsets the shared
    padder uses, which can turn a time or a mass negative.
    """
    spare = [(val * k, _SLIPS[k]) for k in (2, 0.5, 4, 0.25, 10, 0.1, 3)]
    if not val:
        spare = [(k, "The terms cancel exactly here: nothing is left over.") for k in (1, 2, 5, 10)]
    # Answers are chosen to come out round, and a wrong formula usually does not,
    # so "pick the tidy number" would work too often. When every wrong answer
    # that would be shown is longer than the right one, usually trade the
    # longest for a slipped-factor value that is just as tidy.
    f = _u(unit)
    shown = []
    for v, why in wrong:
        if f(v) != f(val) and f(v) not in {f(x) for x, _ in shown}:
            shown.append((v, why))
    shown = shown[:3]
    if len(shown) == 3 and all(len(f(v)) > len(f(val)) for v, _ in shown) and rng.random() < 0.7:
        tidy = [s for s in spare if len(f(s[0])) <= len(f(val)) and f(s[0]) != f(val)
                and f(s[0]) not in {f(v) for v, _ in shown}]
        if tidy:
            longest = max(shown, key=lambda t: len(f(t[0])))
            wrong = [t for t in shown if t is not longest] + [tidy[0]] + [longest]
    return num(rng, prompt, val, list(wrong) + spare, fmt=_u(unit), **kw)


def _times(k):
    """A factor phrase: 4 -> 'four times as large'."""
    words = {2: "twice", 3: "three times", 4: "four times", 8: "eight times", 9: "nine times",
             16: "sixteen times", 27: "twenty-seven times"}
    return f"{words[k]} as large"


# --------------------------------------------------------------------------- Unit 1: Kinematics

# What moves, its first speeds (m/s), its accelerations (m/s²) and the times (s): the final speed stays one it can reach.
_MOVERS = [("car", (0, 5, 8, 10, 12), (2, 3, 4), (2, 3, 4)), ("cyclist", (0, 2, 3, 4), (1, 2), (2, 3)), ("train", (0, 5, 10, 15), (1,), (4, 6, 8, 10)),
           ("cart", (0, 1, 2, 3), (1, 2, 3), (2, 3, 4)), ("motorcycle", (0, 6, 9), (3, 4, 5), (2, 3)), ("speedboat", (2, 4, 6), (2, 3), (2, 3, 4)),
           ("runner", (0, 1, 2), (2, 3), (1, 2))]


def kn_accel(rng, d):
    """Constant-acceleration equations."""
    thing, starts, rates, times = rng.choice(_MOVERS)
    v0, a, t = rng.choice(starts), rng.choice(rates), rng.choice(times)
    lead = f"A {thing} starts from rest and" if not v0 else f"A {thing} moving at {v0} m/s"
    if d == "easy":
        v = v0 + a * t
        return q(rng, f"{lead} accelerates uniformly at {a} m/s² for {t} s. What is its "
                      f"final speed?", v, "m/s",
                 [(a * t, "That is only the change in speed."), (v0 * t + a, "Use v = v₀ + at."),
                  (v0 + a, "Multiply the acceleration by the time.")],
                 sub="constant_acceleration", tags=["kinematics"],
                 why=f"v = v₀ + at = {v0} + ({a})({t}) = {v} m/s.")
    if d == "medium":
        dx = v0 * t + a * t * t / 2
        return q(rng, f"{lead} accelerates uniformly at {a} m/s² for {t} s. How far does "
                      f"it travel during this time?", dx, "m",
                 [(v0 * t, "That ignores the distance gained by speeding up."),
                  (v0 * t + a * t * t, "The second term is ½at², not at²."),
                  ((v0 + a * t) * t, "That uses the final speed for the whole interval.")],
                 sub="constant_acceleration", tags=["kinematics", "displacement"],
                 why=f"Δx = v₀t + ½at² = ({v0})({t}) + ½({a})({t})² = {dec(dx)} m.")
    thing, a, ks = rng.choice([("car", 4, (3, 4, 5, 6)), ("car", 5, (2, 3, 4, 5, 6)), ("cyclist", 2, (2, 3, 4, 5)), ("motorcycle", 4, (4, 5, 6)),
                               ("train", 1, (10, 12, 16, 20)), ("cart", 1, (2, 3, 4)), ("truck", 3, (4, 5, 6, 8)), ("bus", 2, (5, 6, 8))])
    k = rng.choice(ks)
    v = a * k  # stopping distance v²/(2a) = a k² / 2
    dist = a * k * k / 2
    return q(rng, f"A {thing} traveling at {v} m/s brakes with a constant deceleration of {a} m/s². How far "
                  f"does it travel before stopping?", dist, "m",
             [(v * k, "That is speed × time; the average speed while braking is half the initial speed."),
              (v * v / a, "Use v² = v₀² + 2aΔx, which has a factor of 2."),
              (v / a, "That is the stopping time, not the distance.")],
             sub="constant_acceleration", tags=["kinematics", "braking"],
             why=f"0 = v₀² − 2aΔx, so Δx = v₀²/(2a) = {v}²/(2·{a}) = {dec(dist)} m.")


def kn_freefall(rng, d):
    """Free fall with g = 10 m/s²."""
    if d == "easy":
        t = rng.randint(1, 5)
        if rng.random() < 0.5:
            return q(rng, f"A stone is dropped from rest. Ignoring air resistance, what is its speed after "
                          f"{t} s? {USE_G}", G * t, "m/s",
                     [(5 * t * t, "That is the distance fallen."), (G, "The speed grows by 10 m/s every second."),
                      (5 * t, "v = gt, not ½gt.")],
                     sub="free_fall", tags=["kinematics", "free_fall"], why=f"v = gt = (10)({t}) = {G * t} m/s.")
        return q(rng, f"A stone is dropped from rest. Ignoring air resistance, how far does it fall in {t} s? "
                      f"{USE_G}", 5 * t * t, "m",
                 [(G * t, "That is its speed after that time."), (G * t * t, "Δy = ½gt², with the factor of ½."),
                  (5 * t, "The time is squared.")],
                 sub="free_fall", tags=["kinematics", "free_fall"],
                 why=f"Δy = ½gt² = ½(10)({t})² = {5 * t * t} m.")
    v0 = 10 * rng.randint(1, 4)
    if d == "medium":
        if rng.random() < 0.5:
            h = v0 * v0 // 20
            return q(rng, f"A ball is thrown straight up at {v0} m/s. Ignoring air resistance, what maximum "
                          f"height does it reach above its launch point? {USE_G}", h, "m",
                     [(v0 * v0 // 10, "Use v² = v₀² − 2gΔy; do not drop the 2."), (v0 // 10, "That is the time to the top."),
                      (v0, "Height is not numerically the launch speed.")],
                     sub="free_fall", tags=["kinematics", "free_fall"],
                     why=f"At the top v = 0, so Δy = v₀²/(2g) = {v0}²/20 = {h} m.")
        return q(rng, f"A ball is thrown straight up at {v0} m/s and caught at the same height. Ignoring air "
                      f"resistance, how long is it in the air? {USE_G}", v0 // 5, "s",
                 [(v0 // 10, "That is only the time to reach the top."), (v0 * v0 // 20, "That is the maximum height."),
                  (v0 // 5 + 2, "The trip up and the trip down each take v₀/g.")],
                 sub="free_fall", tags=["kinematics", "free_fall"],
                 why=f"Time up = v₀/g = {v0 // 10} s, and the trip down takes the same time: {v0 // 5} s.")
    total = v0 // 5 + rng.randint(1, 3)  # 5T² − v0·T = h, later than the return to launch height
    h = 5 * total * total - v0 * total
    return q(rng, f"A ball is thrown straight up at {v0} m/s from the edge of a cliff {h} m above the ground. "
                  f"Ignoring air resistance, how long after the throw does it hit the ground? {USE_G}", total, "s",
             [(v0 // 5, "That is when it passes the launch height on the way down."),
              (total - v0 // 10, "That leaves out the time spent rising."),
              (total + v0 // 10, "Solve −h = v₀t − ½gt² for t.")],
             sub="free_fall", tags=["kinematics", "free_fall"],
             why=f"Taking up as positive, −{h} = {v0}t − 5t². Then 5t² − {v0}t − {h} = 0, whose positive root is "
                 f"t = {total} s.")


def kn_projectile(rng, d):
    """Projectiles: independent horizontal and vertical motion."""
    t = rng.randint(1, 4)
    h, vx = 5 * t * t, rng.randint(3, 15)
    if d == "easy":
        t, h, place, lands = rng.choice([(0.3, 0.45, "a low shelf", "floor"), (0.4, 0.8, "a table", "floor"), (0.5, 1.25, "a counter", "floor"),
                                         (0.6, 1.8, "a stage", "floor"), (1, 5, "a flat roof", "ground"), (2, 20, "a flat roof", "ground"), (3, 45, "a tall building", "ground")])
        vx = rng.randint(2, 4) if t < 1 else rng.randint(3, 12)
        return q(rng, f"A ball rolls off the edge of {place} {h} m high at {vx} m/s. Ignoring air resistance, "
                      f"how long does it take to reach the {lands}? {USE_G}", t, "s",
                 [(h / vx, "The horizontal speed does not affect the fall time."), (h / G, "Use h = ½gt²."),
                  (t * 2, "It starts with no vertical velocity, so h = ½gt².")],
                 sub="projectile", tags=["kinematics", "projectile"],
                 why=f"Vertically the ball starts from rest: {h} = ½(10)t², so t = {t} s. The horizontal speed "
                     f"plays no part.")
    if d == "medium":
        return q(rng, f"A ball is thrown horizontally at {vx} m/s from a cliff {h} m high. Ignoring air "
                      f"resistance, how far from the base of the cliff does it land? {USE_G}", vx * t, "m",
                 [(h, "That is the height, not the horizontal distance."),
                  (vx * t * t, "Horizontal distance is vₓt with the fall time t."),
                  (vx * h / G, "Find the fall time from h = ½gt² first.")],
                 sub="projectile", tags=["kinematics", "projectile"],
                 why=f"Fall time: {h} = 5t² gives t = {t} s. Horizontal distance = vₓt = ({vx})({t}) = {vx * t} m.")
    vy = 10 * rng.randint(1, 3)
    kind = rng.choice(["range", "top", "height"])
    stem = (f"A ball is kicked from level ground with a horizontal velocity component of {vx} m/s and a "
            f"vertical component of {vy} m/s. Ignoring air resistance, ")
    if kind == "range":
        r = vx * vy // 5
        return q(rng, stem + f"how far away does it land? {USE_G}", r, "m",
                 [(vx * vy // 10, "That uses only the time to the top."), (vy * vy // 20, "That is the maximum height."),
                  (vx * vy, "Time of flight is 2v_y/g.")],
                 sub="projectile", tags=["kinematics", "projectile"],
                 why=f"Time of flight = 2v_y/g = {vy // 5} s, so the range is ({vx})({vy // 5}) = {r} m.")
    if kind == "top":
        return q(rng, stem + "what is its speed at the top of its path?", vx, "m/s",
                 [(0, "Only the vertical component is zero at the top."), (vy, "The vertical component is zero there."),
                  (vx + vy, "Components are not added like this, and v_y is zero at the top.")],
                 sub="projectile", tags=["kinematics", "projectile"],
                 why=f"At the top the vertical component is zero while the horizontal component is unchanged: "
                     f"{vx} m/s.")
    return q(rng, stem + f"what maximum height does it reach? {USE_G}", vy * vy // 20, "m",
             [(vy * vy // 10, "v_y² = 2gh has a factor of 2."), (vx * vy // 10, "The horizontal component does not affect the height."),
              (vy // 10, "That is the time to the top.")],
             sub="projectile", tags=["kinematics", "projectile"],
             why=f"h = v_y²/(2g) = {vy}²/20 = {vy * vy // 20} m.")


def _table_there_and_back(rng):
    """Displacement from a velocity table, with a part of the trip in the other direction."""
    dt = rng.choice([1, 2, 4])
    for _ in range(200):
        vs = [rng.choice([0, 2, 4, 6, 8])]
        for _ in range(4):
            vs.append(vs[-1] + rng.choice([-4, -2, 2, 4]))
        pairs = list(zip(vs, vs[1:]))
        if min(vs) < 0 < max(vs) and all(-8 <= v <= 8 for v in vs) and all(a * b >= 0 for a, b in pairs):
            break
    parts = [(a + b) * dt / 2 for a, b in pairs]
    disp, dist = sum(parts), sum(abs(p) for p in parts)
    sign = lambda v: str(v).replace("-", "−")
    stim = table("Velocity of a cart along a straight track", ["Time (s)", "Velocity (m/s)"], [[str(i * dt), sign(v)] for i, v in enumerate(vs)])
    wrong = [(dist, "That is the distance traveled. Where the velocity is negative the cart comes back, and that part is subtracted."),
             (sum(p for p in parts if p > 0), "That stops where the cart turns round. Include the part with negative velocity."),
             (vs[-1] * 4 * dt, "That uses the last velocity for the whole time."),
             (sum(vs) * dt, "Each interval counts with the average of its two velocities, not with one reading per row."),
             (-disp, "Take the sign from the velocities: positive ones carry the cart forward.")]
    return q(rng, "The table shows a cart's velocity. Between one reading and the next the velocity changes at a constant rate. "
                  f"What is the cart's displacement from t = 0 to t = {4 * dt} s?", disp, "m", wrong,
             stim=stim, sub="motion_graphs", tags=["kinematics", "data"], qtype="data_interpretation", est=110,
             why="In each interval the displacement is the average of the two velocities times the time: "
                 + ", ".join(sign(dec(p)) for p in parts) + f" m. With their signs they add up to {sign(dec(disp))} m.")


def kn_graphs(rng, d):
    """Reading motion data: slopes and areas."""
    v0, a = rng.randint(0, 6), rng.choice([-3, -2, 2, 3, 4, 5])
    if a < 0:
        v0 = rng.randint(14, 20)
    times = [0, 1, 2, 3, 4]
    stim = table("Velocity of a cart moving along a straight track", ["Time (s)", "Velocity (m/s)"],
                 [[str(t), str(v0 + a * t).replace("-", "−")] for t in times])
    if d == "easy" and rng.random() < 0.7:
        return q(rng, "The table shows a cart's velocity at one-second intervals. What is the cart's "
                      "acceleration?", a, "m/s²",
                 [(v0 + 4 * a, "That is the final velocity."), (-a, "Check whether the velocity rises or falls."),
                  (4 * a, "That is the total change in velocity over 4 s.")],
                 stim=stim, sub="motion_graphs", tags=["kinematics", "data"], qtype="data_interpretation",
                 why=f"The velocity changes by {a} m/s each second, so a = Δv/Δt = {a} m/s².".replace("-", "−"))
    if d == "medium":
        t2 = rng.choice([2, 4])
        dx = (v0 + v0 + a * t2) * t2 // 2
        return q(rng, f"The table shows a cart's velocity at one-second intervals. How far does the cart "
                      f"travel from t = 0 to t = {t2} s?", dx, "m",
                 [((v0 + a * t2) * t2, "That uses the final velocity for the whole interval."),
                  (v0 * t2, "That uses the initial velocity for the whole interval."),
                  (v0 + a * t2, "That is the velocity at that time.")],
                 stim=stim, sub="motion_graphs", tags=["kinematics", "data"], qtype="data_interpretation",
                 why=f"For constant acceleration, Δx = (average velocity)(time) = "
                     f"½({v0} + {v0 + a * t2})({t2}) = {dx} m. This is the area under the velocity–time graph.")
    if d == "hard":
        return _table_there_and_back(rng)
    which = rng.choice(["slope_x", "area_v", "slope_v", "area_a"])
    right, prompt = {
        "slope_x": ("The object's velocity", "On a position–time graph, what does the slope of the line at a given instant represent?"),
        "area_v": ("The object's displacement", "What does the area between a velocity–time graph and the time axis represent?"),
        "slope_v": ("The object's acceleration", "On a velocity–time graph, what does the slope of the line at a given instant represent?"),
        "area_a": ("The object's change in velocity", "What does the area between an acceleration–time graph and the time axis represent?"),
    }[which]
    other = {"The object's velocity": "That is the slope of a position–time graph.", "The object's displacement": "That is the area under a velocity–time graph.",
             "The object's acceleration": "That is the slope of a velocity–time graph.", "The object's change in velocity": "That is the area under an acceleration–time graph.",
             "The object's position": "That can be read directly from a position–time graph."}
    what = {"slope_x": "change in position divided by time", "area_v": "velocity multiplied by time", "slope_v": "change in velocity divided by time", "area_a": "acceleration multiplied by time"}[which]
    return text(rng, prompt, right, rng.sample([(o, note) for o, note in other.items() if o != right], 4),
                sub="motion_graphs", tags=["kinematics", "graphs"],
                why=f"{'A slope is the change up the graph divided by the change along it' if 'slope' in which else 'An area is a height on the graph multiplied by a length along it'}: here "
                    f"{what}. That is {right[0].lower() + right[1:]}.")


_KN_CONCEPTS = {
    "easy": [
        Item("A ball is thrown straight up. Ignoring air resistance, what is its acceleration at the highest point?",
             "10 m/s² downward", [("Zero", "Its velocity is zero there, but gravity still acts."),
                                  ("10 m/s² upward", "Gravity pulls downward throughout the flight."),
                                  ("It depends on the launch speed", "Free-fall acceleration is the same for any launch speed.")],
             "Gravity is the only force, so the acceleration is g downward at every point, including the top."),
        Item("A car's velocity is negative and its acceleration is positive. Which statement describes its motion?",
             "It is moving in the negative direction and slowing down",
             [("It is moving in the negative direction and speeding up", "Speeding up needs velocity and acceleration in the same direction."),
              ("It is moving in the positive direction and slowing down", "A negative velocity means motion in the negative direction."),
              ("It is at rest", "Its velocity is not zero.")],
             "When velocity and acceleration have opposite signs, the object slows down."),
        Item("An object moves at constant velocity. Which statement must be true?",
             "Its acceleration is zero", [("Its position is constant", "It is moving, so its position changes."),
                                          ("Its speed is increasing", "Constant velocity means constant speed."),
                                          ("The net force on it points forward", "Zero acceleration means zero net force.")],
             "Constant velocity means no change in speed or direction, so the acceleration is zero."),
        Item("Which quantity is a vector?", "Displacement",
             [("Distance", "Distance has size only."), ("Speed", "Speed has size only."), ("Time", "Time has no direction.")],
             "Displacement has both a size and a direction."),
    ],
    "medium": [
        Item("One ball is dropped from a table at the same instant a second ball is launched horizontally from "
             "the same height. Ignoring air resistance, which ball reaches the floor first?",
             "They land at the same time",
             [("The dropped ball", "Both start with zero vertical velocity and fall with the same acceleration."),
              ("The launched ball", "Horizontal speed does not shorten the fall."),
              ("It depends on the launch speed", "The vertical motion is independent of the horizontal motion.")],
             "Vertical motion is independent of horizontal motion, and both balls start with no vertical velocity."),
        Item("A runner completes one lap of a 400 m track in 80 s, finishing where she started. What are her "
             "average speed and average velocity?", "5 m/s and 0 m/s",
             [("5 m/s and 5 m/s", "Her displacement for a full lap is zero."), ("0 m/s and 5 m/s", "Speed uses distance; velocity uses displacement."),
              ("0 m/s and 0 m/s", "She covered 400 m, so her average speed is not zero.")],
             "Average speed = 400 m / 80 s = 5 m/s. Displacement is zero, so average velocity is zero."),
        Item("A projectile is launched at an angle above the horizontal. Ignoring air resistance, which "
             "quantity stays constant during the flight?", "The horizontal component of its velocity",
             [("The vertical component of its velocity", "Gravity changes the vertical component."),
              ("Its speed", "Speed is smallest at the top of the path."),
              ("The direction of its velocity", "The path curves, so the direction changes.")],
             "There is no horizontal force, so the horizontal velocity component never changes."),
        Item("A position–time graph for an object is a straight line sloping downward. What does this show?",
             "The object moves with constant negative velocity",
             [("The object is slowing down", "A straight line means the velocity is not changing."),
              ("The object has negative acceleration", "A straight position–time line means zero acceleration."),
              ("The object is at rest", "A resting object gives a horizontal line.")],
             "The slope of a position–time graph is velocity; a constant negative slope is a constant negative velocity."),
    ],
    "hard": [
        Item("A swimmer who can do 1.5 m/s in still water swims straight up a river, against the current, and moves at 0.5 m/s past the "
             "bank. She turns and swims back down the river with the same effort. How fast does she move past the bank then?", "2.5 m/s",
             [("2 m/s", "That is her speed in still water plus 0.5 m/s. The current is 1 m/s, the difference between 1.5 and 0.5."),
              ("1.5 m/s", "That is her speed relative to the water. The current now carries her along as well."),
              ("0.5 m/s", "The current slowed her on the way up. On the way down it helps her.")],
             "Going up, the current takes 1.5 − 0.5 = 1 m/s away from her speed. Going down, it adds 1 m/s: 1.5 + 1 = 2.5 m/s."),
        Item("Two balls are thrown from a cliff at the same speed, one straight up and one straight down. "
             "Ignoring air resistance, how do their speeds compare just before hitting the ground?",
             "They are equal", [("The ball thrown down is faster", "The ball thrown up returns to the launch point at the same speed, now moving down."),
                                ("The ball thrown up is faster", "It gains no extra speed overall from rising first."),
                                ("It depends on the height of the cliff", "The result holds for any height.")],
             "The ball thrown up passes its launch point moving down at the launch speed, after which the two motions are identical."),
        Item("A velocity–time graph is a straight line that crosses the time axis at t = 3 s, going from "
             "positive to negative values. What happens at t = 3 s?", "The object reverses direction",
             [("The object's acceleration becomes zero", "The slope, and so the acceleration, is unchanged."),
              ("The object returns to its starting position", "It is farthest from the start at that instant."),
              ("The object stops and stays at rest", "The velocity keeps changing after that instant.")],
             "The velocity changes sign at t = 3 s, so the object momentarily stops and reverses."),
        Item("A plane flying horizontally at constant velocity releases a package. Ignoring air resistance, "
             "where is the plane when the package lands?", "Directly above the package",
             [("Behind the package", "The package keeps the plane's horizontal velocity."),
              ("Ahead of the package", "Nothing slows the package horizontally."),
              ("It depends on the plane's altitude", "The horizontal velocities match at every altitude.")],
             "With no horizontal force, the package keeps the same horizontal velocity as the plane."),
    ],
}
kn_concepts = authored("kn_concepts", "motion_concepts", _KN_CONCEPTS, tags=["kinematics", "concept"])


# --------------------------------------------------------------------------- Unit 2: Force and translational dynamics

def fd_newton2(rng, d):
    """Net force and acceleration."""
    mass, a = rng.randint(2, 12), rng.randint(2, 6)
    thing = rng.choice(THINGS)
    if d == "easy":
        return q(rng, f"A net force of {mass * a} N acts on a {mass} kg {thing}. What is its acceleration?",
                 a, "m/s²",
                 [(mass * a * mass, "a = F/m, not F × m."), (mass * a - mass, "Divide the force by the mass."),
                  (mass / (mass * a) if a != 1 else 2, "That is m/F, the reciprocal.")],
                 sub="newtons_second_law", tags=["forces"], why=f"a = F_net/m = {mass * a}/{mass} = {a} m/s².")
    if d == "medium":
        f = rng.randint(2, 9) * mass // 2 + 3
        push = f + mass * a
        return q(rng, f"A {mass} kg {thing} is pushed to the right with a force of {push} N while a friction "
                      f"force of {f} N acts to the left. What is its acceleration?", a, "m/s²",
                 [(push / mass, "Subtract the friction force first."), ((push + f) / mass, "The forces act in opposite directions."),
                  (push - f, "That is the net force; divide by the mass.")],
                 sub="newtons_second_law", tags=["forces", "net_force"],
                 why=f"F_net = {push} − {f} = {push - f} N, so a = {push - f}/{mass} = {a} m/s².")
    mass = rng.choice([2, 4, 5, 8, 10])
    pull = mass * rng.choice([5, 10])
    ax = pull * 0.8 / mass
    return q(rng, f"A {mass} kg {thing} on a frictionless floor is pulled by a rope with a force of {pull} N "
                  f"directed 37° above the horizontal. What is its acceleration? (sin 37° = 0.6, cos 37° = 0.8)",
             ax, "m/s²",
             [(pull / mass, "Only the horizontal component of the pull accelerates it."),
              (pull * 0.6 / mass, "The horizontal component uses cos 37°."),
              (pull * 0.8, "That is the horizontal force; divide by the mass.")],
             sub="newtons_second_law", tags=["forces", "components"],
             why=f"Horizontal force = {pull} cos 37° = {dec(pull * 0.8)} N, so a = {dec(pull * 0.8)}/{mass} = "
                 f"{dec(ax)} m/s².")


def fd_friction(rng, d):
    """Friction on a horizontal surface."""
    mass, mu = rng.choice([2, 4, 5, 8, 10, 20]), rng.choice([0.1, 0.2, 0.25, 0.4, 0.5])
    thing = rng.choice(THINGS)
    f = mu * mass * G
    if d == "easy":
        return q(rng, f"A {mass} kg {thing} slides across a level floor. The coefficient of kinetic friction "
                      f"is {mu}. What is the friction force on it? {USE_G}", f, "N",
                 [(mu * mass, "The normal force is mg, not m."), (mass * G, "That is the weight; multiply by μ."),
                  (mass * G / (mu * 10) if mu * 10 != 1 else 3, "f = μN, a product.")],
                 sub="friction", tags=["forces", "friction"],
                 why=f"N = mg = {mass * G} N, so f = μN = ({mu})({mass * G}) = {dec(f)} N.")
    if d == "medium":
        a = rng.randint(1, 4)
        push = f + mass * a
        return q(rng, f"A {mass} kg {thing} is pushed across a level floor by a horizontal force of "
                      f"{dec(push)} N. The coefficient of kinetic friction is {mu}. What is its acceleration? "
                      f"{USE_G}", a, "m/s²",
                 [(push / mass, "Subtract the friction force before dividing."),
                  ((push - mu * mass) / mass, "Friction is μmg, not μm."),
                  (push - f, "That is the net force; divide by the mass.")],
                 sub="friction", tags=["forces", "friction"],
                 why=f"f = μmg = {dec(f)} N. F_net = {dec(push)} − {dec(f)} = {mass * a} N, so a = {a} m/s².")
    mu, v = rng.choice([(0.2, 4), (0.2, 8), (0.5, 10), (0.5, 20), (0.25, 5), (0.25, 10), (0.4, 4), (0.1, 2), (0.1, 4)])
    dist = v * v / (2 * mu * G)
    return q(rng, f"A {thing} sliding at {v} m/s across a level floor comes to rest because of friction. The "
                  f"coefficient of kinetic friction is {mu}. How far does it slide? {USE_G}", dist, "m",
             [(v * v / (mu * G), "v² = 2aΔx has a factor of 2."), (v / (mu * G), "That is the stopping time."),
              (v * v / (2 * G), "The deceleration is μg, not g.")],
             sub="friction", tags=["forces", "friction"],
             why=f"The deceleration is μg = {dec(mu * G)} m/s² (the mass cancels). Δx = v²/(2μg) = "
                 f"{v}²/{dec(2 * mu * G)} = {dec(dist)} m.")


def fd_incline(rng, d):
    """Objects on inclines."""
    mass = rng.choice([2, 4, 5, 10])
    if d == "easy":
        ang = rng.choice([30, 37, 53])
        s, c = INCLINE[ang]
        if rng.random() < 0.5:
            return q(rng, f"A {mass} kg block is on a ramp inclined at {ang}°. What is the component of its "
                          f"weight parallel to the ramp? (sin {ang}° = {s}, cos {ang}° = {c}) {USE_G}",
                     mass * G * s, "N",
                     [(mass * G * c, "That is the component perpendicular to the ramp."), (mass * G, "That is the full weight."),
                      (mass * s, "Weight is mg, not m.")],
                     sub="inclines", tags=["forces", "incline"],
                     why=f"The parallel component is mg sin θ = ({mass})(10)({s}) = {dec(mass * G * s)} N.")
        return q(rng, f"A {mass} kg block is on a ramp inclined at {ang}°. What is the normal force on the "
                      f"block? (sin {ang}° = {s}, cos {ang}° = {c}) {USE_G}", mass * G * c, "N",
                 [(mass * G * s, "That is the component along the ramp."), (mass * G, "The normal force equals the full weight only on a level surface."),
                  (mass * c, "Weight is mg, not m.")],
                 sub="inclines", tags=["forces", "incline"],
                 why=f"The normal force balances the perpendicular component: mg cos θ = {dec(mass * G * c)} N.")
    if d == "medium":
        ang = rng.choice([30, 37, 53])
        s, c = INCLINE[ang]
        return q(rng, f"A {mass} kg block slides down a frictionless ramp inclined at {ang}°. What is its acceleration? "
                      f"(sin {ang}° = {s}, cos {ang}° = {c}) {USE_G}", G * s, "m/s²",
                 [(G * c, "The component along the ramp uses sin θ."), (G, "Only part of gravity acts along the ramp."),
                  (G * s / 2, "a = g sin θ.")],
                 sub="inclines", tags=["forces", "incline"],
                 why=f"Along the ramp, ma = mg sin θ, so a = g sin θ = (10)({s}) = {dec(G * s)} m/s². The mass "
                     f"cancels.")
    ang, mu = rng.choice([(37, 0.25), (37, 0.5), (53, 0.5), (53, 0.25), (37, 0.125)])
    s, c = INCLINE[ang]
    a = G * (s - mu * c)
    return q(rng, f"A block slides down a ramp inclined at {ang}°. The coefficient of kinetic friction is {mu}. "
                  f"What is its acceleration? (sin {ang}° = {s}, cos {ang}° = {c}) {USE_G}", a, "m/s²",
             [(G * s, "That ignores friction."), (G * (s - mu), "Friction is μ times the normal force, mg cos θ."),
              (G * (s + mu * c), "Friction opposes the motion down the ramp.")],
             sub="inclines", tags=["forces", "incline", "friction"],
             why=f"a = g(sin θ − μ cos θ) = 10({s} − ({mu})({c})) = {dec(a)} m/s².")


def fd_systems(rng, d):
    """Connected objects."""
    if d == "easy":
        m1, m2, a = rng.randint(1, 6), rng.randint(1, 6), rng.randint(1, 5)
        force = (m1 + m2) * a
        return q(rng, f"Two blocks of mass {m1} kg and {m2} kg are in contact on a frictionless floor. A "
                      f"horizontal force of {force} N pushes on the {m1} kg block, and the blocks move together. "
                      f"What is their acceleration?", a, "m/s²",
                 [(force / m1, "Both blocks must be accelerated."), (force / m2 if m1 != m2 else force, "Use the total mass."),
                  (force, "Divide by the total mass.")],
                 sub="systems", tags=["forces", "system"],
                 why=f"Treat the blocks as one system: a = F/(m₁ + m₂) = {force}/{m1 + m2} = {a} m/s².")
    if d == "medium":
        m1, m2, a = rng.randint(1, 6), rng.randint(1, 6), rng.randint(2, 5)
        force = (m1 + m2) * a
        return q(rng, f"A {m1} kg block and a {m2} kg block are connected by a light string on a frictionless "
                      f"floor. A horizontal force of {force} N pulls the {m1} kg block so that the string "
                      f"between them is taut. What is the tension in the string?", m2 * a, "N",
                 [(force, "The string only has to accelerate the trailing block."),
                  (m1 * a, "The string pulls the trailing block, whose mass is the other one."),
                  (force / 2 if force / 2 != m2 * a else force + 1, "The tension depends on the trailing block's mass.")],
                 sub="systems", tags=["forces", "tension"],
                 why=f"The system accelerates at {force}/{m1 + m2} = {a} m/s². The string alone accelerates the "
                     f"{m2} kg block: T = ({m2})({a}) = {m2 * a} N.")
    m1, m2 = rng.choice([(3, 1), (3, 2), (4, 1), (6, 4), (7, 3), (9, 1), (6, 2), (8, 2)])
    a = F_(G * (m1 - m2), m1 + m2)
    if rng.random() < 0.5:
        return q(rng, f"Masses of {m1} kg and {m2} kg hang from the ends of a light string that passes over a "
                      f"frictionless, massless pulley. What is the magnitude of their acceleration? {USE_G}",
                 a, "m/s²",
                 [(G, "The lighter mass holds the heavier one back."), (G * (m1 - m2) / m1, "The net force accelerates both masses."),
                  (G * m2 / m1 if G * m2 / m1 != a else 1, "Net force is (m₁ − m₂)g.")],
                 sub="systems", tags=["forces", "pulley"],
                 why=f"a = (m₁ − m₂)g/(m₁ + m₂) = ({m1 - m2})(10)/{m1 + m2} = {dec(a)} m/s².")
    tension = m2 * (G + a)
    return q(rng, f"Masses of {m1} kg and {m2} kg hang from the ends of a light string that passes over a "
                  f"frictionless, massless pulley. What is the tension in the string while they move? {USE_G}",
             tension, "N",
             [(m1 * G, "The heavier mass accelerates downward, so the tension is less than its weight."),
              (m2 * G, "The lighter mass accelerates upward, so the tension exceeds its weight."),
              ((m1 - m2) * G, "That is the net force on the system.")],
             sub="systems", tags=["forces", "pulley"],
             why=f"a = {dec(a)} m/s². For the {m2} kg mass, T − m₂g = m₂a, so T = {m2}(10 + {dec(a)}) = "
                 f"{dec(tension)} N.")


def F_(n, dn):
    """n/dn as a float rounded to 2 places."""
    return round(n / dn, 2)


def fd_circular(rng, d):
    """Circular motion and gravitation."""
    if d == "easy":
        thing, r, v = rng.choice([("toy car", 2, 4), ("toy car", 0.5, 1), ("toy car", 0.8, 2), ("toy car", 1, 3), ("runner", 32, 8), ("cyclist", 20, 10), ("cyclist", 24, 6),
                                  ("cyclist", 16, 8), ("car", 50, 10), ("car", 40, 10), ("car", 45, 15), ("car", 80, 20), ("car", 100, 20), ("car", 64, 16)])
        return q(rng, f"A {thing} travels at a constant {v} m/s around a circular track of radius {r} m. What is "
                      f"the magnitude of its acceleration?", v * v / r, "m/s²",
                 [(0, "Its direction is changing, so it is accelerating."), (v / r, "a = v²/r."),
                  (v * v * r, "Divide by the radius.")],
                 sub="circular_motion", tags=["forces", "circular"],
                 why=f"a = v²/r = {v}²/{r} = {dec(v * v / r)} m/s², directed toward the center.")
    if d == "medium":
        if rng.random() < 0.5:
            mass, r, v = rng.choice([(0.5, 2, 4), (2, 4, 6), (0.2, 1, 5), (1, 0.5, 3), (0.5, 1, 6)])
            return q(rng, f"A {mass} kg ball on a string moves in a horizontal circle of radius {r} m at "
                          f"{v} m/s on a frictionless table. What is the tension in the string?",
                     mass * v * v / r, "N",
                     [(mass * v / r, "Centripetal force is mv²/r."), (mass * G, "On a horizontal table the weight is balanced by the normal force."),
                      (mass * v * v, "Divide by the radius.")],
                     sub="circular_motion", tags=["forces", "circular"],
                     why=f"The tension supplies the centripetal force: T = mv²/r = ({mass})({v})²/{r} = "
                         f"{dec(mass * v * v / r)} N.")
        mu, r = rng.choice([(0.5, 20), (0.25, 40), (0.2, 50), (0.5, 80), (0.2, 18), (0.5, 45), (0.2, 72), (0.8, 18), (0.8, 32), (0.8, 50),
                            (0.4, 25), (0.4, 36), (0.9, 25), (0.1, 40)])
        v = round((mu * G * r) ** 0.5, 2)
        return q(rng, f"A car rounds a flat curve of radius {r} m. The coefficient of static friction between "
                      f"the tires and the road is {mu}. What is the greatest speed at which it can take the "
                      f"curve without sliding? {USE_G}", v, "m/s",
                 [(mu * G * r, "Take the square root: v² = μgr."), (round((G * r) ** 0.5, 2), "Friction supplies at most μmg."),
                  (mu * r, "Use μmg = mv²/r.")],
                 sub="circular_motion", tags=["forces", "circular", "friction"],
                 why=f"Static friction supplies the centripetal force: μmg = mv²/r, so v = √(μgr) = "
                     f"√({dec(mu * G * r)}) = {dec(v)} m/s.")
    kind = rng.choice(["gravity", "loop"])
    if kind == "gravity":
        k = rng.choice([2, 3, 4])
        up = rng.random() < 0.5
        right = f"1/{k * k} as large" if up else _times(k * k)
        other = _times(k * k) if up else f"1/{k * k} as large"
        return text(rng, f"Two spheres attract each other with gravitational force F. If the distance between "
                         f"their centers is {'multiplied' if up else 'divided'} by {k}, how does the new force "
                         f"compare with F?", right,
                    [(other, "Force falls as distance grows, and rises as it shrinks."),
                     (f"1/{k} as large" if up else _times(k), "Gravity depends on the square of the distance."),
                     ("The same size", "The force depends on the separation.")],
                    sub="gravitation", tags=["forces", "gravitation"],
                    why=f"F = Gm₁m₂/r². Changing r by a factor of {k} changes the force by a factor of {k}² = "
                        f"{k * k} in the opposite sense.")
    mass, r, v = rng.choice([(50, 10, 10), (60, 20, 10), (40, 5, 5), (50, 8, 4), (80, 10, 5)])
    n = mass * G + mass * v * v / r
    return q(rng, f"A {mass} kg rider passes the bottom of a circular dip of radius {r} m at {v} m/s. What is "
                  f"the normal force exerted on the rider by the seat? {USE_G}", n, "N",
             [(mass * G, "The rider is accelerating upward, so the normal force exceeds the weight."),
              (mass * G - mass * v * v / r, "At the bottom the net force points up, toward the center."),
              (mass * v * v / r, "That is only the net (centripetal) force.")],
             sub="circular_motion", tags=["forces", "circular"],
             why=f"At the bottom, N − mg = mv²/r, so N = {mass * G} + ({mass})({v})²/{r} = {dec(n)} N.")


_FD_CONCEPTS = {
    "easy": [
        Item("A book rests on a table. Which force is the Newton's-third-law partner of the table's upward "
             "push on the book?", "The book's downward push on the table",
             [("The book's weight", "Weight is the Earth's pull on the book; its partner is the book's pull on the Earth."),
              ("The floor's push on the table", "Third-law pairs act between the same two objects."),
              ("Friction on the book", "No friction acts on a book at rest on a level table.")],
             "Third-law pairs act on two different objects and are the same kind of force: table on book, book on table."),
        Item("A hockey puck glides across frictionless ice at constant velocity. What is the net force on it?",
             "Zero", [("A constant forward force", "No force is needed to keep an object moving at constant velocity."),
                      ("A force equal to its weight", "The weight is balanced by the normal force."),
                      ("A decreasing forward force", "With no friction, nothing needs to be overcome.")],
             "Constant velocity means zero acceleration, so the net force is zero (Newton's first law)."),
        Item("A truck collides head-on with a small car. How do the forces they exert on each other compare "
             "during the collision?", "They are equal in magnitude",
             [("The truck exerts the larger force", "The car's larger acceleration comes from its smaller mass, not a larger force."),
              ("The car exerts the larger force", "Interaction forces are always equal and opposite."),
              ("Only the truck exerts a force", "Forces come in pairs.")],
             "By Newton's third law the two forces are equal in magnitude and opposite in direction."),
        Item("The same net force acts on two carts. Cart A has twice the mass of cart B. How do their "
             "accelerations compare?", "Cart A's is half of cart B's",
             [("Cart A's is twice cart B's", "More mass means less acceleration for the same force."),
              ("They are equal", "Acceleration depends on mass."),
              ("Cart A's is one-fourth of cart B's", "Acceleration is inversely proportional to mass, not its square.")],
             "a = F/m, so doubling the mass halves the acceleration."),
    ],
    "medium": [
        Item("A person stands on a scale in an elevator. In which case does the scale read more than the "
             "person's weight?", "The elevator moves downward and is slowing down",
             [("The elevator moves upward at constant speed", "Constant velocity means the scale reads the weight."),
              ("The elevator moves upward and is slowing down", "Its acceleration is downward, so the reading is less."),
              ("The elevator moves downward and is speeding up", "Its acceleration is downward, so the reading is less.")],
             "The reading exceeds the weight when the acceleration is upward, which includes slowing while moving down."),
        Item("A skydiver falls at terminal speed. How does the air resistance force compare with the skydiver's "
             "weight?", "They are equal in magnitude",
             [("Air resistance is smaller", "Then the skydiver would still be speeding up."),
              ("Air resistance is larger", "Then the skydiver would be slowing down."),
              ("Air resistance is zero", "Without it there would be no terminal speed.")],
             "At terminal speed the acceleration is zero, so the upward drag balances the weight."),
        Item("A crate sits at rest on a ramp. As the ramp's angle is slowly increased, the crate stays at rest "
             "for a while. What happens to the static friction force during this time?", "It increases",
             [("It decreases", "The component of weight along the ramp grows and friction must match it."),
              ("It stays the same", "Static friction adjusts to balance the growing component of weight."),
              ("It is always equal to μₛN", "That is only its maximum value.")],
             "Static friction matches mg sin θ, which grows with the angle, until its maximum is reached."),
        Item("An object moves in a circle at constant speed. In which direction does the net force on it point?",
             "Toward the center of the circle",
             [("Along the direction of motion", "A force along the motion would change the speed."),
              ("Away from the center", "An outward net force would not keep it on the circle."),
              ("There is no net force", "Its velocity is changing direction, so there must be a net force.")],
             "Uniform circular motion needs a net force toward the center (a centripetal force)."),
    ],
    "hard": [
        Item("A satellite orbits a planet in a circle. If the satellite's mass were doubled while its orbital "
             "radius stayed the same, what would happen to its orbital speed?", "It would stay the same",
             [("It would double", "The satellite's mass cancels in GMm/r² = mv²/r."),
              ("It would halve", "Orbital speed does not depend on the satellite's mass."),
              ("It would increase by a factor of √2", "Only the planet's mass and the radius set the speed.")],
             "Setting gravity equal to the centripetal force gives v = √(GM/r), independent of the satellite's mass."),
        Item("A block is pushed against a vertical wall by a horizontal force and does not slide. Which force "
             "balances the block's weight?", "Static friction from the wall",
             [("The normal force from the wall", "The normal force is horizontal."),
              ("The applied force", "The applied force is horizontal."),
              ("Nothing; the block must be accelerating", "It is at rest, so the forces balance.")],
             "The only vertical forces are the weight (down) and static friction (up)."),
        Item("A horse pulls a cart forward from rest. Why does the cart accelerate even though the cart pulls "
             "back on the horse with an equal force?", "The two forces act on different objects",
             [("The horse's pull is slightly larger than the cart's pull", "The pair is always exactly equal."),
              ("The cart's pull acts after a short delay", "The forces act simultaneously."),
              ("Third-law forces cancel only at constant speed", "Third-law partners never cancel, since they act on different objects.")],
             "Only forces on the cart decide the cart's motion: the horse's pull forward exceeds friction on the cart."),
        Item("A ball on a string is whirled in a vertical circle. At the top of the circle, at the minimum "
             "speed that keeps the string taut, what supplies the centripetal force?", "The ball's weight alone",
             [("The string tension alone", "The tension is zero at the minimum speed."),
              ("The tension minus the weight", "Both point toward the center at the top, and the tension is zero."),
              ("A separate centrifugal force", "No such force acts in an inertial frame.")],
             "At the minimum speed the tension is zero, so mg = mv²/r."),
    ],
}
fd_concepts = authored("fd_concepts", "force_concepts", _FD_CONCEPTS, tags=["forces", "concept"])


# --------------------------------------------------------------------------- Unit 3: Work, energy and power

def we_work(rng, d):
    """Work done by a force."""
    force, dist = rng.randint(5, 40), rng.randint(2, 12)
    thing = rng.choice(THINGS)
    if d == "easy":
        return q(rng, f"A {force} N horizontal force pushes a {thing} {dist} m across a floor. How much work "
                      f"does the force do?", force * dist, "J",
                 [(force + dist, "Work is force × distance."), (force / dist, "Multiply, do not divide."),
                  (force * dist / 2, "For a constant force along the motion, W = Fd.")],
                 sub="work", tags=["energy", "work"], why=f"W = Fd = ({force})({dist}) = {force * dist} J.")
    if d == "medium":
        ang, c = rng.choice([(60, 0.5), (37, 0.8), (53, 0.6)])
        force = rng.choice([10, 20, 30, 40, 50])
        w = force * dist * c
        return q(rng, f"A rope pulls a {thing} {dist} m along a level floor with a force of {force} N directed "
                      f"{ang}° above the horizontal. How much work does the rope do? (cos {ang}° = {c})", w, "J",
                 [(force * dist, "Only the component of the force along the motion does work."),
                  (force * dist * round((1 - c * c) ** 0.5, 2), "Use the cosine of the angle."),
                  (force * c, "Multiply by the distance.")],
                 sub="work", tags=["energy", "work"],
                 why=f"W = Fd cos θ = ({force})({dist})({c}) = {dec(w)} J.")
    f = rng.randint(2, force - 1)
    mass = rng.choice([2, 4, 8])
    wnet = (force - f) * dist
    return q(rng, f"A {mass} kg {thing} starts from rest and is pushed {dist} m across a floor by a horizontal "
                  f"force of {force} N. A friction force of {f} N opposes the motion. What is its kinetic energy "
                  f"after the {dist} m?", wnet, "J",
             [(force * dist, "Friction removes some of that energy."), ((force + f) * dist, "Friction does negative work."),
              (f * dist, "That is the energy dissipated by friction.")],
             sub="work_energy_theorem", tags=["energy", "work"],
             why=f"Net work = ({force} − {f})({dist}) = {wnet} J, which equals the change in kinetic energy.")


def we_conservation(rng, d):
    """Conservation of mechanical energy."""
    h, v = rng.choice([(0.8, 4), (1.8, 6), (3.2, 8), (5, 10), (7.2, 12), (20, 20), (0.2, 2), (11.25, 15)])
    where = rng.choice(["frictionless slide", "frictionless ramp", "frictionless track"])
    if d == "easy":
        who = "child" if h <= 5 else "roller-coaster car"
        where = where if h <= 5 else "frictionless track"
        return q(rng, f"A {who} starts from rest at the top of a {where} {h} m high. What is the {who}'s speed "
                      f"at the bottom? {USE_G}", v, "m/s",
                 [(G * h, "v² = 2gh; take the square root."), (round((G * h) ** 0.5, 2), "mgh = ½mv² gives v² = 2gh."),
                  (2 * G * h, "That is v², not v.")],
                 sub="energy_conservation", tags=["energy", "conservation"],
                 why=f"mgh = ½mv², so v = √(2gh) = √(2·10·{h}) = {v} m/s. The mass cancels.")
    if d == "medium":
        h, v = rng.choice([(0.05, 1), (0.2, 2), (0.45, 3), (0.8, 4), (1.25, 5), (1.8, 6), (3.2, 8)])
        return q(rng, f"A pendulum bob passes through its lowest point at {v} m/s. Ignoring air resistance, how "
                      f"high above the lowest point does it rise? {USE_G}", h, "m",
                 [(v * v / G, "½mv² = mgh has a factor of ½."), (v / G, "Energy involves v²."),
                  (v * v / 2, "Divide by g as well.")],
                 sub="energy_conservation", tags=["energy", "conservation"],
                 why=f"½mv² = mgh, so h = v²/(2g) = {v}²/20 = {h} m.")
    mass = rng.choice([2, 4, 5, 10])
    h, v = rng.choice([(5, 8), (5, 6), (20, 10), (20, 16), (3.2, 6), (7.2, 10), (1.8, 4)])
    lost = mass * G * h - 0.5 * mass * v * v
    return q(rng, f"A {mass} kg block starts from rest and slides down a rough ramp, dropping a vertical height "
                  f"of {h} m. Its speed at the bottom is {v} m/s. How much mechanical energy was dissipated by "
                  f"friction? {USE_G}", lost, "J",
             [(mass * G * h, "That is the initial potential energy; some became kinetic energy."),
              (0.5 * mass * v * v, "That is the final kinetic energy."),
              (mass * G * h + 0.5 * mass * v * v, "Subtract the final kinetic energy from the initial potential energy.")],
             sub="energy_dissipation", tags=["energy", "friction"],
             why=f"Initial energy = mgh = {dec(mass * G * h)} J. Final kinetic energy = ½mv² = "
                 f"{dec(0.5 * mass * v * v)} J. The difference, {dec(lost)} J, was dissipated.")


def we_spring(rng, d):
    """Elastic potential energy."""
    k, x = rng.choice([(100, 0.1), (100, 0.2), (200, 0.1), (200, 0.2), (400, 0.1), (50, 0.2), (800, 0.05), (400, 0.5), (200, 0.3)])
    if d == "easy":
        u = 0.5 * k * x * x
        return q(rng, f"A spring with spring constant {k} N/m is compressed {x} m from its relaxed length. How "
                      f"much elastic potential energy does it store?", u, "J",
                 [(k * x, "That is the spring force."), (k * x * x, "U = ½kx², with the factor of ½."),
                  (0.5 * k * x, "The compression is squared.")],
                 sub="spring_energy", tags=["energy", "spring"],
                 why=f"U = ½kx² = ½({k})({x})² = {dec(u)} J.")
    mass, k, x, v = rng.choice([(1, 100, 0.2, 2), (2, 200, 0.1, 1), (0.5, 200, 0.1, 2), (1, 400, 0.1, 2),
                                (0.25, 100, 0.2, 4), (2, 800, 0.1, 2), (0.5, 50, 0.3, 3), (4, 100, 0.4, 2)])
    if d == "medium":
        return q(rng, f"A {mass} kg block on a frictionless floor is pressed against a spring "
                      f"(k = {k} N/m), compressing it {x} m, and released from rest. What is the block's speed "
                      f"when it leaves the spring?", v, "m/s",
                 [(v * v, "Take the square root of kx²/m."), (k * x / mass, "Use energy: ½kx² = ½mv²."),
                  (round(v / 2 ** 0.5, 2), "The factors of ½ cancel.")],
                 sub="spring_energy", tags=["energy", "spring"],
                 why=f"½kx² = ½mv², so v = x√(k/m) = ({x})√({k}/{mass}) = {v} m/s.")
    return q(rng, f"A {mass} kg block sliding at {v} m/s on a frictionless floor runs into a spring "
                  f"(k = {k} N/m). What is the maximum compression of the spring?", x, "m",
             [(mass * v / k, "Use energy conservation, which involves squares."),
              (round(mass * v * v / k, 3), "x² = mv²/k; take the square root."),
              (2 * x, "The factors of ½ cancel.")],
             sub="spring_energy", tags=["energy", "spring"],
             why=f"½mv² = ½kx², so x = v√(m/k) = ({v})√({mass}/{k}) = {x} m.")


def we_power(rng, d):
    """Power."""
    if d == "easy":
        t, p = rng.randint(2, 20), rng.choice([20, 50, 60, 100, 150, 200])
        return q(rng, f"A motor does {p * t} J of work in {t} s. What is its average power output?", p, "W",
                 [(p * t * t, "Power is work divided by time."), (p * t, "That is the work; divide by the time."),
                  (p / t if t != 1 else 5, "Divide the work by the time once.")],
                 sub="power", tags=["energy", "power"], why=f"P = W/t = {p * t}/{t} = {p} W.")
    if d == "medium":
        force, v = rng.choice([200, 400, 500, 800, 1000]), rng.randint(2, 25)
        return q(rng, f"A car moves at a steady {v} m/s. The forward force that keeps it moving against friction and air "
                      f"resistance is {force} N. What power does this force deliver to the car?", force * v, "W",
                 [(force / v, "P = Fv."), (force * v / 2, "For a steady speed, P = Fv with no factor of ½."),
                  (force * v * v, "Power is force times speed.")],
                 sub="power", tags=["energy", "power"], why=f"P = Fv = ({force})({v}) = {force * v} W.")
    mass, h, t = rng.choice([(50, 6, 10), (60, 5, 10), (40, 3, 4), (100, 12, 30), (20, 9, 6), (80, 3, 8), (30, 4, 5)])
    p = mass * G * h / t
    return q(rng, f"A crane raises a {mass} kg load {h} m at constant speed in {t} s. What is its power "
                  f"output? {USE_G}", p, "W",
             [(mass * h / t, "The force needed is the weight, mg."), (mass * G * h, "That is the work; divide by the time."),
              (mass * G * h * t, "Divide by the time.")],
             sub="power", tags=["energy", "power"],
             why=f"Work = mgh = ({mass})(10)({h}) = {mass * G * h} J, so P = {mass * G * h}/{t} = {dec(p)} W.")


def we_scaling(rng, d):
    """Proportional reasoning with energy."""
    k = rng.choice([2, 3, 4])
    if d == "easy":
        return text(rng, f"A car's speed becomes {['', '', 'twice', 'three times', 'four times'][k]} as great. "
                         f"How does its new kinetic energy compare with the original?", _times(k * k),
                    [(_times(k) if k != 4 else "four times as large", "Kinetic energy depends on the square of the speed."),
                     ("The same size", "Kinetic energy depends on speed."),
                     (f"1/{k * k} as large", "The speed increased, so the energy increases.")],
                    sub="kinetic_energy", tags=["energy", "scaling"],
                    why=f"K = ½mv². Multiplying v by {k} multiplies K by {k}² = {k * k}.")
    if d == "medium":
        return text(rng, f"A spring is stretched {['', '', 'twice', 'three times', 'four times'][k]} as far as "
                         f"before. How does the elastic potential energy stored compare with the original?",
                    _times(k * k),
                    [(_times(k) if k != 4 else "four times as large", "That is how the spring force changes; the energy depends on x²."),
                     ("The same size", "More stretch stores more energy."),
                     (f"1/{k * k} as large", "More stretch stores more energy, not less.")],
                    sub="spring_energy", tags=["energy", "scaling"],
                    why=f"U = ½kx². Multiplying x by {k} multiplies U by {k * k}.")
    return text(rng, f"A car brakes to a stop with a constant friction force. If its initial speed is "
                     f"{['', '', 'doubled', 'tripled', 'quadrupled'][k]}, how does the stopping distance change?",
                f"It becomes {_times(k * k).replace(' as large', ' as long')}",
                [(f"It becomes {_times(k).replace(' as large', ' as long')}" if k != 4 else "It becomes twice as long",
                  "The work done by friction must remove kinetic energy, which depends on v²."),
                 ("It stays the same", "A faster car has more kinetic energy to remove."),
                 (f"It becomes {k + 1 if k != 3 else 6} times as long", "Use Fd = ½mv².")],
                sub="work_energy_theorem", tags=["energy", "scaling"],
                why=f"Fd = ½mv², so the distance is proportional to v². Multiplying v by {k} multiplies d by "
                    f"{k * k}.")


_WE_CONCEPTS = {
    "easy": [
        Item("A satellite moves in a circular orbit at constant speed. How much work does gravity do on it "
             "during one orbit?", "Zero",
             [("A positive amount", "The force is always perpendicular to the motion."),
              ("A negative amount", "The force is always perpendicular to the motion."),
              ("It depends on the satellite's mass", "The work is zero for any mass.")],
             "Gravity points toward the center, perpendicular to the velocity, so it does no work."),
        Item("A ball is thrown upward. Ignoring air resistance, what happens to the mechanical energy of the ball–Earth system as the ball rises?",
             "It stays constant",
             [("It decreases", "Kinetic energy becomes potential energy; the total is unchanged."),
              ("It increases", "Nothing outside the system does work on it."),
              ("It becomes zero at the top", "Only the kinetic energy is zero at the top.")],
             "With only gravity acting, kinetic energy converts to potential energy and the total is conserved."),
        Item("A box is carried horizontally at constant velocity. How much work does the upward supporting "
             "force do on it?", "Zero",
             [("mg times the horizontal distance", "The force is perpendicular to the displacement."),
              ("A negative amount", "The force is perpendicular to the displacement."),
              ("It depends on the speed", "A perpendicular force does no work at any speed.")],
             "Work requires a component of force along the displacement; here there is none."),
    ],
    "medium": [
        Item("A block slides to rest on a rough floor. Where has its kinetic energy gone?",
             "Into thermal energy of the block and floor",
             [("Into gravitational potential energy", "The block's height does not change."),
              ("It has been destroyed", "Energy is conserved."),
              ("Into elastic potential energy", "Nothing is being stretched or compressed.")],
             "Friction converts kinetic energy into thermal energy."),
        Item("Two students lift identical boxes to the same shelf. One takes twice as long as the other. Which "
             "statement is correct?", "They do the same work, but the faster student delivers more power",
             [("The faster student does more work", "The work, mgh, is the same."),
              ("The slower student does more work", "The work, mgh, is the same."),
              ("They deliver the same power", "Power is work per unit time.")],
             "Work depends only on mgh; power is that work divided by the time taken."),
        Item("A roller-coaster car passes two points at the same height on a frictionless track. How do its "
             "speeds at the two points compare?", "They are equal",
             [("It is faster at the first point", "Without friction no mechanical energy is lost between them."),
              ("It is faster at the second point", "Nothing adds energy to the car."),
              ("It depends on the shape of the track between them", "Only the height matters when energy is conserved.")],
             "Equal heights mean equal potential energy, so the kinetic energies are equal too."),
        Item("A force–position graph for a cart is a straight line from F = 0 at x = 0 to F = 12 N at x = 4 m. "
             "How much work is done on the cart over this distance?", "24 J",
             [("48 J", "The force is not 12 N for the whole distance; use the area under the line."),
              ("12 J", "The area of the triangle is ½(4 m)(12 N)."),
              ("3 J", "Work is the area under the graph, not its slope.")],
             "Work is the area under the force–position graph: ½(4)(12) = 24 J."),
    ],
    "hard": [
        Item("A system consists of a block and the Earth. A person lifts the block at constant speed. Which "
             "statement about the system's energy is correct?",
             "The person does positive work on the system, increasing its potential energy",
             [("The system's total energy is constant because the speed is constant", "An external force is doing work on the system."),
              ("Gravity does positive work, increasing the kinetic energy", "Gravity is internal to this system and the kinetic energy is constant."),
              ("No work is done because the net force on the block is zero", "The person's force is external to the block–Earth system and does work.")],
             "The person is outside the system, so the work they do raises the system's gravitational potential energy."),
        Item("A ball is dropped and a second identical ball slides down a frictionless ramp from the same "
             "height. How do their speeds at the bottom compare?", "They are equal",
             [("The dropped ball is faster", "Both convert the same potential energy to kinetic energy."),
              ("The sliding ball is faster", "Both convert the same potential energy to kinetic energy."),
              ("It depends on the ramp's angle", "The angle changes the time taken, not the final speed.")],
             "Each loses the same potential energy mgh, so each gains the same kinetic energy."),
        Item("A crate is pushed once around a closed path on a rough, level floor and ends where it began. Which statement "
             "about the work done on it during the whole trip is correct?",
             "Friction does negative work and gravity does no work",
             [("Neither friction nor gravity does any work, because the crate is back where it began", "That holds for gravity, a conservative force. Friction points against the motion all the way round."),
              ("Friction does no work and gravity does negative work", "The floor is level, so gravity is at right angles to every step of the path."),
              ("Friction and gravity both do negative work", "Gravity is at right angles to the motion on a level floor, and its work depends only on the start and the end.")],
             "Friction opposes the motion on every part of the path, so its work adds up and depends on the path. The work of gravity "
             "depends only on the first and last positions, and here they are the same."),
    ],
}
we_concepts = authored("we_concepts", "energy_concepts", _WE_CONCEPTS, tags=["energy", "concept"])


# --------------------------------------------------------------------------- Unit 4: Linear momentum

def mo_impulse(rng, d):
    """Momentum and impulse."""
    mass, v = rng.choice([0.5, 2, 3, 4, 5, 10]), rng.randint(2, 12)
    if d == "easy":
        return q(rng, f"What is the momentum of a {mass} kg ball moving at {v} m/s?", mass * v, "kg·m/s",
                 [(0.5 * mass * v * v, "That is its kinetic energy."), (mass + v, "Momentum is mass × velocity."),
                  (mass * v * v, "The velocity is not squared.")],
                 sub="momentum", tags=["momentum"], why=f"p = mv = ({mass})({v}) = {dec(mass * v)} kg·m/s.")
    if d == "medium":
        dt = rng.choice([0.1, 0.2, 0.5, 2, 4])
        force = mass * v / dt
        return q(rng, f"A {mass} kg cart at rest is pushed by a constant net force for {dt} s and reaches "
                      f"{v} m/s. What is the magnitude of the force?", force, "N",
                 [(mass * v, "That is the impulse; divide by the time."), (mass * v * dt, "F = Δp/Δt."),
                  (mass * v / (2 * dt), "Impulse equals the full change in momentum.")],
                 sub="impulse", tags=["momentum", "impulse"],
                 why=f"FΔt = mΔv, so F = ({mass})({v})/{dt} = {dec(force)} N.")
    mass, v1, v2 = rng.choice([0.2, 0.5, 0.1]), rng.randint(6, 12), rng.randint(2, 5)
    dp = mass * (v1 + v2)
    return q(rng, f"A {mass} kg ball hits a wall at {v1} m/s and rebounds straight back at {v2} m/s. What is "
                  f"the magnitude of the ball's change in momentum?", dp, "kg·m/s",
             [(mass * (v1 - v2), "The velocity reverses direction, so the change is the sum of the speeds."),
              (mass * v1, "Include the rebound."), (mass * v2, "Include the incoming momentum.")],
             sub="impulse", tags=["momentum", "impulse"],
             why=f"Taking the rebound direction as positive, Δp = m(v₂ − (−v₁)) = ({mass})({v2} + {v1}) = "
                 f"{dec(dp)} kg·m/s.")


# masses and speed after sticking, with a whole first speed that a cart on a track can have
_STICKING = [(a, b, v) for a in range(1, 7) for b in range(1, 7) for v in range(1, 6) if (a + b) * v % a == 0 and (a + b) * v <= 10 * a]


def mo_inelastic(rng, d):
    """Perfectly inelastic collisions."""
    m1, m2, vf = rng.choice(_STICKING)
    v1 = (m1 + m2) * vf // m1
    if d == "easy":
        return q(rng, f"A {m1} kg cart moving at {dec(v1)} m/s collides with and sticks to a stationary {m2} kg "
                      f"cart. What is their speed just after the collision?", vf, "m/s",
                 [(v1, "The combined mass is larger, so the speed drops."), (v1 / 2 if v1 / 2 != vf else v1 + 1, "Divide the momentum by the total mass."),
                  (m1 * v1 / m2 if m1 * v1 / m2 != vf else vf + 2, "Divide by the combined mass, not just the second cart's.")],
                 sub="collisions", tags=["momentum", "collision"],
                 why=f"Momentum is conserved: ({m1})({dec(v1)}) = ({m1 + m2})v, so v = {vf} m/s.")
    if d == "medium":
        m1, m2, va, vb = rng.choice([(2, 1, 4, 2), (3, 1, 4, 4), (2, 2, 5, 1), (4, 2, 3, 3), (3, 2, 6, 4), (5, 1, 2, 4), (1, 3, 9, 1)])
        v = F_(m1 * va - m2 * vb, m1 + m2)
        return q(rng, f"A {m1} kg cart moving right at {va} m/s collides head-on with a {m2} kg cart moving "
                      f"left at {vb} m/s. They stick together. What is their velocity after the collision? "
                      f"(Take right as positive.)", v, "m/s",
                 [(F_(m1 * va + m2 * vb, m1 + m2), "The second cart's momentum is negative."),
                  (va - vb, "Momentum, not velocity, is what adds."),
                  (-v if v else 1, "Check which cart has more momentum.")],
                 sub="collisions", tags=["momentum", "collision"],
                 why=f"({m1})({va}) − ({m2})({vb}) = ({m1 + m2})v, so v = {dec(v)} m/s.")
    m1, m2, v1 = rng.choice([(2, 2, 6), (1, 3, 8), (3, 1, 4), (2, 6, 4), (4, 4, 5), (1, 1, 10), (2, 2, 10)])
    vf = m1 * v1 / (m1 + m2)
    lost = 0.5 * m1 * v1 * v1 - 0.5 * (m1 + m2) * vf * vf
    return q(rng, f"A {m1} kg cart moving at {v1} m/s collides with and sticks to a stationary {m2} kg cart. "
                  f"How much kinetic energy is lost in the collision?", lost, "J",
             [(0, "Kinetic energy is not conserved when objects stick together."),
              (0.5 * m1 * v1 * v1, "The carts are still moving afterward."),
              (0.5 * (m1 + m2) * vf * vf, "That is the kinetic energy that remains.")],
             sub="collisions", tags=["momentum", "collision", "energy"],
             why=f"After: v = {dec(vf)} m/s. K before = {dec(0.5 * m1 * v1 * v1)} J, K after = "
                 f"{dec(0.5 * (m1 + m2) * vf * vf)} J, so {dec(lost)} J is lost.")


def mo_explosion(rng, d):
    """Recoil and objects pushing apart."""
    if d == "easy":
        big, small, v = rng.choice([(60, 2, 15), (50, 5, 4), (80, 4, 10), (40, 0.5, 16), (70, 7, 3)])
        rec = small * v / big
        return q(rng, f"A {big} kg skater at rest on frictionless ice throws a {small} kg ball forward at "
                      f"{v} m/s. What is the skater's recoil speed?", rec, "m/s",
                 [(v, "The skater is much more massive than the ball."), (big * v / small, "The heavier object moves more slowly."),
                  (0, "Momentum conservation requires the skater to move backward.")],
                 sub="recoil", tags=["momentum", "recoil"],
                 why=f"Total momentum stays zero: ({big})v = ({small})({v}), so v = {dec(rec)} m/s.")
    m1, m2 = rng.choice([(1, 2), (1, 3), (2, 3), (1, 4), (2, 6), (3, 6)])
    if d == "medium":
        v1 = rng.choice([6, 12])
        v2 = m1 * v1 / m2
        return q(rng, f"Two carts of mass {m1} kg and {m2} kg are held together at rest with a compressed "
                      f"spring between them. When released, the {m1} kg cart moves away at {v1} m/s. What is the "
                      f"speed of the {m2} kg cart?", v2, "m/s",
                 [(v1, "Equal momenta, not equal speeds."), (m2 * v1 / m1, "The heavier cart moves more slowly."),
                  (v1 / 2 if v1 / 2 != v2 else v1 / 4, "Use m₁v₁ = m₂v₂.")],
                 sub="recoil", tags=["momentum", "recoil"],
                 why=f"The total momentum stays zero, so ({m1})({v1}) = ({m2})v₂ and v₂ = {dec(v2)} m/s.")
    m1, m2 = (1, rng.choice([2, 3, 4]))
    return text(rng, f"Two carts of mass m and {m2}m are pushed apart from rest by a spring between them. How "
                     f"do their kinetic energies compare just after they separate?",
                f"The lighter cart has {_times(m2).replace(' as large', ' as much')} kinetic energy",
                [("They have equal kinetic energy", "They have equal momentum magnitudes, not equal kinetic energies."),
                 (f"The heavier cart has {_times(m2).replace(' as large', ' as much')} kinetic energy", "For equal momentum, K = p²/(2m) is larger for the smaller mass."),
                 (f"The lighter cart has {_times(m2 * m2).replace(' as large', ' as much')} kinetic energy", "K = p²/(2m) is inversely proportional to m, not m².")],
                sub="recoil", tags=["momentum", "recoil", "energy"],
                why=f"Their momenta are equal in size. Since K = p²/(2m), the cart with 1/{m2} of the mass has "
                    f"{m2} times the kinetic energy.")


def mo_force_time(rng, d):
    """Impulse from force-time data."""
    f1, t1, f2, t2 = rng.randint(2, 9), rng.randint(1, 4), rng.randint(1, 6), rng.randint(1, 4)
    mass = rng.choice([1, 2, 4, 5])
    stim = table("Net force on a cart during two time intervals", ["Interval", "Net force (N)", "Duration (s)"],
                 [["1", str(f1), str(t1)], ["2", str(f2), str(t2)]])
    imp = f1 * t1 + f2 * t2
    if d == "easy":
        return q(rng, "The table shows the constant net force on a cart during two consecutive intervals. "
                      "What is the impulse delivered during interval 1?", f1 * t1, "N·s",
                 [(f1 / t1 if f1 / t1 != f1 * t1 else f1 + t1, "Impulse is force × time."), (f1 + t1 if f1 + t1 != f1 * t1 else f1 * t1 + 3, "Multiply force by duration."),
                  (imp, "That is the total for both intervals.")],
                 stim=stim, sub="impulse", tags=["momentum", "data"], qtype="data_interpretation",
                 why=f"J = FΔt = ({f1})({t1}) = {f1 * t1} N·s.")
    if d == "medium":
        return q(rng, "The table shows the constant net force on a cart during two consecutive intervals. "
                      "What is the total change in the cart's momentum?", imp, "kg·m/s",
                 [((f1 + f2) * (t1 + t2), "Multiply each force by its own duration, then add."),
                  (f1 * t1, "Include the second interval."), (f1 + f2, "Each force must be multiplied by its duration.")],
                 stim=stim, sub="impulse", tags=["momentum", "data"], qtype="data_interpretation",
                 why=f"Δp = ΣFΔt = ({f1})({t1}) + ({f2})({t2}) = {imp} kg·m/s. This is the area under the "
                     f"force–time graph.")
    return q(rng, f"The table shows the constant net force on a {mass} kg cart during two consecutive "
                  f"intervals. The cart starts from rest. What is its speed at the end of interval 2?",
             imp / mass, "m/s",
             [(imp, "That is the momentum; divide by the mass."), (imp * mass, "v = Δp/m."),
              (f1 * t1 / mass, "Include the second interval.")],
             stim=stim, sub="impulse", tags=["momentum", "data"], qtype="data_interpretation",
             why=f"Δp = ({f1})({t1}) + ({f2})({t2}) = {imp} kg·m/s, so v = {imp}/{mass} = {dec(imp / mass)} m/s.")


def mo_center_of_mass(rng, d):
    """Center of mass."""
    m1, m2 = rng.randint(1, 6), rng.randint(1, 6)
    if d == "easy":
        L = (m1 + m2) * rng.randint(1, 3)
        x = m2 * L / (m1 + m2)
        return q(rng, f"A {m1} kg mass is at x = 0 and a {m2} kg mass is at x = {L} m. Where is the center of "
                      f"mass of the two-mass system?", x, "m",
                 [(L / 2 if L / 2 != x else L, "The center of mass is closer to the heavier mass."),
                  (m1 * L / (m1 + m2) if m1 != m2 else L / 4, "Weight each position by the mass located there."),
                  (L, "It lies between the masses.")],
                 sub="center_of_mass", tags=["momentum", "center_of_mass"],
                 why=f"x_cm = (m₁x₁ + m₂x₂)/(m₁ + m₂) = ({m2})({L})/{m1 + m2} = {dec(x)} m.")
    if d == "medium":
        v1 = rng.randint(3, 9)
        v2, tot = rng.randint(0, v1 - 2), m1 + m2
        vcm = F_(m1 * v1 + m2 * v2, tot)
        return q(rng, f"A {m1} kg cart moves right at {v1} m/s and a {m2} kg cart moves right at {v2} m/s on "
                      f"the same track. What is the velocity of the center of mass of the two-cart system?",
                 vcm, "m/s",
                 [((v1 + v2) / 2 if (v1 + v2) / 2 != vcm else v1, "Weight each velocity by its mass."),
                  (m1 * v1 + m2 * v2, "That is the total momentum; divide by the total mass."),
                  (v1 - v2 if v1 - v2 != vcm else v1 + v2, "Use v_cm = (m₁v₁ + m₂v₂)/(m₁ + m₂).")],
                 sub="center_of_mass", tags=["momentum", "center_of_mass"],
                 why=f"v_cm = (({m1})({v1}) + ({m2})({v2}))/{tot} = {dec(vcm)} m/s.")
    return text(rng, f"Two carts on a frictionless track, with masses {m1} kg and {m2} kg, collide and bounce "
                     f"apart. No external horizontal forces act. What happens to the velocity of the system's "
                     f"center of mass during the collision?", "It stays the same",
                [("It reverses direction", "Only external forces can change the center-of-mass velocity."),
                 ("It becomes zero at the instant of collision", "The total momentum is unchanged throughout."),
                 ("It increases if the collision is elastic", "Elastic or not, internal forces cannot change it.")],
                sub="center_of_mass", tags=["momentum", "center_of_mass"],
                why="The collision forces are internal to the system, so the total momentum, and therefore the "
                    "center-of-mass velocity, does not change.")


_MO_CONCEPTS = {
    "easy": [
        Item("Why does an airbag reduce the force on a passenger during a crash?",
             "It increases the time over which the passenger's momentum changes",
             [("It reduces the passenger's change in momentum", "The passenger still comes to rest, so Δp is the same."),
              ("It reduces the passenger's mass", "The mass is unchanged."),
              ("It increases the impulse on the passenger", "The impulse equals Δp, which is unchanged.")],
             "The impulse FΔt is fixed by the change in momentum; a longer time means a smaller force."),
        Item("Which quantity is conserved in every collision between two objects when no external forces act?",
             "Total momentum",
             [("Total kinetic energy", "Kinetic energy is conserved only in elastic collisions."),
              ("Each object's momentum", "Each object's momentum changes; the total does not."),
              ("Each object's velocity", "The velocities change.")],
             "With no external forces, the total momentum of the system is conserved in any collision."),
        Item("A bowling ball and a tennis ball have the same momentum, which is not zero. How do their speeds compare?",
             "The tennis ball is faster",
             [("The bowling ball is faster", "With p = mv equal, the larger mass has the smaller speed."),
              ("Their speeds are equal", "Equal momenta with different masses need different speeds."),
              ("The tennis ball is at rest", "Then its momentum would be zero.")],
             "For equal momentum, the object with less mass must move faster."),
    ],
    "medium": [
        Item("Two carts collide and stick together. Which statement about the collision is correct?",
             "Momentum is conserved, but kinetic energy is not",
             [("Both momentum and kinetic energy are conserved", "Sticking together is a perfectly inelastic collision."),
              ("Kinetic energy is conserved, but momentum is not", "Momentum is conserved when external forces are negligible."),
              ("Neither is conserved", "Momentum is conserved.")],
             "Perfectly inelastic collisions conserve momentum while dissipating kinetic energy."),
        Item("A ball of clay and a rubber ball of equal mass hit a door at the same speed. The clay sticks and "
             "the rubber ball bounces back. Which delivers the larger impulse to the door?", "The rubber ball",
             [("The clay", "The rubber ball's momentum change is larger because it reverses direction."),
              ("They deliver the same impulse", "Bouncing back means a larger change in momentum."),
              ("Neither delivers an impulse", "Both change momentum, so both deliver an impulse.")],
             "The rubber ball's momentum changes from +mv to nearly −mv, about twice the clay's change."),
        Item("In an elastic collision between two carts, which quantities are conserved for the two-cart system?",
             "Both total momentum and total kinetic energy",
             [("Total momentum only", "Elastic means kinetic energy is conserved as well."),
              ("Total kinetic energy only", "Momentum is conserved too."),
              ("Neither", "Both are conserved.")],
             "An elastic collision conserves both momentum and kinetic energy."),
    ],
    "hard": [
        Item("A cart rolls on a frictionless track while rain falls straight down into it. What happens to the "
             "cart's speed?", "It decreases",
             [("It stays the same", "The cart's mass grows while its horizontal momentum is unchanged."),
              ("It increases", "The rain carries no horizontal momentum."),
              ("It drops to zero immediately", "The speed falls gradually as mass is added.")],
             "Horizontal momentum is conserved while the mass increases, so the speed must fall."),
        Item("A firecracker at rest explodes into three pieces. What is the total momentum of the pieces just "
             "after the explosion?", "Zero",
             [("Equal to the momentum of the largest piece", "The pieces' momenta add as vectors to the initial total."),
              ("Greater than zero, because chemical energy was released", "Released energy changes kinetic energy, not total momentum."),
              ("It depends on the number of pieces", "The total equals the initial momentum, zero.")],
             "The explosion forces are internal, so the total momentum remains what it was: zero."),
        Item("Object A, of mass m, moving at speed v hits identical object B at rest in a head-on elastic "
             "collision. What are their speeds afterward?", "A is at rest and B moves at v",
             [("Both move at v/2", "That is the perfectly inelastic result."),
              ("A rebounds at v and B stays at rest", "That would not conserve momentum."),
              ("A moves at v/2 and B moves at v", "That would not conserve momentum.")],
             "For equal masses in a head-on elastic collision, the objects exchange velocities."),
    ],
}
mo_concepts = authored("mo_concepts", "momentum_concepts", _MO_CONCEPTS, tags=["momentum", "concept"])


# --------------------------------------------------------------------------- Unit 5: Torque and rotational dynamics

def tr_torque(rng, d):
    """Torque from a force."""
    r, force = rng.choice([0.2, 0.25, 0.3, 0.4, 0.5, 0.8, 1.5, 2]), rng.choice([10, 20, 30, 40, 50, 60])
    if d == "easy":
        return q(rng, f"A force of {force} N is applied perpendicular to a wrench, {r} m from the bolt. What is "
                      f"the magnitude of the torque about the bolt?", r * force, "N·m",
                 [(force / r, "Torque is r × F for a perpendicular force."), (force, "Multiply by the lever arm."),
                  (r * force / 2, "A perpendicular force gives the full rF.")],
                 sub="torque", tags=["rotation", "torque"], why=f"τ = rF = ({r})({force}) = {dec(r * force)} N·m.")
    if d == "medium":
        return q(rng, f"A force of {force} N is applied to a door {r} m from its hinges, at an angle of 30° to "
                      f"the plane of the door. What is the magnitude of the torque about the hinges? "
                      f"(sin 30° = 0.5, cos 30° = 0.87)", r * force * 0.5, "N·m",
                 [(r * force, "Only the perpendicular component of the force produces torque."),
                  (round(r * force * 0.87, 2), "Use the sine of the angle between the force and the door."),
                  (force * 0.5, "Multiply by the distance from the hinges.")],
                 sub="torque", tags=["rotation", "torque"],
                 why=f"τ = rF sin θ = ({r})({force})(0.5) = {dec(r * force * 0.5)} N·m.")
    r1, f1, r2, f2 = rng.choice([(0.5, 40, 0.2, 30), (0.4, 50, 0.5, 20), (2, 10, 0.5, 60), (0.3, 60, 0.2, 40),
                                 (1.5, 20, 0.5, 30), (0.8, 25, 0.4, 20), (0.25, 80, 0.5, 30)])
    net = round(abs(r1 * f1 - r2 * f2), 2)
    return q(rng, f"Two forces act on a wheel that is free to turn about its center. A {f1} N force acts "
                  f"tangentially at a radius of {r1} m, turning it counterclockwise. A {f2} N force acts "
                  f"tangentially at a radius of {r2} m, turning it clockwise. What is the magnitude of the net "
                  f"torque?", net, "N·m",
             [(round(r1 * f1 + r2 * f2, 2), "The torques act in opposite senses, so subtract."),
              (abs(f1 - f2), "Multiply each force by its radius first."), (round(r1 * f1, 2), "Include the second torque.")],
             sub="torque", tags=["rotation", "torque"],
             why=f"τ_net = ({r1})({f1}) − ({r2})({f2}) = {dec(r1 * f1)} − {dec(r2 * f2)}, with magnitude "
                 f"{dec(net)} N·m.")


def tr_balance(rng, d):
    """Rotational equilibrium."""
    if d == "easy":
        m1, d1, m2 = rng.choice([(30, 2, 20), (40, 1.5, 30), (20, 3, 30), (50, 1.2, 40), (60, 1, 40), (25, 2, 50), (45, 2, 30)])
        d2 = m1 * d1 / m2
        return q(rng, f"A {m1} kg child sits {d1} m from the pivot of a balanced seesaw. How far from the pivot, "
                      f"on the other side, must a {m2} kg child sit to keep it balanced?", d2, "m",
                 [(d1, "The children have different masses."), (m2 * d1 / m1, "The lighter child must sit farther out."),
                  (d1 + 1, "Balance the torques: m₁d₁ = m₂d₂.")],
                 sub="equilibrium", tags=["rotation", "equilibrium"],
                 why=f"The torques balance: ({m1})({d1}) = ({m2})d, so d = {dec(d2)} m.")
    if d == "medium":
        d1, w1, d2 = rng.choice([(0.2, 60, 0.4), (0.3, 40, 0.4), (0.1, 90, 0.3), (0.25, 80, 0.5), (0.4, 30, 0.3), (0.5, 12, 0.2)])
        w2 = d1 * w1 / d2
        return q(rng, f"A meter stick is balanced on a pivot at its center. A {w1} N weight hangs {d1} m to the "
                      f"left of the pivot. What weight must hang {d2} m to the right of the pivot to keep the "
                      f"stick level?", w2, "N",
                 [(w1, "The distances differ, so the weights must differ."), (d2 * w1 / d1, "The weight farther out must be smaller."),
                  (w1 * (d1 + d2), "Set the two torques equal.")],
                 sub="equilibrium", tags=["rotation", "equilibrium"],
                 why=f"({w1})({d1}) = W({d2}), so W = {dec(w2)} N.")
    L, w, x = rng.choice([(4, 200, 1), (6, 300, 2), (5, 100, 1), (8, 400, 2), (10, 500, 4), (4, 120, 3)])
    wb = rng.choice([100, 200, 400])
    right = (wb * L / 2 + w * x) / L
    return q(rng, f"A uniform {L} m beam weighing {wb} N rests on supports at its two ends. A {w} N crate sits "
                  f"{x} m from the left end. What upward force does the right support exert?", right, "N",
             [(wb + w - right, "That is the force from the left support."), ((wb + w) / 2 if (wb + w) / 2 != right else wb, "The crate is not at the center, so the supports share unequally."),
              (wb + w, "The two supports share the total weight.")],
             sub="equilibrium", tags=["rotation", "equilibrium"],
             why=f"Take torques about the left end: F_R({L}) = ({wb})({dec(L / 2)}) + ({w})({x}), so F_R = "
                 f"{dec(right)} N.")


def tr_kinematics(rng, d):
    """Rotational kinematics."""
    w0, al, t = rng.randint(0, 6), rng.randint(2, 5), rng.randint(2, 5)
    if d == "easy":
        if rng.random() < 0.5:
            r, w = rng.choice([0.2, 0.3, 0.5, 1.5, 2]), rng.randint(2, 12)
            return q(rng, f"A wheel of radius {r} m rotates at {w} rad/s. What is the linear speed of a point on "
                          f"its rim?", r * w, "m/s",
                     [(w / r, "v = rω."), (w, "Multiply by the radius."), (r * w * w, "That is the centripetal acceleration.")],
                     sub="rotational_kinematics", tags=["rotation", "kinematics"],
                     why=f"v = rω = ({r})({w}) = {dec(r * w)} m/s.")
        return q(rng, f"A wheel {'starting from rest' if w0 == 0 else f'spinning at {w0} rad/s'} speeds up with a constant angular acceleration of "
                      f"{al} rad/s² for {t} s. What is its final angular speed?", w0 + al * t, "rad/s",
                 [(al * t, "Add the initial angular speed."), (w0 + al, "Multiply the acceleration by the time."),
                  (w0 * t + al, "Use ω = ω₀ + αt.")],
                 sub="rotational_kinematics", tags=["rotation", "kinematics"],
                 why=f"ω = ω₀ + αt = {w0} + ({al})({t}) = {w0 + al * t} rad/s.")
    if d == "medium":
        t = rng.choice([2, 4])
        th = w0 * t + al * t * t // 2
        return q(rng, f"A wheel {'starting from rest' if w0 == 0 else f'spinning at {w0} rad/s'} speeds up with a constant angular acceleration of "
                      f"{al} rad/s² for {t} s. Through what angle does it turn during this time?", th, "rad",
                 [(w0 * t, "Include the ½αt² term."), (w0 * t + al * t * t, "The second term is ½αt²."),
                  (w0 + al * t, "That is the final angular speed.")],
                 sub="rotational_kinematics", tags=["rotation", "kinematics"],
                 why=f"θ = ω₀t + ½αt² = ({w0})({t}) + ½({al})({t})² = {th} rad.")
    al, k = rng.choice([2, 4, 5]), rng.randint(2, 5)
    w = al * k
    th = al * k * k / 2
    return q(rng, f"A flywheel spinning at {w} rad/s is brought to rest by a constant angular deceleration of "
                  f"{al} rad/s². Through what angle does it turn while stopping?", th, "rad",
             [(w * k, "The average angular speed while stopping is half the initial value."),
              (w * w / al, "ω² = ω₀² − 2αθ has a factor of 2."), (k, "That is the stopping time.")],
             sub="rotational_kinematics", tags=["rotation", "kinematics"],
             why=f"0 = ω₀² − 2αθ, so θ = ω₀²/(2α) = {w}²/(2·{al}) = {dec(th)} rad.")


def tr_newton2(rng, d):
    """Rotational inertia and τ = Iα."""
    if d == "easy":
        inertia, al = rng.choice([0.5, 2, 4, 5, 0.2]), rng.randint(2, 8)
        return q(rng, f"A net torque of {dec(inertia * al)} N·m acts on a wheel with rotational inertia "
                      f"{inertia} kg·m². What is its angular acceleration?", al, "rad/s²",
                 [(inertia * al * inertia, "α = τ/I."), (inertia * al, "Divide by the rotational inertia."),
                  (round(1 / al, 2), "That is I/τ, the reciprocal.")],
                 sub="rotational_dynamics", tags=["rotation", "dynamics"],
                 why=f"α = τ_net/I = {dec(inertia * al)}/{inertia} = {al} rad/s².")
    if d == "medium":
        m1, r1, m2, r2 = rng.randint(1, 5), rng.choice([0.5, 1, 2]), rng.randint(1, 5), rng.choice([1, 2, 3])
        inertia = m1 * r1 * r1 + m2 * r2 * r2
        return q(rng, f"A light rod can rotate about an axis through one point on it. A {m1} kg mass is fixed "
                      f"{r1} m from the axis and a {m2} kg mass is fixed {r2} m from the axis. What is the "
                      f"rotational inertia of the system about the axis?", inertia, "kg·m²",
                 [(m1 * r1 + m2 * r2, "Each distance is squared."), ((m1 + m2) * (r1 + r2) ** 2, "Compute mr² for each mass separately, then add."),
                  (m1 * r1 * r1, "Include the second mass.")],
                 sub="rotational_inertia", tags=["rotation", "inertia"],
                 why=f"I = Σmr² = ({m1})({r1})² + ({m2})({r2})² = {dec(inertia)} kg·m².")
    mass, r, force = rng.choice([(2, 0.5, 10), (4, 0.5, 20), (10, 0.2, 5), (5, 0.4, 10), (8, 0.25, 6), (2, 0.2, 4), (4, 0.25, 8)])
    al = 2 * force / (mass * r)
    return q(rng, f"A string wrapped around the rim of a uniform solid disk (mass {mass} kg, radius {r} m, "
                  f"I = ½MR²) is pulled with a constant force of {force} N. The disk is free to spin about its "
                  f"center. What is its angular acceleration?", al, "rad/s²",
             [(force / (mass * r), "Include the factor of ½ in the disk's rotational inertia."),
              (force * r, "That is the torque; divide by I."), (force / mass, "That would be a linear acceleration.")],
             sub="rotational_dynamics", tags=["rotation", "dynamics"],
             why=f"τ = FR = {dec(force * r)} N·m and I = ½MR² = {dec(0.5 * mass * r * r, 3)} kg·m², so "
                 f"α = τ/I = {dec(al)} rad/s².")


_TR_CONCEPTS = {
    "easy": [
        Item("Why is it easier to open a door by pushing near the edge farthest from the hinges?",
             "The same force produces a larger torque",
             [("The door has less mass there", "The door's mass does not change."),
              ("The force needed for a given torque is larger there", "A longer lever arm needs less force."),
              ("The door's rotational inertia is smaller there", "Rotational inertia is a property of the door, not of where you push.")],
             "Torque is rF, so a larger distance from the hinges gives more torque for the same force."),
        Item("A force acts on a wrench along a line that passes through the bolt. How much torque does it "
             "produce about the bolt?", "Zero",
             [("The maximum possible torque", "Maximum torque needs a perpendicular force."),
              ("Half the maximum torque", "The lever arm is zero."),
              ("It depends on the size of the force", "Any force along that line has zero lever arm.")],
             "The lever arm is zero when the force's line of action passes through the axis."),
        Item("Two wheels have the same mass and radius. Wheel A has its mass concentrated at the rim; wheel B "
             "has its mass spread evenly. Which has the greater rotational inertia?", "Wheel A",
             [("Wheel B", "Mass closer to the axis contributes less."),
              ("They are equal", "The distribution of mass matters, not just the total."),
              ("It depends on how fast they spin", "Rotational inertia does not depend on angular speed.")],
             "Rotational inertia grows with the square of each bit of mass's distance from the axis."),
    ],
    "medium": [
        Item("An object is in equilibrium. Which statement must be true?",
             "The net force and the net torque on it are both zero",
             [("Only the net force must be zero", "A nonzero net torque would give it angular acceleration."),
              ("Only the net torque must be zero", "A nonzero net force would accelerate its center of mass."),
              ("No forces act on it", "Forces can act as long as they balance.")],
             "Equilibrium requires no linear acceleration and no angular acceleration."),
        Item("A figure skater spinning in place pulls her arms in. What happens to her rotational inertia?",
             "It decreases", [("It increases", "Her mass moves closer to the axis."),
                              ("It stays the same", "Rotational inertia depends on how mass is distributed."),
                              ("It becomes zero", "She still has mass away from the axis.")],
             "Bringing mass closer to the axis of rotation lowers the rotational inertia."),
        Item("All points on a rigid rotating disk share which quantity?", "Angular speed",
             [("Linear speed", "Points farther from the axis move faster."),
              ("Centripetal acceleration", "It grows with distance from the axis."),
              ("Distance traveled per second", "That is the linear speed, which varies with radius.")],
             "A rigid body turns as a whole, so every point has the same angular speed."),
    ],
    "hard": [
        Item("The same net torque is applied to a solid disk and to a hoop of equal mass and radius, each "
             "free to spin about its center. Which has the larger angular acceleration?", "The disk",
             [("The hoop", "The hoop's larger rotational inertia gives it the smaller angular acceleration."),
              ("They are equal", "Their rotational inertias differ."),
              ("It depends on the direction of the torque", "Direction sets the sense of rotation, not its size.")],
             "α = τ/I, and the disk (½MR²) has less rotational inertia than the hoop (MR²)."),
        Item("A uniform rod is pivoted at one end and released from a horizontal position. As it swings "
             "downward, what happens to the torque that gravity exerts about the pivot?", "It decreases",
             [("It increases", "The lever arm of the weight shrinks as the rod approaches vertical."),
              ("It stays constant", "The lever arm changes with the rod's angle."),
              ("It is zero throughout", "It is zero only when the rod is vertical.")],
             "The weight's lever arm is largest when the rod is horizontal and falls to zero when it is vertical."),
        Item("A ladder leans against a frictionless wall with its base on rough ground. Which force prevents "
             "the base from sliding away from the wall?", "Static friction from the ground",
             [("The normal force from the ground", "That force is vertical."),
              ("The normal force from the wall", "That force pushes the ladder away from the wall."),
              ("The ladder's weight", "The weight is vertical.")],
             "The wall pushes horizontally on the ladder; only friction at the ground can balance that push."),
    ],
}
tr_concepts = authored("tr_concepts", "rotation_concepts", _TR_CONCEPTS, tags=["rotation", "concept"])


# --------------------------------------------------------------------------- Unit 6: Energy and momentum of rotating systems

def re_kinetic(rng, d):
    """Rotational kinetic energy."""
    inertia, w = rng.choice([0.5, 2, 4, 0.2, 3]), rng.randint(2, 10)
    if d == "easy":
        k = 0.5 * inertia * w * w
        return q(rng, f"A wheel with rotational inertia {inertia} kg·m² spins at {w} rad/s. What is its "
                      f"rotational kinetic energy?", k, "J",
                 [(inertia * w, "That is its angular momentum."), (inertia * w * w, "K = ½Iω²."),
                  (0.5 * inertia * w, "The angular speed is squared.")],
                 sub="rotational_energy", tags=["rotation", "energy"],
                 why=f"K = ½Iω² = ½({inertia})({w})² = {dec(k)} J.")
    mass, v = rng.choice([1, 2, 4, 0.5]), rng.randint(2, 6)
    if d == "medium":
        shape, c, formula = rng.choice([("hoop", 1, "MR²"), ("solid disk", 0.5, "½MR²")])
        k = 0.5 * mass * v * v * (1 + c)
        return q(rng, f"A {mass} kg {shape} (I = {formula}) rolls without slipping at {v} m/s. What is its "
                      f"total kinetic energy?", k, "J",
                 [(0.5 * mass * v * v, "That is only the translational part."),
                  (0.5 * mass * v * v * c, "That is only the rotational part."),
                  (mass * v * v * (1 + c), "Each term carries a factor of ½.")],
                 sub="rolling", tags=["rotation", "energy", "rolling"],
                 why=f"K = ½Mv² + ½Iω² with ω = v/R. The rotational part is {c if c != 0.5 else '½'} × ½Mv², so "
                     f"K = {dec(k)} J.")
    tau, th = rng.choice([4, 5, 10, 20]), rng.randint(2, 10)
    return q(rng, f"A constant net torque of {tau} N·m turns a wheel, initially at rest, through {th} rad. "
                  f"What is the wheel's rotational kinetic energy at that point?", tau * th, "J",
             [(tau * th / 2, "Work by a constant torque is τθ, with no factor of ½."),
              (tau / th if tau / th != tau * th else tau + th, "Work is torque × angle."),
              (tau * th * th, "The angle is not squared.")],
             sub="rotational_energy", tags=["rotation", "energy", "work"],
             why=f"Work done by the torque = τθ = ({tau})({th}) = {tau * th} J, which becomes rotational "
                 f"kinetic energy.")


def re_angular_momentum(rng, d):
    """Angular momentum and its conservation."""
    inertia, w = rng.choice([0.5, 2, 4, 5, 3]), rng.randint(2, 9)
    if d == "easy":
        return q(rng, f"A wheel with rotational inertia {inertia} kg·m² spins at {w} rad/s. What is its "
                      f"angular momentum?", inertia * w, "kg·m²/s",
                 [(0.5 * inertia * w * w, "That is its rotational kinetic energy."), (inertia * w * w, "L = Iω."),
                  (w / inertia, "Multiply, do not divide.")],
                 sub="angular_momentum", tags=["rotation", "angular_momentum"],
                 why=f"L = Iω = ({inertia})({w}) = {dec(inertia * w)} kg·m²/s.")
    if d == "medium":
        i1, i2, w1 = rng.choice([(4, 2, 3), (6, 2, 2), (5, 1, 2), (3, 1, 4), (8, 2, 1.5), (2, 4, 6), (1, 3, 9), (4, 1, 2)])
        w2 = i1 * w1 / i2
        return q(rng, f"A skater spins at {w1} rad/s with rotational inertia {i1} kg·m². She changes her arm "
                      f"position so that her rotational inertia becomes {i2} kg·m². Ignoring friction, what is "
                      f"her new angular speed?", w2, "rad/s",
                 [(w1, "Her angular momentum, not her angular speed, stays constant."),
                  (i2 * w1 / i1, "A smaller rotational inertia means a larger angular speed, and vice versa."),
                  (round(w1 * (i1 / i2) ** 0.5, 2), "Angular momentum Iω is conserved, not ½Iω².")],
                 sub="angular_momentum", tags=["rotation", "angular_momentum", "conservation"],
                 why=f"I₁ω₁ = I₂ω₂, so ω₂ = ({i1})({w1})/{i2} = {dec(w2)} rad/s.")
    inertia, mass, r, w0 = rng.choice([(200, 50, 2, 3), (300, 25, 2, 4), (100, 25, 2, 2), (150, 50, 1, 4),
                                       (400, 100, 2, 1), (120, 30, 2, 2), (90, 10, 3, 2)])
    w = inertia * w0 / (inertia + mass * r * r)
    return q(rng, f"A playground merry-go-round (I = {inertia} kg·m²) spins freely at {w0} rad/s. A {mass} kg "
                  f"child standing beside it steps onto its edge, {r} m from the center, with no initial "
                  f"motion around the axis. What is the new angular speed?", w, "rad/s",
             [(w0, "The child adds rotational inertia, so the spin slows."),
              (round(inertia * w0 / (inertia + mass * r), 2), "The child's rotational inertia is mr²."),
              (inertia * w0 / (mass * r * r) if inertia * w0 / (mass * r * r) != w else w0 / 2, "Add the child's rotational inertia to the merry-go-round's.")],
             sub="angular_momentum", tags=["rotation", "angular_momentum", "conservation"],
             why=f"Iω₀ = (I + mr²)ω, so ω = ({inertia})({w0})/({inertia} + {mass * r * r}) = {dec(w)} rad/s.")


def re_rolling(rng, d):
    """Rolling down inclines."""
    if d == "easy":
        h, v = rng.choice([(0.9, 3), (1.6, 4), (2.5, 5), (3.6, 6), (4.9, 7), (10, 10), (0.4, 2), (6.4, 8)])
        return q(rng, f"A hoop (I = MR²) starts from rest and rolls without slipping down a hill of height "
                      f"{h} m. What is the speed of its center at the bottom? {USE_G}", v, "m/s",
                 [(round((2 * G * h) ** 0.5, 2), "That is the speed of an object that slides without rotating."),
                  (G * h, "Take the square root: v² = gh."), (round(v / 2, 2), "For a hoop, Mgh = Mv².")],
                 sub="rolling", tags=["rotation", "rolling", "energy"],
                 why=f"Mgh = ½Mv² + ½(MR²)(v/R)² = Mv², so v = √(gh) = √({dec(G * h)}) = {v} m/s.")
    if d == "medium":
        h, v = rng.choice([(0.3, 2), (1.2, 4), (2.7, 6), (4.8, 8), (7.5, 10), (0.075, 1)])
        return q(rng, f"A solid disk (I = ½MR²) starts from rest and rolls without slipping down a hill of "
                      f"height {h} m. What is the speed of its center at the bottom? {USE_G}", v, "m/s",
                 [(round((2 * G * h) ** 0.5, 2), "That ignores rotational kinetic energy."),
                  (round((G * h) ** 0.5, 2), "That is the result for a hoop."), (round(4 * G * h / 3, 2), "Take the square root.")],
                 sub="rolling", tags=["rotation", "rolling", "energy"],
                 why=f"Mgh = ½Mv² + ½(½MR²)(v/R)² = ¾Mv², so v = √(4gh/3) = √({dec(4 * G * h / 3)}) = {v} m/s.")
    kind = rng.choice(["race", "frictionless", "mass"])
    if kind == "race":
        return text(rng, "A solid sphere, a solid disk and a hoop, all of the same mass and radius, are "
                         "released from rest at the top of a ramp and roll without slipping. In what order do "
                         "they reach the bottom?", "Sphere, then disk, then hoop",
                    [("Hoop, then disk, then sphere", "The hoop puts the largest share of its energy into rotation, so it is slowest."),
                     ("They arrive together", "Their different mass distributions give different speeds."),
                     ("Disk, then sphere, then hoop", "The sphere has the smallest rotational inertia for its mass and radius.")],
                    sub="rolling", tags=["rotation", "rolling"],
                    why="The smaller the rotational inertia (sphere ⅖MR², disk ½MR², hoop MR²), the larger the "
                        "share of energy that goes into translation, and the sooner the object arrives.")
    if kind == "frictionless":
        return text(rng, "A block slides down a frictionless ramp while a ball of the same mass rolls without "
                         "slipping down an identical ramp with friction. Both start from rest at the same "
                         "height. Which reaches the bottom with the greater speed?", "The block",
                    [("The ball", "Part of the ball's energy goes into rotation."),
                     ("They have the same speed", "The ball shares its energy between translation and rotation."),
                     ("It depends on their mass", "The mass cancels in both cases.")],
                    sub="rolling", tags=["rotation", "rolling"],
                    why="All of the block's potential energy becomes translational kinetic energy; the ball's is "
                        "split between translation and rotation.")
    return text(rng, "Two solid disks roll without slipping down the same ramp from rest. Disk B has twice the "
                     "mass and twice the radius of disk A. How do their speeds at the bottom compare?",
                "They are equal",
                [("Disk A is faster", "Mass and radius cancel for objects of the same shape."),
                 ("Disk B is faster", "Mass and radius cancel for objects of the same shape."),
                 ("Disk B is twice as fast", "The speed depends only on the shape and the height.")],
                sub="rolling", tags=["rotation", "rolling"],
                why="For any solid disk, Mgh = ¾Mv², so v = √(4gh/3) regardless of mass or radius.")


def re_orbits(rng, d):
    """Satellites and orbits."""
    if d == "easy":
        r1, v1, r2 = rng.choice([(2, 12, 6), (1, 20, 4), (3, 8, 4), (2, 9, 3), (1, 30, 5), (4, 6, 8), (2, 15, 5)])
        v2 = r1 * v1 / r2
        return q(rng, f"A comet moves at {v1} km/s at its closest point to a star, {r1} AU away. At its "
                      f"farthest point it is {r2} AU from the star. Its velocity is perpendicular to the line to "
                      f"the star at both points. What is its speed at the farthest point?", v2, "km/s",
                 [(v1, "It slows as it moves away."), (r2 * v1 / r1, "It moves more slowly when farther away."),
                  (round(v1 * (r1 / r2) ** 0.5, 2), "Angular momentum mvr is conserved, so v is proportional to 1/r here.")],
                 sub="orbits", tags=["rotation", "orbits", "angular_momentum"],
                 why=f"Angular momentum is conserved: r₁v₁ = r₂v₂, so v₂ = ({r1})({v1})/{r2} = {dec(v2)} km/s.")
    k = rng.choice([4, 9, 16])
    root = int(k ** 0.5)
    if d == "medium":
        return text(rng, f"A satellite in a circular orbit moves to a new circular orbit with {k} times the "
                         f"radius. How does its new orbital speed compare with the original?",
                    f"1/{root} as large",
                    [(f"1/{k} as large", "v = √(GM/r) depends on the square root of the radius."),
                     (f"{root} times as large", "Satellites in larger orbits move more slowly."),
                     ("The same", "Orbital speed depends on the radius.")],
                    sub="orbits", tags=["rotation", "orbits"],
                    why=f"GMm/r² = mv²/r gives v = √(GM/r). Multiplying r by {k} divides v by √{k} = {root}.")
    k = rng.choice([4, 9])
    return text(rng, f"A moon orbits a planet in a circle with period T. A second moon orbits the same planet "
                     f"in a circle with {k} times the radius. What is the second moon's period?",
                f"{int(k ** 1.5)}T",
                [(f"{k}T", "T² is proportional to r³, so T grows faster than r."),
                 (f"{int(k ** 0.5)}T", "Use T² ∝ r³."), (f"{k * k}T", "T is proportional to r^(3/2), not r².")],
                sub="orbits", tags=["rotation", "orbits"],
                why=f"T² ∝ r³, so T ∝ r^(3/2). Multiplying r by {k} multiplies T by {k}^(3/2) = {int(k ** 1.5)}.")


def re_angular_impulse(rng, d):
    """Torque changes angular momentum."""
    tau, t = rng.choice([2, 4, 5, 6, 10]), rng.randint(2, 6)
    if d == "easy":
        return q(rng, f"A constant net torque of {tau} N·m acts on a wheel for {t} s. By how much does the "
                      f"wheel's angular momentum change?", tau * t, "kg·m²/s",
                 [(tau / t if tau / t != tau * t else tau + t, "ΔL = τΔt."), (tau, "Multiply by the time."),
                  (tau * t / 2, "For a constant torque, ΔL = τΔt.")],
                 sub="angular_impulse", tags=["rotation", "angular_momentum"],
                 why=f"ΔL = τΔt = ({tau})({t}) = {tau * t} kg·m²/s.")
    inertia = rng.choice([2, 4, 5, 10])
    if d == "medium":
        w = tau * t / inertia
        return q(rng, f"A constant net torque of {tau} N·m acts for {t} s on a wheel (I = {inertia} kg·m²) "
                      f"that starts at rest. What is its final angular speed?", w, "rad/s",
                 [(tau * t, "That is the angular momentum; divide by I."), (tau / inertia, "That is the angular acceleration; multiply by the time."),
                  (tau * t * inertia, "ω = ΔL/I.")],
                 sub="angular_impulse", tags=["rotation", "angular_momentum"],
                 why=f"ΔL = τΔt = {tau * t} kg·m²/s, and ω = L/I = {tau * t}/{inertia} = {dec(w)} rad/s.")
    w0 = rng.randint(4, 12)
    tstop = inertia * w0 / tau
    return q(rng, f"A wheel (I = {inertia} kg·m²) spins at {w0} rad/s. A brake applies a constant torque of "
                  f"{tau} N·m opposing the rotation. How long does the wheel take to stop?", tstop, "s",
             [(w0 / tau, "Include the rotational inertia: L = Iω."), (inertia * w0 * tau, "Δt = ΔL/τ."),
              (inertia * w0, "That is the angular momentum; divide by the torque.")],
             sub="angular_impulse", tags=["rotation", "angular_momentum"],
             why=f"L = Iω = ({inertia})({w0}) = {inertia * w0} kg·m²/s. Δt = L/τ = {inertia * w0}/{tau} = "
                 f"{dec(tstop)} s.")


# --------------------------------------------------------------------------- Unit 7: Oscillations

_SPRINGS = [(1, 25, "0.4π"), (1, 100, "0.2π"), (4, 25, "0.8π"), (9, 100, "0.6π"), (1, 4, "π"), (4, 100, "0.4π"),
            (2, 50, "0.4π"), (0.5, 50, "0.2π"), (4, 16, "π"), (9, 25, "1.2π"), (1, 16, "0.5π"), (0.25, 100, "0.1π")]
_PENDULUMS = [(2.5, "π"), (0.4, "0.4π"), (0.9, "0.6π"), (1.6, "0.8π"), (10, "2π"), (0.1, "0.2π"), (3.6, "1.2π")]


def _period_slips(ratio, top, under):
    """Wrong periods, as multiples of π, for T = 2π√(top/under), each with the slip that gives it."""
    root = ratio ** 0.5
    return [(_pi_times(round(x, 2)), note) if isinstance(x, float) else (x, note) for x, note in ((root, "The period is 2π times the root. The factor of 2 is missing."), (2 * ratio, f"Take the square root of {top}/{under}."),
            (2 / root, f"Upside down: {top} goes on top and {under} underneath."), (4 * root, "The period is 2π times the root, not 4π times it."), (dec(2 * root, 3), "The π is missing."))]


def os_spring(rng, d):
    """Mass on a spring."""
    if d == "easy":
        thing, periods = rng.choice([("mass on a spring", (0.2, 0.25, 0.4, 0.5, 0.8, 1.25, 2)), ("pendulum", (0.8, 1.25, 2, 2.5, 4, 5)),
                                     ("buoy bobbing on a lake", (1.25, 2, 2.5, 4, 5)), ("vibrating reed", (0.01, 0.02, 0.04, 0.05, 0.1)),
                                     ("tall building swaying in the wind", (4, 5, 8, 10))])
        period = rng.choice(periods)
        return q(rng, f"A {thing} completes one full oscillation every {period} s. What is the "
                      f"frequency of the oscillation?", 1 / period, "Hz",
                 [(period, "Frequency is the reciprocal of the period."), (round(6.28 / period, 2), "That is the angular frequency, in rad/s."),
                  (period * 2, "f = 1/T.")],
                 sub="period_frequency", tags=["oscillations"], why=f"f = 1/T = 1/{period} = {dec(1 / period)} Hz.")
    if d == "medium":
        period = rng.choice([0.5, 1, 1.5, 2, 3])
        what, factor, right = rng.choice([("mass is replaced by one four times as large", 4, 2),
                                          ("spring is replaced by one with four times the spring constant", 4, 0.5),
                                          ("mass is replaced by one nine times as large", 9, 3),
                                          ("amplitude is doubled", 2, 1)])
        why = {2: "Quadrupling the mass doubles the period, since T is proportional to √m.",
               0.5: "Quadrupling k halves the period, since T is proportional to 1/√k.",
               3: "Nine times the mass triples the period, since T is proportional to √m.",
               1: "The period of a mass on a spring does not depend on amplitude."}[right]
        return q(rng, f"A mass on a spring oscillates with a period of {period} s. The {what}. What is the new "
                      f"period?", period * right, "s",
                 [(period * factor, "The period depends on the square root, not directly."),
                  (period / factor, "Check whether the change slows or speeds the oscillation."),
                  (period if right != 1 else period / 2, "This change does affect the period." if right != 1 else "Amplitude does not affect the period.")],
                 sub="spring_period", tags=["oscillations", "spring"], why="T = 2π√(m/k). " + why)
    mass, k, right = rng.choice(_SPRINGS)
    return text(rng, f"A {mass} kg block attached to a spring (k = {k} N/m) oscillates on a frictionless "
                     f"surface. What is the period of the motion?", f"{right} s",
                [(f"{a} s", note) for a, note in _period_slips(mass / k, "m", "k") if a != right],
                sub="spring_period", tags=["oscillations", "spring"],
                why=f"T = 2π√(m/k) = 2π√({mass}/{k}) = {right} s.")


def os_pendulum(rng, d):
    """Simple pendulum."""
    if d == "easy":
        which = rng.choice(["longer", "mass", "amp", "g"])
        prompt, right = {
            "longer": ("Which change would increase the period of a simple pendulum?", "Making the string longer"),
            "mass": ("A simple pendulum's bob is replaced with one of twice the mass. What happens to the period?", "It stays the same"),
            "amp": ("A simple pendulum is released from a slightly larger (but still small) angle. What happens to its period?", "It stays the same"),
            "g": ("A simple pendulum is taken to the Moon, where g is smaller. What happens to its period?", "It increases"),
        }[which]
        wrong = {"longer": [("Using a heavier bob", "The period does not depend on mass."),
                            ("Releasing it from a smaller angle", "For small angles the period does not depend on amplitude."),
                            ("Moving it to a planet with larger g", "Larger g shortens the period.")],
                 "mass": [("It doubles", "T = 2π√(L/g) has no mass in it."), ("It halves", "T = 2π√(L/g) has no mass in it."),
                          ("It increases by a factor of √2", "T = 2π√(L/g) has no mass in it.")],
                 "amp": [("It increases noticeably", "For small angles the period is independent of amplitude."),
                         ("It decreases noticeably", "For small angles the period is independent of amplitude."),
                         ("It doubles", "For small angles the period is independent of amplitude.")],
                 "g": [("It decreases", "A weaker restoring force means slower swings."), ("It stays the same", "The period depends on g."),
                       ("It becomes zero", "The pendulum still swings, only more slowly.")]}[which]
        return text(rng, prompt, right, wrong, sub="pendulum", tags=["oscillations", "pendulum"],
                    why="T = 2π√(L/g): the period depends only on the length and on g.")
    if d == "medium":
        length, right = rng.choice(_PENDULUMS)
        return text(rng, f"What is the period of a simple pendulum of length {length} m? {USE_G}", f"{right} s",
                    [(f"{a} s", note) for a, note in _period_slips(length / 10, "L", "g") if a != right],
                    sub="pendulum", tags=["oscillations", "pendulum"],
                    why=f"T = 2π√(L/g) = 2π√({length}/10) = {right} s.")
    period = rng.choice([1, 1.5, 2, 3])
    what, mult = rng.choice([("its length is made four times as long", 2), ("its length is made nine times as long", 3),
                             ("it is moved to a planet where g is one-fourth as large", 2),
                             ("its length is reduced to one-fourth", 0.5),
                             ("it is moved to a planet where g is four times as large", 0.5)])
    return q(rng, f"A simple pendulum has a period of {period} s. What is its period if {what}?", period * mult, "s",
             [(period * mult * mult, "The period depends on the square root of L/g."),
              (period, "This change does affect the period."), (period / mult, "Check whether the change lengthens or shortens the period.")],
             sub="pendulum", tags=["oscillations", "pendulum"],
             why=f"T = 2π√(L/g), so the period is multiplied by {dec(mult)}: {dec(period * mult)} s.")


def os_energy(rng, d):
    """Energy in simple harmonic motion."""
    mass, k, amp, vmax = rng.choice([(1, 100, 0.2, 2), (2, 200, 0.1, 1), (0.5, 200, 0.1, 2), (1, 400, 0.1, 2),
                                     (0.25, 100, 0.2, 4), (2, 50, 0.4, 2), (4, 100, 0.5, 2.5), (1, 25, 0.5, 2.5)])
    if d == "easy":
        e = 0.5 * k * amp * amp
        return q(rng, f"A block on a spring (k = {k} N/m) oscillates with amplitude {amp} m on a frictionless "
                      f"surface. What is the total mechanical energy of the oscillator?", e, "J",
                 [(k * amp, "That is the maximum spring force."), (k * amp * amp, "E = ½kA²."),
                  (0.5 * k * amp, "The amplitude is squared.")],
                 sub="shm_energy", tags=["oscillations", "energy"],
                 why=f"E = ½kA² = ½({k})({amp})² = {dec(e)} J.")
    if d == "medium":
        return q(rng, f"A {mass} kg block on a spring (k = {k} N/m) oscillates with amplitude {amp} m on a "
                      f"frictionless surface. What is the block's maximum speed?", vmax, "m/s",
                 [(k * amp / mass, "Use ½kA² = ½mv²."), (round(vmax * vmax, 2), "Take the square root."),
                  (amp * k, "v_max = A√(k/m).")],
                 sub="shm_energy", tags=["oscillations", "energy"],
                 why=f"½kA² = ½mv², so v_max = A√(k/m) = ({amp})√({k}/{mass}) = {dec(vmax)} m/s.")
    w, amp, x = rng.choice([(10, 0.5, 0.3), (10, 0.5, 0.4), (20, 0.05, 0.03), (4, 0.5, 0.3), (5, 1, 0.6), (2, 0.5, 0.4), (20, 0.1, 0.06)])
    v = round(w * (amp * amp - x * x) ** 0.5, 3)
    return q(rng, f"A block on a spring oscillates with amplitude {amp} m and angular frequency {w} rad/s. "
                  f"What is its speed when it is {x} m from equilibrium?", v, "m/s",
             [(w * amp, "That is the maximum speed, reached at equilibrium."), (round(w * x, 3), "Use v = ω√(A² − x²)."),
              (round(w * (amp - x), 3), "Energy involves squares: v = ω√(A² − x²).")],
             sub="shm_energy", tags=["oscillations", "energy"],
             why=f"Energy conservation gives v = ω√(A² − x²) = ({w})√({amp}² − {x}²) = {dec(v, 3)} m/s.")


def _pi_times(x):
    """A multiple of π: 0.1π, 2π, and plain π for 1."""
    s = dec(x, 3)
    return "π" if s == "1" else f"{s}π"


def os_equation(rng, d):
    """Reading x(t) = A cos(ωt)."""
    amp, f = rng.choice([0.1, 0.2, 0.3, 0.5, 0.05]), rng.choice([0.5, 1, 2, 4, 5])
    wtxt = _pi_times(2 * f)
    eq = f"x(t) = {amp} cos({wtxt}t), with x in meters and t in seconds"
    if d == "easy":
        return q(rng, f"The position of an oscillating block is {eq}. What is the amplitude of the motion?",
                 amp, "m",
                 [(2 * amp, "That is the full distance between the two extremes."), (f * 2, "That is the number multiplying π in the angular frequency."),
                  (amp / 2, "The amplitude is the coefficient of the cosine.")],
                 sub="shm_equation", tags=["oscillations", "equation"],
                 why=f"In x = A cos(ωt), the amplitude A is the coefficient: {amp} m.")
    if d == "medium":
        if rng.random() < 0.5:
            return q(rng, f"The position of an oscillating block is {eq}. What is the period of the motion?",
                     1 / f, "s",
                     [(f, "That is the frequency."), (2 * f, "ω = 2π/T, so T = 2π/ω."), (round(1 / (2 * f), 3), "T = 2π/ω.")],
                     sub="shm_equation", tags=["oscillations", "equation"],
                     why=f"ω = {wtxt} rad/s and T = 2π/ω = {dec(1 / f)} s.")
        return q(rng, f"The position of an oscillating block is {eq}. What is the frequency of the motion?",
                 f, "Hz",
                 [(1 / f if f != 1 else 2, "That is the period."), (2 * f, "ω = 2πf, so f = ω/(2π)."), (f / 2 if f != 1 else 0.5, "f = ω/(2π).")],
                 sub="shm_equation", tags=["oscillations", "equation"],
                 why=f"ω = {wtxt} rad/s and f = ω/(2π) = {dec(f)} Hz.")
    vtxt = _pi_times(amp * 2 * f)
    alts = [(_pi_times(2 * f), "That is ω, in rad/s. Multiply it by the amplitude."), (_pi_times(amp * f), "That uses half of ω. The number in front of t is all of ω."), (dec(amp, 3), "That is the amplitude, in meters. Multiply it by ω."),
            (dec(amp * 2 * f, 3), f"The π belongs to ω: ω = {wtxt} rad/s."), (_pi_times(2 * f / amp), "Multiply ω by the amplitude; do not divide.")]
    return text(rng, f"The position of an oscillating block is {eq}. What is the block's maximum speed?",
                f"{vtxt} m/s", [(f"{a} m/s", note) for a, note in alts if a != vtxt],
                sub="shm_equation", tags=["oscillations", "equation"],
                why=f"v_max = Aω = ({amp})({wtxt}) = {vtxt} m/s.")


_OS_CONCEPTS = {
    "easy": [
        Item("A block on a spring oscillates between x = −A and x = +A. Where is its speed greatest?",
             "At x = 0", [("At x = +A", "It is momentarily at rest at the turning points."),
                          ("At x = −A", "It is momentarily at rest at the turning points."),
                          ("Its speed is the same everywhere", "Its speed changes continuously.")],
             "At equilibrium all the energy is kinetic, so the speed is greatest there."),
        Item("A block on a spring oscillates between x = −A and x = +A. Where is the magnitude of its "
             "acceleration greatest?", "At x = ±A",
             [("At x = 0", "The spring force, and so the acceleration, is zero at equilibrium."),
              ("At x = ±A/2", "The force keeps growing out to the turning points."),
              ("It is the same everywhere", "The spring force varies with position.")],
             "The restoring force kx is largest at maximum displacement."),
        Item("What must be true of the net force on an object for it to undergo simple harmonic motion?",
             "It is proportional to the displacement from equilibrium and directed toward equilibrium",
             [("It is constant in size and direction", "A constant force gives constant acceleration, not oscillation."),
              ("It is proportional to the object's speed", "That describes a drag force."),
              ("It is zero", "Zero net force gives constant velocity.")],
             "Simple harmonic motion requires a linear restoring force, F = −kx."),
    ],
    "medium": [
        Item("A block on a spring is at x = +A/2 and moving toward x = +A. Which statement describes its "
             "energy at this instant?", "Its kinetic energy is decreasing and its potential energy is increasing",
             [("Its kinetic energy is increasing and its potential energy is decreasing", "It is moving away from equilibrium, so it is slowing down."),
              ("Both are increasing", "Their sum is constant."), ("Both are constant", "Energy is being exchanged between the two forms.")],
             "Moving away from equilibrium, the spring stretches further and the block slows."),
        Item("The amplitude of a mass–spring oscillator is doubled. What happens to its total mechanical energy?",
             "It becomes four times as large",
             [("It doubles", "E = ½kA² depends on the square of the amplitude."),
              ("It stays the same", "A larger amplitude stores more energy."),
              ("It becomes half as large", "A larger amplitude stores more energy.")],
             "E = ½kA², so doubling A quadruples E."),
        Item("How long does an oscillator with period T take to move from maximum displacement to the "
             "equilibrium position?", "T/4",
             [("T/2", "That is the time between the two extremes."), ("T", "That is a full cycle."),
              ("T/8", "From an extreme to equilibrium is one quarter of a cycle.")],
             "A full cycle is four such segments: extreme, equilibrium, other extreme, equilibrium, back."),
    ],
    "hard": [
        Item("A mass hangs at rest from a vertical spring and is then pulled down and released. Compared with "
             "the same mass and spring oscillating horizontally on a frictionless surface, the period is",
             "the same", [("longer, because gravity opposes the motion", "Gravity only shifts the equilibrium position."),
                          ("shorter, because gravity adds to the restoring force", "Gravity only shifts the equilibrium position."),
                          ("dependent on the amplitude", "The period of a mass on a spring is independent of amplitude.")],
             "Gravity shifts the equilibrium point but the net restoring force is still −kx, so T = 2π√(m/k)."),
        Item("A position–time graph for an oscillator shows 5 complete cycles in 2 s, with the position "
             "ranging from −3 cm to +3 cm. What are the amplitude and frequency?", "3 cm and 2.5 Hz",
             [("6 cm and 2.5 Hz", "The amplitude is measured from equilibrium, not peak to peak."),
              ("3 cm and 0.4 Hz", "0.4 s is the period; the frequency is its reciprocal."),
              ("6 cm and 0.4 Hz", "Amplitude is half the peak-to-peak range, and frequency is cycles per second.")],
             "Amplitude is the maximum displacement from equilibrium (3 cm); frequency = 5 cycles / 2 s = 2.5 Hz."),
        Item("At what position does a mass–spring oscillator with amplitude A have equal kinetic and "
             "potential energy?", "At x = A/√2",
             [("At x = A/2", "There the potential energy is only one-fourth of the total."),
              ("At x = 0", "There all the energy is kinetic."), ("At x = A", "There all the energy is potential.")],
             "½kx² = ½(½kA²) gives x = A/√2."),
    ],
}
os_concepts = authored("os_concepts", "shm_concepts", _OS_CONCEPTS, tags=["oscillations", "concept"])


# --------------------------------------------------------------------------- Unit 8: Fluids

RHO_W = "The density of water is 1,000 kg/m³."


def fl_pressure(rng, d):
    """Density and pressure."""
    if d == "easy":
        if rng.random() < 0.5:
            vol, rho = rng.choice([0.002, 0.004, 0.005, 0.01, 0.02]), rng.choice([500, 800, 2000, 2700, 8000])
            return q(rng, f"A solid block has a volume of {vol} m³ and a mass of {dec(vol * rho)} kg. What is "
                          f"its density?", rho, "kg/m³",
                     [(rho * 10, "Check the decimal places."), (vol * rho, "Divide the mass by the volume."),
                      (rho / 10, "Check the decimal places.")],
                     sub="density", tags=["fluids", "density"],
                     why=f"ρ = m/V = {dec(vol * rho)}/{vol} = {rho} kg/m³.")
        force, area = rng.choice([200, 400, 600, 1000]), rng.choice([0.01, 0.02, 0.05, 0.1, 0.5])
        return q(rng, f"A force of {force} N presses evenly on a surface of area {area} m². What pressure does "
                      f"it exert?", force / area, "Pa",
                 [(force * area, "Pressure is force divided by area."), (force, "Divide by the area."),
                  (force / area / 10, "Check the decimal places.")],
                 sub="pressure", tags=["fluids", "pressure"], why=f"P = F/A = {force}/{area} = {dec(force / area)} Pa.")
    h = rng.choice([0.5, 1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30])
    if d == "medium":
        return q(rng, f"What is the gauge pressure (the pressure due to the water alone) at a depth of {h} m in "
                      f"a lake? {RHO_W} {USE_G}", 10 * h, "kPa",
                 [(10 * h + 100, "That adds atmospheric pressure, giving the absolute pressure."), (h, "P = ρgh = (1,000)(10)h Pa."),
                  (100 * h, "ρg = 10,000 Pa per meter, or 10 kPa per meter.")],
                 sub="pressure", tags=["fluids", "pressure"],
                 why=f"P = ρgh = (1,000)(10)({h}) = {dec(10000 * h)} Pa = {dec(10 * h)} kPa.")
    return q(rng, f"What is the absolute pressure at a depth of {h} m in a lake open to the atmosphere? "
                  f"Atmospheric pressure is 100 kPa. {RHO_W} {USE_G}", 100 + 10 * h, "kPa",
             [(10 * h, "That is the gauge pressure; add atmospheric pressure."), (100 + h, "Each meter of water adds 10 kPa."),
              (100 * h, "P = P₀ + ρgh.")],
             sub="pressure", tags=["fluids", "pressure"],
             why=f"P = P₀ + ρgh = 100 kPa + {dec(10 * h)} kPa = {dec(100 + 10 * h)} kPa.")


def fl_buoyancy(rng, d):
    """Archimedes' principle."""
    if d == "easy":
        vol = rng.choice([0.0005, 0.001, 0.0015, 0.002, 0.003, 0.004, 0.005, 0.006, 0.008, 0.01, 0.02, 0.05])
        return q(rng, f"A {rng.choice(['rock', 'brick', 'metal casting', 'stone'])} of volume {vol} m³ is completely submerged in water. What is the buoyant force "
                      f"on it? {RHO_W} {USE_G}", 10000 * vol, "N",
                 [(1000 * vol, "The buoyant force is the weight, not the mass, of the displaced water."),
                  (5000 * vol, "F = ρVg, with no factor of ½."), (100000 * vol, "Check the powers of ten.")],
                 sub="buoyancy", tags=["fluids", "buoyancy"],
                 why=f"F_b = ρ_water V g = (1,000)({vol})(10) = {dec(10000 * vol)} N.")
    if d == "medium":
        rho = 50 * rng.randint(2, 19)
        return q(rng, f"A block of density {rho} kg/m³ floats in water. What percentage of the block's volume "
                      f"is below the water surface? {RHO_W}", rho / 10, "%",
                 [(100 - rho / 10, "That is the fraction above the surface."), (100, "It floats partly above the surface."),
                  (rho / 20, "The submerged fraction is ρ_block/ρ_water.")],
                 sub="buoyancy", tags=["fluids", "buoyancy", "floating"],
                 why=f"Floating means the weight of displaced water equals the block's weight, so the submerged "
                     f"fraction is ρ_block/ρ_water = {rho}/1,000 = {dec(rho / 10)}%.")
    vol = rng.choice([0.0005, 0.001, 0.0015, 0.002, 0.003, 0.004])
    mass = round(vol * rng.choice([2000, 2500, 4000, 5000, 8000]), 2)
    mass = int(mass) if mass == int(mass) else mass
    app = mass * G - 10000 * vol
    return q(rng, f"A {mass} kg metal block of volume {vol} m³ hangs from a string and is completely submerged "
                  f"in water. What is the tension in the string? {RHO_W} {USE_G}", app, "N",
             [(mass * G, "The buoyant force supports part of the weight."), (10000 * vol, "That is the buoyant force alone."),
              (mass * G + 10000 * vol, "The buoyant force acts upward, reducing the tension.")],
             sub="buoyancy", tags=["fluids", "buoyancy"],
             why=f"T + F_b = mg, with F_b = (1,000)({vol})(10) = {dec(10000 * vol)} N. So T = {dec(mass * G)} − "
                 f"{dec(10000 * vol)} = {dec(app)} N.")


def fl_continuity(rng, d):
    """Flow rate and the continuity equation."""
    small, k = rng.randint(2, 6), rng.choice([2, 3, 4])
    a1, a2 = (small * k, small) if rng.random() < 0.6 else (small, small * k)
    v1 = rng.choice([0.5, 1, 1.5, 2, 2.5, 3]) * (1 if a1 > a2 else k)
    v2 = a1 * v1 / a2
    if d == "easy":
        return q(rng, f"Water flows at {v1} m/s through a pipe section of cross-sectional area {a1} cm². The "
                      f"pipe then changes to a cross-sectional area of {a2} cm². What is the water's speed in "
                      f"the second section?", v2, "m/s",
                 [(v1, "The speed changes when the area changes."), (a2 * v1 / a1, "A narrower pipe means faster flow, and a wider pipe slower flow."),
                  (v1 + abs(a1 - a2), "Use A₁v₁ = A₂v₂.")],
                 sub="continuity", tags=["fluids", "continuity"],
                 why=f"A₁v₁ = A₂v₂, so v₂ = ({a1})({v1})/{a2} = {dec(v2)} m/s.")
    if d == "medium":
        k = rng.choice([2, 3])
        narrow = rng.random() < 0.5
        right = f"It becomes {_times(k * k).replace(' as large', ' as fast')}" if narrow else f"It becomes 1/{k * k} as fast"
        other = f"It becomes 1/{k * k} as fast" if narrow else f"It becomes {_times(k * k).replace(' as large', ' as fast')}"
        lin = f"It becomes {_times(k).replace(' as large', ' as fast')}" if narrow else f"It becomes 1/{k} as fast"
        return text(rng, f"Water flows through a pipe whose diameter "
                         f"{'narrows to 1/' + str(k) + ' of' if narrow else 'widens to ' + str(k) + ' times'} "
                         f"its original value. What happens to the speed of the water?", right,
                    [(lin, "The cross-sectional area depends on the square of the diameter."),
                     (other, "Narrower pipes carry faster flow; wider pipes carry slower flow."),
                     ("It stays the same", "The same volume must pass each point every second.")],
                    sub="continuity", tags=["fluids", "continuity"],
                    why=f"Area is proportional to diameter², so the area changes by a factor of {k * k}, and by "
                        f"A₁v₁ = A₂v₂ the speed changes by the same factor in the opposite sense.")
    area, v, t = rng.choice([0.0005, 0.001, 0.002, 0.004]), rng.randint(1, 5), rng.choice([50, 100, 200, 300])
    vol = round(area * v * t, 3)
    return q(rng, f"Water flows at {v} m/s out of a hose with cross-sectional area {area} m². How long does it "
                  f"take to fill a {vol} m³ tank?", t, "s",
             [(t * 10, "Check the powers of ten."), (vol / area, "The flow rate is area × speed, not area alone."),
              (t * 2, "Time = volume ÷ flow rate, with Q = Av.")],
             sub="flow_rate", tags=["fluids", "continuity"],
             why=f"Flow rate Q = Av = ({area})({v}) = {dec(area * v, 4)} m³/s, so t = {vol}/{dec(area * v, 4)} = "
                 f"{dec(t)} s.")


def fl_bernoulli(rng, d):
    """Bernoulli's principle."""
    if d == "easy":
        return text(rng, rng.choice([
            "Water flows through a horizontal pipe that narrows. In the narrow section, compared with the wide section, the water",
            "Air flows steadily through a horizontal tube with a constriction. In the constriction, compared with the wider part, the air"]),
            "moves faster and is at lower pressure",
            [("moves faster and is at higher pressure", "Along a horizontal streamline, higher speed goes with lower pressure."),
             ("moves more slowly and is at lower pressure", "Continuity requires faster flow where the pipe is narrow."),
             ("moves more slowly and is at higher pressure", "Continuity requires faster flow where the pipe is narrow.")],
            sub="bernoulli", tags=["fluids", "bernoulli"],
            why="Continuity makes the fluid speed up in the narrow section, and Bernoulli's equation then "
                "requires its pressure to fall.")
    if d == "medium":
        h, v = rng.choice([(0.05, 1), (0.2, 2), (0.45, 3), (0.8, 4), (1.25, 5), (1.8, 6), (2.45, 7), (3.2, 8),
                           (4.05, 9), (5, 10), (7.2, 12)])
        return q(rng, f"A large open tank of water has a small hole in its side, {h} m below the water "
                      f"surface. With what speed does water leave the hole? {USE_G}", v, "m/s",
                 [(G * h, "Take the square root: v² = 2gh."), (round((G * h) ** 0.5, 2), "v = √(2gh)."),
                  (2 * G * h, "That is v².")],
                 sub="bernoulli", tags=["fluids", "bernoulli", "torricelli"],
                 why=f"Bernoulli's equation between the surface and the hole gives v = √(2gh) = "
                     f"√(2·10·{h}) = {v} m/s.")
    v1 = rng.randint(1, 4)
    v2 = v1 + rng.randint(1, 4)
    dp = 0.5 * (v2 * v2 - v1 * v1)
    return q(rng, f"Water flows through a horizontal pipe. Its speed is {v1} m/s in a wide section and "
                  f"{v2} m/s in a narrow section. By how much is the pressure in the wide section greater than "
                  f"in the narrow section? {RHO_W}", dp, "kPa",
             [(0.5 * (v2 - v1) ** 2, "Use the difference of the squares, v₂² − v₁²."),
              (v2 * v2 - v1 * v1, "Include the factor of ½."), (0.5 * (v2 * v2 + v1 * v1), "Subtract the two ½ρv² terms.")],
             sub="bernoulli", tags=["fluids", "bernoulli"],
             why=f"P₁ − P₂ = ½ρ(v₂² − v₁²) = ½(1,000)({v2 * v2} − {v1 * v1}) = {dec(1000 * dp)} Pa = "
                 f"{dec(dp)} kPa.")


_FL_CONCEPTS = {
    "easy": [
        Item("Three open containers of different shapes are filled with water to the same height. How do the "
             "water pressures at the bottoms compare?", "They are equal",
             [("The widest container has the greatest pressure", "Pressure depends on depth, not on the amount of water."),
              ("The narrowest container has the greatest pressure", "Pressure depends on depth, not on shape."),
              ("It depends on the volume of water", "Only the depth and the fluid's density matter.")],
             "P = P₀ + ρgh depends only on the depth h."),
        Item("A steel ball and an aluminum ball of the same volume are fully submerged in water. How do the "
             "buoyant forces on them compare?", "They are equal",
             [("The steel ball feels the larger buoyant force", "Buoyant force depends on the volume displaced, not the object's mass."),
              ("The aluminum ball feels the larger buoyant force", "They displace the same volume of water."),
              ("Neither feels a buoyant force because they sink", "Sinking objects are still buoyed up.")],
             "Each displaces the same volume of water, so each feels the same buoyant force."),
        Item("An object floats at rest in water. How does the buoyant force on it compare with its weight?",
             "They are equal", [("The buoyant force is larger", "Then it would accelerate upward."),
                                ("The buoyant force is smaller", "Then it would sink."),
                                ("There is no buoyant force", "The buoyant force is what holds it up.")],
             "A floating object is in equilibrium, so the buoyant force equals its weight."),
    ],
    "medium": [
        Item("A fully submerged submarine with a rigid hull dives from 50 m to 100 m. The water has the same density at both depths. "
             "What happens to the buoyant force on it?", "It stays the same",
             [("It doubles", "The pressure increases, but the volume of water displaced does not."),
              ("It halves", "The displaced volume is unchanged."),
              ("It drops to zero", "It still displaces the same water.")],
             "Buoyant force is ρVg for the displaced fluid, which does not depend on depth."),
        Item("An ice cube floats in a glass of fresh water. When the ice melts completely, what happens to the "
             "water level?", "It stays the same",
             [("It rises", "The melted ice exactly fills the volume the floating ice displaced."),
              ("It falls", "The melted ice exactly fills the volume the floating ice displaced."),
              ("It depends on the size of the cube", "The result holds for any size.")],
             "Floating ice displaces its own weight of water, which is exactly the volume of water it becomes."),
        Item("Why does a hydraulic lift allow a small force to raise a heavy car?",
             "The pressure is the same at both pistons, so the larger piston exerts a larger force",
             [("The fluid creates extra energy", "Energy is conserved; the small piston moves a greater distance."),
              ("The pressure is greater at the larger piston", "At the same height the pressure is the same."),
              ("The fluid is compressed under the small piston", "Liquids are nearly incompressible.")],
             "Equal pressure means F = PA is larger where the area is larger."),
    ],
    "hard": [
        Item("A boat floating in a small pool carries a heavy anchor. The anchor is dropped overboard and "
             "sinks to the bottom. What happens to the water level in the pool?", "It falls",
             [("It rises", "In the boat the anchor displaced its weight of water; on the bottom it displaces only its volume."),
              ("It stays the same", "The anchor displaces less water once it rests on the bottom."),
              ("It depends on the depth of the pool", "The depth does not matter.")],
             "While floating, the anchor displaces water equal to its weight; sunk, it displaces only its own "
             "smaller volume."),
        Item("A cork is held under water in a closed jar by a string tied to the bottom. The jar is dropped, and jar, water and cork fall freely "
             "together. Air resistance is negligible. What happens to the tension in the string during the fall?", "It drops to zero",
             [("It stays the same", "In free fall the water no longer presses harder at the bottom of the cork than at the top, so nothing pulls the string tight."),
              ("It increases, because the jar speeds up", "The cork falls with the same acceleration as the jar, and gravity alone supplies it."),
              ("It decreases to the weight of the cork", "Gravity alone gives the cork the acceleration of the jar, so no other force can act on it.")],
             "Everything falls with acceleration g, which gravity alone supplies. Pressure no longer grows with depth, so there is no "
             "buoyant force, and the string has nothing to hold back."),
        Item("Two identical beakers are filled to the brim with water. A block of wood floats in one of them, "
             "having displaced some water over the side. How do the total weights of the two beakers and "
             "their contents compare?", "They are equal",
             [("The beaker with the block is heavier", "The block displaced exactly its own weight of water."),
              ("The beaker with the block is lighter", "The block displaced exactly its own weight of water."),
              ("It depends on the density of the wood", "Any floating object displaces its own weight.")],
             "A floating object displaces water equal to its own weight, so the totals match."),
    ],
}
fl_concepts = authored("fl_concepts", "fluid_concepts", _FL_CONCEPTS, tags=["fluids", "concept"])


# --------------------------------------------------------------------------- further topic families

# launch speed, angle, horizontal and vertical parts, time, vertical velocity then, speed then
_LATER = [(v, ang, vx, vy, round((vy - up) / 10, 1), up, speed)
          for v, ang, vx, vy in ((25, 53, 15, 20), (20, 53, 12, 16), (15, 53, 9, 12), (30, 37, 24, 18), (25, 37, 20, 15), (40, 37, 32, 24), (30, 53, 18, 24))
          for up, speed in ((u_, round((vx * vx + u_ * u_) ** 0.5)) for u_ in range(-vy + 1, vy)) if up and speed * speed == vx * vx + up * up and speed != v]


def kn_vectors(rng, d):
    """Vector components, resultants, and a projectile's velocity part by part."""
    if d == "easy":
        ang, (s, c) = rng.choice(list(INCLINE.items()))
        v = rng.choice([10, 20, 30, 40, 50])
        comp = rng.choice(["horizontal", "vertical"])
        val = v * (c if comp == "horizontal" else s)
        return q(rng, f"A ball is launched at {v} m/s at {ang}° above the horizontal. What is the {comp} component of "
                      f"its initial velocity? (sin {ang}° = {s}, cos {ang}° = {c})", val, "m/s",
                 [(v * (s if comp == "horizontal" else c), "The horizontal component uses cosine and the vertical uses sine."),
                  (v, "A component is smaller than the full velocity."), (v * s * c, "Multiply the speed by one trig ratio, not both.")],
                 sub="vectors", tags=["kinematics", "vectors"],
                 why=f"v_{'x' if comp == 'horizontal' else 'y'} = v {'cos' if comp == 'horizontal' else 'sin'} θ = "
                     f"({v})({c if comp == 'horizontal' else s}) = {dec(val)} m/s.")
    a, b, h = rng.choice([(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (9, 12, 15), (12, 16, 20), (30, 40, 50)])
    if d == "medium":
        return q(rng, f"A hiker walks {a} km east and then {b} km north. What is the magnitude of the hiker's "
                      f"displacement?", h, "km",
                 [(a + b, "That is the distance walked; displacement is the straight-line change in position."),
                  (b - a, "Perpendicular displacements combine by the Pythagorean theorem."), (a * b / 2, "Use √(a² + b²).")],
                 sub="vectors", tags=["kinematics", "vectors", "displacement"],
                 why=f"The two legs are perpendicular: √({a}² + {b}²) = {h} km.")
    if rng.random() < 0.4:
        a, b, h = rng.choice([(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (9, 12, 15), (4, 3, 5), (8, 6, 10), (12, 5, 13)])
        back = rng.randint(2, 6)
        out = a + back
        return q(rng, f"A hiker walks {out} km east, then {b} km north, then {back} km west. How far is the hiker from the starting point, "
                      f"in a straight line?", h, "km",
                 [(out + b + back, "That is the distance walked."), (round((out * out + b * b) ** 0.5, 2), f"The last {back} km bring the hiker back toward the west."),
                  (a + b, "The two remaining parts are at a right angle: use the Pythagorean theorem."),
                  (round(((out + back) ** 2 + b * b) ** 0.5, 2), "East and west are opposite directions, so subtract one from the other.")],
                 sub="vectors", tags=["kinematics", "vectors", "displacement"],
                 why=f"East and west together leave {out} − {back} = {a} km east. With {b} km north, √({a}² + {b}²) = {h} km.")
    v, ang, vx, vy, later, up, speed = rng.choice(_LATER)
    s, c = INCLINE[ang]
    now = "still rising" if up > 0 else "on its way down"
    return q(rng, f"A ball is kicked from level ground at {v} m/s, {ang}° above the horizontal. Air resistance is negligible. What is its speed "
                  f"{later} s after the kick? (sin {ang}° = {s}, cos {ang}° = {c}) {USE_G}", speed, "m/s",
             [(vx, "That is only the horizontal part. The ball also has a vertical velocity then."), (abs(up), "That is only the vertical part. The horizontal part has not changed."),
              (abs(v - G * later), "Gravity changes only the vertical part of the velocity, not the speed as a whole."),
              (vx + abs(up), "The two parts are at a right angle, so they combine by the Pythagorean theorem."), (v, "The ball has that speed only at the height of the kick.")],
             sub="projectile", tags=["kinematics", "vectors", "projectile"], est=110,
             why=f"The parts at the start are {v}({c}) = {vx} m/s across and {v}({s}) = {vy} m/s up. After {later} s the vertical part is {vy} − 10({later}) = "
                 f"{str(up).replace('-', '−')} m/s ({now}), and the horizontal part is still {vx} m/s: √({vx}² + {abs(up)}²) = {speed} m/s.")


def fd_hooke(rng, d):
    """Spring forces."""
    k = rng.choice([50, 100, 200, 250, 400, 500])
    if d == "easy":
        x = rng.choice([0.02, 0.04, 0.05, 0.1, 0.2, 0.3])
        return q(rng, f"A spring with spring constant {k} N/m is stretched {x} m from its relaxed length. What force "
                      f"does the spring exert?", k * x, "N",
                 [(k / x / 100, "F = kx, a product."), (0.5 * k * x * x, "That is the energy stored, not the force."),
                  (k * x * 10, "Check the decimal places.")],
                 sub="springs", tags=["forces", "spring"], why=f"F = kx = ({k})({x}) = {dec(k * x)} N.")
    if d == "medium":
        mass = rng.choice([0.5, 1, 2, 2.5, 4, 5])
        x = mass * G / k
        return q(rng, f"A {mass} kg block hangs at rest from a vertical spring with spring constant {k} N/m. How far "
                      f"is the spring stretched from its relaxed length? {USE_G}", x, "m",
                 [(mass / k, "The spring must support the weight, mg."), (k / (mass * G), "x = mg/k."),
                  (x * 2, "At rest, the spring force equals the weight exactly.")],
                 sub="springs", tags=["forces", "spring", "equilibrium"],
                 why=f"At rest kx = mg, so x = ({mass})(10)/{k} = {dec(x, 3)} m.")
    xs = [0.1, 0.2, 0.3, 0.4]
    stim = table("Force needed to hold a spring at several stretches", ["Stretch (m)", "Force (N)"],
                 [[str(x), dec(k * x)] for x in xs])
    mass = rng.choice([1, 2, 4, 5])
    x = mass * G / k
    return q(rng, f"The table shows data for a spring. If a {mass} kg block is hung at rest from this spring, how far "
                  f"does the spring stretch? {USE_G}", x, "m",
             [(mass / k, "The spring must support the weight, mg."), (mass * G / (k * 0.1), "The spring constant is the slope, force ÷ stretch."),
              (x / 2, "At equilibrium kx = mg.")],
             stim=stim, sub="springs", tags=["forces", "spring", "data"], qtype="data_interpretation",
             why=f"The slope of force against stretch gives k = {k} N/m. Then x = mg/k = {mass * G}/{k} = {dec(x, 3)} m.")


def fd_gravity(rng, d):
    """Weight and gravitational field strength."""
    mass = rng.choice([2, 5, 10, 50, 60, 80])
    if d == "easy":
        name, g = rng.choice([("the Moon", 1.6), ("Mars", 3.7), ("Venus", 8.9), ("Titan, a moon of Saturn", 1.4), ("a planet where g = 4 m/s²", 4)])
        extra = "" if "where" in name else f", where the gravitational field strength is {g} N/kg"
        return q(rng, f"What is the weight of a {mass} kg object on {name}{extra}?", mass * g, "N",
                 [(mass * G, "That is its weight on Earth."), (mass, "Weight is a force: mass times field strength."),
                  (mass / g, "Multiply the mass by g.")],
                 sub="gravitation", tags=["forces", "gravitation", "weight"],
                 why=f"W = mg = ({mass})({g}) = {dec(mass * g)} N. The mass itself is the same everywhere.")
    if d == "medium":
        a, b = rng.choice([(2, 1), (1, 2), (4, 2), (8, 2), (2, 2), (9, 3), (3, 1), (18, 3), (1, 0.5), (0.5, 1), (4, 1), (16, 4)])
        words = lambda k: {0.5: "half", 1: "the same as", 2: "twice", 3: "three times", 4: "four times", 8: "eight times",
                           9: "nine times", 16: "sixteen times", 18: "eighteen times"}[k]
        return q(rng, f"A planet has {words(a)} Earth's mass and {words(b)} Earth's radius. What is the gravitational "
                      f"field strength at its surface? (On Earth, g = 10 N/kg.)".replace("the same as Earth's", "the same"
                      ).replace("has the same mass", "has Earth's mass").replace("and the same radius", "and Earth's radius"),
                 G * a / (b * b), "N/kg",
                 [(G * a / b, "The field depends on the square of the radius."), (G * a * b * b if a * b * b != a / (b * b) else G * 3, "A larger radius weakens the surface field."),
                  (G, "The mass or the radius differs from Earth's.") if a != b * b else (G * a, "Include the effect of the radius.")],
                 sub="gravitation", tags=["forces", "gravitation", "field"],
                 why=f"g = GM/R², so g scales by {a:g}/{b:g}² = {a / (b * b):g}: {dec(G * a / (b * b))} N/kg.")
    w, k = rng.choice([180, 360, 400, 720, 900, 1800]), rng.choice([2, 3])
    return q(rng, f"A satellite weighs {w} N on Earth's surface. What is the gravitational force on it when it is "
                  f"{'one Earth radius' if k == 2 else 'two Earth radii'} above the surface?", w / (k * k), "N",
             [(w / k, "Gravity follows an inverse-square law."), (w / ((k - 1) ** 2) if k > 2 else w / 2, "Measure the distance from Earth's center, not from the surface."),
              (w, "The force weakens with distance.")],
             sub="gravitation", tags=["forces", "gravitation"],
             why=f"The distance from Earth's center is {k} radii, so the force is 1/{k * k} as large: {w}/{k * k} = "
                 f"{dec(w / (k * k))} N.")


def fd_vertical_circle(rng, d):
    """Motion in vertical circles."""
    if d == "easy":
        r, v = rng.choice([(0.1, 1), (0.4, 2), (0.9, 3), (4.9, 7), (6.4, 8), (8.1, 9), (10, 10), (12.1, 11), (14.4, 12)])
        return q(rng, f"A {'toy' if r < 1 else 'roller-coaster'} car goes around the inside of a vertical loop of radius {r} m. What is the "
                      f"minimum speed it must have at the top to stay on the track? {USE_G}", v, "m/s",
                 [(G * r, "Take the square root: v² = gr."), (round((2 * G * r) ** 0.5, 2), "At the top, mg = mv²/r, with no factor of 2."),
                  (0, "With no speed the car would fall away from the track.")],
                 sub="vertical_circles", tags=["forces", "circular"],
                 why=f"At the minimum speed the track pushes with zero force, so mg = mv²/r and v = √(gr) = "
                     f"√({dec(G * r)}) = {v} m/s.")
    mass, r, v = rng.choice([(1000, 50, 10), (800, 40, 10), (1200, 90, 15), (1000, 20, 10), (1500, 45, 15), (900, 40, 10),
                             (60, 10, 5), (50, 20, 10), (70, 40, 10)])
    if d == "medium":
        n = mass * (G - v * v / r)
        return q(rng, f"A {mass} kg {'car' if mass > 200 else 'cyclist with bicycle'} passes over the top of a hill "
                      f"shaped like a circular arc of radius {r} m at {v} m/s. What is the normal force from the road? "
                      f"{USE_G}", n, "N",
                 [(mass * G, "The object is accelerating downward, so the normal force is less than its weight."),
                  (mass * (G + v * v / r), "At the top of a hill the center of the circle is below, so the net force is downward."),
                  (mass * v * v / r, "That is the net (centripetal) force.")],
                 sub="vertical_circles", tags=["forces", "circular"],
                 why=f"At the top, mg − N = mv²/r, so N = {mass}(10 − {v}²/{r}) = {dec(n)} N.")
    mass, r, v = rng.choice([(0.5, 1, 5), (0.2, 0.5, 5), (1, 2, 6), (0.5, 0.8, 4), (2, 1, 4), (0.1, 0.4, 4), (0.25, 1, 6)])
    top = rng.random() < 0.5
    tension = mass * (v * v / r - G) if top else mass * (v * v / r + G)
    return q(rng, f"A {mass} kg ball on a string moves in a vertical circle of radius {r} m. Its speed at the "
                  f"{'top' if top else 'bottom'} of the circle is {v} m/s. What is the tension in the string there? "
                  f"{USE_G}", tension, "N",
             [(mass * (v * v / r + G) if top else mass * (v * v / r - G), "Check the direction of the weight relative to the center at that point."),
              (mass * v * v / r, "That is the net force; the weight also acts."), (mass * G, "The ball is accelerating, so the tension is not just the weight.")],
             sub="vertical_circles", tags=["forces", "circular", "tension"],
             why=(f"At the top both tension and weight point toward the center: T + mg = mv²/r, so T = " if top else
                  f"At the bottom the tension points toward the center and the weight away: T − mg = mv²/r, so T = ")
                 + f"{dec(tension)} N.")


def tr_inertia(rng, d):
    """Rotational inertia."""
    mass, r = rng.choice([0.5, 1, 2, 3, 4]), rng.choice([0.2, 0.3, 0.5, 1, 2])
    if d == "easy":
        return q(rng, f"A {mass} kg ball is attached to the end of a light rod and swung in a circle of radius {r} m. "
                      f"What is the ball's rotational inertia about the center of the circle?", mass * r * r, "kg·m²",
                 [(mass * r, "The distance is squared."), (0.5 * mass * r * r, "A point mass has I = mr², with no factor of ½."),
                  (mass * r * r * 2, "I = mr² for a single point mass.")],
                 sub="rotational_inertia", tags=["rotation", "inertia"],
                 why=f"I = mr² = ({mass})({r})² = {dec(mass * r * r, 3)} kg·m².")
    if d == "medium":
        length = rng.choice([0.4, 0.6, 1, 2])
        center, end = 2 * mass * (length / 2) ** 2, mass * length ** 2
        about_end = rng.random() < 0.5
        return q(rng, f"Two {mass} kg balls are fixed to the ends of a light rod {length} m long. What is the "
                      f"rotational inertia of the system about an axis through "
                      f"{'one of the balls' if about_end else 'the center of the rod'}, perpendicular to the rod?",
                 end if about_end else center, "kg·m²",
                 [(center if about_end else end, "Measure each ball's distance from the chosen axis."),
                  (2 * mass * length ** 2, "A ball on the axis contributes nothing." if about_end else "Each ball is half the rod's length from the center."),
                  (mass * length / 2, "Each distance is squared.")],
                 sub="rotational_inertia", tags=["rotation", "inertia"],
                 why=(f"The ball on the axis contributes nothing; the other is {length} m away: I = ({mass})({length})² = {dec(end, 3)} kg·m²."
                      if about_end else
                      f"Each ball is {dec(length / 2)} m from the axis: I = 2({mass})({dec(length / 2)})² = {dec(center, 3)} kg·m²."))
    mass, r, tau = rng.choice([(2, 0.5, 2), (4, 0.5, 4), (1, 0.2, 0.4), (5, 0.4, 8), (2, 1, 6), (10, 0.2, 2)])
    shape, c, formula = rng.choice([("hoop", 1, "MR²"), ("solid disk", 0.5, "½MR²")])
    inertia = c * mass * r * r
    return q(rng, f"A net torque of {tau} N·m acts on a {mass} kg {shape} of radius {r} m (I = {formula}) that is free "
                  f"to spin about its center. What is its angular acceleration?", tau / inertia, "rad/s²",
             [(tau / (mass * r * r) if c != 1 else tau / (0.5 * mass * r * r), "Use the rotational inertia for this shape."),
              (tau * inertia, "α = τ/I."), (tau / (mass * r), "The radius is squared in the rotational inertia.")],
             sub="rotational_inertia", tags=["rotation", "inertia", "dynamics"],
             why=f"I = {formula} = {dec(inertia, 3)} kg·m², so α = τ/I = {tau}/{dec(inertia, 3)} = {dec(tau / inertia)} rad/s².")


def re_flywheel(rng, d):
    """Energy in rotating systems."""
    if d == "easy":
        inertia, w = rng.choice([0.5, 1, 2, 4, 0.25]), rng.randint(2, 10)
        k = 0.5 * inertia * w * w
        return q(rng, f"A flywheel with rotational inertia {inertia} kg·m² has {dec(k)} J of rotational kinetic "
                      f"energy. What is its angular speed?", w, "rad/s",
                 [(w * w, "Take the square root of 2K/I."), (k / inertia, "K = ½Iω², so ω² = 2K/I."),
                  (round(w / 2 ** 0.5, 2), "Include the factor of 2: ω = √(2K/I).")],
                 sub="rotational_energy", tags=["rotation", "energy"],
                 why=f"ω = √(2K/I) = √(2·{dec(k)}/{inertia}) = {w} rad/s.")
    if d == "medium":
        m_block, m_disk = rng.choice([(2, 4), (1, 2), (3, 6), (0.5, 1)])
        h, v = rng.choice([(0.4, 2), (0.9, 3), (1.6, 4), (2.5, 5), (0.1, 1), (3.6, 6)])
        return q(rng, f"A {m_block} kg block hangs from a string wrapped around a solid disk pulley of mass {m_disk} kg "
                      f"(I = ½MR²). The block is released from rest. How fast is it moving after falling {h} m? "
                      f"{USE_G}", v, "m/s",
                 [(round((2 * G * h) ** 0.5, 2), "Some of the energy goes into spinning the pulley."), (G * h, "Take the square root."),
                  (round((G * h / 2) ** 0.5, 2), "The pulley's kinetic energy is ½(½MR²)(v/R)² = ¼Mv².")],
                 sub="rotational_energy", tags=["rotation", "energy", "conservation"],
                 why=f"mgh = ½mv² + ¼Mv². With M = 2m this is mgh = mv², so v = √(gh) = √({dec(G * h)}) = {v} m/s.")
    kind = rng.choice(["fraction", "power"])
    if kind == "power":
        tau, w = rng.choice([2, 5, 10, 20, 50]), rng.randint(2, 30)
        return q(rng, f"A motor exerts a constant torque of {tau} N·m on a shaft turning at {w} rad/s. What power does "
                      f"the motor deliver?", tau * w, "W",
                 [(tau / w, "P = τω."), (0.5 * tau * w * w, "Power is torque times angular speed."), (tau * w / 2, "P = τω, with no factor of ½.")],
                 sub="rotational_energy", tags=["rotation", "power"], why=f"P = τω = ({tau})({w}) = {tau * w} W.")
    shape, frac, c = rng.choice([("hoop (I = MR²)", "1/2", "1"), ("solid disk (I = ½MR²)", "1/3", "½"),
                                 ("solid sphere (I = ⅖MR²)", "2/7", "⅖"), ("hollow sphere (I = ⅔MR²)", "2/5", "⅔")])
    return text(rng, f"A {shape} rolls without slipping. What fraction of its total kinetic energy is rotational?", frac,
                [(o, "Rotational KE is c·½Mv² when I = cMR²; divide by the total, (1 + c)·½Mv².")
                 for o in ("1/2", "1/3", "2/7", "2/5", "2/3", "1/4") if o != frac][:4],
                sub="rolling", tags=["rotation", "rolling", "energy"],
                why=f"With I = cMR² and ω = v/R, the rotational part is c·½Mv² and the total is (1 + c)·½Mv². For "
                    f"c = {c} the fraction is c/(1 + c) = {frac}.")


def os_graph(rng, d):
    """Reading oscillation data."""
    amp = rng.choice([2, 3, 4, 5, 6, 8, 10])
    period = rng.choice([0.4, 0.8, 1.2, 2, 4, 8])
    ts = [0, period / 4, period / 2, 3 * period / 4, period]
    stim = table("Position of an oscillating block at five instants during one cycle", ["Time (s)", "Position (cm)"],
                 [[dec(t), str(x)] for t, x in zip(ts, [amp, 0, -amp, 0, amp])])
    lead = "The table shows the position of a block on a spring over one complete cycle, starting from maximum displacement. "
    if d == "easy":
        if rng.random() < 0.5:
            return q(rng, lead + "What is the amplitude of the motion?", amp, "cm",
                     [(2 * amp, "That is the distance between the two extremes."), (amp / 2, "Amplitude is the maximum distance from equilibrium."),
                      (period, "That is the period, in seconds.")],
                     stim=stim, sub="shm_data", tags=["oscillations", "data"], qtype="data_interpretation",
                     why=f"The block moves between +{amp} cm and −{amp} cm, so the amplitude is {amp} cm.")
        return q(rng, lead + "What is the period of the motion?", period, "s",
                 [(period / 2, "That is the time between the two extremes: half a cycle."), (period / 4, "That is a quarter of a cycle."),
                  (2 * period, "One full cycle returns the block to its starting position.")],
                 stim=stim, sub="shm_data", tags=["oscillations", "data"], qtype="data_interpretation",
                 why=f"The block returns to its starting position, moving the same way, after {dec(period)} s.")
    if d == "medium":
        return q(rng, lead + "What is the frequency of the motion?", 1 / period, "Hz",
                 [(period, "That is the period; frequency is its reciprocal."), (2 / period, "Use the time for one full cycle."),
                  (1 / (2 * period), "f = 1/T, with T the time for one full cycle.")],
                 stim=stim, sub="shm_data", tags=["oscillations", "data"], qtype="data_interpretation",
                 why=f"T = {dec(period)} s, so f = 1/T = {dec(1 / period, 3)} Hz.")
    return text(rng, lead + "What is the block's maximum speed?", f"{term(round(2 * amp / period, 3), 'π')} cm/s",
                [(f"{term(round(amp / period, 3), 'π')} cm/s", "ω = 2π/T, so v_max = 2πA/T."), (f"{dec(4 * amp / period, 3)} cm/s", "That is the average speed over a cycle, not the maximum."),
                 (f"{term(round(2 * amp * period, 3), 'π')} cm/s", "Divide by the period."), (f"{term(round(4 * amp / period, 3), 'π')} cm/s", "v_max = Aω, with ω = 2π/T.")],
                stim=stim, sub="shm_data", tags=["oscillations", "data"], qtype="data_interpretation",
                why=f"v_max = Aω = A(2π/T) = ({amp})(2π)/{dec(period)} = {term(round(2 * amp / period, 3), 'π')} cm/s.")


def fl_flow_rate(rng, d):
    """Volume and mass flow rates."""
    area, v = rng.choice([0.001, 0.002, 0.005, 0.01, 0.02, 0.05]), rng.randint(1, 6)
    flow = area * v
    if d == "easy":
        return q(rng, f"Water flows at {v} m/s through a pipe of cross-sectional area {area} m². What is the volume "
                      f"flow rate?", flow, "m³/s",
                 [(area / v, "Flow rate is area × speed."), (v / area / 1000, "Multiply the area by the speed."), (flow * 10, "Check the decimal places.")],
                 sub="flow_rate", tags=["fluids", "flow"], why=f"Q = Av = ({area})({v}) = {dec(flow, 4)} m³/s.")
    if d == "medium":
        if rng.random() < 0.5:
            return q(rng, f"Water flows at {v} m/s through a pipe of cross-sectional area {area} m². What mass of water "
                          f"passes a point in the pipe each second? {RHO_W}", flow * 1000, "kg",
                     [(flow, "That is the volume in cubic meters; multiply by the density."), (flow * 100, "Multiply by 1,000 kg/m³."),
                      (v * 1000, "Include the cross-sectional area.")],
                     sub="flow_rate", tags=["fluids", "flow", "mass"],
                     why=f"Volume per second = Av = {dec(flow, 4)} m³; mass = ρ × volume = (1,000)({dec(flow, 4)}) = {dec(flow * 1000)} kg.")
        t = rng.choice([10, 20, 60, 100])
        return q(rng, f"Water flows at {v} m/s through a pipe of cross-sectional area {area} m². What volume of water "
                      f"passes through the pipe in {t} s?", flow * t, "m³",
                 [(flow, "That is the volume per second; multiply by the time."), (v * t, "Include the cross-sectional area."),
                  (flow * t * 10, "Check the decimal places.")],
                 sub="flow_rate", tags=["fluids", "flow"],
                 why=f"Q = Av = {dec(flow, 4)} m³/s, so in {t} s the volume is {dec(flow * t, 3)} m³.")
    n, big, small, v1 = rng.choice([(2, 8, 2, 1.5), (3, 12, 2, 2), (4, 10, 5, 3), (2, 6, 1, 0.5), (5, 20, 2, 1), (4, 16, 1, 0.5), (2, 9, 3, 2)])
    v2 = big * v1 / (n * small)
    return q(rng, f"Water flows at {v1} m/s through a pipe of cross-sectional area {big} cm², which then splits into "
                  f"{n} identical pipes, each of cross-sectional area {small} cm². What is the speed of the water in "
                  f"each smaller pipe?", v2, "m/s",
             [(big * v1 / small, "The flow is shared among all " + str(n) + " pipes."), (v1, "The total cross-sectional area changes, so the speed changes."),
              (v1 / n, "Use A₁v₁ = n·A₂v₂.")],
             sub="continuity", tags=["fluids", "continuity"],
             why=f"The flow rate is conserved: ({big})({v1}) = {n}({small})v, so v = {dec(v2)} m/s.")


_ARTICLE = re.compile(r"\b([Aa]) (?=(?:8\d*|11|18)(?:[.,]\d+)? )")


def _an(fn):
    """'A 8 kg crate' reads 'An 8 kg crate': fix the article before 8, 11, 18 and 80-something."""
    @functools.wraps(fn)
    def fixed(rng, d):
        body = fn(rng, d)
        body["prompt"] = _ARTICLE.sub(lambda m: m.group(1) + "n ", body["prompt"])
        return body
    return fixed


from . import physics_figures as _pf  # noqa: E402  (graph and diagram families; they come last in a list)

# A slot that draws from several figure families: whichever it picks, a lesson
# of a skill with three other families shows a figure in one question out of four.
pf_motion_graphs = _pf.mixed("pf_motion_graphs", _pf.pf_position_time, _pf.pf_velocity_time, _pf.pf_accel_time,
                             _pf.pf_lab_motion)
pf_force_diagrams = _pf.mixed("pf_force_diagrams", _pf.pf_fbd_net, _pf.pf_fbd_missing, _pf.pf_fbd_two_block, _pf.pf_lab_cart)
pf_incline_diagrams = _pf.mixed("pf_incline_diagrams", _pf.pf_fbd_incline, _pf.pf_fbd_angle)
pf_work_graphs = _pf.mixed("pf_work_graphs", _pf.pf_force_position, _pf.pf_spring_graph)
pf_energy_graphs = _pf.mixed("pf_energy_graphs", _pf.pf_energy_bars, _pf.pf_potential_curve)
pf_shm_graphs = _pf.mixed("pf_shm_graphs", _pf.pf_shm_position, _pf.pf_shm_energy)
pf_fluid_statics = _pf.mixed("pf_fluid_statics", _pf.pf_fluid_tank, _pf.pf_buoyancy_block, _pf.pf_pressure_depth)
pf_flow_figures = _pf.mixed("pf_flow_figures", _pf.pf_pipe, _pf.pf_lab_tank)

FAMILIES = table_of(
    # Unit 1. The families that give data as a table (kn_graphs, mo_force_time,
    # os_graph) stay beside the graph families: with only three families in a
    # skill, one of them a small pool of concept items, the graph family filled
    # more than half of the practice bank.
    ("motion_1d", [kn_accel, kn_freefall, kn_graphs, pf_motion_graphs]),
    ("motion_2d", [kn_projectile, kn_vectors, kn_concepts]),
    # Unit 2
    ("newtons_laws", [fd_newton2, fd_systems, fd_concepts, pf_force_diagrams]),
    ("friction_inclines", [fd_friction, fd_incline, fd_hooke, pf_incline_diagrams]),
    ("circular_gravity", [fd_circular, fd_gravity, fd_vertical_circle, _pf.pf_fbd_loop]),
    # Unit 3
    ("work_power", [we_work, we_power, we_scaling, pf_work_graphs]),
    ("energy_conservation", [we_conservation, we_spring, we_concepts, pf_energy_graphs]),
    # Unit 4
    ("impulse_momentum", [mo_impulse, mo_force_time, mo_concepts, _pf.pf_force_time]),
    ("collisions", [mo_inelastic, mo_explosion, mo_center_of_mass, _pf.pf_collision_carts]),
    # Unit 5
    ("torque_equilibrium", [tr_torque, tr_balance, tr_concepts, _pf.pf_beam]),
    ("rotational_dynamics", [tr_kinematics, tr_newton2, tr_inertia, _pf.pf_omega_time]),
    # Unit 6
    ("rotational_energy", [re_kinetic, re_rolling, re_flywheel]),
    ("angular_momentum_orbits", [re_angular_momentum, re_angular_impulse, re_orbits, _pf.pf_angular_momentum_graph]),
    # Unit 7
    ("shm_period", [os_spring, os_pendulum, os_equation, _pf.pf_lab_period]),
    ("shm_energy", [os_energy, os_graph, os_concepts, pf_shm_graphs]),
    # Unit 8
    ("pressure_buoyancy", [fl_pressure, fl_buoyancy, fl_concepts, pf_fluid_statics]),
    ("fluid_flow", [fl_continuity, fl_bernoulli, fl_flow_rate, pf_flow_figures]),
)
FAMILIES = {skill: {d: [_an(fn) for fn in fns] for d, fns in by_diff.items()} for skill, by_diff in FAMILIES.items()}
