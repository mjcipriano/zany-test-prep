"""Problem-Solving and Data Analysis families of the hard SAT-suite questions. See hard_sat.py."""
from __future__ import annotations

import math
from fractions import Fraction as F

from . import figures
from .ap_core import Degenerate, coef, table
from .hard_sat_algebra import cents, dec, equal, money, need, number, nz, over, par, percent, show, tenth, words
from .util import count as counted
from .math_gen import _lin as lin, _pm as pm


def cap(s):
    return s[0].upper() + s[1:]


# ------------------------------------------------------------------- ratios, percentages, units

_GOODS = ["a tent", "a desk lamp", "a bicycle helmet", "a winter coat", "a guitar", "a microscope", "a backpack", "a chess set"]


def rp_chain(rng, d):
    form, item = rng.choice(("back", "of", "cost")), rng.choice(_GOODS)
    if form == "back":
        up, down, P = rng.choice((10, 20, 25, 30, 40, 50, 60)), rng.choice((10, 15, 20, 25, 30, 40)), rng.randrange(20, 400, 10)
        fac = F((100 + up) * (100 - down), 10000)
        end = P * fac
        need((end * 100).denominator == 1 and up != down and fac != 1)
        return number(rng, f"A shop raised the price of {item} by {up}%. Later it lowered the new price by {down}%, and the item then cost ${dec(end) if end.denominator == 1 else f'{float(end):.2f}'}. What was the price, in dollars, before the two changes?", P,
                      [(F(end * 100, 100 + up - down), "The two percents apply to different prices, so they cannot be combined by subtracting."), (F(end * 100, 100 - down), "This is the price after the increase. Undo the increase as well."), (F(end * 100, 100 + up), "This undoes only the increase."), (end * F((100 - up) * (100 + down), 10000), "To undo a percent change, divide by its factor; do not apply the opposite percent."), (F(end * 10000, (100 - up) * (100 - down)), f"The first change was an increase, so its factor is {dec(1 + up / 100)}, not {dec(1 - up / 100)}."), (end * F((100 + up) * (100 + down), 10000), f"This raises the last price by {up}% and by {down}%.")],
                      f"The first price was multiplied by {dec(1 + up / 100)} and then by {dec(1 - down / 100)}, or by {dec(fac)} in all. So the first price was {dec(end)}/{dec(fac)} = {P}.", fmt=money, pos=True)
    if form == "of":
        p, q, more = rng.randrange(10, 100, 2), rng.randrange(10, 160, 5), rng.random() < 0.6
        need(more or q < 90)
        fac = 100 + q if more else 100 - q
        val = F(p * fac, 100)
        need(val != 100)
        word = "greater" if more else "less"
        return number(rng, f"The positive number a is {p}% of the number b, and b is {q}% {word} than the number c. The number a is what percent of c?", val,
                      [(F(p * q, 100), f"If b is {q}% {word} than c, then b is {fac}% of c, not {q}%."), (F(p * (200 - fac), 100), f"The number b is {word} than c, not {'less' if more else 'greater'}."), (F(100 * p, fac), "Multiply the two factors; do not divide."), (p + q if more else abs(p - q), "Percents of different amounts are multiplied, not added or subtracted."), (F(p * fac, 100) + p, f"The {dec(fac)}% already counts all of c, so nothing is added.")],
                      f"b is {dec(fac / 100)}c and a is {dec(p / 100)}b, so a is {dec(p / 100)} × {dec(fac / 100)} = {dec(val / 100)} times c. That is {dec(val)}%.", fmt=percent, pos=True)
    mark, off, C = rng.choice((40, 50, 60, 75, 80, 100)), rng.choice((10, 20, 25, 30)), rng.randrange(20, 300, 10)
    fac = F((100 + mark) * (100 - off), 10000)
    gain = C * (fac - 1)
    need(gain > 0 and gain.denominator == 1)
    return number(rng, f"A store sets the list price of {item} at {mark}% above what the store paid for it. During a sale the store takes {off}% off the list price and still makes a profit of ${gain}. How much, in dollars, did the store pay for the item?", C,
                  [(F(gain * 100, mark - off), "The discount applies to the list price, so the percents cannot be subtracted."), (C + gain, "This is the sale price."), (F(C * (100 + mark), 100), "This is the list price."), (F(gain, 1) / fac, "The factor gives the sale price, not the profit. Subtract 1 from it first."), (F(gain * 100, mark), "This leaves out the discount.")],
                  f"The sale price is {dec(1 + mark / 100)} × {dec(1 - off / 100)} = {dec(fac)} times what the store paid. The profit is {dec(fac - 1)} times that amount, so the store paid {gain}/{dec(fac - 1)} = {C}.", fmt=money, pos=True)


def rp_units(rng, d):
    form = rng.choice(("area", "fuel", "flow"))
    if form == "area":
        yd, per, c, cover = rng.randrange(100, 900, 50), rng.randint(2, 6), rng.randint(2, 5), rng.choice((100, 150, 180, 300, 450))
        feet = yd * 9
        lb = F(feet * per, cover)
        need((lb * c).denominator == 1 and lb.denominator == 1)
        what, a = rng.choice((("grass seed", "lawn"), ("fertilizer", "field"), ("mulch", "playground")))
        return number(rng, f"A {a} has an area of {yd} square yards. Covering {cover} square feet takes {per} pounds of {what}, which costs ${c} per pound. What is the cost, in dollars, of the {what} for the whole {a}? (1 yard = 3 feet)", lb * c,
                      [(lb * c / 3, "This takes 3 square feet for a square yard, which is 3 feet by 3 feet."), (lb * c / 9, "The area has to be changed to square feet."), (lb, "This is the number of pounds."), (lb * c / per, f"Each {cover} square feet takes {per} pounds, not 1."), (lb * c * 3, "This takes 27 square feet for a square yard, which is 9."), (feet, "This is the area in square feet.")],
                      f"The area is {yd} × 9 = {feet} square feet. That takes {feet}/{cover} × {per} = {show(lb)} pounds, which cost {show(lb)} × {c} = {show(lb * c)} dollars.", fmt=money, pos=True)
    if form == "fuel":
        v, mpg, H, price = rng.randrange(40, 75, 5), rng.choice((20, 24, 25, 28, 30, 32, 35, 40)), rng.randint(3, 9), rng.choice((F(3), F(7, 2), F(4), F(16, 5), F(18, 5)))
        gal = F(v * H, mpg)
        val = gal * price
        need((val * 100).denominator == 1 and (gal * 1000).denominator == 1)
        return number(rng, f"A car travels at a constant {v} miles per hour and uses 1 gallon of fuel every {mpg} miles. Fuel costs ${float(price):.2f} per gallon. What is the cost, in dollars, of the fuel used in {H} hours?", val,
                      [(gal, "This is the number of gallons."), (F(v, mpg) * price, "This is the cost of one hour of driving."), (F(mpg * H, v) * price, "Divide the miles by the miles per gallon, not the other way around."), (mpg * price, f"This is the cost of {mpg} gallons. The car goes {mpg} miles on 1 gallon."), (F(v * (H + 1), mpg) * price, f"This is the cost for {H + 1} hours of driving."), (v * price, f"This counts 1 gallon for each mile of the first hour."), (H * price, f"This counts 1 gallon for each hour. In an hour the car goes {v} miles.")],
                      f"In {H} hours the car goes {v} × {H} = {v * H} miles and uses {v * H}/{mpg} = {dec(gal)} gallons. The cost is {dec(gal)} × {dec(price)} = {money(val)} dollars.", fmt=money, pos=True)
    a, b, h, rate = rng.randint(2, 8), rng.randint(2, 6), rng.choice((2, 3, 4, 5)), rng.choice((20, 25, 40, 50, 80, 100))
    vol = a * b * h
    mins = F(vol * 1000, rate)
    val = mins / 60
    need(val.denominator in (1, 2) and val > 1)
    return number(rng, f"An empty rectangular tank measures {a} meters by {b} meters and is {h} meters deep. Water flows in at {rate} liters per minute. How many hours does it take to fill the tank? (1 cubic meter = 1,000 liters)", val,
                  [(mins, "This is the time in minutes."), (val / 10, "A cubic meter holds 1,000 liters, not 100."), (val / h, "The depth of the tank counts as well."), (val * 10, "This takes 10,000 liters for a cubic meter, which is 1,000."), (val * h, "The depth of the tank counts once.")],
                  f"The tank holds {a} × {b} × {h} = {vol} cubic meters, or {vol * 1000} liters. That takes {vol * 1000}/{rate} = {show(mins).replace(',', '')} minutes, and {show(mins).replace(',', '')}/60 = {dec(val)} hours.", fmt=cents, pos=True)


_PART = [("students at a school", "students", "play an instrument", "are in the marching band", "are not"), ("members of a gym", "members", "take classes", "come before 8 a.m.", "do not"), ("books in a library", "books", "are novels", "are in large print", "are not"), ("visitors to a museum", "visitors", "are under 18", "came with a school group", "did not")]
_MERGE = [("The morning session of a conference had {n1} people, and {p1}% of them were teachers. The afternoon session had {n2} other people, and {p2}% of them were teachers.", "What percent of all the people at the two sessions were teachers?"),
          ("A first shipment held {n1} bulbs, and {p1}% of them were LEDs. A second shipment held {n2} bulbs, and {p2}% of them were LEDs.", "What percent of all the bulbs in the two shipments were LEDs?"),
          ("In a spring survey of {n1} commuters, {p1}% preferred the train. In a fall survey of {n2} other commuters, {p2}% preferred the train.", "What percent of all the commuters in the two surveys preferred the train?")]


def rp_groups(rng, d):
    if rng.random() < 0.55:
        who, noun, one, two, no = rng.choice(_PART)
        p, q, N = rng.randrange(20, 85, 5), rng.randrange(10, 95, 5), rng.randrange(200, 2100, 100)
        k = F(N * p * (100 - q), 10000)
        need(k.denominator == 1 and q != 50)
        return number(rng, f"Of the {who}, {p}% {one}. Of these, {q}% also {two}, and the other {k} {no}. How many {noun} are there in all?", N,
                      [(F(k * 10000, p * q), f"The {k} make up {100 - q}% of the group, not {q}%."), (F(k * 100, 100 - q), f"This is {p}% of the total, not the whole total."), (F(k * 100, p), f"The {k} are only {100 - q}% of the group that makes up {p}% of the total."), (F(k * 100, abs(p - q)) if p != q else 2 * N, "The second percent is a percent of a smaller group, so the two cannot be subtracted."), (F(k * 10000, (100 - p) * (100 - q)), f"The group in question is {p}% of the total, not {100 - p}%.")],
                      f"The {k} are {100 - q}% of {p}% of the total, and {dec(1 - q / 100)} × {dec(p / 100)} = {dec(F(p * (100 - q), 10000))}. So the total is {k}/{dec(F(p * (100 - q), 10000))} = {N}.", pos=True, whole=True)
    n1, n2 = rng.sample(range(40, 420, 20), 2)
    p1, p2 = rng.sample(range(10, 95, 5), 2)
    a, b = F(n1 * p1, 100), F(n2 * p2, 100)
    val = F(100 * (a + b), n1 + n2)
    need(a.denominator == b.denominator == val.denominator == 1)
    text, q = rng.choice(_MERGE)
    return number(rng, text.format(n1=n1, n2=n2, p1=p1, p2=p2) + " " + q, val,
                  [(F(p1 + p2, 2), "The groups have different sizes, so the plain mean of the percents is not right."), (F(n2 * p1 + n1 * p2, n1 + n2), "Each percent goes with its own group."), (p1 + p2, "Percents of different groups are not added."), (p2, "This is only the second group."), (p1, "This is only the first group."), (abs(p1 - p2), "This is the difference of the percents.")],
                  f"The counts are {a} and {b}, or {a + b} in all, out of {n1} + {n2} = {n1 + n2}. The percent is {a + b}/{n1 + n2} × 100 = {show(val)}%.", fmt=percent, pos=True, below=101)


# ------------------------------------------------------------------- proportions and rates

_MACHINES = [("identical printers", "posters"), ("identical looms", "scarves"), ("equally fast bakers", "loaves"), ("identical 3D printers", "gears")]


def pr_joint(rng, d):
    if rng.random() < 0.55:
        what, made = rng.choice(_MACHINES)
        r, m1, h1, m2, h2 = rng.randint(3, 15), rng.randint(2, 9), rng.randint(2, 9), rng.randint(2, 12), rng.randint(2, 12)
        n1, n2 = r * m1 * h1, r * m2 * h2
        need(m1 != m2 and h1 != h2 and n1 != n2)
        return number(rng, f"Working at the same constant rate, {m1} {what} make {n1:,} {made} in {h1} hours. How many hours do {m2} of them need to make {n2:,} {made}?", h2,
                      [w for w in ((F(h1 * n2, n1), f"This leaves out the change from {m1} to {m2} at work."), (F(h1 * m1, m2), f"This leaves out the change from {n1} to {n2} {made}."), (F(h1 * n2 * m2, n1 * m1), "With more of them at work the job takes less time, not more."), (F(h1 * n1 * m1, n2 * m2), f"More {made} take more time, not less."), (r, f"This is the number of {made} that one makes in an hour."), (F(n2, r * h1), f"This is how many would be needed to finish in {h1} hours.")) if w[0] >= 1],
                      f"Each one makes {n1}/({m1} × {h1}) = {r} an hour. Together {m2} make {r * m2} an hour, so {n2} {made} take {n2}/{r * m2} = {h2} hours.", fmt=tenth, pos=True)
    w, k, days, x = rng.randint(3, 12), rng.randint(1, 8), rng.randint(6, 24), rng.randint(2, 9)
    left = F(w * (days - x), w + k)
    need(x < days - 1 and left.denominator == 1 and left > 1)
    job = rng.choice(("paint a bridge", "build a stone wall", "restore a ship", "repair a road"))
    return number(rng, f"A crew of {w} workers can {job} in {days} days. After the crew has worked for {x} days, {k} more worker{'s join' if k > 1 else ' joins'}. All the workers work at the same rate. How many more days are needed to finish the job?", left,
                  [(days - x, "This would be right if no one had joined."), (F(w * days, w + k), f"This is the time for the whole job with {w + k} workers from the start."), (x + left, "This counts the days from the start of the job."), (F(w * days, w + k) - x, f"The first {x} days were worked by {w}, not {w + k}."), (F((w + k) * (days - x), w), "More workers need less time, not more."), (F(w * (days - x), k), f"All {w + k} workers finish the job, not only the new ones.")],
                  f"The job takes {w} × {days} = {w * days} worker-days, and {w} × {x} = {w * x} are done. The other {w * (days - x)} are shared by {w + k} workers: {w * (days - x)}/{w + k} = {show(left)} days.", pos=True, whole=True)


def pr_scale(rng, d):
    form = rng.choice(("map", "model", "back"))
    if form == "map":
        k, s = rng.randint(2, 5), rng.randint(3, 15)
        A = k * k * rng.randint(2, 20)
        val = F(A * s * s, k * k)
        need(math.gcd(k, s) == 1 and val < 10000)
        what = rng.choice(("lake", "forest", "island", "nature reserve"))
        return number(rng, f"On a map, {k} centimeters stands for {s} kilometers. A {what} covers {A} square centimeters on the map. What is the actual area of the {what}, in square kilometers?".replace("A island", "An island"), val,
                      [(F(A * s, k), "Both directions are scaled, so the scale is used twice."), (F(A * k * k, s * s), "This goes from the ground to the map."), (F(A * s * s, k), f"The {k} is squared too."), (A * s * s, f"One centimeter stands for {s}/{k} kilometers, not {s}."), (F(2 * A * s, k), "Squaring the scale is not doubling it.")],
                      f"One centimeter stands for {s}/{k} kilometers, so one square centimeter stands for {s * s}/{k * k} square kilometers. The area is {A} × {s * s}/{k * k} = {show(val)} square kilometers.", pos=True)
    if form == "model":
        n, v, cube = rng.choice((10, 12, 15, 20, 25)), rng.randint(2, 40), rng.random() < 0.5
        big = v * n ** (3 if cube else 2)
        need(2000 <= big <= 200000)
        thing = rng.choice(("ship", "lighthouse", "barn", "water tower"))
        power, other = (3, 2) if cube else (2, 3)
        kind, unit = ("volume", "cubic") if cube else ("outside area", "square")
        not_other = "A volume uses the cube of the scale, not the square." if cube else "An area uses the square of the scale, not the cube."
        ways, not_times = f"The scale applies in {'three' if cube else 'two'} directions, not one.", f"The scale is {'cubed, not tripled' if cube else 'squared, not doubled'}."
        stem = f"A model of a {thing} is built so that every length on it is 1/{n} of the actual length. "
        if rng.random() < 0.5:
            return number(rng, stem + f"The actual {thing} has {'a volume' if cube else 'an outside area'} of {big:,} {unit} feet. What is the {kind} of the model, in {unit} feet?", v,
                          [(F(big, n), ways), (F(big, n ** other), not_other), (F(big, power * n), not_times), (F(big, 2 * n ** power), "Every length on the model is found by one division by the scale, with nothing to halve.")],
                          f"Every length is divided by {n}, so {'a volume' if cube else 'an area'} is divided by {n}{'³' if cube else '²'}, which is {n ** power:,}. The answer is {big}/{n ** power} = {v}.", pos=True)
        return number(rng, stem + f"The model has {'a volume' if cube else 'an outside area'} of {v} {unit} feet. What is the {kind} of the actual {thing}, in {unit} feet?", big,
                      [(v * n, ways), (v * n ** other, not_other), (v * power * n, not_times), (v, "The model and the actual one are not the same size.")],
                      f"Every length is multiplied by {n}, so {'a volume' if cube else 'an area'} is multiplied by {n}{'³' if cube else '²'}, which is {n ** power:,}. The answer is {v} × {n ** power} = {big}.", pos=True)
    j, k = rng.sample(range(2, 8), 2)
    w = rng.randint(1, 5)
    l = rng.randint(w + 1, 2 * w + 1)
    A, p = w * l, 2 * (w + l)                      # of the rectangle with one part of the ratio
    need(math.gcd(j, k) == 1 and 2 * l <= 5 * w and A * j * j > 14 and A * k * k > 14)
    a1, a2 = A * j * j, A * k * k
    known, wanted = ("smaller", "larger") if j < k else ("larger", "smaller")
    return number(rng, f"Two rectangular photographs have the same shape. Their areas are {a1} and {a2} square inches. The perimeter of the {known} one is {p * j} inches. What is the perimeter, in inches, of the {wanted} one?", p * k,
                  [(F(p * j * a2, a1), "Lengths grow with the square root of the area ratio, not with the ratio itself."), (F(p * j * j, k), "The ratio is upside down."), (p * j + a2 - a1, "Shapes that match are related by a factor, not by adding."), (p * j + k - j, "The perimeters have a constant ratio, not a constant difference."), (p, "This is the perimeter for one part of the ratio.")],
                  f"The areas are in the ratio {j * j} to {k * k}, so the lengths are in the ratio {j} to {k}. The perimeter is {p * j} × {k}/{j} = {p * k} inches.", pos=True)


_BLENDS = [("a bird-seed mixture", "oats", "barley", "corn"), ("a snack mixture", "walnuts", "raisins", "seeds"), ("a potting mixture", "sand", "gravel", "clay"), ("a salad", "beans", "rice", "peas")]


def pr_chain(rng, d):
    if rng.random() < 0.5:
        a, b, c, e = (rng.randint(2, 7) for _ in range(4))
        need(math.gcd(a, b) == 1 and math.gcd(c, e) == 1 and b != c)
        g = b * c // math.gcd(b, c)
        A, B, C, t = a * g // b, g, e * g // c, rng.randint(2, 9)
        total = (A + B + C) * t
        need(len({A, B, C}) == 3 and A + B + C < 90)
        name, x, y, z = rng.choice(_BLENDS)
        return number(rng, f"In {name}, the ratio of {x} to {y} by weight is {a} to {b}, and the ratio of {y} to {z} by weight is {c} to {e}. There is nothing else in it, and it weighs {total} grams. How many grams of {z} does it contain?", C * t,
                      [(A * t, f"This is the amount of {x}."), (B * t, f"This is the amount of {y}."), (F(total * e, a + b + e), f"The two ratios use different numbers for {y}. Match them first."), (F(total * e, c + e), f"This leaves {x} out."), (F(total * e, a + b + c + e), f"This counts {y} twice."), (C, "This is the number of parts, not of grams.")],
                      f"Write both ratios with {g} parts of {y}: {x}, {y} and {z} are {A} to {B} to {C}, or {A + B + C} parts. Each part is {total}/{A + B + C} = {t} grams, so there are {C} × {t} = {C * t} grams of {z}.", pos=True, whole=True)
    k, u, r = rng.randint(2, 15), rng.randint(2, 12), F(rng.choice((F(3, 2), F(5, 2), 2, 3, 4, 5, 6)))
    a, b = r * k, r * (k + u)
    need(a.denominator == b.denominator == 1 and k != u)
    return number(rng, f"The quantity y is directly proportional to x. When x = k, y = {show(a)}, and when x = k + {u}, y = {show(b)}. What is the value of k?", k,
                  [(k + u, f"This is k + {u}."), (r, "This is the constant of proportionality, y/x."), (b - a, "This is the change in y."), (F((b - a) * u, a), "This turns the last proportion upside down."), (F(a * u, b), f"Divide by the change in y, {show(b - a)}, not by {show(b)}."), (F(b * u, a), f"This gives the greater y-value the change of {u}.")],
                  f"When x grows by {u}, y grows by {show(b - a)}, so y/x is {show(b - a)}/{u} = {show(r)}. Then k = {show(a)} ÷ {over(r)} = {k}.", pos=True)


# ------------------------------------------------------------------- data analysis

_REGIONS = [(("North", "Center", "South"), "voters", "favored the bond"), (("Bus", "Train", "Ferry"), "riders", "bought a monthly pass"), (("Lake", "Hill", "Shore"), "campers", "came back a second year"), (("Day", "Swing", "Night"), "workers", "asked for a new schedule")]


def da_weighted(rng, d):
    names, who, did = rng.choice(_REGIONS)
    n, p = rng.sample(range(40, 420, 20), 3), rng.sample(range(10, 95, 5), 3)
    yes = [F(a * b, 100) for a, b in zip(n, p)]
    need(all(v.denominator == 1 for v in yes))
    total, all_yes = sum(n), sum(yes)
    stim = table(f"{cap(who)} in three groups, and the percent of each group who {did}", ["Group", "Number", "Percent"], [[g, a, f"{b}%"] for g, a, b in zip(names, n, p)])
    stem = f"The table shows the number of {who} in three groups and the percent of each group who {did}. "
    if rng.random() < 0.6:
        val = F(100 * all_yes, total)
        need(val.denominator == 1 and abs(val - F(sum(p), 3)) >= 2)
        r = lambda x: round(x)
        return number(rng, stem + f"What percent of all the {who} {did}?", val,
                      [(r(F(sum(p), 3)), "This is the mean of the percents. The groups have different sizes."), (sorted(p)[1], "This is the middle one of the three percents."), (r(F(100 * (yes[0] + yes[1]), n[0] + n[1])), f"This leaves out the {names[2]} group."), (r(F(100 * (yes[1] + yes[2]), n[1] + n[2])), f"This leaves out the {names[0]} group."), (p[n.index(max(n))], "This is the percent of the largest group only."), (100 - val, "This is the percent who did not.")],
                      f"The counts are {yes[0]}, {yes[1]} and {yes[2]}, or {all_yes} in all. Out of {total}, that is {all_yes}/{total} × 100 = {show(val)}%.", fmt=percent, stim=stim, pos=True)
    i, j = rng.sample(range(3), 2)
    val = yes[i] - yes[j]
    need(val > 0)
    return number(rng, stem + f"How many more {who} in the {names[i]} group than in the {names[j]} group {did}?", val,
                  [(abs(p[i] - p[j]), "This compares the percents, but the groups have different sizes."), (abs(n[i] - n[j]), "This compares the sizes of the groups."), (yes[i], f"This is the number in the {names[i]} group only."), (yes[i] + yes[j], "This adds the two numbers."), (F(abs(n[i] - n[j]) * p[i], 100), "Each percent goes with the size of its own group."), (yes[j], f"This is the number in the {names[j]} group only.")],
                  f"In the {names[i]} group, {p[i]}% of {n[i]} is {yes[i]}. In the {names[j]} group, {p[j]}% of {n[j]} is {yes[j]}. The difference is {yes[i]} − {yes[j]} = {val}.", stim=stim, pos=True, whole=True)


_SPEND = [("A youth center", ("Rent", "Food", "Travel", "Other")), ("A town pool", ("Staff", "Power", "Repairs", "Other")), ("A library", ("Books", "Films", "Events", "Other"))]


def da_budget(rng, d):
    who, kinds = rng.choice(_SPEND)
    T1, T2 = rng.sample(range(2000, 12000, 500), 2)

    def shares():
        a, b, c = rng.randrange(10, 45, 5), rng.randrange(10, 35, 5), rng.randrange(5, 30, 5)
        return [a, b, c, 100 - a - b - c]
    s, t, i = shares(), shares(), rng.randrange(3)
    before, after = F(T1 * s[i], 100), F(T2 * t[i], 100)
    need(before != after and min(s + t) > 0 and s[i] != t[i] and before.denominator == after.denominator == 1)
    val = abs(after - before)
    stim = table("Share of spending by category in two years", ["Category", "Year 1", "Year 2"], [[k, f"{a}%", f"{b}%"] for k, a, b in zip(kinds, s, t)])
    return number(rng, f"{who} spent ${T1:,} in year 1 and ${T2:,} in year 2. The table shows how the spending was divided. By how many dollars did the amount spent on {kinds[i].lower()} {'increase' if after > before else 'decrease'} from year 1 to year 2?", val,
                  [(F(T2 * abs(t[i] - s[i]), 100), "This takes the change in percent of the year 2 total. The year 1 percent belongs to the year 1 total."), (F(T1 * abs(t[i] - s[i]), 100), "This takes the change in percent of the year 1 total, but the total changed too."), (F(abs(T2 - T1) * t[i], 100), "The year 2 percent is of the whole year 2 total, not of the change."), (F(abs(T2 - T1) * s[i], 100), "The year 1 percent is of the whole year 1 total, not of the change."), (after, "This is the amount in year 2."), (before, "This is the amount in year 1."), (abs(T2 - T1), "This is the change in all spending.")],
                  f"Year 1: {s[i]}% of ${T1:,} is ${show(before)}. Year 2: {t[i]}% of ${T2:,} is ${show(after)}. The change is {show(max(before, after))} − {show(min(before, after))} = {show(val)}.", stim=stim, pos=True)


_LINES = [("volume of water in a reservoir", "Month", "Volume", "billion gallons"), ("snow depth at a station", "Week", "Depth", "inches"), ("number of visitors to a park", "Year", "Visitors", "thousands"), ("height of a sunflower", "Week", "Height", "inches")]


def da_line(rng, d):
    what, xl, yl, unit = rng.choice(_LINES)
    xs, ys, t = [0, 2, 4, 6, 8, 10], [rng.randrange(2, 13) * 5], xl.lower()
    for _ in range(5):
        ys.append(ys[-1] + 5 * rng.choice([1, 2, 3, 4] if "sunflower" in what else [-4, -3, -2, -1, 1, 2, 3, 4]))
    need(min(ys) >= 5 and max(ys) <= 70)
    hi = 10 * math.ceil(max(ys) / 10)
    alt = f"{yl} by {t}: " + ", ".join(f"{y} at {t} {x}" for x, y in zip(xs, ys)) + f". Straight lines join the points. Horizontal axis: {xl}, 0 to 10. Vertical axis: {yl}, 0 to {hi}."
    fig = figures.stimulus(figures.line_graph(f"{cap(what)} ({unit})", xl, yl, (0, 10, 2), (0, hi, 10), [("", list(zip(xs, ys)))], alt=alt))
    rates = [F(ys[i + 1] - ys[i], 2) for i in range(5)]
    stem = f"The graph shows the {what}, in {unit}, over ten {t}s. "
    if rng.random() < 0.55:
        i, j = sorted(rng.sample(range(6), 2))
        need(j - i in (2, 3, 4) and ys[i] != ys[j])
        change, span = ys[j] - ys[i], xs[j] - xs[i]
        val = F(change, span)
        need((val * 100).denominator == 1 and len({val, rates[i], rates[j - 1]}) > 1)
        return number(rng, stem + f"What was the average rate of change, in {unit} per {t}, from {t} {xs[i]} to {t} {xs[j]}?", val,
                      [(change, f"This is the total change. Divide it by the number of {t}s."), (F(change, j - i), f"The points are 2 {t}s apart, so the interval is {span} {t}s long, not {j - i}."), (-val, "Subtract the earlier value from the later one."), (rates[i], f"This is the rate over the first 2 {t}s of the interval only."), (rates[j - 1], f"This is the rate over the last 2 {t}s of the interval only."), *([(F(ys[j], xs[j]), "Use the change between the two points, not the last value alone.")] if (F(ys[j], xs[j]) * 10).denominator == 1 else [])],
                      f"The value goes from {ys[i]} to {ys[j]}, a change of {show(change)}, over {span} {t}s. The average rate is {show(change)}/{span} = {dec(val)}.", fmt=dec, stim=fig)
    i = rng.randrange(1, 4)
    r, left, now = rates[i], 10 - xs[i + 1], ys[i + 1]
    val = now + r * left
    need(val != ys[5] and val > 0)
    return number(rng, stem + f"Suppose that after {t} {xs[i + 1]} it had kept changing at the same rate as from {t} {xs[i]} to {t} {xs[i + 1]}. What would it have been, in {unit}, at {t} 10?", val,
                  [(ys[5], f"This is what the graph shows at {t} 10."), (now + 2 * r, f"This goes on for only 2 more {t}s."), (now + 2 * r * left, f"The change of {show(2 * r)} takes 2 {t}s, not 1."), (ys[i] + r * left, f"Start from the value at {t} {xs[i + 1]}."), (now - r * left, "The change goes the other way."), (now, f"This is the value at {t} {xs[i + 1]}, with no change after it.")],
                  f"From {t} {xs[i]} to {t} {xs[i + 1]} the value goes from {ys[i]} to {now}, a change of {dec(r)} each {t}. After {left} more {t}s it would be {now} + {'(' + dec(r) + ')' if r < 0 else dec(r)} × {left} = {show(val)}.", fmt=dec, stim=fig, pos=True)


# ------------------------------------------------------------------- statistics

_CLASSES = [("morning class", "evening class"), ("first group", "second group"), ("day section", "night section")]


def st_mean(rng, d):
    form = rng.choice(("removed", "ratio", "error"))
    if form == "removed":
        n, k, M = rng.randint(7, 15), rng.choice((2, 3)), rng.randint(12, 60)
        M2 = M + nz(rng, -6, 6)
        gone = F(n * M - (n - k) * M2, k)
        need(gone > 0 and gone.denominator == 1)
        return number(rng, f"The mean of {n} numbers is {M}. When {k} of the numbers are removed, the mean of the remaining numbers is {M2}. What is the mean of the {k} numbers that were removed?", gone,
                      [(k * gone, f"This is the sum of the {k} numbers."), (F(k * gone, n), f"Divide by {k}, the number removed, not by {n}."), (2 * M - M2, "This would be right if half of the numbers were removed."), (F(M + M2, 2), "The mean of the two means is not the mean of the numbers removed."), (M2, "This is the mean of the numbers that remain."), (M + n * (M - M2), f"Divide the difference between the sums by {k}.")],
                      f"All the numbers add to {n} × {M} = {n * M}, and the {n - k} that remain add to {n - k} × {M2} = {(n - k) * M2}. The removed ones add to {n * M} − {(n - k) * M2} = {show(k * gone).replace(',', '')}, so their mean is {show(k * gone).replace(',', '')}/{k} = {show(gone)}.", pos=True)
    if form == "ratio":
        a, b, c, n = rng.randint(55, 95), rng.randint(55, 95), rng.randint(56, 94), rng.randrange(8, 60, 2)
        need(min(a, b) < c < max(a, b))
        m2 = F(n * (c - a), b - c)
        need(m2.denominator == 1 and m2 != n and 4 < m2 < 200)
        u, v = rng.choice(_CLASSES)
        return number(rng, f"On a skills test, the mean score of the {n} people in the {u} was {a}, and the mean score of the people in the {v} was {b}. The mean score of all the people was {c}. How many people were in the {v}?", m2,
                      [(n, f"The mean {c} is not midway between {a} and {b}, so the groups are not the same size."), (n + m2, "This is the number of people in both groups."), (F(n * (b - c), c - a), "The ratio is upside down: the larger group has the mean closer to the overall mean."), (round(F(n * b, a)), "The sizes are not in the ratio of the means."), (abs(m2 - n), "This is the difference between the sizes.")],
                      f"If the {v} had x people, then {n} × {a} + {b}x = {c}({n} + x). Collecting terms, {coef(b - c, 'x')} = {show(n * (c - a))}, so x = {show(m2)}.", pos=True, whole=True)
    n, M, bad, good = rng.randint(6, 20), rng.randint(20, 80), rng.randint(12, 98), rng.randint(12, 98)
    diff = F(good - bad, n)
    need(bad != good and diff.denominator == 1 and 15 <= F(n * M - bad, n - 1) <= 90)
    what = rng.choice(("the ages of", "the test scores of", "the numbers of books read by"))
    return number(rng, f"A computer listed {what} {n} people and gave their mean as {M}. Then it was found that one value had been entered as {bad} instead of {good}. All the other values were right. What is the correct mean?", M + diff,
                  [(M - diff, f"The value goes from {bad} to {good}, so the sum {'rises' if good > bad else 'falls'}."), (M + good - bad, f"The change of {abs(good - bad)} is in the sum. Divide it by {n}."), (F(n * M - bad, n - 1), "This leaves the value out instead of correcting it."), (F(M + good, 2), "The new value does not count as much as all the others together."), (M, "Changing one value changes the sum, so the mean changes."), (F(n * M + good, n + 1), "This adds a value instead of replacing one.")],
                  f"The sum changes by {good} − {bad} = {show(good - bad)}, so the mean changes by {show(good - bad)}/{n} = {show(diff)}. The correct mean is {M} + {par(diff)} = {show(M + diff)}.", fmt=tenth, pos=True)


def _med(v):
    v = sorted(v)
    n = len(v)
    return F(v[n // 2]) if n % 2 else F(v[n // 2 - 1] + v[n // 2], 2)


STATS = ("mean", "median", "range")


def _which(changed):
    got = [s for s in STATS if s in changed]
    return "The mean, the median and the range" if len(got) == 3 else "The " + " and the ".join(got) + " only"


def st_change(rng, d):
    data = sorted(rng.sample(range(10, 60), rng.choice((5, 7))))
    n, new, move = len(data), None, rng.choice(("top", "bottom", "inner", "middle", "shift", "drop"))
    new = list(data)
    if move == "shift":
        up = rng.randint(2, 9)
        new, said = [v + up for v in data], f"each value is increased by {up}"
    elif move == "drop":
        i = rng.choice((0, n - 1))
        said = f"the {'least' if i == 0 else 'greatest'} value, {data[i]}, is removed"
        del new[i]
    else:
        i = {"top": n - 1, "bottom": 0, "inner": rng.choice((1, n - 2)), "middle": n // 2}[move]
        room = range(data[-1] + 3, data[-1] + 26) if move == "top" else range(max(1, data[0] - 9), data[0] - 1) if move == "bottom" else [v for v in range(data[i - 1] + 1, data[i + 1]) if v != data[i]]
        need(len(room))
        new[i] = rng.choice(list(room))
        said = f"the {'greatest value, ' if move == 'top' else 'least value, ' if move == 'bottom' else 'value '}{data[i]}{',' if move in ('top', 'bottom') else ''} is replaced by {new[i]}"
    f = lambda v: {"mean": F(sum(v), len(v)), "median": _med(v), "range": max(v) - min(v)}
    a, b = f(data), f(new)
    changed = {s for s in STATS if a[s] != b[s]}
    need(changed)

    def note(s):
        return " ".join([f"The {x} stays the same." for x in STATS if x in s - changed] + [f"The {x} changes too." for x in STATS if x in changed - s])
    others = [s for s in ({"mean"}, {"mean", "range"}, {"mean", "median"}, set(STATS)) if s != changed]
    went = lambda s: f"goes from {tenth(a[s])} to {tenth(b[s])}" if a[s] != b[s] else f"is {tenth(a[s])} both times"
    shown = data[:]
    rng.shuffle(shown)
    return words(rng, f"{', '.join(map(str, shown))}\nIn the given data set, {said}. Which of the mean, the median and the range change?", _which(changed), [(_which(s), note(s)) for s in others],
                 f"In order, the values are {', '.join(map(str, data))} before and {', '.join(map(str, sorted(new)))} after. The mean goes from {tenth(a['mean'])} to {tenth(b['mean'])}, the median {went('median')}, and the range {went('range')}."
                 + ("" if tenth(a["mean"]) != tenth(b["mean"]) else " (The means are rounded here. The sums differ, so the means do too.)"))


def st_frequency(rng, d):
    what, who, most = rng.choice([("pets", "households", 1), ("siblings", "students", 1), ("goals", "games", 2), ("errands", "drivers", 6)])
    v0 = rng.randint(0, most)
    vals, fr = [v0 + i for i in range(5)], [rng.randint(2, 9) for _ in range(5)]
    slot, target = rng.choice((0, 4)), rng.choice((1, 2, 3))

    def fits(n):
        f = fr[:]
        f[slot] = n
        return _med([v for v, c in zip(vals, f) for _ in range(c)]) == vals[target]
    good = [n for n in range(1, 60) if fits(n)]
    need(len(good) > 1 and 2 < max(good) < 45)
    val, mid, at = max(good), fr[target], vals[target]
    stim = table(f"Number of {what} and how many {who} had that number", [cap(what), cap(who)], [[v, "n" if i == slot else c] for i, (v, c) in enumerate(zip(vals, fr))])
    low, high = sum(fr[i] for i in range(target) if i != slot), sum(fr[i] for i in range(target + 1, 5) if i != slot)
    side, opp = (high, low) if slot == 4 else (low, high)
    return number(rng, f"The table shows the number of {what} for a group of {who}, where n is a positive integer. The median number of {what} is {at}. What is the greatest possible value of n?", val,
                  [(val + 1, f"With this value the median is no longer {at}."), (val - 1, f"One more still leaves the median at {at}."), (min(good), f"This keeps the median at {at}, but greater values do too."), (opp, f"This leaves out the {mid} {who} with exactly {counted(at, what)}."), (opp + mid, f"This does not allow for the {who} already on the same side as n." if side else f"With this value the median is no longer {at}."), (opp + mid + side, "This adds the frequencies on the same side as n instead of subtracting them.")],
                  f"There are {opp} {who} on one side of {at}, {mid} at {at}, and {f'{side} + n' if side else 'n'} on the other side. The median stays at {at} while {f'{side} + n' if side else 'n'} is less than {opp} + {mid} = {opp + mid}. The greatest whole number that allows this is n = {val}.", stim=stim, pos=True, whole=True)


_SHAPES = [(1, 2, 6, 2, 1), (3, 2, 2, 2, 3), (4, 1, 2, 1, 4), (0, 3, 6, 3, 0), (2, 3, 2, 3, 2), (5, 1, 0, 1, 5), (1, 3, 4, 3, 1), (1, 1, 2, 3, 5), (0, 2, 3, 6, 1), (5, 3, 2, 1, 1), (1, 6, 3, 2, 0), (3, 4, 3, 1, 1), (0, 1, 2, 4, 5), (0, 0, 2, 8, 2)]


def st_spread(rng, d):
    v0 = rng.randint(1, 8)
    vals = [v0 + i for i in range(5)]
    a, b = rng.sample(_SHAPES, 2)

    def stats(f):
        mean = F(sum(v * c for v, c in zip(vals, f)), 12)
        return mean, sum(c * (v - mean) ** 2 for v, c in zip(vals, f)) / 12
    (ma, sa), (mb, sb) = stats(a), stats(b)
    need(max(sa, sb) > 1.7 * min(sa, sb) and (ma == mb or abs(ma - mb) > 0.4))
    if ma != mb and rng.random() < 0.6:
        raise Degenerate("keep the draws with equal means in balance")
    what, of = rng.choice((("Quiz scores", "the quiz scores of two groups of 12 students"), ("Hours of practice", "how many hours each musician in two groups of 12 practiced in a week"),
                           ("Laps run", "how many laps each runner in two groups of 12 ran"), ("Pets", "how many pets each child in two groups of 12 has had")))
    stim = table(f"{what} in two groups of 12: how many had each value", ["Value", "Group A", "Group B"], [[v, x, y] for v, x, y in zip(vals, a, b)])
    big, small = ("A", "B") if sa > sb else ("B", "A")
    means = "The means are equal" if ma == mb else f"The mean of group {'A' if ma > mb else 'B'} is greater"
    other = f"The mean of group {rng.choice('AB')} is greater" if ma == mb else "The means are equal"
    opt = lambda mm, s: f"{mm}, and the standard deviation of group {s} is greater."
    why_mean = f"The mean is {cents(ma)} for group A and {cents(mb)} for group B."
    why_sd = f"The values of group {big} lie farther from their mean, so its standard deviation is greater."
    return words(rng, f"The table shows {of}. Which statement correctly compares the two groups?", opt(means, big),
                 [(opt(means, small), why_sd), (opt(other, big), why_mean), (opt(other, small), f"{why_mean} {why_sd}")], f"{why_mean} {why_sd}", stim)


def st_center(rng, d):
    """Mean, median and range of two small sets, one of them with an unknown value (PSAT 8/9)."""
    n = rng.choice((5, 7))
    data = sorted(rng.sample(range(8, 45), n - 1))
    x = rng.randint(8, 60)
    total = sum(data) + x
    need(total % n == 0 and x not in data)
    M, full = total // n, sorted(data + [x])
    ask_median = rng.random() < 0.5
    shown = data[:]
    rng.shuffle(shown)
    stem = f"A data set consists of the {n - 1} numbers {', '.join(map(str, shown))} and one more number, x. The mean of all {n} numbers is {M}. "
    if ask_median:
        val = full[n // 2]
        return number(rng, stem + f"What does the median of all {n} numbers equal?", val,
                      [(M, "This is the mean."), (x, "This is the value of x."), (_med(data), "This is the median of the known values only. Find x and put it in order with them."), (full[n // 2 - 1], "This is one place below the middle of the list in order."), (full[n // 2 + 1], "This is one place above the middle of the list in order."), (shown[n // 2], "Put the values in order before finding the middle one.")],
                      f"The {n} values add to {n} × {M} = {total}, and the known ones add to {sum(data)}, so x = {total} − {sum(data)} = {x}. In order the values are {', '.join(map(str, full))}, and the middle one is {val}.")
    val = full[-1] - full[0]
    return number(rng, stem + f"What does the range of all {n} numbers equal?", val,
                  [(x, "This is the value of x."), (max(data) - min(data) if val != max(data) - min(data) else full[-1] - full[1], "The value of x has to be found and included." if val != max(data) - min(data) else "This starts from the second smallest value."), (full[-1], "This is the greatest value. Subtract the least one."), (M, "This is the mean."), (abs(M - full[0]), "This is the distance from the least value to the mean."), (full[-1] - M, "This is the distance from the mean to the greatest value.")],
                  f"The {n} values add to {n} × {M} = {total}, and the known ones add to {sum(data)}, so x = {total} − {sum(data)} = {x}. The greatest value is {full[-1]} and the least is {full[0]}, so the range is {full[-1]} − {full[0]} = {val}.", pos=True)


# ------------------------------------------------------------------- probability

_COLORS = [("red", "blue"), ("green", "white"), ("black", "yellow"), ("striped", "plain")]
_PAIRS = [(F(2, 5), F(1, 2)), (F(1, 3), F(1, 2)), (F(1, 4), F(1, 3)), (F(1, 2), F(3, 5)), (F(1, 2), F(2, 3)), (F(3, 5), F(3, 4)), (F(2, 3), F(4, 5)), (F(1, 5), F(1, 4)), (F(3, 8), F(1, 2)), (F(1, 2), F(5, 8)), (F(2, 7), F(2, 5)), (F(3, 4), F(5, 6))]


def pb_unknown(rng, d):
    (a, b), thing = rng.choice(_COLORS), rng.choice(("marbles", "tiles", "buttons", "beads"))
    if rng.random() < 0.5:
        x, y, add = rng.randint(2, 15), rng.randint(3, 20), rng.randint(2, 24)
        total = x + y + add
        P = F(x + add, total)
        need(P.denominator <= 8 and x != y)
        return number(rng, f"A bag holds {x} {a} {thing} and {y} {b} {thing}. How many {a} {thing} must be added so that the probability of drawing a {a} one at random is {show(P)}?", add,
                      [(x + add, f"This is the number of {a} ones after some are added."), (math.ceil(P * (x + y)) - x, "Adding to the bag changes the total as well."), (y, f"This is the number of {b} ones."), (total, "This is the number in the bag afterward."), (add + 1, "Check: the probability would be " + show(F(x + add + 1, total + 1)) + "."), (add - 1, "Check: the probability would be " + show(F(x + add - 1, total - 1)) + "."), (abs(x - y), "Making the two colors equal gives a probability of 1/2.")],
                      f"The {y} {b} ones stay in the bag, and in the end they are {show(1 - P)} of the total. So the total is {y} ÷ ({show(1 - P)}) = {total}, and {total} − {x + y} = {add} are added.", pos=True, whole=True)
    P, Q = rng.choice(_PAIRS)
    k = rng.randint(2, 18)
    n = F(k * Q, Q - P)
    need(n.denominator == 1 and (n * P).denominator == 1 and n < 160)
    return number(rng, f"A bag holds only {a} and {b} {thing}. The probability of drawing a {a} one at random is {show(P)}. After {k} {b} {thing} are taken out, the probability is {show(Q)}. How many {thing} were in the bag at first?", n,
                  [(n - k, f"This is the number left after {k} are taken out."), (n * P, f"This is the number of {a} ones."), (n - n * P, f"This is the number of {b} ones at first."), (k / (Q - P), f"The two probabilities have different totals, so their difference is not {k} divided by one total."), (n + k, f"The {k} were taken out of the first total, not added to it."), (n - k - n * P, f"This is the number of {b} ones left.")],
                  f"Let n be the number at first. The {a} ones are {show(P)} of n and also {show(Q)} of n − {k}. So ({show(P)})n = ({show(Q)})(n − {k}), which gives n = {show(n)}.", pos=True, whole=True)


_GIVEN = [("In a town of {N} households, {p}% have a garden. Of the households with a garden, {a}% keep a compost bin. Of the households without a garden, {b}% keep one.", "a household that keeps a compost bin", "a household that does not keep a compost bin", "it has a garden", "households with a garden", "households without one", "keep a compost bin"),
          ("A clinic saw {N} patients, and {p}% of them were children. Of the children, {a}% had a flu shot. Of the adults, {b}% had one.", "a patient who had a flu shot", "a patient who did not have a flu shot", "the patient is a child", "children", "adults", "had a flu shot"),
          ("A theater sold {N} tickets, {p}% of them online. Of the online tickets, {a}% were for a matinee. Of the other tickets, {b}% were for a matinee.", "a ticket for a matinee", "a ticket that was not for a matinee", "it was sold online", "tickets sold online", "other tickets", "were for a matinee")]


def pb_groups(rng, d):
    text, given, given_not, event, ones, others, does = rng.choice(_GIVEN)
    N, p, a, b = rng.randrange(100, 900, 100), rng.randrange(20, 85, 5), rng.randrange(10, 95, 5), rng.randrange(10, 95, 5)
    A = F(N * p, 100)
    aa, bb, flip = F(A * a, 100), F((N - A) * b, 100), rng.random() < 0.35
    need(a != b and aa.denominator == bb.denominator == 1 and p != 50)
    x, y, rate = (A - aa, N - A - bb, 100 - a) if flip else (aa, bb, a)
    val = F(x, x + y)
    need(val.denominator <= 60 and val != F(p, 100))
    return number(rng, text.format(N=N, p=p, a=a, b=b) + f" If {given_not if flip else given} is chosen at random, what is the probability that {event}?", val,
                  [(F(rate, 100), f"This probability goes the other way: it is the share of the {ones} that {f'did not have a flu shot' if does.startswith('had') and flip else f'were not for a matinee' if does.startswith('were') and flip else f'do not {does}' if flip else does}."), (F(x, N), f"The choice is made only among {x + y}, not among all {N}."), (F(p, 100), "This leaves out what is known about the one chosen."), (F(y, x + y), "This is the probability of the opposite."), (F(x + y, N), "This is the share of all that could be chosen."), (F(rate, rate + (100 - b if flip else b)), f"There are {A} {ones} and {N - A} {others}, so the two percents cannot be compared directly.")],
                  f"There are {A} {ones} and {N - A} {others}. The ones to choose from are {x} of the {ones} and {y} of the {others}, {x + y} in all. The probability is {equal(x, x + y)}.", pos=True, below=1)


_CLUBS = [("In a group of {N} students, {A} take French, {B} take music, and {none} take neither.", "a student who takes French", "a student who does not take French", "takes music", "take neither", "take French", "take music"),
          ("Of {N} visitors to a fair, {A} entered the raffle, {B} entered the pie contest, and {none} entered neither.", "a visitor who entered the raffle", "a visitor who did not enter the raffle", "entered the pie contest", "entered neither", "entered the raffle", "entered the pie contest"),
          ("Of {N} customers one morning, {A} bought bread, {B} bought coffee, and {none} bought neither.", "a customer who bought bread", "a customer who did not buy bread", "bought coffee", "bought neither", "bought bread", "bought coffee")]


def pb_overlap(rng, d):
    text, yes, no, event, neither, first, second = rng.choice(_CLUBS)
    both, only_a, only_b, none = rng.sample(range(4, 41), 4)
    A, B, N = both + only_a, both + only_b, both + only_a + only_b + none
    need(N % 5 == 0)
    stem, made = text.format(N=N, A=A, B=B, none=none), rng.random() < 0.5
    if made:
        return number(rng, stem + f" If {yes} is chosen at random, what is the probability that this person {event} as well?", F(both, A),
                      [(F(both, N), f"The choice is made among {A}, not among all {N}."), (F(both, B), f"This probability goes the other way: it is the share of the {B} who {second}."), (F(only_a, A), "This is the probability of the opposite."), (F(B, N), "This leaves out what is known about the person chosen."), (F(A + B - N, A), f"The {none} who {neither} have to be taken out of the total first."), (F(both, A + B), f"This counts the {both} who are among the {A} and among the {B} twice.")],
                      f"{N} − {none} = {N - none} did at least one of the two. {A} + {B} = {A + B} counts those who did both twice, so {A + B} − {N - none} = {both} did both. The probability is {equal(both, A)}.", pos=True, below=1)
    out = N - A
    return number(rng, stem + f" If {no} is chosen at random, what is the probability that this person {event}?", F(only_b, out),
                  [(F(none, out), "This is the probability of the opposite."), (F(only_b, N), f"The choice is made among {out}, not among all {N}."), (F(B, out), f"Some of the {B} who {second} are not among the ones to choose from, because they {first} too."), (F(only_b, B), f"This probability goes the other way: it is a share of the {B} who {second}."), (F(B, N), "This leaves out what is known about the person chosen."), (F(both, A), f"This is the probability for one of the {A} who {first}.")],
                  f"{N} − {A} = {out} are left when the {A} who {first} are taken out. Of these, {none} {neither}, so {out} − {none} = {only_b} {second}. The probability is {equal(only_b, out)}.", pos=True, below=1)


# ------------------------------------------------------------------- two-way tables

# rows, columns, plural, then how one of each row or column is chosen and described
_TWO = [(("Oak", "Pine"), ("Healthy", "Sick"), "trees", {"Oak": ("oak trees", "an oak"), "Pine": ("pine trees", "a pine"), "Healthy": ("healthy trees", "healthy"), "Sick": ("sick trees", "sick")}),
        (("Bus", "Ferry"), ("One-way", "Round-trip"), "tickets", {"Bus": ("bus tickets", "a bus ticket"), "Ferry": ("ferry tickets", "a ferry ticket"), "One-way": ("one-way tickets", "a one-way ticket"), "Round-trip": ("round-trip tickets", "a round-trip ticket")}),
        (("Child", "Adult"), ("Member", "Guest"), "swimmers", {"Child": ("children", "a child"), "Adult": ("adults", "an adult"), "Member": ("members", "a member"), "Guest": ("guests", "a guest")}),
        (("Fiction", "Nonfiction"), ("Hardcover", "Paperback"), "books", {"Fiction": ("fiction books", "fiction"), "Nonfiction": ("nonfiction books", "nonfiction"), "Hardcover": ("hardcover books", "a hardcover"), "Paperback": ("paperback books", "a paperback")})]


def tw_missing(rng, d):
    rows, cols, many, say = rng.choice(_TWO)
    g = [[rng.randrange(4, 90) for _ in range(2)] for _ in range(2)]
    r, c, across = rng.randrange(2), rng.randrange(2), rng.random() < 0.5
    den, times = rng.randint(3, 12), rng.randint(2, 12)
    n = times * rng.randint(1, den - 1)
    mate = den * times - n
    need(n != mate and min(n, mate) > 3 and max(n, mate) < 100)
    P, g[r][c] = F(n, n + mate), n
    if across:
        g[r][1 - c] = mate
    else:
        g[1 - r][c] = mate
    pool, event = (say[rows[r]][0], say[cols[c]][1]) if across else (say[cols[c]][0], say[rows[r]][1])
    stim = table(f"{cap(many)} by type", [""] + list(cols), [[rows[i], *("n" if (i, j) == (r, c) else g[i][j] for j in range(2))] for i in range(2)])
    known = sum(map(sum, g)) - n
    stem = f"The table shows how many {many} of each kind were counted, where n is a positive integer. If one of the {pool} is chosen at random, the probability that it is {event} is {show(P)}. "
    if many == "swimmers":
        stem = stem.replace("that it is", "that this person is")
    made = f"The {pool} number n + {mate}, and the {mate} are {show(1 - P)} of them. So n + {mate} is {mate} ÷ ({show(1 - P)}) = {n + mate}, and n = {n}."
    if rng.random() < 0.6:
        return number(rng, stem + "What is the value of n?", n,
                      [(P * mate, f"The probability compares n with n + {mate}, not with {mate}."), (n + mate, f"This is n + {mate}."), (mate * (1 - P) / P, "This uses the probability of the other kind."), (P * known / (1 - P), f"The choice is made only among the {pool}, not among all {many}."), (g[1 - r][c] if across else g[r][1 - c], "This cell of the table does not belong to the group being chosen from."), (abs(n - mate), f"This is the difference between n and {mate}.")],
                      made, stim=stim, pos=True, whole=True)
    return number(rng, stem + f"How many {many} were counted in all?", known + n,
                  [(known, "This leaves out n."), (known + P * mate, f"The probability compares n with n + {mate}, not with {mate}."), (n + mate, f"This counts only the {pool}."), (known + n + mate, f"This counts the {mate} twice."), (known + mate * (1 - P) / P, "This uses the probability of the other kind."), (n, "This is the value of n.")],
                  made + f" The total is {known} + {n} = {known + n}.", stim=stim, pos=True, whole=True)


_THREE = [(("Grade 9", "Grade 10", "Grade 11"), ("Bus", "Car", "Walk"), "students and how they get to school", "student", ("in grade 9", "in grade 10", "in grade 11"), (("takes the bus", "do not take the bus"), ("comes by car", "do not come by car"), ("walks", "do not walk"))),
          (("Under 30", "30 to 59", "Over 59"), ("News", "Sports", "Music"), "radio listeners and their favorite kind of program", "listener", ("under 30", "from 30 to 59 years old", "over 59"), (("prefers news", "do not prefer news"), ("prefers sports", "do not prefer sports"), ("prefers music", "do not prefer music"))),
          (("Economy", "Standard", "First"), ("Tea", "Coffee", "Water"), "train passengers and the drink they chose", "passenger", ("in economy", "in standard class", "in first class"), (("chose tea", "did not choose tea"), ("chose coffee", "did not choose coffee"), ("chose water", "did not choose water")))]


def tw_union(rng, d):
    rows, cols, about, one, in_row, verbs = rng.choice(_THREE)
    g = [[rng.randrange(6, 60) for _ in range(3)] for _ in range(3)]
    R, C = [sum(r) for r in g], [sum(g[i][j] for i in range(3)) for j in range(3)]
    N, i, j = sum(R), rng.randrange(3), rng.randrange(3)
    stim = table(cap(about), [""] + list(cols), [[rows[k], *g[k]] for k in range(3)])
    stem = f"The table shows {N} {about}. "
    if rng.random() < 0.5:
        top, bot = C[j] - g[i][j], N - R[i]
        val = F(top, bot)
        return number(rng, stem + f"If one of the {one}s who are not {in_row[i]} is chosen at random, what is the probability that this {one} {verbs[j][0]}?", val,
                      [(F(g[i][j], R[i]), f"This starts from the {one}s who are {in_row[i]}."), (F(top, N), f"The choice is made among {bot}, not among all {N}."), (F(C[j], N), "This leaves out the condition."), (F(top, C[j]), "This probability goes the other way: it starts from the column."), (F(C[j], bot), f"The {g[i][j]} who are {in_row[i]} have to be taken out of the column as well."), (1 - val, "This is the probability of the opposite.")],
                      f"{N} − {R[i]} = {bot} of the {one}s are not {in_row[i]}. Of the {C[j]} in the “{cols[j]}” column, {C[j]} − {g[i][j]} = {top} are not in the “{rows[i]}” row. The probability is {equal(top, bot)}.", stim=stim, pos=True, below=1)
    top, bot = R[i] - g[i][j], N - C[j]
    val = F(top, bot)
    return number(rng, stem + f"If one of the {one}s who {verbs[j][1]} is chosen at random, what is the probability that this {one} is {in_row[i]}?", val,
                  [(F(g[i][j], C[j]), f"This starts from the “{cols[j]}” column."), (F(top, N), f"The choice is made among {bot}, not among all {N}."), (F(R[i], N), "This leaves out the condition."), (F(top, R[i]), "This probability goes the other way: it starts from the row."), (F(R[i], bot), f"The {g[i][j]} in the “{cols[j]}” column have to be taken out of the row as well."), (1 - val, "This is the probability of the opposite.")],
                  f"{N} − {C[j]} = {bot} of the {one}s are outside the “{cols[j]}” column. Of the {R[i]} in the “{rows[i]}” row, {R[i]} − {g[i][j]} = {top} are outside that column. The probability is {equal(top, bot)}.", stim=stim, pos=True, below=1)


_RATES = [("Clinic", "patients", ("Kept", "Missed"), "The table shows how many patients kept or missed their appointments at two clinics in a week.", "If the same share of clinic B's patients had kept their appointments as at clinic A, how many more patients would have kept their appointments at clinic B?"),
          ("Store", "orders", ("On time", "Late"), "The table shows how many orders from two stores arrived on time or late.", "If the same share of the orders from store B had arrived on time as from store A, how many more orders from store B would have arrived on time?"),
          ("Team", "shots", ("Made", "Missed"), "The table shows how many shots two teams made and missed in a game.", "If team B had made the same share of its shots as team A, how many more shots would team B have made?")]


def tw_rates(rng, d):
    place, many, cols, stem, ask_ = rng.choice(_RATES)
    den = rng.randint(4, 12)
    top, i, j = rng.randint(1, den - 1), rng.randint(3, 20), rng.randint(3, 20)
    n1, n2, a, want = den * i, den * j, top * i, top * j
    need(math.gcd(top, den) == 1 and i != j and want > 6 and 0.2 < top / den < 0.95)
    b = rng.randint(max(3, want // 4), want - 3)
    need(a != b)
    val = want - b
    stim = table(f"{cap(many)} {dict(Clinic='at', Store='from', Team='by')[place]} two {place.lower()}s", [place, *cols], [["A", a, n1 - a], ["B", b, n2 - b]])
    return number(rng, f"{stem} {ask_}", val,
                  [(abs(a - b), "This compares the counts, but the totals are different."), (want, f"This is the number {place.lower()} B would have in all. Take away the {b} it already has."), (abs(n1 - n2), "This is the difference between the totals."), (abs((n1 - a) - (n2 - b)), f"This compares the numbers in the “{cols[1]}” column."), (round(F(a * (n2 - b), n1 - a)) - b, f"This keeps the “{cols[1]}” number at {place.lower()} B the same. The total is what stays the same."), (n2 - b - val, f"This is the number {place.lower()} B would have in the “{cols[1]}” column."), (n1 - a, f"This is a number for {place.lower()} A.")],
                  f"{place} A has {n1} in all, and its share is {equal(a, n1)}. The same share of the {n2} for {place.lower()} B is {want}. It has {b}, so the difference is {want} − {b} = {val}.", stim=stim, pos=True, whole=True)


# ------------------------------------------------------------------- scatterplots

_FITS = [("the height, in centimeters, of a bean plant", "weeks", "days", "d", 7, "w"), ("the distance, in meters, covered by a robot", "hours", "minutes", "m", 60, "h"), ("the total rainfall, in millimeters, at a station", "days", "hours", "h", 24, "d"), ("the savings, in dollars, of a club", "years", "months", "m", 12, "t")]


def sp_units(rng, d):
    what, big, small, v, n, V = rng.choice(_FITS)
    s, c, back = rng.randint(2, 12), rng.randint(3, 60), rng.random() < 0.5
    slope, (a_big, a_small) = n * s, (f"{'an' if u == 'hours' else 'a'} {u[:-1]}" for u in (big, small))
    if back:                                        # small unit -> big unit
        return words(rng, f"A line of best fit for a scatterplot is y = {lin(s, c, v)}, where y is {what}, and {v} is the time in {small}. Which equation is the same line when {V}, the time in {big}, is used instead?", f"y = {lin(slope, c, V)}",
                     [(f"y = {lin(s, c, V)}", f"There are {n} {small} in {a_big}, so y changes more for each."), (f"y = {lin(slope, c * n, V)}", f"The starting value, {c}, does not depend on the unit of time."), (f"y = {lin(s, c * n, V)}", f"The slope depends on the unit of time, and the starting value, {c}, does not."), (f"y = ({s}/{n}){V} + {c}", f"{cap(a_big)} is longer than {a_small}, so the slope is larger, not smaller.")],
                     f"There are {n} {small} in {a_big}, so {v} is {n}{V}. The slope becomes {s} × {n} = {slope}, and the value at time 0 stays {c}.")
    return words(rng, f"A line of best fit for a scatterplot is y = {lin(slope, c, V)}, where y is {what}, and {V} is the time in {big}. Which equation is the same line when {v}, the time in {small}, is used instead?", f"y = {lin(s, c, v)}",
                 [(f"y = {lin(slope * n, c, v)}", f"{cap(a_small)} is shorter than {a_big}, so y changes less for each."), (f"y = {lin(slope, c, v)}", f"This slope is the change in {a_big}. Divide it by {n} for the change in {a_small}."), (f"y = {coef(s, v)} + {show(F(c, n))}", f"The starting value, {c}, does not depend on the unit of time."), (f"y = {lin(slope, c * n, v)}", f"The slope depends on the unit of time, and the starting value, {c}, does not.")],
                 f"There are {n} {small} in {a_big}, so {V} is {v}/{n}. The slope becomes {slope}/{n} = {s}, and the value at time 0 stays {c}.")


def sp_residual(rng, d):
    s, c, x1, gap, x3, r = nz(rng, -6, 8), rng.randint(5, 70), rng.randint(1, 4), rng.randint(2, 6), rng.randint(8, 18), nz(rng, -7, 7)
    x2 = x1 + gap
    y1, y2, y3 = s * x1 + c, s * x2 + c, s * x3 + c
    need(abs(s) > 1 and min(y1, y2, y3, y3 + r, y3 - r) > 2 and x3 > x2)
    return number(rng, f"A line of best fit for a scatterplot passes through the points ({x1}, {y1}) and ({x2}, {y2}). For the data point with x-coordinate {x3}, the actual y-value is {abs(r)} {'greater' if r > 0 else 'less'} than the value the line predicts. What is the actual y-value of this data point?", y3 + r,
                  [(y3, "This is the predicted value."), (y3 - r, f"The actual value is {'greater' if r > 0 else 'less'} than the predicted one."), (y2 + (y2 - y1) * (x3 - x2) + r, f"The change of {show(y2 - y1)} is over {gap}, not over 1."), (s * x3 + r, f"This leaves out the y-intercept of the line, {c}."), (y2 + s * x3 + r, f"From the second point, x changes by {x3 - x2}, not by {x3}."), (y1 + s * (x3 - x2) + r, "This starts at the first point but counts the distance from the second.")],
                  f"The slope is ({y2} − {y1})/({x2} − {x1}) = {show(s)}. At x = {x3} the line predicts {y2} + {par(s)} × {x3 - x2} = {y3}. The actual value is {y3} {pm(r)} = {y3 + r}.", pos=True)


_PLOTS = [("the ages, in years, and heights, in feet, of nine trees", "Age", "Height", "What is the age, in years, of the tree"), ("the masses, in grams, and lengths, in centimeters, of nine fish", "Mass", "Length", "What is the mass, in grams, of the fish"),
          ("the practice times, in hours, and scores of nine players", "Hours", "Score", "What is the practice time, in hours, of the player")]


def sp_points(rng, d):
    s, c = rng.choice((1, 2, 3)), rng.choice((2, 4, 6))
    xs = list(range(1, 10))
    top = 10 * s + c
    hi, step = (20, 2) if top <= 16 else (28, 4) if top <= 24 else (40, 4)
    gaps = [g * hi / 20 for g in (1.5, 2, 3)]       # far enough from the line to see
    count = rng.random() < 0.5
    sizes = rng.choices(gaps, k=9) if count else rng.sample([gaps[2]] + [gaps[1]] * 4 + [gaps[0]] * 4, 9)      # one farthest, four nearly as far
    off = [rng.choice((-1, 1)) * g for g in sizes]
    pts = [(x, round(s * x + c + o, 1)) for x, o in zip(xs, off)]
    off = [round(y - s * x - c, 1) for x, y in pts]
    need(min(y for _, y in pts) >= 0.5 and max(y for _, y in pts) < hi)
    what, xl, yl, whose = rng.choice(_PLOTS)
    fig = figures.stimulus(figures.scatter_plot(f"{yl} and {xl.lower()}, with a line of best fit", xl, yl, (0, 10, 1), (0, hi, step), pts, fit=("", [(0, c), (10, top)])))
    above, more = sum(o > 0 for o in off), rng.random() < 0.5
    if count:
        val = above if more else 9 - above
        need(2 <= above <= 7)
        return number(rng, f"The scatterplot shows {what}, with a line of best fit. For how many of the nine is the actual {yl.lower()} {'greater' if more else 'less'} than the {yl.lower()} that the line predicts?", val,
                      [(9 - val, f"These points are {'below' if more else 'above'} the line."), (val + 1, "One of these points is on the other side of the line."), (val - 1, "One more point is on this side of the line."), (val + 2, "Two of these points are on the other side of the line."), (val - 2, "Two more points are on this side of the line."), (9, "The points are not all on the same side of the line.")],
                      f"The actual value is {'greater' if more else 'less'} than the predicted one for each point {'above' if more else 'below'} the line. The number of such points is {val}.", stim=fig, pos=True, below=10)
    size = sorted((abs(o) for o in off), reverse=True)
    need(size[0] - size[1] >= hi / 25)
    i = [abs(o) for o in off].index(size[0])
    top_x = max(pts, key=lambda pt: pt[1])[0]        # the highest point tempts those who look at the height alone
    far = [x for x in sorted(xs, key=lambda x: -abs(off[x - 1])) if x != i + 1]
    far = far[:4] + [x for x in far[4:] if x == top_x]
    need(top_x != i + 1)
    return number(rng, f"The scatterplot shows {what}, with a line of best fit. {whose} whose actual {yl.lower()} differs the most from the {yl.lower()} that the line predicts?", i + 1,
                  [(x, f"The point at {x} is the highest on the graph, but it is only {dec(abs(off[x - 1]))} {'above' if off[x - 1] > 0 else 'below'} the line." if x == top_x else f"The point at {x} is {dec(abs(off[x - 1]))} {'above' if off[x - 1] > 0 else 'below'} the line.") for x in rng.sample(far, len(far))],
                  f"Compare the vertical distance from each point to the line. The greatest is {dec(size[0])}, for the point at {i + 1} on the horizontal axis.", stim=fig, pos=True)


def sp_model(rng, d):
    xs, expo = [0, 1, 2, 3, 4], rng.random() < 0.55
    if expo:
        a, b = rng.randrange(20, 200, 10), rng.choice((F(3, 2), F(9, 5), F(6, 5), F(7, 5), F(1, 2), F(4, 5), F(7, 10)))
        ys = [float(a * b ** x) for x in xs]
        s1, s4 = round(ys[1] - a), round((ys[4] - a) / 4)
        need(s1 != s4)
        fns = [(f"y = {a}({dec(b)})^x", lambda x: a * float(b) ** x, None), (f"y = {a} {pm(s1)}x", lambda x: a + s1 * x, "This line fits the first two rows, but the values do not change by the same amount from row to row."),
               (f"y = {a}({dec(2 - b)})^x", lambda x: a * float(2 - b) ** x, f"This function {'falls' if b > 1 else 'rises'}, and the values {'rise' if b > 1 else 'fall'}."), (f"y = {a} {pm(s4)}x", lambda x: a + s4 * x, "This line meets the first and last rows, but misses the ones between.")]
    else:
        a, s = rng.randrange(60, 300, 10), rng.choice((-1, 1)) * rng.randrange(8, 45)
        need(a + 4 * s > 15)
        ys, r = [float(a + s * x) for x in xs], round((a + s) / a, 2)
        fns = [(f"y = {a} {pm(s)}x", lambda x: a + s * x, None), (f"y = {a}({dec(r)})^x", lambda x: a * r ** x, "This function fits the first two rows, but the values change by about the same amount from row to row, not by the same factor."),
               (f"y = {a} {pm(-s)}x", lambda x: a - s * x, f"This line {'falls' if s > 0 else 'rises'}, and the values {'rise' if s > 0 else 'fall'}."), (f"y = {abs(s)} {'+' if s > 0 else '−'} {a}x", lambda x: abs(s) + (a if s > 0 else -a) * x, "The starting value and the change for each 1 in x are swapped.")]
    shown = [round(ys[0])] + [round(y + rng.choice((-1, 0, 1)) * 0.012 * max(y, 40)) for y in ys[1:]]
    err = [sum((f(x) - y) ** 2 for x, y in zip(xs, shown)) for _, f, _ in fns]
    need(err[0] * 12 < min(err[1:]) and min(shown) > 0)
    name, u = rng.choice([("Mass of a sample after x days", "grams"), ("Water in a tank after x hours", "liters"), ("Sales of a shop x months after it opened", "hundreds of dollars")])
    why = (f"Each value is about {dec(b)} times the one before (the ratios are {', '.join(cents(shown[i + 1] / shown[i]) for i in range(4))}), so the model is exponential with first value {a}." if expo
           else f"The values change by about the same amount each time ({', '.join(show(shown[i + 1] - shown[i]) for i in range(4))}), so the model is linear with first value {a} and slope about {show(s)}.")
    return words(rng, "The table shows measured values of y for several values of x. Which function is the best model for the data?", fns[0][0], [(o, note) for o, _, note in fns[1:]], why, table(f"{name} ({u})", ["x", "y"], [[x, y] for x, y in zip(xs, shown)]))


# ------------------------------------------------------------------- inference

_POLLS = [("registered voters in a city", "favor a new bridge"), ("students at a university", "want longer library hours"), ("adults in a county", "recycle glass"), ("members of a union", "support the contract")]


def the(who):
    """The same people the second time: registered voters in the city."""
    return who.replace(" a ", " the ")


def margin(p, n):
    """The usual margin of error, in whole percentage points, for p percent of a sample of n."""
    return round(196 * math.sqrt(p * (100 - p) / 10000 / n))


def si_poll(rng, d):
    who, do = rng.choice(_POLLS)
    n, kind = rng.randrange(350, 2600, 50), rng.choice(("over", "under", "open"))
    e = margin(50, n)
    p = {"over": 50 + e + rng.randint(1, 6), "under": 50 - e - rng.randint(1, 6), "open": 50 + rng.choice([v for v in range(1 - e, e) if v])}[kind]
    opts = {"over": f"It is likely that more than half of all {the(who)} {do}.", "under": f"It is likely that fewer than half of all {the(who)} {do}.", "open": f"The poll does not settle whether more than half of all {the(who)} {do}."}
    notes = {"over": f"The interval goes down to {p - e}%, which is not above 50%.", "under": f"The interval goes up to {p + e}%, which is not below 50%.", "open": f"The whole interval, {p - e}% to {p + e}%, is on one side of 50%."}
    return words(rng, f"In a poll of {n:,} {who} chosen at random, {p}% said that they {do}. The margin of error was {e} percentage points. Which conclusion does the poll best support?", opts[kind],
                 [(opts[k], notes[k]) for k in opts if k != kind] + [(f"It is certain that {p}% of all {the(who)} {do}, no more and no fewer.", "A sample gives an estimate, not the exact value.")],
                 f"Plausible values for the whole population run from {p} − {e} = {p - e} percent to {p} + {e} = {p + e} percent. " + ("That interval includes values on both sides of 50%." if kind == "open" else f"The whole interval is {'above' if kind == 'over' else 'below'} 50%."))


# who took part, chosen at random or not; the population; the two groups when formed by chance and
# when not; the result; the treatment and its effect as a conclusion names them
_STUDIES = [("{n} adults chosen at random from a town", "{n} adults from a town who answered an advertisement", "adults in the town",
             "Half of them, picked by chance, drank a cup of herbal tea every night for a month, and the others drank none.", "The researcher compared those who already drank a cup of herbal tea every night with those who did not.",
             "On average, the tea drinkers fell asleep sooner", "Drinking herbal tea at night", "earlier sleep"),
            ("{n} students chosen at random from a school", "The first {n} students to arrive at a school one day", "students at the school",
             "Half of them, picked by chance, were told to take a short walk before they studied, and the others sat still.", "The researcher compared those who already took a short walk before they studied with those who did not.",
             "On average, the walkers remembered more words from a list", "Taking a short walk before studying", "better recall of words"),
            ("{n} tomato plants chosen at random from a farm", "The {n} tomato plants nearest the gate of a farm", "tomato plants on the farm",
             "Half of them, picked by chance, were given a new plant food, and the others were not.", "The researcher compared those that the farm had already been giving a new plant food with those that got none.",
             "On average, the plants with the new food grew taller", "The new plant food", "taller growth"),
            ("{n} drivers chosen at random from a county", "{n} volunteers from among the drivers in a county", "drivers in the county",
             "Half of them, picked by chance, listened to ten minutes of quiet music before a driving test, and the others sat in silence.", "The researcher compared those who chose to listen to quiet music before a driving test with those who did not.",
             "On average, the listeners reacted faster", "Listening to quiet music before driving", "faster reactions")]


def si_scope(rng, d):
    chosen, handy, pop, by_chance, compared, found, treat, effect = rng.choice(_STUDIES)
    sampled, assigned, n = rng.random() < 0.5, rng.random() < 0.5, rng.randrange(60, 400, 20)
    who = (chosen if sampled else handy).format(n=n)
    end = lambda c, s: f"{treat} {'caused' if c else 'was linked to'} {effect}, a result that {'extends to all' if s else 'may not extend to all'} {pop}."

    def note(c, s):
        out = []
        if c != assigned:
            out.append("The groups were not formed by chance, so another difference between them could explain the result." if c else "The groups were formed by chance, so the study supports more than a link.")
        if s != sampled:
            out.append("Those in the study were not chosen by chance, so they may differ from the rest." if s else "Those in the study were chosen by chance, so the result does extend to the rest.")
        return " ".join(out)
    return words(rng, f"A study used {who[0].lower() + who[1:]}. {by_chance if assigned else compared} {found}, by more than chance would explain. Which is the strongest conclusion that the study supports?", end(assigned, sampled),
                 [(end(c, s), note(c, s)) for c in (True, False) for s in (True, False) if (c, s) != (assigned, sampled)],
                 ("The groups were formed by chance, so the difference can be put down to the treatment. " if assigned else "The groups were not formed by chance, so the study shows a link but not its cause. ") + ("Those in the study were chosen by chance, so the result extends to the population." if sampled else "Those in the study were not chosen by chance, so the result may not extend to the population."))


def si_samples(rng, d):
    what, one = rng.choice((("the mean height, in centimeters, of the seedlings in a greenhouse", "seedlings"), ("the mean commute, in minutes, of the workers in a city", "workers"), ("the mean mass, in grams, of the eggs from a farm", "eggs")))
    mid, most = rng.randint(24, 60), rng.random() < 0.5
    margins, centers = rng.sample((0.4, 0.7, 1.1, 1.6, 2.2, 2.9), 4), [mid + v / 10 for v in rng.sample((-6, -4, -2, 0, 3, 5), 4)]
    names = [f"Sample {i}" for i in (1, 2, 3, 4)]
    k = margins.index(min(margins) if most else max(margins))
    size, other = ("smallest", "largest") if most else ("largest", "smallest")

    def note(i):
        if margins[i] == (max(margins) if most else min(margins)):
            return f"This sample has the {other} margin of error, so it is most likely the {'one with the least' if most else 'one with the greatest'} number."
        if sorted(margins, reverse=not most).index(margins[i]) == 1:
            return f"Its margin of error, {margins[i]}, is the second {size}. {names[k]} has a {'smaller' if most else 'larger'} one."
        if centers[i] in (min(centers), max(centers)):
            return f"Its estimate is the {'least' if centers[i] == min(centers) else 'greatest'} of the four, but an estimate says nothing about the size of its sample."
        return f"Its margin of error, {margins[i]}, is not the {size} of the four."
    return words(rng, f"Four random samples were taken from the same population to estimate {what}. The margins of error in the table were all found by the same method. Which sample most likely had the {'greatest' if most else 'least'} number of {one}?", names[k], [(names[i], note(i)) for i in range(4) if i != k],
                 f"With the same method and the same population, a larger sample gives a smaller margin of error. {names[k]} has the {size} margin, {margins[k]}.", table("Estimate and margin of error from each sample", ["Sample", "Estimate", "Margin"], [[i + 1, f"{centers[i]:.1f}", f"{margins[i]:.1f}"] for i in range(4)]))


def si_bounds(rng, d):
    who, do = rng.choice(_POLLS)
    n, p, N, low = rng.randrange(100, 1100, 50), rng.randrange(20, 80, 2), rng.randrange(20, 200, 10) * 100, rng.random() < 0.5
    e = margin(p, n)
    yes, sign = F(n * p, 100), -1 if low else 1
    need(yes.denominator == 1 and n * 4 <= N)
    q = p + sign * e
    val = F(N * q, 100)
    return number(rng, f"In a random sample of {n} of the {N:,} {who}, {yes} said that they {do}. The margin of error for the percent is {e} percentage points. Based on the sample, what is the {'least' if low else 'greatest'} plausible number of all {the(who)} who {do}?", val,
                  [(F(N * p, 100), "This is the estimate itself, without the margin of error."), (F(N * (2 * p - q), 100), "This is the other end of the interval."), (F(N * p, 100) + sign * e, f"The margin is {e}% of the {N:,}, not {e} of them."), (F(N * p * (100 + sign * e), 10000), f"The margin is {e} percentage points, not {e}% of the estimate."), (F(N * e, 100), "This is the margin of error by itself, as a number of the population."), (F(n * q, 100), f"This applies to the {n} in the sample, not to all {N:,}."), (F(N * (100 - p), 100), "This is the estimate for the opposite.")],
                  f"The sample percent is {yes}/{n} × 100 = {p}%. The plausible values run from {p - e}% to {p + e}%. The {'least' if low else 'greatest'} number is {dec(q / 100)} × {N} = {int(val)}.", pos=True, whole=True)


_TWO_SAMPLES = [("A college has {N1:,} freshmen and {N2:,} seniors.", "freshmen", "seniors", "have a job", "students in the two classes"), ("A town has {N1:,} houses and {N2:,} apartments.", "houses", "apartments", "have a smoke alarm", "homes in the town"), ("A farm has {N1:,} apple trees and {N2:,} pear trees.", "apple trees", "pear trees", "need pruning", "trees on the farm")]
_LOTS = [("boxes of light bulbs", "boxes", "broken bulbs"), ("cartons of eggs", "cartons", "cracked eggs"), ("crates of tiles", "crates", "chipped tiles")]


def si_estimate(rng, d):
    form = rng.choice(("gap", "strata", "lots"))
    if form == "gap":
        who, do = rng.choice(_POLLS)
        n, N, a, b = rng.randrange(60, 400, 20), rng.randrange(20, 160, 4) * 100, rng.randrange(10, 260), rng.randrange(5, 260)
        need(a > b + 4 and a + b < n)
        val = F(N * (a - b), n)
        est = lambda k: F(N * k, n)
        need(val.denominator == 1)
        return number(rng, f"In a random sample of {n} of the {N:,} {who}, {a} said that they {do}, {b} said that they do not, and the rest were not sure. Based on the sample, how many more of all {the(who)} would be expected to say that they {do} than to say that they do not?", val,
                      [(est(a), "This is the estimate for the first answer, without taking away the second."), (F(N * (a - b), a + b), "Those who were not sure are part of the sample too."), (est(n - a - b), "This is the estimate for those who were not sure."), (est(b), "This is the estimate for the second answer."), (est(a + b), "This adds the two groups instead of comparing them."), (est(abs(2 * a - n)), "This counts those who were not sure as if they had given the second answer.")],
                      f"In the sample the difference is {a} − {b} = {a - b} out of {n}. In the population it is expected to be {a - b}/{n} × {N} = {int(val)}.", pos=True, whole=True)
    if form == "strata":
        text, u, v, do, all_ = rng.choice(_TWO_SAMPLES)
        n1, n2 = rng.choice((40, 50, 60, 80)), rng.choice((40, 50, 60, 80))
        k1, k2 = rng.sample(range(6, 31), 2)
        N1, N2, a, b = n1 * k1, n2 * k2, rng.randint(6, n1 - 5), rng.randint(6, n2 - 5)
        val = a * k1 + b * k2
        return number(rng, text.format(N1=N1, N2=N2) + f" In a random sample of {n1} of the {u}, {a} {do}. In a random sample of {n2} of the {v}, {b} {do}. Based on the samples, how many of all the {all_} would be expected to {do}?", val,
                      [(round(F((a + b) * (N1 + N2), n1 + n2)), "The two groups were sampled at different rates, so the samples cannot simply be pooled."), (a * k1, f"This is the estimate for the {u} only."), (b * k2, f"This is the estimate for the {v} only."), (a + b, "This is the number in the samples, not in the whole groups."), (a * k2 + b * k1, "Each sample stands for its own group."), (N1 + N2 - val, "This is the estimate for the opposite.")],
                      f"For the {u}: {a}/{n1} × {N1} = {a * k1}. For the {v}: {b}/{n2} × {N2} = {b * k2}. Together that is {a * k1} + {b * k2} = {val}.", pos=True, whole=True)
    n, N, per, (what, packs, bad) = rng.choice((25, 40, 50, 80)), rng.randrange(10, 90, 5) * 100, rng.choice((12, 24, 36, 48)), rng.choice(_LOTS)
    t = rng.randint(n // 2, n * 3)
    val = F(N * t, n)
    need(val.denominator == 1 and t != n)
    return number(rng, f"A warehouse holds {N:,} {what}, with {per} in each. An inspector opened {n} of the {packs}, chosen at random, and found {t} {bad} in all. Based on this sample, how many {bad} would be expected in the whole warehouse?", val,
                  [(F(N * t, n * per), f"The {t} were found in {n} whole {packs}, so there is no need to divide by {per}."), (F(N * t * per, n), f"The {t} already counts every piece in the {n} {packs}."), (N * t, f"Divide by the {n} that were opened."), (F(N, n), "This is how many times larger the warehouse is than the sample."), (F(N * n, t), "The ratio is upside down."), (F(N * per, n), f"This shares out all the pieces among the {n} {packs} that were opened."), (N, f"This would be 1 in each of the {packs}."), (N * per - val, f"This is the estimate for the pieces that are not {bad.split()[0]}."), (val + N, f"This adds 1 for each of the {packs}."), (F(N * t, 100), f"The {t} were found in {n} {packs}, not in 100.")],
                  f"The sample has {t}/{n} = {dec(F(t, n))} for each of the {packs}. For {N} of them that is {dec(F(t, n))} × {N} = {int(val)}.", pos=True, whole=True, below=N * per)

