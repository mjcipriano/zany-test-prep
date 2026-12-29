"""AP Precalculus: polynomials, exponential functions and logarithms at the level of the course.

Until v3.21 these three skills drew the SAT's and the ACT's questions: multiplying binomials, reading a percent off a
growth factor, log₃ 81. The course assumes all that (Course and Exam Description, "Effective Fall 2026", pages 7 and 33 to 72)
and asks about other things: extrema and points of inflection, even and odd functions, constant differences, long division,
the binomial theorem; a model from two points, a change of the unit of time, equivalent forms, the base e; logarithmic
scales, features of a logarithm's graph, inequalities, and logarithmic models. ``Course.sources`` in ap_exams.py points the
skills here. Codes in brackets are the topics of the description.

Every number is computed, and the keys are worked out again from the printed text in tools/tests/test_precalc_core.py."""
from __future__ import annotations

import functools
import math
import re
from itertools import combinations

from .ap_core import Degenerate, F, coef, m, num, nz, poly, sg, sub, sup, table, table_of, text
from .calc_graphs import n_
from .util import bracket, factor, factors, joined, term

COUNT = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven"}
PART = {2: "half", 3: "third", 4: "quarter", 5: "fifth", 6: "sixth", 10: "tenth"}
NTH = {1: "first", 2: "second", 3: "third", 4: "fourth", 5: "fifth"}


# ------------------------------------------------------------------ helpers, also for topics_apprecalc
def sturdy(fn):
    """Draw again until the numbers fit. Some families here ask much of one draw (three real zeros, a unique solution),
    more than the 80 tries of ap_core.retrying find."""
    @functools.wraps(fn)
    def family(rng, d):
        for _ in range(4000):
            try:
                return fn(rng, d)
            except Degenerate:
                continue
        raise RuntimeError(f"{fn.__name__}: no draw fits at {d}")
    return family


def need(*conditions):
    if not all(conditions):
        raise Degenerate


def ask(rng, prompt, right, wrong, why, *, sub, first=0, stim=None, tags=(), est=80):
    """Options in words or symbols. The first ``first`` wrong ones are always used. The others are drawn so that the right
    answer is the longest option about a quarter of the time, and the shortest about a quarter of the time, as far as the
    family's wrong answers allow."""
    kept, seen = [], {right}
    for option, note in wrong:
        if option is not None and option not in seen:
            seen.add(option)
            kept.append((option, note))
    need(len(kept) >= 3)
    rest = kept[first:]
    rng.shuffle(rest)
    choices = [kept[:first] + list(c) for c in combinations(rest, max(0, 3 - first))] if first < 3 else [kept[:3]]
    place = lambda c: (len(right) > max(len(o) for o, _ in c)) - (len(right) < min(len(o) for o, _ in c))
    want = rng.choice([1, -1, 0, 0])
    chosen = next((c for w in (want, 0) for c in choices if place(c) == w), choices[0])
    return text(rng, prompt, right, chosen, sub=sub, why=why, est=est, tags=list(tags), stim=stim,
                qtype="data_interpretation" if stim else "multiple_choice")


def number(rng, prompt, value, wrong, why, *, sub, fmt=n_, stim=None, tags=(), est=80):
    """One number. Three of the family's own mistakes, the likeliest first on each side, so that the right answer is the
    smallest, a middle or the largest option about equally often. ``value`` may be (number, text)."""
    pair = lambda v: v if isinstance(v, tuple) else (float(v), fmt(v))
    x0, right = pair(value)
    gap = 0.02 if re.search(r"\.\d{3}$", right) else 1e-9            # 0.150 beside 0.151 tests nothing but the rounding
    below, above, seen = [], [], [x0]
    for v, note in wrong:
        if v is None:
            continue
        x, shown = pair(v)
        if all(abs(x - s) > gap for s in seen):
            seen.append(x)
            (below if x < x0 else above).append((shown, note))
    ways = [k for k in range(4) if k <= len(below) and 3 - k <= len(above)]
    need(ways)
    k = rng.choice(ways)
    chosen = below[:k] + above[:3 - k]
    # the answer is not the only option with a minus sign, nor the only one without
    need(x0 == 0 or any(o.startswith("−") == right.startswith("−") for o, _ in chosen))
    return text(rng, prompt, right, chosen, sub=sub, why=why, est=est, tags=list(tags), stim=stim,
                qtype="data_interpretation" if stim else "multiple_choice")


def spread(rng, prompt, val, wrong, *, sub, why, est=80, tags=(), stim=None, fmt=m, qtype="multiple_choice"):
    """ap_core.num for the older families of the course, but from the family's own mistakes only, each with its reason.
    Where they are too few it falls back on ap_core.num, which fills in a near number."""
    try:
        body = number(rng, prompt, val, wrong, why, sub=sub, fmt=fmt, stim=stim, tags=tags, est=est)
    except Degenerate:
        return num(rng, prompt, val, wrong, sub=sub, why=why, est=est, tags=tags, stim=stim, fmt=fmt, qtype=qtype)
    return {**body, "question_type": qtype}


def grid(rng, prompt, firsts, seconds, note, why, *, join, **kw):
    """Two statements in two versions each, the right one first; ``note(a, b)`` explains a wrong pair, where a and b say
    whether the parts are right."""
    opt = lambda i, j: join.format(firsts[i], seconds[j])
    return ask(rng, prompt, opt(0, 0), [(opt(i, j), note(i == 0, j == 0)) for i, j in ((0, 1), (1, 0), (1, 1))], why, **kw)


def spots(xs, word="and"):
    """x = 2, x = 5 and x = 7"""
    s = [f"x = {m(x)}" for x in xs]
    return s[0] + " only" if len(s) == 1 else ", ".join(s[:-1]) + f" {word} {s[-1]}"


def pw(base, expo):
    """A power as it is printed: 2ˣ, 2^(x + 3), (1/2)^x."""
    b = m(base) if F(base).denominator == 1 and base > 0 else f"({m(base)})"
    return f"{b}ˣ" if expo == "x" else f"{b}^({expo})"


def lg(b):
    return "ln" if b == "e" else f"log{sub(b)}"


def quotient(a, b):
    """12/4 = 3, but only 1/3 when that is what the fraction is already."""
    return f"{n_(a)}/{n_(b)}" + ("" if m(F(a) / b) == f"{n_(a)}/{n_(b)}" else f" = {m(F(a) / b)}")


def listed(values):
    return ", ".join(n_(v) for v in values)


# =========================================================================== polynomials [1.4, 1.5, 1.11]
_UP, _DOWN = "increasing", "decreasing"


def _stretches(cuts):
    """The intervals between the cuts, written as inequalities."""
    return [f"x < {m(cuts[0])}"] + [f"{m(a)} < x < {m(b)}" for a, b in zip(cuts, cuts[1:])] + [f"x > {m(cuts[-1])}"]


@sturdy
def pl_extrema(rng, d):
    """[1.4] Local and global extrema: from where p rises and falls, from its values, from its factors."""
    if d == "easy":
        cuts = sorted(rng.sample(range(-6, 8), 3))
        way = rng.choice([1, -1])
        dirs = [_UP if way * s > 0 else _DOWN for s in (1, -1, 1, -1)]
        tops = [c for i, c in enumerate(cuts) if dirs[i] == _UP]
        lows = [c for i, c in enumerate(cuts) if dirs[i] == _DOWN]
        high = rng.random() < 0.5
        right, other = (tops, lows) if high else (lows, tops)
        sign = "from increasing to decreasing" if high else "from decreasing to increasing"
        wrong = [(spots(other), f"There p changes {'from decreasing to increasing' if high else 'from increasing to decreasing'}, so p has a local {'minimum' if high else 'maximum'}."),
                 (spots(cuts), f"p changes direction at all three, but only {sign} makes a local {'maximum' if high else 'minimum'}.")]
        wrong += [(spots(right[:1]), f"p changes {sign} at x = {m(right[1])} as well.")] if len(right) == 2 else [
            *[(spots(sorted([right[0], c])), f"At x = {m(c)} p changes the other way.") for c in other], (spots(other[:1]), f"At x = {m(other[0])} p changes the other way.")]
        return ask(rng, f"The table shows where the polynomial function p is increasing and where it is decreasing. At what values of x does p have a local {'maximum' if high else 'minimum'}?",
                   spots(right), wrong, f"p changes {sign} at {spots(right).removesuffix(' only')}, and nowhere else.", sub="extrema_inflection", first=1, tags=["polynomials", "extrema"], est=60,
                   stim=table("Behavior of p", ["Interval", "p is"], [[a, b] for a, b in zip(_stretches(cuts), dirs)]))
    if d == "medium":
        cuts = sorted(rng.sample(range(-5, 7), 3))
        up = rng.random() < 0.5                                     # both ends rise: the outer two are minima
        sizes = rng.sample(range(1, 9), 2)
        mid = rng.randint(-4, 6)
        outer = [mid - s if up else mid + s for s in sizes]
        best, second = (min(outer), max(outer)) if up else (max(outer), min(outer))
        a, b = ("minimum", "maximum") if up else ("maximum", "minimum")
        return ask(rng, f"A polynomial function p of degree 4 has exactly three local extrema: p({m(cuts[0])}) = {m(outer[0])}, p({m(cuts[1])}) = {m(mid)} and p({m(cuts[2])}) = {m(outer[1])}. "
                        "What global extrema does p have?", f"A global {a} of {m(best)}, and no global {b}",
                   [(f"A global {a} of {m(best)} and a global {b} of {m(mid)}", f"{m(mid)} is only a local {b}. The degree is even, and p {'increases' if up else 'decreases'} without bound at both ends."),
                    (f"A global {a} of {m(second)}, and no global {b}", f"{m(second)} is a local {a}, but {m(best)} is {'less' if up else 'greater'}."),
                    (f"A global {b} of {m(mid)}, and no global {a}", f"{m(mid)} is only a local {b}, because p {'increases' if up else 'decreases'} without bound at both ends."),
                    ("No global minimum and no global maximum", "That is so for a polynomial of odd degree. One of even degree always has a global minimum or a global maximum.")],
                   f"The value in the middle, {m(mid)}, is the {'greatest' if up else 'least'} of the three, so p {'falls, rises, falls and rises' if up else 'rises, falls, rises and falls'}. Both ends go {'up' if up else 'down'} without bound, so there is no "
                   f"global {b}. The {'lowest' if up else 'highest'} point is at the {'smaller' if up else 'greater'} of the two local {'minima' if up else 'maxima'}, {m(best)}.",
                   sub="extrema_inflection", first=2, tags=["polynomials", "extrema"], est=100)
    k = rng.choice([2, 3, 3, 4])
    zs = sorted(rng.sample(range(-6, 7), k))
    mult = [rng.choice([1, 1, 2, 2, 3]) for _ in zs]
    deg, even, flat = sum(mult), sum(v == 2 for v in mult), sum(v == 3 for v in mult)
    need(even + flat, deg <= 7)
    ans = k - 1 + even
    order = list(zip(zs, mult))
    rng.shuffle(order)
    p = "".join(factor(-z) + (sup(v) if v > 1 else "") for z, v in sorted(order, key=lambda t: t[0] != 0))
    touch = [z for z, v in zip(zs, mult) if v == 2]
    return number(rng, f"How many local extrema does the polynomial function p(x) = {p} have?", ans,
                  [(deg - 1, f"A polynomial of degree {deg} has at most {deg - 1} local extrema. This one has fewer.") if deg - 1 != ans else (ans + 1, "Count the turns of the graph once each."),
                   (k - 1, f"There is one between each two neighboring zeros. The graph also turns at {spots(touch).removesuffix(' only')}, where it touches the axis.") if even else (k, f"There are {k} zeros, and one local extremum between each two neighboring ones."),
                   (k, f"That is the number of distinct zeros."), (deg, "That is the degree."), (ans - 1, "Go along the graph from the least zero to the greatest and count every turn."), (even, "The graph also turns between each two neighboring zeros.") if even else (0, "p is 0 at each zero and not between them, so it must turn there."),
                   (ans + 1, "At a zero of multiplicity 3 the graph flattens, but it goes on in the same direction." if flat else "Go along the graph from the least zero to the greatest and count every turn."), (ans + 2, "Count the turns of the graph once each.")],
                  f"Between two neighboring zeros the graph leaves the axis and comes back, so it turns {'once' if k == 2 else 'once in each of the ' + str(k - 1) + ' gaps'}"
                  + (f". It also turns at {spots(touch).removesuffix(' only')}, where the zero has multiplicity 2 and the graph only touches the axis" if even else "")
                  + (". At a zero of multiplicity 3 it crosses the axis and does not turn" if flat else "") + f". That makes {ans}.",
                  sub="extrema_inflection", tags=["polynomials", "extrema", "multiplicity"], est=110)


_STATES = [(a, b) for a in (_UP, _DOWN) for b in (_UP, _DOWN)]          # (p, its rate of change)


def _next(state):
    """What can follow: a turn, where the concavity allows it, or a change of concavity."""
    p, rate = state
    out = [(p, _DOWN if rate == _UP else _UP)]
    if (p == _UP) == (rate == _DOWN):
        out.append((_DOWN if p == _UP else _UP, rate))
    return out


@sturdy
def pl_inflection(rng, d):
    """[1.4] Points of inflection: where the rate of change stops rising and starts falling, or the reverse."""
    if d == "easy":
        want = rng.choice(["flex", "max", "min"])
        left = rng.choice(_STATES) if want == "flex" else (_UP, _DOWN) if want == "max" else (_DOWN, _UP)
        right_ = (left[0], _DOWN if left[1] == _UP else _UP) if want == "flex" else (_DOWN if left[0] == _UP else _UP, left[1])
        x = rng.randint(-6, 9)
        kind = "A point of inflection" if left[0] == right_[0] else "A local maximum" if left[0] == _UP else "A local minimum"
        notes = {"A point of inflection": "There the rate of change must switch from increasing to decreasing or the reverse. Here it does not switch.", "A local maximum": "There p must change from increasing to decreasing.",
                 "A local minimum": "There p must change from decreasing to increasing.", "A zero": f"A zero is where p(x) = 0. Nothing is said about the value of p({m(x)})."}
        what = {"A point of inflection": f"p is {left[0]} on both sides, so there is no local extremum. The rate of change switches from {left[1]} to {right_[1]}, so the concavity changes.",
                "A local maximum": "p changes from increasing to decreasing, and its rate of change is decreasing on both sides.", "A local minimum": "p changes from decreasing to increasing, and its rate of change is increasing on both sides."}[kind]
        return ask(rng, f"The table describes a polynomial function p near x = {m(x)}. What does the graph of p have at x = {m(x)}?", kind, [(o, n) for o, n in notes.items() if o != kind], what,
                   sub="extrema_inflection", tags=["polynomials", "inflection"], est=60,
                   stim=table(f"p near x = {m(x)}", ["", f"Left of {m(x)}", f"Right of {m(x)}"], [["p is", left[0], right_[0]], ["Rate of change is", left[1], right_[1]]]))
    if d == "medium":
        n = rng.choice([4, 5])
        # far to the left a polynomial rises ever more slowly or falls ever more slowly, far to the right ever faster
        states = [rng.choice([(_UP, _DOWN), (_DOWN, _UP)])]
        while len(states) < n:
            states.append(rng.choice(_next(states[-1])))
        need(states[-1] in ((_UP, _UP), (_DOWN, _DOWN)))
        cuts = sorted(rng.sample(range(-6, 9), n - 1))
        flex = [c for c, a, b in zip(cuts, states, states[1:]) if a[1] != b[1]]
        turn = [c for c in cuts if c not in flex]
        need(flex, turn)
        wrong = [(spots(turn), "There p changes from increasing to decreasing or the reverse, so p has a local extremum."), (spots(cuts), f"At {spots(turn).removesuffix(' only')} only p changes direction. Its rate of change does not.")]
        wrong += [(spots(flex[:-1]), f"The rate of change switches at x = {m(flex[-1])} as well.")] if len(flex) > 1 else [(spots(sorted(flex + turn[:1])), f"At x = {m(turn[0])} the rate of change does not switch.")]
        wrong += [(spots(sorted(turn + flex[1:])) if len(flex) > 1 else spots(turn[:1]) if len(turn) > 1 else "None: p has no point of inflection", "Look at the last column. A point of inflection is where its entry changes.")]
        return ask(rng, "The table describes a polynomial function p. At what values of x does the graph of p have a point of inflection?", spots(flex), wrong,
                   f"The rate of change of p switches between increasing and decreasing at {spots(flex).removesuffix(' only')}, so the concavity changes there. At {spots(turn).removesuffix(' only')} p has a local extremum.",
                   sub="extrema_inflection", first=2, tags=["polynomials", "inflection"], est=90,
                   stim=table("Behavior of p", ["Interval", "p is", "Its rate of change is"], [[a, *s] for a, s in zip(_stretches(cuts), states)]))
    lead, n0 = rng.choice([2, -2]), rng.randint(-2, 3)                   # the inflection is at n0 + 1/2
    c2 = F(-3 * lead * (2 * n0 + 1), 2)
    c1, c0 = rng.randint(-14, 14), rng.randint(-9, 9)
    p = lambda x: lead * x ** 3 + c2 * x * x + c1 * x + c0
    start = n0 - rng.randint(2, 3)
    xs = list(range(start, start + 6))
    need(xs[-1] >= n0 + 2)
    ys = [p(x) for x in xs]
    need(max(abs(y) for y in ys) <= 150, c2.denominator == 1)
    ds = [b - a for a, b in zip(ys, ys[1:])]
    i = n0 - start
    say = lambda j: f"Between x = {m(xs[j])} and x = {m(xs[j + 1])}"
    wrong = []
    for j in range(5):
        if j == i:
            continue
        a, b = (ds[j - 1], ds[j]) if j and j < i else (ds[j], ds[j + 1]) if j < 4 else (ds[3], ds[4])
        trend = "decreasing" if (lead > 0) == (j < i) else "increasing"
        note = f"The graph crosses the x-axis there. The changes in p are still {trend}." if ys[j] * ys[j + 1] < 0 else f"The changes in p there are part of the list that is {trend} on that side: {n_(a)}, then {n_(b)}."
        wrong.append((say(j), note))
    wrong.sort(key=lambda w: not w[1].startswith("The graph crosses"))
    return ask(rng, "The table gives values of a polynomial function p of degree 3. In which of these intervals does the graph of p have its point of inflection?", say(i), wrong,
               f"The changes from one value to the next are {listed(ds)}. They {'fall' if lead > 0 else 'rise'} up to {n_(ds[i])} and then {'rise' if lead > 0 else 'fall'}. The rate of change switches between {_DOWN if lead > 0 else _UP} and {_UP if lead > 0 else _DOWN} "
               f"in the interval with the {'least' if lead > 0 else 'greatest'} change, from x = {m(xs[i])} to x = {m(xs[i + 1])}.", sub="extrema_inflection", first=1, tags=["polynomials", "inflection", "table"], est=130,
               stim=table("Values of p", ["x", "p(x)"], [[m(x), n_(y)] for x, y in zip(xs, ys)]))


@sturdy
def pl_even_odd(rng, d):
    """[1.5.B] Even and odd functions: a point, a formula, the shape on the other side."""
    kind = rng.choice(["even", "odd"])
    if d == "easy":
        a, b = nz(rng, -7, 7), nz(rng, -9, 9)
        need(abs(a) != abs(b))
        pt = lambda x, y: f"({m(x)}, {m(y)})"
        right = pt(-a, b if kind == "even" else -b)
        rule = "p(−x) = p(x)" if kind == "even" else "p(−x) = −p(x)"
        return ask(rng, f"The graph of an {kind} polynomial function p passes through {pt(a, b)}. Which other point must be on the graph?", right,
                   [(pt(-a, -b if kind == "even" else b), f"That would hold for an {'odd' if kind == 'even' else 'even'} function."), (pt(a, -b), f"p({m(a)}) is {m(b)}. A function has one value for each input."),
                    (pt(b, a), "That swaps the coordinates, as for the inverse of a function."), (pt(-b, -a), "The input changes its sign. The coordinates do not trade places.")],
                   f"For an {kind} function {rule}, so p({m(-a)}) = {'' if kind == 'even' else '−'}p({m(a)}) = {m(b if kind == 'even' else -b)}. The graph is symmetric {'over the line x = 0' if kind == 'even' else 'about the point (0, 0)'}.",
                   sub="even_odd", first=1, tags=["polynomials", "symmetry"], est=50)
    if d == "medium":
        hi = rng.choice([4, 6] if kind == "even" else [3, 5])
        lead, other, c = rng.choice([1, 2, 3, -1, -2]), nz(rng, -7, 7), nz(rng, -8, 8)
        low = hi - 2 if hi - 2 > 0 else 0
        mono = lambda k, n: "0" if not k else m(k) if n == 0 else coef(k, "x" + (sup(n) if n > 1 else ""))
        good = joined(mono(lead, hi), mono(other, low), mono(c, 0) if kind == "even" else "0")
        f = lambda *t: "f(x) = " + joined(*t)
        shifted_ = [(f(mono(lead, hi), mono(other, low - 1 if low > 1 else low + 1)), low - 1 if low > 1 else low + 1), (f(mono(lead, hi - 1), mono(other, low)), hi - 1)]
        wrong = [(fn, f"The powers {hi if i == 0 else e} and {e if i == 0 else low} are not both {kind}, so the function is neither even nor odd.") for i, (fn, e) in enumerate(shifted_)]
        if kind == "odd":
            wrong.append((f(mono(lead, hi), mono(other, low), m(c)), f"The constant spoils it: f(0) = {m(c)}, but an odd function has f(0) = 0."))
        else:
            wrong.append((f(mono(lead, hi), mono(other, low), mono(c, 1)), f"The term {mono(c, 1)} changes its sign when x does, and the other terms do not."))
        wrong.append((f(mono(lead, hi - 1), mono(other, hi - 3 if hi > 3 else hi + 1) if hi != 3 else mono(other, 4)), f"This function is {'odd' if kind == 'even' else 'even'}." if kind == "even" or hi != 4 else ""))
        need(good != "0", all(n for _, n in wrong))
        return ask(rng, f"Which of these functions is {kind}?", f"f(x) = {good}", wrong,
                   f"Every term of this function has an {kind} power of x" + (f" (a constant such as {m(c)} counts as x⁰)" if kind == "even" else "") + f", so f(−x) = {'f(x)' if kind == 'even' else '−f(x)'}.",
                   sub="even_odd", first=2, tags=["polynomials", "symmetry"], est=60)
    a, b = sorted(rng.sample(range(1, 10), 2))
    rise, bend = rng.random() < 0.5, rng.random() < 0.5
    side = rng.choice([1, -1])
    way = lambda v: "increasing" if v else "decreasing"
    cup = lambda v: "concave up" if v else "concave down"
    # even: mirror image, so the direction turns around and the concavity stays; odd: half turn, the reverse
    r2, b2 = (not rise, bend) if kind == "even" else (rise, not bend)
    span = lambda s: f"{m(a)} < x < {m(b)}" if s > 0 else f"{m(-b)} < x < {m(-a)}"
    return grid(rng, f"The polynomial function p is {kind}. For {span(side)}, p is {way(rise)} and its graph is {cup(bend)}. What is true of p for {span(-side)}?", [way(r2), way(not r2)], [cup(b2), cup(not b2)],
                lambda x, y: {(True, False): f"The {'reflection over the y-axis keeps' if kind == 'even' else 'half turn about the origin reverses'} the way the graph bends.",
                              (False, True): f"The {'reflection over the y-axis turns a rising graph into a falling one' if kind == 'even' else 'half turn about the origin leaves a rising graph rising'}.",
                              (False, False): f"That would hold for an {'odd' if kind == 'even' else 'even'} function."}[x, y].replace("a rising graph into a falling one", "a rising graph into a falling one, and the reverse"),
                f"The graph of an {kind} function is {'its own mirror image in the y-axis' if kind == 'even' else 'its own image under a half turn about the origin'}. " + ("Reflected, a rising graph falls and a falling one rises, and it bends the same way."
                if kind == "even" else "After the half turn a rising graph still rises, and one that bends upward bends downward."), join="p is {0}, and its graph is {1}.", sub="even_odd", tags=["polynomials", "symmetry", "concavity"], est=100)


@sturdy
def pl_differences(rng, d):
    """[1.5.A.6] The degree is the number of the first differences that are constant."""
    if d == "easy":
        n = rng.choice([2, 3, 4])
        a, s = rng.randint(-6, 9), nz(rng, -7, 8)
        need(abs(s) > 1)
        row = [a + s * k for k in range(5)]
        need(0 not in row)
        return number(rng, f"The outputs of a polynomial function p are listed for equally spaced inputs. The {NTH[n - 1]} differences of the outputs are {listed(row)}. What is the degree of p?", n,
                      [(n - 1, f"The {NTH[n - 1]} differences are not constant, so the degree is greater than {n - 1}."), (n + 1, f"The {NTH[n]} differences are constant already. The degree is the first n for which that happens."),
                       (1, f"The outputs themselves are not linear: only their {NTH[n - 1]} differences are."), (n + 2, "Take differences once more and see whether they are equal."), (abs(s), "That is the size of the constant difference, not the degree.") if abs(s) > n + 2 else (None, "")],
                      f"The {NTH[n]} differences are {listed([s] * 4)}: constant. The {NTH[n - 1]} differences are not, so the degree is {n}.", sub="constant_differences", tags=["polynomials", "differences"], est=60)
    n = rng.choice([2, 3, 4]) if d == "medium" else rng.choice([2, 3])
    a = nz(rng, -2, 3)
    cs = [a] + [rng.randint(-5, 5) for _ in range(n)]
    p = lambda x: sum(c * x ** (n - i) for i, c in enumerate(cs))
    x0, h = rng.randint(-3, 1), rng.choice([1, 1, 2])
    if d == "medium":
        xs = [x0 + h * k for k in range(n + 3)]
        ys = [p(x) for x in xs]
        need(max(map(abs, ys)) < 1000)
        rows = [ys]
        while len(rows) <= n:
            rows.append([v - u for u, v in zip(rows[-1], rows[-1][1:])])
        need(all(len(set(r)) > 1 for r in rows[:n]))
        words = {1: "Linear", 2: "Quadratic", 3: "Cubic", 4: "Quartic"}
        notes = {k: f"The {NTH[k]} differences are {listed(rows[k])}. They are not constant." for k in range(1, n)}
        notes |= {k: f"The {NTH[n]} differences are constant already, so the degree is only {n}." for k in range(n + 1, 5)}
        notes[0] = "The quotients of neighboring outputs are not equal."
        options = [(words[k], notes[k]) for k in (3, 2, 4, 1) if k != n] + [("Exponential", notes[0])]
        return ask(rng, "The table gives values of a function f at equally spaced inputs. What type of function models f?", words[n], options,
                   f"The {NTH[n]} differences are constant ({n_(rows[n][0])}), and the {'first' if n == 2 else 'earlier'} differences are not. That marks a polynomial of degree {n}.", sub="constant_differences", first=2,
                   tags=["polynomials", "differences", "table"], est=100, stim=table("Values of f", ["x", "f(x)"], [[m(x), n_(y)] for x, y in zip(xs, ys)]))
    xs = [x0 + k for k in range(n + 1)]
    ys = [p(x) for x in xs]
    ans = p(xs[-1] + 1)
    need(abs(ans) < 700, max(map(abs, ys)) < 500)
    rows = [ys]
    while len(rows) <= n:
        rows.append([v - u for u, v in zip(rows[-1], rows[-1][1:])])
    need(rows[n][0] != 0, all(len(set(r)) > 1 for r in rows[:n]))
    quad = ys[-1] + rows[1][-1] + rows[2][-1] if n == 3 else None
    return number(rng, f"The function p is a polynomial of degree {n}. The table gives {COUNT[n + 1]} of its values. What is p({m(xs[-1] + 1)})?", ans,
                  [(ys[-1] + rows[1][-1], f"That repeats the last change, {n_(rows[1][-1])}. The changes of a polynomial of degree {n} are not constant."), (quad, "That takes the second differences to be constant. For degree 3 they change by equal steps.") if quad is not None else (ys[-1] + rows[2][0], f"{n_(rows[2][0])} is the second difference. Add it to the last change first."),
                   (2 * ys[-1] - ys[-2] + 2 * rows[n][0], f"The {NTH[n]} difference is added once for this step."), (ans - 2 * rows[n][0], f"The {NTH[n]} difference is {n_(rows[n][0])}. Its sign counts."), (ans - rows[1][0], "Add the new change to the last value."), (ans + rows[n][0], f"The {NTH[n]} difference is added once for this step.")],
                  f"The changes are {listed(rows[1])}" + (f", and the second differences are {listed(rows[2])}" if n == 3 else "") + f". For degree {n} the {NTH[n]} differences are constant: {n_(rows[n][0])}. "
                  + (f"So the next second difference is {n_(rows[2][-1] + rows[3][0])}, the" if n == 3 else "So the") + f" next change is {n_(ans - ys[-1])}, and p({m(xs[-1] + 1)}) = {n_(ys[-1])} + {bracket(ans - ys[-1])} = {n_(ans)}.",
                  sub="constant_differences", tags=["polynomials", "differences", "table"], est=130, stim=table("Values of p", ["x", "p(x)"], [[m(x), n_(y)] for x, y in zip(xs, ys)]))


@sturdy
def pl_division(rng, d):
    """[1.11.B] Quotient and remainder; the slant asymptote that division shows."""
    c = nz(rng, -6, 6)
    if d == "easy":
        a, b, r = rng.randint(1, 4), nz(rng, -7, 7), nz(rng, -12, 12)
        need(b != r, abs(r) != abs(c))
        f = f"f(x) = {factor(-c)}({poly([a, b])}) {sg(r)}"
        if rng.random() < 0.5:
            return number(rng, f"The polynomial function f can be written as {f}. What is f({m(c)})?", r,
                          [(0, f"The product is 0 at x = {m(c)}, but {m(r)} is still {'added' if r > 0 else 'subtracted'}.".replace("−", "", 1) if r < 0 else f"The product is 0 at x = {m(c)}, but {m(r)} is still added."), (a * c + b, f"That is the value of {poly([a, b])} at x = {m(c)}. It is multiplied by 0."), (a * c + b + r, f"The factor {factor(-c)[1:-1]} is 0 at x = {m(c)}, not 1."), (-r, "Check the sign of the last term."), (b, "That is the constant term of the quotient."), (-2 * c * (b - a * c) + r, f"That is f({m(-c)}).")],
                          f"At x = {m(c)} the factor {factor(-c)} is 0, so only the remainder is left: f({m(c)}) = {m(r)}.", sub="long_division", tags=["polynomials", "division", "remainder"], est=60)
        q = poly([a, b])
        return grid(rng, f"The polynomial function f can be written as {f}. What are the quotient and the remainder when f(x) is divided by {factor(-c)[1:-1]}?", [q, factor(-c)[1:-1]], [m(r), m(c if c != r else -r)],
                    lambda x, y: {(True, False): f"{m(c)} is the zero of the divisor. The remainder is what is added to the product.", (False, True): "That is the divisor.", (False, False): "That is the divisor and its zero."}[x, y],
                    f"f(x) = (divisor)(quotient) + remainder, and the remainder {m(r)} has a lower degree than the divisor.", join="Quotient {0}, remainder {1}", sub="long_division", tags=["polynomials", "division", "remainder"], est=60)
    if d == "medium":
        a, q, r = rng.randint(1, 4), nz(rng, -7, 7), nz(rng, -12, 12)
        b, e = q - a * c, r - q * c                                      # (x − c)(ax + q) + r
        need(b, e, abs(e) < 60)
        over = lambda k: f"{'+' if k > 0 else '−'} {abs(k)}/({factor(-c)[1:-1]})"
        q2 = b - a * c                                                    # the slip of dividing by x + c
        r2 = e - q2 * c
        return ask(rng, f"Which is equivalent to ({poly([a, b, e])})/({factor(-c)[1:-1]}) for x ≠ {m(c)}?", f"{poly([a, q])} {over(r)}",
                   [(f"{poly([a, q2])} {over(r2)}" if r2 else None, f"Subtract {coef(a, 'x')}·{factor(-c)} from the first two terms: {joined(coef(b, 'x'), term(a * c, 'x'))} = {coef(q, 'x')}."), (f"{poly([a, q])} {over(-r)}", f"Multiply back: {factor(-c)}({poly([a, q])}) = {poly([a, b, e - r])}, which is {abs(r)} {'less' if r > 0 else 'more'} than the numerator."),
                    (f"{poly([a, q + r])}" if q + r else None, f"The remainder {m(r)} stays over the divisor. It is not added to the quotient."), (f"{poly([a, b])} {over(e)}", "The first step of the division changes the x-term too.")],
                   f"{factor(-c)}({poly([a, q])}) = {poly([a, b, e - r])}, and {m(r)} is left over: the remainder over the divisor.", sub="long_division", first=2, tags=["polynomials", "division", "remainder"], est=110)
    a, b, k = rng.choice([1, 2, 3, -1, -2]), nz(rng, -7, 7), rng.randint(1, 6)
    u, v = nz(rng, -6, 6), nz(rng, -9, 9)
    c1, c0 = a * k + u, b * k + v
    need(c1, c0, b != v, c1 != b)
    line = lambda s, t: "y = " + poly([s, t]) if t else "y = " + coef(s, "x")
    return ask(rng, f"What is the slant asymptote of the graph of f(x) = ({poly([a, b, c1, c0])})/(x² + {k})?", line(a, b),
               [(line(a, 0), f"The quotient has a constant term too: after {coef(a, 'x')} the division goes on with {coef(b, 'x²')}."), (line(a, -b), "Check the sign of the constant term of the quotient."), (line(u, v), "That is the remainder. Divided by x² + " + str(k) + " it goes to 0, so it does not change the asymptote."),
                (line(a, c0), "The constant term of the quotient comes from the division, not from the numerator."), (line(a, c1), f"{coef(c1, 'x')} belongs to the part that is left after the division starts.")],
               f"Dividing gives {coef(a, 'x')} {sg(b)} with the remainder {poly([u, v])}. For x of large size the remainder over x² + {k} is close to 0, so the graph comes close to {line(a, b)}.",
               sub="long_division", first=1, tags=["polynomials", "division", "asymptotes"], est=120)


_NTH = {1: "second", 2: "third", 3: "fourth", 4: "fifth", 5: "sixth"}


@sturdy
def pl_binomial(rng, d):
    """[1.11.C] The binomial theorem and the rows of Pascal's triangle."""
    n = rng.choice([4, 5, 6]) if d == "easy" else rng.choice([3, 4, 5])
    row = [math.comb(n, i) for i in range(n + 1)]
    if d == "easy":
        j = rng.randint(1, n - 1)
        if rng.random() < 0.55:
            ans = row[j]
            power = lambda v, e: v + (sup(e) if e > 1 else "")
            return number(rng, f"One row of Pascal's triangle is {', '.join(map(str, row))}. In the expansion of (x + y){sup(n)}, what is the coefficient of {power('x', n - j)}{power('y', j)}?", ans,
                          [(row[j - 1], f"That is the coefficient of {power('x', n - j + 1)}{power('y', j - 1) if j > 1 else ''}. The row starts with the coefficient of x{sup(n)}."), (row[j + 1], f"That is the coefficient of {power('x', n - j - 1) if n - j > 1 else ''}{power('y', j + 1)}."), (j * (n - j), "The exponents are not multiplied."),
                           (n, "That is the power of the whole expansion."), (math.comb(n + 1, j), "That number is in the next row, for the power " + str(n + 1) + "."), (math.comb(n - 1, j), f"That number is in the row before, for the power {n - 1}."), (1, f"Only x{sup(n)} and y{sup(n)} have the coefficient 1.")],
                          f"The row gives the coefficients in order, starting with x{sup(n)}. The term {power('x', n - j)}{power('y', j)} is number {j + 1} in the row: {ans}.", sub="binomial_theorem", tags=["polynomials", "binomial"], est=60)
        ans = row[j - 1] + row[j]
        return number(rng, f"One row of Pascal's triangle is {', '.join(map(str, row))}. What is the {_NTH[j]} number from the left in the next row?", ans,
                      [(row[j - 1], "That is only one of the two numbers above it."), (row[j], "That number is already in the row given. Each number in the next row is a sum of two neighbors."), (row[j - 1] * row[j], "Add the two numbers above. Do not multiply them."), (row[j] + row[j + 1], f"That is number {j + 2} in the next row."), (2 * row[j], "Add the two different numbers above it."), ((row[j - 2] + row[j - 1]) if j > 1 else 1, f"That is number {j} in the next row.")],
                      f"Each number inside a row is the sum of the two above it: {row[j - 1]} + {row[j]} = {ans}.", sub="binomial_theorem", tags=["polynomials", "binomial"], est=60)
    j = rng.randint(1, n - 1)                                          # the power of x
    a = 1 if d == "medium" else rng.choice([2, 3])
    c = rng.choice([2, 3, 4, 5] if d == "medium" else [1, 2, 3]) * rng.choice([1, -1])
    C, k = math.comb(n, j), n - j
    ans = C * a ** j * c ** k
    need(abs(ans) < 3000)
    inner = f"{coef(a, 'x')} {sg(c)}"
    return number(rng, f"What is the coefficient of x{sup(j) if j > 1 else ''} in the expansion of ({inner}){sup(n)}?", ans,
                  [(C * a ** j * abs(c) ** k if c < 0 and k % 2 else -ans, "Every factor of the term is positive." if c > 0 else f"({m(c)}){sup(k) if k > 1 else ''} is {'negative, because the power is odd' if k % 2 and k > 1 else 'negative' if k == 1 else 'positive, because the power is even'}."), (C * c ** k if a > 1 else c ** k, f"The {a} is raised to the power {j} together with x." if a > 1 else f"That leaves out the number {C} from Pascal's triangle."), (C * a * c ** k if a > 1 and j > 1 else C, f"The {a} is raised to the power {j}, like x." if a > 1 else f"That is only the number from Pascal's triangle. The {m(c)} has a power too."),
                   (C * a ** j * c, f"{m(c)} is raised to the power {k}, because the two powers add to {n}.") if k > 1 else (C * a ** j, f"The term also has the factor {m(c)}."), (a ** j * c ** k, f"That leaves out the number {C} from Pascal's triangle."), (math.comb(n, j) * a ** k * c ** j, "The exponents are exchanged: x has the power " + str(j) + "."), (n * a ** j * c ** k if n != C else None, f"The number from Pascal's triangle is {C} for this term."),
                   (C * a ** j * c ** n if abs(C * a ** j * c ** n) < 20000 else None, f"The {m(c)} is raised to the power {k}, not {n}: the two powers add to {n}.")],
                  f"The row for the power {n} is {', '.join(map(str, row))}. The term is {C}·{'x' if a == 1 else f'({a}x)'}{sup(j) if j > 1 else ''}·{bracket(c)}{sup(k) if k > 1 else ''}, and {C}·{f'{a ** j}·' if a > 1 else ''}{bracket(c ** k)} = {m(ans)}.",
                  sub="binomial_theorem", tags=["polynomials", "binomial"], est=90 if d == "medium" else 120)


@sturdy
def pl_zeros(rng, d):
    """[1.5.A] Real zeros by factoring, how many are nonreal, and a value from the zeros."""
    if d == "easy":
        a, b = sorted(rng.sample([v for v in range(-6, 7) if v], 2))
        need(a + b)
        k = rng.choice([1, 2, 3, -1, -2])
        p = poly([k, -k * (a + b), k * a * b, 0])
        name = lambda vs: ", ".join(m(v) for v in sorted(vs)[:-1]) + f" and {m(max(vs))}"
        return ask(rng, f"What are all the real zeros of p(x) = {p}?", name([0, a, b]),
                   [(name([a, b]), f"Every term has the factor x, so p(0) = 0 as well."), (name({0, -a, -b}) if {-a, -b} != {a, b} else None, f"The factor {factor(-a)} is 0 at x = {m(a)}."), (name({0, a, b, k}) if k not in (0, a, b) else name({0, a, -b}), f"The factor {m(k)} is never 0." if k not in (0, a, b) else f"The factor {factor(-b)} is 0 at x = {m(b)}."), (name({0, a, -b}), f"The factor {factor(-b)} is 0 at x = {m(b)}."), (name({0, -a, b}), f"The factor {factor(-a)} is 0 at x = {m(a)}.")],
                   f"p(x) = {coef(k, 'x')}({poly([1, -(a + b), a * b])}) = {coef(k, 'x')}{factor(-a)}{factor(-b)}.", sub="zeros_and_factors", first=1, tags=["polynomials", "zeros"], est=80)
    if d == "medium":
        zs = rng.sample([v for v in range(-7, 8) if v], rng.choice([2, 3]))
        mult = [rng.choice([1, 1, 2, 3]) for _ in zs]
        pairs = rng.randint(1, 3)
        real = sum(mult)
        deg = real + 2 * pairs
        need(real > len(zs), deg <= 11)
        text_ = ", ".join(f"{m(z)} with multiplicity {v}" for z, v in zip(zs[:-1], mult)) + f" and {m(zs[-1])} with multiplicity {mult[-1]}"
        return number(rng, f"A polynomial function p of degree {deg} has real coefficients. Its only real zeros are {text_}. Counting multiplicities, how many nonreal zeros does p have?", 2 * pairs,
                      [(pairs, f"That is the number of conjugate pairs. Each pair is two zeros."), (deg - len(zs), "Count each real zero with its multiplicity."), (0, f"Counting multiplicities, a polynomial of degree {deg} has {deg} complex zeros, and only {real} are named."), (real, "That is the number of real zeros, counted with multiplicity."), (deg, "That is the number of all complex zeros, the real ones included."), (2 * pairs + 1, "Nonreal zeros come in conjugate pairs, so their number is even."), (2 * pairs - 1, "Nonreal zeros come in conjugate pairs, so their number is even.")],
                      f"Counting multiplicities, there are {deg} complex zeros. The real ones make {' + '.join(map(str, mult))} = {real}, which leaves {2 * pairs}.", sub="zeros_and_factors", tags=["polynomials", "zeros", "complex"], est=80)
    k, a = rng.choice([1, 2, 3, -1, -2]), nz(rng, -5, 5)
    b, c = nz(rng, -4, 4), rng.randint(1, 4)
    size = b * b + c * c
    ans = -k * a * size
    need(abs(ans) < 400)
    z = f"{m(b)} + {coef(c, 'i')}"
    return number(rng, f"A polynomial function p of degree 3 has real coefficients and the leading coefficient {m(k)}. Two of its zeros are {m(a)} and {z}. What is p(0)?", ans,
                  [(-ans, f"At x = 0 the factor {factor(-a)} is {m(-a)}, not {m(a)}."), (-k * a * (b * b - c * c) if b * b != c * c else None, f"The product of {z} and its conjugate is {m(b)}² + {c}², because i² = −1.".replace(f"{m(b)}²", f"{bracket(b)}²")), (-a * size if k != 1 else None, f"The leading coefficient {m(k)} multiplies the whole product."), (-k * a * 2 * b, "The constant term comes from the product of the zeros, not from their sum."), (k * size, f"The factor {factor(-a)} is missing."), (-k * a * b * b, f"The part {coef(c, 'i')} counts too."), (0, "p is 0 at its zeros, and 0 is not one of them."), (-k * a * (b + c) ** 2, f"(b + ci)(b − ci) is b² + c², not (b + c)².")],
                  f"The third zero is the conjugate {m(b)} − {coef(c, 'i')}. So p(x) = {f'{m(k)}' if k not in (1, -1) else '−' if k < 0 else ''}{factor(-a)}({poly([1, -2 * b, size])}), and p(0) = {m(k)}·{bracket(-a)}·{size} = {m(ans)}.",
                  sub="zeros_and_factors", tags=["polynomials", "zeros", "complex"], est=130)


# =========================================================================== exponential functions [2.2 to 2.5]
def ab(a, b):
    """a·bˣ as it is printed."""
    return ("" if a == 1 else "−" if a == -1 else f"{m(a) if F(a).denominator == 1 else f'({m(a)})'}·") + pw(b, "x")


@sturdy
def xf_points(rng, d):
    """[2.2.B.3, 2.5.A.3] Two points fix a·bˣ."""
    a, b = rng.randint(2, 9), rng.choice([F(2), F(3), F(4), F(5), F(1, 2), F(1, 3)])
    if b < 1:
        a *= b.denominator ** (1 if d == "easy" else 3 if d == "medium" else 4)
    f = lambda x: a * b ** x
    if d == "easy":
        y0, y1 = f(0), f(1)
        need(y1 != b, y0 != b)
        c = y1 - y0
        return ask(rng, f"The function f(x) = a·bˣ has f(0) = {n_(y0)} and f(1) = {n_(y1)}. Which is an equation for f?", f"f(x) = {ab(a, b)}",
                   [(f"f(x) = {ab(b, a)}" if b.denominator == 1 else f"f(x) = {ab(a, 1 / b)}", f"At x = 0 this gives {n_(b)}." if b.denominator == 1 else f"At x = 1 this gives {n_(a / b)}."), (f"f(x) = {ab(y1, b)}", f"At x = 0 this gives {n_(y1)}. The number in front is the value at x = 0."), (f"f(x) = {joined(n_(a), coef(c, 'x'))}", "That fits both points, but it is a linear function, not one of the form a·bˣ."),
                    (f"f(x) = {ab(a, abs(c))}" if abs(c) not in (1, b) else None, f"{n_(abs(c))} is the {'difference' if c > 0 else 'size of the difference'} of the two values. The base is their quotient.")],
                   f"f(0) = a, so a = {n_(a)}. f(1) = ab, so b = {quotient(y1, y0)}.", sub="from_two_points", tags=["exponential", "models"], est=60)
    if d == "medium":
        p, gap = rng.choice([(1, 2), (2, 2), (1, 3)])
        u, v = f(p), f(p + gap)
        need(u.denominator == 1, v.denominator == 1, v < 3000, gap == 2 or b in (2, 3, F(1, 2)))
        q = v / u
        return ask(rng, f"The function f(x) = a·bˣ, with b > 0, has f({p}) = {n_(u)} and f({p + gap}) = {n_(v)}. Which is an equation for f?", f"f(x) = {ab(a, b)}",
                   [(f"f(x) = {ab(u, b)}", f"At x = 0 this gives {n_(u)}. The point given is for x = {p}, so go back {'one step' if p == 1 else 'two steps'}."), (f"f(x) = {ab(u / q ** p, q)}" if (u / q ** p).denominator == 1 else f"f(x) = {ab(u, q)}", f"The outputs are multiplied by {m(q)} over {gap} steps, not over one."),
                    (f"f(x) = {ab(a, F(q, gap))}" if F(q, gap) not in (b, 1) else None, f"Take the {'square' if gap == 2 else 'cube'} root of {m(q)}. Do not divide it by {gap}."), (f"f(x) = {ab(a, 1 / b)}", f"The outputs {'grow' if b > 1 else 'shrink'} as x grows, so the base is {'greater' if b > 1 else 'less'} than 1."), (f"f(x) = {ab(u, q)}", f"At x = 0 this gives {n_(u)} and multiplies by {m(q)} in every single step.")],
                   f"From x = {p} to x = {p + gap} the output is multiplied by b{sup(gap)} = {quotient(v, u)}, so b = {m(b)}. Then a = {n_(u)}/{f'({m(b)})' if b.denominator > 1 else m(b)}{sup(p) if p > 1 else ''} = {n_(a)}.",
                   sub="from_two_points", first=1, tags=["exponential", "models"], est=100)
    p, gap = rng.randint(1, 4), rng.choice([2, 3])
    r = p + gap + rng.choice([1, 2])
    b = b if b > 1 else F(1, 2)
    a = rng.randint(1, 6) * F(1, 1) if b > 1 else rng.randint(1, 6) * 2 ** r
    base = lambda x: a * b ** (x - (p if b > 1 else 0))                # keep the numbers small: the first value is a
    u, v, w = base(p), base(p + gap), base(r)
    need(v < 2500, w < 9000, w.denominator == 1, v.denominator == 1)
    q = v / u
    return number(rng, f"An exponential function f(x) = a·bˣ has f({p}) = {n_(u)} and f({p + gap}) = {n_(v)}. What is f({r})?", w,
                  [(v * q, f"{m(q)} is the factor for {gap} steps. From x = {p + gap} to x = {r} there {'is 1 step' if r - p - gap == 1 else f'are {r - p - gap} steps'}.") if r - p - gap != gap else (v * b, "That is one step too few."), (v + (v - u) * F(r - p - gap, gap), "That goes on along a line. An exponential function changes by equal factors, not by equal amounts."),
                   (v * b ** (r - p - gap + 1), "That is one step too far."), (v * F(q, gap) ** (r - p - gap), f"The factor for one step is the {'square' if gap == 2 else 'cube'} root of {m(q)}, not {m(q)} divided by {gap}."), (v * b ** (r - p - gap - 1) if r - p - gap > 1 else u, "That is one step too few." if r - p - gap > 1 else f"That is f({p})."), (v / b ** (r - p - gap), "The factor goes the other way.")],
                  f"Over {gap} steps the output is multiplied by {quotient(v, u)}, so over one step by {m(b)}. From x = {p + gap} to x = {r}: {n_(v)}·{f'({m(b)})' if b.denominator > 1 else m(b)}{sup(r - p - gap) if r - p - gap > 1 else ''} = {n_(w)}.",
                  sub="from_two_points", tags=["exponential", "models"], est=100)


@sturdy
def xf_linear_or_exponential(rng, d):
    """[2.2] The same step in x: the same amount added, or the same factor."""
    if d == "easy":
        a, k, b = rng.randint(2, 9), rng.choice([2, 3]), rng.choice([2, 3, 4])
        by = b ** k
        if rng.random() < 0.6:
            return ask(rng, f"For a function f, f(0) = {a}. Each time x increases by {k}, f(x) is multiplied by {by}. Which is an equation for f?", f"f(x) = {ab(a, b)}",
                       [(f"f(x) = {ab(a, by)}", f"That multiplies by {by} each time x increases by 1."), (f"f(x) = {a} + {F(by, k) if F(by, k).denominator == 1 else by}x", "That adds the same amount in each step. This function is multiplied by the same factor."), (f"f(x) = {a}·{by}^({k}x)", f"In x steps there are x/{k} multiplications by {by}, not {k}x."),
                        (f"f(x) = {ab(a, F(by, k))}" if F(by, k) not in (1, b) else None, f"The factor for one step, used {k} times, must give {by}. Take a root; do not divide.")],
                       f"For one step the factor b has b{sup(k)} = {by}, so b = {b}. The value at x = 0 is {a}.", sub="linear_or_exponential", first=1, tags=["exponential", "linear"], est=70)
        c = rng.randint(2, 9)
        need(c != a, c * k != a)
        return ask(rng, f"For a function f, f(0) = {a}. Each time x increases by {k}, f(x) increases by {c * k}. Which is an equation for f?", f"f(x) = {a} + {c}x",
                   [(f"f(x) = {a} + {c * k}x", f"That adds {c * k} each time x increases by 1."), (f"f(x) = {ab(a, c)}", "That multiplies by the same factor in each step. This function adds the same amount."), (f"f(x) = {ab(a, c * k)}", "Adding the same amount in each step gives a linear function, not an exponential one."), (f"f(x) = {c * k} + {a}x", f"At x = 0 this gives {c * k}, not {a}.")],
                   f"The same amount is added in equal steps, so f is linear. In one step f changes by {c * k}/{k} = {c}, and f(0) = {a}.", sub="linear_or_exponential", first=1, tags=["exponential", "linear"], est=70)
    b, a = rng.choice([2, 3, 4, 5]), rng.randint(1, 9)
    if d == "medium":
        p, gap = rng.randint(0, 3), 1
        u, v = a, a * b
        r = p + rng.choice([2, 3])
        L, E = u + (r - p) * (v - u), u * b ** (r - p)
        L2, E2 = rng.choice([v + (r - p) * (v - u), u + (r - p - 1) * (v - u)]), rng.choice([u * b ** (r - p + 1), u * b * (r - p)])
        need(E < 3000, L2 not in (L, E), E2 not in (E, L), E != L)
        return grid(rng, f"A function f has f({p}) = {u} and f({p + 1}) = {v}. What is f({r}) if f is linear, and what is it if f is exponential?", [n_(L), n_(L2)], [n_(E), n_(E2)],
                    lambda x, y: {(True, False): f"From x = {p} to x = {r} there are {r - p} steps, each a multiplication by {b}.", (False, True): f"From x = {p} to x = {r} there are {r - p} steps, each adding {v - u}.",
                                  (False, False): f"Count the steps from x = {p}: there are {r - p}, each adding {v - u} or multiplying by {b}."}[x, y],
                    f"Linear: {u} + {r - p}·{v - u} = {L}. Exponential: {u}·{b}{sup(r - p)} = {E}.", join="Linear {0}, exponential {1}", sub="linear_or_exponential", tags=["exponential", "linear"], est=80)
    half = rng.choice([1, 2])
    p = rng.randint(0, 5)
    u, v = a, a * b ** (2 * half)
    mid_l, mid_e = F(u + v, 2), a * b ** half
    need(v < 3000, mid_l.denominator == 1)
    ans = mid_l - mid_e
    return number(rng, f"A linear function L and an exponential function E(x) = a·bˣ have the same value {u} at x = {p} and the same value {v} at x = {p + 2 * half}. How much greater is L({p + half}) than E({p + half})?", ans,
                  [(0, "They agree at the two given points, not between them."), (mid_l, f"That is L({p + half})."), (mid_e, f"That is E({p + half})."), (F(v - u, 2), f"That is how much L grows from x = {p} to x = {p + half}."), (v - mid_e, f"That compares E at x = {p + half} with the value at x = {p + 2 * half}."), (F(v, 2) - mid_e if F(v, 2) > mid_e else None, f"L({p + half}) is halfway between {u} and {v}, not half of {v}."), (mid_e - u, f"That is how much E grows from x = {p} to x = {p + half}.")],
                  f"x = {p + half} is halfway. L is there halfway between the values: ({u} + {v})/2 = {n_(mid_l)}. E is multiplied by the same factor in each half: {v}/{u} = {m(F(v, u))} = {b ** half}², so E({p + half}) = {u}·{b ** half} = {mid_e}. "
                  f"The difference is {n_(ans)}.", sub="linear_or_exponential", tags=["exponential", "linear"], est=120)


@sturdy
def xf_features(rng, d):
    """[2.3] Rising or falling, the way the graph bends, and what happens at the two ends."""
    b = rng.choice([F(2), F(3), F(5), F(3, 2), F(5, 4), F(1, 2), F(1, 3), F(3, 4), F(2, 5)])
    a = rng.randint(2, 9)
    grow = b > 1
    if d == "easy":
        end, other = ("−∞", "∞") if grow else ("∞", "−∞")
        return grid(rng, f"Which statement about f(x) = {ab(a, b)} is true?", ["increasing" if grow else "decreasing", "decreasing" if grow else "increasing"], [end, other],
                    lambda x, y: f"The base {m(b)} is {'greater' if grow else 'less'} than 1, so the outputs {'grow' if grow else 'shrink'} as x grows." if not x else f"As x approaches {other} the outputs increase without bound. They come close to 0 at the other end.",
                    f"The base {m(b)} is {'greater' if grow else 'less'} than 1, so each step to the right {'enlarges' if grow else 'shrinks'} the output. Going {'left' if grow else 'right'}, the outputs come as close to 0 as you like.",
                    join="f is {0}, and f(x) approaches 0 as x approaches {1}.", sub="features", tags=["exponential", "end-behavior"], est=60)
    s = -1 if rng.random() < 0.65 else 1
    rise = grow == (s > 0)
    if d == "medium":
        up = s > 0
        return grid(rng, f"Which describes the graph of f(x) = {ab(s * a, b)}?", ["Increasing" if rise else "Decreasing", "Decreasing" if rise else "Increasing"], ["concave up" if up else "concave down", "concave down" if up else "concave up"],
                    lambda x, y: {(True, False): f"The graph of {pw(b, 'x')} is concave up. The factor {m(s * a)} {'keeps it that way' if up else 'reflects it over the x-axis, which turns that around'}.",
                                  (False, True): f"{pw(b, 'x')} {'rises' if grow else 'falls'} as x grows" + (". A positive factor does not change that." if up else f", and the negative factor {m(s * a)} turns that around."),
                                  (False, False): f"Compare f(0) = {m(s * a)} with f(1) = {n_(s * a * b)}, and the changes from step to step."}[x, y],
                    f"{pw(b, 'x')} is {'increasing' if grow else 'decreasing'} and its graph is concave up. The factor {m(s * a)} " + ("is positive and changes neither." if up else "is negative: it reflects the graph over the x-axis and reverses both."),
                    join="{0}, and {1} everywhere", sub="features", tags=["exponential", "concavity"], est=80)
    c = nz(rng, -8, 9)
    f = f"{ab(s * a, b)} {sg(c)}"
    flat, wild = ("−∞", "∞") if grow else ("∞", "−∞")
    way = "increases" if s > 0 else "decreases"
    opt = lambda lv, e, w: f"f(x) approaches {m(lv)} as x approaches {e}, and {w} without bound as x approaches {'∞' if e == '−∞' else '−∞'}."
    back = "decreases" if s > 0 else "increases"
    return ask(rng, f"Which statement describes the end behavior of f(x) = {f}?", opt(c, flat, way),
               [(opt(c, wild, way), f"The base {m(b)} is {'greater' if grow else 'less'} than 1, so {pw(b, 'x')} is close to 0 for {'negative' if grow else 'positive'} x of large size, not for {'positive' if grow else 'negative'} ones."), (opt(c, flat, back), f"{pw(b, 'x')} grows without bound at that end, and it is multiplied by {m(s * a)}, a {'positive' if s > 0 else 'negative'} number."),
                (opt(0, flat, way), f"The first term approaches 0 there, and {m(c)} is still added."), (opt(c, wild, back), "Both parts are the wrong way around.")],
               f"As x approaches {flat}, {pw(b, 'x')} approaches 0, so f(x) approaches {m(c)}. At the other end {pw(b, 'x')} grows without bound, and the factor {m(s * a)} makes f(x) {way.removesuffix('s')} without bound.",
               sub="features", tags=["exponential", "end-behavior"], est=100)


@sturdy
def xf_rewrite(rng, d):
    """[2.4] A shift is a change of the factor in front; a squeeze is a change of the base."""
    b = rng.choice([2, 3, 4, 5, 10])
    if d == "easy":
        k = rng.choice([2, 3] if b < 10 else [2, 3]) * rng.choice([1, 1, -1])
        w = b ** abs(k)
        front = lambda v: f"{v}·{b}ˣ" if k > 0 else f"(1/{v})·{b}ˣ"
        return ask(rng, f"Which function is equal to f(x) = {b}^(x {sg(k)}) for all x?", f"g(x) = {front(w)}",
                   [(f"g(x) = {front(b * abs(k))}", f"The factor is {b}{sup(k)}, not {b}·{abs(k)}{' in the denominator' if k < 0 else ''}."), (f"g(x) = {b}ˣ {'+' if k > 0 else '−'} {w}", "Adding in the exponent multiplies the powers. It does not add them."), (f"g(x) = {f'(1/{w})·{b}ˣ' if k > 0 else f'{w}·{b}ˣ'}", f"{b}{sup(k)} is {w if k > 0 else f'1/{w}'}."), (f"g(x) = {b * abs(k)}ˣ", "The base stays the same. A number added to x becomes a factor in front.")],
                   f"{b}^(x {sg(k)}) = {b}{sup(k)}·{b}ˣ, and {b}{sup(k)} = {w if k > 0 else f'1/{w}'}. A shift of this graph to the {'left' if k > 0 else 'right'} is the same as a vertical dilation.", sub="equivalent_forms", tags=["exponential", "properties"], est=60)
    if d == "medium":
        b, k = rng.choice([(2, 2), (2, 3), (2, 4), (3, 2), (3, 3), (4, 2), (5, 2), (10, 2)])
        s = rng.choice([1, 1, -1])
        B = b ** k
        big = f"{B}ˣ" if s > 0 else f"(1/{B})ˣ"
        if rng.random() < 0.5:
            return ask(rng, f"Which function is equal to f(x) = {big} for all x?", f"g(x) = {b}^({m(s * k)}x)",
                       [(f"g(x) = {b}^({m(-s * k)}x)", f"{b}{sup(-s * k)} is {f'1/{B}' if s > 0 else B}, not {m(F(1, B)) if s < 0 else B}."), (f"g(x) = {k}·{b}ˣ" if s > 0 else f"g(x) = −{k}·{b}ˣ", f"The {k} belongs in the exponent, not in front."), (f"g(x) = {b}^(x {'+' if s > 0 else '−'} {k})", f"That is {b}{sup(s * k)} times {b}ˣ, not a power of {B if s > 0 else f'1/{B}'}."), (f"g(x) = {b}^(x/{k})" if s > 0 else f"g(x) = {b}^(−x/{k})", f"{b}^(1/{k}) is a root of {b}, not {m(F(1, B)) if s < 0 else B}.")],
                       f"{B if s > 0 else f'1/{B}'} = {b}{sup(s * k)}, so {big} = {b}^({m(s * k)}x).", sub="equivalent_forms", tags=["exponential", "properties"], est=70)
        return ask(rng, f"Which function is equal to f(x) = {b}^({m(s * k)}x) for all x?", f"g(x) = {big}",
                   [(f"g(x) = {b * k}ˣ" if s > 0 else f"g(x) = (1/{b * k})ˣ", f"The new base is {b}{sup(s * k)}, a power, not a product.") if b * k != B else (f"g(x) = {B * b}ˣ", f"That is {b}^({k + 1}x)."), (f"g(x) = {f'(1/{B})ˣ' if s > 0 else f'{B}ˣ'}", f"{b}{sup(s * k)} is {B if s > 0 else f'1/{B}'}."), (f"g(x) = {B}·{b}ˣ" if s > 0 else f"g(x) = (1/{B})·{b}ˣ", f"That is {b}^(x {'+' if s > 0 else '−'} {k})."), (f"g(x) = {'−' if s < 0 else ''}{k}·{b}ˣ", f"The {k} multiplies x in the exponent, not the whole power.")],
                   f"{b}^({m(s * k)}x) = ({b}{sup(s * k)})ˣ, and {b}{sup(s * k)} = {B if s > 0 else f'1/{B}'}. A horizontal dilation of this graph is the same as a change of the base.", sub="equivalent_forms", tags=["exponential", "properties"], est=70)
    b, k = rng.choice([(2, 2), (2, 3), (3, 2), (5, 2), (4, 2), (2, 4)])
    c, h = rng.randint(2, 6), rng.choice([1, 2, 3, -1, -2])
    B, front = b ** k, c * F(b) ** h
    need(front.denominator == 1, 1 < front < 400)
    show = lambda q, base: f"g(x) = {n_(q)}·{base}ˣ"
    return ask(rng, f"The function f(x) = {c}·{b}^({k}x {sg(h)}) can be written in the form g(x) = A·Bˣ. Which is it?", show(front, B),
               [(show(front, b * k) if b * k != B else show(front, B * b), f"B is {b}{sup(k)} = {B}."), (show(c * b * h, B) if h > 0 and b * h != b ** h else show(c * b ** abs(h), B) if h < 0 else show(c + b ** h, B), f"A is {c}·{b}{sup(h) if h != 1 else ''} = {n_(front)}."), (show(c, B * F(b) ** h) if (B * F(b) ** h).denominator == 1 else show(c, B), f"{b}{sup(h) if h != 1 else ''} does not depend on x, so it goes to the front, not into the base."),
                (f"g(x) = {(c * b) ** k}ˣ" if h == 1 else show(front, b), f"The {c} is not raised to the power x." if h == 1 else f"The {k} in the exponent turns the base {b} into {B}."), (show(c, B), f"The {sg(h)} in the exponent gives a factor {b}{sup(h) if h != 1 else ''}.")],
               f"{b}^({k}x {sg(h)}) = {b}^({k}x)·{b}{sup(h) if h != 1 else ''} = {B}ˣ·{m(F(b) ** h)}, and {c}·{f'({m(F(b) ** h)})' if h < 0 else b ** h} = {n_(front)}.", sub="equivalent_forms", tags=["exponential", "properties"], est=110)


_GROW = [("The number of cells in a culture", "N", "hours", "minutes", 60, "hour"), ("The number of subscribers of a channel", "S", "weeks", "days", 7, "week"), ("The value of a rare stamp, in dollars,", "V", "years", "months", 12, "year"),
         ("The mass of a crystal, in milligrams,", "M", "days", "hours", 24, "day")]


@sturdy
def xf_units(rng, d):
    """[2.5.B] The base is the factor for one unit of time; another unit has another base."""
    what, L, big, small, n, one_ = rng.choice(_GROW)
    A = rng.choice([40, 60, 80, 120, 150, 200, 300, 500])
    g = rng.choice([1.02, 1.04, 1.05, 1.08, 1.1, 1.2, 1.25])
    G = f"{g:g}"
    if d == "easy":
        k = rng.choice([3, 4, 5, 6, 10])
        return ask(rng, f"{what} is modeled by {L}(t) = {A}({G})ᵗ, where t is measured in {big}. By what factor is it multiplied over any {k} {big}?", f"({G}){sup(k)}",
                   [(f"{k}({G})", f"The factor {G} is used {k} times, so it is raised to the power {k}."), (f"1 + {k}({g - 1:.2g})", f"That adds {g - 1:.0%} of the starting value {k} times. The growth compounds."), (f"{A}({G}){sup(k)}", f"That is the value of {L}({k}). The starting value {A} is not part of the factor."), (f"({G})^(1/{k})", f"That is the factor for one {PART[k]} of {'an' if one_ == 'hour' else 'a'} {one_}.")],
                   f"{L}(t + {k})/{L}(t) = ({G})^(t + {k})/({G})ᵗ = ({G}){sup(k)}, whatever t is.", sub="units_of_time", tags=["exponential", "models"], est=60)
    if d == "medium":
        v = small[0]
        return ask(rng, f"{what} is modeled by {L}(t) = {A}({G})ᵗ, where t is measured in {big}. Which function gives it {v} {small} after the start?", f"f({v}) = {A}({G})^({v}/{n})",
                   [(f"f({v}) = {A}({G})^({n}{v})", f"In {v} {small} there are {v}/{n} {big}, not {n}{v}."), (f"f({v}) = {A}({G}/{n}){'ᵐ' if v == 'm' else 'ᵈ' if v == 'd' else 'ʰ'}", f"The factor for one {small[:-1]}, used {n} times, must give {G}. Take a root; do not divide."), (f"f({v}) = ({A}/{n})({G}){'ᵐ' if v == 'm' else 'ᵈ' if v == 'd' else 'ʰ'}", f"The starting value stays {A}. Only the exponent has to change."), (f"f({v}) = {A}(1 + {g - 1:.2g}/{n})^({n}{v})", f"The growth of {g - 1:.0%} is for a whole {one_}. In {v} {small} it is reached {v}/{n} times.")],
                   f"{v} {small} are {v}/{n} {big}, so put t = {v}/{n} into {L}(t).", sub="units_of_time", first=1, tags=["exponential", "models", "units"], est=90)
    b, p, whole = rng.choice([(2, 8, 24), (2, 6, 24), (3, 12, 24), (2, 4, 12), (3, 6, 12), (3, 4, 12), (2, 12, 24), (5, 12, 24)])
    k = whole // p
    inner, outer = ("hours", "days") if whole == 24 else ("months", "years")
    name = {2: "doubles", 3: "triples", 5: "is multiplied by 5"}[b]
    v = "d" if whole == 24 else "y"
    thing = rng.choice(["The number of bacteria in a sample", "The mass of a mold"] if whole == 24 else ["The number of users of an app", "The number of water lilies on a pond"])
    f = lambda c: f"f({v}) = {A}·{c}"
    power = {"d": "ᵈ", "y": "ʸ"}[v]
    return ask(rng, f"{thing} starts at {A} and {name} every {p} {inner}. Which function gives it after {v} {outer}? ({'A day has 24 hours' if whole == 24 else 'A year has 12 months'}.)".replace("mass of a mold starts at", "mass of a mold, in milligrams, starts at"), f(f"{b ** k}{power}"),
               [(f(f"{b * k}{power}") if b * k != b ** k else f(f"{b}{power}"), f"In one {outer[:-1]} the factor {b} is used {k} times. That makes {b}{sup(k)}." if b * k != b ** k else f"That is the factor for {p} {inner}, not for one {outer[:-1]}."), (f(f"{b}^({v}/{p})"), f"That is right for {v} {inner}, not for {v} {outer}."), (f(f"{b}^({v}/{k})"), f"In {v} {outer} there are {k}{v} periods of {p} {inner}."), (f(f"{b}^({p}{v})"), f"In {v} {outer} there are {k}{v} periods of {p} {inner}, not {p}{v}.")],
               f"One {outer[:-1]} holds {whole}/{p} = {k} periods, so the factor for a {outer[:-1]} is {b}{sup(k)} = {b ** k}.", sub="units_of_time", first=1, tags=["exponential", "models", "units"], est=110)


@sturdy
def xf_shifted(rng, d):
    """[2.3.A.4, 2.5.A.2] Outputs that change by equal factors once a constant is taken away."""
    if d == "easy":
        room, gap = rng.choice([18, 20, 21, 22, 24]), rng.choice([40, 50, 55, 60, 65, 70])
        r = rng.choice([0.9, 0.92, 0.95, 0.96])
        hot = room + gap
        what = rng.choice(["A cup of tea", "A bowl of soup", "A loaf of bread"])
        f = lambda c, a, q: f"T(t) = {c} + {a}({q:g})ᵗ" if c else f"T(t) = {a}({q:g})ᵗ"
        return ask(rng, f"{what} at {hot}°C is left in a room at {room}°C. Every minute the difference between its temperature and the temperature of the room is multiplied by {r:g}. Which function gives its temperature, in degrees Celsius, after t minutes?", f(room, gap, r),
                   [(f(0, hot, r), "That temperature would go down to 0°C. It is the difference from the room that shrinks by equal factors."), (f(room, hot, r), f"This gives T(0) = {room + hot}. The difference at the start is {hot} − {room} = {gap}."), (f(gap, room, r), f"This temperature goes down to {gap}°C, not to {room}°C."), (f(room, gap, round(1 - r, 2)), f"The difference is multiplied by {r:g}. {1 - r:.2g} is the part that is lost.")],
                   f"The difference starts at {hot} − {room} = {gap} and is {gap}({r:g})ᵗ after t minutes. The temperature is the difference plus {room}.", sub="shifted_models", first=1, tags=["exponential", "models", "transformations"], est=90)
    r, a = rng.choice([(F(2), rng.randint(1, 6)), (F(3), rng.randint(1, 4)), (F(1, 2), rng.randint(2, 9) * 16), (F(1, 3), rng.randint(1, 4) * 81)])
    c = nz(rng, -9, 15)
    ys = [c + a * r ** k for k in range(5)]
    need(all(y.denominator == 1 for y in ys), ys[0] != 0, len({c, ys[0]}) == 2)
    if d == "medium":
        need(abs(c) > 1)
        shown = ys[:4]

        def note(v):
            w = [y - v for y in shown[:3]]
            if 0 in w[:2]:
                return f"One of the outputs becomes 0, and 0 has no quotient."
            return f"The outputs become {listed(w)}, and {n_(w[1])}/{n_(w[0])} is not {n_(w[2])}/{n_(w[1])}.".replace("/−", "/(−") if min(w) > 0 else f"The outputs become {listed(w)}. Their quotients are not equal."
        cand = [ys[0], a, -c, ys[1] - ys[0], c + rng.choice([1, 2]), c - rng.choice([1, 2]), 0]
        return number(rng, "The outputs of f in the table do not change by equal factors. After one number is subtracted from every output, they do. Which number is it?", c, [(v, note(v)) for v in cand if v != c],
                      f"Subtracting {m(c)}{' (that is, adding ' + str(-c) + ')' if c < 0 else ''} leaves {listed([y - c for y in shown])}, and each of these is {m(r)} times the one before. So f(x) = {m(c)} + {ab(a, r)}.".replace("+ −", "− "), sub="shifted_models", tags=["exponential", "transformations", "table"], est=110,
                      stim=table("Values of f", ["x", "f(x)"], [[str(k), n_(y)] for k, y in enumerate(shown)]))
    ds = [v - u for u, v in zip(ys, ys[1:])]
    return number(rng, "The function in the table has the form f(x) = c + a·bˣ. What is f(4)?", ys[4],
                  [(ys[3] + ds[2], f"That repeats the last change, {n_(ds[2])}. The changes are multiplied by the same factor in each step."), (ys[3] * r, f"The changes are multiplied by {m(r)} in each step. The outputs themselves are not."), (ys[3] + ds[2] * r * r, "That is the change one step later."), (ys[3] + ds[2] + (ds[2] - ds[1]), "The changes do not grow by equal amounts. They are multiplied by the same factor."), (2 * ys[3] - ys[1], "Work out the changes first and find their common factor."), (ys[3] - ds[2] * r, "Check the sign of the change.")],
                  f"The changes are {listed(ds[:3])}: each is {m(r)} times the one before, because the constant c drops out. The next change is {n_(ds[3])}, so f(4) = {n_(ys[3])} + {bracket(ds[3])} = {n_(ys[4])}.".replace("+ (−", "+ (−"),
                  sub="shifted_models", tags=["exponential", "transformations", "table"], est=130, stim=table("Values of f", ["x", "f(x)"], [[str(k), n_(y)] for k, y in enumerate(ys[:4])]))


@sturdy
def xf_natural(rng, d):
    """[2.5.A.6, 2.13.A.3] The base e, and the same function with another base."""
    A = rng.choice([20, 30, 50, 80, 120, 200, 400])
    if d == "easy":
        k = rng.choice([2, 5, 12, 25, 40]) / 100 * rng.choice([1, -1])
        grow = k > 0
        return ask(rng, f"A quantity is modeled by Q(t) = {A}e^({m(k)}t) for t ≥ 0. Which statement is true?", f"It starts at {A} and {'increases' if grow else 'decreases'} as t grows.",
                   [(f"It starts at {A} and {'decreases' if grow else 'increases'} as t grows.", f"The base e is greater than 1, and the exponent {m(k)}t {'rises' if grow else 'falls'} as t grows."), (f"It starts at {A}e and {'increases' if grow else 'decreases'} as t grows.", f"At t = 0 the power is e⁰ = 1, so Q(0) = {A}."), (f"It starts at {m(abs(k))} and is multiplied by {A} in each step.", f"Q(0) = {A}, and {m(k)} belongs to the exponent."),
                    (f"It starts at {A} and changes by {m(k)} in each unit of t.", "An exponential model changes by equal factors, not by equal amounts.")],
                   f"Q(0) = {A}e⁰ = {A}. Since e is about 2.718, e^({m(k)}t) {'grows' if grow else 'shrinks'} as t grows.", sub="natural_base", first=1, tags=["exponential", "natural-base"], est=60)
    b, n = rng.choice([(2, 3), (3, 2), (2, 4), (5, 2), (4, 2), (3, 3), (2, 5)])
    if d == "medium":
        p = rng.choice([1, 2, 3, 5])
        ex = f"(ln {b})t" if p == 1 else f"(ln {b})t/{p}"
        t = p * n
        return number(rng, f"A population is modeled by P(t) = {A}e^({ex}). What is P({t})?", A * b ** n,
                      [(A * b * n, f"e^({n} ln {b}) is {b}{sup(n)}, not {b}·{n}."), (A * b, f"That is P({p})."), (A * b ** (n + 1), f"That is P({t + p})."), (A + b ** n, f"The power is multiplied by {A}. It is not added."), (A * n ** b if n ** b != b ** n else None, f"e^({n} ln {b}) is {b}{sup(n)}, not {n}{sup(b)}."), (A * b ** (n - 1), f"That is P({t - p})."), (A * n, f"e and ln undo each other, which leaves {b}{sup(n)}, not {n}.")],
                      f"e^(ln {b}) = {b}, so P(t) = {A}·{pw(b, 'x').replace('ˣ', 'ᵗ') if p == 1 else f'{b}^(t/{p})'} and P({t}) = {A}·{b}{sup(n)} = {n_(A * b ** n)}.", sub="natural_base", tags=["exponential", "natural-base"], est=90)
    p = rng.choice([2, 3, 4, 5, 6, 8, 10, 12])
    half = rng.random() < 0.5
    base, plain = ("(1/2)", "1/2") if half else (str(b), str(b))
    n_b = 2 if half else b
    minus_ = "−" if half else ""
    need(p != n_b, (n_b, p) != (4, 2))                                  # (ln 4)/2 = ln 2 = ln(4/2)
    return ask(rng, f"The function f(t) = {A}·{base}^(t/{p}) is written in the form f(t) = {A}e^(kt). What is k?", f"k = {minus_}(ln {n_b})/{p}",
               [(f"k = {minus_}{p} ln {n_b}", f"The exponent is t divided by {p}, so ln {n_b} is divided by {p} too."), (f"k = {'' if half else '−'}(ln {n_b})/{p}", f"{'ln(1/2)' if half else f'ln {b}'} is {'negative' if half else 'positive'}: the function {'decreases' if half else 'increases'}."), (f"k = {minus_}{n_b}/{p}", f"The base {plain} must be written as a power of e: {plain} = e^({minus_}ln {n_b})."), (f"k = {minus_}ln({n_b}/{p})", f"Only {n_b} is inside the logarithm. The {p} divides the whole exponent."), (f"k = {minus_}(ln {p})/{n_b}", f"The base is {plain}, and the {p} belongs to the exponent.")],
               f"{plain} = e^({minus_}ln {n_b}), so {base}^(t/{p}) = e^({minus_}(ln {n_b})t/{p}).", sub="natural_base", first=2, tags=["exponential", "natural-base"], est=100)


# =========================================================================== logarithms [2.9 to 2.14]
@sturdy
def lx_value(rng, d):
    """[2.9.A] A logarithm is an exponent, also when it is negative or a fraction."""
    if d == "easy":
        b = rng.choice([2, 3, 4, 5, 10])
        n = rng.choice([-3, -2, -1, -1, 0, 0, 2, 3, 4] + ([5, 6] if b == 2 else []))
        need(b ** abs(n) <= 10000)
        x = F(b) ** n
        return number(rng, f"What is the value of {lg(b)}({n_(x) if x.denominator == 1 else m(x)})?", n,
                      [(-n if n else 1, f"{b}{sup(-n if n else 1)} is {m(F(b) ** (-n if n else 1))}."), (x if x.denominator == 1 and x != 1 else None, "That is the number itself. The logarithm is the exponent."), (F(x, b), f"That is {m(x)} divided by {b}. The logarithm is an exponent, not a quotient.") if x.denominator == 1 and n else (b, f"That is the base. {b}{sup(b)} is not {m(x)}."), (n + 1, f"{b}{sup(n + 1) if n + 1 != 1 else ''} is {m(F(b) ** (n + 1))}."), (n - 1, f"{b}{sup(n - 1) if n - 1 != 1 else ''} is {m(F(b) ** (n - 1))}."), (m(x) and (float(x), m(x)) if x.denominator > 1 else None, "That is the number itself. The logarithm is the exponent.")],
                      f"{b}{sup(n)} = {m(x)}, so the exponent is {m(n)}.", sub="evaluate", tags=["logarithms"], est=40)
    if d == "medium":
        r, p, q = rng.choice([(2, 2, 3), (2, 3, 2), (2, 2, 5), (2, 3, 5), (2, 4, 3), (3, 2, 3), (3, 3, 2), (2, 5, 3), (2, 3, 4), (5, 2, 3), (2, 2, 1), (3, 2, 1), (3, 3, 1), (2, 3, 1), (10, 2, 3), (2, 5, 2)])
        b, x = r ** p, r ** q                                              # log_b x = q/p
        s = rng.choice([1, 1, -1])
        val, shown = F(s * q, p), str(x) if s > 0 else f"1/{x}"
        return number(rng, f"What is the value of {lg(b)}({n_(x) if s > 0 else shown})?", val,
                      [(F(s * p, q), f"{b} must be raised to the power {m(val)}. This turns the fraction over."), (F(x, b) if s > 0 else F(1, x * b), "That is a quotient. The logarithm is an exponent."), (s * q, f"That is the exponent for the base {r}, not for the base {b}."), (-val, f"{b} to this power is {f'1/{x}' if s > 0 else x}."), (s * (q - p) if q != p else None, f"{shown} and {b} are both powers of {r}. Divide the exponents; do not subtract them."), (s * p, f"{b} is {r}{sup(p)}. That exponent is only half of the work."), (s * q * p, "Divide the two exponents. Do not multiply them.")],
                      f"{b} = {r}{sup(p)} and {shown} = {r}{sup(s * q)}. If {b}^y = {shown}, then {p}y = {m(s * q)} and y = {m(val)}.", sub="evaluate", tags=["logarithms"], est=70, fmt=lambda v: m(F(v).limit_denominator(100000)))
    kind = rng.choice(["sum", "difference", "power", "chain"])
    b = rng.choice([2, 3, 5, 6, 10])
    if kind in ("sum", "difference"):
        n = rng.choice([2, 3] if b != 2 else [3, 4, 5])
        T = b ** n
        if kind == "sum":
            u = rng.choice([k for k in range(2, T) if T % k == 0 and any(k % (b ** 1) or k == b for _ in [0]) and round(math.log(k, b), 9) % 1] or [0])
            need(u)
            v = T // u
            return number(rng, f"What is the value of {lg(b)} {u} + {lg(b)} {v}?", n,
                          [(T, f"That is {u}·{v}. Take its logarithm."), (n + 1, f"{b}{sup(n + 1)} is {b ** (n + 1):,}, not {T}."), (n - 1, f"{b}{sup(n - 1) if n > 2 else ''} is {b ** (n - 1)}, not {T}."), (u + v, "The logarithms are added, not the numbers inside them."), (F(T, b), f"That is {T} divided by {b}. The logarithm is an exponent."), (2 * n, f"The sum is one logarithm, {lg(b)} {T}.")],
                          f"The sum is {lg(b)}({u}·{v}) = {lg(b)} {T}. Since {T} = {b}{sup(n)}, the value is {n}.", sub="evaluate", tags=["logarithms", "properties"], est=70)
        v = rng.choice([k for k in (2, 3, 4, 5, 6, 7) if round(math.log(k, b), 9) % 1])
        u = v * T
        need(u < 3000)
        return number(rng, f"What is the value of {lg(b)} {u:,} − {lg(b)} {v}?", n,
                      [(T, f"That is {u:,}/{v}. Take its logarithm."), (n + 1, f"{b}{sup(n + 1)} is {b ** (n + 1):,}, not {T}."), (n - 1, f"{b}{sup(n - 1) if n > 2 else ''} is {b ** (n - 1)}, not {T}."), (u - v, "The logarithms are subtracted, not the numbers inside them."), (F(T, b), f"That is {T} divided by {b}. The logarithm is an exponent."), (0, "The two logarithms are not equal.")],
                      f"The difference is {lg(b)}({u:,}/{v}) = {lg(b)} {T:,}. Since {T:,} = {b}{sup(n)}, the value is {n}.", sub="evaluate", tags=["logarithms", "properties"], est=70)
    if kind == "power":
        b, c, e, w, n = rng.choice([(6, 3, 2, 4, 2), (6, 2, 2, 9, 2), (10, 5, 2, 4, 2), (10, 2, 2, 25, 2), (12, 6, 2, 4, 2), (12, 3, 2, 16, 2), (6, 6, 2, 6, 3), (15, 5, 2, 9, 2), (6, 2, 3, 27, 3), (10, 2, 3, 125, 3), (10, 5, 3, 8, 3)])
        return number(rng, f"What is the value of {e} {lg(b)} {c} + {lg(b)} {w}?", n,
                      [(e * n, f"The {e} belongs to the first logarithm only."), (b ** n, f"That is {c}{sup(e)}·{w}. Take its logarithm."), (n + 1, f"{b}{sup(n + 1)} is {b ** (n + 1):,}, not {b ** n:,}."), (n - 1, f"{b}{sup(n - 1) if n > 2 else ''} is {b ** (n - 1)}, not {b ** n:,}."), (e * c * w, "Use the logarithm's properties. The numbers inside are not multiplied by the factor in front."), (e, "That is only the factor in front of the first logarithm.") if e != n else (1, f"{lg(b)} {b} is 1, but the number inside is {b ** n:,}.")],
                      f"{e} {lg(b)} {c} = {lg(b)} {c ** e}, and {lg(b)}({c ** e}·{w}) = {lg(b)} {b ** n:,} = {n}.", sub="evaluate", tags=["logarithms", "properties"], est=90)
    b, c, n = rng.choice([(2, 3, 3), (2, 5, 4), (3, 2, 2), (3, 7, 3), (2, 7, 5), (5, 2, 2), (4, 3, 2), (5, 3, 3), (2, 6, 4)])
    return number(rng, f"What is the value of ({lg(b)} {c})({lg(c)} {b ** n})?", n,
                  [(b ** n, "That is the number inside the second logarithm."), (n + 1, f"{b}{sup(n + 1)} is {b ** (n + 1)}, not {b ** n}."), (F(1, n), f"The product is {lg(b)} {b ** n}, not {lg(b ** n)} {b}."), (n - 1 if n > 1 else 0, f"{b}{sup(n - 1) if n > 2 else ''} is {b ** (n - 1)}, not {b ** n}."), (c * n, f"The {c} drops out: it is the number inside one logarithm and the base of the other."), (b * c, "The logarithms are multiplied, not the numbers in them.")],
                  f"By the change of base, {lg(c)} {b ** n} = ({lg(b)} {b ** n})/({lg(b)} {c}). The product is {lg(b)} {b ** n} = {n}.", sub="evaluate", tags=["logarithms", "change-of-base"], est=90)


@sturdy
def lx_estimate(rng, d):
    """[2.9.A.2] Logarithms that are not whole numbers: between which integers, which is greater, and from two known ones."""
    if d == "easy":
        b = rng.choice([2, 3, 4, 5, 10])
        n = rng.randint(1, 6 if b == 2 else 4 if b < 5 else 3)
        lo, hi = b ** n, b ** (n + 1)
        N = rng.choice([v for v in range(lo + 1, hi) if v % 5 == 0 or hi - lo < 12])
        gap = lambda k: f"Between {k} and {k + 1}"
        return ask(rng, f"Between which two consecutive integers is {lg(b)} {N:,}?", gap(n),
                   [(gap(n + 1), f"{b}{sup(n + 1)} = {hi:,} is already greater than {N:,}."), (gap(n - 1), f"{b}{sup(n)} = {lo:,} is still less than {N:,}."), (gap(n + 2), f"{b}{sup(n + 2)} = {b ** (n + 2):,} is much greater than {N:,}."), (gap(N // b) if N // b not in (n - 1, n, n + 1, n + 2) else None, f"That comes from {N:,}/{b}. A logarithm is an exponent, not a quotient.")],
                   f"{b}{sup(n)} = {lo:,} and {b}{sup(n + 1)} = {hi:,}, and {N:,} is between them.", sub="estimate", tags=["logarithms", "estimate"], est=50)
    if d == "medium":
        most = rng.random() < 0.6
        floors = rng.sample([1, 2, 3, 4, 5], 4)
        items, used = [], set()
        for f_ in floors:
            b = rng.choice([v for v in (2, 3, 4, 5, 6, 7, 10) if v not in used and v ** (f_ + 1) < 1200] or [2])
            need(b not in used)
            used.add(b)
            lo, hi = b ** f_, b ** (f_ + 1)
            v = rng.randint(lo + max(1, (hi - lo) // 5), hi - max(1, (hi - lo) // 5))
            items.append((f_, f"{lg(b)} {v}", f"{b}{sup(f_)} = {lo:,} and {b}{sup(f_ + 1)} = {hi:,}, so this is between {f_} and {f_ + 1}.", v))
        best = max(items) if most else min(items)
        need((max if most else min)(items, key=lambda t: t[3]) != best)     # the number inside must not decide it
        return ask(rng, f"Which of these is the {'greatest' if most else 'least'}?", best[1], [(t, note) for _, t, note, _ in items if t != best[1]],
                   best[2].replace("this is", f"{best[1]} is") + f" The others are {'less' if most else 'greater'}.", sub="estimate", tags=["logarithms", "estimate"], est=90)
    x, y = 0.301, 0.477                                              # log₁₀ 2 and log₁₀ 3 to three places
    e2, e3, e10, N = rng.choice([(1, 1, 0, "6"), (2, 1, 0, "12"), (1, 2, 0, "18"), (3, 0, 0, "8"), (0, 2, 0, "9"), (2, 0, 1, "40"), (0, 1, 2, "300"), (-1, 0, 1, "5"), (-1, 1, 1, "15"), (-1, 1, 0, "1.5"), (0, 1, -1, "0.3"), (1, 0, -1, "0.2"), (3, 1, 0, "24"), (-1, 2, 1, "45"), (1, 1, 1, "60"), (-2, 0, 2, "25")])
    f3 = lambda v: (round(v, 3), f"{round(v, 3):.3f}".replace("-", "−"))
    ans = e2 * x + e3 * y + e10
    how = " + ".join(p for p in [f"{e2 if e2 > 1 else ''}{'·' if e2 > 1 else ''}log 2" if e2 > 0 else "", f"{e3 if e3 > 1 else ''}{'·' if e3 > 1 else ''}log 3" if e3 > 0 else "", f"{e10}" if e10 > 0 else ""] if p)
    how += "".join(p for p in [f" − {-e2 if e2 < -1 else ''}{'·' if e2 < -1 else ''}log 2" if e2 < 0 else "", f" − {-e10}" if e10 < 0 else ""])
    prod = "·".join(p for p in ["2" + (sup(e2) if e2 > 1 else "") if e2 > 0 else "", "3" + (sup(e3) if e3 > 1 else "") if e3 > 0 else "", "10" + (sup(e10) if e10 > 1 else "") if e10 > 0 else ""] if p)
    under = "·".join(p for p in ["2" + (sup(-e2) if e2 < -1 else "") if e2 < 0 else "", "10" if e10 < 0 else ""] if p)
    return number(rng, f"Suppose log 2 ≈ 0.301 and log 3 ≈ 0.477, where log stands for the logarithm with base 10. Which is closest to log {N}?", f3(ans),
                  [(f3(x ** max(1, abs(e2)) * y ** max(1, abs(e3))) if e2 and e3 else f3((x if e2 else y) ** max(2, abs(e2) + abs(e3))), "The logarithm of a product is a sum, and that of a power is a multiple. Do not multiply the logarithms themselves."), (f3(-ans), "Check which logarithms are added and which are subtracted."), (f3(ans + 1), f"That is the logarithm of a number 10 times as large."), (f3(ans - 1), "That is the logarithm of a number one tenth as large."), (f3(ans + x), "That is the logarithm of a number twice as large."), (f3(ans - x), "That is the logarithm of a number half as large."), (f3(ans + y), "That is the logarithm of a number 3 times as large.")],
                  f"{N} = {prod or '1'}{'/' + under if under else ''}, so log {N} ≈ {how.replace('log 2', '0.301').replace('log 3', '0.477')} = {f3(ans)[1]}.", sub="estimate", tags=["logarithms", "properties"], est=100)


@sturdy
def lx_scale(rng, d):
    """[2.9.A.3] On a logarithmic scale equal steps are equal factors."""
    b = rng.choice([2, 3, 10, 10])
    if d == "easy":
        k = rng.choice([2, 3] if b > 3 else [2, 3, 4])
        return number(rng, f"A scale is logarithmic with base {b}: each unit along it stands for a factor of {b}. Point Q lies {k} units above point P. The number at Q is how many times the number at P?", b ** k,
                      [(b * k, f"Each unit multiplies by {b}. {k} units make {b}{sup(k)}, not {b}·{k}."), (k, "Equal steps on this scale are equal factors, not equal differences."), (b, "That is the factor for one unit."), (b ** (k + 1), f"That is the factor for {k + 1} units."), (b ** (k - 1), f"That is the factor for {k - 1} unit{'s' if k > 2 else ''}."), (k ** b if k ** b != b ** k and b < 5 else None, f"The base {b} is raised to the power {k}, not the other way around.")],
                      f"{k} units are {k} factors of {b}: {b}{sup(k)} = {n_(b ** k)}.", sub="log_scale", tags=["logarithms", "scale"], est=50, fmt=lambda v: f"{int(v):,}")
    if d == "medium":
        thing, unit = rng.choice([("the concentration of a dye", "C"), ("the power of a radio signal", "P"), ("the brightness of a lamp", "B"), ("the number of germs in a drop", "N")])
        lo = rng.choice([1.2, 2.1, 2.4, 3.3, 3.5, 4.2, 0.7])
        k = rng.choice([2, 3, 4])
        hi = lo + k
        need(hi < 9)
        return number(rng, f"A laboratory reports {thing}, {unit}, by the number L = log₁₀ {unit}. Two samples have L = {lo:g} and L = {hi:g}. The greater value of {unit} is how many times the other?", 10 ** k,
                      [(k, f"That is the difference of the two values of L. Turn it into a power of 10."), (10 * k, f"The factor is 10{sup(k)}, not 10·{k}."), ((round(hi / lo, 1), f"{hi / lo:.1f}"), "That divides the values of L, not the values of " + unit + "."), (10 ** (k + 1), f"That goes with a difference of {k + 1} in L."), (10 ** (k - 1), f"That goes with a difference of {k - 1} in L."), (2 ** k, "The base of this logarithm is 10, not 2.")],
                      f"{unit} = 10ᴸ, so the quotient is 10^({hi:g} − {lo:g}) = 10{sup(k)} = {10 ** k:,}.", sub="log_scale", tags=["logarithms", "scale"], est=80, fmt=lambda v: f"{int(v):,}")
    lo, q = rng.choice([(1, 4), (1, 9), (2, 9), (2, 25), (3, 4), (4, 9), (4, 25), (5, 4), (5, 16), (2, 100), (3, 100), (5, 100), (1, 100), (10, 100), (8, 4), (3, 16), (2, 49), (4, 100)])
    root = math.isqrt(q)
    hi, mid = lo * q, lo * root
    return number(rng, f"On a logarithmic scale, which number lies halfway between {lo} and {hi}?", mid,
                  [(F(lo + hi, 2), f"That is halfway on an ordinary scale, where equal steps are equal differences."), (hi - lo, "That is the difference of the two numbers."), (F(hi, 2), f"That is half of {hi}. Halfway along the scale means equal factors on both sides."), (root, f"That is the factor for half the way. Multiply {lo} by it.") if lo > 1 else (2 * root, f"The factor from 1 to {hi} is {hi}. For half the way take its square root."), (lo * q // 4 if lo * q % 4 == 0 and q > 16 else None, f"A quarter of {hi} is not the halfway point."), (2 * mid, f"From {lo} to this number the factor is {2 * root}, and from there to {hi} it is only {m(F(q, 2 * root))}."), (F(mid, 2), f"From {lo} to this number the factor is {m(F(root, 2))}, and from there to {hi} it is {2 * root}.")],
                  f"Halfway means the same factor twice. {hi} is {q} times {lo}, so r² = {q} and r = {root}. The number is " + (f"{lo}·{root} = {mid}." if lo > 1 else f"{mid}."), sub="log_scale", tags=["logarithms", "scale"], est=90)


@sturdy
def lx_features(rng, d):
    """[2.10, 2.11] Domain, asymptote, rising or falling, the way the graph bends, both ends."""
    b = rng.choice([2, 3, 4, 5, 10])
    if d == "easy":
        h, k = nz(rng, -8, 8), nz(rng, -6, 6)
        need(h != k, abs(h) > 1)
        f = f"{lg(b)}(x {sg(-h)}) {sg(k)}"
        if rng.random() < 0.55:
            return ask(rng, f"What is the domain of f(x) = {f}?", f"x > {m(h)}",
                       [(f"x > {m(-h)}", f"The input of the logarithm, x {sg(-h)}, must be positive."), ("x > 0", f"It is x {sg(-h)}, not x, that must be positive."), (f"x ≥ {m(h)}", f"At x = {m(h)} the input is 0, and a logarithm of 0 is not defined."), (f"x > {m(k)}", f"The {sg(k)} is added to the output. It does not limit the inputs."), ("All real numbers", "That is the range. A logarithm takes positive inputs only.")],
                       f"The logarithm needs x {sg(-h)} > 0, so x > {m(h)}.", sub="features", tags=["logarithms", "domain"], est=50)
        return ask(rng, f"What is the vertical asymptote of the graph of f(x) = {f}?", f"x = {m(h)}",
                   [(f"x = {m(-h)}", f"There x {sg(-h)} is {m(-2 * h)}. The asymptote is where the input is 0."), ("x = 0", f"That is the asymptote of the graph of {lg(b)} x. This graph is shifted {abs(h)} units to the {'right' if h > 0 else 'left'}."), (f"x = {m(h + 1)}", f"There the input is 1 and f(x) = {m(k)}, so the graph has a point there."), (f"x = {m(k)}", f"The {sg(k)} moves the graph {'up' if k > 0 else 'down'}. It does not move the asymptote.")],
                   f"The input x {sg(-h)} is 0 at x = {m(h)}. Close to that value the outputs {'decrease'} without bound.", sub="features", tags=["logarithms", "asymptotes"], est=50)
    a = rng.choice([2, 3, 4, 5]) * rng.choice([1, -1, -1])
    if d == "medium":
        a = abs(a) * rng.choice([1, 1, 1, -1])                         # with the bases below 1, about half of them fall
        below1 = rng.random() < 0.35                                   # a base between 0 and 1 instead of a negative factor
        f1 = -abs(a) if below1 else a                                  # f(b)
        rises = f1 > 0
        way, turn = ("Increasing", "Decreasing") if rises else ("Decreasing", "Increasing")
        cup, cap = ("concave down", "concave up") if rises else ("concave up", "concave down")
        name = f"f(x) = {abs(a)} log_b x, where b = 1/{b}" if below1 else f"f(x) = {m(a)} {lg(b)} x"
        return grid(rng, f"Which describes the graph of {name}?", [way, turn], [cup, cap],
                    lambda x, y: {(True, False): "Look at equal steps in x: the changes in the output get smaller and smaller in size as x grows.", (False, True): f"f(1) = 0 and f({b}) = {m(f1)}.",
                                  (False, False): f"f(1) = 0 and f({b}) = {m(f1)}, and the changes over equal steps in x get smaller in size."}[x, y],
                    f"f(1) = 0, f({b}) = {m(f1)} and f({b * b}) = {m(2 * f1)}: the outputs {'rise' if rises else 'fall'}, but each equal change needs a step in x that is {b} times as long. So the graph gets flatter as it "
                    f"{'rises: concave down' if rises else 'falls: concave up'}.", join="{0}, and {1} everywhere", sub="features", tags=["logarithms", "concavity"], est=90)
    h, k = nz(rng, -6, 6), nz(rng, -7, 7)
    f = f"{m(a)} {lg(b)}(x {sg(-h)}) {sg(k)}"
    rises = a > 0
    w = lambda v: "increases" if v else "decreases"
    near = f"x approaches {m(h)} from the right"
    return grid(rng, f"Which statement describes the behavior of f(x) = {f}?", [w(not rises), w(rises)], [("increases" if rises else "decreases") + " without bound", f"approaches {m(k)}"],
                lambda x, y: {(True, False): f"A logarithm has no horizontal asymptote. It grows slowly, but without bound.", (False, True): f"Close to x = {m(h)} the logarithm itself decreases without bound, and it is multiplied by {m(a)}.",
                              (False, False): f"Close to x = {m(h)} the logarithm decreases without bound, and for large x it increases without bound. Both are multiplied by {m(a)}."}[x, y],
                f"{lg(b)}(x {sg(-h)}) decreases without bound as {near} and increases without bound as x increases without bound. The factor {m(a)} {'keeps' if rises else 'reverses'} both directions.",
                join=f"f(x) {{0}} without bound as {near}, and f(x) {{1}} as x grows.", sub="features", tags=["logarithms", "end-behavior"], est=110)


@sturdy
def lx_rewrite(rng, d):
    """[2.12] A factor inside is a shift, a power inside is a stretch, another base is a stretch as well."""
    b, k = rng.choice([(2, 2), (2, 3), (2, 4), (2, 5), (3, 2), (3, 3), (4, 2), (5, 2), (10, 2), (10, 3)])
    B = b ** k
    if d == "easy":
        if rng.random() < 0.5:
            return ask(rng, f"Which is equal to {lg(b)}({B:,}x) for all x > 0?", f"{k} + {lg(b)} x",
                       [(f"{k} {lg(b)} x", "A product inside a logarithm becomes a sum, not a factor."), (f"{B:,} + {lg(b)} x", f"The number added is {lg(b)} {B:,}, which is {k}."), (f"{B:,} {lg(b)} x", f"The {B:,} is inside the logarithm. It cannot be moved in front of it."), (f"({lg(b)} x){sup(k)}", f"That is a power of the logarithm. {lg(b)}({B:,}x) is a sum.")],
                       f"The logarithm of a product is the sum of the logarithms, and {lg(b)} {B:,} = {k}. Stretching this graph horizontally is the same as shifting it up or down.", sub="properties", tags=["logarithms", "properties"], est=50)
        n = rng.choice([2, 3, 4, 5])
        return ask(rng, f"Which is equal to {lg(b)}(x{sup(n)}) for all x > 0?", f"{n} {lg(b)} x",
                   [(f"({lg(b)} x){sup(n)}", f"The power belongs to x, not to the logarithm."), (f"{n} + {lg(b)} x", f"That is {lg(b)}({b ** n:,}x)."), (f"{lg(b)}({n}x)", f"That is {n} times x inside, not x to the power {n}."), (f"(1/{n}) {lg(b)} x", f"That is the logarithm of a root of x."), (f"{lg(b)} x + {lg(b)} {n}", f"That is {lg(b)}({n}x).")],
                   f"x{sup(n)} is a product of {n} factors x, so its logarithm is a sum of {n} equal terms.", sub="properties", tags=["logarithms", "properties"], est=50)
    if d == "medium":
        p, q = rng.sample([2, 3, 4, 5], 2)
        c = rng.choice([2, 3])
        L = lg(rng.choice([2, 3, 5, "e", 10]))
        e = lambda v, n: v + (sup(n) if n > 1 else "")
        if rng.random() < 0.5:
            return ask(rng, f"Which is equal to {p} {L} x − {q} {L} y + {L} z for positive x, y and z?", f"{L}({e('x', p)}z/{e('y', q)})",
                       [(f"{L}({e('x', p)}/({e('y', q)}z))", f"{L} z is added, so z is a factor of the top."), (f"{L}({p}xz/({q}y))", f"A factor in front of a logarithm becomes a power inside, not a factor."), (f"{L}({e('x', p)} − {e('y', q)} + z)", "Sums of logarithms are logarithms of products, not of sums."), (f"{L}(xz/y)", f"The factors {p} and {q} become powers. They do not disappear."), (f"({L} {e('x', p)}z)/({L} {e('y', q)})", "A difference of logarithms is the logarithm of a quotient, not a quotient of logarithms.")],
                       f"{p} {L} x = {L} {e('x', p)} and {q} {L} y = {L} {e('y', q)}. Adding gives a product and subtracting gives a quotient.", sub="properties", tags=["logarithms", "properties"], est=80)
        return ask(rng, f"Which is equal to {L}({e('x', p)}·√y/z) for positive x, y and z?", f"{p} {L} x + (1/2) {L} y − {L} z",
                   [(f"{p} {L} x + 2 {L} y − {L} z", "A square root is the power 1/2."), (f"{p} {L} x + {L} y − {L} z", "That is right for y in place of √y."), (f"({p} {L} x)(1/2 {L} y)/({L} z)", "A product inside becomes a sum, and a quotient a difference."), (f"{p} {L} x − (1/2) {L} y − {L} z", "√y is a factor of the top, so its logarithm is added."), (f"{L}({p}x) + (1/2) {L} y − {L} z", f"The {p} is a power of x. It becomes a factor in front of the logarithm.")],
                   f"The logarithm of {e('x', p)} is {p} {L} x, that of √y is half of {L} y, and dividing by z subtracts {L} z.", sub="properties", tags=["logarithms", "properties"], est=80)
    b, k = rng.choice([(2, 2), (2, 3), (3, 2), (2, 4), (5, 2), (3, 3), (10, 2), (2, 5)])
    B = b ** k
    if rng.random() < 0.5:
        return ask(rng, f"The graph of g(x) = {lg(B)} x is the image of the graph of f(x) = {lg(b)} x under which transformation?", f"A vertical dilation by a factor of 1/{k}",
                   [(f"A vertical dilation by a factor of {k}", f"g({B}) = 1 and f({B}) = {k}, so the outputs of g are smaller."), (f"A vertical translation down {k} units", f"Both graphs pass through (1, 0), so nothing is shifted."), (f"A horizontal dilation by a factor of {k}", f"g({b}) = 1/{k} and f({b}) = 1. Here the outputs are {f'1/{k}'} as large for every input."), (f"A vertical dilation by a factor of {m(F(b, B))}" if F(b, B) != F(1, k) else f"A vertical dilation by a factor of 1/{B}", f"The factor is 1/{lg(b)} {B}, and {lg(b)} {B} = {k}.")],
                   f"By the change of base, {lg(B)} x = ({lg(b)} x)/({lg(b)} {B}) = (1/{k}) {lg(b)} x. All logarithmic functions are vertical dilations of each other.", sub="properties", first=1, tags=["logarithms", "change-of-base", "transformations"], est=100)
    t = rng.choice([v for v in range(2, 8) if v % k])
    return ask(rng, f"If {lg(b)} x = {t}, what is {lg(B)} x?", m(F(t, k)), [(m(t * k), f"{B} is a greater base than {b}, so the exponent needed is smaller, not greater."), (m(F(k, t)), f"Divide {t} by {lg(b)} {B} = {k}, not the other way around."), (str(t), "The base matters: a greater base needs a smaller exponent."), (m(t - k) if t - k > 0 else m(t + k), f"{lg(B)} x = ({lg(b)} x)/{k}. The change of base divides."), (m(F(t, B)), f"Divide by {lg(b)} {B} = {k}, not by {B}.")],
               f"x = {b}{sup(t)} and {B} = {b}{sup(k)}. The change of base gives {lg(B)} x = ({lg(b)} x)/({lg(b)} {B}) = {t}/{k}{'' if math.gcd(t, k) == 1 else f' = {m(F(t, k))}'}.", sub="properties", tags=["logarithms", "change-of-base"], est=90)


@sturdy
def lx_solve(rng, d):
    """[2.13.A] Exponential equations whose solution is a logarithm; logarithmic ones with a root to reject."""
    if d == "easy":
        b, c = rng.choice([2, 3, 5, 6, 7, 10]), rng.randint(2, 9)
        q = rng.choice([v for v in range(2, 30) if round(math.log(v, b), 9) % 1])
        need(q != c, q != b)
        return ask(rng, f"What is the solution of {c}·{b}ˣ = {c * q}?", f"x = {lg(b)} {q}",
                   [(f"x = {lg(b)} {c * q}", f"Divide both sides by {c} first."), (f"x = {lg(q)} {b}", f"The base of the power is {b}, so it is the base of the logarithm."), (f"x = {q}/{b}" if q % b else f"x = {q // b}", f"x is an exponent. {b}ˣ = {q} is not {b}x = {q}."), (f"x = {lg(c * b)} {c * q}", f"Only {b} is raised to the power x. The {c} is not.")],
                   f"Dividing by {c} gives {b}ˣ = {q}, and the exponent that makes {q} from {b} is {lg(b)} {q}.", sub="solve", first=1, tags=["logarithms", "equations"], est=60)
    if d == "medium":
        a, k, c, q = rng.randint(2, 6), rng.randint(2, 6), nz(rng, -9, 9), rng.randint(2, 15)
        need(a != q, k != q, a * q + c > 0, round(q ** (1 / k)) ** k != q)              # (ln 4)/2 is ln 2
        T = a * q + c
        need((a * q) * k ** k != q ** k, T * k ** k != q ** k)      # two of the wrong options would be equal
        neg = rng.random() < 0.3
        expo = f"{'−' if neg else ''}{k}x"
        front = f"−(ln {q})/{k}" if neg else f"(ln {q})/{k}"
        return ask(rng, f"What is the solution of {a}e^({expo}) {sg(c)} = {T}?", f"x = {front}",
                   [(f"x = {'−' if neg else ''}(ln {T})/{k}" if T != q else None, f"The logarithm comes last: first undo {sg(c)} and the factor {a}."), (f"x = {'−' if neg else ''}{k} ln {q}", f"The exponent is {expo}, so divide by {k}. Do not multiply."), (f"x = {'' if neg else '−'}(ln {q})/{k}", f"{expo} = ln {q}, so the sign is the other one."), (f"x = {'−' if neg else ''}(ln {a * q})/{k}", f"Divide by {a} before you take the logarithm."), (f"x = {'−' if neg else ''}ln({q}/{k})" if q % k else f"x = {'−' if neg else ''}ln {q // k}", f"The {k} divides the logarithm. It does not go inside.")],
                   f"{a}e^({expo}) = {a * q}, so e^({expo}) = {q}, {expo} = ln {q} and x = {front}.", sub="solve", first=1, tags=["logarithms", "natural-base", "equations"], est=100)
    kind = rng.choice(["double", "square", "single"])
    b = rng.choice([2, 3, 5, 10])
    if kind == "double":
        L = lg(rng.choice([2, 3, 5, "e"]))
        s = rng.randint(1, 7)
        r = s + rng.randint(1, 4)                                     # x² = (r − s)x + rs has the roots r and −s
        need(r * s < 60)
        inner = joined(term(r - s, "x"), str(r * s))
        return ask(rng, f"What are all solutions of 2 {L} x = {L}({inner})?", f"x = {r} only",
                   [(f"x = {m(-s)} and x = {r}", f"{L} x is not defined for x = {m(-s)}."), (f"x = {m(-s)} only", f"{L} x is not defined for x = {m(-s)}."), (f"x = {F(r * s, 2 - (r - s))} only" if r - s == 1 else f"x = {s} and x = {r}", f"2 {L} x is {L}(x²), not {L}(2x)." if r - s == 1 else f"The equation x² = {inner} has the roots {r} and {m(-s)}, not {s}."), (f"x = {r * s} only" if r * s != r else f"x = {r + s} only", "Check it: the two sides are not equal.")],
                   f"2 {L} x = {L}(x²), so x² = {inner}. The roots are {r} and {m(-s)}, and only x = {r} can be put into {L} x.", sub="solve", first=2, tags=["logarithms", "equations", "extraneous"], est=130)
    n = rng.choice([1, 2] if b > 3 else [1, 2, 3])
    if kind == "square":
        x0 = b ** n
        return ask(rng, f"What are all solutions of {lg(b)}(x²) = {2 * n}?", f"x = {m(-x0)} and x = {x0}",
                   [(f"x = {x0} only", f"x² is positive for x = {m(-x0)} too, so its logarithm is defined, and it is {2 * n}."), (f"x = {b ** (2 * n):,} only", f"That is x². Take both square roots."), (f"x = {b * n if b * n != x0 else x0 + 1} only", f"{lg(b)}(x²) = {2 * n} means x² = {b}{sup(2 * n)}."), (f"x = −{b ** (2 * n):,} and x = {b ** (2 * n):,}", f"Those are ±x². Take the square root of {b ** (2 * n):,}.")],
                   f"The equation means x² = {b}{sup(2 * n)} = {b ** (2 * n):,}, so x = ±{x0}. Both can be used, because x² is positive for both.", sub="solve", first=1, tags=["logarithms", "equations"], est=100)
    x0 = b ** n
    return ask(rng, f"What are all solutions of 2 {lg(b)} x = {2 * n}?", f"x = {x0} only",
               [(f"x = {m(-x0)} and x = {x0}", f"{lg(b)} x is defined only for positive x."), (f"x = {b ** (2 * n):,} only", f"Divide by 2 first: {lg(b)} x = {n}."), (f"x = {F(b ** (2 * n), 2)} only" if b % 2 == 0 else f"x = {b * n if b * n != x0 else x0 + 2} only", f"2 {lg(b)} x is not {lg(b)}(2x)." if b % 2 == 0 else f"{lg(b)} x = {n} means x = {b}{sup(n) if n > 1 else ''}."), (f"x = {n} only" if n != x0 else "x = 0 only", f"That is the value of {lg(b)} x, not of x.")],
               f"Dividing by 2 gives {lg(b)} x = {n}, so x = {b}{sup(n) if n > 1 else ''}{f' = {x0}' if n > 1 else ''}. A negative x has no logarithm.", sub="solve", first=1, tags=["logarithms", "equations", "extraneous"], est=100)


@sturdy
def lx_inequality(rng, d):
    """[2.13.A] Inequalities: the direction for a base below 1, and the domain of the logarithm."""
    b, n = rng.choice([(2, 3), (2, 4), (2, 5), (3, 2), (3, 3), (5, 2), (4, 2), (10, 2), (10, 3)])
    T = b ** n
    rel = rng.choice(["<", ">", "≤", "≥"])
    flip = {"<": ">", ">": "<", "≤": "≥", "≥": "≤"}
    if d == "easy":
        c = nz(rng, -6, 6)
        return ask(rng, f"What are all solutions of {b}^(x {sg(c)}) {rel} {T:,}?", f"x {rel} {m(n - c)}",
                   [(f"x {flip[rel]} {m(n - c)}", f"{b}ˣ is increasing, so the inequality keeps its direction."), (f"x {rel} {m(n + c)}", f"The exponent is x {sg(c)}. {'Subtract' if c > 0 else 'Add'} {abs(c)} from both sides." if c > 0 else f"The exponent is x {sg(c)}. Add {abs(c)} to both sides."), (f"x {rel} {n}", f"That is the condition for x {sg(c)}, not for x."), (f"x {rel} {T - c:,}", f"Compare exponents: {T:,} = {b}{sup(n)}.")],
                   f"{T:,} = {b}{sup(n)}, and {b}ˣ is increasing, so x {sg(c)} {rel} {n} and x {rel} {m(n - c)}.", sub="inequalities", tags=["exponential", "inequalities"], est=60)
    if d == "medium":
        if rng.random() < 0.5:
            s = rng.choice([1, -1])                                    # (1/b)^x rel b^(∓n)
            num, ans = (f"1/{T}", n) if s > 0 else (f"{T:,}", -n)
            return ask(rng, f"What are all solutions of (1/{b})ˣ {rel} {num}?", f"x {flip[rel]} {m(ans)}",
                       [(f"x {rel} {m(ans)}", f"(1/{b})ˣ is decreasing: a greater x gives a smaller power, so the direction turns around."), (f"x {flip[rel]} {m(-ans)}", f"(1/{b}){sup(-ans)} is {T if s > 0 else f'1/{T}'}, not {num}."), (f"x {rel} {m(-ans)}", f"(1/{b}){sup(-ans)} is {T if s > 0 else f'1/{T}'}, not {num}."), (f"x {flip[rel]} {m(F(1, n) if s > 0 else -F(1, n))}", f"{num} is a power of 1/{b}, with the exponent {m(ans)}.")],
                       f"{num} = (1/{b}){sup(ans)}. The function (1/{b})ˣ is decreasing, so the powers and the exponents compare the opposite way: x {flip[rel]} {m(ans)}.", sub="inequalities", first=1, tags=["exponential", "inequalities"], est=80)
        rel = rng.choice(["<", "≤"])
        return ask(rng, f"What are all solutions of {lg(b)} x {rel} {n}?", f"0 < x {rel} {T:,}",
                   [(f"x {rel} {T:,}", f"The logarithm is defined only for x > 0."), (f"x {flip[rel]} {T:,}", f"{lg(b)} x is increasing, so smaller outputs come from smaller inputs."), (f"0 < x {rel} {b * n}" if b * n != T else f"0 < x {rel} {n}", f"{lg(b)} x = {n} at x = {b}{sup(n)} = {T:,}."), (f"0 < x {rel} {n}", f"That compares x with the output {n}. {lg(b)} x = {n} at x = {T:,}."), (f"1 < x {rel} {T:,}", f"Between 0 and 1 the logarithm is negative, which is less than {n} as well.")],
                   f"{lg(b)} x is increasing and equals {n} at x = {b}{sup(n)} = {T:,}. The logarithm also needs x > 0.", sub="inequalities", first=1, tags=["logarithms", "inequalities", "domain"], est=80)
    k, c = rng.randint(2, 4), nz(rng, -7, 7)
    if rng.random() < 0.5:                                            # b^(kx + c) rel (b^2)^x, k ≠ 2
        k = rng.choice([3, 4, 5, 1])
        diff = k - 2
        end = F(-c, diff)
        need(b in (2, 3, 5, 10), end.denominator <= 3)
        r2 = rel if diff > 0 else flip[rel]
        kx = coef(k, "x")
        return ask(rng, f"What are all solutions of {b}^({kx} {sg(c)}) {rel} {b * b}ˣ?", f"x {r2} {m(end)}",
                   [(f"x {flip[r2]} {m(end)}", f"{b}ˣ is increasing, so the exponents compare the same way: {kx} {sg(c)} {rel} 2x." + (" Dividing by −1 turns the direction around." if diff < 0 else "")), (f"x {r2} {m(-end)}", f"Move {m(c)} to the other side with the opposite sign."), (f"x {rel} {m(F(-c, k - 1))}" if k != 1 else f"x {rel} {m(F(-c, 3))}", f"{b * b}ˣ is {b}^(2x), not {b}ˣ." if k != 1 else "Subtract x from 2x. Do not add them."), (f"x {r2} {m(F(-c, k + 2))}" if F(-c, k + 2) not in (end, -end) else f"x {r2} {m(c + 1)}", "Collect the terms in x by subtracting.")],
                   f"{b * b}ˣ = {b}^(2x), and {b}ˣ is increasing, so {kx} {sg(c)} {rel} 2x. That gives x {r2} {m(end)}.", sub="inequalities", first=1, tags=["exponential", "inequalities"], est=120)
    # log_b(kx + c) rel n
    end, low = F(T - c, k), F(-c, k)
    need(end.denominator <= 4, low.denominator <= 4, end != low, b * n != T)
    inner = f"{k}x {sg(c)}"
    if rel in ("<", "≤"):
        right = f"{m(low)} < x {rel} {m(end)}"
        wrong = [(f"x {rel} {m(end)}", f"The logarithm needs {inner} > 0."), (f"0 < x {rel} {m(end)}", f"It is {inner}, not x, that must be positive."), (f"x {flip[rel]} {m(end)}", f"{lg(b)} is increasing, so {inner} {rel} {T:,}."), (f"{m(low)} < x {rel} {m(F(b * n - c, k))}", f"{lg(b)}({inner}) = {n} where {inner} = {b}{sup(n)} = {T:,}.")]
        why = f"The logarithm needs {inner} > 0, so x > {m(low)}. It is increasing, so {inner} {rel} {b}{sup(n)} = {T:,} and x {rel} {m(end)}. Both must hold."
    else:
        right = f"x {rel} {m(end)}"
        wrong = [(f"{m(low)} < x {flip[rel]} {m(end)}", f"{lg(b)} is increasing, so {inner} {rel} {T:,}."), (f"x {rel} {m(F(b * n - c, k))}", f"{lg(b)}({inner}) = {n} where {inner} = {b}{sup(n)} = {T:,}, not {b}·{n}."), (f"x > {m(low)}", f"That only makes the logarithm defined. Its value must also be {'greater than' if rel == '>' else 'at least'} {n}."), (f"x {rel} {m(F(T + c, k))}", f"Move {m(c)} to the other side with the opposite sign.")]
        why = f"The logarithm is increasing, so {inner} {rel} {b}{sup(n)} = {T:,} and x {rel} {m(end)}. For these x the input is positive, so the domain takes nothing away."
    return ask(rng, f"What are all solutions of {lg(b)}({inner}) {rel} {n}?", right, wrong, why, sub="inequalities", first=2, tags=["logarithms", "inequalities", "domain"], est=130)


_LOG_MODELS = [   # what is modeled, its name, the input with its unit, the greatest input that makes sense, a start for the outputs
    ("The height of a young tree, in feet,", "H", "t is its age in years", "t", 90, 0), ("The typing speed of a learner, in words per minute,", "S", "t is the time in weeks", "t", 260, 18),
    ("The depth of a crack in a wall, in millimeters,", "D", "t is the time in days", "t", 3200, 0), ("The number of species found on an island", "N", "a is its area in square kilometers", "a", 3200, 0),
]


@sturdy
def lx_model(rng, d):
    """[2.10.A.2, 2.14] Equal factors of the input, equal steps of the output: a logarithmic model."""
    b = rng.choice([2, 3, 4, 5, 10])
    s, c = rng.randint(2, 9), rng.randint(1, 12)
    need(s != c, s != b)
    if d == "easy":
        x0 = 1
        return ask(rng, f"For a function f, f(1) = {c}. Each time x is multiplied by {b}, f(x) increases by {s}. Which is an equation for f?", f"f(x) = {c} + {s} {lg(b)} x",
                   [(f"f(x) = {c} + {s}x", "That adds the same amount each time x increases by 1, not each time x is multiplied."), (f"f(x) = {c} + {b} {lg(s)} x", f"At x = {s} this gives {c + b}. The base of the logarithm is the factor of the input."), (f"f(x) = {s} + {c} {lg(b)} x", f"At x = 1 this gives {s}, because {lg(b)} 1 = 0."), (f"f(x) = {c}·{b}ˣ", "That multiplies the output when x increases by 1. Here equal factors of x give equal steps of f(x).")],
                   f"{lg(b)} x increases by 1 each time x is multiplied by {b}, so {s} {lg(b)} x increases by {s}. Since {lg(b)} 1 = 0, f(1) = {c}.", sub="log_models", tags=["logarithms", "models"], est=70)
    if d == "medium":
        start = rng.randint(1, 6)
        up = rng.random() < 0.75
        xs = [start * b ** k for k in range(4)]
        ys = [c + (s if up else -s) * k + (0 if up else 3 * s) for k in range(4)]
        if rng.random() < 0.5:                                        # half of the time the other way around: exponential
            xs, ys = [start + 2 * k for k in range(4)], [c * b ** k for k in range(4)]
            need(max(ys) <= 6000)
            first, second = ["Exponential", "Logarithmic"], ["equal steps in x multiply y by equal factors", "equal factors of x add equal amounts to y"]
        else:
            need(max(xs) <= 6000)
            first, second = ["Logarithmic", "Exponential"], ["equal factors of x add equal amounts to y", "equal steps in x multiply y by equal factors"]
        log_ = first[0] == "Logarithmic"
        return grid(rng, "What type of function models the data in the table, and why?", first, second,
                    lambda x, y: {(True, False): f"In this table {second[0]}.", (False, True): f"That is what {'a logarithmic' if log_ else 'an exponential'} function does.", (False, False): f"In this table {second[0]}."}[x, y],
                    (f"Each x is {b} times the one before, and y {'rises' if up else 'falls'} by {s} each time. That is how a logarithmic function changes." if log_ else f"x rises by 2 each time, and each y is {b} times the one before. That is how an exponential function changes."),
                    join="{0}, because {1}", sub="log_models", tags=["logarithms", "models", "table"], est=80, stim=table("Data", ["x", "y"], [[n_(x), n_(y)] for x, y in zip(xs, ys)]))
    what, L, input_, var, most, floor = rng.choice(_LOG_MODELS)
    x0 = rng.choice([1, 2, 3, 5])
    k1, k2 = rng.choice([(1, 3), (2, 3), (1, 2), (2, 4), (2, 5), (3, 4)])
    y0, y1, y2 = [floor + c + 2 + s * k for k in (0, k1, k2)]
    X1, X2 = x0 * b ** k1, x0 * b ** k2
    need(X2 <= most)
    lead = f"{what} is modeled by {L}({var}) = p + q {lg(b)} {var}, where {input_}."
    line = y1 + (y1 - y0) * F(X2 - X1, X1 - x0)
    return number(rng, f"{lead} The model gives {L}({x0}) = {y0} and {L}({X1:,}) = {y1}. What does it give for {L}({X2:,})?", y2,
                  [(line if line.denominator == 1 and line < 100000 else None, "That goes on along a line. A logarithm adds equal amounts for equal factors of the input."), (y1 + (y1 - y0) * (k2 - k1) if k1 > 1 else None, f"From {x0} to {X1:,} the input is multiplied by {b} {COUNT[k1].replace('two', 'twice').replace('three', 'three times')}, not once."), (y2 + s, f"From {x0} to {X2:,} there are {k2} factors of {b}, not {k2 + 1}."), (y2 - s if k2 - k1 > 1 else y1 + 1, f"From {x0} to {X2:,} there are {k2} factors of {b}, not {k2 - 1}." if k2 - k1 > 1 else f"One more factor of {b} adds {s}, not 1."), (y1 * F(X2, X1), "That multiplies the output as well. The outputs of a logarithm change by adding."), (s * k2, f"That is the increase from {L}({x0}). Add {y0}."), (y1 + b, f"{b} is the factor of the input. The step of the output is {s}.")],
                  f"From {x0} to {X1:,} the input is multiplied by {b}{sup(k1) if k1 > 1 else ''}, and the output rises by {y1 - y0}, so each factor of {b} adds {s}. {X2:,} is {b}{sup(k2 - k1) if k2 - k1 > 1 else ''} times {X1:,}, which adds {s * (k2 - k1)}: {y1} + {s * (k2 - k1)} = {y2}.",
                  sub="log_models", tags=["logarithms", "models"], est=130, fmt=lambda v: f"{int(v):,}" if F(v).denominator == 1 else n_(v))


FAMILIES = table_of(
    ("polynomial_functions", [pl_extrema, pl_even_odd, pl_division, pl_inflection, pl_zeros, pl_binomial, pl_differences]),
    ("exponential_functions", [xf_points, xf_features, xf_rewrite, xf_linear_or_exponential, xf_units, xf_shifted, xf_natural]),
    ("logarithmic_functions", [lx_value, lx_features, lx_rewrite, lx_solve, lx_model, lx_estimate, lx_inequality, lx_scale]),
)


# ------------------------------------------------------------------ the lessons
TEACHING = {
    "polynomial_functions": {
        "title": "Polynomial Functions",
        "body": ("A polynomial's factors show where its graph meets the x-axis. How its rate of change behaves shows where the graph "
                 "turns and where it changes the way it bends."),
        "key_points": ["Local maximum or minimum: p changes between increasing and decreasing.",
                       "Point of inflection: the rate of change of p changes between increasing and decreasing.",
                       "Between two real zeros next to each other there is at least one local extremum.",
                       "A polynomial of even degree has a global maximum or a global minimum. One of odd degree has neither."],
        "worked_example": "p(x) = (x − 1)²(x − 4): the graph touches the axis at x = 1 and crosses it at x = 4. It turns at x = 1 and once more between 1 and 4, so p has 2 local extrema.",
        "screens": [
            {"title": "Zeros and factors",
             "body": ("p(a) = 0 exactly when x − a is a factor of p(x). Take out a common factor first, then factor the quadratic that is left. "
                      "If the coefficients are real, nonreal zeros come in pairs a + bi and a − bi."),
             "key_points": ["Degree n: exactly n complex zeros, counted with multiplicity.",
                            "Even multiplicity: the graph touches the axis. Odd: it crosses.",
                            "Every term has a factor x? Then 0 is a zero."],
             "worked_example": "2x³ − 2x² − 12x = 2x(x² − x − 6) = 2x(x + 2)(x − 3). The zeros are −2, 0 and 3."},
            {"title": "Even, odd, and constant differences",
             "body": ("Even: p(−x) = p(x), and the left half of the graph is the mirror image of the right half. Odd: p(−x) = −p(x), and a half turn "
                      "about the origin changes nothing. In a table with equal steps, take differences again and again. The first row of differences that is constant tells the degree."),
             "key_points": ["Only even powers, constants included: even. Only odd powers: odd.",
                            "Second differences constant: degree 2. Third differences constant: degree 3."],
             "worked_example": "The outputs 1, 2, 9, 28, 65 have the changes 1, 7, 19, 37, then 6, 12, 18, then 6, 6. The third differences are constant: degree 3."},
            {"title": "Division and the binomial theorem",
             "body": ("Long division writes f(x) = (divisor)(quotient) + remainder. For a quotient of polynomials whose top has a degree one higher, the quotient is the slant "
                      "asymptote. To expand (a + b)ⁿ, take the coefficients from row n of Pascal's triangle."),
             "key_points": ["Divided by x − c, the remainder is f(c).",
                            "Row 4 is 1, 4, 6, 4, 1. Each number inside is the sum of the two above it.",
                            "Powers of a go down and powers of b go up. They always add to n."],
             "worked_example": "(x − 2)³ = x³ + 3x²(−2) + 3x(−2)² + (−2)³ = x³ − 6x² + 12x − 8."},
        ],
    },
    "exponential_functions": {
        "title": "Exponential Functions",
        "body": ("An exponential function f(x) = a·bˣ starts at a and is multiplied by b each time x increases by 1. Equal steps in x give equal factors, "
                 "where a linear function gives equal amounts."),
        "key_points": ["b > 1: growth. 0 < b < 1: decay. The graph has no turning point and no point of inflection.",
                       "a > 0: concave up. a < 0: concave down.",
                       "At one end f(x) approaches 0. At the other it goes to ∞ or, if a < 0, to −∞.",
                       "Two points fix a·bˣ, just as two points fix a line."],
        "worked_example": "f(1) = 6 and f(3) = 54: two steps multiply by 9, so b = 3. One step back from x = 1: a = 6/3 = 2. So f(x) = 2·3ˣ.",
        "screens": [
            {"title": "The same function in another form",
             "body": ("b^(x + k) = bᵏ·bˣ, so a shift left or right is the same as a factor in front. b^(cx) = (bᶜ)ˣ, so a squeeze is the same as "
                      "another base."),
             "key_points": ["2^(x + 3) = 8·2ˣ and 2^(3x) = 8ˣ.",
                            "A negative exponent turns the base over: 3^(−x) = (1/3)ˣ.",
                            "Base e: b = e^(ln b), so bᵗ = e^((ln b)t)."],
             "worked_example": "5·2^(2x + 1) = 5·2·(2²)ˣ = 10·4ˣ."},
            {"title": "Change the unit of time",
             "body": ("The base is the factor for one unit of the input. If t is in hours and the model is 40·3ᵗ, then m minutes are m/60 hours and the model is "
                      "40·3^(m/60). For a whole day use the factor 24 times: 3²⁴."),
             "key_points": ["Small unit to large unit: divide in the exponent.",
                            "Percent change is the factor minus 1: a factor of 1.08 is 8% more each time."],
             "worked_example": "A culture doubles every 6 hours. A day has 4 such periods, so after d days it is A·(2⁴)ᵈ = A·16ᵈ."},
            {"title": "When a constant is added",
             "body": ("The temperature of a cooling drink does not shrink by equal factors, but its difference from the room does. Then f(x) = c + a·bˣ. Subtract c and "
                      "the outputs are proportional again."),
             "key_points": ["The horizontal asymptote is y = c.",
                            "The changes from step to step are multiplied by b, whatever c is."],
             "worked_example": "15, 25, 45, 85: the changes 10, 20, 40 double, so b = 2 and f(x) = 5 + 10·2ˣ. The next value is 85 + 80 = 165."},
        ],
    },
    "logarithmic_functions": {
        "title": "Logarithmic Functions",
        "body": ("log_b c is the exponent that turns b into c. A logarithmic function undoes an exponential one, so equal factors of the input "
                 "give equal steps of the output."),
        "key_points": ["log_b c = a means bᵃ = c. Without a base, log means base 10; ln means base e.",
                       "Domain: positive inputs only. Range: all real numbers. The y-axis is a vertical asymptote.",
                       "For b > 1 the graph rises more and more slowly: concave down, with no horizontal asymptote."],
        "worked_example": "log₂ 40 is between 5 and 6, because 2⁵ = 32 and 2⁶ = 64.",
        "screens": [
            {"title": "The properties, and what they do to the graph",
             "body": ("log_b(xy) = log_b x + log_b y, so a factor inside shifts the graph up or down. log_b(xⁿ) = n log_b x, so a power inside stretches it. "
                      "log_b x = (log_a x)/(log_a b), so another base is also only a stretch."),
             "key_points": ["log₂(8x) = 3 + log₂ x.",
                            "log₈ x = (1/3) log₂ x, because log₂ 8 = 3.",
                            "There is no rule for log(x + y)."],
             "worked_example": "2 log₃ x − log₃ y + log₃ 5 = log₃(5x²/y)."},
            {"title": "Equations and inequalities",
             "body": ("Get the power or the logarithm alone, then change the form. With logarithms, check the inputs at the end: every one must be positive. "
                      "In an inequality the direction stays for a base above 1 and turns around for a base below 1."),
             "key_points": ["3·5ˣ = 21 gives 5ˣ = 7 and x = log₅ 7.",
                            "log₂ x < 3 gives 0 < x < 8, not just x < 8.",
                            "(1/2)ˣ < 1/8 gives x > 3."],
             "worked_example": "2 log x = log(x + 6): x² = x + 6, so x = 3 or x = −2. log(−2) is not defined, so x = 3."},
            {"title": "Logarithmic scales and models",
             "body": ("On a logarithmic scale each unit is a factor. A logarithmic model fits data in which multiplying the input by the same number "
                      "always adds the same amount to the output."),
             "key_points": ["Base 10: 3 units further along means 1,000 times as much.",
                            "f(1) = c and f rises by s for each factor b: f(x) = c + s log_b x."],
             "worked_example": "x = 1, 3, 9, 27 and y = 4, 6, 8, 10: each factor of 3 adds 2, so y = 4 + 2 log₃ x."},
        ],
    },
}
