"""Math types for testing points of the SAT suite that had too few questions, most of them read from a
graph: Appendix B of the assessment framework (version 4, September 2026) asks for the graph of a line,
a parabola or an exponential function in and out of a context, for regions of the plane, for dot plots,
histograms and box plots, and for models fitted to a scatterplot. ``content/coverage/*-math.json`` lists
the points and the types that test them; ``exam_plans.py`` leaves out of a PSAT what its column leaves out.

Only the tests of the suite have these types (generate_content.Builder.family_fns). The contract is that of
math_gen.py. The answers are worked out again from the prompt and the figure by
``tools/tests/suite_math_solver.py``.
"""
from __future__ import annotations

import itertools
import math
import statistics
from fractions import Fraction as F

from . import figures as fg, psat_math
from .math_gen import (NAMES, _chances, _dec, _is, _lin, _low, _m, _numeric_mc, _pm, _put, _rounded, _table, _text_mc, _undo)
from .util import bracket as _b, count as _count, factor as _factor, factors as _factors, joined as _joined, num_str, ordinal, plugged as _plugged, shifted as _sh, term as _t


def _fig(f):
    return fg.stimulus(f)


def _plane(lines=(), points=(), regions=(), size=10, caption="", step=2, **kw):
    """Lines and points in the xy-plane, from −size to size on both axes."""
    fig = fg.graph(caption, "x", "y", (-size, size, step), (-size, size, step), lines=lines, points=points, regions=regions, **kw)
    if regions and len(lines) == 1:                                       # the boundary: a line without a name has no style in the description
        fig["alt"] = fig["alt"].replace("The line runs", f"The {'dashed' if lines[0].get('dashed') else 'solid'} line runs", 1)
    return _fig(fig)


def _straight(label, m, b, size=10, **style):
    """The line y = mx + b as far as it runs inside the square."""
    ends = sorted({(x, m * x + b) for x in (-size, size) if abs(m * x + b) <= size}
                  | {(F(y - b) / m, y) for y in (-size, size) if m and abs(F(y - b) / m) <= size})
    (x0, y0), (x1, y1) = ends[0], ends[-1]
    return fg.line(label, [(round(float(x0), 2), round(float(y0), 2)), (round(float(x1), 2), round(float(y1), 2))], arrows="both", **style)


def _short(v):
    """A number as a decimal, cut to two places where it does not end, with commas: 3.2, 5.33, 1,200."""
    v = F(v)
    return _m(int(v)) if abs(v) < 1000 and v.denominator == 1 else f"{_m(int(v)) if v < 0 else format(int(v), ',')}" if v.denominator == 1 else _m(_rounded(v, 2))


class _Again(Exception):
    """The numbers drawn leave fewer than three wrong answers."""


def _fresh(fn):
    """Draw again where the wrong answers coincide."""
    def family(rng, d):
        for _ in range(60):
            try:
                return fn(rng, d)
            except _Again:
                pass
        raise RuntimeError(f"{fn.__name__} {d}: no three wrong answers in 60 draws")
    family.__name__, family.__qualname__, family.__module__, family.__doc__ = fn.__name__, fn.__qualname__, fn.__module__, fn.__doc__
    return family


def _mc(rng, prompt, right, wrong, sub, why, tags, stim=None, est=85, kind="multiple_choice", fmt=num_str):
    """Statements or expressions as options; numbers go through math_gen's _numeric_mc."""
    if len({w for w, _ in wrong} - {right}) < 3:
        raise _Again
    if isinstance(right, str):
        return _text_mc(rng, prompt, right, wrong, subskill=sub, explanation=why, tags=tags, stimulus=stim, est=est, qtype=kind, verify=right)
    return _numeric_mc(rng, prompt, right, wrong, subskill=sub, explanation=why, tags=tags, stimulus=stim, est=est, qtype=kind, fmt=fmt, verify=f"val={num_str(right)}")


# ------------------------------------------------------------------ linear equations
# what falls or rises; the two axes; the start, the rate, the end; "How many ... each ...?"
_DOWN = [("the amount of water in a tank", "Water (gallons)", "Time (minutes)", "gallons", "minute", "the tank starts to drain", "the tank is empty", "drain from the tank"),
         ("the number of pages Hana has left to read", "Pages left", "Time (days)", "pages", "day", "Hana starts the book", "Hana finishes the book", "does Hana read"),
         ("the fuel in the tank of a generator", "Fuel (liters)", "Time (hours)", "liters", "hour", "the generator is switched on", "the generator runs out of fuel", "does the generator use"),
         ("the balance of a gift card", "Balance (dollars)", "Visits to the shop", "dollars", "visit", "the card is first used", "the card has no money left", "does the card lose")]
_UP = [("the cost of renting a boat", "Cost (dollars)", "Time (hours)", "dollars", "hour", "a fixed fee", "are added to the cost"),
       ("the height of a stack of trays", "Height (cm)", "Trays added", "centimeters", "tray", "the height of the first trays", "are added to the height"),
       ("the amount of money Omar has saved", "Savings (dollars)", "Time (weeks)", "dollars", "week", "what he had at the start", "does Omar save")]


def sg_line_context(rng, d):
    """The graph of a linear function in a context: a point or an intercept, the rate, a value off the graph."""
    top = rng.choice([40, 60, 80, 100, 120])
    step = top // 5
    if d == "easy":
        what, yl, xl, unit, per, start, end, _ = rng.choice(_DOWN)
        rate = step * rng.choice([1, 2]) // 2
        b = step * rng.randint(3, 5)
        if F(b, rate) > 10 or F(b, rate).denominator != 1:
            return sg_line_context(rng, d)
        x1 = b // rate
        fig = _fig(fg.graph("", xl, yl, (0, 10, 1), (0, top, step), lines=[fg.line("", [(0, b), (x1, 0)])]))
        lead = f"The graph shows {what} after x {per}s."
        if rng.random() < 0.5:
            right = f"There are {b} {unit} at first."
            return _mc(rng, f"{lead} What is the best interpretation of the y-intercept of the graph?", right,
                       [(f"There are {b} {unit} after one {per}.", f"The y-intercept belongs to x = 0, not to x = 1."),
                        (f"It takes {b} {per}s until {end}.", f"That time is the x-intercept, {_count(x1, per + 's')}."),
                        (f"The amount falls by {b} {unit} each {per}.", f"The slope gives the change for each {per}: {rate} {unit}.")],
                       "slope_intercept", f"The y-intercept, (0, {b}), is the value at x = 0, when {start}: {b} {unit}.", ["linear", "graph", "interpret"], fig)
        right = f"After {_count(x1, per + 's')}, {end}."
        return _mc(rng, f"{lead} What is the best interpretation of the x-intercept of the graph?", right,
                   [(f"There are {x1} {unit} when {start}.", f"At x = 0 the graph shows {b}, not {x1}."),
                    (f"The amount falls by {x1} {unit} each {per}.", f"The slope gives the change for each {per}: {rate} {unit}."),
                    (f"After {_count(b, per + 's')}, {end}.", f"{b} is the value of y at x = 0. The x-intercept is ({x1}, 0).")],
                   "slope_intercept", f"At the x-intercept, ({x1}, 0), the amount is 0. That is after {_count(x1, per + 's')}, when {end}.", ["linear", "graph", "interpret"], fig)
    down = rng.random() < 0.5
    rate = rng.choice([v for v in range(2, 13) if v * 8 < top])
    if down:
        what, yl, xl, unit, per, start, end, verb = rng.choice(_DOWN)
        b = rate * rng.randint(9, max(9, min(16, top // rate)))
        if b > top:
            return sg_line_context(rng, d)
        slope = -rate
    else:
        what, yl, xl, unit, per, start, verb = rng.choice(_UP)
        b, slope = rng.choice([v for v in range(4, top // 2 + 1) if v + 8 * rate <= top] or [4]), rate
        if b + 8 * rate > top:
            return sg_line_context(rng, d)
    f = lambda x: b + slope * x
    xs = sorted(rng.sample(range(0, 9), 2))
    if xs[1] - xs[0] < 2:
        return sg_line_context(rng, d)
    fig = _fig(fg.graph("", xl, yl, (0, 10, 1), (0, top, step), lines=[fg.line("", [(0, b), (8, f(8))])],
                        points=[fg.point(x, f(x), f"({x}, {f(x)})") for x in xs]))
    lead = f"The graph shows {what} after x {per}s. Two points on the line are marked."
    (p, q), (u, v) = ((x, f(x)) for x in xs)
    rise = f"From x = {p} to x = {u} the value changes by {v} − {q} = {_m(v - q)}, so the rate is {_m(v - q)}/{u - p} = {_m(slope)} {unit} for each {per}."
    if d == "medium":
        ask = f"How many {unit} {verb} each {per}?"
        return _mc(rng, f"{lead} {ask}", rate,
                   [(abs(v - q), f"That is the change over {u - p} {per}s."), (F(v, u), f"This divides one value by {u}. The line does not start at 0."), (b, "That is the value at x = 0."),
                    (u - p, f"That is the number of {per}s between the two points.")], "slope_intercept", rise, ["linear", "graph", "rate"], fig)
    k = rng.randint(9, b // rate - 1) if down and b // rate - 1 >= 9 else rng.randint(10, 20)
    if down and k >= b // rate or f(k) <= 0:
        return sg_line_context(rng, d)
    return _mc(rng, f"{lead} If the value keeps changing at the same rate, what value does the function give for x = {k}?", f(k),
               [(f(8), "That is where the drawn part of the line ends, at x = 8."), (rate * k, f"This multiplies the rate by {k} but leaves out the value at x = 0, {b}."), (f(k) - slope, f"That is the value for x = {k - 1}."),
                (f(k) + slope, f"That is the value for x = {k + 1}.")], "slope_intercept", f"{rise} At x = 0 the value is {b}. So at x = {k} it is {b} {_pm(slope)}·{k} = {f(k)}.",
               ["linear", "graph", "function"], fig, 100, "multi_step_math")


def sg_line_rule(rng, d):
    """A line in the xy-plane and its equation, also in the form Ax + By = C, or a line parallel or perpendicular to it."""
    if d == "easy":
        m, b = rng.choice([-3, -2, -1, 1, 2, 3]), rng.choice([v for v in range(-6, 7) if v])
        if b == m:
            return sg_line_rule(rng, d)
        fig = _plane([_straight("", m, b)])
        return _mc(rng, "Which equation represents the line shown in the xy-plane?", f"y = {_lin(m, b)}",
                   [(f"y = {_lin(-m, b)}", f"The line {'rises' if m > 0 else 'falls'} from left to right, so its slope is {'positive' if m > 0 else 'negative'}."),
                    (f"y = {_lin(m, -b)}", f"The line crosses the y-axis at {_m(b)}, not at {_m(-b)}."), (f"y = {_lin(b, m)}", "This swaps the slope and the y-intercept.")],
                   "two_variable", f"The line crosses the y-axis at {_m(b)}. For each step of 1 to the right it goes {'up' if m > 0 else 'down'} {abs(m)}, so the slope is {_m(m)}: y = {_lin(m, b)}.",
                   ["linear", "graph", "equation"], fig)
    p, q = rng.choice([(1, 2), (1, 3), (2, 3), (3, 2), (3, 4), (1, 4), (4, 3)])
    p *= rng.choice([1, -1])
    m = F(p, q)
    b = rng.choice([v for v in range(-5, 6) if v])
    if d == "medium":
        xi = -b / m                                            # the x-intercept, where the line crosses the other axis
        if xi.denominator != 1 or abs(xi) > 9 or abs(xi) == abs(b):
            return sg_line_rule(rng, d)
        A, B = b, int(xi)                                      # x/xi + y/b = 1  ->  bx + xi·y = xi·b
        g = math.gcd(A, B) * (1 if A > 0 else -1)
        A, B, C = A // g, B // g, A * B // g
        def eq(a, c, k):
            return f"{_joined(_t(a, 'x'), _t(c, 'y'))} = {_m(k)}"
        fig = _plane([_straight("", m, b)])
        return _mc(rng, "Which equation represents the line shown in the xy-plane?", eq(A, B, C),
                   [(eq(A, -B, C), f"At x = 0 this gives y = {_m(-b)}, but the line crosses the y-axis at {_m(b)}."),
                    (eq(B, A, C) if B > 0 else eq(-B, -A, -C), f"This swaps the two intercepts: it crosses the x-axis at {_m(b)} and the y-axis at {_m(xi)}."),
                    (eq(A, B, -C), f"This crosses the axes at {_m(-xi)} and {_m(-b)}, on the other sides of 0.")],
                   "two_variable", f"The line crosses the x-axis at {_m(xi)} and the y-axis at {_m(b)}. Both points must fit: {_put(A, xi)} = {_m(C)} and {_put(B, b)} = {_m(C)}." if 1 not in (A, B) else
                   f"The line crosses the x-axis at {_m(xi)} and the y-axis at {_m(b)}. Put y = 0 and then x = 0 into the equation: it gives the same two points.",
                   ["linear", "graph", "standard-form"], fig, 95)
    rel = rng.choice(["parallel", "perpendicular"])
    m2 = m if rel == "parallel" else -1 / m
    x0 = m2.denominator * rng.choice([-2, -1, 1, 2])
    y0 = rng.choice([v for v in range(-7, 8) if v])
    c = y0 - m2 * x0
    if c in (b, 0) or abs(b + m * q) > 10:
        return sg_line_rule(rng, d)
    other = y0 - (-1 / m if rel == "parallel" else m) * x0
    fig = _plane([_straight("k", m, b)], [fg.point(0, b, f"(0, {_m(b)})"), fg.point(q, b + p, f"({q}, {_m(b + p)})")])
    return _mc(rng, f"The graph shows line k and two points on it. Line n is {rel} to line k and passes through the point ({_m(x0)}, {_m(y0)}). What is the y-coordinate of the y-intercept of line n?", c,
               [(other, f"This uses the slope of a line that is {'perpendicular' if rel == 'parallel' else 'parallel'} to line k."), (y0 + m2 * x0, f"This solves for the y-intercept with the wrong sign; it is {_m(y0)} − {_b(m2 * x0)}."),
                (b, "That is the y-intercept of line k."), (y0, "That is the y-coordinate of the given point, where x is not 0.")], "slope_intercept",
               f"Line k has a slope of {_m(p)}/{q}, so line n has a slope of {_m(m2)}. From ({_m(x0)}, {_m(y0)}), the y-intercept is {_m(y0)} − {_b(m2)}·{_b(x0)} = {_m(c)}.",
               ["linear", "graph", rel], fig, 110, "multi_step_math")


# two things that share one total; the total and the unit it is counted in
_SHARE = [("pens", "notebooks", "Mila spends exactly ${C} on pens and notebooks", "dollars", "Mila spends all of her money on pens and notebooks", "Each {0} costs ${1}", "dollars does each {0} cost"),
          ("small boxes", "large boxes", "A van is loaded with exactly {C} kilograms of small and large boxes", "kilograms", "A van is loaded with small and large boxes up to its full weight", "Each {0} weighs {1} kilograms", "kilograms does each {0} weigh"),
          ("muffins", "loaves of bread", "A baker uses exactly {C} cups of flour for muffins and loaves of bread", "cups", "A baker uses up all of his flour on muffins and loaves of bread", "Each {0} takes {1} cups of flour", "cups of flour does each {0} take"),
          ("short songs", "long songs", "A band fills exactly {C} minutes with short and long songs", "minutes", "A band fills its whole show with short and long songs", "Each {0} lasts {1} minutes", "minutes does each {0} last")]
_ONE = {"pens": "pen", "notebooks": "notebook", "small boxes": "small box", "large boxes": "large box", "muffins": "muffin", "loaves of bread": "loaf of bread", "short songs": "short song", "long songs": "long song"}


def sg_budget_line(rng, d):
    """The graph of Ax + By = C in a context: an intercept, the exchange along the line, a missing coefficient."""
    one, two, setup, unit, hidden, takes, question = rng.choice(_SHARE)
    A, B = rng.choice([(2, 3), (2, 5), (3, 4), (3, 5), (4, 5), (2, 6), (3, 6), (4, 6), (2, 4), (5, 6)])
    xi, yi = B * rng.randint(1, 5), 0
    C = A * xi
    if C % B or not 4 <= xi <= 20 or not 2 <= C // B <= 12 or xi == C // B:
        return sg_budget_line(rng, d)
    yi = C // B
    setup = setup.format(C=C)
    hx = 4 * math.ceil((xi + 1) / 4)
    hy = 2 * math.ceil((yi + 1) / 2)
    fig = _fig(fg.graph("", one[0].upper() + one[1:], two[0].upper() + two[1:], (0, hx, hx // 4), (0, hy, 2), lines=[fg.line("", [(0, yi), (xi, 0)])],
                        points=[fg.point(xi, 0, f"({xi}, 0)"), fg.point(0, yi, f"(0, {yi})")]))
    lead = f"{setup}. The graph shows the possible numbers x of {one} and y of {two}."
    if d == "easy":
        px, py, a, b = (xi, 0, one, two) if rng.random() < 0.5 else (0, yi, two, one)
        n = px or py
        return _mc(rng, f"{lead} What does the point ({px}, {py}) mean?", f"All {C} {unit} go to {n} {a}, with no {b}.",
                   [(f"All {C} {unit} go to {n} {b}, with no {a}.", f"The {n} belongs to {a}, which are counted on the {'x' if px else 'y'}-axis."), (f"Each of the {a} takes {n} {unit}.", f"{n} is a number of {a}, not of {unit}."),
                    (f"There are {n} more {a} than {b} at every point of the line.", f"This holds at ({px}, {py}) only. Other points of the line have other numbers.")], "two_variable",
                   f"At ({px}, {py}) there are {px} {one} and {py} {two}, so everything goes to {a}.", ["linear", "graph", "interpret"], fig)
    if d == "medium":
        g = math.gcd(A, B)
        up, fall = B // g, A // g
        if len({up, fall, yi}) < 3:
            return sg_budget_line(rng, d)
        return _mc(rng, f"{lead} Along the line, what happens to the number of {two} when there are {up} more {one}?", f"It goes down by {fall}.",
                   [(f"It goes down by {up}.", f"The two do not take the same amount: y falls from {yi} to 0 while x goes from 0 to {xi}."), (f"It goes up by {up}.", "The line falls, so more of one means fewer of the other."),
                    (f"It goes down by {yi}.", f"That is the change over the whole line, for {xi} more {one}.")], "two_variable",
                   f"The slope of the line is −{yi}/{xi} = {_m(-F(A, B))}. For {up} more {one}, the number of {two} falls by {fall}.", ["linear", "graph", "slope"], fig, 95)
    known, kn, asked, across, up, val = (one, A, two, xi, yi, B) if rng.random() < 0.5 else (two, B, one, yi, xi, A)
    return _mc(rng, f"{hidden}. The graph shows the possible numbers x of {one} and y of {two}. {takes.format(_ONE[known], kn)}. How many {question.format(_ONE[asked])}?", val,
               [(kn, f"That belongs to each {_ONE[known]}."), (up, f"That is the greatest number of {asked}, from the intercept."), (across * kn, f"That is the total for all of them. Divide it by the {up} {asked} that it is enough for."), (F(up * kn, across), "The two intercepts are swapped here.")],
               "two_variable", f"With {known} only, there can be {across}, so the total is {across}·{kn} = {across * kn} {unit}. The same total is enough for {up} {asked}, so for each of them it is {across * kn}/{up} = {val}.",
               ["linear", "graph", "constraint"], fig, 110, "multi_step_math")


def le_meaning(rng, d):
    """What a number, a term or the solution of an equation in one variable stands for in its context."""
    name = rng.choice(NAMES)
    kind = rng.choice(["shop", "tank", "walk", "book"])
    n = rng.randint(4, 15)
    if kind == "shop":
        each, fixed = rng.randint(3, 12), rng.randint(5, 30)
        total = each * n + fixed
        setup = f"{name} orders x T-shirt prints at the same price each and pays one delivery fee. The equation {each}x + {fixed} = {total} describes the order, in dollars."
        mean = {"coef": (each, "the price, in dollars, of one print"), "const": (fixed, "the delivery fee, in dollars"), "term": (f"{each}x", "the price, in dollars, of all the prints"), "total": (total, "the whole cost, in dollars, of the order"), "sol": (n, "the number of prints ordered")}
    elif kind == "tank":
        each, fixed = rng.randint(4, 20), rng.randint(20, 90)
        total = each * n + fixed
        setup = f"A tank is filled by a pump that runs at a constant rate for x minutes. The equation {each}x + {fixed} = {total} describes the liters in the tank."
        mean = {"coef": (each, "the liters that the pump adds each minute"), "const": (fixed, "the liters in the tank before the pump runs"), "term": (f"{each}x", "the liters that the pump adds in x minutes"), "total": (total, "the liters in the tank after x minutes"), "sol": (n, "the minutes that the pump runs")}
    elif kind == "walk":
        each, fixed = rng.randint(3, 9), rng.randint(2, 20)
        total = each * n + fixed
        setup = f"{name} runs the same distance on each of x days and a longer distance once, on Sunday. The equation {each}x + {fixed} = {total} describes the kilometers run in the whole month."
        mean = {"coef": (each, "the kilometers run on each of the x days"), "const": (fixed, "the kilometers run on Sunday"), "term": (f"{each}x", "the kilometers run on the x days together"), "total": (total, "the kilometers run in the whole month"), "sol": (n, "the number of days with the shorter distance")}
        if fixed <= each:
            return le_meaning(rng, d)
    else:
        each, fixed = rng.randint(8, 30), rng.randint(20, 90)
        total = each * n + fixed
        setup = f"{name} has read some pages of a book and goes on at the same number of pages a day for x days. The equation {each}x + {fixed} = {total} describes the pages read."
        mean = {"coef": (each, "the pages read each day from now on"), "const": (fixed, "the pages read before now"), "term": (f"{each}x", "the pages read in the x days together"), "total": (total, "all the pages read by the end"), "sol": (n, "the days on which the reading goes on")}
    ask = rng.choice({"easy": ["coef", "const"], "medium": ["term", "total", "const"], "hard": ["sol", "term"]}[d])
    shown, right = mean[ask]
    if len({str(v[0]) for v in mean.values()}) < 5:
        return le_meaning(rng, d)
    what = {"coef": f"the {shown}", "const": f"the {shown}", "term": f"the expression {shown}", "total": f"the {shown}", "sol": f"the solution, x = {shown},"}[ask]
    wrong = [(text, f"That is {f'the solution, x = {v}' if k == 'sol' else v}.") for k, (v, text) in mean.items() if k != ask]
    first = {"coef": ["term", "const", "sol"], "const": ["coef", "total", "sol"], "term": ["coef", "total", "sol"], "total": ["term", "const", "sol"], "sol": ["coef", "total", "term"]}[ask]
    wrong = [next(w for w in wrong if w[0] == mean[k][1]) for k in first]
    why = {"coef": f"{each} is multiplied by x, so it is the amount for one x.", "const": f"{fixed} is added once, whatever x is.", "term": f"{each} for each x, times x, is the amount for all of them together.",
           "total": "The right side is the sum of the two parts.", "sol": f"{_undo(fixed)} on both sides: {each}x = {total - fixed}, so x = {n}."}[ask]
    return _mc(rng, f"{setup} What does {what} stand for?", right, wrong, "one_variable", f"{why} So {'it' if ask != 'sol' else 'the solution'} is {right}.", ["linear", "interpret"], est=75)


# two things that use up a total: setup, one of each, many of each, what one of each uses, unit
_USES = [("{name} exercises by running and by cycling and burned exactly {C} calories in one week", "one hour of running", "one hour of cycling", "hours of running", "hours of cycling", "burns {n} calories", "calories"),
         ("A printer used exactly {C} grams of ink for posters and flyers", "one poster", "one flyer", "posters", "flyers", "takes {n} grams of ink", "grams"),
         ("A school spent exactly {C} dollars on soccer balls and jerseys", "one ball", "one jersey", "balls", "jerseys", "costs {n} dollars", "dollars"),
         ("A farmer planted corn and beans on exactly {C} square meters", "one row of corn", "one row of beans", "rows of corn", "rows of beans", "takes {n} square meters", "square meters")]


def le_constraint(rng, d):
    """Ax + By = C in a context: the other value, the equation, what a term or the slope stands for."""
    setup, one, two, ones, twos, uses, unit = rng.choice(_USES)
    g = 1 if unit in ("grams", "square meters") else 50 if unit == "calories" else 10
    a, b = rng.sample([2, 3, 4, 5, 6, 7, 8, 9], 2)
    x, y = rng.randint(2, 9), rng.randint(2, 9)
    A, B, C = a * g, b * g, g * (a * x + b * y)
    if math.gcd(a, b) != 1 or len({A, B, x, y}) < 4 or (unit == "calories" and min(a, b) < 4):
        raise _Again
    story = f"{setup.format(name=rng.choice(NAMES), C=f'{C:,}')}: x {ones} and y {twos}."
    lead = f"{story} The equation {A}x + {B}y = {C:,} models the situation."
    if d == "easy":
        swap = rng.random() < 0.5
        known, want, kx, ky, own, other, given, val = (twos, ones, "y", "x", B, A, y, x) if swap else (ones, twos, "x", "y", A, B, x, y)
        return _mc(rng, f"{lead} If there were {given} {known}, how many {want} were there?", val,
                   [(F(C, other), f"This leaves out the {given} {known}."), (given, f"That is the number of {known}."), (C - own * given, f"That is what the {want} take together. Divide it by {other}."),
                    (F(C - other * given, own), f"This puts {given} in place of {ky}. It belongs to {kx}.") if C > other * given else (F(C, own), f"That is the number of {known} if there were no {want}.")],
                   "two_variable", f"Put {given} in place of {kx}: {own}·{given} = {own * given:,}. So {other}{ky} = {C:,} − {own * given:,} = {C - own * given:,}, and {ky} = {val}.", ["linear", "constraint"], est=80, fmt=_short)
    if d == "medium":
        each = f"{one[0].upper()}{one[1:]} {uses.format(n=A)}, and {two} {uses.format(n=B)}."
        return _mc(rng, f"{story} {each} Which equation models the situation?", f"{A}x + {B}y = {C:,}",
                   [(f"{B}x + {A}y = {C:,}", f"This multiplies x by {B}, but {B} belongs to the {twos}."), (f"{A + B}(x + y) = {C:,}", f"This counts {A + B} {unit} for every one of them."), (f"x + y = {C:,}", f"This adds up the numbers of {ones} and {twos}. {C:,} is the total of the {unit}."),
                    (f"x/{A} + y/{B} = {C:,}", f"{A} {unit} for each of x {ones} make {A}x, not x/{A}.")],
                   "two_variable", f"The {ones} take {A}x {unit} and the {twos} take {B}y {unit}. Together that is {C:,}.", ["linear", "constraint", "model"], est=80)
    kind = rng.choice(["term", "pair", "trade"])
    if kind == "term":
        return _mc(rng, f"{lead} What is the best interpretation of {B}y?", f"the {unit} for all {twos} together",
                   [(f"the {unit} for {two} alone", f"That is {B}."), (f"the number of all {twos}", "That is y."), (f"the {unit} for all {ones} together", f"That is {A}x.")],
                   "two_variable", f"{two[0].upper()}{two[1:]} {uses.format(n=B)}, and y is the number of {twos}. The product is what all of them take together.", ["linear", "constraint", "interpret"], est=85)
    if kind == "pair":
        return _mc(rng, f"{lead} The point ({x}, {y}) lies on the graph of the equation in the xy-plane. What does this mean?", f"With {x} {ones} and {y} {twos}, the total is {C:,} {unit}.",
                   [(f"With {y} {ones} and {x} {twos}, the total is {C:,} {unit}.", f"The first coordinate is x, the number of {ones}."), (f"With {x} {ones} and {y} {twos}, the total is {x + y} {unit}.", f"{x + y} is the number of {ones} and {twos}, not of {unit}."),
                    (f"For every {x} {ones}, there are always {y} {twos}.", "That holds at this point. At other points of the line the numbers have another ratio.")],
                   "two_variable", f"The coordinates of a point on the graph make the equation true: {A}·{x} + {B}·{y} = {A * x:,} + {B * y:,} = {C:,}.", ["linear", "constraint", "interpret"], est=90)
    return _mc(rng, f"{lead} If x grows by {b}, how must y change so that the equation is still true?", f"It must fall by {a}.",
               [(f"It must fall by {b}.", f"{b} more {ones} take {A * b:,} {unit}, but {b} fewer {twos} save {B * b:,}."), (f"It must grow by {b}.", "Then both terms would grow, and so would the total."), (f"It must fall by {a + b}.", f"{a + b} fewer {twos} save {B * (a + b):,} {unit}, but {b} more {ones} take only {A * b:,}.")],
               "two_variable", f"{b} more in x adds {A}·{b} = {A * b:,} {unit}. For the same total, {B}y must fall by {A * b:,}, so y falls by {A * b:,}/{B} = {a}.", ["linear", "constraint", "slope"], est=105, kind="multi_step_math")


def le_solution_count(rng, d):
    """Linear equations in one variable with no solution, one solution or infinitely many."""
    a, b, k = rng.randint(2, 9), rng.choice([v for v in range(-9, 10) if v]), rng.randint(2, 5)
    c = rng.choice([v for v in range(-20, 21) if v and v != k * b])
    if d == "easy":
        case = rng.randrange(3)
        a2, b2 = [(a, b + rng.choice([-5, -4, -3, -2, 2, 3, 4, 5])), (a + rng.choice([-1, 1, 2]), b), (a, b)][case]
        left, right = _lin(a, b), _lin(a2, b2) if case != 2 else _joined(_m(b), _t(a, "x"))
        prompt = f"{left} = {right}\nHow many solutions does the given equation have?"
        words = ["Zero", "Exactly one", "Infinitely many"]
        reason = f"The x-terms differ, so x can be isolated: {_t(a - a2, 'x')} = {_m(b2 - b)}{'' if a - a2 == 1 else f', or x = {_m(F(b2 - b, a - a2))}'}." if case == 1 else \
            f"Subtract {a}x from both sides. What is left is {_m(b)} on the left and {_m(b2)} on the right, " + ("two different numbers, so no value of x works." if case == 0 else "so every value of x works.")
        notes = {"Zero": "That needs equal x-terms and different constants.", "Exactly one": "That needs different x-terms on the two sides.", "Infinitely many": "That needs the same expression on both sides.",
                 "Exactly two": "An equation with x only to the first power never has exactly two solutions."}
        return _mc(rng, prompt, words[case], [(w, n) for w, n in notes.items() if w != words[case]], "one_variable", reason, ["linear", "solution-count"], est=70)
    if d == "medium":
        none = rng.random() < 0.5
        want = "no solution" if none else "infinitely many solutions"
        prompt = f"{k}({_lin(a, b)}) = {_t(k * a, 'x')} + c\nIn the given equation, c is a constant. {'Which value of c gives the equation infinitely many solutions?' if not none else 'The equation has no solution. Which value can c NOT have?'}"
        return _mc(rng, prompt, k * b, [(b, f"The {k} multiplies the {_m(b)} as well."), (k * a, "That is the coefficient of x on both sides."), (-k * b, "The size is right, but the sign is wrong."), (a + b, "This adds the two numbers in the parentheses.")],
                   "one_variable", f"The left side is {_lin(k * a, k * b)}. The x-terms are equal, so the equation is true for every x if c = {_m(k * b)} and has no solution for any other c.", ["linear", "solution-count", "constant"], est=95)
    # hard: the coefficient that leaves no solution, with x on both sides twice
    p, q = rng.randint(2, 6), rng.randint(2, 6)
    e, h = rng.choice([v for v in range(-7, 8) if v]), rng.choice([v for v in range(-7, 8) if v])
    # p(x + e) + qx = rx·s ... : p(x + e) + qx = 2kx + h
    if (p + q) % 2 or p * e == h:
        return le_solution_count(rng, d)
    val = F(p + q, 2)
    return _mc(rng, f"{p}(x {_pm(e)}) + {q}x = 2kx {_pm(h)}\nIn the given equation, k is a constant. The equation has no solution. What is the value of k?", val,
               [(p + q, f"The coefficient on the right is 2k, so 2k = {p + q}."), (F(p, 2), f"This leaves out the {q}x."), (F(p * q, 2), f"The x-terms are added: {p}x + {q}x."), (F(h - p * e, 2), "This compares the constants. Without a solution, the x-terms are equal.")],
               "one_variable", f"The left side is {_lin(p + q, p * e)}. There is no solution when the x-terms are equal and the constants differ: 2k = {p + q}, so k = {num_str(val)}, and {_m(p * e)} ≠ {_m(h)}.", ["linear", "solution-count", "constant"], est=105)


# ------------------------------------------------------------------ systems and inequalities
def sg_two_lines(rng, d):
    """The solution of a system from its graph; two costs that meet; one line drawn and one given."""
    if d == "medium":
        a, b, thing, xl = rng.choice([("Gym A", "Gym B", "month", "Time (months)"), ("Plan A", "Plan B", "gigabyte", "Data (gigabytes)"), ("Shop A", "Shop B", "poster", "Posters")])
        r1, r2 = rng.choice([(1, 3), (1, 4), (2, 4), (2, 5), (3, 5), (1, 5), (2, 6), (3, 6)])
        x0 = rng.randint(3, 7)
        f2 = rng.choice([0, 5, 10])
        f1 = f2 + (r2 - r1) * x0
        scale = rng.choice([1, 5, 10])
        f1, f2, r1, r2 = (v * scale for v in (f1, f2, r1, r2))
        top = max(f1 + 10 * r1, f2 + 10 * r2)
        step = next(s for s in (5, 10, 20, 50, 100) if top / s <= 8)
        hi = step * math.ceil(top / step)
        if (f1 + r1 * x0) % step:
            return sg_two_lines(rng, d)
        fig = _fig(fg.graph("", xl, "Cost (dollars)", (0, 10, 1), (0, hi, step), lines=[fg.line("A", [(0, f1), (10, f1 + 10 * r1)]), fg.line("B", [(0, f2), (10, f2 + 10 * r2)], dashed=True)]))
        k = rng.choice([v for v in range(1, 10) if abs(v - x0) >= 2])
        cheap, dear = (a, b) if k > x0 else (b, a)
        k2 = rng.choice(range(1, x0) if k > x0 else range(x0 + 1, 11))          # on the other side of the meeting point
        c0 = f1 + r1 * x0
        lead = f"The graph shows the cost of x {thing}s at {a} (solid line) and at {b} (dashed line)."
        return _mc(rng, f"{lead} Which statement is true?", f"For {_count(k, thing + 's')}, {cheap} costs less than {dear}.",
                   [(f"For {_count(k2, thing + 's')}, {cheap} costs less than {dear}.", f"At x = {k2} the line of {dear} is the lower one."), (f"For {x0} {thing}s, {dear} costs less than {cheap}.", f"The two lines meet at x = {x0}, so both cost ${c0}."),
                    (f"{a} and {b} cost the same for every number of {thing}s.", f"The lines meet only once, at x = {x0}.")], "substitution",
                   f"The lines meet at x = {x0}, where both cost ${c0}. {'After' if k > x0 else 'Before'} that point, at x = {k}, the line of {cheap} lies lower.", ["systems", "graph", "context"], fig, 95)
    x, y = rng.randint(-5, 5), rng.randint(-5, 5)
    m1, m2 = rng.sample([F(-2), F(-1), F(-1, 2), F(1, 2), F(1), F(2), F(3), F(-3)], 2)
    b1, b2 = y - m1 * x, y - m2 * x
    if x == y or not x or not y or any(v.denominator != 1 or abs(v) > 8 for v in (b1, b2)):
        return sg_two_lines(rng, d)
    if d == "easy":
        fig = _plane([_straight("", m1, b1), _straight("", m2, b2, dashed=True)])
        near = {(y, x): "The coordinates are reversed; the x-coordinate comes first.", (0, int(b1)): "That is where one of the lines crosses the y-axis.", (0, int(b2)): "That is where one of the lines crosses the y-axis.",
                (-x, y): "The x-coordinate has the wrong sign.", (x, -y): "The y-coordinate has the wrong sign."}
        ds = [(f"({_m(u)}, {_m(v)})", why) for (u, v), why in near.items() if (u, v) != (x, y)]
        return _mc(rng, "The graphs of the two linear equations of a system are shown in the xy-plane. What is the solution (x, y) to the system?", f"({_m(x)}, {_m(y)})", ds, "substitution",
                   f"The solution is the one point that lies on both lines. They cross at x = {_m(x)} and y = {_m(y)}.", ["systems", "graph"], fig, 65)
    want, val = rng.choice([("x", x), ("y", y), ("x + y", x + y)])
    fig = _plane([_straight("", m1, b1)])
    A, B = -m2.numerator, m2.denominator
    if A < 0:
        A, B = -A, -B
    C = A * x + B * y
    return _mc(rng, f"The line shown is the graph of one of the two equations of a system. The other equation is {_joined(_t(A, 'x'), _t(B, 'y'))} = {_m(C)}. If (x, y) is the solution to the system, what is the value of {want}?", val,
               [(v, f"That is the value of {n}.") for n, v in (("x", x), ("y", y), ("x + y", x + y)) if n != want] + [(int(b1), "That is where the line shown crosses the y-axis."), (-val, "The size is right, but the sign is wrong.")], "substitution",
               f"From the graph, the line shown is y = {_line(m1, b1)}. Putting that into the other equation gives x = {_m(x)}, and then y = {_m(y)}. The point ({_m(x)}, {_m(y)}) lies on both lines, since {_joined(_put(A, x), _put(B, y))} = {_m(C)}. So {want} = {_m(val)}.",
               ["systems", "graph", "equation"], fig, 115, "multi_step_math")


def _line(m, b):
    """'(1/2)x − 3': a line whose slope may be a fraction."""
    m = F(m)
    if m.denominator == 1:
        return _lin(int(m), int(b))
    lead = f"{'−' if m < 0 else ''}({abs(m.numerator)}/{m.denominator})x"
    return f"{lead} {_pm(int(b))}" if b else lead


def _half_plane(m, b, above, size=10):
    """The corners of the part of the square above (or below) y = mx + b."""
    f = lambda x: float(m) * x + b
    square = [(-size, -size), (size, -size), (size, size), (-size, size)]
    inside = lambda p: (p[1] >= f(p[0])) == above
    out = []
    for p, q in zip(square, square[1:] + square[:1]):
        if inside(p):
            out.append(p)
        if inside(p) != inside(q):
            if p[0] == q[0]:
                out.append((p[0], round(f(p[0]), 4)))
            else:
                out.append((round((p[1] - b) / float(m), 4), p[1]))
    return out


_FLIP = {"<": ">", ">": "<", "≤": "≥", "≥": "≤"}


def sg_region(rng, d):
    """A shaded half of the plane: a point in it, its inequality, or the part that two inequalities share."""
    m, b = rng.choice([F(-2), F(-1), F(-1, 2), F(1, 2), F(1), F(2)]), rng.randint(-5, 5)
    above = rng.random() < 0.5
    ok = lambda x, y: (y > m * x + b) == above and y != m * x + b
    if d == "easy":
        fig = _plane([_straight("", m, b)], regions=[fg.area(_half_plane(m, b, above), label="")])
        cells = [(x, y) for x in range(-8, 9, 1) for y in range(-8, 9, 1) if abs(y - m * x - b) >= 3]
        # one wrong point close to the right one and two far apart, so that no point stands out without the graph
        good = rng.choice([c for c in cells if ok(*c)])
        out = [c for c in cells if not ok(*c)]
        near = [c for c in out if math.dist(c, good) <= 7]
        if not near:
            raise _Again
        first = rng.choice(near)
        pairs = [(p, q) for p, q in itertools.combinations(rng.sample(out, min(len(out), 30)), 2) if min(math.dist(p, q), math.dist(p, first), math.dist(q, first)) >= 6]
        if not pairs:
            raise _Again
        bad = [first, *rng.choice(pairs)]
        side = "above" if above else "below"
        return _mc(rng, "The shaded region of the graph, with its boundary line, shows all solutions (x, y) to a linear inequality. Which point is a solution?", f"({_m(good[0])}, {_m(good[1])})",
                   [(f"({_m(x)}, {_m(y)})", f"This point lies {'below' if above else 'above'} the line, outside the shaded region.") for x, y in bad], "graph_regions",
                   f"A point is a solution if it lies in the shaded region, {side} the line. ({_m(good[0])}, {_m(good[1])}) does.", ["inequality", "graph"], fig, 70)
    if d == "medium":
        strict = rng.random() < 0.5
        sym = (">" if above else "<") if strict else ("≥" if above else "≤")
        fig = _plane([_straight("", m, b, dashed=strict)], regions=[fg.area(_half_plane(m, b, above), label="")])
        other = {"<": "≤", ">": "≥", "≤": "<", "≥": ">"}[sym]
        rule = _line(m, b)
        return _mc(rng, "The shaded region of the graph shows all solutions to a linear inequality. A dashed line does not belong to the solutions; a solid line does. Which inequality is it?", f"y {sym} {rule}",
                   [(f"y {_FLIP[sym]} {rule}", f"This describes the points {'below' if above else 'above'} the line; the points {'above' if above else 'below'} it are shaded."), (f"y {other} {rule}", f"The line is {'dashed, so its points are not' if strict else 'solid, so its points are'} solutions."),
                    (f"y {_FLIP[other]} {rule}", "Both the direction and the sign for the line itself are wrong.")], "graph_regions",
                   f"The line is y = {rule}. The points {'above' if above else 'below'} it are shaded, and the line is {'dashed' if strict else 'solid'}, so the inequality is y {sym} {rule}.", ["inequality", "graph", "equation"], fig, 85)
    m2 = rng.choice([v for v in (F(-2), F(-1), F(-1, 2), F(1, 2), F(1), F(2)) if (v < 0) != (m < 0)])
    x0, y0 = rng.randint(-2, 2), rng.randint(-2, 2)
    b, b2 = y0 - m * x0, y0 - m2 * x0
    if b.denominator != 1 or b2.denominator != 1:
        return sg_region(rng, d)
    up1, up2 = rng.random() < 0.5, rng.random() < 0.5
    at = {}
    for x, y in ((x0, y0 + 6), (x0, y0 - 6), (x0 + 6, y0), (x0 - 6, y0)):
        at[y > m * x + b, y > m2 * x + b2] = (x, y)
    if len(at) < 4 or any(max(abs(x), abs(y)) > 8 for x, y in at.values()):
        return sg_region(rng, d)
    names = dict(zip(rng.sample(sorted(at), 4), "PQRS"))
    fig = _plane([_straight("", m, b), _straight("", m2, b2, dashed=False)], [fg.point(*at[k], names[k]) for k in sorted(at)])
    s1, s2 = (">" if up else "<" for up in (up1, up2))
    r1, r2 = _line(m, b), _line(m2, b2)
    say = lambda k: " and ".join(f"{'above' if up else 'below'} y = {r}" for up, r in zip(k, (r1, r2)))
    return _mc(rng, f"The graph shows the lines y = {r1} and y = {r2} and the points P, Q, R, and S, one in each of the four regions between the lines. Which point is a solution to the system y {s1} {r1} and y {s2} {r2}?", names[up1, up2],
               [(names[k], f"This point lies {say(k)}.") for k in sorted(at) if k != (up1, up2)], "graph_regions",
               f"A solution must lie {say((up1, up2))}. Only {names[up1, up2]} does.", ["inequality", "graph", "system"], fig, 105)


def li_table(rng, d):
    """Three pairs of values that all satisfy an inequality in two variables, or the bound that makes them do so."""
    m, b = rng.choice([v for v in range(-4, 6) if v]), rng.choice([v for v in range(-8, 9) if v])
    sym = rng.choice(["<", ">", "≤", "≥"])
    f = lambda x: m * x + b
    sign = 1 if sym in ">≥" else -1
    xs = sorted(rng.sample(range(-3, 7), 3))
    if d == "hard":
        gaps = rng.sample(range(-9, 10), 3)
        ys = [m * x + g for x, g in zip(xs, gaps)]              # y − mx = gap
        k = (max(gaps) + 1) if sign < 0 else (min(gaps) - 1)
        strict = "<" if sign < 0 else ">"
        stim = _table("Values of x and y", ["x", "y"], [[_m(x), _m(y)] for x, y in zip(xs, ys)])
        word = "least" if sign < 0 else "greatest"
        return _mc(rng, f"All three pairs of values in the table are solutions to the inequality y {strict} {_t(m, 'x')} + k, where k is an integer constant. What is the {word} possible value of k?", k,
                   [(max(gaps) if sign < 0 else min(gaps), f"With this k, one pair would make the two sides equal, and {strict} leaves that out."), (min(gaps) + 1 if sign < 0 else max(gaps) - 1, "This works for one pair, but not for all three."),
                    (sorted(gaps)[1] + (1 if sign < 0 else -1), "This works for two pairs, but not for the third."), (k + (1 if sign < 0 else -1), f"This works, but it is not the {word} value.")], "one_variable",
                   f"Rewrite the inequality as k {'>' if sign < 0 else '<'} y {'−' if m > 0 else '+'} {_t(abs(m), 'x')}. The three pairs give {', '.join(_m(g) for g in gaps[:2])} and {_m(gaps[2])}. So k must be {'greater' if sign < 0 else 'less'} than {_m(max(gaps) if sign < 0 else min(gaps))}, and the {word} integer is {_m(k)}.",
                   ["inequality", "table", "constant"], stim, 110, "multi_step_math")
    def show(ys):
        return ", ".join(f"({_m(x)}, {_m(y)})" for x, y in zip(xs, ys))
    good = [f(x) + sign * rng.randint(1, 6) for x in xs]
    edge = rng.randrange(3)
    if sym in "≤≥" and d == "medium":
        good[edge] = f(xs[edge])
    wrong, at = [], rng.sample(range(3), 3)
    for i in at:                                              # one pair of the three fails, each time another one
        ys = [f(x) + sign * rng.randint(1, 6) for x in xs]
        ys[i] = f(xs[i]) - sign * rng.randint(1, 4) if sym in "≤≥" or i == at[0] or d == "easy" else f(xs[i])
        x, y = xs[i], ys[i]
        wrong.append((show(ys), f"({_m(x)}, {_m(y)}) does not fit: {_plugged([m, b], x)} = {_m(f(x))}, and {_m(y)} {sym} {_m(f(x))} is false."))
    left = f"y {sym} {_lin(m, b)}"
    if d == "medium" and rng.random() < 0.5:                    # the same inequality with both letters on the left
        left = f"{_joined('y', _t(-m, 'x'))} {sym} {_m(b)}"
    x, y = xs[0], good[0]
    return _mc(rng, f"Which choice lists three ordered pairs (x, y) that are all solutions to {left}?", show(good), wrong, "graph_regions",
               f"Each pair has to be tested. For x = {', '.join(map(_m, xs))} the expression {_lin(m, b)} is {', '.join(_m(f(v)) for v in xs)}, and in the right list each y is {'greater' if sign > 0 else 'less'} than {'or equal to ' if sym in '≤≥' else ''}its number.",
               ["inequality", "table"], est=95 if d == "medium" else 85)


# ------------------------------------------------------------------ quadratics
def _parab(label, a, h, k, size=10, **style):
    """y = a(x − h)² + k as far as it runs inside the square."""
    return fg.fn(label, lambda x: a * (x - h) ** 2 + k if abs(a * (x - h) ** 2 + k) <= size else None, -size, size, n=80, **style)


def sg_parabola(rng, d):
    """A parabola in the xy-plane: what it shows, its equation, the number of times it takes a value."""
    a = rng.choice([1, -1]) if d != "medium" else rng.choice([1, -1, 1, -1, 2, -2, F(1, 2), F(-1, 2)])
    half = rng.randint(1, 3)
    h = rng.choice([v for v in range(-4, 5) if v and abs(v) != half])
    k = -a * half * half
    r1, r2 = h - half, h + half
    if F(k).denominator != 1 or abs(k) > 9 or 0 in (r1, r2):
        return sg_parabola(rng, d)
    k = int(k)
    word = "minimum" if a > 0 else "maximum"
    if d == "easy":
        fig = _plane([_parab("", a, h, k)])
        kind = rng.choice(["zeros", "value", "where"])
        if h == k:                    # the two coordinates of the vertex are to be told apart
            raise _Again
        if kind == "zeros":
            right = f"x = {_m(r1)} and x = {_m(r2)}"
            return _mc(rng, "The graph of y = f(x) is shown. For which values of x is f(x) = 0?", right,
                       [(f"x = {_m(-r2)} and x = {_m(-r1)}", "These are the opposite numbers. Read the x-values where the graph meets the x-axis."), (f"x = {_m(h)} and x = {_m(k)}", "These are the coordinates of the vertex."), (f"x = {_m(h)} only", f"That is where the {word} is; the value there is {_m(k)}, not 0.")],
                       "roots", f"f(x) = 0 where the graph meets the x-axis: at x = {_m(r1)} and at x = {_m(r2)}.", ["quadratics", "graph", "zeros"], fig, 65)
        ask, val, other = ("What is the {0} value of f(x)?", k, h) if kind == "value" else ("For what value of x does f(x) have its {0} value?", h, k)
        return _mc(rng, f"The graph of y = f(x) is shown. {ask.format(word)}", val,
                   [(other, "That is the x-coordinate of the vertex, not the value there." if kind == "value" else "That is the value itself, not where it occurs."), (r1, "That is where the graph meets the x-axis."), (r2, "That is where the graph meets the x-axis."), (-val, "The size is right, but the sign is wrong.")],
                   "vertex", f"The vertex is ({_m(h)}, {_m(k)}). So the {word} value is {_m(k)}, and it occurs at x = {_m(h)}.", ["quadratics", "graph", "vertex"], fig, 65)
    if d == "medium":
        fig = _plane([_parab("", float(a), h, k)])
        def lead(c):
            return {1: "", -1: "−"}.get(c) if c in (1, -1) else _m(c) if F(c).denominator == 1 else f"{'−' if c < 0 else ''}(1/2)"
        def rule(c, u, v):
            return f"y = {lead(c)}(x {_pm(-u)})(x {_pm(-v)})"
        return _mc(rng, "Which equation could define the parabola shown in the xy-plane?", rule(a, r1, r2),
                   [(rule(a, -r1, -r2), f"This graph meets the x-axis at {_m(-r1)} and {_m(-r2)}. The factor of {_m(r1)} is x {_pm(-r1)}."), (rule(-a, r1, r2), f"This parabola opens {'downward' if a > 0 else 'upward'}. The one shown opens {'upward' if a > 0 else 'downward'}."),
                    (rule(-a, -r1, -r2), "This has both faults: the wrong x-intercepts, and it opens the other way.")], "factoring",
                   f"The graph meets the x-axis at {_m(r1)} and {_m(r2)}, which gives the factors x {_pm(-r1)} and x {_pm(-r2)}. It opens {'upward' if a > 0 else 'downward'}, and at x = {_m(h)} the value is {_m(k)}, as the graph shows.",
                   ["quadratics", "graph", "equation"], fig, 95)
    fig = _plane([_parab("", a, h, k)])
    if rng.random() < 0.5:                                    # f(x) = c with exactly one solution, or a moved graph
        up = rng.choice([v for v in range(-6, 7) if v and v != -k])
        right = k + up
        return _mc(rng, f"The graph of y = f(x) is shown. The function g is defined by g(x) = f(x) {_pm(up)}. For what value of c does the equation g(x) = c have exactly one solution?", right,
                   [(k, "That is the value for f, not for g."), (k - up, f"The graph of g lies {abs(up)} {'higher' if up > 0 else 'lower'}, not {'lower' if up > 0 else 'higher'}."), (h, "That is the x-coordinate of the vertex."), (up, "That is how far the graph moves.")], "vertex",
                   f"A horizontal line meets a parabola exactly once at the vertex. The vertex of f is ({_m(h)}, {_m(k)}), and that of g lies at ({_m(h)}, {_m(right)}), so c = {_m(right)}.", ["quadratics", "graph", "transformation"], fig, 110, "multi_step_math")
    left = rng.choice([v for v in range(-4, 5) if v and v != h and v not in (r1, r2)])
    val = r1 + r2 + 2 * left
    return _mc(rng, f"The graph of y = f(x) is shown. The function g is defined by g(x) = f(x {_pm(-left)}). What is the sum of the two values of x for which g(x) = 0?", val,
               [(r1 + r2 - 2 * left, f"The graph of g lies {_count(abs(left), 'units')} to the {'right' if left > 0 else 'left'} of that of f, not to the {'left' if left > 0 else 'right'}."), (r1 + r2, "That is the sum for f."), (r1 + r2 + left, "Both zeros move, not only one."), (h + left, "That is the x-coordinate of the vertex of g, halfway between its zeros.")], "roots",
               f"f(x) = 0 at {_m(r1)} and {_m(r2)}. For g, x {_pm(-left)} takes the place of x, so the zeros are {_m(r1)} {_pm(left)} = {_m(r1 + left)} and {_m(r2)} {_pm(left)} = {_m(r2 + left)}. Their sum is {_m(val)}.", ["quadratics", "graph", "transformation"], fig, 110, "multi_step_math")


# what, how it starts; heights in feet fall by 16x², in meters by about 5x²
_THROWN = [("a ball", "is thrown upward from the roof of a building"), ("a stone", "is thrown upward from the top of a cliff"), ("a baseball", "is hit upward from a high platform")]


def sg_height(rng, d):
    """The height of something thrown, from its graph: a point, a part of the graph, the function."""
    what, how = rng.choice(_THROWN)
    unit, scale = rng.choice([("feet", 16), ("meters", 5)])
    half, start = rng.choice([(1, 1), (2, 1), (1, 2), (3, 1), (2, 2)])      # half of the way back to the first height; seconds that the curve would reach back to 0
    yl = f"Height ({unit})"
    land = 2 * half + start
    f = lambda t: scale * (t + start) * (land - t)
    top = f(half)
    step = next(s for s in (5, 10, 20, 25, 50, 100) if top / s <= 8)
    hi = step * math.ceil((top + 1) / step)
    marks = [(half, top), (0, f(0)), (land, 0)]
    fig = _fig(fg.graph("", "Time (seconds)", yl, (0, land + 1, 1), (0, hi, step), lines=[fg.fn("", f, 0, land, n=40)], points=[fg.point(x, y, f"({x}, {y})") for x, y in marks]))
    lead = f"The graph shows the height of {what}, in {unit}, x seconds after it {how}."
    if d == "easy":
        (x, y), right, wrong = rng.choice([
            ((0, f(0)), f"It starts at a height of {f(0)} {unit}.", [(f"It reaches its greatest height after {f(0)} seconds.", f"{f(0)} is a height, not a time."), (f"It is {f(0)} {unit} high when it lands.", "It lands where the height is 0."), (f"It rises by {f(0)} {unit} in the first second.", f"The height at x = 0 is {f(0)}. The point says nothing about the rise.")]),
            ((half, top), f"It is highest after {_count(half, 'seconds')}, at {top} {unit}.", [(f"It lands after {_count(half, 'seconds')}.", f"It lands where the height is 0, after {land} seconds."), (f"It rises by {top} {unit} each second.", f"{top} is a height, not a rate."), (f"It starts at a height of {top} {unit}.", f"The height at the start, x = 0, is {f(0)} {unit}.")]),
            ((land, 0), f"It reaches the ground after {land} seconds.", [(f"It is highest after {land} seconds.", f"The height at x = {land} is 0, the least."), (f"It starts {land} seconds after the clock does.", f"It starts at x = 0."), (f"It falls by {land} {unit} each second.", f"{land} is a time, not a speed.")])])
        return _mc(rng, f"{lead} What is the best interpretation of the point ({x}, {y})?", right, wrong, "vertex", f"The first coordinate is the time and the second is the height: after {_count(x, 'seconds')} the height is {y} {unit}.", ["quadratics", "graph", "interpret"], fig, 70)
    if d == "medium":
        kind = rng.choice(["rise", "fall", "axis"])
        right, wrong, why = {
            "rise": (f"From x = 0 to x = {half}, it rises.", [(f"From x = 0 to x = {land}, it falls.", f"It rises until x = {half}."), (f"From x = 0 to x = {land}, it rises.", f"It rises only until x = {half}. After that it falls."), (f"From x = {half} to x = {land}, it rises.", f"The height goes from {top} to 0 there.")], f"The graph goes up from ({0}, {f(0)}) to ({half}, {top}), so the height increases there."),
            "fall": (f"From x = {half} to x = {land}, it falls.", [(f"From x = 0 to x = {land}, it rises.", f"It rises only until x = {half}. After that it falls."), (f"From x = 0 to x = {land}, it falls.", f"It rises until x = {half}."), (f"From x = 0 to x = {half}, it falls.", f"The height grows from {f(0)} to {top} there.")], f"The graph goes down from ({half}, {top}) to ({land}, 0), so the height decreases there."),
            "axis": (f"At x = {2 * half} it is as high as at the start.", [(f"At x = {land} it is as high as at the start.", f"At x = {land} the height is 0; at the start it is {f(0)}."), (f"At x = {half} it is as high as at the start.", f"At x = {half} it is highest, {top} {unit}."), ("It is never again as high as at the start.", f"It passes the height {f(0)} again on the way down.")], f"The graph is symmetric about x = {half}. The point as far to the right of it as x = 0 is to the left is x = {2 * half}, with the same height, {f(0)}.")}[kind]
        return _mc(rng, f"{lead} Which statement is true?", right, wrong, "vertex", why, ["quadratics", "graph", "interpret"], fig, 80)
    a = scale
    def eq(c, h, k):
        return f"h(x) = −{c}(x {_pm(-h)})² + {k}"
    return _mc(rng, f"{lead} The function h gives this height. Which equation defines h?", eq(a, half, top),
               [(eq(a, -half, top), f"This is highest at x = −{half}, not at x = {half}."), (eq(a, half, f(0)), f"The number added at the end is the greatest height, {top}, not the height at the start."),
                (eq(top - f(0), half, top) if (top - f(0)) != a else eq(2 * a, half, top), f"At x = 0 this does not give {f(0)}, the height at the start.")], "vertex",
               f"The highest point is ({half}, {top}), so h(x) = a(x − {half})² + {top}. At x = 0 the height is {f(0)}: {_t(half * half, 'a')} + {top} = {f(0)}, so a = {_m(-a)}.", ["quadratics", "graph", "model"], fig, 115, "multi_step_math")


def sg_line_parabola(rng, d):
    """The solutions of a system of a line and a parabola, from their graphs."""
    u, v = sorted(rng.sample(range(-3, 4), 2))
    a = rng.choice([1, -1])
    m = rng.choice([-2, -1, 1, 2])
    c = rng.randint(-4, 4)
    # x² meets the line where a(x − u)(x − v) = 0
    p = lambda x: a * (x - u) * (x - v) + m * x + c
    h = F(-(m - a * (u + v)), 2 * a)
    k = p(h)
    yu, yv = m * u + c, m * v + c
    if v - u < 2 or max(abs(yu), abs(yv), abs(k)) > 9 or h.denominator > (1 if d == "hard" else 2):
        return sg_line_parabola(rng, d)
    para = fg.fn("", lambda x: float(p(x)) if abs(p(x)) <= 10 else None, -10, 10, n=100)
    if d == "easy":
        fig = _plane([para, _straight("", m, c)])
        i = rng.randrange(2)
        x, y = ((u, yu), (v, yv))[i]
        if x == y or (y, x) in ((u, yu), (v, yv)) or h == x:
            return sg_line_parabola(rng, d)
        ds = [(f"({_m(y)}, {_m(x)})", "The coordinates are reversed; the x-coordinate comes first."), (f"(0, {_m(c)})", "Only the line passes through this point."), (f"({_m(x)}, {_m(-y)})", "The y-coordinate has the wrong sign.") if y else (f"({_m(-x)}, 0)", "The x-coordinate has the wrong sign."),
              (f"({_m(x)}, 0)", f"At x = {_m(x)} both graphs are at y = {_m(y)}.")]
        ds = [(t, why) for t, why in ds if t not in (f"({_m(u)}, {_m(yu)})", f"({_m(v)}, {_m(yv)})")]
        if len({t for t, _ in ds}) < 3 or p(0) == c:
            return sg_line_parabola(rng, d)
        return _mc(rng, "The graphs of a linear equation and a quadratic equation are shown in the xy-plane. Which ordered pair (x, y) is a solution to the system of the two equations?", f"({_m(x)}, {_m(y)})", ds, "roots",
                   f"A solution is a point that lies on both graphs. They meet at ({_m(u)}, {_m(yu)}) and at ({_m(v)}, {_m(yv)}).", ["quadratics", "systems", "graph"], fig, 75)
    if d == "medium":
        fig = _plane([para, _straight("", m, c)])
        return _mc(rng, "The graphs of y = f(x), a parabola, and y = g(x), a line, are shown in the xy-plane. What is the sum of the values of x for which f(x) = g(x)?", u + v,
                   [(u, "That is only one of the two values."), (v, "That is only one of the two values."), (u * v, "That is the product of the two values."), (yu + yv, "That is the sum of the y-coordinates."), (-(u + v), "The size is right, but the sign is wrong.")], "roots",
                   f"f(x) = g(x) where the graphs meet, at x = {_m(u)} and x = {_m(v)}. The sum is {_m(u + v)}.", ["quadratics", "systems", "graph"], fig, 85)
    h, k = int(h), int(k)
    fig = _plane([para])
    n = rng.randrange(3)
    side = 1 if a > 0 else -1
    level = {0: k - side * rng.randint(1, 3), 1: k, 2: k + side * rng.randint(1, 4)}[n]
    if abs(level) > 9:
        return sg_line_parabola(rng, d)
    words = {0: "It has no solutions.", 1: "It has exactly one solution.", 2: "It has exactly two solutions.", 3: "It has infinitely many solutions."}
    place = {0: "misses the parabola", 1: "touches the parabola only at its vertex", 2: "cuts the parabola twice"}[n]
    notes = {0: "A line without a common point would have to lie beyond the vertex.", 1: "Only the line through the vertex meets the parabola exactly once.", 2: "The two graphs would have to meet twice.", 3: "A line and a parabola meet at most twice."}
    return _mc(rng, f"The graph of the quadratic equation y = f(x) is shown in the xy-plane. What is true of the system of the equations y = f(x) and y = {_m(level)}?", words[n], [(words[i], notes[i]) for i in range(4) if i != n], "roots",
               f"The vertex is ({_m(h)}, {_m(k)}), and the parabola opens {'upward' if a > 0 else 'downward'}. The horizontal line y = {_m(level)} {place}.", ["quadratics", "systems", "graph"], fig, 95)


def q_which_form(rng, d):
    """Which of several equivalent forms of a quadratic function shows a feature as a number in it."""
    r, s = sorted(rng.sample([v for v in range(-9, 10) if v], 2))
    if (r + s) % 2 or r == -s:
        return q_which_form(rng, d)
    a = rng.choice([1, 1, -1]) if d == "easy" else rng.choice([2, 3, -1, -2])
    h = (r + s) // 2
    k = a * (h - r) * (h - s)
    b, c = -a * (r + s), a * r * s
    # no number asked about may show in a second form by chance
    sizes = [{abs(r), abs(s)}, {abs(h), abs(k)}, {abs(b), abs(c)}, {abs(a)}]
    if any(x & y for x, y in itertools.combinations(sizes, 2)) or abs(r + s) in (abs(k), abs(r), abs(s)):
        raise _Again
    fac = f"f(x) = {_t(a, _factors(-r, -s))}"
    ver = f"f(x) = {_t(a, _factor(-h) + '²')} {_pm(k)}"
    std = f"f(x) = {_joined(_t(a, 'x²'), _t(b, 'x'), _m(c))}"
    mix = f"f(x) = {_joined(_t(a, f'x({_sh(-(r + s))})'), _m(c))}"
    word = "minimum" if a > 0 else "maximum"
    if d == "hard":                                          # what a form shows, asked in a context
        price = rng.choice(["ticket", "print", "guided tour"])
        r, s = rng.choice([(u, v) for u in range(2, 9) for v in range(u + 4, 21, 2)])
        a = -rng.choice([10, 20, 40, 50])
        h, k = (r + s) // 2, a * ((r + s) // 2 - r) * ((r + s) // 2 - s)
        fac, ver = f"P(x) = {_m(a)}(x − {r})(x − {s})", f"P(x) = {_m(a)}(x − {h})² + {k:,}"
        std, mix = f"P(x) = {_m(a)}x² + {-a * (r + s):,}x − {-a * r * s:,}", f"P(x) = {_m(a)}x(x − {r + s}) − {-a * r * s:,}"
        prompt = f"The function P gives the profit, in dollars, of a small business when it charges x dollars for a {price}. Each choice is an equivalent form of P. Which form displays, as"
        kind = rng.choice(["zeros", "vertex", "start"])
        ask = {"zeros": "constants or coefficients, the prices at which the profit is 0?", "vertex": "constants or coefficients, the greatest profit and the price that brings it?", "start": "a constant or coefficient, the profit when the price is 0?"}[kind]
        right = {"zeros": fac, "vertex": ver, "start": std}[kind]
        shows = {fac: f"This form shows the prices {r} and {s}, where the profit is 0.", ver: f"This form shows the greatest profit, {k:,} dollars, at a price of {h} dollars.", std: f"This form shows the profit at a price of 0, −{-a * r * s:,} dollars.", mix: f"This form shows two prices with the same profit, 0 and {r + s}."}
        if kind == "start":                                   # the fourth form shows that value as well
            shows[f"P(x) = {_m(a)}(x − {h})(x − {h}) + {k:,}"] = f"This is the vertex form written out: it shows the greatest profit, {k:,} dollars."
            del shows[mix]
        return _mc(rng, f"{prompt} {ask}", right, [(t, w) for t, w in shows.items() if t != right], "factoring", shows[right] + " The other forms give the same values, but not at sight.", ["quadratics", "forms", "context"], est=105)
    kind = rng.choice(["zeros", "vertex", "start"] if d == "medium" else ["zeros", "start"])
    ask = {"zeros": "the x-intercepts of the graph of f", "vertex": f"the {word} value of f(x)", "start": "the y-intercept of the graph of f"}[kind]
    right = {"zeros": fac, "vertex": ver, "start": std}[kind]
    shows = {fac: f"This form shows the x-intercepts, {_m(r)} and {_m(s)}.", ver: f"This form shows the vertex, ({_m(h)}, {_m(k)}).", std: f"This form shows the y-intercept, {_m(c)}.", mix: f"This form shows two points of the same height, at x = 0 and x = {_m(r + s)}."}
    if kind == "start":
        shows[f"f(x) = {_t(a, f'(x {_pm(-h)})(x {_pm(-h)})')} {_pm(k)}"] = f"This is the vertex form written out; it shows the {word} value, {_m(k)}."
        del shows[mix]
    return _mc(rng, f"The four choices are equivalent forms of the function f. Which one displays {ask} as {'constants or coefficients' if kind == 'zeros' else 'a constant or coefficient'}?", right, [(t, w) for t, w in shows.items() if t != right], "factoring",
               {"zeros": f"A product is 0 when one of its factors is 0, so the factors show the x-intercepts {_m(r)} and {_m(s)}.", "vertex": f"The square is never negative, so the number added to it, {_m(k)}, is the {word} value.", "start": f"At x = 0 the first two terms are 0, so the constant {_m(c)} is the y-intercept."}[kind],
               ["quadratics", "forms"], est=80)


# ------------------------------------------------------------------ polynomials and rational functions
def sg_curve(rng, d):
    """A polynomial function from its graph; a simple rational function from its graph or its table."""
    if d == "hard":
        p, q = rng.choice([v for v in range(-5, 6) if v]), rng.choice([v for v in range(-5, 6) if v])
        c = rng.choice([2, 3, 4, 6])
        f = lambda x: c / (x - p) + q
        if abs(-c / F(p) + q) > 9 or abs(p) == abs(q):
            return sg_curve(rng, d)
        fig = _fig(fg.graph("", "x", "y", (-10, 10, 2), (-10, 10, 2), lines=[fg.fn("", lambda x: f(x) if x != p and abs(f(x)) <= 10 else None, -10, 10, n=160, label_at="none")], vlines=[{"x": p, "label": ""}], hlines=[{"y": q, "label": ""}]))
        def rule(u, v):
            return f"y = {c}/(x {_pm(-u)}) {_pm(v)}"
        return _mc(rng, "The graph of a rational function is shown. The dashed lines are the lines that the graph approaches but does not meet. Which equation could define the function?", rule(p, q),
                   [(rule(-p, q), f"This is undefined at x = {_m(-p)}, but the graph breaks at x = {_m(p)}."), (rule(p, -q), f"Far from 0 this comes close to {_m(-q)}, but the graph comes close to {_m(q)}."), (rule(q, p), f"This swaps the two dashed lines. It breaks at x = {_m(q)}.")], "operations",
                   f"The graph breaks at x = {_m(p)}, so the denominator is 0 there: x {_pm(-p)}. Far to the left and right the fraction is close to 0 and y is close to {_m(q)}, which is added.", ["rational", "graph", "equation"], fig, 110)
    r = sorted(rng.sample([v for v in range(-4, 5)], 3))
    a = rng.choice([1, -1])
    g = lambda x: a * (x - r[0]) * (x - r[1]) * (x - r[2])
    top = max(abs(g(r[0] + (r[2] - r[0]) * i / 60)) for i in range(61))
    if 0 in r or r[2] - r[0] > 6 or not 1.5 <= top <= 18:
        return sg_curve(rng, d)
    scale = 4 if top <= 3.6 else 10 if top <= 9 else 20
    fig = _fig(fg.graph("", "x", "y", (-6, 6, 1), (-scale, scale, 1 if scale == 4 else scale // 5), lines=[fg.fn("", lambda x: g(x) if abs(g(x)) <= scale else None, -6, 6, n=120)]))
    if d == "easy":
        right = rng.choice(r)
        others = [v for v in range(-5, 6) if v and v not in r]
        near = [-v for v in r if -v not in r] + rng.sample(others, 4)
        bad = list(dict.fromkeys(near))[:3]
        return _mc(rng, "The graph of the polynomial function f is shown. Which expression must be a factor of f(x)?", f"x {_pm(-right)}",
                   [(f"x {_pm(-v)}", f"This would make f({_m(v)}) = 0, but the graph does not meet the x-axis at {_m(v)}." + (f" It does at {_m(-v)}." if -v in r else "")) for v in bad], "factoring",
                   f"The graph meets the x-axis at x = {_m(r[0])}, {_m(r[1])}, and {_m(r[2])}. A zero at {_m(right)} belongs to the factor x {_pm(-right)}.", ["polynomials", "graph", "zeros"], fig, 75)
    def rule(sign, zs):
        return f"f(x) = {'−' if sign < 0 else ''}{_factors(*(-z for z in zs))}"
    neg = [-v for v in r]
    if sorted(neg) == r:
        return sg_curve(rng, d)
    return _mc(rng, "The graph of the polynomial function f is shown. Which equation could define f?", rule(a, r),
               [(rule(a, neg), f"This function is 0 at {_m(neg[0])}, {_m(neg[1])}, and {_m(neg[2])}, the opposite numbers."), (rule(-a, r), f"This has the right zeros, but it {'falls' if a > 0 else 'rises'} on the far right, and the graph {'rises' if a > 0 else 'falls'}."), (rule(-a, neg), "Both the zeros and the direction on the far right are wrong.")], "factoring",
               f"The graph meets the x-axis at {_m(r[0])}, {_m(r[1])}, and {_m(r[2])}, so the factors are {', '.join(_sh(-v) for v in r[:2])}, and {_sh(-r[2])}. On the far right it {'rises' if a > 0 else 'falls'}, so there is {'no' if a > 0 else 'a'} minus sign in front.", ["polynomials", "graph", "equation"], fig, 95)


# ------------------------------------------------------------------ exponential functions
_GROWS = [("the number of users of an app", "Users", "month"), ("the number of bacteria in a dish", "Bacteria", "hour"), ("the number of views of a video", "Views", "day")]
_SHRINKS = [("the value of a computer, in dollars,", "Value (dollars)", "year"), ("the mass of a sample, in grams,", "Mass (grams)", "day"), ("the milligrams of a medicine left in the blood", "Medicine (mg)", "hour")]


def sg_exponential(rng, d):
    """The graph of y = a·bˣ: the start, the function, a value beyond the graph."""
    up = rng.random() < 0.5
    if up:
        b, last = rng.choice([(2, 4), (3, 3), (2, 5)])
        a = rng.choice([5, 10, 15, 20, 25])
    else:
        b, last = F(1, 2), 5
        a = rng.choice([160, 320, 800, 640])
    f = lambda x: a * float(b) ** x
    exact = lambda x: a * F(b) ** x
    what, yl, per = rng.choice(_GROWS if up else _SHRINKS)
    top = max(f(0), f(last))
    step = next(s for s in (10, 20, 25, 50, 100, 200, 250) if top / s <= 8)
    hi = step * math.ceil((top + 1) / step)
    seen = [0, 1, 2]
    fig = _fig(fg.graph("", f"Time ({per}s)", yl, (0, last + 1, 1), (0, hi, step), lines=[fg.fn("", f, 0, last, n=40)], points=[fg.point(x, float(exact(x)), f"({x}, {num_str(exact(x))})") for x in seen]))
    lead = f"The graph shows {what} x {per}s after it was first measured. Three points are marked."
    if "milligrams" in what:
        lead = lead.replace("after it was", "after they were")
    times = "twice" if b == 2 else "three times" if b == 3 else "half"
    if d == "easy":
        return _mc(rng, f"{lead} What is the best interpretation of the point (0, {a})?", f"At the first measurement the value was {a}.",
                   [(f"The value changes by {a} each {per}.", f"{a} is a value, not a change. From x = 0 to x = 1 the change is {_m(exact(1) - a)}."), (f"After {a} {per}s the value is 0.", f"The 0 is the time; {a} is the value."), (f"The value is {a} times as great after each {per}.", f"From {a} to {num_str(exact(1))} the value becomes {times} as great.")],
                   "growth_decay", f"The point has x = 0, the time of the first measurement, and y = {a}, the value then.", ["exponential", "graph", "interpret"], fig, 65)
    bs = "(1/2)" if b == F(1, 2) else str(b)
    if d == "medium":
        inv = "(1/2)" if b == 2 else "2" if b == F(1, 2) else "(1/3)"
        return _mc(rng, f"{lead} Which function models the value?", f"f(x) = {a}·{bs}^x",
                   [(f"f(x) = {a}·{inv}^x", f"This {'falls' if up else 'rises'}, but the graph {'rises' if up else 'falls'}."), (f"f(x) = {num_str(exact(1))}·{bs}^x", f"At x = 0 this gives {num_str(exact(1))}, but the graph starts at {a}."), (f"f(x) = {a} {_pm(int(exact(1) - a))}x", f"This changes by the same amount each {per}. At x = 2 it gives {_m(a + 2 * int(exact(1) - a))}, not {num_str(exact(2))}.")],
                   "growth_decay", f"At x = 0 the value is {a}. From {a} to {num_str(exact(1))} and from {num_str(exact(1))} to {num_str(exact(2))} it becomes {times} as great, so the factor is {b if up else '1/2'}.", ["exponential", "graph", "equation"], fig, 90)
    k = last + 1
    val = exact(k)
    ch = exact(last) - exact(last - 1)
    if val.denominator != 1:
        return sg_exponential(rng, d)
    ds = [(exact(last), f"That is the value at x = {last}, where the graph ends."), (exact(last) + ch, f"This {'adds' if up else 'takes away'} the change of the last {per} once more. The value is multiplied by {b if up else '1/2'}, not changed by a fixed amount."), (exact(k + 1), f"That is the value at x = {k + 1}."), (a * F(b) * k, f"This multiplies by {k} instead of using it as an exponent.")]
    ds = [(v, why) for v, why in ds if v > 0 and v.denominator == 1]
    if len({v for v, _ in ds}) < 3:
        return sg_exponential(rng, d)
    return _mc(rng, f"{lead} The value keeps changing in the same way. What is the value at x = {k}?", val, ds, "growth_decay",
               f"Each {per} the value becomes {times} as great, so f(x) = {a}·{bs}^x. At x = {k} it is {a} × {b if up else '1/2'}^{k} = {num_str(val)}.", ["exponential", "graph", "predict"], fig, 105, "multi_step_math")


def ex_which_form(rng, d):
    """Which equivalent form of an exponential function shows a value, or the change over another period."""
    a = rng.choice([100, 200, 400, 500, 800])
    if d == "easy":
        b, k = rng.choice([2, 3, 4, 5]), rng.choice([1, 2])
        a = rng.choice([v for v in (2, 3, 5, 6, 7) if v != b])      # with a = b, b² in another form would be f(1) as well
        right = f"f(x) = {a * b ** k}·{b}^(x − {k})"
        return _mc(rng, f"The function f is defined by f(x) = {a}·{b}^x. Which equivalent form displays the value of f({k}) as a constant or coefficient?", right,
                   [(f"f(x) = {a}·{b}^x", f"This shows f(0) = {a}."), (f"f(x) = {a * b ** (k + 1)}·{b}^(x − {k + 1})", f"This shows f({k + 1}) = {a * b ** (k + 1)}."), (f"f(x) = {a * b}·{b}^x · {b}^(−1)" if k == 2 else f"f(x) = {a}·{b * b}^(x/2)", "This has the same values, but f(" + str(k) + ") is not one of its numbers.")], "growth_decay",
                   f"In f(x) = {a * b ** k}·{b}^(x − {k}) the exponent is 0 at x = {k}, so the coefficient, {a * b ** k}, is f({k}).", ["exponential", "forms"], est=90)
    pct, n, per, big = rng.choice([(3, 12, "month", "year"), (2, 12, "month", "year"), (4, 7, "day", "week"), (5, 24, "hour", "day"), (2, 7, "day", "week"), (3, 4, "quarter", "year")])
    grow = _dec(F(100 + pct, 100))
    if d == "medium":
        whole = (1 + pct / 100) ** n
        shown = f"{whole:.2f}"
        return _mc(rng, f"A quantity grows by {pct}% each {per}. After t {big}s it is f(t) = {a}({grow})^({n}t). Which form displays, as the base, the factor by which the quantity grows in one {big}?", f"f(t) = {a}({grow}^{n})^t",
                   [(f"f(t) = {a}({grow})^({n}t)", f"The base here is the factor for one {per}."), (f"f(t) = {a}({grow}^{2 * n})^(t/2)", f"The base here is the factor for two {big}s."), (f"f(t) = {a}({grow}^t)^{n}", f"The base here is the factor for t {per}s; it changes with t.")], "growth_decay",
                   f"({grow}^{n})^t = {grow}^({n}t), so the forms are equivalent. With t as the exponent, the base {grow}^{n}, about {shown}, is the factor for one {big}.", ["exponential", "forms", "percent"], est=100)
    # hard: from the factor of a long period to the short one
    up = {"month": "monthly", "day": "daily", "hour": "hourly", "week": "weekly", "quarter": "quarterly"}[per]
    big_pct = rng.choice([20, 30, 40, 50, 60, 80])
    base = _dec(F(100 + big_pct, 100))
    return _mc(rng, f"A quantity grows by {big_pct}% each {big}. After t {big}s it is f(t) = {a}({base})^t. There are {n} {per}s in a {big}. Which form displays the {up} growth factor as the base?", f"f(t) = {a}({base}^(1/{n}))^({n}t)",
               [(f"f(t) = {a}({base}^{n})^(t/{n})", f"The base here is the factor for {n} {big}s."), (f"f(t) = {a}({base}/{n})^({n}t)", f"This is not equal to f(t): the factor for one {per} is a root of {base}, not a part of it."), (f"f(t) = {a}(1 + {_dec(F(big_pct, 100))}/{n})^({n}t)", f"This is not equal to f(t): growth of {big_pct}/{n} percent each {per} adds up to more than {big_pct}% in a {big}.")], "growth_decay",
               f"In t {big}s there are {n}t {per}s, so the exponent must be {n}t. The base must then be {base}^(1/{n}), because ({base}^(1/{n}))^({n}t) = {base}^t.", ["exponential", "forms", "percent"], est=115)


# ------------------------------------------------------------------ statistics and data
_COUNTED = [("the number of books that each of {n} students read last month", "Books", "student"), ("the number of goals in each of {n} games", "Goals", "game"), ("the number of pets that each of {n} families has", "Pets", "family"),
            ("the number of bus rides that each of {n} people took last week", "Rides", "person"), ("the number of phone calls in each of {n} hours", "Calls", "hour")]


def _dots(rng, lo, hi, n):
    vals = [rng.choice([v for v in range(lo, hi + 1)]) for _ in range(n)]
    return sorted(vals)


def sg_dot_plot(rng, d):
    """Median, range, mean or a missing value from a dot plot."""
    what, xl, one = rng.choice(_COUNTED)
    n = {"easy": 11, "medium": 10, "hard": 9}[d]
    v = _dots(rng, 0, 8, n)
    med, mean = statistics.median(v), F(sum(v), n)
    if max(v) - min(v) < 4 or med == mean or len(set(v)) < 5:
        return sg_dot_plot(rng, d)
    fig = _fig(fg.dot_plot("", xl, v, (0, 9, 1)))
    lead = f"The dot plot shows {what.format(n=n)}."
    tall = max(set(v), key=lambda x: (v.count(x), -x))
    if d == "easy":
        if rng.random() < 0.5:
            return _mc(rng, f"{lead} What is the median of the data?", v[n // 2],
                       [(F(max(v) + min(v), 2), "That is halfway between the least and the greatest value. The median is the middle dot in order."), (tall, "That is the value with the most dots."), (max(v), "That is the greatest value."), (max(v) - min(v), "That is the range.")], "mean_median_mode",
                       f"The median of {n} values is the {ordinal(n // 2 + 1)} in order. Counting the dots from the left, it is {v[n // 2]}.", ["statistics", "dot-plot", "median"], fig, 75)
        return _mc(rng, f"{lead} What is the range of the data?", max(v) - min(v),
                   [(max(v), "That is the greatest value. Subtract the least one."), (len(set(v)), "That is how many different values occur."), (9, "That is the length of the axis, not of the data."), (max(v.count(x) for x in v), "That is the height of the tallest stack.")], "spread",
                   f"The dots run from {min(v)} to {max(v)}, so the range is {max(v)} − {min(v)} = {max(v) - min(v)}.", ["statistics", "dot-plot", "range"], fig, 65)
    sums = " + ".join(f"{x}·{v.count(x)}" for x in sorted(set(v)) if x)
    if d == "medium":
        if abs(F(sum(set(v)), len(set(v))) - mean) < F(3, 20):                      # 4.29 beside 4.3
            return sg_dot_plot(rng, d)
        return _mc(rng, f"{lead} What is the mean of the data?", mean,
                   [(F(sum(set(v)), len(set(v))), "This averages the values on the axis once each. Every dot counts."), (med if med == int(med) else F(med), "That is the median."), (F(sum(v), len(set(v))), f"Divide by the number of dots, {n}, not by the number of different values."), (tall, "That is the value with the most dots.")], "mean_median_mode",
                   f"Each dot is one value. They add up to {sums} = {sum(v)}, and {sum(v)} ÷ {n} = {_dec(mean)}.", ["statistics", "dot-plot", "mean"], fig, 95, fmt=_short)
    goal = rng.randint(math.floor(mean) + 1, math.floor(mean) + 2)
    new = goal * (n + 1) - sum(v)
    if not 0 <= new <= 30:
        return sg_dot_plot(rng, d)
    return _mc(rng, f"{lead} One more {one} is added, and the mean of all {n + 1} values is then {goal}. What is the value for this {one}?", new,
               [(goal, "The added value must pull the mean up, so it is greater than the new mean."), (goal * (n + 1), "That is what all the values must add up to."), (goal * n - sum(v), f"The new mean is that of {n + 1} values, not {n}."), (sum(v), f"That is the sum of the {n} values shown.")], "mean_median_mode",
               f"The {n} dots add up to {sums} = {sum(v)}. All {n + 1} values must add up to {goal}·{n + 1} = {goal * (n + 1)}, so the new one is {goal * (n + 1)} − {sum(v)} = {new}.", ["statistics", "dot-plot", "mean"], fig, 115, "multi_step_math")


_MEASURED = [("ages, in years, of the members of a chess club", "Age (years)", 10, 10, "members"), ("travel times, in minutes, of the workers of a shop", "Time (minutes)", 0, 10, "workers"), ("masses, in grams, of the eggs in a crate", "Mass (grams)", 40, 5, "eggs"),
             ("scores of a class on a quiz", "Score", 50, 10, "students"), ("prices, in dollars, of the lamps in a store", "Price (dollars)", 0, 20, "lamps")]


def sg_histogram(rng, d):
    """How many values lie in part of a histogram, where the median lies, how small the mean can be."""
    what, xl, first, width, who = rng.choice(_MEASURED)
    counts = [rng.randint(1, 8) for _ in range(5)]
    N = sum(counts)
    cums = [sum(counts[:i + 1]) for i in range(5)]
    if any(2 * c == N for c in cums):
        return sg_histogram(rng, d)
    edges = [first + width * i for i in range(6)]
    fig = _fig(fg.histogram("", xl, who[0].upper() + who[1:], edges, counts, y=(0, 8, 1)))
    lead = f"The histogram shows the {what}. The first bar counts the values from {edges[0]} up to but not including {edges[1]}, and so on."
    inter = lambda i: f"{edges[i]} to {edges[i + 1]}"
    if d == "easy":
        i = rng.randint(1, 4)
        val = sum(counts[i:])
        return _mc(rng, f"{lead} How many of the values are at least {edges[i]}?", val,
                   [(N - val, f"That is the number of values below {edges[i]}."), (counts[i], f"That is only the bar from {inter(i)}." if i < 4 else "That is the last bar."), (N, "That is the number of all the values."), (val + counts[i - 1], f"This counts the bar from {inter(i - 1)} as well.")], "mean_median_mode",
                   f"Add the heights of the bars from {edges[i]} upward: {' + '.join(map(str, counts[i:]))} = {val}." if i < 4 else f"Only the last bar lies at {edges[i]} or more. Its height is {val}.", ["statistics", "histogram"], fig, 70)
    if d == "medium":
        m = next(i for i in range(5) if 2 * cums[i] > N)
        order = f"the {ordinal(N // 2 + 1)} value" if N % 2 else f"halfway between the {ordinal(N // 2)} and the {ordinal(N // 2 + 1)} value"
        return _mc(rng, f"{lead} In which interval does the median lie?", inter(m), [(inter(i), f"Up to {edges[i + 1]} there are {cums[i]} of the {N} values, " + ("less than half." if i < m else "but the middle is reached earlier.")) for i in range(5) if i != m], "mean_median_mode",
                   f"There are {N} values, so the median is {order} in order. The bars reach {', '.join(map(str, cums))} values, so it lies in the interval {inter(m)}.", ["statistics", "histogram", "median"], fig, 90)
    least = F(sum(c * e for c, e in zip(counts, edges)), N)
    mids = least + F(width, 2)
    if (least * 100).denominator != 1:
        return sg_histogram(rng, d)
    return _mc(rng, f"{lead} What is the least possible mean of the values?", least,
               [(mids, "This takes the middle of each interval. The values could all lie at its lower end."), (least + width, "This takes the upper end of each interval."), (F(sum(edges[:5]), 5), "This averages the lower ends without counting how many values each bar has."), (edges[0], "All the values would have to be in the first bar.")], "mean_median_mode",
               f"The mean is least when every value is the lowest of its interval: ({' + '.join(f'{c}·{e}' for c, e in zip(counts, edges) if e)})/{N} = {_dec(least)}.", ["statistics", "histogram", "mean"], fig, 115, "multi_step_math", _short)


def sg_box_plot(rng, d):
    """The median and the range of box plots, compared or after a change."""
    what, unit = rng.choice([("Quiz scores", "points"), ("Waiting times (minutes)", "minutes"), ("Daily high temperatures (°F)", "degrees"), ("Plant heights (cm)", "centimeters")])
    if d == "easy":
        a = rng.randrange(10, 40, 5)
        m = a + rng.choice([10, 15, 20])
        z = m + rng.choice([10, 15, 20, 25])
        A = (a, a + rng.randint(3, m - a - 3), m, m + rng.randint(3, z - m - 3), z)
        return _box_question(rng, what, unit, A, _fig(fg.boxplot("", what, [("", A)], (a - 5, z + 5, 5))))
    def five():                                              # the least value, the median and the greatest value lie on ticks
        a = rng.randrange(10, 40, 10)
        m = a + rng.choice([20, 30])
        z = m + rng.choice([20, 30, 40])
        return a, a + rng.randint(6, m - a - 6), m, m + rng.randint(6, z - m - 6), z
    A, B = five(), five()
    rng_a, rng_b = A[4] - A[0], B[4] - B[0]
    if A[2] == B[2] or rng_a == rng_b or A[0] == B[0] and A[4] == B[4]:
        return sg_box_plot(rng, d)
    fig = _fig(fg.boxplot("", what, [("A", A), ("B", B)], (0, 100, 10)))
    lead = f"The box plots show {what[0].lower() + what[1:]} for two groups, A and B."
    hm, lm = ("A", "B") if A[2] > B[2] else ("B", "A")
    hr, lr = ("A", "B") if rng_a > rng_b else ("B", "A")
    sizes = f"The medians are {A[2]} and {B[2]}. The ranges are {A[4]} − {A[0]} = {rng_a} and {B[4]} − {B[0]} = {rng_b}."
    if d == "medium":
        def says(m, r):
            return f"The median is greater for {m}, and the range is greater for {r}."
        return _mc(rng, f"{lead} Which statement is true?", says(hm, hr), [(says(lm, hr), sizes), (says(hm, lr), sizes), (says(lm, lr), sizes)], "spread", f"{sizes} So the median is greater for {hm}, and the range is greater for {hr}.", ["statistics", "box-plot", "compare"], fig, 90)
    g, five_, other = (("A", A, B) if rng.random() < 0.5 else ("B", B, A))
    drop = rng.choice([3, 4, 6, 7, 8]) if five_[4] < 90 else -rng.choice([3, 4, 5])
    new = five_[4] + drop
    was, o = five_[4] - five_[0], other[4] - other[0]
    val = abs(was + drop - o)
    if not val or val in (was + drop, abs(was - o)):
        return sg_box_plot(rng, d)
    return _mc(rng, f"{lead} The greatest value of {g} was recorded wrongly. It is {new}, not {five_[4]}. By how much do the ranges of the two groups differ after the correction?", val,
               [(abs(was - o), "That is the difference before the correction."), (was + drop, f"That is the new range of {g} itself."), (o, "That is the range of the other group."), (abs(drop), f"That is how much the greatest value of {g} changes."), (abs(five_[2] - other[2]), "That is the difference between the medians.")], "spread",
               f"The range of {g} becomes {new} − {five_[0]} = {was + drop}. The range of the other group is {other[4]} − {other[0]} = {o}. They differ by {val}.", ["statistics", "box-plot", "range"], fig, 110, "multi_step_math")


def _box_question(rng, what, unit, A, fig):
    lead = f"The box plot shows {what[0].lower() + what[1:]}."
    size = A[4] - A[0]
    if rng.random() < 0.5:
        return _mc(rng, f"{lead} What is the median, in {unit}?", A[2], [(F(A[0] + A[4], 2), "That is halfway between the two ends. The line inside the box marks the median."), (A[1], "That is the left side of the box."), (A[3], "That is the right side of the box."), (size, "That is the range.")], "mean_median_mode",
                   f"The line inside the box marks the median, {A[2]}.", ["statistics", "box-plot", "median"], fig, 60, fmt=_short)
    return _mc(rng, f"{lead} What is the range, in {unit}?", size, [(A[3] - A[1], "That is the width of the box. The range goes from one end of the whole plot to the other."), (A[4], "That is the greatest value. Subtract the least one."), (A[2], "That is the median."), (A[4] - A[2], "That is the distance from the median to the greatest value.")], "spread",
               f"The plot runs from {A[0]} to {A[4]}, so the range is {A[4]} − {A[0]} = {size}.", ["statistics", "box-plot", "range"], fig, 65)


def _sd2(v):
    """The square of the standard deviation, exactly."""
    m = F(sum(v), len(v))
    return sum((x - m) ** 2 for x in v) / len(v)


def _center_and_spread(rng, mean, spread, note_mean, note_spread):
    """The true statement about two data sets and three false ones. ``mean`` and ``spread`` name the set that has
    the greater one, or are None. The two notes say how the means and how the spreads compare."""
    long = rng.random() < 0.5
    def say(m, s):
        first = f"The mean of set {m} is greater" if m else "The means are equal"
        if m and m == s:
            return f"{first}, and {'its standard deviation is greater too' if long else 'so is its standard deviation'}."
        if s:
            return f"{first}, and the standard deviation of set {s} is greater."
        return f"{first}, and {'so are the standard deviations' if not m and not long else 'the standard deviations are equal'}."
    who = mean or spread
    other = "B" if who == "A" else "A"
    cases = [(who, None), (None, who), (who, who), (None, None), (None, other)]
    wrong = [(say(m, s), " ".join(n for n, bad in ((note_mean, m != mean), (note_spread, s != spread)) if bad)) for m, s in cases if (m, s) != (mean, spread)]
    return say(mean, spread), rng.sample(wrong, 3)


def sg_two_spreads(rng, d):
    """Center and spread of two data sets by eye: the same shape in another place has the same standard deviation."""
    if d == "easy":                                          # set B is described by what is done to set A
        n = rng.randint(7, 10)
        v = sorted(rng.randint(2, 9) for _ in range(n))
        if v[-1] - v[0] < 4 or len(set(v)) < 4 or v.count(v[0]) > 1 or v.count(v[-1]) > 1:
            raise _Again
        what, xl, _ = rng.choice([c for c in _COUNTED if c[1] != "Calls"])
        fig = _fig(fg.dot_plot("Set A", xl, v, (0, 10, 1)))
        c = rng.randint(2, 6)
        kind = rng.choice(["shift", "shift", "apart", "together"])
        lead = f"The dot plot shows data set A, {what.format(n=n)}."
        if kind == "shift":
            told, mean, spread = f"Each value of data set B is {c} greater than the matching value of set A.", "B", None
            nm, ns = f"Every value is {c} greater in set B, and so is the mean.", "Adding the same number to every value leaves the distances between the values as they are."
        else:
            c = 1 if kind == "together" else rng.choice([1, 2])
            way = ("less", "greater") if kind == "apart" else ("greater", "less")
            told = f"Data set B has the same values, except that its least value is {c} {way[0]} and its greatest value is {c} {way[1]}."
            mean, spread = None, "B" if kind == "apart" else "A"
            nm = f"One value is {c} less and another {c} greater, so the sum stays the same, and so does the mean."
            ns = f"The two ends move {'away from' if kind == 'apart' else 'toward'} the mean, so set B is {'more' if kind == 'apart' else 'less'} spread out."
        right, wrong = _center_and_spread(rng, mean, spread, nm, ns)
        return _mc(rng, f"{lead} {told} Which statement is true?", right, wrong, "spread", f"{nm} {ns}", ["statistics", "dot-plot", "standard-deviation"], fig, 85)
    if d == "medium":                                        # two sets in one table
        size, shapes = rng.choice([(10, [(1, 2, 4, 2, 1), (3, 1, 2, 1, 3)]), (12, [(1, 2, 6, 2, 1), (4, 2, 0, 2, 4)]), (12, [(0, 3, 6, 3, 0), (3, 2, 2, 2, 3)]), (10, [(0, 2, 6, 2, 0), (2, 2, 2, 2, 2)])])
        tight, wide = shapes
        first = rng.randint(1, 20)
        if rng.random() < 0.5:                               # the same shape in another place
            shape, move = rng.choice([tight, wide, (1, 4, 3, size - 9, 1), (size - 8, 3, 2, 2, 1)]), 2
            low, high = shape + (0,) * move, (0,) * move + shape
            mean, spread = rng.choice("AB"), None
            sets = {mean: high, "AB".replace(mean, ""): low}
            nm = f"Set {mean} has the same frequencies {move} rows farther down, so each of its values is {move} greater, and so is its mean."
            ns = "The frequencies follow each other in the same way in both sets, so the values are spread out alike."
        else:
            mean, spread = None, rng.choice("AB")
            sets = {spread: wide, "AB".replace(spread, ""): tight}
            nm = f"Both sets are symmetric around {first + 2}, so {first + 2} is the mean of each."
            ns = f"More values of set {spread} lie far from the mean."
        rows = [[first + i, a, b] for i, (a, b) in enumerate(zip(sets["A"], sets["B"])) if a or b]
        right, wrong = _center_and_spread(rng, mean, spread, nm, ns)
        return _mc(rng, f"The table shows how often each value occurs in data set A and in data set B. Each set has {size} values. Which statement is true?", right, wrong, "spread", f"{nm} {ns}",
                   ["statistics", "table", "standard-deviation"], _table("Frequencies in two data sets", ["Value", "Set A", "Set B"], rows), 95)
    n = 6
    v = sorted(rng.randint(4, 14) for _ in range(n))
    if v[-1] - v[0] < 5 or v[1] - v[0] < 2 or v[-1] - v[-2] < 2 or len(set(v)) < 5:
        raise _Again
    c, e = rng.randint(2, 4), 1
    fig = _fig(fg.dot_plot("Set A", "Value", v, (2, 16, 2)))
    up, down = [x + c for x in v], [x - c for x in v]
    apart, together = [v[0] - e, *v[1:-1], v[-1] + e], [v[0] + e, *v[1:-1], v[-1] - e]
    top = [*v[:-1], v[-1] + n]
    show = lambda w: ", ".join(map(str, w))
    stay = "so the mean stays the same"
    rows = {"up": (up, f"Each value of set A is raised by {c} here. The mean rises by {c}, and the distances between the values stay the same."), "down": (down, f"Each value of set A is lowered by {c} here. The mean falls by {c}, and the distances between the values stay the same."),
            "apart": (apart, f"The least value is {e} less and the greatest {e} greater, {stay} and the spread grows."), "together": (together, f"The least value is {e} greater and the greatest {e} less, {stay} and the spread shrinks."),
            "top": (top, "Only the greatest value is raised. The mean rises, and the spread grows.")}
    ask, right, wrong = rng.choice([("the same standard deviation as set A and a greater mean", "up", ("down", "apart", "top")), ("the same standard deviation as set A and a smaller mean", "down", ("up", "together", "apart")),
                                    ("the same mean as set A and a greater standard deviation", "apart", ("up", "together", "top")), ("the same mean as set A and a smaller standard deviation", "together", ("down", "apart", "up"))])
    return _mc(rng, f"The dot plot shows the six values of data set A. Which data set has {ask}?", show(rows[right][0]), [(show(rows[k][0]), rows[k][1]) for k in wrong], "spread",
               f"Set A is {show(v)}. {rows[right][1]}", ["statistics", "dot-plot", "standard-deviation"], fig, 110)


def sg_journey(rng, d):
    """A distance–time graph made of straight pieces: a stop, the fastest part, a mean speed."""
    name = rng.choice(NAMES)
    # the way, the unit, what one step up the graph stands for, and the slowest and fastest speed in units per hour
    how, unit, big, slow, quick = rng.choice([("cycles to a friend's house", "kilometers", 1, 6, 30), ("takes a bus to the library", "miles", 1, 6, 40), ("drives to the coast", "miles", 5, 15, 70)])
    ts = [0]
    for _ in range(4):
        ts.append(ts[-1] + rng.choice([10, 20, 30]))
    ups = [rng.randint(1, 5) for _ in range(4)]
    stop = rng.randint(1, 2)
    ups[stop] = 0
    ys = [0]
    for u in ups:
        ys.append(ys[-1] + u * big)
    speeds = [F(ys[i + 1] - ys[i], ts[i + 1] - ts[i]) for i in range(4)]
    if len(set(speeds)) < 4 or ts[-1] > 100 or not all(slow <= 60 * v <= quick for i, v in enumerate(speeds) if i != stop):
        return sg_journey(rng, d)
    top, grid = ys[-1], big                                  # every corner of the graph lies on a line of the grid
    fig = _fig(fg.line_graph("", "Time (minutes)", f"Distance ({unit})", (0, ts[-1] + 10, 10), (0, grid * (top // grid + 1), grid), [("", list(zip(ts, ys)))],
                               alt=f"Straight lines join the points {', '.join(f'({t}, {y})' for t, y in zip(ts, ys))}. Horizontal axis: Time (minutes), 0 to {ts[-1] + 10}. Vertical axis: Distance ({unit}), 0 to {grid * (top // grid + 1)}."))
    lead = f"{name} {how}. The graph shows the distance from home, in {unit}, x minutes after the start."
    part = lambda i: f"from {ts[i]} to {ts[i + 1]} minutes"
    if d == "easy":
        return _mc(rng, f"{lead} During which part of the trip did {name} stand still?", part(stop), [(part(i), f"The distance grows from {ys[i]} to {_count(ys[i + 1], unit)} there.") for i in range(4) if i != stop], "graphs",
                   f"While {name} stands still, the distance does not change and the graph is level. That is {part(stop)}, at {_count(ys[stop], unit)}.", ["data", "graph", "rate"], fig, 65)
    if d == "medium":
        fast = max(range(4), key=lambda i: speeds[i])
        return _mc(rng, f"{lead} During which part of the trip was {name} fastest?", part(fast), [(part(i), f"{_count(ys[i + 1] - ys[i], unit)} in {ts[i + 1] - ts[i]} minutes is slower than {_count(ys[fast + 1] - ys[fast], unit)} in {ts[fast + 1] - ts[fast]} minutes.") for i in range(4) if i != fast], "graphs",
                   f"The speed is the slope of the graph. {part(fast)[0].upper() + part(fast)[1:]} the distance grows by {_count(ys[fast + 1] - ys[fast], unit)} in {ts[fast + 1] - ts[fast]} minutes, the steepest part.", ["data", "graph", "rate"], fig, 85)
    whole = F(top * 60, ts[-1])
    moving = F(top * 60, ts[-1] - (ts[stop + 1] - ts[stop]))
    if (whole * 10).denominator != 1 or moving == whole:
        return sg_journey(rng, d)
    return _mc(rng, f"{lead} What was the average speed over the whole trip, the stop included, in {unit} per hour?", whole,
               [(moving, "This leaves the time of the stop out."), (F(top, 1), f"That is the distance in {unit}. Divide it by the time."), (F(top * 100, ts[-1]), "An hour has 60 minutes, not 100."), (max(speeds) * 60, "That is the speed on the fastest part."), (sum(speeds) * 15, "This averages the speeds of the four parts, which do not last equally long."),
                (F(top * 60, ts[-1] + ts[stop + 1] - ts[stop]), "This counts the time of the stop twice."), (min(v for v in speeds if v) * 60, "That is the speed on the slowest part.")], "graphs",
               f"{name} covers {top} {unit} in {ts[-1]} minutes. In an hour that would be {top} ÷ {ts[-1]} × 60 = {_dec(whole)} {unit}.", ["data", "graph", "average-speed"], fig, 110, "multi_step_math", _short)


def sg_scatter_fit(rng, d):
    """Which line, or which kind of function, fits the points of a scatterplot."""
    xs = [1, 2, 3, 4, 5, 6, 7, 8]
    wob = lambda s: rng.choice([-1, 1]) * rng.random() * s
    if d == "easy":
        kind = rng.choice(["up", "down", "none"])
        if kind == "none":
            ys = [rng.uniform(1.5, 9) for _ in xs]
        else:
            m = rng.uniform(0.7, 1.0) * (1 if kind == "up" else -1)
            ys = [(1.5 if m > 0 else 9.2) + m * x + wob(0.7) for x in xs]
        ys = [round(min(9.8, max(0.3, y)), 1) for y in ys]
        r = _corr(xs, ys)
        if (kind == "none" and abs(r) > 0.2) or (kind != "none" and abs(r) < 0.9):
            return sg_scatter_fit(rng, d)
        fig = _fig(fg.scatter_plot("", "x", "y", (0, 9, 1), (0, 10, 2), list(zip(xs, ys))))
        words = {"up": "As x increases, y tends to increase.", "down": "As x increases, y tends to decrease.", "none": "There is no clear linear association between x and y.", "same": "y has the same value for every x."}
        notes = {"up": "That needs points that rise from left to right as a whole.", "down": "That needs points that fall from left to right as a whole.", "none": "The points follow a clear direction.", "same": "The points lie at different heights."}
        return _mc(rng, "Which statement best describes the data in the scatterplot?", words[kind], [(words[k], notes[k]) for k in ("up", "down", "none", "same") if k != kind], "model_interpret",
                   {"up": "From left to right the points rise as a whole.", "down": "From left to right the points fall as a whole.", "none": "The points show no direction: high and low values of y occur all along the x-axis."}[kind], ["data", "scatterplot", "association"], fig, 60)
    if d == "medium":
        m, b = rng.choice([1, 2, -1, -2]), 0
        b = rng.randint(1, 4) if m > 0 else rng.randint(-m * 8 + 2, 19)
        ys = [round(m * x + b + wob(0.8), 1) for x in xs]
        if not (0 < min(ys) and max(ys) < 20) or abs(_corr(xs, ys)) < 0.97 or abs(sum(ys) / 8 - (m * 4.5 + b)) > 0.3:
            return sg_scatter_fit(rng, d)
        fig = _fig(fg.scatter_plot("", "x", "y", (0, 9, 1), (0, 20, 4), list(zip(xs, ys))))
        at = lambda mm, bb, x: _m(mm * x + bb)
        far = b + 6 if b + 6 + m * 8 <= 24 and b < 13 else b - 6
        return _mc(rng, "Which equation is the best model for the data in the scatterplot?", f"y = {_lin(m, b)}",
                   [(f"y = {_lin(-m, b)}", f"This line {'falls' if m > 0 else 'rises'}, but the points {'rise' if m > 0 else 'fall'}."), (f"y = {_lin(m, far)}", f"At x = 4 this gives {at(m, far, 4)}, but the points near x = 4 lie near {at(m, b, 4)}."), (f"y = {_lin(b, m)}", f"At x = 4 this gives {at(b, m, 4)}, but the points near x = 4 lie near {at(m, b, 4)}.") if b != m else (f"y = {_lin(3 * m, b)}", f"At x = 4 this gives {at(3 * m, b, 4)}, but the points near x = 4 lie near {at(m, b, 4)}.")], "model_interpret",
                   f"The points lie close to a line that {'rises' if m > 0 else 'falls'} by about {abs(m)} for each step of 1 in x and would meet the y-axis near {b}.", ["data", "scatterplot", "equation"], fig, 85)
    kind = rng.choice(["quad", "exp", "line"])
    if kind == "quad":
        a, h, k = rng.choice([(1, 4, 1), (1, 5, 1), (-1, 4, 18), (-1, 5, 18)])
        f = lambda x: a * (x - h) ** 2 + k
        right, why = f"y = {'−' if a < 0 else ''}(x − {h})² + {k}", f"The points {'fall and then rise' if a > 0 else 'rise and then fall'}, with the turning point near ({h}, {k}). That is the shape of a parabola."
        wrong = [(f"y = {'' if a < 0 else '−'}(x − {h})² + {19 - k}", "This parabola opens the other way."), (f"y = {'2' if a > 0 else '−2'}x + {k if a > 0 else 18}", "A line does not turn around."), (f"y = {'2(1.3)' if a > 0 else '18(0.8)'}^x", "An exponential function only rises or only falls.")]
    elif kind == "exp":
        a, b = rng.choice([(2, F(13, 10)), (3, F(5, 4)), (18, F(7, 10)), (16, F(3, 5))])
        f = lambda x: a * float(b) ** x
        up = b > 1
        right, why = f"y = {a}({_dec(b)})^x", f"The points {'rise faster and faster' if up else 'fall quickly at first and then more and more slowly'}, and at x = 0 they would lie near {a}. That is the shape of an exponential function."
        wrong = [(f"y = {a}({_dec(1 / b if (1 / b * 100).denominator == 1 else (F(4, 5) if up else F(3, 2)))})^x", f"This function {'falls' if up else 'rises'}."), (f"y = {'2' if up else '−2'}x + {a}", f"On a line the change in y is the same for each step. Here the steps become {'greater' if up else 'smaller'}."), (f"y = −(x − 4)² + {18 if up else 16}", "This parabola rises and then falls.")]
    else:
        m, b = rng.choice([(2, 2), (2, 1), (-2, 18), (-2, 19)])
        f = lambda x: m * x + b
        right, why = f"y = {_lin(m, b)}", f"The points {'rise' if m > 0 else 'fall'} by about the same amount, {abs(m)}, for each step of 1 in x. That is a line."
        wrong = [(f"y = {b if m < 0 else 2}({'0.5' if m < 0 else '1.5'})^x", "This curve changes by very different amounts from step to step."), (f"y = (x − 4)² + {b if m > 0 else 2}", "This parabola falls and then rises."), (f"y = {_lin(-m, b)}", f"This line {'falls' if m > 0 else 'rises'}.")]
    ys = [round(f(x) + wob(0.5), 1) for x in xs]
    if min(ys) <= 0 or max(ys) > 27:
        return sg_scatter_fit(rng, d)
    hi = 20 if max(ys) < 20 else 30
    fig = _fig(fg.scatter_plot("", "x", "y", (0, 9, 1), (0, hi, hi // 5), list(zip(xs, ys))))
    return _mc(rng, "Which equation is the best model for the data in the scatterplot?", right, wrong, "model_interpret", why, ["data", "scatterplot", "model"], fig, 100)


def _corr(xs, ys):
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))


# ------------------------------------------------------------------ ratios and percentages
def rp_derived(rng, d):
    """Units made by multiplying or dividing two others: kilowatt-hours, person-hours, people per square mile."""
    if d == "easy":
        kind = rng.choice(["energy", "work"])
        if kind == "energy":
            kw, h = rng.choice([F(1, 2), F(3, 2), 2, 3, F(5, 2), 4, F(6, 5)]), rng.randint(3, 12)
            val = kw * h
            return _mc(rng, f"A heater with a power of {_dec(kw)} kilowatts runs for {h} hours. How many kilowatt-hours of energy does it use?", val,
                       [(h / F(kw), "This divides. Kilowatt-hours are kilowatts times hours."), (kw + h, "Kilowatts and hours are multiplied, not added."), (h, "That is the number of hours."), (val * 60, "This turns the hours into minutes; the unit is the kilowatt-hour.")], "unit_rate",
                       f"Kilowatt-hours are kilowatts times hours: {_dec(kw)} × {h} = {_dec(F(val))}.", ["units", "derived"], est=65, fmt=_short)
        n, h = rng.randint(3, 12), rng.choice([3, 4, 5, 6, 7])
        return _mc(rng, f"{n} volunteers each work {h} hours to clean up a park. How many person-hours of work is that?", n * h,
                   [(n + h, "Persons and hours are multiplied, not added."), (h, "That is the number of hours for each person."), (n * 8, f"This takes 8 hours for each person, but they work {h}."), (n * h * h, "This counts the hours twice.")], "unit_rate", f"Person-hours are persons times hours: {n} × {h} = {n * h}.", ["units", "derived"], est=60)
    if d == "medium":
        dens, area = rng.choice([40, 60, 85, 120, 150, 240, 320]), rng.choice([25, 40, 50, 75, 120, 160])
        people = dens * area
        if rng.random() < 0.5:
            return _mc(rng, f"A county has {people:,} inhabitants and an area of {area} square miles. What is its population density, in people per square mile?", dens,
                       [(F(area * 1000, people), "This is upside down: square miles for each 1,000 people."), (people - area, "Divide the people by the area; don't subtract."), (dens * 10, "The decimal point is one place off."), (F(people, 2 * area), "This divides by twice the area.")], "unit_rate", f"People per square mile are people divided by square miles: {people:,} ÷ {area} = {dens}.", ["units", "density"], est=75, fmt=_short)
        return _mc(rng, f"A county has a population density of {dens} people per square mile and an area of {area} square miles. How many people live in the county?", people,
                   [(F(dens, area), "This divides. There are that many people in each square mile, so multiply."), (dens + area, "Multiply the density by the area; don't add."), (dens, "That is the number of people in one square mile."), (people * 10, "The decimal point is one place off.")], "unit_rate", f"{dens} people in each of {area} square miles make {dens} × {area} = {people:,}.", ["units", "density"], est=75, fmt=_short)
    kw, hours, days, cents = rng.choice([F(3, 2), 2, F(6, 5), F(4, 5), F(1, 2)]), rng.randint(2, 8), rng.choice([20, 25, 30]), rng.choice([10, 15, 20, 25])
    watts, energy = int(kw * 1000), kw * hours * days
    cost = F(energy * cents, 100)
    if (cost * 100).denominator != 1:
        return rp_derived(rng, d)
    return _numeric_mc(rng, f"A pump with a power of {watts:,} watts runs {hours} hours a day for {days} days. Electricity costs ${cents / 100:.2f} per kilowatt-hour. What does it cost to run the pump, in dollars? (1 kilowatt = 1,000 watts)", cost,
                       [(kw * hours * F(cents, 100), "That is the cost of one day."), (kw * days * F(cents, 100), f"This leaves out that the pump runs {hours} hours a day."), (energy, "That is the number of kilowatt-hours, not the cost."), (cost * 10, "The decimal point is one place off.")], subskill="unit_rate",
                       explanation=f"{watts:,} watts are {_dec(kw)} kilowatts. In {days} days the pump uses {_dec(kw)} × {hours} × {days} = {_dec(energy)} kilowatt-hours, which cost {_dec(energy)} × {cents / 100:.2f} = {_dec(cost)} dollars.", tags=["units", "derived", "multi-step"], est=110,
                       qtype="multi_step_math", fmt=cost_text, verify=f"cost={num_str(cost)}")


def cost_text(v):
    v = F(v)
    return f"${int(v):,}" if v.denominator == 1 else f"${float(_rounded(v, 2)):,.2f}"


def rp_growth_factor(rng, d):
    """A percent change as a factor and back, also above 100%."""
    if d == "easy":
        up = rng.random() < 0.5
        p = rng.choice([4, 5, 6, 8, 12, 15, 30, 45] + ([110, 120, 150, 200, 250] if up else []))
        f = F(100 + p if up else 100 - p, 100)
        word = "increases" if up else "decreases"
        return _mc(rng, f"The number of members of a club {word} by {p}%. By what number is the number of members multiplied?", _dec(f),
                   [(_dec(F(p, 100)), f"Multiplying by this gives only the change, {p}% of the members."), (_dec(F(100 - p, 100)) if up and p < 100 else _dec(F(100 + p, 100)) if not up else _dec(F(p, 100) + 2), f"This is the factor for {'a decrease' if up else 'an increase'} of {p}%." if p < 100 or not up else f"An increase of {p}% is added to the 100% that were there, once."),
                    (str(p), f"{p}% is {_dec(F(p, 100))}, not {p}.") if p > 9 else (_dec(1 + F(p, 10) if up else 1 - F(p, 10)), f"{p}% is {_dec(F(p, 100))}, not {_dec(F(p, 10))}.")], "percent_change",
                   f"The {'old number, 100%, stays, and ' + str(p) + '% is added' if up else 'old number was 100%, and ' + str(p) + '% is taken away'}: {100 + p if up else 100 - p}%, or {_dec(f)}.", ["percent", "factor"], est=60)
    if d == "medium":
        f = rng.choice([F(7, 5), F(9, 4), F(5, 2), F(3, 1), F(13, 5), F(31, 20), F(9, 5), F(27, 25), F(41, 20), F(17, 20), F(3, 4), F(16, 25)])
        up = f > 1
        pct = abs(f - 1) * 100
        return _numeric_mc(rng, f"The value of a painting was multiplied by {_dec(f)} within ten years. By what percent did the value {'increase' if up else 'decrease'}?", pct,
                           [(f * 100, f"That is the new value as a percent of the old one. The {'increase' if up else 'decrease'} is the difference from 100%."), (f, f"{_dec(f)} is a factor, not a percent."), (abs(200 - f * 100) if up else 100 + pct, "Compare the factor with 1, not with 2." if up else "This adds the change to 100% instead of naming the change."), (pct * F(1, 10), "The decimal point is one place off.")], subskill="percent_change",
                           explanation=f"The new value is {_dec(f * 100)}% of the old one. That is {'an increase' if up else 'a decrease'} of {_dec(pct)}%, the difference from 100%.", tags=["percent", "factor"], est=75, fmt=lambda v: f"{_dec(F(v))}%", verify=f"{_dec(pct)}%")
    p, q = rng.choice([20, 25, 30, 40, 50, 60, 100]), rng.choice([10, 20, 25, 30, 40])
    f = F(100 + p, 100) * F(100 - q, 100)
    if f == 1:
        return rp_growth_factor(rng, d)
    up = f > 1
    pct = abs(f - 1) * 100
    naive = p - q
    if (f * 1000).denominator != 1:
        return rp_growth_factor(rng, d)
    def say(v, rises):
        return f"It {'increased' if rises else 'decreased'} by {_dec(F(v))}%."
    others = [(say(p, True), "That is the change of the first year only."), (say(p + q, True), "The second change goes the other way, so the two are not added."), (say(q, False), "That is the change of the second year only.")]
    wrong = [(say(abs(naive), naive > 0) if naive else "It did not change.", f"The {q}% is taken from the price after the first year, not from the first price."), *rng.sample(others, 2)]
    if len({w for w, _ in wrong} - {say(pct, up)}) < 3:
        return rp_growth_factor(rng, d)
    return _mc(rng, f"The price of a share increased by {p}% in the first year and decreased by {q}% in the second year. How did the price change over the two years as a whole?", say(pct, up), wrong, "percent_change",
               f"The factors are {_dec(F(100 + p, 100))} and {_dec(F(100 - q, 100))}. Their product is {_dec(f)}, so the price is {_dec(f * 100)}% of what it was.", ["percent", "factor", "successive"], est=95)


def pr_scaled(rng, d):
    """In a proportional relationship, both quantities change by the same factor."""
    if d == "easy":
        k = rng.choice([2, 3, 4, 5, F(1, 2), F(3, 2)])
        a = rng.choice([6, 12, 18, 24, 30, 42])
        many = {2: "twice", 3: "three times", 4: "four times", 5: "five times", F(1, 2): "half", F(3, 2): "1.5 times"}[k]
        given, ask, what = rng.choice([
            (f"The cost of posters is proportional to their number. A certain number of posters costs ${a}.", f"What is the cost, in dollars, of {many} as many posters?", "cost"),
            (f"The distance between two towns on a map is proportional to the real distance. Two towns are {a} centimeters apart on the map.", f"How many centimeters apart on this map are two towns whose real distance is {many} as great?", "distance"),
            (f"The amount of paint needed is proportional to the area to be painted. A certain area takes {a} liters.", f"How many liters does {many} that area take?", "amount"),
            (f"{rng.choice(NAMES)} is paid in proportion to the number of hours worked. A certain number of hours pays ${10 * a}.", f"How many dollars does {many} that number of hours pay?", "pay")])
        a = 10 * a if what == "pay" else a
        return _mc(rng, f"{given} {ask}", a * k,
                   [(F(a) / k, "This changes it the other way. Both quantities change by the same factor."), (a, f"That is the {what} before the change."), (a + k, "Multiply by the factor; don't add it."), (a * k * k, "The factor counts once, not twice."), (a * k + a, f"This adds the {what} before the change once more.")], "direct_proportion",
                   f"In a proportional relationship both quantities are multiplied by the same factor: {a} × {_dec(F(k))} = {_dec(F(a * k))}.", ["proportion", "scale"], est=60, fmt=_short)
    if d == "medium":
        p, up = rng.choice([10, 15, 20, 25, 30, 40, 60]), rng.random() < 0.5
        word = "increases" if up else "decreases"
        f = _dec(F(100 + p if up else 100 - p, 100))
        c = rng.choice([2, 3, 5, 10])
        return _mc(rng, f"The quantity y is proportional to x: y = {c}x. If the value of x {word} by {p}%, how does the value of y change?", f"It {word} by {p}%.",
                   [(f"It {word} by {_dec(F(p * c))}%.", f"The {c} multiplies the old and the new value alike, so it does not change the percent."), (f"It {word} by {p}.", f"The change is {p} percent of the old value, not a fixed number."), (f"It {'decreases' if up else 'increases'} by {_dec(F(p * c))}%.", f"Both quantities change in the same direction, and the {c} does not change the percent.")], "direct_proportion",
                   f"The new x is {f} times the old one, so the new y is {c}·{f}x = {f}·({c}x), {f} times the old y.", ["proportion", "percent"], est=75)
    m, n = rng.choice([(3, 2), (5, 2), (4, 3), (5, 4), (3, 4), (2, 3)])
    s, first = rng.choice([2, 3, 5]), 12 * rng.randint(2, 7)
    then = first * m // n
    return _mc(rng, f"The quantity y is proportional to x. When x is multiplied by {m}/{n}, y {'grows' if m > n else 'shrinks'} to {then}. What is the value of y when the original x is multiplied by {s}?", first * s,
               [(then * s, f"This multiplies {then} by {s}. Go back to the original value of y first."), (first, "That is the original value of y."), (F(then * m * s, n), f"Divide by {m}/{n} to get back to the original value; don't multiply."), (F(first, s), f"This divides by {s}.")], "direct_proportion",
               f"y is multiplied by {m}/{n} as well, so the original y was {then} ÷ {m}/{n} = {first}. With x multiplied by {s}, y is {first}·{s} = {first * s}.", ["proportion", "scale", "multi-step"], est=105, kind="multi_step_math", fmt=_short)


# ------------------------------------------------------------------ geometry and trigonometry
def an_congruent(rng, d):
    """What proves that two triangles are congruent or similar, and what follows from it."""
    names = rng.choice([("ABC", "DEF"), ("PQR", "XYZ"), ("JKL", "RST"), ("ABC", "KLM")])
    T, U = names
    side = lambda t, i, j: t[i] + t[j]
    if d == "easy":
        a, b = rng.randint(25, 80), rng.randint(25, 80)
        s = rng.sample(range(4, 20), 3)
        if a == b or a + b >= 150:
            return an_congruent(rng, d)
        c = 180 - a - b
        if rng.random() < 0.5:
            i = rng.randrange(3)
            j, k = [v for v in range(3) if v != i]
            val = {0: a, 1: b, 2: c}[i]
            return _mc(rng, f"Triangle {T} is congruent to triangle {U}, where {T[0]}, {T[1]}, and {T[2]} correspond to {U[0]}, {U[1]}, and {U[2]}. Angle {T[0]} measures {a}° and angle {T[1]} measures {b}°. What is the measure of angle {U[i]}, in degrees?", val,
                       [({0: a, 1: b, 2: c}[j], f"That is the measure of angle {U[j]}."), ({0: a, 1: b, 2: c}[k], f"That is the measure of angle {U[k]}."), (180 - val, f"That is what the other two angles add up to.")], "triangle_angles",
                       f"Corresponding angles of congruent triangles are equal. Angle {U[i]} corresponds to angle {T[i]}" + (f", which measures {val}°." if i < 2 else f", and 180 − {a} − {b} = {c}."), ["triangles", "congruence"], est=70)
        i = rng.randrange(3)
        pairs = [(0, 1), (1, 2), (0, 2)]
        p = pairs[i]
        return _mc(rng, f"Triangle {T} is congruent to triangle {U}, where {T[0]}, {T[1]}, and {T[2]} correspond to {U[0]}, {U[1]}, and {U[2]}. {side(T, 0, 1)} = {s[0]}, {side(T, 1, 2)} = {s[1]}, and {side(T, 0, 2)} = {s[2]}. What is the length of {side(U, *p)}?", s[i],
                   [(s[k], f"That is the length of {side(U, *pairs[k])}.") for k in range(3) if k != i] + [(sum(s), "That is the perimeter.")], "triangle_angles", f"{side(U, *p)} corresponds to {side(T, *p)}, so it has the same length, {s[i]}.", ["triangles", "congruence"], est=65) if max(s) < sum(s) - max(s) else an_congruent(rng, d)
    if d == "medium":
        # one angle and one side are known to be equal, or two angles: what completes the proof
        v = rng.choice([(0, 1, 2), (1, 0, 2), (2, 0, 1)])
        i, j, k = v
        ang = f"Angle {T[i]} is congruent to angle {U[i]}"
        s1 = lambda t: "".join(sorted(t[i] + t[j], key=t.index))
        s2 = lambda t: "".join(sorted(t[i] + t[k], key=t.index))
        s3 = lambda t: "".join(sorted(t[j] + t[k], key=t.index))
        if rng.random() < 0.5:
            return _mc(rng, f"In triangles {T} and {U}, {s1(T)} = {s1(U)} and angle {T[i]} is congruent to angle {U[i]}. Which additional fact is enough to prove that the two triangles are congruent?", f"{s2(T)} = {s2(U)}",
                       [(f"{s3(T)} = {s3(U)}", f"Angle {T[i]} does not lie between {s1(T)} and {s3(T)}. Two different triangles can have these two sides and this angle."), (f"{s1(T)} = {s2(U)}", f"This compares sides that do not correspond."), (f"Angle {T[j]} and angle {T[k]} add up to angle {U[j]} plus angle {U[k]}", f"This already follows from the equal angles at {T[i]} and {U[i]}; it adds nothing.")], "triangle_angles",
                       f"{s1(T)} and {s2(T)} are the two sides that form angle {T[i]}. Two sides and the angle between them fix a triangle (side-angle-side).", ["triangles", "congruence", "sufficiency"], est=95)
        return _mc(rng, f"In triangles {T} and {U}, {ang[0].lower() + ang[1:]}. Which additional fact is enough to prove that the two triangles are similar?", f"Angle {T[j]} is congruent to angle {U[j]}",
                   [(f"{s1(T)} = {s1(U)}", "One pair of angles and one pair of sides leave the shape open."), (f"{s3(T)} is twice as long as {s3(U)}", "One pair of angles and the ratio of one pair of sides leave the shape open."), (f"Angle {T[j]} is congruent to angle {T[k]}", f"This says something about triangle {T} only.")], "triangle_angles",
                   "Two pairs of equal angles make the third pair equal too, because the angles of every triangle add up to 180°. Triangles with equal angles are similar.", ["triangles", "similarity", "sufficiency"], est=90)
    k = rng.choice([2, 3, F(3, 2), F(5, 2)])
    a, b = rng.choice([4, 6, 8, 10, 12]), rng.choice([5, 7, 9, 14, 16])
    if a == b or (a * k).denominator != 1 or (b * k).denominator != 1:
        return an_congruent(rng, d)
    ang = rng.randint(35, 80)
    return _mc(rng, f"In triangles {T} and {U}, {side(T, 0, 1)} = {a}, {side(T, 0, 2)} = {b}, {side(U, 0, 1)} = {_m(a * k)}, and {side(U, 0, 2)} = {_m(b * k)}. Angle {T[0]} and angle {U[0]} each measure {ang}°. Which statement must be true?", f"{side(U, 1, 2)} is {_dec(F(k))} times as long as {side(T, 1, 2)}, and angle {T[1]} is congruent to angle {U[1]}.",
               [(f"{side(U, 1, 2)} is {_dec(F(k))} times as long as {side(T, 1, 2)}, and angle {U[1]} is {_dec(F(k))} times as large as angle {T[1]}.", "In similar triangles the lengths change by the scale factor; the angles stay the same."), (f"{side(U, 1, 2)} is as long as {side(T, 1, 2)}, and angle {T[1]} is congruent to angle {U[1]}.", f"The other sides of {U} are {_dec(F(k))} times as long, so this side is too."),
                (f"Triangle {T} is congruent to triangle {U}.", f"Congruent triangles have equal sides, but {a} is not {_m(a * k)}.")], "triangle_angles",
               f"The two sides that form the equal angles have the same ratio: {_m(a * k)}/{a} = {_m(b * k)}/{b} = {_dec(F(k))}. So the triangles are similar. The third side has the same ratio, and corresponding angles are equal.", ["triangles", "similarity", "scale"], est=110)


def ci_moved(rng, d):
    """A circle in the xy-plane: whether a point lies on it, the equation after a change, a diameter given by its ends."""
    def eq(h, k, r2):
        return f"{_factor(-h)}² + {_factor(-k, 'y')}² = {num_str(r2)}"
    h, k, r = rng.randint(-6, 6), rng.randint(-6, 6), rng.choice([5, 10, 13]) if d == "easy" else rng.randint(2, 9)
    if h == k or abs(h) == abs(k) or not h or not k:
        return ci_moved(rng, d)
    if d == "easy":
        u, v = {5: (3, 4), 10: (6, 8), 13: (5, 12)}[r]
        if rng.random() < 0.5:
            u, v = v, u
        su, sv = rng.choice([1, -1]), rng.choice([1, -1])
        x, y = h + su * u, k + sv * v
        ds = [((h + su * r, k + sv * r), None), ((-x, -y), None), ((h, k), "That is the center of the circle, not a point on it."), ((u, v), None)]
        out = []
        for (p, q), why in ds:
            left = (p - h) ** 2 + (q - k) ** 2
            if left != r * r:
                out.append((f"({_m(p)}, {_m(q)})", why or f"{_b(p - h)}² + {_b(q - k)}² = {left}, not {r * r}."))
        if len(out) < 3:
            return ci_moved(rng, d)
        return _mc(rng, f"The equation {eq(h, k, r * r)} represents a circle in the xy-plane. Which point lies on the circle?", f"({_m(x)}, {_m(y)})", out, "circumference_area",
                   f"A point lies on the circle if its coordinates satisfy the equation: {_b(x - h)}² + {_b(y - k)}² = {(x - h) ** 2} + {(y - k) ** 2} = {r * r}.", ["geometry", "circle", "equation"], est=80)
    if d == "medium":
        dx, dy = rng.choice([v for v in range(-5, 6) if v]), rng.choice([v for v in range(-5, 6) if v])
        big = rng.random() < 0.4
        f = rng.choice([2, 3]) if big else 1
        if h + dx == 0 or k + dy == 0:
            return ci_moved(rng, d)
        move = f"{_count(abs(dx), 'units')} to the {'right' if dx > 0 else 'left'} and {_count(abs(dy), 'units')} {'up' if dy > 0 else 'down'}"
        if big:
            return _mc(rng, f"Circle A in the xy-plane has the equation {eq(h, k, r * r)}. Circle B has the same center and a radius {'twice' if f == 2 else 'three times'} as long. Which equation represents circle B?", eq(h, k, (f * r) ** 2),
                       [(eq(h, k, f * r * r), f"The right side is the square of the radius. A radius of {f * r} gives {f * f * r * r}."), (eq(f * h, f * k, r * r), "This moves the center and keeps the radius."), (eq(h, k, f * r), "The right side is the square of the radius, not the radius.")], "circumference_area",
                       f"Circle A has a radius of {r}, so circle B has a radius of {f * r}. The left side stays the same, and the right side becomes {f * r}² = {(f * r) ** 2}.", ["geometry", "circle", "equation"], est=85)
        return _mc(rng, f"The graph of {eq(h, k, r * r)} in the xy-plane is moved {move}. Which equation represents the circle in its new place?", eq(h + dx, k + dy, r * r),
                   [(eq(h - dx, k - dy, r * r), f"The center of this circle is ({_m(h - dx)}, {_m(k - dy)}), on the opposite side."), (eq(h + dx, k - dy, r * r) if k != dy else eq(h - dx, k + dy, r * r), "One of the two moves goes the wrong way."), (eq(h, k, r * r + dx + dy) if r * r + dx + dy > 0 and dx + dy else eq(h, k, r * r + 5), "A move does not change the radius; it changes the center.")], "circumference_area",
                   f"The center moves from ({_m(h)}, {_m(k)}) to ({_m(h + dx)}, {_m(k + dy)}), and the radius stays {r}.", ["geometry", "circle", "equation", "transformation"], est=90)
    u, v = rng.choice([(3, 4), (4, 3), (6, 8), (5, 12), (2, 1), (1, 3), (2, 3)])
    u, v = u * rng.choice([1, -1]), v * rng.choice([1, -1])
    r2 = u * u + v * v
    p, q = (h - u, k - v), (h + u, k + v)
    return _mc(rng, f"In the xy-plane, the points ({_m(p[0])}, {_m(p[1])}) and ({_m(q[0])}, {_m(q[1])}) are the ends of a diameter of a circle. Which equation represents the circle?", eq(h, k, r2),
               [(eq(h, k, 4 * r2), f"{4 * r2} is the square of the diameter. The right side is the square of the radius, {r2}."), (eq(-h, -k, r2), f"The center of this circle is ({_m(-h)}, {_m(-k)}). The midpoint of the diameter is ({_m(h)}, {_m(k)})."), (eq(p[0], p[1], r2) if all(p) else eq(q[0], q[1], r2), "This puts the center at one end of the diameter.")], "circumference_area",
               f"The center is the midpoint, ({_m(h)}, {_m(k)}). The square of its distance from ({_m(q[0])}, {_m(q[1])}) is {_b(u)}² + {_b(v)}² = {r2}, the square of the radius.", ["geometry", "circle", "equation", "distance"], est=110, kind="multi_step_math")


_EXACT = {30: ("1/2", "√3/2", "√3/3"), 45: ("√2/2", "√2/2", "1"), 60: ("√3/2", "1/2", "√3")}


def tr_unit_circle(rng, d):
    """Sine and cosine as coordinates on the unit circle, for angles in degrees and in radians beyond the first quadrant."""
    neg = lambda v: v[1:] if v.startswith("−") else "−" + v
    base = rng.choice([30, 45, 60])
    quadrant = rng.choice([1, 2, 3])
    ang = {1: 180 - base, 2: 180 + base, 3: 360 - base}[quadrant]
    s, c, t = _EXACT[base]
    s, c, t = (s, neg(c), neg(t)) if quadrant == 1 else (neg(s), neg(c), t) if quadrant == 2 else (neg(s), c, neg(t))
    rad = _t(F(ang, 180), "π")
    where = {1: "second", 2: "third", 3: "fourth"}[quadrant]
    if d == "easy":
        right = f"({c}, {s})"
        return _mc(rng, f"In the xy-plane, point P lies on the circle with center (0, 0) and radius 1. The ray from the center through P makes an angle of {ang}°, measured counterclockwise from the positive x-axis. What are the coordinates of P?", right,
                   [(f"({s}, {c})", "The coordinates are swapped: x is the cosine and y is the sine."), (f"({neg(c)}, {s})", f"At {ang}° the point lies to the {'left' if c.startswith('−') else 'right'} of the y-axis."), (f"({c}, {neg(s)})", f"At {ang}° the point lies {'below' if s.startswith('−') else 'above'} the x-axis.")] if s != c and s != neg(c) else
                   [(f"({neg(c)}, {s})", f"At {ang}° the point lies to the {'left' if c.startswith('−') else 'right'} of the y-axis."), (f"({c}, {neg(s)})", f"At {ang}° the point lies {'below' if s.startswith('−') else 'above'} the x-axis."), (f"({neg(c)}, {neg(s)})", f"That point is at {(ang + 180) % 360}°, opposite P.")], "sohcahtoa",
                   f"P is (cos {ang}°, sin {ang}°). The angle ends {base}° from the x-axis in the {where} quadrant, so the size of the coordinates is that for {base}°, and the signs are those of that quadrant.", ["trigonometry", "unit-circle"], est=85)
    fn, val = rng.choice([("sin", s), ("cos", c)] + ([("tan", t)] if d == "hard" else []))
    if d == "medium":
        others = {s: "sin", c: "cos"}
        opts = [(neg(val), f"In the {where} quadrant, the {'y' if fn == 'sin' else 'x'}-coordinate is {'negative' if val.startswith('−') else 'positive'}.")]
        for a2, row in _EXACT.items():
            for v in row[:2]:
                w = "−" + v if val.startswith("−") else v
                if w != val:
                    opts.append((w, f"This belongs to an angle {a2 if v == row[0] and fn == 'sin' or v == row[1] and fn == 'cos' else 90 - a2}° from the x-axis; {rad} ends {base}° from it."))
        return _mc(rng, f"What is the value of {fn}({rad})?", val, list({t_: (t_, w_) for t_, w_ in reversed(opts)}.values())[::-1], "sohcahtoa",
                   f"{rad} radians are {ang}°. That ends {base}° from the x-axis in the {where} quadrant, where the {'sine' if fn == 'sin' else 'cosine'} is {'negative' if val.startswith('−') else 'positive'}: {val}.", ["trigonometry", "unit-circle", "radians"], est=85)
    # hard: another angle with the same sine or cosine
    a = rng.choice([v for v in range(10, 90, 5) if v != 45])
    fn = rng.choice(["sin", "cos"])
    right = 180 - a if fn == "sin" else 360 - a
    return _mc(rng, f"If 0 < x < 360 and x ≠ {a}, for what value of x is {fn} x° = {fn} {a}°?", right,
               [(360 - a if fn == "sin" else 180 - a, f"The {'sine' if fn == 'sin' else 'cosine'} of this angle has the same size and the opposite sign."), (180 + a, f"The point lies opposite, so its {'sine' if fn == 'sin' else 'cosine'} has the opposite sign."), (90 - a, f"The {'cosine' if fn == 'sin' else 'sine'} of this angle equals {fn} {a}°.")], "sohcahtoa",
               f"The {'sine is the y-coordinate' if fn == 'sin' else 'cosine is the x-coordinate'} of the point on the unit circle. The other point with the same {'height lies at 180° − ' if fn == 'sin' else 'x-coordinate lies at 360° − '}{a}° = {right}°.", ["trigonometry", "unit-circle", "symmetry"], est=100)


def tr_similar(rng, d):
    """Sine, cosine and tangent of corresponding angles in similar right triangles."""
    p, q, r = rng.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29)])
    if rng.random() < 0.5:
        p, q = q, p
    k = rng.randint(2, 6)
    T, U = rng.choice([("ABC", "DEF"), ("JKL", "RST"), ("ABC", "XYZ")])
    lead = f"Triangle {T} is similar to triangle {U}, where {T[0]}, {T[1]}, and {T[2]} correspond to {U[0]}, {U[1]}, and {U[2]}. Angles {T[2]} and {U[2]} are right angles."
    ratio = {"sin": (p, r), "cos": (q, r), "tan": (p, q)}
    fn = rng.choice(list(ratio))
    n, m = ratio[fn]
    if d == "easy":                                          # one ratio is given in one triangle
        return _mc(rng, f"{lead} If {fn} {T[0]} = {n}/{m}, what is the value of {fn} {U[0]}?", f"{n}/{m}",
                   [(f"{m}/{n}", f"This is {fn} {U[0]} upside down."), (_low(n * k, m), "A larger triangle of the same shape has the same ratios."), (_low(*{"sin": (q, r), "cos": (p, r), "tan": (q, r)}[fn]), f"That is the {'cosine' if fn in ('sin', 'tan') else 'sine'} of the same angle.")], "sohcahtoa",
                   f"{T[0]} and {U[0]} correspond, so they are equal angles, and equal angles have the same {'sine' if fn == 'sin' else 'cosine' if fn == 'cos' else 'tangent'}.", ["trigonometry", "similarity"], est=65)
    a, b, c = p * k, q * k, r * k
    if d == "medium":
        return _mc(rng, f"{lead} In triangle {T}, {T[1]}{T[2]} = {a}, {T[0]}{T[2]} = {b}, and {T[0]}{T[1]} = {c}. What is the value of {fn} {U[0]}?", _low(n, m),
                   [(_low(*v), f"That is {f} {U[0]}.") for f, v in ratio.items() if f != fn] + [(_low(m, n), f"This is {fn} {U[0]} upside down.")], "sohcahtoa",
                   f"Angle {U[0]} equals angle {T[0]}. For angle {T[0]}, the opposite side is {T[1]}{T[2]} = {a}, the adjacent side is {T[0]}{T[2]} = {b}, and the hypotenuse is {c}. So {fn} {U[0]} = {n * k}/{m * k} = {_low(n, m)}.", ["trigonometry", "similarity"], est=85)
    give, want = rng.choice([("hyp", "opp"), ("hyp", "adj"), ("opp", "adj"), ("adj", "opp")])
    side = {"opp": (p, U[1] + U[2]), "adj": (q, U[0] + U[2]), "hyp": (r, U[0] + U[1])}
    val, given = side[want][0] * k, side[give][0] * k
    third = ({"opp", "adj", "hyp"} - {give, want}).pop()
    if fn == "tan" and {give, want} == {"opp", "adj"}:
        fn, (n, m) = "sin", ratio["sin"]
    return _mc(rng, f"{lead} In triangle {T}, {fn} {T[0]} = {n}/{m}. In triangle {U}, {side[give][1]} = {given}. What is the length of {side[want][1]}?", val,
               [(side[third][0] * k, f"That is the length of {side[third][1]}."), (side[want][0], f"That length goes with {side[give][1]} = {side[give][0]}. Here it is {k} times as long."), (F(given * side[give][0], side[want][0]), "The ratio is used upside down here."), (given, f"That is {side[give][1]} itself.")], "sohcahtoa",
               f"Angle {U[0]} equals angle {T[0]}, so {fn} {U[0]} = {n}/{m}. A right triangle with this ratio has sides {p}, {q}, and {r} times some number. {side[give][1]} = {given} = {k}·{side[give][0]}, so {side[want][1]} = {k}·{side[want][0]} = {val}.", ["trigonometry", "similarity", "multi-step"], est=110, kind="multi_step_math")


# ------------------------------------------------------------------ which skill has which type
def _all(*fns):
    fns = [_fresh(fn) for fn in fns]
    return {t: list(fns) for t in ("easy", "medium", "hard")}


FAMILIES = {
    "linear_equations": _all(sg_line_context, sg_line_rule, sg_budget_line, le_constraint, le_meaning, le_solution_count),
    "systems_of_equations": _all(sg_two_lines),
    "linear_inequalities": _all(sg_region, li_table),
    "quadratics": _all(sg_parabola, sg_height, sg_line_parabola, q_which_form),
    "polynomials": _all(sg_curve),
    "exponential": _all(sg_exponential, ex_which_form),
    "statistics": _all(sg_dot_plot, sg_histogram, sg_box_plot, sg_two_spreads),
    "data_analysis": _all(sg_journey),
    "scatterplots": _all(sg_scatter_fit),
    "ratios_percentages_units": _all(rp_derived, rp_growth_factor),
    "proportions": _all(pr_scaled),
    "angles_polygons": _all(an_congruent),
    "circles": _all(ci_moved),
    "trigonometry": _all(tr_unit_circle, tr_similar),
}


def families(exam_id: str, skill: str, tier: str) -> list:
    """The types of one skill and tier; exam_plans.py leaves out what a test does not ask."""
    fns = list(FAMILIES.get(skill, {}).get(tier, []))
    if exam_id == "sat" and skill == "quadratics" and tier != "easy":
        fns.append(psat_math.qs_solve)          # the PSATs have it from psat_math.EXTRA
    if exam_id == "psat89" and skill == "statistics":
        fns += [fn for fn in fns if fn.__name__ == "sg_two_spreads"] * 3          # its bank is small and draws a type a few times only
    return fns
