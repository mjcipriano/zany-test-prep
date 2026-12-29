"""AP Precalculus: questions for the topics that had none or few (v3.21; see topics.py).

The numbers in brackets are the topics of the Course and Exam Description, "Effective Fall 2026". Families whose names begin
with ``cx_`` need a graphing calculator, as some questions of Part B do (page 128): they say so, and carry the tag
``calculator``, by which the practice test deals them into Part B and keeps them out of Part A (ap_exams.py). Each states an
answer to three decimal places. Keys are worked out again from the printed text in tools/tests/test_topics_apprecalc.py."""
from __future__ import annotations

import math

from . import figures as G
from .ap_core import F, coef, m, nz, pi, poly, sg, sub, sup, table
from .calc_graphs import axes, axis_words, n_, plain
from .precalc_core import COUNT, ask, grid, lg, listed, need, number, sturdy
from .util import bracket, count, factor, joined, term

CALC = "calculator"
LEAD = "Use a graphing calculator. "


def labeled(sub_):
    """Drawn again until the numbers fit, and marked with its subskill for the scaffold (tools/scaffold_exams.py)."""
    def mark(fn):
        fn.sub = sub_
        return sturdy(fn)
    return mark


def figure_of(fig):
    return G.stimulus(fig)


def d3(v):
    """Three decimal places, as the exam asks for: 2.710, −0.482."""
    return f"{round(v, 3):.3f}".replace("-", "−")


def dec(v):
    return f"{v:g}".replace("-", "−")


def root(f, lo, hi, n=200):
    """The root of f between lo and hi, where f changes its sign."""
    a, b = f(lo), f(hi)
    need(a * b < 0)
    for _ in range(n):
        mid = (lo + hi) / 2
        c = f(mid)
        if a * c <= 0:
            hi = mid
        else:
            lo, a = mid, c
    return (lo + hi) / 2


def roots(f, lo, hi, steps=4000):
    """Every sign change of f on a fine grid."""
    xs = [lo + (hi - lo) * i / steps for i in range(steps + 1)]
    ys = [f(x) for x in xs]
    return [root(f, a, b) for a, b, u, v in zip(xs, xs[1:], ys, ys[1:]) if u * v < 0]


def fit(xs, ys, columns):
    """Least squares for y = sum of c_i·column_i(x), by the normal equations."""
    rows = [[g(x) for g in columns] for x in xs]
    n = len(columns)
    A = [[sum(r[i] * r[j] for r in rows) for j in range(n)] + [sum(r[i] * y for r, y in zip(rows, ys))] for i in range(n)]
    for i in range(n):
        p = max(range(i, n), key=lambda k: abs(A[k][i]))
        A[i], A[p] = A[p], A[i]
        for k in range(n):
            if k != i:
                q = A[k][i] / A[i][i]
                A[k] = [u - q * v for u, v in zip(A[k], A[i])]
    return [A[i][n] / A[i][i] for i in range(n)]


# =========================================================================== Unit 1
_THINGS = [("The depth of water in a tank", "d", "feet"), ("The distance of a hiker from her car", "s", "miles"), ("The temperature in a kiln", "T", "hundreds of degrees"), ("The number of people in a hall", "P", "hundreds")]
_MOVES = {   # words, how the value goes from 0 to 1, what the line looks like
    "up": ("rises at a constant rate", lambda u: u, "a straight line"), "up+": ("rises faster and faster", lambda u: u * u, "a curve that gets steeper"), "up-": ("rises more and more slowly", lambda u: 1 - (1 - u) ** 2, "a curve that gets flatter"),
    "flat": ("stays the same", lambda u: 0, "a level line"),
    "down": ("falls at a constant rate", lambda u: u, "a straight line"), "down+": ("falls faster and faster", lambda u: u * u, "a curve that gets steeper"), "down-": ("falls more and more slowly", lambda u: 1 - (1 - u) ** 2, "a curve that gets flatter"),
}
_BEND = {"up+": "up-", "up-": "up+", "down+": "down-", "down-": "down+"}


@labeled("change_in_tandem")
def vt_story(rng, d):
    """[1.1.B] A graph of two quantities that vary together, and the words for it."""
    what, L, unit = rng.choice(_THINGS)
    if d == "easy":
        moves = rng.choice([["up", "flat", "down"], ["down", "flat", "up"], ["up", "down", "flat"], ["flat", "up", "down"], ["up", "flat", "up"], ["down", "up", "flat"], ["flat", "down", "up"]])
    elif d == "medium":
        moves = [rng.choice(["up+", "up-"]), rng.choice(["down+", "down-"])]
        rng.shuffle(moves)
    else:
        a, b = rng.choice(["up+", "up-", "down+", "down-"]), rng.choice(["up+", "up-", "down+", "down-"])
        moves = [a, rng.choice(["flat", "up", "down"]), b]
        need(a[:-1] != moves[1], b[:-1] != moves[1])
    cuts = [0, *sorted(rng.sample(range(2, 9), len(moves) - 1)), 10]
    need(all(b - a >= 2 for a, b in zip(cuts, cuts[1:])))
    y = [rng.randint(0, 6)]
    for mv in moves:
        step = 0 if mv == "flat" else rng.randint(2, 5) * (1 if mv.startswith("up") else -1)
        y.append(y[-1] + step)
    need(min(y) >= 0, max(y) <= 7, max(y) - min(y) >= 3)
    lines, words = [], []
    for mv, a, b, u, v in zip(moves, cuts, cuts[1:], y, y[1:]):
        g = _MOVES[mv][1]
        lines.append(G.fn("", lambda x, a=a, b=b, u=u, v=v, g=g: u + (v - u) * g((x - a) / (b - a)), a, b, n=16, color="accent", label_at="none"))
        words.append(f"from ({a}, {u}) to ({b}, {v}) {_MOVES[mv][2]}")
    xr, yr = axes(0, 10), axes(0, 7)
    fig = G.graph(f"{L} at time t", "t", L, xr, yr, lines=lines, alt=plain("Graph " + "; ".join(words) + ". " + axis_words(xr, yr, "t", L)))
    say = lambda ms: "It " + ", then ".join(_MOVES[k][0] for k in ms) + "."
    if d == "easy":
        turned = {"up": "down", "down": "up", "flat": "flat"}
        other = [m_ for m_ in ("up", "down", "flat")]
        wrong = [(say([turned[k] for k in moves]), "Where the graph goes up from left to right the quantity rises."), (say(moves[::-1]), "Read the graph from left to right: t increases in that direction."),
                 *[(say([w if j == i else k for j, k in enumerate(moves)]), f"From t = {cuts[i]} to t = {cuts[i + 1]} the graph {'is level' if moves[i] == 'flat' else 'goes up' if moves[i] == 'up' else 'goes down'}.") for i in range(3) for w in other if w != moves[i]]]
        wrong = [w for w in wrong if w[0] != say(moves)]
    else:
        ends = [i for i, k in enumerate(moves) if k in _BEND]
        bend = lambda pick: [_BEND[k] if i in pick else k for i, k in enumerate(moves)]
        note = lambda i: f"From t = {cuts[i]} to t = {cuts[i + 1]} the graph gets {'steeper' if moves[i].endswith('+') else 'flatter'}, so equal steps in t bring {'greater and greater' if moves[i].endswith('+') else 'smaller and smaller'} changes."
        wrong = [(say(bend(ends)), "Compare the changes over equal steps in t, on both curved parts."), *[(say(bend([i])), note(i)) for i in ends]]
    k = moves[-1 if d != "easy" else 0]
    return ask(rng, f"{what}, {L}, in {unit}, varies with the time t, in hours, as the graph shows. Which describes how {L} varies as t increases?", say(moves), wrong,
               "Going from left to right, " + ", then ".join(f"the graph {'is level' if mv == 'flat' else 'goes ' + ('up' if mv.startswith('up') else 'down') + ('' if mv in ('up', 'down') else ' and gets ' + ('steeper' if mv.endswith('+') else 'flatter'))} until t = {b}" for mv, b in zip(moves, cuts[1:])) + ".",
               sub="change_in_tandem", first=2 if d == "easy" else 3, tags=["rate-of-change", "graph"], stim=figure_of(fig), est=60 if d == "easy" else 90)


@labeled("rate_at_a_point")
def rp_point(rng, d):
    """[1.2.A] The rate of change at a point, from average rates over small intervals around it."""
    c3, c2, c1, c0 = nz(rng, -2, 2), rng.randint(-4, 4), rng.randint(-6, 6), rng.randint(-9, 20)
    f = lambda x: c3 * x ** 3 + c2 * x * x + c1 * x + c0
    a = rng.randint(1, 5)
    if d == "easy":
        xs = [a - 1, a - F(1, 10), F(a), a + F(1, 10), a + 1]
        ys = [f(x) for x in xs]
        val, wide = (ys[3] - ys[1]) / F(1, 5), F(ys[4] - ys[0], 2)
        need(abs(val - wide) >= F(9, 10), max(abs(y) for y in ys) < 300, ys[2] != val)
        show = lambda v: f"{float(v):.3f}".rstrip("0").rstrip(".").replace("-", "−")
        return number(rng, f"The table gives values of a function f. Which is the best estimate of the rate of change of f at x = {a}?", val,
                      [(wide, f"That is the average rate from x = {a - 1} to x = {a + 1}. A smaller interval around {a} describes the point better."), (ys[3] - ys[1], "That is the change in f over the small interval. Divide it by the change in x, 0.2."), (ys[2], f"That is the value f({a}), not a rate."), (-val, "Subtract the earlier output from the later one."), (ys[4] - ys[2], f"That is the change from x = {a} to x = {a + 1}, a wide interval."), (val * 2, "The small interval is 0.2 wide, not 0.1."), (ys[2] - ys[0], f"That is the change from x = {a - 1} to x = {a}, a wide interval.")],
                      f"Take the smallest interval around {a}, from {dec(float(xs[1]))} to {dec(float(xs[3]))}: ({show(ys[3])} − {bracket_text(show(ys[1]))})/0.2 = {show(val)}.", sub="rate_at_a_point", tags=["rate-of-change", "table"], est=90, fmt=show,
                      stim=table("Values of f", ["x", "f(x)"], [[dec(float(x)), show(y)] for x, y in zip(xs, ys)]))
    if d == "medium":
        b = a + rng.randint(2, 4)
        lo, hi = [(f(x + F(1, 10)) - f(F(x))) / F(1, 10) for x in (a, b)]
        need(lo * hi != 0, abs(lo) != abs(hi), abs(lo - hi) > 2, max(abs(f(F(b)) + 0), abs(f(F(a)))) < 400)
        show = lambda v: f"{float(v):.3f}".rstrip("0").rstrip(".").replace("-", "−")
        xs = [F(a), a + F(1, 10), F(b), b + F(1, 10)]
        great, small = (a, b) if lo > hi else (b, a)
        rate = {a: lo, b: hi}
        fall = lambda v: "decreasing" if v < 0 else "increasing"
        say = lambda p, q, u, v: f"It is greater at x = {p}: about {show(u)}, compared with about {show(v)} at x = {q}."
        need(rate[small] != -rate[great])
        return ask(rng, f"The table gives values of a function f. How do the rates of change of f at x = {a} and at x = {b} compare?", say(great, small, rate[great], rate[small]),
                   [(say(small, great, rate[small], rate[great]) if abs(rate[small]) > abs(rate[great]) else say(small, great, -rate[small], -rate[great]), "The rates have to be compared with their signs: a negative number is less than a positive one, and −5 is less than −2." if min(lo, hi) < 0 else "Work out both rates and compare them again."),
                    (say(great, small, rate[great] / 10, rate[small] / 10), "Those are the changes in f. Divide them by the change in x, 0.1."), (say(small, great, rate[great], rate[small]), f"The two rates are exchanged: from x = {a} to x = {dec(a + .1)} f changes by {show(lo / 10)}."),
                    (say(great, small, f(F(great)), f(F(small))) if f(F(great)) != f(F(small)) else None, "Those are the values of f, not its rates of change.")],
                   f"Near x = {a}: ({show(f(xs[1]))} − {bracket_text(show(f(xs[0])))})/0.1 = {show(lo)}. Near x = {b}: ({show(f(xs[3]))} − {bracket_text(show(f(xs[2])))})/0.1 = {show(hi)}.", sub="rate_at_a_point", tags=["rate-of-change", "table"], est=120,
                   stim=table("Values of f", ["x", "f(x)"], [[dec(float(x)), show(f(x))] for x in xs]))
    q2 = nz(rng, -4, 4)
    slope = 2 * q2 * a + c1
    fa = q2 * a * a + c1 * a + c0
    need(abs(slope) > 1, abs(slope) < 40, fa != 0)
    hs = [1.0, 0.1, 0.01]
    rates = [slope + q2 * h for h in hs]
    step = rng.choice([0.2, 0.3, 0.5, 0.4])
    ans = round(fa + slope * step, 3)
    fmt = lambda v: f"{v:.3f}".rstrip("0").rstrip(".").replace("-", "−")
    return number(rng, f"For a function f, f({a}) = {m(fa)}. The table gives the average rates of change of f from x = {a} to x = {a} + h. What value of f({dec(a + step)}) does the rate of change at x = {a} predict?", (ans, fmt(ans)),
                  [((round(fa + rates[0] * step, 3), fmt(fa + rates[0] * step)), f"That uses the average rate over a whole unit. The rates approach {m(slope)} as h gets smaller."), ((fa + slope, m(fa + slope)), f"The change in x is {dec(step)}, not 1."), ((round(slope * step, 3), fmt(slope * step)), f"That is the change in f. Add it to f({a})."), ((round(fa - slope * step, 3), fmt(fa - slope * step)), "Check the sign of the rate."),
                   ((round(fa + step, 3), fmt(fa + step)), "Multiply the change in x by the rate."), ((round(fa * (1 + step), 3), fmt(fa * (1 + step))), "The rate of change multiplies the change in x, not the value of f."), ((round(fa + 2 * slope * step, 3), fmt(fa + 2 * slope * step)), f"The change in x is {dec(step)}: count the rate once.")],
                  f"As h gets smaller the average rates come close to {m(slope)}, which estimates the rate of change at x = {a}. From x = {a} to x = {dec(a + step)} it predicts a change of {bracket(slope) if slope < 0 else slope}·{dec(step)} = {fmt(slope * step)}, so f({dec(a + step)}) ≈ {fmt(ans)}.",
                  sub="rate_at_a_point", tags=["rate-of-change", "table"], est=130, stim=table(f"Average rates of change from x = {a} to x = {a} + h", ["h", "Average rate"], [[dec(h), fmt(r)] for h, r in zip(hs, rates)]))


def bracket_text(s):
    return f"({s})" if s.startswith("−") else s


@labeled("rates_of_quadratics")
def rq_rates(rng, d):
    """[1.3.A.2, 1.3.B.2] Over equal steps the average rates of a quadratic function are linear."""
    a, b = nz(rng, -4, 5), rng.randint(-7, 8)
    h = rng.choice([1, 1, 2])
    x0 = rng.randint(-2, 3) * h
    rate = lambda k: a * (2 * x0 + (2 * k + 1) * h) + b               # over [x0 + kh, x0 + (k + 1)h]
    rs = [rate(k) for k in range(5)]
    span = lambda k: f"{m(x0 + k * h)} to {m(x0 + (k + 1) * h)}"
    step = 2 * a * h
    if d == "easy":
        lin = rng.random() < 0.35
        shown = [b or 3] * 4 if lin else rs[:4]
        need(lin or 0 not in shown)
        right = "Linear" if lin else "Quadratic"
        return ask(rng, "The table gives the average rates of change of a function f over intervals of equal length. Which type of function fits this pattern?", right,
                   [("Quadratic", "The rates of a quadratic function change by equal steps. These do not change at all.") if lin else ("Linear", "A linear function has the same average rate on every interval."),
                    ("Cubic", "The rates of a cubic function change by steps that are not equal." if not lin else "The rates of a cubic function are not constant."), ("Exponential", "The rates of an exponential function are multiplied by the same factor from one interval to the next. These are " + ("equal." if lin else "not.")), ("Logarithmic", "The rates of a logarithmic function get closer and closer to 0.")],
                   f"The rates {'are all the same' if lin else f'change by {m(step)} from each interval to the next, a constant amount'}. That is what a {right.lower()} function does.", sub="rates_of_quadratics", tags=["rate-of-change", "table"], est=60,
                   stim=table("Average rates of change of f", ["From x =", "Rate"], [[span(k), m(v)] for k, v in enumerate(shown)]))
    if d == "medium":
        k = rng.choice([3, 4])
        ans = rate(k)
        need(ans != 0)
        return number(rng, f"For a quadratic function f, the average rate of change from x = {span(0)} is {m(rs[0])}, and from x = {span(1)} it is {m(rs[1])}. What is the average rate of change from x = {span(k)}?", ans,
                      [(rs[1], "The average rate of a quadratic function is not constant. It changes by the same amount from interval to interval."), (rate(k - 1), f"That is the rate from x = {span(k - 1)}."), (rate(k + 1), f"That is the rate from x = {span(k + 1)}."), (step, "That is how much the rate changes from each interval to the next."), (rs[0] + rs[1], "The two rates are not added."), (rs[0] - k * step, "Check whether the rates go up or down."), (F(rs[1] ** 2, rs[0]) if rs[0] else None, "The rates change by equal amounts, not by equal factors.")],
                      f"From one interval to the next the rate changes by {m(rs[1])} − {bracket(rs[0])} = {m(step)}. From the first interval to x = {span(k)} there are {k} such steps: {m(rs[0])} + {k}·{bracket(step)} = {m(ans)}.", sub="rates_of_quadratics", tags=["rate-of-change"], est=90)
    c = rng.randint(-9, 12)
    n = rng.choice([3, 4])
    rs = [a * (2 * k + 1) + b for k in range(n)]
    ans = a * n * n + b * n + c
    need(c, abs(ans) < 200, rs[0] != 0)
    tell = f"r = {joined(m(rs[0]), term(2 * a, 'k'))}"
    return number(rng, f"For a function f, f(0) = {m(c)}. For k = 0, 1, 2, … the average rate of change of f from x = k to x = k + 1 is {tell}. What is f({n})?", ans,
                  [(c + n * rs[0], f"That uses the first rate, {m(rs[0])}, for every step. The rate changes with k."), (c + a * 2 * n + rs[0], f"That adds only the rate for k = {n} to f(0)."), (ans - c, f"That is the change from x = 0 to x = {n}. Add f(0)."), (ans + a * (2 * n + 1) + b, f"That is f({n + 1}): the rate for k = {n} belongs to the step after x = {n}."), (ans - rs[-1], f"That is f({n - 1})."), (c + sum(rs[1:]), "The rate for k = 0 counts too."), (c + rs[-1] * n, f"That uses the last rate, {m(rs[-1])}, for every step.")],
                  f"Each step has the length 1, so the rate is the change in f. The changes for k = 0 to {n - 1} are {listed(rs)}, which add to {m(ans - c)}. So f({n}) = {m(c)} + {bracket(ans - c)} = {m(ans)}.", sub="rates_of_quadratics", tags=["rate-of-change"], est=130)


@labeled("inverse_proportion")
def mo_inverse(rng, d):
    """[1.14.B] Quantities that are inversely proportional, also to a square: rational models."""
    if d == "easy":
        what = rng.choice([("The time a job takes is inversely proportional to the number of people working on it.", "people", "hours", (2, 12)), ("The time a trip takes is inversely proportional to the average speed.", "miles per hour", "hours", (20, 75)),
                           ("At a fixed temperature the volume of a trapped gas is inversely proportional to its pressure.", "atmospheres", "liters", (1, 12)), ("The width of a rectangle with a fixed area is inversely proportional to its length.", "inches long", "inches wide", (3, 30))])
        text_, u, v, (lo, hi) = what
        x1, x2 = rng.sample(range(lo, hi + 1), 2)
        k = x1 * x2 // math.gcd(x1, x2) * rng.choice([1, 2])
        y1, y2 = F(k, x1), F(k, x2)
        most = {"people": 40, "miles per hour": 12}.get(u, 60)
        direct = F(x2, x1) * y1
        need(y1 != x1, y2 != y1, y1 <= most, y2 <= most, y1 > 1 and y2 > 1, k <= 1500, direct.denominator in (1, 2, 4, 5))
        head = {"people": (f"With {x1} people it takes {y1} hours.", f"How many hours does it take with {x2} people?"), "miles per hour": (f"At {x1} miles per hour it takes {y1} hours.", f"How many hours does it take at {x2} miles per hour?"),
                "atmospheres": (f"At {count(x1, 'atmospheres')} the volume is {y1} liters.", f"What is the volume, in liters, at {count(x2, 'atmospheres')}?"), "inches long": (f"When it is {x1} inches long it is {y1} inches wide.", f"How many inches wide is it when it is {x2} inches long?")}[u]
        return number(rng, f"{text_} {head[0]} {head[1]}", y2,
                      [(F(x2, x1) * y1, "That is direct proportion. Here the product of the two quantities stays the same."), (y1 - (x2 - x1) if y1 > x2 - x1 else None, "The product stays the same, not the sum."), (k, "That is the constant product. Divide it by the new number."), (y1 / 2 if x2 > x1 else 2 * y1, "Halving goes with doubling, but here the factor is different.") if y2 not in (y1 / 2, 2 * y1) else (y1, "The value changes."), (abs(x2 - x1), "That is the difference of the two inputs."), (F(k, x1 + x2), "Divide by the new number only.")],
                      f"The product is constant: {x1}·{n_(y1)} = {k}. So the answer is {k}/{x2} = {n_(y2)}.", sub="inverse_proportion", tags=["models", "rational"], est=70)
    if d == "medium":
        name, far = rng.choice([("The intensity of light from a small lamp", "the distance from it"), ("The sound intensity of a small siren", "the distance from it"), ("The gravitational force between two spacecraft", "the distance between them"), ("The electric force between two small charges", "the distance between them")])
        p, q = rng.choice([(2, 1), (3, 1), (4, 1), (5, 1), (1, 2), (1, 3), (1, 4), (3, 2), (2, 3)])
        r = F(p, q)
        by = {F(2): "doubled", F(3): "tripled", F(1, 2): "halved"}.get(r, f"multiplied by {m(r)}")
        return ask(rng, f"{name} is inversely proportional to the square of {far}. If {far.split(' from')[0].split(' between')[0]} is {by}, by what factor is the {'force' if 'force' in name else 'intensity'} multiplied?", m(1 / r ** 2),
                   [(m(1 / r), "That would be so if it were inversely proportional to the distance itself, not to its square."), (m(r ** 2), "Inversely: a greater distance makes it smaller, and a smaller distance makes it greater."), (m(r), "That is the factor of the distance."), (m(1 / (2 * r)), "Square the factor. Do not double it."), (m(2 / r), "Square the factor. Do not double it.")],
                   f"With I = k/d², replacing d by {f'{p}d' if q == 1 else f'({m(r)})d'} gives k/({m(r ** 2)}·d²), which is {m(1 / r ** 2)} times as much.", sub="inverse_proportion", first=2, tags=["models", "rational"], est=80)
    fixed, each = rng.choice([(300, 12), (450, 15), (600, 10), (240, 8), (900, 20), (360, 6), (1200, 25), (500, 14)])
    thing = rng.choice([("A club prints T-shirts", "shirt"), ("A class orders yearbooks", "book"), ("A band presses records", "record")])
    n1 = rng.choice([v for v in (10, 12, 15, 20, 25, 30, 40, 50, 60) if fixed % v == 0])
    n2 = rng.choice([v for v in (20, 25, 30, 40, 50, 60, 75, 100, 150) if fixed % v == 0 and v > n1] or [0])
    need(n2)
    A = lambda n: each + F(fixed, n)
    ans = A(n1) - A(n2)
    return number(rng, f"{thing[0]}. There is a fixed charge of ${fixed} for the order, and each {thing[1]} costs ${each} more. The average cost per {thing[1]} for an order of n is A(n) = ({fixed} + {each}n)/n dollars. By how many dollars does the average cost fall when the order grows from {n1} to {n2}?", ans,
                  [(A(n2), f"That is A({n2}), the average cost for the larger order."), (A(n1), f"That is A({n1}), the average cost for the smaller order."), (F(fixed, n2), f"That is the fixed charge shared by {n2}. Compare it with the share for {n1}."), (F(fixed, n1), f"That is the fixed charge shared by {n1}. Part of it remains in the larger order."), (F(fixed, n2 - n1), "The average costs are subtracted, not the numbers of items."), (each, f"The ${each} for each {thing[1]} is the same in both orders.")],
                  f"A(n) = {each} + {fixed}/n. The {each} does not change, and {fixed}/{n1} − {fixed}/{n2} = {n_(F(fixed, n1))} − {n_(F(fixed, n2))} = {n_(ans)}.", sub="inverse_proportion", tags=["models", "rational"], est=120)


@labeled("piecewise_models")
def mo_piecewise(rng, d):
    """[1.13.A.7, 1.14.A.4] One rule up to a limit and another beyond it."""
    if d == "easy":
        c = rng.randint(1, 6)
        a1, b1, a2, b2 = nz(rng, -4, 5), rng.randint(-6, 8), nz(rng, -4, 5), rng.randint(-6, 8)
        x = rng.choice([c, c, c + rng.randint(1, 3), c - rng.randint(1, 3)])
        lo_in = rng.random() < 0.5                                    # which piece holds the point of change itself
        first = x < c or (x == c and lo_in)
        p1, p2 = a1 * x + b1, a2 * x + b2
        need(p1 != p2, a1 != a2)
        ans, other = (p1, p2) if first else (p2, p1)
        r1, r2 = ("≤", ">") if lo_in else ("<", "≥")
        need(ans != x)
        return number(rng, f"A function is defined by f(x) = {poly([a1, b1])} for x {r1} {c} and f(x) = {poly([a2, b2])} for x {r2} {c}. What is f({m(x)})?", ans,
                      [(other, f"x = {m(x)} {'is where the rule changes, and it ' if x == c else ''}belongs to the {'first' if first else 'second'} rule."), (p1 + p2, "Only one of the two rules applies to each x."), (F(p1 + p2, 2), "Only one of the two rules applies to each x."), (c, f"That is the x at which the rule changes."), (a1 if first else a2, "That is the slope of the rule, not its value."), (-ans, "Check the signs."), (ans + (a1 if first else a2), f"That is the value one step further along the rule.")],
                      f"{m(x)} {'satisfies' } x {r1 if first else r2} {c}, so f({m(x)}) = {poly([a1, b1] if first else [a2, b2]).replace('x', f'({m(x)})')} = {m(ans)}.", sub="piecewise_models", tags=["piecewise", "evaluate"], est=60)
    if d == "medium":
        kind = rng.choice(["data", "park", "pay"])
        if kind == "data":
            base, lim, over = rng.choice([20, 25, 30, 35]), rng.choice([5, 8, 10, 12]), rng.choice([2, 3, 4])
            q, stem = "x", f"A phone plan costs ${base} a month and includes {lim} gigabytes. Each gigabyte beyond {lim} costs ${over}. Which rule gives the monthly cost C(x), in dollars, for x gigabytes when x > {lim}?"
            right, wrong = f"C(x) = {base} + {over}(x − {lim})", [(f"C(x) = {base} + {over}x", f"The first {lim} gigabytes are included. Only x − {lim} of them cost extra."), (f"C(x) = {over}(x − {lim})", f"The ${base} is still charged."), (f"C(x) = {base}(x − {lim}) + {over}", f"The {over} dollars are for each extra gigabyte, and the {base} are charged once."), (f"C(x) = {base} + {over}({lim} − x)", f"For x > {lim} the extra amount is x − {lim}.")]
            why = f"The first {lim} gigabytes cost ${base}. The rest, x − {lim} gigabytes, cost ${over} each."
        elif kind == "park":
            r1, lim, r2 = rng.choice([4, 5, 6]), rng.choice([2, 3, 4]), rng.choice([2, 3])
            need(r1 > r2, r1 != r2 * lim)
            stem = f"A garage charges ${r1} an hour for the first {lim} hours and ${r2} for each hour after that. Which rule gives the cost C(t), in dollars, of t hours when t > {lim}?"
            right, wrong = f"C(t) = {r1 * lim} + {r2}(t − {lim})", [(f"C(t) = {r1 * lim} + {r2}t", f"The first {lim} hours are paid for already. Only t − {lim} hours cost ${r2}."), (f"C(t) = {r1}t + {r2}(t − {lim})", f"That charges ${r1} for all t hours and then more."), (f"C(t) = {r2}t", f"The first {lim} hours cost ${r1} each, not ${r2}."), (f"C(t) = {r1} + {r2}(t − {lim})", f"The ${r1} are for each of the first {lim} hours: {r1}·{lim} = {r1 * lim}.")]
            why = f"The first {lim} hours cost {r1}·{lim} = {r1 * lim} dollars, and the other t − {lim} hours cost ${r2} each."
        else:
            w, lim = rng.choice([14, 16, 18, 20, 24]), 40
            w2 = w * 3 // 2
            stem = f"A worker earns ${w} an hour for the first {lim} hours of a week and ${w2} for each hour beyond {lim}. Which rule gives the pay P(h), in dollars, for h hours when h > {lim}?"
            right, wrong = f"P(h) = {w * lim} + {w2}(h − {lim})", [(f"P(h) = {w2}h", f"Only the hours beyond {lim} are paid at ${w2}."), (f"P(h) = {w}h + {w2}(h − {lim})", f"The hours beyond {lim} would be paid twice."), (f"P(h) = {w * lim} + {w2}h", f"The first {lim} hours are paid already. Only h − {lim} hours are paid at ${w2}."), (f"P(h) = {w} + {w2}(h − {lim})", f"The first {lim} hours bring {lim}·{w} = {w * lim} dollars, not {w}.")]
            why = f"The first {lim} hours bring {lim}·{w} = {w * lim} dollars, and the other h − {lim} hours ${w2} each."
        return ask(rng, stem, right, wrong, why, sub="piecewise_models", first=1, tags=["piecewise", "models"], est=80)
    c = rng.randint(2, 6)
    a, k2 = rng.choice([1, 2, 3, -1]), nz(rng, -5, 6)
    q0 = rng.randint(-5, 9)
    at_c = a * c * c + q0
    b2 = at_c - k2 * c                                              # f(x) = ax² + q0 for x ≤ c and k2·x + b for x > c, joined at c
    far = c + rng.randint(2, 4)
    need(b2, q0, abs(at_c) < 80, k2 * far + b2 != at_c)
    ans = k2 * far + b2
    return number(rng, f"A function f is defined by f(x) = {poly([a, 0, q0])} for x ≤ {c} and f(x) = {coef(k2, 'x')} + b for x > {c}, where b is a constant. The two rules give the same value at x = {c}, so the graph has no break. What is f({far})?", ans,
                  [(a * far * far + q0, f"{far} is greater than {c}, so the second rule applies."), (b2, "That is b."), (at_c, f"That is f({c})."), (k2 * far, "The constant b is missing."), (at_c + k2, f"From x = {c} to x = {far} there are {far - c} steps, each changing f by {m(k2)}."), (k2 * far + q0, f"b is not {m(q0)}. It makes the two rules agree at x = {c}."), (k2 * far - b2, "Check the sign of b.")],
                  f"At x = {c} the first rule gives {m(at_c)}, so {m(k2 * c)} + b = {m(at_c)} and b = {m(b2)}. Then f({far}) = {m(k2 * far)} {sg(b2)} = {m(ans)}.", sub="piecewise_models", tags=["piecewise", "models"], est=120)


@labeled("domain_of_a_model")
def mo_domain(rng, d):
    """[1.13.B] The inputs and outputs for which a model makes sense."""
    if d == "easy":
        r = rng.choice([2, 3, 4, 5, 6, 8])
        T = rng.randint(6, 30)
        V = r * T
        thing, unit, t = rng.choice([("The water in a leaking barrel, in gallons,", "V", "hours"), ("The wax left in a burning candle, in grams,", "W", "hours"), ("The money left on a transit card, in dollars,", "M", "rides")])
        x = "n" if t == "rides" else "t"
        meaning = f"after {x} {t}"
        return ask(rng, f"{thing} {meaning} is modeled by {unit}({x}) = {V} − {r}{x}. For which values of {x} does the model make sense?", f"0 ≤ {x} ≤ {T}" + (f", {x} a whole number" if t == "rides" else ""),
                   [(f"0 ≤ {x} ≤ {V}" + (f", {x} a whole number" if t == "rides" else ""), f"{V} is the amount at the start, not the {'number of rides' if t == 'rides' else 'time'} until nothing is left."), (f"{x} ≥ 0" + (f", {x} a whole number" if t == "rides" else ""), f"After {x} = {T} the model gives a negative amount."), (f"All real numbers", "A linear function accepts every number, but the amount cannot be negative and " + ("the number of rides cannot either." if t == "rides" else "the time starts at 0.")), (f"0 ≤ {x} ≤ {r}" + (f", {x} a whole number" if t == "rides" else ""), f"{r} is the amount lost in each {t[:-1]}.")],
                   f"{unit}({x}) ≥ 0 means {r}{x} ≤ {V}, so {x} ≤ {T}. The model starts at {x} = 0.", sub="domain_of_a_model", first=1, tags=["models", "domain"], est=60)
    if d == "medium":
        if rng.random() < 0.5:
            w = rng.choice([8, 10, 12, 14, 16, 18, 20])
            L = w + rng.choice([2, 4, 5, 6, 8, 10])
            return ask(rng, f"A square of side x inches is cut from each corner of a sheet of cardboard {w} inches by {L} inches, and the sides are folded up to make an open box. Its volume is modeled by V(x) = x({w} − 2x)({L} − 2x). For which values of x does the model make sense?", f"0 < x < {w // 2}",
                       [(f"0 < x < {n_(F(L, 2))}", f"Two squares must also fit along the side of {w} inches."), (f"0 < x < {w}", f"Two squares are cut from each side, so 2x must be less than {w}."), ("x > 0", f"For x between {w // 2} and {n_(F(L, 2))} the volume would be negative, and for greater x no box is left at all."), ("All real numbers", "A cubic function accepts every number, but the sides of the box must be positive."), (f"{w // 2} < x < {n_(F(L, 2))}", "There one side is positive and the other negative.")],
                       f"All three sides must be positive: x > 0, {w} − 2x > 0 and {L} − 2x > 0. The second is the strictest: x < {w // 2}.", sub="domain_of_a_model", first=2, tags=["models", "domain", "cubic"], est=100)
        r1, r2 = rng.choice([(1, 5), (1, 4), (1, 3), (2, 5), (2, 6), (1, 6), (1, 2), (2, 7)])
        g = 5
        h0, v0 = g * r1 * r2, g * (r2 - r1)
        return ask(rng, f"A ball is thrown from a roof at time t = 0. Its height above the ground, in meters, after t seconds is modeled by h(t) = {h0} + {v0}t − 5t², until it lands. For which values of t does the model make sense?", f"0 ≤ t ≤ {r2}",
                   [(f"{m(-r1)} ≤ t ≤ {r2}", f"The height is not negative there, but the ball is thrown at t = 0."), (f"0 ≤ t ≤ {h0}", f"{h0} meters is the height at t = 0."), ("t ≥ 0", f"After t = {r2} the model gives heights below the ground."), (f"0 ≤ t ≤ {n_(F(v0, 10))}" if v0 else None, f"That is the time until the ball is at its highest point. It is still in the air.")],
                   f"h(t) = −5(t − {r2})(t + {r1}), so the height is 0 at t = {r2} and at t = {m(-r1)}. The ball is thrown at t = 0 and lands at t = {r2}.", sub="domain_of_a_model", first=2, tags=["models", "domain", "quadratic"], est=100)
    L = rng.choice([24, 32, 40, 48, 56, 60, 64, 80])
    top = L * L // 8
    need(L * L % 8 == 0)
    return ask(rng, f"A rectangular garden lies against a long wall. Its other three sides use {L} feet of fence. If the two sides that touch the wall are x feet long, the area is A(x) = x({L} − 2x) square feet. What are all the values that A can take?", f"0 < A ≤ {top}",
               [(f"0 < A < {L // 2}", f"Those are the values of x, not of the area."), (f"0 < A ≤ {L // 4}", f"The greatest area comes at x = {L // 4}. Put that into A(x)."), (f"0 < A ≤ {L * L // 16}", f"A({L // 4}) is {L // 4}·{L // 2}, not {L // 4}·{L // 4}."), ("All real numbers", "The area of a garden is positive, and it has a greatest value."), (f"A ≤ {top}", "An area cannot be negative or 0 for a garden with positive sides.")],
               f"The sides are positive for 0 < x < {L // 2}. The graph of A is a parabola with zeros 0 and {L // 2}, so the greatest value is at x = {L // 4}: {L // 4}·{L // 2} = {top}.", sub="domain_of_a_model", first=2, tags=["models", "range", "quadratic"], est=130)


# ------------------------------------------------------------------ Unit 1 with a calculator
def poly_text(cs):
    """0.4x³ − 2.1x² + 3x − 6 from decimals, high to low."""
    n = len(cs) - 1
    out = []
    for i, c in enumerate(cs):
        if not c:
            continue
        p = n - i
        x = "" if p == 0 else "x" + (sup(p) if p > 1 else "")
        out.append(("−" if c < 0 else "") + (dec(abs(c)) if abs(c) != 1 or not x else "") + x)
    return joined(*out)


@labeled("extrema_inflection")
def cx_extrema(rng, d):
    """[1.4, 1.5.A] Zeros and extrema of a polynomial that does not factor."""
    # the turning points and the constant are aimed at, then every coefficient is rounded to one decimal place
    a, u, w = rng.choice([1, 2, 3, 4, 5, 6]) / 10 * rng.choice([1, -1]), rng.uniform(-6, 3), rng.uniform(2, 7)
    v = u + w
    flat = lambda x: a * x ** 3 - 1.5 * a * (u + v) * x * x + 3 * a * u * v * x
    cs = [a, round(-1.5 * a * (u + v), 1), round(3 * a * u * v, 1), round(-(flat(u) + rng.uniform(0.2, 0.8) * (flat(v) - flat(u))), 1)]
    p = lambda x: ((cs[0] * x + cs[1]) * x + cs[2]) * x + cs[3]
    q = lambda x: (3 * cs[0] * x + 2 * cs[1]) * x + cs[2]
    need(cs[1], cs[2], cs[3])
    turns = roots(q, -30, 30)
    zeros = roots(p, -60, 60)
    need(len(turns) == 2)
    need(turns[1] - turns[0] > 1.5, abs(p(turns[0]) - p(turns[1])) > 1.5, max(abs(t) for t in turns) < 9)
    up = a > 0
    big, small = (turns[0], turns[1]) if up else (turns[1], turns[0])   # local maximum and minimum
    f = f"p(x) = {poly_text(cs)}"
    if d == "easy":
        need(len(zeros) == 3)
        need(max(abs(z) for z in zeros) < 15, min(b - a_ for a_, b in zip(zeros, zeros[1:])) > 0.5)
        want, name = (zeros[2], "greatest") if rng.random() < 0.5 else (zeros[0], "least")
        rest = [z for z in zeros if z != want]
        return number(rng, f"{LEAD}What is the {name} zero of {f}?", want, [*[(z, f"That is a zero, but not the {name} one.") for z in rest], (big, "There p has a local maximum, not a zero."), (small, "There p has a local minimum, not a zero."), (cs[3], "That is p(0)."), (-want, "Check the sign.")],
                      f"Graph p and find where it meets the x-axis: at x ≈ {', '.join(d3(z) for z in zeros)}. The {name} of these is {d3(want)}.", sub="extrema_inflection", tags=[CALC, "polynomials", "zeros"], est=90, fmt=d3)
    if d == "medium":
        hi = rng.random() < 0.5
        x, other = (big, small) if hi else (small, big)
        kind = "maximum" if hi else "minimum"
        return number(rng, f"{LEAD}What is the local {kind} value of {f}?", p(x), [(x, f"That is where the local {kind} occurs. Its value is p at that x."), (p(other), f"That is the local {'minimum' if hi else 'maximum'} value."), (other, f"That is where the local {'minimum' if hi else 'maximum'} occurs."), (cs[3], "That is p(0)."), (p(round(x)), f"That is p({m(round(x))}). The {kind} is not at a whole number.")],
                      f"The graph has a local {kind} at x ≈ {d3(x)}, where p(x) ≈ {d3(p(x))}.", sub="extrema_inflection", tags=[CALC, "polynomials", "extrema"], est=100, fmt=d3)
    lo, hi = math.floor(turns[0]) - rng.randint(0, 2), math.ceil(turns[1]) + rng.randint(0, 3)
    vals = {lo: p(lo), hi: p(hi), big: p(big), small: p(small)}
    top = rng.random() < 0.5
    best = max(vals, key=vals.get) if top else min(vals, key=vals.get)
    local = big if top else small
    need(len({round(v, 3) for v in vals.values()}) == 4)
    word = "maximum" if top else "minimum"
    end = best in (lo, hi)
    return number(rng, f"{LEAD}What is the global {word} value of {f} on the interval {m(lo)} ≤ x ≤ {m(hi)}?", vals[best],
                  [(vals[local], f"That is the local {word}. The value at x = {m(best)}, the end of the interval, is {'greater' if top else 'less'}.") if end else (vals[lo] if top else vals[hi], "That is the value at one end of the interval."), (best if not end else local, f"That is an input. The question asks for the value of p."), (vals[hi if best == lo else lo], "That is the value at the other end of the interval." if end else "That is the value at one end of the interval."), (vals[small if top else big], f"That is the local {'minimum' if top else 'maximum'}."), (cs[3], "That is p(0)."), (min(vals.values()) if top else max(vals.values()), f"That is the global {'minimum' if top else 'maximum'} value.")],
                  f"Compare the local extrema with the ends: p({d3(big)}) ≈ {d3(vals[big])}, p({d3(small)}) ≈ {d3(vals[small])}, p({m(lo)}) = {d3(vals[lo])} and p({m(hi)}) = {d3(vals[hi])}. The {'greatest' if top else 'least'} is {d3(vals[best])}.",
                  sub="extrema_inflection", tags=[CALC, "polynomials", "extrema"], est=130, fmt=d3)


@labeled("regression")
def cx_regression(rng, d):
    """[1.14.A.3, 1.14.C] A polynomial regression and what it predicts."""
    n = {"easy": 1, "medium": 2, "hard": rng.choice([2, 3])}[d]
    whole = d == "hard"                                               # questions about a data point only: x may count days
    ctx, inp, out = rng.choice({1: [("the weight of the crop, in ounces, of tomato plants that got different amounts of water", "liters of water a week", "weight"), ("the speed of a remote-control car, in feet per second, at different times after the start", "seconds", "speed")],
                                2: [("the height of a jet of water, in inches, at different distances from the nozzle", "feet from the nozzle", "height"), ("the temperature in a greenhouse, in degrees Fahrenheit, at different times in the afternoon", "hours after noon", "temperature")]
                                + [("the number of visitors to a street fair on each day it was open", "the day", ""), ("the number of tickets sold for a play in each week it ran", "the week", "")] * whole,
                                3: [("the number of visitors to a small museum in each week after it opened", "the week", ""), ("the temperature on a mountain, in degrees Fahrenheit, at different times in the afternoon", "hours after noon", "")]}[n])
    ctx = f"The table gives {ctx}."
    inp = f"where x is {inp}" if inp.startswith("the ") else f"where x is the number of {inp}"
    xs = list(range(1, 6 if n < 3 else 7))
    if n == 1:
        base = [rng.randint(12, 40), rng.randint(20, 60) / 10]
        ideal = lambda x: base[0] + base[1] * x
    elif n == 2:
        top, mid, s = rng.randint(50, 90), rng.randint(30, 50) / 10, rng.randint(15, 45) / 10
        ideal = lambda x: top - s * (x - mid) ** 2
    else:
        k3, r = rng.choice([1, 2]) * 0.8 * rng.choice([1, -1]), rng.randint(30, 40) / 10
        mid = rng.randint(40, 70)
        ideal = lambda x: mid + k3 * (x - r) ** 3 - 6 * k3 * (x - r)
    ys = [round(ideal(x) + rng.choice([-1.2, -0.7, 0, 0.6, 1.1])) for x in xs]
    need(min(ys) > 3, len(set(ys)) >= len(ys) - 1)
    c = fit(xs, ys, [lambda x, i=i: x ** i for i in range(n + 1)])
    model = lambda x: sum(v * x ** i for i, v in enumerate(c))
    line = fit(xs, ys, [lambda x: 1, lambda x: x])
    other = lambda x: line[0] + line[1] * x
    sq = fit(xs, ys, [lambda x: 1, lambda x: x, lambda x: x * x])
    square = lambda x: sq[0] + sq[1] * x + sq[2] * x * x
    name = {1: "linear", 2: "quadratic", 3: "cubic"}[n]
    x1 = rng.choice([1.5, 2.5, 3.5, 4.5, 2.4, 3.6]) if d != "easy" else xs[-1] + rng.choice([1, 2])
    pred = model(x1)
    need(pred > 0)
    j = min(range(len(xs)), key=lambda i: abs(xs[i] - x1))
    a, b = sorted(sorted(range(len(xs)), key=lambda i: abs(xs[i] - x1))[:2])
    between = ys[a] + (ys[b] - ys[a]) / (xs[b] - xs[a]) * (x1 - xs[a])
    eq = " + ".join(f"{v:.3f}" + ("x" if i == 1 else f"x{sup(i)}" if i else "") for i, v in reversed(list(enumerate(c)))).replace("+ -", "− ").replace("-", "−")
    st = table("Data", ["x", "y"], [[str(x), str(y)] for x, y in zip(xs, ys)])
    if d == "hard":                                                   # the residual
        i = rng.randrange(1, len(xs) - 1)
        res = ys[i] - model(xs[i])
        need(abs(res) > 0.08)
        return number(rng, f"{LEAD}{ctx} A {name} regression y = f(x) is used to model the data, {inp}. What is the residual for the data point at x = {xs[i]}?", res,
                      [(-res, "A residual is the actual value minus the predicted value, in that order."), (model(xs[i]), "That is the value the model predicts. Subtract it from the actual value."), (ys[i] - other(xs[i]), f"That is the residual of a linear regression, not of a {name} one."), (ys[i] - square(xs[i]) if n == 3 else ys[i] - model(xs[i] + 0.5), "That is the residual of a quadratic regression, not of a cubic one." if n == 3 else "Use the model at the x of the data point."), (ys[i + 1] - model(xs[i + 1]), f"That is the residual at x = {xs[i + 1]}."), (ys[i - 1] - model(xs[i - 1]), f"That is the residual at x = {xs[i - 1]}.")],
                      f"The regression gives y ≈ {eq}. At x = {xs[i]} it predicts {d3(model(xs[i]))}, and the actual value is {ys[i]}: {ys[i]} − {d3(model(xs[i]))} = {d3(res)}.", sub="regression", tags=[CALC, "models", "regression"], est=140, fmt=d3, stim=st)
    return number(rng, f"{LEAD}{ctx} A {name} regression y = f(x) is used to model the data, {inp}. What {out} does the model predict for x = {dec(x1)}?", pred,
                  [(other(x1), "That is what a linear regression predicts, not a quadratic one.") if n > 1 else (ys[-1] + (ys[-1] - ys[-2]) * (x1 - xs[-1]), "That goes on from the last two points only. A regression uses all the points."), (between, "That is on the line between the two neighboring points. The regression uses all the points.") if n > 1 else (ys[0] + (ys[-1] - ys[0]) / (xs[-1] - xs[0]) * (x1 - xs[0]), "That uses the line through the first and the last point only."), (float(ys[j]), f"That is the value in the table for x = {xs[j]}."), (model(xs[j]) if n > 1 else model(x1 + 1), f"That is the model's value at x = {xs[j] if n > 1 else x1 + 1}."), (model(x1 - 1), f"That is the model's value at x = {dec(x1 - 1)}."), (model(x1 + 1), f"That is the model's value at x = {dec(x1 + 1)}."), (float(max(ys)), "That is the greatest value in the table."), (sum(ys) / len(ys), "That is the mean of the values in the table.")],
                  f"The regression gives y ≈ {eq}. With the unrounded equation, x = {dec(x1)} gives {d3(pred)}.", sub="regression", tags=[CALC, "models", "regression"], est=120, fmt=d3, stim=st)


# =========================================================================== Unit 2
def _pieces(rng, xs, lo, hi):
    """Heights at xs for a graph of straight pieces, no two neighbors equal."""
    ys = [rng.randint(lo, hi)]
    while len(ys) < len(xs):
        ys.append(rng.choice([v for v in range(lo, hi + 1) if v != ys[-1]]))
    return ys


@labeled("composition")
def cp_graph(rng, d):
    """[2.7.A.2, 2.7.B.3] A composition read from two graphs."""
    xs = [-4, -2, 0, 2, 4]
    fy, gy = _pieces(rng, xs, -4, 4), _pieces(rng, xs, -4, 4)

    def at(ys, x):
        for (a, u), (b, v) in zip(zip(xs, ys), zip(xs[1:], ys[1:])):
            if a <= x <= b:
                return u + F(v - u, b - a) * (x - a)
    f, g = (lambda x: at(fy, x)), (lambda x: at(gy, x))
    need(sum(abs(p - q) for p, q in zip(fy, gy)) > 6)
    xr, yr = axes(-4, 4), axes(-4, 4)
    pts = lambda ys: ", ".join(f"({x}, {y})" for x, y in zip(xs, ys))
    fig = G.graph("Graphs of f and g", "x", "y", xr, yr, lines=[G.line("f", list(zip(xs, fy)), color="accent"), G.line("g", list(zip(xs, gy)), dashed=True, color="ink")], legend=True,
                  alt=plain(f"Graph f joins {pts(fy)}; graph g, dashed, joins {pts(gy)}, each with straight segments. " + axis_words(xr, yr)))
    intro = "The graphs of the functions f and g are shown. "
    whole = [x for x in range(-4, 5) if f(x).denominator == 1 and g(x).denominator == 1]
    if d == "hard":
        x = rng.choice(whole)
        c = f(g(x))
        # f(g(x)) is linear between the corners of g and the places where g reaches a corner of f
        cuts = sorted({F(t) for t in xs} | {a + F(t - u, v - u) * (b - a) for a, b, u, v in zip(xs, xs[1:], gy, gy[1:]) if u != v for t in xs if min(u, v) <= t <= max(u, v)})
        ends = [(p, q, f(g(p)) - c, f(g(q)) - c) for p, q in zip(cuts, cuts[1:])]
        need(all(u or v for _, _, u, v in ends))
        need({p + (q - p) * u / (u - v) for p, q, u, v in ends if u * v <= 0} == {x}, c.denominator == 1)
        opts = [(t, f"g({m(t)}) = {n_(g(t))}, and f({n_(g(t))}) = {n_(f(g(t)))}, not {n_(c)}.") for t in range(-4, 5) if t != x]
        rng.shuffle(opts)
        opts.sort(key=lambda o: f(o[0]) != c and o[0] != g(x))
        return number(rng, f"{intro}For what value of x is f(g(x)) = {n_(c)}?", x, opts, f"g({m(x)}) = {n_(g(x))} and f({n_(g(x))}) = {n_(c)}. For every other x, g(x) is a number that f does not send to {n_(c)}.", sub="composition", tags=["composition", "graph"], est=130, stim=figure_of(fig))
    x = rng.choice(whole)
    if d == "easy":
        inner, outer, i, o = g, f, "g", "f"
    else:
        inner, outer, i, o = rng.choice([(f, f, "f", "f"), (g, g, "g", "g"), (f, g, "f", "g")])
    y = inner(x)
    ans = outer(y)
    need(ans.denominator == 1, y != x, ans not in (y,))
    back = inner(outer(x))
    return number(rng, f"{intro}What is {o}({i}({m(x)}))?", ans,
                  [(y, f"That is {i}({m(x)}). Now find {o} at that input."), (back if back.denominator == 1 and i != o else None, f"That is {i}({o}({m(x)})). The inside function comes first."), (outer(x) if i != o else y * y if abs(y) < 4 else None, f"That is {o}({m(x)}). The input of {o} is {i}({m(x)})." if i != o else "The function is applied twice. Its value is not squared."), (outer(x) + y if i != o else 2 * y, "The two functions are not added." if i != o else "The function is applied twice. Its value is not doubled."), (g(y) if o == "f" else f(y), f"That uses the graph of {'g' if o == 'f' else 'f'} for the outside function."), (outer(-y), f"That is {o}({n_(-y)})."), *[(ans + k, f"Read {o}({n_(y)}) from the graph again.") for k in (1, -1, 2, -2)]],
                  f"The graph of {i} gives {i}({m(x)}) = {n_(y)}. The graph of {o} gives {o}({n_(y)}) = {n_(ans)}.", sub="composition", tags=["composition", "graph"], est=70 if d == "easy" else 90, stim=figure_of(fig))


@labeled("decomposition")
def cp_decompose(rng, d):
    """[2.7.C] A function taken apart: which function is inside and which outside."""
    a, b, c = rng.randint(2, 6), nz(rng, -7, 7), nz(rng, -7, 7)
    line = poly([a, b])
    pair = lambda f, g: f"f(x) = {f} and g(x) = {g}"
    if d == "easy":
        kind = rng.choice(["sqrt", "power", "exp", "recip"])
        n = rng.choice([3, 4, 5])
        base = rng.choice([2, 3, 5])
        h, f, g, other = {"sqrt": (f"√({line})", "√x", line, f"{a}√x {sg(b)}"), "power": (f"({line}){sup(n)}", f"x{sup(n)}", line, f"{a}x{sup(n)} {sg(b)}"), "exp": (f"{base}^({line})", f"{base}ˣ", line, f"{a}·{base}ˣ {sg(b)}"), "recip": (f"1/({line})", "1/x", line, f"{a}/x {sg(b)}")}[kind]
        return ask(rng, f"Let h(x) = {h}. For which functions f and g is h(x) = f(g(x))?", pair(f, g),
                   [(pair(g, f), f"This order gives f(g(x)) = {other}."), (pair(f, f"{a}x"), f"The {sg(b)} is part of the inside function."), (pair(h, h), "Then the whole rule is applied twice."), (pair(f"x {sg(b)}", {"sqrt": f"√({a}x)", "power": f"({a}x){sup(n)}", "exp": f"{base}^({a}x)", "recip": f"1/({a}x)"}[kind]), f"Here {b if b > 0 else -b} is {'added' if b > 0 else 'subtracted'} at the end. In h it is part of the inside.")],
                   f"The last step in finding h(x) is the {'square root' if kind == 'sqrt' else 'power' if kind == 'power' else f'power of {base}' if kind == 'exp' else 'reciprocal'}, so that is f. What it is applied to, {line}, is g(x).", sub="decomposition", first=1, tags=["composition"], est=70)
    if d == "medium":
        h_, k = nz(rng, -6, 6), nz(rng, -7, 7)
        s = rng.choice([2, 3, 4, F(1, 2)])
        S = f"{s}" if s != F(1, 2) else "(1/2)"
        inside = rng.random() < 0.5
        if inside:
            return ask(rng, f"The graph of y = f(x) is translated {count(abs(h_), 'units')} to the {'right' if h_ > 0 else 'left'}. With which function g is the new graph the graph of y = f(g(x))?", f"g(x) = x {sg(-h_)}",
                       [(f"g(x) = x {sg(h_)}", f"That moves the graph to the {'left' if h_ > 0 else 'right'}: f gets the input 0 at x = {m(-h_)}."), (f"g(x) = {m(-h_) if -h_ != 1 else ''}x" if h_ not in (-1, 1) else "g(x) = −x", "A factor stretches or reflects the graph. It does not move it sideways."), (f"g(x) = x/{abs(h_)}" if abs(h_) > 1 else "g(x) = 2x", "A factor inside stretches or squeezes the graph horizontally."), ("g(x) = x", "Composed with the identity function, f stays as it is.")],
                       f"At x = {m(h_)} the new graph shows what f does at 0, so g({m(h_)}) = 0 and g(x) = x {sg(-h_)}. A translation is a composition with a function of the form x + k.", sub="decomposition", first=1, tags=["composition", "transformations"], est=80)
        return ask(rng, f"The graph of y = f(x) is dilated vertically by a factor of {S.strip('()')} and then translated {count(abs(k), 'units')} {'up' if k > 0 else 'down'}. With which function g is the new graph the graph of y = g(f(x))?", f"g(x) = {S}x {sg(k)}",
                   [(f"g(x) = {S}(x {sg(k)})", "That translates first and then stretches."), (f"g(x) = {S}x {sg(-k)}", f"That moves the graph {'down' if k > 0 else 'up'}."), (f"g(x) = {joined(m(k) + 'x' if abs(k) != 1 else 'x' if k > 0 else '−x', str(s) if s != F(1, 2) else '1/2')}", "The two numbers have changed places."), (f"g(x) = x {sg(k)}", f"The factor {S.strip('()')} is missing.")],
                   f"The output f(x) is multiplied by {S.strip('()')} and then {m(k)} is added: {S}f(x) {sg(k)}. That is g(f(x)) with g(x) = {S}x {sg(k)}.", sub="decomposition", first=1, tags=["composition", "transformations"], est=90)
    p, q = rng.choice([(2, 3), (3, 2), (2, 5), (5, 2), (3, 4), (4, 3)])
    r = nz(rng, -6, 9)
    x0 = rng.randint(1, 3)
    # h = f∘g with g(x) = px + r and f unknown; h given as a formula in x: h(x) = (px + r)² + q(px + r)
    B, C = 2 * p * r + q * p, r * r + q * r
    need(B, C)
    u = lambda sgn: f"x² {sg(sgn * q)}x".replace("1x", "x")
    qx = lambda c_: "x² " + ("+ " if c_ > 0 else "− ") + coef(abs(c_), "x")
    return ask(rng, f"Let g(x) = {poly([p, r])} and h(x) = {poly([p * p, B, C])}. For which function f is h(x) = f(g(x))?", f"f(x) = {qx(q)}",
               [(f"f(x) = {qx(q * p)}", f"The {q * p} of the x-term already contains the {p} of g(x)."), (f"f(x) = {qx(-q)}", f"With this f the x-term of f(g(x)) is {m(2 * p * r - q * p)}x."), (f"f(x) = {poly([1, q, C])}", f"The constant {m(C)} comes from g already: f(g(0)) = f({m(r)}) = {m(C)}."), (f"f(x) = {poly([p, q])}", "f must have a square in it, because h has one."), (f"f(x) = {qx(B)}", f"The {m(B)} of h holds the x-terms of the square as well.")],
               f"(g(x))² = {poly([p * p, 2 * p * r, r * r])}. What is left of h(x) is {poly([q * p, q * r])} = {q}({poly([p, r])}) = {q}·g(x). So h(x) = (g(x))² + {q}·g(x).", sub="decomposition", first=1, tags=["composition"], est=140)


@labeled("invertible_domain")
def iv_restrict(rng, d):
    """[2.8.A, 2.8.B] A parabola has an inverse only on one side of its vertex."""
    h, k = nz(rng, -7, 7), nz(rng, -8, 9)
    f = f"f(x) = {factor(-h)}² {sg(k)}"
    if d == "easy":
        right_side = rng.random() < 0.5
        good = f"x ≥ {m(h)}" if right_side else f"x ≤ {m(h)}"
        a, b = sorted(rng.sample(range(1, 6), 2))
        return ask(rng, f"On which of these domains does the function {f} have an inverse function?", good,
                   [(f"{m(h - a)} ≤ x ≤ {m(h + b)}", f"The vertex, x = {m(h)}, is inside this interval. Points on both sides of it have the same output."), ("All real numbers", f"f({m(h - 1)}) and f({m(h + 1)}) are equal, so an output does not lead back to one input."), (f"x ≥ {m(h - a)}" if right_side else f"x ≤ {m(h + a)}", f"The vertex, x = {m(h)}, is inside this domain. Near it, two inputs have the same output."), (f"{m(h - b)} ≤ x ≤ {m(h + a)}", f"The vertex, x = {m(h)}, is inside this interval.")],
                   f"The vertex is at x = {m(h)}. On one side of it the function only {'increases' if right_side else 'decreases'}, so no output comes twice.", sub="invertible_domain", first=1, tags=["inverse", "domain"], est=60)
    right_side = rng.random() < 0.6
    dom = f"x ≥ {m(h)}" if right_side else f"x ≤ {m(h)}"
    s, t = ("+", "−") if right_side else ("−", "+")
    if d == "medium":
        inv = lambda sgn, inner, out: f"f⁻¹(x) = {m(out)} {sgn} √(x {sg(inner)})"
        return ask(rng, f"The function {f} is defined for {dom}. Which is its inverse function?", inv(s, -k, h),
                   [(inv(t, -k, h), f"Its outputs are {'at most' if right_side else 'at least'} {m(h)}, but the inputs of f are {'at least' if right_side else 'at most'} {m(h)}."), (inv(s, k, h), f"To undo {sg(k)}, {'subtract' if k > 0 else 'add'} {abs(k)} before you take the root."), (inv(s, -k, -h), f"The root gives x {sg(-h)}, so {'add' if h > 0 else 'subtract'} {abs(h)}."), (inv(s, -h, k), "The two numbers have changed places."), (f"f⁻¹(x) = {m(h)} {s} √x {sg(-k)}", f"The {sg(-k)} belongs under the root, with x.")],
                   f"From y = {factor(-h)}² {sg(k)}: x {sg(-h)} = {'' if right_side else '−'}√(y {sg(-k)}), because x {'≥' if right_side else '≤'} {m(h)}. So x = {m(h)} {s} √(y {sg(-k)}).", sub="invertible_domain", first=1, tags=["inverse", "domain"], est=100)
    a = rng.choice([1, 2, 3, 4, 5])
    x0 = h + a if right_side else h - a
    y0 = a * a + k
    need(x0 != y0, y0)
    if rng.random() < 0.5:
        return number(rng, f"The function {f} is defined for {dom}. What is f⁻¹({m(y0)})?", x0,
                      [(2 * h - x0, f"f would send this number to {m(y0)} too, but it is not in the domain {dom}."), ((y0 - h) ** 2 + k, f"That is f({m(y0)}). f⁻¹ asks for the input."), (a, f"That is the square root. {'Add' if h > 0 else 'Subtract'} {abs(h)}."), (a * a + h, "Take the square root first."), (-x0, "Check the signs when you solve for x."), (x0 + 1, f"f({m(x0 + 1)}) = {m((x0 + 1 - h) ** 2 + k)}."), (x0 - 1, f"f({m(x0 - 1)}) = {m((x0 - 1 - h) ** 2 + k)}.")],
                      f"{factor(-h)}² {sg(k)} = {m(y0)} gives {factor(-h)}² = {a * a}, so x = {m(h - a)} or x = {m(h + a)}. Only {m(x0)} satisfies {dom}.", sub="invertible_domain", tags=["inverse", "domain"], est=110)
    return grid(rng, f"The function {f} is defined for {dom}. What are the domain and the range of f⁻¹?", [f"x ≥ {m(k)}", dom], [f"y ≥ {m(h)}" if right_side else f"y ≤ {m(h)}", f"y ≥ {m(k)}"],
                lambda x, y: {(True, False): f"The range of f⁻¹ is the domain of f: {dom}, read for y.", (False, True): f"The domain of f⁻¹ is the range of f, and the least output of f is {m(k)}.", (False, False): "Those are the domain and the range of f itself."}[x, y],
                f"f takes inputs {dom} and gives outputs of at least {m(k)}. The inverse swaps the two.", join="Domain {0}, range {1}", sub="invertible_domain", tags=["inverse", "domain", "range"], est=100)


@labeled("inverse_of_transformed")
def iv_exp_log(rng, d):
    """[2.13.B] Undo the steps in the opposite order."""
    b = rng.choice([2, 3, 5, "e"])
    L = lg(b)
    a, h, k = rng.randint(2, 7), nz(rng, -6, 6), nz(rng, -8, 8)
    P = lambda e: f"{b}^({e})"
    if d == "easy":
        if rng.random() < 0.5:
            return ask(rng, f"What is the inverse function of f(x) = {L}(x {sg(h)})?", f"f⁻¹(x) = {b}ˣ {sg(-h)}",
                       [(f"f⁻¹(x) = {b}ˣ {sg(h)}", f"To undo {sg(h)}, {'subtract' if h > 0 else 'add'} {abs(h)}."), (f"f⁻¹(x) = {P(f'x {sg(-h)}')}", f"The {sg(-h)} comes after the power, because x {sg(h)} is inside the logarithm."), (f"f⁻¹(x) = 1/{L}(x {sg(h)})", "That is the reciprocal, not the inverse function."), (f"f⁻¹(x) = {P(f'x {sg(h)}')}", "Solve for x: first undo the logarithm, then the number that was added.")],
                       f"y = {L}(x {sg(h)}) means x {sg(h)} = {b}^y, so x = {b}^y {sg(-h)}. Then exchange x and y.", sub="inverse_of_transformed", tags=["inverse", "logarithms"], est=70)
        return ask(rng, f"What is the inverse function of f(x) = {b}ˣ {sg(k)}?", f"f⁻¹(x) = {L}(x {sg(-k)})",
                   [(f"f⁻¹(x) = {L}(x {sg(k)})", f"To undo {sg(k)}, {'subtract' if k > 0 else 'add'} {abs(k)}."), (f"f⁻¹(x) = {L} x {sg(-k)}", f"The {sg(-k)} comes before the logarithm, so it is inside."), (f"f⁻¹(x) = {L} x {sg(k)}", f"First undo {sg(k)}, then take the logarithm."), (f"f⁻¹(x) = 1/({b}ˣ {sg(k)})", "That is the reciprocal, not the inverse function.")],
                   f"y = {b}ˣ {sg(k)} means {b}ˣ = y {sg(-k)}, so x = {L}(y {sg(-k)}). Then exchange x and y.", sub="inverse_of_transformed", tags=["inverse", "exponential"], est=70)
    log_ = rng.random() < 0.6
    if d == "medium":
        if log_:
            q = f"(x {sg(-k)})/{a}"
            return ask(rng, f"What is the inverse function of f(x) = {a} {L} x {sg(k)}?", f"f⁻¹(x) = {P(q)}",
                       [(f"f⁻¹(x) = {P(f'x/{a} {sg(-k)}')}", f"Undo {sg(k)} first and divide by {a} after that. The {k if k > 0 else -k} is divided too."), (f"f⁻¹(x) = {P(f'(x {sg(k)})/{a}')}", f"To undo {sg(k)}, {'subtract' if k > 0 else 'add'} {abs(k)}."), (f"f⁻¹(x) = {b}ˣ/{a} {sg(-k)}", "Undo the steps in the opposite order: the last step of f was to add, so that is undone first."), (f"f⁻¹(x) = {P(f'{a}(x {sg(-k)})')}", f"To undo the factor {a}, divide by it.")],
                       f"{a} {L} x = y {sg(-k)}, so {L} x = (y {sg(-k)})/{a} and x is {b} to that power.", sub="inverse_of_transformed", tags=["inverse", "logarithms"], est=100)
        return ask(rng, f"What is the inverse function of f(x) = {a}·{b}ˣ {sg(k)}?" if b != "e" else f"What is the inverse function of f(x) = {a}eˣ {sg(k)}?", f"f⁻¹(x) = {L}((x {sg(-k)})/{a})",
                   [(f"f⁻¹(x) = ({L}(x {sg(-k)}))/{a}", f"The {a} multiplies the power, so divide by it before you take the logarithm."), (f"f⁻¹(x) = {L}((x {sg(k)})/{a})", f"To undo {sg(k)}, {'subtract' if k > 0 else 'add'} {abs(k)}."), (f"f⁻¹(x) = {L}(x/{a}) {sg(-k)}", f"Undo {sg(k)} first. It was the last step of f."), (f"f⁻¹(x) = {L}({a}(x {sg(-k)}))", f"To undo the factor {a}, divide by it.")],
                   f"{a}·{b}ˣ = y {sg(-k)}, so {b}ˣ = (y {sg(-k)})/{a} and x is its logarithm.", sub="inverse_of_transformed", tags=["inverse", "exponential"], est=100)
    if log_:
        q = f"(x {sg(-k)})/{a}"
        return ask(rng, f"What is the inverse function of f(x) = {a} {L}(x {sg(h)}) {sg(k)}?", f"f⁻¹(x) = {P(q)} {sg(-h)}",
                   [(f"f⁻¹(x) = {P(q)} {sg(h)}", f"The input of the logarithm is x {sg(h)}. To get x, {'subtract' if h > 0 else 'add'} {abs(h)}."), (f"f⁻¹(x) = {P(q + ' ' + sg(-h))}", f"The {sg(-h)} comes after the power, not in the exponent."), (f"f⁻¹(x) = {P(f'(x {sg(k)})/{a}')} {sg(-h)}", f"To undo {sg(k)}, {'subtract' if k > 0 else 'add'} {abs(k)}."), (f"f⁻¹(x) = {P(f'(x {sg(-h)})/{a}')} {sg(-k)}", f"{sg(k)} was the last step of f, so it is undone first, and {sg(h)} is undone last."), (f"f⁻¹(x) = {P(f'x {sg(-k)}')}/{a} {sg(-h)}", f"Divide by {a} before you take the power.")],
                   f"y {sg(-k)} = {a} {L}(x {sg(h)}), so x {sg(h)} is {b} to the power (y {sg(-k)})/{a}. Then {'subtract' if h > 0 else 'add'} {abs(h)}.", sub="inverse_of_transformed", first=1, tags=["inverse", "logarithms"], est=130)
    P2 = f"{a}·{b}^(x {sg(h)})" if b != "e" else f"{a}e^(x {sg(h)})"
    return ask(rng, f"What is the inverse function of f(x) = {P2} {sg(k)}?", f"f⁻¹(x) = {L}((x {sg(-k)})/{a}) {sg(-h)}",
               [(f"f⁻¹(x) = {L}((x {sg(-k)})/{a}) {sg(h)}", f"The exponent is x {sg(h)}. To get x, {'subtract' if h > 0 else 'add'} {abs(h)}."), (f"f⁻¹(x) = {L}((x {sg(-k)})/{a} {sg(-h)})", f"The {sg(-h)} comes after the logarithm, not inside."), (f"f⁻¹(x) = ({L}(x {sg(-k)}))/{a} {sg(-h)}", f"Divide by {a} before you take the logarithm."), (f"f⁻¹(x) = {L}((x {sg(-h)})/{a}) {sg(-k)}", f"{sg(k)} was the last step of f, so it is undone first, and {sg(h)} is undone last."), (f"f⁻¹(x) = {L}((x {sg(k)})/{a}) {sg(-h)}", f"To undo {sg(k)}, {'subtract' if k > 0 else 'add'} {abs(k)}.")],
               f"(y {sg(-k)})/{a} = {b}^(x {sg(h)}), so x {sg(h)} = {L}((y {sg(-k)})/{a}). Then {'subtract' if h > 0 else 'add'} {abs(h)}.", sub="inverse_of_transformed", first=1, tags=["inverse", "exponential"], est=130)


@labeled("model_validation")
def mv_errors(rng, d):
    """[2.6] Actual and predicted values: which errors a model makes, and which of two models fits."""
    ctx = rng.choice(["the number of bikes rented on a day with x hours of sun", "the height of a plant, in centimeters, after x weeks", "the number of songs a player streams after x days", "the depth of snow, in inches, after x hours"])
    xs = [1, 2, 3, 4, 5]
    base, b = rng.randint(8, 20), rng.choice([1.3, 1.4, 1.5, 1.6])
    pred = [round(base * b ** k) for k in range(5)]
    if d == "easy":
        errs = rng.sample([-4, -3, -2, -1, 1, 2, 3, 4], 5)
        need(3 >= sum(e < 0 for e in errs) >= 2)
        act = [p + e for p, e in zip(pred, errs)]
        i = rng.randrange(5)
        return number(rng, f"An exponential model is fitted to data on {ctx}. The table shows actual and predicted values. What is the residual at x = {xs[i]}?", errs[i],
                      [(-errs[i], "A residual is the actual value minus the predicted value, in that order."), (abs(errs[i]) if errs[i] < 0 else act[i], "The sign counts: it says whether the model is too high or too low." if errs[i] < 0 else "That is the actual value."), (act[i], "That is the actual value."), (pred[i], "That is the predicted value."), *[(errs[j], f"That is the residual at x = {xs[j]}.") for j in range(5) if j != i]],
                      f"The residual is actual minus predicted: {act[i]} − {pred[i]} = {m(errs[i])}.", sub="model_validation", tags=["models", "residuals", "table"], est=60, stim=table("Data and model", ["x", "Actual", "Predicted"], [[str(x), str(a), str(p)] for x, a, p in zip(xs, act, pred)]))
    if d == "medium":
        over = rng.random() < 0.5
        cut = rng.choice([2, 3])
        s = 1 if over else -1
        errs = [s * rng.randint(1, 4) for _ in range(cut)] + [-s * rng.randint(1, 4) for _ in range(5 - cut)]          # predicted − actual
        act = [p - e for p, e in zip(pred, errs)]
        need(min(act) > 0)
        early, late = f"x = {xs[0]} to x = {xs[cut - 1]}", f"x = {xs[cut]} to x = {xs[4]}"
        o, u = ("overestimates", "underestimates") if over else ("underestimates", "overestimates")
        return grid(rng, f"An exponential model is fitted to data on {ctx}. Which describes the errors of the model?", [o, u], [u, o],
                    lambda x, y: (f"At x = {xs[0]} the model predicts {pred[0]} and the actual value is {act[0]}." if not x else "") + (" " if not x and not y else "") + (f"At x = {xs[4]} the model predicts {pred[4]} and the actual value is {act[4]}." if not y else ""),
                    f"A model overestimates where the predicted value is greater than the actual one. That is so for {early if over else late}, and for {late if over else early} the predictions are too low.",
                    join=f"It {{0}} the values for {early} and {{1}} them for {late}.", sub="model_validation", tags=["models", "residuals", "table"], est=90, stim=table("Data and model", ["x", "Actual", "Predicted"], [[str(x), str(a), str(p)] for x, a, p in zip(xs, act, pred)]))
    flip = rng.choice([1, -1])
    curve = [flip * v for v in rng.choice([[3, -1, -3, -1, 2], [4, 0, -3, -2, 3], [2, -1, -2, -1, 2], [3, 0, -2, -2, 3]])]
    mixed = rng.choice([[1, -2, 1, 2, -2], [-1, 1, -2, 2, -1], [2, -1, 1, -2, 1], [-2, 2, -1, -1, 2], [1, -1, 2, -2, 1]])
    names = rng.sample(["linear", "exponential", "quadratic"], 2)
    good, bad = names
    order = rng.random() < 0.5
    A, B = (good, bad) if order else (bad, good)
    rows = [[str(x), m(p), m(q)] for x, p, q in zip(xs, mixed if order else curve, curve if order else mixed)]
    ends = "positive at both ends and negative in between" if flip > 0 else "negative at both ends and positive in between"
    return grid(rng, f"A {A} and {'an' if B[0] == 'e' else 'a'} {B} model were fitted to the same data. The table gives the residuals of both. Which model is more appropriate, and why?".replace("A exponential", "An exponential"), [f"The {good} model", f"The {bad} model"],
                ["its residuals show no pattern", f"its residuals follow a pattern: {ends}"],
                lambda x, y: {(True, False): f"That describes the residuals of the {bad} model, and a pattern speaks against a model.", (False, True): f"The residuals of the {bad} model are {ends}.", (False, False): "A pattern in the residuals means that the model misses something the data do."}[x, y],
                f"The residuals of the {bad} model are {ends}, so the data bend away from it. Those of the {good} model change sign without a pattern, which is what an appropriate model leaves.",
                join="{0}, because {1}", sub="model_validation", tags=["models", "residuals", "table"], est=110, stim=table("Residuals", ["x", A.capitalize(), B.capitalize()], rows))


@labeled("regression")
def cx_exp_log_regression(rng, d):
    """[2.5.A.5, 2.14.A.4] An exponential or a logarithmic regression and its prediction."""
    if d == "medium":
        a, b = rng.randint(14, 26), rng.randint(30, 90) / 10
        xs = [1, 2, 4, 7, 10]
        ys = [round(a + b * math.log(x) + rng.choice([-0.5, -0.3, 0, 0.3, 0.5]), 1) for x in xs]
        c = fit(xs, ys, [lambda x: 1, math.log])
        line = fit(xs, ys, [lambda x: 1, lambda x: x])
        x1 = rng.choice([3, 5, 6, 8, 12, 15])
        val = c[0] + c[1] * math.log(x1)
        near = min(xs, key=lambda x: abs(x - x1))
        f1 = lambda v: f"{v:.3f}"
        return number(rng, f"{LEAD}The table gives a learner's typing speed, in words per minute, after x weeks of practice. A logarithmic regression y = a + b ln x is used to model the data. What speed does the model predict after {x1} weeks?", val,
                      [(line[0] + line[1] * x1, "That is what a linear regression predicts."), (ys[xs.index(near)], f"That is the speed in the table for {count(near, 'weeks')}."), (c[0] + c[1] * math.log10(x1), "The model uses the natural logarithm, ln x, not the logarithm with base 10."), (c[0] + c[1] * math.log(x1 + 1), f"That is the prediction for {x1 + 1} weeks."), (c[1] * math.log(x1), "The constant a is missing."), (ys[0] + (ys[-1] - ys[0]) / 9 * (x1 - 1), "That uses the line through the first and the last point."), (c[0] + c[1] * math.log(x1 - 1), f"That is the prediction for {count(x1 - 1, 'weeks')}.")],
                      f"The regression gives y ≈ {f1(c[0])} + {f1(c[1])} ln x, and at x = {x1} that is {d3(val)}.", sub="regression", tags=[CALC, "models", "regression", "logarithms"], est=130, fmt=d3, stim=table("Typing speed", ["x", "y"], [[str(x), f"{y:g}"] for x, y in zip(xs, ys)]))
    ctx, unit, grow = rng.choice([("the number of members of a new club x months after it was founded", "members", True), ("the number of views of a video, in thousands, x days after it was posted", "thousand views", True), ("the mass of a dissolving tablet, in milligrams, after x minutes", "milligrams", False), ("the number of fish in a drying pond after x weeks", "fish", False)])
    r = rng.choice([1.15, 1.2, 1.25, 1.3, 1.35, 1.4]) if grow else rng.choice([0.7, 0.75, 0.8, 0.85, 0.65])
    A = rng.randint(20, 60) if grow else rng.randint(200, 500)
    xs = [0, 1, 2, 3, 4]
    ys = [round(A * r ** x * rng.choice([0.99, 0.995, 1, 1.005, 1.01])) for x in xs]
    ls = fit(xs, [math.log(y) for y in ys], [lambda x: 1, lambda x: x])
    a1, b1 = math.exp(ls[0]), math.exp(ls[1])                          # the way a handheld calculator does it
    a2, b2 = a1, b1                                                    # least squares on y itself, as some graphing programs do it
    for _ in range(60):
        J = [[b2 ** x, a2 * x * b2 ** (x - 1)] for x in xs]
        e = [y - a2 * b2 ** x for x, y in zip(xs, ys)]
        p, q, s = sum(u * u for u, _ in J), sum(u * v for u, v in J), sum(v * v for _, v in J)
        g1, g2 = sum(u * w for (u, _), w in zip(J, e)), sum(v * w for (_, v), w in zip(J, e))
        det = p * s - q * q
        a2, b2 = a2 + (s * g1 - q * g2) / det, b2 + (p * g2 - q * g1) / det
    st = table("Data", ["x", "y"], [[str(x), str(y)] for x, y in zip(xs, ys)])
    line = fit(xs, ys, [lambda x: 1, lambda x: x])
    if d == "easy":
        x1 = rng.choice([5, 6])
        v1, v2 = a1 * b1 ** x1, a2 * b2 ** x1
        need(round(v1) == round(v2), abs(v1 - round(v1)) < 0.4, abs(v2 - round(v1)) < 0.4)
        val = round(v1)
        last = ys[-1]
        return number(rng, f"{LEAD}The table gives {ctx}. An exponential regression y = a·bˣ is used to model the data. To the nearest whole number, what does the model predict for x = {x1}?", val,
                      [(round(line[0] + line[1] * x1), "That is what a linear regression predicts."), (round(a1 * b1 ** (x1 - 1)), f"That is the model's value at x = {x1 - 1}."), (round(a1 * b1 ** (x1 + 1)), f"That is the model's value at x = {x1 + 1}."), (last + (last - ys[-2]) * (x1 - 4), "That goes on along a line from the last two points."), (last, "That is the last value in the table."), (round(a1 * b1 * x1), "The base is raised to the power x, not multiplied by it.")],
                      f"The regression gives y ≈ {a1:.1f}·({b1:.2f})ˣ, and at x = {x1} that is about {val}.", sub="regression", tags=[CALC, "models", "regression", "exponential"], est=110, fmt=lambda v: f"{int(v):,}".replace("-", "−"), stim=st)
    # hard: when the model reaches a value
    goal = rng.choice([2, 3, 4]) * A if grow else round(A / rng.choice([4, 5, 8]))
    t1, t2 = math.log(goal / a1) / math.log(b1), math.log(goal / a2) / math.log(b2)
    need(round(t1, 1) == round(t2, 1), abs(t1 * 10 - round(t1 * 10)) < 0.4, abs(t2 * 10 - round(t2 * 10)) < 0.4, t1 > 4.3, t1 < 14)
    tl = (goal - line[0]) / line[1]
    f1 = lambda v: f"{v:.1f}".replace("-", "−")
    return number(rng, f"{LEAD}The table gives {ctx}. An exponential regression y = a·bˣ is used to model the data. To the nearest tenth, for what value of x does the model reach y = {goal}?", round(t1, 1),
                  [(round(tl, 1) if tl > 0 else None, "That is where a linear regression reaches it."), (round(math.log(goal / a1), 1), "That is the logarithm of the factor. Divide it by the logarithm of the base."), (round(math.log(goal) / math.log(b1), 1), f"The model starts at {a1:.0f}, so divide {goal} by that first."), (round(goal / a1, 1), "That is the factor by which y has to change."), (round(t1 + 1, 1), f"There the model gives about {a1 * b1 ** (t1 + 1):.0f}."), (round(t1 - 1, 1), f"There the model gives about {a1 * b1 ** (t1 - 1):.0f}.")],
                  f"The regression gives y ≈ {a1:.1f}·({b1:.2f})ˣ. Its graph meets the line y = {goal} at x ≈ {f1(t1)}.", sub="regression", tags=[CALC, "models", "regression", "exponential"], est=150, fmt=f1, stim=st)


@labeled("numerical_solutions")
def cx_solve(rng, d):
    """[2.13.A] Equations with an exponential or a logarithm that have to be solved on a graph."""
    if d == "easy":
        A, r = rng.randint(3, 40), rng.choice([1.04, 1.06, 1.08, 1.12, 1.15, 0.9, 0.85, 0.94])
        k = rng.choice([2, 2.5, 3, 4]) if r > 1 else rng.choice([0.5, 0.25, 0.2, 0.4])
        goal = round(A * k, 1)
        x = math.log(goal / A) / math.log(r)
        f = f"{A}({r:g})ˣ"
        return number(rng, f"{LEAD}What is the solution of {f} = {goal:g}?", x,
                      [((goal / A - 1) / (r - 1), "That treats the growth as linear."), (math.log(goal / A), "Divide by the logarithm of the base as well."), (math.log(goal) / math.log(r), f"Divide both sides by {A} first."), (goal / (A * r), "x is an exponent. It is not found by dividing."), (-x, "Check the sign: put your answer back into the equation."), (math.log(goal / A) * math.log(r), "Divide the two logarithms. Do not multiply them."), (x + 1, f"There the left side is about {A * r ** (x + 1):.1f}."), (x - 1, f"There the left side is about {A * r ** (x - 1):.1f}.")],
                      f"The graph of y = {f} meets the line y = {goal:g} at x ≈ {d3(x)}. The same comes from x = ln({goal:g}/{A})/ln({r:g}).", sub="numerical_solutions", tags=[CALC, "exponential", "equations"], est=80, fmt=d3)
    if d == "medium":
        k, c, s = rng.choice([0.2, 0.3, 0.4, 0.5, 0.6]), rng.randint(5, 14), rng.choice([1, 2, 3])
        g = lambda x: math.exp(k * x) - (c - s * x)
        rs = roots(g, -10, 20)
        need(len(rs) == 1)
        need(0.3 < rs[0] < 12, abs(rs[0] - round(rs[0])) > 0.06)
        x = rs[0]
        y = c - s * x
        rhs = joined(str(c), f"−{'' if s == 1 else s}x")
        return number(rng, f"{LEAD}At what value of x do the graphs of y = e^({k:g}x) and y = {rhs} intersect?", x,
                      [(y, "That is the y-coordinate of the point of intersection."), (c / s, f"That is where the line meets the x-axis."), (math.log(c) / k, f"That is where e^({k:g}x) = {c}."), (-x, "Check the sign on the graph."), (float(round(x)), "That is a whole number close to it. Use the calculator's intersection tool."), (x + 1, f"There e^({k:g}x) is about {math.exp(k * (x + 1)):.2f}, and the line is at {c - s * (x + 1):.2f}."), (x - 1, f"There e^({k:g}x) is about {math.exp(k * (x - 1)):.2f}, and the line is at {c - s * (x - 1):.2f}.")],
                      f"The curve rises and the line falls, so they meet once, at x ≈ {d3(x)}, where both are about {y:.3f}.", sub="numerical_solutions", tags=[CALC, "exponential", "equations", "intersection"], est=100, fmt=d3)
    a, h, k, q = rng.choice([2, 3, 4]), rng.randint(1, 4), rng.randint(0, 3), rng.choice([0.2, 0.25, 0.3, 0.4, 0.5])
    f = lambda x: a * math.log(x + h) + k
    g = lambda x: q * x * x
    rs = roots(lambda x: f(x) - g(x), -h + 1e-6, 15)
    need(len(rs) == 2)
    need(rs[1] - rs[0] > 1.5, abs(rs[0]) > 0.05)
    lo, hi = rs
    J = lambda u, v: f"{d3(u)} < x < {d3(v)}"
    F_ = f"{a} ln(x + {h})" + (f" + {k}" if k else "")
    return ask(rng, f"{LEAD}For which values of x is {F_} > {q:g}x²?", J(lo, hi),
               [(f"x < {d3(hi)}", f"The logarithm is defined only for x > {m(-h)}, and just above {m(-h)} it is far below the parabola."), (f"x < {d3(lo)} or x > {d3(hi)}", "There the parabola is above the logarithm, or the logarithm is not defined."), (f"{m(-h)} < x < {d3(hi)}", f"Just above x = {m(-h)} the logarithm decreases without bound. It rises above the parabola only at x ≈ {d3(lo)}."), (f"0 < x < {d3(hi)}" if abs(lo) > 0.2 else f"x > {d3(lo)}", f"At x ≈ {d3(lo)} the graphs meet, not at x = 0." if abs(lo) > 0.2 else f"The graphs meet again at x ≈ {d3(hi)}."), (f"x > {d3(lo)}", f"The graphs meet again at x ≈ {d3(hi)}, and after that the parabola is higher.")],
               f"The graphs meet at x ≈ {d3(lo)} and x ≈ {d3(hi)}. Between these points the logarithm is above the parabola.", sub="numerical_solutions", first=2, tags=[CALC, "logarithms", "inequalities", "intersection"], est=140)


# =========================================================================== Unit 3
@labeled("periodic")
def pd_period(rng, d):
    """[3.1] The smallest step after which everything repeats."""
    if d == "easy":
        p, step = rng.choice([3, 4, 5]), rng.choice([1, 1, 2, 3])
        need(p * step <= 12)
        cycle = [rng.randint(0, 12) for _ in range(p)]
        need(len(set(cycle)) >= p - 1, p != 4 or cycle[:2] != cycle[2:])
        n = 2 * p + 2 if p < 5 else 11
        if n > 10:
            n = 10
        ys = [cycle[i % p] for i in range(n)]
        start = rng.randint(0, 2)
        ts = [start + step * i for i in range(n)]
        half = [k for k in range(1, p) if cycle[k] == cycle[0]]
        what = rng.choice(["the number of people waiting at a ski lift, counted at regular times", "the height of a carousel horse, in inches above its lowest point", "the brightness of a lighthouse lamp, on a scale from 0 to 12", "the depth of water in a fountain that fills and empties, in inches"])
        return number(rng, f"The table gives {what}. The values are those of a periodic function f, where t is the time in minutes. What is the smallest period that fits the table?", p * step,
                      [(p, f"The pattern has {p} entries, but the times are {step} minutes apart.") if step > 1 else (p + 1, "Count the steps from one value to the same value one full pattern later."), (2 * p * step, "That is the length of two full patterns. The period is the smallest step that works."), (step * half[0], f"The value at the start comes again there, but the values after it are different.") if half else (step * (p - 1), "Count the steps, not the entries between two equal values."), (step * (p + 1), "Count the steps from one value to the same value one full pattern later."), (max(ys) - min(ys), "That is the difference between the greatest and the least value."), (ts[-1] - ts[0], "That is the length of the whole table."), (step, "That is the time between two entries.")],
                      f"The values {', '.join(map(str, cycle))} repeat. From the start of one run to the start of the next there are {p} steps of {count(step, 'minutes')}: {p * step} minutes.", sub="periodic", tags=["periodic", "table"], est=70,
                      stim=table("Values of f", ["t", "f(t)"], [[str(t), str(y)] for t, y in zip(ts, ys)]))
    if d == "medium":
        P = rng.choice([6, 7, 8, 9, 10, 12])
        a = rng.randint(0, 4)
        b = a + rng.randint(2, P - 3)
        k = rng.choice([1, 2, 3, 2])
        rise = rng.random() < 0.5
        up, dn = ("increasing", "decreasing") if rise else ("decreasing", "increasing")
        J = lambda u, v: f"{u} < x < {v}"
        wrong = [(b + k * P, a + (k + 1) * P, f"Going back by {k * P} leads to {b} < x < {a + P}, where f is {dn}."), (a + k * P + P // 2, b + k * P + P // 2, f"Half a period is not enough. The behavior repeats after {P}."),
                 (k * b, k * b + b - a, f"Move the interval by whole periods, multiples of {P}."), (a + P + 1, b + P + 1, f"Move the interval by whole periods, multiples of {P}."),
                 (a * (k + 1), b * (k + 1), "The ends are shifted by whole periods. They are not multiplied."), (b, b + (b - a), f"This interval starts where f stops being {up}.")]
        wrong = [w for w in wrong if (w[0] - a) % P + w[1] - w[0] > b - a]                             # f does something else in it
        return ask(rng, f"A periodic function f has the period {P}. It is {up} for {a} < x < {b} and {dn} for {b} < x < {a + P}. On which of these intervals is f {up}?", J(a + k * P, b + k * P),
                   [(J(u, v), why) for u, v, why in wrong],
                   f"Everything f does on {a} < x < {b} it does again {P} units later, and again after that. {a} + {k}·{P} = {a + k * P} and {b} + {k}·{P} = {b + k * P}.", sub="periodic", first=2, tags=["periodic"], est=90)
    P = rng.choice([5, 6, 7, 8, 9])
    i, j = rng.sample(range(P), 2)
    u, v = nz(rng, -9, 12), nz(rng, -9, 12)
    k, l = rng.randint(2, 6), rng.randint(1, 5)
    A, B = i + k * P, j - l * P
    c = rng.choice([2, 3, -1])
    ans = u + c * v
    need(u != v, ans != 0, B < 0, abs(u) != abs(v))
    C = {2: "+ 2", 3: "+ 3", -1: "− "}[c]
    return number(rng, f"A periodic function f has the period {P}, with f({i}) = {m(u)} and f({j}) = {m(v)}. What is f({A}) {C}f({m(B)})?".replace("− f", "− f"), ans,
                  [(v + c * u, f"The two values are exchanged: {A} is {i} plus {k} periods."), (u - c * v, f"f({m(B)}) is f({j}). A step to the left of 0 does not change the sign."), (u + v if c != 1 else None, f"f({m(B)}) has the factor {c}." if c != -1 else "The second value is subtracted."), (u * k + c * v, "The values repeat. They do not grow with each period."), (u, f"That is f({A}) only."), (c * v, f"That is the second term only."), (u + c * v * -l if l > 1 else 0, "The values repeat. They do not change with each period.")],
                  f"{A} = {i} + {k}·{P}, so f({A}) = f({i}) = {m(u)}. {m(B)} = {j} − {l if l > 1 else ''}{'·' if l > 1 else ''}{P}, so f({m(B)}) = f({j}) = {m(v)}. The result is {m(u)} {'+' if c > 0 else '−'} {f'{c}·' if c > 1 else ''}{bracket(v)} = {m(ans)}.",
                  sub="periodic", tags=["periodic"], est=110)


_QUARTERS = [("0", "π/2"), ("π/2", "π"), ("π", "3π/2"), ("3π/2", "2π")]
_WAVE = {"sin": [0, 1, 0, -1, 0], "cos": [1, 0, -1, 0, 1]}
# rising?, concave up? on each quarter turn
_SHAPE = {"sin": [(True, False), (False, False), (False, True), (True, True)], "cos": [(False, False), (False, True), (True, True), (True, False)]}


@labeled("sine_cosine_graphs")
def sg_circle(rng, d):
    """[3.4] A point goes around the unit circle; its coordinates draw the sine and the cosine."""
    q = rng.randrange(4)
    fn = rng.choice(["sin", "cos"])
    name, coord = {"sin": ("sin θ", "y-coordinate"), "cos": ("cos θ", "x-coordinate")}[fn]
    a, b = _QUARTERS[q]
    if d == "easy":
        u, v = _WAVE[fn][q], _WAVE[fn][q + 1]
        w = lambda s, t: f"It {'increases' if t > s else 'decreases'} from {m(s)} to {m(t)}."
        o = {"sin": "cos", "cos": "sin"}[fn]
        ou, ov = _WAVE[o][q], _WAVE[o][q + 1]
        return ask(rng, f"As θ increases from {a} to {b}, the terminal ray of θ turns through one quadrant, and the point where it meets the unit circle moves along with it. How does {name} change?", w(u, v),
                   [(w(ou, ov) if (ou, ov) != (u, v) else None, f"That is {o} θ, the {'x' if o == 'cos' else 'y'}-coordinate of the point."), (w(v, u), f"That is the way back. {name} is the {coord}, which is {m(u)} at θ = {a}."), (w(-u, -v), f"At θ = {a} the {coord} of the point is {m(u)}, and at θ = {b} it is {m(v)}."), (w(-v, -u), f"At θ = {a} the {coord} of the point is {m(u)}, not {m(-v)}."), (w(ov, ou), f"At θ = {a} the {coord} of the point is {m(u)}.")],
                   f"{name} is the {coord} of the point. At θ = {a} it is {m(u)}, and at θ = {b} it is {m(v)}.", sub="sine_cosine_graphs", first=1, tags=["trig", "unit-circle"], est=60)
    rise, cup = _SHAPE[fn][q]
    way = lambda r: "increasing" if r else "decreasing"
    bend = lambda c: "concave up" if c else "concave down"
    if d == "medium":
        return grid(rng, f"Which describes the graph of f(θ) = {name} for {a} < θ < {b}?", [way(rise).capitalize(), way(not rise).capitalize()], [bend(cup), bend(not cup)],
                    lambda x, y: {(True, False): f"{name} is {'negative' if cup else 'positive'} there, so the graph lies {'below' if cup else 'above'} its midline and bends {'upward' if cup else 'downward'}, back toward it.",
                                  (False, True): f"{name} goes from {m(_WAVE[fn][q])} to {m(_WAVE[fn][q + 1])}.", (False, False): f"{name} goes from {m(_WAVE[fn][q])} to {m(_WAVE[fn][q + 1])}, and the graph lies {'below' if cup else 'above'} its midline there."}[x, y],
                    f"{name} goes from {m(_WAVE[fn][q])} at {a} to {m(_WAVE[fn][q + 1])} at {b}. Where the graph lies above its midline it is concave down, and below it concave up.", join="{0} and {1}", sub="sine_cosine_graphs", tags=["trig", "sinusoid", "concavity"], est=80)
    kind = rng.choice(["both", "rate"])
    J = lambda i: f"{_QUARTERS[i][0]} < θ < {_QUARTERS[i][1]}"
    if kind == "both":
        s, c = _SHAPE["sin"][q][0], _SHAPE["cos"][q][0]
        return ask(rng, f"On which interval is sin θ {way(s)} and cos θ {way(c)}?", J(q), [(J(i), f"There sin θ is {way(_SHAPE['sin'][i][0])} and cos θ is {way(_SHAPE['cos'][i][0])}.") for i in range(4) if i != q],
                   f"The point on the unit circle is in Quadrant {['I', 'II', 'III', 'IV'][q]}. Moving counterclockwise there, it goes {'up' if s else 'down'} and to the {'right' if c else 'left'}, so its y-coordinate {'rises' if s else 'falls'} and its x-coordinate {'rises' if c else 'falls'}.",
                   sub="sine_cosine_graphs", tags=["trig", "unit-circle"], est=100)
    size = "increasing" if cup else "decreasing"
    return ask(rng, f"On which interval is f(θ) = {name} {way(rise)} while its rate of change is {size}?", J(q),
               [(J(i), f"There f is {way(_SHAPE[fn][i][0])}, and its graph is {bend(_SHAPE[fn][i][1])}, so its rate of change is {'increasing' if _SHAPE[fn][i][1] else 'decreasing'}.") for i in range(4) if i != q],
               f"{'An' if cup else 'A'} {size} rate of change means that the graph is {bend(cup)}, which it is where {name} is {'negative' if cup else 'positive'}. Of the two quarter turns where that is so, f is {way(rise)} on {J(q)}.", sub="sine_cosine_graphs", tags=["trig", "sinusoid", "concavity"], est=110)


@labeled("frequency")
def sf_frequency(rng, d):
    """[3.5.A.2] Frequency and period are reciprocals; the coefficient of x is 2π times the frequency."""
    if d == "easy":
        what, unit, cyc = rng.choice([("A guitar string vibrates", "seconds", (110, 440)), ("A fan blade passes the same point", "seconds", (4, 30)), ("A buoy bobs up and down", "minutes", (6, 20)), ("A piston goes up and down", "seconds", (8, 40)), ("The cone of a loudspeaker moves in and out", "seconds", (30, 200))])
        t = rng.choice([2, 3, 4, 5])
        f = rng.randint(*cyc)
        N = f * t
        one_ = unit[:-1]
        need(f != t)
        if rng.random() < 0.5:
            return ask(rng, f"{what} {N:,} times in {t} {unit}. Its motion is modeled by a sinusoidal function of time. What is the period of the function?", f"1/{f} {one_}",
                       [(f"{f} {unit}", f"{f} is the number of cycles per {one_}, the frequency."), (f"1/{N} {one_}", f"{N:,} cycles take {t} {unit}, not one."), (f"{t} {unit}", f"That is the time for all {N:,} cycles."), (f"{t}/{f} {one_}" if math.gcd(t, f) == 1 else f"1/{f * t * t} {one_}", f"One cycle takes {t}/{N:,} of a {one_}, which is 1/{f}.")],
                       f"One cycle takes {t}/{N:,} = 1/{f} {one_}. The frequency, {f} cycles per {one_}, is its reciprocal.", sub="frequency", tags=["trig", "period", "frequency"], est=60)
        p = rng.choice([2, 3, 4, 5, 6, 8, 10, 12])
        return ask(rng, f"A sinusoidal function has the period {p}. What is its frequency?", f"1/{p}",
                   [(f"2π/{p}" if p > 2 else "π", "That is the coefficient of x in the formula, 2π times the frequency."), (str(p), "That is the period. The frequency is its reciprocal."), (f"{p}/(2π)" if p != 2 else "1/π", "The period of sin x is 2π, but this function's period is given."), (f"1/{2 * p}", "One full cycle takes one period, not two.")],
                   f"The frequency is the number of cycles in one unit: 1 ÷ {p} = 1/{p}.", sub="frequency", tags=["trig", "period", "frequency"], est=50)
    fn = rng.choice(["sin", "cos"])
    A, D = rng.randint(2, 9), nz(rng, -9, 9)
    if d == "medium":
        if rng.random() < 0.5:
            n = rng.choice([1, 2, 3, 4, 5, 6, 8])
            return number(rng, f"What is the frequency of f(x) = {A} {fn}({2 * n}πx) {sg(D)}?", F(n), [(2 * n, "Divide the coefficient of x by 2π. Do not leave out the 2."), (F(1, n), "That is the period. The frequency is its reciprocal.") if n > 1 else (F(1, 2), "The period is 2π divided by the coefficient of x, which is 1."), (A, "That is the amplitude."), (4 * n, "Divide the coefficient of x by 2π. Do not multiply it by 2."), (F(n, 2), "One cycle is a turn of 2π, not of 4π."), (abs(D), "That is the size of the vertical shift.")],
                          f"The period is 2π ÷ {2 * n}π = {m(F(1, n))}, and the frequency is its reciprocal, {n}.", sub="frequency", tags=["trig", "frequency"], est=70, fmt=m)
        b = rng.choice([2, 3, 4, 5, 6, 8, 10])
        return ask(rng, f"What is the frequency of f(x) = {A} {fn}({b}x) {sg(D)}?", f"{F(b, 2)}/π".replace("/2/π", "/(2π)"),
                   [(f"{m(F(2, b))}π".replace("1π", "π") if F(2, b).denominator == 1 else f"{'' if F(2, b).numerator == 1 else F(2, b).numerator}π/{F(2, b).denominator}", "That is the period. The frequency is its reciprocal."), (str(b), f"That is the number of cycles in 2π, not in one unit of x."), (f"{b}/π", "One cycle is a turn of 2π, not of π."), (f"1/{b}", "The period is 2π divided by the coefficient of x."), (f"{2 * b}π", "Divide by 2π. Do not multiply.")],
                   f"The period is 2π/{b}, and the frequency is its reciprocal, {b}/(2π)" + (f" = {F(b, 2)}/π" if b % 2 == 0 else "") + ".", sub="frequency", first=1, tags=["trig", "frequency"], est=70)
    thing, u, speeds, least = rng.choice([("The length of a spring with a bouncing weight", "centimeters", (2, 3), 10), ("The height of a point on a sewing machine needle", "millimeters", (10, 12, 15, 20), 1),
                                          ("The voltage of a test signal", "volts", (4, 5, 20, 30), 1), ("The pressure in a hose behind a pump", "kilopascals", (3, 4, 5, 6), 20)])
    f, lo, amp = rng.choice(speeds), least + rng.randint(0, 20), rng.randint(2, 12)
    hi = lo + 2 * amp
    mid = lo + amp
    g = lambda a, b_, c: f"f(t) = {a} cos({b_}πt) + {c}"
    return ask(rng, f"{thing}, in {u}, varies sinusoidally between {lo} and {hi} with a frequency of {f} cycles per second. It is at its maximum at t = 0 seconds. Which function models it?", g(amp, 2 * f, mid),
               [(g(amp, f, mid), f"This has the frequency {F(f, 2)}: divide the coefficient of t by 2π."), (g(amp, f"({F(2, f)})" if f > 2 else "", mid) if f != 2 else g(amp, 8, mid), f"{f} is the frequency. This function has the period {f}." if f != 2 else "This has the frequency 4: divide the coefficient of t by 2π."), (g(2 * amp, 2 * f, mid), "The amplitude is half the distance between the least and the greatest value."), (g(mid, 2 * f, amp), "The amplitude and the midline are exchanged."), (g(hi, 2 * f, lo), "The amplitude is half the distance between the extremes, and the midline is halfway between them.")],
               f"The coefficient of t is 2π times the frequency: {2 * f}π. The amplitude is ({hi} − {lo})/2 = {amp} and the midline ({hi} + {lo})/2 = {mid}.", sub="frequency", first=2, tags=["trig", "frequency", "models"], est=110)


@labeled("phase_shift")
def ss_shift(rng, d):
    """[3.6] Shifts and dilations of the sine and the cosine; the shift is read after b is taken out."""
    fn, o = rng.sample(["sin", "cos"], 2)
    q = rng.choice([F(1, 6), F(1, 4), F(1, 3), F(1, 2), F(2, 3), F(3, 4)])
    s = rng.choice([1, -1])
    side = lambda v: "left" if v > 0 else "right"
    if d == "easy":
        if rng.random() < 0.35:
            up = nz(rng, -6, 6)
            return ask(rng, f"The graph of g(θ) = {fn}(θ {'+' if s > 0 else '−'} {pi(q)}) {sg(up)} is a translation of the graph of f(θ) = {fn} θ. Which translation?", f"{pi(q)} units to the {side(s)} and {abs(up)} up".replace(" up", " up" if up > 0 else " down"),
                       [(f"{pi(q)} units to the {side(-s)} and {abs(up)} {'up' if up > 0 else 'down'}", f"g is 0 inside at θ = {'−' if s > 0 else ''}{pi(q)}, so the graph has moved to the {side(s)}."), (f"{pi(q)} units to the {side(s)} and {abs(up)} {'down' if up > 0 else 'up'}", f"{m(up)} is added to the output."), (f"{pi(q)} units {'up' if s > 0 else 'down'} and {abs(up)} to the {side(-up)}", "The number inside moves the graph sideways, and the one outside moves it up or down."), (f"{pi(q)} units to the {side(-s)} and {abs(up)} {'down' if up > 0 else 'up'}", "Both directions are the wrong way around.")],
                       f"θ is replaced by θ {'+' if s > 0 else '−'} {pi(q)}, which moves the graph {pi(q)} to the {side(s)}, and {m(up)} is added, which moves it {'up' if up > 0 else 'down'}.", sub="phase_shift", tags=["trig", "sinusoid", "phase-shift"], est=60)
        return ask(rng, f"The graph of g is the graph of f(θ) = {fn} θ translated {pi(q)} units to the {side(s)}. Which is an equation for g?", f"g(θ) = {fn}(θ {'+' if s > 0 else '−'} {pi(q)})",
                   [(f"g(θ) = {fn}(θ {'−' if s > 0 else '+'} {pi(q)})", f"That moves the graph to the {side(-s)}: the inside is 0 at θ = {'' if s > 0 else '−'}{pi(q)}."), (f"g(θ) = {fn} θ {'+' if s > 0 else '−'} {pi(q)}", "That moves the graph up or down, because the number is added to the output."), (f"g(θ) = ({pi(q)}) {fn} θ", "That changes the amplitude."), (f"g(θ) = {fn}(({pi(q)})θ)", "That changes the period.")],
                   f"The point of f at θ = 0 has to come at θ = {'−' if s > 0 else ''}{pi(q)}, so the inside is θ {'+' if s > 0 else '−'} {pi(q)}.", sub="phase_shift", first=1, tags=["trig", "sinusoid", "phase-shift"], est=50)
    A, b, D = rng.randint(2, 9), rng.choice([2, 3, 4, F(1, 2)]), nz(rng, -9, 9)
    B = "(1/2)" if b == F(1, 2) else str(b)
    per = 2 / F(b)
    sh = pi(q)
    if d == "medium":
        neg = rng.random() < 0.4
        amp = f"{'−' if neg else ''}{A}"
        need((q * b).denominator > 1)                             # else the shift to the other side gives the same graph
        f = f"f(θ) = {amp} {fn}({B}(θ {'+' if s > 0 else '−'} {sh})) {sg(D)}"
        opt = lambda a, p, c, w: f"Amplitude {a}, period {p}, phase shift {c}, midline y = {m(w)}"
        P = pi(per)
        c, cw = ("−" + sh, sh) if s > 0 else (sh, "−" + sh)
        return ask(rng, f"What are the features of {f}?", opt(A, P, c, D),
                   [(opt(A, P, cw, D), f"The inside is 0 at θ = {c}, so the graph is shifted to the {side(s)}."), (opt(A, pi(2 * F(b)), c, D), f"The period is 2π divided by {B.strip('()')}, not multiplied by it."), (opt(m(-A), P, c, D), "The amplitude is a distance, so it is positive. The minus sign reflects the graph.") if neg else (opt(abs(D) if abs(D) != A else 2 * A, P, c, D), f"The amplitude is the factor in front, {A}."), (opt(A, B.strip("()"), c, D), f"{B.strip('()')} is the coefficient of θ. The period is 2π divided by it."), (opt(A, P, c, -D), f"{m(D)} is added to the output, so the midline is y = {m(D)}.")],
                   f"The amplitude is |{m(-A if neg else A)}| = {A}, the period 2π ÷ {B.strip('()')} = {P}, and the midline y = {m(D)}. The inside, θ {'+' if s > 0 else '−'} {sh}, is 0 at θ = {c}: a phase shift of {c}.", sub="phase_shift", first=2, tags=["trig", "sinusoid", "phase-shift"], est=100)
    if rng.random() < 0.7:
        b = rng.choice([2, 3, 4])
        c = rng.choice([F(1, 3), F(1, 2), F(2, 3), F(1, 4), F(3, 4), F(1, 1), F(1, 6)])
        t = c / b
        need(t != c)
        C = f"{'+' if s > 0 else '−'} {pi(c)}"
        sgn = lambda v, w: ("−" if v > 0 else "") + pi(w)
        # a shift that differs by whole periods gives the same graph, so it is no wrong answer
        wrong = [(1, c, f"Take the {b} out first: {b}θ {C} = {b}(θ {'+' if s > 0 else '−'} {pi(t)})."), (-1, t, f"The inside is 0 at θ = {sgn(s, t)}. The sign of the shift is the opposite of the one in the formula."), (1, c * b, f"Divide by {b}. Do not multiply."),
                 (-1, c, f"Take the {b} out first, and look for the θ that makes the inside 0."), (1, F(2, b), "That has the size of the period, not of the shift.")]
        return ask(rng, f"What is the phase shift of f(θ) = {A} {fn}({b}θ {C}) {sg(D)}, compared with g(θ) = {A} {fn}({b}θ) {sg(D)}?", sgn(s, t),
                   [(sgn(s * k, w), n) for k, w, n in wrong if ((k * w - t) * b / 2).denominator > 1],
                   f"{b}θ {C} = {b}(θ {'+' if s > 0 else '−'} {pi(t)}). The inside is 0 at θ = {sgn(s, t)}, so that is the phase shift.", sub="phase_shift", first=2, tags=["trig", "sinusoid", "phase-shift"], est=110)
    # sine and cosine are shifts of each other
    q = rng.choice([F(1, 6), F(1, 3), F(1, 4)])
    if fn == "sin":                                                # sin(θ + q) = cos(θ + q − π/2)
        r = q - F(1, 2)
    else:                                                          # cos(θ + q) = sin(θ + q + π/2)
        r = q + F(1, 2)
    G_ = lambda v: f"g(θ) = {o}(θ {'+' if v > 0 else '−'} {pi(abs(v))})"
    return ask(rng, f"Which function has the same graph as f(θ) = {fn}(θ + {pi(q)})?", G_(r),
               [(G_(q), f"sin θ and cos θ are shifts of each other by π/2, so the shift has to change too."), (G_(q + F(1, 2)) if fn == "sin" else G_(q - F(1, 2)), f"{'cos θ = sin(θ + π/2)' if fn == 'cos' else 'sin θ = cos(θ − π/2)'}: the π/2 goes the other way."), (G_(-r), "Check one point: both functions must have the same value at θ = 0."), (G_(q - 1), "Shifting by π turns the graph over. The step between sine and cosine is π/2.")],
               f"{'sin θ = cos(θ − π/2)' if fn == 'sin' else 'cos θ = sin(θ + π/2)'}. With θ + {pi(q)} in place of θ this gives {o}(θ {'+' if r > 0 else '−'} {pi(abs(r))}).", sub="phase_shift", first=2, tags=["trig", "sinusoid", "phase-shift"], est=100)


_EXACT = {   # angle in units of π: (sin, cos) as text
    F(0): ("0", "1"), F(1, 6): ("1/2", "√3/2"), F(1, 4): ("√2/2", "√2/2"), F(1, 3): ("√3/2", "1/2"), F(1, 2): ("1", "0"), F(2, 3): ("√3/2", "−1/2"), F(3, 4): ("√2/2", "−√2/2"), F(5, 6): ("1/2", "−√3/2"), F(1): ("0", "−1"),
    F(7, 6): ("−1/2", "−√3/2"), F(5, 4): ("−√2/2", "−√2/2"), F(4, 3): ("−√3/2", "−1/2"), F(3, 2): ("−1", "0"), F(5, 3): ("−√3/2", "1/2"), F(7, 4): ("−√2/2", "√2/2"), F(11, 6): ("−1/2", "√3/2")}
_OVER = {"1": "1", "1/2": "2", "√3/2": "2√3/3", "√2/2": "√2"}                     # reciprocals
_COT = {F(1, 6): "√3", F(1, 4): "1", F(1, 3): "√3/3", F(1, 2): "0"}


def _flip(t):
    """One divided by an exact value."""
    return "−" + _OVER[t[1:]] if t.startswith("−") else _OVER[t]


@labeled("reciprocal_functions")
def rc_reciprocal(rng, d):
    """[3.11] Secant, cosecant and cotangent: values, asymptotes, ranges."""
    if d == "easy":
        fn = rng.choice(["sec", "csc", "cot"])
        th = rng.choice([a for a in _EXACT if a and (_EXACT[a][1] != "0" if fn == "sec" else _EXACT[a][0] != "0")])
        s, c = _EXACT[th]
        ref = min(th % 1, 1 - th % 1)
        neg = lambda t: t if t == "0" else t[1:] if t.startswith("−") else "−" + t
        if fn == "cot":
            need(ref)
            val = _COT[ref] if s.startswith("−") == c.startswith("−") else neg(_COT[ref])
            tan = {"√3": "√3/3", "1": "1", "√3/3": "√3"}.get(_COT[ref])
            tan = None if tan is None else tan if val == _COT[ref] else neg(tan)
            wrong = [(tan if tan != val else s, "That is the tangent. The cotangent is cos θ divided by sin θ." if tan != val else "That is the sine of the angle."), (neg(val) if val != "0" else "1", f"The sine is {s} and the cosine is {c}. " + ("Check the sign of the quotient." if val != "0" else "Divide the cosine by the sine.")), (c, "That is the cosine. Divide it by the sine."), (_flip(s), "That is 1 divided by the sine, the cosecant."), ("−√3", f"cos θ/sin θ = ({c})/({s})."), ("√3/3", f"cos θ/sin θ = ({c})/({s}).")]
            why = f"cot θ = cos θ/sin θ = ({c})/({s}) = {val}." if val != "0" else f"cot θ = cos θ/sin θ, and the cosine of {pi(th)} is 0."
        else:
            base, other, name, on = (c, s, "cosine", "sine") if fn == "sec" else (s, c, "sine", "cosine")
            val = _flip(base)
            wrong = [(base if base != val else neg(val), f"That is the {name}. The {'secant' if fn == 'sec' else 'cosecant'} is its reciprocal." if base != val else "Check the sign."), (_flip(other) if other != "0" else None, f"That is 1 divided by the {on}."), (neg(val), f"The {name} of {pi(th)} is {base}. The reciprocal has the same sign."), (other, f"That is the {on} of the angle."), *[(o, f"The {name} of {pi(th)} is {base}. Take its reciprocal.") for o in ("2", "√2", "2√3/3", "−2", "1/2")]]
            why = f"{fn} θ is 1 divided by the {name}: 1/({base}) = {val}."
        return ask(rng, f"What is the exact value of {fn}({pi(th)})?", val, wrong, why, sub="reciprocal_functions", first=2, tags=["trig", "reciprocal"], est=50)
    if d == "medium":
        kind = rng.choice(["range", "asym", "asym", "behave"])
        if kind == "range":
            fn = rng.choice(["sec", "csc"])
            a, k = rng.randint(1, 6), nz(rng, -5, 6)
            f = f"f(x) = {a if a > 1 else ''}{' ' if a > 1 else ''}{fn} x {sg(k)}"
            lo, hi = k - a, k + a
            return ask(rng, f"What is the range of {f}?", f"y ≤ {m(lo)} or y ≥ {m(hi)}",
                       [(f"{m(lo)} ≤ y ≤ {m(hi)}", f"That is the range of {a if a > 1 else ''}{' ' if a > 1 else ''}{'cos' if fn == 'sec' else 'sin'} x {sg(k)}. A reciprocal of a number between −1 and 1 is never between −1 and 1."), (f"y ≤ {m(-a)} or y ≥ {a}", f"The {sg(k)} shifts the whole range."), ("All real numbers", f"{fn} x is never between −1 and 1."), (f"y ≤ {m(k - 1)} or y ≥ {m(k + 1)}" if a > 1 else f"y ≤ {m(k - 2)} or y ≥ {m(k + 2)}", f"{fn} x is at most −1 or at least 1. Multiply these by {a} before you add.")],
                       f"{fn} x is at most −1 or at least 1. " + (f"Times {a}: at most {m(-a)} or at least {a}. " if a > 1 else "") + f"With {m(k)} added: at most {m(lo)} or at least {m(hi)}.", sub="reciprocal_functions", tags=["trig", "reciprocal", "range"], est=90)
        if kind == "asym":
            fn = rng.choice(["sec", "csc", "cot"])
            b = rng.choice([1, 1, 2, 3])
            arg = "x" if b == 1 else f"{b}x"
            at0 = fn != "sec"                                       # asymptotes where the denominator is 0
            zero = "cos" if fn == "sec" else "sin"
            name, under = (f"{fn}({arg})", f"{zero}({arg})") if b > 1 else (f"{fn} x", f"{zero} x")
            multiples = lambda q: f"{q.numerator if q.numerator > 1 else ''}kπ" + (f"/{q.denominator}" if q.denominator > 1 else "")
            say = lambda start, step: f"x = {pi(start) + ' + ' if start else ''}{multiples(F(step))}, for every integer k"
            here, there = (F(0), F(1, 2 * b)) if at0 else (F(1, 2 * b), F(0))
            return ask(rng, f"Where are the vertical asymptotes of the graph of f(x) = {name}?", say(here, F(1, b)),
                       [(say(there, F(1, b)), f"There {under} is not 0. {name} has {under} underneath."), (say(here, F(2, b)), f"{under} is 0 twice in every period of its own, so these are only half of them."),
                        (say(here * b, F(1)) if b > 1 else say(F(0), F(1, 2)), f"Those are the asymptotes of {fn} x. Here {arg} takes the place of x." if b > 1 else f"{under} is 0 at only half of these."), (say(here * b * b, F(b)) if b > 1 else say(F(1, 4), F(1, 2)), f"Divide by {b}. Do not multiply." if b > 1 else f"{under} is not 0 at any of these.")],
                       f"{name} has {under} in the denominator, and that is 0 where {arg} is {'a multiple of π' if at0 else 'π/2 plus a multiple of π'}" + (f". Divide by {b}." if b > 1 else "."), sub="reciprocal_functions", first=2, tags=["trig", "reciprocal", "asymptotes"], est=90)
        fn = rng.choice(["cot", "tan"])
        a, b = ("0", "π") if fn == "cot" else ("−π/2", "π/2")
        other = "tangent" if fn == "cot" else "cotangent"
        w = lambda up, lft: f"f(x) {'increases' if up else 'decreases'} throughout, from {'values that are negative and large in size' if up else 'values that are positive and large'} near x = {a} to {'positive and large ones' if up else 'negative ones of large size'} near x = {b}."
        up = fn == "tan"
        return ask(rng, f"Which is true of f(x) = {fn} x between its neighboring asymptotes x = {a} and x = {b}?", f"f is {'increasing' if up else 'decreasing'} on the whole interval.",
                   [(f"f is {'decreasing' if up else 'increasing'} on the whole interval.", f"That is so for the {other}. {fn}(π/4) = 1" + (" and tan 0 = 0." if up else " and cot(3π/4) = −1.")), (f"f is {'decreasing' if up else 'increasing'} and then {'increasing' if up else 'decreasing'}.", f"The graph has no turning point. {fn} x takes every real value once between two asymptotes."), (f"f has a {'minimum' if up else 'maximum'} halfway between the asymptotes.", f"Halfway f is 0, and it has values on both sides of 0 near that point."), ("f takes no value between −1 and 1.", "That is so for the secant and the cosecant.")],
                   f"{'cot x = cos x/sin x: near x = 0 it is positive and very large, at π/2 it is 0, and near x = π it is negative and very large in size.' if fn == 'cot' else 'tan x is the slope of the terminal ray, which rises from very steep downward through 0 to very steep upward.'}", sub="reciprocal_functions", tags=["trig", "reciprocal"], est=80)
    kind = rng.choice(["solve", "solve", "value"])
    if kind == "solve":
        fn, v, angs = rng.choice([("sec", "2", ("π/3", "5π/3")), ("sec", "−2", ("2π/3", "4π/3")), ("csc", "2", ("π/6", "5π/6")), ("csc", "−2", ("7π/6", "11π/6")), ("sec", "√2", ("π/4", "7π/4")), ("sec", "−√2", ("3π/4", "5π/4")), ("csc", "√2", ("π/4", "3π/4")), ("csc", "−√2", ("5π/4", "7π/4")), ("cot", "√3", ("π/6", "7π/6")), ("cot", "−1", ("3π/4", "7π/4")), ("cot", "−√3", ("5π/6", "11π/6")), ("cot", "1", ("π/4", "5π/4"))])
        k, c = rng.randint(2, 5), rng.randint(1, 9)
        q = {"2": 2, "−2": -2, "1": 1, "−1": -1}.get(v)
        X = lambda t: f"x = {t[0]} and x = {t[1]}"
        base = {"sec": "cos", "csc": "sin", "cot": "tan"}[fn]
        inv = {"2": "1/2", "−2": "−1/2", "√2": "√2/2", "−√2": "−√2/2", "√3": "√3/3", "−√3": "−√3/3", "1": "1", "−1": "−1"}[v]
        eq = f"{k} {fn} x {sg(c)} = {m(k * q + c)}" if q else f"{fn} x = {v}"
        need(not q or k * q + c != 0)
        pool = {"sin": {"1/2": ("π/6", "5π/6"), "−1/2": ("7π/6", "11π/6"), "√2/2": ("π/4", "3π/4"), "−√2/2": ("5π/4", "7π/4")}, "cos": {"1/2": ("π/3", "5π/3"), "−1/2": ("2π/3", "4π/3"), "√2/2": ("π/4", "7π/4"), "−√2/2": ("3π/4", "5π/4")}, "tan": {"√3/3": ("π/6", "7π/6"), "−√3/3": ("5π/6", "11π/6"), "1": ("π/4", "5π/4"), "−1": ("3π/4", "7π/4")}}
        opp = inv[1:] if inv.startswith("−") else "−" + inv
        cross = {"sec": "sin", "csc": "cos", "cot": "cos"}[fn]
        wrong = [(X(pool[base][opp]), f"There {base} x = {opp}. The sign must agree with {v}."), (X(pool[cross][inv]) if inv in pool[cross] else X(("π/3", "4π/3")) if v == "√3" else X(("2π/3", "5π/3")) if v == "−√3" else X(("π/4", "3π/4")), f"{fn} x = {v} means {base} x = {inv}." if inv in pool[cross] or v in ("1", "−1") else f"There tan x = {v}. The cotangent is its reciprocal.")]
        rest = [(X(t), f"There {f_} x = {val_}. {fn} x = {v} means {base} x = {inv}.") for f_, dd in pool.items() for val_, t in dd.items() if t != angs]
        rng.shuffle(rest)
        return ask(rng, f"What are all solutions of {eq} in the interval 0 ≤ x < 2π?", X(angs), wrong + rest[:2],
                   (f"{fn} x = {v}, so " if q else "") + f"{base} x = {inv}. That holds at {angs[0]} and at {angs[1]}.", sub="reciprocal_functions", first=1, tags=["trig", "reciprocal", "equations"], est=110)
    p, q, h = rng.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (4, 3, 5), (12, 5, 13), (15, 8, 17), (24, 7, 25)])
    quad = rng.choice(["II", "III", "IV"])
    ss, cs = (1 if quad == "II" else -1), (1 if quad == "IV" else -1)
    S, C = F(ss * p, h), F(cs * q, h)
    given, ask_ = rng.sample(["sec", "csc", "cot"], 2)
    val = {"sec": 1 / C, "csc": 1 / S, "cot": C / S, "tan": S / C, "sin": S, "cos": C}
    # the cotangent alone does not fix secant and cosecant without the quadrant, which is given
    names = {"sec": "secant", "csc": "cosecant", "cot": "cotangent"}
    ans = val[ask_]
    return number(rng, f"If {given} θ = {m(val[given])} and θ is in Quadrant {quad}, what is {ask_} θ?", ans,
                  [(-ans, f"Check the signs of sine and cosine in Quadrant {quad}."), (1 / ans, f"The {names[ask_]} is the reciprocal of that."), (val[({'sec', 'csc', 'cot'} - {given, ask_}).pop()], f"That is {({'sec', 'csc', 'cot'} - {given, ask_}).pop()} θ."), (val["tan"], "That is tan θ."), (val["sin"], "That is sin θ."), (val["cos"], "That is cos θ."), (1 / val[given], f"That is the reciprocal of {given} θ.")],
                  f"The ratio {m(abs(val[given]))} belongs to a right triangle with the sides {p}, {q} and {h}. In Quadrant {quad} that gives sin θ = {m(S)} and cos θ = {m(C)}, so {ask_} θ = {m(ans)}.", sub="reciprocal_functions", tags=["trig", "reciprocal", "identities"], est=120, fmt=m)


@labeled("inverse_trig")
def iv_trig(rng, d):
    """[3.9, 3.12.A.2] The restricted domains; the inverse of a transformed function; a function of an inverse."""
    if d == "easy":
        fn = rng.choice(["sin", "cos", "tan"])
        dom = {"sin": "−π/2 ≤ x ≤ π/2", "cos": "0 ≤ x ≤ π", "tan": "−π/2 < x < π/2"}
        rng_ = {"sin": "−1 ≤ y ≤ 1", "cos": "−1 ≤ y ≤ 1", "tan": "All real numbers"}
        name = {"sin": "sine", "cos": "cosine", "tan": "tangent"}[fn]
        if rng.random() < 0.5:
            why_not = {"0 ≤ x ≤ π": {"sin": "sin(π/4) and sin(3π/4) are equal, so sine does not have an inverse there.", "tan": "The tangent is not defined at π/2, in the middle of this interval."}, "−π/2 ≤ x ≤ π/2": {"cos": "cos(−π/3) and cos(π/3) are equal, so cosine does not have an inverse there."},
                       "0 ≤ x ≤ 2π": {"sin": "Sine takes every value between −1 and 1 twice there.", "cos": "Cosine takes every value between −1 and 1 twice there.", "tan": "Tangent takes every value twice there."}, "−π ≤ x ≤ π": {"sin": "Sine takes every value between −1 and 1 twice there.", "cos": "Cosine takes every value between −1 and 1 twice there.", "tan": "Tangent takes every value twice there."},
                       "−π/4 ≤ x ≤ π/4": {"tan": "The tangent takes only the values from −1 to 1 there, so arctan 2 would not exist."}}
            wrong = [(k, v[fn]) for k, v in why_not.items() if fn in v and k != dom[fn]]
            return ask(rng, f"To which domain is the {name} function restricted in order to define arc{fn} x?", dom[fn], wrong, f"On this interval {fn} x takes each of its values exactly once.", sub="inverse_trig", tags=["trig", "inverse", "domain"], est=50)
        val = {"sin": "−π/2 ≤ y ≤ π/2", "cos": "0 ≤ y ≤ π", "tan": "−π/2 < y < π/2"}
        return ask(rng, f"What is the range of f(x) = arc{fn} x?", val[fn],
                   [(rng_[fn], f"That is the range of {fn} x{', and the domain of arc' + fn + ' x'}."), (val["cos" if fn != "cos" else "sin"], f"Those are the values of arc{'cos' if fn != 'cos' else 'sin'} x."), ("0 ≤ y ≤ 2π", f"{fn} takes its values more than once in a full turn, so arc{fn} uses only a part of it."), ("y ≥ 0", f"arc{fn} x is an angle from a limited interval.")],
                   f"arc{fn} undoes {fn} on its restricted domain, so its values are the angles in that domain.", sub="inverse_trig", tags=["trig", "inverse", "range"], est=50)
    if d == "medium":
        fn = rng.choice(["sin", "cos", "tan"])
        a, k = rng.randint(2, 6), nz(rng, -6, 7)
        dom = {"sin": "−π/2 ≤ x ≤ π/2", "cos": "0 ≤ x ≤ π", "tan": "−π/2 < x < π/2"}[fn]
        g = f"arc{fn}"
        return ask(rng, f"The function f(x) = {a} {fn} x {sg(k)} is defined for {dom}. Which is its inverse function?", f"f⁻¹(x) = {g}((x {sg(-k)})/{a})",
                   [(f"f⁻¹(x) = ({g}(x {sg(-k)}))/{a}", f"The {a} multiplies the {'sine' if fn == 'sin' else 'cosine' if fn == 'cos' else 'tangent'}, so divide by it before you use {g}."), (f"f⁻¹(x) = {g}((x {sg(k)})/{a})", f"To undo {sg(k)}, {'subtract' if k > 0 else 'add'} {abs(k)}."), (f"f⁻¹(x) = {g}(x/{a}) {sg(-k)}", f"Undo {sg(k)} first. It was the last step of f."), (f"f⁻¹(x) = 1/({a} {fn} x {sg(k)})", "That is the reciprocal, not the inverse function.")],
                   f"y {sg(-k)} = {a} {fn} x, so {fn} x = (y {sg(-k)})/{a} and x = {g}((y {sg(-k)})/{a}).", sub="inverse_trig", first=1, tags=["trig", "inverse"], est=80)
    p, q, h = rng.choice([(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 15, 17), (15, 8, 17), (7, 24, 25), (24, 7, 25)])
    inn, s = rng.choice(["sin", "cos", "tan"]), rng.choice([1, 1, -1])
    out = rng.choice([f_ for f_ in ("sin", "cos", "tan") if f_ != inn])
    # the angle α = arc_inn(value): its sine and cosine, with the signs of the restricted range
    if inn == "sin":
        S, C = F(s * p, h), F(q, h)
    elif inn == "cos":
        C, S = F(s * p, h), F(q, h)
    else:
        S, C = F(s * p, h), F(q, h)
    val = {"sin": S, "cos": C, "tan": S / C}
    ans = val[out]
    where = {"sin": "between −π/2 and π/2, where the cosine is not negative", "cos": "from 0 to π, where the sine is not negative", "tan": "between −π/2 and π/2, where the cosine is positive"}[inn]
    third = ({"sin", "cos", "tan"} - {inn, out}).pop()
    names = {"sin": "sine", "cos": "cosine", "tan": "tangent"}
    return number(rng, f"What is the exact value of {out}(arc{inn}({m(val[inn])}))?", ans,
                  [(-ans, f"The angle lies {where}."), (val[third], f"That is the {names[third]} of the angle."), (1 / ans, f"That is the reciprocal of the {names[out]}."), (val[inn], f"That is the {names[inn]} of the angle, which is given."), (1 - abs(val[inn]) if out != "tan" and inn != "tan" else abs(val[inn]) + 1, "sin²α + cos²α = 1, not sin α + cos α = 1." if out != "tan" and inn != "tan" else "Use a right triangle with these sides."), (abs(1 / val[inn]), f"That is the reciprocal of the given number.")],
                  f"Let α = arc{inn}({m(val[inn])}). A right triangle with the sides {p}, {q} and {h} gives the size of the answer, and α lies {where}. So " + (f"sin α = {m(S)}, cos α = {m(C)} and tan α = {m(ans)}." if out == "tan" else f"{out} α = {m(ans)}."), sub="inverse_trig", tags=["trig", "inverse", "identities"], est=120, fmt=m)


def _between(ps, sign="<"):
    return " or ".join(f"{a} {sign} x {sign} {b}" for a, b in ps)


@labeled("trig_inequalities")
def ti_inequality(rng, d):
    """[3.10] Where a trigonometric function is above or below a value, in one turn."""
    if d == "easy":
        fn, rel, right, wrong = rng.choice([
            ("sin", ">", [("0", "π")], [([("π", "2π")], "There the sine is negative."), ([("0", "π/2")], "The sine is positive in Quadrant II too."), ([("0", "π/2"), ("3π/2", "2π")], "There the cosine is positive.")]),
            ("sin", "<", [("π", "2π")], [([("0", "π")], "There the sine is positive."), ([("π/2", "3π/2")], "There the cosine is negative."), ([("π", "3π/2")], "The sine is negative in Quadrant IV too.")]),
            ("cos", "<", [("π/2", "3π/2")], [([("π", "2π")], "There the sine is negative."), ([("π/2", "π")], "The cosine is negative in Quadrant III too."), ([("0", "π/2"), ("3π/2", "2π")], "There the cosine is positive.")]),
            ("tan", ">", [("0", "π/2"), ("π", "3π/2")], [([("0", "π")], "There the sine is positive. The tangent is negative in Quadrant II."), ([("0", "π/2")], "The tangent is positive in Quadrant III too: sine and cosine are both negative there."), ([("π/2", "π"), ("3π/2", "2π")], "There the sine and the cosine have opposite signs.")]),
            ("tan", "<", [("π/2", "π"), ("3π/2", "2π")], [([("0", "π/2"), ("π", "3π/2")], "There the sine and the cosine have the same sign."), ([("π", "2π")], "There the sine is negative. The tangent is positive in Quadrant III."), ([("π/2", "3π/2")], "There the cosine is negative. The tangent is positive in Quadrant III.")]),
        ])
        if fn == "cos" and rel == ">":
            need(False)
        name = {"sin": "sine", "cos": "cosine", "tan": "tangent"}[fn]
        why = {"sin": "The sine is the y-coordinate of the point on the unit circle.", "cos": "The cosine is the x-coordinate of the point on the unit circle.", "tan": "The tangent is sine over cosine, so it is positive where the two have the same sign."}[fn]
        return ask(rng, f"For which values of x with 0 < x < 2π is {fn} x {rel} 0?", _between(right), [(_between(w), n) for w, n in wrong], f"{why} So the {name} is {'positive' if rel == '>' else 'negative'} for {_between(right)}.", sub="trig_inequalities", tags=["trig", "inequalities"], est=50)
    E_ = lambda deg: pi(F(deg, 180))
    lev = {("sin", "1/2"): (30, 150), ("sin", "√2/2"): (45, 135), ("sin", "√3/2"): (60, 120), ("sin", "−1/2"): (210, 330), ("sin", "−√2/2"): (225, 315), ("sin", "−√3/2"): (240, 300),
           ("cos", "1/2"): (60, 300), ("cos", "√2/2"): (45, 315), ("cos", "√3/2"): (30, 330), ("cos", "−1/2"): (120, 240), ("cos", "−√2/2"): (135, 225), ("cos", "−√3/2"): (150, 210)}
    if d == "medium":
        (fn, v), (lo, hi) = rng.choice(list(lev.items()))
        rel = rng.choice(["≥", "≤"])
        mid = (math.sin if fn == "sin" else math.cos)(math.radians((lo + hi) / 2))
        value = {"1/2": .5, "√2/2": .7071, "√3/2": .866, "−1/2": -.5, "−√2/2": -.7071, "−√3/2": -.866}[v]
        inner = (mid > value) == (rel == "≥")
        k, c = rng.choice([2, 4, 6]), nz(rng, -5, 6)
        half = {"1/2": (1, ""), "−1/2": (-1, ""), "√2/2": (1, "√2"), "−√2/2": (-1, "√2"), "√3/2": (1, "√3"), "−√3/2": (-1, "√3")}[v]
        if half[1]:
            eq = f"2 {fn} x {rel} {'−' if half[0] < 0 else ''}{half[1]}"
        else:
            need(half[0] * k // 2 + c != 0)
            eq = f"{k} {fn} x {sg(c)} {rel} {m(half[0] * k // 2 + c)}"
        I = f"{E_(lo)} ≤ x ≤ {E_(hi)}"
        O = f"0 ≤ x ≤ {E_(lo)} or {E_(hi)} ≤ x < 2π"
        o = {"sin": "cos", "cos": "sin"}[fn]
        ol, oh = lev[(o, v)]
        same = lambda a, b: f"{E_(a)} ≤ x ≤ {E_(b)}" if inner else f"0 ≤ x ≤ {E_(a)} or {E_(b)} ≤ x < 2π"
        opp = v[1:] if v.startswith("−") else "−" + v
        pl, ph = lev[(fn, opp)]
        return ask(rng, f"What are all solutions of {eq} in the interval 0 ≤ x < 2π?", I if inner else O,
                   [(O if inner else I, f"The boundary angles are right, but at x = {E_((lo + hi) // 2)} the {'sine' if fn == 'sin' else 'cosine'} is {'greater' if mid > value else 'less'} than {v}. The solutions lie on the other side."), (same(ol, oh), f"At these angles the {'cosine' if o == 'cos' else 'sine'} is {v}. The inequality is about the {'sine' if fn == 'sin' else 'cosine'}."), (same(pl, ph), f"At these angles the {'sine' if fn == 'sin' else 'cosine'} is {opp}, not {v}.")],
                   f"The inequality says {fn} x {rel} {v}. {fn} x = {v} at x = {E_(lo)} and x = {E_(hi)}, and between them the {'sine' if fn == 'sin' else 'cosine'} is {'greater' if mid > value else 'less'}.", sub="trig_inequalities", tags=["trig", "inequalities"], est=100)
    # hard: two conditions at once
    (f1, v1), (a1, b1) = rng.choice(list(lev.items()))
    f2 = "cos" if f1 == "sin" else "sin"
    r1, r2 = rng.choice("<>"), rng.choice("<>")
    val = {"1/2": .5, "√2/2": .7071, "√3/2": .866, "−1/2": -.5, "−√2/2": -.7071, "−√3/2": -.866}[v1]
    T = {"sin": math.sin, "cos": math.cos}
    hold = lambda t, one=True, two=True: (not one or ((T[f1](math.radians(t)) > val) == (r1 == ">"))) and (not two or ((T[f2](math.radians(t)) > 0) == (r2 == ">")))
    marks = sorted({0, 90, 180, 270, 360, a1, b1})

    def solve(one, two):
        runs = []
        for a, b in zip(marks, marks[1:]):
            if hold((a + b) / 2, one, two):
                if runs and runs[-1][1] == a and hold(a, one, two):
                    runs[-1] = (runs[-1][0], b)
                else:
                    runs.append((a, b))
        return runs
    both, only1, only2 = solve(True, True), solve(True, False), solve(False, True)
    need(len(both) == 1)
    need(both[0][1] - both[0][0] < 180, both != only1, both != only2, both[0][0] > 0 or not hold(0.0), both[0][1] < 360)
    J = lambda runs: " or ".join(f"{E_(a)} < x < {E_(b)}" for a, b in runs)
    a, b = both[0]
    mirror = [(360 - b, 360 - a)] if f1 == "cos" else [((180 - b) % 360, (180 - a) % 360)]
    wrong = [(J(only1), f"There {f1} x {r1} {v1} holds, but {f2} x {r2} 0 does not hold everywhere."), (J(only2), f"There {f2} x {r2} 0 holds, but {f1} x {r1} {v1} does not hold everywhere.")]
    if mirror[0][0] < mirror[0][1] and mirror != both:
        wrong.append((J(mirror), f"There {f1} x {r1} {v1}, but {f2} x is {'negative' if r2 == '>' else 'positive'}."))
    quarter = [(q, q + 90) for q in (0, 90, 180, 270) if hold(q + 45, False, True) and (q, q + 90) != both[0]]
    wrong += [(J([q]), f"{f1} x {r1} {v1} does not hold on all of this interval.") for q in quarter]
    return ask(rng, f"For which values of x with 0 ≤ x < 2π are {f1} x {r1} {v1} and {f2} x {r2} 0 both true?", J(both), wrong,
               f"{f1} x {r1} {v1} holds for {J(only1)}" + (", 0 included" if hold(0.0, True, False) else "") + f". {f2} x is {'positive' if r2 == '>' else 'negative'} for {J(only2)}" + (", 0 included" if (f2, r2) == ("cos", ">") else "") + f". Both are true for {J(both)}.", sub="trig_inequalities", first=2, tags=["trig", "inequalities"], est=130)


@labeled("general_solutions")
def te_general(rng, d):
    """[3.10.A.2] All solutions of a trigonometric equation, not only those in one turn."""
    K = "for every integer k"
    if d == "easy":
        fn, v, ang, half = rng.choice([("sin", "1", "π/2", None), ("sin", "−1", "3π/2", None), ("cos", "1", "0", None), ("cos", "−1", "π", None), ("sin", "0", "0", 1), ("cos", "0", "π/2", 1)])
        base = "" if ang == "0" else ang + " + "
        step = "πk" if half else "2πk"
        return ask(rng, f"What are all real solutions of {fn} x = {v}?", f"x = {base}{step}, {K}",
                   [(f"x = {base}{'2πk' if half else 'πk'}, {K}", f"{fn} x = {v} holds twice in every period, half a period apart. This leaves out every second solution." if half else f"Half a period from a solution {fn} x is {'−1' if v == '1' else '1'}, not {v}."), (f"x = {ang} only", f"The function has the period 2π, so there are infinitely many solutions."),
                    (f"x = {'π/2 + ' if ang == '0' else 'π + ' if ang == 'π/2' else 'π/2 + ' if ang in ('π',) else 'π + ' }{step}, {K}" if ang != "π" else f"x = {step}, {K}", f"There {fn} x is not {v}."), (f"x = {base}{'πk/2' if half else 'πk/2'}, {K}", f"{fn} x = {v} {'twice' if half else 'once'} in every period of 2π, not four times.")],
                   f"In one turn {fn} x = {v} at x = {'0 and x = π' if half and fn == 'sin' else 'π/2 and x = 3π/2' if half else ang}. The period is 2π, " + ("and the two are π apart, so one formula with steps of π holds them all." if half else "so the solutions are 2π apart."), sub="general_solutions", first=1, tags=["trig", "equations", "period"], est=60)
    if d == "medium":
        if rng.random() < 0.45:
            v, a = rng.choice([("1", F(1, 4)), ("√3", F(1, 3)), ("√3/3", F(1, 6)), ("−1", F(3, 4)), ("−√3", F(2, 3)), ("−√3/3", F(5, 6))])
            return ask(rng, f"What are all real solutions of tan x = {v}?", f"x = {pi(a)} + πk, {K}",
                       [(f"x = {pi(a)} + 2πk, {K}", "The tangent repeats after π, so this leaves out every second solution."), (f"x = {pi(1 - a)} + πk, {K}", f"tan({pi(1 - a)}) is {v[1:] if v.startswith('−') else '−' + v}."), (f"x = {pi(a)} + πk/2, {K}", "A quarter of a turn further the tangent has another value and the opposite sign."), (f"x = {pi(F(1, 2) - a if a < F(1, 2) else F(3, 2) - a)} + πk, {K}" if a not in (F(1, 4), F(3, 4)) else f"x = {pi(a)} only", "That is the angle whose cotangent has this value." if a not in (F(1, 4), F(3, 4)) else "The tangent repeats after π, so there are infinitely many solutions.")],
                       f"tan({pi(a)}) = {v}, and the tangent takes each value once in every period, which is π.", sub="general_solutions", first=1, tags=["trig", "equations", "period"], est=70)
        fn, v, p, q = rng.choice([("sin", "1/2", F(1, 6), F(5, 6)), ("sin", "√2/2", F(1, 4), F(3, 4)), ("sin", "√3/2", F(1, 3), F(2, 3)), ("sin", "−1/2", F(7, 6), F(11, 6)), ("cos", "1/2", F(1, 3), F(5, 3)), ("cos", "√2/2", F(1, 4), F(7, 4)), ("cos", "√3/2", F(1, 6), F(11, 6)), ("cos", "−1/2", F(2, 3), F(4, 3)), ("cos", "−√2/2", F(3, 4), F(5, 4))])
        S = lambda a, b, step: f"x = {pi(a)} + {step} or x = {pi(b)} + {step}, {K}"
        other = (F(1, 2) - p) % 2, (F(1, 2) - q) % 2                      # where the other function has this value
        return ask(rng, f"What are all real solutions of {fn} x = {v}?", S(p, q, "2πk"),
                   [(S(p, q, "πk"), f"The period is 2π. At {pi(p + 1)}, for example, {fn} x is {v[1:] if v.startswith('−') else '−' + v}."), (f"x = {pi(p)} + 2πk, {K}", f"{fn} x = {v} twice in every period. The angle {pi(q)} is a solution as well."), (S(*sorted(other), "2πk"), f"At these angles {'cos' if fn == 'sin' else 'sin'} x = {v}."), (f"x = {pi(p)} or x = {pi(q)}", "Those are the solutions in one turn. The function repeats, so there are infinitely many.")],
                   f"In one turn {fn} x = {v} at {pi(p)} and at {pi(q)}. Adding whole turns, multiples of 2π, gives all the others.", sub="general_solutions", first=2, tags=["trig", "equations", "period"], est=90)
    b = rng.choice([2, 3, 4])
    fn, v, a = rng.choice([("sin", "1", F(1, 2)), ("cos", "−1", F(1)), ("sin", "−1", F(3, 2)), ("tan", "1", F(1, 4)), ("tan", "√3", F(1, 3)), ("tan", "−1", F(3, 4)), ("tan", "√3/3", F(1, 6)), ("cos", "0", F(1, 2)), ("sin", "0", F(0))])
    per = F(1) if fn == "tan" or v == "0" else F(2)
    k_ = lambda s: ("πk" if s == 1 else f"{s.numerator if s.numerator > 1 else ''}πk" + (f"/{s.denominator}" if s.denominator > 1 else ""))
    form = lambda c, s: f"x = {pi(c) + ' + ' if c else ''}{k_(F(s))}, {K}"
    return ask(rng, f"What are all real solutions of {fn}({b}x) = {v}?", form(a / b, per / b),
               [(form(a / b, per), f"Divide the period by {b} as well: {b}x = {pi(a) + ' + ' if a else ''}{k_(per)}."), (form(a, per), f"That is {b}x, not x."), (form(a * b, per * b) if a else form(F(0), per * b), f"Divide by {b}. Do not multiply."), *([(form(a, per / b), f"Divide the angle by {b} as well as the period.")] if a * (b - 1) % per else []), *([(form(F(1, 2 * b), per / b), f"There {fn}({b}x) is not 0.")] if not a else [])],
               f"{fn} u = {v} at u = {pi(a) + ' + ' if a else ''}{k_(per)}. Put u = {b}x and divide everything by {b}.", sub="general_solutions", first=1, tags=["trig", "equations", "period"], est=110)


# ------------------------------------------------------------------ the unit circle and the identities
@labeled("radian_measure")
def uc_radian(rng, d):
    """[3.2.A.1, 3.2.A.2] Radian measure is arc length over radius; angles that share a terminal ray."""
    if d == "easy":
        r = rng.choice([2, 3, 4, 5, 6, 8, 10])
        k = rng.choice([F(1, 2), 1, F(3, 2), 2, F(5, 2), 3, 4])
        s_ = r * F(k)
        need(s_ != r or k == 1, s_ != k)
        return number(rng, f"An angle in standard position cuts off an arc of length {n_(s_)} on a circle of radius {r} centered at the origin. The arc runs counterclockwise from the positive x-axis. What is the measure of the angle in radians?", F(k),
                      [(s_, "That is the length of the arc. Divide it by the radius."), (s_ * r, "Divide the arc by the radius. Do not multiply."), (F(r) / s_, "That turns the fraction over: it is the arc divided by the radius."), (r, "That is the radius."), (F(k) + 1, f"An arc of {n_(s_)} is {n_(k)} times as long as the radius."), (F(k) / 2, "A radian is the angle of an arc as long as the radius, not as long as the diameter."), (F(k) * 2, "A radian is the angle of an arc as long as the radius, not as long as half of it.")],
                      f"The radian measure is the arc length divided by the radius: {n_(s_)}/{r} = {n_(k)}.", sub="radian_measure", tags=["trig", "radians"], est=50)
    a = rng.choice([F(1, 6), F(1, 4), F(1, 3), F(1, 2), F(2, 3), F(3, 4), F(5, 6), F(7, 6), F(5, 4), F(4, 3), F(3, 2), F(5, 3), F(7, 4), F(11, 6)])
    if d == "medium":
        n = rng.choice([-2, -1, 1, 2, 3])
        good = a + 2 * n
        half = a + rng.choice([1, 3, -1])
        return ask(rng, f"Which angle in standard position has the same terminal ray as {pi(a)}?", pi(good),
                   [(pi(half), f"It differs from {pi(a)} by {pi(abs(half - a))}, not by whole turns of 2π, so its terminal ray points the opposite way."), (pi(-a), "This angle turns clockwise by the same amount."), (pi(2 - a), f"{pi(2 - a)} and {pi(a)} add to a full turn. They do not differ by one."), (pi(a + 2 * n + F(1, 2)), "It differs by whole turns and a quarter of a turn.")],
                   f"{pi(good)} − {'(' if a < 0 else ''}{pi(a)}{')' if a < 0 else ''} = {pi(2 * n)}, which is {COUNT[abs(n)]} whole turn{'s' if abs(n) > 1 else ''}{' clockwise' if n < 0 else ''}.", sub="radian_measure", first=1, tags=["trig", "radians", "coterminal"], est=60)
    r = rng.choice([2, 3, 4, 5, 6, 10, 12])
    k = rng.choice([1, 2, 3])
    q = rng.choice([F(1, 6), F(1, 4), F(1, 3), F(1, 2), F(2, 3), F(3, 4), F(5, 6), F(1), F(4, 3), F(3, 2)])
    turn = 2 * k + q                                                # in units of π
    s_ = turn * r
    need(q)
    return ask(rng, f"A point starts at ({r}, 0) and moves counterclockwise around the circle of radius {r} centered at the origin until it has covered a distance of {pi(s_)}. Which angle between 0 and 2π has the terminal ray on which it stops?", pi(q),
               [(pi(s_ % 2) if s_ % 2 not in (0, q) else pi((q + 1) % 2), f"{pi(s_)} is a distance. Divide it by the radius to get the angle in radians." if s_ % 2 not in (0, q) else "That is half a turn away."), (pi(turn), f"That is the whole angle covered, {COUNT[k]} full turn{'s' if k > 1 else ''} and {pi(q)} more."), (pi((q + 1) % 2) if (q + 1) % 2 else pi(q / 2), f"Take off full turns of 2π, not half turns." if (q + 1) % 2 else "The last part of the way is not cut in half."), (pi(2 - q), "That is what is left of the last turn."), (pi(q / 2), "The last part of the way is not cut in half.")],
               f"The angle covered is {pi(s_)} ÷ {r} = {pi(turn)}. Taking off {COUNT[k]} full turn{'s' if k > 1 else ''}, {pi(2 * k)}, leaves {pi(q)}.", sub="radian_measure", first=2, tags=["trig", "radians", "coterminal"], est=110)


@labeled("tangent_as_slope")
def uc_slope(rng, d):
    """[3.2.A.5, 3.3.A] The tangent is the slope of the terminal ray."""
    if d == "easy":
        p, q = rng.sample([1, 2, 3, 4, 5, 6, 7], 2)
        need(math.gcd(p, q) == 1)
        x, y = q * rng.choice([1, -1]), p * rng.choice([1, -1])
        k = rng.choice([1, 2, 3])
        t = F(y, x)
        return number(rng, f"The terminal ray of an angle θ in standard position passes through the point ({m(x * k)}, {m(y * k)}). What is tan θ?", t,
                      [(1 / t, "That is the run over the rise. The slope is the change in y divided by the change in x."), (-t, "Keep the signs of both coordinates."), (y * k, "That is the y-coordinate. Divide it by the x-coordinate."), (x * k, "That is the x-coordinate."), (-1 / t, "The slope is y divided by x, with the signs kept."), (F(y * k + x * k), "The coordinates are divided, not added.")],
                      f"The tangent is the slope of the terminal ray, which goes from (0, 0) to ({m(x * k)}, {m(y * k)}): {m(y * k)}/{bracket(x * k)} = {m(t)}.", sub="tangent_as_slope", tags=["trig", "tangent", "slope"], est=50, fmt=m)
    if d == "medium":
        p, q = rng.sample([1, 2, 3, 4, 5, 6, 7], 2)
        need(math.gcd(p, q) == 1)
        s = rng.choice([1, -1])
        quad = rng.choice(["I", "III"] if s > 0 else ["II", "IV"])
        sx, sy = {"I": (1, 1), "II": (-1, 1), "III": (-1, -1), "IV": (1, -1)}[quad]
        k = rng.choice([2, 3])
        P = lambda a, b: f"({m(a)}, {m(b)})"
        right = P(sx * q * k, sy * p * k)
        return ask(rng, f"The angle θ is in standard position with its terminal ray in Quadrant {quad}, and tan θ = {m(F(s * p, q))}. Through which point could the terminal ray pass?", right,
                   [(P(sx * p * k, sy * q * k), f"There y/x is {m(F(sy * q, sx * p))}. The tangent is y divided by x."), (P(-sx * q * k, -sy * p * k), f"The slope is right, but this point is in Quadrant { {'I': 'III', 'III': 'I', 'II': 'IV', 'IV': 'II'}[quad]}."), (P(-sx * q * k, sy * p * k), f"There y/x is {m(F(-s * p, q))}, and the point is not in Quadrant {quad}."), (P(sx * (q + k), sy * (p + k)) if F(p + k, q + k) != F(p, q) else P(sx * q, sy * p * k), "Multiply both coordinates by the same number to stay on the ray. Do not add.")],
                   f"The slope y/x must be {m(F(s * p, q))}, and in Quadrant {quad} x is {'positive' if sx > 0 else 'negative'} and y is {'positive' if sy > 0 else 'negative'}. {right} fits both.", sub="tangent_as_slope", first=1, tags=["trig", "tangent", "slope"], est=70)
    # hard: the slope of the ray for a special angle, and a point on it
    a = rng.choice([F(1, 3), F(2, 3), F(4, 3), F(5, 3), F(1, 6), F(5, 6), F(7, 6), F(11, 6)])
    big = a.denominator == 3
    x = rng.randint(2, 9) * (1 if big else 3) * (1 if a < F(1, 2) or a > F(3, 2) else -1)
    pos = a in (F(1, 3), F(4, 3), F(1, 6), F(7, 6))
    # y = x·tan θ with tan = ±√3 or ±√3/3
    c = x * (1 if pos else -1) if big else x * (1 if pos else -1) // 3
    r3 = lambda v: f"{'−' if v < 0 else ''}{abs(v) if abs(v) != 1 else ''}√3"
    alt = x * (1 if pos else -1)
    return ask(rng, f"The terminal ray of the angle {pi(a)} in standard position passes through the point ({m(x)}, k). What is the value of k?", r3(c),
               [(r3(-c), f"In that quadrant y is {'positive' if c > 0 else 'negative'}."), (r3(alt // 3) if big and alt % 3 == 0 else (r3(3 * c) if not big else f"{'−' if alt < 0 else ''}{abs(alt)}√3/3".replace("−1√", "−√")), f"tan({pi(a)}) is {'−' if not pos else ''}{'√3' if big else '√3/3'}. The slope is y/x, not x/y."), (m(alt), "That would be right for a slope of " + ("1" if pos else "−1") + ", at a multiple of π/4."), (f"{'−' if c < 0 else ''}{abs(x) if x % 2 else abs(x) // 2 if abs(x) > 2 else ''}√3{'/2' if x % 2 else ''}", f"That uses a sine or a cosine. Use the slope k/{bracket(x)} = tan({pi(a)}).")],
               f"The slope of the ray is tan({pi(a)}) = {'' if pos else '−'}{'√3' if big else '√3/3'}, so k = {m(x)}·{'' if pos else '(−'}{'√3' if big else '√3/3'}{'' if pos else ')'} = {r3(c)}.", sub="tangent_as_slope", first=1, tags=["trig", "tangent", "slope"], est=110)


_REWRITE = {   # expression, its simplest form, [(wrong, why)], why
    "medium": [
        ("sin x + cos x · cot x", "csc x", [("sec x", "The common denominator is sin x, not cos x."), ("sin x + cot x", "cos x · cot x is cos²x/sin x, not cot x."), ("1", "sin²x + cos²x = 1 is only the numerator."), ("2 sin x", "cos x · cot x is not sin x.")], "cos x · cot x = cos²x/sin x, so the sum is (sin²x + cos²x)/sin x = 1/sin x."),
        ("sec x − sin x · tan x", "cos x", [("sin x", "The numerator 1 − sin²x is cos²x, and it is divided by cos x."), ("sec x − tan x", "sin x · tan x is sin²x/cos x, not tan x."), ("1 − sin²x", "That is the numerator. Divide it by cos x."), ("cos²x", "Divide cos²x by cos x.")], "sin x · tan x = sin²x/cos x, so the difference is (1 − sin²x)/cos x = cos²x/cos x."),
        ("(1 + tan²x) · cos²x", "1", [("sec²x", "That is 1 + tan²x. It is still multiplied by cos²x."), ("sin²x", "tan²x · cos²x is sin²x, but the 1 is multiplied by cos²x as well."), ("1 + sin²x", "The 1 in the parentheses is multiplied by cos²x too."), ("tan²x", "cos²x does not cancel the 1.")], "1 + tan²x = sec²x, and sec²x · cos²x = 1."),
        ("(1 − cos x)(1 + cos x)", "sin²x", [("1 − 2 cos x + cos²x", "That is (1 − cos x)². Here the signs are different, and the middle terms cancel."), ("cos²x", "The product is 1 − cos²x."), ("1 + cos²x", "The last term is −cos x · cos x."), ("sin x", "1 − cos²x is sin²x, not sin x.")], "The product is 1 − cos²x, and that is sin²x."),
        ("tan x + cot x", "sec x · csc x", [("1", "tan x · cot x is 1. Their sum is not."), ("sin x + cos x", "The common denominator is sin x cos x, and the numerator is 1."), ("2 tan x", "The cotangent is the reciprocal of the tangent, not the same."), ("sin x · cos x", "That is the common denominator. The sum is its reciprocal.")], "The sum is (sin²x + cos²x)/(sin x cos x) = 1/(sin x cos x)."),
        ("sin(2x)/(2 sin x)", "cos x", [("sin x", "sin(2x) is 2 sin x cos x. The sine cancels, not the cosine."), ("1", "sin(2x) is not 2 sin x."), ("sin x / x", "The 2 inside the sine cannot be canceled with the 2 below."), ("2 cos x", "Both factors 2 cancel.")], "sin(2x) = 2 sin x cos x, and 2 sin x cancels."),
        ("cos(2x) + 2 sin²x", "1", [("cos²x", "cos(2x) is cos²x − sin²x, which leaves cos²x + sin²x."), ("2", "cos(2x) is 1 − 2 sin²x, not 2 − 2 sin²x."), ("1 + 4 sin²x", "cos(2x) is 1 − 2 sin²x, so the squares cancel."), ("1 − 4 sin²x", "The two terms with sin²x have opposite signs.")], "cos(2x) = 1 − 2 sin²x, and the squares cancel."),
        ("cot x · sec x", "csc x", [("cos x", "cot x is cos x/sin x and sec x is 1/cos x."), ("tan x", "The cosines cancel and leave 1/sin x."), ("sin x", "What is left is 1/sin x, the reciprocal."), ("1", "The cosecant, not 1, is left when the cosines cancel.")], "(cos x/sin x)(1/cos x) = 1/sin x."),
    ],
    "hard": [
        ("(sin x + cos x)²", "1 + sin(2x)", [("1", "The square has the middle term 2 sin x cos x."), ("1 + cos(2x)", "2 sin x cos x is sin(2x). cos(2x) is cos²x − sin²x."), ("sin²x + cos²x + sin(2x)/2", "2 sin x cos x is the whole of sin(2x)."), ("sin²x + cos²x", "The square of a sum has a middle term.")], "The square is sin²x + 2 sin x cos x + cos²x. The two squares make 1, and the middle term is sin(2x)."),
        ("(1 − cos(2x))/sin(2x)", "tan x", [("cot x", "1 − cos(2x) = 2 sin²x is on top, so the sine is left on top."), ("sin x", "The denominator 2 sin x cos x leaves a cosine below."), ("1 − cot(2x)", "Only the second term of the numerator was divided correctly: 1/sin(2x) is not 1."), ("tan(2x)", "That is sin(2x)/cos(2x).")], "1 − cos(2x) = 2 sin²x and sin(2x) = 2 sin x cos x. After canceling, sin x/cos x is left."),
        ("cos⁴x − sin⁴x", "cos(2x)", [("1", "The sum cos²x + sin²x is 1, but the other factor, the difference, is not."), ("(cos x − sin x)⁴", "A difference of powers is not the power of the difference."), ("cos²(2x)", "One factor is cos(2x), and the other is 1."), ("sin(2x)", "The difference of the squares is cos(2x).")], "The difference of squares is (cos²x − sin²x)(cos²x + sin²x) = cos(2x) · 1."),
        ("1/(1 − sin x) + 1/(1 + sin x)", "2 sec²x", [("2 csc²x", "The common denominator is 1 − sin²x = cos²x."), ("2", "The fractions cannot be added by their denominators."), ("sec²x", "The numerators add to 2."), ("2/cos x", "The denominator is cos²x, not cos x.")], "Together they are (1 + sin x + 1 − sin x)/(1 − sin²x) = 2/cos²x."),
        ("sin(x + π/2)", "cos x", [("sin x + 1", "The sine of a sum is not the sum of the sines."), ("−cos x", "cos(π/2) is 0 and sin(π/2) is 1, both not negative."), ("−sin x", "That is cos(x + π/2)."), ("sin x", "Only a shift by a whole period, 2π, changes nothing.")], "sin x cos(π/2) + cos x sin(π/2) = sin x · 0 + cos x · 1."),
        ("cos(x + π)", "−cos x", [("cos x", "Half a period away the cosine has the opposite sign."), ("cos x − 1", "The cosine of a sum is not the sum of the cosines."), ("−sin x", "sin π is 0, so the sine drops out."), ("sin x", "That is cos(x − π/2).")], "cos x cos π − sin x sin π = cos x · (−1) − sin x · 0."),
        ("sin(x + y) + sin(x − y)", "2 sin x cos y", [("2 cos x sin y", "The terms with cos x sin y have opposite signs and cancel."), ("sin(2x)", "The sines of two angles do not add to the sine of their sum."), ("2 sin x", "Each expansion has sin x multiplied by cos y."), ("2 sin x sin y", "The sum identity for the sine has products of one sine and one cosine.")], "Expanded, the two terms are sin x cos y ± cos x sin y. The second products cancel."),
        ("tan x · sin(2x)", "2 sin²x", [("2 cos²x", "The cosines cancel, and two factors sin x are left."), ("2 sin x", "sin(2x) = 2 sin x cos x has a sine of its own."), ("sin²x", "The factor 2 of sin(2x) stays."), ("2 tan²x", "tan x is multiplied by 2 sin x cos x, and only the cosine cancels.")], "(sin x/cos x)(2 sin x cos x) = 2 sin²x."),
    ],
}


@labeled("identities")
def ti_rewrite(rng, d):
    """[3.12] Expressions in a simpler equivalent form; a sum identity read backward."""
    if d == "easy" or rng.random() < 0.4:
        kind = rng.choice(["sin+", "sin−", "cos+", "cos−"])
        total = rng.choice([F(1, 6), F(1, 4), F(1, 3), F(1, 2), F(2, 3)])
        n = rng.choice([5, 7, 8, 9, 10, 12])
        b = F(rng.randint(1, 3), n)
        a = total - b if kind.endswith("+") else total + b
        need(a > 0, a != b, a < F(3, 2), a.denominator <= 60)
        A, B = pi(a), pi(b)
        products = {"sin+": f"sin({A}) cos({B}) + cos({A}) sin({B})", "sin−": f"sin({A}) cos({B}) − cos({A}) sin({B})", "cos+": f"cos({A}) cos({B}) − sin({A}) sin({B})", "cos−": f"cos({A}) cos({B}) + sin({A}) sin({B})"}
        s, c = _EXACT[total]
        if d == "easy":
            f, g = kind[:3], "cos" if kind.startswith("sin") else "sin"
            other = a - b if kind.endswith("+") else a + b
            fn = {"sin": math.sin, "cos": math.cos}
            truth = fn[f](math.pi * total)
            need(all(abs(fn[h](math.pi * v) - truth) > 1e-6 for h, v in ((f, other), (g, total), (g, other))))      # cos(2π/3) = sin(7π/6)
            return ask(rng, f"Which is equal to {products[kind]}?", f"{f}({pi(total)})",
                       [(f"{f}({pi(other)})", f"The sign between the products belongs to the {'sum' if kind.endswith('+') else 'difference'} of the angles in this identity." if other > 0 else "Subtract the second angle from the first."), (f"{g}({pi(total)})", f"The products {'mix' if f == 'sin' else 'pair like with like, not'} sine and cosine, which is the pattern of {'the sine' if f == 'sin' else 'the sine; this is the cosine'}." if f == "sin" else "Cosine times cosine and sine times sine is the pattern for the cosine."), (f"{g}({pi(other)})", "Both the function and the sign are taken from other identities.")],
                       f"This is the identity for {f}(α {'+' if kind.endswith('+') else '−'} β) with α = {A} and β = {B}, and {A} {'+' if kind.endswith('+') else '−'} {B} = {pi(total)}.", sub="identities", tags=["trig", "identities", "sum-formula"], est=80)
        val, wrongval = (s, c) if kind.startswith("sin") else (c, s)
        pool = [v for v in ("0", "1/2", "√2/2", "√3/2", "1", "−1/2") if v not in (val, wrongval)]
        rng.shuffle(pool)
        return ask(rng, f"What is the exact value of {products[kind]}?", val,
                   [(wrongval if wrongval != val else ("−" + val if not val.startswith("−") else val[1:]), f"That is the {'cosine' if kind.startswith('sin') else 'sine'} of {pi(total)}. The products follow the pattern for the {'sine' if kind.startswith('sin') else 'cosine'}." if wrongval != val else "The angle is in Quadrant I, where both functions are positive."), *[(v, f"The expression is {kind[:3]}({pi(total)}), which has another value.") for v in pool]],
                   f"This is {kind[:3]}({A} {'+' if kind.endswith('+') else '−'} {B}) = {kind[:3]}({pi(total)}) = {val}.", sub="identities", first=1, tags=["trig", "identities", "sum-formula"], est=100)
    e, right, wrong, why = rng.choice(_REWRITE[d])
    return ask(rng, f"Which is equivalent to {e}, wherever both are defined?", right, wrong, why, sub="identities", tags=["trig", "identities"], est=90 if d == "medium" else 120)


# ------------------------------------------------------------------ Unit 3 with a calculator
_CYCLES = [("The height of the water at a pier, in feet,", "h", "hours after midnight", (3, 8), (4, 12), (12.4,)), ("The height of a seat on a Ferris wheel, in meters,", "h", "minutes after the wheel starts", (8, 40), (10, 46), (6, 8, 10, 12)),
           ("The temperature in a barn, in degrees Fahrenheit,", "T", "hours after midnight", (5, 14), (50, 75), (24,)), ("The number of daylight hours in a town", "D", "days after January 1", (2, 5), (12, 12.4), (365,))]


@labeled("sinusoidal_models")
def cx_sinusoid(rng, d):
    """[3.7.A.5, 3.10.A.3] A sinusoidal model: a value, the first time it is reached, the time spent above it."""
    what, L, clock, amps, mids, pers = rng.choice(_CYCLES)
    A = round(rng.uniform(*amps), 1)
    D = round(rng.uniform(*mids), 1)
    if L == "h" and pers == (12.4,) or "Ferris" in what:
        D = max(D, round(A + rng.uniform(0.5, 3), 1))
    P = rng.choice(pers)
    c = {365: rng.randint(168, 175), 24: rng.randint(13, 17), 12.4: rng.randint(1, 11)}.get(P, None)
    c = c if c is not None else P / 2
    w = 2 * math.pi / P
    f = lambda t: A * math.cos(w * (t - c)) + D
    shown = f"{L}(t) = {A:g} cos((2π/{P:g})(t − {c:g})) + {D:g}"
    stem = f"{LEAD}{what} is modeled by {shown}, where t is the number of {clock}. "
    unit = clock.split(" ")[0]
    if d == "easy":
        t = rng.choice([5, 10, 20, 40, 100, 250, 300]) if P == 365 else rng.choice([2, 3, 5, 7, 9]) if P == 24 else rng.randint(1, 5) if P != 12.4 else rng.choice([2, 4, 5, 9, 10])
        need(abs(t - c) > 0.3)
        wrong = A * math.cos(math.radians(w * (t - c))) + D
        val = f(t)
        need(abs(val - wrong) > 0.05)
        return number(rng, f"{stem}What does the model give for t = {t}?", val, [(wrong, "The calculator is in degree mode. Set it to radians."), (A * math.sin(w * (t - c)) + D, "The model uses the cosine."), (val - D, f"Add the midline value {D:g}."), (D - A * math.cos(w * (t - c)), "The first term is added to the midline, not subtracted."), (A * math.cos(w * t - c) + D, f"The {c:g} is subtracted from t before you multiply by 2π/{P:g}."), (A + D, "That is the greatest value of the model.")],
                      f"{L}({t}) = {A:g} cos((2π/{P:g})({m(F(str(t)) - F(str(c)))})) + {D:g} ≈ {d3(val)}, with the calculator in radian mode.", sub="sinusoidal_models", tags=[CALC, "trig", "sinusoid", "models"], est=80, fmt=d3)
    level = round(D + rng.choice([-0.6, -0.4, -0.25, 0.3, 0.45, 0.65]) * A, 1)
    alpha = math.acos((level - D) / A) / w                            # time from a maximum to the level
    if d == "medium":
        up = (c - alpha) % P                                         # rising through the level
        down = (c + alpha) % P
        first, second = sorted((up, down))
        need(first > 0.05 * P, second - first > 0.05 * P)
        return number(rng, f"{stem}What is the first time t > 0 at which the model gives {level:g}?", first, [(second, "That is the second time the model reaches this value."), (P / 2 - alpha if abs(P / 2 - alpha - first) > 1e-3 and P / 2 - alpha > 0 else None, "Take the shift of the graph into account."), (alpha, f"That is the time from a maximum of the model, at t = {c:g}, to this value."), (float(c), "That is the time of a maximum."), (first + P, "That is one period later than the first time."), (math.acos((level - D) / A), "That is an angle in radians. Turn it into a time and add the shift."), (first + P / 2, "Half a period later the model has another value.")],
                      f"Graph the model and the line y = {level:g}. They first meet at t ≈ {d3(first)}.", sub="sinusoidal_models", tags=[CALC, "trig", "sinusoid", "models", "equations"], est=120, fmt=d3)
    above = rng.random() < 0.6
    dur = 2 * alpha if above else P - 2 * alpha
    return number(rng, f"{stem}During one period, for how many {unit} is the value of the model {'greater' if above else 'less'} than {level:g}?", dur, [(P - dur, f"That is how long the value is {'less' if above else 'greater'} than {level:g}."), (dur / 2, "That is only half of the time, on one side of the " + ("maximum." if above else "minimum.")), (P / 2, f"That is how long the value is {'above' if above else 'below'} the midline, {D:g}."), (float(P), "That is the whole period."), ((c + alpha) % P, "That is one of the two times at which the model gives this value."), ((c - alpha) % P, "That is one of the two times at which the model gives this value."), (P * abs(level - D) / A / 2, "The model does not change at a constant rate.")],
                  f"The graph meets the line y = {level:g} at t ≈ {' and t ≈ '.join(map(d3, sorted(((c - alpha) % P, (c + alpha) % P))))} in one period. Around each maximum the value is greater than {level:g} for {d3(2 * alpha)} {unit}" + ("." if above else f", so it is less for {P:g} − {d3(2 * alpha)} = {d3(dur)}."), sub="sinusoidal_models", tags=[CALC, "trig", "sinusoid", "models", "inequalities"], est=150, fmt=d3)


@labeled("numerical_solutions")
def cx_trig(rng, d):
    """[3.10] Trigonometric equations without an exact solution."""
    if d == "easy":
        fn = rng.choice(["sin", "cos"])
        a, k, b = rng.randint(2, 9), None, None
        v = rng.choice([0.15, 0.2, 0.35, 0.4, 0.55, 0.65, 0.8, 0.3, 0.45, 0.9]) * rng.choice([1, -1])
        c = round(a * v, 2)
        T, inv = (math.sin, math.asin) if fn == "sin" else (math.cos, math.acos)
        r1 = inv(v)
        rs = sorted({round(x % (2 * math.pi), 12) for x in ([r1, math.pi - r1] if fn == "sin" else [r1, -r1])})
        outside = r1 < 0                                              # the inverse sine of a negative number
        want = rng.choice([0, 1])
        x = rs[want]
        return number(rng, f"{LEAD}What is the {'smaller' if want == 0 else 'greater'} of the two solutions of {a} {fn} x = {dec(c)} in the interval 0 ≤ x ≤ 2π?", x,
                      [(rs[1 - want], f"That is the {'greater' if want == 0 else 'smaller'} solution."), (math.degrees(x), "That is in degrees. Set the calculator to radians."), (r1 if outside else (r1 + math.pi) % (2 * math.pi), "That is what the inverse function gives, and it is not in the interval." if outside else f"Half a turn from a solution the {fn} has the opposite sign."), (math.pi - x if fn == "cos" else 2 * math.pi - x, f"There {fn} x has the opposite sign."), (float(v), f"That is {fn} x, not x."), (inv(-v) % (2 * math.pi), f"There {fn} x has the opposite sign.")],
                      f"{fn} x = {dec(round(v, 4))}. In one turn this holds at x ≈ {d3(rs[0])} and x ≈ {d3(rs[1])}.", sub="numerical_solutions", tags=[CALC, "trig", "equations"], est=90, fmt=d3)
    if d == "medium":
        b, a, c = rng.choice([2, 3]), rng.randint(2, 6), rng.randint(1, 5)
        fn = rng.choice(["sin", "cos"])
        T = math.sin if fn == "sin" else math.cos
        g = lambda x: a * T(b * x) + c
        level = round(c + rng.choice([-0.7, -0.35, 0.25, 0.4, 0.75]) * a, 1)
        rs = roots(lambda x: g(x) - level, 0, 2 * math.pi)
        need(len(rs) == 2 * b)
        need(rs[0] > 0.05, min(q - p for p, q in zip(rs, rs[1:])) > 0.2)
        one = math.asin((level - c) / a) if fn == "sin" else math.acos((level - c) / a)
        return number(rng, f"{LEAD}What is the greatest solution of {a} {fn}({b}x) + {c} = {dec(level)} in the interval 0 ≤ x ≤ 2π?", rs[-1],
                      [(rs[-2], "That is the second greatest solution."), (rs[0], "That is the least solution."), (one % (2 * math.pi), f"That is {b}x for one solution. Divide by {b} and look for the others."), (rs[1], "There are greater solutions in the interval."), (rs[-1] + math.pi / b, "This is outside the interval, or the function has another value there."), (2 * math.pi, "At the end of the interval the function has another value."), (math.pi, "At x = π the function has another value.")],
                      f"The graph of y = {a} {fn}({b}x) + {c} meets the line y = {dec(level)} at {2 * b} points in the interval: x ≈ {', '.join(d3(r) for r in rs)}.", sub="numerical_solutions", tags=[CALC, "trig", "equations"], est=110, fmt=d3)
    fn = rng.choice(["sin", "cos"])
    a, s, c = rng.randint(2, 6), rng.choice([0.3, 0.4, 0.5, 0.6, 0.8]), rng.choice([0, 0.5, 1, 1.5])
    T = math.sin if fn == "sin" else math.cos
    f = lambda x: a * T(x) - (s * x + c)
    rs = roots(f, -20, 20)
    line = f"{s:g}x" + (f" + {c:g}" if c else "")
    need(3 <= len(rs) <= 5)
    need(min(q - p for p, q in zip(rs, rs[1:])) > 0.3, all(abs(r) > 0.05 for r in rs))
    x = rs[-1]
    return number(rng, f"{LEAD}What is the greatest solution of {a} {fn} x = {line}?", x, [(r, "The graphs meet again farther to the right.") for r in rs[:-1]][::-1] + [((a - c) / s, f"That is where the line reaches {a}, the greatest value of {a} {fn} x."), (s * x + c, "That is the y-coordinate of the point of intersection."), (x + 2 * math.pi, "The line keeps rising, so the solutions do not repeat after 2π."), (math.degrees(x) if math.degrees(x) < 500 else None, "That is in degrees. Set the calculator to radians.")],
                  f"The graphs of y = {a} {fn} x and y = {line} meet at x ≈ {', '.join(d3(r) for r in rs)}. Farther to the right the line stays above the curve, and from x ≈ {d3((a - c) / s)} on it is above {a}, which {a} {fn} x never exceeds.", sub="numerical_solutions", tags=[CALC, "trig", "equations", "intersection"], est=130, fmt=d3)


# ------------------------------------------------------------------ polar coordinates
@labeled("complex_numbers")
def pz_complex(rng, d):
    """[3.13.A.4] A complex number as a point, in rectangular and in polar coordinates."""
    if d == "easy":
        p, q, h = rng.choice([(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 6, 10), (6, 8, 10), (8, 15, 17)])
        a, b = p * rng.choice([1, -1]), q * rng.choice([1, -1])
        z = f"{m(a)} {'+' if b > 0 else '−'} {abs(b)}i"
        if rng.random() < 0.5:
            return number(rng, f"In polar coordinates (r, θ) with r > 0, what is r for the point that represents the complex number {z}?", h, [(p + q, "r is the distance from the origin, √(a² + b²), not the sum of the two parts."), (a + b, "Square both parts, add, and take the root."), (h * h, "That is r². Take the root."), (abs(p - q), "Square both parts, add, and take the root."), (max(p, q), "That is the size of one part only."), (min(p, q), "That is the size of one part only."), (2 * h, "The distance is counted once.")],
                          f"The number is the point ({m(a)}, {m(b)}), and r = √({p * p} + {q * q}) = {h}.", sub="complex_numbers", tags=["polar", "complex"], est=60)
        quad = {(1, 1): "I", (-1, 1): "II", (-1, -1): "III", (1, -1): "IV"}[(1 if a > 0 else -1, 1 if b > 0 else -1)]
        pt = lambda x, y: f"({m(x)}, {m(y)})"
        return grid(rng, f"The complex number {z} is a point in the complex plane. What are its rectangular coordinates, and in which quadrant is it?", [pt(a, b), pt(b, a)], [f"Quadrant {quad}", f"Quadrant { {'I': 'III', 'II': 'IV', 'III': 'I', 'IV': 'II'}[quad]}"],
                    lambda x, y: {(True, False): f"The real part is {'positive' if a > 0 else 'negative'} and the imaginary part is {'positive' if b > 0 else 'negative'}.", (False, True): "The real part is the horizontal coordinate, and the number in front of i is the vertical one.", (False, False): "The real part is the horizontal coordinate. Its sign and that of the imaginary part give the quadrant."}[x, y],
                    f"a + bi is the point (a, b). Here a = {m(a)} and b = {m(b)}: {'right' if a > 0 else 'left'} of the vertical axis and {'above' if b > 0 else 'below'} the horizontal one.", join="{0}, in {1}", sub="complex_numbers", tags=["polar", "complex"], est=60)
    R = rng.choice([2, 4, 6, 8, 10, 12])
    th = rng.choice([t for t in _EXACT if t and t % F(1, 2)])
    s, c = _EXACT[th]

    def times(t):
        """R times an exact value: 4·(−√3/2) = −2√3."""
        neg, t = t.startswith("−"), t.lstrip("−")
        k = R // 2
        body = {"1/2": str(k), "√3/2": f"{k if k > 1 else ''}√3", "√2/2": f"{k if k > 1 else ''}√2"}[t]
        return ("−" if neg else "") + body

    def num_(x, y):
        y0 = y.lstrip("−")
        k, root, q = y0.partition("√")                             # 2i√3: in 2√3i the i seems to stand under the root
        return f"{x} {'−' if y.startswith('−') else '+'} {'' if y0 == '1' else k}i{root}{q}"
    flip = lambda t: t[1:] if t.startswith("−") else "−" + t
    x, y = times(c), times(s)
    if d == "medium":
        return ask(rng, f"A complex number has the polar coordinates ({R}, {pi(th)}). Which number is it?", num_(x, y),
                   [(num_(y, x) if x != y else num_(flip(x), y), "The real part is r cos θ, and the imaginary part is r sin θ." if x != y else f"cos({pi(th)}) is {c}."), (num_(x, flip(y)), f"sin({pi(th)}) is {s}. Check the sign of the imaginary part."), (num_(flip(x), y), f"cos({pi(th)}) is {c}. Check the sign of the real part."), (num_(flip(x), flip(y)), "Both signs are the opposite: that point is on the other side of the origin.")],
                   f"r cos θ + (r sin θ)i = {R}({c}) + {R}({s})i = {num_(x, y)}.", sub="complex_numbers", first=1, tags=["polar", "complex"], est=90)
    # hard: a negative r, or the same number from another pair
    if rng.random() < 0.5:
        nx, ny = flip(x), flip(y)
        return ask(rng, f"A point in the complex plane has the polar coordinates (−{R}, {pi(th)}). Which complex number does it represent?", num_(nx, ny),
                   [(num_(x, y), f"That is the number for ({R}, {pi(th)}). A negative r puts the point on the opposite side of the origin."), (num_(ny, nx) if nx != ny else num_(x, ny), "The real part is r cos θ, and the imaginary part is r sin θ." if nx != ny else "The negative r changes the sign of both parts."), (num_(nx, y), "The negative r changes the sign of both parts."), (num_(x, ny), "The negative r changes the sign of both parts.")],
                   f"(−{R}) cos({pi(th)}) = (−{R})({c}) = {nx}, and (−{R}) sin({pi(th)}) = (−{R})({s}) = {ny}.", sub="complex_numbers", first=1, tags=["polar", "complex"], est=110)
    pair = lambda r, t: f"({m(r)}, {pi(t)})"
    opp = th + 1 if th < 1 else th - 1
    good = rng.choice([pair(-R, opp), pair(R, th - 2)])
    return ask(rng, f"Which polar coordinates represent the complex number {num_(x, y)}?", good,
               [(pair(R, opp), f"{pi(opp)} points to the opposite side of the origin."), (pair(-R, th), "The negative r puts the point on the opposite side of the origin."), (pair(R, 2 - th), f"The sine of {pi(2 - th)} has the opposite sign."), (pair(R, (1 - th) % 2), f"The cosine of {pi((1 - th) % 2)} has the opposite sign.")],
               f"r = {R}, and θ = {pi(th)} has the cosine {c} and the sine {s}. " + (f"Taking a whole turn off gives {pi(th - 2)}." if good == pair(R, th - 2) else f"Changing the sign of r and turning by π gives (−{R}, {pi(opp)}), the same point."), sub="complex_numbers", first=2, tags=["polar", "complex"], est=120)


@labeled("polar_rates")
def pr_rate(rng, d):
    """[3.15] A table of r and θ: the average rate of change of r, the distance from the pole, an extremum of r."""
    step = rng.choice([F(1, 6), F(1, 4), F(1, 3)])
    ths = [step * k for k in range(5)]
    st = lambda rs: table("Values of r = f(θ)", ["θ", "r"], [[pi(t), n_(r)] for t, r in zip(ths, rs)])
    if d == "easy":
        rs = [rng.randint(-6, 9) for _ in ths]
        i, j = sorted(rng.sample(range(5), 2))
        w, ch = ths[j] - ths[i], rs[j] - rs[i]
        need(ch != 0, len(set(rs)) >= 4)

        def over(q):
            q = F(q)
            return float(q) / math.pi, f"{m(q.numerator)}/{'π' if q.denominator == 1 else f'({q.denominator}π)'}"
        return number(rng, f"The table gives values of the polar function r = f(θ). What is the average rate of change of r with respect to θ from θ = {pi(ths[i])} to θ = {pi(ths[j])}?", over(ch / w),
                      [(ch, f"That is the change in r. Divide it by the change in θ, {pi(w)}."), (over(-ch / w), "Subtract the earlier value of r from the later one."), ((float(ch * w) * math.pi, pi(ch * w)), "Divide by the change in θ. Do not multiply."), (over(F(rs[j] + rs[i]) / w) if rs[i] + rs[j] else None, "The two values of r are subtracted, not added."), (over(F(rs[j]) / ths[j]) if rs[j] and F(rs[j]) / ths[j] != ch / w else None, "Use the changes in r and in θ, not the last values."), (over(2 * ch / w), f"The change in θ is {pi(w)}."), (over(ch / w / 2), f"The change in θ is {pi(w)}.")],
                      f"r changes by {m(rs[j])} − {bracket(rs[i])} = {m(ch)} while θ changes by {pi(w)}. The rate is {m(ch) + '/(' + pi(w) + ') = ' if pi(w) != 'π' else ''}{over(ch / w)[1]} per radian.", sub="polar_rates", tags=["polar", "rates", "table"], est=80, stim=st(rs))
    if d == "medium":
        neg = rng.random() < 0.6
        down = rng.random() < 0.5
        size = sorted(rng.sample(range(1, 11), 5))
        rs = [(-1 if neg else 1) * v for v in size]
        rs.sort(reverse=down)
        away = abs(rs[-1]) > abs(rs[0])
        way = "decreasing" if down else "increasing"
        return grid(rng, "The table gives values of the polar function r = f(θ), which has no turning point between them. What happens as θ increases?", [f"r is {way}", f"r is {'increasing' if down else 'decreasing'}"], [f"{'farther from' if away else 'closer to'} the pole", f"{'closer to' if away else 'farther from'} the pole"],
                    lambda x, y: {(True, False): f"The distance from the pole is |r|, which goes from {abs(rs[0])} to {abs(rs[-1])}.", (False, True): f"r goes from {m(rs[0])} to {m(rs[-1])}.", (False, False): f"r goes from {m(rs[0])} to {m(rs[-1])}, and the distance |r| from {abs(rs[0])} to {abs(rs[-1])}."}[x, y],
                    f"r goes from {m(rs[0])} to {m(rs[-1])}, so it is {way}. The distance from the pole is |r|, which goes from {abs(rs[0])} to {abs(rs[-1])}.", join="{0}, and the point moves {1}.", sub="polar_rates", tags=["polar", "rates", "table"], est=90, stim=st(rs))
    if rng.random() < 0.5:
        s = rng.choice([1, -1])
        inner = sorted(rng.sample(range(1, 10), 3))
        k = rng.choice([1, 2, 3])
        far = rng.random() < 0.5                                       # |r| has its greatest value in the middle
        top = inner[2] if far else inner[0]
        rest = [v for v in inner if v != top]
        rs = [s * v for v in [rest[0], (rest[0] + top) / 2, top, (rest[1] + top) / 2, rest[1]]]
        rs = [F(v).limit_denominator(2) for v in rs]
        mid = rs[2]
        rising = rs[1] > rs[0]
        kind = "maximum" if rising else "minimum"
        return ask(rng, f"The table gives values of the polar function r = f(θ), which is {'increasing' if rising else 'decreasing'} from θ = 0 to θ = {pi(ths[2])} and {'decreasing' if rising else 'increasing'} from there to θ = {pi(ths[4])}. What does this say about the point on the graph at θ = {pi(ths[2])}?",
                   f"r has a relative {kind} there, and the point is {'farther from' if far else 'closer to'} the pole than the points near it.",
                   [(f"r has a relative {kind} there, and the point is {'closer to' if far else 'farther from'} the pole than the points near it.", f"The distance is |r|: {n_(abs(rs[1]))}, then {n_(abs(rs[2]))}, then {n_(abs(rs[3]))}."), (f"r has a relative {'minimum' if rising else 'maximum'} there, and the point is {'farther from' if far else 'closer to'} the pole than the points near it.", f"r is {n_(rs[1])}, then {n_(rs[2])}, then {n_(rs[3])}."),
                    (f"r has a relative {'minimum' if rising else 'maximum'} there, and the point is {'closer to' if far else 'farther from'} the pole than the points near it.", f"r is {n_(rs[1])}, then {n_(rs[2])}, then {n_(rs[3])}. The distance from the pole is |r|.")],
                   f"r changes from {'increasing to decreasing' if rising else 'decreasing to increasing'}, which makes a relative {kind}. The distance from the pole is |r|: {n_(abs(rs[1]))}, {n_(abs(rs[2]))}, {n_(abs(rs[3]))}.", sub="polar_rates", tags=["polar", "rates", "extrema"], est=120, stim=st(rs))
    i = rng.randint(0, 3)
    rs = [rng.randint(-6, 12) for _ in ths]
    parts = rng.choice([2, 3, 4])
    part = rng.randint(1, parts - 1)
    fr = F(part, parts)
    t = ths[i] + fr * step
    ch = rs[i + 1] - rs[i]
    ans = rs[i] + fr * ch
    need(ch != 0, ans.denominator in (1, 2, 4), abs(ch) > 2)
    return number(rng, f"The table gives values of the polar function r = f(θ). Use the average rate of change of r from θ = {pi(ths[i])} to θ = {pi(ths[i + 1])} to estimate f({pi(t)}). What is the estimate?", ans,
                  [(rs[i + 1] - fr * ch, f"Start from the value at θ = {pi(ths[i])}, and count the rate {m(fr)} of the way.") if fr != F(1, 2) else (rs[i] - fr * ch, "Check the sign of the change."), (fr * ch, f"That is the change in r. Add it to f({pi(ths[i])}) = {m(rs[i])}."), (F(rs[i] + rs[i + 1], 2), "That is the estimate for the middle of the interval.") if fr != F(1, 2) else (rs[i], f"That is f({pi(ths[i])})."), (rs[i], f"That is f({pi(ths[i])})."), (rs[i + 1], f"That is f({pi(ths[i + 1])})."), (rs[i] + ch * (fr + 1), f"{pi(t)} is only {m(fr)} of the way to the next value."), (rs[i] - fr * ch, "Check the sign of the change.")],
                  f"{pi(t)} is {m(fr)} of the way from {pi(ths[i])} to {pi(ths[i + 1])}. r changes by {m(ch)} on the way, so the estimate is {m(rs[i])} + {m(fr)}·{bracket(ch)} = {n_(ans)}.", sub="polar_rates", tags=["polar", "rates", "table"], est=120, stim=st(rs))


@labeled("polar_graphs")
def pd_quadrant(rng, d):
    """[3.13.A.1, 3.14.A.2] Where the points of a polar graph lie, for part of the domain."""
    names, quads = [("0", "π/2"), ("π/2", "π"), ("π", "3π/2"), ("3π/2", "2π")], ["I", "II", "III", "IV"]
    q = rng.randrange(4)
    a, b = names[q]
    if d == "easy":
        neg = rng.random() < 0.6
        right = quads[(q + 2) % 4] if neg else quads[q]
        note = lambda k: (f"The terminal ray of θ is in this quadrant, but r is negative, so the points lie on the opposite side of the pole." if neg and k == quads[q] else "r is positive, so the points lie on the terminal ray of θ itself, not on the opposite side of the pole." if not neg and k == quads[(q + 2) % 4] else
                         f"The terminal ray of θ is in Quadrant {quads[q]}. " + ("A negative r leads to the opposite quadrant, not to a neighboring one." if neg else "Because r is positive, the points are on that ray."))
        return ask(rng, f"For {a} < θ < {b}, the polar function r = f(θ) is {'negative' if neg else 'positive'}. In which quadrant are the points (f(θ), θ)?", f"Quadrant {right}", [(f"Quadrant {k}", note(k)) for k in quads if k != right],
                   f"For these θ the terminal ray is in Quadrant {quads[q]}. " + (f"Because r is negative, the points are on the opposite ray, in Quadrant {right}." if neg else "Because r is positive, the points are on that ray."), sub="polar_graphs", tags=["polar", "negative-r"], est=60)
    if d == "medium":
        A, fn = rng.randint(2, 9), rng.choice(["sin", "cos"])
        k = 2
        # r = A sin 2θ or A cos θ, A sin θ
        form = rng.choice(["2", "1"])
        if form == "2":
            fn = "sin"
            sign = 1 if q in (0, 2) else -1
            f = f"{A} sin(2θ)"
            why = f"For {a} < θ < {b}, 2θ lies between {pi(F(q))} and {pi(F(q + 1))}, where the sine is {'positive' if sign > 0 else 'negative'}."
        else:
            sign = (1 if q in (0, 1) else -1) if fn == "sin" else (1 if q in (0, 3) else -1)
            f = f"{A} {fn} θ"
            why = f"For {a} < θ < {b}, {fn} θ is {'positive' if sign > 0 else 'negative'}."
        right = quads[q] if sign > 0 else quads[(q + 2) % 4]
        note = lambda k_: ("That is where the terminal ray of θ is. There r is negative, so the points are on the opposite side of the pole." if sign < 0 and k_ == quads[q] else "r is positive there, so the points are on the terminal ray of θ." if sign > 0 and k_ == quads[(q + 2) % 4] else f"The terminal ray of θ is in Quadrant {quads[q]}, and the points lie on it or on the opposite ray.")
        return ask(rng, f"In which quadrant is the part of the graph of the polar function r = {f} for {a} < θ < {b}?", f"Quadrant {right}", [(f"Quadrant {k_}", note(k_)) for k_ in quads if k_ != right],
                   why + (f" So r is positive and the points are in Quadrant {right}." if sign > 0 else f" So r is negative, and the points are on the opposite side of the pole, in Quadrant {right}."), sub="polar_graphs", tags=["polar", "negative-r"], est=100)
    fn, A = rng.choice(["sin", "cos"]), rng.choice([1, 2, 3])
    kind = rng.choice(["1/2", "√3/2", "√2/2"])
    sgn = rng.choice([1, -1])
    co = {"1/2": (A, 2 * A, ""), "√3/2": (A, 2 * A, "√3"), "√2/2": (A, 2 * A, "√2")}[kind]
    first = f"{co[0] if co[0] > 1 or not co[2] else ''}{co[2]}"
    f = f"{first} {'+' if sgn > 0 else '−'} {co[1]} {fn} θ"
    deg = {("sin", "1/2"): (30, 150), ("sin", "√3/2"): (60, 120), ("sin", "√2/2"): (45, 135), ("cos", "1/2"): (60, 300), ("cos", "√3/2"): (30, 330), ("cos", "√2/2"): (45, 315)}
    low = {("sin", "1/2"): (210, 330), ("sin", "√3/2"): (240, 300), ("sin", "√2/2"): (225, 315), ("cos", "1/2"): (120, 240), ("cos", "√3/2"): (150, 210), ("cos", "√2/2"): (135, 225)}
    E_ = lambda v: pi(F(v, 180))
    # r < 0: sgn > 0 → fn θ < −kind (inside low); sgn < 0 → fn θ > kind
    J = lambda t: f"{E_(t[0])} < θ < {E_(t[1])}"
    O = lambda t: f"0 ≤ θ < {E_(t[0])} or {E_(t[1])} < θ < 2π"
    if sgn > 0:
        right, sat = J(low[(fn, kind)]), f"{fn} θ < −{kind}"
        t = low[(fn, kind)]
        flip_, swap = O(t), J(deg[(fn, kind)]) if fn == "sin" else O(deg[(fn, kind)])
        swap_note = f"There {fn} θ is greater than {kind}, so r is positive."
    else:
        t = deg[(fn, kind)]
        right, sat = (J(t), f"{fn} θ > {kind}") if fn == "sin" else (O(t), f"{fn} θ > {kind}")
        flip_, swap = (O(t) if fn == "sin" else J(t)), J(low[(fn, kind)])
        swap_note = f"There {fn} θ is less than −{kind}, so r is positive."
    other = "cos" if fn == "sin" else "sin"
    cross = J(low[(other, kind)]) if sgn > 0 else (J(deg[(other, kind)]) if other == "sin" else O(deg[(other, kind)]))
    return ask(rng, f"The graph of the polar function r = {f} has an inner loop, traced where r is negative. For which values of θ in 0 ≤ θ < 2π is r negative?", right,
               [(flip_, "There r is positive, or 0 at the ends."), (swap, swap_note), (cross, f"That goes with the {'cosine' if other == 'cos' else 'sine'}. This function has the {'sine' if fn == 'sin' else 'cosine'}.")],
               f"r < 0 means {sat}. {fn} θ = {'−' if sgn > 0 else ''}{kind} at θ = {E_(t[0])} and θ = {E_(t[1])}, and the inequality holds {'between' if right == J(t) else 'outside'} them.", sub="polar_graphs", tags=["polar", "negative-r", "inequalities"], est=130)


# =========================================================================== questions written by hand
def _one(name, difficulty, skill, sub_, prompt, right, wrong, why, seconds=75):
    return {"id": name, "difficulty": difficulty, "seconds": seconds, "questions": [(skill, sub_, prompt, right, wrong, why)]}


SETS = {"apprecalc": [
    # 1.1, 1.2
    _one("filling-a-vase", "medium", "rates_of_change", "change_in_tandem",
         "Water runs at a constant rate into a vase that is narrow at the bottom and gets wider and wider toward the top. Which describes the height h of the water as a function of the time t?",
         "h is increasing, and its graph is concave down",
         [("h is increasing, and its graph is concave up", "That would fit a vase that gets narrower toward the top. Here the same amount of water raises the level by less and less."),
          ("h is increasing, and its graph is a straight line", "That would need a vase that is equally wide all the way up."),
          ("h is increasing at first and decreasing after that", "The water keeps running in, so the level never falls. It only rises more slowly.")],
         "In each second the same amount of water comes in, but it spreads over a wider and wider surface. The level still rises, by smaller and smaller steps: the rate of change of h decreases."),
    _one("gliding-to-a-stop", "easy", "rates_of_change", "change_in_tandem",
         "A skater stops pushing and glides to a stop. In each second she covers less distance than in the second before. Which list could be her total distance, in feet, after 0, 1, 2, 3 and 4 seconds?",
         "0, 8, 14, 18, 20",
         [("0, 5, 10, 15, 20", "Here she covers 5 feet in every second, so she does not slow down."),
          ("0, 2, 6, 12, 20", "Here she covers 2, 4, 6 and 8 feet: more in each second, not less."),
          ("20, 18, 14, 8, 0", "The total distance covered cannot get smaller.")],
         "The changes are 8, 6, 4 and 2. The distance keeps growing, by less in each second.", 60),
    _one("negative-rate", "easy", "rates_of_change", "rate_at_a_point",
         "The temperature T of the air is a function of the height h above the ground. The rate of change of T with respect to h is negative at every height. What does this mean?",
         "When h increases, T decreases, and when h decreases, T increases",
         [("T is below zero at every height h above the ground", "The rate is negative, not the temperature. A temperature of 80 degrees can be falling too."),
          ("When h decreases, T decreases as well", "A negative rate means that the two quantities change in opposite directions."),
          ("T decreases by the same amount for each foot that h increases", "That would need a constant rate. The rate is negative, but it may be different at different heights.")],
         "A positive rate of change means that two quantities rise together and fall together. A negative one means that one rises when the other falls.", 60),
    # 1.13
    _one("frame-around-a-photo", "easy", "function_models", "model_selection",
         "A square photo with sides of s inches is set in a frame that is 2 inches wide on every side. The area covered by the photo and the frame together is a function of s. What type of function is it, and why?",
         "Quadratic, because the area is a product of two lengths that both depend on s",
         [("Linear, because each side grows by the same 4 inches", "The side s + 4 is linear in s, but the area is that side times itself."),
          ("Cubic, because three lengths, s and two frame widths, are involved", "An area is a product of two lengths. A volume would be a product of three."),
          ("Exponential, because the side is multiplied by itself", "In an exponential function the variable is the exponent. Here s is in the base: (s + 4)².")],
         "Each side of the whole square is s + 4 inches long, so the area is (s + 4)² = s² + 8s + 16. Areas often lead to quadratic functions and volumes to cubic ones.", 60),
    _one("ferry-riders", "medium", "function_models", "model_selection",
         "The number of people on a ferry is written down every hour. It climbs to a single highest value at 1 p.m. and then falls again, in about the same way as it climbed. Which type of function is the best first choice for a model?",
         "Quadratic, because the data are roughly symmetric about one maximum",
         [("Linear, because the number changes by some amount in every hour", "A linear function keeps rising or keeps falling. It has no highest value in the middle of the day."),
          ("Exponential, because the number grows quickly before 1 p.m.", "An exponential function has no maximum: it never turns from rising to falling."),
          ("Cubic, because the number both rises and falls during the day", "One turn is enough for a parabola. A cubic with a highest point would also have a lowest point and rise again.")],
         "A parabola that opens downward has one maximum and is symmetric about it. That is the shape of these data."),
    _one("water-use-forecast", "medium", "function_models", "domain_of_a_model",
         "For ten months a town's water use grew by about 0.3 million gallons from each month to the next. An engineer models it with a linear function and uses the model to predict the water use in month 30. What does this prediction assume?",
         "The use goes on growing by about the same amount each month after month 10",
         [("The use grew by exactly 0.3 million gallons in each of the first ten months", "A model may describe the data only roughly. The prediction is about later months."),
          ("The use goes on growing by about the same percent each month after month 10", "Equal percents would lead to an exponential model, not to a linear one."),
          ("The use in month 30 is the average of the values from the first ten months", "The model uses the trend of the data. It does not predict their average.")],
         "A linear model has a constant rate of change. Using it far beyond the data assumes that nothing changes this rate, which may or may not be so."),
    _one("buses-for-a-trip", "easy", "function_models", "domain_of_a_model",
         "A school rents buses that hold 44 students each. The function B(n) = n/44 models the number of buses for n students, and B(310) is about 7.05. How many buses should the school rent for 310 students?",
         "8, because with 7 buses some students would be left without a seat",
         [("7, because 7.05 is closer to 7 than to 8", "Seven buses hold only 308 students. Here the setting decides how to round, not the usual rule."),
          ("7.05, because that is the value of the model", "A number of buses is a whole number, so the range of the model has to be restricted."),
          ("9, because every value of the model is rounded up by one more to be safe", "Eight buses already hold 352 students.")],
         "Seven buses hold 7·44 = 308 students, 2 too few. The outputs of this model have to be rounded up to a whole number.", 60),
    _one("elevator-ride", "medium", "function_models", "piecewise_models",
         "An elevator goes up at a constant speed for 12 seconds, stands still for 10 seconds and then goes down at a constant speed for 18 seconds. Which type of model fits its height as a function of time over all 40 seconds?",
         "A piecewise-defined function with three linear rules",
         [("A quadratic function whose graph opens downward", "A parabola has no level part, and its steepness changes all the time. Here the speed is constant in each part."),
          ("A single linear function with a negative slope", "One line cannot go up, stay level and go down."),
          ("A polynomial function of degree 3, one degree for each part", "The degree does not count parts. A cubic curve has no straight stretches and no corners.")],
         "The height behaves differently on three intervals, and on each of them its rate of change is constant: first positive, then 0, then negative."),
    _one("river-level", "hard", "function_models", "model_selection",
         "Over one week the level of a river rises, falls, rises and falls again, smoothly and without a break. What is the least degree that a polynomial function with this behavior can have?",
         "4",
         [("2", "A polynomial of degree 2 turns only once, from rising to falling or from falling to rising."),
          ("3", "A polynomial of degree 3 turns at most twice. This level turns three times."),
          ("5", "Degree 5 is possible, but a lower degree is enough: a polynomial of degree n can turn n − 1 times.")],
         "The level turns three times: from rising to falling, to rising, and to falling. A polynomial of degree n has at most n − 1 local extrema, so three of them need a degree of at least 4.", 90),
    _one("five-points", "hard", "function_models", "model_selection",
         "A data set has five points with five different x-values. Which statement must be true?",
         "There is a polynomial function of degree 4 or less whose graph passes through all five",
         [("There is exactly one polynomial function whose graph passes through all five", "There is only one of degree 4 or less, but there are infinitely many of higher degree."),
          ("There is a quadratic function whose graph passes through all five", "Three points fix a quadratic function. The other two are on its graph only by chance."),
          ("Every polynomial function through all five has a degree of 5 or more", "Degree 4 is always enough, and if the points are on a line, degree 1 is.")],
         "n + 1 points with different x-values can always be joined by a polynomial of degree n or less: two points by a line, three by a parabola or a line, five by a polynomial of degree 4 or less.", 90),
    # 2.3, 2.6, 2.7, 2.14
    _one("highest-on-an-interval", "medium", "exponential", "features",
         "The function f(x) = a·bˣ, with a > 0 and b > 1, is defined only for 0 ≤ x ≤ 4. Where does f have its greatest value?",
         "At x = 4, because f is increasing on the whole interval",
         [("Nowhere, because an exponential function has no extrema", "That is so when x can be any real number. On a closed interval the greatest value is at one of the ends."),
          ("At x = 0, because a is the greatest value of a·bˣ", "a is the value at x = 0. Each step to the right multiplies it by b, which is greater than 1."),
          ("At x = 2, in the middle, where the graph has its vertex", "The graph of an exponential function has no vertex. It never turns.")],
         "An exponential function with a > 0 and b > 1 only rises. So on a closed interval its least value is at the left end and its greatest at the right end."),
    _one("doses-for-a-clinic", "medium", "exp_log_models", "model_validation",
         "A clinic uses a model to predict how many doses of a medicine it will need each month. Doses that are left over can be used the next month, but running out would put patients at risk. What kind of error in the model is preferable here?",
         "Overestimates, because a few extra doses do less harm than a shortage",
         [("Underestimates, because they keep the number of doses to be bought low", "If the model predicts too few doses, the clinic can run out, which is the greater danger."),
          ("Neither, because a good model leaves no residuals at all", "Almost every model of real data has errors. The question is which direction does less harm."),
          ("Either kind, because only the size of an error matters", "In this setting the two directions have different consequences.")],
         "The context decides which errors are worse. A prediction that is too high costs little here. One that is too low could leave patients without medicine."),
    _one("spreading-spill", "easy", "function_composition_inverses", "composition",
         "The radius of a round puddle, in feet, t minutes after a leak starts is r(t). The area of a circle with the radius r, in square feet, is A(r). What does A(r(t)) give?",
         "The area of the puddle t minutes after the leak starts",
         [("The radius of the puddle when its area is t square feet", "The output of A is an area, and the input of r is a time, not an area."),
          ("The area of a circle whose radius is t feet", "That is A(t). Here the input of A is r(t), the radius after t minutes."),
          ("The time at which the puddle has the area A", "The composition starts with a time and ends with an area, not the other way around.")],
         "t is a time. The function r turns it into a radius, and A turns that radius into an area. The composition links the area to the time directly.", 50),
    _one("tree-on-a-log-model", "medium", "logarithms", "log_models",
         "The height of a tree, in feet, is modeled by H(t) = 3 + 8 ln t, where t is its age in years, for 1 ≤ t ≤ 50. What does the model say about the growth of the tree?",
         "The tree grows every year, but by less and less",
         [("The tree grows by 8 feet every year", "That would be the linear model 3 + 8t. Here ln t, not t, is multiplied by 8."),
          ("The tree grows by more and more every year", "That would fit an exponential model. A logarithmic function with a positive factor is concave down."),
          ("The tree stops growing once it is 11 feet tall", "3 + 8 is the height when ln t = 1, at an age of about 2.7 years. A logarithm has no greatest value.")],
         "ln t increases as t increases, and its graph is concave down, so the rate of change decreases. The model keeps growing, slowly, for as long as it is used."),
    # 3.1, 3.7
    _one("which-is-periodic", "easy", "sinusoidal_functions", "periodic",
         "Which of these quantities is best modeled by a periodic function of time?",
         "The angle of a clock's pendulum from the vertical while the clock runs",
         [("The distance a car has covered while it travels at a constant speed", "That distance only grows. It never comes back to an earlier value."),
          ("The height of a candle while it burns from its full length to a stub", "That height only falls. Its values are not repeated."),
          ("The number of pages a printer has printed while it runs without a pause", "That number only grows.")],
         "A periodic function repeats its values over equal lengths of the input. The pendulum passes through the same angles in the same order again and again.", 45),
    _one("valve-on-a-wheel", "medium", "sinusoidal_functions", "periodic",
         "A bicycle wheel makes one full turn every 2 seconds while the bicycle rolls at a constant speed. At t = 0.3 seconds the valve on the wheel is 5 inches above the ground and rising. What is true at t = 6.3 seconds?",
         "The valve is 5 inches above the ground and rising",
         [("The valve is 5 inches above the ground and falling", "After whole periods the height and its direction of change are both the same as before."),
          ("The valve is 15 inches above the ground and rising", "The height does not grow with each turn. It repeats."),
          ("The valve is at the same height as at t = 1.3 seconds", "From 1.3 to 6.3 seconds there are two and a half turns, so the wheel is in the opposite position.")],
         "From 0.3 to 6.3 seconds there are 6 seconds, exactly three turns. Every feature of a periodic function comes back after a whole number of periods."),
    _one("swing-model", "medium", "sinusoidal_functions", "sinusoidal_models",
         "A sinusoidal function fits the position of a playground swing very well for the first 10 seconds after a push. Nobody pushes again. Why is the model a poor choice for t = 300 seconds?",
         "The real swings get smaller, but the amplitude of the model stays the same",
         [("The outputs of a sinusoidal function grow without bound for large t", "A sinusoidal function stays between its least and its greatest value for every t."),
          ("A sinusoidal function is defined only for one period after t = 0", "Its domain is all real numbers. The question is where it describes the swing."),
          ("The period of the model becomes shorter and shorter as t increases", "The period of a sinusoidal function is constant.")],
         "Sinusoidal models are often useful only over a limited domain. Here the swing slows down and comes to rest, while the function goes on with the same amplitude forever."),
]}


# ------------------------------------------------------------------ lesson screens
SCREENS = {
    "rates_of_change": [
        ("The rate of change at a point", "A rate needs two points. To find the rate at one point, use a very small interval around it: the average rate there is close to the rate at the point. A smaller interval gives a better estimate.",
         ["From f(2.9) = 8.41 and f(3.1) = 9.61: (9.61 − 8.41)/0.2 = 6.", "Over equal steps the average rates of a quadratic function change by equal amounts.", "Divide by the change in x, not by the number of steps."]),
        ("From a story to a graph", "Ask two things about each part of the story. Does the quantity rise or fall? Does it do so faster and faster, or more and more slowly?",
         ["Rising more and more slowly: up, concave down.", "Falling more and more slowly: down, concave up.", "Not changing: a level line."])],
    "function_models": [
        ("What a model takes for granted", "A model is used only where it makes sense. Lengths and amounts are not negative, people and buses are whole numbers, and a trend may not go on beyond the data.",
         ["Domain: set each length or amount ≥ 0 and solve for x.", "A box made from a sheet w wide: 0 < x < w/2.", "Rounding: the setting decides. 7.05 buses means 8.", "Different rules on different intervals: a piecewise-defined function."]),
        ("Inverse proportion and regression", "If the product of two quantities is constant, y = k/x. If y is inversely proportional to the square of x, y = k/x². When only data are given, a calculator finds the model of the chosen type that fits best.",
         ["Three times the distance, with a square: 1/9 as much.", "Regression: enter the lists, choose linear, quadratic, cubic or quartic, then use the equation without rounding it first.", "Residual: actual value minus predicted value."])],
    "function_composition_inverses": [
        ("Compositions from graphs, and in reverse", "For f(g(3)), go to the graph of g at x = 3 and read g(3). Take that number to the graph of f. To take a function apart, ask which step is done last: that is the outside function.",
         ["√(5x + 2): the root is last, so f(x) = √x and g(x) = 5x + 2.", "A parabola has an inverse only on one side of its vertex.", "The inverse of (x − 3)² for x ≥ 3 is 3 + √x."])],
    "exp_log_models": [
        ("Undo the steps in the opposite order", "The inverse of y = a·b^(x + h) + k: subtract k, divide by a, take the logarithm, subtract h. For a logarithm the power takes the place of the logarithm.",
         ["f(x) = 3 log₂(x − 1) + 4 has f⁻¹(x) = 2^((x − 4)/3) + 1.", "An equation such as e^(0.3x) = 8 − x is solved on a graph: find where the two curves meet.", "Exponential and logarithmic regressions work like the polynomial ones."])],
    "sinusoidal_functions": [
        ("Shift and frequency", "In a·sin(b(θ + c)) + d the graph is shifted by −c. Take b out before you read c: sin(2θ − π/3) = sin(2(θ − π/6)) is shifted by π/6. The frequency is 1 ÷ period, or b/(2π).",
         ["Periodic: f(x + k) = f(x) for every x. The least such k > 0 is the period.", "cos θ = sin(θ + π/2).", "Where the sine is positive its graph is concave down; where it is negative, concave up."]),
        ("Secant, cosecant, cotangent", "sec θ = 1/cos θ, csc θ = 1/sin θ, cot θ = cos θ/sin θ. Each has a vertical asymptote where its denominator is 0.",
         ["sec θ and csc θ are never between −1 and 1.", "sec x = 2 means cos x = 1/2.", "The cotangent decreases between its asymptotes; the tangent increases."])],
    "inverse_trig_equations": [
        ("Inequalities and all solutions", "First solve the equation: it gives the ends of the intervals. Then test one angle between them. Without a given interval, add whole periods: 2πk for sine and cosine, πk for tangent.",
         ["sin x > 1/2 in one turn: π/6 < x < 5π/6.", "cos x = 1/2: x = π/3 + 2πk or x = 5π/3 + 2πk.", "sin(3x) = 1: 3x = π/2 + 2πk, so x = π/6 + 2πk/3."])],
    "polar_functions": [
        ("Complex numbers and rates of r", "The number a + bi is the point (a, b), or (r cos θ) + (r sin θ)i. The average rate of change of r is the change in r divided by the change in θ, with the sign of r kept.",
         ["2√3 + 2i: r = √(12 + 4) = 4 and θ = π/6.", "r negative with θ in Quadrant II: the point is in Quadrant IV.", "r from −2 to −5: r decreases, but the point moves away from the pole."])],
    "rational_asymptotes": [
        ("What happens for large x", "For large x, positive or negative, only the leading terms count. Divide the leading term on top by the leading term below: what is left shows the end behavior.",
         ["(6x² + 5)/(2x² − x): 6x²/(2x²) = 3, so y = 3 is a horizontal asymptote.", "(4x + 1)/(x² + 9): 4x/x² = 4/x, so y = 0 is a horizontal asymptote.", "(2x³ + 1)/(x − 4): 2x³/x = 2x². The graph ends like a parabola and has no asymptote that is a line."]),
        ("Slant asymptotes", "If the degree on top is exactly one more than below, divide. The quotient is a line, and it is the slant asymptote. The remainder divided by the denominator shows on which side of the line the graph runs.",
         ["(2x² + 3x + 4)/(x + 1) = 2x + 1 + 3/(x + 1): the slant asymptote is y = 2x + 1.", "For large positive x the part 3/(x + 1) is positive, so the graph is just above the line."])],
    "unit_circle_trig": [
        ("Angles and turns", "An angle in standard position starts on the positive x-axis. Positive angles turn counterclockwise, negative ones clockwise. In radians the angle is the length of the arc divided by the radius.",
         ["An arc of 6 on a circle of radius 4: 6/4 = 1.5 radians.", "Angles that differ by 2π, 4π, … share a terminal ray: 17π/4 − 4π = π/4.", "One radian is a little less than 60°."]),
        ("The tangent is a slope", "The terminal ray of θ goes from (0, 0) through (cos θ, sin θ). Its slope is sin θ divided by cos θ, and that is tan θ. Every point (x, y) on the ray gives the same quotient y/x.",
         ["The ray through (−3, 6) has tan θ = 6/(−3) = −2.", "tan(π/4) = 1, tan(π/3) = √3 and tan(π/6) = √3/3.", "At θ = π/2 the ray is vertical, and tan θ is not defined."])],
    "trig_identities": [
        ("Rewriting an expression", "Write everything with sine and cosine first. Then look for sin²θ + cos²θ, or for the pattern of a sum or double-angle identity. Read the identities in both directions.",
         ["cos 2θ = cos²θ − sin²θ = 2cos²θ − 1 = 1 − 2sin²θ.", "sin x + cos x · cot x = (sin²x + cos²x)/sin x = csc x.", "cos(π/4) cos(π/12) − sin(π/4) sin(π/12) = cos(π/3) = 1/2.", "cos(α + β) has a minus sign between the products, and cos(α − β) has a plus sign."])],
}


# The families without a calculator are dealt in the lessons with the older ones (FAMILIES in precalc_topics.py and
# precalc_gen.py). Those that need one are dealt here, into the practice bank only.
COURSE = {"apprecalc": [
    ("polynomials", cx_extrema, 3), ("function_models", cx_regression, 3),
    ("exp_log_models", cx_exp_log_regression, 3), ("exp_log_models", cx_solve, 3),
    ("sinusoidal_functions", cx_sinusoid, 3), ("inverse_trig_equations", cx_trig, 3),
]}
