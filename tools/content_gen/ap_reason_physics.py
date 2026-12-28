"""AP Physics 1 reasoning: how one quantity depends on another, answers in symbols, and
claims with their reasons. See ap_reason.py."""
from __future__ import annotations

import math
from fractions import Fraction

from .ap_core import Degenerate
from .ap_data import both_ways, course
from .ap_reason import ask

TAGS = ["physics"]
HALF = Fraction(1, 2)

# ------------------------------------------------------------------- scaling
# skill: list of (setting, the quantity asked about, the law, {variable: exponent}).
# An exponent of 0 marks something that does not matter.
LAWS = {
    "motion_1d": [("A car brakes to rest at a constant rate.", "the stopping distance", "d = v²/(2a)", {"the initial speed": 2, "the size of the acceleration": -1}),
                  ("A stone is dropped from rest near the surface of a planet with no air.", "the time it takes to fall", "t = √(2h/g)", {"the height of the drop": HALF, "the gravitational field strength": -HALF, "the mass of the stone": 0})],
    "motion_2d": [("A ball is launched over level ground at a fixed angle, with no air resistance.", "the horizontal range", "R = v² sin 2θ / g", {"the launch speed": 2, "the gravitational field strength": -1, "the mass of the ball": 0}),
                  ("A ball rolls off a table and lands on the floor, with no air resistance.", "the horizontal distance from the table to the landing point", "x = v√(2h/g)", {"the speed at the edge": 1, "the height of the table": HALF})],
    "newtons_laws": [("A cart on a level, frictionless track is pulled by one horizontal force.", "the acceleration of the cart", "a = F/m", {"the force": 1, "the mass of the cart": -1})],
    "friction_inclines": [("A crate slides across a level floor and friction brings it to rest.", "the distance it slides", "d = v²/(2μg)", {"the initial speed": 2, "the coefficient of kinetic friction": -1, "the mass of the crate": 0})],
    "circular_gravity": [("A ball on a string moves in a horizontal circle on a frictionless table.", "the tension in the string", "F = mv²/r", {"the speed": 2, "the radius of the circle": -1, "the mass of the ball": 1}),
                         ("Two small spheres attract each other by gravity.", "the gravitational force on either sphere", "F = Gm₁m₂/r²", {"the mass of one sphere": 1, "the distance between their centers": -2})],
    "work_power": [("A crane lifts a load straight up at constant speed.", "the power the crane delivers to the load", "P = mgv", {"the mass of the load": 1, "the speed": 1}),
                   ("A truck moves along a road.", "its kinetic energy", "K = ½mv²", {"the speed of the truck": 2, "the mass of the truck": 1})],
    "energy_conservation": [("A compressed spring launches a marble straight up from rest, with no energy lost.", "the greatest height the marble reaches above its starting point", "h = kx²/(2mg)", {"the compression of the spring": 2, "the mass of the marble": -1, "the spring constant": 1})],
    "impulse_momentum": [("A thrown ball is brought to rest by a catcher's glove.", "the average force on the ball", "F = mv/Δt", {"the speed of the ball": 1, "the time taken to stop it": -1, "the mass of the ball": 1})],
    "collisions": [("A lump of clay slides on frictionless ice and sticks to a much heavier block at rest. Treat the total mass as the mass of the block alone.", "the speed of the block afterward", "V ≈ mv/M", {"the mass of the clay": 1, "the speed of the clay": 1, "the mass of the block": -1})],
    "torque_equilibrium": [("A light, level rod is pivoted at its center. A weight hangs on the left side, and a downward push at the right end holds the rod level.", "the push that is needed", "F = Wd/L", {"the weight": 1, "the distance of the weight from the pivot": 1, "the distance of the push from the pivot": -1})],
    "rotational_dynamics": [("Two small, equal masses are fixed to the ends of a very light rod, which is turned about its center by a constant torque.", "the angular acceleration", "α = τ/(2mr²)", {"the distance of each mass from the center": -2, "the torque": 1, "each mass": -1})],
    "rotational_energy": [("A flywheel spins about a fixed axis.", "its rotational kinetic energy", "K = ½Iω²", {"the angular speed": 2, "the rotational inertia": 1})],
    "angular_momentum_orbits": [("A satellite moves in a circular orbit around a planet.", "the orbital speed of the satellite", "v = √(GM/r)", {"the radius of the orbit": -HALF, "the mass of the planet": HALF, "the mass of the satellite": 0})],
    "shm_period": [("A block oscillates on a horizontal spring without friction.", "the period", "T = 2π√(m/k)", {"the mass of the block": HALF, "the spring constant": -HALF, "the amplitude": 0}),
                   ("A simple pendulum swings through small angles.", "the period", "T = 2π√(L/g)", {"the length of the string": HALF, "the mass of the bob": 0, "the gravitational field strength": -HALF})],
    "shm_energy": [("A block oscillates on a horizontal spring without friction.", "the greatest kinetic energy of the block", "K = ½kA²", {"the amplitude": 2, "the spring constant": 1, "the mass of the block": 0}),
                   ("A block oscillates on a horizontal spring without friction.", "the greatest speed of the block", "v = A√(k/m)", {"the amplitude": 1, "the mass of the block": -HALF, "the spring constant": HALF})],
    "pressure_buoyancy": [("A block is held completely under the surface of a liquid.", "the buoyant force on the block", "F = ρVg", {"the volume of the block": 1, "the density of the liquid": 1, "the depth of the block": 0}),
                          ("A small sensor hangs in a tank of still liquid that is open to the air.", "the gauge pressure at the sensor", "P = ρgh", {"the depth": 1, "the density of the liquid": 1, "the size of the sensor": 0})],
    "fluid_flow": [("Water fills a pipe and flows through it steadily.", "the speed of the water at a point along the pipe", "v = Q/(πd²/4)", {"the diameter of the pipe at that point": -2, "the volume of water passing each second": 1})],
}
CHANGES = {2: "doubled", 3: "tripled", 4: "made four times as large", Fraction(1, 2): "halved", Fraction(1, 3): "cut to one third", Fraction(1, 4): "cut to one fourth"}


def times(square):
    """The factor whose square is ``square``, in words: "4 times", "1/9 of", "√2 times"."""
    square = Fraction(square)
    n, m = math.isqrt(square.numerator), math.isqrt(square.denominator)
    if n * n == square.numerator and m * m == square.denominator:
        f = Fraction(n, m)
        return "The same as before" if f == 1 else f"{f} times what it was" if f > 1 and f.denominator == 1 else f"{f} of what it was" if f < 1 else f"{f} times what it was"
    if square.denominator == 1:
        return f"√{square.numerator} times what it was"
    if square.numerator == 1:
        return f"1/√{square.denominator} of what it was"
    raise Degenerate


def effect(change, power):
    """The square of the factor by which a quantity changes."""
    return Fraction(change) ** int(2 * power)


def _low(t):
    return t[0].lower() + t[1:]


def _place(p, a):
    """Where a variable stands in a law, in words: "the initial speed is squared"."""
    p = Fraction(p)
    how = {Fraction(2): "is squared", Fraction(1): "stands on top, to the first power", Fraction(-1): "stands underneath, to the first power",
           Fraction(-2): "stands underneath, squared", HALF: "stands on top, under the root", -HALF: "stands underneath, under the root", Fraction(0): "does not appear"}[p]
    return f"{a} {how}"


def _slip(k, p, w, what, law, a):
    """Why ``w`` (the square of a factor) is wrong when ``a`` changes by ``k`` and the law has it to the power ``p``."""
    p = Fraction(p)
    if not p:
        return f"In {law}, {_place(p, a)}, so changing it does nothing to {what}."
    if w == 1:
        return f"In {law}, {_place(p, a)}, so changing it does change {what}."
    if w == effect(k, -p):
        return f"That is the right factor turned over. In {law}, {_place(p, a)}: making it {'larger' if k > 1 else 'smaller'} makes {what} {'larger' if (k > 1) == (p > 0) else 'smaller'}."
    if (w > 1) != (effect(k, p) > 1):
        return f"In {law}, {_place(p, a)}. Making it {'larger' if k > 1 else 'smaller'} makes {what} {'larger' if (k > 1) == (p > 0) else 'smaller'}, not the other way round."
    if abs(p) == 2:
        return f"In {law}, {_place(p, a)}, so the change counts twice."
    if abs(p) == HALF:
        return f"In {law}, {_place(p, a)}, so take the square root of the change."
    return f"In {law}, {_place(p, a)}: neither a square nor a root belongs here."


def scaling(skill):
    def family(rng, d):
        setting, what, law, powers = rng.choice(LAWS[skill])
        names = [n for n in powers if powers[n] or d == "easy"]
        k = rng.choice(list(CHANGES))
        a = rng.choice(names)
        if d == "easy":
            sq = effect(k, powers[a])
            wrong = [effect(k, 1), effect(k, -1), Fraction(1), effect(k, 2), effect(k, -2), effect(k, HALF)]
            why = f"{law}, " + (f"which does not contain {a}." if not powers[a] else f"so {what} is multiplied by the factor {times(sq).split(' ')[0]}.")
            return ask(rng, f"{setting} If {a} is {CHANGES[k]} and nothing else changes, what is the new value of {what}?", times(sq), [(times(w), _slip(k, powers[a], w, what, law, a)) for w in _shuffled(rng, wrong) if w != sq], why, tags=TAGS, est=60)
        if len(names) < 2:
            raise Degenerate
        b = rng.choice([n for n in names if n != a])
        if d == "medium":
            j = rng.choice([c for c in CHANGES if c != k])
            x, y = effect(k, powers[a]), effect(j, powers[b])
            wrong = {effect(k * j, 1): "That multiplies the two changes as they stand. The law gives each its own power.", Fraction(1): "The two changes do not cancel here. Work out each factor, then multiply.",
                     1 / (x * y): "That is the right factor turned over.", x / y: f"The effect of {b} is turned over. By the law, {_place(powers[b], b)}.",
                     y / x: f"The effect of {a} is turned over. By the law, {_place(powers[a], a)}.", y: f"That is the effect of {b} alone.", x: f"That is the effect of {a} alone."}
            return ask(rng, f"{setting} If {a} is {CHANGES[k]}, {b} is {CHANGES[j]} and nothing else changes, what is the new value of {what}?", times(x * y), [(times(w), f"{wrong[w]} The law is {law}.") for w in _shuffled(rng, wrong) if w != x * y and _sayable(w)],
                       f"{law}. The first change alone gives {_low(times(x))}, the second alone {_low(times(y))}, and the two factors multiply.", tags=TAGS, est=80)
        # What must b become so that the quantity stays the same?
        p = Fraction(-powers[a], 1) / Fraction(powers[b])
        if p.denominator > 2 or abs(p) > 4:
            raise Degenerate
        sq = effect(k, p)
        wrong = {}
        for q in (1, -1, 2, -2, HALF, -HALF, 0):              # what the quantity would do if b changed by the power q of the change in a
            left = 2 * (Fraction(powers[a]) + q * Fraction(powers[b]))
            then = Fraction(k) ** int(left) if left.denominator == 1 else None
            known = then is not None and then != 1 and _sayable(then)
            wrong[effect(k, q)] = f"Then {what} would be {_low(times(then))}. The law is {law}." if known else f"Use {law}. The two changes must cancel exactly."
        return ask(rng, f"{setting} Suppose that {a} is {CHANGES[k]}. For {what} to stay the same, what must {b} become?", times(sq), [(times(w), wrong[w]) for w in _shuffled(rng, wrong) if w != sq],
                   f"{law}. The change in {a} alone would make {what} {_low(times(effect(k, powers[a])))}. {b[0].upper() + b[1:]} must undo that.", tags=TAGS, est=90)
    family.__name__ = "scaling"
    return family


def _shuffled(rng, xs):
    xs = list(dict.fromkeys(xs))
    rng.shuffle(xs)
    return xs


def _sayable(square):
    try:
        times(square)
    except Degenerate:
        return False
    return True


# ------------------------------------------------------------------- answers in symbols
# skill: {tier: (question, answer, wrong answers with notes, explanation)}
SYMBOLS = {
    "motion_1d": {"medium": ("A car moving at speed v brakes with a constant acceleration of size a. How far does it travel before it stops?", "v²/(2a)", [("v²/a", "Distance is average speed times time, and the average speed is v/2."), ("v/a", "That is the time it takes to stop."), ("v/(2a)", "Check the units: this is a time.")], "0 = v² − 2ad, so d = v²/(2a)."),
                  "hard": ("A ball is dropped from rest at height h. How long does it take to fall the first half of the way?", "√(h/g)", [("√(2h/g)", "That is the time for the whole fall."), ("√(2h/g)/2", "The ball speeds up, so the first half takes more than half of the time."), ("√(h/(2g))", "Put h/2 in for the distance: h/2 = ½gt².")], "h/2 = ½gt², so t = √(h/g).")},
    "motion_2d": {"medium": ("A ball is thrown horizontally at speed v from a height h above level ground. With no air resistance, how far away does it land?", "v√(2h/g)", [("v√(h/g)", "Falling from rest, h = ½gt²."), ("√(2h/g)", "That is the time in the air."), ("2vh/g", "The time in the air is a square root.")], "The fall takes t = √(2h/g), and the horizontal speed stays v."),
                  "hard": ("A ball is launched over level ground at speed v and angle θ above the horizontal. With no air resistance, what is its speed at the top of its path?", "v cos θ", [("0", "Only the vertical part of the velocity is zero there."), ("v sin θ", "That is the vertical part of the velocity at launch."), ("v", "The ball slows as it rises.")], "At the top the vertical velocity is zero and the horizontal velocity is still v cos θ.")},
    "newtons_laws": {"medium": ("Blocks of mass m and 2m touch on a frictionless table. A horizontal force F pushes on the block of mass m, and the two move together. What force does it exert on the block of mass 2m?", "2F/3", [("F", "Some of F goes to accelerating the first block."), ("F/3", "That is the net force on the block of mass m."), ("F/2", "Both blocks share one acceleration, F/(3m).")], "a = F/(3m) for both. The second block needs (2m)a = 2F/3."),
                     "hard": ("Masses m and 3m hang from the two ends of a light string over a light, frictionless pulley. What is the size of their acceleration after release?", "g/2", [("g", "The lighter mass holds the heavier one back."), ("2g/3", "Divide the net force by the total mass, 4m."), ("g/3", "Find the net force on both masses, then divide by both masses.")], "The net force is 3mg − mg = 2mg, and the mass that moves is 4m: a = g/2.")},
    "friction_inclines": {"medium": ("A block slides down a ramp at angle θ to the horizontal. The coefficient of kinetic friction is μ. What is its acceleration?", "g(sin θ − μ cos θ)", [("g(sin θ + μ cos θ)", "Friction points up the ramp, against the motion."), ("g(cos θ − μ sin θ)", "The part of the weight along the ramp is mg sin θ."), ("g sin θ", "That leaves out friction.")], "Along the ramp, mg sin θ − μmg cos θ = ma."),
                          "hard": ("A block at rest on a ramp just begins to slide when the angle of the ramp reaches θ. What is the coefficient of static friction?", "tan θ", [("sin θ", "Divide by the normal force, which is mg cos θ."), ("cos θ", "That is the normal force divided by the weight."), ("1/tan θ", "Set mg sin θ equal to μmg cos θ and solve for μ.")], "At the point of slipping, mg sin θ = μmg cos θ, so μ = tan θ.")},
    "circular_gravity": {"medium": ("A car rounds a flat curve of radius r. The coefficient of static friction is μ. What is the greatest speed at which it can turn without sliding?", "√(μgr)", [("μgr", "Set friction equal to mv²/r, then take the square root."), ("√(μg/r)", "A wider curve allows a greater speed."), ("√(gr/μ)", "More friction allows a greater speed.")], "μmg = mv²/r, so v = √(μgr)."),
                         "hard": ("The gravitational field at the surface of a planet of radius R is g. What is the field at a height 2R above the surface?", "g/9", [("g/4", "Measure the distance from the center of the planet: it is 3R."), ("g/3", "The field falls with the square of the distance."), ("g/2", "Use the distance from the center, squared.")], "The distance from the center grows from R to 3R, so the field is g/3².")},
    "work_power": {"medium": ("A rope pulls a sled a distance d along level ground with a force F at angle θ above the ground. How much work does the rope do?", "Fd cos θ", [("Fd", "Only the part of the force along the motion does work."), ("Fd sin θ", "That uses the part of the force that points up."), ("F cos θ/d", "Work is force times distance.")], "Work is the part of the force along the motion, F cos θ, times d."),
                   "hard": ("A car of mass m speeds up from rest to speed v in a time t. What average power goes into its motion?", "mv²/(2t)", [("mv²/t", "Kinetic energy is ½mv²."), ("mv/t", "That is the average net force."), ("mv²t/2", "Power is energy divided by time.")], "The car gains ½mv² in a time t.")},
    "energy_conservation": {"medium": ("A spring with constant k is compressed a distance x and launches a block of mass m straight up from rest. With no energy lost, how high does the block rise above its starting point?", "kx²/(2mg)", [("kx²/(mg)", "The spring stores ½kx²."), ("kx/(mg)", "Compare energies, not forces."), ("kx²/(2m)", "Check the units: divide by the weight, mg.")], "½kx² = mgh."),
                            "hard": ("A block of mass m starts from rest at height h and slides a distance L down a ramp against a constant friction force f. What is its speed at the bottom?", "√(2gh − 2fL/m)", [("√(2gh)", "That leaves out the energy lost to friction."), ("√(2gh + 2fL/m)", "Friction takes energy away."), ("√(2gh − fL/m)", "Solving ½mv² = mgh − fL multiplies both terms by 2/m.")], "mgh − fL = ½mv².")},
    "impulse_momentum": {"medium": ("A ball of mass m hits a wall head-on at speed v and bounces straight back at speed v. It touches the wall for a time t. What is the size of the average force on it?", "2mv/t", [("mv/t", "The ball does not just stop; its velocity reverses."), ("0", "The speed is the same, but the direction changes."), ("mv/(2t)", "Force is the change in momentum divided by the time.")], "The momentum goes from mv to −mv, a change of 2mv."),
                         "hard": ("A net force on an object of mass m, at rest at first, grows steadily from 0 to F in a time t. What is the object's speed at that moment?", "Ft/(2m)", [("Ft/m", "The force is F only at the end; its average is F/2."), ("Ft²/(2m)", "Impulse is force times time, not time squared."), ("2Ft/m", "The impulse is the area of a triangle under the graph of force and time.")], "The impulse is the area of a triangle, ½Ft, and it equals mv.")},
    "collisions": {"medium": ("A cart of mass m moving at speed v hits a cart of mass 3m at rest, and they stick together. What is their speed afterward?", "v/4", [("v/3", "The total mass afterward is 4m."), ("3v/4", "Momentum mv is shared by a mass of 4m."), ("v/2", "Kinetic energy is not conserved when the carts stick; momentum is.")], "mv = (4m)V."),
                   "hard": ("A cart of mass m moving at speed v hits a cart of mass 3m at rest, and they stick together. What fraction of the kinetic energy is lost?", "3/4", [("1/4", "That is the fraction that remains."), ("1/16", "That is the square of the speed ratio; the moving mass changes too."), ("15/16", "The mass that moves afterward is 4m, not m.")], "The speed becomes v/4, so K = ½(4m)(v/4)² = ¼(½mv²). The rest, 3/4, is lost.")},
    "torque_equilibrium": {"medium": ("A uniform beam of weight W is hinged to a wall at one end and held level by a vertical cable at the other end. What is the tension in the cable?", "W/2", [("W", "The hinge holds up part of the weight."), ("W/4", "Take torques about the hinge: the weight acts at the middle of the beam."), ("2W", "The cable has the longer lever arm, so it needs less force than W.")], "About the hinge, TL = W(L/2)."),
                           "hard": ("A light, level plank of length L rests on a support at each end. A weight W stands a distance L/4 from the left end. What force does the right support exert?", "W/4", [("3W/4", "That is the left support, which is closer to the weight."), ("W/2", "The supports share the weight equally only when it stands in the middle."), ("W/3", "Take torques about the left end.")], "About the left end, F·L = W(L/4).")},
    "rotational_dynamics": {"medium": ("A solid disk of mass M and radius R (I = ½MR²) can turn about its center. A force F pulls on a string wound around its rim. What is its angular acceleration?", "2F/(MR)", [("F/(MR)", "That would be a hoop, with I = MR²."), ("F/(2MR)", "Dividing by ½ multiplies by 2."), ("2F/M", "That is the acceleration of a point on the rim, not the angular acceleration.")], "α = τ/I = FR/(½MR²)."),
                            "hard": ("A block of mass m hangs from a light string wound around a solid disk of mass M (I = ½MR²) that turns freely. What is the size of the block's acceleration?", "mg/(m + M/2)", [("mg/(m + M)", "The disk counts for only half of its mass, because I = ½MR²."), ("g", "The disk must be set turning too, so the block does not fall freely."), ("2mg/M", "The block has mass as well.")], "mg − T = ma and TR = ½MR²(a/R), so mg = (m + M/2)a.")},
    "rotational_energy": {"medium": ("A solid disk (I = ½MR²) rolls from rest down a ramp of height h without slipping. How fast does its center move at the bottom?", "√(4gh/3)", [("√(2gh)", "That would be a block sliding without friction; some energy goes into turning."), ("√(gh)", "That would be a hoop, with I = MR²."), ("√(2gh/3)", "The total kinetic energy is ¾Mv².")], "Mgh = ½Mv² + ½(½MR²)(v/R)² = ¾Mv²."),
                          "hard": ("A solid disk (I = ½MR²) rolls without slipping. What fraction of its kinetic energy is rotational?", "1/3", [("1/2", "That would be a hoop, with I = MR²."), ("1/4", "Rotational energy is ¼Mv², but the total is not Mv²."), ("2/3", "That is the share of the motion of the center.")], "Rotation has ¼Mv² and the motion of the center ½Mv², so rotation has one part in three.")},
    "angular_momentum_orbits": {"medium": ("A comet moves at speed v when it is closest to the Sun, at a distance r. How fast does it move at its farthest point, a distance 3r from the Sun?", "v/3", [("v/9", "Angular momentum mvr, not v²r, is conserved."), ("3v", "The comet is slower when it is farther away."), ("v/√3", "That is the rule for circular orbits of different sizes.")], "At both points the velocity is at right angles to the line to the Sun, so mvr = mv′(3r)."),
                                "hard": ("A child of mass m runs at speed v and jumps onto the rim of a carousel at rest, moving along the rim. The carousel has rotational inertia I and radius R. What is the angular speed afterward?", "mvR/(I + mR²)", [("mvR/I", "The child turns with the carousel and adds rotational inertia."), ("v/R", "The carousel must be set turning, so the child slows down."), ("mv/(I + mR²)", "Angular momentum about the center is mvR.")], "Angular momentum is conserved: mvR = (I + mR²)ω.")},
    "shm_period": {"medium": ("A block of mass m is attached to two identical springs side by side, each with constant k. What is the period of its oscillation?", "2π√(m/(2k))", [("2π√(m/k)", "That is the period with one spring."), ("2π√(2m/k)", "Two springs side by side are stiffer, so the period is shorter."), ("π√(m/k)", "The period depends on the square root of the spring constant.")], "Together the springs act like one spring of constant 2k."),
                   "hard": ("A pendulum has a period T on Earth. What is its period on a planet where the gravitational field is one fourth as strong?", "2T", [("4T", "The period depends on the square root of g."), ("T/2", "Weaker gravity makes the swing slower."), ("T", "The period depends on g as well as on the length.")], "T = 2π√(L/g), and dividing g by 4 multiplies the square root by 2.")},
    "shm_energy": {"medium": ("A block oscillates on a spring with amplitude A. What fraction of the total energy is kinetic when the block is at x = A/2?", "3/4", [("1/4", "That is the share stored in the spring."), ("1/2", "The spring's energy depends on x²."), ("√3/2", "That is the speed as a fraction of the greatest speed.")], "The spring holds ½k(A/2)² = ¼(½kA²). The rest is kinetic."),
                   "hard": ("A block of mass m oscillates on a spring of constant k with amplitude A. What is its speed at position x?", "√(k(A² − x²)/m)", [("√(k(A² + x²)/m)", "The speed is greatest at x = 0 and zero at x = A."), ("(A − x)√(k/m)", "Subtract energies, which depend on squares, not positions."), ("k(A² − x²)/m", "That is the square of the speed.")], "½mv² = ½kA² − ½kx².")},
    "pressure_buoyancy": {"medium": ("A block of density ρ floats in a liquid of density D. What fraction of its volume is under the surface?", "ρ/D", [("D/ρ", "A floating block is less dense than the liquid, so this is more than 1."), ("1 − ρ/D", "That is the fraction above the surface."), ("(D − ρ)/ρ", "Set the weight of the block equal to the weight of the liquid displaced.")], "ρVg = D(V under)g."),
                          "hard": ("A block of volume V and density ρ is held under a liquid of greater density D by a string tied to the bottom. What is the tension in the string?", "(D − ρ)Vg", [("DVg", "That is the buoyant force; the block's weight helps to hold it down."), ("ρVg", "That is the weight of the block."), ("(D + ρ)Vg", "The weight and the buoyant force point in opposite directions.")], "DVg = ρVg + T.")},
    "fluid_flow": {"medium": ("A large open tank has a small hole in its side, a depth h below the surface of the water. At what speed does the water leave the hole?", "√(2gh)", [("√(gh)", "ρgh = ½ρv²."), ("2gh", "That is the square of the speed."), ("√(2g/h)", "Water leaves faster from a deeper hole.")], "Both the surface and the hole are open to the air, so ρgh = ½ρv²."),
                   "hard": ("Water of density ρ flows at speed v through a level pipe that narrows to half of its diameter. By how much does the pressure drop?", "15ρv²/2", [("3ρv²/2", "Halving the diameter makes the area one fourth, so the speed is 4v."), ("ρv²/2", "Subtract the two kinetic terms, at 4v and at v."), ("8ρv²", "That leaves out the speed the water already had.")], "The speed becomes 4v, and ½ρ(4v)² − ½ρv² = 15ρv²/2.")},
}


def symbols(skill):
    def family(rng, d):
        prompt, right, wrong, why = SYMBOLS[skill][d]
        return ask(rng, prompt, right, wrong, why, tags=TAGS, est=90, rank=False)
    family.__name__ = "symbols"
    return family


# ------------------------------------------------------------------- claims and reasons
# skill: (question, two claims, two reasons, explanation, why the second claim is wrong, why the second
# reason is wrong or beside the point). The first claim and the first reason are the right ones.
CLAIMS = {
    "motion_1d": ("A ball is thrown straight up. What is its acceleration at the highest point?", ("It is g, downward", "It is zero"), ("gravity still acts on the ball", "the ball is at rest for an instant"), "Zero velocity does not mean zero acceleration. The velocity is changing from upward to downward at the rate g.", 'Zero is its velocity there, not its acceleration.', 'Being at rest for an instant would not give it an acceleration. A force does.'),
    "motion_2d": ("One ball is dropped. At the same moment another is thrown horizontally from the same height. There is no air resistance. Which lands first?", ("They land together", "The dropped ball lands first"), ("their vertical motions are the same", "the thrown ball travels a longer path"), "Both start with no vertical velocity and fall with acceleration g. The horizontal motion has no effect on the fall.", 'The thrown ball starts with no vertical velocity either, so it falls just as fast.', 'The longer path is covered at a greater speed. It has no effect on the time of the fall.'),
    "newtons_laws": ("A small car and a heavy truck collide. How do the forces they exert on each other compare?", ("The forces are equal in size", "The truck exerts the greater force"), ("they are the two sides of one interaction", "the truck has the greater mass"), "By Newton's third law the forces are equal and opposite. The car is affected more because its mass is smaller.", "By Newton's third law the two forces are always equal in size.", 'The masses decide the accelerations, not the sizes of the two forces.'),
    "friction_inclines": ("Two crates, one heavier than the other, slide onto the same rough floor at the same speed. How far do they slide?", ("They slide equally far", "The heavier crate stops sooner"), ("friction and inertia both grow in proportion to mass", "the heavier crate meets a greater friction force"), "The friction force μmg divided by the mass m gives the same acceleration, μg, for both.", 'The heavier crate meets more friction, but it also has more inertia, and the two cancel.', 'That is true, but by itself it would stop the heavier crate sooner. The greater inertia makes up for it.'),
    "circular_gravity": ("A car turns left at constant speed. In which direction is the net force on a passenger?", ("Toward the center of the turn", "Away from the center of the turn"), ("the passenger's velocity is bending toward the center", "the turning car throws the passenger outward"), "Turning means accelerating toward the center. The door pushes the passenger inward; the feeling of being thrown outward is the passenger's inertia.", "The passenger's velocity turns toward the center, so the net force points there too.", 'No force throws the passenger outward. That is how inertia feels from inside a turning car.'),
    "work_power": ("A waiter carries a tray across a room at constant height and constant velocity. How much work does his upward force do on the tray?", ("None", "A positive amount"), ("the force is at right angles to the motion", "the force holds up the tray all the way across"), "Work needs a part of the force along the motion. Here the force is vertical and the motion horizontal.", 'A force at a right angle to the motion does no work.', 'Holding a thing up is not work unless the force moves it along its own direction.'),
    "energy_conservation": ("Two frictionless slides drop through the same height, one steep and one gentle. A child starts from rest on each. How do the speeds at the bottom compare?", ("They are the same", "The speed is greater on the steep slide"), ("both children lose the same potential energy per kilogram", "the steep slide gives a greater acceleration"), "mgh = ½mv² on either slide. The steep slide is quicker, but the final speed depends only on the height.", 'Both lose the same height, so both gain the same kinetic energy per kilogram.', 'The steep slide accelerates the child more, but over a shorter distance.'),
    "impulse_momentum": ("How does an air bag protect a passenger who is brought to rest in a crash?", ("It lowers the average force on the passenger", "It lowers the passenger's change in momentum"), ("it makes the stop take longer", "it makes the stop take less time"), "The passenger goes from the same speed to rest either way, so the change in momentum is fixed. Spread over more time, it takes less force.", 'The passenger goes from the same speed to rest, with or without the air bag, so that change is fixed.', 'A shorter stop would need a greater force.'),
    "collisions": ("A spring between two carts at rest pushes them apart on a frictionless track. One cart is lighter. How do their kinetic energies compare?", ("The lighter cart has more", "The two carts have equal amounts"), ("the momenta are equal in size and it moves faster", "the spring gives the same energy to each"), "Equal forces for equal times give equal momenta p. K = p²/(2m), so the smaller mass has more kinetic energy.", 'With equal momenta, K = p²/(2m) is greater for the lighter cart.', 'The spring gives both carts the same size of momentum, not the same energy.'),
    "torque_equilibrium": ("A wrench will not turn a tight bolt. Which change gives more torque for the same force at a right angle to the handle?", ("Holding the wrench farther from the bolt", "Holding the wrench closer to the bolt"), ("the lever arm is longer", "the lever arm is shorter"), "Torque is force times lever arm.", 'Closer to the bolt the lever arm is shorter, so the same force gives less torque.', 'Farther from the bolt the lever arm is longer; closer to it, shorter.'),
    "rotational_dynamics": ("A disk and a hoop have the same mass and radius. The same torque acts on each about its center. Which speeds up more quickly?", ("The disk", "The hoop"), ("more of its mass is near the axis", "more of its mass is near the rim"), "Mass near the axis adds little rotational inertia. The disk has I = ½MR² and the hoop MR².", 'The hoop has the greater rotational inertia, so the same torque speeds it up less.', 'That is the hoop. Mass at the rim makes a wheel harder to turn.'),
    "rotational_energy": ("A solid ball and a hoop roll from rest down the same ramp without slipping. Which reaches the bottom first?", ("The ball", "The hoop"), ("less of its energy goes into turning", "more of its energy goes into turning"), "Both turn the same height into kinetic energy. The ball has the smaller rotational inertia for its mass, so more of the energy moves its center.", 'The hoop puts more of its energy into turning, so its center moves more slowly.', 'More energy in turning leaves less for the motion of the center.'),
    "angular_momentum_orbits": ("A spinning skater pulls in her arms. What happens to her rotational kinetic energy?", ("It increases", "It stays the same"), ("her muscles do work as her arms move inward", "her rate of turning does not change"), "With no outside torque her angular momentum stays the same, but K = L²/(2I) grows as I falls. The energy comes from her muscles.", 'Her angular momentum stays the same. Her kinetic energy, L²/(2I), does not.', 'She turns faster as her rotational inertia falls.'),
    "shm_period": ("A pendulum clock is taken from Earth to the Moon. What happens to its period?", ("It becomes longer", "It stays the same"), ("the pull of gravity is weaker there", "its length and mass have not changed"), "T = 2π√(L/g), and g is smaller on the Moon.", 'T = 2π√(L/g) depends on g, and g is smaller on the Moon.', 'That is true, but the period depends on g as well.'),
    "shm_energy": ("A block oscillates on a spring. What is its acceleration at the point farthest from equilibrium?", ("It has its greatest size", "It is zero"), ("the spring force is greatest there", "the block is at rest for an instant"), "The force kx is greatest where x is greatest, even though the velocity is zero for an instant.", 'Zero is its velocity there. The spring pulls hardest at that point.', 'The velocity at one instant does not set the acceleration. The force does.'),
    "pressure_buoyancy": ("A steel block and an aluminum block of equal volume rest on the bottom of a tank, completely under water that also reaches beneath them. How do the buoyant forces compare?", ("They are equal", "The force on the aluminum is greater"), ("both blocks displace the same volume of water", "the aluminum block weighs less"), "The buoyant force is the weight of the water displaced, which depends on the volume and not on what the block is made of.", 'The buoyant force depends on the volume of water pushed aside, and the volumes are equal.', 'The weight of a block does not enter into the buoyant force.'),
    "fluid_flow": ("Water flows steadily through a level pipe that narrows. How does the pressure in the narrow part compare with the pressure in the wide part?", ("It is lower", "It is higher"), ("the water moves faster there", "the water is compressed there"), "The same volume must pass each second, so the water speeds up. By Bernoulli's equation a faster flow at the same height has a lower pressure.", 'Where the water moves faster at the same height, its pressure is lower.', 'Water hardly compresses at all.'),
}


def claims(skill):
    def family(rng, d):
        prompt, verdicts, reasons, why, not_claim, not_reason = CLAIMS[skill]
        right, wrong = both_ways(verdicts, reasons, verdicts[0], reasons[0], lambda v, r: " ".join(n for n, bad in ((not_claim, v != verdicts[0]), (not_reason, r != reasons[0])) if bad))
        return ask(rng, prompt, right, wrong, why, tags=TAGS, est=60)
    family.__name__ = "claims"
    return family


course("apphysics1", *[(s, scaling(s), 3) for s in LAWS], *[(s, symbols(s), {"medium": 1, "hard": 1}) for s in SYMBOLS], *[(s, claims(s), {"easy": 1}) for s in CLAIMS])
