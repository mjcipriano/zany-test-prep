"""AP Precalculus, topic 2.1: arithmetic and geometric sequences as functions of whole numbers.

The ACT asks for sums of sequences and for terms from recursive rules; the AP course does not. Its course description
(Effective Fall 2026) says that series are "formally outside of the scope of this framework" (topic notes, page 169) and
never mentions a recursive rule; 2.1.A.3 and 2.1.B.2 give the general terms used here (page 55).
So the skill ``sequences`` draws its questions and its lesson from the key ``sequences_as_functions`` here in AP Precalculus
(``Course.sources``) and from math_act in the ACT. Four math_act families that stay inside the topic serve both.

The course's questions are about change: the same change per step or the same factor per step, how to tell which from a
table with gaps, a term from two others, and how the two kinds compare. Every number is computed; the keys are worked out
again, another way, in tools/tests/test_precalc_sequences.py."""
from __future__ import annotations

from .ap_core import Degenerate, F, dec, m, num, retrying, sub, sup, table, text
from .util import count, joined, minus, one, term, units

NEITHER = "Neither arithmetic nor geometric"


def _n(x) -> str:
    """12,500 or −7 or 3/4."""
    x = F(x)
    return minus(x) if x.denominator > 1 else f"{x.numerator:,}".replace("-", "−")


def _ar(d) -> str:
    return f"Arithmetic, with common difference {_n(d)}"


def _ge(r) -> str:
    return f"Geometric, with common ratio {_n(r)}"


def _pow(r) -> str:
    """A ratio as the base of a power: 2, but (3/4)."""
    return _n(r) if F(r).denominator == 1 and r > 0 else f"({_n(r)})"


def _div(a, b) -> str:
    """A division and its value: '20/4 = 5', and only '2/3' when that is the value already."""
    q = f"{_n(a)}/{_n(b)}" if b > 0 else f"({_n(a)})/({_n(b)})"
    return q if q == _n(F(a, b)) else f"{q} = {_n(F(a, b))}"


def _need(*conditions):
    if not all(conditions):
        raise Degenerate


def _distinct(right, wrong, k=3):
    """The wrong options that differ from the right one and from each other; at least ``k``."""
    kept, seen = [], {right}
    for option, note in wrong:
        if option is not None and option not in seen:
            seen.add(option)
            kept.append((option, note))
    _need(len(kept) >= k)
    return kept


def _around(rng, right, notes):
    """Three wrong whole numbers around ``right``: as many below as above it, on average. ``notes``
    maps numbers to reasons, the best first."""
    below = [v for v in notes if v < right]
    above = [v for v in notes if v > right]
    ways = [k for k in range(4) if k <= len(below) and 3 - k <= len(above)]
    _need(ways)
    k = rng.choice(ways)
    return [(v, notes[v]) for v in below[:k] + above[:3 - k]]


def _text(rng, prompt, right, wrong, *, first=1, **kw):
    """Three wrong options: the first ``first`` always, the others at random."""
    wrong = _distinct(right, wrong)
    rest = wrong[first:]
    rng.shuffle(rest)
    return text(rng, prompt, right, (wrong[:first] + rest)[:3], **kw)


# ------------------------------------------------------------------ easy: read the kind of change
@retrying
def sn_kind(rng, d):
    """A list of four terms: arithmetic, geometric or neither, and with what number."""
    kind = rng.choice(["a", "g", "n"])
    if kind == "a":
        a, s = rng.randint(1, 30), rng.choice([v for v in range(-9, 13) if v not in (-1, 0, 1)])
        t = [a + s * k for k in range(4)]
        right = _ar(s)
        wrong = [(_ge(s), f"{_n(t[0])} multiplied by {_n(s)} is {_n(t[0] * s)}, not {_n(t[1])}."), (_ar(-s), f"Subtract the earlier term from the later one: {_n(t[1])} − {_n(t[0])} = {_n(s)}."),
                 (NEITHER, f"Every change from one term to the next is {_n(s)}."), (_ge(F(t[1], t[0])), f"{_n(t[1])}/{_n(t[0])} and {_n(t[2])}/{_n(t[1])} are not equal.") if t[0] and t[1] else (None, "")]
        why = f"Each term is the one before plus {_n(s)}: {_n(t[1])} − {_n(t[0])} = {_n(t[2])} − {m(t[1]) if t[1] >= 0 else f'({m(t[1])})'} = {_n(s)}."
    elif kind == "g":
        r = rng.choice([F(2), F(3), F(4), F(5), F(1, 2), F(1, 3), F(3, 2)])
        a = rng.randint(1, 9) * r.denominator ** 3
        t = [a * r ** k for k in range(4)]
        _need(t[3] < 2000, r != 2 or a != 2)
        right = _ge(r)
        wrong = [(_ar(t[1] - t[0]), f"The first change is {_n(t[1] - t[0])}, but the next one is {_n(t[2] - t[1])}."), (_ge(1 / r), "Divide the later term by the earlier one, not the other way around."),
                 (NEITHER, f"Every term is {_n(r)} times the one before."), (_ar(t[3] - t[2]), f"The last change is {_n(t[3] - t[2])}, but the first one is {_n(t[1] - t[0])}.")]
        why = f"Each term is the one before times {_n(r)}: {_n(t[1])}/{_n(t[0])} = {_n(t[2])}/{_n(t[1])} = {_n(r)}."
    else:
        a, s, step = rng.randint(1, 12), rng.randint(2, 7), rng.choice([1, 2, 3])
        t = [a, a + s, a + 2 * s + step, a + 3 * s + 3 * step]
        _need(F(t[1], t[0]) != F(t[2], t[1]), t[2] - t[1] != t[1] - t[0])
        right = NEITHER
        wrong = [(_ar(s), f"The first change is {s}, but the next one is {s + step}."), (_ge(F(t[1], t[0])), f"{t[1]}/{t[0]} and {t[2]}/{t[1]} are not equal."),
                 (_ar(t[3] - t[2]), f"The last change is {t[3] - t[2]}, but the first one is {s}."), (_ge(F(t[3], t[2])), f"{t[3]}/{t[2]} and {t[2]}/{t[1]} are not equal.")]
        why = f"The changes are {s}, {s + step} and {s + 2 * step}, so there is no common difference. The quotients {t[1]}/{t[0]} and {t[2]}/{t[1]} are not equal, so there is no common ratio."
    return _text(rng, f"The first four terms of a sequence are {', '.join(_n(v) for v in t)}. Which describes the sequence?", right, wrong, first=1 if kind != "n" else 2,
                 sub="arithmetic_or_geometric", tags=["sequences", "kind-of-change"], est=50, why=why)


@retrying
def sn_change(rng, d):
    """What a formula says about the change from each term to the next."""
    if rng.random() < 0.5:
        s, a = rng.choice([v for v in range(-9, 13) if abs(v) > 1]), rng.randint(3, 60)
        _need(abs(s) != a)
        more = lambda v: f"Each term is {abs(v)} {'more' if v > 0 else 'less'} than the one before."
        return _text(rng, f"A sequence is given by aₙ = {joined(a, term(s, 'n'))} for n = 0, 1, 2, …. How does it change from each term to the next?", more(s),
                     [(more(-s), f"n is multiplied by {m(s)}, so the terms {'go up' if s > 0 else 'go down'}."), (more(a if s > 0 else -a), f"{a} is the term for n = 0. It does not change."),
                      (f"Each term is {abs(s)} times the one before.", "The formula adds the same number in each step. It does not multiply."), (more(a + s), f"{m(a + s)} is the term for n = 1, not a change.") if a + s not in (0, 1, -1) else (None, "")],
                     sub="change_per_step", tags=["sequences", "arithmetic"], est=50, why=f"When n goes up by 1, {term(s, 'n')} changes by {m(s)} and {a} stays the same.")
    r, a = rng.choice([F(2), F(3), F(4), F(5), F(6), F(1, 2), F(1, 3), F(1, 4), F(2, 3), F(3, 4)]), rng.randint(2, 40)
    _need(r != a)
    by = lambda v: f"Each term is {_n(v)} times the one before."
    whole = r.denominator == 1
    return _text(rng, f"A sequence is given by gₙ = {a}·{_pow(r)}ⁿ for n = 0, 1, 2, …. How does it change from each term to the next?", by(r),
                 [(f"Each term is {_n(r)} {'more' if r > 1 else 'less'} than the one before.", "The formula multiplies by the same number in each step. It does not add."), (by(a), f"{a} is the term for n = 0. The factor is the base of the power."),
                  (by(a * r) if a * r != 1 else None, f"{_n(a * r)} is the term for n = 1, not the factor."), (by(1 / r), f"The base of the power is {_n(r)}, so the terms {'grow' if r > 1 else 'shrink'}.") if not whole else (by(r * r), "That is the factor for two steps.")],
                 sub="change_per_step", tags=["sequences", "geometric"], est=50, why=f"When n goes up by 1, the power gets one more factor of {_n(r)}.")


# ------------------------------------------------------------------ tables with gaps
def _rows(kind, first, rate, spots):
    """The terms at the places ``spots``; ``first`` is the term for n = 0."""
    return [first + rate * n if kind == "a" else first * F(rate) ** n for n in spots]


@retrying
def sn_table(rng, d):
    """A table that skips values of n. Medium: which kind, and the change for one step. Hard: gaps of
    different sizes, and a term that is not in the table."""
    kind = rng.choice("ag")
    if d == "medium":
        gap = rng.choice([2, 2, 3])
        start = rng.randint(0, 3)
        spots = [start + gap * k for k in range(4 if gap == 2 else 3)]
    else:
        start = rng.randint(1, 3)
        spots = [start]
        for g in rng.choice([(2, 1, 3), (3, 1, 2), (1, 3, 2), (2, 3, 1), (1, 2, 3)]):
            spots.append(spots[-1] + g)
    if kind == "a":
        rate, first = rng.choice([v for v in range(-9, 13) if abs(v) > 1]), rng.randint(20, 90)
    else:
        rate = rng.choice([F(2), F(3), F(1, 2), F(3, 2)] if d == "medium" else [F(2), F(2), F(3), F(1, 2)])
        first = rng.randint(1, 9) * (rate.denominator ** (spots[-1] + (2 if d == "hard" else 0)))
    t = _rows(kind, F(first), F(rate), spots)
    _need(all(v.denominator == 1 and 0 < v < 20000 for v in t))
    stim = table("Terms of a sequence", ["n", "Term n"], [[str(n), _n(v)] for n, v in zip(spots, t)])
    g1 = spots[1] - spots[0]
    jump, quot = t[1] - t[0], F(t[1], t[0])
    if d == "medium":
        right = _ar(rate) if kind == "a" else _ge(rate)
        wrong = {"a": [(_ar(jump), f"The terms change by {_n(jump)} over {g1} steps. Divide by {g1}."), (_ge(quot), f"{_n(t[1])}/{_n(t[0])} and {_n(t[2])}/{_n(t[1])} are not equal."), (_ge(rate), "The terms change by adding, not by multiplying."), (_ar(-rate), "Subtract the earlier term from the later one.")],
                 "g": [(_ge(quot), f"The terms are multiplied by {_n(quot)} over {g1} steps. For one step take the {'square' if g1 == 2 else 'cube'} root."), (_ar(F(jump, g1)), f"The first change is {_n(jump)} and the next one is {_n(t[2] - t[1])}, over the same number of steps."), (_ar(jump), f"The first change is {_n(jump)} and the next one is {_n(t[2] - t[1])}, over the same number of steps."), (_ge(F(quot, g1)) if F(quot, g1) != 1 else None, f"The factor for one step, used {g1} times, must give {_n(quot)}. Take a root; do not divide.")]}[kind]
        how = (f"Over {g1} steps the terms change by {_n(jump)} each time, so one step adds {_n(jump)}/{g1} = {_n(rate)}." if kind == "a" else
               f"Over {g1} steps the terms are multiplied by {_n(quot)} each time, so r{sup(g1)} = {_n(quot)} and r = {_n(rate)}. The changes are not equal, so the sequence is not arithmetic.")
        return _text(rng, "The table gives some terms of a sequence that is either arithmetic or geometric. Which is it, and what is the common difference or the common ratio?", right, wrong, first=2,
                     sub="arithmetic_or_geometric", tags=["sequences", "table", "kind-of-change"], est=80, stim=stim, qtype="data_interpretation", why=how + (" The quotients are not equal, so it is not geometric." if kind == "a" else ""))
    ahead = rng.choice([1, 2])
    N = spots[-1] + ahead
    val = _rows(kind, F(first), F(rate), [N])[0]
    last = t[3] - t[2]
    gl = spots[3] - spots[2]
    _need(val.denominator == 1, val > 0)
    per = F(last, gl)
    if kind == "a":
        wrong = [(t[3] + last if gl != ahead else t[3] + ahead * last, f"The last change, {_n(last)}, is over {count(gl, 'steps')}. From n = {spots[3]} to n = {N} there {'is' if ahead == 1 else 'are'} {count(ahead, 'steps')}."), (t[3] + (ahead + 1) * rate, "That is one step too far."),
                 (t[0] + N * rate, f"{_n(t[0])} is term {spots[0]}, not term 0."), (t[3] + (ahead - 1) * rate if ahead > 1 else None, "That is one step too few."), (t[3] + ahead * jump, f"The first change, {_n(jump)}, is over {count(g1, 'steps')}."), (t[3] - ahead * rate, "Check whether the terms go up or down."), (t[3] + (spots[3] - start) * rate, f"That goes on for as many steps as the whole table has. From n = {spots[3]} to n = {N} there {'is' if ahead == 1 else 'are'} {count(ahead, 'steps')}.")]
        why = (f"The changes per step are {_n(jump)}/{g1}, {_n(t[2] - t[1])}/{spots[2] - spots[1]} and {_n(last)}/{gl}: {_n(rate)} each time. The sequence is arithmetic, and "
               f"{joined(_n(t[3]), term(ahead, f'({_n(rate)})') if ahead > 1 else _n(rate))} = {_n(val)}.")
    else:
        q3 = F(t[3], t[2])
        wrong = [(t[3] + ahead * per, f"That adds {_n(per)} per step, as in the last gap. The change per step is not the same in the other gaps."), (t[3] * rate ** (ahead + 1), "That is one step too far."),
                 (t[3] * q3 if gl != ahead else t[3] * q3 ** 2, f"{_n(q3)} is the factor over {count(gl, 'steps')}. From n = {spots[3]} to n = {N} there {'is' if ahead == 1 else 'are'} {count(ahead, 'steps')}."), (t[3] * rate if ahead == 2 else t[3] + last, "That is one step too few." if ahead == 2 else "That adds the last change again. The changes per step are not the same in all the gaps."),
                 (t[3] + ahead * rate, f"{_n(rate)} multiplies. It is not added."), (t[3] * quot if g1 != ahead else None, f"{_n(quot)} is the factor over {count(g1, 'steps')}. From n = {spots[3]} to n = {N} there {'is' if ahead == 1 else 'are'} {count(ahead, 'steps')}.")]
        why = (f"The factors are {_n(quot)} over {count(g1, 'steps')}, {_n(F(t[2], t[1]))} over {count(spots[2] - spots[1], 'steps')} and {_n(q3)} over {count(gl, 'steps')}: {_n(rate)} for each step. "
               f"The sequence is geometric, and {_n(t[3])}·{_pow(rate)}{sup(ahead) if ahead > 1 else ''} = {_n(val)}.")
    wrong = _around(rng, val, {v: note for v, note in reversed(wrong) if v is not None and F(v).denominator == 1 and v > 0})
    return text(rng, f"The table gives four terms of a sequence that is either arithmetic or geometric. What is term {N}?", _n(val), [(_n(v), note) for v, note in wrong], sub="term_from_others",
                tags=["sequences", "table", "kind-of-change"], est=110, stim=stim, qtype="data_interpretation", why=why)


# ------------------------------------------------------------------ medium
@retrying
def sn_formula(rng, d):
    """A formula that starts from a term other than the first."""
    k = rng.randint(2, 7)
    if rng.random() < 0.5:
        s, v = rng.choice([x for x in range(-9, 13) if abs(x) > 1]), rng.randint(10, 60)
        _need(abs(s) != v)
        f = lambda c, step, shift: f"aₙ = {joined(c, term(step, f'(n − {shift})' if shift else 'n'))}"
        return _text(rng, f"In an arithmetic sequence, term {k} is {v} and the common difference is {m(s)}. Which formula gives term n?", f(v, s, k),
                     [(f(v, s, 1), f"This gives {v} for n = 1, not for n = {k}."), (f(v, s, 0), f"This gives {v} for n = 0, not for n = {k}."), (f(s, v, k), "The common difference multiplies the number of steps."), (f(v, -s, k), f"The terms {'go up' if s > 0 else 'go down'} as n grows.")],
                     sub="formula_from_a_term", tags=["sequences", "arithmetic"], est=70, why=f"From term {k} to term n there are n − {k} steps, and each one adds {m(s)}. For n = {k} the formula gives {v}.")
    r, v = rng.choice([F(2), F(3), F(4), F(5), F(1, 2), F(2, 3), F(3, 4), F(3, 2)]), rng.randint(4, 60)
    _need(r != v)
    f = lambda c, q, shift: f"gₙ = {c}·{_pow(q)}" + (f"^(n − {shift})" if shift else "ⁿ")
    return _text(rng, f"In a geometric sequence, term {k} is {v} and the common ratio is {_n(r)}. Which formula gives term n?", f(v, r, k),
                 [(f(v, r, 1), f"This gives {v} for n = 1, not for n = {k}."), (f(v, r, 0), f"This gives {v} for n = 0, not for n = {k}."), (f(_n(r), F(v), k), "The common ratio is the base of the power."), (f(v, 1 / r, k), "This divides by the common ratio in each step.")],
                 sub="formula_from_a_term", tags=["sequences", "geometric"], est=70, why=f"From term {k} to term n there are n − {k} steps, and each one multiplies by {_n(r)}. For n = {k} the exponent is 0 and the formula gives {v}.")


@retrying
def sn_is_a_term(rng, d):
    """A sequence takes whole numbers only, so few numbers are terms of it."""
    if rng.random() < 0.65:
        s, a = rng.choice([4, 6, 7, 8, 9, 11, 12]), rng.randint(1, 30)
        _need(a % s)                            # otherwise the terms are the multiples of s
        at = rng.randint(8, 25)
        val = a + s * at
        offs = rng.sample([v for v in range(-2 * s, 2 * s + 1) if v % s], 3)
        wrong = []
        for o in offs:
            q = F(val + o - a, s)
            wrong.append((val + o, f"{val + o} = {a} + {s}n gives n = {_n(q)}, which is not a whole number."))
        return text(rng, f"A sequence is given by aₙ = {a} + {s}n for whole numbers n. Which of these numbers is a term of the sequence?", _n(val), [(_n(v), note) for v, note in wrong],
                    sub="sequence_as_function", tags=["sequences", "arithmetic", "domain"], est=75, why=f"{val} − {a} = {val - a} is {at} times {s}, so n = {at} gives {val}.")
    r, a = rng.choice([2, 2, 3]), rng.choice([3, 5, 7, 9, 11, 13] if rng.random() < 0.6 else [4, 5, 7, 8, 10])
    at = rng.randint(4, 8) if r == 2 else rng.randint(3, 5)
    val = a * r ** at
    power = lambda v: any(a * r ** k == v for k in range(20))
    pool = [a * (r ** at + o) for o in (-r, r, 2 * r, -1, 1)] + [r ** (at + j) * b for j in (0, 1, -1) for b in (a - 1, a + 1)] + [val + a * r * 2]
    pool = [v for v in dict.fromkeys(pool) if v > 0 and v != val and not power(v)]
    wrong = [(v, f"{_n(v)} is not {a} times a whole number." if v % a else f"{_n(v)}/{a} = {_n(F(v, a))}, which is not a power of {r}.") for v in rng.sample(pool, 3)]
    return text(rng, f"A sequence is given by gₙ = {a}·{r}ⁿ for whole numbers n. Which of these numbers is a term of the sequence?", _n(val), [(_n(v), note) for v, note in wrong],
                sub="sequence_as_function", tags=["sequences", "geometric", "domain"], est=75, why=f"{_n(val)}/{a} = {_n(F(val, a))} = {r}{sup(at)}, so n = {at} gives {_n(val)}.")


_PERCENT = [  # what, unit in front, unit behind, its time steps, whether it grows, percents, smallest and largest start
    ("The price of a coat falls", "$", "", "week", -1, (10, 20, 25, 30, 40, 50), 60, 500), ("The value of a used truck falls", "$", "", "year", -1, (10, 20, 25, 30), 5000, 40000),
    ("The number of fish in a pond falls", "", " fish", "year", -1, (10, 20, 25, 30, 40, 50), 200, 9000), ("The mass of a sample falls", "", " grams", "hour", -1, (10, 20, 25, 30, 40, 50), 60, 1000),
    ("The number of members of a club rises", "", " members", "year", 1, (10, 20, 25, 50), 60, 2000), ("The rent of a hall rises", "$", "", "year", 1, (10, 20), 200, 5000),
    ("The number of visitors to a website rises", "", " visitors", "month", 1, (10, 20, 25, 30, 50), 500, 30000), ("The value of a painting rises", "$", "", "year", 1, (10, 20, 25), 500, 30000),
]


@retrying
def sn_percent(rng, d):
    """The same percent in each step is the same factor, not the same amount."""
    what, pre, post, step, way, percents, low, high = rng.choice(_PERCENT)
    p, n = rng.choice(percents), rng.choice([2, 3, 3])
    r = 1 + F(way * p, 100)
    ks = [k for k in range(1, 400) if low <= k * r.denominator ** n <= high and k * r.denominator ** n % (100 if high > 4000 else 10) == 0]
    _need(ks)
    a = r.denominator ** n * rng.choice(ks)
    val = a * r ** n
    show = lambda v: f"{pre}{_n(v)}" + (f" {units(v, post[1:])}" if post else "")
    part, factor = dec(p / 100), dec(float(r))
    wrong = [(a * (1 + n * F(way * p, 100)), f"That takes {p}% of the starting value every time. Each {step} the {p}% is of the value just before."), (a * r ** (n - 1), f"That is the value after {count(n - 1, step + 's')}."), (a * r ** (n + 1), f"That is the value after {n + 1} {step}s."),
             (a * F(p, 100) ** n, f"That multiplies by {part}, the part that {'goes away' if way < 0 else 'is added'}. The factor is {factor}."), (a * r, f"That is the value after 1 {step}."),
             (a * (2 - r) ** n, f"That is a {'rise' if way < 0 else 'fall'} of {p}% every {step}.")]
    rng.shuffle(wrong)
    _need(val.denominator == 1)
    wrong = _around(rng, val, {v: note for v, note in reversed(wrong) if F(v).denominator == 1 and v > 0})
    many = post in (" fish", " members", " visitors")
    return text(rng, f"{what} by {p}% every {step}. {f'There are {_n(a)}' if many else f'It is {show(a)}'} at the start. The values at the start and after each {step} form a geometric sequence. {'How many are there' if many else 'What is it'} after {n} {step}s?",
               show(val), [(show(v), note) for v, note in wrong], sub="percent_change", tags=["sequences", "geometric", "percent"], est=80, why=f"{'A fall' if way < 0 else 'A rise'} of {p}% multiplies by {factor}. After {n} {step}s: {_n(a)}({factor}){sup(n)} = {_n(val)}.")


@retrying
def sn_between(rng, d):
    """Numbers placed between two others. Hard: three numbers, and the arithmetic against the geometric one."""
    if d != "hard":
        kind = rng.choice("ag")
        if kind == "a":
            a, s = rng.randint(1, 30), rng.choice([v for v in range(-9, 13) if abs(v) > 1])
            t = [a + s * k for k in range(4)]
            _need(t[3] > 0)
        else:
            r = rng.choice([F(2), F(3), F(4), F(1, 2), F(3, 2), F(1, 3)])
            a = rng.randint(1, 9) * r.denominator ** 3
            t = [a * r ** k for k in range(4)]
            _need(t[3] < 700)
        ask = rng.choice([1, 2])
        val, z = t[ask], t[3]
        notes = {t[3 - ask]: f"That is {'x' if ask == 2 else 'y'}. The question asks for {'y' if ask == 2 else 'x'}.", F(t[0] + z, 2): "That is halfway between the two given numbers. There are three steps from the first to the last, not two.",
                 t[0] + F(z - t[0], 4) * ask: "Two numbers between the ends make three steps, not four."}
        if kind == "a":
            notes |= {abs(s): "That is the size of one step, not the number itself.", t[0] - s: "That is the number before the first one.", z + s: "That is the number after the last one."}
        else:
            notes |= {t[0] + F(z - t[0], 3) * ask: "That is the arithmetic sequence. This one multiplies by the same number in each step.", t[0] * F(z, 3 * t[0]): f"{_n(F(z, t[0]))} is r³. Take the cube root; do not divide by 3.", z * r: "That is the number after the last one."}
        keys = [v for v in notes if F(v).denominator == 1 and v > 0]
        rng.shuffle(keys)
        wrong = _around(rng, val, {v: notes[v] for v in keys})
        return text(rng, f"The numbers {_n(t[0])}, x, y, {_n(z)}, in that order, are four terms in a row of {'an arithmetic' if kind == 'a' else 'a geometric'} sequence. What is the value of {'x' if ask == 1 else 'y'}?", _n(val), [(_n(v), note) for v, note in wrong],
                    sub="term_from_others", tags=["sequences", "arithmetic" if kind == "a" else "geometric"], est=80, why=(f"Three steps change {_n(t[0])} to {_n(z)}, so one step adds ({_n(z)} − {_n(t[0])})/3 = {_n(s)}." if kind == "a" else f"Three steps multiply {_n(t[0])} by {_n(F(z, t[0]))} = r³, so r = {_n(r)}.") + f" The terms are {', '.join(_n(v) for v in t)}.")
    r, a = rng.choice([(2, 4 * k) for k in range(1, 11)] + [(3, k) for k in range(1, 11)] + [(4, 4), (5, 1), (5, 2), (5, 3)])
    b = a * r ** 4
    s = F(b - a, 4)
    _need(s.denominator == 1)
    ask = rng.choice([1, 2, 3])
    val = a + s * ask - a * r ** ask
    gap = lambda k: a + s * k - a * r ** k
    places = {1: "first", 2: "middle", 3: "last"}
    name = places[ask]
    notes = {a + s * ask: "That is the number itself in the arithmetic case.", a * r ** ask: "That is the number itself in the geometric case.", a + F(b - a, 3) * ask - a * r ** ask: "Three numbers between the ends make four steps, not three.",
             **{gap(k): f"That compares the {places[k]} numbers, not the {name} ones." for k in (1, 2, 3) if k != ask}}
    keys = [v for v in notes if F(v).denominator == 1 and v > 0]
    rng.shuffle(keys)
    wrong = _around(rng, val, {v: notes[v] for v in keys})
    return text(rng, f"Three positive numbers are placed between {a} and {_n(b)} so that all five form an arithmetic sequence. Then three other positive numbers are placed between {a} and {_n(b)} so that all five form a geometric sequence. "
                     f"How much greater is the {name} of the three new numbers in the arithmetic sequence than in the geometric one?", _n(val), [(_n(v), note) for v, note in wrong], sub="arithmetic_and_geometric", tags=["sequences", "arithmetic", "geometric"], est=130,
               why=f"There are four steps. Arithmetic: ({_n(b)} − {a})/4 = {_n(s)} per step, which gives {_n(a + s * ask)}. Geometric: r⁴ = {_n(b)}/{a} = {r ** 4}, so r = {r}, which gives {a * r ** ask}. The difference is {_n(val)}.")


# ------------------------------------------------------------------ hard
@retrying
def sn_differences(rng, d):
    """In a geometric sequence the changes from term to term are multiplied by the ratio too."""
    r = rng.choice([F(2), F(3), F(3), F(4), F(5), F(3, 2), F(1, 2)])
    i = rng.randint(1, 4)
    ahead = rng.choice([3, 4])
    g = rng.randint(1, 8) * r.denominator ** ahead
    t = lambda k: g * r ** (k - i)
    c1, c2 = t(i + 1) - t(i), t(i + 2) - t(i + 1)
    ask = rng.choice(["term", "first"])
    if ask == "term":
        N = i + ahead
        val = t(N)
        wrong = [(t(i + 2) + (ahead - 2) * c2, f"That adds {_n(c2)} again. In a geometric sequence the change is multiplied by r in each step."), (t(N) - t(N - 1), f"That is the change from term {N - 1} to term {N}."), (t(N - 1), f"That is term {N - 1}, one step too few."), (t(N + 1), f"That is term {N + 1}, one step too many."),
                 (c2 * r ** (ahead - 2), "That is a change, not a term.")]
        prompt = f"What is term {N}?"
        done = f" Term {N} is {_n(t(i))}·{_pow(r)}{sup(ahead)} = {_n(val)}."
    else:
        val = t(i)
        wrong = [(c1, f"That is the change from term {i} to term {i + 1}."), (t(i + 1), f"That is term {i + 1}, not term {i}."), (F(c1) / r, f"The change is term {i} multiplied by r − 1, not by r."), (abs(c2 - c1), "The two changes do not differ by a term of the sequence."), (t(i + 2), f"That is term {i + 2}, not term {i}.")]
        prompt = f"What is term {i}?"
        done = ""
    wrong = [(v, note) for v, note in wrong if F(v).denominator == 1 and v > 0 and v != val]
    _need(val.denominator == 1, val < 20000, c1.denominator == 1, c2.denominator == 1, len({v for v, _ in wrong}) >= 3)
    step = lambda a, c: f"from term {a} to term {a + 1} is {_n(c)}"
    return num(rng, f"In a geometric sequence, the change {step(i, c1)}, and the change {step(i + 1, c2)}. {prompt}", val, wrong, sub="change_per_step", tags=["sequences", "geometric"], est=120, fmt=_n,
               why=f"The changes are multiplied by r in each step too, so r = {_div(c2, c1)}. The first change is term {i} multiplied by r − 1"
                   + (f", which is 1, so term {i} is {_n(t(i))} as well." if r == 2 else f": {_n(c1)} = {_pow(r - 1)}·(term {i}), so term {i} is {_n(t(i))}.") + done)


@retrying
def sn_built(rng, d):
    """A sequence made from another one: which kind it is, and with what number."""
    if rng.random() < 0.5:
        s, a = rng.choice([2, 3, 4, 5, 6, -2, -3, -4]), rng.randint(1, 12)
        k = rng.choice([2, 3, 4])
        c = rng.randint(2, 9)
        given = f"The sequence aₙ is arithmetic, with a₀ = {a} and common difference {m(s)}."
        rule = rng.choice(["every", "scale", "power", "pair", "shift"])
        if rule == "every":
            made, right = f"the terms a₀, a{sub(k)}, a{sub(2 * k)}, a{sub(3 * k)}, …", _ar(k * s)
            wrong = [(_ar(s), f"From one of these terms to the next there are {k} steps of the old sequence."), (_ge(k), "Adding stays adding. Each new term is the one before plus a fixed number."), (NEITHER, f"Each new term is the one before plus {m(k * s)}."), (_ar(s * k * k) if k * k * abs(s) < 100 else None, f"{k} steps of {m(s)} make {m(k * s)}.")]
            why = f"Each new term is {k} steps of {m(s)} after the one before: a change of {m(k * s)} every time."
        elif rule == "scale":
            made, right = f"bₙ = {k}·aₙ + {c}", _ar(k * s)
            wrong = [(_ar(k * s + c), f"The {c} is added to every term, so it does not change the difference between two terms."), (_ge(k), "Each bₙ is found from aₙ, not from the b before it."), (_ar(s), f"The change of {m(s)} is multiplied by {k} as well."), (NEITHER, f"bₙ changes by {m(k * s)} in each step.")]
            why = f"When n goes up by 1, aₙ changes by {m(s)}, so {k}·aₙ changes by {m(k * s)}. The {c} stays the same."
        elif rule == "power":
            base = rng.choice([2, 2, 3])
            s = rng.choice([2, 3, 4] if base == 2 else [2, 3])
            given = f"The sequence aₙ is arithmetic, with a₀ = {a} and common difference {m(s)}."
            made, right = f"bₙ = {base}^(aₙ)", _ge(base ** s)
            wrong = [(_ge(base), f"The exponent goes up by {s} in each step, not by 1."), (_ge(base * s), f"Adding {s} to the exponent multiplies by {base}{sup(s)}, not by {base}·{s}."), (_ar(base ** s), f"{base}{sup(s)} multiplies. It is not added."), (NEITHER, f"Each term is {base ** s} times the one before."), (_ar(s), "The exponents have that difference, not the powers.")]
            why = f"In each step the exponent goes up by {s}, which multiplies the power by {base}{sup(s)} = {base ** s}."
        elif rule == "pair":
            made, right = "bₙ = aₙ + aₙ₊₁", _ar(2 * s)
            wrong = [(_ar(s), f"Both terms of the sum change by {m(s)}."), (_ge(2), "The sum of two neighbors changes by adding, not by multiplying."), (NEITHER, f"Each sum is {m(2 * s)} away from the one before."), (_ar(2 * a + s) if 2 * a + s not in (s, 2 * s) else None, "That is the first sum, not the change.")]
            why = f"When n goes up by 1, both terms of the sum change by {m(s)}, so the sum changes by {m(2 * s)}."
        else:
            made, right = "bₙ = (aₙ)²", NEITHER
            t = [a, a + s, a + 2 * s]
            _need(all(t))
            _need(t[2] ** 2 - t[1] ** 2 != t[1] ** 2 - t[0] ** 2, F(t[1], t[0]) ** 2 != F(t[2], t[1]) ** 2)
            wrong = [(_ar(s * s), f"The first squares are {t[0] ** 2}, {t[1] ** 2} and {t[2] ** 2}. Their changes are {m(t[1] ** 2 - t[0] ** 2)} and {m(t[2] ** 2 - t[1] ** 2)}."), (_ar(2 * s), f"The first squares are {t[0] ** 2}, {t[1] ** 2} and {t[2] ** 2}. Their changes are not equal."), (_ge(s * s), f"{t[1] ** 2}/{t[0] ** 2} and {t[2] ** 2}/{t[1] ** 2} are not equal to {s * s}."), (_ar(t[1] ** 2 - t[0] ** 2), f"That is the first change. The next one is {m(t[2] ** 2 - t[1] ** 2)}.")]
            why = f"The first terms are {t[0] ** 2}, {t[1] ** 2} and {t[2] ** 2}. The changes, {m(t[1] ** 2 - t[0] ** 2)} and {m(t[2] ** 2 - t[1] ** 2)}, are not equal, and neither are the quotients."
    else:
        r, a = rng.choice([2, 3, 4, 5]), rng.randint(1, 9)
        k, c = rng.choice([2, 3] if r < 4 else [2]), rng.randint(2, 9)
        given = f"The sequence gₙ is geometric, with g₀ = {a} and common ratio {r}."
        rule = rng.choice(["every", "scale", "change", "plus", "over"])
        if rule == "every":
            made, right = f"the terms g₀, g{sub(k)}, g{sub(2 * k)}, g{sub(3 * k)}, …", _ge(r ** k)
            wrong = [(_ge(r), f"From one of these terms to the next there are {k} steps of the old sequence."), (_ge(r * k), f"{k} factors of {r} make {r}{sup(k)}, not {k}·{r}."), (_ar(r ** k), f"{r ** k} multiplies. It is not added."), (NEITHER, f"Each new term is {r ** k} times the one before.")]
            why = f"Each new term is {k} steps after the one before, so it is multiplied by {r}{sup(k)} = {r ** k}."
        elif rule == "scale":
            made, right = f"bₙ = {c}·gₙ", _ge(r)
            wrong = [(_ge(c * r), f"The {c} is in every term, so it cancels when you divide a term by the one before."), (_ge(c), f"{c} is in every term. The factor from term to term is still {r}."), (_ar(c) if c != r else None, "Each term is found by multiplying, not by adding."), (NEITHER, f"Each term is still {r} times the one before.")]
            why = f"b₁/b₀ = ({c}·{a * r})/({c}·{a}) = {r}. The {c} cancels in every such quotient, so the ratio stays {r}."
        elif rule == "change":
            made, right = "bₙ = gₙ₊₁ − gₙ", _ge(r)
            t = [a * r ** j * (r - 1) for j in range(3)]
            wrong = [(_ge(r - 1) if r > 2 else None, f"r − 1 = {r - 1} is what each term is multiplied by to get the change."), (_ar(t[0]), f"The first changes are {t[0]}, {t[1]} and {t[2]}. They are not equally far apart."), (_ar(r), f"The first changes are {t[0]}, {t[1]} and {t[2]}. They do not go up by {r} each time."), (NEITHER, f"The first changes are {t[0]}, {t[1]} and {t[2]}, and each one is {r} times the one before.")]
            why = f"The first changes are {t[0]}, {t[1]} and {t[2]}. Both terms in gₙ₊₁ − gₙ are multiplied by {r} in each step, so their difference is too."
        elif rule == "plus":
            made, right = f"bₙ = gₙ + {c}", NEITHER
            t = [a * r ** j + c for j in range(3)]
            wrong = [(_ge(r), f"The first terms are {t[0]}, {t[1]} and {t[2]}. {t[0]}·{r} is not {t[1]}."), (_ge(r + c), "Adding to every term does not add to the ratio."), (_ar(c), f"{c} is added to each gₙ, not from term to term."), (_ar(t[1] - t[0]), f"That is the first change. The next one is {t[2] - t[1]}.")]
            why = f"The first terms are {t[0]}, {t[1]} and {t[2]}. The changes {t[1] - t[0]} and {t[2] - t[1]} are not equal, and {t[1]}/{t[0]} is not {t[2]}/{t[1]}."
        else:
            made, right = "bₙ = 1/gₙ", _ge(F(1, r))
            wrong = [(_ge(r), "The terms of the new sequence get smaller."), (_ar(F(1, r)), f"1/{r} multiplies. It is not added."), (_ge(-r), f"One divided by a number is not its opposite. The factor is 1/{r}."), (NEITHER, f"Each term is 1/{r} times the one before.")]
            why = f"Each gₙ is multiplied by {r}, so each 1/gₙ is multiplied by 1/{r}."
    return _text(rng, f"{given} Which describes the sequence {made}?".replace("the sequence the terms", "the sequence of the terms"), right, wrong, first=1, sub="arithmetic_or_geometric", tags=["sequences", "kind-of-change"], est=110, why=why)


_MODELS = [  # what is measured, a unit in front, "after n ...", down (True) or up
    ("The value of a machine, in dollars,", "years", True), ("The number of fish in a lake", "years", True), ("The amount of a drug in the blood, in micrograms,", "hours", True), ("The water left in a leaking tank, in liters,", "hours", True),
    ("The number of cells in a dish", "hours", False), ("The number of subscribers of a channel", "weeks", False), ("The area covered by a water plant, in square centimeters,", "days", False),
]


@retrying
def sn_model(rng, d):
    """Records two steps apart: decide the kind, then write the formula from n = 0. The options are either
    two of each kind, or both starts with both numbers, so that no part of the right one stands out."""
    what, unit, down = rng.choice(_MODELS)
    start = rng.choice([1, 1, 2])
    spots = [start, start + 2, start + 4]
    kind = rng.choice("ag")
    geo = lambda c, q: f"{_n(c)}·{_pow(q)}ⁿ"
    lin = lambda c, v: joined(_n(c), "−" * (v < 0) + _n(abs(v)) + "n")
    if kind == "g":
        rate = rng.choice([F(1, 2), F(3, 4), F(4, 5), F(2, 3)] if down else [F(3, 2), F(5, 4), F(2), F(6, 5)])
        first = rate.denominator ** spots[2] * rng.randint(1, 12)
        t = [first * rate ** n for n in spots]
        _need(100 <= min(t), max(t) <= 60000)
        double = rate * rate
        f, other = geo, F(t[1] - t[0], 2)
        most = f"For n = {spots[2]} it gives {_n(t[0] + 4 * other)}, not {_n(t[2])}."
        rivals = [(lin(t[0] - start * other, other), f"This fits the first two records only. {most}"), (lin(t[0], other), f"The changes from record to record are not equal: {_n(t[1] - t[0])}, then {_n(t[2] - t[1])}.")]
        fair = other.denominator == 1 and t[0] - start * other != t[0]
        why = f"Over two {unit} the factor is {_n(t[1])}/{_n(t[0])} = {_n(t[2])}/{_n(t[1])} = {_n(double)}, so for one {one(unit)} it is {_n(rate)}. "
    else:
        first = rng.randint(4, 60) * 50
        rate = rng.choice([5, 10, 15, 20, 25, 30, 40, 50, 60, 75, 80, 100, 120, 150]) * (-1 if down else 1)
        t = [first + rate * n for n in spots]
        double = 2 * rate
        _need(min(t) >= 40)
        f, other = lin, F(t[1], t[0])
        rivals = [(geo(first, other), f"The changes from record to record are equal, so the same amount is {'taken away' if down else 'added'} each time."), (geo(t[0], other), f"{_n(t[1])}/{_n(t[0])} and {_n(t[2])}/{_n(t[1])} are not equal, so there is no common ratio.")]
        fair = other.denominator <= 10
        why = f"Over two {unit} the change is {_n(t[1])} − {_n(t[0])} = {_n(t[2])} − {_n(t[1])} = {_n(double)}, so for one {one(unit)} it is {_n(rate)}. "
    slips = [(f(first, double), f"{_n(double)} is the {'factor' if kind == 'g' else 'change'} over two {unit}."), (f(t[0], rate), f"{_n(t[0])} is the value for n = {start}, not for n = 0.")]
    if fair and rng.random() < 0.6:
        wrong = [rng.choice(slips), *rivals]
    else:
        wrong = [*slips, (f(t[0], double), f"{_n(t[0])} is the value for n = {start}, and {_n(double)} is the {'factor' if kind == 'g' else 'change'} over two {unit}.")]
    stim = table("Records", [f"{unit[0].upper()}{unit[1:]} after the start, n", "Value"], [[str(n), _n(v)] for n, v in zip(spots, t)])
    return text(rng, f"{what} is recorded every two {unit}. The values at n = 0, 1, 2, … form an arithmetic or a geometric sequence. Which expression gives the value for n?", f(first, rate), _distinct(f(first, rate), wrong),
                sub="models_from_tables", tags=["sequences", "table", "modeling", "kind-of-change"], est=130, stim=stim, qtype="data_interpretation",
                why=why + f"Going back from n = {start} to n = 0 gives {_n(first)}.")


@retrying
def sn_overtake(rng, d):
    """The same factor beats the same change in the end; the question is when."""
    r = rng.choice([F(2), F(2), F(3), F(3, 2)])
    a = rng.randint(1, 9) * (16 if r == F(3, 2) else 1)
    extra = rng.choice([0, 0, rng.randint(1, 6) * 10])
    s = rng.randint(3, 60)
    A = lambda n: a + extra + s * n
    G = lambda n: a * r ** n
    if rng.random() < 0.55:
        first = next(n for n in range(1, 40) if G(n) > A(n))
        # n = 0 is no crossing, and equal terms would invite an argument
        _need(3 <= first <= 9, G(first - 1) < A(first - 1), all(G(n) <= A(n) for n in range(first)))
        note = lambda w: (f"For n = {w} the geometric term is {_n(G(w))}, still less than {_n(A(w))}." if w < first else f"It is greater there too, but it is already greater for n = {first}.")
        prompt = "What is the least n for which gₙ is greater than aₙ?"
        why = f"For n = {first - 1}: a = {_n(A(first - 1))} and g = {_n(G(first - 1))}. For n = {first}: a = {_n(A(first))} and g = {_n(G(first))}. From there on g stays ahead, because its change grows and the change of a does not."
    else:
        C = lambda n: G(n + 1) - G(n)
        first = next(n for n in range(0, 40) if C(n) > s)
        _need(2 <= first <= 9, C(first - 1) != s)
        note = lambda w: (f"From n = {w} to n = {w + 1} the geometric sequence goes up by {_n(C(w))}, which is less than {s}." if w < first else f"The change is greater there too, but it is already greater from n = {first}.")
        prompt = "What is the least n for which the change from gₙ to gₙ₊₁ is greater than the change from aₙ to aₙ₊₁?"
        why = f"The change of a is always {s}. The change from gₙ to gₙ₊₁ is {_n(r - 1)}·gₙ".replace("is 1·g", "is g") + f": {_n(C(first - 1))} for n = {first - 1} and {_n(C(first))} for n = {first}."
    _need(all(F(G(k)).denominator <= 32 for k in (first,)), r != F(3, 2) or first <= 4)
    wrong = _around(rng, first, {w: note(w) for w in (first - 1, first + 1, first - 2, first + 2, first - 3, first + 3) if w >= 1})
    return text(rng, f"The sequence aₙ is arithmetic, with a₀ = {a + extra} and common difference {s}. The sequence gₙ is geometric, with g₀ = {a} and common ratio {_n(r)}. {prompt}", str(first), [(str(w), n) for w, n in wrong],
                sub="arithmetic_and_geometric", tags=["sequences", "arithmetic", "geometric"], est=130, why=why)


@retrying
def sn_first_beyond(rng, d):
    """Two terms fix the sequence; then the first term past a limit."""
    if rng.random() < 0.5:
        s = -rng.randint(3, 12)
        i, gap = rng.randint(2, 6), rng.randint(3, 8)
        v = rng.randint(6, 16) * -s + rng.randint(1, -s - 1)
        w = v + gap * s
        limit = rng.choice([0, 0, rng.randint(1, 3) * 10])
        A = lambda n: v + s * (n - i)
        val = next(n for n in range(i, 200) if A(n) < limit)
        _need(w > limit, A(val) != limit, A(val - 1) != limit, val > i + gap)
        below = [(val - 1, f"Term {val - 1} is {m(A(val - 1))}, which is not less than {limit}."), (val - i, f"That is how many steps it takes from term {i}. Add them to {i}."), (val - i + 1, f"That counts as if {v} were term 1. It is term {i}."), (val - gap, f"That goes on from {w} as if it were term {i}. It is term {i + gap}.")]
        past = lambda n: f"Term {n} is less than {limit} too, but it is not the first one."
        body = f"In an arithmetic sequence, term {i} is {v} and term {i + gap} is {w}. Which is the first term that is less than {limit}?" if limit else f"In an arithmetic sequence, term {i} is {v} and term {i + gap} is {w}. Which is the first negative term?"
        why = f"d = ({m(w)} − {v})/{gap} = {m(s)}. Term {val - 1} is {v} + {val - 1 - i}({m(s)}) = {m(A(val - 1))}, and term {val} is {m(A(val))}."
    else:
        r = rng.choice([F(2), F(3), F(1, 2), F(1, 3), F(2, 3), F(3, 2)])
        i, gap = rng.randint(1, 4), rng.choice([3, 3, 5] if r in (2, F(1, 2)) else [3])
        up = r > 1
        v = rng.randint(2, 7) * r.denominator ** gap
        w = v * r ** gap
        _need(w.denominator == 1, w < 3000, v < 3000)
        G = lambda n: v * r ** (n - i)
        limit = rng.choice([1000, 2000, 5000, 10000]) if up else rng.choice([1, 2, 5, 10])
        val = next(n for n in range(i, 80) if (G(n) > limit if up else G(n) < limit))
        _need(val > i + gap, val <= i + gap + 7, G(val - 1) != limit)
        side = "greater" if up else "less"
        show = lambda x: _n(x) if F(x).denominator == 1 else f"about {float(x):,.1f}" if x >= 1 else f"about {float(x):.2f}"
        below = [(val - 1, f"Term {val - 1} is {show(G(val - 1))}, which is not {side} than {_n(limit)}."), (val - i, f"That is how many steps it takes from term {i}. Add them to {i}."), (val - i + 1, f"That counts as if {_n(v)} were term 1. It is term {i}."), (val - gap, f"That goes on from {_n(w)} as if it were term {i}. It is term {i + gap}.")]
        past = lambda n: f"Term {n} is {side} than {_n(limit)} too, but it is not the first one."
        body = f"In a geometric sequence, term {i} is {_n(v)} and term {i + gap} is {_n(w)}. Which is the first term that is {side} than {_n(limit)}?"
        why = f"r{sup(gap)} = {_div(w, v)}, so r = {_n(r)}. Term {val - 1} is {show(G(val - 1))}, and term {val} is {show(G(val))}."
    notes = {}
    for v, note in below[:1] + rng.sample(below[1:], 3):
        if 0 < v < val:
            notes.setdefault(v, note)
    wrong = _around(rng, val, {**notes, **{val + k: past(val + k) for k in (1, 2, 3)}})
    return text(rng, body, f"Term {val}", [(f"Term {w}", note) for w, note in wrong], sub="term_from_others", tags=["sequences", "arithmetic" if "arithmetic" in body else "geometric"], est=130, why=why)


def _numbers(rng, right, wrong, fmt=_n):
    """Three wrong numbers from ``wrong`` [(value, note), ...], as many below as above the right one on average."""
    notes = {}
    for v, note in wrong:
        if v is not None and v != right:
            notes.setdefault(F(v), note)
    return [(fmt(v), note) for v, note in _around(rng, right, notes)]


@retrying
def sn_term(rng, d):
    """A term from the first terms (easy), from another term and the step (medium), from two other terms (hard)."""
    arithmetic = rng.random() < 0.5
    if arithmetic:
        s, a = rng.choice([v for v in range(-9, 13) if abs(v) > 1]), rng.randint(4, 60)
        f = lambda n: a + s * n
    else:
        s = rng.choice([F(2), F(3), F(1, 2), F(3, 2), F(2, 3), F(1, 3), F(4)])
        a = rng.randint(1, 9) * (s.denominator ** rng.randint(2, 5) if s.denominator > 1 else 1)
        f = lambda n: a * s ** n
    kind, step = ("arithmetic", "common difference") if arithmetic else ("geometric", "common ratio")
    nice = lambda v: F(v).denominator == 1 or F(v).denominator <= 9
    if d == "easy":
        n = rng.randint(5, 14) if arithmetic else rng.randint(5, 7)
        _need(all(F(f(k)).denominator == 1 for k in range(4)), nice(f(n)), abs(f(n)) < 100000)
        listed = ", ".join(_n(f(k)) for k in range(4))
        wrong = [(f(n - 1), f"That is the term for n = {n - 1}. The first number in the list belongs to n = 0, not to n = 1."), (f(n + 1), f"That is the term for n = {n + 1}, one step too far."),
                 (f(3) + (f(1) - a) * (n - 3) if not arithmetic else a * (n + 1), "That adds the first change in every step. A geometric sequence multiplies." if not arithmetic else f"The first term is not added in every step. The common difference {_n(s)} is."),
                 (a - s * n if arithmetic else None, f"The terms go {'up' if s > 0 else 'down'} by {abs(s)} in each step."), (s * n if arithmetic else None, f"Add {_n(a)}, the term for n = 0."), (f(n - 2), f"That is the term for n = {n - 2}."), (f(n + 2), f"That is the term for n = {n + 2}.")]
        steps = f"{_n(a)} {'+' if s > 0 else '−'} {n}·{abs(s)}" if arithmetic else f"{_n(a)}·{_pow(s)}{sup(n)}"
        prompt = f"The sequence {listed}, … is {kind}, and its terms belong to n = 0, 1, 2, 3, …. What is the term for n = {n}?"
        why = f"The {step} is {_n(s)}. From n = 0 to n = {n} there are {n} steps: {steps} = {_n(f(n))}."
    else:
        i = rng.randint(2, 7)
        gap = rng.randint(3, 9) if d == "hard" else rng.randint(6, 20) if arithmetic else rng.randint(3, 6)
        j = i + gap
        if d == "hard" and not arithmetic:
            j = i + rng.choice([2, 3]) if s != 4 else i + 2
        n = j + (rng.randint(4, 20) if arithmetic else rng.randint(1, 3)) if d == "hard" else j
        g = (lambda k: a + s * (k - i)) if arithmetic else (lambda k: a * s ** (k - i))          # a is term i
        _need(F(g(i)).denominator == 1, F(g(j)).denominator == 1 or d != "hard", nice(g(n)), abs(g(n)) < 100000, g(j) != 0, g(n) != 0)
        k = n - i
        wrong = [(g(n + i - (0 if d == "hard" else 1)), f"That goes on from {_n(a)} as if it were term {0 if d == 'hard' else 1}. It is term {i}, so there are {k} steps to term {n}."), (g(n - 1), f"That is term {n - 1}, one step too few."), (g(n + 1), f"That is term {n + 1}, one step too far."), (g(n - 2), f"That is term {n - 2}, two steps too few."), (g(n + 2), f"That is term {n + 2}, two steps too far."),
                 (a - s * k if arithmetic else None, f"The common difference is {_n(s)}, so the terms go {'up' if s > 0 else 'down'}."), (s * k if arithmetic else None, f"Add {_n(a)}, which is term {i}."),
                 (a + s * k if not arithmetic and F(s).denominator == 1 else None, f"In a geometric sequence each step multiplies by {_n(s)}. It does not add {_n(s)}."),
                 (g(j) + F(g(j) - a, j - i) * (n - j) if d == "hard" and not arithmetic else None, "That adds the same amount in every step. A geometric sequence multiplies.")]
        if d == "medium":
            prompt = f"In {'an' if arithmetic else 'a'} {kind} sequence, term {i} is {_n(a)} and the {step} is {_n(s)}. What is term {n}?"
            lead = ""
        else:
            prompt = f"In {'an' if arithmetic else 'a geometric'} {'arithmetic ' if arithmetic else ''}sequence{'' if arithmetic else ' of positive numbers'}, term {i} is {_n(a)} and term {j} is {_n(g(j))}. What is term {n}?"
            lead = f"From term {i} to term {j} there are {j - i} steps, so d = ({_n(g(j))} − {m(a) if a >= 0 else f'({m(a)})'})/{j - i} = {_n(s)}. " if arithmetic else f"From term {i} to term {j} there are {j - i} steps, so r{sup(j - i)} = {_div(g(j), a)} and r = {_n(s)}. "
        why = lead + f"From term {i} to term {n} there are {k} steps: " + (f"{_n(a)} {'+' if s > 0 else '−'} {k}·{abs(s)}" if arithmetic else f"{_n(a)}·{_pow(s)}{sup(k)}") + f" = {_n(g(n))}."
        f = g
    return text(rng, prompt, _n(f(n)), _numbers(rng, f(n), wrong), sub="term_from_others", tags=["sequences", kind], est={"easy": 50, "medium": 70, "hard": 110}[d], why=why)


@retrying
def sn_which(rng, d):
    """Which term has a given value."""
    arithmetic = rng.random() < 0.55
    if arithmetic:
        s, a = rng.choice([v for v in range(-9, 13) if abs(v) > 1]), rng.randint(3, 80)
        n = rng.randint(6, 25)
        f = lambda k: a + s * k
    else:
        s, a, n = rng.choice([2, 3, 4, 5]), rng.randint(2, 9), rng.randint(3, 8)
        f = lambda k: a * s ** k
        _need(a != s)
    v = f(n)
    _need(abs(v) < 20000, v != a)
    kind, step = ("arithmetic", "common difference") if arithmetic else ("geometric", "common ratio")
    count_ = f"({_n(v)} − {_n(a)})/{_n(s) if s > 0 else f'({_n(s)})'} = {n} steps" if arithmetic else f"{_n(v)}/{a} = {_n(F(v, a))} = {s}{sup(n)}, which is {n} steps"
    if d == "easy":
        rule = f"aₙ = {_n(a)} {'+' if s > 0 else '−'} {abs(s)}n" if arithmetic else f"gₙ = {a}·{s}ⁿ"
        L = "aₙ" if arithmetic else "gₙ"
        wrong = [(n + 1, f"For n = {n + 1} the formula gives {_n(f(n + 1))}, not {_n(v)}."), (n - 1, f"For n = {n - 1} the formula gives {_n(f(n - 1))}, not {_n(v)}."), (n + 2, f"For n = {n + 2} the formula gives {_n(f(n + 2))}, not {_n(v)}."), (n - 3, f"For n = {n - 3} the formula gives {_n(f(n - 3))}, not {_n(v)}.") if n > 3 else (None, ""), (n - 2, f"For n = {n - 2} the formula gives {_n(f(n - 2))}, not {_n(v)}."), (n + 3, f"For n = {n + 3} the formula gives {_n(f(n + 3))}, not {_n(v)}.")]
        return text(rng, f"A sequence is given by {rule}. For which n is {L} = {_n(v)}?", str(n), _numbers(rng, n, wrong), sub="term_from_others", tags=["sequences", kind], est=50,
                    why=f"{'Subtract ' + _n(a) + ' and divide by ' + _n(s) if arithmetic else 'Divide by ' + str(a) + ' and find the power of ' + str(s)}: {count_[:count_.rindex(',')] if not arithmetic else count_.replace(' steps', '')}, so n = {n}.")
    i = rng.randint(2, 6)
    t = i + n
    wrong = [(n, f"{n} is the number of steps from term {i}. Add {i} to it."), (t - 1, f"Term {t - 1} is {_n(f(n - 1))}, not {_n(v)}."), (t + 1, f"Term {t + 1} is {_n(f(n + 1))}, not {_n(v)}."), (n + 1, f"That counts as if {_n(a)} were term 1. It is term {i}."), (t + 2, f"Term {t + 2} is {_n(f(n + 2))}, not {_n(v)}."), (t + 3, f"Term {t + 3} is {_n(f(n + 3))}, not {_n(v)}.")]
    if d == "medium":
        prompt, lead = f"In {'an' if arithmetic else 'a'} {kind} sequence, term {i} is {_n(a)} and the {step} is {_n(s)}. Which term is {_n(v)}?", ""
    else:
        gap = rng.randint(3, 6) if arithmetic else 2 if s > 3 else rng.choice([2, 3])
        _need(gap < n, n < 8 or arithmetic)
        w = f(gap)
        prompt = f"In {'an arithmetic sequence' if arithmetic else 'a geometric sequence of positive numbers'}, term {i} is {_n(a)} and term {i + gap} is {_n(w)}. Which term is {_n(v)}?"
        lead = f"In {gap} steps the terms change by {_n(w - a)}, so d = {_n(s)}. " if arithmetic else f"In {gap} steps the terms are multiplied by {_n(F(w, a))}, so r = {s}. "
        wrong.append((t - 2, f"Term {t - 2} is {_n(f(n - 2))}, not {_n(v)}."))
    return text(rng, prompt, f"Term {t}", _numbers(rng, t, wrong, fmt=lambda x: f"Term {x}"), sub="term_from_others", tags=["sequences", kind], est=80 if d == "medium" else 120,
                why=f"{lead}From {_n(a)} to {_n(v)}: {count_}. Term {i} + {n} = term {t}.".replace(f"Term {i} + {n} = term {t}", f"{i} + {n} = {t}, so it is term {t}"))


FAMILIES = {"sequences_as_functions": {
    "easy": [sn_kind, sn_term, sn_change, sn_which, sn_formula, sn_is_a_term],
    "medium": [sn_table, sn_term, sn_formula, sn_which, sn_is_a_term, sn_percent, sn_between],
    "hard": [sn_table, sn_built, sn_first_beyond, sn_term, sn_model, sn_differences, sn_overtake, sn_which, sn_between],
}}


# ------------------------------------------------------------------ the lesson
TEACHING = {"sequences_as_functions": {
    "title": "Arithmetic and Geometric Sequences",
    "body": ("A sequence is a function whose inputs are whole numbers: put in n, get term n. An arithmetic sequence changes by "
             "the same amount in every step. A geometric sequence changes by the same factor in every step."),
    "key_points": ["Arithmetic: aₙ = a₀ + dn. The common difference d is added in each step.",
                   "Geometric: gₙ = g₀·rⁿ. The common ratio r multiplies in each step.",
                   "From a term k that you know: aₙ = aₖ + d(n − k) and gₙ = gₖ·r^(n − k).",
                   "The graph is a row of separate points, not a line or a curve."],
    "worked_example": "5, 9, 13, …: each term is 4 more. With a₀ = 5, a₆ = 5 + 4(6) = 29.\n5, 10, 20, …: each term is 2 times the one before. With g₀ = 5, g₆ = 5·2⁶ = 320.",
    "screens": [
        {"title": "Same change or same factor?",
         "body": ("Subtract neighbors: later minus earlier. If every change is the same, the sequence is arithmetic, and that change is d. "
                  "If not, divide neighbors: later divided by earlier. If every quotient is the same, it is geometric, and that quotient is r. "
                  "If neither works, the sequence is neither."),
         "key_points": ["Check at least two changes and two quotients. One pair of terms fits both kinds.",
                        "The same percent each time is the same factor: 20% less is a factor of 0.8.",
                        "A ratio between 0 and 1 makes positive terms shrink."],
         "worked_example": "81, 54, 36, 24: the changes are −27, −18 and −12, so it is not arithmetic. 54/81 = 36/54 = 24/36 = 2/3, so it is geometric with r = 2/3."},
        {"title": "A term from another term",
         "body": ("Count the steps from the term you know to the term you want. Arithmetic: add d that many times. Geometric: multiply by r "
                  "that many times. From term 3 to term 8 there are 5 steps, not 8."),
         "key_points": ["Term 8 from term 3: a₈ = a₃ + 5d, and g₈ = g₃·r⁵.",
                        "Some lists start with term 1 and some with term 0. Read which one the question means.",
                        "The number of steps is always a whole number, and so is n."],
         "worked_example": "Term 3 is 20 and d = 6: term 8 is 20 + 5(6) = 50.\nTerm 3 is 20 and r = 2: term 8 is 20·2⁵ = 640."},
        {"title": "Two terms fix the sequence",
         "body": ("If you know two terms, work out one step first. Arithmetic: divide the change by the number of steps. Geometric: divide the "
                  "terms, then take the root for the number of steps. After that, go on to the term you want."),
         "key_points": ["Terms 2 and 6 are 4 steps apart.",
                        "In a table that skips values of n, look at the change for one step, not for one row."],
         "worked_example": "Term 2 is 10 and term 6 is 34. Arithmetic: d = (34 − 10)/4 = 6.\nTerm 1 is 5 and term 4 is 40. Geometric: r³ = 40/5 = 8, so r = 2."},
    ],
}}

# The lessons of precalc_core.py are found through this module (generate_content.load_teaching).
from .precalc_core import TEACHING as _CORE  # noqa: E402

TEACHING.update(_CORE)
