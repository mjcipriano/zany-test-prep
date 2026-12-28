"""Geometry and Trigonometry families of the hard SAT-suite questions. See hard_sat.py."""
from __future__ import annotations

import math
from fractions import Fraction as F

from .hard_sat_algebra import dec, need, number, nz, par, percent, show, two, words
from .math_gen import _lin as lin
from .util import count, term

_TRIPLES = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (9, 40, 41)]


def triple(rng, top=60):
    """A right triangle with whole sides, the hypotenuse at most ``top`` (or one primitive one)."""
    a, b, c = rng.choice(_TRIPLES)
    k = rng.randint(1, max(1, top // c))
    if rng.random() < 0.5:
        a, b = b, a
    return a * k, b * k, c * k


def pi_(x):
    """A multiple of π as an option: 12π, 5π/3, −π/4."""
    x = F(x)
    n = {1: "", -1: "−"}.get(x.numerator, show(x.numerator))
    return f"{n}π" + ("" if x.denominator == 1 else f"/{x.denominator}")


# ------------------------------------------------------------------- area and volume

def av_equal(rng, d):
    form = rng.choice(("cylinders", "cone", "rise"))
    if form == "cylinders":
        r, k, low = rng.randint(2, 9), rng.choice((2, 3, 4)), rng.randint(2, 12)
        R, tall = r * k, low * k * k
        need(tall <= 90)
        (r1, h1), (r2, h2) = rng.sample([(r, tall), (R, low)], 2)
        return number(rng, f"Two right circular cylinders have the same volume. One has a radius of {r1} centimeters and a height of {h1} centimeters. The other has a radius of {r2} centimeters. What is its height, in centimeters?", h2,
                      [(F(r1 * h1, r2), "The volume depends on the square of the radius."), (F(r2 * h1, r1), "The volume depends on the square of the radius, and a wider cylinder is shorter."), (F(r2 * r2 * h1, r1 * r1), "The ratio is upside down: a wider cylinder of the same volume is shorter."), (h1, "The radii are different, so the heights are too."), (F(2 * r1 * h1, r2), "The radius is squared, not doubled."), (F(r1 ** 3 * h1, r2 ** 3), "The volume uses the square of the radius, not the cube."), (r1 + h1 - r2, "The dimensions are multiplied, so what is added to one is not simply taken from the other.")],
                      f"The two volumes are equal, and π cancels: {r1 * r1} × {h1} = {r2 * r2}h. So h = {r1 * r1 * h1}/{r2 * r2} = {h2}.", pos=True)
    if form == "cone":
        r, R, h = rng.randint(3, 12), rng.randint(3, 12), rng.randrange(6, 40, 3)
        val = F(r * r * h, 3 * R * R)
        need(val.denominator == 1 and r != R and val <= 40)
        cone = r * r * h // 3
        return number(rng, f"A cone-shaped container with a radius of {r} inches and a height of {h} inches is full of water. All the water is poured into an empty right circular cylinder with a radius of {R} inches, and none overflows. How many inches deep is the water in the cylinder?", val,
                      [(3 * val, "The volume of a cone is one third of the base area times the height."), (F(r * h, 3 * R), "The volumes depend on the squares of the radii."), (F(h, 3), "This would be right if the two radii were equal."), (F(R * R * h, 3 * r * r), "The ratio of the radii is upside down."), (F(3 * val, 2), "The volume of a cone is one third, not half, of the base area times the height."), (F(r * h, R), "The volumes depend on the squares of the radii, and a cone holds one third.")],
                      f"The cone holds (1/3)π × {r * r} × {h}, or {cone}π cubic inches. In the cylinder the same water fills {R * R}π times the depth, so the depth is {cone}/{R * R} = {show(val)}.", pos=True)
    r, R = rng.randint(2, 6), rng.randint(4, 12)
    val = F(4 * r ** 3, 3 * R * R)
    need(R > r and val.denominator <= 3)
    return number(rng, f"A right circular cylinder with a radius of {R} centimeters is partly filled with water. A solid ball with a radius of {r} centimeters is lowered in and sinks to the bottom, and the water covers it without overflowing. By how many centimeters does the water level rise?", val,
                  [(F(4 * r ** 3, 3 * R), "The area of the base of the cylinder uses the square of its radius."), (F(4 * r * r, R * R), "This uses the surface area of the ball instead of its volume."), (F(r ** 3, R * R), "This leaves out the factor 4/3 in the volume of the ball."), (F(4 * r ** 3, R * R), "The volume of a ball is (4/3)πr³, not 4πr³."), (2 * r, "This is the height of the ball."), (val / 2, "This is the rise for half of the ball.")],
                  f"The volume of the ball is (4/3)π × {r ** 3}, or {'' if F(4 * r ** 3, 3).denominator == 1 else '('}{show(F(4 * r ** 3, 3))}{'' if F(4 * r ** 3, 3).denominator == 1 else ')'}π. The water rises by a layer of that volume over a base of area {R * R}π. Dividing the two gives a rise of {show(val)}, so the answer is {show(val)}.", pos=True)


def av_scaled(rng, d):
    if rng.random() < 0.65:
        up, down = rng.randrange(10, 85, 5), rng.randrange(10, 65, 5)
        fac = F((100 + up) * (100 - down), 10000)
        net = (fac - 1) * 100
        need(net and up != down)
        shape, a, b = rng.choice([("rectangle", "length", "width"), ("triangle", "base", "height"), ("rectangular garden", "length", "width")])
        return number(rng, f"The {a} of a {shape} is increased by {up}%, and its {b} is decreased by {down}%. By what percent does the area of the {shape} {'increase' if net > 0 else 'decrease'}?", abs(net),
                      [(abs(up - down), "The two factors are multiplied; the percents are not subtracted."), (up + down, "The changes go in opposite directions, and percents of different amounts are not added."), (F(up * down, 100), "This is the product of the two percents. Multiply the two factors instead."), (100 - abs(net), "This takes the change away from 100%."), (fac * 100, "This is the new area as a percent of the old one."), (down, f"This leaves out the change in the {a}."), (up, f"This leaves out the change in the {b}.")],
                      f"The area is multiplied by {dec(1 + up / 100)} × {dec(1 - down / 100)} = {dec(fac)}. That is {'an increase' if net > 0 else 'a decrease'} of {dec(abs(net))}%.", fmt=lambda v: f"{dec(v)}%", pos=True)
    e, k, times = rng.randint(2, 10), *rng.choice(((2, "twice"), (3, "three times"), (4, "four times")))
    E, longer = k * e, f"Each edge of cube B is {times} as long as each edge of cube A. "
    if rng.random() < 0.5:
        return number(rng, f"The total surface area of cube A is {6 * e * e} square inches. {longer}What is the volume of cube B, in cubic inches?", E ** 3,
                      [(e ** 3, "This is the volume of cube A."), (k * e ** 3, f"All three dimensions are {k} times as long, not one of them."), (k * k * e ** 3, f"This multiplies the volume of cube A by the square of {k}; a volume grows with the cube."), (6 * E * E, "This is the surface area of cube B."), (E * E, "This is the area of one face of cube B."), (6 * E ** 3, "The 6 belongs to a surface area, not to a volume.")],
                      f"Each of the 6 faces of cube A has an area of {6 * e * e}/6 = {e * e}, so its edge is {e} inches. The edge of cube B is {k} × {e} = {E} inches, and its volume is {E} × {E} × {E} = {E ** 3:,}.", pos=True)
    return number(rng, f"The volume of cube A is {e ** 3:,} cubic inches. {longer}What is the total surface area of cube B, in square inches?", 6 * E * E,
                  [(6 * e * e, "This is the surface area of cube A."), (6 * k * e * e, f"Both dimensions of each face are {k} times as long, not one of them."), (E * E, "This is the area of one face of cube B."), (E ** 3, "This is the volume of cube B."), (4 * E * E, "A cube has 6 faces, not 4."), (6 * k ** 3 * e * e, f"This multiplies the area by the cube of {k}; an area grows with the square."), (12 * E, "This is the total length of the edges of cube B.")],
                  f"The edge of cube A is the number whose cube is {e ** 3:,}, which is {e} inches. The edge of cube B is {k} × {e} = {E} inches. Each of its faces has an area of {E * E}, so the surface area is 6 × {E * E} = {6 * E * E:,}.", pos=True)


_BORDERS = [("swimming pool", "tiled walkway", "meters"), ("flower bed", "gravel path", "feet"), ("painting", "wooden frame", "inches")]


def av_border(rng, d):
    form = rng.choice(("width", "area", "box"))
    if form == "box":
        x, a, b = rng.randint(2, 5), rng.randint(4, 16), rng.randint(4, 16)
        need(a != b)
        L, W = a + 2 * x, b + 2 * x
        return number(rng, f"A square with sides of {x} inches is cut from each corner of a rectangular sheet of cardboard that measures {L} inches by {W} inches. The flaps are folded up to make an open box. What is the volume of the box, in cubic inches?", a * b * x,
                      [((L - x) * (W - x) * x, f"A square is cut from both ends of each side, so each dimension loses {2 * x}."), (L * W * x, "The base is smaller than the sheet."), (a * b, "This is the area of the base."), (L * W - 4 * x * x, "This is the area of the cardboard that is left."), (2 * a * b * x, f"The box is {x} inches high, not {2 * x}."), ((L - x) * (W - x), "This is an area, and it takes one square from each side instead of two.")],
                      f"The base is {L} − {2 * x} = {a} inches by {W} − {2 * x} = {b} inches, and the height is {x} inches. The volume is {a} × {b} × {x} = {a * b * x}.", pos=True)
    w, x = rng.randint(5, 20), rng.randint(1, 6)
    l = w + rng.randint(1, 12)
    A, B = w * l, (w + 2 * x) * (l + 2 * x)
    inside, edge, u = rng.choice(_BORDERS)
    stem = f"A rectangular {inside} is {l} {u} long and {w} {u} wide. "
    if form == "width":
        return number(rng, stem + f"A {edge} of the same width on all four sides surrounds it. The {inside} and the {edge} together cover {B} square {u}. What is the width of the {edge}, in {u}?", x,
                      [(2 * x, f"The {edge} is on both sides, so the length grows by twice its width."), (F(B - A, 2 * (l + w)), "This leaves out the four corners."), (x + 1, f"The outside would then measure {l + 2 * x + 2} by {w + 2 * x + 2}, which is too large."), (F(x, 2), f"With this width the total area would be {(w + x) * (l + x)} square {u}."), (3 * x, f"The outside would then measure {l + 6 * x} by {w + 6 * x}, which is far too large."), (w + 2 * x, f"This is the outside width, with the {edge} on both sides.")],
                      f"If the width is x, then ({l} + 2x)({w} + 2x) = {B}. The positive solution is x = {x}. Check: {l + 2 * x} × {w + 2 * x} = {B}.", pos=True)
    foot = {"meters": "meter", "feet": "foot", "inches": "inch"}[u] if x == 1 else u
    return number(rng, stem + f"A {edge} that is {x} {foot} wide on all four sides surrounds it. What is the area of the {edge} alone, in square {u}?", B - A,
                  [(B, f"This includes the {inside}."), ((w + x) * (l + x) - A, f"The {edge} is on both sides, so each dimension grows by {2 * x}, not {x}."), (2 * x * (l + w), "This leaves out the four corners."), (2 * (l + w + 4 * x), "This is the outside perimeter."), (A, f"This is the area of the {inside}."), (x * (l + w), "This covers two of the four sides and leaves out the corners.")],
                  f"The outside measures {l} + {2 * x} = {l + 2 * x} by {w} + {2 * x} = {w + 2 * x}, an area of {B}. The {inside} covers {l} × {w} = {A}. The {edge} covers {B} − {A} = {B - A}.", pos=True)


# ------------------------------------------------------------------- circles

def _circle(h, k, r2):
    part = lambda v, c: f"({lin(1, -c, v)})²" if c else f"{v}²"
    return f"{part('x', h)} + {part('y', k)} = {r2}"


def ci_plane(rng, d):
    form = rng.choice(("extreme", "ends", "tangent", "moved"))
    h, k, r = nz(rng, -8, 8), nz(rng, -8, 8), rng.randint(2, 11)
    if form == "extreme":
        c, axis, sign = r * r - h * h - k * k, rng.choice("xy"), rng.choice((1, -1))
        o, side = (h, k) if axis == "x" else (k, h)
        val = o + sign * r
        need(c and abs(h) != abs(k) and val)
        most, least = ("greatest", "least") if sign > 0 else ("least", "greatest")
        return number(rng, f"The graph of x² + y² {'+' if h < 0 else '−'} {2 * abs(h)}x {'+' if k < 0 else '−'} {2 * abs(k)}y = {show(c)} in the xy-plane is a circle. What is the {most} {axis}-coordinate of any point on the circle?", val,
                      [(-o + sign * r, "The center has the opposite signs to the ones in the equation."), (o - sign * r, f"This is the {least} {axis}-coordinate."), (o, f"This is the {axis}-coordinate of the center."), (sign * r, "This leaves out the center: it would be right for a circle around the origin."), (o + sign * r * r, "This uses the square of the radius."), (side + sign * r, "This uses the other coordinate of the center.")],
                      f"Completing the squares gives {_circle(h, k, r * r)}. The center is ({show(h)}, {show(k)}) and the radius is {r}. The {most} {axis}-coordinate is {show(o)} {'+' if sign > 0 else '−'} {r} = {show(val)}.")
    if form == "ends":
        dx, dy = nz(rng, -6, 6), nz(rng, -6, 6)
        r2 = dx * dx + dy * dy
        need(abs(dx) != abs(dy))
        p, q = (h - dx, k - dy), (h + dx, k + dy)
        return words(rng, f"In the xy-plane, the points ({show(p[0])}, {show(p[1])}) and ({show(q[0])}, {show(q[1])}) are the ends of a diameter of a circle. Which equation represents the circle?", _circle(h, k, r2),
                     [(_circle(h, k, 4 * r2), "This uses the square of the diameter instead of the radius."), (_circle(-h, -k, r2), "The signs of the center are reversed."), (_circle(-h, -k, 4 * r2), "The signs of the center are reversed, and this uses the diameter."), (_circle(p[0], p[1], r2), "This puts the center at one end of the diameter.")],
                     f"The center is the midpoint, ({show(h)}, {show(k)}). The square of the radius is the square of the distance from there to an end: {dx * dx} + {dy * dy} = {r2}.")
    if form == "tangent":
        dx, dy = nz(rng, -7, 7), nz(rng, -7, 7)
        need(abs(dx) != abs(dy) and h + dx)
        return number(rng, f"In the xy-plane, a circle has its center at ({show(h)}, {show(k)}). A line is tangent to the circle at the point ({show(h + dx)}, {show(k + dy)}). What is the slope of the line?", F(-dx, dy),
                      [(F(dy, dx), "This is the slope of the radius. A tangent is perpendicular to the radius at that point."), (F(-dy, dx), "Take the reciprocal as well as the opposite sign."), (F(dx, dy), "Perpendicular slopes have opposite signs."), (F(k + dy, h + dx), "This is the slope from the origin to the point."), (F(k, h), "This is the slope from the origin to the center.")],
                      f"The radius to the point has slope {show(dy)} ÷ {par(dx)} = {show(F(dy, dx))}. The tangent is perpendicular to it, so its slope is {show(F(-dx, dy))}.")
    a, b = nz(rng, -7, 7), nz(rng, -7, 7)
    need(h + a and k + b)
    unit = lambda v: f"{abs(v)} unit{'s' if abs(v) > 1 else ''}"
    return words(rng, f"The graph of {_circle(h, k, r * r)} in the xy-plane is translated {unit(a)} to the {'right' if a > 0 else 'left'} and {unit(b)} {'up' if b > 0 else 'down'}. Which equation represents the resulting circle?", _circle(h + a, k + b, r * r),
                 [(_circle(h - a, k - b, r * r), "This moves the circle the opposite way."), (_circle(-h + a, -k + b, r * r), "The center of the first circle is read with the wrong signs."), (_circle(h + a, k - b, r * r), f"This moves the circle {'down' if b > 0 else 'up'}."), (_circle(h - a, k + b, r * r), f"This moves the circle to the {'left' if a > 0 else 'right'}.")],
                 f"The center moves from ({show(h)}, {show(k)}) to ({show(h + a)}, {show(k + b)}), and the radius stays {r}.")


def ci_radians(rng, d):
    t, r = F(rng.randint(1, 11), rng.choice((3, 4, 5, 6, 9))), rng.randint(2, 18)
    L = t * r
    need(t < 2 and t != 1 and L.denominator == 1)
    stem = f"In a circle, a central angle of {pi_(t)} radians cuts off an arc with a length of {pi_(L)} centimeters. "
    made = f"The length of an arc is the radius times the angle in radians, so the radius is {term(L, 'π')} ÷ ({pi_(t)}), or {r} centimeters. "
    if rng.random() < 0.55:
        val = t * r * r / 2
        need(val.denominator == 1)
        return number(rng, stem + "What is the area, in square centimeters, of the sector formed by the angle?", val,
                      [(2 * val, "The area of a sector is half of the square of the radius times the angle."), (r * r, "This is the area of the whole circle."), (val / 2, "The area of a sector is half, not a quarter, of the arc length times the radius."), (L, "This is the length of the arc."), (2 * r, "This is the circumference of the circle."), (L * L / 2, "This squares the arc length instead of the radius.")],
                      made + f"The area of the sector is ½ × {r * r} × {pi_(t)}, which is {pi_(val)}.", fmt=pi_, pos=True)
    return number(rng, stem + "What is the circumference of the circle, in centimeters?", 2 * r,
                  [(r, "The circumference is 2πr, not πr."), (r * r, "This is the area of the circle."), (L * t, "Divide the arc length by the angle to find the radius; do not multiply."), (2 * L, "The arc is not half of the circle."), (2 * L * t, "Divide the arc length by the angle; do not multiply."), (4 * r, "The circumference is 2πr, not 4πr.")],
                  made + f"The circumference is 2π × {r}, which is {pi_(2 * r)}.", fmt=pi_, pos=True)


def ci_sector(rng, d):
    deg = rng.choice((30, 40, 45, 60, 72, 80, 90, 100, 120, 135, 144, 150, 160, 200, 210, 225, 240, 270))
    r, part = rng.randint(2, 18), F(deg, 360)
    area, arc = part * r * r, part * 2 * r
    need(area.denominator == 1 and arc.denominator == 1 and area != arc)
    if rng.random() < 0.5:
        return number(rng, f"A sector of a circle has a central angle of {deg}° and an area of {pi_(area)} square inches. What is the length, in inches, of the arc of the sector?", arc,
                      [(arc * 2, "The circumference is 2πr, not 4πr."), (arc / 2, "The circumference is 2πr, not πr."), (2 * r, "This is the whole circumference."), (area, "This is the area of the sector."), (part * area, f"The area already takes the {deg}° into account."), (r * r, "This is the area of the whole circle.")],
                      f"The sector is {deg}/360 of the circle, so the circle has an area of {pi_(r * r)} and a radius of {r}. The arc is {deg}/360 of the circumference, {pi_(2 * r)}, which is {pi_(arc)}.", fmt=pi_, pos=True)
    return number(rng, f"An arc of a circle has a central angle of {deg}° and a length of {pi_(arc)} inches. What is the area, in square inches, of the sector that the arc bounds?", area,
                  [(r * r, "This is the area of the whole circle."), (area * 2, "The area of the circle is πr², not 2πr²."), (arc, "This is the length of the arc."), (area * 4, "This uses the diameter in place of the radius."), (area / 2, "The area of the circle is πr², not half of that."), (part * arc * arc, "This uses the length of the arc in place of the radius.")],
                  f"The arc is {deg}/360 of the circle, so the circumference is {pi_(2 * r)} and the radius is {r}. The sector is {deg}/360 of {pi_(r * r)}, which is {pi_(area)}.", fmt=pi_, pos=True)


def ci_chord(rng, d):
    form = rng.choice(("chord", "tangent", "diameter"))
    a, b, c = triple(rng, 45)
    if form == "chord":
        return number(rng, f"A chord of a circle is {2 * a} centimeters long and lies {b} centimeters from the center of the circle. What is the area of the circle, in square centimeters?", c * c,
                      [(4 * a * a + b * b, "Use half of the chord: the perpendicular from the center cuts it in two."), (a * a, "This uses half of the chord as the radius."), (2 * c, "This is the circumference."), (b * b, "This uses the distance to the chord as the radius."), (4 * c * c, "This uses the diameter in place of the radius."), (abs(b * b - a * a), "The radius is the hypotenuse, so the squares are added.")],
                      f"The perpendicular from the center cuts the chord into halves of {a}. The radius is the hypotenuse of a right triangle with legs {a} and {b}, and its square is {a * a} + {b * b} = {c * c}. The area is {pi_(c * c)}.", fmt=pi_, pos=True)
    if form == "tangent":
        return number(rng, f"Line PA is tangent to a circle at point A. The center of the circle is O, PA is {b} inches long, and PO is {c} inches long. What is the circumference of the circle, in inches?", 2 * a,
                      [(a, "The circumference is 2πr, not πr."), (2 * (c - b), "The radius is not the difference of the two lengths; use the Pythagorean theorem."), (a * a, "This is the area of the circle."), (2 * b, "This uses PA as the radius."), (2 * c, "This uses PO as the radius."), (4 * a, "The circumference is 2πr, not 4πr.")],
                      f"The radius to A is perpendicular to the tangent, so triangle PAO has a right angle at A. The square of the radius is {c * c} − {b * b} = {a * a}, and the radius is {a}. The circumference is {pi_(2 * a)}.", fmt=pi_, pos=True)
    if c % 2:
        a, b, c = 2 * a, 2 * b, 2 * c
    return number(rng, f"Points A, B and C lie on a circle, and AB is a diameter. AC is {a} feet long and BC is {b} feet long. What is the area of the circle, in square feet?", F(c * c, 4),
                  [(c * c, "The hypotenuse AB is the diameter. Halve it to find the radius."), (c, "This is the circumference."), (F((a + b) ** 2, 4), "The diameter is found with the Pythagorean theorem, not by adding the two lengths."), (F(c * c, 2), "Halve the diameter before squaring it."), (F(a * b, 2), "This multiplies π by the area of the triangle."), (F(max(a, b) ** 2, 4), "The diameter is AB, not one of the shorter sides.")],
                  f"An angle inscribed in a half circle is a right angle, so the square of AB is {a * a} + {b * b} = {c * c} and AB is {c}. The radius is {c // 2}, and the area is {pi_(F(c * c, 4))}.", fmt=pi_, pos=True)


# ------------------------------------------------------------------- right triangles

_FLAT = [("screen", "inches"), ("field", "yards"), ("tabletop", "inches"), ("courtyard", "meters")]


def rt_theorem(rng, d):
    form = rng.choice(("sum", "legs", "points"))
    a, b, c = triple(rng, 45)
    if form == "sum":
        what, u = rng.choice(_FLAT)
        return number(rng, f"The perimeter of a rectangular {what} is {2 * (a + b)} {u}, and its diagonal is {c} {u} long. What is the area of the {what}, in square {u}?", a * b,
                      [(F(a * b, 2), "This is the area of one of the two triangles that the diagonal makes."), (2 * a * b, "This is twice the area: the square of the sum has a middle term of twice the product."), ((a + b) * c, "The diagonal is not a side of the rectangle."), (c * c, "This is the square of the diagonal."), (F((a + b) ** 2, 4), "This would be right if the rectangle were a square."), (a + b + c, "This is the perimeter of one of the triangles.")],
                      f"The length and width add to {a + b}, and their squares add to {c * c}. The square of the sum, {(a + b) ** 2}, is the sum of the squares plus twice the area. So the area is ({(a + b) ** 2} − {c * c})/2 = {a * b}.", pos=True)
    if form == "legs":
        a, b = sorted((a, b))
        g, (unit, units) = b - a, rng.choice((("centimeter", "centimeters"), ("inch", "inches"), ("foot", "feet"), ("meter", "meters")))
        return number(rng, f"One leg of a right triangle is {g} {units if g > 1 else unit} longer than the other leg. The hypotenuse is {c} {units} long. What is the perimeter of the triangle, in {units}?", a + b + c,
                      [(a + b, "This leaves out the hypotenuse."), (F(a * b, 2), "This is the area of the triangle."), (2 * c + g, "Neither leg is as long as the hypotenuse."), (2 * a + c, "This counts the shorter leg twice and leaves out the longer one."), (2 * b + c, "This counts the longer leg twice and leaves out the shorter one."), (a, "This is the length of the shorter leg.")],
                      f"If the shorter leg is x, then x² + (x + {g})² = {c * c}. The positive solution is x = {a}, so the legs are {a} and {b}. The perimeter is {a} + {b} + {c} = {a + b + c}.", pos=True)
    x, y, side, up = nz(rng, -9, 9), nz(rng, -9, 9), rng.choice((1, -1)), rng.choice((1, -1))
    val = x + side * a
    need(val and a < 40)
    return number(rng, f"In the xy-plane, the distance between the points ({show(x)}, {show(y)}) and (k, {show(y + up * b)}) is {c}, where k is a constant and k {'>' if side > 0 else '<'} {show(x)}. What is the value of k?", val,
                  [(x - side * a, f"This is on the other side: k must be {'greater' if side > 0 else 'less'} than {show(x)}."), (side * a, f"This is the change in x. Add it to {show(x)}."), (x + side * (c - b), "The distances along the axes do not add up to the straight distance."), (x + side * c, "This would be right if the two points had the same y-coordinate."), (x + side * b, "This is the change in y, not in x.")],
                  f"The y-coordinates differ by {b}. The square of the difference between the x-coordinates is {c * c} − {b * b} = {a * a}, so they differ by {a}. Then k = {show(x)} {'+' if side > 0 else '−'} {a} = {show(val)}.")


def rt_special(rng, d):
    form = rng.choice(("triangle", "altitude", "diagonal", "square", "longer", "sixty"))
    n = rng.randint(2, 15)
    if form == "triangle":
        s = 2 * n
        return words(rng, f"The perimeter of an equilateral triangle is {3 * s} inches. What is its area, in square inches?", f"{n * n}√3", [(f"{2 * n * n}√3", "The area is half of the base times the height."), (f"{2 * n * n}", "The height is not equal to a side."), (f"{n}√3", "This is the height of the triangle."), (f"{n * n}√2", "An altitude makes two 30°-60°-90° triangles, which use √3.")],
                     f"Each side is {s} inches long. An altitude cuts the triangle into two 30°-60°-90° triangles and is {n}√3 inches long. The area is half of {s} times {n}√3.")
    if form == "altitude":
        return number(rng, f"An altitude of an equilateral triangle is {n}√3 feet long. What is the perimeter of the triangle, in feet?", 6 * n,
                      [(2 * n, "This is one side."), (3 * n, f"The altitude cuts the base into halves of {n}, so a side is {2 * n}."), (9 * n, f"A side is {2 * n}, not {3 * n}."), (4 * n, "A triangle has three sides, not two."), (12 * n, f"Each side is {2 * n}, not {4 * n}."), (3 * n * n, "This multiplies lengths that should be added.")],
                      f"The altitude is the longer leg of a 30°-60°-90° triangle, so the shorter leg is {n} and the hypotenuse, a side of the equilateral triangle, is {2 * n}. The perimeter is 3 × {2 * n} = {6 * n}.", pos=True)
    if form == "diagonal":
        k, word = rng.choice(((2, "twice"), (3, "three times"), (4, "four times")))
        q = k * k + 1
        return number(rng, f"The length of a rectangle is {word} its width, and its diagonal is {n}√{q} meters long. What is the perimeter of the rectangle, in meters?", 2 * (k + 1) * n,
                      [(k * n * n, "This is the area of the rectangle."), ((k + 1) * n, "This adds one length and one width; a perimeter has two of each."), (k * n, "This is the length."), (4 * k * n, "This counts four lengths. Two of the sides are widths."), ((k + 2) * n, "This counts the length only once."), ((2 * k + 1) * n, "This counts the width only once."), (4 * (k + 1) * n, "This counts every side twice.")],
                      f"If the width is w, then the square of the diagonal is w² + ({k}w)² = {q}w², so the diagonal is w√{q}. That makes w = {n} and the length {k * n}. The perimeter is 2 × ({n} + {k * n}) = {2 * (k + 1) * n}.", pos=True)
    if form == "square":
        return number(rng, f"The diagonal of a square is {2 * n} meters long. What is the area of the square, in square meters?", 2 * n * n,
                      [(4 * n * n, "This is the square of the diagonal, not of a side."), (n * n, "Half of the diagonal is not a side."), (4 * n, "This is the perimeter of a square with sides half as long as the diagonal."), (8 * n * n, "A side is the diagonal divided by √2, not multiplied by it."), (F(n * n, 2), "Two triangles make up the square, and each has half of the diagonal as its height.")],
                      f"If a side is s, then s² + s² is the square of the diagonal, {4 * n * n}. So the area, s², is {4 * n * n}/2 = {2 * n * n}.", pos=True)
    if form == "longer":
        return words(rng, f"In a right triangle, one angle measures 30°, and the longer leg is {n}√3 centimeters long. What is the perimeter of the triangle, in centimeters?", f"{3 * n} + {n}√3",
                     [(f"{3 * n} + {n}√2", "A 30°-60°-90° triangle uses √3."), (f"{n} + {3 * n}√3", f"Only the longer leg has the factor √3. The hypotenuse is {2 * n}."), (f"{2 * n} + {n}√3", "This leaves out one of the sides."), (f"{4 * n} + {n}√3", f"The shorter leg is {n}, not {2 * n}.")],
                     f"The sides are in the ratio 1 to √3 to 2. The longer leg is {n}√3, so the shorter leg is {n} and the hypotenuse is {2 * n}. The two whole numbers add to {3 * n}.")
    n = 2 * rng.randint(1, 8)
    return words(rng, f"In a right triangle, one angle measures 60°, and the hypotenuse is {2 * n} centimeters long. What is the area of the triangle, in square centimeters?", f"{n * n // 2}√3",
                 [(f"{n * n}√3", "The area is half of the product of the legs."), (f"{2 * n * n}√3", "The hypotenuse is not one of the legs."), (f"{n * n // 2}√2", "A 30°-60°-90° triangle uses √3."), (f"{n * n // 2}", "The two legs are not equal.")],
                 f"The sides are in the ratio 1 to √3 to 2, so the legs are {n} and {n}√3. The area is half of {n} times {n}√3.")


def rt_altitude(rng, d):
    a, b, c = rng.choice(_TRIPLES[:5])
    if rng.random() < 0.5:
        a, b = b, a
    t = F(rng.randint(1, 12), rng.choice((1, 2, 5, c)) if c < 14 else rng.choice((1, c)))
    A, B, C = a * c * t, b * c * t, c * c * t          # sides AC, BC, AB; the altitude and its foot are whole
    AD, DB, CD = a * a * t, b * b * t, a * b * t
    need(C < 700 and all(v.denominator == 1 for v in (A, B, C, AD, DB, CD)))
    A, B, C, AD, DB, CD = map(int, (A, B, C, AD, DB, CD))
    stem = "In triangle ABC, angle C is a right angle. The altitude from C meets side AB at point D. "
    form = rng.choice(("foot", "side", "height"))
    if form == "foot":
        return number(rng, stem + f"AC = {A} and AB = {C}. What is the length of AD?", AD,
                      [(DB, "This is DB."), (CD, "This is the altitude CD."), (C - A, "The three parts are not related by subtraction; the triangles are similar."), (F(C, 2), "The altitude does not cut AB in half unless the legs are equal."), (F(A * A, B), "Divide by the hypotenuse, AB."), (B, "This is BC.")],
                      f"Triangles ACD and ABC share angle A, and each has a right angle, so they are similar and AD/AC is equal to AC/AB. The length of AD is {A * A}/{C} = {AD}.", pos=True)
    if form == "side":
        return number(rng, stem + f"AD = {AD} and DB = {DB}. What is the length of AC?", A,
                      [(B, "This is BC."), (CD, "This is the altitude CD."), (F(C, 2), "This is half of AB."), (AD + CD, "AC is the hypotenuse of triangle ACD, not the sum of its legs."), (C, "This is AB.")],
                      f"The length of AB is {AD} + {DB} = {C}. Triangles ACD and ABC are similar, so the square of AC is AD times AB, or {AD} × {C} = {A * A}. The length of AC is {A}.", pos=True)
    return number(rng, stem + f"AD = {AD} and DB = {DB}. What is the length of CD?", CD,
                  [(F(AD + DB, 2), "This is half of AB."), (A, "This is AC."), (B, "This is BC."), (abs(DB - AD), "The two parts of AB are multiplied, not subtracted."), (AD * DB, "This is the square of CD."), (AD + DB, "This is AB."), (F(CD, 2), "Check: the square of this is a quarter of the product of AD and DB.")],
                  f"Triangles ACD and CBD are similar, so CD/AD is equal to DB/CD. The square of CD is {AD} × {DB} = {AD * DB}, so CD is {CD}.", pos=True)


# ------------------------------------------------------------------- trigonometry

def tr_cofunction(rng, d):
    a, c, x, b = rng.randint(1, 8), rng.randint(1, 8), rng.randint(3, 20), nz(rng, -25, 40)
    e = 90 - (a + c) * x - b
    A, B = a * x + b, c * x + e
    need(e and 5 < A < 85 and a != c and abs(e) < 60 and A != 45)
    total = f"{lin(a + c, b + e)} = 90"
    if rng.random() < 0.6:
        return number(rng, f"sin({lin(a, b)})° = cos({lin(c, e)})°\nIn the given equation, both angles are acute. What is the value of x?", x,
                      [(F(e - b, a - c), "The two angles are not equal; they add to 90°."), (F(180 - b - e, a + c), "The angles add to 90°, not to 180°."), (A, "This is the measure of the first angle."), (B, "This is the measure of the second angle."), (F(90 + b + e, a + c), "Check the signs when moving the constants."), (F(90 - b - e, a * c), "Add the coefficients of x; do not multiply them.")],
                      f"The sine of an acute angle equals the cosine of its complement, so the angles add to 90: {total}. So {a + c}x = {90 - b - e} and x = {x}.", pos=True)
    return number(rng, f"In triangle PQR, angle R is a right angle. Angle P measures ({lin(a, b)})°, and sin P = cos({lin(c, e)})°, where 0 < {lin(c, e)} < 90. What is the measure of angle Q, in degrees?", B,
                  [(A, "This is the measure of angle P."), (x, "This is the value of x."), (90 - x, "This takes x for the measure of angle P."), (180 - A, "Angles P and Q add to 90°, because R is a right angle."), (abs(B - A), "This is the difference between the two angles."), (F(B, 2), "Angles P and Q add to 90°. With this value they do not.")],
                  f"Since the sine of P equals the cosine of the other angle, the two add to 90: {total}, so x = {x}. Angle P measures {A}°, and angle Q measures 90° − {A}° = {B}°.", pos=True)


def tr_ratio(rng, d):
    p, q, h = rng.choice(_TRIPLES)
    if rng.random() < 0.5:
        p, q = q, p
    k, form = rng.randint(2, 7), rng.choice(("area", "perimeter", "similar"))
    at_a = {"sin": F(p, h), "cos": F(q, h), "tan": F(p, q)}
    if form == "similar":
        at_b = {"sin": F(q, h), "cos": F(p, h), "tan": F(q, p)}
        f1, f2 = rng.choice([("sin", "cos"), ("cos", "sin"), ("tan", "tan"), ("sin", "tan"), ("cos", "tan"), ("tan", "sin")])
        use, angle = (at_a, "D") if rng.random() < 0.4 else (at_b, "E")
        val = use[f2]
        need(val != at_a[f1])
        pool = [(at_a["sin"], "sin A"), (at_a["cos"], "cos A"), (at_a["tan"], "tan A"), (at_b["tan"], "tan B")]
        return number(rng, f"Triangle ABC is similar to triangle DEF, where A, B and C correspond to D, E and F, and angle C is a right angle. Each side of triangle DEF is {k} times as long as the matching side of triangle ABC. If {f1} A = {show(at_a[f1])}, what is the value of {f2} {angle}?", val,
                      [(v, f"This is the value of {name}.") for v, name in pool] + [(val * k, f"Similar triangles have equal angles, so the {k} does not change the ratio."), (val / k, f"Similar triangles have equal angles, so the {k} does not change the ratio.")],
                      f"Matching angles are equal, so the size of the triangle does not matter. The side opposite angle A, the side next to it and the hypotenuse are in the ratio {p} to {q} to {h}. " + ("Angle E equals angle B, for which the first two change places. " if angle == "E" else "Angle D equals angle A. ") + f"So {f2} {angle} = {show(val)}.", pos=True)
    f1 = rng.choice(("sin", "cos", "tan"))
    side, length = rng.choice([("AB", h * k), ("BC", p * k), ("AC", q * k)])
    P, Q, H = p * k, q * k, h * k
    given = f"In triangle ABC, angle C is a right angle, {f1} A = {show(at_a[f1])}, and {side} = {length}. "
    made = f"The sides are in the ratio {p} to {q} to {h}, and the given length makes them {P}, {Q} and {H}. "
    if form == "area":
        return number(rng, given + "What is the area of the triangle?", F(P * Q, 2),
                      [(P * Q, "The area is half of the product of the legs."), (F(P * H, 2), "The hypotenuse is not one of the two perpendicular sides."), (F(Q * H, 2), "The hypotenuse is not one of the two perpendicular sides."), (P + Q + H, "This is the perimeter."), (F(p * q, 2), f"The ratio gives sides of {p}, {q} and {h}; this triangle is {k} times as large."), (F(p * q * k, 2), f"Both legs are {k} times as long, so the area is {k * k} times as large.")],
                      made + f"The area is ½ × {P} × {Q} = {F(P * Q, 2)}.", pos=True)
    return number(rng, given + "What is the perimeter of the triangle?", P + Q + H,
                  [(P + Q, "This leaves out the hypotenuse."), (p + q + h, f"The ratio gives sides of {p}, {q} and {h}; this triangle is {k} times as large."), (F(P * Q, 2), "This is the area."), (H + P, "This leaves out one of the legs."), (H + Q, "This leaves out one of the legs."), (2 * (P + Q), "This is the perimeter of a rectangle with these legs as its sides."), ((p + q + h) * (k + 1), f"The sides are {k} times {p}, {q} and {h}, not {k + 1} times.")],
                  made + f"The perimeter is {P} + {Q} + {H} = {P + Q + H}.", pos=True)


_TALL = [("a flagpole on the roof of a building", "flagpole"), ("a statue on top of a column", "statue"), ("an antenna on top of a tower", "antenna")]


def tr_height(rng, d):
    x, y = rng.sample([F(1, 2), F(3, 4), F(2, 3), F(4, 3), F(3, 5), F(5, 4), F(2, 5), F(7, 10), F(1, 4), F(4, 5), F(9, 10), F(6, 5)], 2)
    D = rng.randrange(20, 160, 10)
    need(x > y and (D * x).denominator == 1)
    if rng.random() < 0.55:
        need((D * y).denominator == 1)
        top, low, (on, what) = int(D * x), int(D * y), rng.choice(_TALL)
        return number(rng, f"From a point on level ground {D} feet from the base, the top of {on} is seen at an angle A above the ground, and the bottom of the {what} at an angle B above the ground. If tan A = {show(x)} and tan B = {show(y)}, how many feet tall is the {what}?", top - low,
                      [(top, f"This is the height of the top of the {what} above the ground."), (low, f"This is the height of the bottom of the {what} above the ground."), (top + low, "This adds the two heights."), (D / y - D / x, "The tangent is the height divided by the distance along the ground, so multiply the distance by it."), (D, "This is the distance along the ground."), (abs(D - top), "This compares the height of the top with the distance along the ground."), (abs(D - low), f"This compares the height of the bottom of the {what} with the distance along the ground.")],
                      f"The top is {D} × {show(x)} = {top} feet above the ground, and the bottom is {D} × {show(y)} = {low} feet. The {what} is {top} − {low} = {count(top - low, 'feet')} tall.", pos=True, whole=True)
    high, far = int(D * x), D * x / y
    need(far.denominator == 1 and far - D < 400)
    far = int(far)
    return number(rng, f"A person standing {D} feet from the base of a cliff sees its top at an angle A above level ground. The person walks straight back from the cliff until the top is seen at an angle B. If tan A = {show(x)} and tan B = {show(y)}, how many feet did the person walk?", far - D,
                  [(far, "This is the final distance from the cliff."), (high, "This is the height of the cliff."), (D * (x - y), "The height is the same both times, so the tangents are not subtracted."), (high * y, "Divide the height by tan B; do not multiply."), (far + D, "Subtract the two distances; do not add them."), (D * y / x, "The ratio is upside down.")],
                  f"The cliff is {D} × {show(x)} = {high} feet high. The second distance is {high} ÷ ({show(y)}) = {far} feet. The person walked {far} − {D} = {far - D} feet.", pos=True, whole=True)


def tr_radian(rng, d):
    if rng.random() < 0.6:
        n = rng.choice((5, 7, 8, 9, 10, 12))
        t = F(rng.choice([v for v in range(1, n) if math.gcd(v, n) == 1]), n)
        sine = rng.random() < 0.5
        f = math.sin if sine else math.cos
        val = f(float(t) * math.pi)
        turn, mirror = [2 + t, t - 2], (1 - t if sine else rng.choice((2 - t, -t)))
        right = rng.choice(turn) if rng.random() < 0.4 else mirror
        pool = {1 + t: "Adding π turns the angle halfway around, which changes the sign.", t - 1: "Taking π away turns the angle halfway around, which changes the sign.", 2 - t: "This angle has the same cosine and the opposite sine.", 1 - t: "This angle has the same sine and the opposite cosine.",
                F(1, 2) + t: "Adding a quarter turn changes the sine and the cosine.", F(1, 2) - t: "The complement of an angle has its sine and cosine swapped."}
        if sine:
            pool[-t] = "Changing the sign of an angle changes the sign of its sine."
        bad = [(pi_(v), note) for v, note in pool.items() if v and abs(f(float(v) * math.pi) - val) > 1e-6]
        need(len(bad) >= 3)
        why = "end at the same point, one whole turn apart" if right in turn else f"are mirror images across the {'y' if sine else 'x'}-axis, so their {'y' if sine else 'x'}-coordinates are equal"
        picked = rng.sample(bad, 3)
        need(right > 0 or any(o.startswith("−") for o, _ in picked))
        return words(rng, f"Which angle, in radians, has the same {'sine' if sine else 'cosine'} as {pi_(t)}?", pi_(right), picked, f"On the unit circle, the points for {pi_(t)} and {pi_(right)} {why}. The {'sine is the y' if sine else 'cosine is the x'}-coordinate.")
    p, A = F(rng.randint(1, 11), rng.choice((4, 5, 6, 9, 10, 12))), rng.randrange(20, 100, 5)
    need(p < 1 and p != F(1, 2))
    more = int(p * 180)
    B = A + more
    return number(rng, f"Angle P measures {A}°. The measure of angle Q is {pi_(p)} radians greater than the measure of angle P. What is the measure of angle Q, in degrees?", B,
                  [(more, "This is only the difference between the two angles."), (A + 2 * more, "This takes 360° for π radians, which is a half turn."), (A + F(more, 2), "This takes 90° for π radians, which is a half turn."), (abs(A - more), "Angle Q is greater than angle P, not less."), (180 - A, "Nothing says that the two angles add to 180°."), (A + p * 100, "This takes 100° for π radians.")],
                  f"In degrees, {pi_(p)} radians is {show(p)} × 180 = {more}. Angle Q measures {A} + {more} = {B} degrees.", pos=True)


# ------------------------------------------------------------------- angles and triangles

def an_parallel(rng, d):
    a, c = rng.sample(range(2, 8), 2)
    x, b = rng.randint(6, 25), nz(rng, -20, 40)
    A = a * x + b
    need(25 < A < 155 and A != 90)
    if rng.random() < 0.5:
        e, k = 180 - A - c * x, rng.randint(2, 4)
        need(e and abs(e) < 90 and (180 - A) % k == 0)
        return number(rng, f"Two parallel lines are cut by a transversal. Two angles between the parallel lines, on the same side of the transversal, measure ({lin(a, b)})° and ({lin(c, e)})°. The angle that forms a straight line with the first of these measures {k}y°. What is the value of y?", (180 - A) // k,
                      [(x, "This is the value of x."), (180 - A, f"This is {k}y. Divide it by {k}."), (F(A, k), "This uses the first angle instead of its supplement."), (A, "This is the measure of the first angle."), (F(180 - F(e - b, a - c) * a - b, k), "The first two angles add to 180°; they are not equal."), (F(90 - A, k), "Angles on a straight line add to 180°, not to 90°.")],
                      f"The two angles between the parallel lines add to 180: {lin(a + c, b + e)} = 180, so x = {x} and the first angle measures {A}°. Its supplement measures 180° − {A}° = {180 - A}°, so {k}y = {180 - A} and y = {(180 - A) // k}.", pos=True)
    e = A - c * x
    need(e and abs(e) < 90)
    return number(rng, f"Two parallel lines are cut by a transversal. A pair of corresponding angles measure ({lin(a, b)})° and ({lin(c, e)})°. What is the measure, in degrees, of an angle that is supplementary to either of them?", 180 - A,
                  [(A, "This is the measure of each of the corresponding angles."), (x, "This is the value of x."), (abs(90 - A), "Supplementary angles add to 180°, not to 90°."), (180 - F(180 - b - e, a + c) * a - b, "Corresponding angles are equal; they do not add to 180°."), (180 - x, "This takes x for the measure of the angle."), (F(180 - A, 2), "This is half of the supplement.")],
                  f"Corresponding angles are equal: {lin(a, b)} = {lin(c, e)}, so x = {x} and each angle measures {A}°. A supplementary angle measures 180° − {A}° = {180 - A}°.", pos=True)


def an_triangle(rng, d):
    form = rng.choice(("isosceles", "bisectors", "outside", "ratio"))
    if form == "isosceles":
        A = rng.randrange(12, 58, 2)
        base = 90 - A // 2
        need(base != 2 * A)
        return number(rng, f"In triangle ABC, AB = AC and angle A measures {A}°. Point D lies on side AC so that BD = BC. What is the measure of angle ABD, in degrees?", base - A,
                      [(base, "This is the whole angle ABC."), (A, "This is the measure of angle DBC, which here equals angle A."), (F(base, 2), "BD does not cut angle ABC in half."), (180 - base, "This is the measure of angle ADB."), (90 - A, "No right angle is given."), (180 - 2 * A, "Angle A is not one of two equal angles in triangle ABD.")],
                      f"Angles ABC and C each measure (180 − {A})/2 = {base} degrees. Since BD = BC, angle BDC also measures {base}°, which leaves {A}° for angle DBC. So angle ABD measures {base}° − {A}° = {base - A}°.", pos=True)
    if form == "bisectors":
        A = rng.randrange(20, 150, 4)
        half = 90 - A // 2
        return number(rng, f"In triangle ABC, angle A measures {A}°. The bisectors of angle B and angle C meet at point P. What is the measure of angle BPC, in degrees?", 180 - half,
                      [(180 - A, "This is the sum of angles B and C."), (half, "This is half of the sum of angles B and C. Take it from 180°."), (180 - A // 2, "Halve the sum of angles B and C, not angle A."), (2 * A, "Doubling angle A does not follow from the halves of the other two."), (90 + A, "Only half of angle A is added to 90°."), (A, "Angle BPC is larger than angle A, because P is inside the triangle.")],
                      f"Angles B and C add to 180° − {A}° = {180 - A}°, so their halves add to {half}°. In triangle BPC, angle BPC measures 180° − {half}° = {180 - half}°.", pos=True, below=180)
    if form == "outside":
        x, a, c, b, e = rng.randint(8, 30), rng.randint(2, 5), rng.randint(2, 5), nz(rng, -15, 25), nz(rng, -15, 25)
        A, B, k = a * x + b, c * x + e, a + c + rng.choice((-1, 1, 2))
        f = A + B - k * x
        need(A > 10 and B > 10 and A + B < 170 and f and abs(f) < 60 and A != B)
        return number(rng, f"In triangle ABC, angle A measures ({lin(a, b)})° and angle B measures ({lin(c, e)})°. Side BC is extended past C to point D, and angle ACD measures ({lin(k, f)})°. What is the measure of angle ACB, in degrees?", 180 - A - B,
                      [(A + B, "This is angle ACD, outside the triangle."), (x, "This is the value of x."), (A, "This is the measure of angle A."), (B, "This is the measure of angle B."), (180 - x, "This takes x for the measure of angle ACD."), (F(180 - A - B, 2), "Angle ACB and angle ACD add to 180°. With this value they do not.")],
                      f"The outside angle at C equals the sum of angles A and B: {lin(k, f)} = {lin(a + c, b + e)}, so x = {x}. Angle ACD measures {A + B}°, and angle ACB measures 180° − {A + B}° = {180 - A - B}°.", pos=True)
    p, q, r = rng.sample(range(1, 10), 3)
    s = p + q + r
    need(180 % s == 0 and s > 5)
    u = 180 // s
    low, mid, big = (v * u for v in sorted((p, q, r)))
    word, val = rng.choice((("greatest", 180 - big), ("least", 180 - low)))
    more = [(u, "This is one part of the ratio."), (mid, "This is the middle angle, inside the triangle.")] if word == "greatest" else [(180 - u, "This takes one part of the ratio for the angle.")]
    return number(rng, f"The measures of the three angles of a triangle are in the ratio {p} to {q} to {r}. One side of the triangle is extended at the vertex of the {word} angle. What is the measure, in degrees, of the angle formed outside the triangle at that vertex?", val,
                  [(180 - val, f"This is the {word} angle, inside the triangle."), (180 - mid, "This is the outside angle at the vertex of the middle angle."), (180 - low if word == "greatest" else 180 - big, f"This is the outside angle at the vertex of the {'least' if word == 'greatest' else 'greatest'} angle."), (360 - 2 * val, "The angles of a triangle add to 180°, not to 360°."), *more],
                  f"The parts add to {s}, so each part is 180/{s} = {u} degrees. The {word} angle measures {180 - val}°, and the outside angle measures 180° − {180 - val}° = {val}°.", pos=True, below=180)


def an_similar(rng, d):
    form = rng.choice(("inside", "cross", "area"))
    if form == "inside":
        p, q, t, j = rng.randint(2, 9), rng.randint(1, 9), rng.randint(1, 5), rng.randint(2, 8)
        AD, DB, DE = p * t, q * t, j * p
        need(p != q and DE != AD)
        BC = j * (p + q)
        return number(rng, f"In triangle ABC, point D is on side AB and point E is on side AC, and DE is parallel to BC. AD = {AD}, DB = {DB} and DE = {DE}. What is the length of BC?", BC,
                      [(j * q, "Compare DE with BC by using AD and the whole side AB, not DB."), (F(DE * AD, AD + DB), "The ratio is upside down: BC is longer than DE."), (DE + DB, "Similar triangles are related by a factor, not by adding."), (F(DE * (AD + DB), DB), "The small triangle has side AD, not DB."), (AD + DB, "This is the length of AB."), (2 * BC, "This doubles the length of BC.")],
                      f"Triangles ADE and ABC are similar. The length of AB is {AD} + {DB} = {AD + DB}, so the length of BC is {DE} × {AD + DB}/{AD} = {BC}.", pos=True)
    if form == "cross":
        (j, k), (u, v) = rng.sample(range(2, 9), 2), rng.sample(range(2, 8), 2)
        need(math.gcd(j, k) == 1)
        AE, ED, BE, EC = j * u, k * u, j * v, k * v
        need(BE != AE)
        return number(rng, f"Segments AD and BC cross at point E, and AB is parallel to CD. AE = {AE}, ED = {ED} and BC = {BE + EC}. What is the length of BE?", BE,
                      [(EC, "This is the length of EC."), (F((BE + EC) * AE, ED), "BC is the whole segment, so compare it with the whole of AD."), (F(BE + EC, 2), "E is not the midpoint of BC."), (AE, "The two triangles are similar, but BE and AE need not be equal."), (BE + EC - AE, "Similar triangles are related by a factor, not by subtracting."), (AE + ED, "This is the length of AD.")],
                      f"Triangles ABE and DCE are similar, so BE is to EC as AE is to ED. That makes BE the fraction {AE}/{AE + ED} of BC, and {BE + EC} × {AE}/{AE + ED} = {BE}.", pos=True)
    p, q, s, t = rng.randint(1, 6), rng.randint(1, 6), rng.randint(1, 8), rng.randint(2, 5)
    small, big = p * p * s, (p + q) ** 2 * s
    need(math.gcd(p, q) == 1 and p != q)
    return number(rng, f"In triangle ABC, point D is on side AB and point E is on side AC, and DE is parallel to BC. AD = {p * t} and DB = {q * t}. The area of triangle ADE is {small}. What is the area of quadrilateral DBCE?", big - small,
                  [(big, "This is the area of the whole triangle ABC."), (F(small * q, p), "Areas grow with the square of the ratio of the sides, not with the ratio itself."), (q * q * s, "Compare the triangles by AD and AB, not by AD and DB."), (F(small * (p + q), p), "Areas grow with the square of the ratio of the sides, and triangle ADE has to be taken away."), (big + small, "Subtract the area of triangle ADE; do not add it."), (small, "This is the area of triangle ADE.")],
                  f"Triangles ADE and ABC are similar, with sides in the ratio {p * t} to {(p + q) * t}, or {p} to {p + q}. The areas are in the ratio {p * p} to {(p + q) ** 2}, so triangle ABC has an area of {big}. Quadrilateral DBCE has an area of {big} − {small} = {big - small}.", pos=True)


def an_polygon(rng, d):
    if rng.random() < 0.5:
        k = rng.choice((2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 14))
        n = 2 * (k + 1)
        return number(rng, f"Each interior angle of a regular polygon is {k} times as large as each exterior angle. How many sides does the polygon have?", n,
                      [(k + 1, "The exterior angles of a polygon add to 360°, not to 180°."), (2 * k, f"An interior and an exterior angle make {k + 1} equal parts of 180°, not {k}."), (k + 2, "Find the exterior angle first, then divide 360° by it."), (F(180, k + 1), "This is the measure of an exterior angle, in degrees."), (n + 2, "The number of sides is 360° divided by the exterior angle, with nothing to add.")],
                      f"An interior and an exterior angle add to 180°, so the exterior angle is 180°/{k + 1}. The exterior angles add to 360°, which is twice 180°. So the number of sides is 2 × {k + 1} = {n}.", pos=True, whole=True)
    n = rng.choice((5, 6, 8, 9, 10, 12, 15, 18, 20, 24, 30))
    ext = 360 // n
    gap = 180 - 2 * ext
    return number(rng, f"Each interior angle of a regular polygon measures {gap}° more than each exterior angle. How many sides does the polygon have?", n,
                  [(F(360, gap), f"The {gap}° is the difference between the two angles, not the exterior angle."), (ext, "This is the measure of an exterior angle, in degrees."), (F(180, ext), "The exterior angles add to 360°, not to 180°."), (n - 2, "This is the number of triangles that the polygon can be cut into."), (n + 2, "The number of sides is 360° divided by the exterior angle, with nothing to add.")],
                  f"The two angles add to 180° and differ by {gap}°, so the exterior angle is (180 − {gap})/2 = {ext} degrees. The number of sides is 360/{ext} = {n}.", pos=True, whole=True)
